"""
ARCHITECTURE_DOCUMENTATION.md
Enterprise Hybrid RAG Knowledge Assistant - Architecture Overview

This document provides detailed architectural information for the RAG system.
"""

# ==============================================================================
# ARCHITECTURE LAYERS
# ==============================================================================

## 1. API Layer (app/api/)
**Purpose**: HTTP interface and endpoint handling
**Components**:
- routes.py: FastAPI route definitions
- dependencies.py: Dependency injection (Phase 2)

**Responsibilities**:
- Accept HTTP requests
- Validate request data using Pydantic models
- Call services for business logic
- Return formatted responses

**Dependencies**: Services Layer


## 2. Services Layer (app/services/)
**Purpose**: Business logic and orchestration
**Components**:
- rag_service.py: Main RAG orchestration
- document_service.py: Document management
- query_service.py: Query processing

**Responsibilities**:
- Coordinate between API and domain layers
- Orchestrate complex workflows
- Handle business rules
- Manage service lifecycle

**Dependencies**: Retrieval Layer, Ingestion Layer, Evaluation Layer


## 3. Retrieval Layer (app/retrieval/)
**Purpose**: Search and document retrieval operations
**Components**:
- BaseRetriever: Abstract base class
- VectorRetriever: ChromaDB semantic search
- BM25Retriever: Lexical search
- HybridRetriever: Combined search strategy

**Responsibilities**:
- Execute vector searches (ChromaDB)
- Execute lexical searches (BM25)
- Combine multiple search results
- Rerank results using LangGraph

**Data Flow**:
Query → Split into components
      ↓
      → Vector Retriever (ChromaDB)
      ↓
      → BM25 Retriever (Parallel)
      ↓
      → Hybrid Merger
      ↓
      → Optional Reranker (LangGraph)
      ↓
      → Ranked Results


## 4. Ingestion Layer (app/ingestion/)
**Purpose**: Document processing and indexing
**Components**:
- DocumentChunker: Split documents into chunks
- DocumentCleaner: Clean and normalize content
- EmbeddingGenerator: Create vector embeddings
- IndexBuilder: Build and maintain indices

**Responsibilities**:
- Accept raw documents
- Clean and normalize text
- Split into chunks with overlap
- Generate embeddings
- Build/update search indices

**Processing Pipeline**:
Raw Document → Cleaner → Chunker → Embedding Generator → Index Builder


## 5. Evaluation Layer (app/evaluation/)
**Purpose**: Quality metrics and assessment
**Components**:
- RetrievalEvaluator: Measure retrieval quality (Precision, Recall, NDCG)
- AnswerEvaluator: Measure answer quality (BLEU, Relevance)
- PerformanceEvaluator: System performance metrics

**Responsibilities**:
- Calculate retrieval metrics
- Assess answer quality
- Monitor system performance
- Generate evaluation reports

**Metrics Tracked**:
- Retrieval: Precision, Recall, F1, NDCG
- Answer: BLEU Score, Relevance Score
- Performance: Latency, Throughput, Memory Usage


## 6. Data Models Layer (app/models/)
**Purpose**: Data validation and serialization
**Components**:
- schemas.py: Pydantic models for all data structures

**Models**:
- Request Models: DocumentChunkRequest, QueryRequest
- Response Models: RetrievedDocument, RAGResponse, HealthCheckResponse
- Internal Models: Document, EvaluationMetrics

**Responsibilities**:
- Validate input data
- Serialize output data
- Type checking and IDE support
- Documentation through type hints


## 7. Configuration Layer (app/config/)
**Purpose**: Settings and environment management
**Components**:
- settings.py: Centralized configuration using Pydantic Settings

**Responsibilities**:
- Load environment variables
- Provide type-safe settings
- Central configuration management
- Support multiple environments

**Configuration Areas**:
- API settings (host, port, debug)
- LLM settings (model, API key, parameters)
- Vector DB settings (path, embedding model)
- BM25 settings (index path)
- RAG settings (top_k, threshold, reranking)


# ==============================================================================
# DATA FLOW PATTERNS
# ==============================================================================

## Query Processing Flow
```
1. HTTP Request → API Layer
2. Validate Request (Pydantic models)
3. Call RAGService.process_query()
4. Service calls HybridRetriever
5. Vector + BM25 searches (parallel)
6. Optional Reranking with LangGraph
7. Service may call EvaluationEvaluator
8. Format Response (Pydantic models)
9. Return HTTP Response
```

## Document Ingestion Flow
```
1. HTTP Request with Document → API Layer
2. Validate Document (Pydantic models)
3. Call DocumentService.store_document()
4. DocumentChunker splits into chunks
5. DocumentCleaner normalizes text
6. EmbeddingGenerator creates vectors
7. IndexBuilder updates indices
8. Return Success Response
```


# ==============================================================================
# DESIGN PATTERNS
# ==============================================================================

## 1. Strategy Pattern
**Used in**: Retrieval Layer
**Purpose**: Support multiple retrieval strategies
**Implementation**: BaseRetriever abstract class with concrete implementations

## 2. Facade Pattern
**Used in**: Services Layer
**Purpose**: Simplify complex subsystem interactions
**Implementation**: RAGService orchestrates multiple layers

## 3. Dependency Injection
**Used in**: FastAPI dependencies
**Purpose**: Loose coupling and testability
**Implementation**: Settings injected via Pydantic, services via FastAPI

## 4. Factory Pattern
**Used in**: Retrieval Layer
**Purpose**: Create appropriate retriever instances
**Implementation**: HybridRetriever creates Vector + BM25 instances

## 5. Pipeline Pattern
**Used in**: Ingestion Layer
**Purpose**: Sequential processing steps
**Implementation**: Chunker → Cleaner → Embedding → Index


# ==============================================================================
# TECHNOLOGY INTEGRATION POINTS
# ==============================================================================

## FastAPI
- **Location**: API Layer (routes.py)
- **Usage**: HTTP server and routing
- **Integration**: Receives requests, returns responses

## LangGraph
- **Location**: Retrieval Layer (reranker.py)
- **Usage**: Orchestrate reranking workflow
- **Integration**: Takes search results, returns reranked results

## ChromaDB
- **Location**: Retrieval Layer (VectorRetriever)
- **Usage**: Vector database for semantic search
- **Integration**: Store/retrieve embeddings, semantic search

## BM25
- **Location**: Retrieval Layer (BM25Retriever)
- **Usage**: Lexical search with ranking
- **Integration**: Index documents, lexical search

## Pydantic
- **Location**: Models Layer + Config Layer
- **Usage**: Data validation and serialization
- **Integration**: Request/response validation, settings loading


# ==============================================================================
# EXTENSIBILITY POINTS
# ==============================================================================

1. **Custom Retrievers**: Extend BaseRetriever for new search strategies
2. **Custom Processors**: Extend BaseProcessor for domain-specific processing
3. **Custom Evaluators**: Extend BaseEvaluator for new metrics
4. **Custom Routes**: Add new endpoints in routes.py
5. **Custom Services**: Add new service classes for new domains


# ==============================================================================
# TESTING STRATEGY
# ==============================================================================

## Unit Tests (Phase 3)
- Test individual components in isolation
- Mock external dependencies
- Focus on business logic correctness

## Integration Tests (Phase 3)
- Test component interactions
- Use test ChromaDB and BM25 indices
- Verify end-to-end workflows

## End-to-End Tests
- Test complete API flows
- Use real data samples
- Verify performance metrics


# ==============================================================================
# DEPLOYMENT NOTES
# ==============================================================================

- **No Docker**: Using local Python environment (Phase 1)
- **Async**: All components support async/await
- **Scalability**: Designed for horizontal scaling
- **Monitoring**: Built-in logging for observability (Phase 4)


---
Last Updated: 2026-06-28
