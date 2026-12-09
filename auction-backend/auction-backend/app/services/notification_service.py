"""
通知服务
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime

from app.models.notification import Notification, NotificationType
from app.utils.websocket_manager import manager


class NotificationService:
    """通知服务类"""

    def __init__(self, db: Session):
        self.db = db

    async def create_notification(
            self,
            user_id: str,
            type: str,
            title: str,
            message: str,
            item_id: Optional[str] = None,
            metadata: Optional[Dict] = None,
    ) -> Notification:
        """创建通知"""
        db_notification = Notification(
            user_id=user_id,
            item_id=item_id,
            type=NotificationType(type),
            title=title,
            message=message,
            metadata_json=str(metadata) if metadata else None,
        )

        self.db.add(db_notification)
        self.db.commit()
        self.db.refresh(db_notification)

        # 实时推送通知
        await manager.send_to_user(
            user_id,
            {
                "type": "NEW_NOTIFICATION",
                "data": {
                    "id": db_notification.id,
                    "type": type,
                    "title": title,
                    "message": message,
                    "item_id": item_id,
                    "timestamp": db_notification.created_at.isoformat(),
                }
            }
        )

        return db_notification

    def get_user_notifications(
            self,
            user_id: str,
            unread_only: bool = False,
            page: int = 1,
            page_size: int = 20,
    ) -> Dict[str, Any]:
        """获取用户通知"""
        query = self.db.query(Notification).filter(
            Notification.user_id == user_id
        ).order_by(
            desc(Notification.created_at)
        )

        if unread_only:
            query = query.filter(Notification.is_read == False)

        total = query.count()
        notifications = query.offset((page - 1) * page_size).limit(page_size).all()

        return {
            "notifications": notifications,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size,
            "unread_count": self.get_unread_count(user_id),
        }

    def get_unread_count(self, user_id: str) -> int:
        """获取未读通知数量"""
        return self.db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False,
        ).count()

    def mark_as_read(self, notification_id: str, user_id: str) -> bool:
        """标记通知为已读"""
        notification = self.db.query(Notification).filter(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        ).first()

        if not notification:
            return False

        notification.is_read = True
        notification.read_at = datetime.utcnow()

        self.db.commit()
        return True

    def mark_all_as_read(self, user_id: str) -> int:
        """标记所有通知为已读"""
        result = self.db.query(Notification).filter(
            Notification.user_id == user_id,
            Notification.is_read == False,
        ).update({
            "is_read": True,
            "read_at": datetime.utcnow(),
        })

        self.db.commit()
        return result

    def delete_notification(self, notification_id: str, user_id: str) -> bool:
        """删除通知"""
        notification = self.db.query(Notification).filter(
            Notification.id == notification_id,
            Notification.user_id == user_id,
        ).first()

        if not notification:
            return False

        self.db.delete(notification)
        self.db.commit()
        return True