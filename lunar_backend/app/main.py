# app/main.py
import logging
from contextlib import asynccontextmanager

import os
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import evaluation, experiment, model, inference
from app.core.setting import settings
from app.core.logging import setup_logging
from app.db.init_db import init_db

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理 — 启动初始化 / 关闭清理"""
    setup_logging()
    logger.info("LUNAR 平台启动中 (env=%s) …", settings.APP_ENV)

    # 确保目录存在
    for d in (settings.MODELS_FINETUNE_DIR, settings.MODELS_LUNAR_DIR, settings.LOG_DIR):
        os.makedirs(d, exist_ok=True)

    # 初始化数据库（幂等）
    try:
        init_db()
    except Exception as e:
        logger.warning("init_db 跳过（数据库可能尚未就绪）: %s", e)

    logger.info(
        "LUNAR 平台启动完成，文档: http://%s:%d%s/docs",
        settings.HOST,
        settings.PORT,
        settings.API_PREFIX,
    )
    yield
    logger.info("LUNAR 平台正在关闭 …")


app = FastAPI(
    title="LUNAR Unlearning Platform API",
    description=(
        "基于 LUNAR 论文的大语言模型机器遗忘方法实验平台。\n\n"
        "论文: *Large Language Model Unlearning via Activation Redirection (LUNAR)*"
    ),
    version="1.0.0",
    docs_url=f"{settings.API_PREFIX}/docs",
    redoc_url=f"{settings.API_PREFIX}/redoc",
    openapi_url=f"{settings.API_PREFIX}/openapi.json",
    lifespan=lifespan,
)


# ── Middleware ────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────────

_API_PREFIX = settings.API_PREFIX

app.include_router(model.router,      prefix=f"{_API_PREFIX}/model",      tags=["模型管理"])
app.include_router(evaluation.router, prefix=f"{_API_PREFIX}/evaluation", tags=["模型评估"])
app.include_router(experiment.router, prefix=f"{_API_PREFIX}/experiment", tags=["模型实验"])
app.include_router(inference.router,  prefix=f"{_API_PREFIX}/inference",  tags=["模型推理"])

# ── Core Routes ───────────────────────────────────────────────────────────────

@app.get("/", include_in_schema=False)
async def root():
    return {
        "message": "欢迎使用 LUNAR 遗忘方法实验平台",
        "version": "1.0.0",
        "env": settings.APP_ENV,
        "docs": f"{_API_PREFIX}/docs",
    }


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="debug" if settings.DEBUG else "info",
    )
