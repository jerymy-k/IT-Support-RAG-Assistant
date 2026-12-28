from langchain_groq import ChatGroq

from app.core.config import settings


def get_llm() -> ChatGroq:
    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key.get_secret_value(),
        temperature=settings.llm_temperature,
        timeout=30,
        max_retries=2
    )