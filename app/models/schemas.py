"""Pydantic data models and schemas for the RAG application"""

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


# ============= Request Models =============

class DocumentChunkRequest(BaseModel):
    """Request model for document ingestion"""
    document_id: str = Field(..., description="Unique document identifier")
    content: str = Field(..., description="Document content")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Document metadata")


class QueryRequest(BaseModel):
    """Request model for RAG query"""
    query: str = Field(..., description="User query")
    top_k: int = Field(default=5, description="Number of results to retrieve")
    threshold: float = Field(default=0.5, description="Similarity threshold")
    use_reranking: bool = Field(default=True, description="Enable reranking")


# ============= Document Ingestion Models =============

class PageContent(BaseModel):
    """Single page content from extracted document"""
    page_number: int = Field(..., description="Page number")
    text: str = Field(..., description="Page content text")
    length: int = Field(default=0, description="Text length")
    error: Optional[str] = Field(default=None, description="Extraction error if any")


class DocumentMetadata(BaseModel):
    """Document metadata"""
    format: str = Field(..., description="Document format (PDF, DOCX, TXT)")
    file_size_bytes: int = Field(default=0, description="Original file size in bytes")
    page_count: Optional[int] = Field(default=None, description="Page count for paginated formats")
    paragraph_count: Optional[int] = Field(default=None, description="Paragraph count for DOCX")
    pdf_metadata: Optional[Dict[str, Any]] = Field(default=None, description="PDF metadata")
    document_properties: Optional[Dict[str, Any]] = Field(
        default=None, description="Document properties (for DOCX)"
    )
    encoding: Optional[str] = Field(default=None, description="Text encoding (for TXT)")
    additional_metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional custom metadata"
    )


class ExtractedDocumentResponse(BaseModel):
    """Response model for extracted document"""
    document_id: str = Field(..., description="Unique document identifier")
    file_name: str = Field(..., description="Original file name")
    file_type: str = Field(..., description="Document type (pdf, docx, txt)")
    content: str = Field(..., description="Extracted full text content")
    content_length: int = Field(..., description="Length of extracted content")
    page_count: Optional[int] = Field(default=None, description="Total page count")
    pages: List[PageContent] = Field(default_factory=list, description="Page-by-page content")
    metadata: DocumentMetadata = Field(..., description="Document metadata")
    ingestion_timestamp: datetime = Field(..., description="When document was ingested")
    file_size_bytes: int = Field(..., description="Original file size")


class DocumentIngestionResponse(BaseModel):
    """Response model for document ingestion result"""
    status: str = Field(default="success", description="Ingestion status")
    document_id: str = Field(..., description="Document ID")
    file_name: str = Field(..., description="File name")
    file_type: str = Field(..., description="File type")
    content_length: int = Field(..., description="Content length")
    message: Optional[str] = Field(default=None, description="Status message")


class FileValidationResponse(BaseModel):
    """Response model for file validation"""
    is_valid: bool = Field(..., description="Is file valid")
    file_name: str = Field(..., description="File name")
    file_type: Optional[str] = Field(default=None, description="File type if valid")
    file_size_bytes: Optional[int] = Field(default=None, description="File size in bytes")
    error: Optional[str] = Field(default=None, description="Validation error if invalid")


class BatchIngestionResponse(BaseModel):
    """Response model for batch ingestion"""
    total_files: int = Field(..., description="Total files ingested")
    successful: int = Field(..., description="Successfully ingested")
    failed: int = Field(..., description="Failed ingestions")
    documents: List[DocumentIngestionResponse] = Field(
        ..., description="Ingestion results"
    )
    errors: List[Dict[str, Any]] = Field(
        default_factory=list, description="Error details"
    )


# ============= Response Models =============

class RetrievedDocument(BaseModel):
    """Retrieved document chunk with metadata"""
    document_id: str
    content: str
    score: float
    metadata: Dict[str, Any]


class RAGResponse(BaseModel):
    """RAG system response"""
    query: str
    answer: str
    retrieved_documents: List[RetrievedDocument]
    confidence_score: float
    processing_time_ms: float


class HealthCheckResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    environment: str
    timestamp: datetime


# ============= Internal Models =============

class Document(BaseModel):
    """Document model for internal processing"""
    document_id: str
    content: str
    metadata: Dict[str, Any]
    created_at: datetime
    updated_at: datetime


class EvaluationMetrics(BaseModel):
    """Evaluation metrics for RAG system"""
    retrieval_precision: float
    retrieval_recall: float
    answer_relevance: float
    latency_ms: float
    throughput_qps: float


# ============= Embedding Models =============

class EmbeddingMetadataResponse(BaseModel):
    """Metadata for an embedding"""
    chunk_id: str = Field(..., description="Chunk identifier")
    model: str = Field(..., description="Model used for embedding")
    dimension: int = Field(..., description="Embedding dimension")
    created_at: datetime = Field(..., description="Creation timestamp")


class EmbeddingResponse(BaseModel):
    """Single embedding response"""
    chunk_id: str = Field(..., description="Chunk identifier")
    text: str = Field(..., description="Original text")
    vector: List[float] = Field(..., description="Embedding vector")
    dimension: int = Field(..., description="Vector dimension")
    magnitude: float = Field(..., description="Vector magnitude")
    metadata: EmbeddingMetadataResponse = Field(..., description="Embedding metadata")


class EmbeddingBatchResponse(BaseModel):
    """Batch embedding response"""
    embeddings: List[EmbeddingResponse] = Field(..., description="Generated embeddings")
    total_count: int = Field(..., description="Total embeddings requested")
    successful_count: int = Field(..., description="Successfully generated")
    failed_count: int = Field(..., description="Failed generations")
    success_rate: float = Field(..., description="Success rate percentage")
    model: str = Field(..., description="Model used")
    dimension: int = Field(..., description="Embedding dimension")
    processing_time_ms: float = Field(..., description="Processing time in ms")
    failed_chunk_ids: List[str] = Field(
        default_factory=list, description="IDs of failed chunks"
    )


class DocumentEmbeddingResponse(BaseModel):
    """Embedding result for entire document"""
    document_id: str = Field(..., description="Document identifier")
    document_source: str = Field(..., description="Document source/filename")
    total_chunks: int = Field(..., description="Total chunks in document")
    successful_chunks: int = Field(..., description="Successfully embedded")
    failed_chunks: int = Field(..., description="Failed embeddings")
    success_rate: float = Field(..., description="Success rate percentage")
    embeddings: List[EmbeddingResponse] = Field(
        ..., description="All embeddings for document"
    )
    model: str = Field(..., description="Model used")
    dimension: int = Field(..., description="Embedding dimension")
    processing_time_ms: float = Field(..., description="Processing time in ms")
    failed_chunk_ids: List[str] = Field(
        default_factory=list, description="IDs of failed chunks"
    )


class EmbeddingProgressResponse(BaseModel):
    """Progress tracking for embedding generation"""
    total: int = Field(..., description="Total chunks to process")
    processed: int = Field(..., description="Chunks processed so far")
    successful: int = Field(..., description="Successful embeddings")
    failed: int = Field(..., description="Failed embeddings")
    percentage: float = Field(..., description="Percentage completed")
    elapsed_time_sec: float = Field(..., description="Elapsed time in seconds")
    estimated_remaining_sec: float = Field(..., description="Estimated remaining time")


class BatchEmbeddingRequest(BaseModel):
    """Request for batch embedding generation"""
    chunks: List[Dict[str, str]] = Field(
        ..., description="List of chunks with 'chunk_id' and 'text'"
    )


class DocumentEmbeddingRequest(BaseModel):
    """Request for embedding document chunks"""
    document_id: str = Field(..., description="Document identifier")
    document_source: str = Field(..., description="Document source/filename")
    chunks: List[Dict[str, str]] = Field(
        ..., description="Chunks with 'chunk_id' and 'text'"
    )


# ============= Phase 6: Vector Storage Models =============

class VectorMetadataResponse(BaseModel):
    """Metadata associated with stored vector"""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    document_id: str = Field(..., description="Document identifier")
    source_file: str = Field(..., description="Original source file")
    page_number: Optional[int] = Field(default=None, description="Page number")
    section: Optional[str] = Field(default=None, description="Section/chapter name")
    chunk_index: int = Field(..., description="Chunk position in document")
    total_chunks: int = Field(..., description="Total chunks in document")
    custom_metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Custom metadata"
    )


class StoredVectorResponse(BaseModel):
    """Stored vector in ChromaDB"""
    chunk_id: str = Field(..., description="Chunk identifier")
    text: str = Field(..., description="Original chunk text")
    metadata: VectorMetadataResponse = Field(..., description="Vector metadata")
    model: str = Field(..., description="Embedding model used")
    dimension: int = Field(..., description="Vector dimension")
    stored_at: datetime = Field(..., description="Storage timestamp")


class StorageResultResponse(BaseModel):
    """Result of storage operation"""
    success: bool = Field(..., description="Operation success status")
    stored_count: int = Field(default=0, description="Vectors stored")
    failed_count: int = Field(default=0, description="Vectors failed")
    error: Optional[str] = Field(default=None, description="Error message")
    storage_time_ms: float = Field(..., description="Operation time in ms")
    collection_name: str = Field(..., description="Collection name")


class RetrievedVectorResponse(BaseModel):
    """Retrieved vector from similarity search"""
    chunk_id: str = Field(..., description="Chunk identifier")
    text: str = Field(..., description="Chunk text")
    metadata: VectorMetadataResponse = Field(..., description="Vector metadata")
    distance: Optional[float] = Field(default=None, description="Distance metric")
    similarity_score: Optional[float] = Field(default=None, description="Similarity score")


class RetrievalResultResponse(BaseModel):
    """Result of retrieval operation"""
    success: bool = Field(..., description="Operation success")
    vectors: List[RetrievedVectorResponse] = Field(
        default_factory=list, description="Retrieved vectors"
    )
    retrieved_count: int = Field(default=0, description="Vectors retrieved")
    retrieval_time_ms: float = Field(..., description="Operation time in ms")
    error: Optional[str] = Field(default=None, description="Error message")


class CollectionStatsResponse(BaseModel):
    """Statistics for a collection"""
    name: str = Field(..., description="Collection name")
    document_count: int = Field(default=0, description="Number of documents")
    chunk_count: int = Field(default=0, description="Number of chunks")
    vector_count: int = Field(default=0, description="Number of vectors")
    dimension: int = Field(default=0, description="Vector dimension")
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)


class SimilaritySearchRequest(BaseModel):
    """Request for similarity search"""
    query_vector: List[float] = Field(..., description="Query embedding vector")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results")
    collection_name: Optional[str] = Field(
        default=None, description="Collection to search"
    )


class MetadataFilterRequest(BaseModel):
    """Request with metadata filters"""
    query_vector: List[float] = Field(..., description="Query embedding")
    top_k: int = Field(default=5, description="Number of results")
    filters: Dict[str, Any] = Field(
        default_factory=dict, description="Metadata filters"
    )
    collection_name: Optional[str] = Field(
        default=None, description="Collection name"
    )


class UpdateVectorRequest(BaseModel):
    """Request to update vector metadata"""
    chunk_id: str = Field(..., description="Chunk to update")
    metadata: Optional[Dict[str, Any]] = Field(
        default=None, description="New metadata"
    )
    collection_name: Optional[str] = Field(
        default=None, description="Collection name"
    )


class DeleteVectorRequest(BaseModel):
    """Request to delete vector(s)"""
    chunk_ids: List[str] = Field(..., description="Chunk IDs to delete")
    collection_name: Optional[str] = Field(
        default=None, description="Collection name"
    )


class DeleteResultResponse(BaseModel):
    """Result of deletion"""
    success: bool = Field(..., description="Success status")
    deleted_count: int = Field(default=0, description="Vectors deleted")
    error: Optional[str] = Field(default=None, description="Error message")
    deletion_time_ms: float = Field(..., description="Operation time in ms")


class UpdateResultResponse(BaseModel):
    """Result of update operation"""
    success: bool = Field(..., description="Success status")
    updated_count: int = Field(default=0, description="Vectors updated")
    error: Optional[str] = Field(default=None, description="Error message")
    update_time_ms: float = Field(..., description="Operation time in ms")


# ============= Phase 7: Unified Retrieval Models =============

class RankedChunkResponse(BaseModel):
    """Ranked document chunk from retrieval"""
    chunk_id: str = Field(..., description="Chunk identifier")
    text: str = Field(..., description="Chunk text")
    source_file: str = Field(..., description="Source file")
    page_number: Optional[int] = Field(default=None, description="Page number")
    section: Optional[str] = Field(default=None, description="Section name")
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Chunk metadata"
    )
    vector_score: Optional[float] = Field(default=None, description="Vector similarity")
    keyword_score: Optional[float] = Field(default=None, description="BM25 score")
    final_score: float = Field(..., description="Final combined score")
    rank: int = Field(..., description="Rank in results")


class UnifiedRetrievalResponse(BaseModel):
    """Unified retrieval result combining vector and keyword search"""
    success: bool = Field(..., description="Retrieval success")
    query: str = Field(default="", description="Original query")
    chunks: List[RankedChunkResponse] = Field(
        default_factory=list, description="Retrieved chunks"
    )
    retrieved_count: int = Field(default=0, description="Total retrieved")
    retrieval_time_ms: float = Field(..., description="Operation time in ms")
    mode: str = Field(default="hybrid", description="Retrieval mode")
    vector_count: int = Field(default=0, description="Vector search results")
    keyword_count: int = Field(default=0, description="Keyword search results")
    error: Optional[str] = Field(default=None, description="Error message")


class HybridRetrievalRequest(BaseModel):
    """Request for hybrid retrieval"""
    query: str = Field(..., description="Query text")
    query_vector: List[float] = Field(..., description="Query embedding")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results")
    collection_name: Optional[str] = Field(
        default=None, description="Collection to search"
    )
    vector_weight: float = Field(
        default=0.6, ge=0.0, le=1.0, description="Vector score weight"
    )
    keyword_weight: float = Field(
        default=0.4, ge=0.0, le=1.0, description="Keyword score weight"
    )
    vector_threshold: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Minimum vector similarity"
    )
    keyword_threshold: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Minimum keyword score"
    )


class KeywordSearchRequest(BaseModel):
    """Request for keyword-only search"""
    query: str = Field(..., description="Query text")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results")


class SemanticSearchRequest(BaseModel):
    """Request for semantic similarity search"""
    query_vector: List[float] = Field(..., description="Query embedding (1024D)")
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results")
    collection_name: Optional[str] = Field(
        default=None, description="Collection to search"
    )
    similarity_threshold: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Minimum similarity score (0=no threshold)"
    )


class SemanticSearchAdvancedRequest(BaseModel):
    """Advanced semantic search with detailed options"""
    query_vector: List[float] = Field(..., description="Query embedding (1024D)")
    top_k: int = Field(default=5, ge=1, le=100, description="Maximum results")
    collection_name: Optional[str] = Field(
        default=None, description="Collection to search"
    )
    similarity_threshold: float = Field(
        default=0.0, ge=0.0, le=1.0, description="Minimum similarity score"
    )
    return_metadata: bool = Field(
        default=True, description="Include metadata in results"
    )
    return_scores: bool = Field(
        default=True, description="Include similarity scores"
    )



class BM25IndexRequest(BaseModel):
    """Request to index documents for BM25"""
    documents: List[Dict[str, Any]] = Field(
        ..., description="Documents to index"
    )
    collection_name: Optional[str] = Field(
        default=None, description="Collection name"
    )


class BM25IndexResponse(BaseModel):
    """Response from BM25 indexing"""
    success: bool = Field(..., description="Indexing success")
    indexed_count: int = Field(default=0, description="Documents indexed")
    index_built: bool = Field(default=False, description="Index built")
    index_time_ms: float = Field(..., description="Operation time in ms")
    error: Optional[str] = Field(default=None, description="Error message")


class BM25StatsResponse(BaseModel):
    """BM25 index statistics"""
    document_count: int = Field(..., description="Documents in index")
    total_tokens: int = Field(..., description="Total tokens")
    avg_tokens_per_doc: float = Field(..., description="Average tokens")
    index_built: bool = Field(..., description="Index built")
    k1: float = Field(..., description="BM25 k1 parameter")
    b: float = Field(..., description="BM25 b parameter")


class BatchSearchRequest(BaseModel):
    """Request for batch keyword search"""
    queries: List[str] = Field(..., description="Multiple queries")
    top_k: int = Field(default=5, ge=1, le=100, description="Results per query")


class BatchSearchResponse(BaseModel):
    """Response from batch keyword search"""
    success: bool = Field(..., description="Batch success")
    results: List[UnifiedRetrievalResponse] = Field(
        default_factory=list, description="Results per query"
    )
    batch_time_ms: float = Field(..., description="Total time in ms")
    error: Optional[str] = Field(default=None, description="Error message")


# ============= Phase 8: Reranking Models =============

class RerankingRequest(BaseModel):
    """Request for document reranking"""
    query: str = Field(..., description="Query text")
    documents: List[Dict[str, Any]] = Field(
        ..., description="Documents to rerank with 'text' field"
    )
    top_n: int = Field(
        default=3, ge=1, le=100, description="Top N documents to return after reranking"
    )
    mode: str = Field(
        default="auto", 
        description="Reranking mode: cohere, sbert, or auto"
    )
    text_field: str = Field(
        default="text", description="Field name containing text to rerank"
    )


class RerankingDocumentResponse(BaseModel):
    """Single reranked document"""
    chunk_id: str = Field(..., description="Document identifier")
    text: str = Field(..., description="Document text")
    source_file: str = Field(default="", description="Source file")
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Document metadata"
    )
    original_rank: Optional[int] = Field(
        default=None, description="Original retrieval rank"
    )
    rerank_score: float = Field(..., description="Reranking confidence score")
    rerank_rank: int = Field(..., description="Rank after reranking")


class RerankingResponse(BaseModel):
    """Response from reranking operation"""
    success: bool = Field(..., description="Reranking success")
    documents: List[RerankingDocumentResponse] = Field(
        default_factory=list, description="Reranked documents"
    )
    total_docs: int = Field(..., description="Total documents reranked")
    reranked_count: int = Field(..., description="Documents in result")
    mode: str = Field(..., description="Reranking mode used")
    reranking_time_ms: float = Field(..., description="Operation time in ms")
    error: Optional[str] = Field(default=None, description="Error message")


class RerankingStatusResponse(BaseModel):
    """Status of reranking service"""
    cohere_available: bool = Field(..., description="Cohere reranker available")
    sbert_available: bool = Field(..., description="SBERT reranker available")
    available_modes: List[str] = Field(
        ..., description="Available reranking modes"
    )
    cohere_model: str = Field(..., description="Cohere model name")
    sbert_model: str = Field(..., description="SBERT model name")


class HybridRetrievalWithRerankingRequest(BaseModel):
    """Request for hybrid retrieval followed by reranking"""
    query: str = Field(..., description="Query text")
    query_vector: List[float] = Field(..., description="Query embedding")
    top_k: int = Field(default=10, ge=1, le=100, description="Initial retrieval top-k")
    top_n_rerank: int = Field(
        default=5, ge=1, le=50, description="Final top-n after reranking"
    )
    collection_name: Optional[str] = Field(
        default=None, description="Collection to search"
    )
    vector_weight: float = Field(
        default=0.6, ge=0.0, le=1.0, description="Vector score weight"
    )
    keyword_weight: float = Field(
        default=0.4, ge=0.0, le=1.0, description="Keyword score weight"
    )
    rerank_mode: str = Field(
        default="auto", 
        description="Reranking mode: cohere, sbert, or auto"
    )
    include_rerank_scores: bool = Field(
        default=True, description="Include reranking scores in response"
    )


class HybridRetrievalWithRerankingResponse(BaseModel):
    """Response from hybrid retrieval with reranking"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    initial_retrieval: Dict[str, Any] = Field(
        ..., description="Initial hybrid retrieval results"
    )
    reranked_documents: List[RerankingDocumentResponse] = Field(
        ..., description="Final reranked documents"
    )
    initial_count: int = Field(..., description="Initial retrieval count")
    final_count: int = Field(..., description="Final reranked count")
    retrieval_time_ms: float = Field(..., description="Retrieval time")
    reranking_time_ms: float = Field(..., description="Reranking time")
    total_time_ms: float = Field(..., description="Total operation time")
    rerank_mode: str = Field(..., description="Reranking mode used")
    error: Optional[str] = Field(default=None, description="Error message")


# ============= Phase 9: Query Router Models =============

class QueryRouterRequest(BaseModel):
    """Request for query routing and classification"""
    query: str = Field(..., description="Query to classify and route")


class QueryRouterResponse(BaseModel):
    """Response from query router with routing decision"""
    query: str = Field(..., description="Original query")
    query_type: str = Field(
        ..., description="Query type: fact_search, summary, or comparison"
    )
    strategy: str = Field(
        ..., description="Retrieval strategy: bm25_heavy, vector_heavy, or balanced"
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Classification confidence score"
    )
    bm25_weight: float = Field(
        ..., ge=0.0, le=1.0, description="Recommended BM25 weight"
    )
    vector_weight: float = Field(
        ..., ge=0.0, le=1.0, description="Recommended vector weight"
    )
    reasoning: str = Field(..., description="Explanation of routing decision")


class QueryRouterInfoResponse(BaseModel):
    """Information about query router capabilities"""
    query_types: List[Dict[str, Any]] = Field(
        ..., description="Available query types with examples"
    )
    strategies: List[Dict[str, Any]] = Field(
        ..., description="Available retrieval strategies"
    )


class RouteAwareRetrievalRequest(BaseModel):
    """Request for query routing followed by retrieval"""
    query: str = Field(..., description="Query text")
    query_vector: List[float] = Field(..., description="Query embedding")
    top_k: int = Field(default=10, ge=1, le=100, description="Top-k results")
    collection_name: Optional[str] = Field(
        default=None, description="Collection to search"
    )
    use_routing: bool = Field(
        default=True, description="Use query router to determine weights"
    )
    override_strategy: Optional[str] = Field(
        default=None, description="Override auto-selected strategy"
    )


class RouteAwareRetrievalResponse(BaseModel):
    """Response from route-aware retrieval"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    routing_decision: QueryRouterResponse = Field(
        ..., description="Query routing decision"
    )
    retrieval_results: UnifiedRetrievalResponse = Field(
        ..., description="Retrieval results using routed strategy"
    )
    error: Optional[str] = Field(default=None, description="Error message")


class IntegratedRetrievalResponse(BaseModel):
    """Response from fully integrated routing + retrieval"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    # Routing information
    query_type: str = Field(..., description="Classified query type")
    strategy: str = Field(..., description="Selected retrieval strategy")
    routing_confidence: float = Field(..., description="Classification confidence")
    bm25_weight: float = Field(..., description="BM25 weight used")
    vector_weight: float = Field(..., description="Vector weight used")
    routing_reasoning: str = Field(..., description="Routing explanation")
    routing_time_ms: float = Field(..., description="Routing classification time")
    # Retrieval results
    chunks: List[Dict[str, Any]] = Field(..., description="Retrieved and ranked chunks")
    retrieved_count: int = Field(..., description="Number of chunks retrieved")
    retrieval_time_ms: float = Field(..., description="Retrieval operation time")
    # Performance
    total_time_ms: float = Field(..., description="Total operation time")
    vector_count: int = Field(..., description="Chunks from vector search")
    keyword_count: int = Field(..., description="Chunks from keyword search")
    error: Optional[str] = Field(default=None, description="Error message")


# ============= Citation Models =============

class CitationMetadata(BaseModel):
    """Citation information for a single source"""
    document_name: str = Field(..., description="Source document file name")
    page_number: int = Field(..., ge=0, description="Page number in document")
    chunk_id: str = Field(..., description="Chunk ID in retrieval system")
    text_excerpt: str = Field(..., description="Brief excerpt from source")
    relevance_score: float = Field(..., ge=0.0, le=1.0, description="Relevance score")
    sequence_num: int = Field(..., ge=1, description="Citation sequence number")


class CitedStatementModel(BaseModel):
    """A statement with its citations"""
    statement_text: str = Field(..., description="The actual statement text")
    citations: List[CitationMetadata] = Field(
        ..., description="Citations for this statement"
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Citation confidence"
    )
    statement_index: int = Field(..., ge=1, description="Statement index in response")


class CitationGenerationRequest(BaseModel):
    """Request to generate citations for response"""
    response_text: str = Field(..., description="LLM-generated response text")
    source_chunks: List[Dict[str, Any]] = Field(
        ..., description="Source chunks with metadata"
    )
    max_citations_per_statement: int = Field(
        default=3, ge=1, le=10, description="Max citations per statement"
    )
    confidence_threshold: float = Field(
        default=0.3, ge=0.0, le=1.0, description="Minimum relevance threshold"
    )


class CitationGenerationResponse(BaseModel):
    """Response with generated citations"""
    success: bool = Field(..., description="Operation success")
    response_text: str = Field(..., description="Original response text")
    cited_statements: List[CitedStatementModel] = Field(
        ..., description="Statements with citations"
    )
    total_citations: int = Field(..., ge=0, description="Total citation count")
    unique_sources: int = Field(
        ..., ge=0, description="Count of unique source documents"
    )
    generation_time_ms: float = Field(
        ..., description="Citation generation time"
    )
    error: Optional[str] = Field(default=None, description="Error message if any")


class FormattedResponseRequest(BaseModel):
    """Request to generate formatted response with citations"""
    response_text: str = Field(..., description="Response text to format")
    source_chunks: List[Dict[str, Any]] = Field(
        ..., description="Source documents"
    )
    format_type: str = Field(
        default="markdown",
        description="Format type: 'markdown', 'apa', or 'plain'",
    )


class FormattedResponseResponse(BaseModel):
    """Formatted response with embedded citations"""
    success: bool = Field(..., description="Operation success")
    formatted_text: str = Field(..., description="Formatted response with citations")
    format_type: str = Field(..., description="Format used")
    error: Optional[str] = Field(default=None, description="Error message if any")


# ============= Context Verification Models =============

class SimilarityMetricsModel(BaseModel):
    """Similarity score metrics"""
    mean_similarity: float = Field(..., description="Mean similarity score")
    max_similarity: float = Field(..., description="Max similarity score")
    min_similarity: float = Field(..., description="Min similarity score")
    std_dev: float = Field(..., description="Standard deviation")
    percentile_90: float = Field(..., description="90th percentile score")


class RerankingMetricsModel(BaseModel):
    """Reranking score metrics"""
    mean_rerank_score: float = Field(..., description="Mean rerank score")
    max_rerank_score: float = Field(..., description="Max rerank score")
    min_rerank_score: float = Field(..., description="Min rerank score")
    has_rerank_scores: bool = Field(..., description="Whether rerank scores exist")


class CoverageMetricsModel(BaseModel):
    """Retrieval coverage metrics"""
    retrieved_count: int = Field(..., ge=0, description="Number of docs retrieved")
    total_available: int = Field(..., ge=0, description="Total docs available")
    coverage_ratio: float = Field(..., ge=0.0, le=1.0, description="Coverage ratio")
    unique_sources: int = Field(..., ge=0, description="Count of unique sources")
    avg_chunk_length: float = Field(..., ge=0, description="Average chunk length")


class ConfidenceScoresModel(BaseModel):
    """Confidence component scores"""
    similarity_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Similarity confidence [0-1]"
    )
    reranking_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Reranking confidence [0-1]"
    )
    coverage_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Coverage confidence [0-1]"
    )
    overall_confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Overall confidence [0-1]"
    )


class ContextVerificationRequest(BaseModel):
    """Request to verify context sufficiency"""
    query: str = Field(..., description="User query")
    retrieved_chunks: List[Dict[str, Any]] = Field(
        ..., description="Chunks from retrieval stage"
    )
    reranked_chunks: Optional[List[Dict[str, Any]]] = Field(
        default=None, description="Chunks after reranking (optional)"
    )
    overall_threshold: float = Field(
        default=0.5, ge=0.0, le=1.0, description="Confidence threshold"
    )


class ContextVerificationResponse(BaseModel):
    """Response with context verification result"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    verified: bool = Field(
        ..., description="True if context is sufficient for answer generation"
    )
    confidence_level: str = Field(
        ..., description="Confidence level: high, medium, low, insufficient"
    )
    confidence_scores: ConfidenceScoresModel = Field(
        ..., description="Individual confidence component scores"
    )
    similarity_metrics: SimilarityMetricsModel = Field(
        ..., description="Vector search similarity metrics"
    )
    reranking_metrics: RerankingMetricsModel = Field(
        ..., description="Reranking score metrics"
    )
    coverage_metrics: CoverageMetricsModel = Field(
        ..., description="Retrieval coverage metrics"
    )
    reasoning: str = Field(..., description="Verification reasoning")
    recommendations: List[str] = Field(
        ..., description="Recommendations for improvement"
    )
    verification_time_ms: float = Field(..., description="Verification time")
    error: Optional[str] = Field(default=None, description="Error message if any")


# ============= Metadata Filter Models =============

class DateRangeModel(BaseModel):
    """Date range filter model"""
    start_date: Optional[str] = Field(
        default=None, description="Start date (ISO 8601, YYYY-MM-DD)"
    )
    end_date: Optional[str] = Field(
        default=None, description="End date (ISO 8601, YYYY-MM-DD)"
    )


class MetadataFilterCriteriaModel(BaseModel):
    """Metadata filter criteria model"""
    document_type: Optional[str] = Field(
        default=None, description="Single document type (e.g., HR, Finance)"
    )
    document_types: Optional[List[str]] = Field(
        default=None, description="Multiple document types (OR logic)"
    )
    date_range: Optional[DateRangeModel] = Field(
        default=None, description="Filter by date range"
    )
    author: Optional[str] = Field(default=None, description="Single author name")
    authors: Optional[List[str]] = Field(
        default=None, description="Multiple author names (OR logic)"
    )
    department: Optional[str] = Field(default=None, description="Single department")
    departments: Optional[List[str]] = Field(
        default=None, description="Multiple departments (OR logic)"
    )
    custom_fields: Dict[str, Any] = Field(
        default_factory=dict, description="Additional metadata filters"
    )


class FilterStatisticsModel(BaseModel):
    """Filter statistics model"""
    original_count: int = Field(..., ge=0, description="Original document count")
    filtered_count: int = Field(..., ge=0, description="After filtering count")
    filtered_out: int = Field(..., ge=0, description="Documents removed")
    filter_ratio: float = Field(..., ge=0.0, le=1.0, description="Ratio remaining")


class FilteredRetrievalRequest(BaseModel):
    """Request for metadata-filtered retrieval"""
    query: str = Field(..., description="Search query")
    query_vector: Optional[List[float]] = Field(
        default=None, description="Query vector (optional)"
    )
    metadata_filter: Optional[MetadataFilterCriteriaModel] = Field(
        default=None, description="Metadata filter criteria"
    )
    top_k: int = Field(default=5, ge=1, le=100, description="Number of results")
    bm25_weight: float = Field(
        default=0.4, ge=0.0, le=1.0, description="BM25 weight in hybrid"
    )
    vector_weight: float = Field(
        default=0.6, ge=0.0, le=1.0, description="Vector weight in hybrid"
    )


class FilteredRetrievalResponse(BaseModel):
    """Response with filtered retrieval results"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    documents: List[Dict[str, Any]] = Field(
        ..., description="Retrieved and filtered documents"
    )
    filters_applied: Optional[List[str]] = Field(
        default=None, description="Human-readable filter descriptions"
    )
    original_count: int = Field(..., ge=0, description="Count before filtering")
    filtered_count: int = Field(..., ge=0, description="Count after filtering")
    statistics: Optional[FilterStatisticsModel] = Field(
        default=None, description="Filter statistics"
    )
    retrieval_time_ms: float = Field(..., description="Retrieval time")
    filtering_time_ms: float = Field(..., description="Filtering time")
    error: Optional[str] = Field(default=None, description="Error message if any")


# ============= Multi-Document Reasoning Models =============

class DocumentModel(BaseModel):
    """Document for reasoning"""
    doc_id: str = Field(..., description="Document identifier")
    source_file: str = Field(..., description="Source file name")
    page_number: Optional[int] = Field(default=None, description="Page number")
    text: str = Field(..., description="Document text content")
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Document metadata"
    )


class FactModel(BaseModel):
    """Extracted fact model"""
    fact_text: str = Field(..., description="The fact statement")
    doc_id: str = Field(..., description="Source document ID")
    source_file: str = Field(..., description="Source file name")
    page_number: Optional[int] = Field(default=None, description="Page number")
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Fact confidence score"
    )


class ComparisonPointModel(BaseModel):
    """Comparison between facts"""
    concept: str = Field(..., description="What is being compared")
    facts: List[FactModel] = Field(..., description="Facts being compared")
    similarities: List[float] = Field(..., description="Similarity scores")
    differences: List[str] = Field(..., description="Identified differences")
    consensus: bool = Field(..., description="True if facts agree")


class ComparisonRequest(BaseModel):
    """Request to compare multiple documents"""
    query: str = Field(..., description="Query context")
    documents: List[DocumentModel] = Field(
        ..., description="Documents to compare"
    )
    concepts: Optional[List[str]] = Field(
        default=None, description="Specific concepts to compare"
    )


class ComparisonResponse(BaseModel):
    """Response with document comparison results"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    comparison_points: List[ComparisonPointModel] = Field(
        ..., description="Extracted comparison points"
    )
    agreements: List[str] = Field(..., description="Items documents agree on")
    disagreements: List[str] = Field(
        ..., description="Items documents disagree on"
    )
    confidence_score: float = Field(
        ..., ge=0.0, le=1.0, description="Overall confidence"
    )
    reasoning_time_ms: float = Field(..., description="Reasoning execution time")
    error: Optional[str] = Field(default=None, description="Error message if any")


class SummarizedInfoModel(BaseModel):
    """Information aggregated from multiple documents"""
    topic: str = Field(..., description="Topic/concept")
    aggregated_statement: str = Field(
        ..., description="Aggregated information statement"
    )
    supporting_facts: List[FactModel] = Field(
        ..., description="Supporting facts from documents"
    )
    consensus_level: float = Field(
        ..., ge=0.0, le=1.0, description="How much docs agree (0-1)"
    )
    unique_perspectives: List[str] = Field(
        ..., description="Unique viewpoints from specific sources"
    )


class SummarizationRequest(BaseModel):
    """Request to summarize multiple documents"""
    query: str = Field(..., description="Query context")
    documents: List[DocumentModel] = Field(
        ..., description="Documents to summarize"
    )


class SummarizationResponse(BaseModel):
    """Response with multi-document summarization"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    summarized_info: List[SummarizedInfoModel] = Field(
        ..., description="Aggregated information by topic"
    )
    overall_summary: str = Field(..., description="Overall summary")
    doc_coverage: Dict[str, int] = Field(
        ..., description="How many topics each doc covers"
    )
    consensus_average: float = Field(
        ..., ge=0.0, le=1.0, description="Average consensus across topics"
    )
    reasoning_time_ms: float = Field(..., description="Reasoning time")
    error: Optional[str] = Field(default=None, description="Error message if any")


class ContradictionModel(BaseModel):
    """Detected contradiction between documents"""
    concept: str = Field(..., description="What is contradicted")
    statement1: str = Field(..., description="Statement from doc 1")
    statement2: str = Field(..., description="Statement from doc 2")
    doc1: str = Field(..., description="Document 1 source")
    doc2: str = Field(..., description="Document 2 source")
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Contradiction confidence"
    )
    category: str = Field(
        ..., description="Type: factual, numerical, temporal, logical"
    )


class ContradictionDetectionRequest(BaseModel):
    """Request to detect contradictions"""
    query: str = Field(..., description="Query context")
    documents: List[DocumentModel] = Field(
        ..., description="Documents to analyze"
    )


class ContradictionDetectionResponse(BaseModel):
    """Response with contradiction detection results"""
    success: bool = Field(..., description="Operation success")
    query: str = Field(..., description="Original query")
    contradictions: List[ContradictionModel] = Field(
        ..., description="Detected contradictions"
    )
    contradiction_count: int = Field(..., ge=0, description="Total contradictions")
    high_confidence_count: int = Field(
        ..., ge=0, description="High-confidence contradictions (>=0.7)"
    )
    consistency_score: float = Field(
        ..., ge=0.0, le=1.0, description="Overall consistency (1.0=no contradictions)"
    )
    reasoning_time_ms: float = Field(..., description="Reasoning time")
    error: Optional[str] = Field(default=None, description="Error message if any")


# ============= RAGAS Evaluation Models =============


class FaithfulnessScoreModel(BaseModel):
    """Faithfulness evaluation: Answer grounded in context"""
    score: float = Field(
        ..., ge=0.0, le=1.0, description="Faithfulness score (0.0-1.0)"
    )
    sentence_scores: Dict[str, float] = Field(
        ..., description="Per-sentence faithfulness scores"
    )
    unfaithful_statements: List[str] = Field(
        default_factory=list, description="Statements not grounded in context"
    )
    explanation: str = Field(..., description="Explanation of scoring")


class AnswerRelevancyScoreModel(BaseModel):
    """Answer relevancy evaluation: Answer addresses query"""
    score: float = Field(
        ..., ge=0.0, le=1.0, description="Answer relevancy score (0.0-1.0)"
    )
    relevant_statements: List[str] = Field(
        default_factory=list, description="Statements relevant to query"
    )
    irrelevant_statements: List[str] = Field(
        default_factory=list, description="Tangential statements"
    )
    explanation: str = Field(..., description="Explanation of scoring")


class ContextPrecisionScoreModel(BaseModel):
    """Context precision evaluation: Fraction of retrieved context relevant to query"""
    score: float = Field(
        ..., ge=0.0, le=1.0, description="Context precision score (0.0-1.0)"
    )
    relevant_context_items: List[int] = Field(
        ..., description="Indices of relevant context items"
    )
    irrelevant_context_items: List[int] = Field(
        ..., description="Indices of irrelevant context items"
    )
    precision: float = Field(
        ..., ge=0.0, le=1.0, description="Fraction of retrieved context relevant"
    )
    explanation: str = Field(..., description="Explanation of scoring")


class ContextRecallScoreModel(BaseModel):
    """Context recall evaluation: Fraction of relevant context retrieved"""
    score: float = Field(
        ..., ge=0.0, le=1.0, description="Context recall score (0.0-1.0)"
    )
    retrieved_relevant_items: List[int] = Field(
        ..., description="Retrieved items that are relevant"
    )
    missed_relevant_items: List[str] = Field(
        ..., description="Relevant information not in context"
    )
    recall: float = Field(
        ..., ge=0.0, le=1.0, description="Fraction of relevant context retrieved"
    )
    explanation: str = Field(..., description="Explanation of scoring")


class EvaluationResultModel(BaseModel):
    """Complete RAGAS evaluation result for a query-answer pair"""
    query_id: str = Field(..., description="Unique query ID")
    query: str = Field(..., description="Original user query")
    answer: str = Field(..., description="Generated RAG answer")
    context: List[str] = Field(..., description="Retrieved context documents")
    retrieved_at: datetime = Field(..., description="When context was retrieved")
    evaluated_at: datetime = Field(..., description="When evaluation occurred")
    faithfulness: FaithfulnessScoreModel = Field(
        ..., description="Faithfulness evaluation"
    )
    answer_relevancy: AnswerRelevancyScoreModel = Field(
        ..., description="Answer relevancy evaluation"
    )
    context_precision: ContextPrecisionScoreModel = Field(
        ..., description="Context precision evaluation"
    )
    context_recall: ContextRecallScoreModel = Field(
        ..., description="Context recall evaluation"
    )
    overall_score: float = Field(
        ..., ge=0.0, le=1.0, description="Weighted average of all scores"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="Additional evaluation metadata"
    )


class EvaluateRequest(BaseModel):
    """Request to evaluate a query-answer pair"""
    query: str = Field(..., description="User query")
    answer: str = Field(..., description="Generated answer")
    context: List[str] = Field(..., description="Retrieved context documents")
    query_id: Optional[str] = Field(
        default=None, description="Unique query ID (auto-generated if None)"
    )
    ground_truth: Optional[str] = Field(
        default=None, description="Expected answer for validation"
    )
    metadata: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional metadata to store"
    )


class EvaluateResponse(BaseModel):
    """Response with evaluation results"""
    success: bool = Field(..., description="Evaluation success")
    evaluation: Optional[EvaluationResultModel] = Field(
        default=None, description="Evaluation results"
    )
    error: Optional[str] = Field(default=None, description="Error message if any")
    evaluation_time_ms: float = Field(..., description="Evaluation duration")


class EvaluationStatsModel(BaseModel):
    """Aggregate evaluation statistics"""
    total_evaluations: int = Field(..., ge=0, description="Total evaluations")
    average_scores: Dict[str, float] = Field(
        ..., description="Average scores for each metric"
    )
    min_scores: Dict[str, float] = Field(
        ..., description="Minimum scores for each metric"
    )
    max_scores: Dict[str, float] = Field(
        ..., description="Maximum scores for each metric"
    )
    evaluation_trend: List[float] = Field(
        ..., description="Trend of overall scores over time"
    )


class EvaluationHistoryResponse(BaseModel):
    """Response with evaluation history"""
    success: bool = Field(..., description="Operation success")
    total_evaluations: int = Field(..., description="Total evaluations in history")
    recent_evaluations: List[Dict[str, Any]] = Field(
        ..., description="Recent evaluation summaries"
    )
    error: Optional[str] = Field(default=None, description="Error message if any")


class EvaluationStatsResponse(BaseModel):
    """Response with evaluation statistics"""
    success: bool = Field(..., description="Operation success")
    stats: Optional[EvaluationStatsModel] = Field(
        default=None, description="Evaluation statistics"
    )
    error: Optional[str] = Field(default=None, description="Error message if any")

