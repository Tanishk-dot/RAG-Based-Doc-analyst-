"""Exception handling for the RAG application"""

from typing import Any, Dict, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ErrorCode(str, Enum):
    """Standard error codes for the application"""

    # Configuration errors
    CONFIG_INVALID = "CONFIG_INVALID"
    CONFIG_MISSING = "CONFIG_MISSING"

    # Validation errors
    VALIDATION_ERROR = "VALIDATION_ERROR"
    INVALID_INPUT = "INVALID_INPUT"
    INVALID_QUERY = "INVALID_QUERY"

    # Resource errors
    RESOURCE_NOT_FOUND = "RESOURCE_NOT_FOUND"
    RESOURCE_ALREADY_EXISTS = "RESOURCE_ALREADY_EXISTS"

    # Database errors
    DATABASE_ERROR = "DATABASE_ERROR"
    DATABASE_CONNECTION_ERROR = "DATABASE_CONNECTION_ERROR"

    # Retrieval errors
    RETRIEVAL_FAILED = "RETRIEVAL_FAILED"
    NO_RESULTS = "NO_RESULTS"

    # Ingestion errors
    INGESTION_FAILED = "INGESTION_FAILED"
    DOCUMENT_PROCESSING_ERROR = "DOCUMENT_PROCESSING_ERROR"

    # LLM errors
    LLM_ERROR = "LLM_ERROR"
    LLM_RATE_LIMIT = "LLM_RATE_LIMIT"
    LLM_TIMEOUT = "LLM_TIMEOUT"

    # System errors
    INTERNAL_ERROR = "INTERNAL_ERROR"
    TIMEOUT_ERROR = "TIMEOUT_ERROR"
    SERVICE_UNAVAILABLE = "SERVICE_UNAVAILABLE"

    # Authentication/Authorization errors
    UNAUTHORIZED = "UNAUTHORIZED"
    FORBIDDEN = "FORBIDDEN"


class RAGException(Exception):
    """Base exception for RAG application"""

    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.INTERNAL_ERROR,
        status_code: int = 500,
        details: Optional[Dict[str, Any]] = None,
    ):
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """Convert exception to dictionary"""
        return {
            "error": self.error_code,
            "message": self.message,
            "details": self.details,
        }

    def __str__(self) -> str:
        return f"[{self.error_code}] {self.message}"


class ConfigurationError(RAGException):
    """Configuration related error"""

    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.CONFIG_INVALID,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, error_code, 500, details)


class ValidationError(RAGException):
    """Input validation error"""

    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.VALIDATION_ERROR,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, error_code, 400, details)


class InvalidInputError(RAGException):
    """Invalid input error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.INVALID_INPUT, 400, details)


class ResourceNotFoundError(RAGException):
    """Resource not found error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.RESOURCE_NOT_FOUND, 404, details)


class ResourceAlreadyExistsError(RAGException):
    """Resource already exists error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.RESOURCE_ALREADY_EXISTS, 409, details)


class DatabaseError(RAGException):
    """Database operation error"""

    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.DATABASE_ERROR,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, error_code, 500, details)


class DatabaseConnectionError(DatabaseError):
    """Database connection error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.DATABASE_CONNECTION_ERROR, details)


class RetrievalError(RAGException):
    """Retrieval operation error"""

    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.RETRIEVAL_FAILED,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, error_code, 500, details)


class NoResultsError(RetrievalError):
    """No results found error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.NO_RESULTS, details)


class IngestionError(RAGException):
    """Document ingestion error"""

    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.INGESTION_FAILED,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, error_code, 500, details)


class DocumentProcessingError(IngestionError):
    """Document processing error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.DOCUMENT_PROCESSING_ERROR, details)


class LLMError(RAGException):
    """LLM operation error"""

    def __init__(
        self,
        message: str,
        error_code: ErrorCode = ErrorCode.LLM_ERROR,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, error_code, 500, details)


class LLMRateLimitError(LLMError):
    """LLM rate limit error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.LLM_RATE_LIMIT, details)


class LLMTimeoutError(LLMError):
    """LLM timeout error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.LLM_TIMEOUT, details)


class TimeoutError(RAGException):
    """Operation timeout error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.TIMEOUT_ERROR, 408, details)


class ServiceUnavailableError(RAGException):
    """Service unavailable error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.SERVICE_UNAVAILABLE, 503, details)


class UnauthorizedError(RAGException):
    """Unauthorized error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.UNAUTHORIZED, 401, details)


class ForbiddenError(RAGException):
    """Forbidden error"""

    def __init__(
        self,
        message: str,
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message, ErrorCode.FORBIDDEN, 403, details)


def handle_exception(exc: Exception) -> Dict[str, Any]:
    """
    Handle exception and return error response

    Args:
        exc: Exception to handle

    Returns:
        Error response dictionary
    """
    if isinstance(exc, RAGException):
        logger.warning(f"Application exception: {exc}")
        return exc.to_dict()
    else:
        logger.error(f"Unexpected exception: {exc}", exc_info=True)
        return {
            "error": ErrorCode.INTERNAL_ERROR,
            "message": "An unexpected error occurred",
            "details": {},
        }
