"""
出价模型
"""
from sqlalchemy import Column, String, DateTime, Float, Boolean, ForeignKey, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class Bid(Base):
    __tablename__ = "bids"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # 外键
    item_id = Column(String(36), ForeignKey("items.id"), nullable=False)
    bidder_id = Column(String(36), ForeignKey("users.id"), nullable=False)

    # 出价信息
    amount = Column(Float, nullable=False)
    is_top_bid = Column(Boolean, default=False)
    is_winner = Column(Boolean, default=False)

    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # 关系
    item = relationship("Item", back_populates="bids")
    bidder = relationship("User", back_populates="bids")

    # 索引
    __table_args__ = (
        Index('idx_bid_item', 'item_id'),
        Index('idx_bid_bidder', 'bidder_id'),
        Index('idx_bid_item_top', 'item_id', 'is_top_bid'),
        Index('idx_bid_item_amount', 'item_id', 'amount'),
    )

    def __repr__(self):
        return f"<Bid {self.amount} on item {self.item_id} by {self.bidder_id}>"