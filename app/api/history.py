from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.api.dependencies import get_current_user
from app.schemas.history import HistoryItem, HistoryResponse
from app.services.history_service import get_history, get_query_by_id


router = APIRouter(prefix="/history", tags=["History"])


@router.get("", response_model=HistoryResponse)
def history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_history(db, user.id, page, page_size)


@router.get("/{query_id}", response_model=HistoryItem)
def history_detail(
    query_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return get_query_by_id(db, user.id, query_id)