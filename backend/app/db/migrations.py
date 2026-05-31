"""轻量数据库迁移工具。

当前项目主要通过 SQLAlchemy `create_all` 初始化表结构，但 `create_all`
不会为已存在表自动补列，因此这里补充最小化迁移能力，用于在开发/演示环境
下自动修复历史库缺少的新字段。

当前内置迁移：
- detection_records.mask_image_key
- detection_records.original_image_key
- detection_records.result_image_key
"""

from __future__ import annotations

import logging

from sqlalchemy import inspect, text
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)


def _get_existing_columns(engine: Engine, table_name: str) -> set[str]:
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())
    if table_name not in table_names:
        return set()
    return {column["name"] for column in inspector.get_columns(table_name)}


def _add_column_if_missing(
    engine: Engine,
    table_name: str,
    column_name: str,
    sql_type: str = "VARCHAR(500)",
) -> bool:
    columns = _get_existing_columns(engine, table_name)
    if not columns:
        logger.info("Skip migration for table %s: table not found.", table_name)
        return False
    if column_name in columns:
        return False

    sql = text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {sql_type}")
    with engine.begin() as conn:
        conn.execute(sql)

    logger.info("Added column %s.%s", table_name, column_name)
    return True


def migrate_detection_record_storage_columns(engine: Engine) -> list[str]:
    changed: list[str] = []

    if _add_column_if_missing(engine, "detection_records", "original_image_key"):
        changed.append("detection_records.original_image_key")
    if _add_column_if_missing(engine, "detection_records", "result_image_key"):
        changed.append("detection_records.result_image_key")
    if _add_column_if_missing(engine, "detection_records", "mask_image_key"):
        changed.append("detection_records.mask_image_key")

    return changed


def run_startup_migrations(engine: Engine) -> list[str]:
    """运行项目启动阶段允许自动执行的轻量迁移。"""
    changes: list[str] = []
    changes.extend(migrate_detection_record_storage_columns(engine))
    if changes:
        logger.info("Startup migrations applied: %s", ", ".join(changes))
    else:
        logger.info("No startup migrations required.")
    return changes
