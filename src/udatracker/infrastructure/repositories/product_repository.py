"""Product repository for data access."""

from decimal import Decimal
from typing import List, Optional
from udatracker.domain.models.product import Product, ProductCategory
from udatracker.infrastructure.repositories.base_repository import (
    BaseRepository,
    RepositoryError,
)


class ProductRepository(BaseRepository[Product, object]):
    """Repository for Product entities."""

    @property
    def model(self):
        return Product

    def find_by_category(self, category: ProductCategory) -> List[Product]:
        """Find products by category."""
        try:
            return self.session.query(self.model).filter_by(category=category).all()
        except Exception as e:
            raise RepositoryError(f"Failed to find products by category: {str(e)}")

    def find_by_sku(self, sku: str) -> Optional[Product]:
        """Find product by SKU."""
        try:
            return self.session.query(self.model).filter_by(sku=sku).first()
        except Exception as e:
            raise RepositoryError(f"Failed to find product by SKU: {str(e)}")

    def find_in_stock(self) -> List[Product]:
        """Find products that are in stock."""
        try:
            return (
                self.session.query(self.model)
                .filter(self.model.stock_quantity > 0, self.model.is_active == True)
                .all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to find in-stock products: {str(e)}")

    def find_low_stock(self, threshold: Optional[int] = None) -> List[Product]:
        """Find products with low stock."""
        try:
            query = self.session.query(self.model).filter(self.model.is_active == True)

            if threshold is not None:
                query = query.filter(self.model.stock_quantity <= threshold)
            else:
                query = query.filter(
                    self.model.stock_quantity <= self.model.low_stock_threshold,
                    self.model.stock_quantity > 0,
                )

            return query.all()
        except Exception as e:
            raise RepositoryError(f"Failed to find low stock products: {str(e)}")

    def update_stock(self, product_id: int, new_quantity: int) -> bool:
        """Update product stock quantity."""
        try:
            product = self.get_by_id(product_id)
            if not product:
                raise RepositoryError(f"Product not found: {product_id}")

            product.stock_quantity = new_quantity
            self.session.commit()
            return True
        except RepositoryError:
            raise
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(f"Failed to update stock: {str(e)}")

    def bulk_update_prices(self, products: List[Product], new_price: Decimal) -> int:
        """Bulk update prices for multiple products."""
        try:
            updated_count = 0
            for product in products:
                product.update_price(new_price)
                updated_count += 1

            self.session.commit()
            return updated_count
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(f"Failed to bulk update prices: {str(e)}")

    def search_by_name(self, search_term: str) -> List[Product]:
        """Search products by name."""
        try:
            return (
                self.session.query(self.model)
                .filter(
                    self.model.name.ilike(f"%{search_term}%"),
                    self.model.is_active == True,
                )
                .all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to search products by name: {str(e)}")

    def find_by_price_range(
        self, min_price: Decimal, max_price: Decimal
    ) -> List[Product]:
        """Find products within price range."""
        try:
            return (
                self.session.query(self.model)
                .filter(
                    self.model.price >= min_price,
                    self.model.price <= max_price,
                    self.model.is_active == True,
                )
                .all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to find products by price range: {str(e)}")
