"""
通知模型
"""
from sqlalchemy import Column, String, DateTime, Text, Boolean, Enum, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from enum import Enum as PyEnum
from app.database import Base


class NotificationType(str, PyEnum):
    """通知类型枚举"""
    BID_RECEIVED = "bid_received"  # 收到出价
    OUTBID = "outbid"  # 被超过出价
    AUCTION_WON = "auction_won"  # 拍卖获胜
    AUCTION_LOST = "auction_lost"  # 拍卖失败
    AUCTION_STARTED = "auction_started"  # 拍卖开始
    AUCTION_ENDING = "auction_ending"  # 拍卖即将结束
    MESSAGE = "message"  # 新消息


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 外键
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False)
    item_id = Column(String(36), ForeignKey("items.id"), nullable=True)

    # 通知内容
    type = Column(Enum(NotificationType), nullable=False)
    title = Column(String(200), nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)

    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    read_at = Column(DateTime(timezone=True), nullable=True)

    # 额外数据
    metadata_json = Column(Text, nullable=True)  # 存储额外JSON数据

    # 关系
    user = relationship("User", back_populates="notifications")
    item = relationship("Item")

    def __repr__(self):
        return f"<Notification {self.type} for user {self.user_id}>"