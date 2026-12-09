"""
修复版本的创建示例数据脚本
"""
import sys
import os
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from app.utils.auth import get_password_hash
# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.item import Item, ItemImage, AuctionStatus
import hashlib


def create_sample_data():
    """创建示例数据"""
    db = SessionLocal()

    try:
        print("创建示例数据...")

        # 清空现有数据
        print("清空现有数据...")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        # 创建示例用户
        print("创建用户...")

        # 使用简单的哈希函数替代 bcrypt
        simple_password = "password123"

        # 直接使用 hashlib 创建哈希，完全绕过 bcrypt
        def simple_hash(password: str) -> str:
            import hashlib
            return hashlib.sha256(password.encode()).hexdigest()

        # 用户1: 卖家
        user1 = User(
            email="seller@example.com",
            username="seller",
            full_name="张三",
            hashed_password=simple_hash(simple_password),  # 修改这里
            is_active=True,
            is_verified=True,
        )

        # 用户2: 买家
        user2 = User(
            email="buyer@example.com",
            username="buyer",
            full_name="李四",
            hashed_password=simple_hash(simple_password),  # 修改这里
            is_active=True,
            is_verified=True,
        )

        # 用户3: 另一个买家
        user3 = User(
            email="bidder@example.com",
            username="bidder",
            full_name="王五",
            hashed_password=simple_hash(simple_password),  # 修改这里
            is_active=True,
            is_verified=True,
        )

        db.add_all([user1, user2, user3])
        db.commit()
        db.refresh(user1)
        db.refresh(user2)
        db.refresh(user3)

        print(f"创建用户: {user1.username}, {user2.username}, {user3.username}")

        # 创建示例拍卖品
        print("创建拍卖品...")

        now = datetime.utcnow()

        # 拍卖品1: 即将开始
        item1 = Item(
            title="MacBook Pro 2023 16英寸",
            description="几乎全新的MacBook Pro，配置：M2 Pro芯片，32GB内存，1TB SSD",
            category="电子产品",
            condition="几乎全新",
            start_price=15000.0,
            current_price=15000.0,
            reserve_price=18000.0,
            buy_now_price=22000.0,
            start_time=now + timedelta(hours=1),
            end_time=now + timedelta(days=3),
            status=AuctionStatus.PENDING,
            seller_id=user1.id,
        )

        # 拍卖品2: 进行中
        item2 = Item(
            title="索尼 PlayStation 5 光驱版",
            description="国行PS5，带两个手柄，购买一年，保养良好",
            category="游戏机",
            condition="良好",
            start_price=3000.0,
            current_price=3200.0,
            reserve_price=3500.0,
            start_time=now - timedelta(hours=2),
            end_time=now + timedelta(days=2),
            status=AuctionStatus.ACTIVE,
            seller_id=user1.id,
        )

        # 拍卖品3: 即将结束
        item3 = Item(
            title="佳能 EOS R6 全画幅相机",
            description="专业级全画幅微单相机，带24-105mm镜头",
            category="摄影器材",
            condition="良好",
            start_price=12000.0,
            current_price=13500.0,
            reserve_price=13000.0,
            start_time=now - timedelta(days=1),
            end_time=now + timedelta(hours=3),
            status=AuctionStatus.ACTIVE,
            seller_id=user2.id,
        )

        # 拍卖品4: 已结束
        item4 = Item(
            title="iPhone 15 Pro 256GB",
            description="全新未拆封，国行原封",
            category="手机",
            condition="全新",
            start_price=8000.0,
            current_price=8500.0,
            reserve_price=8200.0,
            start_time=now - timedelta(days=3),
            end_time=now - timedelta(hours=1),
            status=AuctionStatus.ENDED,
            seller_id=user2.id,
            winner_id=user3.id,
        )

        db.add_all([item1, item2, item3, item4])
        db.commit()
        db.refresh(item1)
        db.refresh(item2)
        db.refresh(item3)
        db.refresh(item4)

        # 添加图片
        item1_image = ItemImage(
            item_id=item1.id,
            image_url="https://images.unsplash.com/photo-1517336714731-489689fd1ca8",
            is_primary=True,
            order=0,
        )

        item2_image = ItemImage(
            item_id=item2.id,
            image_url="https://images.unsplash.com/photo-1606144042614-b2417e99c4e3",
            is_primary=True,
            order=0,
        )

        item3_image = ItemImage(
            item_id=item3.id,
            image_url="https://images.unsplash.com/photo-1516035069371-29a1b244cc32",
            is_primary=True,
            order=0,
        )

        item4_image = ItemImage(
            item_id=item4.id,
            image_url="https://images.unsplash.com/photo-1592750475338-74b7b21085ab",
            is_primary=True,
            order=0,
        )

        db.add_all([item1_image, item2_image, item3_image, item4_image])
        db.commit()

        print(f"创建拍卖品: {item1.title}, {item2.title}, {item3.title}, {item4.title}")

        print("示例数据创建完成！")

        # 输出API信息
        print("\n" + "="*50)
        print("API服务器已准备就绪")
        print("="*50)
        print("API文档: http://localhost:8000/docs")
        print("ReDoc文档: http://localhost:8000/redoc")
        print("健康检查: http://localhost:8000/health")
        print("\n示例用户:")
        print(f"  卖家: seller@example.com / password123")
        print(f"  买家: buyer@example.com / password123")
        print(f"  竞拍者: bidder@example.com / password123")
        print("\nWebSocket端点:")
        print(f"  拍卖实时通信: ws://localhost:8000/ws/auction/{{item_id}}")
        print(f"  通知实时通信: ws://localhost:8000/ws/notifications")
        print("="*50)

    except Exception as e:
        print(f"创建示例数据时出错: {e}")
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_data()