from unittest.mock import Mock

from pydantic import SecretStr

from app.core.config import settings
from app.services.llm_service import get_llm


def test_get_llm(monkeypatch):
    mock_groq = Mock()

    monkeypatch.setattr(
        "app.services.llm_service.ChatGroq",
        mock_groq
    )

    monkeypatch.setattr(
        settings,
        "groq_api_key",
        SecretStr("fake-test-key")
    )

    llm = get_llm()

    mock_groq.assert_called_once_with(
        model=settings.groq_model,
        api_key="fake-test-key",
        temperature=settings.llm_temperature,
        timeout=30,
        max_retries=2
    )

    assert llm is mock_groq.return_value