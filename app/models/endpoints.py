"""
Pydantic models for core RAG endpoints: upload, query, documents, metrics.
"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============= Upload Endpoint Models =============

class UploadRequest(BaseModel):
    """Request model for document upload"""
    file_name: str = Field(..., description="Name of the file being uploaded")
    file_size: int = Field(..., ge=0, description="File size in bytes")
    file_type: str = Field(..., description="File type (pdf, docx, txt, etc.)")
    metadata: Optional[Dict[str, Any]] = Field(
        default_factory=dict, description="Additional metadata for the document"
    )


class ChunkInfo(BaseModel):
    """Information about a single chunk"""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    text: str = Field(..., description="Chunk text content")
    page_number: Optional[int] = Field(None, description="Page number if applicable")
    section: Optional[str] = Field(None, description="Section name if applicable")


class UploadResponse(BaseModel):
    """Response model for document upload"""
    success: bool = Field(..., description="Whether upload was successful")
    document_id: str = Field(..., description="Unique document identifier")
    file_name: str = Field(..., description="Original file name")
    chunks_created: int = Field(..., ge=0, description="Number of chunks created")
    total_tokens: int = Field(..., ge=0, description="Total tokens in document")
    processing_time_ms: float = Field(..., ge=0, description="Processing time in milliseconds")
    chunks: List[ChunkInfo] = Field(default_factory=list, description="Information about created chunks")
    error: Optional[str] = Field(None, description="Error message if operation failed")
    message: Optional[str] = Field(None, description="Status message")


# ============= Query Endpoint Models =============

class QueryResponseItem(BaseModel):
    """Single item in query response"""
    chunk_id: str = Field(..., description="Chunk identifier")
    text: str = Field(..., description="Chunk text")
    score: float = Field(..., ge=0, le=1, description="Relevance score (0-1)")
    source: str = Field(..., description="Source document name")
    page_number: Optional[int] = Field(None, description="Page number")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Additional metadata")


class QueryRequest(BaseModel):
    """Request model for querying documents"""
    query: str = Field(..., description="Query text")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results to return")
    similarity_threshold: float = Field(
        default=0.5, ge=0, le=1, description="Minimum similarity score (0-1)"
    )
    use_reranking: bool = Field(default=False, description="Use reranking for results")
    collection_name: Optional[str] = Field(None, description="Specific collection to search")


class QueryResponse(BaseModel):
    """Response model for query"""
    success: bool = Field(..., description="Whether query was successful")
    query: str = Field(..., description="Original query")
    results: List[QueryResponseItem] = Field(..., description="Retrieved results")
    total_results: int = Field(..., ge=0, description="Total number of results")
    retrieval_time_ms: float = Field(..., ge=0, description="Retrieval time in milliseconds")
    error: Optional[str] = Field(None, description="Error message if operation failed")


# ============= Documents Endpoint Models =============

class DocumentInfo(BaseModel):
    """Information about a stored document"""
    document_id: str = Field(..., description="Unique document identifier")
    file_name: str = Field(..., description="Original file name")
    file_size: int = Field(..., ge=0, description="File size in bytes")
    file_type: str = Field(..., description="File type (pdf, docx, txt)")
    chunks_count: int = Field(..., ge=0, description="Number of chunks")
    uploaded_at: datetime = Field(..., description="Upload timestamp")
    collection_name: str = Field(..., description="Collection name")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Document metadata")
    status: str = Field(..., description="Document status (active, archived, processing)")


class DocumentsListResponse(BaseModel):
    """Response model for getting documents list"""
    success: bool = Field(..., description="Whether operation was successful")
    documents: List[DocumentInfo] = Field(..., description="List of documents")
    total_count: int = Field(..., ge=0, description="Total number of documents")
    filtered_count: int = Field(..., ge=0, description="Number of documents in response")
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(..., ge=1, description="Items per page")
    error: Optional[str] = Field(None, description="Error message if operation failed")


# ============= Delete Endpoint Models =============

class DeleteResponse(BaseModel):
    """Response model for document deletion"""
    success: bool = Field(..., description="Whether deletion was successful")
    document_id: str = Field(..., description="Deleted document ID")
    file_name: str = Field(..., description="Deleted file name")
    chunks_deleted: int = Field(..., ge=0, description="Number of chunks deleted")
    deletion_time_ms: float = Field(..., ge=0, description="Deletion time in milliseconds")
    message: str = Field(..., description="Status message")
    error: Optional[str] = Field(None, description="Error message if operation failed")


# ============= Metrics Endpoint Models =============

class CollectionMetrics(BaseModel):
    """Metrics for a single collection"""
    collection_name: str = Field(..., description="Collection name")
    document_count: int = Field(..., ge=0, description="Number of documents")
    chunk_count: int = Field(..., ge=0, description="Number of chunks")
    total_tokens: int = Field(..., ge=0, description="Total tokens indexed")
    avg_chunk_size: float = Field(..., ge=0, description="Average chunk size in tokens")
    disk_size_mb: float = Field(..., ge=0, description="Disk size used in MB")
    last_updated: datetime = Field(..., description="Last update timestamp")


class MetricsResponse(BaseModel):
    """Response model for system metrics"""
    success: bool = Field(..., description="Whether operation was successful")
    timestamp: datetime = Field(..., description="Metrics timestamp")
    
    # System metrics
    total_documents: int = Field(..., ge=0, description="Total documents in system")
    total_chunks: int = Field(..., ge=0, description="Total chunks in system")
    total_tokens: int = Field(..., ge=0, description="Total tokens indexed")
    
    # Collection metrics
    collections: List[CollectionMetrics] = Field(..., description="Metrics per collection")
    
    # Performance metrics
    avg_query_time_ms: float = Field(..., ge=0, description="Average query time")
    avg_upload_time_ms: float = Field(..., ge=0, description="Average upload time")
    total_queries: int = Field(..., ge=0, description="Total queries processed")
    total_uploads: int = Field(..., ge=0, description="Total documents uploaded")
    
    # Storage metrics
    disk_usage_mb: float = Field(..., ge=0, description="Total disk usage in MB")
    embeddings_cached: int = Field(..., ge=0, description="Cached embeddings count")
    
    # Quality metrics
    avg_retrieval_score: float = Field(
        default=0.0, ge=0, le=1, description="Average retrieval relevance score"
    )
    total_evaluations: int = Field(default=0, ge=0, description="Total evaluations run")
    
    error: Optional[str] = Field(None, description="Error message if operation failed")


# ============= Batch Operations Models =============

class BulkUploadResponse(BaseModel):
    """Response for bulk upload operations"""
    success: bool = Field(..., description="Whether operation was successful")
    total_files: int = Field(..., description="Total files processed")
    successful_uploads: int = Field(..., ge=0, description="Number of successful uploads")
    failed_uploads: int = Field(..., ge=0, description="Number of failed uploads")
    total_chunks: int = Field(..., ge=0, description="Total chunks created")
    processing_time_ms: float = Field(..., ge=0, description="Total processing time")
    errors: List[str] = Field(default_factory=list, description="List of errors")


class BulkDeleteResponse(BaseModel):
    """Response for bulk delete operations"""
    success: bool = Field(..., description="Whether operation was successful")
    total_deleted: int = Field(..., ge=0, description="Number of documents deleted")
    failed_deletes: int = Field(..., ge=0, description="Number of failed deletes")
    total_chunks_deleted: int = Field(..., ge=0, description="Total chunks deleted")
    deletion_time_ms: float = Field(..., ge=0, description="Total deletion time")
    errors: List[str] = Field(default_factory=list, description="List of errors")
