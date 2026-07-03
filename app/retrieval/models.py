"""
Vector storage and retrieval models for ChromaDB integration.

Defines data structures for storing and retrieving embeddings with
full metadata preservation for traceability and searching.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


@dataclass
class VectorMetadata:
    """Metadata stored with vectors in ChromaDB."""

    chunk_id: str  # Unique chunk identifier
    document_id: str  # Document identifier
    source_file: str  # Original file name
    page_number: Optional[int] = None  # Page in original document
    section: Optional[str] = None  # Section/chapter name
    chunk_index: int = 0  # Position in document
    total_chunks: int = 0  # Total chunks in document
    custom_metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "chunk_id": self.chunk_id,
            "document_id": self.document_id,
            "source_file": self.source_file,
            "page_number": self.page_number,
            "section": self.section,
            "chunk_index": self.chunk_index,
            "total_chunks": self.total_chunks,
            "custom_metadata": self.custom_metadata,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "VectorMetadata":
        """Create from dictionary."""
        return cls(
            chunk_id=data["chunk_id"],
            document_id=data["document_id"],
            source_file=data["source_file"],
            page_number=data.get("page_number"),
            section=data.get("section"),
            chunk_index=data.get("chunk_index", 0),
            total_chunks=data.get("total_chunks", 0),
            custom_metadata=data.get("custom_metadata", {}),
        )


@dataclass
class StoredVector:
    """Single vector stored in ChromaDB."""

    chunk_id: str
    text: str
    vector: List[float]
    metadata: VectorMetadata
    model: str
    dimension: int
    stored_at: datetime = field(default_factory=datetime.now)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "vector": self.vector,
            "metadata": self.metadata.to_dict(),
            "model": self.model,
            "dimension": self.dimension,
            "stored_at": self.stored_at.isoformat(),
        }


@dataclass
class StorageResult:
    """Result of storage operation."""

    success: bool
    stored_count: int = 0
    failed_count: int = 0
    error: Optional[str] = None
    error_details: Optional[str] = None
    storage_time_ms: float = 0.0
    collection_name: Optional[str] = None
    failed_chunk_ids: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "success": self.success,
            "stored_count": self.stored_count,
            "failed_count": self.failed_count,
            "error": self.error,
            "storage_time_ms": self.storage_time_ms,
            "collection_name": self.collection_name,
            "failed_chunk_ids": self.failed_chunk_ids,
        }


@dataclass
class RetrievedVector:
    """Vector retrieved from storage."""

    chunk_id: str
    text: str
    vector: List[float]
    metadata: VectorMetadata
    distance: Optional[float] = None  # Distance from query
    similarity_score: Optional[float] = None  # Similarity score (0-1)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "chunk_id": self.chunk_id,
            "text": self.text,
            "vector": self.vector,
            "metadata": self.metadata.to_dict(),
            "distance": self.distance,
            "similarity_score": self.similarity_score,
        }


@dataclass
class RetrievalResult:
    """Result of retrieval operation."""

    success: bool
    vectors: List[RetrievedVector] = field(default_factory=list)
    query_count: int = 0
    retrieved_count: int = 0
    error: Optional[str] = None
    retrieval_time_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "success": self.success,
            "retrieved_count": self.retrieved_count,
            "vectors": [v.to_dict() for v in self.vectors],
            "error": self.error,
            "retrieval_time_ms": self.retrieval_time_ms,
        }


@dataclass
class CollectionStats:
    """Statistics for a collection."""

    name: str
    document_count: int = 0
    chunk_count: int = 0
    vector_count: int = 0
    dimension: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "name": self.name,
            "document_count": self.document_count,
            "chunk_count": self.chunk_count,
            "vector_count": self.vector_count,
            "dimension": self.dimension,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


@dataclass
class DeleteResult:
    """Result of deletion operation."""

    success: bool
    deleted_count: int = 0
    error: Optional[str] = None
    deletion_time_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "success": self.success,
            "deleted_count": self.deleted_count,
            "error": self.error,
            "deletion_time_ms": self.deletion_time_ms,
        }


@dataclass
class UpdateResult:
    """Result of update operation."""

    success: bool
    updated_count: int = 0
    error: Optional[str] = None
    update_time_ms: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "success": self.success,
            "updated_count": self.updated_count,
            "error": self.error,
            "update_time_ms": self.update_time_ms,
        }
