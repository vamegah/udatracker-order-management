from fastapi import FastAPI

from udatracker.api.routes import orders, products, customers

app = FastAPI(title="Udatracker Order Management")

app.include_router(orders.router, prefix="/orders", tags=["orders"])
app.include_router(products.router, prefix="/products", tags=["products"])
app.include_router(customers.router, prefix="/customers", tags=["customers"])

@app.get("/")
async def root():
    return {"status": "ok"}
