from app.core.database import SessionLocal
from app.models.user import User
from app.services.auth import AuthService

db = SessionLocal()
auth = AuthService(db)

# 删除旧用户
user = db.query(User).filter(User.username == 'admin').first()
if user:
    db.delete(user)
    db.commit()

# 创建新用户
new_user = User(
    username='admin',
    hashed_password=auth.get_password_hash('admin123'),
    is_active=True
)
db.add(new_user)
db.commit()
print('管理员用户已重新创建: admin/admin123')
db.close()
