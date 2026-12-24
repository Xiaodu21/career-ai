"""数据库自检：打印当前实际连的是哪个库、有哪些表、多少行数据。

用法（在 backend 目录下）：
    python scripts/check_db.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import inspect, text  # noqa: E402

from app.database import SessionLocal, describe_database, engine, init_db  # noqa: E402


def main() -> int:
    print(f"连接目标：{describe_database()}")
    print(f"驱动     ：{engine.url.drivername}")
    print(f"主机     ：{engine.url.host or '-'}:{engine.url.port or '-'}")

    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception as exc:  # noqa: BLE001
        print(f"\n[失败] 连不上数据库：{type(exc).__name__}: {exc}")
        print("排查顺序：1) 密码/连接串是否复制完整  2) 是否选了 Session pooler (5432)")
        print("          3) 项目是否处于暂停(Paused)状态  4) 本机网络能否访问外网")
        return 1

    print("\n[成功] 数据库可连接")

    init_db()
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"已存在的表：{tables or '（无）'}")

    with SessionLocal() as session:
        for table in ("resumes", "interviews", "interview_answers"):
            if table in tables:
                count = session.execute(text(f'SELECT COUNT(*) FROM "{table}"')).scalar()
                print(f"  - {table}: {count} 行")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
