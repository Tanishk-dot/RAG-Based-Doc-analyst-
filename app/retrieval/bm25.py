"""
BM25 keyword search indexing and retrieval.

Implements inverted index with BM25 ranking for efficient
keyword-based document retrieval.
"""

import asyncio
import logging
import json
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
import pickle

try:
    from rank_bm25 import BM25Okapi
except ImportError:
    BM25Okapi = None

from app.config.exceptions import DocumentProcessingError

logger = logging.getLogger(__name__)


@dataclass
class BM25Document:
    """Document representation for BM25 index."""

    doc_id: str  # chunk_id
    content: str  # Full text content
    tokens: List[str] = field(default_factory=list)  # Tokenized content
    metadata: Dict[str, Any] = field(default_factory=dict)  # Original metadata


@dataclass
class BM25Result:
    """Result from BM25 search."""

    doc_id: str
    score: float
    content: str
    metadata: Dict[str, Any]


@dataclass
class BM25SearchResult:
    """Complete BM25 search result."""

    success: bool
    results: List[BM25Result] = field(default_factory=list)
    query_count: int = 0
    retrieved_count: int = 0
    search_time_ms: float = 0.0
    error: Optional[str] = None
    index_stats: Dict[str, Any] = field(default_factory=dict)


class SimpleTokenizer:
    """Simple text tokenizer for BM25."""

    @staticmethod
    def tokenize(text: str) -> List[str]:
        """Tokenize text into words."""
        import re

        # Convert to lowercase
        text = text.lower()
        # Remove special characters, keep alphanumeric and spaces
        text = re.sub(r"[^a-z0-9\s]", " ", text)
        # Split on whitespace
        tokens = text.split()
        # Filter empty and short tokens
        tokens = [t for t in tokens if len(t) > 1]
        return tokens


class BM25Index:
    """BM25 inverted index for keyword search."""

    def __init__(
        self,
        index_path: Optional[str] = None,
        k1: float = 1.5,
        b: float = 0.75,
    ):
        """
        Initialize BM25 index.

        Args:
            index_path: Path to persist index to disk
            k1: BM25 saturation parameter (default 1.5)
            b: BM25 length normalization parameter (default 0.75)
        """
        if BM25Okapi is None:
            raise DocumentProcessingError(
                "rank-bm25 not installed. Install with: pip install rank-bm25"
            )

        self.index_path = Path(index_path) if index_path else None
        self.documents: Dict[str, BM25Document] = {}
        self.bm25_index = None
        self.doc_ids = []  # Ordered list of doc IDs for index mapping
        self.k1 = k1
        self.b = b
        self.tokenizer = SimpleTokenizer()

        logger.info(f"BM25Index initialized (k1={k1}, b={b})")

    def add_document(
        self,
        doc_id: str,
        content: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        Add document to index.

        Args:
            doc_id: Unique document identifier
            content: Document content
            metadata: Optional metadata
        """
        if not content:
            logger.warning(f"Skipping empty document {doc_id}")
            return

        tokens = self.tokenizer.tokenize(content)

        self.documents[doc_id] = BM25Document(
            doc_id=doc_id,
            content=content,
            tokens=tokens,
            metadata=metadata or {},
        )

        logger.debug(f"Added document {doc_id} with {len(tokens)} tokens")

    def add_documents(
        self,
        documents: List[Dict[str, Any]],
    ) -> int:
        """
        Add multiple documents to index.

        Args:
            documents: List of dicts with 'doc_id', 'content', 'metadata'

        Returns:
            Number of documents added
        """
        added = 0
        for doc in documents:
            try:
                self.add_document(
                    doc_id=doc["doc_id"],
                    content=doc["content"],
                    metadata=doc.get("metadata"),
                )
                added += 1
            except Exception as e:
                logger.warning(f"Error adding document {doc.get('doc_id')}: {e}")
                continue

        logger.info(f"Added {added} documents to index")
        return added

    def build_index(self) -> bool:
        """
        Build BM25 index from documents.

        Returns:
            Success status
        """
        if not self.documents:
            logger.warning("No documents to index")
            return False

        try:
            # Prepare corpus (tokenized documents in order)
            self.doc_ids = list(self.documents.keys())
            corpus = [self.documents[doc_id].tokens for doc_id in self.doc_ids]

            # Build BM25 index
            self.bm25_index = BM25Okapi(corpus, k1=self.k1, b=self.b)

            logger.info(f"Built BM25 index with {len(self.documents)} documents")
            return True

        except Exception as e:
            logger.error(f"Failed to build BM25 index: {e}")
            return False

    def search(self, query: str, top_k: int = 5) -> BM25SearchResult:
        """
        Search index with BM25 ranking.

        Args:
            query: Query string
            top_k: Number of results to return

        Returns:
            BM25SearchResult with ranked results
        """
        import time

        start_time = time.time()

        if self.bm25_index is None:
            return BM25SearchResult(
                success=False,
                error="Index not built. Call build_index() first.",
            )

        try:
            # Tokenize query
            query_tokens = self.tokenizer.tokenize(query)

            if not query_tokens:
                logger.warning(f"Query produced no tokens: {query}")
                return BM25SearchResult(
                    success=False,
                    error="Query produced no tokens after tokenization",
                )

            # Score documents
            scores = self.bm25_index.get_scores(query_tokens)

            # Get top-k results
            top_indices = sorted(
                range(len(scores)), key=lambda i: scores[i], reverse=True
            )[:top_k]

            results = []
            for idx in top_indices:
                if scores[idx] > 0:  # Only include positive scores
                    doc_id = self.doc_ids[idx]
                    doc = self.documents[doc_id]

                    results.append(
                        BM25Result(
                            doc_id=doc_id,
                            score=scores[idx],
                            content=doc.content,
                            metadata=doc.metadata,
                        )
                    )

            search_time_ms = (time.time() - start_time) * 1000

            return BM25SearchResult(
                success=True,
                results=results,
                query_count=1,
                retrieved_count=len(results),
                search_time_ms=search_time_ms,
                index_stats={
                    "total_documents": len(self.documents),
                    "query_tokens": len(query_tokens),
                    "top_score": results[0].score if results else 0,
                },
            )

        except Exception as e:
            search_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Search failed: {error_msg}")

            return BM25SearchResult(
                success=False,
                error=error_msg.split(":")[0],
                search_time_ms=search_time_ms,
            )

    def batch_search(self, queries: List[str], top_k: int = 5) -> List[BM25SearchResult]:
        """
        Search multiple queries.

        Args:
            queries: List of query strings
            top_k: Results per query

        Returns:
            List of search results
        """
        results = []
        for query in queries:
            result = self.search(query, top_k)
            results.append(result)

        logger.info(f"Completed batch search on {len(queries)} queries")
        return results

    def remove_document(self, doc_id: str) -> bool:
        """
        Remove document from index.

        Args:
            doc_id: Document to remove

        Returns:
            Success status
        """
        if doc_id in self.documents:
            del self.documents[doc_id]
            logger.info(f"Removed document {doc_id}")
            # Rebuild index after removal
            return self.build_index()
        return False

    def remove_documents(self, doc_ids: List[str]) -> int:
        """Remove multiple documents."""
        removed = sum(1 for doc_id in doc_ids if self.remove_document(doc_id))
        return removed

    def clear_index(self) -> None:
        """Clear all documents and index."""
        self.documents.clear()
        self.bm25_index = None
        self.doc_ids.clear()
        logger.info("Cleared BM25 index")

    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        total_tokens = sum(len(doc.tokens) for doc in self.documents.values())

        return {
            "total_documents": len(self.documents),
            "total_tokens": total_tokens,
            "avg_tokens_per_doc": (
                total_tokens / len(self.documents) if self.documents else 0
            ),
            "index_built": self.bm25_index is not None,
            "k1": self.k1,
            "b": self.b,
        }

    def save_index(self, path: Optional[str] = None) -> bool:
        """
        Save index to disk.

        Args:
            path: Path to save index

        Returns:
            Success status
        """
        save_path = Path(path or self.index_path)

        if not save_path:
            logger.warning("No path specified for saving index")
            return False

        try:
            save_path.parent.mkdir(parents=True, exist_ok=True)

            # Save documents and index
            data = {
                "documents": self.documents,
                "doc_ids": self.doc_ids,
                "k1": self.k1,
                "b": self.b,
                # BM25Okapi not directly serializable, will rebuild
            }

            with open(save_path, "wb") as f:
                pickle.dump(data, f)

            logger.info(f"Saved BM25 index to {save_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to save index: {e}")
            return False

    def load_index(self, path: Optional[str] = None) -> bool:
        """
        Load index from disk.

        Args:
            path: Path to load index

        Returns:
            Success status
        """
        load_path = Path(path or self.index_path)

        if not load_path or not load_path.exists():
            logger.warning(f"Index file not found: {load_path}")
            return False

        try:
            with open(load_path, "rb") as f:
                data = pickle.load(f)

            self.documents = data["documents"]
            self.doc_ids = data["doc_ids"]
            self.k1 = data["k1"]
            self.b = data["b"]

            # Rebuild BM25 index
            self.build_index()

            logger.info(f"Loaded BM25 index from {load_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to load index: {e}")
            return False


class BM25Retriever:
    """Wrapper for BM25 retrieval operations."""

    def __init__(self, index_path: Optional[str] = None):
        """
        Initialize retriever.

        Args:
            index_path: Path to persist index
        """
        self.index = BM25Index(index_path=index_path)

    async def index_documents(self, documents: List[Dict[str, Any]]) -> int:
        """
        Index documents asynchronously.

        Args:
            documents: List of documents with 'doc_id', 'content', 'metadata'

        Returns:
            Number of documents indexed
        """
        # Run in thread pool to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.index.add_documents,
            documents,
        )

    async def build_index(self) -> bool:
        """Build index asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.index.build_index)

    async def search(self, query: str, top_k: int = 5) -> BM25SearchResult:
        """
        Search asynchronously.

        Args:
            query: Query string
            top_k: Number of results

        Returns:
            Search results
        """
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.index.search, query, top_k)

    async def batch_search(self, queries: List[str], top_k: int = 5) -> List[BM25SearchResult]:
        """Batch search asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.index.batch_search,
            queries,
            top_k,
        )

    def get_stats(self) -> Dict[str, Any]:
        """Get index statistics."""
        return self.index.get_stats()

    async def save(self, path: str) -> bool:
        """Save index asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.index.save_index, path)

    async def load(self, path: str) -> bool:
        """Load index asynchronously."""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.index.load_index, path)
