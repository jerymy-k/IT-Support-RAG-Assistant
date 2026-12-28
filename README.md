# IT Support RAG Assistant

An AI assistant for IT support teams using Retrieval-Augmented
Generation (RAG) based on The IT Support Handbook.

## Architecture

```mermaid
flowchart TD
    PDF[PDF Handbook] --> Extraction
    Extraction --> Chunking
    Chunking --> Embeddings
    Embeddings --> ChromaDB[(ChromaDB)]

    User --> FastAPI
    FastAPI --> Authentication[JWT Authentication]
    Authentication --> RAG[RAG Service]
    RAG --> Retriever
    Retriever <--> ChromaDB
    Retriever --> LLM
    LLM --> RAG
    RAG --> FastAPI
    FastAPI --> PostgreSQL[(PostgreSQL)]
    FastAPI --> User
```

## Technology Stack

- Python and uv
- LangChain
- ChromaDB
- Groq / Agnes AI
- FastAPI
- PostgreSQL and SQLAlchemy
- Pydantic Settings
- JWT
- Pytest
- Docker Compose

## Design Principles

- Separation of concerns
- Single Responsibility Principle
- Centralized configuration and exception handling
- Modular and testable services
- Context-grounded responses with source citations