from types import SimpleNamespace

import pytest

from app.services.chunking_service import create_chunks


@pytest.fixture
def mock_tokenizer(monkeypatch):
    monkeypatch.setattr(
        "app.services.chunking_service.AutoTokenizer.from_pretrained",
        lambda *args, **kwargs: SimpleNamespace(
            tokenize=lambda text: text.split()
        )
    )


def test_create_chunks(mock_tokenizer):
    pages = [{
        "text": "one two three four five six seven eight nine ten",
        "metadata": {
            "source": "test.pdf",
            "page": 1
        }
    }]

    chunks = create_chunks(
        pages,
        chunk_size=6,
        chunk_overlap=2
    )

    assert len(chunks) > 1

    for index, chunk in enumerate(chunks, start=1):
        assert len(chunk["text"].split()) <= 6
        assert chunk["metadata"]["source"] == "test.pdf"
        assert chunk["metadata"]["page"] == 1
        assert chunk["metadata"]["chunk_id"] == f"1_{index}"


def test_empty_pages(mock_tokenizer):
    assert create_chunks([]) == []