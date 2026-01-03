from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.router import api_router
from app.core.database import engine, SessionLocal, Base
from app.services.auth import create_default_user

app = FastAPI(
    title="FactFlow-AI API",
    description="证据整理自动化工具后端API",
    version="1.0.0",
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",  # 本地开发
        "http://frontend:3000",   # Docker容器内
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(api_router, prefix="/api/v1")


@app.on_event("startup")
def on_startup():
    # 创建表（简化版：后续可改 Alembic migrations）
    Base.metadata.create_all(bind=engine)
    # 确保默认管理员存在
    db = SessionLocal()
    try:
        create_default_user(db)
    finally:
        db.close()

@app.get("/")
async def root():
    return {"message": "FactFlow-AI API Server is running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
