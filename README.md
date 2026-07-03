# Enterprise Hybrid RAG Knowledge Assistant

An enterprise-grade Retrieval-Augmented Generation (RAG) system combining vector-based semantic search with BM25 lexical search, built with FastAPI and LangGraph.

## Project Overview

This project implements a scalable, production-ready RAG system following Clean Architecture principles. It provides:

- **Hybrid Retrieval**: Combines ChromaDB (vector search) and BM25 (lexical search)
- **Document Ingestion**: Chunking, cleaning, and embedding generation
- **Query Processing**: LangGraph-based orchestration
- **Evaluation**: Comprehensive metrics and quality assessment
- **Async/Await**: Fully asynchronous architecture for high throughput

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        FastAPI Layer                         │
│                    (API Routes & Endpoints)                  │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│                      Services Layer                          │
│         (RAG Service, Document Service, Query Service)       │
└──────┬─────────────────────────────────────────────────┬────┘
       │                                                 │
┌──────▼──────────────────┐              ┌──────────────▼─────┐
│   Retrieval Layer       │              │  Ingestion Layer   │
│ ┌─────────────────────┐ │              │ ┌────────────────┐ │
│ │ Vector Retriever    │ │              │ │ Document       │ │
│ │ (ChromaDB)          │ │              │ │ Chunker        │ │
│ ├─────────────────────┤ │              │ ├────────────────┤ │
│ │ BM25 Retriever      │ │              │ │ Embedding      │ │
│ │                     │ │              │ │ Generator      │ │
│ ├─────────────────────┤ │              │ ├────────────────┤ │
│ │ Hybrid Retriever    │ │              │ │ Index Builder  │ │
│ │ + Reranking         │ │              │ │                │ │
│ └─────────────────────┘ │              │ └────────────────┘ │
└──────────────────────────┘              └────────────────────┘
                                                      
┌──────────────────────────────────────────────────────────────┐
│                   Evaluation Layer                           │
│      (Retrieval Evaluator, Answer Evaluator, Metrics)        │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                   Data Models (Pydantic)                     │
│         (Schemas, Request/Response Models)                   │
└──────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│                   Configuration Layer                        │
│           (Settings, Environment Management)                 │
└──────────────────────────────────────────────────────────────┘
```

## Project Structure

```
rag-knowledge-assistant/
├── app/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py              # FastAPI route handlers
│   │   └── dependencies.py        # Dependency injection (Phase 2)
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── rag_service.py         # RAG orchestration service
│   │
│   ├── retrieval/
│   │   ├── __init__.py
│   │   ├── retriever.py           # Retrieval implementations
│   │   └── reranker.py            # Reranking logic (Phase 2)
│   │
│   ├── ingestion/
│   │   ├── __init__.py
│   │   ├── processor.py           # Document processing
│   │   └── validators.py          # Document validation (Phase 2)
│   │
│   ├── evaluation/
│   │   ├── __init__.py
│   │   └── metrics.py             # Evaluation metrics
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py             # Pydantic models
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py            # Configuration & settings
│   │
│   └── __init__.py
│
├── tests/
│   ├── unit/                      # Unit tests (Phase 3)
│   ├── integration/               # Integration tests (Phase 3)
│   └── __init__.py
│
├── data/
│   ├── raw/                       # Raw documents
│   └── processed/                 # Processed documents
│
├── logs/                          # Application logs
│
├── main.py                        # Application entry point
├── pyproject.toml                 # Project configuration
├── requirements.txt               # Python dependencies
├── .env.example                   # Example environment variables
├── .gitignore                     # Git ignore rules
└── README.md                      # This file
```

## Tech Stack

- **Framework**: FastAPI 0.104.1
- **Graph Framework**: LangGraph 0.0.1
- **Vector Database**: ChromaDB 0.4.18
- **Lexical Search**: BM25 (rank-bm25 0.2.2)
- **Data Validation**: Pydantic 2.5.0
- **Python**: 3.12
- **Async**: AsyncIO with Uvicorn
- **Testing**: Pytest, Pytest-AsyncIO (Phase 3)
- **Code Quality**: Black, Isort, Flake8, MyPy (Phase 2)

## Key Design Patterns

### 1. Clean Architecture
- **API Layer**: FastAPI endpoints
- **Services Layer**: Business logic and orchestration
- **Domain Layer**: Core retrieval, ingestion, evaluation operations
- **Data Layer**: Models and schemas

### 2. Hybrid Retrieval
```
Query Input
    ↓
Vector Retrieval (ChromaDB) + BM25 Retrieval (Parallel)
    ↓
Combine Results (Weighted Average or Union)
    ↓
Optional Reranking (LangGraph)
    ↓
Final Results
```

### 3. Dependency Injection
- Settings injected via Pydantic BaseSettings
- Services injected through FastAPI dependencies
- Modular retriever implementations

### 4. Async-First Architecture
- All I/O operations are asynchronous
- Non-blocking database operations
- Optimized for high throughput

## Configuration

Environment variables are loaded from `.env` file. See `.env.example` for available options:

```bash
# Copy example to .env
cp .env.example .env

# Edit .env with your configuration
```

Key configuration options:
- `LLM_API_KEY`: Your LLM provider API key
- `VECTOR_DB_PATH`: Path to ChromaDB storage
- `BM25_INDEX_PATH`: Path to BM25 index
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)
- `TOP_K_RETRIEVAL`: Number of documents to retrieve
- `SIMILARITY_THRESHOLD`: Minimum similarity score

## Development Phases

### Phase 1: Architecture & Setup ✓
- [x] Project structure
- [x] Configuration management
- [x] Pydantic models
- [x] Route stubs
- [x] Service stubs
- [x] Dependencies definition

### Phase 2: Core Implementation
- [ ] Implement document ingestion
- [ ] Implement vector retrieval
- [ ] Implement BM25 retrieval
- [ ] Implement hybrid retrieval
- [ ] Implement reranking with LangGraph
- [ ] Add error handling & validation
- [ ] Code quality tools integration

### Phase 3: Testing & Evaluation
- [ ] Unit tests
- [ ] Integration tests
- [ ] Evaluation metrics
- [ ] Performance benchmarking
- [ ] Documentation

### Phase 4: Production Deployment
- [ ] Performance optimization
- [ ] Monitoring & observability
- [ ] CI/CD pipeline
- [ ] Production deployment
- [ ] Documentation

## Getting Started

### Prerequisites
- Python 3.12+
- pip/poetry for dependency management

### Installation

```bash
# Clone repository
cd rag-project

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
# or with pip install using pyproject.toml
pip install -e .
```

### Running the Application

```bash
# Start the server
python main.py

# Or using uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Next Steps

1. **Phase 2**: Implement business logic for each layer
2. **Phase 3**: Add comprehensive test coverage
3. **Phase 4**: Deploy to production with monitoring

## Notes

- **No Docker**: This phase uses local Python environment
- **Async-First**: All operations support async/await
- **Modular Design**: Each component is independent and testable
- **Type Hints**: Full typing for IDE support and static analysis

## Support

For questions or issues, refer to the architecture documentation or open an issue in the repository.

---

**Version**: 0.1.0  
**Last Updated**: 2026-06-28
#   R A G - B a s e d - D o c - a n a l y s t -  
 