from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from typing import List
import os
import uuid
from app.core.database import get_db
from app.core.config import settings
from app.models.case import Case
from app.models.user import User
from app.models.case import UploadedFile
from app.services.auth import get_current_user

router = APIRouter()

@router.post("/upload/{case_id}")
async def upload_files(
    case_id: int,
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传案件文件"""
    # 验证案件是否存在且属于当前用户
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    # 创建上传目录
    upload_dir = os.path.join(settings.UPLOAD_DIR, f"case_{case_id}")
    os.makedirs(upload_dir, exist_ok=True)
    
    uploaded_files = []
    
    for file in files:
        # 验证文件类型
        if file.content_type not in [
            "application/pdf",
            "application/msword",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        ]:
            raise HTTPException(
                status_code=400, 
                detail=f"不支持的文件类型: {file.content_type}"
            )
        
        content = await file.read()
        file_size = len(content)
        if file_size > settings.MAX_FILE_SIZE:
            raise HTTPException(status_code=400, detail=f"文件过大: {file.filename}")
        
        # 生成唯一文件名
        file_extension = os.path.splitext(file.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = os.path.join(upload_dir, unique_filename)
        
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        # 保存文件信息到数据库
        uploaded_file = UploadedFile(
            filename=unique_filename,
            original_name=file.filename,
            file_path=file_path,
            file_size=file_size,
            file_type=file.content_type,
            case_id=case_id
        )
        
        db.add(uploaded_file)
        db.commit()
        db.refresh(uploaded_file)
        
        uploaded_files.append({
            "id": uploaded_file.id,
            "filename": uploaded_file.original_name,
            "size": uploaded_file.file_size,
            "type": uploaded_file.file_type,
            "upload_time": uploaded_file.upload_time.isoformat(),
        })
    
    return {"uploaded_files": uploaded_files}

@router.get("/download/{file_id}")
async def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """下载文件"""
    # 获取文件信息（通过案件关联验证权限）
    uploaded_file = db.query(UploadedFile).join(Case).filter(
        UploadedFile.id == file_id,
        Case.user_id == current_user.id
    ).first()
    
    if not uploaded_file:
        raise HTTPException(status_code=404, detail="文件不存在")
    
    if not os.path.exists(uploaded_file.file_path):
        raise HTTPException(status_code=404, detail="文件已丢失")
    
    return FileResponse(
        uploaded_file.file_path,
        filename=uploaded_file.original_name,
        media_type=uploaded_file.file_type
    )
