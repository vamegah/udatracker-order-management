"""Integration tests for API routes."""

import pytest
import json
from unittest.mock import Mock, patch
from decimal import Decimal
from datetime import datetime

from src.udatracker.api.app import create_app
from src.udatracker.core.config import TestingConfig


class TestOrderAPI:
    """Test Order API endpoints."""

    @pytest.fixture
    def app(self):
        """Create Flask app for testing."""
        app = create_app(config_class=TestingConfig)
        app.config["TESTING"] = True
        return app

    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()

    @pytest.fixture
    def sample_order_data(self):
        """Sample order data for tests."""
        return {
            "customer_id": 1,
            "items": [{"product_id": 1, "quantity": 2, "unit_price": "99.99"}],
            "shipping_address": "123 Main St, Anytown, USA",
            "discount_code": "SAVE10",
        }

    @pytest.fixture
    def sample_order_response(self):
        """Sample order response."""
        return {
            "id": 1,
            "customer_id": 1,
            "status": "pending",
            "total_amount": "199.98",
            "items": [
                {
                    "product_id": 1,
                    "product_name": "Laptop",
                    "quantity": 2,
                    "unit_price": "99.99",
                    "total_price": "199.98",
                }
            ],
            "shipping_address": "123 Main St, Anytown, USA",
            "order_date": "2024-01-15T10:30:00",
            "created_at": "2024-01-15T10:30:00",
            "updated_at": "2024-01-15T10:30:00",
        }

    def test_create_order_success(
        self, client, sample_order_data, sample_order_response
    ):
        """Test successful order creation via API."""
        with patch("src.udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = sample_order_response
            mock_service.create_order.return_value = mock_order

            response = client.post(
                "/api/orders",
                data=json.dumps(sample_order_data),
                content_type="application/json",
            )

            assert response.status_code == 201
            data = json.loads(response.data)
            assert data["id"] == 1
            assert data["status"] == "pending"
            mock_service.create_order.assert_called_once_with(sample_order_data)

    def test_create_order_missing_required_fields(self, client):
        """Test order creation with missing required fields."""
        invalid_data = {
            "customer_id": 1,
            # Missing items and shipping_address
        }

        response = client.post(
            "/api/orders",
            data=json.dumps(invalid_data),
            content_type="application/json",
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data

    def test_create_order_invalid_json(self, client):
        """Test order creation with invalid JSON."""
        response = client.post(
            "/api/orders", data="invalid json", content_type="application/json"
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert "error" in data

    def test_get_order_success(self, client, sample_order_response):
        """Test getting an order by ID."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = sample_order_response
            mock_service.get_order.return_value = mock_order

            response = client.get("/api/orders/1")

            assert response.status_code == 200
            data = json.loads(response.data)
            assert data["id"] == 1
            mock_service.get_order.assert_called_once_with(1)

    def test_get_order_not_found(self, client):
        """Test getting a non-existent order."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_service.get_order.side_effect = Exception("Order not found")

            response = client.get("/api/orders/999")

            assert response.status_code == 404
            data = json.loads(response.data)
            assert "error" in data

    def test_update_order_status_success(self, client):
        """Test updating order status."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = {"status": "confirmed"}
            mock_service.update_order_status.return_value = mock_order

            update_data = {"status": "confirmed"}
            response = client.patch(
                "/api/orders/1/status",
                data=json.dumps(update_data),
                content_type="application/json",
            )

            assert response.status_code == 200
            mock_service.update_order_status.assert_called_once_with(1, "confirmed")

    def test_cancel_order_success(self, client):
        """Test canceling an order."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = {"status": "cancelled"}
            mock_service.cancel_order.return_value = mock_order

            cancel_data = {"reason": "Customer request"}
            response = client.post(
                "/api/orders/1/cancel",
                data=json.dumps(cancel_data),
                content_type="application/json",
            )

            assert response.status_code == 200
            mock_service.cancel_order.assert_called_once_with(1, "Customer request")

    def test_get_customer_orders(self, client, sample_order_response):
        """Test getting orders for a customer."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = sample_order_response
            mock_service.get_customer_orders.return_value = [mock_order]

            response = client.get("/api/customers/1/orders")

            assert response.status_code == 200
            data = json.loads(response.data)
            assert isinstance(data, list)
            assert len(data) == 1
            mock_service.get_customer_orders.assert_called_once_with(1)

    def test_get_orders_by_status(self, client, sample_order_response):
        """Test getting orders by status."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = sample_order_response
            mock_service.get_orders_by_status.return_value = [mock_order]

            response = client.get("/api/orders?status=pending")

            assert response.status_code == 200
            data = json.loads(response.data)
            assert isinstance(data, list)
            mock_service.get_orders_by_status.assert_called_once_with("pending")

    def test_ship_order_success(self, client):
        """Test shipping an order."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = {
                "status": "shipped",
                "tracking_number": "TRACK123",
            }
            mock_service.ship_order.return_value = mock_order

            ship_data = {"tracking_number": "TRACK123"}
            response = client.post(
                "/api/orders/1/ship",
                data=json.dumps(ship_data),
                content_type="application/json",
            )

            assert response.status_code == 200
            mock_service.ship_order.assert_called_once_with(1, "TRACK123")

    def test_deliver_order_success(self, client):
        """Test delivering an order."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = {"status": "delivered"}
            mock_service.deliver_order.return_value = mock_order

            response = client.post("/api/orders/1/deliver")

            assert response.status_code == 200
            mock_service.deliver_order.assert_called_once_with(1)

    def test_add_item_to_order(self, client):
        """Test adding item to order."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = {"id": 1}
            mock_service.add_item_to_order.return_value = mock_order

            item_data = {"product_id": 2, "quantity": 1, "unit_price": "49.99"}
            response = client.post(
                "/api/orders/1/items",
                data=json.dumps(item_data),
                content_type="application/json",
            )

            assert response.status_code == 200
            mock_service.add_item_to_order.assert_called_once_with(1, item_data)

    def test_remove_item_from_order(self, client):
        """Test removing item from order."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = {"id": 1}
            mock_service.remove_item_from_order.return_value = mock_order

            response = client.delete("/api/orders/1/items/SKU-001")

            assert response.status_code == 200
            mock_service.remove_item_from_order.assert_called_once_with(1, "SKU-001")

    def test_apply_discount_to_order(self, client):
        """Test applying discount to order."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            mock_order = Mock()
            mock_order.to_dict.return_value = {"discount_amount": "10.00"}
            mock_service.apply_discount.return_value = mock_order

            discount_data = {"discount_amount": "10.00"}
            response = client.post(
                "/api/orders/1/discount",
                data=json.dumps(discount_data),
                content_type="application/json",
            )

            assert response.status_code == 200
            mock_service.apply_discount.assert_called_once_with(1, Decimal("10.00"))

    def test_get_order_statistics(self, client):
        """Test getting order statistics."""
        with patch("udatracker.api.routes.orders.OrderService") as MockService:
            mock_service = MockService.return_value
            stats = {
                "total_orders": 100,
                "pending_orders": 10,
                "completed_orders": 90,
                "completion_rate": 90.0,
            }
            mock_service.get_statistics.return_value = stats

            response = client.get("/api/orders/statistics")

            assert response.status_code == 200
            data = json.loads(response.data)
            assert data["total_orders"] == 100
            mock_service.get_statistics.assert_called_once()


class TestProductAPI:
    """Test Product API endpoints."""

    @pytest.fixture
    def app(self):
        """Create Flask app for testing."""
        app = create_app(config_class=TestingConfig)
        app.config["TESTING"] = True
        return app

    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()

    @pytest.fixture
    def sample_product_data(self):
        """Sample product data."""
        return {
            "name": "Laptop",
            "description": "High-performance laptop",
            "price": "999.99",
            "stock_quantity": 50,
            "sku": "LAP-001",
            "category": "electronics",
        }

    def test_create_product_success(self, client, sample_product_data):
        """Test creating a product."""
        with patch("udatracker.api.routes.products.ProductService") as MockService:
            mock_service = MockService.return_value
            mock_product = Mock()
            mock_product.to_dict.return_value = {**sample_product_data, "id": 1}
            mock_service.create_product.return_value = mock_product

            response = client.post(
                "/api/products",
                data=json.dumps(sample_product_data),
                content_type="application/json",
            )

            assert response.status_code == 201
            mock_service.create_product.assert_called_once()


class TestCustomerAPI:
    """Test Customer API endpoints."""

    @pytest.fixture
    def app(self):
        """Create Flask app for testing."""
        app = create_app(config_class=TestingConfig)
        app.config["TESTING"] = True
        return app

    @pytest.fixture
    def client(self, app):
        """Create test client."""
        return app.test_client()

    @pytest.fixture
    def sample_customer_data(self):
        """Sample customer data."""
        return {
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-123-4567",
        }

    def test_create_customer_success(self, client, sample_customer_data):
        """Test creating a customer."""
        with patch("udatracker.api.routes.customers.CustomerService") as MockService:
            mock_service = MockService.return_value
            mock_customer = Mock()
            mock_customer.to_dict.return_value = {**sample_customer_data, "id": 1}
            mock_service.create_customer.return_value = mock_customer

            response = client.post(
                "/api/customers",
                data=json.dumps(sample_customer_data),
                content_type="application/json",
            )

            assert response.status_code == 201
            mock_service.create_customer.assert_called_once()
