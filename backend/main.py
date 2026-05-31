"""FastAPI 后端应用入口。

该文件负责组装整个后端运行时环境，包括：
1. 启动前确保静态目录存在；
2. 在应用生命周期开始时初始化数据库；
3. 注册统一异常处理与 CORS 中间件；
4. 挂载静态资源目录；
5. 聚合认证、分析、历史、个人中心与平台化路由。
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.auth import router as auth_router
from app.api.detection import router as detection_router
from app.api.history import router as history_router
from app.api.profile import router as profile_router
from app.api.platform_router import router as platform_router
from app.config import settings
from app.core.exceptions import register_exception_handlers
from app.db.bootstrap import init_database
from app.db.session import check_database_connection
from app.utils.file_utils import ensure_directories

# 应用启动前先准备 static、uploads、results 等运行目录，
# 避免首次上传或静态挂载时因目录缺失导致异常。
ensure_directories()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """定义 FastAPI 生命周期钩子。

    在服务启动阶段执行数据库初始化与轻量迁移；
    在 `yield` 之后可扩展关闭阶段的资源回收逻辑。
    """
    init_database()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="土地利用分析与语义分割平台后端 API",
    lifespan=lifespan,
)

register_exception_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=settings.static_dir), name="static")

app.include_router(auth_router, prefix="/api")
app.include_router(profile_router, prefix="/api")
app.include_router(history_router, prefix="/api")
app.include_router(detection_router, prefix="/api")
app.include_router(platform_router, prefix="/api/platform")


@app.get("/")
async def root():
    """返回应用基础信息，用于服务探活与版本确认。"""
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "status": "running",
    }


@app.get("/health")
async def health_check():
    """执行后端健康检查，并附带数据库连接状态。"""
    db_ok = check_database_connection()
    return {
        "status": "healthy" if db_ok else "degraded",
        "database": "connected" if db_ok else "disconnected",
    }


if __name__ == "__main__":
    import uvicorn

    # 允许通过 `python backend/main.py` 直接启动开发环境服务。
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
