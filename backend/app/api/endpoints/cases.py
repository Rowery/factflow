from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models.case import Case, CaseStatus
from app.models.user import User
from app.services.auth import get_current_user
from app.schemas.case import CreateCaseRequest

router = APIRouter()

@router.get("/")
async def get_cases(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的案件列表"""
    cases = db.query(Case).filter(Case.user_id == current_user.id).all()
    
    result = []
    for case in cases:
        result.append({
            "id": case.id,
            "name": case.name,
            "description": case.description,
            "status": case.status.value,
            "created_at": case.created_at.isoformat(),
            "updated_at": case.updated_at.isoformat() if case.updated_at else None,
        })
    
    return result

@router.post("/")
async def create_case(
    payload: CreateCaseRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建新案件"""
    new_case = Case(
        name=payload.name,
        description=payload.description,
        status=CaseStatus.ANALYZING,
        user_id=current_user.id
    )
    
    db.add(new_case)
    db.commit()
    db.refresh(new_case)
    
    return {
        "id": new_case.id,
        "name": new_case.name,
        "description": new_case.description,
        "status": new_case.status.value,
        "created_at": new_case.created_at.isoformat(),
        "updated_at": new_case.updated_at.isoformat() if new_case.updated_at else None,
    }

@router.get("/{case_id}")
async def get_case(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取特定案件详情"""
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    return {
        "id": case.id,
        "name": case.name,
        "description": case.description,
        "status": case.status.value,
        "created_at": case.created_at.isoformat(),
        "updated_at": case.updated_at.isoformat() if case.updated_at else None,
    }

@router.delete("/{case_id}")
async def delete_case(
    case_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除案件"""
    case = db.query(Case).filter(
        Case.id == case_id,
        Case.user_id == current_user.id
    ).first()
    
    if not case:
        raise HTTPException(status_code=404, detail="案件不存在")
    
    db.delete(case)
    db.commit()
    
    return {"message": "案件删除成功"}
