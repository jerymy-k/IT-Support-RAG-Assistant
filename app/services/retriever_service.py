from app.core.config import settings
from app.services.vector_store_service import get_vector_store


def get_retriever():
    vector_store = get_vector_store()

    return vector_store.as_retriever(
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