"""Configuration loader and validator for the RAG application"""

import logging
from typing import Optional
from pathlib import Path

from app.config.settings import Settings, load_settings
from app.config.logging_config import setup_logging, configure_exception_logging
from app.config.exceptions import ConfigurationError, ErrorCode

logger = logging.getLogger(__name__)


class ConfigLoader:
    """Centralized configuration loader and validator"""

    _instance: Optional["ConfigLoader"] = None
    _initialized: bool = False

    def __new__(cls) -> "ConfigLoader":
        """Singleton pattern for config loader"""
        if cls._instance is None:
            cls._instance = super(ConfigLoader, cls).__new__(cls)
        return cls._instance

    def __init__(self):
        """Initialize config loader if not already done"""
        if not self._initialized:
            self._settings: Optional[Settings] = None
            self._logger: Optional[logging.Logger] = None
            ConfigLoader._initialized = True

    @property
    def settings(self) -> Settings:
        """Get loaded settings"""
        if self._settings is None:
            raise ConfigurationError(
                "Settings not initialized. Call initialize() first.",
                ErrorCode.CONFIG_MISSING,
            )
        return self._settings

    @property
    def logger(self) -> logging.Logger:
        """Get configured logger"""
        if self._logger is None:
            raise ConfigurationError(
                "Logger not initialized. Call initialize() first.",
                ErrorCode.CONFIG_MISSING,
            )
        return self._logger

    def initialize(self, env_file: Optional[str] = None) -> None:
        """
        Initialize configuration and logging

        Args:
            env_file: Optional path to .env file

        Raises:
            ConfigurationError: If initialization fails
        """
        try:
            # Load settings
            self._settings = load_settings()

            # Setup logging
            self._logger = setup_logging(
                log_level=self._settings.log_level,
                log_dir=self._settings.log_dir,
                console_output=self._settings.is_development(),
            )

            # Configure exception logging
            configure_exception_logging()

            # Log initialization
            self._logger.info("Configuration initialized successfully")
            self._logger.info(f"Environment: {self._settings.environment}")
            self._logger.debug(f"Settings: {self._settings.model_dump_safe()}")

        except Exception as e:
            logger.error(f"Failed to initialize configuration: {e}")
            raise ConfigurationError(
                f"Configuration initialization failed: {str(e)}",
                ErrorCode.CONFIG_INVALID,
                {"error": str(e)},
            ) from e

    def validate(self) -> bool:
        """
        Validate loaded configuration

        Returns:
            True if configuration is valid
        """
        try:
            settings = self.settings
            logger = self.logger

            # Validate critical paths exist or can be created
            required_dirs = [
                Path(settings.vector_db_path),
                Path(settings.bm25_index_path),
                Path(settings.log_dir),
            ]

            for dir_path in required_dirs:
                dir_path.mkdir(parents=True, exist_ok=True)

            logger.debug("Configuration validation passed")
            return True

        except Exception as e:
            logger.error(f"Configuration validation failed: {e}")
            raise ConfigurationError(
                f"Configuration validation failed: {str(e)}",
                ErrorCode.CONFIG_INVALID,
                {"error": str(e)},
            ) from e

    def get_setting(self, key: str, default: Optional[object] = None) -> object:
        """
        Get a specific setting by key

        Args:
            key: Setting key name
            default: Default value if not found

        Returns:
            Setting value or default
        """
        try:
            return getattr(self.settings, key, default)
        except AttributeError:
            self.logger.warning(f"Setting '{key}' not found, returning default")
            return default

    def get_env_specific_config(self) -> dict:
        """
        Get environment-specific configuration

        Returns:
            Dictionary of environment-specific settings
        """
        settings = self.settings

        env_config = {
            "debug": settings.debug,
            "log_level": settings.log_level,
            "environment": settings.environment,
        }

        if settings.is_production():
            env_config.update({
                "cache_enabled": True,
                "rerank_enabled": True,
                "max_concurrent_requests": 100,
            })
        elif settings.is_development():
            env_config.update({
                "cache_enabled": False,
                "rerank_enabled": False,
                "max_concurrent_requests": 10,
            })

        return env_config

    def reload(self) -> None:
        """Reload configuration (useful for testing)"""
        self._settings = None
        self._logger = None
        ConfigLoader._initialized = False
        self.initialize()

    def __repr__(self) -> str:
        """String representation"""
        return f"ConfigLoader(environment={self.settings.environment})"


# Global config loader instance
_loader = ConfigLoader()


def get_config_loader() -> ConfigLoader:
    """Get the global config loader instance"""
    return _loader


def initialize_config(env_file: Optional[str] = None) -> ConfigLoader:
    """
    Initialize global configuration

    Args:
        env_file: Optional path to .env file

    Returns:
        Initialized ConfigLoader instance
    """
    loader = get_config_loader()
    loader.initialize(env_file)
    loader.validate()
    return loader


def get_settings() -> Settings:
    """Get loaded settings"""
    return get_config_loader().settings


def get_logger() -> logging.Logger:
    """Get configured logger"""
    return get_config_loader().logger
