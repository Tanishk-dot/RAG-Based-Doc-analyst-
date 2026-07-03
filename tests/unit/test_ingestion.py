"""Tests for document ingestion pipeline"""

import pytest
from pathlib import Path
import tempfile

from app.ingestion.validators import FileValidator, FileType
from app.ingestion.extractors import ExtractorFactory, PDFExtractor, DOCXExtractor, TXTExtractor
from app.ingestion.processor import DocumentIngestionProcessor
from app.config.exceptions import ValidationError, DocumentProcessingError


@pytest.fixture
def temp_txt_file():
    """Create temporary TXT file for testing"""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
        f.write("This is a test document.\nIt contains multiple lines.\nFor testing purposes.")
        path = Path(f.name)
    yield path
    if path.exists():
        path.unlink()


@pytest.fixture
def temp_invalid_file():
    """Create temporary invalid file"""
    with tempfile.NamedTemporaryFile(mode="wb", suffix=".txt", delete=False) as f:
        f.write(b"\x80\x81\x82\x83")  # Invalid UTF-8
        path = Path(f.name)
    yield path
    if path.exists():
        path.unlink()


@pytest.fixture
def processor():
    """Create document processor"""
    return DocumentIngestionProcessor()


# ============= Validator Tests =============

class TestFileValidator:
    """Test file validation"""

    def test_validate_txt_file(self, temp_txt_file):
        """Test TXT file validation"""
        is_valid, error = FileValidator.validate_file(temp_txt_file)
        assert is_valid is True
        assert error is None

    def test_validate_nonexistent_file(self):
        """Test validation of nonexistent file"""
        fake_path = Path("/nonexistent/file.txt")
        is_valid, error = FileValidator.validate_file(fake_path)
        assert is_valid is False
        assert "does not exist" in error

    def test_validate_unsupported_extension(self):
        """Test validation of unsupported file type"""
        with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
            path = Path(f.name)
        try:
            is_valid, error = FileValidator.validate_file(path)
            assert is_valid is False
            assert "Unsupported file type" in error
        finally:
            if path.exists():
                path.unlink()

    def test_get_file_type(self, temp_txt_file):
        """Test file type detection"""
        file_type = FileValidator.get_file_type(temp_txt_file)
        assert file_type == FileType.TXT

    def test_validate_filename(self):
        """Test filename validation"""
        assert FileValidator.validate_filename("document.txt") is True
        assert FileValidator.validate_filename("report.pdf") is True
        assert FileValidator.validate_filename("file.docx") is True
        assert FileValidator.validate_filename("") is False
        assert FileValidator.validate_filename("file<invalid>.txt") is False

    def test_txt_content_validation(self):
        """Test TXT content validation"""
        is_valid, error = FileValidator._validate_txt_content(b"Hello world")
        assert is_valid is True
        assert error is None

    def test_pdf_content_validation(self):
        """Test PDF header validation"""
        pdf_header = b"%PDF-1.4\n"
        is_valid, error = FileValidator._validate_pdf_content(pdf_header)
        assert is_valid is True

    def test_invalid_pdf_content(self):
        """Test invalid PDF detection"""
        is_valid, error = FileValidator._validate_pdf_content(b"Not a PDF")
        assert is_valid is False
        assert "Invalid PDF file" in error

    def test_docx_content_validation(self):
        """Test DOCX validation (ZIP format)"""
        zip_header = b"PK\x03\x04"  # ZIP file header
        is_valid, error = FileValidator._validate_docx_content(zip_header)
        assert is_valid is True


# ============= Extractor Tests =============

class TestTextExtractors:
    """Test text extraction"""

    @pytest.mark.asyncio
    async def test_txt_extraction(self, temp_txt_file):
        """Test TXT file extraction"""
        extractor = TXTExtractor()
        result = await extractor.extract(temp_txt_file)

        assert result.file_type == FileType.TXT
        assert result.file_name == temp_txt_file.name
        assert len(result.text) > 0
        assert "test document" in result.text
        assert result.page_count is None

    @pytest.mark.asyncio
    async def test_extractor_factory(self, temp_txt_file):
        """Test extractor factory"""
        extractor = ExtractorFactory.get_extractor_for_file(temp_txt_file)
        assert isinstance(extractor, TXTExtractor)

    @pytest.mark.asyncio
    async def test_extractor_for_unsupported_type(self):
        """Test factory with unsupported file type"""
        with tempfile.NamedTemporaryFile(suffix=".xyz", delete=False) as f:
            path = Path(f.name)
        try:
            with pytest.raises(DocumentProcessingError):
                ExtractorFactory.get_extractor_for_file(path)
        finally:
            if path.exists():
                path.unlink()

    def test_clean_text(self):
        """Test text cleaning"""
        extractor = TXTExtractor()
        dirty_text = "  Hello  \n  world  \n\n  test  "
        clean_text = extractor._clean_text(dirty_text)
        assert clean_text == "Hello world test"


# ============= Processor Tests =============

class TestDocumentIngestionProcessor:
    """Test document ingestion"""

    @pytest.mark.asyncio
    async def test_ingest_txt_document(self, temp_txt_file, processor):
        """Test ingesting a TXT document"""
        result = await processor.ingest_document(temp_txt_file)

        assert result["document_id"] is not None
        assert result["file_name"] == temp_txt_file.name
        assert result["file_type"] == "txt"
        assert result["content_length"] > 0
        assert result["content"] is not None
        assert result["ingestion_timestamp"] is not None

    @pytest.mark.asyncio
    async def test_ingest_with_custom_id(self, temp_txt_file, processor):
        """Test ingesting with custom document ID"""
        custom_id = "my-custom-doc-id"
        result = await processor.ingest_document(temp_txt_file, document_id=custom_id)

        assert result["document_id"] == custom_id

    @pytest.mark.asyncio
    async def test_ingest_with_metadata(self, temp_txt_file, processor):
        """Test ingesting with custom metadata"""
        metadata = {"source": "test", "version": "1.0"}
        result = await processor.ingest_document(temp_txt_file, metadata=metadata)

        assert "source" in result["metadata"]
        assert result["metadata"]["source"] == "test"

    @pytest.mark.asyncio
    async def test_ingest_nonexistent_file(self, processor):
        """Test ingesting nonexistent file"""
        fake_path = Path("/nonexistent/file.txt")
        with pytest.raises(ValidationError):
            await processor.ingest_document(fake_path)

    @pytest.mark.asyncio
    async def test_batch_ingest(self, processor):
        """Test batch ingestion"""
        files = []
        try:
            # Create multiple temp files
            for i in range(3):
                with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
                    f.write(f"Document {i}")
                    files.append(Path(f.name))

            results = await processor.ingest_batch(files)

            assert len(results) == 3
            assert all(r["document_id"] for r in results)
            assert all(r["file_type"] == "txt" for r in results)

        finally:
            for file in files:
                if file.exists():
                    file.unlink()

    @pytest.mark.asyncio
    async def test_validate_file_only(self, temp_txt_file, processor):
        """Test file validation without extraction"""
        result = await processor.validate_file_only(temp_txt_file)

        assert result["is_valid"] is True
        assert result["file_name"] == temp_txt_file.name
        assert result["file_type"] == "txt"
        assert result["error"] is None

    @pytest.mark.asyncio
    async def test_validate_invalid_file(self, processor):
        """Test validation of invalid file"""
        fake_path = Path("/nonexistent/file.txt")
        result = await processor.validate_file_only(fake_path)

        assert result["is_valid"] is False
        assert result["error"] is not None


# ============= Integration Tests =============

@pytest.mark.integration
class TestIngestionIntegration:
    """Integration tests for ingestion pipeline"""

    @pytest.mark.asyncio
    async def test_full_ingestion_workflow(self):
        """Test complete ingestion workflow"""
        processor = DocumentIngestionProcessor()

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            content = "Integration test document.\nWith multiple lines.\nFor workflow testing."
            f.write(content)
            path = Path(f.name)

        try:
            # 1. Validate file
            is_valid, error = FileValidator.validate_file(path)
            assert is_valid is True

            # 2. Ingest document
            result = await processor.ingest_document(path)
            assert result["document_id"] is not None
            assert len(result["content"]) > 0

            # 3. Verify result structure
            assert all(key in result for key in [
                "document_id",
                "file_name",
                "file_type",
                "content",
                "content_length",
                "metadata",
                "ingestion_timestamp",
            ])

        finally:
            if path.exists():
                path.unlink()
