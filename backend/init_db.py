"""
首次运行：初始化数据库并创建默认管理员账户
用法：python init_db.py
"""
from app.core.database import engine, Base, SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.models.product import Category, Product, ProductImage

def init():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == "admin").first()
        if not existing:
            admin = User(
                username="admin",
                hashed_password=hash_password("admin123"),
                is_active=True
            )
            db.add(admin)
            db.commit()
            print("✅ 管理员账户已创建：admin / admin123")
            print("⚠️  请登录后立即修改密码！")
        else:
            print("ℹ️  管理员账户已存在，跳过创建")
        print("✅ 数据库表初始化完成")
    finally:
        db.close()

if __name__ == "__main__":
    init()
