from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "IT Support RAG Assistant"
    debug: bool = False

    model_config = SettingsConfigDict(env_file=".env")

    chroma_persist_directory: str = "data/chroma"
    chroma_collection_name: str = "it_support"


settings = Settings()