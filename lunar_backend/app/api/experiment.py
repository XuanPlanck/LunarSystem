from typing import Any
import contextlib
import json
import sys
import redis

from fastapi import APIRouter, Depends, WebSocket
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.database import Experiment, Model
from app.models.schemas import ExperimentCreateRequest, ExperimentIdQuery, PaginationQuery, build_forget_cfg
from app.models.result import ApiResponse, Result
from app.core.redis import RedisManager
from app.core.setting import settings
from app.services.run_lunar import run_forget

router = APIRouter()


def _publish_training_event_sync(experiment_id: int, payload: dict[str, Any]) -> None:
    conn = None
    try:
        conn = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        conn.publish(f"training:{experiment_id}", json.dumps(payload, ensure_ascii=False))
    except Exception:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


class _TrainingProgressWriter:
    def __init__(self, experiment_id: int, stream):
        self.experiment_id = experiment_id
        self.stream = stream
        self._buffer = ""
        self._last_emitted = ""

    def _emit_progress(self, message: str) -> None:
        normalized = " ".join(str(message or "").split())
        if not normalized:
            return
        if normalized == self._last_emitted:
            return

        self._last_emitted = normalized
        _publish_training_event_sync(self.experiment_id, {
            "event": "message",
            "message": normalized,
        })

    def write(self, text: str) -> int:
        if not text:
            return 0
        self.stream.write(text)
        self.stream.flush()

        self._buffer += text
        segments = self._buffer.replace("\r", "\n").split("\n")
        self._buffer = segments.pop() if segments else ""
        for line in segments:
            message = line.strip()
            if not message:
                continue
            self._emit_progress(message)
        return len(text)

    def flush(self) -> None:
        self.stream.flush()
        message = self._buffer.strip()
        if message:
            self._emit_progress(message)
        self._buffer = ""


@router.post("/create", response_model=ApiResponse[Any])
async def create(
    request: ExperimentCreateRequest,
    db: Session = Depends(get_db),
) -> ApiResponse[Any]:
    experiment = Experiment(
        **request.model_dump(),
        status="pending",
    )

    try:
        db.add(experiment)
        db.commit()
        db.refresh(experiment)
    except Exception as e:
        db.rollback()
        return Result.failure(message=f"创建实验记录失败: {str(e)}")
    
    return Result.success(data=experiment._to_dict())


@router.post("/train", response_model=ApiResponse[Any])
def train(
    request: ExperimentIdQuery,
    db: Session = Depends(get_db)
) -> ApiResponse[Any]:
    experiment_id = request.experiment_id
    experiment = db.query(Experiment).filter(Experiment.id == experiment_id).first()
    if not experiment:
        return Result.failure(message="实验不存在")
    
    experiment.status = "running"
    experiment.started_at = func.now()

    try:
        db.add(experiment)
        db.commit()
        db.refresh(experiment)
    except Exception as e:
        db.rollback()
        return Result.failure(message=f"更新实验状态失败: {str(e)}")

    _publish_training_event_sync(experiment_id, {
        "event": "status",
        "status": "running",
        "message": f"实验 {experiment_id} 已进入训练中",
    })

    try:
        cfg = build_forget_cfg(experiment)
        writer = _TrainingProgressWriter(experiment_id, sys.stdout)
        with contextlib.redirect_stdout(writer), contextlib.redirect_stderr(writer):
            trained_model = run_forget(cfg)
        writer.flush()
    except Exception as e:
        experiment.status = "failed"
        experiment.completed_at = func.now()
        try:
            db.add(experiment)
            db.commit()
        except Exception:
            db.rollback()
            return Result.failure(message="训练执行失败")

        _publish_training_event_sync(experiment_id, {
            "event": "error",
            "status": "failed",
            "error_message": f"训练执行失败: {str(e)}",
        })
        return Result.failure(message=f"训练执行失败: {str(e)}")

    trained_model = Model(
        model_type="lunar",
        model_name=trained_model["model_name"],
        model_family=trained_model["model_family"],
        model_path=trained_model["model_path"],
        data_name=experiment.data_name,
    )
    try:
        db.add(trained_model)
        db.flush()
        experiment.trained_model_id = trained_model.id
        experiment.trained_model_name = trained_model.model_name
        experiment.trained_model_family = trained_model.model_family
        experiment.trained_model_path = trained_model.model_path
        experiment.trained_data_name = trained_model.data_name
        db.add(experiment)
        db.flush()
        db.commit()
    except Exception as e:
        db.rollback()
        experiment.status = "failed"
        experiment.completed_at = func.now()
        try:
            db.add(experiment)
            db.commit()
        except Exception:
            db.rollback()
            return Result.failure(message=f"更新实验状态失败: {str(e)}")
        return Result.failure(message=f"保存训练结果失败: {str(e)}")
    
    experiment.status = "completed"
    experiment.completed_at = func.now()
    
    try:
        db.add(experiment)
        db.commit()
        db.flush()
    except Exception as e:
        db.rollback()
        return Result.failure(message=f"更新实验完成状态失败: {str(e)}")

    _publish_training_event_sync(experiment_id, {
        "event": "status",
        "status": "completed",
        "message": f"实验 {experiment_id} 训练完成",
        "result": trained_model._to_dict(),
    })
    
    return Result.success(data=trained_model._to_dict())


@router.get("/get_all", response_model=ApiResponse[Any])
async def get_all(
    params: PaginationQuery = Depends(),
    db: Session = Depends(get_db),
) -> ApiResponse[Any]:
    q = db.query(Experiment)
    total = q.count()
    ordered = q.order_by(Experiment.created_at.desc())
    if params.page_size is None:
        experiments = ordered.all()
    else:
        experiments = ordered.offset((params.page - 1) * params.page_size).limit(params.page_size).all()
    
    return Result.success(data={
        "page": params.page,
        "page_size": params.page_size,
        "total": total,
        "items": [e._to_dict() for e in experiments],
    })


@router.get("/get", response_model=ApiResponse[Any])
async def get(
    params: ExperimentIdQuery = Depends(),
    db: Session = Depends(get_db),
) -> ApiResponse[Any]:
    exp = db.query(Experiment).filter(Experiment.id == params.experiment_id).first()
    if not exp:
        return Result.failure(message="实验不存在")
    return Result.success(data=exp._to_dict())


@router.websocket("/ws/train")
async def ws_train(
    experiment_id: int,
    websocket: WebSocket 
):
    await websocket.accept()

    redis_conn = None
    pubsub = None

    try:
        redis_conn = await RedisManager.get_redis()
        pubsub = redis_conn.pubsub()
        await pubsub.subscribe(f"training:{experiment_id}")
    
        async for message in pubsub.listen():
            if message is None or message.get("type") != "message":
                continue
            await websocket.send_text(message.get("data", ""))
    except Exception as e:
        await websocket.send_text(f"Error: {str(e)}")
        raise e
    finally:
        if pubsub is not None:
            try:
                await pubsub.close()
            except Exception as e:
                pass
        if redis_conn is not None:
            try:
                await redis_conn.close()
            except Exception as e:
                pass