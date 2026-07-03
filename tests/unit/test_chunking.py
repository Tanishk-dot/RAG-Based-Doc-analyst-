"""Comprehensive tests for document chunking engine"""

import pytest
import asyncio
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any

from app.chunking import (
    ChunkingEngine,
    ChunkingConfig,
    RecursiveChunker,
    FixedChunker,
    ChunkerFactory,
    Chunk,
    ChunkMetadata,
    ChunkedDocument,
)
from app.config.exceptions import DocumentProcessingError


# ============= Fixtures =============

@pytest.fixture
def sample_text_short():
    """Short sample text (about 200 words)"""
    return """Artificial intelligence is transforming industries worldwide. Machine learning algorithms 
    analyze vast amounts of data to identify patterns and make predictions. Natural language processing 
    enables computers to understand and generate human language. Computer vision allows machines to 
    interpret visual information from images and videos. These technologies are revolutionizing healthcare, 
    finance, transportation, and entertainment sectors. AI systems can now diagnose diseases, predict market 
    trends, optimize logistics, and personalize user experiences. However, ethical considerations and data 
    privacy remain critical challenges. Responsible AI development requires transparency, accountability, and 
    careful consideration of potential societal impacts. As AI continues to evolve, its role in shaping the 
    future of humanity becomes increasingly important. Organizations must invest in AI research and education 
    to stay competitive. The collaboration between humans and machines promises unprecedented opportunities 
    for innovation and progress. Yet we must remain vigilant about potential risks and ensure AI benefits 
    everyone equitably."""


@pytest.fixture
def sample_text_long():
    """Long sample text (about 500 words)"""
    text = """The digital revolution has fundamentally transformed how we live, work, and communicate. 
    Internet connectivity has become essential infrastructure in developed nations, enabling access to 
    information, commerce, and social networks. Cloud computing allows organizations to scale operations 
    without massive capital investments. Mobile technology puts computing power in billions of hands worldwide. 
    
    Artificial intelligence and machine learning are accelerating innovation across sectors. Healthcare 
    providers use AI to analyze medical imaging and identify diseases early. Financial institutions leverage 
    algorithms for fraud detection and investment optimization. Retailers employ machine learning to 
    personalize shopping experiences. Manufacturing plants use computer vision for quality control.
    
    However, rapid technological advancement creates challenges. Cybersecurity threats grow more sophisticated. 
    Data privacy concerns mount as organizations collect increasingly detailed personal information. Digital 
    divides separate those with access to technology from those without. Environmental impacts of data centers 
    and electronic waste demand attention. Job displacement from automation raises economic and social questions.
    
    The future likely holds continued acceleration of technological change. Quantum computing promises 
    unprecedented processing power. Biotechnology will enable designer treatments and potentially eliminate 
    genetic diseases. Renewable energy combined with advanced storage could solve climate challenges. 
    Space technology may enable resource extraction and settlement beyond Earth.
    
    Success requires balanced progress that considers both opportunities and risks. Education systems must 
    evolve to prepare people for technology-driven economies. Policymakers need expertise to craft appropriate 
    regulations. Ethical frameworks must guide development of powerful technologies. International cooperation 
    becomes essential as technology transcends borders. Investment in foundational research ensures long-term 
    innovation. Inclusive development ensures benefits reach all segments of society.
    
    The relationship between humans and technology will define the coming decades. We face critical choices 
    about how to develop and deploy transformative technologies responsibly. Success depends on collective 
    wisdom, technical expertise, and commitment to human values. The pace of change demands adaptability and 
    lifelong learning from everyone. Yet the potential benefits justify the effort required to navigate 
    technological transformation successfully."""
    
    return text


@pytest.fixture
def sample_pages():
    """Sample pages with page numbers (simulating PDF extraction)"""
    return [
        {"page_number": 1, "text": "This is page 1 content. " * 50},
        {"page_number": 2, "text": "This is page 2 content. " * 50},
        {"page_number": 3, "text": "This is page 3 content. " * 50},
    ]


@pytest.fixture
def config_default():
    """Default chunking configuration"""
    return ChunkingConfig(
        chunk_size=450,
        chunk_overlap=100,
        strategy="recursive",
        preserve_sentences=True,
        preserve_paragraphs=True,
    )


@pytest.fixture
def config_fixed():
    """Fixed strategy configuration"""
    return ChunkingConfig(
        chunk_size=450,
        chunk_overlap=100,
        strategy="fixed",
    )


# ============= Configuration Tests =============

class TestChunkingConfig:
    """Test ChunkingConfig data class"""

    def test_config_defaults(self):
        """Test default configuration values"""
        config = ChunkingConfig()
        assert config.chunk_size == 400
        assert config.chunk_overlap == 100
        assert config.strategy == "recursive"
        assert config.preserve_sentences is True
        assert config.preserve_paragraphs is True

    def test_config_custom_values(self):
        """Test custom configuration values"""
        config = ChunkingConfig(
            chunk_size=500,
            chunk_overlap=150,
            strategy="fixed",
        )
        assert config.chunk_size == 500
        assert config.chunk_overlap == 150
        assert config.strategy == "fixed"

    def test_config_from_settings(self):
        """Test loading config from settings object"""
        class MockSettings:
            chunk_size = 480
            chunk_overlap = 120

        config = ChunkingConfig.from_settings(MockSettings())
        assert config.chunk_size == 480
        assert config.chunk_overlap == 120
        assert config.preserve_sentences is True


# ============= Chunk Models Tests =============

class TestChunkModels:
    """Test chunk data models"""

    def test_chunk_metadata_creation(self):
        """Test ChunkMetadata creation"""
        metadata = ChunkMetadata(
            page_number=1,
            document_id="doc-123",
            document_source="test.pdf",
            chunk_index=0,
            total_chunks=5,
            word_count=450,
        )
        assert metadata.page_number == 1
        assert metadata.document_id == "doc-123"
        assert metadata.chunk_index == 0

    def test_chunk_metadata_to_dict(self):
        """Test converting metadata to dictionary"""
        metadata = ChunkMetadata(
            page_number=2,
            document_id="doc-456",
            document_source="report.docx",
            chunk_index=1,
            total_chunks=3,
        )
        data = metadata.to_dict()
        assert data["page_number"] == 2
        assert data["document_id"] == "doc-456"
        assert "created_at" in data

    def test_chunk_word_count_property(self):
        """Test word count calculation"""
        chunk = Chunk(
            chunk_id="chunk-001",
            text="This is a test chunk with some words",
            metadata=ChunkMetadata(document_id="doc-1"),
        )
        assert chunk.word_count == 8

    def test_chunk_char_count_property(self):
        """Test character count calculation"""
        text = "Hello world"
        chunk = Chunk(
            chunk_id="chunk-001",
            text=text,
            metadata=ChunkMetadata(document_id="doc-1"),
        )
        assert chunk.char_count == len(text)

    def test_chunked_document_to_json(self):
        """Test converting chunked document to JSON"""
        chunk1 = Chunk(
            chunk_id="chunk-001",
            text="First chunk content",
            metadata=ChunkMetadata(
                document_id="doc-1",
                chunk_index=0,
                total_chunks=2,
            )
        )
        chunk2 = Chunk(
            chunk_id="chunk-002",
            text="Second chunk content",
            metadata=ChunkMetadata(
                document_id="doc-1",
                chunk_index=1,
                total_chunks=2,
            )
        )
        
        chunked_doc = ChunkedDocument(
            document_id="doc-1",
            document_source="test.pdf",
            total_chunks=2,
            chunks=[chunk1, chunk2],
            total_words=7,
            total_chars=39,
        )
        
        json_str = chunked_doc.to_json()
        assert "chunk-001" in json_str
        assert "chunk-002" in json_str
        assert "test.pdf" in json_str


# ============= Recursive Chunker Tests =============

class TestRecursiveChunker:
    """Test recursive chunking strategy"""

    @pytest.mark.asyncio
    async def test_recursive_chunk_short_text(self, sample_text_short, config_default):
        """Test chunking short text"""
        chunker = RecursiveChunker(config_default)
        result = await chunker.chunk(
            text=sample_text_short,
            document_id="doc-001",
            document_source="test.txt",
        )
        
        assert result.total_chunks > 0
        assert all(chunk.text.strip() for chunk in result.chunks)
        assert result.document_id == "doc-001"

    @pytest.mark.asyncio
    async def test_recursive_chunk_long_text(self, sample_text_long, config_default):
        """Test chunking long text"""
        chunker = RecursiveChunker(config_default)
        result = await chunker.chunk(
            text=sample_text_long,
            document_id="doc-002",
            document_source="report.pdf",
        )
        
        assert result.total_chunks >= 2
        assert all(200 <= chunk.word_count <= 800 for chunk in result.chunks)

    @pytest.mark.asyncio
    async def test_recursive_chunk_with_pages(self, sample_text_long, sample_pages, config_default):
        """Test chunking with page information"""
        # Combine all pages into single text
        full_text = "\n\n".join([page["text"] for page in sample_pages])
        
        chunker = RecursiveChunker(config_default)
        result = await chunker.chunk(
            text=full_text,
            document_id="doc-003",
            document_source="document.pdf",
            pages=sample_pages,
        )
        
        # Check page numbers are assigned
        page_numbers = [chunk.metadata.page_number for chunk in result.chunks]
        assert any(pn is not None for pn in page_numbers)

    @pytest.mark.asyncio
    async def test_recursive_chunk_overlap(self, sample_text_long, config_default):
        """Test that chunks have proper overlap"""
        chunker = RecursiveChunker(config_default)
        result = await chunker.chunk(
            text=sample_text_long,
            document_id="doc-004",
            document_source="test.txt",
        )
        
        # With overlap, consecutive chunks should share some words
        if len(result.chunks) > 1:
            for i in range(len(result.chunks) - 1):
                current_text = result.chunks[i].text
                next_text = result.chunks[i + 1].text
                
                # Get last words of current chunk and first words of next chunk
                current_words = current_text.split()[-50:]  # Last 50 words
                next_words = next_text.split()[:50]  # First 50 words
                
                # Should have some overlap
                overlap_words = set(current_words) & set(next_words)
                assert len(overlap_words) > 0

    @pytest.mark.asyncio
    async def test_recursive_chunk_ids_unique(self, sample_text_long, config_default):
        """Test that chunk IDs are unique"""
        chunker = RecursiveChunker(config_default)
        result = await chunker.chunk(
            text=sample_text_long,
            document_id="doc-005",
            document_source="test.txt",
        )
        
        chunk_ids = [chunk.chunk_id for chunk in result.chunks]
        assert len(chunk_ids) == len(set(chunk_ids)), "Chunk IDs are not unique"

    @pytest.mark.asyncio
    async def test_recursive_chunk_empty_text_raises(self, config_default):
        """Test that empty text raises error"""
        chunker = RecursiveChunker(config_default)
        
        with pytest.raises(DocumentProcessingError):
            await chunker.chunk(
                text="",
                document_id="doc-006",
                document_source="empty.txt",
            )

    @pytest.mark.asyncio
    async def test_recursive_chunk_with_metadata(self, sample_text_long, config_default):
        """Test chunking with custom metadata"""
        custom_metadata = {"source": "database", "year": 2024}
        
        chunker = RecursiveChunker(config_default)
        result = await chunker.chunk(
            text=sample_text_long,
            document_id="doc-007",
            document_source="test.txt",
            metadata=custom_metadata,
        )
        
        # Verify metadata is preserved in all chunks
        for chunk in result.chunks:
            assert chunk.metadata.custom_metadata == custom_metadata


# ============= Fixed Chunker Tests =============

class TestFixedChunker:
    """Test fixed-size chunking strategy"""

    @pytest.mark.asyncio
    async def test_fixed_chunk_size(self, sample_text_long, config_fixed):
        """Test that chunks are roughly the configured size"""
        chunker = FixedChunker(config_fixed)
        result = await chunker.chunk(
            text=sample_text_long,
            document_id="doc-101",
            document_source="test.txt",
        )
        
        # All chunks except possibly the last should be close to chunk_size
        for chunk in result.chunks[:-1]:
            word_count = chunk.word_count
            assert 300 <= word_count <= 550, f"Chunk size {word_count} outside expected range"

    @pytest.mark.asyncio
    async def test_fixed_chunk_consistency(self, sample_text_long, config_fixed):
        """Test that fixed chunker is consistent"""
        chunker = FixedChunker(config_fixed)
        
        result1 = await chunker.chunk(
            text=sample_text_long,
            document_id="doc-102a",
            document_source="test.txt",
        )
        
        result2 = await chunker.chunk(
            text=sample_text_long,
            document_id="doc-102b",
            document_source="test.txt",
        )
        
        # Same text should produce same number of chunks
        assert result1.total_chunks == result2.total_chunks


# ============= Chunker Factory Tests =============

class TestChunkerFactory:
    """Test chunker factory"""

    def test_factory_recursive_chunker(self, config_default):
        """Test getting recursive chunker"""
        chunker = ChunkerFactory.get_chunker(config_default)
        assert isinstance(chunker, RecursiveChunker)

    def test_factory_fixed_chunker(self, config_fixed):
        """Test getting fixed chunker"""
        chunker = ChunkerFactory.get_chunker(config_fixed)
        assert isinstance(chunker, FixedChunker)

    def test_factory_invalid_strategy(self, config_default):
        """Test factory with invalid strategy"""
        config_default.strategy = "invalid_strategy"
        chunker = ChunkerFactory.get_chunker(config_default)
        # Should default to recursive
        assert isinstance(chunker, RecursiveChunker)


# ============= Chunking Engine Tests =============

class TestChunkingEngine:
    """Test main chunking engine"""

    @pytest.mark.asyncio
    async def test_engine_chunk_document(self, sample_text_long, config_default):
        """Test engine chunking a document"""
        engine = ChunkingEngine(config_default)
        
        result = await engine.chunk_document(
            text=sample_text_long,
            document_id="doc-201",
            document_source="test.pdf",
        )
        
        assert result.success
        assert result.document is not None
        assert result.chunks_created > 0
        assert result.processing_time_ms > 0

    @pytest.mark.asyncio
    async def test_engine_chunk_batch(self, sample_text_long, config_default):
        """Test engine chunking multiple documents"""
        engine = ChunkingEngine(config_default)
        
        documents = [
            (sample_text_long, "doc-301", "file1.pdf", None, None),
            (sample_text_long, "doc-302", "file2.pdf", None, None),
        ]
        
        results = await engine.chunk_batch(documents)
        
        assert len(results) == 2
        assert all(r.success for r in results)
        assert results[0].chunks_created > 0
        assert results[1].chunks_created > 0

    @pytest.mark.asyncio
    async def test_engine_chunk_empty_fails(self, config_default):
        """Test engine with empty document"""
        engine = ChunkingEngine(config_default)
        
        result = await engine.chunk_document(
            text="",
            document_id="doc-401",
            document_source="empty.txt",
        )
        
        assert not result.success
        assert result.error is not None

    def test_engine_validate_config(self, config_default):
        """Test configuration validation"""
        engine = ChunkingEngine(config_default)
        is_valid, errors = engine.validate_config()
        assert is_valid
        assert len(errors) == 0

    def test_engine_validate_config_invalid(self):
        """Test validation with invalid config"""
        config = ChunkingConfig(
            chunk_size=50,  # Too small
            chunk_overlap=100,  # Overlap > size
        )
        engine = ChunkingEngine(config)
        is_valid, errors = engine.validate_config()
        assert not is_valid
        assert len(errors) > 0


# ============= Integration Tests =============

class TestChunkingIntegration:
    """Integration tests for chunking pipeline"""

    @pytest.mark.asyncio
    async def test_end_to_end_chunking(self, sample_text_long):
        """Test complete chunking workflow"""
        # Create config from scratch
        config = ChunkingConfig(
            chunk_size=450,
            chunk_overlap=100,
            strategy="recursive",
        )
        
        # Create engine
        engine = ChunkingEngine(config)
        
        # Chunk document
        result = await engine.chunk_document(
            text=sample_text_long,
            document_id="integration-001",
            document_source="document.pdf",
            metadata={"type": "article", "author": "test"},
        )
        
        # Verify success
        assert result.success
        document = result.document
        
        # Verify structure
        assert document.document_id == "integration-001"
        assert document.document_source == "document.pdf"
        assert document.total_chunks == len(document.chunks)
        
        # Verify all chunks have required metadata
        for i, chunk in enumerate(document.chunks):
            assert chunk.chunk_id == f"integration-001-chunk-{i:04d}"
            assert chunk.metadata.document_id == "integration-001"
            assert chunk.metadata.document_source == "document.pdf"
            assert chunk.metadata.chunk_index == i
            assert chunk.metadata.total_chunks == document.total_chunks
            assert 100 <= chunk.word_count <= 800

    @pytest.mark.asyncio
    async def test_chunking_with_page_preservation(self, sample_pages):
        """Test that page numbers are preserved during chunking"""
        full_text = "\n\n".join([page["text"] for page in sample_pages])
        
        config = ChunkingConfig(chunk_size=100, chunk_overlap=20)
        engine = ChunkingEngine(config)
        
        result = await engine.chunk_document(
            text=full_text,
            document_id="pages-001",
            document_source="multi_page.pdf",
            pages=sample_pages,
        )
        
        assert result.success
        # Most chunks should have page numbers
        chunks_with_pages = sum(
            1 for chunk in result.document.chunks
            if chunk.metadata.page_number is not None
        )
        assert chunks_with_pages > 0
