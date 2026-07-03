"""File validation for document ingestion"""

import logging
from pathlib import Path
from typing import Tuple, Optional
from enum import Enum

from app.config.exceptions import ValidationError, ErrorCode
from app.constants import MAX_DOCUMENT_SIZE_MB

logger = logging.getLogger(__name__)


class FileType(str, Enum):
    """Supported file types"""
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"


class FileValidator:
    """Validator for document files"""

    # Supported file types
    SUPPORTED_TYPES = {FileType.PDF, FileType.DOCX, FileType.TXT}

    # MIME types for each file type
    MIME_TYPES = {
        FileType.PDF: ["application/pdf"],
        FileType.DOCX: [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/msword",
        ],
        FileType.TXT: ["text/plain"],
    }

    # File extensions
    EXTENSIONS = {
        FileType.PDF: [".pdf"],
        FileType.DOCX: [".docx", ".doc"],
        FileType.TXT: [".txt"],
    }

    # Max file sizes (in MB)
    MAX_FILE_SIZES = {
        FileType.PDF: 50,
        FileType.DOCX: 25,
        FileType.TXT: 10,
    }

    @classmethod
    def validate_file(
        cls,
        file_path: Path,
        content: Optional[bytes] = None,
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate a file for ingestion

        Args:
            file_path: Path to the file
            content: Optional file content for additional validation

        Returns:
            Tuple of (is_valid, error_message)
        """
        errors = []

        # Check file exists
        if not file_path.exists():
            errors.append(f"File does not exist: {file_path}")
            return False, "\n".join(errors)

        # Check file extension
        file_type = cls.get_file_type(file_path)
        if file_type is None:
            errors.append(
                f"Unsupported file type: {file_path.suffix}. "
                f"Supported types: {', '.join(ext for exts in cls.EXTENSIONS.values() for ext in exts)}"
            )
            return False, "\n".join(errors)

        # Check file size
        file_size_mb = file_path.stat().st_size / (1024 * 1024)
        max_size = cls.MAX_FILE_SIZES[file_type]
        if file_size_mb > max_size:
            errors.append(
                f"File size ({file_size_mb:.2f} MB) exceeds maximum ({max_size} MB)"
            )

        # Validate file content if provided
        if content:
            content_valid, content_error = cls._validate_file_content(file_type, content)
            if not content_valid:
                errors.append(content_error or "File content validation failed")

        if errors:
            return False, "\n".join(errors)

        logger.debug(f"File validation passed: {file_path}")
        return True, None

    @classmethod
    def get_file_type(cls, file_path: Path) -> Optional[FileType]:
        """
        Get file type from file path

        Args:
            file_path: Path to the file

        Returns:
            FileType if supported, None otherwise
        """
        suffix = file_path.suffix.lower()

        for file_type, extensions in cls.EXTENSIONS.items():
            if suffix in extensions:
                return file_type

        return None

    @classmethod
    def _validate_file_content(cls, file_type: FileType, content: bytes) -> Tuple[bool, Optional[str]]:
        """
        Validate file content

        Args:
            file_type: Type of file
            content: File content bytes

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            if file_type == FileType.PDF:
                return cls._validate_pdf_content(content)
            elif file_type == FileType.DOCX:
                return cls._validate_docx_content(content)
            elif file_type == FileType.TXT:
                return cls._validate_txt_content(content)
            else:
                return False, f"Unknown file type: {file_type}"
        except Exception as e:
            logger.debug(f"Error validating file content: {e}")
            return False, f"File content validation failed: {str(e)}"

    @staticmethod
    def _validate_pdf_content(content: bytes) -> Tuple[bool, Optional[str]]:
        """Validate PDF file content"""
        if not content.startswith(b"%PDF"):
            return False, "Invalid PDF file: Missing PDF header"
        return True, None

    @staticmethod
    def _validate_docx_content(content: bytes) -> Tuple[bool, Optional[str]]:
        """Validate DOCX file content"""
        # DOCX is a ZIP file
        if not content.startswith(b"PK"):
            return False, "Invalid DOCX file: Not a valid ZIP file"
        return True, None

    @staticmethod
    def _validate_txt_content(content: bytes) -> Tuple[bool, Optional[str]]:
        """Validate TXT file content"""
        try:
            # Try to decode as text
            content.decode("utf-8")
            return True, None
        except UnicodeDecodeError:
            # Try other encodings
            try:
                content.decode("latin-1")
                return True, None
            except UnicodeDecodeError:
                return False, "Invalid TXT file: Cannot decode as text"

    @classmethod
    def validate_filename(cls, filename: str) -> bool:
        """
        Validate filename format

        Args:
            filename: Filename to validate

        Returns:
            True if valid
        """
        if not filename:
            return False

        # Check length
        if len(filename) > 255:
            return False

        # Check for invalid characters
        invalid_chars = {"<", ">", ":", '"', "/", "\\", "|", "?", "*"}
        if any(char in filename for char in invalid_chars):
            return False

        # Check extension
        path = Path(filename)
        return cls.get_file_type(path) is not None
