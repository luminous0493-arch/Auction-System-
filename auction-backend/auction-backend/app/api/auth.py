"""
认证相关API
"""
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.user import UserCreate, UserResponse, Token, UserLogin
from app.services.user_service import UserService
from app.utils.auth import create_access_token, authenticate_user, get_current_user, get_current_active_user
from app.config import settings
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, Token, UserLogin
router = APIRouter(tags=["认证"])


@router.post("/register", response_model=Token)
async def register(
        user_data: UserCreate,
        db: Session = Depends(get_db)
):
    """
    用户注册

    - **email**: 用户邮箱
    - **username**: 用户名
    - **password**: 密码
    - **full_name**: 用户全名（可选）
    """
    user_service = UserService(db)

    # 创建用户
    user = user_service.create_user(user_data)

    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id},
        expires_delta=access_token_expires
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user)
    )


@router.post("/login", response_model=Token)
async def login(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
):
    """
    用户登录

    - **username**: 邮箱或用户名
    - **password**: 密码
    """
    # 尝试通过邮箱或用户名查找用户
    user_service = UserService(db)

    # 检查是邮箱还是用户名
    if "@" in form_data.username:
        user = user_service.get_user_by_email(form_data.username)
    else:
        user = user_service.get_user_by_username(form_data.username)

    if not user or not user_service.authenticate_user(
            UserLogin(
                email=user.email if "@" in form_data.username else None,
                username=form_data.username if "@" not in form_data.username else None,
                password=form_data.password
            )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="邮箱/用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户未激活"
        )

    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id},
        expires_delta=access_token_expires
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user)
    )


@router.post("/refresh", response_model=Token)
async def refresh_token(
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    """
    刷新访问令牌

    需要有效的访问令牌
    """
    user_service = UserService(db)
    user = user_service.get_user_by_id(current_user.id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在"
        )

    # 创建新的访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id},
        expires_delta=access_token_expires
    )

    return Token(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=UserResponse.model_validate(user)
    )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_active_user)):
    """
    获取当前用户信息

    需要有效的访问令牌
    """
    return current_user