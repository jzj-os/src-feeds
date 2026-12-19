"""幂等迁移:analysis 表补覆盖索引 idx_analysis_doc_status_id (doc_id, status, id)。

背景(202612190050 hotfix):latest_ok_analysis_ids 的 GROUP BY doc_id 在
1456 万行无覆盖索引时 >300s 超时,荐文接口挂。mini 已于 2026-12-19 凌晨
手工 DDL 补索引(>300s → 6.55s);本脚本把该索引固化进代码真源,供
其余环境(开发机等)幂等补齐。

MySQL 上查 information_schema,索引不存在才 ALTER(在线 DDL,无锁);
SQLite 由 create_all 建表自带,直接跳过。用法:

    set -a && source .env && set +a
    uv run python scripts/migration/20261219_analysis_covering_index.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from sqlalchemy import text

from app.db import engine

INDEX_NAME = "idx_analysis_doc_status_id"


def index_exists(conn) -> bool:
    row = conn.execute(
        text(
            "SELECT COUNT(*) FROM information_schema.STATISTICS "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'analysis' "
            "AND INDEX_NAME = :n"
        ),
        {"n": INDEX_NAME},
    ).scalar()
    return bool(row)


def main() -> int:
    dialect = engine.url.get_backend_name()
    if dialect != "mysql":
        print(f"方言 {dialect} 无需迁移(create_all 自带新索引),跳过")
        return 0
    with engine.begin() as conn:
        if index_exists(conn):
            print(f"analysis.{INDEX_NAME} 已存在,跳过")
            return 0
        conn.execute(
            text(
                f"ALTER TABLE analysis ADD INDEX {INDEX_NAME} (doc_id, status, id), "
                "ALGORITHM=INPLACE, LOCK=NONE"
            )
        )
        print(f"analysis.{INDEX_NAME} 已添加(在线 DDL,大表耗时数分钟属正常)")
    print("迁移完成")
    return 0


if __name__ == "__main__":
    sys.exit(main())
