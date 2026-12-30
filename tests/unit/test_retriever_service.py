from unittest.mock import Mock

from app.core.config import settings
from app.services.retriever_service import get_retriever


def test_get_retriever(monkeypatch):
    mock_store = Mock()

    monkeypatch.setattr(
        "app.services.retriever_service.get_vector_store",
        lambda: mock_store
    )

    retriever = get_retriever()

    mock_store.as_retriever.assert_called_once_with(
        search_type="similarity_score_threshold",
        search_kwargs={
            "k": settings.retriever_top_k,
            "score_threshold": settings.retriever_score_threshold,
            "filter": {
                "$and": [
                    {"page": {"$gte": 16}},
                    {"page": {"$lte": 194}}
                ]
            }
        }
    )

    assert retriever is mock_store.as_retriever.return_value