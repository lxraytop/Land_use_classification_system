"""应用启动时初始化数据库表（开发环境；生产建议用 docker init SQL）。"""
import logging

from app.db.base import Base
from app.db import models  # noqa: F401 — 注册 ORM 映射
from app.db.migrations import run_startup_migrations
from app.db.session import engine

logger = logging.getLogger(__name__)


def init_database() -> None:
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables ensured (create_all).")
        run_startup_migrations(engine)
    except Exception as exc:
        logger.warning("Database create_all or startup migrations skipped/failed: %s", exc)
