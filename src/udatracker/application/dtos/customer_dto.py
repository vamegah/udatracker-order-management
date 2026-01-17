from pydantic import BaseModel

class CustomerDTO(BaseModel):
    id: int | None
    name: str
    email: str
