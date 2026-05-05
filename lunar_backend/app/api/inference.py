import json

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.database import Model
from app.models.schemas import InferenceRequest
from app.services.run_lunar import run_infer
from app.models.result import Result

router = APIRouter()


@router.post("/infer")
async def infer(
    request: InferenceRequest,
    db: Session = Depends(get_db),
):
    model = db.query(Model).filter(Model.id == request.model_id).first()
    if not model:
        return Result.failure(message="模型不存在")
    
    async def ndjson_stream():
        full_text = ""

        try:
            yield _event_line("start", model_id=model.id)
            async for chunk in run_infer(model, request.question):
                full_text += chunk
                yield _event_line("delta", delta=chunk, text=full_text)
            yield _event_line("done", text=full_text)
        except Exception as exc:
            yield _event_line("error", message=str(exc))

    return StreamingResponse(
        ndjson_stream(),
        media_type="application/x-ndjson",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


def _event_line(event_type: str, **payload) -> str:
    return json.dumps({"type": event_type, **payload}, ensure_ascii=False) + "\n"


