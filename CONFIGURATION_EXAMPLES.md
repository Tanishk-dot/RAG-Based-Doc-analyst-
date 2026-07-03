"""
Configuration System Examples
Practical examples of using the RAG configuration management system
"""

# ============================================================================
# Example 1: Basic Application Setup
# ============================================================================

"""
File: main.py
Shows how to initialize configuration and logging at application startup
"""

from app.config import initialize_config, get_config_loader
from app.constants import APP_NAME, APP_VERSION

# Initialize configuration (happens automatically in main.py)
config_loader = initialize_config()
settings = config_loader.settings
logger = config_loader.logger

logger.info(f"Starting {APP_NAME} v{APP_VERSION}")
logger.info(f"Environment: {settings.environment}")
logger.info(f"Debug: {settings.debug}")


# ============================================================================
# Example 2: Using Configuration in Services
# ============================================================================

"""
File: app/services/example_service.py
Shows how to use configuration and logging in service classes
"""

from app.config import LoggerMixin, get_settings
from app.config.exceptions import ValidationError

class ExampleService(LoggerMixin):
    """Example service using configuration"""

    def __init__(self):
        self.settings = get_settings()
        self.logger.info(f"ExampleService initialized in {self.settings.environment} environment")

    async def process_data(self, data: str) -> dict:
        """Process data with configuration and error handling"""
        try:
            # Validate input
            if not data or len(data) < self.settings.chunk_size:
                raise ValidationError(
                    f"Data must be at least {self.settings.chunk_size} characters",
                    details={"data_length": len(data)}
                )

            self.logger.debug(f"Processing {len(data)} characters of data")

            # Use configuration in processing
            batch_size = self.settings.batch_size
            top_k = self.settings.top_k_retrieval

            self.logger.info(f"Using batch_size={batch_size}, top_k={top_k}")

            # Return result
            return {"status": "success", "processed_length": len(data)}

        except ValidationError as e:
            self.logger.warning(f"Validation error: {e}")
            raise

        except Exception as e:
            self.logger.error(f"Unexpected error: {e}", exc_info=True)
            raise


# ============================================================================
# Example 3: Using Exceptions in API Routes
# ============================================================================

"""
File: app/api/example_routes.py
Shows how to handle exceptions in FastAPI routes
"""

from fastapi import APIRouter
from app.config import get_logger
from app.config.exceptions import (
    ValidationError,
    ResourceNotFoundError,
    RAGException,
)

router = APIRouter(prefix="/example", tags=["example"])
logger = get_logger(__name__)


@router.get("/data/{item_id}")
async def get_data(item_id: str):
    """Get data with error handling"""
    try:
        logger.debug(f"Retrieving data for item_id: {item_id}")

        # Validate input
        if not item_id:
            raise ValidationError("item_id cannot be empty")

        # Check if item exists
        if item_id not in ["1", "2", "3"]:
            raise ResourceNotFoundError(
                f"Item {item_id} not found",
                details={"item_id": item_id}
            )

        logger.info(f"Successfully retrieved item {item_id}")
        return {"item_id": item_id, "data": "example data"}

    except ValidationError as e:
        logger.warning(f"Validation failed: {e}")
        return {"error": e.to_dict()}, e.status_code

    except ResourceNotFoundError as e:
        logger.warning(f"Resource not found: {e}")
        return {"error": e.to_dict()}, e.status_code

    except RAGException as e:
        logger.error(f"RAG exception: {e}")
        return {"error": e.to_dict()}, e.status_code

    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return {"error": "Internal server error"}, 500


# ============================================================================
# Example 4: Testing with Configuration
# ============================================================================

"""
File: tests/unit/test_example.py
Shows how to use configuration in tests
"""

import pytest
from unittest.mock import AsyncMock
from app.config import get_settings, get_logger
from app.config.exceptions import ValidationError


@pytest.fixture
def test_service_config():
    """Fixture providing test configuration"""
    settings = get_settings()
    return {
        "batch_size": settings.batch_size,
        "chunk_size": settings.chunk_size,
        "top_k": settings.top_k_retrieval,
    }


def test_service_with_config(test_service_config):
    """Test service with configuration"""
    logger = get_logger(__name__)
    logger.info(f"Test config: {test_service_config}")
    
    assert test_service_config["batch_size"] > 0
    assert test_service_config["chunk_size"] > 0
    assert test_service_config["top_k"] > 0


@pytest.mark.asyncio
async def test_validation_error():
    """Test validation error handling"""
    logger = get_logger(__name__)
    
    with pytest.raises(ValidationError) as exc_info:
        raise ValidationError("Test validation error", details={"field": "test"})
    
    error = exc_info.value
    assert error.status_code == 400
    logger.info(f"Caught validation error: {error}")


# ============================================================================
# Example 5: Environment-Specific Configuration
# ============================================================================

"""
Shows how to use environment-specific settings
"""

from app.config import get_settings

settings = get_settings()

# Development mode
if settings.is_development():
    # Development-only setup
    DEBUG = True
    CACHE_ENABLED = False
    logger.info("Running in development mode")

# Production mode
elif settings.is_production():
    # Production-only setup
    DEBUG = False
    CACHE_ENABLED = True
    # Production configuration
    logger.info("Running in production mode")
    
    # Ensure critical settings are configured
    assert settings.llm_api_key, "LLM API key required in production"
    assert not settings.debug, "Debug mode must be disabled in production"

# Staging mode
else:
    # Staging-specific setup
    logger.info("Running in staging mode")


# ============================================================================
# Example 6: Configuration Validation
# ============================================================================

"""
Shows how to validate configuration
"""

from app.config import initialize_config
from app.config.validator import ConfigValidator, validate_config
from app.config.exceptions import ConfigurationError

try:
    # Initialize and validate configuration
    config_loader = initialize_config()
    settings = config_loader.settings
    
    # Run validation
    validate_config(settings)
    logger.info("Configuration validation passed")
    
    # Or validate specific areas
    is_valid, errors = ConfigValidator.validate_paths(settings)
    if not is_valid:
        logger.error(f"Path validation errors: {errors}")

except ConfigurationError as e:
    logger.error(f"Configuration error: {e.to_dict()}")
    raise


# ============================================================================
# Example 7: Custom Configuration Access
# ============================================================================

"""
Shows different ways to access configuration
"""

from app.config import get_config_loader

loader = get_config_loader()

# Method 1: Direct settings access
api_port = loader.settings.api_port

# Method 2: Using get_setting method
api_port = loader.get_setting("api_port", default=8000)

# Method 3: Getting environment-specific config
env_config = loader.get_env_specific_config()
print(f"Environment config: {env_config}")

# Method 4: Safe dump (masks sensitive data)
safe_settings = loader.settings.model_dump_safe()
logger.debug(f"Settings: {safe_settings}")


# ============================================================================
# Example 8: Error Handling Best Practices
# ============================================================================

"""
Shows error handling best practices
"""

from app.config import get_logger
from app.config.exceptions import (
    RAGException,
    ErrorCode,
    DatabaseError,
    RetrievalError,
    IngestionError,
)

logger = get_logger(__name__)

class DataProcessor:
    """Example class showing error handling best practices"""

    def process(self, data: dict) -> dict:
        """Process data with comprehensive error handling"""
        try:
            # Validate input
            if not data:
                raise ValueError("Data cannot be empty")

            # Simulate processing
            result = self._do_processing(data)
            return result

        except ValueError as e:
            # Convert to domain exception
            logger.warning(f"Invalid input: {e}")
            raise RetrievalError(f"Failed to process data: {e}")

        except RuntimeError as e:
            # Database error
            logger.error(f"Database error: {e}")
            raise DatabaseError(f"Database operation failed: {e}")

        except Exception as e:
            # Catch-all for unexpected errors
            logger.error(f"Unexpected error: {e}", exc_info=True)
            raise RAGException(
                "An unexpected error occurred",
                error_code=ErrorCode.INTERNAL_ERROR,
                details={"original_error": str(e)}
            )

    def _do_processing(self, data: dict) -> dict:
        """Internal processing method"""
        return {"processed": True, "data": data}


# ============================================================================
# Example 9: Logging Usage Patterns
# ============================================================================

"""
Shows logging patterns and best practices
"""

from app.config import LoggerMixin

class ExampleClass(LoggerMixin):
    """Class using LoggerMixin for automatic logger access"""

    def __init__(self):
        self.logger.info("ExampleClass initialized")

    def method_with_logging(self, param: str):
        """Method showing logging patterns"""
        
        # Debug - detailed information
        self.logger.debug(f"Processing parameter: {param}")
        
        # Info - general information
        self.logger.info(f"Starting processing for: {param}")
        
        # Warning - potential issues
        if len(param) > 1000:
            self.logger.warning(f"Large parameter detected: {len(param)} chars")
        
        # Error - something went wrong
        try:
            result = int(param)
        except ValueError as e:
            self.logger.error(f"Failed to convert parameter: {e}")
            raise
        
        self.logger.info(f"Successfully processed: {param}")
        return result


# ============================================================================
# Example 10: Initialization in Tests
# ============================================================================

"""
File: tests/conftest.py
Shows test configuration initialization
"""

import pytest
from app.config import initialize_config, get_settings, get_logger

@pytest.fixture(scope="session", autouse=True)
def setup_config():
    """Setup configuration once per test session"""
    config_loader = initialize_config()
    logger = get_logger("test")
    logger.info("Test configuration initialized")
    yield
    logger.info("Test configuration cleanup")


@pytest.fixture
def settings_fixture():
    """Fixture providing settings"""
    return get_settings()


def test_with_settings(settings_fixture):
    """Test using settings fixture"""
    logger = get_logger(__name__)
    logger.info(f"Testing with environment: {settings_fixture.environment}")
    assert settings_fixture is not None
