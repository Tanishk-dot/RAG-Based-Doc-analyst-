"""
Embedding generation module.

Provides embedding generation services with BGE Large model,
batch processing, retry handling, and progress tracking.
"""

from .models import (
    EmbeddingModel,
    RetryStrategy,
    EmbeddingConfig,
    Embedding,
    EmbeddingBatch,
    EmbeddingResult,
    EmbeddingProgress,
    DocumentEmbeddingResult,
)
from .generator import EmbeddingGenerator

__all__ = [
    "EmbeddingModel",
    "RetryStrategy",
    "EmbeddingConfig",
    "Embedding",
    "EmbeddingBatch",
    "EmbeddingResult",
    "EmbeddingProgress",
    "DocumentEmbeddingResult",
    "EmbeddingGenerator",
]
