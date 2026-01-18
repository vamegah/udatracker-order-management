"""Order domain model."""

from dataclasses import dataclass, field
from decimal import Decimal
from datetime import datetime
from typing import List, Optional, Dict, Any
import uuid

from udatracker.domain.models.base import BaseModel
from udatracker.domain.models.customer import Customer
from udatracker.domain.exceptions import OrderValidationError, OrderStateError


@dataclass(frozen=True, eq=True)
class OrderItem:
    """Value object representing an item in an order."""

    product_id: int
    product_name: str
    quantity: int
    unit_price: Decimal
    sku: Optional[str] = None

    def __post_init__(self):
        """Validate order item data."""
        if self.quantity <= 0:
            raise OrderValidationError("Quantity must be positive")
        if self.unit_price < Decimal("0"):
            raise OrderValidationError("Unit price cannot be negative")

    @property
    def total_price(self) -> Decimal:
        """Calculate total price for this item."""
        return self.unit_price * Decimal(str(self.quantity))

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "product_id": self.product_id,
            "product_name": self.product_name,
            "quantity": self.quantity,
            "unit_price": str(self.unit_price),
            "sku": self.sku,
            "total_price": str(self.total_price),
        }


class Order(BaseModel):
    """Order domain entity."""

    VALID_STATUSES = {
        "pending": ["confirmed", "cancelled"],
        "confirmed": ["processing", "cancelled"],
        "processing": ["shipped", "cancelled"],
        "shipped": ["delivered", "returned"],
        "delivered": ["returned"],
        "cancelled": [],
        "returned": [],
    }

    def __init__(
        self,
        customer: Customer,
        items: List[OrderItem],
        shipping_address: str,
        id: Optional[int] = None,
        status: str = "pending",
        discount_code: Optional[str] = None,
        tracking_number: Optional[str] = None,
        cancellation_reason: Optional[str] = None,
        delivery_date: Optional[datetime] = None,
    ):
        super().__init__(id)
        self.customer = customer
        self._items = items
        self.shipping_address = shipping_address
        self.status = status
        self.discount_code = discount_code
        self.tracking_number = tracking_number
        self.cancellation_reason = cancellation_reason
        self.delivery_date = delivery_date
        self.discount_amount = Decimal("0")
        self.order_date = datetime.utcnow()

        self._validate()

    def _validate(self):
        """Validate order data."""
        if not self._items:
            raise OrderValidationError("Order must have at least one item")
        if not self.shipping_address or not self.shipping_address.strip():
            raise OrderValidationError("Shipping address is required")
        if self.status not in self.VALID_STATUSES:
            raise OrderValidationError(f"Invalid status: {self.status}")

    @property
    def items(self) -> List[OrderItem]:
        """Get order items (read-only)."""
        return self._items.copy()

    @property
    def total_amount(self) -> Decimal:
        """Calculate total order amount."""
        subtotal = sum(item.total_price for item in self._items)
        return subtotal - self.discount_amount

    def add_item(self, item: OrderItem):
        """Add item to order."""
        if self.status != "pending":
            raise OrderStateError(
                f"Cannot modify order in {self.status} state. "
                "Only pending orders can be modified."
            )
        self._items.append(item)
        self.updated_at = datetime.utcnow()

    def remove_item(self, sku: str):
        """Remove item from order by SKU."""
        if self.status != "pending":
            raise OrderStateError(
                f"Cannot modify order in {self.status} state. "
                "Only pending orders can be modified."
            )

        for i, item in enumerate(self._items):
            if item.sku == sku:
                self._items.pop(i)
                self.updated_at = datetime.utcnow()
                return

        raise OrderValidationError(f"Item with SKU {sku} not found in order")

    def confirm(self):
        """Confirm the order."""
        self._validate_transition("confirmed")
        self.status = "confirmed"
        self.updated_at = datetime.utcnow()

    def process(self):
        """Process the order."""
        self._validate_transition("processing")
        self.status = "processing"
        self.updated_at = datetime.utcnow()

    def ship(self, tracking_number: str):
        """Ship the order."""
        self._validate_transition("shipped")
        self.status = "shipped"
        self.tracking_number = tracking_number
        self.updated_at = datetime.utcnow()

    def deliver(self):
        """Mark order as delivered."""
        self._validate_transition("delivered")
        self.status = "delivered"
        self.delivery_date = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def cancel(self, reason: Optional[str] = None):
        """Cancel the order."""
        self._validate_transition("cancelled")
        self.status = "cancelled"
        self.cancellation_reason = reason
        self.updated_at = datetime.utcnow()

    def _validate_transition(self, new_status: str):
        """Validate status transition."""
        if new_status not in self.VALID_STATUSES.get(self.status, []):
            raise OrderStateError(
                f"Cannot transition from {self.status} to {new_status}"
            )

    def apply_discount(self, discount_amount: Decimal):
        """Apply discount to order."""
        if discount_amount < Decimal("0"):
            raise OrderValidationError("Discount cannot be negative")

        subtotal = sum(item.total_price for item in self._items)
        if discount_amount > subtotal:
            raise OrderValidationError("Discount cannot exceed order total")

        self.discount_amount = discount_amount
        self.updated_at = datetime.utcnow()

    def calculate_tax(self, tax_rate: Decimal = Decimal("0.0825")) -> Decimal:
        """Calculate tax for the order."""
        return self.total_amount * tax_rate

    def to_dict(self) -> Dict[str, Any]:
        """Convert order to dictionary."""
        return {
            **super().to_dict(),
            "customer_id": self.customer.id,
            "items": [item.to_dict() for item in self._items],
            "shipping_address": self.shipping_address,
            "status": self.status,
            "total_amount": str(self.total_amount),
            "discount_code": self.discount_code,
            "discount_amount": str(self.discount_amount),
            "tracking_number": self.tracking_number,
            "cancellation_reason": self.cancellation_reason,
            "delivery_date": (
                self.delivery_date.isoformat() if self.delivery_date else None
            ),
            "order_date": self.order_date.isoformat() if self.order_date else None,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Order":
        """Create order from dictionary."""
        from udatracker.domain.models.customer import Customer

        customer_data = data.get("customer", {})
        customer = Customer(
            id=customer_data.get("id"),
            name=customer_data.get("name"),
            email=customer_data.get("email"),
        )

        items = []
        for item_data in data.get("items", []):
            item = OrderItem(
                product_id=item_data["product_id"],
                product_name=item_data["product_name"],
                quantity=item_data["quantity"],
                unit_price=Decimal(item_data["unit_price"]),
                sku=item_data.get("sku"),
            )
            items.append(item)

        return cls(
            id=data.get("id"),
            customer=customer,
            items=items,
            shipping_address=data["shipping_address"],
            status=data.get("status", "pending"),
            discount_code=data.get("discount_code"),
            tracking_number=data.get("tracking_number"),
            cancellation_reason=data.get("cancellation_reason"),
            delivery_date=(
                datetime.fromisoformat(data["delivery_date"])
                if data.get("delivery_date")
                else None
            ),
        )
