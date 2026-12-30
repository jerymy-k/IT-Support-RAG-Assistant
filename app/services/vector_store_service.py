from langchain_chroma import Chroma

from app.core.config import settings
from app.services.embedding_service import get_embedding_model
from functools import lru_cache

@lru_cache(maxsize=1)
def get_vector_store() -> Chroma:

    if settings.chroma_host:
        connection = {
            "host": settings.chroma_host,
            "port": settings.chroma_port
        }
    else:
        connection = {
            "persist_directory": settings.chroma_persist_directory
        }

    return Chroma(
        collection_name=settings.chroma_collection_name,
        embedding_function=get_embedding_model(),
        collection_configuration={
            "hnsw": {"space": "cosine"}
        },
        relevance_score_fn=lambda d: max(0.0, min(1.0, 1 - d)),
        **connection
    )

def index_chunks(chunks: list[dict]) -> list[str]:
    vector_store = get_vector_store()

    return vector_store.add_texts(
        texts=[chunk["text"] for chunk in chunks],
        metadatas=[chunk["metadata"] for chunk in chunks],
        ids=[
            f"{chunk['metadata']['source']}_{chunk['metadata']['chunk_id']}"
            for chunk in chunks
        ]
    )