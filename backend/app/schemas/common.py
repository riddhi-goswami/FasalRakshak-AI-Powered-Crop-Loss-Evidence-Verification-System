"""Shared response envelope used by every endpoint per ERROR_HANDLING.md."""
from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class StandardResponse(BaseModel, Generic[T]):
    status: str  # "success" | "error"
    data: T | None = None
    message: str | None = None


class ErrorResponse(BaseModel):
    status: str = "error"
    error_code: str
    message: str
    timestamp: str
