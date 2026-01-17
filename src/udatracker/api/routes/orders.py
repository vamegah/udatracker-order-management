from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_orders():
    return {"orders": []}

@router.get("/{order_id}")
async def get_order(order_id: int):
    return {"order_id": order_id}
