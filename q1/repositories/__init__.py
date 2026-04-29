"""
Base Repository interface.
All data repositories inherit from this.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, TypeVar, Generic

T = TypeVar("T")


class BaseRepository(ABC, Generic[T]):
    """Abstract base class for all repositories."""

    @abstractmethod
    def create(self, entity: T) -> T:
        """Create a new entity."""
        pass

    @abstractmethod
    def read(self, entity_id: Any) -> Optional[T]:
        """Read entity by ID."""
        pass

    @abstractmethod
    def update(self, entity_id: Any, entity: T) -> bool:
        """Update entity."""
        pass

    @abstractmethod
    def delete(self, entity_id: Any) -> bool:
        """Delete entity."""
        pass

    @abstractmethod
    def list(self, limit: int = 100, offset: int = 0) -> List[T]:
        """List all entities."""
        pass

    @abstractmethod
    def exists(self, entity_id: Any) -> bool:
        """Check if entity exists."""
        pass
