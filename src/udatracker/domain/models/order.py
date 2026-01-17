from dataclasses import dataclass
from .base import Entity
from typing import List

@dataclass
class Order(Entity):
    customer_id: int
    product_ids: List[int]
    total: float = 0.0
