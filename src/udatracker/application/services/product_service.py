"""Product service implementing business logic."""

from decimal import Decimal
from typing import List, Dict, Any, Optional

from udatracker.domain.models.product import Product, ProductCategory
from udatracker.infrastructure.repositories.product_repository import ProductRepository
from udatracker.domain.exceptions import ProductValidationError, InventoryError


class ProductService:
    """Service for product business logic."""

    def __init__(self, product_repository: ProductRepository):
        self.product_repository = product_repository

    def create_product(self, product_data: Dict[str, Any]) -> Product:
        """Create a new product."""
        price = Decimal(str(product_data["price"]))
        stock_quantity = product_data.get("stock_quantity", 0)

        category_str = product_data.get("category", "other")
        try:
            category = ProductCategory(category_str)
        except ValueError:
            category = ProductCategory.OTHER

        product = Product(
            name=product_data["name"],
            description=product_data.get("description", ""),
            price=price,
            stock_quantity=stock_quantity,
            sku=product_data.get("sku"),
            category=category,
            weight_kg=product_data.get("weight_kg"),
            dimensions=product_data.get("dimensions"),
        )

        return self.product_repository.add(product)

    def get_product(self, product_id: int) -> Product:
        """Get product by ID."""
        product = self.product_repository.get_by_id(product_id)
        if not product:
            raise ProductValidationError(f"Product not found: {product_id}")
        return product

    def update_product(self, product_id: int, product_data: Dict[str, Any]) -> Product:
        """Update product."""
        product = self.get_product(product_id)

        if "name" in product_data:
            product.name = product_data["name"]

        if "description" in product_data:
            product.description = product_data["description"]

        if "price" in product_data:
            product.update_price(Decimal(str(product_data["price"])))

        if "category" in product_data:
            category_str = product_data["category"]
            try:
                category = ProductCategory(category_str)
                product.category = category
            except ValueError:
                pass  # Keep existing category

        if "weight_kg" in product_data:
            product.weight_kg = product_data["weight_kg"]

        if "dimensions" in product_data:
            product.dimensions = product_data["dimensions"]

        return self.product_repository.update(product)

    def update_stock(self, product_id: int, new_quantity: int) -> Product:
        """Update product stock quantity."""
        product = self.get_product(product_id)

        if new_quantity < 0:
            raise InventoryError("Stock quantity cannot be negative")

        product.stock_quantity = new_quantity
        return self.product_repository.update(product)

    def update_price(self, product_id: int, new_price: Decimal) -> Product:
        """Update product price."""
        product = self.get_product(product_id)
        product.update_price(new_price)
        return self.product_repository.update(product)

    def get_all_products(self) -> List[Product]:
        """Get all products."""
        return self.product_repository.get_all()

    def get_products_by_category(self, category_str: str) -> List[Product]:
        """Get products by category."""
        try:
            category = ProductCategory(category_str)
        except ValueError:
            category = ProductCategory.OTHER

        return self.product_repository.find_by_category(category)

    def get_products_by_price_range(
        self, min_price: Decimal, max_price: Decimal
    ) -> List[Product]:
        """Get products within price range."""
        return self.product_repository.find_by_price_range(min_price, max_price)

    def search_products(self, search_term: str) -> List[Product]:
        """Search products by name."""
        return self.product_repository.search_by_name(search_term)

    def get_in_stock_products(self) -> List[Product]:
        """Get products that are in stock."""
        return self.product_repository.find_in_stock()

    def get_low_stock_products(self, threshold: Optional[int] = None) -> List[Product]:
        """Get products with low stock."""
        return self.product_repository.find_low_stock(threshold)

    def activate_product(self, product_id: int) -> Product:
        """Activate product."""
        product = self.get_product(product_id)
        product.activate()
        return self.product_repository.update(product)

    def deactivate_product(self, product_id: int) -> Product:
        """Deactivate product."""
        product = self.get_product(product_id)
        product.deactivate()
        return self.product_repository.update(product)

    def get_statistics(self) -> Dict[str, Any]:
        """Get product statistics."""
        all_products = self.get_all_products()
        active_products = [p for p in all_products if p.is_active]
        in_stock_products = [p for p in active_products if p.is_in_stock()]
        low_stock_products = [p for p in active_products if p.is_low_stock()]

        total_value = sum(p.price * Decimal(p.stock_quantity) for p in active_products)

        return {
            "total_products": len(all_products),
            "active_products": len(active_products),
            "in_stock_products": len(in_stock_products),
            "low_stock_products": len(low_stock_products),
            "out_of_stock_products": len(active_products) - len(in_stock_products),
            "total_inventory_value": str(total_value.quantize(Decimal("0.01"))),
        }
