"""
WebSocket连接管理器 - 优化版本
"""
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, List, Set, Any, Optional, Tuple
import json
import asyncio
from datetime import datetime
import time


class ConnectionManager:
    """WebSocket连接管理器"""

    def __init__(self):
        # 拍卖品ID到连接列表的映射
        self.active_connections: Dict[str, List[WebSocket]] = {}
        # 用户ID到连接的映射
        self.user_connections: Dict[str, WebSocket] = {}
        # 连接到拍卖品ID的映射
        self.connection_to_items: Dict[WebSocket, Set[str]] = {}
        # 拍卖品实时状态
        self.auction_status: Dict[str, Dict[str, Any]] = {}
        # 在线用户计数
        self.online_users: Dict[str, Set[str]] = {}  # item_id -> set(user_ids)

    async def connect(self, websocket: WebSocket, item_id: str, user_id: Optional[str] = None):
        """连接WebSocket"""
        await websocket.accept()

        # 添加到拍卖品连接列表
        if item_id not in self.active_connections:
            self.active_connections[item_id] = []
        self.active_connections[item_id].append(websocket)

        # 记录连接到拍卖品的映射
        if websocket not in self.connection_to_items:
            self.connection_to_items[websocket] = set()
        self.connection_to_items[websocket].add(item_id)

        # 记录用户连接
        if user_id:
            self.user_connections[user_id] = websocket

            # 添加到在线用户列表
            if item_id not in self.online_users:
                self.online_users[item_id] = set()
            self.online_users[item_id].add(user_id)

            # 广播用户加入
            await self.broadcast_user_count(item_id)

        print(f"新的WebSocket连接: item={item_id}, user={user_id}")

    def disconnect(self, websocket: WebSocket):
        """断开WebSocket连接"""
        # 从所有拍卖品连接列表中移除
        if websocket in self.connection_to_items:
            for item_id in self.connection_to_items[websocket]:
                if item_id in self.active_connections:
                    self.active_connections[item_id].remove(websocket)
                    if not self.active_connections[item_id]:
                        del self.active_connections[item_id]

                # 从在线用户中移除
                if item_id in self.online_users:
                    # 找到对应的用户ID
                    user_id_to_remove = None
                    for user_id, conn in self.user_connections.items():
                        if conn == websocket:
                            user_id_to_remove = user_id
                            break
                    if user_id_to_remove:
                        self.online_users[item_id].discard(user_id_to_remove)
                        if not self.online_users[item_id]:
                            del self.online_users[item_id]

            del self.connection_to_items[websocket]

        # 从用户连接映射中移除
        user_id_to_remove = None
        for user_id, conn in self.user_connections.items():
            if conn == websocket:
                user_id_to_remove = user_id
                break
        if user_id_to_remove:
            del self.user_connections[user_id_to_remove]

        print(f"WebSocket连接断开")

    async def broadcast_to_item(self, item_id: str, message: Dict[str, Any]):
        """向特定拍卖品的所有连接广播消息"""
        if item_id not in self.active_connections:
            return

        disconnected = []
        for connection in self.active_connections[item_id]:
            try:
                await connection.send_json(message)
            except:
                disconnected.append(connection)

        # 清理断开连接的客户端
        for connection in disconnected:
            self.disconnect(connection)

    async def broadcast_new_bid(self, item_id: str, bid_data: Dict[str, Any]):
        """广播新的出价"""
        message = {
            "type": "new_bid",
            "data": {
                **bid_data,
                "item_id": item_id,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        await self.broadcast_to_item(item_id, message)

    async def broadcast_price_update(self, item_id: str, current_price: float, top_bidder: Optional[str] = None):
        """广播价格更新"""
        message = {
            "type": "price_update",
            "data": {
                "item_id": item_id,
                "current_price": current_price,
                "top_bidder": top_bidder,
                "online_count": len(self.online_users.get(item_id, set())),
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        await self.broadcast_to_item(item_id, message)

    async def broadcast_auction_started(self, item_id: str, item_title: str):
        """广播拍卖开始"""
        message = {
            "type": "auction_started",
            "data": {
                "item_id": item_id,
                "item_title": item_title,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        await self.broadcast_to_item(item_id, message)

    async def broadcast_auction_ended(self, item_id: str, winner_id: Optional[str] = None,
                                      winner_name: Optional[str] = None, final_price: Optional[float] = None):
        """广播拍卖结束"""
        message = {
            "type": "auction_ended",
            "data": {
                "item_id": item_id,
                "winner_id": winner_id,
                "winner_name": winner_name,
                "final_price": final_price,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        await self.broadcast_to_item(item_id, message)

    async def broadcast_user_count(self, item_id: str):
        """广播在线用户数更新"""
        online_count = len(self.online_users.get(item_id, set()))
        message = {
            "type": "user_count_update",
            "data": {
                "item_id": item_id,
                "online_count": online_count,
                "timestamp": datetime.utcnow().isoformat()
            }
        }
        await self.broadcast_to_item(item_id, message)

    async def send_to_user(self, user_id: str, message: Dict[str, Any]):
        """向特定用户发送消息"""
        if user_id not in self.user_connections:
            return

        try:
            await self.user_connections[user_id].send_json(message)
        except:
            # 如果发送失败，移除连接
            self.disconnect(self.user_connections[user_id])

    async def subscribe_to_item(self, websocket: WebSocket, item_id: str, user_id: Optional[str] = None):
        """订阅拍卖品更新"""
        if item_id not in self.active_connections:
            self.active_connections[item_id] = []

        if websocket not in self.active_connections[item_id]:
            self.active_connections[item_id].append(websocket)

        if websocket not in self.connection_to_items:
            self.connection_to_items[websocket] = set()
        self.connection_to_items[websocket].add(item_id)

        # 添加用户到在线列表
        if user_id:
            if item_id not in self.online_users:
                self.online_users[item_id] = set()
            self.online_users[item_id].add(user_id)
            self.user_connections[user_id] = websocket

            # 广播用户数更新
            await self.broadcast_user_count(item_id)

        # 发送确认消息
        await websocket.send_json({
            "type": "subscribe_success",
            "data": {
                "item_id": item_id,
                "message": "订阅成功",
                "online_count": len(self.online_users.get(item_id, set()))
            }
        })

    async def unsubscribe_from_item(self, websocket: WebSocket, item_id: str, user_id: Optional[str] = None):
        """取消订阅拍卖品更新"""
        if item_id in self.active_connections and websocket in self.active_connections[item_id]:
            self.active_connections[item_id].remove(websocket)
            if not self.active_connections[item_id]:
                del self.active_connections[item_id]

        if websocket in self.connection_to_items and item_id in self.connection_to_items[websocket]:
            self.connection_to_items[websocket].remove(item_id)
            if not self.connection_to_items[websocket]:
                del self.connection_to_items[websocket]

        # 从在线用户中移除
        if user_id and item_id in self.online_users:
            self.online_users[item_id].discard(user_id)
            if not self.online_users[item_id]:
                del self.online_users[item_id]

            # 广播用户数更新
            await self.broadcast_user_count(item_id)

    def get_connection_count(self, item_id: str) -> int:
        """获取拍卖品的连接数"""
        if item_id not in self.active_connections:
            return 0
        return len(self.active_connections[item_id])

    def get_online_users(self, item_id: str) -> Set[str]:
        """获取拍卖品的在线用户"""
        return self.online_users.get(item_id, set())

    def get_online_count(self, item_id: str) -> int:
        """获取拍卖品的在线用户数"""
        return len(self.online_users.get(item_id, set()))

    def update_auction_status(self, item_id: str, status_data: Dict[str, Any]):
        """更新拍卖品状态"""
        self.auction_status[item_id] = {
            **status_data,
            "last_update": datetime.utcnow().isoformat()
        }

    def get_auction_status(self, item_id: str) -> Optional[Dict[str, Any]]:
        """获取拍卖品状态"""
        return self.auction_status.get(item_id)


# 全局连接管理器实例
manager = ConnectionManager()