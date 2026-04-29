"""
Base Adapter interface.
All external service adapters inherit from this.
"""

from abc import ABC, abstractmethod
from typing import Any


class BaseAdapter(ABC):
    """Abstract base class for all adapters."""

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the external service is available."""
        pass
