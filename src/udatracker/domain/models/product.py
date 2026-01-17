from dataclasses import dataclass
from .base import Entity

@dataclass
class Product(Entity):
    name: str
    price: float
