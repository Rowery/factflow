from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from app.core.database import get_db, SessionLocal
from app.models.user import User
from app.models.case import Case
from app.models.case import UploadedFile
from app.services.auth import get_current_user
from app.services.case_service import CaseService

router = APIRouter()


def _run_analysis_task(case_id: int):
    db = SessionLocal()
    try:
        CaseService(db).start_analysis(case_id)
    finally:
        db.close()

@router.post("/start/{case_id}")
async def start_analysis(
    case_id: int,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """开始案件分析"""
    # 验证案件是否存在且属于当前用户
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    if case.status.value == "completed":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="案件已完成分析")

    total_files = db.query(UploadedFile).filter(UploadedFile.case_id == case_id).count()
    if total_files <= 0:
        raise HTTPException(status_code=400, detail="请先上传证据文件")
    
    # 后台任务启动分析（使用独立 DB Session）
    background_tasks.add_task(_run_analysis_task, case_id)

    return {
        "message": "已开始分析",
        "case_id": case_id,
        "status": "analyzing",
    }

@router.get("/progress/{case_id}")
async def get_analysis_progress(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取分析进度"""
    # 验证案件是否存在且属于当前用户
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    case_service = CaseService(db)
    progress = case_service.get_analysis_progress(case_id)
    
    return progress

@router.get("/evidences/{case_id}")
async def get_case_evidences(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取案件证据列表"""
    # 验证案件是否存在且属于当前用户
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    if case.status.value != "completed":
        raise HTTPException(status_code=400, detail="案件分析尚未完成")
    
    case_service = CaseService(db)
    evidences = case_service.get_case_evidences(case_id)
    
    return {"evidences": evidences}

@router.put("/evidences/{evidence_id}")
async def update_evidence(
    evidence_id: int,
    evidence_data: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新证据信息"""
    case_service = CaseService(db)
    
    try:
        updated_evidence = case_service.update_evidence(
            evidence_id, 
            current_user.id, 
            evidence_data
        )
        return {
            "message": "证据更新成功",
            "evidence": updated_evidence
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
