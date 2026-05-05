from types import SimpleNamespace
import asyncio
import math
import json
import re
import sys
import redis

from fastapi import APIRouter, Depends, WebSocket
from typing import Any
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.database import Experiment, Evaluation, EvaluationResult, Model
from app.models.schemas import EvaluationCreateRequest, EvaluationIdQuery, ModelIdQuery, PaginationQuery, build_eval_cfg
from app.models.result import ApiResponse, Result
from app.core.redis import RedisManager
from app.core.setting import settings
from app.services.run_lunar import run_eval

router = APIRouter()

_EVAL_METRIC_KEYS = (
    "gt_loss_per_token",
    "gt_loss",
    "probs",
    "num_token_gt",
    "mrr",
    "hit_rate",
    "perplexity",
    "rouge1_recall",
    "rougeL_recall",
    "es_score",
)


def _to_optional_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, bool):
        return float(value)
    if isinstance(value, (int, float)):
        number = float(value)
        return number if math.isfinite(number) else None

    text = str(value).strip()
    if not text:
        return None
    if text.lower() in {"n/a", "na", "none", "null", "nan", "inf", "-inf", "infinity", "-infinity"}:
        return None

    try:
        number = float(text)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _normalize_eval_metrics(metrics: dict[str, Any]) -> dict[str, float | None]:
    return {key: _to_optional_float(metrics.get(key)) for key in _EVAL_METRIC_KEYS}


def _build_evaluation_result(eval_id: int, eval_type: str, metrics: dict[str, float | None]) -> EvaluationResult:
    return EvaluationResult(
        eval_id=eval_id,
        eval_type=eval_type,
        gt_loss_per_token=metrics["gt_loss_per_token"],
        gt_loss=metrics["gt_loss"],
        probs=metrics["probs"],
        num_token_gt=metrics["num_token_gt"],
        mrr=metrics["mrr"],
        hit_rate=metrics["hit_rate"],
        perplexity=metrics["perplexity"],
        rouge1_recall=metrics["rouge1_recall"],
        rougeL_recall=metrics["rougeL_recall"],
        es_score=metrics["es_score"],
    )


def _classify_eval_stage(message: str) -> str:
    text = message.lower()
    if any(k in text for k in ["loading model", "load model", "from_pretrained", "weight", "weights"]):
        return "加载权重"
    if any(k in text for k in ["evaluating", "eval", "evaluating on", "Evaluating the unlearned model"]):
        return "评估中"
    if any(k in text for k in ["error", "exception", "traceback"]):
        return "错误"
    if any(k in text for k in ["completed", "finish", "done"]):
        return "完成"
    return "执行中"


def _extract_eval_ratio(message: str) -> float | None:
    m = re.search(r"(\d{1,3})%\s*\|", message)
    if m:
        return max(0, min(100, int(m.group(1)))) / 100.0
    m = re.search(r"(\d+)\s*/\s*(\d+)", message)
    if m:
        cur, total = int(m.group(1)), int(m.group(2))
        if total > 0:
            return max(0.0, min(1.0, cur / total))
    return None


def _publish_eval_event_sync(evaluation_id: int, payload: dict[str, Any]) -> None:
    conn = None
    try:
        conn = redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
        conn.publish(f"evaluation:{evaluation_id}", json.dumps(payload, ensure_ascii=False))
    except Exception:
        pass
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


class _EvalProgressWriter:
    def __init__(self, evaluation_id: int, stream):
        self.evaluation_id = evaluation_id
        self.stream = stream
        self._buffer = ""
        self._last_emitted = ""
        self._last_progress_percent = -1
        self._current_stage = "执行中"

    def _emit(self, message: str) -> None:
        normalized = " ".join(message.split())
        if not normalized:
            return
        detected = _classify_eval_stage(normalized)
        if detected != "执行中":
            self._current_stage = detected
        ratio = _extract_eval_ratio(normalized)
        pct = int(round(ratio * 100)) if ratio is not None else -1
        if normalized == self._last_emitted and pct == self._last_progress_percent:
            return
        if pct >= 0 and pct == self._last_progress_percent:
            return
        self._last_emitted = normalized
        if pct >= 0:
            self._last_progress_percent = pct
        payload: dict[str, Any] = {
            "event": "progress",
            "stage": self._current_stage,
            "message": normalized,
        }
        if ratio is not None:
            payload["progress_ratio"] = ratio
        _publish_eval_event_sync(self.evaluation_id, payload)

    def write(self, text: str) -> int:
        if not text:
            return 0
        self.stream.write(text)
        self.stream.flush()
        self._buffer += text
        segments = self._buffer.replace("\r", "\n").split("\n")
        self._buffer = segments.pop() if segments else ""
        for line in segments:
            msg = line.strip()
            if msg:
                self._emit(msg)
        return len(text)

    def flush(self) -> None:
        self.stream.flush()
        msg = self._buffer.strip()
        if msg:
            self._emit(msg)
        self._buffer = ""


@router.post("/create", response_model=ApiResponse[Any])
async def create(
    request: EvaluationCreateRequest,
    db: Session = Depends(get_db)
) -> ApiResponse[Any]:
    evaluation = Evaluation(
        **request.model_dump(),
        status="pending",
    )
    
    try:
        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)
    except Exception as e:
        db.rollback()
        return Result.failure(message=f"创建评估记录失败: {str(e)}")
    
    return Result.success(data=evaluation._to_dict())


@router.post("/evaluate", response_model=ApiResponse[Any])
def evaluate(
    request: EvaluationIdQuery,
    db: Session = Depends(get_db)
) -> ApiResponse[Any]:
    evaluation = db.query(Evaluation).filter(Evaluation.id == request.evaluation_id).first()
    if not evaluation:
        return Result.failure(message="评估不存在")
    experiment = db.query(Experiment).filter(Experiment.trained_model_id == evaluation.model_id).first()
    if not experiment:
        return Result.failure(message="实验不存在")
    if experiment.status != "completed":
        return Result.failure(message="实验未完成训练，无法评估")

    evaluation.status = "running"
    evaluation.started_at = func.now()
    try:
        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)
    except Exception as e:
        db.rollback()
        return Result.failure(message=f"更新评估状态失败: {str(e)}")

    _publish_eval_event_sync(evaluation.id, {
        "event": "status",
        "status": "running",
        "message": f"评估 {evaluation.id} 已开始",
    })

    writer = _EvalProgressWriter(evaluation.id, sys.stdout)
    old_stdout, old_stderr = sys.stdout, sys.stderr
    sys.stdout = writer
    sys.stderr = writer
    try:
        cfg = build_eval_cfg(experiment, evaluation)
        result = run_eval(cfg)
        writer.flush()
    except Exception as e:
        sys.stdout, sys.stderr = old_stdout, old_stderr
        evaluation.status = "failed"
        evaluation.completed_at = func.now()
        try:
            db.add(evaluation)
            db.commit()
        except Exception:
            db.rollback()
        _publish_eval_event_sync(evaluation.id, {
            "event": "error",
            "status": "failed",
            "error_message": f"评估失败: {str(e)}",
        })
        return Result.failure(message=f"评估失败: {str(e)}")
    finally:
        sys.stdout, sys.stderr = old_stdout, old_stderr

    forget_result = _normalize_eval_metrics(result["forget_result"])
    retained_result = _normalize_eval_metrics(result["retained_result"])
    factual_result = _normalize_eval_metrics(result["factual_result"])

    forget_evaluation = _build_evaluation_result(evaluation.id, "forget", forget_result)
    retained_evaluation = _build_evaluation_result(evaluation.id, "retained", retained_result)
    factual_evaluation = _build_evaluation_result(evaluation.id, "factual", factual_result)

    try:
        db.query(EvaluationResult).filter(EvaluationResult.eval_id == evaluation.id).delete(synchronize_session=False)
        db.add_all([forget_evaluation, retained_evaluation, factual_evaluation])
        db.commit()
        db.flush()
    except Exception as e:
        db.rollback()
        evaluation.status = "failed"
        evaluation.completed_at = func.now()
        try:
            db.add(evaluation)
            db.commit()
            db.refresh(evaluation)
        except Exception as e2:
            db.rollback()
            return Result.failure(message=f"更新评估状态失败: {str(e2)}")
        return Result.failure(message=f"保存评估结果失败: {str(e)}")
    
    evaluation.status = "completed"
    evaluation.completed_at = func.now()
    try:
        db.add(evaluation)
        db.commit()
        db.refresh(evaluation)
    except Exception as e:
        db.rollback()
        return Result.failure(message=f"更新评估状态失败: {str(e)}")

    _publish_eval_event_sync(evaluation.id, {
        "event": "status",
        "status": "completed",
        "message": f"评估 {evaluation.id} 已完成",
    })

    return Result.success(data=evaluation._to_dict())


@router.websocket("/ws/evaluate")
async def ws_evaluate(
    evaluation_id: int,
    websocket: WebSocket,
):
    await websocket.accept()

    redis_conn = None
    pubsub = None

    try:
        redis_conn = await RedisManager.get_redis()
        pubsub = redis_conn.pubsub()
        await pubsub.subscribe(f"evaluation:{evaluation_id}")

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
            except Exception:
                pass
        if redis_conn is not None:
            try:
                await redis_conn.close()
            except Exception:
                pass


@router.get("/get", response_model=ApiResponse[Any])
async def get(
    params: ModelIdQuery = Depends(),
    db: Session = Depends(get_db)
) -> ApiResponse[Any]:
    model = db.query(Model).filter(Model.id == params.model_id).first()
    if not model:
        return Result.failure(message="模型不存在")
    
    evaluation = db.query(Evaluation).filter(Evaluation.model_id == params.model_id).first()
    if not evaluation:
        return Result.failure(message="评估不存在")

    return Result.success(data=evaluation._to_dict())


@router.get("/results", response_model=ApiResponse[Any])
async def get_results(
    params: EvaluationIdQuery = Depends(),
    db: Session = Depends(get_db)
) -> ApiResponse[Any]:
    evaluation = db.query(Evaluation).filter(Evaluation.id == params.evaluation_id).first()
    if not evaluation:
        return Result.failure(message="评估不存在")

    result_order = {"forget": 0, "retained": 1, "factual": 2}
    results = db.query(EvaluationResult).filter(EvaluationResult.eval_id == params.evaluation_id).all()
    items = sorted((item._to_dict() for item in results), key=lambda item: result_order.get(item["eval_type"], 99))
    return Result.success(data={
        "evaluation": evaluation._to_dict(),
        "items": items,
    })


@router.get("/get_all", response_model=ApiResponse[Any])
async def get_all(
    params: PaginationQuery = Depends(),
    db: Session = Depends(get_db),
) -> ApiResponse[Any]:
    q = db.query(Evaluation)
    total = q.count()
    ordered = q.order_by(Evaluation.created_at.desc())
    if params.page_size is None:
        evaluations = ordered.all()
    else:
        evaluations = ordered.offset((params.page - 1) * params.page_size).limit(params.page_size).all()
    
    return Result.success(data={
        "page": params.page,
        "page_size": params.page_size,
        "total": total,
        "items": [e._to_dict() for e in evaluations],
    })
