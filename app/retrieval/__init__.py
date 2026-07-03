"""
Vector storage and retrieval module.

Provides ChromaDB integration with CRUD operations for storing
and retrieving embeddings with full metadata preservation.
Includes BM25 keyword search, unified hybrid retrieval, and reranking.
"""

from .models import (
    VectorMetadata,
    StoredVector,
    StorageResult,
    RetrievedVector,
    RetrievalResult,
    CollectionStats,
    DeleteResult,
    UpdateResult,
)
from .storage import ChromaDBStorage
from .bm25 import BM25Index, BM25Retriever, BM25Document, BM25Result, BM25SearchResult
from .retriever import (
    UnifiedRetriever,
    RankedChunk,
    RetrievalMode,
    RetrievalResult,
    RouterAwareRetrievalResult,
)
from .reranking import (
    CohereReranker,
    SBERTReranker,
    HybridReranker,
    RerankingResult,
    RerankingMode,
)
from .citation_generator import (
    Citation,
    CitedStatement,
    CitationResult,
    StatementCitationGenerator,
    generate_cited_response,
    format_response_with_citations,
)
from .context_verifier import (
    ContextVerifier,
    VerificationResult,
    ConfidenceScores,
    SimilarityMetrics,
    RerankingMetrics,
    CoverageMetrics,
    ConfidenceLevel,
    verify_context,
    should_answer,
)
from .metadata_filter import (
    MetadataFilter,
    MetadataFilterCriteria,
    DateRange,
    FilterOperator,
    apply_metadata_filter,
)

__all__ = [
    # Vector storage
    "VectorMetadata",
    "StoredVector",
    "StorageResult",
    "RetrievedVector",
    "RetrievalResult",
    "CollectionStats",
    "DeleteResult",
    "UpdateResult",
    "ChromaDBStorage",
    # BM25 indexing
    "BM25Index",
    "BM25Retriever",
    "BM25Document",
    "BM25Result",
    "BM25SearchResult",
    # Unified retrieval
    "UnifiedRetriever",
    "RankedChunk",
    "RetrievalMode",
    "RouterAwareRetrievalResult",
    # Reranking
    "CohereReranker",
    "SBERTReranker",
    "HybridReranker",
    "RerankingResult",
    "RerankingMode",
    # Citation generation
    "Citation",
    "CitedStatement",
    "CitationResult",
    "StatementCitationGenerator",
    "generate_cited_response",
    "format_response_with_citations",
    # Context verification
    "ContextVerifier",
    "VerificationResult",
    "ConfidenceScores",
    "SimilarityMetrics",
    "RerankingMetrics",
    "CoverageMetrics",
    "ConfidenceLevel",
    "verify_context",
    "should_answer",
    # Metadata filtering
    "MetadataFilter",
    "MetadataFilterCriteria",
    "DateRange",
    "FilterOperator",
    "apply_metadata_filter",
]

