from pydantic import BaseModel
from typing import List

class OrderDTO(BaseModel):
    id: int | None
    customer_id: int
    product_ids: List[int]
    total: float
