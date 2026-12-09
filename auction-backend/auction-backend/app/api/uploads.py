"""
文件上传API
"""
from typing import List
from fastapi import APIRouter, Depends, File, UploadFile, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.utils.auth import get_current_active_user
from app.services.file_service import FileService

router = APIRouter(prefix="/uploads", tags=["文件上传"])


@router.post("/images")
async def upload_image(
        file: UploadFile = File(...),
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    """
    上传图片

    - **file**: 图片文件
    """
    try:
        # 保存文件
        file_url = await FileService.save_upload_file(file, subdirectory="images")

        return {
            "url": file_url,
            "filename": file.filename,
            "content_type": file.content_type,
            "size": FileService.get_file_size("." + file_url)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"上传失败: {str(e)}"
        )


@router.post("/images/multiple")
async def upload_multiple_images(
        files: List[UploadFile] = File(...),
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    """
    批量上传图片

    - **files**: 图片文件列表
    """
    results = []

    for file in files:
        try:
            file_url = await FileService.save_upload_file(file, subdirectory="images")
            results.append({
                "url": file_url,
                "filename": file.filename,
                "content_type": file.content_type,
                "size": FileService.get_file_size("." + file_url)
            })
        except Exception as e:
            results.append({
                "filename": file.filename,
                "error": str(e)
            })

    return {"results": results}


@router.delete("/images/{filename}")
async def delete_image(
        filename: str,
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    """
    删除图片

    - **filename**: 文件名
    """
    # TODO: 验证用户权限（只能删除自己上传的文件）

    success = FileService.delete_file(filename)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="文件不存在"
        )

    return {"message": "文件删除成功"}


@router.get("/images")
async def list_images(
        current_user: User = Depends(get_current_active_user),
        db: Session = Depends(get_db)
):
    """
    获取已上传的图片列表
    """
    files = FileService.list_files(directory="images")

    return {"files": files}