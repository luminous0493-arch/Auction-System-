# auction-backend/main.py
"""
拍卖平台后端 - 完整解决方案
前端项目：auction-frontend
"""
import uvicorn
import os
import sys
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

# ========== 配置信息 ==========
# 获取当前目录（后端根目录）
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
print(f"后端根目录: {BASE_DIR}")

# 前端项目路径（假设和 backend 在同一层级）
FRONTEND_PROJECT_PATH = os.path.abspath(os.path.join(BASE_DIR, ".", "auction-frontend"))
print(f"前端项目路径: {FRONTEND_PROJECT_PATH}")

# 前端构建文件路径
FRONTEND_DIST_PATH = os.path.join(FRONTEND_PROJECT_PATH, "dist")
print(f"前端构建路径: {FRONTEND_DIST_PATH}")

# 后端静态文件路径（我们存放前端构建文件的地方）
BACKEND_FRONTEND_PATH = os.path.join(BASE_DIR, "frontend_dist")
print(f"后端前端文件路径: {BACKEND_FRONTEND_PATH}")



# ========== 创建 FastAPI 应用 ==========
app = FastAPI(
    title="拍卖平台API",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# ========== CORS 配置 ==========
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 开发环境允许所有
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== 静态文件服务 ==========
# 先尝试复制前端文件


# 设置静态文件服务
if os.path.exists(BACKEND_FRONTEND_PATH):
    # 静态资源（JS, CSS, 图片等）
    assets_path = os.path.join(BACKEND_FRONTEND_PATH, "assets")
    if os.path.exists(assets_path):
        app.mount("/assets", StaticFiles(directory=assets_path), name="assets")
        print(f"✅ 静态资源目录: {assets_path}")

    # favicon.ico 等根目录文件
    app.mount("/favicon.ico", StaticFiles(directory=BACKEND_FRONTEND_PATH), name="favicon")

else:
    print(f"❌ 前端文件目录不存在: {BACKEND_FRONTEND_PATH}")

# 上传文件目录
UPLOADS_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOADS_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=UPLOADS_DIR), name="uploads")
print(f"✅ 上传文件目录: {UPLOADS_DIR}")


# ========== API 路由 ==========
@app.get("/api/health")
async def health_check():
    """健康检查接口"""
    frontend_exists = os.path.exists(os.path.join(BACKEND_FRONTEND_PATH, "index.html"))
    return {
        "status": "healthy",
        "service": "auction-platform",
        "timestamp": os.path.getmtime(__file__) if os.path.exists(__file__) else None,
        "frontend_available": frontend_exists,
        "frontend_path": BACKEND_FRONTEND_PATH,
        "api_endpoints": [
            "/api/health",
            "/api/test",
            "/api/debug",
            "/api/items (POST)"
        ]
    }


@app.get("/api/test")
async def test_api():
    """测试API接口"""
    return {
        "message": "API 工作正常!",
        "test": "尝试访问 /create-item 页面",
        "frontend_files": os.listdir(BACKEND_FRONTEND_PATH) if os.path.exists(BACKEND_FRONTEND_PATH) else []
    }


@app.get("/api/debug")
async def debug_info():
    """调试信息"""
    return {
        "base_dir": BASE_DIR,
        "frontend_project": FRONTEND_PROJECT_PATH,
        "frontend_dist": FRONTEND_DIST_PATH,
        "backend_frontend": BACKEND_FRONTEND_PATH,
        "file_exists": {
            "frontend_project": os.path.exists(FRONTEND_PROJECT_PATH),
            "frontend_dist": os.path.exists(FRONTEND_DIST_PATH),
            "backend_frontend": os.path.exists(BACKEND_FRONTEND_PATH),
            "index.html": os.path.exists(os.path.join(BACKEND_FRONTEND_PATH, "index.html")) if os.path.exists(
                BACKEND_FRONTEND_PATH) else False
        }
    }


from datetime import datetime
import uuid

# 临时存储（开发用）
items_store = []


@app.post("/api/items")
async def create_item_api(item: dict):
    """创建商品API"""
    try:
        # 生成商品ID
        item_id = str(uuid.uuid4())[:8]

        # 添加创建时间
        item_data = {
            "id": item_id,
            **item,
            "created_at": datetime.now().isoformat(),
            "status": "pending",  # pending, active, ended
            "current_price": item.get("price", 0),
            "bids": []
        }

        # 存储到临时列表（开发用）
        items_store.append(item_data)

        print(f"📦 商品创建成功: {item_id}")
        print(f"   商品名称: {item.get('title', '未命名')}")
        print(f"   价格: {item.get('price', 0)}")

        return {
            "success": True,
            "message": "商品创建成功",
            "item_id": item_id,
            "data": item_data
        }

    except Exception as e:
        print(f"❌ 创建商品失败: {e}")
        return {
            "success": False,
            "message": f"创建失败: {str(e)}",
            "error": str(e)
        }


@app.get("/api/items")
async def get_items_api():
    """获取商品列表API"""
    return {
        "success": True,
        "count": len(items_store),
        "items": items_store
    }


@app.get("/api/items/{item_id}")
async def get_item_api(item_id: str):
    """获取单个商品API"""
    for item in items_store:
        if item["id"] == item_id:
            return {
                "success": True,
                "item": item
            }

    return {
        "success": False,
        "message": "商品未找到"
    }


@app.post("/api/items/{item_id}/bid")
async def place_bid_api(item_id: str, bid: dict):
    """出价API"""
    for item in items_store:
        if item["id"] == item_id:
            # 简单的出价逻辑
            bid_amount = bid.get("amount", 0)
            current_price = item.get("current_price", 0)

            if bid_amount > current_price:
                item["current_price"] = bid_amount
                item["bids"].append({
                    "amount": bid_amount,
                    "bidder": bid.get("bidder", "匿名用户"),
                    "time": datetime.now().isoformat()
                })

                return {
                    "success": True,
                    "message": "出价成功",
                    "current_price": bid_amount
                }
            else:
                return {
                    "success": False,
                    "message": "出价必须高于当前价格"
                }

    return {
        "success": False,
        "message": "商品未找到"
    }

@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """
    关键：所有非API请求都返回index.html
    这样Vue Router就能接管前端路由了
    """
    print(f"📦 请求路径: /{full_path}")

    # 定义API路径前缀
    API_PREFIXES = ["api/", "uploads/", "favicon.ico", "robots.txt", "site.webmanifest"]

    # 检查是否是API或静态文件请求
    is_api_or_static = any(full_path.startswith(prefix) for prefix in API_PREFIXES)

    # 静态文件扩展名
    STATIC_EXTENSIONS = [
        '.js', '.js.map', '.css', '.css.map',
        '.png', '.jpg', '.jpeg', '.gif', '.ico', '.svg',
        '.woff', '.woff2', '.ttf', '.eot',
        '.mp4', '.webp', '.pdf', '.zip',
        '.txt', '.json', '.xml', '.webmanifest'
    ]

    # 检查是否是静态文件
    is_static_file = any(full_path.endswith(ext) for ext in STATIC_EXTENSIONS)

    # 如果是API请求，返回404
    if full_path.startswith("api/"):
        return JSONResponse(
            status_code=404,
            content={"error": "API endpoint not found", "path": full_path}
        )

    # 如果是静态文件，尝试查找
    if is_static_file:
        # 尝试在多个位置查找静态文件
        possible_paths = [
            os.path.join(BACKEND_FRONTEND_PATH, full_path),  # 后端目录
            os.path.join(FRONTEND_DIST_PATH, full_path),  # 前端dist目录
        ]

        for file_path in possible_paths:
            if os.path.exists(file_path):
                print(f"📄 返回静态文件: {file_path}")
                return FileResponse(file_path)
        print(f"⚠️  静态文件未找到: {full_path}")

    # 对于根路径文件
    if full_path in ["favicon.ico", "robots.txt", "site.webmanifest"]:
        file_path = os.path.join(BACKEND_FRONTEND_PATH, full_path)
        if os.path.exists(file_path):
            return FileResponse(file_path)

    # 对于所有其他路径，返回 index.html（让Vue Router处理）
    index_html_path = os.path.join(BACKEND_FRONTEND_PATH, "index.html")

    if os.path.exists(index_html_path):
        print(f"🎯 返回 index.html，Vue将处理路由: /{full_path}")
        return FileResponse(index_html_path)

    # 如果 index.html 不存在
    return JSONResponse(
        status_code=503,
        content={
            "error": "Frontend not built",
            "requested_path": full_path,
            "instructions": "请先构建前端: npm run build"
        }
    )


# ========== 根路由 ==========
@app.get("/")
async def root():
    """根路由"""
    index_html_path = os.path.join(BACKEND_FRONTEND_PATH, "index.html")

    if os.path.exists(index_html_path):
        print("🏠 返回首页")
        return FileResponse(index_html_path)

    return {
        "message": "欢迎使用拍卖平台API",
        "frontend_status": "未构建",
        "build_instructions": f"请在 {FRONTEND_PROJECT_PATH} 中运行 npm run build"
    }


# ========== 启动函数 ==========
def print_startup_banner():
    """打印启动横幅"""
    banner = """
    ╔══════════════════════════════════════════════════════╗
    ║                                                      ║
    ║                🏆 拍卖平台后端服务 🏆                ║
    ║                                                      ║
    ╚══════════════════════════════════════════════════════╝
    """
    print(banner)

    print("📁 目录信息:")
    print(f"  • 后端目录: {BASE_DIR}")
    print(f"  • 前端项目: {FRONTEND_PROJECT_PATH}")
    print(f"  • 前端构建: {FRONTEND_DIST_PATH}")
    print(f"  • 后端前端: {BACKEND_FRONTEND_PATH}")

    print("\n🔍 文件状态:")
    print(f"  • 前端项目存在: {'✅' if os.path.exists(FRONTEND_PROJECT_PATH) else '❌'}")
    print(f"  • 前端构建存在: {'✅' if os.path.exists(FRONTEND_DIST_PATH) else '❌'}")
    print(f"  • 后端前端存在: {'✅' if os.path.exists(BACKEND_FRONTEND_PATH) else '❌'}")

    if os.path.exists(BACKEND_FRONTEND_PATH):
        print(f"  • index.html: {'✅' if os.path.exists(os.path.join(BACKEND_FRONTEND_PATH, 'index.html')) else '❌'}")
        print(f"  • assets目录: {'✅' if os.path.exists(os.path.join(BACKEND_FRONTEND_PATH, 'assets')) else '❌'}")

    print("\n🌐 测试链接:")
    print("  1. 🔧 API健康检查: http://localhost:8000/api/health")
    print("  2. 🐛 调试信息:    http://localhost:8000/api/debug")
    print("  3. 🏠 首页:        http://localhost:8000/")
    print("  4. 📦 创建商品:    http://localhost:8000/create-item")
    print("  5. 🔍 测试API:     http://localhost:8000/api/test")
    print("\n⚡ 服务器启动中...")


if __name__ == "__main__":
    print_startup_banner()

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
        access_log=True
    )