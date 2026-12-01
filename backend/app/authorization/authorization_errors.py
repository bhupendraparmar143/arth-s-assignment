"""Centralized PBAC exception types mapped to consistent HTTP responses."""

from typing import Any, Optional

from fastapi import status

from app.core.exceptions import AppException, AuthorizationError, BusinessRuleError


class PolicyValidationError(BusinessRuleError):
    """Raised when a policy precondition (e.g., Policy 7 task completion) is not satisfied."""

    def __init__(self, message: str, details: Optional[Any] = None) -> None:
        super().__init__(message=message, details=details)


class UnknownPolicyActionError(AppException):
    """Raised when an unregistered policy action is requested."""

    def __init__(self, action: str) -> None:
        super().__init__(
            message=f"Unsupported authorization policy action: {action}",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            code="UNKNOWN_POLICY_ACTION",
        )


__all__ = [
    "AuthorizationError",
    "PolicyValidationError",
    "UnknownPolicyActionError",
]
