"""Pytest configuration and fixtures"""

import pytest
import logging
from pathlib import Path
from typing import AsyncGenerator, Generator

from app.config import initialize_config, ConfigLoader, get_settings
from app.config.settings import Settings

# Configure logging for tests
logging.basicConfig(level=logging.DEBUG)


@pytest.fixture(scope="session", autouse=True)
def init_test_config():
    """Initialize configuration once per test session"""
    # Initialize with defaults
    config_loader = initialize_config()
    yield
    # Cleanup if needed


@pytest.fixture
def test_settings() -> Settings:
    """Fixture for test settings"""
    settings = get_settings()
    return settings


@pytest.fixture
def test_config_loader() -> ConfigLoader:
    """Fixture for test config loader"""
    from app.config import get_config_loader
    return get_config_loader()


@pytest.fixture
def test_logger() -> logging.Logger:
    """Fixture for test logger"""
    return logging.getLogger("test")


@pytest.fixture
def test_config():
    """Fixture for test configuration"""
    settings = get_settings()
    return {
        "api_host": settings.api_host,
        "api_port": settings.api_port,
        "debug": settings.debug,
        "environment": settings.environment,
    }


# Async fixtures for async tests


@pytest.fixture
async def async_test_settings() -> AsyncGenerator[Settings, None]:
    """Async fixture for test settings"""
    settings = get_settings()
    yield settings


@pytest.fixture
async def async_test_logger() -> AsyncGenerator[logging.Logger, None]:
    """Async fixture for test logger"""
    logger = logging.getLogger("async_test")
    yield logger


# Mock fixtures


@pytest.fixture
def mock_retriever():
    """Fixture for mock retriever"""
    from unittest.mock import AsyncMock
    return AsyncMock()


@pytest.fixture
def mock_documents():
    """Fixture for mock documents"""
    return [
        {
            "document_id": "doc_1",
            "content": "Test document 1",
            "metadata": {"source": "test"},
        },
        {
            "document_id": "doc_2",
            "content": "Test document 2",
            "metadata": {"source": "test"},
        },
    ]


@pytest.fixture
def mock_query():
    """Fixture for mock query"""
    return "test query"


@pytest.fixture
def mock_query_request():
    """Fixture for mock query request"""
    from app.models.schemas import QueryRequest
    return QueryRequest(
        query="test query",
        top_k=5,
        threshold=0.5,
        use_reranking=False,
    )


# Test markers


def pytest_configure(config):
    """Configure pytest markers"""
    config.addinivalue_line("markers", "integration: mark test as integration test")
    config.addinivalue_line("markers", "unit: mark test as unit test")
    config.addinivalue_line("markers", "slow: mark test as slow")

