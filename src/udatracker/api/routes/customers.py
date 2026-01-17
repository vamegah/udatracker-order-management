from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_customers():
    return {"customers": []}

@router.get("/{customer_id}")
async def get_customer(customer_id: int):
    return {"customer_id": customer_id}
