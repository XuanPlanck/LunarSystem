# 提供模型有关api
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.result import ApiResponse, Result
from app.models.database import Model
from app.models.schemas import ModelIdQuery, PaginationQuery

router = APIRouter()


@router.get("/get", response_model=ApiResponse[Any])
async def get(
    params: ModelIdQuery = Depends(),
    db: Session = Depends(get_db),
) -> ApiResponse[Any]:
    model = db.query(Model).filter(Model.id == params.model_id).first()
    if not model:
        return Result.failure(message="模型不存在")
    return Result.success(data=model._to_dict())

@router.get("/get_all", response_model=ApiResponse[Any])
async def get_all(
    params: PaginationQuery = Depends(),
    db: Session = Depends(get_db),
) -> ApiResponse[Any]:
    q = db.query(Model)
    total = q.count()
    ordered = q.order_by(Model.id.desc())
    if params.page_size is None:
        models = ordered.all()
        total_pages = 1 if total > 0 else 0
    else:
        models = ordered.offset((params.page - 1) * params.page_size).limit(params.page_size).all()
        total_pages = (total + params.page_size - 1) // params.page_size
    return Result.success(data={
        "page": params.page,
        "page_size": params.page_size,
        "total": total,
        "total_pages": total_pages,
        "items": [model._to_dict() for model in models],
    })
