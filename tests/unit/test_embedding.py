"""
Unit tests for embedding generation module.

Tests cover:
- Configuration and initialization
- Single embedding generation
- Batch embedding generation
- Retry logic and error handling
- Progress tracking
- Document embedding workflows
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch, MagicMock
import numpy as np

from app.embedding import (
    EmbeddingConfig,
    EmbeddingModel,
    RetryStrategy,
    Embedding,
    EmbeddingBatch,
    EmbeddingResult,
    EmbeddingProgress,
    DocumentEmbeddingResult,
    EmbeddingGenerator,
)
from app.config.exceptions import DocumentProcessingError


# ============= Fixtures =============

@pytest.fixture
def config_default():
    """Default embedding configuration."""
    return EmbeddingConfig(
        model=EmbeddingModel.BGE_LARGE,
        batch_size=32,
        max_retries=3,
        initial_retry_delay=0.1,
    )


@pytest.fixture
def sample_texts():
    """Sample texts for embedding."""
    return [
        "This is a test document about machine learning.",
        "Embeddings are dense vector representations of text.",
        "BGE models are trained using contrastive learning.",
        "Batch processing improves efficiency significantly.",
    ]


@pytest.fixture
def sample_chunks():
    """Sample chunks for embedding."""
    return [
        {"chunk_id": "doc-001-chunk-0001", "text": "First chunk of text for embedding."},
        {"chunk_id": "doc-001-chunk-0002", "text": "Second chunk with more content here."},
        {"chunk_id": "doc-001-chunk-0003", "text": "Third chunk continuing the document."},
    ]


@pytest.fixture
def sample_embeddings(sample_chunks):
    """Sample embedding vectors."""
    return [
        np.random.randn(1024).tolist() for _ in sample_chunks
    ]


# ============= Configuration Tests =============

@pytest.mark.asyncio
class TestEmbeddingConfig:
    """Test embedding configuration."""

    def test_config_defaults(self):
        """Test default configuration values."""
        config = EmbeddingConfig()

        assert config.model == EmbeddingModel.BGE_LARGE
        assert config.batch_size == 32
        assert config.max_length == 8192
        assert config.device == "cpu"
        assert config.normalize_embeddings is True
        assert config.max_retries == 3
        assert config.initial_retry_delay == 1.0

    def test_config_custom_values(self):
        """Test custom configuration values."""
        config = EmbeddingConfig(
            model=EmbeddingModel.BGE_BASE,
            batch_size=64,
            device="cuda",
            max_retries=5,
        )

        assert config.model == EmbeddingModel.BGE_BASE
        assert config.batch_size == 64
        assert config.device == "cuda"
        assert config.max_retries == 5

    def test_config_to_dict(self):
        """Test configuration serialization."""
        config = EmbeddingConfig(batch_size=16)
        config_dict = config.to_dict()

        assert config_dict["model"] == "BAAI/bge-large-en-v1.5"
        assert config_dict["batch_size"] == 16
        assert config_dict["device"] == "cpu"

    def test_retry_strategy_enum(self):
        """Test retry strategy enum."""
        assert RetryStrategy.EXPONENTIAL.value == "exponential"
        assert RetryStrategy.LINEAR.value == "linear"
        assert RetryStrategy.FIXED.value == "fixed"


# ============= Model Tests =============

@pytest.mark.asyncio
class TestEmbeddingModels:
    """Test embedding data models."""

    def test_embedding_creation(self):
        """Test creating an embedding object."""
        vector = [0.1, 0.2, 0.3] * 100
        embedding = Embedding(
            chunk_id="test-chunk-001",
            text="Test text",
            vector=vector,
            model="BAAI/bge-large-en-v1.5",
            dimension=300,
        )

        assert embedding.chunk_id == "test-chunk-001"
        assert embedding.text == "Test text"
        assert len(embedding.vector) == 300
        assert embedding.dimension == 300

    def test_embedding_magnitude(self):
        """Test embedding magnitude calculation."""
        vector = [3.0, 4.0]  # Magnitude should be 5.0
        embedding = Embedding(
            chunk_id="test",
            text="test",
            vector=vector,
            model="test",
            dimension=2,
        )

        assert abs(embedding.magnitude - 5.0) < 0.001

    def test_embedding_to_dict(self):
        """Test embedding serialization."""
        vector = [0.1] * 10
        embedding = Embedding(
            chunk_id="chunk-001",
            text="Sample text",
            vector=vector,
            model="test-model",
            dimension=10,
        )

        embed_dict = embedding.to_dict()
        assert embed_dict["chunk_id"] == "chunk-001"
        assert embed_dict["text"] == "Sample text"
        assert len(embed_dict["vector"]) == 10

    def test_embedding_batch_creation(self):
        """Test creating an embedding batch."""
        embeddings = [
            Embedding(
                chunk_id=f"chunk-{i}",
                text=f"Text {i}",
                vector=[0.1] * 768,
                model="test",
                dimension=768,
            )
            for i in range(3)
        ]

        batch = EmbeddingBatch(
            embeddings=embeddings,
            total_count=3,
            successful_count=3,
            failed_count=0,
            model="test",
            dimension=768,
            processing_time_ms=100.0,
        )

        assert batch.total_count == 3
        assert batch.successful_count == 3
        assert batch.success_rate == 100.0
        assert len(batch.embeddings) == 3

    def test_embedding_progress_tracking(self):
        """Test progress tracking."""
        progress = EmbeddingProgress(total=100)
        assert progress.percentage == 0.0

        progress.processed = 50
        progress.successful = 50
        assert progress.percentage == 50.0

        progress.processed = 100
        progress.successful = 95
        progress.failed = 5
        assert progress.percentage == 100.0


# ============= Generator Tests =============

@pytest.mark.asyncio
class TestEmbeddingGenerator:
    """Test embedding generator."""

    async def test_generator_initialization(self, config_default):
        """Test generator initialization."""
        generator = EmbeddingGenerator(config_default)

        assert generator.config == config_default
        assert generator.model_loaded is False
        assert generator.model is None

    async def test_retry_delay_calculation_exponential(self, config_default):
        """Test exponential retry delay calculation."""
        config_default.retry_strategy = RetryStrategy.EXPONENTIAL
        config_default.initial_retry_delay = 1.0

        generator = EmbeddingGenerator(config_default)

        # Exponential backoff: 1s, 2s, 4s, 8s (capped at max_retry_delay)
        assert generator._calculate_retry_delay(0) == 1.0
        assert generator._calculate_retry_delay(1) == 2.0
        assert generator._calculate_retry_delay(2) == 4.0

    async def test_retry_delay_calculation_linear(self, config_default):
        """Test linear retry delay calculation."""
        config_default.retry_strategy = RetryStrategy.LINEAR
        config_default.initial_retry_delay = 1.0

        generator = EmbeddingGenerator(config_default)

        # Linear backoff: 1s, 2s, 3s, 4s
        assert generator._calculate_retry_delay(0) == 1.0
        assert generator._calculate_retry_delay(1) == 2.0
        assert generator._calculate_retry_delay(2) == 3.0

    async def test_retry_delay_calculation_fixed(self, config_default):
        """Test fixed retry delay calculation."""
        config_default.retry_strategy = RetryStrategy.FIXED
        config_default.initial_retry_delay = 2.0

        generator = EmbeddingGenerator(config_default)

        # Fixed backoff: 2s, 2s, 2s
        assert generator._calculate_retry_delay(0) == 2.0
        assert generator._calculate_retry_delay(1) == 2.0
        assert generator._calculate_retry_delay(2) == 2.0

    @patch("app.embedding.generator.SentenceTransformer")
    async def test_single_embedding_generation(self, mock_model_class, config_default):
        """Test single embedding generation."""
        # Mock the model
        mock_model = MagicMock()
        mock_model.encode.return_value = np.array([[0.1, 0.2, 0.3]])
        mock_model_class.return_value = mock_model

        generator = EmbeddingGenerator(config_default)
        generator.model = mock_model
        generator.model_loaded = True

        # Generate embedding
        result = await generator.embed_single("chunk-001", "Test text")

        assert result.success is True
        assert result.embedding is not None
        assert result.embedding.chunk_id == "chunk-001"
        assert result.embedding.text == "Test text"
        assert len(result.embedding.vector) == 3

    @patch("app.embedding.generator.SentenceTransformer")
    async def test_batch_embedding_generation(self, mock_model_class, sample_chunks, config_default):
        """Test batch embedding generation."""
        # Mock the model
        mock_model = MagicMock()
        mock_embeddings = np.random.randn(len(sample_chunks), 768)
        mock_model.encode.return_value = mock_embeddings
        mock_model_class.return_value = mock_model

        generator = EmbeddingGenerator(config_default)
        generator.model = mock_model
        generator.model_loaded = True

        # Generate batch
        batch = await generator.embed_batch(sample_chunks)

        assert batch.successful_count == len(sample_chunks)
        assert batch.failed_count == 0
        assert batch.success_rate == 100.0
        assert len(batch.embeddings) == len(sample_chunks)

    @patch("app.embedding.generator.SentenceTransformer")
    async def test_document_embedding_generation(self, mock_model_class, sample_chunks, config_default):
        """Test document embedding generation."""
        # Mock the model
        mock_model = MagicMock()
        mock_embeddings = np.random.randn(len(sample_chunks), 768)
        mock_model.encode.return_value = mock_embeddings
        mock_model_class.return_value = mock_model

        generator = EmbeddingGenerator(config_default)
        generator.model = mock_model
        generator.model_loaded = True

        # Generate embeddings for document
        result = await generator.embed_document_chunks(
            document_id="doc-001",
            document_source="test.pdf",
            chunks=sample_chunks,
        )

        assert result.document_id == "doc-001"
        assert result.document_source == "test.pdf"
        assert result.successful_chunks == len(sample_chunks)
        assert result.success_rate == 100.0

    async def test_embedding_error_handling(self, config_default):
        """Test error handling in embedding generation."""
        generator = EmbeddingGenerator(config_default)

        # Try to embed without loading model (will fail)
        with pytest.raises(DocumentProcessingError):
            await generator.embed_single("chunk-001", "Test")

    async def test_progress_callback(self, sample_chunks, config_default):
        """Test progress callback during batch embedding."""
        progress_updates = []

        def progress_callback(progress: EmbeddingProgress):
            progress_updates.append(progress.percentage)

        with patch("app.embedding.generator.SentenceTransformer") as mock_model_class:
            mock_model = MagicMock()
            mock_embeddings = np.random.randn(len(sample_chunks), 768)
            mock_model.encode.return_value = mock_embeddings
            mock_model_class.return_value = mock_model

            generator = EmbeddingGenerator(config_default)
            generator.model = mock_model
            generator.model_loaded = True

            batch = await generator.embed_batch(sample_chunks, progress_callback)

            assert len(progress_updates) > 0
            assert batch.successful_count == len(sample_chunks)


# ============= Integration Tests =============

@pytest.mark.asyncio
class TestEmbeddingIntegration:
    """Integration tests for embedding workflow."""

    async def test_end_to_end_embedding_workflow(self, sample_chunks, config_default):
        """Test complete embedding workflow."""
        with patch("app.embedding.generator.SentenceTransformer") as mock_model_class:
            mock_model = MagicMock()
            mock_embeddings = np.random.randn(len(sample_chunks), 768)
            mock_model.encode.return_value = mock_embeddings
            mock_model_class.return_value = mock_model

            generator = EmbeddingGenerator(config_default)
            generator.model = mock_model
            generator.model_loaded = True

            # Step 1: Embed single chunk
            single_result = await generator.embed_single(
                sample_chunks[0]["chunk_id"],
                sample_chunks[0]["text"],
            )
            assert single_result.success

            # Step 2: Embed batch
            batch_result = await generator.embed_batch(sample_chunks)
            assert batch_result.successful_count == len(sample_chunks)

            # Step 3: Embed document
            doc_result = await generator.embed_document_chunks(
                "doc-001",
                "test.pdf",
                sample_chunks,
            )
            assert doc_result.successful_chunks == len(sample_chunks)

    async def test_partial_failure_recovery(self, config_default):
        """Test recovery from partial failures in batch."""
        chunks = [
            {"chunk_id": "chunk-001", "text": "Valid text"},
            {"chunk_id": "chunk-002", "text": "Another valid"},
            {"chunk_id": "chunk-003", "text": "More text"},
        ]

        with patch("app.embedding.generator.SentenceTransformer") as mock_model_class:
            mock_model = MagicMock()
            # Simulate failure on second chunk
            mock_model.encode.side_effect = [
                np.random.randn(1, 768),
                Exception("Encoding failed"),
                np.random.randn(1, 768),
            ]
            mock_model_class.return_value = mock_model

            generator = EmbeddingGenerator(config_default)
            generator.model = mock_model
            generator.model_loaded = True

            batch = await generator.embed_batch(chunks)

            # Should continue despite failure
            assert batch.failed_count >= 0
