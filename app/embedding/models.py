"""
Embedding domain models and data structures.

Defines all data models for the embedding generation pipeline, including
configuration, embeddings, and results with full type safety.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class EmbeddingModel(str, Enum):
    """Supported embedding models."""
    BGE_LARGE = "BAAI/bge-large-en-v1.5"
    BGE_BASE = "BAAI/bge-base-en-v1.5"
    BGE_SMALL = "BAAI/bge-small-en-v1.5"


class RetryStrategy(str, Enum):
    """Retry strategy for embedding generation failures."""
    EXPONENTIAL = "exponential"
    LINEAR = "linear"
    FIXED = "fixed"


@dataclass
class EmbeddingConfig:
    """Configuration for embedding generation."""
    
    model: EmbeddingModel = EmbeddingModel.BGE_LARGE
    batch_size: int = 32
    max_length: int = 8192
    device: str = "cpu"
    normalize_embeddings: bool = True
    show_progress_bar: bool = False
    
    # Retry configuration
    retry_strategy: RetryStrategy = RetryStrategy.EXPONENTIAL
    max_retries: int = 3
    initial_retry_delay: float = 1.0  # seconds
    max_retry_delay: float = 60.0     # seconds
    
    # Processing configuration
    chunk_size_for_processing: int = 1000  # Split large batches for processing
    
    @classmethod
    def from_settings(cls, settings: Any) -> "EmbeddingConfig":
        """Create config from application settings."""
        return cls(
            model=EmbeddingModel(settings.embedding_model),
            batch_size=settings.embedding_batch_size,
            max_length=settings.embedding_max_length,
            device=settings.embedding_device,
            normalize_embeddings=settings.embedding_normalize,
            show_progress_bar=settings.embedding_show_progress,
            max_retries=settings.embedding_max_retries,
            initial_retry_delay=settings.embedding_retry_delay,
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "model": self.model.value,
            "batch_size": self.batch_size,
            "max_length": self.max_length,
            "device": self.device,
            "normalize_embeddings": self.normalize_embeddings,
            "retry_strategy": self.retry_strategy.value,
            "max_retries": self.max_retries,
        }


@dataclass
class Embedding:
    """Single embedding with metadata."""
    
    chunk_id: str
    text: str
    vector: List[float]
    model: str
    dimension: int
    created_at: datetime = field(default_factory=datetime.now)
    
    @property
    def magnitude(self) -> float:
        """Euclidean norm of embedding vector."""
        sum_squares = sum(x * x for x in self.vector)
        return sum_squares ** 0.5
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "vector": self.vector,
            "model": self.model,
            "dimension": self.dimension,
            "magnitude": self.magnitude,
            "created_at": self.created_at.isoformat(),
        }


@dataclass
class EmbeddingBatch:
    """Batch of embeddings with aggregation."""
    
    embeddings: List[Embedding]
    total_count: int
    successful_count: int
    failed_count: int
    model: str
    dimension: int
    processing_time_ms: float
    failed_chunk_ids: List[str] = field(default_factory=list)
    
    @property
    def success_rate(self) -> float:
        """Percentage of successful embeddings."""
        if self.total_count == 0:
            return 0.0
        return (self.successful_count / self.total_count) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "embeddings": [e.to_dict() for e in self.embeddings],
            "total_count": self.total_count,
            "successful_count": self.successful_count,
            "failed_count": self.failed_count,
            "success_rate": self.success_rate,
            "model": self.model,
            "dimension": self.dimension,
            "processing_time_ms": self.processing_time_ms,
            "failed_chunk_ids": self.failed_chunk_ids,
        }


@dataclass
class EmbeddingResult:
    """Result of embedding generation operation."""
    
    success: bool
    embedding: Optional[Embedding] = None
    batch: Optional[EmbeddingBatch] = None
    processing_time_ms: float = 0.0
    error: Optional[str] = None
    error_details: Optional[str] = None
    retry_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "success": self.success,
            "embedding": self.embedding.to_dict() if self.embedding else None,
            "batch": self.batch.to_dict() if self.batch else None,
            "processing_time_ms": self.processing_time_ms,
            "error": self.error,
            "retry_count": self.retry_count,
        }


@dataclass
class EmbeddingProgress:
    """Progress tracking for embedding generation."""
    
    total: int
    processed: int = 0
    successful: int = 0
    failed: int = 0
    start_time: datetime = field(default_factory=datetime.now)
    
    @property
    def percentage(self) -> float:
        """Percentage completed."""
        if self.total == 0:
            return 0.0
        return (self.processed / self.total) * 100
    
    @property
    def elapsed_time_sec(self) -> float:
        """Elapsed time in seconds."""
        return (datetime.now() - self.start_time).total_seconds()
    
    @property
    def estimated_remaining_sec(self) -> float:
        """Estimated remaining time in seconds."""
        if self.processed == 0:
            return 0.0
        elapsed = self.elapsed_time_sec
        rate = self.processed / elapsed
        remaining = self.total - self.processed
        return remaining / rate if rate > 0 else 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "total": self.total,
            "processed": self.processed,
            "successful": self.successful,
            "failed": self.failed,
            "percentage": self.percentage,
            "elapsed_time_sec": self.elapsed_time_sec,
            "estimated_remaining_sec": self.estimated_remaining_sec,
        }


@dataclass
class DocumentEmbeddingResult:
    """Result of embedding all chunks from a document."""
    
    document_id: str
    document_source: str
    total_chunks: int
    successful_chunks: int
    failed_chunks: int
    embeddings: List[Embedding]
    model: str
    dimension: int
    processing_time_ms: float
    failed_chunk_ids: List[str] = field(default_factory=list)
    
    @property
    def success_rate(self) -> float:
        """Success rate for this document."""
        if self.total_chunks == 0:
            return 0.0
        return (self.successful_chunks / self.total_chunks) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "document_id": self.document_id,
            "document_source": self.document_source,
            "total_chunks": self.total_chunks,
            "successful_chunks": self.successful_chunks,
            "failed_chunks": self.failed_chunks,
            "success_rate": self.success_rate,
            "embeddings": [e.to_dict() for e in self.embeddings],
            "model": self.model,
            "dimension": self.dimension,
            "processing_time_ms": self.processing_time_ms,
            "failed_chunk_ids": self.failed_chunk_ids,
        }
