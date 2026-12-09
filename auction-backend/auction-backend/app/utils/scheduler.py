"""
定时任务调度器
"""
import asyncio
from datetime import datetime, timedelta
from typing import List
import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.database import SessionLocal
from app.models.item import Item, AuctionStatus
from app.services.auction_service import AuctionService
from app.services.notification_service import NotificationService

logger = logging.getLogger(__name__)


class AuctionScheduler:
    """拍卖调度器"""

    def __init__(self):
        self.is_running = False
        self.task = None

    async def start(self):
        """启动调度器"""
        self.is_running = True
        self.task = asyncio.create_task(self.run())
        logger.info("拍卖调度器已启动")

    async def stop(self):
        """停止调度器"""
        self.is_running = False
        if self.task:
            self.task.cancel()
            try:
                await self.task
            except asyncio.CancelledError:
                pass
        logger.info("拍卖调度器已停止")

    async def run(self):
        """运行调度器主循环"""
        while self.is_running:
            try:
                await self.check_auctions()
                await asyncio.sleep(60)  # 每分钟检查一次
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"调度器错误: {e}")
                await asyncio.sleep(60)

    async def check_auctions(self):
        """检查拍卖状态"""
        db = SessionLocal()
        try:
            now = datetime.utcnow()

            # 检查需要开始的拍卖
            pending_items = db.query(Item).filter(
                Item.status == AuctionStatus.PENDING,
                Item.start_time <= now,
                Item.end_time > now,
            ).all()

            auction_service = AuctionService(db)
            for item in pending_items:
                try:
                    await auction_service.start_auction(item.id)
                    logger.info(f"拍卖开始: {item.id} - {item.title}")
                except Exception as e:
                    logger.error(f"开始拍卖失败 {item.id}: {e}")

            # 检查需要结束的拍卖
            active_items = db.query(Item).filter(
                Item.status == AuctionStatus.ACTIVE,
                Item.end_time <= now,
            ).all()

            for item in active_items:
                try:
                    await auction_service.end_auction(item.id)
                    logger.info(f"拍卖结束: {item.id} - {item.title}")
                except Exception as e:
                    logger.error(f"结束拍卖失败 {item.id}: {e}")

            # 检查即将结束的拍卖（最后5分钟）
            ending_soon_time = now + timedelta(minutes=5)
            ending_items = db.query(Item).filter(
                Item.status == AuctionStatus.ACTIVE,
                Item.end_time > now,
                Item.end_time <= ending_soon_time,
            ).all()

            notification_service = NotificationService(db)
            for item in ending_items:
                try:
                    # 通知卖家
                    await notification_service.create_notification(
                        user_id=item.seller_id,
                        type="auction_ending",
                        title="拍卖即将结束",
                        message=f"您的拍卖品 '{item.title}' 将在5分钟内结束",
                        item_id=item.id,
                    )

                    # 通知当前最高出价者
                    from app.models.bid import Bid
                    top_bid = db.query(Bid).filter(
                        Bid.item_id == item.id,
                        Bid.is_top_bid == True
                    ).first()

                    if top_bid and top_bid.bidder_id != item.seller_id:
                        await notification_service.create_notification(
                            user_id=top_bid.bidder_id,
                            type="auction_ending",
                            title="拍卖即将结束",
                            message=f"您领先的拍卖品 '{item.title}' 将在5分钟内结束",
                            item_id=item.id,
                        )

                    logger.info(f"拍卖即将结束通知: {item.id} - {item.title}")
                except Exception as e:
                    logger.error(f"发送即将结束通知失败 {item.id}: {e}")

            db.commit()
        except Exception as e:
            logger.error(f"检查拍卖失败: {e}")
        finally:
            db.close()


# 全局调度器实例
scheduler = AuctionScheduler()


def start_scheduler():
    """启动调度器"""
    asyncio.create_task(scheduler.start())


def shutdown_scheduler():
    """关闭调度器"""
    asyncio.create_task(scheduler.stop())