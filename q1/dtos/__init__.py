"""
Base DTO (Data Transfer Object) class.
All DTOs inherit from this for validation and serialization.
"""

from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class BaseDTO(BaseModel):
    """Base DTO with common functionality."""

    class Config:
        validate_assignment = True
        arbitrary_types_allowed = True

    def to_dict(self) -> Dict[str, Any]:
        """Convert DTO to dictionary."""
        return self.model_dump(exclude_none=False)

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BaseDTO":
        """Create DTO from dictionary."""
        return cls(**data)
