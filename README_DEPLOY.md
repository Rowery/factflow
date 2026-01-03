# FactFlow 云端部署指南

## 🛒 购买云服务器

### 阿里云ECS推荐配置
- **实例规格**: ecs.c6.large (2核4G)
- **操作系统**: Ubuntu 20.04 LTS
- **存储**: 40GB SSD
- **带宽**: 1-3Mbps
- **地域**: 选择离你最近的节点

### 腾讯云CVM推荐配置
- **实例规格**: S5.MEDIUM2 (2核4G)  
- **操作系统**: Ubuntu 20.04 LTS
- **存储**: 50GB SSD
- **带宽**: 1-3Mbps

## 🚀 一键部署步骤

### 1. 连接服务器
```bash
ssh root@your_server_ip
```

### 2. 上传代码
```bash
# 方案A: 使用Git（推荐）
git clone https://github.com/yourusername/factflow.git
cd factflow

# 方案B: 使用SCP上传
scp -r /path/to/FF_03version_windsurf root@your_server_ip:/opt/factflow
```

### 3. 执行部署脚本
```bash
chmod +x deploy.sh
./deploy.sh
```

### 4. 配置环境变量
编辑 `.env` 文件：
```bash
nano .env
```

修改以下配置：
- `POSTGRES_PASSWORD`: 设置数据库密码
- `SECRET_KEY`: 设置JWT密钥
- `OPENAI_API_KEY`: 设置OpenAI API密钥

### 5. 重启服务
```bash
docker-compose -f docker-compose.prod.yml restart
```

## 🌐 访问应用

部署完成后，通过浏览器访问：
- **地址**: http://your_server_ip
- **账号**: admin
- **密码**: admin123

## 🔧 常用管理命令

```bash
# 查看服务状态
docker-compose -f docker-compose.prod.yml ps

# 查看日志
docker-compose -f docker-compose.prod.yml logs -f

# 重启服务
docker-compose -f docker-compose.prod.yml restart

# 停止服务
docker-compose -f docker-compose.prod.yml down

# 更新代码后重新部署
git pull
docker-compose -f docker-compose.prod.yml up -d --build
```

## 🔒 安全配置

### 1. 配置防火墙
```bash
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

### 2. 配置SSL证书（可选）
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d your_domain.com
```

### 3. 修改默认密码
登录系统后，立即修改管理员密码。

## 📊 监控和维护

### 1. 设置自动备份
```bash
# 添加到crontab
crontab -e

# 每天凌晨2点备份数据库
0 2 * * * docker-compose -f docker-compose.prod.yml exec postgres pg_dump -U factflow factflow > /backup/factflow_$(date +%Y%m%d).sql
```

### 2. 监控磁盘空间
```bash
# 查看磁盘使用
df -h

# 清理Docker镜像
docker system prune -a
```

## 🆘 故障排除

### 问题1: 服务无法启动
```bash
# 查看详细日志
docker-compose -f docker-compose.prod.yml logs backend
docker-compose -f docker-compose.prod.yml logs frontend
```

### 问题2: 数据库连接失败
```bash
# 检查数据库状态
docker-compose -f docker-compose.prod.yml exec postgres psql -U factflow -d factflow
```

### 问题3: 端口被占用
```bash
# 查看端口占用
sudo netstat -tlnp | grep :80
sudo netstat -tlnp | grep :3000
sudo netstat -tlnp | grep :8000
```

## 📞 技术支持

如遇到问题，请提供：
1. 服务器配置信息
2. 错误日志内容
3. 具体操作步骤
