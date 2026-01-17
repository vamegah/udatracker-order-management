from dataclasses import dataclass
from .base import Entity

@dataclass
class Customer(Entity):
    name: str
    email: str
