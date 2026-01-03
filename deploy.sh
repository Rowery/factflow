#!/bin/bash

# FactFlow 一键部署脚本
# 适用于 Ubuntu 20.04/22.04 LTS

set -e

echo "🚀 开始部署 FactFlow 证据管理系统..."

# 1. 更新系统
echo "📦 更新系统包..."
sudo apt update && sudo apt upgrade -y

# 2. 安装 Docker
echo "🐳 安装 Docker..."
if ! command -v docker &> /dev/null; then
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    sudo usermod -aG docker $USER
    rm get-docker.sh
fi

# 3. 安装 Docker Compose
echo "🔧 安装 Docker Compose..."
if ! command -v docker-compose &> /dev/null; then
    sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# 4. 创建应用目录
echo "📁 创建应用目录..."
sudo mkdir -p /opt/factflow
sudo chown $USER:$USER /opt/factflow
cd /opt/factflow

# 5. 克隆代码（如果还没上传到Git，需要手动上传）
echo "📥 获取应用代码..."
# 这里需要你先上传代码到Git仓库
# git clone https://github.com/yourusername/factflow.git .

# 6. 配置环境变量
echo "⚙️ 配置环境变量..."
cat > .env << EOF
# 数据库配置
POSTGRES_DB=factflow
POSTGRES_USER=factflow
POSTGRES_PASSWORD=your_secure_password_here

# JWT密钥
SECRET_KEY=your_jwt_secret_key_here

# OpenAI配置（如果使用）
OPENAI_API_KEY=your_openai_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-3.5-turbo

# 生产环境设置
ENVIRONMENT=production
DEBUG=false
EOF

# 7. 配置生产环境 docker-compose.yml
echo "🐳 配置生产环境..."
cat > docker-compose.prod.yml << EOF
version: '3.8'

services:
  postgres:
    image: postgres:13
    environment:
      POSTGRES_DB: \${POSTGRES_DB}
      POSTGRES_USER: \${POSTGRES_USER}
      POSTGRES_PASSWORD: \${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: unless-stopped
    networks:
      - factflow-network

  backend:
    build: ./backend
    environment:
      DATABASE_URL: postgresql://\${POSTGRES_USER}:\${POSTGRES_PASSWORD}@postgres:5432/\${POSTGRES_DB}
      SECRET_KEY: \${SECRET_KEY}
      OPENAI_API_KEY: \${OPENAI_API_KEY}
      OPENAI_BASE_URL: \${OPENAI_BASE_URL}
      OPENAI_MODEL: \${OPENAI_MODEL}
    depends_on:
      - postgres
    restart: unless-stopped
    networks:
      - factflow-network
    ports:
      - "8000:8000"

  frontend:
    build: ./frontend
    environment:
      REACT_APP_API_URL: http://your_server_ip:8000/api/v1
    depends_on:
      - backend
    restart: unless-stopped
    networks:
      - factflow-network
    ports:
      - "3000:3000"

volumes:
  postgres_data:

networks:
  factflow-network:
    driver: bridge
EOF

# 8. 配置 Nginx 反向代理
echo "🌐 配置 Nginx..."
sudo apt install -y nginx

cat > /etc/nginx/sites-available/factflow << EOF
server {
    listen 80;
    server_name your_domain_or_ip;

    # 前端
    location / {
        proxy_pass http://localhost:3000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }

    # 后端 API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

sudo ln -s /etc/nginx/sites-available/factflow /etc/nginx/sites-enabled/
sudo rm /etc/nginx/sites-enabled/default
sudo nginx -t && sudo systemctl reload nginx

# 9. 启动应用
echo "🚀 启动应用..."
docker-compose -f docker-compose.prod.yml up -d --build

# 10. 等待服务启动
echo "⏳ 等待服务启动..."
sleep 30

# 11. 检查服务状态
echo "🔍 检查服务状态..."
docker-compose -f docker-compose.prod.yml ps

# 12. 显示访问信息
echo ""
echo "✅ 部署完成！"
echo "🌐 访问地址: http://your_server_ip"
echo "📋 默认账号: admin / admin123"
echo ""
echo "📝 下一步操作："
echo "1. 修改 .env 文件中的密码和密钥"
echo "2. 配置域名和SSL证书（可选）"
echo "3. 设置防火墙规则"
echo ""
echo "🔧 管理命令："
echo "  查看日志: docker-compose -f docker-compose.prod.yml logs"
echo "  重启服务: docker-compose -f docker-compose.prod.yml restart"
echo "  停止服务: docker-compose -f docker-compose.prod.yml down"
EOF
