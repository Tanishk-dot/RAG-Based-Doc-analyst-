"""
Tests for ChromaDB vector storage engine (Phase 6).

Tests storage and retrieval of embeddings with metadata preservation,
CRUD operations, and filtering capabilities.
"""

import pytest
import asyncio
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from unittest.mock import MagicMock, AsyncMock, patch

from app.retrieval import (
    VectorMetadata,
    StoredVector,
    StorageResult,
    RetrievedVector,
    RetrievalResult,
    CollectionStats,
    DeleteResult,
    UpdateResult,
    ChromaDBStorage,
)
from app.ingestion.processor import VectorStorageProcessor


# ============= Test Fixtures =============

@pytest.fixture
def sample_vector_metadata():
    """Create sample metadata."""
    return VectorMetadata(
        chunk_id="doc1-chunk-0001",
        document_id="doc1",
        source_file="test.pdf",
        page_number=1,
        section="Introduction",
        chunk_index=0,
        total_chunks=5,
    )


@pytest.fixture
def sample_embeddings(sample_vector_metadata):
    """Create sample embeddings for testing."""
    return [
        {
            "chunk_id": "doc1-chunk-0001",
            "text": "This is the first chunk of the document.",
            "vector": [0.1] * 1024,  # BGE Large 1024D vectors
            "metadata": sample_vector_metadata.to_dict(),
            "model": "BAAI/bge-large-en-v1.5",
        },
        {
            "chunk_id": "doc1-chunk-0002",
            "text": "This is the second chunk with more content.",
            "vector": [0.2] * 1024,
            "metadata": VectorMetadata(
                chunk_id="doc1-chunk-0002",
                document_id="doc1",
                source_file="test.pdf",
                page_number=2,
                chunk_index=1,
                total_chunks=5,
            ).to_dict(),
            "model": "BAAI/bge-large-en-v1.5",
        },
    ]


@pytest.fixture
async def storage_processor():
    """Create storage processor instance."""
    return VectorStorageProcessor(db_path="./test_chroma")


# ============= VectorMetadata Tests =============

class TestVectorMetadata:
    """Test VectorMetadata model."""

    def test_metadata_creation(self):
        """Test creating metadata."""
        metadata = VectorMetadata(
            chunk_id="chunk1",
            document_id="doc1",
            source_file="file.pdf",
            page_number=1,
        )
        assert metadata.chunk_id == "chunk1"
        assert metadata.document_id == "doc1"
        assert metadata.page_number == 1

    def test_metadata_to_dict(self, sample_vector_metadata):
        """Test metadata serialization."""
        data = sample_vector_metadata.to_dict()
        assert isinstance(data, dict)
        assert data["chunk_id"] == "doc1-chunk-0001"
        assert data["document_id"] == "doc1"
        assert data["page_number"] == 1

    def test_metadata_from_dict(self, sample_vector_metadata):
        """Test metadata deserialization."""
        data = sample_vector_metadata.to_dict()
        restored = VectorMetadata.from_dict(data)
        assert restored.chunk_id == sample_vector_metadata.chunk_id
        assert restored.document_id == sample_vector_metadata.document_id
        assert restored.page_number == sample_vector_metadata.page_number

    def test_metadata_roundtrip(self, sample_vector_metadata):
        """Test metadata roundtrip conversion."""
        original_dict = sample_vector_metadata.to_dict()
        metadata = VectorMetadata.from_dict(original_dict)
        restored_dict = metadata.to_dict()
        assert original_dict == restored_dict


# ============= StorageResult Tests =============

class TestStorageResult:
    """Test StorageResult model."""

    def test_successful_storage(self):
        """Test successful storage result."""
        result = StorageResult(
            success=True,
            stored_count=5,
            failed_count=0,
            storage_time_ms=100.5,
            collection_name="docs",
        )
        assert result.success is True
        assert result.stored_count == 5
        assert result.failed_count == 0

    def test_partial_storage(self):
        """Test partial storage result."""
        result = StorageResult(
            success=True,
            stored_count=4,
            failed_count=1,
            error="Failed to store chunk-5",
            storage_time_ms=95.2,
            collection_name="docs",
        )
        assert result.stored_count == 4
        assert result.failed_count == 1

    def test_failed_storage(self):
        """Test failed storage result."""
        result = StorageResult(
            success=False,
            error="Connection timeout",
            storage_time_ms=50.0,
            collection_name="docs",
        )
        assert result.success is False
        assert result.error == "Connection timeout"


# ============= RetrievalResult Tests =============

class TestRetrievalResult:
    """Test RetrievalResult model."""

    def test_successful_retrieval(self):
        """Test successful retrieval."""
        result = RetrievalResult(
            success=True,
            vectors=[],
            query_count=1,
            retrieved_count=5,
            retrieval_time_ms=120.5,
        )
        assert result.success is True
        assert result.retrieved_count == 5

    def test_failed_retrieval(self):
        """Test failed retrieval."""
        result = RetrievalResult(
            success=False,
            error="Collection not found",
            retrieval_time_ms=10.0,
        )
        assert result.success is False
        assert result.error == "Collection not found"


# ============= ChromaDBStorage Tests =============

class TestChremaDBStorageInit:
    """Test ChromaDBStorage initialization."""

    @patch("app.retrieval.storage.chromadb")
    def test_storage_initialization(self, mock_chromadb):
        """Test storage engine initialization."""
        storage = ChromaDBStorage(db_path="./test_chroma")
        assert storage.db_path == Path("./test_chroma")
        assert storage.collection_name == "documents"

    @patch("app.retrieval.storage.chromadb", None)
    def test_missing_chromadb_import(self):
        """Test error when chromadb not installed."""
        from app.config.exceptions import DocumentProcessingError

        with pytest.raises(DocumentProcessingError):
            ChromaDBStorage()

    @patch("app.retrieval.storage.chromadb")
    def test_custom_collection_name(self, mock_chromadb):
        """Test storage with custom collection name."""
        storage = ChromaDBStorage(
            db_path="./test_chroma", collection_name="custom"
        )
        assert storage.collection_name == "custom"


@pytest.mark.asyncio
class TestChremaDBStorageOperations:
    """Test ChromaDB storage operations."""

    @patch("app.retrieval.storage.chromadb")
    async def test_store_embeddings(self, mock_chromadb, sample_embeddings):
        """Test storing embeddings."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        # Mock collection
        mock_collection = MagicMock()
        mock_collection.add = MagicMock()

        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        result = await storage.store_embeddings(sample_embeddings)

        assert result.success is True
        assert result.stored_count == 2
        mock_collection.add.assert_called_once()

    @patch("app.retrieval.storage.chromadb")
    async def test_retrieve_similar(self, mock_chromadb):
        """Test similarity search."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        # Mock collection with query result
        mock_collection = MagicMock()
        mock_collection.query = MagicMock(
            return_value={
                "ids": [["doc1-chunk-0001", "doc1-chunk-0002"]],
                "distances": [[0.1, 0.2]],
                "documents": [["text1", "text2"]],
                "metadatas": [
                    [
                        {
                            "chunk_id": "doc1-chunk-0001",
                            "document_id": "doc1",
                            "source_file": "test.pdf",
                        },
                        {
                            "chunk_id": "doc1-chunk-0002",
                            "document_id": "doc1",
                            "source_file": "test.pdf",
                        },
                    ]
                ],
                "embeddings": [[
                    [0.1] * 1024,
                    [0.2] * 1024,
                ]],
            }
        )

        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        query_vector = [0.15] * 1024
        result = await storage.retrieve_similar(query_vector, top_k=2)

        assert result.success is True
        assert result.retrieved_count == 2
        mock_collection.query.assert_called_once()

    @patch("app.retrieval.storage.chromadb")
    async def test_delete_vector(self, mock_chromadb):
        """Test deleting vector."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        mock_collection = MagicMock()
        mock_collection.delete = MagicMock()

        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        result = await storage.delete_vector("doc1-chunk-0001")

        assert result.success is True
        assert result.deleted_count == 1
        mock_collection.delete.assert_called_once_with(ids=["doc1-chunk-0001"])

    @patch("app.retrieval.storage.chromadb")
    async def test_delete_document(self, mock_chromadb):
        """Test deleting all document vectors."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        mock_collection = MagicMock()
        mock_collection.get = MagicMock(
            return_value={"ids": ["doc1-chunk-0001", "doc1-chunk-0002"]}
        )
        mock_collection.delete = MagicMock()

        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        result = await storage.delete_document("doc1")

        assert result.success is True
        assert result.deleted_count == 2
        mock_collection.delete.assert_called_once()

    @patch("app.retrieval.storage.chromadb")
    async def test_update_vector(self, mock_chromadb):
        """Test updating vector metadata."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        mock_collection = MagicMock()
        mock_collection.update = MagicMock()

        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        new_metadata = {"section": "Updated"}
        result = await storage.update_vector(
            "doc1-chunk-0001",
            metadata=new_metadata,
        )

        assert result.success is True
        assert result.updated_count == 1

    @patch("app.retrieval.storage.chromadb")
    async def test_get_stats(self, mock_chromadb):
        """Test getting collection stats."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        mock_collection = MagicMock()
        mock_collection.count = MagicMock(return_value=10)
        mock_collection.get = MagicMock(
            return_value={
                "metadatas": [
                    {"document_id": "doc1"},
                    {"document_id": "doc1"},
                    {"document_id": "doc2"},
                ]
            }
        )

        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        result = await storage.get_stats()

        assert result.vector_count == 10
        assert result.document_count == 2

    @patch("app.retrieval.storage.chromadb")
    async def test_list_collections(self, mock_chromadb):
        """Test listing collections."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        mock_client = MagicMock()
        mock_collection1 = MagicMock(name="doc1")
        mock_collection2 = MagicMock(name="doc2")
        mock_client.list_collections = MagicMock(
            return_value=[mock_collection1, mock_collection2]
        )

        storage.client = mock_client

        result = await storage.list_collections()

        assert len(result) == 2
        assert "doc1" in result or "doc2" in result


# ============= VectorStorageProcessor Tests =============

@pytest.mark.asyncio
class TestVectorStorageProcessor:
    """Test vector storage processor."""

    @patch("app.retrieval.storage.chromadb")
    async def test_processor_initialization(self, mock_chromadb):
        """Test processor initialization."""
        processor = VectorStorageProcessor(db_path="./test_chroma")
        assert processor.storage is not None
        assert isinstance(processor.storage, ChromaDBStorage)

    @patch("app.retrieval.storage.chromadb")
    async def test_store_document_embeddings(self, mock_chromadb):
        """Test storing document embeddings via processor."""
        from app.embedding import Embedding

        processor = VectorStorageProcessor(db_path="./test_chroma")

        # Mock embedding results
        mock_embeddings = [
            Embedding(
                chunk_id="doc1-chunk-0001",
                text="Text 1",
                vector=[0.1] * 1024,
                model="BAAI/bge-large-en-v1.5",
                dimension=1024,
            ),
            Embedding(
                chunk_id="doc1-chunk-0002",
                text="Text 2",
                vector=[0.2] * 1024,
                model="BAAI/bge-large-en-v1.5",
                dimension=1024,
            ),
        ]

        mock_doc_result = MagicMock()
        mock_doc_result.document_id = "doc1"
        mock_doc_result.document_source = "test.pdf"
        mock_doc_result.total_chunks = 2
        mock_doc_result.embeddings = mock_embeddings

        # Mock storage
        processor.storage.store_embeddings = AsyncMock(
            return_value=StorageResult(
                success=True,
                stored_count=2,
                storage_time_ms=50.0,
                collection_name="doc1",
            )
        )

        result = await processor.store_document_embeddings(mock_doc_result)

        assert result.success is True
        assert result.stored_count == 2


# ============= Integration Tests =============

@pytest.mark.asyncio
class TestStorageIntegration:
    """Integration tests for storage operations."""

    @patch("app.retrieval.storage.chromadb")
    async def test_store_and_retrieve_workflow(self, mock_chromadb, sample_embeddings):
        """Test full store and retrieve workflow."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        # Setup mock
        mock_collection = MagicMock()
        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        # Store
        mock_collection.add = MagicMock()
        store_result = await storage.store_embeddings(sample_embeddings)
        assert store_result.success is True

        # Retrieve
        mock_collection.query = MagicMock(
            return_value={
                "ids": [["doc1-chunk-0001"]],
                "distances": [[0.1]],
                "documents": [["Text 1"]],
                "metadatas": [[{"chunk_id": "doc1-chunk-0001", "document_id": "doc1", "source_file": "test.pdf"}]],
                "embeddings": [[[0.1] * 1024]],
            }
        )

        retrieve_result = await storage.retrieve_similar([0.1] * 1024)
        assert retrieve_result.success is True
        assert retrieve_result.retrieved_count == 1

    @pytest.mark.asyncio
    @patch("app.retrieval.storage.chromadb")
    async def test_metadata_preservation(self, mock_chromadb, sample_embeddings):
        """Test that metadata is preserved through store/retrieve."""
        storage = ChromaDBStorage(db_path="./test_chroma")

        mock_collection = MagicMock()
        storage.collections["documents"] = mock_collection
        storage.client = MagicMock()

        # Store embeddings
        store_data = None

        def capture_store(*args, **kwargs):
            nonlocal store_data
            store_data = kwargs

        mock_collection.add = MagicMock(side_effect=capture_store)
        await storage.store_embeddings(sample_embeddings)

        # Verify metadata was passed correctly
        assert store_data is not None
        assert "metadatas" in store_data
        assert store_data["metadatas"][0]["document_id"] == "doc1"
        assert store_data["metadatas"][0]["page_number"] == 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
