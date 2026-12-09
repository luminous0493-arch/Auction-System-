"""
拍卖服务
"""
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any, Union
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, or_, desc, func
from fastapi import HTTPException, status
import asyncio

from app.models.item import Item, ItemImage, AuctionStatus
from app.models.bid import Bid
from app.models.user import User
from app.schemas.item import ItemCreate, ItemUpdate
from app.config import settings
from app.utils.websocket_manager import manager
from app.services.notification_service import NotificationService


class AuctionService:
    """拍卖服务类"""

    def __init__(self, db: Session):
        self.db = db
        self.notification_service = NotificationService(db)

    def create_item(self, item_data: ItemCreate, seller_id: str) -> dict:
        """创建拍卖品"""
        # 创建拍卖品
        db_item = Item(
            title=item_data.title,
            description=item_data.description,
            category=item_data.category,
            condition=item_data.condition,
            start_price=item_data.start_price,
            current_price=item_data.start_price,  # 初始当前价等于起拍价
            reserve_price=item_data.reserve_price,
            buy_now_price=item_data.buy_now_price,
            start_time=item_data.start_time,
            end_time=item_data.end_time,
            seller_id=seller_id,
            status=AuctionStatus.PENDING,
        )

        self.db.add(db_item)
        self.db.commit()
        self.db.refresh(db_item)

        # 添加图片
        for i, image_url in enumerate(item_data.images):
            image = ItemImage(
                item_id=db_item.id,
                image_url=image_url,
                is_primary=(i == 0),
                order=i,
            )
            self.db.add(image)

        self.db.commit()

        # 转换为字典格式返回
        item_dict = self._item_to_dict(db_item)

        # 安排拍卖开始和结束任务
        asyncio.create_task(self.schedule_auction_tasks(db_item.id))

        return item_dict

    async def schedule_auction_tasks(self, item_id: str):
        """安排拍卖开始和结束任务"""
        item = self.db.query(Item).filter(Item.id == item_id).first()
        if not item:
            return

        # 计算延迟时间
        now = datetime.utcnow()

        # 拍卖开始任务
        if item.start_time > now:
            start_delay = (item.start_time - now).total_seconds()
            if start_delay > 0:
                await asyncio.sleep(start_delay)
                await self.start_auction(item_id)

        # 拍卖结束任务
        if item.end_time > now:
            end_delay = (item.end_time - now).total_seconds()
            if end_delay > 0:
                await asyncio.sleep(end_delay)
                await self.end_auction(item_id)

    async def start_auction(self, item_id: str) -> bool:
        """开始拍卖"""
        item = self.db.query(Item).filter(Item.id == item_id).first()
        if not item or item.status != AuctionStatus.PENDING:
            return False

        # 更新状态
        item.status = AuctionStatus.ACTIVE
        self.db.commit()

        # 通知关注者
        await manager.broadcast_to_item(
            item_id,
            {
                "type": "AUCTION_STARTED",
                "data": {
                    "item_id": item_id,
                    "start_time": item.start_time.isoformat(),
                    "end_time": item.end_time.isoformat(),
                }
            }
        )

        # 发送通知
        await self.notification_service.create_notification(
            user_id=item.seller_id,
            type="auction_started",
            title="拍卖开始",
            message=f"您的拍卖品 '{item.title}' 已开始拍卖",
            item_id=item_id,
        )

        return True

    async def end_auction(self, item_id: str) -> bool:
        """结束拍卖"""
        item = self.db.query(Item).options(joinedload(Item.bids)).filter(Item.id == item_id).first()
        if not item or item.status != AuctionStatus.ACTIVE:
            return False

        # 获取最高出价
        top_bid = None
        if item.bids:
            top_bid = max(item.bids, key=lambda b: b.amount)

        # 更新状态和获胜者
        if top_bid and (item.reserve_price is None or top_bid.amount >= item.reserve_price):
            item.winner_id = top_bid.bidder_id
            item.status = AuctionStatus.ENDED

            # 标记获胜出价
            top_bid.is_winner = True

            # 通知获胜者
            await self.notification_service.create_notification(
                user_id=top_bid.bidder_id,
                type="auction_won",
                title="拍卖获胜",
                message=f"恭喜！您赢得了拍卖品 '{item.title}'",
                item_id=item_id,
                metadata={"item_title": item.title, "winning_bid": top_bid.amount}
            )

            # 通知卖家
            await self.notification_service.create_notification(
                user_id=item.seller_id,
                type="auction_ended",
                title="拍卖结束",
                message=f"您的拍卖品 '{item.title}' 已成功售出",
                item_id=item_id,
                metadata={"winner_id": top_bid.bidder_id, "winning_bid": top_bid.amount}
            )
        else:
            # 没有达到保留价，流拍
            item.status = AuctionStatus.ENDED

            # 通知卖家
            await self.notification_service.create_notification(
                user_id=item.seller_id,
                type="auction_ended",
                title="拍卖结束",
                message=f"您的拍卖品 '{item.title}' 已结束，未达到保留价",
                item_id=item_id,
            )

        self.db.commit()

        # 通知所有关注者
        await manager.broadcast_to_item(
            item_id,
            {
                "type": "AUCTION_ENDED",
                "data": {
                    "item_id": item_id,
                    "winner_id": item.winner_id,
                    "final_price": item.current_price,
                }
            }
        )

        return True

    def get_item(self, item_id: str) -> Optional[dict]:
        """获取拍卖品详情"""
        item = self.db.query(Item).options(
            joinedload(Item.seller),
            joinedload(Item.winner),
            joinedload(Item.images),
            joinedload(Item.bids).joinedload(Bid.bidder),
        ).filter(Item.id == item_id).first()

        if not item:
            return None

        # 转换为字典格式
        return self._item_to_dict(item)

    def list_items(
        self,
        status: Optional[str] = None,
        category: Optional[str] = None,
        seller_id: Optional[str] = None,
        search: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Dict[str, Any]:
        """获取拍卖品列表"""
        from sqlalchemy import or_

        query = self.db.query(Item)

        # 应用过滤器
        if status:
            query = query.filter(Item.status == status)

        if category:
            query = query.filter(Item.category == category)

        if seller_id:
            query = query.filter(Item.seller_id == seller_id)

        if search:
            query = query.filter(
                or_(
                    Item.title.ilike(f"%{search}%"),
                    Item.description.ilike(f"%{search}%"),
                )
            )

        # 只显示未结束或即将结束的拍卖
        query = query.filter(Item.status.in_([AuctionStatus.PENDING, AuctionStatus.ACTIVE]))

        # 排序：即将结束的在前，然后是新发布的
        query = query.order_by(
            Item.end_time.asc(),
            Item.created_at.desc()
        )

        # 分页
        total = query.count()
        items = query.offset((page - 1) * page_size).limit(page_size).all()

        # 转换为字典列表
        items_data = []
        for item in items:
            items_data.append(self._item_to_dict(item))

        return {
            "items": items_data,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
        }

    def update_item(self, item_id: str, item_data: ItemUpdate, user_id: str) -> Optional[dict]:
        """更新拍卖品（仅在拍卖开始前）"""
        item = self.db.query(Item).filter(Item.id == item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="拍卖品不存在"
            )

        # 验证权限
        if item.seller_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改此拍卖品"
            )

        # 验证状态（只能在拍卖开始前修改）
        if item.status != AuctionStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="拍卖已开始或结束，无法修改"
            )

        # 更新字段
        update_data = item_data.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(item, field, value)

        self.db.commit()
        self.db.refresh(item)

        return self._item_to_dict(item)

    def delete_item(self, item_id: str, user_id: str) -> bool:
        """删除拍卖品"""
        item = self.db.query(Item).filter(Item.id == item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="拍卖品不存在"
            )

        # 验证权限
        if item.seller_id != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权删除此拍卖品"
            )

        # 验证状态
        if item.status != AuctionStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="拍卖已开始或结束，无法删除"
            )

        self.db.delete(item)
        self.db.commit()

        return True

    def get_user_items(self, user_id: str, include_ended: bool = False) -> List[dict]:
        """获取用户的拍卖品"""
        query = self.db.query(Item).filter(Item.seller_id == user_id)

        if not include_ended:
            query = query.filter(Item.status.in_([AuctionStatus.PENDING, AuctionStatus.ACTIVE]))

        items = query.order_by(Item.created_at.desc()).all()

        # 转换为字典列表
        items_data = []
        for item in items:
            items_data.append(self._item_to_dict(item))

        return items_data

    def get_user_bids(self, user_id: str) -> List[dict]:
        """获取用户出价的拍卖品"""
        # 使用子查询获取用户出价过的拍卖品ID
        from sqlalchemy import distinct
        bid_subquery = self.db.query(distinct(Bid.item_id)).filter(Bid.bidder_id == user_id).subquery()

        items = self.db.query(Item).filter(Item.id.in_(bid_subquery)).all()

        # 转换为字典列表
        items_data = []
        for item in items:
            items_data.append(self._item_to_dict(item))

        return items_data

    def _item_to_dict(self, item: Item) -> dict:
        """将Item对象转换为字典"""
        # 查询图片
        images = self.db.query(ItemImage).filter(ItemImage.item_id == item.id).all()
        image_urls = [img.image_url for img in images]

        # 查询出价数量
        bid_count = self.db.query(Bid).filter(Bid.item_id == item.id).count()

        # 获取卖家信息
        seller = None
        if item.seller:
            seller = {
                "id": str(item.seller.id),
                "username": item.seller.username,
                "email": item.seller.email,
                "full_name": item.seller.full_name,
                "avatar_url": item.seller.avatar_url,
            }

        # 获取获胜者信息
        winner = None
        if item.winner:
            winner = {
                "id": str(item.winner.id),
                "username": item.winner.username,
                "email": item.winner.email,
                "full_name": item.winner.full_name,
                "avatar_url": item.winner.avatar_url,
            }

        # 计算剩余时间
        time_remaining = 0
        try:
            now = datetime.utcnow()
            if item.start_time and item.end_time:
                # 移除时区信息
                start_time = item.start_time
                end_time = item.end_time

                if hasattr(start_time, 'tzinfo') and start_time.tzinfo is not None:
                    start_time = start_time.replace(tzinfo=None)
                if hasattr(end_time, 'tzinfo') and end_time.tzinfo is not None:
                    end_time = end_time.replace(tzinfo=None)

                if now < start_time:
                    time_remaining = (start_time - now).total_seconds()
                elif now < end_time:
                    time_remaining = (end_time - now).total_seconds()
        except Exception as e:
            print(f"计算剩余时间错误: {e}")
            time_remaining = 0

        return {
            "id": str(item.id),
            "title": item.title,
            "description": item.description,
            "category": item.category,
            "condition": item.condition,
            "start_price": float(item.start_price),
            "current_price": float(item.current_price),
            "reserve_price": float(item.reserve_price) if item.reserve_price else None,
            "buy_now_price": float(item.buy_now_price) if item.buy_now_price else None,
            # 将 datetime 对象转换为字符串
            "start_time": item.start_time.isoformat() if item.start_time else None,
            "end_time": item.end_time.isoformat() if item.end_time else None,
            "created_at": item.created_at.isoformat() if item.created_at else None,
            "status": item.status.value,
            "seller_id": str(item.seller_id),
            "winner_id": str(item.winner_id) if item.winner_id else None,
            "images": image_urls,
            "bid_count": bid_count,
            "time_remaining": time_remaining,
            "seller": seller,
            "winner": winner,
        }

    def get_items_by_ids(self, item_ids: List[str]) -> List[dict]:
        """通过ID列表获取拍卖品"""
        items = self.db.query(Item).filter(Item.id.in_(item_ids)).all()

        items_data = []
        for item in items:
            items_data.append(self._item_to_dict(item))

        return items_data

    def get_active_auctions_count(self) -> int:
        """获取进行中的拍卖数量"""
        return self.db.query(Item).filter(Item.status == AuctionStatus.ACTIVE).count()

    def get_ending_soon_auctions(self, hours: int = 1) -> List[dict]:
        """获取即将结束的拍卖"""
        from datetime import datetime, timedelta

        end_threshold = datetime.utcnow() + timedelta(hours=hours)

        items = self.db.query(Item).filter(
            Item.status == AuctionStatus.ACTIVE,
            Item.end_time <= end_threshold,
            Item.end_time > datetime.utcnow()
        ).all()

        items_data = []
        for item in items:
            items_data.append(self._item_to_dict(item))

        return items_data