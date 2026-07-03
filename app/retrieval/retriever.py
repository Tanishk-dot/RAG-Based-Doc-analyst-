"""
Unified retrieval service combining vector and keyword search.

Implements hybrid retrieval with optional reranking for optimal
document ranking across vector and keyword modalities.
"""

import asyncio
import time
import logging
from typing import List, Dict, Optional, Any
from dataclasses import dataclass, field
from enum import Enum

from app.retrieval.storage import ChromaDBStorage
from app.retrieval.bm25 import BM25Retriever, BM25SearchResult
from app.config.exceptions import DocumentProcessingError

logger = logging.getLogger(__name__)


class RetrievalMode(str, Enum):
    """Retrieval mode selection."""

    VECTOR_ONLY = "vector_only"
    KEYWORD_ONLY = "keyword_only"
    HYBRID = "hybrid"  # Combine and rerank


@dataclass
class RankedChunk:
    """Ranked document chunk result."""

    chunk_id: str
    text: str
    source_file: str
    page_number: Optional[int] = None
    section: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    final_score: float = 0.0
    rank: int = 0


@dataclass
class RetrievalResult:
    """Complete retrieval result."""

    success: bool
    chunks: List[RankedChunk] = field(default_factory=list)
    query: str = ""
    retrieved_count: int = 0
    retrieval_time_ms: float = 0.0
    error: Optional[str] = None
    mode: str = "hybrid"
    vector_count: int = 0
    keyword_count: int = 0


@dataclass
class RouterAwareRetrievalResult:
    """Retrieval result with routing decision metadata."""

    success: bool
    chunks: List[RankedChunk] = field(default_factory=list)
    query: str = ""
    retrieved_count: int = 0
    retrieval_time_ms: float = 0.0
    error: Optional[str] = None
    mode: str = "hybrid"
    vector_count: int = 0
    keyword_count: int = 0
    # Routing metadata
    query_type: Optional[str] = None
    strategy: Optional[str] = None
    routing_confidence: float = 0.0
    bm25_weight: float = 0.5
    vector_weight: float = 0.5
    routing_reasoning: str = ""
    routing_time_ms: float = 0.0



class UnifiedRetriever:
    """Unified retrieval service with vector and keyword search."""

    def __init__(
        self,
        vector_db_path: Optional[str] = None,
        bm25_index_path: Optional[str] = None,
        collection_name: str = "documents",
    ):
        """
        Initialize unified retriever.

        Args:
            vector_db_path: Path to ChromaDB storage
            bm25_index_path: Path to BM25 index
            collection_name: Default collection name
        """
        self.vector_storage = ChromaDBStorage(
            db_path=vector_db_path or "./data/chroma",
            collection_name=collection_name,
        )
        self.bm25_retriever = BM25Retriever(index_path=bm25_index_path)
        self.collection_name = collection_name

        logger.info(f"UnifiedRetriever initialized with mode=hybrid")

    async def build_bm25_from_storage(
        self,
        collection_name: Optional[str] = None,
    ) -> bool:
        """
        Build BM25 index from stored vectors in ChromaDB.

        Args:
            collection_name: Collection to index

        Returns:
            Success status
        """
        collection_name = collection_name or self.collection_name

        try:
            logger.info(f"Building BM25 index from {collection_name}...")

            # Get all vectors from ChromaDB
            collection = self.vector_storage._get_collection(collection_name)
            results = collection.get(
                include=["documents", "metadatas"],
            )

            if not results or not results["ids"]:
                logger.warning(f"No documents in collection {collection_name}")
                return False

            # Prepare documents for BM25
            documents = []
            for i, doc_id in enumerate(results["ids"]):
                documents.append(
                    {
                        "doc_id": doc_id,
                        "content": results["documents"][i] if i < len(results["documents"]) else "",
                        "metadata": results["metadatas"][i] if i < len(results["metadatas"]) else {},
                    }
                )

            # Index documents
            indexed = await self.bm25_retriever.index_documents(documents)
            await self.bm25_retriever.build_index()

            logger.info(f"Built BM25 index with {indexed} documents")
            return True

        except Exception as e:
            logger.error(f"Failed to build BM25 index: {e}")
            return False

    async def retrieve_vector_only(
        self,
        query_vector: List[float],
        top_k: int = 5,
        collection_name: Optional[str] = None,
        similarity_threshold: float = 0.0,
    ) -> RetrievalResult:
        """
        Retrieve using vector similarity only.

        Args:
            query_vector: Query embedding (1024D)
            top_k: Number of results (before threshold filtering)
            collection_name: Collection to search
            similarity_threshold: Minimum similarity score (0.0-1.0), 0 = no threshold

        Returns:
            RetrievalResult
        """
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            result = await self.vector_storage.retrieve_similar(
                query_vector,
                top_k=top_k,
                collection_name=collection_name,
            )

            if not result.success:
                return RetrievalResult(success=False, error=result.error)

            # Convert to ranked chunks and apply threshold filtering
            chunks = []
            rank = 1
            for vector in result.vectors:
                similarity = vector.similarity_score or 0.0
                
                # Apply similarity threshold
                if similarity_threshold > 0.0 and similarity < similarity_threshold:
                    logger.debug(
                        f"Skipping vector {vector.chunk_id}: "
                        f"similarity {similarity:.4f} < threshold {similarity_threshold}"
                    )
                    continue
                
                chunk = RankedChunk(
                    chunk_id=vector.chunk_id,
                    text=vector.text,
                    source_file=vector.metadata.source_file,
                    page_number=vector.metadata.page_number,
                    section=vector.metadata.section,
                    metadata=vector.metadata.to_dict(),
                    vector_score=similarity,
                    final_score=similarity,
                    rank=rank,
                )
                chunks.append(chunk)
                rank += 1

            retrieval_time_ms = (time.time() - start_time) * 1000

            return RetrievalResult(
                success=True,
                chunks=chunks,
                retrieved_count=len(chunks),
                retrieval_time_ms=retrieval_time_ms,
                mode="vector_only",
                vector_count=len(chunks),
            )

        except Exception as e:
            retrieval_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Vector retrieval failed: {e}")
            return RetrievalResult(
                success=False,
                error=str(e),
                retrieval_time_ms=retrieval_time_ms,
                mode="vector_only",
            )

    async def retrieve_keyword_only(
        self,
        query: str,
        top_k: int = 5,
    ) -> RetrievalResult:
        """
        Retrieve using BM25 keyword search only.

        Args:
            query: Query text
            top_k: Number of results

        Returns:
            RetrievalResult
        """
        start_time = time.time()

        try:
            result = await self.bm25_retriever.search(query, top_k=top_k)

            if not result.success:
                return RetrievalResult(success=False, error=result.error)

            # Convert to ranked chunks
            chunks = []
            for i, bm25_result in enumerate(result.results, 1):
                chunk = RankedChunk(
                    chunk_id=bm25_result.doc_id,
                    text=bm25_result.content,
                    source_file=bm25_result.metadata.get("source_file", ""),
                    page_number=bm25_result.metadata.get("page_number"),
                    section=bm25_result.metadata.get("section"),
                    metadata=bm25_result.metadata,
                    keyword_score=bm25_result.score,
                    final_score=bm25_result.score,
                    rank=i,
                )
                chunks.append(chunk)

            retrieval_time_ms = (time.time() - start_time) * 1000

            return RetrievalResult(
                success=True,
                query=query,
                chunks=chunks,
                retrieved_count=len(chunks),
                retrieval_time_ms=retrieval_time_ms,
                mode="keyword_only",
                keyword_count=len(chunks),
            )

        except Exception as e:
            retrieval_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Keyword retrieval failed: {e}")
            return RetrievalResult(
                success=False,
                error=str(e),
                retrieval_time_ms=retrieval_time_ms,
                mode="keyword_only",
            )

    async def retrieve_hybrid(
        self,
        query: str,
        query_vector: List[float],
        top_k: int = 5,
        collection_name: Optional[str] = None,
        vector_weight: float = 0.6,
        keyword_weight: float = 0.4,
        vector_threshold: float = 0.0,
        keyword_threshold: float = 0.0,
    ) -> RetrievalResult:
        """
        Retrieve using hybrid vector + keyword search with fusion.

        Args:
            query: Query text
            query_vector: Query embedding (1024D)
            top_k: Number of results
            collection_name: Collection to search
            vector_weight: Weight for vector scores (0-1)
            keyword_weight: Weight for keyword scores (0-1)
            vector_threshold: Minimum vector similarity (0.0-1.0)
            keyword_threshold: Minimum BM25 score (0.0-1.0 normalized)

        Returns:
            RetrievalResult with combined rankings
        """
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            # Parallel retrieval with thresholds
            vector_task = self.retrieve_vector_only(
                query_vector, 
                top_k * 2, 
                collection_name,
                similarity_threshold=vector_threshold,
            )
            keyword_task = self.retrieve_keyword_only(query, top_k * 2)

            vector_result, keyword_result = await asyncio.gather(vector_task, keyword_task)

            if not vector_result.success and not keyword_result.success:
                return RetrievalResult(
                    success=False,
                    error="Both vector and keyword retrieval failed",
                    mode="hybrid",
                )

            # Normalize weights
            total_weight = vector_weight + keyword_weight
            vector_weight = vector_weight / total_weight if total_weight > 0 else 0.5
            keyword_weight = keyword_weight / total_weight if total_weight > 0 else 0.5

            # Combine results with score fusion
            combined: Dict[str, RankedChunk] = {}

            # Add vector results with weighted scores
            if vector_result.success:
                max_vector_score = max(
                    (c.vector_score or 0.0) for c in vector_result.chunks
                ) or 1.0
                for chunk in vector_result.chunks:
                    normalized_score = (chunk.vector_score or 0.0) / max_vector_score
                    chunk.vector_score = normalized_score
                    combined[chunk.chunk_id] = chunk

            # Add/merge keyword results with weighted scores
            if keyword_result.success:
                max_keyword_score = max(
                    (c.keyword_score or 0.0) for c in keyword_result.chunks
                ) or 1.0
                for chunk in keyword_result.chunks:
                    normalized_score = (chunk.keyword_score or 0.0) / max_keyword_score
                    chunk.keyword_score = normalized_score

                    if chunk.chunk_id in combined:
                        # Merge: combine scores
                        existing = combined[chunk.chunk_id]
                        vector_contrib = (existing.vector_score or 0.0) * vector_weight
                        keyword_contrib = normalized_score * keyword_weight
                        existing.final_score = vector_contrib + keyword_contrib
                    else:
                        # New: use keyword score only
                        chunk.final_score = normalized_score * keyword_weight
                        combined[chunk.chunk_id] = chunk

            # Add vector-only results (with only vector weight)
            if vector_result.success:
                for chunk in vector_result.chunks:
                    if chunk.chunk_id not in combined:
                        chunk.final_score = (chunk.vector_score or 0.0) * vector_weight
                        combined[chunk.chunk_id] = chunk

            # Sort by final score and take top-k
            sorted_chunks = sorted(
                combined.values(),
                key=lambda x: x.final_score,
                reverse=True,
            )[:top_k]

            # Rerank
            for i, chunk in enumerate(sorted_chunks, 1):
                chunk.rank = i

            retrieval_time_ms = (time.time() - start_time) * 1000

            return RetrievalResult(
                success=True,
                query=query,
                chunks=sorted_chunks,
                retrieved_count=len(sorted_chunks),
                retrieval_time_ms=retrieval_time_ms,
                mode="hybrid",
                vector_count=len(vector_result.chunks) if vector_result.success else 0,
                keyword_count=len(keyword_result.chunks) if keyword_result.success else 0,
            )

        except Exception as e:
            retrieval_time_ms = (time.time() - start_time) * 1000
            logger.error(f"Hybrid retrieval failed: {e}")
            return RetrievalResult(
                success=False,
                error=str(e),
                retrieval_time_ms=retrieval_time_ms,
                mode="hybrid",
            )

    async def retrieve(
        self,
        query: Optional[str] = None,
        query_vector: Optional[List[float]] = None,
        top_k: int = 5,
        mode: RetrievalMode = RetrievalMode.HYBRID,
        collection_name: Optional[str] = None,
        vector_weight: float = 0.6,
        keyword_weight: float = 0.4,
        similarity_threshold: float = 0.0,
    ) -> RetrievalResult:
        """
        Unified retrieve interface.

        Args:
            query: Query text (required for keyword modes)
            query_vector: Query vector (required for vector modes)
            top_k: Number of results
            mode: Retrieval mode (vector_only, keyword_only, hybrid)
            collection_name: Collection to search
            vector_weight: Weight for vector scores in hybrid mode
            keyword_weight: Weight for keyword scores in hybrid mode
            similarity_threshold: Minimum similarity for vector search (0.0-1.0)

        Returns:
            RetrievalResult with ranked chunks
        """
        collection_name = collection_name or self.collection_name

        if mode == RetrievalMode.VECTOR_ONLY:
            if not query_vector:
                return RetrievalResult(
                    success=False,
                    error="query_vector required for vector_only mode",
                )
            return await self.retrieve_vector_only(
                query_vector, 
                top_k, 
                collection_name,
                similarity_threshold=similarity_threshold,
            )

        elif mode == RetrievalMode.KEYWORD_ONLY:
            if not query:
                return RetrievalResult(
                    success=False,
                    error="query required for keyword_only mode",
                )
            return await self.retrieve_keyword_only(query, top_k)

        elif mode == RetrievalMode.HYBRID:
            if not query or not query_vector:
                return RetrievalResult(
                    success=False,
                    error="Both query and query_vector required for hybrid mode",
                )
            return await self.retrieve_hybrid(
                query,
                query_vector,
                top_k,
                collection_name,
                vector_weight,
                keyword_weight,
                vector_threshold=similarity_threshold,
            )

        else:
            return RetrievalResult(success=False, error=f"Unknown mode: {mode}")

    async def index_from_collection(
        self,
        collection_name: Optional[str] = None,
    ) -> bool:
        """
        Index collection into BM25.

        Args:
            collection_name: Collection to index

        Returns:
            Success status
        """
        return await self.build_bm25_from_storage(collection_name or self.collection_name)


    async def retrieve_with_routing(
        self,
        query: str,
        query_vector: List[float],
        top_k: int = 10,
        collection_name: Optional[str] = None,
        enable_routing: bool = True,
        override_strategy: Optional[str] = None,
    ) -> RouterAwareRetrievalResult:
        """
        Retrieve with intelligent query routing.

        Combines QueryRouter with hybrid retrieval for dynamic strategy selection:
        1. Classify query type (fact search, summary, comparison)
        2. Select optimal retrieval weights based on type
        3. Perform hybrid retrieval with selected weights
        4. Return results with routing metadata

        Args:
            query: Query text
            query_vector: Query embedding
            top_k: Number of results
            collection_name: Collection to search
            enable_routing: Use routing for strategy selection
            override_strategy: Override auto-selected strategy (bm25_heavy, vector_heavy, balanced)

        Returns:
            RouterAwareRetrievalResult with routing decision and retrieval results
        """
        collection_name = collection_name or self.collection_name
        start_time = time.time()

        try:
            if not enable_routing:
                # Skip routing, use balanced strategy
                result = await self.retrieve_hybrid(
                    query,
                    query_vector,
                    top_k,
                    collection_name,
                    vector_weight=0.5,
                    keyword_weight=0.5,
                )

                return RouterAwareRetrievalResult(
                    success=result.success,
                    chunks=result.chunks,
                    query=result.query,
                    retrieved_count=result.retrieved_count,
                    retrieval_time_ms=result.retrieval_time_ms,
                    error=result.error,
                    mode=result.mode,
                    vector_count=result.vector_count,
                    keyword_count=result.keyword_count,
                    query_type="unknown",
                    strategy="balanced",
                    routing_confidence=0.0,
                    bm25_weight=0.5,
                    vector_weight=0.5,
                    routing_reasoning="Routing disabled",
                    routing_time_ms=0.0,
                )

            # Step 1: Route query
            routing_start = time.time()
            from app.routing.query_router import QueryRouter

            router = QueryRouter()
            routing_decision = await router.route(query)
            routing_time_ms = (time.time() - routing_start) * 1000

            # Determine weights
            bm25_weight = routing_decision.bm25_weight
            vector_weight = routing_decision.vector_weight

            # Override if provided
            if override_strategy:
                from app.routing.query_router import RetrievalStrategy

                if override_strategy == RetrievalStrategy.BM25_HEAVY.value:
                    bm25_weight, vector_weight = 0.7, 0.3
                elif override_strategy == RetrievalStrategy.VECTOR_HEAVY.value:
                    bm25_weight, vector_weight = 0.3, 0.7
                elif override_strategy == RetrievalStrategy.BALANCED.value:
                    bm25_weight, vector_weight = 0.5, 0.5

            # Step 2: Retrieve with routed weights
            retrieval_start = time.time()
            result = await self.retrieve_hybrid(
                query,
                query_vector,
                top_k,
                collection_name,
                vector_weight=vector_weight,
                keyword_weight=bm25_weight,
            )
            retrieval_time_ms = (time.time() - retrieval_start) * 1000

            return RouterAwareRetrievalResult(
                success=result.success,
                chunks=result.chunks,
                query=result.query,
                retrieved_count=result.retrieved_count,
                retrieval_time_ms=retrieval_time_ms,
                error=result.error,
                mode=result.mode,
                vector_count=result.vector_count,
                keyword_count=result.keyword_count,
                query_type=routing_decision.query_type.value,
                strategy=routing_decision.strategy.value,
                routing_confidence=routing_decision.confidence,
                bm25_weight=bm25_weight,
                vector_weight=vector_weight,
                routing_reasoning=routing_decision.reasoning,
                routing_time_ms=routing_time_ms,
            )

        except Exception as e:
            logger.error(f"Router-aware retrieval error: {str(e)}")
            return RouterAwareRetrievalResult(
                success=False,
                chunks=[],
                query=query,
                retrieved_count=0,
                retrieval_time_ms=(time.time() - start_time) * 1000,
                error=str(e),
                mode="error",
            )

    def get_bm25_stats(self) -> Dict[str, Any]:
        """Get BM25 index statistics."""
        return self.bm25_retriever.get_stats()

