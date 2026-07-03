"""FastAPI dependency injection and service providers"""

from typing import AsyncGenerator
from app.config.settings import settings


async def get_settings():
    """Provide settings dependency"""
    return settings


# Phase 2: Add database session providers
# async def get_db_session() -> AsyncGenerator:
#     pass


# Phase 2: Add service providers
# async def get_rag_service() -> RAGService:
#     pass


# Phase 2: Add retriever providers
# async def get_hybrid_retriever() -> HybridRetriever:
#     pass
