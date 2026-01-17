from typing import List
from udatracker.domain.models.product import Product

class ProductService:
    def list_products(self) -> List[Product]:
        return []

    def get_product(self, product_id: int) -> Product | None:
        return None
