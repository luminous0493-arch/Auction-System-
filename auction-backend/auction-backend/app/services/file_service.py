"""
文件服务
"""
import os
import uuid
from pathlib import Path
from typing import List, Optional
from fastapi import UploadFile, HTTPException, status
from PIL import Image
import shutil

from app.config import settings


class FileService:
    """文件服务类"""

    @staticmethod
    async def save_upload_file(upload_file: UploadFile, subdirectory: str = "") -> str:
        """保存上传文件"""
        # 验证文件类型
        if upload_file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"不支持的文件类型。只支持: {', '.join(settings.ALLOWED_IMAGE_TYPES)}"
            )

        # 验证文件大小
        file_size = 0
        upload_file.file.seek(0, 2)  # 移动到文件末尾
        file_size = upload_file.file.tell()
        upload_file.file.seek(0)  # 重置到文件开头

        if file_size > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"文件太大。最大支持: {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB"
            )

        # 生成唯一文件名
        file_extension = Path(upload_file.filename).suffix.lower()
        unique_filename = f"{uuid.uuid4()}{file_extension}"

        # 创建目录
        upload_dir = Path(settings.UPLOAD_DIR) / subdirectory
        upload_dir.mkdir(parents=True, exist_ok=True)

        # 保存文件
        file_path = upload_dir / unique_filename
        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(upload_file.file, buffer)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"文件保存失败: {str(e)}"
            )

        # 生成缩略图（如果需要）
        await FileService.generate_thumbnail(file_path)

        # 返回相对URL路径
        relative_path = f"/uploads/{subdirectory}/{unique_filename}" if subdirectory else f"/uploads/{unique_filename}"
        return relative_path

    @staticmethod
    async def generate_thumbnail(file_path: Path, size: tuple = (300, 300)):
        """生成缩略图"""
        try:
            with Image.open(file_path) as img:
                # 转换为RGB（如果是RGBA）
                if img.mode in ('RGBA', 'LA', 'P'):
                    img = img.convert('RGB')

                # 创建缩略图
                img.thumbnail(size)

                # 保存缩略图
                thumb_path = file_path.with_stem(f"{file_path.stem}_thumb")
                img.save(thumb_path, "JPEG", quality=85)
        except Exception:
            # 如果缩略图生成失败，继续使用原图
            pass

    @staticmethod
    def delete_file(file_url: str) -> bool:
        """删除文件"""
        try:
            # 从URL提取路径
            if file_url.startswith("/uploads/"):
                file_path = Path("." + file_url)  # 添加当前目录前缀
            else:
                file_path = Path(settings.UPLOAD_DIR) / Path(file_url).name

            # 删除原文件
            if file_path.exists():
                file_path.unlink()

            # 删除缩略图（如果存在）
            thumb_path = file_path.with_stem(f"{file_path.stem}_thumb")
            if thumb_path.exists():
                thumb_path.unlink()

            return True
        except Exception:
            return False

    @staticmethod
    def get_file_size(file_path: str) -> int:
        """获取文件大小"""
        path = Path(file_path)
        if path.exists():
            return path.stat().st_size
        return 0

    @staticmethod
    def list_files(directory: str = "") -> List[str]:
        """列出目录中的文件"""
        dir_path = Path(settings.UPLOAD_DIR) / directory
        if not dir_path.exists():
            return []

        files = []
        for file_path in dir_path.iterdir():
            if file_path.is_file() and not file_path.name.endswith('_thumb'):
                relative_path = f"/uploads/{directory}/{file_path.name}" if directory else f"/uploads/{file_path.name}"
                files.append(relative_path)

        return files