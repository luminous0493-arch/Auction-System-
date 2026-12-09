"""
用户服务
"""
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from jose import JWTError, jwt

from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserLogin, TokenData
from app.utils.auth import verify_password, get_password_hash, create_access_token
from app.config import settings


class UserService:
    """用户服务类"""

    def __init__(self, db: Session):
        self.db = db

    def get_user_by_id(self, user_id: str) -> Optional[User]:
        """通过ID获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, email: str) -> Optional[User]:
        """通过邮箱获取用户"""
        return self.db.query(User).filter(User.email == email).first()

    def get_user_by_username(self, username: str) -> Optional[User]:
        """通过用户名获取用户"""
        return self.db.query(User).filter(User.username == username).first()

    def create_user(self, user_data: UserCreate) -> User:
        """创建新用户"""
        # 检查邮箱是否已存在
        if self.get_user_by_email(user_data.email):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被注册"
            )

        # 检查用户名是否已存在
        if self.get_user_by_username(user_data.username):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="用户名已被使用"
            )

        # 创建用户
        db_user = User(
            email=user_data.email,
            username=user_data.username,
            full_name=user_data.full_name,
            hashed_password=get_password_hash(user_data.password),
        )

        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)

        return db_user

    def update_user(self, user_id: str, user_data: UserUpdate) -> User:
        """更新用户信息"""
        db_user = self.get_user_by_id(user_id)
        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )

        # 更新字段
        update_data = user_data.dict(exclude_unset=True)

        # 如果更新邮箱，检查是否重复
        if 'email' in update_data and update_data['email'] != db_user.email:
            if self.get_user_by_email(update_data['email']):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="邮箱已被使用"
                )

        # 如果更新用户名，检查是否重复
        if 'username' in update_data and update_data['username'] != db_user.username:
            if self.get_user_by_username(update_data['username']):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="用户名已被使用"
                )

        # 更新用户
        for field, value in update_data.items():
            setattr(db_user, field, value)

        self.db.commit()
        self.db.refresh(db_user)

        return db_user

    def authenticate_user(self, login_data: UserLogin) -> Optional[User]:
        """用户认证"""
        # 通过邮箱或用户名查找用户
        if login_data.email:
            user = self.get_user_by_email(login_data.email)
        elif login_data.username:
            user = self.get_user_by_username(login_data.username)
        else:
            return None

        if not user:
            return None

        if not verify_password(login_data.password, user.hashed_password):
            return None

        return user

    def get_current_user_from_token(self, token: str) -> Optional[User]:
        """从令牌获取当前用户"""
        try:
            payload = jwt.decode(
                token,
                settings.SECRET_KEY,
                algorithms=[settings.ALGORITHM]
            )
            user_id: str = payload.get("sub")
            if user_id is None:
                return None
            token_data = TokenData(user_id=user_id)
        except JWTError:
            return None

        return self.get_user_by_id(token_data.user_id)

    def change_password(self, user_id: str, old_password: str, new_password: str) -> bool:
        """修改密码"""
        user = self.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="用户不存在"
            )

        # 验证旧密码
        if not verify_password(old_password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="旧密码不正确"
            )

        # 更新密码
        user.hashed_password = get_password_hash(new_password)
        self.db.commit()

        return True