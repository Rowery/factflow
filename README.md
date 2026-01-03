# FactFlow-AI 证据整理自动化工具

## 项目概述

FactFlow-AI 是一个面向法律从业者的 SaaS 工具，专注于利用 AI 技术将非结构化证据材料（如 Word、PDF）转化为结构化、可直接提交的法律文书。

## 技术架构

- **前端**: React 18 + TypeScript + Ant Design + Tailwind CSS
- **后端**: FastAPI (Python) + PostgreSQL + OpenAI API
- **部署**: Docker + Docker Compose

## 项目结构

```
FF_03version_windsurf/
├── frontend/                 # React前端
├── backend/                 # FastAPI后端
├── docs/                   # 项目文档
├── README.md
└── docker-compose.yml
```

## 开发环境要求

- Node.js 18+
- Python 3.9+
- PostgreSQL 14+
- Docker & Docker Compose

## 快速开始

### 前端开发
```bash
cd frontend
npm install
npm start
```

### 后端开发
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```

### Docker 部署
```bash
docker-compose up -d
```

## 核心功能

1. **用户认证** - 简单的登录/退出系统
2. **案件管理** - 创建、查看、管理法律案件
3. **文件上传** - 支持PDF/Word文件拖拽上传
4. **AI分析** - 智能提取证据信息并评分
5. **证据复核** - 在线编辑和确认AI分析结果
6. **文档导出** - 生成Word证据清单和PDF证据合集

## 设计规范

- **主品牌色**: #002FA7 (Klein Blue)
- **强调色**: #39FF14 (Neon Green)
- **设计风格**: 极简主义与高对比度，瑞士国际主义风格
- **UI框架**: Ant Design (严格直角设计)

## 开发计划

- **第一阶段**: 基础架构搭建 (3-4天)
- **第二阶段**: 核心功能开发 (5-6天)
- **第三阶段**: 用户界面完善 (3-4天)
- **第四阶段**: 测试与优化 (2-3天)

## 版本信息

- **当前版本**: V1.0 MVP
- **最后更新**: 2026年1月2日
