from datetime import datetime
from typing import Annotated
from pydantic import BaseModel, StringConstraints


class QueryRequest(BaseModel):
    question: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=1,
            max_length=1000
        )
    ]


class SourceResponse(BaseModel):
    source: str
    page: int
    chunk_id: str


class QueryResponse(BaseModel):
    id: int
    question: str
    answer: str
    sources: list[SourceResponse]
    created_at: datetime