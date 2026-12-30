from unittest.mock import Mock

from langchain_core.documents import Document
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from app.services.rag_service import generate_answer


def test_generate_answer(monkeypatch):
    mock_retriever = Mock()

    mock_retriever.invoke.return_value = [
        Document(
            page_content="Check the Wi-Fi driver.",
            metadata={
                "source": "test.pdf",
                "page": 51,
                "chunk_id": "51_1"
            }
        )
    ]

    fake_llm = RunnableLambda(
        lambda prompt: AIMessage(content="Check the Wi-Fi driver.")
    )

    monkeypatch.setattr(
        "app.services.rag_service.get_retriever",
        lambda: mock_retriever
    )

    monkeypatch.setattr(
        "app.services.rag_service.get_llm",
        lambda: fake_llm
    )

    result = generate_answer("How to fix Wi-Fi?")

    assert result["answer"] == "Check the Wi-Fi driver."
    assert result["sources"][0]["page"] == 51


def test_no_relevant_context(monkeypatch):
    mock_retriever = Mock()
    mock_retriever.invoke.return_value = []

    mock_llm = Mock()

    monkeypatch.setattr(
        "app.services.rag_service.get_retriever",
        lambda: mock_retriever
    )

    monkeypatch.setattr(
        "app.services.rag_service.get_llm",
        mock_llm
    )

    result = generate_answer("How to bake a cake?")

    assert result["sources"] == []
    assert result["answer"] == "No relevant information found in the handbook."

    mock_llm.assert_not_called()