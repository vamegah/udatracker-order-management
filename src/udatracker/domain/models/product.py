"""Product domain model."""

from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, Any, List
import uuid

from udatracker.domain.models.base import BaseModel
from src.udatracker.domain.exceptions import (
    ProductValidationError,
    InventoryError,
    PriceError,
)


class ProductCategory(Enum):
    """Product categories."""

    ELECTRONICS = "electronics"
    CLOTHING = "clothing"
    BOOKS = "books"
    HOME = "home"
    SPORTS = "sports"
    OTHER = "other"


class Product(BaseModel):
    """Product domain entity."""

    def __init__(
        self,
        name: str,
        price: Decimal,
        stock_quantity: int,
        id: Optional[int] = None,
        description: str = "",
        sku: Optional[str] = None,
        category: ProductCategory = ProductCategory.OTHER,
        weight_kg: Optional[float] = None,
        dimensions: Optional[str] = None,
        is_active: bool = True,
        low_stock_threshold: int = 10,
        deactivated_at: Optional[datetime] = None,
    ):
        super().__init__(id)
        self.name = name
        self.description = description
        self.price = price
        self.stock_quantity = stock_quantity
        self.sku = sku
        self.category = category
        self.weight_kg = weight_kg
        self.dimensions = dimensions
        self.is_active = is_active
        self.low_stock_threshold = low_stock_threshold
        self.deactivated_at = deactivated_at

        # Stock reservation tracking
        self._reservations: List[Dict[str, Any]] = []

        self._validate()

    def _validate(self):
        """Validate product data."""
        if not self.name or not self.name.strip():
            raise ProductValidationError("Name cannot be empty")

        if self.price <= Decimal("0"):
            raise ProductValidationError("Price must be positive")

        if self.stock_quantity < 0:
            raise ProductValidationError("Stock quantity cannot be negative")

        if self.low_stock_threshold < 0:
            raise ProductValidationError("Low stock threshold cannot be negative")

    @property
    def reserved_stock(self) -> int:
        """Get total reserved stock."""
        return sum(
            reservation["quantity"]
            for reservation in self._reservations
            if reservation["status"] in ["reserved", "committed"]
        )

    @property
    def available_stock(self) -> int:
        """Get available stock (total - reserved)."""
        return self.stock_quantity - self.reserved_stock

    def update_price(self, new_price: Decimal):
        """Update product price."""
        if not self.is_active:
            raise ProductValidationError("Cannot modify inactive product")

        if new_price <= Decimal("0"):
            raise PriceError("Price must be positive")

        self.price = new_price
        self.updated_at = datetime.utcnow()

    def apply_discount(
        self, percentage: Optional[float] = None, fixed_amount: Optional[Decimal] = None
    ) -> Decimal:
        """
        Apply discount and return discounted price.
        Does not modify the original price.
        """
        if percentage is not None and fixed_amount is not None:
            raise ProductValidationError(
                "Use either percentage or fixed amount, not both"
            )

        if percentage is not None:
            if not 0 <= percentage <= 100:
                raise ProductValidationError(
                    "Discount percentage must be between 0 and 100"
                )
            discount_factor = Decimal(str(1 - percentage / 100))
            return (self.price * discount_factor).quantize(Decimal("0.01"))

        if fixed_amount is not None:
            if fixed_amount < Decimal("0"):
                raise ProductValidationError("Discount amount cannot be negative")
            if fixed_amount >= self.price:
                raise ProductValidationError(
                    "Discount amount cannot exceed product price"
                )
            return (self.price - fixed_amount).quantize(Decimal("0.01"))

        raise ProductValidationError(
            "Either percentage or fixed amount must be provided"
        )

    def increase_stock(self, amount: int):
        """Increase product stock."""
        if not self.is_active:
            raise ProductValidationError("Cannot modify inactive product")

        if amount <= 0:
            raise InventoryError("Increase amount must be positive")

        self.stock_quantity += amount
        self.updated_at = datetime.utcnow()

    def decrease_stock(self, amount: int):
        """Decrease product stock."""
        if not self.is_active:
            raise ProductValidationError("Cannot modify inactive product")

        if amount <= 0:
            raise InventoryError("Decrease amount must be positive")

        if self.stock_quantity < amount:
            raise InventoryError(
                f"Insufficient stock. Available: {self.stock_quantity}, "
                f"Requested: {amount}"
            )

        self.stock_quantity -= amount
        self.updated_at = datetime.utcnow()

    def is_in_stock(self, quantity: int = 1) -> bool:
        """Check if product has sufficient stock."""
        return self.available_stock >= quantity

    def is_low_stock(self) -> bool:
        """Check if product stock is below threshold."""
        return 0 < self.available_stock <= self.low_stock_threshold

    def get_stock_status(self) -> str:
        """Get stock status description."""
        if self.available_stock <= 0:
            return "out_of_stock"
        elif self.is_low_stock():
            return "low"
        else:
            return "in_stock"

    def reserve_stock(self, quantity: int, order_id: str):
        """Reserve stock for an order."""
        if not self.is_active:
            raise ProductValidationError("Cannot reserve stock for inactive product")

        if quantity <= 0:
            raise InventoryError("Reservation quantity must be positive")

        if not self.is_in_stock(quantity):
            raise InventoryError(
                f"Insufficient available stock. Available: {self.available_stock}, "
                f"Requested: {quantity}"
            )

        self._reservations.append(
            {
                "order_id": order_id,
                "quantity": quantity,
                "status": "reserved",
                "reserved_at": datetime.utcnow(),
            }
        )
        self.updated_at = datetime.utcnow()

    def release_reserved_stock(self, order_id: str):
        """Release reserved stock."""
        for reservation in self._reservations:
            if (
                reservation["order_id"] == order_id
                and reservation["status"] == "reserved"
            ):
                reservation["status"] = "released"
                reservation["released_at"] = datetime.utcnow()
                self.updated_at = datetime.utcnow()
                return

        raise InventoryError(f"No active reservation found for order {order_id}")

    def commit_reserved_stock(self, order_id: str):
        """Commit reserved stock (convert reservation to actual sale)."""
        for reservation in self._reservations:
            if (
                reservation["order_id"] == order_id
                and reservation["status"] == "reserved"
            ):
                reservation["status"] = "committed"
                reservation["committed_at"] = datetime.utcnow()
                self.updated_at = datetime.utcnow()
                return

        raise InventoryError(f"No active reservation found for order {order_id}")

    def deactivate(self):
        """Deactivate product."""
        if not self.is_active:
            raise ProductValidationError("Product is already deactivated")

        self.is_active = False
        self.deactivated_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def activate(self):
        """Activate product."""
        if self.is_active:
            raise ProductValidationError("Product is already active")

        self.is_active = True
        self.deactivated_at = None
        self.updated_at = datetime.utcnow()

    def update_description(self, new_description: str):
        """Update product description."""
        if not self.is_active:
            raise ProductValidationError("Cannot modify inactive product")

        self.description = new_description
        self.updated_at = datetime.utcnow()

    def update_category(self, new_category: ProductCategory):
        """Update product category."""
        if not self.is_active:
            raise ProductValidationError("Cannot modify inactive product")

        self.category = new_category
        self.updated_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert product to dictionary."""
        return {
            **super().to_dict(),
            "name": self.name,
            "description": self.description,
            "price": str(self.price),
            "stock_quantity": self.stock_quantity,
            "available_stock": self.available_stock,
            "reserved_stock": self.reserved_stock,
            "sku": self.sku,
            "category": self.category.value,
            "weight_kg": self.weight_kg,
            "dimensions": self.dimensions,
            "is_active": self.is_active,
            "low_stock_threshold": self.low_stock_threshold,
            "stock_status": self.get_stock_status(),
            "deactivated_at": (
                self.deactivated_at.isoformat() if self.deactivated_at else None
            ),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Product":
        """Create product from dictionary."""
        price = Decimal(data["price"])

        category = ProductCategory(data.get("category", "other"))

        deactivated_at = None
        if data.get("deactivated_at"):
            deactivated_at = datetime.fromisoformat(data["deactivated_at"])

        return cls(
            id=data.get("id"),
            name=data["name"],
            description=data.get("description", ""),
            price=price,
            stock_quantity=data["stock_quantity"],
            sku=data.get("sku"),
            category=category,
            weight_kg=data.get("weight_kg"),
            dimensions=data.get("dimensions"),
            is_active=data.get("is_active", True),
            low_stock_threshold=data.get("low_stock_threshold", 10),
            deactivated_at=deactivated_at,
        )

    def __str__(self):
        return (
            f"Product(id={self.id}, name='{self.name}', "
            f"price={self.price}, stock={self.stock_quantity})"
        )
