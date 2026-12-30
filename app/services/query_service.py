from sqlalchemy.orm import Session
from groq import APIError

from app.models.query import Query
from app.services.rag_service import generate_answer
from app.core.exceptions import AppException


def execute_query(db: Session, user_id: int, question: str) -> dict:
    try:
        result = generate_answer(question)
    except APIError as exc:
        raise AppException("LLM service unavailable", 503) from exc

    query = Query(
        userid=user_id,
        question=question,
        answer=result["answer"]
    )

    db.add(query)
    db.commit()
    db.refresh(query)

    return {
        "id": query.id,
        "question": query.question,
        "answer": query.answer,
        "sources": result["sources"],
        "created_at": query.created_at
    }