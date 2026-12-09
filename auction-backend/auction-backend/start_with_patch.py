import sys
import os

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=== 启动拍卖网站（带补丁版） ===")

# 1. 先导入并应用补丁
try:
    import auth_patch

    print("✅ 密码验证补丁已加载")
except Exception as e:
    print(f"⚠️  补丁加载失败，但继续启动: {e}")

# 2. 检查数据库是否存在，如果不存在则创建示例数据
db_path = "auction.db"
if not os.path.exists(db_path):
    print("📊 数据库不存在，正在创建示例数据...")

    # 直接在这里创建简单哈希的用户数据
    import hashlib
    from app.database import SessionLocal, engine, Base
    from app.models.user import User
    from app.models.item import Item, ItemImage, AuctionStatus
    from datetime import datetime, timedelta

    try:
        # 创建所有表
        Base.metadata.create_all(bind=engine)

        db = SessionLocal()


        # 简单哈希函数（与create_sample_data_fixed.py一致）
        def simple_hash(password: str) -> str:
            return hashlib.sha256(password.encode()).hexdigest()


        simple_password = "password123"

        # 创建用户
        user1 = User(
            email="seller@example.com",
            username="seller",
            full_name="张三",
            hashed_password=simple_hash(simple_password),
            is_active=True,
            is_verified=True,
        )

        user2 = User(
            email="buyer@example.com",
            username="buyer",
            full_name="李四",
            hashed_password=simple_hash(simple_password),
            is_active=True,
            is_verified=True,
        )

        user3 = User(
            email="bidder@example.com",
            username="bidder",
            full_name="王五",
            hashed_password=simple_hash(simple_password),
            is_active=True,
            is_verified=True,
        )

        db.add_all([user1, user2, user3])
        db.commit()
        db.refresh(user1)
        db.refresh(user2)
        db.refresh(user3)

        # 创建拍卖品（简化版，只创建一个）
        now = datetime.utcnow()

        item = Item(
            title="测试商品",
            description="这是一个测试商品",
            category="电子产品",
            condition="全新",
            start_price=100.0,
            current_price=100.0,
            reserve_price=120.0,
            start_time=now - timedelta(hours=1),
            end_time=now + timedelta(days=1),
            status=AuctionStatus.ACTIVE,
            seller_id=user1.id,
        )

        db.add(item)
        db.commit()
        db.refresh(item)

        print("✅ 示例数据创建完成")
        print(f"   测试用户: buyer@example.com / password123")

        db.close()

    except Exception as e:
        print(f"❌ 创建示例数据失败: {e}")
        import traceback

        traceback.print_exc()

# 3. 启动 FastAPI 服务器
print("\n🚀 正在启动 FastAPI 服务器...")
print("📚 API文档: http://localhost:8000/docs")
print("💚 健康检查: http://localhost:8000/health")
print("🛑 按 Ctrl+C 停止服务器\n")

# 导入并启动应用
from app.main import app
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )