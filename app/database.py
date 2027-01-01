import os

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# 本文件只负责“如何连接数据库”。路由文件不会自己打开 SQLite，
# 而是通过 get_db() 取得一次请求专用的数据库会话。
DEMO_MODE = os.getenv("DEMO_MODE", "").strip().lower() in {"1", "true", "yes", "on"}
SQLALCHEMY_DATABASE_URL = "sqlite:///./qqsg_equipment.db"

engine = create_engine(
    # FastAPI 可能在线程池中处理同步路由，因此关闭 SQLite 的同线程限制。
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
# SessionLocal 是“数据库会话工厂”，调用一次就得到可执行增删改查的 Session。
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 所有 app/models/*.py 中的数据表类都继承 Base。
Base = declarative_base()


def get_db():
    """为一次 HTTP 请求提供数据库会话，并在请求结束后自动关闭连接。"""
    db = SessionLocal()
    try:
        # yield 让 FastAPI 把 db 注入 Depends(get_db) 参数。
        yield db
    finally:
        db.close()
