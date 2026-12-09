"""
通知相关的Pydantic模型
"""
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Any
from datetime import datetime
from app.models.notification import NotificationType

class NotificationBase(BaseModel):
    """通知基础模型"""
    type: NotificationType
    title: str = Field(..., min_length=1, max_length=200)
    message: str = Field(..., min_length=1)

class NotificationCreate(NotificationBase):
    """创建通知模型"""
    item_id: Optional[str] = None
    metadata: Optional[dict] = None

class NotificationResponse(NotificationBase):
    """通知响应模型"""
    model_config = ConfigDict(from_attributes=True)

    id: str
    user_id: str
    item_id: Optional[str] = None
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime] = None
    metadata: Optional[dict] = None
    # 移除循环引用
    # item: Optional['ItemResponse'] = None