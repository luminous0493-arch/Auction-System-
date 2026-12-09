"""
WebSocket API
"""
import json
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.utils.websocket_manager import manager
from app.utils.auth import get_current_user_optional

router = APIRouter()

@router.websocket("/auction/{item_id}")
async def auction_websocket(
    websocket: WebSocket,
    item_id: str,
    token: Optional[str] = Query(None)
):
    """
    拍卖实时通信WebSocket

    - **item_id**: 拍卖品ID
    - **token**: 访问令牌（可选）
    """
    # 移除db参数，手动创建数据库会话
    db = None
    try:
        db = next(get_db())

        # 验证用户
        user = None
        if token:
            from app.services.user_service import UserService
            user_service = UserService(db)
            user = user_service.get_current_user_from_token(token)

        # 建立连接
        await manager.connect(websocket, item_id, user.id if user else None)

        try:
            while True:
                # 接收消息
                data = await websocket.receive_text()
                message = json.loads(data)

                # 处理不同类型的消息
                message_type = message.get("type")

                if message_type == "PING":
                    # 心跳检测
                    await websocket.send_json({"type": "PONG", "data": {"timestamp": datetime.utcnow().isoformat()}})

                elif message_type == "SUBSCRIBE":
                    # 订阅拍卖品更新
                    await manager.subscribe_to_item(websocket, item_id)

                elif message_type == "UNSUBSCRIBE":
                    # 取消订阅
                    await manager.unsubscribe_from_item(websocket, item_id)

                elif message_type == "GET_INFO":
                    # 获取拍卖品信息
                    from app.services.auction_service import AuctionService
                    auction_service = AuctionService(db)
                    item = auction_service.get_item(item_id)

                    if item:
                        await websocket.send_json({
                            "type": "ITEM_INFO",
                            "data": {
                                "item_id": item.get("id"),  # 改为 .get() 方法
                                "title": item.get("title"),
                                "current_price": item.get("current_price"),
                                "status": item.get("status"),
                                "start_time": item.get("start_time"),
                                "end_time": item.get("end_time"),
                                "bid_count": item.get("bid_count"),
                                "time_remaining": item.get("time_remaining"),
                                # 添加其他需要的字段
                                "description": item.get("description"),
                                "category": item.get("category"),
                                "condition": item.get("condition"),
                                "start_price": item.get("start_price"),
                                "reserve_price": item.get("reserve_price"),
                                "buy_now_price": item.get("buy_now_price"),
                                "seller_id": item.get("seller_id"),
                                "winner_id": item.get("winner_id"),
                                "images": item.get("images", []),
                                "seller": item.get("seller"),
                                "winner": item.get("winner"),
                            }
                        })

                elif message_type == "GET_BIDS":
                    # 获取出价记录
                    from app.services.bid_service import BidService
                    bid_service = BidService(db)
                    result = bid_service.get_item_bids(item_id, page=1, page_size=10)

                    await websocket.send_json({
                        "type": "BID_HISTORY",
                        "data": {
                            "bids": [
                                {
                                    "bidder_id": bid.bidder_id,
                                    "bidder_name": bid.bidder.username if bid.bidder else "匿名",
                                    "amount": bid.amount,
                                    "timestamp": bid.created_at.isoformat(),
                                    "is_top_bid": bid.is_top_bid,
                                }
                                for bid in result["bids"]
                            ],
                            "current_top_bid": {
                                "amount": result["current_top_bid"].amount if result["current_top_bid"] else None,
                                "bidder_id": result["current_top_bid"].bidder_id if result["current_top_bid"] else None,
                            } if result["current_top_bid"] else None,
                        }
                    })

                else:
                    # 未知消息类型
                    await websocket.send_json({
                        "type": "ERROR",
                        "data": {"message": f"未知消息类型: {message_type}"}
                    })

        except WebSocketDisconnect:
            # 连接断开
            manager.disconnect(websocket)
        except json.JSONDecodeError:
            # JSON解析错误
            await websocket.send_json({
                "type": "ERROR",
                "data": {"message": "无效的JSON格式"}
            })
        except Exception as e:
            # 其他错误
            await websocket.send_json({
                "type": "ERROR",
                "data": {"message": f"服务器错误: {str(e)}"}
            })
            manager.disconnect(websocket)
    finally:
        # 确保数据库会话关闭
        if db:
            db.close()


@router.websocket("/notifications")
async def notifications_websocket(
    websocket: WebSocket,
    token: str = Query(...)
):
    """
    通知实时通信WebSocket

    - **token**: 访问令牌（必需）
    """
    # 移除db参数，手动创建数据库会话
    db = None
    try:
        db = next(get_db())

        # 验证用户
        from app.services.user_service import UserService
        user_service = UserService(db)
        user = user_service.get_current_user_from_token(token)

        if not user:
            await websocket.close(code=1008, reason="未授权")
            return

        # 建立连接
        await manager.connect(websocket, "notifications", user.id)

        try:
            while True:
                # 接收消息
                data = await websocket.receive_text()
                message = json.loads(data)

                # 处理消息
                message_type = message.get("type")

                if message_type == "PING":
                    # 心跳检测
                    await websocket.send_json({"type": "PONG"})

                elif message_type == "GET_NOTIFICATIONS":
                    # 获取通知
                    from app.services.notification_service import NotificationService
                    notification_service = NotificationService(db)
                    result = notification_service.get_user_notifications(user.id, unread_only=False, page=1, page_size=20)

                    await websocket.send_json({
                        "type": "NOTIFICATIONS",
                        "data": {
                            "notifications": [
                                {
                                    "id": notification.id,
                                    "type": notification.type,
                                    "title": notification.title,
                                    "message": notification.message,
                                    "item_id": notification.item_id,
                                    "is_read": notification.is_read,
                                    "timestamp": notification.created_at.isoformat(),
                                }
                                for notification in result["notifications"]
                            ],
                            "unread_count": result["unread_count"],
                        }
                    })

                elif message_type == "MARK_AS_READ":
                    # 标记通知为已读
                    notification_id = message.get("data", {}).get("notification_id")
                    if notification_id:
                        from app.services.notification_service import NotificationService
                        notification_service = NotificationService(db)
                        notification_service.mark_as_read(notification_id, user.id)

                        await websocket.send_json({
                            "type": "MARKED_AS_READ",
                            "data": {"notification_id": notification_id}
                        })

        except WebSocketDisconnect:
            manager.disconnect(websocket)
        except Exception as e:
            manager.disconnect(websocket)
    finally:
        # 确保数据库会话关闭
        if db:
            db.close()