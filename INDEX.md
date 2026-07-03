# RAG Project - Quick Navigation Guide

Fast access to documentation and key files in the enterprise RAG assistant project.

---

## 📚 Documentation Files

### Phase 1-2: Architecture & Configuration

| Document | Purpose | Sections |
|----------|---------|----------|
| [README.md](README.md) | Project overview | Tech stack, quick start, architecture overview |
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design | Layers, data flows, patterns, extension points |
| [DEVELOPMENT.md](DEVELOPMENT.md) | Development setup | Environment setup, running app, tools, IDE config |

### Phase 2: Configuration Management

| Document | Purpose | Sections |
|----------|---------|----------|
| [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) | Config system guide | Architecture (1-7), components, usage, patterns, troubleshooting |
| [CONFIGURATION_EXAMPLES.md](CONFIGURATION_EXAMPLES.md) | Config code examples | 10 practical examples with explanations |
| [PHASE_2_CONFIGURATION_SUMMARY.md](PHASE_2_CONFIGURATION_SUMMARY.md) | Phase 2 summary | Implementation details, statistics, validation |

### Phase 3: Document Ingestion

| Document | Purpose | Sections |
|----------|---------|----------|
| [INGESTION_PIPELINE.md](INGESTION_PIPELINE.md) | Ingestion architecture | Overview, features, components, API docs, examples |
| [INGESTION_EXAMPLES.md](INGESTION_EXAMPLES.md) | Ingestion code examples | 15 practical examples (basic, batch, API, testing) |
| [PHASE_3_SUMMARY.md](PHASE_3_SUMMARY.md) | Phase 3 summary | Requirements, files created, statistics, testing |
### Phase 4: Document Chunking

| Document | Purpose | Sections |
|----------|---------|----------|
| [CHUNKING_ENGINE.md](CHUNKING_ENGINE.md) | Chunking architecture | Overview, strategies, components, API docs, performance |
| [CHUNKING_EXAMPLES.md](CHUNKING_EXAMPLES.md) | Chunking code examples | 20 practical examples (recursive, fixed, batch, API) |
| [PHASE_4_SUMMARY.md](PHASE_4_SUMMARY.md) | Phase 4 summary | Implementation details, statistics, requirements check |

### Phase 5: Embedding Generation

| Document | Purpose | Sections |
|----------|---------|----------|
| [EMBEDDING_ENGINE.md](EMBEDDING_ENGINE.md) | Embedding architecture | Overview, BGE Large, batch processing, retry, progress |
| [EMBEDDING_EXAMPLES.md](EMBEDDING_EXAMPLES.md) | Embedding code examples | 20 practical examples (single, batch, progress, API) |
| [PHASE_5_SUMMARY.md](PHASE_5_SUMMARY.md) | Phase 5 summary | Implementation details, statistics, requirements check |

### Phase 6: Vector Storage

| Document | Purpose | Sections |
|----------|---------|----------|
| [STORAGE_ENGINE.md](STORAGE_ENGINE.md) | Storage architecture | Overview, ChromaDB, CRUD, metadata, API docs, performance |
| [STORAGE_EXAMPLES.md](STORAGE_EXAMPLES.md) | Storage code examples | 18 practical examples (store, retrieve, filters, pipeline) |
| [PHASE_6_SUMMARY.md](PHASE_6_SUMMARY.md) | Phase 6 summary | Implementation details, statistics, requirements check |

---

## 🗂️ Source Code Structure

### app/config/ - Configuration Management

```
app/config/
├── settings.py           → Pydantic settings (24 configurable fields)
├── logging_config.py     → Logging setup (RotatingFileHandler)
├── exceptions.py         → Custom exceptions (23 types)
├── loader.py             → ConfigLoader singleton
├── validator.py          → Configuration validators (6 methods)
└── __init__.py           → Clean exports (30+ symbols)
```

**Key Reference**: [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md#1-configuration-architecture)

### app/ingestion/ - Document Processing

```
app/ingestion/
├── validators.py         → File validation (extension, size, content)
├── extractors.py         → Text extraction (PDF, DOCX, TXT)
├── processor.py          → Orchestration & processing
│                         ├── DocumentIngestionProcessor (Phase 3)
│                         └── DocumentChunkerProcessor (Phase 4)
└── __init__.py
```

**Key Reference**: [INGESTION_PIPELINE.md](INGESTION_PIPELINE.md#components)

### app/chunking/ - Document Chunking

```
app/chunking/
├── __init__.py           → Module exports
├── models.py            → Chunking data models (350 lines)
│                        ├── Chunk, ChunkMetadata
│                        ├── ChunkedDocument, ChunkingConfig
│                        └── ChunkingResult
└── chunker.py           → Chunking engines (450 lines)
                         ├── BaseChunker (abstract)
                         ├── RecursiveChunker (hierarchical)
                         ├── FixedChunker (uniform)
                         ├── ChunkerFactory
                         └── ChunkingEngine (orchestrator)
```

**Key Reference**: [CHUNKING_ENGINE.md](CHUNKING_ENGINE.md#components)

### app/models/ - Pydantic Schemas

```
app/models/
├── schemas.py            → Pydantic models for requests/responses
                          → 6 document ingestion models (Phase 3)
                          → 8 document chunking models (Phase 4)
                          → RetrievedDocument, RAGResponse, etc.
└── __init__.py
```

### app/api/ - REST API

```
app/api/
├── routes.py             → FastAPI endpoints (/api/v1/*)
│                         ├── GET /health
│                         ├── POST /documents/ingest (Phase 3)
│                         ├── POST /documents/validate (Phase 3)
│                         ├── POST /documents/batch-ingest (Phase 3)
│                         ├── POST /documents/chunk (Phase 4)
│                         ├── POST /documents/ingest-and-chunk (Phase 4)
│                         ├── POST /documents/batch-chunk (Phase 4)
│                         ├── POST /query
│                         ├── GET /retrieve
│                         └── POST /evaluate
├── dependencies.py       → Dependency injection stubs
└── __init__.py
```

### app/services/ - Business Logic

```
app/services/
├── rag_service.py        → RAG orchestration (stub)
├── ingestion_service.py  → Document ingestion service (stub)
├── query_service.py      → Query processing (stub)
└── __init__.py
```

### app/retrieval/ - Search & Retrieval

```
app/retrieval/
├── retriever.py          → Retriever implementations (4 classes, stubs)
│                         ├── BaseRetriever
│                         ├── VectorRetriever
│                         ├── BM25Retriever
│                         └── HybridRetriever
└── __init__.py
```

### app/evaluation/ - Quality Metrics

```
app/evaluation/
├── metrics.py            → Evaluation implementations (3 classes, stubs)
│                         ├── RetrievalEvaluator
│                         ├── AnswerEvaluator
│                         └── PerformanceEvaluator
└── __init__.py
```

### app/constants.py - Application Constants

50+ constants organized by category:
- API_CONFIG (defaults)
- RETRIEVAL_CONFIG (weights, thresholds)
- PERFORMANCE (timeouts, concurrency)
- HTTP_STATUS_CODES
- ERROR_MESSAGES
- METADATA (version, app name)

### main.py - Application Entry Point

- FastAPI app initialization
- Configuration loading
- Exception handlers
- Lifespan context managers
- CORS middleware
- Router setup

---

## 🧪 Testing

### Unit Tests

```
tests/
├── unit/
│   ├── test_config.py           → Configuration tests
│   ├── test_ingestion.py        → Ingestion pipeline tests (400 lines, 23+ tests)
│   └── __init__.py
├── integration/
│   └── __init__.py
└── conftest.py                  → Pytest fixtures & setup
```

**Running Tests:**
```bash
pytest tests/unit/test_ingestion.py -v
pytest tests/unit/ -v
pytest -m integration
```

---

## 📋 Quick Reference

### Configuration

**Key Settings** (24 total):
- `api_host`, `api_port`, `debug`, `environment`
- `llm_api_key`, `llm_model`, `llm_temperature`, `llm_max_tokens`
- `vector_db_path`, `vector_db_embedding_model`
- `bm25_index_path`
- `log_level`, `log_dir`, `batch_size`, `chunk_size`, `chunk_overlap`
- `top_k_retrieval`, `similarity_threshold`, `rerank_enabled`
- `request_timeout`, `ingestion_timeout`, `max_concurrent_requests`

**Load Config:**
```python
from app.config import get_settings
settings = get_settings()
```

### Logging

**Setup:**
```python
from app.config import get_logger
logger = get_logger(__name__)
```

**Output:**
- Console (development mode)
- `logs/app.log` (rotating, 10MB)
- `logs/error.log` (errors only)

### Exception Handling

**23 Exception Types:**
```python
from app.config import ValidationError, DocumentProcessingError
# ... 21 more types
```

**Raising Exceptions:**
```python
raise ValidationError("Message", details={"key": "value"})
```

### Document Ingestion (Phase 3)

**Supported Formats:**
- PDF (50 MB max)
- DOCX (25 MB max)
- TXT (10 MB max)

**Basic Usage:**
```python
from app.ingestion.processor import DocumentIngestionProcessor
processor = DocumentIngestionProcessor()
result = await processor.ingest_document(Path("file.pdf"))
```

**API Endpoints:**
```bash
POST /api/v1/documents/ingest      # Single file
POST /api/v1/documents/validate    # Validate only
POST /api/v1/documents/batch-ingest # Multiple files
```

---

## 🚀 Getting Started

### 1. Setup Environment

```bash
# Clone and setup
cd "RAG Project"

# Install dependencies
pip install -r requirements.txt
```

See [DEVELOPMENT.md](DEVELOPMENT.md#1-environment-setup) for details.

### 2. Configure Application

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
```

See [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md#best-practices) for patterns.

### 3. Run Application

```bash
# Development mode
uvicorn main:app --reload

# Production mode
uvicorn main:app --host 0.0.0.0 --port 8000
```

### 4. Run Tests

```bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=app
```

See [DEVELOPMENT.md](DEVELOPMENT.md#testing) for details.

---

## 📊 Project Statistics

### Code Organization

| Category | Count |
|----------|-------|
| Python Modules | 12 |
| Pydantic Models | 10 |
| API Endpoints | 8 |
| Exception Types | 23 |
| Configuration Fields | 24 |
| Application Constants | 50+ |
| Test Files | 2 |
| Documentation Files | 9 |

### Code Metrics

| Metric | Value |
|--------|-------|
| Configuration Module | ~1,000 lines (Phase 2) |
| Ingestion Module | ~1,200 lines (Phase 3) |
| Total Test Code | ~600 lines |
| Documentation | ~2,000 lines |
| Type Hints | 100% |

---

## 🔄 Development Phases

### ✅ Phase 1: Architecture (COMPLETE)
Project structure, Clean Architecture layers, stub implementations

### ✅ Phase 2: Configuration (COMPLETE)
Settings, logging, exceptions, validation, ConfigLoader singleton

### ✅ Phase 3: Document Ingestion (COMPLETE)
File validation, text extraction (PDF/DOCX/TXT), metadata preservation

### ✅ Phase 4: Document Chunking (COMPLETE)
Recursive chunking, 400-500 word chunks, 100-word overlap, page preservation

### ✅ Phase 5: Embedding Generation (COMPLETE)
BGE Large embeddings, batch processing, retry handling, progress tracking

### ✅ Phase 6: Vector Storage (COMPLETE)
ChromaDB persistence, 8-field metadata, CRUD operations, semantic search, 7 API endpoints

### 🚧 Phase 7: Retrieval & Reranking (PENDING)
BM25 keyword indexing, hybrid retrieval, query reranking, RAG orchestration

---

## 📖 Documentation by Topic

### Architecture
- [ARCHITECTURE.md](ARCHITECTURE.md) - System design overview
- [INGESTION_PIPELINE.md](INGESTION_PIPELINE.md#architecture) - Ingestion architecture

### Configuration
- [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) - Complete guide
- [CONFIGURATION_EXAMPLES.md](CONFIGURATION_EXAMPLES.md) - 10 code examples
- Settings in [app/config/settings.py](app/config/settings.py)

### Ingestion Pipeline
- [INGESTION_PIPELINE.md](INGESTION_PIPELINE.md) - Complete guide
- [INGESTION_EXAMPLES.md](INGESTION_EXAMPLES.md) - 15 code examples
- Code in [app/ingestion/](app/ingestion/)

### API Documentation
- [INGESTION_PIPELINE.md](INGESTION_PIPELINE.md#api-endpoints) - Ingestion endpoints
- [app/api/routes.py](app/api/routes.py) - Endpoint implementations

### Testing
- [DEVELOPMENT.md](DEVELOPMENT.md#testing) - Testing guide
- [tests/unit/test_ingestion.py](tests/unit/test_ingestion.py) - Test examples

---

## 🛠️ Development Tools

### Code Quality

```bash
# Type checking
mypy app/

# Linting
pylint app/

# Formatting
black app/

# Import sorting
isort app/
```

### Testing

```bash
# Run tests
pytest tests/ -v

# With coverage report
pytest tests/ --cov=app --cov-report=html

# Specific test
pytest tests/unit/test_ingestion.py::TestFileValidator -v
```

### Running Application

```bash
# Development (auto-reload)
uvicorn main:app --reload

# Production
gunicorn main:app --workers 4 --worker-class uvicorn.workers.UvicornWorker
```

---

## 📝 File Quick Links

### Configuration Files

- [app/config/settings.py](app/config/settings.py) - Pydantic BaseSettings
- [app/config/logging_config.py](app/config/logging_config.py) - Logging setup
- [app/config/exceptions.py](app/config/exceptions.py) - Exception hierarchy
- [app/config/loader.py](app/config/loader.py) - ConfigLoader singleton
- [app/config/validator.py](app/config/validator.py) - Validators

### Ingestion Files

- [app/ingestion/validators.py](app/ingestion/validators.py) - File validation
- [app/ingestion/extractors.py](app/ingestion/extractors.py) - Text extraction
- [app/ingestion/processor.py](app/ingestion/processor.py) - Orchestration

### Retrieval Files

- [app/retrieval/models.py](app/retrieval/models.py) - Vector storage models
- [app/retrieval/storage.py](app/retrieval/storage.py) - ChromaDB storage engine
- [app/retrieval/__init__.py](app/retrieval/__init__.py) - Module exports

### API Files

- [main.py](main.py) - Application entry point
- [app/api/routes.py](app/api/routes.py) - Endpoints
- [app/api/dependencies.py](app/api/dependencies.py) - Dependency injection

### Models & Constants

- [app/models/schemas.py](app/models/schemas.py) - Pydantic models
- [app/constants.py](app/constants.py) - Constants

### Tests

- [tests/conftest.py](tests/conftest.py) - Pytest configuration
- [tests/unit/test_ingestion.py](tests/unit/test_ingestion.py) - Ingestion tests
- [tests/unit/test_chunking.py](tests/unit/test_chunking.py) - Chunking tests
- [tests/unit/test_embedding.py](tests/unit/test_embedding.py) - Embedding tests
- [tests/unit/test_storage.py](tests/unit/test_storage.py) - Storage tests

---

## 🎯 Common Tasks

### I want to...

**...add a new endpoint**
1. Update [app/api/routes.py](app/api/routes.py)
2. Add models to [app/models/schemas.py](app/models/schemas.py) if needed
3. Add tests to appropriate test file
4. Document in API section of relevant guide

**...add configuration**
1. Add field to [app/config/settings.py](app/config/settings.py)
2. Add validator to [app/config/validator.py](app/config/validator.py) if needed
3. Document in [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md)
4. Add example in [CONFIGURATION_EXAMPLES.md](CONFIGURATION_EXAMPLES.md)

**...add a new file format**
1. Extend [FileType](app/ingestion/validators.py#L12) enum
2. Create new Extractor in [app/ingestion/extractors.py](app/ingestion/extractors.py)
3. Register in [ExtractorFactory](app/ingestion/extractors.py#L150)
4. Add tests in [test_ingestion.py](tests/unit/test_ingestion.py)

**...add a new exception**
1. Add to [ErrorCode](app/config/exceptions.py#L20) enum
2. Create exception class in [app/config/exceptions.py](app/config/exceptions.py)
3. Use in appropriate module

---

## 📞 Support

### Troubleshooting

- **Configuration Issues**: See [CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md#troubleshooting)
- **Ingestion Issues**: See [INGESTION_PIPELINE.md](INGESTION_PIPELINE.md#error-handling)
- **Setup Issues**: See [DEVELOPMENT.md](DEVELOPMENT.md#troubleshooting)

### Documentation References

- **Phase 2 Details**: [PHASE_2_CONFIGURATION_SUMMARY.md](PHASE_2_CONFIGURATION_SUMMARY.md)
- **Phase 3 Details**: [PHASE_3_SUMMARY.md](PHASE_3_SUMMARY.md)
- **Architecture Overview**: [ARCHITECTURE.md](ARCHITECTURE.md)

---

## 🗺️ Site Map

```
RAG Project/
├── README.md                          ← Start here
├── ARCHITECTURE.md                    ← System design
├── DEVELOPMENT.md                     ← Setup guide
├── CONFIGURATION_GUIDE.md             ← Config system (Phase 2)
├── CONFIGURATION_EXAMPLES.md          ← Config examples (Phase 2)
├── PHASE_2_CONFIGURATION_SUMMARY.md  ← Phase 2 summary
├── INGESTION_PIPELINE.md             ← Ingestion guide (Phase 3)
├── INGESTION_EXAMPLES.md             ← Ingestion examples (Phase 3)
├── PHASE_3_SUMMARY.md                ← Phase 3 summary
├── INDEX.md                          ← This file
├── main.py                           ← FastAPI app
├── requirements.txt                  ← Dependencies
├── app/
│   ├── config/                       ← Configuration (Phase 2)
│   ├── ingestion/                    ← Document processing (Phase 3)
│   ├── models/                       ← Pydantic models
│   ├── api/                          ← API endpoints
│   ├── services/                     ← Business logic (stubs)
│   ├── retrieval/                    ← Search & retrieval (stubs)
│   ├── evaluation/                   ← Metrics (stubs)
│   └── constants.py                  ← Constants
└── tests/
    ├── unit/                         ← Unit tests
    ├── integration/                  ← Integration tests
    └── conftest.py                   ← Pytest setup
```

---

**Last Updated**: Phase 3 Complete  
**Next Phase**: Phase 4 - Chunking & Embedding
