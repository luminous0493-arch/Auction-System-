"""
出价相关的Pydantic模型
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime

class BidBase(BaseModel):
    """出价基础模型"""
    amount: float = Field(..., gt=0)

class BidCreate(BidBase):
    """创建出价模型"""
    pass

class BidResponse(BidBase):
    """出价响应模型"""
    model_config = ConfigDict(from_attributes=True)

    id: str
    item_id: str
    bidder_id: str
    is_top_bid: bool
    is_winner: bool
    created_at: datetime
    # 移除循环引用
    # bidder: Optional['UserResponse'] = None
    # item: Optional['ItemResponse'] = None

class BidListResponse(BaseModel):
    """出价列表响应"""
    bids: List[BidResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
    current_top_bid: Optional[BidResponse] = None