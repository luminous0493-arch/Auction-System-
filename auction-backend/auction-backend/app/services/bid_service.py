"""
出价服务
"""
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc
from fastapi import HTTPException, status

from app.models.item import Item, AuctionStatus
from app.models.bid import Bid
from app.models.user import User
from app.schemas.bid import BidCreate
from app.config import settings
from app.utils.websocket_manager import manager
from app.services.notification_service import NotificationService


class BidService:
    """出价服务类"""

    def __init__(self, db: Session):
        self.db = db
        self.notification_service = NotificationService(db)

    async def place_bid(self, item_id: str, bidder_id: str, amount: float) -> Bid:
        """出价"""
        # 获取拍卖品
        item = self.db.query(Item).options(joinedload(Item.bids)).filter(Item.id == item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="拍卖品不存在"
            )

        # 验证拍卖状态
        if item.status != AuctionStatus.ACTIVE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="拍卖未进行中"
            )

        # 验证时间
        now = datetime.utcnow()
        if now < item.start_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="拍卖尚未开始"
            )

        if now > item.end_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="拍卖已结束"
            )

        # 验证出价者
        if item.seller_id == bidder_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不能对自己的拍卖品出价"
            )

        # 验证出价金额
        min_bid = item.current_price * (1 + settings.MIN_BID_INCREMENT_PERCENT)
        if amount < min_bid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"出价必须至少为 {min_bid:.2f}"
            )

        # 检查一口价
        if item.buy_now_price and amount >= item.buy_now_price:
            # 一口价成交
            return await self.handle_buy_now(item, bidder_id, amount)

        # 获取当前最高出价
        current_top_bid = self.db.query(Bid).filter(
            Bid.item_id == item_id,
            Bid.is_top_bid == True
        ).first()

        # 创建新出价
        db_bid = Bid(
            item_id=item_id,
            bidder_id=bidder_id,
            amount=amount,
            is_top_bid=True,
        )

        # 更新之前的最高出价状态
        if current_top_bid:
            current_top_bid.is_top_bid = False

            # 通知被超过的出价者
            if current_top_bid.bidder_id != bidder_id:
                await self.notification_service.create_notification(
                    user_id=current_top_bid.bidder_id,
                    type="outbid",
                    title="出价被超过",
                    message=f"您在拍卖品 '{item.title}' 的出价已被超过",
                    item_id=item_id,
                    metadata={"item_title": item.title, "new_bid": amount}
                )

        # 更新拍卖品当前价格
        item.current_price = amount

        self.db.add(db_bid)
        self.db.commit()
        self.db.refresh(db_bid)

        # 通知卖家
        await self.notification_service.create_notification(
            user_id=item.seller_id,
            type="bid_received",
            title="收到新出价",
            message=f"您的拍卖品 '{item.title}' 收到新出价: {amount:.2f}",
            item_id=item_id,
            metadata={"bidder_id": bidder_id, "amount": amount}
        )

        # 实时通知
        await manager.broadcast_to_item(
            item_id,
            {
                "type": "NEW_BID",
                "data": {
                    "bid_id": db_bid.id,
                    "bidder_id": bidder_id,
                    "amount": amount,
                    "timestamp": db_bid.created_at.isoformat(),
                    "bidder_name": db_bid.bidder.username if db_bid.bidder else "匿名",
                }
            }
        )

        return db_bid

    async def handle_buy_now(self, item: Item, bidder_id: str, amount: float) -> Bid:
        """处理一口价购买"""
        # 创建出价记录
        db_bid = Bid(
            item_id=item.id,
            bidder_id=bidder_id,
            amount=amount,
            is_top_bid=True,
            is_winner=True,
        )

        # 更新之前的最高出价状态
        current_top_bid = self.db.query(Bid).filter(
            Bid.item_id == item.id,
            Bid.is_top_bid == True
        ).first()

        if current_top_bid:
            current_top_bid.is_top_bid = False

        # 更新拍卖品状态
        item.current_price = amount
        item.winner_id = bidder_id
        item.status = AuctionStatus.ENDED
        item.end_time = datetime.utcnow()  # 立即结束

        self.db.add(db_bid)
        self.db.commit()
        self.db.refresh(db_bid)

        # 通知卖家
        await self.notification_service.create_notification(
            user_id=item.seller_id,
            type="auction_ended",
            title="拍卖结束（一口价成交）",
            message=f"您的拍卖品 '{item.title}' 已通过一口价售出",
            item_id=item.id,
            metadata={"buyer_id": bidder_id, "price": amount}
        )

        # 通知买家
        await self.notification_service.create_notification(
            user_id=bidder_id,
            type="auction_won",
            title="购买成功",
            message=f"您已成功购买拍卖品 '{item.title}'",
            item_id=item.id,
            metadata={"item_title": item.title, "price": amount}
        )

        # 通知所有关注者
        await manager.broadcast_to_item(
            item.id,
            {
                "type": "AUCTION_ENDED",
                "data": {
                    "item_id": item.id,
                    "winner_id": bidder_id,
                    "final_price": amount,
                    "reason": "buy_now"
                }
            }
        )

        return db_bid

    def get_item_bids(
            self,
            item_id: str,
            page: int = 1,
            page_size: int = 20,
    ) -> Dict[str, Any]:
        """获取拍卖品的出价记录"""
        # 验证拍卖品存在
        item = self.db.query(Item).filter(Item.id == item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="拍卖品不存在"
            )

        # 获取出价记录
        query = self.db.query(Bid).options(
            joinedload(Bid.bidder),
        ).filter(Bid.item_id == item_id)

        total = query.count()
        bids = query.order_by(desc(Bid.amount)).offset((page - 1) * page_size).limit(page_size).all()

        # 获取当前最高出价
        current_top_bid = self.db.query(Bid).filter(
            Bid.item_id == item_id,
            Bid.is_top_bid == True
        ).first()

        return {
            "bids": bids,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
            "current_top_bid": current_top_bid,
        }

    def get_user_bids(self, user_id: str) -> List[Bid]:
        """获取用户的出价记录"""
        return self.db.query(Bid).options(
            joinedload(Bid.item).joinedload(Item.images),
        ).filter(
            Bid.bidder_id == user_id
        ).order_by(
            desc(Bid.created_at)
        ).all()

    def get_bid_ranking(self, item_id: str, user_id: str) -> Dict[str, Any]:
        """获取用户出价排名"""
        # 获取拍卖品
        item = self.db.query(Item).filter(Item.id == item_id).first()
        if not item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="拍卖品不存在"
            )

        # 获取所有出价，按金额排序
        all_bids = self.db.query(Bid).filter(
            Bid.item_id == item_id
        ).order_by(
            desc(Bid.amount)
        ).all()

        # 查找用户出价
        user_bids = [bid for bid in all_bids if bid.bidder_id == user_id]
        if not user_bids:
            return {
                "has_bid": False,
                "message": "您尚未出价",
            }

        # 获取最高出价
        user_top_bid = max(user_bids, key=lambda b: b.amount)

        # 计算排名
        rank = 1
        for bid in all_bids:
            if bid.amount > user_top_bid.amount:
                rank += 1
            elif bid.id == user_top_bid.id:
                break

        # 获取当前最高出价
        current_top_bid = next((bid for bid in all_bids if bid.is_top_bid), None)

        return {
            "has_bid": True,
            "rank": rank,
            "total_bidders": len(set(b.bidder_id for b in all_bids)),
            "user_top_bid": user_top_bid.amount,
            "current_top_bid": current_top_bid.amount if current_top_bid else item.current_price,
            "is_top_bidder": current_top_bid and current_top_bid.bidder_id == user_id,
        }