from pydantic import BaseModel

class ProductDTO(BaseModel):
    id: int | None
    name: str
    price: float
