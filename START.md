# FactFlow-AI 快速启动指南

## 项目概述

FactFlow-AI 是一个面向法律从业者的证据整理自动化工具，将非结构化证据材料转化为结构化法律文书。

## 系统要求

- Node.js 18+
- Python 3.9+
- PostgreSQL 14+ (可选，Docker方式已包含)
- Docker & Docker Compose (推荐)

## 快速启动

### 方式一：Docker 容器化部署 (推荐)

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd FF_03version_windsurf
   ```

2. **配置环境变量**
   ```bash
   cp backend/.env.example backend/.env
   # 编辑 .env 文件，配置数据库和OpenAI API密钥
   ```

3. **启动所有服务**
   ```bash
   docker-compose up -d
   ```

4. **访问应用**
   - 前端: http://localhost:3000
   - 后端API: http://localhost:8000
   - API文档: http://localhost:8000/docs

### 方式二：本地开发环境

#### 后端启动

1. **安装Python依赖**
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

2. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件
   ```

3. **启动数据库 (如果使用本地PostgreSQL)**
   ```bash
   # 创建数据库
   createdb factflow
   
   # 运行初始化SQL
   psql -d factflow -f init.sql
   ```

4. **启动FastAPI服务**
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

#### 前端启动

1. **安装Node.js依赖**
   ```bash
   cd frontend
   npm install
   ```

2. **启动开发服务器**
   ```bash
   npm start
   ```

3. **访问应用**
   - 前端: http://localhost:3000

## 默认账户

- **用户名**: admin
- **密码**: admin

## 功能特性

### 已实现功能

✅ **用户认证系统**
- 登录/退出功能
- JWT令牌认证
- 默认管理员账户

✅ **案件管理**
- 案件列表查看
- 案件创建
- 案件状态管理 (分析中/已完成)

✅ **文件上传**
- 支持PDF/Word文件
- 拖拽上传界面
- 文件大小和类型验证

✅ **设计系统**
- Klein Blue (#002FA7) + Neon Green (#39FF14) 配色
- 直角设计风格
- Ant Design 主题定制

### 待开发功能

🚧 **AI分析引擎**
- 文本预处理
- AI结构化分析
- 置信度评分系统

🚧 **证据复核与导出**
- 可编辑证据清单
- Word证据清单生成
- PDF证据合集生成

🚧 **进度反馈系统**
- 实时分析进度显示
- 状态同步更新

## 开发指南

### 前端技术栈

- **框架**: React 18 + TypeScript
- **UI库**: Ant Design 5.x
- **路由**: React Router v6
- **HTTP客户端**: Axios

### 后端技术栈

- **框架**: FastAPI (Python)
- **数据库**: PostgreSQL + SQLAlchemy
- **认证**: JWT
- **文件处理**: PyMuPDF, python-docx

### 项目结构

```
FF_03version_windsurf/
├── frontend/                 # React前端
│   ├── src/
│   │   ├── components/      # 通用组件
│   │   ├── pages/          # 页面组件
│   │   ├── services/       # API服务
│   │   └── types/          # TypeScript类型
├── backend/                 # FastAPI后端
│   ├── app/
│   │   ├── api/           # API路由
│   │   ├── core/          # 核心配置
│   │   ├── models/        # 数据模型
│   │   └── services/      # 业务逻辑
├── docker-compose.yml      # Docker编排
└── README.md
```

## API文档

启动后端服务后，访问 http://localhost:8000/docs 查看完整的API文档。

### 主要API端点

- `POST /api/v1/auth/login` - 用户登录
- `GET /api/v1/cases` - 获取案件列表
- `POST /api/v1/cases` - 创建案件
- `POST /api/v1/files/upload/{case_id}` - 上传文件

## 故障排除

### 常见问题

1. **端口冲突**
   - 修改 docker-compose.yml 中的端口映射
   - 或使用 `PORT=3001 npm start` 启动前端

2. **数据库连接失败**
   - 检查 PostgreSQL 服务状态
   - 验证 .env 文件中的数据库配置

3. **文件上传失败**
   - 检查 uploads 目录权限
   - 验证文件大小限制配置

### 日志查看

```bash
# Docker日志
docker-compose logs -f

# 前端开发服务器日志
# 在终端中直接查看

# 后端FastAPI日志
# 在终端中直接查看
```

## 开发计划

### 第一阶段：基础架构 ✅
- [x] 项目初始化和环境配置
- [x] 前后端基础框架搭建
- [x] 数据库设计和模型定义
- [x] 基础认证系统

### 第二阶段：核心功能开发 🚧
- [ ] 文件上传功能完善
- [ ] AI分析引擎集成
- [ ] 案件管理界面完善
- [ ] 进度反馈系统

### 第三阶段：用户界面完善 📋
- [ ] 证据复核页面
- [ ] 导出功能实现
- [ ] 响应式优化
- [ ] 用户体验优化

### 第四阶段：测试与优化 📋
- [ ] 功能测试
- [ ] 性能优化
- [ ] 错误处理完善
- [ ] 部署准备

## 联系支持

如有问题，请查看项目文档或联系开发团队。
