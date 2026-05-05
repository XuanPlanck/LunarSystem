from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from app.core.setting import settings

engine = create_engine(
    settings.DATABASE_URL,
    # PostgreSQL 连接池配置
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    pool_recycle=settings.DB_POOL_RECYCLE,
    pool_pre_ping=True,       # 连接前探活，自动剔除失效连接
    echo=settings.DEBUG,      # DEBUG 模式下打印 SQL
)


@event.listens_for(engine, "connect")
def _set_pg_options(dbapi_conn, connection_record):
    """每次建立新连接时设置 PostgreSQL 会话参数"""
    with dbapi_conn.cursor() as cur:
        cur.execute("SET timezone = 'UTC'")


SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI 依赖注入 — 提供数据库会话，结束后自动关闭"""
    db = SessionLocal()
    try:
        yield db
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

