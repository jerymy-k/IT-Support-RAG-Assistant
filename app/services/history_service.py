from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.query import Query
from app.core.exceptions import AppException


def get_history(
    db: Session,
    user_id: int,
    page: int,
    page_size: int
) -> dict:

    offset = (page - 1) * page_size

    total = db.scalar(
        select(func.count())
        .select_from(Query)
        .where(Query.userid == user_id)
    )

    items = db.scalars(
        select(Query)
        .where(Query.userid == user_id)
        .order_by(Query.created_at.desc(), Query.id.desc())
        .offset(offset)
        .limit(page_size)
    ).all()

    return {
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size
    }


def get_query_by_id(
    db: Session,
    user_id: int,
    query_id: int
) -> Query:

    query = db.scalar(
        select(Query).where(
            Query.id == query_id,
            Query.userid == user_id
        )
    )

    if query is None:
        raise AppException("Query not found", 404)

    return query