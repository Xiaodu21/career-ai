"""把本地 SQLite（backend/career_ai.db）里的数据搬到云端 PostgreSQL（Supabase）。

前提：`backend/.env` 里的 DATABASE_URL 已经指向云端库（postgresql://...）。
用法（在 backend 目录下）：
    python scripts/migrate_sqlite_to_supabase.py
    python scripts/migrate_sqlite_to_supabase.py --sqlite path/to/career_ai.db

脚本是幂等的：按主键 merge，重复执行不会产生重复行，最后会把自增序列对齐到
当前最大 id，保证后续新建记录不会主键冲突。
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.database import Base, describe_database, engine as target_engine  # noqa: E402
from app.models import Interview, InterviewAnswer, Resume  # noqa: E402

MODELS = (Resume, Interview, InterviewAnswer)  # 顺序要满足外键：面试在前、回答在后


def fix_sequence(session: Session, table: str, pk: str = "id") -> None:
    """把 PostgreSQL 的自增序列推到 max(id)+1，避免迁移后新增记录主键冲突。"""
    session.execute(
        text(
            f"SELECT setval(pg_get_serial_sequence('{table}', '{pk}'), "
            f"COALESCE((SELECT MAX({pk}) FROM {table}), 0) + 1, false)"
        )
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--sqlite",
        default=str(Path(__file__).resolve().parents[1] / "career_ai.db"),
        help="本地 SQLite 文件路径，默认 backend/career_ai.db",
    )
    args = parser.parse_args()

    sqlite_path = Path(args.sqlite)
    if not sqlite_path.exists():
        print(f"[失败] 找不到 SQLite 文件：{sqlite_path}")
        return 1

    if target_engine.url.get_backend_name() == "sqlite":
        print("[失败] 当前 DATABASE_URL 还是 SQLite，请先把 backend/.env 改成云端 PostgreSQL 连接串")
        return 1

    print(f"源库：SQLite {sqlite_path}")
    print(f"目标：{describe_database()}\n")

    source_engine = create_engine(f"sqlite:///{sqlite_path}")

    # 目标库先建表（幂等）
    Base.metadata.create_all(bind=target_engine)

    total = 0
    with Session(source_engine) as src, Session(target_engine) as dst:
        for model in MODELS:
            rows = src.query(model).order_by(model.id).all()
            for row in rows:
                data = {col.name: getattr(row, col.name) for col in model.__table__.columns}
                # 源库自增 id 为 NULL 时跳过主键，交给目标库生成
                if data.get("id") is None:
                    data.pop("id", None)
                dst.merge(model(**data))
            dst.commit()
            print(f"  {model.__tablename__}: 迁移 {len(rows)} 行")
            total += len(rows)

        for model in MODELS:
            fix_sequence(dst, model.__tablename__)
        dst.commit()

    print(f"\n完成，共 {total} 行。自增序列已对齐。")
    print("现在可以启动后端验证：双击 启动.bat，或 uvicorn app.main:app --reload --port 8000")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
