"""Integration tests for services with real repositories."""

import pytest
from decimal import Decimal
from datetime import datetime, timedelta

from src.udatracker.core.database import db
from src.udatracker.api.app import create_app
from src.udatracker.core.config import TestingConfig
from src.udatracker.application.services.order_service import OrderService
from src.udatracker.application.services.product_service import ProductService
from src.udatracker.application.services.customer_service import CustomerService
from src.udatracker.infrastructure.repositories.order_repository import OrderRepository
from src.udatracker.infrastructure.repositories.product_repository import (
    ProductRepository,
)
from src.udatracker.infrastructure.repositories.customer_repository import (
    CustomerRepository,
)
from src.udatracker.domain.models.product import ProductCategory


class TestServicesIntegration:
    """Integration tests for services."""

    @pytest.fixture
    def app(self):
        """Create Flask app with in-memory database."""
        app = create_app(config_class=TestingConfig)
        with app.app_context():
            db.create_all()
            yield app
            db.drop_all()

    @pytest.fixture
    def order_service(self, app):
        """Create OrderService with real repositories."""
        with app.app_context():
            order_repo = OrderRepository(db.session)
            customer_repo = CustomerRepository(db.session)
            product_repo = ProductRepository(db.session)
            yield OrderService(order_repo, customer_repo, product_repo)

    @pytest.fixture
    def product_service(self, app):
        """Create ProductService with real repository."""
        with app.app_context():
            product_repo = ProductRepository(db.session)
            yield ProductService(product_repo)

    @pytest.fixture
    def customer_service(self, app):
        """Create CustomerService with real repository."""
        with app.app_context():
            customer_repo = CustomerRepository(db.session)
            yield CustomerService(customer_repo)

    @pytest.fixture
    def sample_customer(self, customer_service):
        """Create a sample customer."""
        customer_data = {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-123-4567",
        }
        return customer_service.create_customer(customer_data)

    @pytest.fixture
    def sample_product(self, product_service):
        """Create a sample product."""
        product_data = {
            "name": "Test Product",
            "description": "A test product",
            "price": "99.99",
            "stock_quantity": 50,
            "sku": "TEST-001",
            "category": "electronics",
        }
        return product_service.create_product(product_data)

    def test_full_order_workflow(
        self,
        order_service,
        customer_service,
        product_service,
        sample_customer,
        sample_product,
    ):
        """Test complete order workflow from creation to delivery."""
        # Create order
        order_data = {
            "customer_id": sample_customer.id,
            "items": [
                {
                    "product_id": sample_product.id,
                    "quantity": 2,
                    "unit_price": str(sample_product.price),
                }
            ],
            "shipping_address": "123 Main St, Anytown, USA",
        }

        # Step 1: Create order
        order = order_service.create_order(order_data)
        assert order.status == "pending"
        assert order.total_amount == Decimal("199.98")  # 2 * 99.99

        # Step 2: Confirm order
        order = order_service.update_order_status(order.id, "confirmed")
        assert order.status == "confirmed"

        # Step 3: Process order
        order = order_service.update_order_status(order.id, "processing")
        assert order.status == "processing"

        # Step 4: Ship order
        order = order_service.ship_order(order.id, "TRACK123")
        assert order.status == "shipped"
        assert order.tracking_number == "TRACK123"

        # Step 5: Deliver order
        order = order_service.deliver_order(order.id)
        assert order.status == "delivered"
        assert order.delivery_date is not None

        # Verify product stock was updated
        updated_product = product_service.get_product(sample_product.id)
        assert updated_product.stock_quantity == 48  # 50 - 2

    def test_order_with_multiple_items(
        self, order_service, customer_service, product_service, sample_customer
    ):
        """Test order with multiple items."""
        # Create multiple products
        product1_data = {"name": "Product A", "price": "25.99", "stock_quantity": 100}
        product1 = product_service.create_product(product1_data)

        product2_data = {"name": "Product B", "price": "15.50", "stock_quantity": 50}
        product2 = product_service.create_product(product2_data)

        # Create order with multiple items
        order_data = {
            "customer_id": sample_customer.id,
            "items": [
                {
                    "product_id": product1.id,
                    "quantity": 2,
                    "unit_price": str(product1.price),
                },
                {
                    "product_id": product2.id,
                    "quantity": 1,
                    "unit_price": str(product2.price),
                },
            ],
            "shipping_address": "123 Main St",
        }

        order = order_service.create_order(order_data)
        assert len(order.items) == 2
        expected_total = (2 * Decimal("25.99")) + Decimal("15.50")
        assert order.total_amount == expected_total

    def test_order_cancellation_releases_stock(
        self,
        order_service,
        customer_service,
        product_service,
        sample_customer,
        sample_product,
    ):
        """Test that cancelling an order releases reserved stock."""
        # Create order
        order_data = {
            "customer_id": sample_customer.id,
            "items": [
                {
                    "product_id": sample_product.id,
                    "quantity": 10,
                    "unit_price": str(sample_product.price),
                }
            ],
            "shipping_address": "123 Main St",
        }

        order = order_service.create_order(order_data)
        assert order.status == "pending"

        # Verify stock was reserved
        updated_product = product_service.get_product(sample_product.id)
        assert updated_product.available_stock == 40  # 50 - 10 reserved

        # Cancel order
        order = order_service.cancel_order(order.id, "Changed mind")
        assert order.status == "cancelled"

        # Verify stock was released
        final_product = product_service.get_product(sample_product.id)
        assert final_product.available_stock == 50  # All stock available again

    def test_customer_loyalty_points(self, customer_service):
        """Test customer loyalty points management."""
        # Create customer
        customer_data = {"name": "Loyal Customer", "email": "loyal@example.com"}
        customer = customer_service.create_customer(customer_data)
        assert customer.loyalty_points == 0

        # Add points
        customer = customer_service.add_loyalty_points(customer.id, 100)
        assert customer.loyalty_points == 100

        # Deduct points
        customer = customer_service.deduct_loyalty_points(customer.id, 30)
        assert customer.loyalty_points == 70

        # Cannot deduct more than available
        with pytest.raises(Exception):
            customer_service.deduct_loyalty_points(customer.id, 100)

    def test_product_discount_calculation(self, product_service):
        """Test product discount calculations."""
        product_data = {
            "name": "Discounted Product",
            "price": "100.00",
            "stock_quantity": 10,
        }
        product = product_service.create_product(product_data)

        # Test percentage discount
        discounted_price = product.apply_discount(percentage=20)
        assert discounted_price == Decimal("80.00")  # 20% off

        # Test fixed amount discount
        discounted_price = product.apply_discount(fixed_amount=Decimal("25.00"))
        assert discounted_price == Decimal("75.00")  # $25 off

    def test_order_statistics(
        self,
        order_service,
        customer_service,
        product_service,
        sample_customer,
        sample_product,
    ):
        """Test order statistics calculation."""
        # Create multiple orders
        for i in range(5):
            order_data = {
                "customer_id": sample_customer.id,
                "items": [
                    {
                        "product_id": sample_product.id,
                        "quantity": 1,
                        "unit_price": str(sample_product.price),
                    }
                ],
                "shipping_address": f"{i} Test St",
            }
            order = order_service.create_order(order_data)

            # Confirm some orders
            if i < 3:
                order_service.update_order_status(order.id, "confirmed")

            # Deliver some orders
            if i < 2:
                order_service.update_order_status(order.id, "processing")
                order_service.ship_order(order.id, f"TRACK{i}")
                order_service.deliver_order(order.id)

        # Get statistics
        stats = order_service.get_statistics()
        assert stats["total_orders"] >= 5
        assert stats["completed_orders"] >= 2
        assert "completion_rate" in stats

    def test_low_stock_alert(self, product_service):
        """Test low stock detection."""
        # Create product with low stock
        product_data = {
            "name": "Low Stock Item",
            "price": "10.00",
            "stock_quantity": 5,
            "low_stock_threshold": 10,
        }
        product = product_service.create_product(product_data)

        assert product.is_low_stock() is True
        assert product.get_stock_status() == "low"

        # Increase stock
        product = product_service.update_stock(product.id, 20)
        assert product.is_low_stock() is False
        assert product.get_stock_status() == "in_stock"
