"""
拍卖品模型
"""
from sqlalchemy import Column, String, DateTime, Float, Text, Enum, ForeignKey, Integer, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum
from app.database import Base

class AuctionStatus(str, PyEnum):
    """拍卖状态枚举"""
    PENDING = "pending"      # 待开始
    ACTIVE = "active"        # 进行中
    ENDED = "ended"          # 已结束
    CANCELLED = "cancelled"  # 已取消

class Item(Base):
    __tablename__ = "items"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=False, default="其他")
    condition = Column(String(50), nullable=False, default="良好")  # 新旧程度

    # 价格相关
    start_price = Column(Float, nullable=False)
    current_price = Column(Float, default=0.0)
    reserve_price = Column(Float, nullable=True)  # 保留价
    buy_now_price = Column(Float, nullable=True)  # 一口价

    # 时间相关
    start_time = Column(DateTime(timezone=True), nullable=False)
    end_time = Column(DateTime(timezone=True), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 状态
    status = Column(Enum(AuctionStatus), default=AuctionStatus.PENDING)

    # 外键
    seller_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    winner_id = Column(String(36), ForeignKey("users.id"), nullable=True)

    # 关系 - 明确指定外键
    seller = relationship("User", back_populates="items", foreign_keys=[seller_id])
    winner = relationship("User", foreign_keys=[winner_id])
    bids = relationship("Bid", back_populates="item", cascade="all, delete-orphan")
    images = relationship("ItemImage", back_populates="item", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Item {self.title} ({self.status})>"

    @property
    def is_active(self):
        """检查拍卖是否进行中"""
        from datetime import datetime
        import pytz

        now = datetime.now(pytz.UTC)
        return (
            self.status == AuctionStatus.ACTIVE and
            self.start_time <= now <= self.end_time
        )

    @property
    def time_remaining(self):
        """获取剩余时间（秒）"""
        from datetime import datetime
        from dateutil import parser

        now = datetime.utcnow()

        # 确保start_time和end_time是datetime对象
        start_time = self.start_time
        end_time = self.end_time

        if start_time and end_time:
            # 如果时间有偏移信息，转换为naive UTC时间
            if start_time.tzinfo is not None:
                start_time = start_time.replace(tzinfo=None)
            if end_time.tzinfo is not None:
                end_time = end_time.replace(tzinfo=None)

            if now < start_time:
                return (start_time - now).total_seconds()
            elif now < end_time:
                return (end_time - now).total_seconds()

        return 0
class ItemImage(Base):
    __tablename__ = "item_images"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    item_id = Column(String(36), ForeignKey("items.id"), nullable=False)
    image_url = Column(String(500), nullable=False)
    is_primary = Column(Boolean, default=False)
    order = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    item = relationship("Item", back_populates="images")

    def __repr__(self):
        return f"<ItemImage {self.id} for item {self.item_id}>"