"""Configuration module - Settings and environment management"""

from app.config.settings import Settings, settings, load_settings
from app.config.exceptions import (
    RAGException,
    ErrorCode,
    ConfigurationError,
    ValidationError,
    InvalidInputError,
    ResourceNotFoundError,
    ResourceAlreadyExistsError,
    DatabaseError,
    DatabaseConnectionError,
    RetrievalError,
    NoResultsError,
    IngestionError,
    DocumentProcessingError,
    LLMError,
    LLMRateLimitError,
    LLMTimeoutError,
    TimeoutError,
    ServiceUnavailableError,
    UnauthorizedError,
    ForbiddenError,
    handle_exception,
)
from app.config.logging_config import (
    setup_logging,
    get_logger,
    LoggerMixin,
    configure_exception_logging,
)
from app.config.loader import (
    ConfigLoader,
    get_config_loader,
    initialize_config,
    get_settings,
    get_logger as get_logger_from_loader,
)
from app.config.validator import (
    ConfigValidator,
    validate_config,
)

__all__ = [
    # Settings
    "Settings",
    "settings",
    "load_settings",
    # Exceptions
    "RAGException",
    "ErrorCode",
    "ConfigurationError",
    "ValidationError",
    "InvalidInputError",
    "ResourceNotFoundError",
    "ResourceAlreadyExistsError",
    "DatabaseError",
    "DatabaseConnectionError",
    "RetrievalError",
    "NoResultsError",
    "IngestionError",
    "DocumentProcessingError",
    "LLMError",
    "LLMRateLimitError",
    "LLMTimeoutError",
    "TimeoutError",
    "ServiceUnavailableError",
    "UnauthorizedError",
    "ForbiddenError",
    "handle_exception",
    # Logging
    "setup_logging",
    "get_logger",
    "LoggerMixin",
    "configure_exception_logging",
    # Config Loader
    "ConfigLoader",
    "get_config_loader",
    "initialize_config",
    "get_settings",
    "get_logger_from_loader",
    # Validator
    "ConfigValidator",
    "validate_config",
]

