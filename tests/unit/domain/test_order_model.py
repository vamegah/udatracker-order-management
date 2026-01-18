import pytest
from datetime import datetime
from decimal import Decimal

from src.udatracker.domain.models.order import Order, OrderItem
from src.udatracker.domain.exceptions import OrderValidationError, OrderStateError


class TestOrder:
    """Test Order domain model."""

    def test_order_creation_with_valid_data(self, sample_customer, sample_order_item):
        """Test creating an order with valid data."""
        # Arrange
        items = [
            sample_order_item,
            OrderItem(
                product_id=1,
                product_name="Product A",
                quantity=2,
                unit_price=Decimal("25.99"),
            ),
            OrderItem(
                product_id=2,
                product_name="Product B",
                quantity=1,
                unit_price=Decimal("15.50"),
            ),
        ]

        # Act
        order = Order(
            customer=sample_customer,
            items=items,
            shipping_address="123 Main St, Anytown, USA",
        )

        # Assert
        assert order.customer == sample_customer
        assert len(order.items) == 3
        assert order.shipping_address == "123 Main St, Anytown, USA"
        assert order.status == "pending"
        assert (
            order.total_amount == Decimal("67.48") + sample_order_item.total_price
        )  # Adjust as needed
        assert order.order_date is not None
        assert isinstance(order.order_date, datetime)

    def test_order_creation_with_empty_items(self, sample_customer):
        """Test that order must have at least one item."""
        # Act & Assert
        with pytest.raises(OrderValidationError) as exc:
            Order(customer=sample_customer, items=[], shipping_address="123 Main St")

        assert "Order must have at least one item" in str(exc.value)

    def test_order_status_transitions(self, sample_customer, sample_order_item):
        """Test valid order status transitions."""
        # Arrange
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )

        # Act & Assert - Valid transitions
        order.confirm()
        assert order.status == "confirmed"

        order.process()
        assert order.status == "processing"

        order.ship("TRACK123")
        assert order.status == "shipped"
        assert order.tracking_number == "TRACK123"

        order.deliver()
        assert order.status == "delivered"
        assert order.delivery_date is not None

    def test_invalid_status_transition_from_delivered(
        self, sample_customer, sample_order_item
    ):
        """Test that delivered order cannot change status."""
        # Arrange
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )

        # Transition to delivered
        order.confirm()
        order.process()
        order.ship("TRACK123")
        order.deliver()

        # Act & Assert
        with pytest.raises(OrderStateError) as exc:
            order.cancel()

        assert "Cannot cancel a delivered order" in str(exc.value)

    def test_order_cancellation(self, sample_customer, sample_order_item):
        """Test order cancellation logic."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )
        order.confirm()
        order.cancel()
        assert order.status == "cancelled"
        assert order.cancellation_reason is None

    def test_order_cancellation_with_reason(self, sample_customer, sample_order_item):
        """Test order cancellation with reason."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )
        order.cancel(reason="Customer request")
        assert order.status == "cancelled"
        assert order.cancellation_reason == "Customer request"

    def test_add_item_to_order(self, sample_customer, sample_order_item):
        """Test adding items to an existing order."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )
        new_item = OrderItem(
            product_id=2,
            product_name="Product B",
            quantity=1,
            unit_price=Decimal("15.50"),
        )
        order.add_item(new_item)
        assert len(order.items) == 2
        assert order.total_amount == sample_order_item.total_price + Decimal("15.50")

    def test_cannot_add_item_to_non_pending_order(
        self, sample_customer, sample_order_item
    ):
        """Test that items can only be added to pending orders."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )
        order.confirm()  # Change status from pending
        new_item = OrderItem(
            product_id=2,
            product_name="Product B",
            quantity=1,
            unit_price=Decimal("15.50"),
        )
        with pytest.raises(OrderStateError) as exc:
            order.add_item(new_item)
        assert "Cannot modify order" in str(exc.value)
        assert "confirmed" in str(exc.value)

    def test_remove_item_from_order(self, sample_customer):
        """Test removing items from an order."""
        item1 = OrderItem(
            product_id=1,
            product_name="Product A",
            quantity=2,
            unit_price=Decimal("25.99"),
            sku="ITEM-001",
        )
        item2 = OrderItem(
            product_id=2,
            product_name="Product B",
            quantity=1,
            unit_price=Decimal("15.50"),
            sku="ITEM-002",
        )
        order = Order(
            customer=sample_customer,
            items=[item1, item2],
            shipping_address="123 Main St",
        )
        order.remove_item("ITEM-002")
        assert len(order.items) == 1
        assert order.items[0].sku == "ITEM-001"
        assert order.total_amount == Decimal("51.98")  # 2 * 25.99

    def test_calculate_tax(self, sample_customer, sample_order_item):
        """Test tax calculation."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St, CA, USA",  # California has tax
        )
        tax = order.calculate_tax()
        assert tax > Decimal("0")
        expected_tax = sample_order_item.total_price * Decimal("0.0825")
        assert tax == expected_tax.quantize(Decimal("0.01"))

    def test_order_with_discount(self, sample_customer, sample_order_item):
        """Test order with discount applied."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
            discount_code="SAVE10",
        )
        order.apply_discount(Decimal("10.00"))  # $10 discount
        assert order.total_amount == sample_order_item.total_price - Decimal("10.00")
        assert order.discount_amount == Decimal("10.00")

    def test_discount_cannot_exceed_total(self, sample_customer, sample_order_item):
        """Test that discount cannot make total negative."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )
        with pytest.raises(OrderValidationError) as exc:
            order.apply_discount(sample_order_item.total_price + Decimal("1.00"))
        assert "Discount cannot exceed order total" in str(exc.value)

    def test_order_returns_valid_json(self, sample_customer, sample_order_item):
        """Test order serialization to dict."""
        order = Order(
            customer=sample_customer,
            items=[sample_order_item],
            shipping_address="123 Main St",
        )
        order_dict = order.to_dict()
        assert isinstance(order_dict, dict)
        assert order_dict["customer_id"] == sample_customer.id
        assert order_dict["status"] == "pending"
        assert len(order_dict["items"]) == 1
        assert order_dict["total_amount"] == str(sample_order_item.total_price)

    def test_order_from_dict(self):
        """Test creating order from dictionary."""
        order_data = {
            "customer": {"id": 1, "name": "John Doe", "email": "john@example.com"},
            "items": [
                {
                    "product_id": 1,
                    "product_name": "Product",
                    "quantity": 2,
                    "unit_price": "25.99",
                    "sku": "TEST-001",
                }
            ],
            "shipping_address": "123 Main St",
            "status": "pending",
        }
        order = Order.from_dict(order_data)
        assert order.customer.id == 1
        assert len(order.items) == 1
        assert order.items[0].quantity == 2
        assert order.status == "pending"
