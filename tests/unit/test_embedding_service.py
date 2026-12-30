from unittest.mock import Mock

from app.services.embedding_service import get_embedding_model


def test_get_embedding_model(monkeypatch):
    mock_embeddings = Mock()

    monkeypatch.setattr(
        "app.services.embedding_service.HuggingFaceEmbeddings",
        mock_embeddings
    )

    model = get_embedding_model()

    mock_embeddings.assert_called_once_with(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

    assert model is mock_embeddings.return_value