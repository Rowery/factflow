from fastapi import APIRouter
from app.api.endpoints import auth, cases, files, analysis, export

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(cases.router, prefix="/cases", tags=["案件管理"])
api_router.include_router(files.router, prefix="/files", tags=["文件管理"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["AI分析"])
api_router.include_router(export.router, prefix="/export", tags=["导出"])
