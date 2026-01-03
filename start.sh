#!/bin/bash

echo "🚀 启动 FactFlow-AI 开发环境"

# 检查Docker是否运行
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker 未运行，请先启动 Docker"
    exit 1
fi

# 检查docker-compose是否存在
if ! docker compose version > /dev/null 2>&1; then
    echo "❌ docker compose 未安装"
    exit 1
fi

echo "📦 启动 Docker 容器..."

# 启动所有服务
docker compose up -d

echo "⏳ 等待服务启动..."

# 等待数据库启动
sleep 10

# 检查服务状态
echo "🔍 检查服务状态..."
docker compose ps

echo ""
echo "✅ 服务启动完成！"
echo ""
echo "📱 访问地址："
echo "   前端应用: http://localhost:3000"
echo "   后端API:  http://localhost:8000"
echo "   API文档:  http://localhost:8000/docs"
echo ""
echo "🔑 默认账户: admin / admin"
echo ""
echo "🛑 停止服务: docker compose down"
echo "📋 查看日志: docker compose logs -f"
