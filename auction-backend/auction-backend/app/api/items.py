"""
拍卖品相关API
"""
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.api.uploads import router
from app.database import get_db
from app.models.user import User
from app.models.item import AuctionStatus, Item, ItemImage
from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse, ItemListResponse
from app.schemas.bid import BidListResponse
from app.utils.auth import get_current_active_user, get_current_user_optional
from app.services.auction_service import AuctionService
from app.services.bid_service import BidService

# 添加图片上传API
from fastapi import UploadFile, File
import shutil
import os


@router.post("/upload-image")
async def upload_image(
        image: UploadFile = File(...),
        current_user: User = Depends(get_current_active_user)
):
    """上传图片"""
    # 创建上传目录
    upload_dir = "uploads/images"
    os.makedirs(upload_dir, exist_ok=True)

    # 生成唯一文件名
    file_extension = image.filename.split('.')[-1]
    filename = f"{uuid.uuid4()}.{file_extension}"
    file_path = os.path.join(upload_dir, filename)

    # 保存文件
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(image.file, buffer)

    # 返回访问URL
    image_url = f"/uploads/images/{filename}"

    return {"url": image_url}
router = APIRouter(prefix="/items", tags=["拍卖品"])


@router.post("/", response_model=ItemResponse)
async def create_item(
    item_data: ItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建拍卖品

    - **item_data**: 拍卖品数据
    """
    auction_service = AuctionService(db)
    item = auction_service.create_item(item_data, current_user.id)

    return item


@router.get("/", response_model=ItemListResponse)
async def list_items(
    status: Optional[str] = Query(None, description="拍卖状态"),
    category: Optional[str] = Query(None, description="商品类别"),
    seller_id: Optional[str] = Query(None, description="卖家ID"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """
    获取拍卖品列表

    - **status**: 拍卖状态
    - **category**: 商品类别
    - **seller_id**: 卖家ID
    - **search**: 搜索关键词
    - **page**: 页码
    - **page_size**: 每页数量
    """
    auction_service = AuctionService(db)
    result = auction_service.list_items(status, category, seller_id, search, page, page_size)

    return ItemListResponse(**result)


@router.get("/{item_id}", response_model=ItemResponse)
async def get_item(
    item_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """
    获取拍卖品详情

    - **item_id**: 拍卖品ID
    """
    auction_service = AuctionService(db)
    item = auction_service.get_item(item_id)

    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="拍卖品不存在"
        )

    return item

    # 如果是对象，需要转换为字典
    from app.schemas.item import ItemResponse
    return ItemResponse.model_validate(item)


@router.put("/{item_id}", response_model=ItemResponse)
async def update_item(
    item_id: str,
    item_data: ItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新拍卖品

    - **item_id**: 拍卖品ID
    - **item_data**: 更新数据
    """
    auction_service = AuctionService(db)
    item = auction_service.update_item(item_id, item_data, current_user.id)

    return item


@router.delete("/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除拍卖品

    - **item_id**: 拍卖品ID
    """
    auction_service = AuctionService(db)
    success = auction_service.delete_item(item_id, current_user.id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="删除失败"
        )

    return None


@router.get("/{item_id}/bids", response_model=BidListResponse)
async def get_item_bids(
    item_id: str,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    db: Session = Depends(get_db)
):
    """
    获取拍卖品的出价记录

    - **item_id**: 拍卖品ID
    - **page**: 页码
    - **page_size**: 每页数量
    """
    bid_service = BidService(db)
    result = bid_service.get_item_bids(item_id, page, page_size)

    return BidListResponse(**result)


@router.get("/user/items", response_model=List[ItemResponse])
async def get_user_items(
    include_ended: bool = Query(False, description="是否包含已结束的拍卖"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户的拍卖品

    - **include_ended**: 是否包含已结束的拍卖
    """
    auction_service = AuctionService(db)
    items = auction_service.get_user_items(current_user.id, include_ended)

    # 转换数据
    items_data = []
    for item in items:
        if isinstance(item, dict):
            items_data.append(ItemResponse(**item))
        else:
            # 如果是对象，转换为字典
            item_dict = {
                "id": str(item.id),
                "title": item.title,
                "description": item.description,
                "category": item.category,
                "condition": item.condition,
                "start_price": float(item.start_price),
                "current_price": float(item.current_price),
                "reserve_price": float(item.reserve_price) if item.reserve_price else None,
                "buy_now_price": float(item.buy_now_price) if item.buy_now_price else None,
                "start_time": item.start_time,
                "end_time": item.end_time,
                "status": item.status.value,
                "seller_id": str(item.seller_id),
                "winner_id": str(item.winner_id) if item.winner_id else None,
                "created_at": item.created_at,
                "images": [img.image_url for img in item.images] if hasattr(item, 'images') else [],
                "bid_count": len(item.bids) if hasattr(item, 'bids') else 0,
            }
            items_data.append(ItemResponse(**item_dict))

    return items_data


@router.get("/user/bids", response_model=List[ItemResponse])
async def get_user_bid_items(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户出价的拍卖品
    """
    auction_service = AuctionService(db)
    items = auction_service.get_user_bids(current_user.id)

    # 转换数据
    items_data = []
    for item in items:
        if isinstance(item, dict):
            items_data.append(ItemResponse(**item))
        else:
            # 如果是对象，转换为字典
            item_dict = {
                "id": str(item.id),
                "title": item.title,
                "description": item.description,
                "category": item.category,
                "condition": item.condition,
                "start_price": float(item.start_price),
                "current_price": float(item.current_price),
                "reserve_price": float(item.reserve_price) if item.reserve_price else None,
                "buy_now_price": float(item.buy_now_price) if item.buy_now_price else None,
                "start_time": item.start_time,
                "end_time": item.end_time,
                "status": item.status.value,
                "seller_id": str(item.seller_id),
                "winner_id": str(item.winner_id) if item.winner_id else None,
                "created_at": item.created_at,
                "images": [img.image_url for img in item.images] if hasattr(item, 'images') else [],
                "bid_count": len(item.bids) if hasattr(item, 'bids') else 0,
            }
            items_data.append(ItemResponse(**item_dict))

    return items_data


# 添加一个测试端点
@router.get("/test/simple")
async def test_simple_items(db: Session = Depends(get_db)):
    """
    简单测试端点
    """
    items = db.query(Item).limit(5).all()

    results = []
    for item in items:
        # 查询图片
        images = db.query(ItemImage).filter(ItemImage.item_id == item.id).all()
        image_urls = [img.image_url for img in images]

        results.append({
            "id": str(item.id),
            "title": item.title,
            "images": image_urls,
            "image_count": len(image_urls),
        })

    return results