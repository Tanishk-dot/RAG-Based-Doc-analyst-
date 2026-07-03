"""
Document reranking module with Cohere and SBERT CrossEncoder support.

Provides efficient reranking of retrieval results using:
1. Cohere Rerank API (primary) - Fast, accurate, cloud-based
2. SBERT CrossEncoder (fallback) - Local, no API key required
"""

import asyncio
import logging
import time
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, field
from enum import Enum

logger = logging.getLogger(__name__)


class RerankingMode(str, Enum):
    """Reranking mode selection."""

    COHERE = "cohere"
    SBERT = "sbert"
    AUTO = "auto"  # Auto-select based on availability


@dataclass
class RerankingResult:
    """Result of reranking operation."""

    success: bool
    documents: List[Dict[str, Any]] = field(default_factory=list)
    total_docs: int = 0
    reranked_count: int = 0
    reranking_time_ms: float = 0.0
    mode: str = "auto"
    error: Optional[str] = None


class CohereReranker:
    """Cohere Rerank API reranker."""

    def __init__(self, api_key: Optional[str] = None, model: str = "rerank-english-v2.0"):
        """
        Initialize Cohere reranker.

        Args:
            api_key: Cohere API key (from env if not provided)
            model: Rerank model name
        """
        self.api_key = api_key or self._get_api_key()
        self.model = model
        self.available = self.api_key is not None

        if self.available:
            logger.info(f"Cohere reranker initialized with model {model}")
        else:
            logger.warning("Cohere reranker not available - API key not configured")

    @staticmethod
    def _get_api_key() -> Optional[str]:
        """Get Cohere API key from environment."""
        import os

        return os.getenv("COHERE_API_KEY")

    async def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_n: int = 3,
        text_field: str = "text",
    ) -> RerankingResult:
        """
        Rerank documents using Cohere API.

        Args:
            query: Query text
            documents: Documents with text to rerank
            top_n: Top N documents to return
            text_field: Field name containing text to rerank

        Returns:
            RerankingResult with reranked documents
        """
        if not self.available:
            return RerankingResult(
                success=False,
                error="Cohere API key not configured",
            )

        start_time = time.time()

        try:
            import cohere

            client = cohere.AsyncClientV2(api_key=self.api_key)

            # Prepare documents for reranking
            doc_texts = [doc.get(text_field, "") for doc in documents]

            # Call Cohere Rerank API
            response = await client.rerank(
                model=self.model,
                query=query,
                documents=doc_texts,
                top_n=min(top_n, len(documents)),
            )

            # Build reranked results
            reranked_docs = []
            for result in response.results:
                doc_index = result.index
                original_doc = documents[doc_index].copy()
                original_doc["rerank_score"] = result.relevance_score
                reranked_docs.append(original_doc)

            reranking_time_ms = (time.time() - start_time) * 1000

            return RerankingResult(
                success=True,
                documents=reranked_docs,
                total_docs=len(documents),
                reranked_count=len(reranked_docs),
                reranking_time_ms=reranking_time_ms,
                mode="cohere",
            )

        except Exception as e:
            logger.error(f"Cohere reranking failed: {str(e)}")
            return RerankingResult(
                success=False,
                error=str(e),
                mode="cohere",
            )


class SBERTReranker:
    """SBERT CrossEncoder reranker (local, no API key required)."""

    def __init__(self, model: str = "cross-encoder/ms-marco-MiniLM-L-12-v2"):
        """
        Initialize SBERT reranker.

        Args:
            model: CrossEncoder model name from Hugging Face
        """
        self.model_name = model
        self.model = None
        self.available = False

        try:
            from sentence_transformers import CrossEncoder

            self.CrossEncoder = CrossEncoder
            self.model = CrossEncoder(model)
            self.available = True
            logger.info(f"SBERT reranker initialized with model {model}")

        except ImportError:
            logger.warning("sentence-transformers not installed - SBERT reranking unavailable")
        except Exception as e:
            logger.warning(f"Failed to load SBERT model: {e}")

    async def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_n: int = 3,
        text_field: str = "text",
        batch_size: int = 32,
    ) -> RerankingResult:
        """
        Rerank documents using SBERT CrossEncoder.

        Args:
            query: Query text
            documents: Documents with text to rerank
            top_n: Top N documents to return
            text_field: Field name containing text
            batch_size: Batch size for scoring

        Returns:
            RerankingResult with reranked documents
        """
        if not self.available or not self.model:
            return RerankingResult(
                success=False,
                error="SBERT reranker not available",
            )

        start_time = time.time()

        try:
            # Run scoring in thread pool to avoid blocking
            loop = asyncio.get_event_loop()

            def score_documents():
                """Score documents using CrossEncoder."""
                doc_texts = [doc.get(text_field, "") for doc in documents]

                # Create pairs: (query, document_text)
                pairs = [[query, text] for text in doc_texts]

                # Score all pairs
                scores = self.model.predict(pairs)

                return scores

            # Run in executor to avoid blocking event loop
            scores = await loop.run_in_executor(None, score_documents)

            # Create scored documents
            scored_docs = [
                (documents[i].copy(), float(scores[i])) for i in range(len(documents))
            ]

            # Sort by score descending and take top_n
            scored_docs.sort(key=lambda x: x[1], reverse=True)
            reranked_docs = []

            for doc, score in scored_docs[:top_n]:
                doc["rerank_score"] = score
                reranked_docs.append(doc)

            reranking_time_ms = (time.time() - start_time) * 1000

            return RerankingResult(
                success=True,
                documents=reranked_docs,
                total_docs=len(documents),
                reranked_count=len(reranked_docs),
                reranking_time_ms=reranking_time_ms,
                mode="sbert",
            )

        except Exception as e:
            logger.error(f"SBERT reranking failed: {str(e)}")
            return RerankingResult(
                success=False,
                error=str(e),
                mode="sbert",
            )


class HybridReranker:
    """
    Hybrid reranker with Cohere as primary and SBERT as fallback.

    Automatically selects the best available reranking method.
    """

    def __init__(
        self,
        cohere_api_key: Optional[str] = None,
        cohere_model: str = "rerank-english-v2.0",
        sbert_model: str = "cross-encoder/ms-marco-MiniLM-L-12-v2",
    ):
        """
        Initialize hybrid reranker.

        Args:
            cohere_api_key: Cohere API key (from env if not provided)
            cohere_model: Cohere model name
            sbert_model: SBERT model name
        """
        self.cohere_reranker = CohereReranker(cohere_api_key, cohere_model)
        self.sbert_reranker = SBERTReranker(sbert_model)

        logger.info(
            f"Hybrid reranker initialized. "
            f"Cohere available: {self.cohere_reranker.available}, "
            f"SBERT available: {self.sbert_reranker.available}"
        )

    async def rerank(
        self,
        query: str,
        documents: List[Dict[str, Any]],
        top_n: int = 3,
        mode: RerankingMode = RerankingMode.AUTO,
        text_field: str = "text",
    ) -> RerankingResult:
        """
        Rerank documents using hybrid approach.

        Args:
            query: Query text
            documents: Documents to rerank
            top_n: Top N documents to return
            mode: Reranking mode (cohere, sbert, auto)
            text_field: Field containing text to rerank

        Returns:
            RerankingResult with reranked documents
        """
        if not documents:
            return RerankingResult(success=False, error="No documents to rerank")

        # Select reranker based on mode
        if mode == RerankingMode.AUTO:
            # Use Cohere if available, fallback to SBERT
            if self.cohere_reranker.available:
                logger.debug("Using Cohere reranker (auto-selected)")
                return await self.cohere_reranker.rerank(
                    query, documents, top_n, text_field
                )
            elif self.sbert_reranker.available:
                logger.debug("Cohere unavailable, using SBERT reranker (fallback)")
                return await self.sbert_reranker.rerank(
                    query, documents, top_n, text_field
                )
            else:
                return RerankingResult(
                    success=False,
                    error="No reranking methods available",
                )

        elif mode == RerankingMode.COHERE:
            if not self.cohere_reranker.available:
                return RerankingResult(
                    success=False,
                    error="Cohere reranker not available",
                )
            return await self.cohere_reranker.rerank(query, documents, top_n, text_field)

        elif mode == RerankingMode.SBERT:
            if not self.sbert_reranker.available:
                return RerankingResult(
                    success=False,
                    error="SBERT reranker not available",
                )
            return await self.sbert_reranker.rerank(query, documents, top_n, text_field)

        else:
            return RerankingResult(success=False, error=f"Unknown reranking mode: {mode}")

    def get_available_modes(self) -> List[RerankingMode]:
        """Get list of available reranking modes."""
        modes = []
        if self.cohere_reranker.available:
            modes.append(RerankingMode.COHERE)
        if self.sbert_reranker.available:
            modes.append(RerankingMode.SBERT)
        return modes

    def get_status(self) -> Dict[str, Any]:
        """Get reranker status."""
        return {
            "cohere_available": self.cohere_reranker.available,
            "sbert_available": self.sbert_reranker.available,
            "available_modes": [m.value for m in self.get_available_modes()],
            "cohere_model": self.cohere_reranker.model,
            "sbert_model": self.sbert_reranker.model_name,
        }
