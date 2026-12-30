from datetime import datetime, timezone
from unittest.mock import Mock

import httpx
import pytest
from groq import APIConnectionError

from app.core.exceptions import AppException
from app.services.query_service import execute_query


def test_execute_query(monkeypatch):
    db = Mock()

    monkeypatch.setattr(
        "app.services.query_service.generate_answer",
        lambda question: {
            "answer": "Check the network connection.",
            "sources": []
        }
    )

    def refresh(query):
        query.id = 1
        query.created_at = datetime.now(timezone.utc)

    db.refresh.side_effect = refresh

    result = execute_query(db, 1, "How to fix Wi-Fi?")

    assert result["id"] == 1
    assert result["question"] == "How to fix Wi-Fi?"
    assert result["answer"] == "Check the network connection."

    saved_query = db.add.call_args.args[0]

    assert saved_query.userid == 1

    db.commit.assert_called_once()


def test_llm_unavailable(monkeypatch):
    db = Mock()

    mock_rag = Mock(
        side_effect=APIConnectionError(
            request=httpx.Request("POST", "https://api.groq.com")
        )
    )

    monkeypatch.setattr(
        "app.services.query_service.generate_answer",
        mock_rag
    )

    with pytest.raises(AppException) as exc:
        execute_query(db, 1, "How to fix Wi-Fi?")

    assert exc.value.status_code == 503

    db.commit.assert_not_called()