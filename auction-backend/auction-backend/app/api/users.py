"""
用户相关API
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserUpdate, UserResponse
from app.utils.auth import get_current_active_user
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["用户"])


@router.get("/", response_model=List[UserResponse])
async def list_users(
        skip: int = 0,
        limit: int = 100,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    获取用户列表（需要管理员权限）

    - **skip**: 跳过记录数
    - **limit**: 返回记录数
    """
    # 这里可以添加管理员权限检查
    user_service = UserService(db)
    users = db.query(User).offset(skip).limit(limit).all()
    return users


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
        user_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    获取用户信息

    - **user_id**: 用户ID
    """
    user_service = UserService(db)
    user = user_service.get_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
        user_id: str,
        user_data: UserUpdate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    更新用户信息

    - **user_id**: 用户ID
    - **user_data**: 更新数据
    """
    # 检查权限：只能更新自己的信息
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权更新其他用户信息"
        )

    user_service = UserService(db)
    updated_user = user_service.update_user(user_id, user_data)

    return updated_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
        user_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    删除用户

    - **user_id**: 用户ID
    """
    # 检查权限：只能删除自己的账户
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权删除其他用户"
        )

    user_service = UserService(db)
    user = user_service.get_user_by_id(user_id)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )

    # 软删除：禁用用户
    user.is_active = False
    db.commit()

    return None


@router.post("/{user_id}/change-password")
async def change_password(
        user_id: str,
        old_password: str,
        new_password: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    修改密码

    - **user_id**: 用户ID
    - **old_password**: 旧密码
    - **new_password**: 新密码
    """
    # 检查权限：只能修改自己的密码
    if current_user.id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改其他用户密码"
        )

    user_service = UserService(db)
    success = user_service.change_password(user_id, old_password, new_password)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="修改密码失败"
        )

    return {"message": "密码修改成功"}