from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.user import User
from app.api.dependencies import get_current_user
from app.schemas.query import QueryRequest, QueryResponse
from app.services.query_service import execute_query


router = APIRouter(tags=["RAG"])


@router.post("/query", response_model=QueryResponse)
def query(
    data: QueryRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return execute_query(db, user.id, data.question)