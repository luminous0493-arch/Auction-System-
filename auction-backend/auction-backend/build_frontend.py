# build_frontend.py
"""
自动构建前端脚本
"""
import os
import subprocess
import sys
import shutil


def main():
    print("🚀 开始构建前端...")

    # 获取当前目录（后端目录）
    backend_dir = os.path.dirname(os.path.abspath(__file__))
    print(f"后端目录: {backend_dir}")

    # 前端项目路径（假设在同一层级）
    frontend_project = os.path.abspath(os.path.join(backend_dir, ".", "auction-frontend"))
    print(f"前端项目: {frontend_project}")

    if not os.path.exists(frontend_project):
        print(f"❌ 前端项目不存在: {frontend_project}")
        print("请确保 auction-frontend 文件夹和后端在同一目录")
        return False

    # 1. 构建前端
    print("\n1. 正在构建前端...")
    try:
        # 进入前端目录
        original_dir = os.getcwd()
        os.chdir(frontend_project)

        # 检查 package.json
        if not os.path.exists("package.json"):
            print("❌ package.json 不存在")
            return False

        # 安装依赖（如果 node_modules 不存在）
        if not os.path.exists("node_modules"):
            print("📦 安装依赖...")
            subprocess.run(["npm", "install"], check=True)

        # 构建项目
        print("🔨 运行构建命令...")
        result = subprocess.run(["npm", "run", "build"],
                                capture_output=True,
                                text=True,
                                shell=True)

        if result.returncode != 0:
            print(f"❌ 构建失败:\n{result.stderr}")
            return False

        print(f"✅ 构建成功:\n{result.stdout}")

        # 返回原目录
        os.chdir(original_dir)

    except Exception as e:
        print(f"❌ 构建过程中出错: {e}")
        return False

    # 2. 复制文件到后端
    print("\n2. 复制文件到后端...")
    frontend_dist = os.path.join(frontend_project, "dist")
    backend_frontend = os.path.join(backend_dir, "frontend_dist")

    if not os.path.exists(frontend_dist):
        print(f"❌ 前端构建目录不存在: {frontend_dist}")
        return False

    # 删除旧的 frontend_dist
    if os.path.exists(backend_frontend):
        print(f"🗑️  删除旧文件: {backend_frontend}")
        shutil.rmtree(backend_frontend)

    # 复制新的
    print(f"📂 复制 {frontend_dist} -> {backend_frontend}")
    shutil.copytree(frontend_dist, backend_frontend)

    # 3. 验证文件
    print("\n3. 验证文件...")
    index_html = os.path.join(backend_frontend, "index.html")
    if os.path.exists(index_html):
        print(f"✅ index.html 存在: {index_html}")

        # 显示文件大小
        size = os.path.getsize(index_html)
        print(f"   文件大小: {size:,} 字节")

        # 读取前几行
        with open(index_html, 'r', encoding='utf-8') as f:
            first_lines = ''.join([next(f) for _ in range(5)])
            print(f"   前几行:\n{first_lines}")
    else:
        print(f"❌ index.html 不存在")
        return False

    # 检查 assets 目录
    assets_dir = os.path.join(backend_frontend, "assets")
    if os.path.exists(assets_dir):
        assets_files = os.listdir(assets_dir)
        print(f"✅ assets 目录存在，包含 {len(assets_files)} 个文件")
        for file in assets_files[:5]:  # 显示前5个文件
            print(f"   - {file}")
    else:
        print("⚠️  assets 目录不存在")

    print("\n🎉 前端构建完成!")
    print(f"📁 文件位置: {backend_frontend}")
    print("\n现在可以启动后端服务器了:")
    print("  python main.py")

    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)