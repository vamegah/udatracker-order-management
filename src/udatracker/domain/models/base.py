"""Base models for the domain."""

from abc import ABC
from datetime import datetime
from typing import Optional
import uuid


class BaseModel(ABC):
    """Base class for all domain models."""

    def __init__(self, id: Optional[int] = None):
        self.id = id or int(uuid.uuid4().int % 10**8)  # Simple ID generation for demo
        self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def __eq__(self, other):
        if not isinstance(other, self.__class__):
            return False
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)

    def to_dict(self):
        """Convert model to dictionary."""
        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
