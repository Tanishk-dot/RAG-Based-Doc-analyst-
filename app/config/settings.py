"""Settings and environment configuration for the RAG application"""

from pydantic_settings import BaseSettings
from pydantic import Field, field_validator, model_validator
from typing import Optional, Literal
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Application settings loaded from environment variables with validation"""

    # ============= API Configuration =============
    api_host: str = Field(default="0.0.0.0", description="API host address")
    api_port: int = Field(default=8000, ge=1, le=65535, description="API port")
    debug: bool = Field(default=False, description="Debug mode")
    environment: Literal["development", "staging", "production"] = Field(
        default="development", description="Deployment environment"
    )

    # ============= LLM Configuration =============
    llm_api_key: Optional[str] = Field(default=None, description="LLM provider API key")
    llm_model: str = Field(default="gpt-4", description="LLM model name")
    llm_temperature: float = Field(
        default=0.7, ge=0.0, le=2.0, description="LLM temperature parameter"
    )
    llm_max_tokens: int = Field(
        default=2000, ge=1, le=32000, description="Maximum LLM response tokens"
    )

    # ============= Vector Store Configuration =============
    vector_db_path: str = Field(default="./data/chroma", description="ChromaDB storage path")
    vector_db_embedding_model: str = Field(
        default="all-MiniLM-L6-v2", description="Embedding model name"
    )

    # ============= Embedding Configuration =============
    embedding_model: str = Field(
        default="BAAI/bge-large-en-v1.5", description="BGE embedding model"
    )
    embedding_batch_size: int = Field(
        default=32, ge=1, le=512, description="Embedding batch size"
    )
    embedding_max_length: int = Field(
        default=8192, ge=256, le=32768, description="Max token length for embeddings"
    )
    embedding_device: str = Field(
        default="cpu", description="Device for embeddings (cpu/cuda/mps)"
    )
    embedding_normalize: bool = Field(
        default=True, description="Normalize embedding vectors"
    )
    embedding_show_progress: bool = Field(
        default=False, description="Show embedding progress bar"
    )
    embedding_max_retries: int = Field(
        default=3, ge=1, le=10, description="Max retries for embedding"
    )
    embedding_retry_delay: float = Field(
        default=1.0, ge=0.1, le=60.0, description="Initial retry delay in seconds"
    )

    # ============= BM25 Configuration =============
    bm25_index_path: str = Field(default="./data/bm25_index", description="BM25 index path")

    # ============= Application Configuration =============
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO", description="Logging level"
    )
    log_dir: str = Field(default="./logs", description="Logs directory")
    batch_size: int = Field(default=32, ge=1, le=1024, description="Batch processing size")
    chunk_size: int = Field(default=1000, ge=100, le=10000, description="Document chunk size")
    chunk_overlap: int = Field(default=200, ge=0, le=1000, description="Chunk overlap")

    # ============= RAG Configuration =============
    top_k_retrieval: int = Field(default=5, ge=1, le=100, description="Top K results")
    similarity_threshold: float = Field(
        default=0.5, ge=0.0, le=1.0, description="Similarity threshold"
    )
    rerank_enabled: bool = Field(default=True, description="Enable reranking")
    rerank_top_k: int = Field(default=3, ge=1, le=50, description="Top K for reranking")

    # ============= Timeout Configuration =============
    request_timeout: int = Field(default=30, ge=1, le=600, description="Request timeout seconds")
    ingestion_timeout: int = Field(default=300, ge=1, le=3600, description="Ingestion timeout seconds")

    # ============= Performance Configuration =============
    max_concurrent_requests: int = Field(
        default=100, ge=1, le=10000, description="Max concurrent requests"
    )
    cache_enabled: bool = Field(default=True, description="Enable caching")
    cache_ttl_seconds: int = Field(default=3600, ge=1, description="Cache TTL in seconds")

    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "ignore"  # Ignore extra env variables

    @field_validator("api_port")
    @classmethod
    def validate_port(cls, v: int) -> int:
        """Validate port is in valid range"""
        if not (1 <= v <= 65535):
            raise ValueError("Port must be between 1 and 65535")
        return v

    @field_validator("chunk_overlap")
    @classmethod
    def validate_chunk_overlap(cls, v: int, info) -> int:
        """Validate chunk overlap is less than chunk size"""
        if "chunk_size" in info.data and v >= info.data["chunk_size"]:
            raise ValueError("Chunk overlap must be less than chunk size")
        return v

    @model_validator(mode="after")
    def validate_production_settings(self) -> "Settings":
        """Validate production settings"""
        if self.environment == "production":
            if self.debug:
                raise ValueError("Debug cannot be enabled in production")
            if not self.llm_api_key:
                raise ValueError("LLM API key required in production")
        return self

    def is_production(self) -> bool:
        """Check if running in production"""
        return self.environment == "production"

    def is_development(self) -> bool:
        """Check if running in development"""
        return self.environment == "development"

    def create_directories(self) -> None:
        """Create required directories if they don't exist"""
        directories = [
            Path(self.vector_db_path),
            Path(self.bm25_index_path),
            Path(self.log_dir),
            Path("./data/raw"),
            Path("./data/processed"),
        ]
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            logger.debug(f"Directory ensured: {directory}")

    def model_dump_safe(self) -> dict:
        """Get settings dict with sensitive data masked"""
        data = self.model_dump()
        if data.get("llm_api_key"):
            data["llm_api_key"] = "***MASKED***"
        return data


def load_settings() -> Settings:
    """Load and validate settings"""
    try:
        settings = Settings()
        settings.create_directories()
        logger.info(f"Settings loaded for environment: {settings.environment}")
        return settings
    except Exception as e:
        logger.error(f"Failed to load settings: {e}")
        raise


# Global settings instance - loaded on module import
settings = load_settings()
