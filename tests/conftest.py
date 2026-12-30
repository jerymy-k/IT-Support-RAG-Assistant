import pytest

from app.services.embedding_service import get_embedding_model
from app.services.vector_store_service import get_vector_store


@pytest.fixture(autouse=True)
def clear_service_caches():
    get_vector_store.cache_clear()
    get_embedding_model.cache_clear()

    yield

    get_vector_store.cache_clear()
    get_embedding_model.cache_clear()