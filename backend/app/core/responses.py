"""Standardized API response schemas and envelope helpers."""

from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ErrorDetail(BaseModel):
    """Structured error body returned on unsuccessful requests."""

    code: str
    message: str
    details: Optional[Any] = None


class ErrorResponse(BaseModel):
    """Standard error envelope."""

    success: bool = False
    error: ErrorDetail


class APIResponse(BaseModel, Generic[T]):
    """Standard success envelope."""

    success: bool = True
    message: str
    data: Optional[T] = None


def success_response(data: Any = None, message: str = "Success") -> dict[str, Any]:
    """Build a standardized JSON-serializable success response payload."""
    return {
        "success": True,
        "message": message,
        "data": data,
    }
