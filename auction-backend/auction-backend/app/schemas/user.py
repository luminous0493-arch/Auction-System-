"""
用户相关的Pydantic模型
"""
from pydantic import BaseModel, EmailStr, Field, validator, ConfigDict
from typing import Optional
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    """用户角色"""
    USER = "user"
    ADMIN = "admin"

class UserBase(BaseModel):
    """用户基础模型"""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)

class User(UserBase):
    """用户模型"""
    model_config = ConfigDict(from_attributes=True)

    id: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

class UserCreate(UserBase):
    """创建用户模型"""
    password: str = Field(..., min_length=6)

    @validator('username')
    def username_alphanumeric(cls, v):
        """验证用户名只包含字母和数字"""
        if not v.replace('_', '').replace('-', '').isalnum():
            raise ValueError('用户名只能包含字母、数字、下划线和连字符')
        return v.lower()

class UserUpdate(BaseModel):
    """更新用户模型"""
    email: Optional[EmailStr] = None
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    full_name: Optional[str] = Field(None, min_length=1, max_length=100)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None

class UserLogin(BaseModel):
    """用户登录模型"""
    email: Optional[EmailStr] = None
    username: Optional[str] = None
    password: str

    @validator('email', pre=True, always=True)
    def check_email_or_username(cls, v, values):
        """确保提供了邮箱或用户名"""
        if v is None and values.get('username') is None:
            raise ValueError('必须提供邮箱或用户名')
        return v

class UserResponse(UserBase):
    """用户响应模型"""
    model_config = ConfigDict(from_attributes=True)

    id: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

class Token(BaseModel):
    """令牌模型"""
    access_token: str
    token_type: str
    expires_in: int
    user: UserResponse

class TokenData(BaseModel):
    """令牌数据模型"""
    user_id: Optional[str] = None
    username: Optional[str] = None