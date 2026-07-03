"""
ChromaDB vector storage engine with CRUD operations.

Implements storage and retrieval of embeddings with full metadata
preservation, enabling semantic search and vector database operations.
"""

import asyncio
import time
from pathlib import Path
from typing import List, Dict, Optional, Any, Tuple
import json

try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
except ImportError:
    chromadb = None

from app.config import get_logger
from app.config.exceptions import DocumentProcessingError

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

logger = get_logger(__name__)


class ChromaDBStorage:
    """ChromaDB vector database storage engine."""

    def __init__(self, db_path: str = "./data/chroma", collection_name: str = "documents"):
        """
        Initialize ChromaDB storage.

        Args:
            db_path: Path to ChromaDB storage directory
            collection_name: Default collection name
        """
        if chromadb is None:
            raise DocumentProcessingError(
                "chromadb not installed. Install with: pip install chromadb"
            )

        self.db_path = Path(db_path)
        self.db_path.mkdir(parents=True, exist_ok=True)
        self.collection_name = collection_name
        self.client = None
        self.collections: Dict[str, Any] = {}

        logger.info(f"ChromaDBStorage initialized with path: {db_path}")

    def _ensure_client(self) -> None:
        """Ensure ChromaDB client is initialized."""
        if self.client is None:
            try:
                self.client = chromadb.PersistentClient(
                    path=str(self.db_path),
                    settings=chromadb.Settings(
                        anonymized_telemetry=False,
                        is_persistent=True,
                    ),
                )
                logger.debug("ChromaDB client initialized")
            except Exception as e:
                logger.error(f"Failed to initialize ChromaDB client: {e}")
                raise DocumentProcessingError(f"Failed to initialize ChromaDB: {e}")

    def _get_collection(self, collection_name: Optional[str] = None) -> Any:
        """Get or create a collection."""
        self._ensure_client()
        name = collection_name or self.collection_name

        if name not in self.collections:
            try:
                self.collections[name] = self.client.get_or_create_collection(
                    name=name,
                    metadata={"hnsw:space": "cosine"},
                )
                logger.debug(f"Collection accessed/created: {name}")
            except Exception as e:
                logger.error(f"Failed to get/create collection {name}: {e}")
                raise DocumentProcessingError(f"Failed to access collection: {e}")

        return self.collections[name]

    async def store_embeddings(
        self,
        embeddings: List[Dict[str, Any]],
        collection_name: Optional[str] = None,
    ) -> StorageResult:
        """
        Store embeddings in ChromaDB.

        Args:
            embeddings: List of embedding dicts with:
                - chunk_id: Unique identifier
                - text: Original text
                - vector: Embedding vector
                - metadata: VectorMetadata dict
                - model: Model name

            collection_name: Optional collection name

        Returns:
            StorageResult with status and metrics
        """
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            logger.info(
                f"Storing {len(embeddings)} embeddings to collection {collection_name}"
            )

            collection = self._get_collection(collection_name)

            # Prepare data for storage
            ids = []
            documents = []
            embeddings_list = []
            metadatas = []

            for embedding in embeddings:
                try:
                    chunk_id = embedding["chunk_id"]
                    text = embedding["text"]
                    vector = embedding["vector"]
                    metadata_dict = embedding.get("metadata", {})

                    # Ensure metadata is dict
                    if isinstance(metadata_dict, VectorMetadata):
                        metadata_dict = metadata_dict.to_dict()

                    ids.append(chunk_id)
                    documents.append(text)
                    embeddings_list.append(vector)
                    metadatas.append(metadata_dict)

                except Exception as e:
                    logger.warning(f"Skipping embedding {embedding.get('chunk_id')}: {e}")
                    continue

            # Store in ChromaDB
            if ids:
                collection.add(
                    ids=ids,
                    documents=documents,
                    embeddings=embeddings_list,
                    metadatas=metadatas,
                )

                stored_count = len(ids)
                failed_count = len(embeddings) - stored_count

                processing_time_ms = (time.time() - start_time) * 1000

                logger.info(
                    f"Stored {stored_count}/{len(embeddings)} embeddings in {processing_time_ms:.2f}ms"
                )

                return StorageResult(
                    success=True,
                    stored_count=stored_count,
                    failed_count=failed_count,
                    storage_time_ms=processing_time_ms,
                    collection_name=collection_name,
                )
            else:
                return StorageResult(
                    success=False,
                    error="No valid embeddings to store",
                    collection_name=collection_name,
                )

        except Exception as e:
            processing_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to store embeddings: {error_msg}")

            return StorageResult(
                success=False,
                error=error_msg.split(":")[0],
                error_details=error_msg,
                storage_time_ms=processing_time_ms,
                collection_name=collection_name,
            )

    async def retrieve_similar(
        self,
        query_vector: List[float],
        top_k: int = 5,
        collection_name: Optional[str] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> RetrievalResult:
        """
        Retrieve similar vectors from ChromaDB.

        Args:
            query_vector: Query embedding vector
            top_k: Number of results to retrieve
            collection_name: Optional collection name
            filters: Optional metadata filters

        Returns:
            RetrievalResult with retrieved vectors and scores
        """
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            logger.debug(f"Retrieving {top_k} similar vectors from {collection_name}")

            collection = self._get_collection(collection_name)

            # Query ChromaDB
            where = filters if filters else None

            results = collection.query(
                query_embeddings=[query_vector],
                n_results=top_k,
                where=where,
            )

            # Parse results
            vectors = []

            if results and results["ids"] and len(results["ids"]) > 0:
                ids = results["ids"][0]
                distances = results["distances"][0] if results["distances"] else [0] * len(ids)
                documents = results["documents"][0] if results["documents"] else []
                metadatas = results["metadatas"][0] if results["metadatas"] else []
                embeddings = results["embeddings"][0] if results["embeddings"] else []

                for i, chunk_id in enumerate(ids):
                    try:
                        metadata_dict = metadatas[i] if i < len(metadatas) else {}
                        metadata = VectorMetadata.from_dict(metadata_dict)

                        # Convert distance to similarity (cosine distance to similarity)
                        distance = distances[i] if i < len(distances) else 0
                        similarity = 1 - distance  # For cosine: similarity = 1 - distance

                        vector = RetrievedVector(
                            chunk_id=chunk_id,
                            text=documents[i] if i < len(documents) else "",
                            vector=embeddings[i] if i < len(embeddings) else [],
                            metadata=metadata,
                            distance=distance,
                            similarity_score=similarity,
                        )
                        vectors.append(vector)

                    except Exception as e:
                        logger.warning(f"Error parsing result for {chunk_id}: {e}")
                        continue

            retrieval_time_ms = (time.time() - start_time) * 1000

            logger.debug(
                f"Retrieved {len(vectors)}/{top_k} vectors in {retrieval_time_ms:.2f}ms"
            )

            return RetrievalResult(
                success=True,
                vectors=vectors,
                query_count=1,
                retrieved_count=len(vectors),
                retrieval_time_ms=retrieval_time_ms,
            )

        except Exception as e:
            retrieval_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to retrieve vectors: {error_msg}")

            return RetrievalResult(
                success=False,
                error=error_msg.split(":")[0],
                retrieval_time_ms=retrieval_time_ms,
            )

    async def retrieve_by_id(
        self,
        chunk_id: str,
        collection_name: Optional[str] = None,
    ) -> RetrievalResult:
        """
        Retrieve a specific vector by chunk ID.

        Args:
            chunk_id: Chunk identifier
            collection_name: Optional collection name

        Returns:
            RetrievalResult with the vector
        """
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            collection = self._get_collection(collection_name)

            # Get by ID
            results = collection.get(
                ids=[chunk_id],
                include=["documents", "embeddings", "metadatas", "distances"],
            )

            vectors = []

            if results and results["ids"] and len(results["ids"]) > 0:
                for i, id_ in enumerate(results["ids"]):
                    try:
                        metadata_dict = results["metadatas"][i] if i < len(results["metadatas"]) else {}
                        metadata = VectorMetadata.from_dict(metadata_dict)

                        vector = RetrievedVector(
                            chunk_id=id_,
                            text=results["documents"][i] if i < len(results["documents"]) else "",
                            vector=results["embeddings"][i] if i < len(results["embeddings"]) else [],
                            metadata=metadata,
                        )
                        vectors.append(vector)

                    except Exception as e:
                        logger.warning(f"Error parsing result for {id_}: {e}")
                        continue

            retrieval_time_ms = (time.time() - start_time) * 1000

            return RetrievalResult(
                success=len(vectors) > 0,
                vectors=vectors,
                retrieved_count=len(vectors),
                retrieval_time_ms=retrieval_time_ms,
            )

        except Exception as e:
            retrieval_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to retrieve vector {chunk_id}: {error_msg}")

            return RetrievalResult(
                success=False,
                error=error_msg,
                retrieval_time_ms=retrieval_time_ms,
            )

    async def retrieve_by_document(
        self,
        document_id: str,
        collection_name: Optional[str] = None,
    ) -> RetrievalResult:
        """
        Retrieve all vectors for a document.

        Args:
            document_id: Document identifier
            collection_name: Optional collection name

        Returns:
            RetrievalResult with all vectors for document
        """
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            collection = self._get_collection(collection_name)

            # Query by document_id
            results = collection.get(
                where={"document_id": {"$eq": document_id}},
                include=["documents", "embeddings", "metadatas"],
            )

            vectors = []

            if results and results["ids"]:
                for i, chunk_id in enumerate(results["ids"]):
                    try:
                        metadata_dict = results["metadatas"][i] if i < len(results["metadatas"]) else {}
                        metadata = VectorMetadata.from_dict(metadata_dict)

                        vector = RetrievedVector(
                            chunk_id=chunk_id,
                            text=results["documents"][i] if i < len(results["documents"]) else "",
                            vector=results["embeddings"][i] if i < len(results["embeddings"]) else [],
                            metadata=metadata,
                        )
                        vectors.append(vector)

                    except Exception as e:
                        logger.warning(f"Error parsing result for {chunk_id}: {e}")
                        continue

            retrieval_time_ms = (time.time() - start_time) * 1000

            logger.debug(f"Retrieved {len(vectors)} vectors for document {document_id}")

            return RetrievalResult(
                success=True,
                vectors=vectors,
                retrieved_count=len(vectors),
                retrieval_time_ms=retrieval_time_ms,
            )

        except Exception as e:
            retrieval_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to retrieve vectors for document {document_id}: {error_msg}")

            return RetrievalResult(
                success=False,
                error=error_msg,
                retrieval_time_ms=retrieval_time_ms,
            )

    async def delete_vector(
        self,
        chunk_id: str,
        collection_name: Optional[str] = None,
    ) -> DeleteResult:
        """Delete a single vector by ID."""
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            collection = self._get_collection(collection_name)
            collection.delete(ids=[chunk_id])

            deletion_time_ms = (time.time() - start_time) * 1000

            logger.info(f"Deleted vector {chunk_id}")

            return DeleteResult(
                success=True,
                deleted_count=1,
                deletion_time_ms=deletion_time_ms,
            )

        except Exception as e:
            deletion_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to delete vector {chunk_id}: {error_msg}")

            return DeleteResult(
                success=False,
                error=error_msg,
                deletion_time_ms=deletion_time_ms,
            )

    async def delete_document(
        self,
        document_id: str,
        collection_name: Optional[str] = None,
    ) -> DeleteResult:
        """Delete all vectors for a document."""
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            collection = self._get_collection(collection_name)

            # Get all IDs for document first
            results = collection.get(
                where={"document_id": {"$eq": document_id}},
            )

            deleted_count = 0

            if results and results["ids"]:
                collection.delete(ids=results["ids"])
                deleted_count = len(results["ids"])

            deletion_time_ms = (time.time() - start_time) * 1000

            logger.info(f"Deleted {deleted_count} vectors for document {document_id}")

            return DeleteResult(
                success=True,
                deleted_count=deleted_count,
                deletion_time_ms=deletion_time_ms,
            )

        except Exception as e:
            deletion_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to delete document {document_id}: {error_msg}")

            return DeleteResult(
                success=False,
                error=error_msg,
                deletion_time_ms=deletion_time_ms,
            )

    async def update_vector(
        self,
        chunk_id: str,
        text: Optional[str] = None,
        vector: Optional[List[float]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        collection_name: Optional[str] = None,
    ) -> UpdateResult:
        """Update a vector and its metadata."""
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            collection = self._get_collection(collection_name)

            # Prepare update data
            ids = [chunk_id]
            documents = [text] if text else None
            embeddings = [vector] if vector else None
            metadatas = [metadata] if metadata else None

            # Update in ChromaDB
            collection.update(
                ids=ids,
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
            )

            update_time_ms = (time.time() - start_time) * 1000

            logger.info(f"Updated vector {chunk_id}")

            return UpdateResult(
                success=True,
                updated_count=1,
                update_time_ms=update_time_ms,
            )

        except Exception as e:
            update_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to update vector {chunk_id}: {error_msg}")

            return UpdateResult(
                success=False,
                error=error_msg,
                update_time_ms=update_time_ms,
            )

    async def get_stats(self, collection_name: Optional[str] = None) -> CollectionStats:
        """Get collection statistics."""
        collection_name = collection_name or self.collection_name

        try:
            collection = self._get_collection(collection_name)

            # Get count
            count = collection.count()

            # Get all to extract metadata
            results = collection.get(include=["metadatas"])

            unique_docs = set()
            if results and results["metadatas"]:
                for metadata in results["metadatas"]:
                    if isinstance(metadata, dict) and "document_id" in metadata:
                        unique_docs.add(metadata["document_id"])

            return CollectionStats(
                name=collection_name,
                document_count=len(unique_docs),
                chunk_count=count,
                vector_count=count,
            )

        except Exception as e:
            logger.error(f"Failed to get collection stats: {e}")
            return CollectionStats(name=collection_name)

    async def list_collections(self) -> List[str]:
        """List all available collections."""
        try:
            self._ensure_client()
            collections = self.client.list_collections()
            names = [c.name for c in collections]
            logger.debug(f"Available collections: {names}")
            return names
        except Exception as e:
            logger.error(f"Failed to list collections: {e}")
            return []

    async def delete_collection(self, collection_name: str) -> DeleteResult:
        """Delete an entire collection."""
        start_time = time.time()

        try:
            self._ensure_client()
            self.client.delete_collection(name=collection_name)

            if collection_name in self.collections:
                del self.collections[collection_name]

            deletion_time_ms = (time.time() - start_time) * 1000

            logger.info(f"Deleted collection {collection_name}")

            return DeleteResult(
                success=True,
                deletion_time_ms=deletion_time_ms,
            )

        except Exception as e:
            deletion_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to delete collection {collection_name}: {error_msg}")

            return DeleteResult(
                success=False,
                error=error_msg,
                deletion_time_ms=deletion_time_ms,
            )

    async def clear_collection(self, collection_name: Optional[str] = None) -> DeleteResult:
        """Clear all vectors from a collection."""
        start_time = time.time()
        collection_name = collection_name or self.collection_name

        try:
            collection = self._get_collection(collection_name)

            # Get all IDs
            results = collection.get()

            deleted_count = 0

            if results and results["ids"]:
                collection.delete(ids=results["ids"])
                deleted_count = len(results["ids"])

            deletion_time_ms = (time.time() - start_time) * 1000

            logger.info(f"Cleared {deleted_count} vectors from collection {collection_name}")

            return DeleteResult(
                success=True,
                deleted_count=deleted_count,
                deletion_time_ms=deletion_time_ms,
            )

        except Exception as e:
            deletion_time_ms = (time.time() - start_time) * 1000
            error_msg = str(e)

            logger.error(f"Failed to clear collection {collection_name}: {error_msg}")

            return DeleteResult(
                success=False,
                error=error_msg,
                deletion_time_ms=deletion_time_ms,
            )
