from fastapi import APIRouter

router = APIRouter()

@router.get("/")
async def list_products():
    return {"products": []}

@router.get("/{product_id}")
async def get_product(product_id: int):
    return {"product_id": product_id}
