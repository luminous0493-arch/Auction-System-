"""
出价相关API
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Bid
from app.models.user import User
from app.schemas.bid import BidCreate, BidResponse, BidListResponse
from app.utils.auth import get_current_active_user
from app.services.bid_service import BidService

router = APIRouter(prefix="/bids", tags=["出价"])


@router.post("/item/{item_id}", response_model=BidResponse)
async def place_bid(
        item_id: str,
        bid_data: BidCreate,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    对拍卖品出价

    - **item_id**: 拍卖品ID
    - **bid_data**: 出价数据
    """
    bid_service = BidService(db)
    bid = await bid_service.place_bid(item_id, current_user.id, bid_data.amount)

    return bid


@router.get("/item/{item_id}/ranking")
async def get_bid_ranking(
        item_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户在拍卖品中的出价排名

    - **item_id**: 拍卖品ID
    """
    bid_service = BidService(db)
    ranking = bid_service.get_bid_ranking(item_id, current_user.id)

    return ranking


@router.get("/user/bids", response_model=List[BidResponse])
async def get_user_bids(
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户的出价记录
    """
    bid_service = BidService(db)
    bids = bid_service.get_user_bids(current_user.id)

    return bids


@router.get("/{bid_id}", response_model=BidResponse)
async def get_bid(
        bid_id: str,
        db: Session = Depends(get_db),
        current_user: User = Depends(get_current_active_user)
):
    """
    获取出价详情

    - **bid_id**: 出价ID
    """
    bid = db.query(Bid).filter(Bid.id == bid_id).first()

    if not bid:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="出价记录不存在"
        )

    # 检查权限：只能查看自己的出价或相关拍卖品的出价
    if (
            bid.bidder_id != current_user.id and
            bid.item.seller_id != current_user.id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权查看此出价记录"
        )

    return bid