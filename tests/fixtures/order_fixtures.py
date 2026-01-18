"""Test fixtures for orders."""

import pytest
from decimal import Decimal
from src.udatracker.domain.models.order import Order, OrderItem
from src.udatracker.domain.models.customer import Customer
from src.udatracker.domain.models.product import Product, ProductCategory


@pytest.fixture
def sample_customer():
    """Create a sample customer for testing."""
    return Customer(
        id=1, name="John Doe", email="john.doe@example.com", phone="+1-555-123-4567"
    )


@pytest.fixture
def sample_product():
    """Create a sample product for testing."""
    return Product(
        id=1,
        name="Test Product",
        description="A test product",
        price=Decimal("29.99"),
        stock_quantity=100,
        sku="TEST-001",
        category=ProductCategory.ELECTRONICS,
    )


@pytest.fixture
def sample_order_item():
    """Create a sample order item."""
    return OrderItem(
        product_id=1,
        product_name="Test Product",
        quantity=2,
        unit_price=Decimal("25.99"),
        sku="TEST-001",
    )


@pytest.fixture
def sample_order(sample_customer, sample_order_item):
    """Create a sample order."""
    return Order(
        id=1,
        customer=sample_customer,
        items=[sample_order_item],
        shipping_address="123 Main St, Anytown, USA",
    )


@pytest.fixture
def order_with_multiple_items(sample_customer):
    """Create an order with multiple items."""
    items = [
        OrderItem(
            product_id=1,
            product_name="Product A",
            quantity=2,
            unit_price=Decimal("25.99"),
            sku="ITEM-001",
        ),
        OrderItem(
            product_id=2,
            product_name="Product B",
            quantity=1,
            unit_price=Decimal("15.50"),
            sku="ITEM-002",
        ),
        OrderItem(
            product_id=3,
            product_name="Product C",
            quantity=3,
            unit_price=Decimal("9.99"),
            sku="ITEM-003",
        ),
    ]

    return Order(
        id=2,
        customer=sample_customer,
        items=items,
        shipping_address="456 Oak Ave, Othertown, USA",
    )
