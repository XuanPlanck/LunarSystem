# app/db/init_db.py
"""
数据库初始化 — 种子数据
系统启动时调用一次，若记录已存在则跳过（幂等）。
"""
import json
import logging
from pathlib import Path

from pydantic import BaseModel

from app.core.setting import settings
from app.db.session import SessionLocal
from app.models.database import Model

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[2]


class SeedFinetuneModel(BaseModel):
    model_type: str = "finetune"
    model_name: str
    model_family: str
    model_path: str
    data_name: str


def _load_finetune_model_seeds() -> list[SeedFinetuneModel]:
    seed_file = Path(settings.INITIAL_FINETUNE_MODELS_FILE)
    if not seed_file.is_absolute():
        seed_file = BASE_DIR / seed_file

    if not seed_file.exists():
        logger.info("未找到 finetune 模型种子文件，跳过初始化: %s", seed_file)
        return []

    payload = json.loads(seed_file.read_text(encoding="utf-8"))
    return [SeedFinetuneModel(**item) for item in payload]


def _seed_finetune_models(db) -> None:
    configured_models = _load_finetune_model_seeds()
    if not configured_models:
        logger.info("未配置 finetune 模型种子，跳过模型初始化")
        return

    inserted = 0
    updated = 0

    for seed in configured_models:
        existing = db.query(Model).filter(Model.model_path == seed.model_path).first()
        if existing:
            changed = False
            if existing.model_name != seed.model_name:
                existing.model_name = seed.model_name
                changed = True
            if existing.model_family != seed.model_family:
                existing.model_family = seed.model_family
                changed = True
            if existing.model_type != seed.model_type:
                existing.model_type = seed.model_type
                changed = True
            if existing.model_path != seed.model_path:
                existing.model_path = seed.model_path
                changed = True
            if existing.data_name != seed.data_name:
                existing.data_name = seed.data_name
                changed = True
            if changed:
                db.add(existing)
                updated += 1
            continue

        db.add(
            Model(
                model_type=seed.model_type,
                model_name=seed.model_name,
                model_family=seed.model_family,
                model_path=seed.model_path,
                data_name=seed.data_name,
            )
        )
        inserted += 1

    db.commit()
    logger.info("finetune 模型种子初始化完成: 新增 %s 条，更新 %s 条", inserted, updated)


def init_db() -> None:
    """幂等地初始化种子数据，可在 main.py lifespan 中调用"""
    db = SessionLocal()
    try:
        _seed_finetune_models(db)
        logger.info("init_db 完成")
    except Exception:
        db.rollback()
        logger.exception("init_db 失败，已回滚")
        raise
    finally:
        db.close()
