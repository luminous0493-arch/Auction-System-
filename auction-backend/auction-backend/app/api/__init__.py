"""
API路由模块
"""
from app.api import auth, users, items, bids, websocket, uploads

__all__ = [
    "auth",
    "users",
    "items",
    "bids",
    "websocket",
    "uploads",
]