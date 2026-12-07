"""Shared input-validation helpers used by the domain classes."""

from typing import Any


class Validator:
    """Provide reusable static checks for integers and text."""

    @staticmethod
    def require_int(value: Any, field: str, minimum: int | None = None) -> int:
        """Return value as int; reject non-integers, bools, and values below minimum."""
        if not hasattr(value, "__index__") or value is True or value is False:
            raise TypeError(f"{field} must be an integer.")
        number = int(value)
        if minimum is not None and number < minimum:
            raise ValueError(f"{field} must be at least {minimum}.")
        return number

    @staticmethod
    def require_text(value: Any, field: str) -> str:
        """Return value stripped; reject non-strings and empty strings."""
        if not hasattr(value, "casefold") or not value.strip():
            raise ValueError(f"{field} must be a non-empty string.")
        return value.strip()
