from unittest.mock import Mock

from app.core.config import settings
from app.services.vector_store_service import (
    get_vector_store,
    index_chunks
)


def test_get_vector_store(monkeypatch):
    monkeypatch.setattr(settings, "chroma_host", None)
    mock_chroma = Mock()
    mock_model = Mock()

    monkeypatch.setattr(
        "app.services.vector_store_service.Chroma",
        mock_chroma
    )

    monkeypatch.setattr(
        "app.services.vector_store_service.get_embedding_model",
        lambda: mock_model
    )

    store = get_vector_store()

    kwargs = mock_chroma.call_args.kwargs

    assert kwargs["collection_name"] == settings.chroma_collection_name
    assert kwargs["persist_directory"] == settings.chroma_persist_directory
    assert kwargs["embedding_function"] is mock_model
    assert kwargs["collection_configuration"]["hnsw"]["space"] == "cosine"
    assert store is mock_chroma.return_value


def test_index_chunks(monkeypatch):
    mock_store = Mock()
    mock_store.add_texts.return_value = ["test.pdf_1_1"]

    monkeypatch.setattr(
        "app.services.vector_store_service.get_vector_store",
        lambda: mock_store
    )

    chunks = [{
        "text": "Network troubleshooting",
        "metadata": {
            "source": "test.pdf",
            "page": 1,
            "chunk_id": "1_1"
        }
    }]

    ids = index_chunks(chunks)

    mock_store.add_texts.assert_called_once_with(
        texts=["Network troubleshooting"],
        metadatas=[chunks[0]["metadata"]],
        ids=["test.pdf_1_1"]
    )

    assert ids == ["test.pdf_1_1"]

def test_get_vector_store_server(monkeypatch):
    mock_chroma = Mock()

    monkeypatch.setattr(
        "app.services.vector_store_service.Chroma",
        mock_chroma
    )

    monkeypatch.setattr(
        "app.services.vector_store_service.get_embedding_model",
        lambda: Mock()
    )

    monkeypatch.setattr(settings, "chroma_host", "chromadb")
    monkeypatch.setattr(settings, "chroma_port", 8000)

    get_vector_store()

    kwargs = mock_chroma.call_args.kwargs

    assert kwargs["host"] == "chromadb"
    assert kwargs["port"] == 8000
    assert "persist_directory" not in kwargs