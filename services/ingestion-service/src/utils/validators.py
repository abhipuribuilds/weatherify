"""Configuration validation and management utilities."""

import os
from logger import get_logger


logger = get_logger(__name__)


def validate_required_env(var_name: str, description: str) -> str:
    """Retrieve and validate a required environment variable.

    Args:
        var_name: Environment variable name.
        description: Human-readable description of the variable.

    Returns:
        The environment variable value.

    Raises:
        ValueError: If the variable is not set.
    """
    value = os.getenv(var_name, "").strip()
    if not value:
        raise ValueError(f"{var_name} is required. {description}")
    return value


def validate_optional_env(var_name: str, default: str = "") -> str:
    """Retrieve an optional environment variable with a default fallback.

    Args:
        var_name: Environment variable name.
        default: Default value if not set.

    Returns:
        The environment variable value or default.
    """
    value = os.getenv(var_name, "").strip()
    return value if value else default


def validate_int_env(var_name: str, default: int = 10) -> int:
    """Retrieve and validate an integer environment variable.

    Args:
        var_name: Environment variable name.
        default: Default value if not set or invalid.

    Returns:
        The environment variable as an integer.
    """
    try:
        value = os.getenv(var_name, str(default)).strip()
        return int(value)
    except ValueError:
        logger.warning(
            "Invalid integer value for %s, using default %d", var_name, default
        )
        return default


def validate_bool_env(var_name: str, default: bool = True) -> bool:
    """Retrieve and validate a boolean environment variable.

    Args:
        var_name: Environment variable name.
        default: Default value if not set.

    Returns:
        Boolean interpretation of the environment variable.
    """
    value = os.getenv(var_name, str(default)).lower().strip()
    return value in ("true", "1", "yes", "on")
