"""
CONFIGURATION_GUIDE.md
Configuration Management System - Complete Guide
"""

# Configuration Management System

## Overview

The RAG application includes a comprehensive configuration management system that handles:

- **Environment Variables**: Load and validate settings from `.env` files
- **Pydantic Settings**: Type-safe configuration with validation
- **Logging**: Centralized logging configuration
- **Exception Handling**: Custom exceptions with error codes
- **Configuration Validation**: Comprehensive validation of all settings
- **Config Loader**: Singleton pattern for global configuration management

## Architecture

```
Configuration System Architecture:

┌─────────────────────────────────────────────────────────┐
│                  Application Entry (main.py)            │
└────────────────────────┬────────────────────────────────┘
                         │
                    initialize_config()
                         │
        ┌────────────────┼────────────────┐
        │                │                │
   ┌────▼────┐    ┌─────▼──────┐  ┌─────▼─────┐
   │Settings │    │   Logging  │  │ Validator │
   │(Pydantic)   │  (Setup)    │  │(Validate) │
   └────┬────┘    └─────┬──────┘  └─────┬─────┘
        │                │                │
        └────────────────┼────────────────┘
                         │
                 ┌───────▼────────┐
                 │ ConfigLoader   │
                 │  (Singleton)   │
                 └────────────────┘
```

## Components

### 1. Settings (app/config/settings.py)

Pydantic-based settings with validation:

```python
from app.config import Settings, get_settings

# Get settings
settings = get_settings()

# Access settings
api_host = settings.api_host
api_port = settings.api_port
debug = settings.debug

# Check environment
if settings.is_production():
    # Production-only logic
    pass

# Create directories
settings.create_directories()

# Get safe dump (masks sensitive data)
safe_settings = settings.model_dump_safe()
```

**Key Features:**
- Field validation with constraints (e.g., port range, float ranges)
- Cross-field validation (e.g., chunk_overlap < chunk_size)
- Environment-specific validation
- Auto-create required directories
- Mask sensitive data in logs

### 2. Logging Configuration (app/config/logging_config.py)

Centralized logging setup:

```python
from app.config import setup_logging, get_logger

# Setup logging (called by ConfigLoader)
logger = setup_logging(
    log_level="INFO",
    log_dir="./logs",
    console_output=True
)

# Get logger in any module
logger = get_logger(__name__)
logger.info("Application started")
logger.error("An error occurred", exc_info=True)

# Use LoggerMixin in classes
from app.config import LoggerMixin

class MyService(LoggerMixin):
    def __init__(self):
        self.logger.info("Service initialized")
```

**Logging Features:**
- Rotating file handlers (10MB max, 5 backups)
- Separate error log file
- Console and file output
- Module-specific loggers
- Detailed and simple format options
- Uncaught exception logging

### 3. Exception Handling (app/config/exceptions.py)

Comprehensive exception hierarchy with error codes:

```python
from app.config import (
    RAGException,
    ErrorCode,
    ValidationError,
    ResourceNotFoundError,
    DatabaseError,
    RetrievalError,
    IngestionError,
    LLMError,
)

# Raise exceptions
try:
    if not query:
        raise ValidationError(
            "Query cannot be empty",
            details={"field": "query"}
        )
    
    if document_id not in db:
        raise ResourceNotFoundError(
            f"Document {document_id} not found"
        )

except RAGException as e:
    logger.warning(f"Expected error: {e}")
    return JSONResponse(
        status_code=e.status_code,
        content=e.to_dict()
    )
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise
```

**Error Codes:**
```
CONFIG_INVALID              - Invalid configuration
VALIDATION_ERROR            - Input validation failed
INVALID_INPUT               - Invalid input data
RESOURCE_NOT_FOUND          - Resource not found (404)
RESOURCE_ALREADY_EXISTS     - Resource exists (409)
DATABASE_ERROR              - Database operation failed
RETRIEVAL_FAILED            - Document retrieval failed
INGESTION_FAILED            - Document ingestion failed
LLM_ERROR                   - LLM operation failed
TIMEOUT_ERROR               - Operation timeout (408)
SERVICE_UNAVAILABLE         - Service unavailable (503)
```

### 4. Configuration Loader (app/config/loader.py)

Singleton pattern for global configuration:

```python
from app.config import (
    initialize_config,
    get_config_loader,
    get_settings,
    get_logger,
)

# Initialize at application startup
config_loader = initialize_config()

# Get singleton instance
loader = get_config_loader()

# Access settings and logger
settings = loader.settings
logger = loader.logger

# Validate configuration
loader.validate()

# Get specific setting
api_port = loader.get_setting("api_port", default=8000)

# Get environment-specific config
env_config = loader.get_env_specific_config()

# Reload (useful for testing)
loader.reload()
```

### 5. Configuration Validator (app/config/validator.py)

Comprehensive validation of settings:

```python
from app.config.validator import ConfigValidator, validate_config
from app.config import get_settings

settings = get_settings()

# Validate all settings
ConfigValidator.validate_all(settings)

# Or validate specific category
is_valid, errors = ConfigValidator.validate_paths(settings)
is_valid, errors = ConfigValidator.validate_network_settings(settings)
is_valid, errors = ConfigValidator.validate_resource_limits(settings)
is_valid, errors = ConfigValidator.validate_llm_settings(settings)
is_valid, errors = ConfigValidator.validate_production_settings(settings)
is_valid, errors = ConfigValidator.validate_similarity_settings(settings)

# Validate and raise on error
validate_config(settings)
```

## Environment Variables

### Configuration File (.env)

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=False
ENVIRONMENT=development

# LLM Configuration
LLM_API_KEY=your_key_here
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=2000

# Vector Store Configuration
VECTOR_DB_PATH=./data/chroma
VECTOR_DB_EMBEDDING_MODEL=all-MiniLM-L6-v2

# BM25 Configuration
BM25_INDEX_PATH=./data/bm25_index

# Application Configuration
LOG_LEVEL=INFO
LOG_DIR=./logs
BATCH_SIZE=32
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# RAG Configuration
TOP_K_RETRIEVAL=5
SIMILARITY_THRESHOLD=0.5
RERANK_ENABLED=True
RERANK_TOP_K=3

# Timeout Configuration
REQUEST_TIMEOUT=30
INGESTION_TIMEOUT=300

# Performance Configuration
MAX_CONCURRENT_REQUESTS=100
CACHE_ENABLED=True
CACHE_TTL_SECONDS=3600
```

### Environment Setup

```bash
# Development
ENVIRONMENT=development
DEBUG=True
LOG_LEVEL=DEBUG

# Staging
ENVIRONMENT=staging
DEBUG=False
LOG_LEVEL=INFO

# Production
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=WARNING
LLM_API_KEY=<your_production_key>
```

## Usage Examples

### Example 1: Basic Setup

```python
# main.py
from app.config import initialize_config, get_config_loader

# Initialize configuration
config_loader = initialize_config()

# Get logger
logger = config_loader.logger
logger.info("Application started")

# Get settings
settings = config_loader.settings
print(f"Running in {settings.environment} mode")
```

### Example 2: Using Configuration in Services

```python
# app/services/rag_service.py
from app.config import LoggerMixin, get_settings
from app.config.exceptions import ValidationError

class RAGService(LoggerMixin):
    def __init__(self):
        self.settings = get_settings()
        self.logger.info("RAGService initialized")

    async def process_query(self, query: str):
        if not query or len(query) < 3:
            raise ValidationError(
                "Query must be at least 3 characters",
                details={"query": query}
            )
        
        self.logger.info(f"Processing query: {query}")
        # Process query...
```

### Example 3: Exception Handling in API

```python
# app/api/routes.py
from fastapi import APIRouter
from app.config import RAGException, ValidationError
from app.config import get_logger

router = APIRouter()
logger = get_logger(__name__)

@router.post("/query")
async def execute_query(query: str):
    try:
        if not query:
            raise ValidationError(
                "Query cannot be empty",
                details={"field": "query"}
            )
        
        # Process query...
        return {"result": "success"}
    
    except ValidationError as e:
        logger.warning(f"Validation error: {e}")
        return {"error": e.to_dict()}, e.status_code
    
    except RAGException as e:
        logger.error(f"RAG error: {e}")
        return {"error": e.to_dict()}, e.status_code
    
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        return {"error": "Internal server error"}, 500
```

### Example 4: Configuration Validation

```python
# app/config/validator.py usage
from app.config import get_settings
from app.config.validator import validate_config

settings = get_settings()

try:
    validate_config(settings)
    logger.info("Configuration is valid")
except ConfigurationError as e:
    logger.error(f"Configuration error: {e}")
    raise
```

## Testing with Configuration

### Using Test Configuration

```python
# tests/conftest.py
import pytest
from app.config import get_settings

@pytest.fixture
def test_settings():
    """Get test settings"""
    settings = get_settings()
    # Optionally override for tests
    settings.debug = True
    settings.log_level = "DEBUG"
    return settings

@pytest.fixture
def test_config():
    """Get test configuration dict"""
    settings = get_settings()
    return {
        "api_host": settings.api_host,
        "api_port": settings.api_port,
        "debug": settings.debug,
    }
```

### Testing Exception Handling

```python
# tests/unit/test_exceptions.py
import pytest
from app.config import (
    ValidationError,
    ResourceNotFoundError,
    ErrorCode,
)

def test_validation_error():
    exc = ValidationError(
        "Test error",
        details={"field": "test"}
    )
    assert exc.status_code == 400
    assert exc.error_code == ErrorCode.VALIDATION_ERROR
    assert exc.to_dict()["error"] == ErrorCode.VALIDATION_ERROR

def test_resource_not_found():
    exc = ResourceNotFoundError(
        "Resource not found"
    )
    assert exc.status_code == 404
    assert exc.error_code == ErrorCode.RESOURCE_NOT_FOUND
```

## Best Practices

1. **Always use configuration loader for initialization:**
   ```python
   from app.config import initialize_config
   initialize_config()
   ```

2. **Use typed settings access:**
   ```python
   from app.config import get_settings
   settings = get_settings()  # Type-safe
   ```

3. **Always log exceptions:**
   ```python
   logger.error("Error message", exc_info=True)
   ```

4. **Use appropriate exception types:**
   ```python
   # Good - specific exception
   raise ValidationError("Invalid input")
   
   # Avoid - generic exception
   raise Exception("Invalid input")
   ```

5. **Mask sensitive data:**
   ```python
   # Good - masks API keys
   logger.debug(f"Settings: {settings.model_dump_safe()}")
   
   # Avoid - exposes secrets
   logger.debug(f"Settings: {settings.model_dump()}")
   ```

6. **Use environment-specific logic:**
   ```python
   if settings.is_production():
       # Production-only logic
       pass
   elif settings.is_development():
       # Development-only logic
       pass
   ```

7. **Validate configuration early:**
   ```python
   from app.config import initialize_config
   try:
       config_loader = initialize_config()
   except ConfigurationError as e:
       print(f"Configuration error: {e}")
       raise
   ```

## Troubleshooting

### Configuration Not Loading

```python
from app.config import initialize_config
from app.config.exceptions import ConfigurationError

try:
    initialize_config()
except ConfigurationError as e:
    print(f"Error: {e.to_dict()}")
```

### Logging Not Working

```python
from app.config import get_logger, setup_logging

# Ensure logging is initialized
logger = get_logger(__name__)
logger.debug("Debug message")
logger.info("Info message")
logger.error("Error message")
```

### Environment Variable Not Found

```bash
# Check .env file exists
ls .env

# Check variable syntax
grep "VARIABLE_NAME=" .env

# Reload config
python -c "from app.config import initialize_config; initialize_config()"
```

## Summary

The configuration system provides:

✓ Type-safe settings with Pydantic
✓ Environment-based configuration
✓ Comprehensive validation
✓ Centralized logging
✓ Custom exception hierarchy
✓ Singleton pattern loader
✓ Production-ready features
✓ Sensitive data masking
✓ Easy testing support

---
**Last Updated**: 2026-06-28
