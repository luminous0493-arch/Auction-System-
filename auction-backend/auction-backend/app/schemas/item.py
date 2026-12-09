"""
拍卖品相关的Pydantic模型
"""
from pydantic import BaseModel, Field, validator, ConfigDict
from typing import Optional, List
from datetime import datetime
from enum import Enum

class AuctionStatus(str, Enum):
    """拍卖状态枚举"""
    PENDING = "pending"
    ACTIVE = "active"
    ENDED = "ended"
    CANCELLED = "cancelled"

class Condition(str, Enum):
    """商品新旧程度"""
    NEW = "全新"
    LIKE_NEW = "几乎全新"
    GOOD = "良好"
    FAIR = "一般"
    POOR = "较差"

class ItemBase(BaseModel):
    """拍卖品基础模型"""
    title: str = Field(..., min_length=3, max_length=200)
    description: str = Field(..., min_length=10)
    category: str = Field(..., min_length=2, max_length=100)
    condition: Condition = Condition.GOOD
    start_price: float = Field(..., gt=0)
    reserve_price: Optional[float] = Field(None, gt=0)
    buy_now_price: Optional[float] = Field(None, gt=0)
    start_time: datetime
    end_time: datetime

class ItemCreate(ItemBase):
    """创建拍卖品模型"""
    images: List[str] = []  # 图片URL列表

    @validator('end_time')
    def validate_end_time(cls, v, values):
        """验证结束时间"""
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('结束时间必须晚于开始时间')
        return v

    @validator('reserve_price')
    def validate_reserve_price(cls, v, values):
        """验证保留价"""
        if v is not None and 'start_price' in values and v < values['start_price']:
            raise ValueError('保留价不能低于起拍价')
        return v

    @validator('buy_now_price')
    def validate_buy_now_price(cls, v, values):
        """验证一口价"""
        if v is not None:
            if 'start_price' in values and v <= values['start_price']:
                raise ValueError('一口价必须高于起拍价')
            if 'reserve_price' in values and values['reserve_price'] and v < values['reserve_price']:
                raise ValueError('一口价不能低于保留价')
        return v

class ItemUpdate(BaseModel):
    """更新拍卖品模型（仅在拍卖开始前可更新）"""
    title: Optional[str] = Field(None, min_length=3, max_length=200)
    description: Optional[str] = Field(None, min_length=10)
    category: Optional[str] = Field(None, min_length=2, max_length=100)
    condition: Optional[Condition] = None
    start_price: Optional[float] = Field(None, gt=0)
    reserve_price: Optional[float] = Field(None, gt=0)
    buy_now_price: Optional[float] = Field(None, gt=0)
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

class ItemResponse(ItemBase):
    """拍卖品响应模型"""
    model_config = ConfigDict(from_attributes=True)

    id: str
    current_price: float
    status: AuctionStatus
    seller_id: str
    winner_id: Optional[str] = None
    created_at: datetime
    images: List[str] = []  # 图片URL列表
    time_remaining: Optional[float] = None  # 剩余时间（秒）
    bid_count: int = 0  # 出价次数

class ItemListResponse(BaseModel):
    """拍卖品列表响应"""
    items: List[ItemResponse]
    total: int
    page: int
    page_size: int
    total_pages: int

class ItemImageCreate(BaseModel):
    """创建拍卖品图片模型"""
    image_url: str
    is_primary: bool = False
    order: int = 0

class ItemImageResponse(ItemImageCreate):
    """拍卖品图片响应模型"""
    model_config = ConfigDict(from_attributes=True)

    id: str
    item_id: str
    created_at: datetime