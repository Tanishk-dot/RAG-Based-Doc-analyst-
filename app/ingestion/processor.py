"""Ingestion layer - Document processing and indexing"""

import logging
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from app.config.exceptions import DocumentProcessingError, ValidationError, ErrorCode
from app.ingestion.validators import FileValidator, FileType
from app.ingestion.extractors import ExtractorFactory, ExtractedContent

logger = logging.getLogger(__name__)


class DocumentIngestionProcessor:
    """Main document ingestion processor"""

    def __init__(self):
        self.validator = FileValidator()
        self.extractor_factory = ExtractorFactory()

    async def ingest_document(
        self,
        file_path: Path,
        document_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Ingest a document through validation and extraction

        Args:
            file_path: Path to the document file
            document_id: Optional document identifier
            metadata: Optional metadata to attach

        Returns:
            Dictionary with extracted document data
        """
        try:
            logger.info(f"Starting document ingestion: {file_path.name}")

            # Validate file
            is_valid, error = self.validator.validate_file(file_path)
            if not is_valid:
                logger.error(f"File validation failed: {error}")
                raise ValidationError(
                    f"File validation failed: {error}",
                    details={"file": str(file_path)},
                )

            # Get file type
            file_type = self.validator.get_file_type(file_path)
            if file_type is None:
                raise ValidationError(
                    f"Unsupported file type: {file_path.suffix}",
                    details={"file": str(file_path)},
                )

            # Extract content
            logger.debug(f"Extracting content from {file_type.value} file")
            extractor = self.extractor_factory.get_extractor(file_type)
            extracted = await extractor.extract(file_path)

            # Prepare ingestion result
            result = self._prepare_ingestion_result(
                extracted=extracted,
                file_path=file_path,
                document_id=document_id,
                metadata=metadata,
            )

            logger.info(f"Document ingestion completed successfully: {file_path.name}")
            return result

        except ValidationError:
            raise
        except DocumentProcessingError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error during ingestion: {e}", exc_info=True)
            raise DocumentProcessingError(
                f"Failed to ingest document: {str(e)}",
                details={"file": str(file_path), "error": str(e)},
            )

    async def ingest_batch(
        self,
        file_paths: List[Path],
        metadata_list: Optional[List[Dict[str, Any]]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Ingest multiple documents

        Args:
            file_paths: List of file paths
            metadata_list: Optional list of metadata dicts

        Returns:
            List of ingestion results
        """
        if not metadata_list:
            metadata_list = [None] * len(file_paths)

        results = []
        errors = []

        for i, (file_path, metadata) in enumerate(zip(file_paths, metadata_list)):
            try:
                result = await self.ingest_document(file_path, metadata=metadata)
                results.append(result)
            except Exception as e:
                logger.error(f"Error ingesting file {i}: {file_path.name}: {e}")
                errors.append({
                    "file": str(file_path),
                    "error": str(e),
                })

        if errors:
            logger.warning(f"Batch ingestion completed with {len(errors)} errors")

        return results

    def _prepare_ingestion_result(
        self,
        extracted: ExtractedContent,
        file_path: Path,
        document_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Prepare the ingestion result

        Args:
            extracted: Extracted content
            file_path: Path to file
            document_id: Optional document ID
            metadata: Optional metadata

        Returns:
            Result dictionary
        """
        # Generate document ID if not provided
        if not document_id:
            document_id = self._generate_document_id(file_path)

        # Combine metadata
        combined_metadata = {
            **(metadata or {}),
            **extracted.metadata,
        }

        result = {
            "document_id": document_id,
            "file_name": extracted.file_name,
            "file_type": extracted.file_type.value,
            "content": extracted.text,
            "content_length": len(extracted.text),
            "page_count": extracted.page_count,
            "pages": extracted.pages,
            "metadata": combined_metadata,
            "ingestion_timestamp": datetime.utcnow().isoformat(),
            "file_size_bytes": file_path.stat().st_size,
        }

        return result

    @staticmethod
    def _generate_document_id(file_path: Path) -> str:
        """Generate unique document ID"""
        import hashlib

        # Create ID from filename and modification time
        file_info = f"{file_path.name}:{file_path.stat().st_mtime}"
        doc_id = hashlib.md5(file_info.encode()).hexdigest()[:16]
        return doc_id

    async def validate_file_only(self, file_path: Path) -> Dict[str, Any]:
        """
        Validate a file without extracting content

        Args:
            file_path: Path to file

        Returns:
            Validation result
        """
        is_valid, error = self.validator.validate_file(file_path)
        file_type = self.validator.get_file_type(file_path)

        return {
            "is_valid": is_valid,
            "file_name": file_path.name,
            "file_type": file_type.value if file_type else None,
            "file_size_bytes": file_path.stat().st_size if file_path.exists() else None,
            "error": error,
        }


class BaseProcessor:
    """Abstract base class for document processors"""

    async def process(self, content: str, metadata: Dict[str, Any]) -> List[str]:
        """Process document into chunks"""
        pass


class DocumentChunker(BaseProcessor):
    """Split documents into chunks - STUB (Phase 4)"""

    async def process(self, content: str, metadata: Dict[str, Any]) -> List[str]:
        """Chunk document with overlap - PHASE 4"""
        pass


class DocumentCleaner:
    """Clean and normalize document content"""

    async def clean(self, content: str) -> str:
        """Clean document content"""
        pass


class EmbeddingGenerator:
    """Generate embeddings for document chunks"""

    async def generate(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings"""
        pass


class IndexBuilder:
    """Build and maintain indices for fast retrieval"""

    async def build_vector_index(self, documents: List[Dict[str, Any]]):
        """Build ChromaDB vector index"""
        pass

    async def build_bm25_index(self, documents: List[Dict[str, Any]]):
        """Build BM25 index"""
        pass

    async def update_indices(self, documents: List[Dict[str, Any]]):
        """Update existing indices"""
        pass


class DocumentChunkerProcessor:
    """Process ingested documents into chunks."""

    def __init__(self, config: Optional[Any] = None):
        """
        Initialize chunker processor.

        Args:
            config: Optional ChunkingConfig
        """
        from app.chunking import ChunkingEngine, ChunkingConfig

        self.config = config or ChunkingConfig()
        self.engine = ChunkingEngine(self.config)

    async def chunk_document(self, ingested_doc: Dict[str, Any]) -> Any:
        """
        Chunk an ingested document.

        Args:
            ingested_doc: Result from DocumentIngestionProcessor.ingest_document()

        Returns:
            ChunkingResult with chunks
        """
        try:
            result = await self.engine.chunk_document(
                text=ingested_doc["content"],
                document_id=ingested_doc["document_id"],
                document_source=ingested_doc.get("file_name", "unknown"),
                pages=ingested_doc.get("pages", []),
                metadata=ingested_doc.get("metadata", {}),
            )
            logger.info(f"Document chunked successfully: {ingested_doc['document_id']}")
            return result
        except Exception as e:
            logger.error(f"Failed to chunk document: {str(e)}")
            raise

    async def chunk_batch(self, ingested_docs: List[Dict[str, Any]]) -> List[Any]:
        """
        Chunk multiple ingested documents.

        Args:
            ingested_docs: List of ingestion results

        Returns:
            List of ChunkingResult objects
        """
        results = []
        for doc in ingested_docs:
            try:
                result = await self.chunk_document(doc)
                results.append(result)
            except Exception as e:
                logger.error(f"Error chunking document: {str(e)}")
                continue
        return results

    def update_config(self, **kwargs) -> None:
        """Update configuration at runtime."""
        self.config = self.config.__class__(**{**self.config.__dict__, **kwargs})
        self.engine = ChunkingEngine(self.config)
        logger.info(f"Chunker config updated: {kwargs}")


class DocumentEmbeddingProcessor:
    """Process chunked documents into embeddings."""

    def __init__(self, config: Optional[Any] = None):
        """
        Initialize embedding processor.

        Args:
            config: Optional EmbeddingConfig
        """
        from app.embedding import EmbeddingGenerator, EmbeddingConfig

        self.config = config or EmbeddingConfig()
        self.generator = EmbeddingGenerator(self.config)

    async def embed_chunks(
        self,
        chunks: List[Dict[str, str]],
        progress_callback: Optional[Any] = None,
    ) -> Any:
        """
        Generate embeddings for chunks.

        Args:
            chunks: List of dicts with 'chunk_id' and 'text'
            progress_callback: Optional progress callback

        Returns:
            EmbeddingBatch result
        """
        try:
            batch = await self.generator.embed_batch(chunks, progress_callback)
            logger.info(f"Generated embeddings: {batch.successful_count}/{batch.total_count}")
            return batch
        except Exception as e:
            logger.error(f"Failed to generate embeddings: {str(e)}")
            raise

    async def embed_chunked_document(
        self,
        chunked_doc: Any,
        progress_callback: Optional[Any] = None,
    ) -> Any:
        """
        Generate embeddings for all chunks from a chunked document.

        Args:
            chunked_doc: ChunkedDocument from ChunkingEngine
            progress_callback: Optional progress callback

        Returns:
            DocumentEmbeddingResult
        """
        try:
            # Prepare chunks for embedding
            chunks = [
                {"chunk_id": chunk.chunk_id, "text": chunk.text}
                for chunk in chunked_doc.chunks
            ]

            result = await self.generator.embed_document_chunks(
                document_id=chunked_doc.document_id,
                document_source=chunked_doc.document_source,
                chunks=chunks,
                progress_callback=progress_callback,
            )

            logger.info(
                f"Document embeddings generated: {result.successful_chunks}/"
                f"{result.total_chunks} successful"
            )
            return result

        except Exception as e:
            logger.error(f"Failed to embed chunked document: {str(e)}")
            raise

    async def embed_batch(
        self,
        chunked_docs: List[Any],
        progress_callback: Optional[Any] = None,
    ) -> List[Any]:
        """
        Generate embeddings for multiple chunked documents.

        Args:
            chunked_docs: List of ChunkedDocument objects
            progress_callback: Optional progress callback

        Returns:
            List of DocumentEmbeddingResult objects
        """
        results = []
        for doc in chunked_docs:
            try:
                result = await self.embed_chunked_document(doc, progress_callback)
                results.append(result)
            except Exception as e:
                logger.error(f"Error embedding document {doc.document_id}: {str(e)}")
                continue
        return results

    def update_config(self, **kwargs) -> None:
        """Update configuration at runtime."""
        from app.embedding import EmbeddingConfig

        self.config = EmbeddingConfig(**{**self.config.__dict__, **kwargs})
        self.generator = EmbeddingGenerator(self.config)
        logger.info(f"Embedding config updated: {kwargs}")

    async def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded embedding model."""
        return self.generator.get_model_info()


class VectorStorageProcessor:
    """Process and store embeddings in ChromaDB."""

    def __init__(self, db_path: Optional[str] = None, collection_name: str = "documents"):
        """
        Initialize vector storage processor.

        Args:
            db_path: Path to ChromaDB storage (from settings if None)
            collection_name: Default collection name
        """
        from app.retrieval import ChromaDBStorage, VectorMetadata
        from app.config import get_settings

        if db_path is None:
            settings = get_settings()
            db_path = settings.vector_db_path

        self.storage = ChromaDBStorage(db_path=db_path, collection_name=collection_name)
        self.VectorMetadata = VectorMetadata

    async def store_document_embeddings(
        self,
        doc_embedding_result: Any,
        section: Optional[str] = None,
    ) -> Any:
        """
        Store document embeddings in ChromaDB.

        Args:
            doc_embedding_result: DocumentEmbeddingResult from Phase 5
            section: Optional section/chapter name

        Returns:
            StorageResult with status
        """
        try:
            logger.info(
                f"Storing embeddings for document {doc_embedding_result.document_id}"
            )

            # Prepare embeddings for storage
            embeddings_to_store = []

            for i, embedding in enumerate(doc_embedding_result.embeddings):
                metadata = self.VectorMetadata(
                    chunk_id=embedding.chunk_id,
                    document_id=doc_embedding_result.document_id,
                    source_file=doc_embedding_result.document_source,
                    page_number=None,  # Would need to extract from embedding
                    section=section,
                    chunk_index=i,
                    total_chunks=doc_embedding_result.total_chunks,
                )

                embedding_dict = {
                    "chunk_id": embedding.chunk_id,
                    "text": embedding.text,
                    "vector": embedding.vector,
                    "metadata": metadata.to_dict(),
                    "model": embedding.model,
                }

                embeddings_to_store.append(embedding_dict)

            # Store in ChromaDB
            result = await self.storage.store_embeddings(
                embeddings_to_store,
                collection_name=doc_embedding_result.document_id,  # Per-doc collection
            )

            logger.info(f"Stored {result.stored_count} embeddings for document")
            return result

        except Exception as e:
            logger.error(f"Failed to store document embeddings: {str(e)}")
            raise

    async def store_batch_embeddings(
        self,
        doc_embedding_results: List[Any],
        section: Optional[str] = None,
    ) -> List[Any]:
        """
        Store multiple document embeddings.

        Args:
            doc_embedding_results: List of DocumentEmbeddingResult objects
            section: Optional section/chapter name

        Returns:
            List of StorageResult objects
        """
        results = []
        for doc_result in doc_embedding_results:
            try:
                result = await self.store_document_embeddings(doc_result, section)
                results.append(result)
            except Exception as e:
                logger.error(
                    f"Error storing embeddings for {doc_result.document_id}: {str(e)}"
                )
                continue
        return results

    async def retrieve_similar(
        self,
        query_vector: List[float],
        top_k: int = 5,
        collection_name: Optional[str] = None,
    ) -> Any:
        """Retrieve similar vectors."""
        return await self.storage.retrieve_similar(query_vector, top_k, collection_name)

    async def retrieve_by_id(
        self,
        chunk_id: str,
        collection_name: Optional[str] = None,
    ) -> Any:
        """Retrieve vector by ID."""
        return await self.storage.retrieve_by_id(chunk_id, collection_name)

    async def retrieve_by_document(
        self,
        document_id: str,
        collection_name: Optional[str] = None,
    ) -> Any:
        """Retrieve all vectors for a document."""
        return await self.storage.retrieve_by_document(document_id, collection_name)

    async def delete_vector(self, chunk_id: str, collection_name: Optional[str] = None) -> Any:
        """Delete a vector."""
        return await self.storage.delete_vector(chunk_id, collection_name)

    async def delete_document(
        self,
        document_id: str,
        collection_name: Optional[str] = None,
    ) -> Any:
        """Delete all vectors for a document."""
        return await self.storage.delete_document(document_id, collection_name)

    async def update_vector(
        self,
        chunk_id: str,
        text: Optional[str] = None,
        vector: Optional[List[float]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        collection_name: Optional[str] = None,
    ) -> Any:
        """Update a vector and metadata."""
        return await self.storage.update_vector(chunk_id, text, vector, metadata, collection_name)

    async def get_stats(self, collection_name: Optional[str] = None) -> Any:
        """Get collection statistics."""
        return await self.storage.get_stats(collection_name)

    async def list_collections(self) -> List[str]:
        """List all collections."""
        return await self.storage.list_collections()

    async def delete_collection(self, collection_name: str) -> Any:
        """Delete a collection."""
        return await self.storage.delete_collection(collection_name)

    async def clear_collection(self, collection_name: Optional[str] = None) -> Any:
        """Clear a collection."""
        return await self.storage.clear_collection(collection_name)


class BM25KeywordProcessor:
    """Process chunked documents into BM25 keyword index."""

    def __init__(self, index_path: Optional[str] = None):
        """
        Initialize BM25 processor.

        Args:
            index_path: Optional path to persist BM25 index
        """
        from app.retrieval.bm25 import BM25Retriever

        self.retriever = BM25Retriever(index_path=index_path)
        self.index_path = index_path

    async def index_chunks(
        self,
        chunks: List[Dict[str, Any]],
        chunk_id_field: str = "chunk_id",
        content_field: str = "text",
        metadata_fields: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Index chunks for BM25 keyword search.

        Args:
            chunks: List of chunk dictionaries
            chunk_id_field: Field name for chunk ID
            content_field: Field name for content text
            metadata_fields: Fields to preserve as metadata

        Returns:
            Indexing result with counts and stats
        """
        import time

        try:
            logger.info(f"Indexing {len(chunks)} chunks for BM25...")
            start_time = time.time()

            # Prepare documents for indexing
            documents = []
            for chunk in chunks:
                doc = {
                    "doc_id": chunk.get(chunk_id_field, ""),
                    "content": chunk.get(content_field, ""),
                    "metadata": {},
                }

                # Include metadata fields
                if metadata_fields:
                    for field in metadata_fields:
                        if field in chunk:
                            doc["metadata"][field] = chunk[field]
                else:
                    # Include all fields except content
                    for key, val in chunk.items():
                        if key != content_field and key != chunk_id_field:
                            doc["metadata"][key] = val

                documents.append(doc)

            # Index documents
            indexed_count = await self.retriever.index_documents(documents)

            # Build index
            await self.retriever.build_index()

            index_time_ms = (time.time() - start_time) * 1000

            logger.info(f"BM25 indexing completed: {indexed_count} chunks in {index_time_ms:.2f}ms")

            return {
                "success": True,
                "indexed_count": indexed_count,
                "index_time_ms": index_time_ms,
                "stats": await self.get_stats(),
            }

        except Exception as e:
            logger.error(f"BM25 indexing failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "indexed_count": 0,
                "index_time_ms": 0,
            }

    async def index_chunked_document(
        self,
        chunked_doc: Any,
        metadata_fields: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """
        Index all chunks from a chunked document.

        Args:
            chunked_doc: ChunkedDocument from ChunkingEngine
            metadata_fields: Fields to preserve as metadata

        Returns:
            Indexing result
        """
        try:
            # Prepare chunks with metadata
            chunks = []
            for chunk in chunked_doc.chunks:
                chunk_dict = {
                    "chunk_id": chunk.chunk_id,
                    "text": chunk.text,
                    "document_id": chunk.document_id,
                    "document_source": chunk.document_source,
                    "page_number": chunk.page_number,
                    "section": chunk.section,
                    "chunk_index": chunk.chunk_index,
                    "total_chunks": chunk.total_chunks,
                }
                chunks.append(chunk_dict)

            result = await self.index_chunks(
                chunks,
                chunk_id_field="chunk_id",
                content_field="text",
                metadata_fields=metadata_fields or [
                    "document_id",
                    "document_source",
                    "page_number",
                    "section",
                    "chunk_index",
                    "total_chunks",
                ],
            )

            logger.info(
                f"Document indexed: {chunked_doc.document_id} "
                f"({result.get('indexed_count', 0)} chunks)"
            )
            return result

        except Exception as e:
            logger.error(f"Failed to index chunked document: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "indexed_count": 0,
            }

    async def index_batch(
        self,
        chunked_docs: List[Any],
        metadata_fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Index multiple chunked documents.

        Args:
            chunked_docs: List of ChunkedDocument objects
            metadata_fields: Fields to preserve as metadata

        Returns:
            List of indexing results
        """
        results = []
        for doc in chunked_docs:
            try:
                result = await self.index_chunked_document(doc, metadata_fields)
                results.append(result)
            except Exception as e:
                logger.error(f"Error indexing document: {str(e)}")
                results.append({
                    "success": False,
                    "error": str(e),
                    "indexed_count": 0,
                })
        return results

    async def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> Dict[str, Any]:
        """
        Search indexed chunks.

        Args:
            query: Search query
            top_k: Number of results

        Returns:
            Search results
        """
        try:
            result = await self.retriever.search(query, top_k=top_k)
            return {
                "success": result.success,
                "results": [
                    {
                        "chunk_id": r.doc_id,
                        "content": r.content,
                        "score": r.score,
                        "metadata": r.metadata,
                    }
                    for r in result.results
                ],
                "count": len(result.results),
            }
        except Exception as e:
            logger.error(f"BM25 search failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "results": [],
                "count": 0,
            }

    async def batch_search(
        self,
        queries: List[str],
        top_k: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Batch search multiple queries.

        Args:
            queries: List of queries
            top_k: Results per query

        Returns:
            List of search results
        """
        results = []
        for query in queries:
            result = await self.search(query, top_k)
            results.append(result)
        return results

    async def get_stats(self) -> Dict[str, Any]:
        """Get BM25 index statistics."""
        try:
            return self.retriever.get_stats()
        except Exception as e:
            logger.error(f"Failed to get BM25 stats: {str(e)}")
            return {
                "document_count": 0,
                "total_tokens": 0,
                "avg_tokens_per_doc": 0.0,
                "index_built": False,
            }

    async def save_index(self, path: str) -> bool:
        """Save BM25 index to disk."""
        try:
            await self.retriever.save(path)
            logger.info(f"BM25 index saved to {path}")
            return True
        except Exception as e:
            logger.error(f"Failed to save BM25 index: {str(e)}")
            return False

    async def load_index(self, path: str) -> bool:
        """Load BM25 index from disk."""
        try:
            await self.retriever.load(path)
            logger.info(f"BM25 index loaded from {path}")
            return True
        except Exception as e:
            logger.error(f"Failed to load BM25 index: {str(e)}")
            return False

