"""Configuration validation utilities"""

import logging
from pathlib import Path
from typing import Dict, List, Tuple, Optional

from app.config.settings import Settings
from app.config.exceptions import ConfigurationError, ErrorCode

logger = logging.getLogger(__name__)


class ConfigValidator:
    """Validator for application configuration"""

    @staticmethod
    def validate_paths(settings: Settings) -> Tuple[bool, List[str]]:
        """
        Validate all configured paths

        Args:
            settings: Settings object to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        paths_to_check = [
            ("vector_db_path", settings.vector_db_path),
            ("bm25_index_path", settings.bm25_index_path),
            ("log_dir", settings.log_dir),
        ]

        for name, path_str in paths_to_check:
            try:
                path = Path(path_str)
                # Try to create parent directories
                path.parent.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                errors.append(f"Cannot access {name} ({path_str}): {str(e)}")

        return len(errors) == 0, errors

    @staticmethod
    def validate_network_settings(settings: Settings) -> Tuple[bool, List[str]]:
        """
        Validate network-related settings

        Args:
            settings: Settings object to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Validate port
        if not (1 <= settings.api_port <= 65535):
            errors.append(f"Invalid port: {settings.api_port}")

        # Validate host
        valid_hosts = ["0.0.0.0", "127.0.0.1", "localhost"]
        if settings.api_host not in valid_hosts and not _is_valid_ip(settings.api_host):
            errors.append(f"Invalid host: {settings.api_host}")

        return len(errors) == 0, errors

    @staticmethod
    def validate_resource_limits(settings: Settings) -> Tuple[bool, List[str]]:
        """
        Validate resource limit settings

        Args:
            settings: Settings object to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Validate batch size
        if settings.batch_size < 1 or settings.batch_size > 1024:
            errors.append(f"Batch size must be between 1 and 1024: {settings.batch_size}")

        # Validate chunk settings
        if settings.chunk_size < 100 or settings.chunk_size > 10000:
            errors.append(f"Chunk size must be between 100 and 10000: {settings.chunk_size}")

        if settings.chunk_overlap >= settings.chunk_size:
            errors.append(
                f"Chunk overlap ({settings.chunk_overlap}) must be less than "
                f"chunk size ({settings.chunk_size})"
            )

        # Validate top_k_retrieval
        if settings.top_k_retrieval < 1 or settings.top_k_retrieval > 100:
            errors.append(
                f"top_k_retrieval must be between 1 and 100: {settings.top_k_retrieval}"
            )

        # Validate concurrent requests
        if (
            settings.max_concurrent_requests < 1
            or settings.max_concurrent_requests > 10000
        ):
            errors.append(
                f"max_concurrent_requests must be between 1 and 10000: "
                f"{settings.max_concurrent_requests}"
            )

        return len(errors) == 0, errors

    @staticmethod
    def validate_llm_settings(settings: Settings) -> Tuple[bool, List[str]]:
        """
        Validate LLM-related settings

        Args:
            settings: Settings object to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Validate temperature
        if not (0.0 <= settings.llm_temperature <= 2.0):
            errors.append(
                f"LLM temperature must be between 0.0 and 2.0: {settings.llm_temperature}"
            )

        # Validate max tokens
        if settings.llm_max_tokens < 1 or settings.llm_max_tokens > 32000:
            errors.append(
                f"LLM max tokens must be between 1 and 32000: {settings.llm_max_tokens}"
            )

        # Production requires API key
        if settings.is_production() and not settings.llm_api_key:
            errors.append("LLM API key required in production")

        return len(errors) == 0, errors

    @staticmethod
    def validate_production_settings(settings: Settings) -> Tuple[bool, List[str]]:
        """
        Validate production-specific settings

        Args:
            settings: Settings object to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        if settings.is_production():
            if settings.debug:
                errors.append("Debug mode cannot be enabled in production")

            if not settings.llm_api_key:
                errors.append("LLM API key is required in production")

            if settings.log_level == "DEBUG":
                errors.append("DEBUG log level is not recommended in production")

        return len(errors) == 0, errors

    @staticmethod
    def validate_similarity_settings(settings: Settings) -> Tuple[bool, List[str]]:
        """
        Validate similarity and threshold settings

        Args:
            settings: Settings object to validate

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Validate similarity threshold
        if not (0.0 <= settings.similarity_threshold <= 1.0):
            errors.append(
                f"similarity_threshold must be between 0.0 and 1.0: "
                f"{settings.similarity_threshold}"
            )

        # Validate rerank settings
        if settings.rerank_enabled:
            if settings.rerank_top_k < 1 or settings.rerank_top_k > 50:
                errors.append(
                    f"rerank_top_k must be between 1 and 50: {settings.rerank_top_k}"
                )

        return len(errors) == 0, errors

    @staticmethod
    def validate_all(settings: Settings) -> Tuple[bool, Dict[str, List[str]]]:
        """
        Perform all validation checks

        Args:
            settings: Settings object to validate

        Returns:
            Tuple of (is_valid, dict_of_errors_by_category)
        """
        all_errors = {}

        # Run all validators
        validators = [
            ("paths", ConfigValidator.validate_paths),
            ("network", ConfigValidator.validate_network_settings),
            ("resources", ConfigValidator.validate_resource_limits),
            ("llm", ConfigValidator.validate_llm_settings),
            ("production", ConfigValidator.validate_production_settings),
            ("similarity", ConfigValidator.validate_similarity_settings),
        ]

        for name, validator in validators:
            is_valid, errors = validator(settings)
            if not is_valid:
                all_errors[name] = errors

        return len(all_errors) == 0, all_errors


def _is_valid_ip(ip: str) -> bool:
    """Check if string is a valid IP address"""
    import re

    ip_pattern = r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
    if re.match(ip_pattern, ip):
        parts = ip.split(".")
        return all(0 <= int(part) <= 255 for part in parts)
    return False


def validate_config(settings: Settings) -> None:
    """
    Validate configuration and raise error if invalid

    Args:
        settings: Settings to validate

    Raises:
        ConfigurationError: If configuration is invalid
    """
    is_valid, errors = ConfigValidator.validate_all(settings)

    if not is_valid:
        error_messages = []
        for category, error_list in errors.items():
            error_messages.append(f"\n{category}:")
            error_messages.extend(f"  - {error}" for error in error_list)

        full_error_msg = "Configuration validation failed:" + "".join(error_messages)
        logger.error(full_error_msg)

        raise ConfigurationError(
            "Configuration validation failed",
            ErrorCode.CONFIG_INVALID,
            {"errors": errors},
        )

    logger.info("Configuration validation passed")
