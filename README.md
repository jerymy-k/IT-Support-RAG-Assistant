# IT Support RAG Assistant

An AI assistant designed to help IT support teams diagnose
and resolve technical incidents using Retrieval-Augmented
Generation (RAG) based on The IT Support Handbook.

## Features

- Semantic search over technical documentation.
- Context-grounded answers with document and page citations.
- JWT authentication and password hashing.
- User-specific query history with pagination.
- Persistent PostgreSQL and ChromaDB storage.
- Centralized configuration and exception handling.
- Docker Compose deployment.
- Automated unit and integration tests.

## Architecture

### Document Ingestion

```mermaid
flowchart LR
    A[PDF Handbook] --> B[PyMuPDF Extraction]
    B --> C[Text Cleaning]
    C --> D[Token-based Chunking]
    D --> E[MiniLM Embeddings]
    E --> F[(ChromaDB)]
```

### RAG Query Pipeline

```mermaid
flowchart TD
    U[User] --> A[FastAPI]
    A --> B[JWT Authentication]
    B --> P[(PostgreSQL)]
    B --> R[RAG Service]
    R --> E[Query Embedding]
    E --> C[(ChromaDB)]
    C --> T[Top-K and Metadata Filtering]
    T --> S{Relevant Context?}
    S -->|Yes| L[Controlled Prompt + Groq LLM]
    S -->|No| N[No Relevant Information]
    L --> Q[Answer and Sources]
    N --> Q
    Q --> P
    Q --> A
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.12 |
| Package manager | uv |
| Backend | FastAPI |
| PDF extraction | PyMuPDF |
| RAG framework | LangChain |
| Embedding model | all-MiniLM-L6-v2 |
| Vector database | ChromaDB |
| LLM provider | Groq |
| LLM model | openai/gpt-oss-20b |
| Relational database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT and Argon2 |
| Configuration | Pydantic Settings |
| Testing | Pytest and pytest-cov |
| Deployment | Docker Compose |

## Technical Decisions

### Chunking

Recursive token-based chunking preserves context while
respecting the embedding model's sequence length.

- Chunk size: 240 tokens
- Overlap: 40 tokens
- Metadata: document name, PDF page and chunk ID
- Extracted pages: 199
- Indexed chunks: 468

### Embeddings

The all-MiniLM-L6-v2 model produces 384-dimensional
normalized vectors. It was selected for its lightweight
architecture, semantic search capabilities and CPU support.

### Retrieval

ChromaDB stores document embeddings persistently.

- Similarity metric: cosine similarity
- Top-K: 5
- Relevance threshold: 0.45
- Metadata filtering: technical PDF pages 16–194

### Generation

LangChain combines retrieved context with a centralized
prompt and the Groq LLM.

Unrelated questions are rejected when no relevant
context is retrieved.

### Performance Optimization

LRU caching allows the embedding model and ChromaDB
connection to be reused between requests.

This reduces repeated initialization overhead.

## Project Structure

```text
IT-Support-RAG-Assistant/
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── ingest.py
│   └── main.py
├── alembic/
├── data/
├── evaluation/
├── reports/
├── tests/
│   ├── unit/
│   └── integration/
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── README.md
```

## Database Architecture

```mermaid
erDiagram
    USERS ||--o{ QUERIES : submits

    USERS {
        int id PK
        string email UK
        string hashedpassword
        boolean isactive
        datetime created_at
    }

    QUERIES {
        int id PK
        int userid FK
        text question
        text answer
        datetime created_at
    }
```

## Installation

### Prerequisites

- Python 3.12
- uv
- Docker and Docker Compose
- Groq API key
- Authorized copy of The IT Support Handbook PDF

### Clone the Repository

```bash
git clone https://github.com/jerymy-k/IT-Support-RAG-Assistant.git
cd IT-Support-RAG-Assistant
```

### Environment Configuration

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Configure the PostgreSQL credentials, Groq API key
and JWT secret in `.env`.

Generate a JWT secret using:

```powershell
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit the `.env` file or real credentials.

### Prepare the Document

Place the handbook at:

```text
data/The IT Support Handbook.pdf
```

### Docker Deployment

```bash
docker compose up -d --build
docker compose ps
```

Database migrations run automatically when the backend starts.

### Document Ingestion

```bash
docker compose exec backend python -m app.ingest
```

Expected for the reference handbook:

```text
Pages: 199
Indexed chunks: 468
```

### Access the Application

- Swagger UI: http://localhost:8001/docs
- Health endpoint: http://localhost:8001/health
- ChromaDB: localhost:8002
- PostgreSQL: localhost:5434

### Stop the Application

```bash
docker compose down
```

Named Docker volumes preserve the stored data.

## API Endpoints

| Method | Endpoint | Authentication |
|---|---|---|
| GET | /health | No |
| POST | /auth/register | No |
| POST | /auth/login | No |
| GET | /auth/me | JWT |
| POST | /query | JWT |
| GET | /history | JWT |
| GET | /history/{query_id} | JWT |

### Usage

1. Register an account.
2. Log in using your email and password.
3. Copy the returned access token.
4. Authorize in Swagger UI.
5. Submit a question to the query endpoint.

Example request:

```json
{
  "question": "How can I troubleshoot Wi-Fi connectivity problems?"
}
```

The API returns the generated answer, retrieved
source metadata, query ID and creation timestamp.

### History Pagination

```text
GET /history?page=1&page_size=10
```

Users can only access their own query history.

## Testing

Install development dependencies:

```bash
uv sync --locked
```

Start PostgreSQL:

```bash
docker compose up -d postgres
```

Create the dedicated test database once:

```bash
docker compose exec postgres createdb -U your_username ITSupportRAGAssistantTest
```

Replace `your_username` with the PostgreSQL user
configured in `.env`.

Integration tests use this dedicated database and
must not run against the application database.

Run all tests:

```bash
uv run pytest tests -v
```

Generate coverage reports:

```bash
uv run pytest tests --cov=app.services --cov-report=term-missing --cov-report=html:reports/coverage/html --cov-fail-under=80
```

### Test Results

| Metric | Result |
|---|---|
| Unit tests | 29 passed |
| Integration tests | 13 passed |
| Total tests | 42 passed |
| Service coverage | 96.35% |
| Required coverage | 80% |

## RAG Evaluation

With ChromaDB running, the handbook indexed,
and the Groq API configured:

```bash
uv run python -m evaluation.evaluate
```

| Metric | Result |
|---|---|
| Technical questions | 10 |
| Out-of-domain questions | 5 |
| Retrieval hit rate | 100% |
| Out-of-domain rejection rate | 100% |
| Final average response time | 6.11 seconds |

Detailed reports:

- [RAG evaluation report](reports/rag_evaluation.md)
- [Evaluation results](reports/rag_evaluation.json)
- [Coverage report](reports/coverage/html/index.html)
- [Terminal coverage report](reports/coverage/terminal.txt)

## Limitations

- Answers depend on the content and age of the handbook.
- LLM responses may contain unsupported details or
  incorrect citations.
- Evaluation results are based on a small dataset.
- Response latency varies with the external LLM API.
- Metadata page filtering is specific to this handbook.
- The deployment is configured for local use.

## Project Management

The project was managed using Jira (ITS), following
an incremental development approach.

## Author

Mohamed Elkerymy

AI Developer Student — YouCode / UM6P