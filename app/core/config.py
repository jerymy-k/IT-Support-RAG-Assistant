from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    app_name: str = "IT Support RAG Assistant"
    debug: bool = False

    model_config = SettingsConfigDict(env_file=".env")

    chroma_persist_directory: str = "data/chroma"
    chroma_collection_name: str = "it_support"

    retriever_top_k: int = 5

    retriever_score_threshold: float = 0.45
    
    groq_api_key: SecretStr = SecretStr("")
    groq_model: str = "openai/gpt-oss-20b"
    llm_temperature: float = 0.0

    postgres_user: str
    postgres_password: SecretStr
    postgres_db: str
    postgres_host: str
    postgres_port: int

    jwt_secret_key: SecretStr
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 30

    chroma_host: str | None = None
    chroma_port: int = 8002
settings = Settings()