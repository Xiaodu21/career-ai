"""SQLAlchemy 引擎、会话工厂与建表逻辑。"""

from sqlalchemy import create_engine, inspect, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import get_settings

settings = get_settings()

_connect_args = (
    {"check_same_thread": False}
    if settings.database_url.startswith("sqlite")
    else {}
)

database_url = settings.database_url
if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+psycopg2://", 1)
if "supabase.com" in database_url and "sslmode=" not in database_url:
    database_url += ("&" if "?" in database_url else "?") + "sslmode=require"

engine = create_engine(database_url, connect_args=_connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """所有数据模型的基类。"""


def get_db():
    """FastAPI 依赖注入：每个请求一个数据库会话，结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """启动时建表，并给已有简历/面试表补充用户归属字段。"""
    from app import models  # noqa: F401  确保模型已注册到 metadata

    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    user_columns = {column["name"] for column in inspector.get_columns("users")}
    if "password_hash" not in user_columns:
        with engine.begin() as connection:
            connection.execute(text("ALTER TABLE users ADD COLUMN password_hash TEXT"))
    for table in ("resumes", "interviews"):
        columns = {column["name"] for column in inspector.get_columns(table)}
        if "user_id" not in columns:
            with engine.begin() as connection:
                connection.execute(text(f"ALTER TABLE {table} ADD COLUMN user_id INTEGER"))
    existing_indexes = {index["name"] for index in inspector.get_indexes("resumes")}
    if "ix_resumes_user_id" not in existing_indexes:
        with engine.begin() as connection:
            connection.execute(text("CREATE INDEX ix_resumes_user_id ON resumes (user_id)"))
    existing_indexes = {index["name"] for index in inspector.get_indexes("interviews")}
    if "ix_interviews_user_id" not in existing_indexes:
        with engine.begin() as connection:
            connection.execute(text("CREATE INDEX ix_interviews_user_id ON interviews (user_id)"))
