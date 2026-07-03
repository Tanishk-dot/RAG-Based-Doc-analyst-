"""Text extractors for different document formats"""

import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Dict, List, Any, Optional
from io import BytesIO

from app.config.exceptions import DocumentProcessingError
from app.ingestion.validators import FileType

logger = logging.getLogger(__name__)


class ExtractedContent:
    """Container for extracted content with metadata"""

    def __init__(
        self,
        text: str,
        file_type: FileType,
        file_name: str,
        page_count: Optional[int] = None,
        pages: Optional[List[Dict[str, Any]]] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ):
        self.text = text
        self.file_type = file_type
        self.file_name = file_name
        self.page_count = page_count
        self.pages = pages or []  # List of {page_num, text, ...}
        self.metadata = metadata or {}

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "text": self.text,
            "file_type": self.file_type.value,
            "file_name": self.file_name,
            "page_count": self.page_count,
            "pages": self.pages,
            "metadata": self.metadata,
        }


class BaseExtractor(ABC):
    """Abstract base class for document extractors"""

    @abstractmethod
    async def extract(self, file_path: Path) -> ExtractedContent:
        """
        Extract content from document

        Args:
            file_path: Path to the document

        Returns:
            ExtractedContent with text and metadata
        """
        pass

    @staticmethod
    def _clean_text(text: str) -> str:
        """Clean extracted text"""
        # Remove extra whitespace
        text = " ".join(text.split())
        # Remove null characters
        text = text.replace("\x00", "")
        return text.strip()


class PDFExtractor(BaseExtractor):
    """Extract text from PDF files with page number preservation"""

    async def extract(self, file_path: Path) -> ExtractedContent:
        """Extract content from PDF file"""
        try:
            import PyPDF2
        except ImportError:
            raise DocumentProcessingError(
                "PyPDF2 not installed. Install with: pip install PyPDF2",
                details={"file": str(file_path)},
            )

        try:
            logger.debug(f"Extracting PDF: {file_path}")

            pages_content = []
            all_text_parts = []

            with open(file_path, "rb") as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                page_count = len(pdf_reader.pages)

                for page_num, page in enumerate(pdf_reader.pages, start=1):
                    try:
                        text = page.extract_text()
                        if text:
                            text = self._clean_text(text)
                            all_text_parts.append(text)

                            pages_content.append({
                                "page_number": page_num,
                                "text": text,
                                "length": len(text),
                            })
                        else:
                            logger.warning(f"No text extracted from page {page_num}")
                            pages_content.append({
                                "page_number": page_num,
                                "text": "",
                                "length": 0,
                            })
                    except Exception as e:
                        logger.error(f"Error extracting page {page_num}: {e}")
                        pages_content.append({
                            "page_number": page_num,
                            "text": "",
                            "length": 0,
                            "error": str(e),
                        })

            combined_text = "\n\n".join(all_text_parts)

            # Extract PDF metadata
            pdf_metadata = {}
            try:
                if pdf_reader.metadata:
                    pdf_metadata = {
                        key.lstrip("/"): value
                        for key, value in pdf_reader.metadata.items()
                    }
            except Exception as e:
                logger.debug(f"Error extracting PDF metadata: {e}")

            logger.info(f"Successfully extracted PDF: {page_count} pages, {len(combined_text)} characters")

            return ExtractedContent(
                text=combined_text,
                file_type=FileType.PDF,
                file_name=file_path.name,
                page_count=page_count,
                pages=pages_content,
                metadata={
                    "format": "PDF",
                    "page_count": page_count,
                    "pdf_metadata": pdf_metadata,
                },
            )

        except Exception as e:
            logger.error(f"Error extracting PDF: {e}")
            raise DocumentProcessingError(
                f"Failed to extract PDF: {str(e)}",
                details={"file": str(file_path), "error": str(e)},
            )


class DOCXExtractor(BaseExtractor):
    """Extract text from DOCX files"""

    async def extract(self, file_path: Path) -> ExtractedContent:
        """Extract content from DOCX file"""
        try:
            from docx import Document
            from docx.oxml.text.paragraph import CT_P
            from docx.oxml.shared import OxmlElement
        except ImportError:
            raise DocumentProcessingError(
                "python-docx not installed. Install with: pip install python-docx",
                details={"file": str(file_path)},
            )

        try:
            logger.debug(f"Extracting DOCX: {file_path}")

            doc = Document(file_path)

            # Extract paragraphs
            text_parts = []
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(self._clean_text(paragraph.text))

            combined_text = "\n\n".join(text_parts)

            # Extract metadata
            metadata = {
                "format": "DOCX",
                "paragraph_count": len(doc.paragraphs),
            }

            # Try to extract document properties
            try:
                core_props = doc.core_properties
                if core_props:
                    metadata["document_properties"] = {
                        "title": core_props.title,
                        "subject": core_props.subject,
                        "author": core_props.author,
                        "keywords": core_props.keywords,
                        "comments": core_props.comments,
                        "created": str(core_props.created) if core_props.created else None,
                        "modified": str(core_props.modified) if core_props.modified else None,
                    }
            except Exception as e:
                logger.debug(f"Error extracting DOCX properties: {e}")

            logger.info(f"Successfully extracted DOCX: {len(doc.paragraphs)} paragraphs, {len(combined_text)} characters")

            return ExtractedContent(
                text=combined_text,
                file_type=FileType.DOCX,
                file_name=file_path.name,
                page_count=None,
                pages=[],
                metadata=metadata,
            )

        except Exception as e:
            logger.error(f"Error extracting DOCX: {e}")
            raise DocumentProcessingError(
                f"Failed to extract DOCX: {str(e)}",
                details={"file": str(file_path), "error": str(e)},
            )


class TXTExtractor(BaseExtractor):
    """Extract text from TXT files"""

    async def extract(self, file_path: Path) -> ExtractedContent:
        """Extract content from TXT file"""
        try:
            logger.debug(f"Extracting TXT: {file_path}")

            # Try different encodings
            encodings = ["utf-8", "latin-1", "cp1252"]
            text = None

            for encoding in encodings:
                try:
                    with open(file_path, "r", encoding=encoding) as f:
                        text = f.read()
                    break
                except UnicodeDecodeError:
                    continue

            if text is None:
                raise DocumentProcessingError(
                    "Could not decode TXT file with any supported encoding",
                    details={"file": str(file_path)},
                )

            text = self._clean_text(text)
            file_size = file_path.stat().st_size

            metadata = {
                "format": "TXT",
                "file_size_bytes": file_size,
                "encoding": "utf-8",  # Normalized to UTF-8
            }

            logger.info(f"Successfully extracted TXT: {len(text)} characters")

            return ExtractedContent(
                text=text,
                file_type=FileType.TXT,
                file_name=file_path.name,
                page_count=None,
                pages=[],
                metadata=metadata,
            )

        except DocumentProcessingError:
            raise
        except Exception as e:
            logger.error(f"Error extracting TXT: {e}")
            raise DocumentProcessingError(
                f"Failed to extract TXT: {str(e)}",
                details={"file": str(file_path), "error": str(e)},
            )


class ExtractorFactory:
    """Factory for creating appropriate extractors"""

    _extractors = {
        FileType.PDF: PDFExtractor,
        FileType.DOCX: DOCXExtractor,
        FileType.TXT: TXTExtractor,
    }

    @classmethod
    def get_extractor(cls, file_type: FileType) -> BaseExtractor:
        """
        Get extractor for file type

        Args:
            file_type: Type of file

        Returns:
            Appropriate extractor instance
        """
        extractor_class = cls._extractors.get(file_type)
        if extractor_class is None:
            raise DocumentProcessingError(
                f"No extractor available for file type: {file_type}",
                details={"file_type": file_type.value},
            )
        return extractor_class()

    @classmethod
    def get_extractor_for_file(cls, file_path: Path) -> BaseExtractor:
        """
        Get extractor for file

        Args:
            file_path: Path to file

        Returns:
            Appropriate extractor instance
        """
        from app.ingestion.validators import FileValidator

        file_type = FileValidator.get_file_type(file_path)
        if file_type is None:
            raise DocumentProcessingError(
                f"Unsupported file type: {file_path.suffix}",
                details={"file": str(file_path)},
            )
        return cls.get_extractor(file_type)
