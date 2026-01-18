"""Unit tests for OrderService."""

import pytest
from unittest.mock import Mock, create_autospec
from decimal import Decimal
from datetime import datetime

from src.udatracker.application.services.order_service import OrderService
from src.udatracker.domain.models.order import Order, OrderItem
from src.udatracker.domain.models.customer import Customer
from src.udatracker.domain.models.product import Product
from src.udatracker.infrastructure.repositories.order_repository import OrderRepository
from src.udatracker.infrastructure.repositories.customer_repository import (
    CustomerRepository,
)
from src.udatracker.infrastructure.repositories.product_repository import (
    ProductRepository,
)
from src.udatracker.domain.exceptions import (
    OrderValidationError,
    OrderStateError,
    InventoryError,
    RepositoryError,
)


class TestOrderService:
    """Test OrderService business logic."""

    @pytest.fixture
    def mock_order_repo(self):
        """Create a mock order repository."""
        return create_autospec(OrderRepository)

    @pytest.fixture
    def mock_customer_repo(self):
        """Create a mock customer repository."""
        return create_autospec(CustomerRepository)

    @pytest.fixture
    def mock_product_repo(self):
        """Create a mock product repository."""
        return create_autospec(ProductRepository)

    @pytest.fixture
    def order_service(self, mock_order_repo, mock_customer_repo, mock_product_repo):
        """Create OrderService with mocked dependencies."""
        return OrderService(mock_order_repo, mock_customer_repo, mock_product_repo)

    @pytest.fixture
    def sample_customer(self):
        """Create a sample customer."""
        return Customer(id=1, name="John Doe", email="john@example.com")

    @pytest.fixture
    def sample_product(self):
        """Create a sample product."""
        return Product(id=1, name="Laptop", price=Decimal("999.99"), stock_quantity=50)

    @pytest.fixture
    def sample_order_data(self):
        """Create sample order data."""
        return {
            "customer_id": 1,
            "items": [{"product_id": 1, "quantity": 2, "unit_price": "999.99"}],
            "shipping_address": "123 Main St, Anytown, USA",
        }

    def test_create_order_success(
        self,
        order_service,
        mock_customer_repo,
        mock_product_repo,
        mock_order_repo,
        sample_customer,
        sample_product,
        sample_order_data,
    ):
        """Test successful order creation."""
        # Arrange
        mock_customer_repo.get_by_id.return_value = sample_customer
        mock_product_repo.get_by_id.return_value = sample_product
        mock_order_repo.add.return_value = Mock(spec=Order)

        # Act
        order = order_service.create_order(sample_order_data)

        # Assert
        mock_customer_repo.get_by_id.assert_called_once_with(1)
        mock_product_repo.get_by_id.assert_called_once_with(1)
        mock_order_repo.add.assert_called_once()
        assert order is not None

    def test_create_order_customer_not_found(
        self, order_service, mock_customer_repo, sample_order_data
    ):
        """Test order creation when customer doesn't exist."""
        # Arrange
        mock_customer_repo.get_by_id.return_value = None

        # Act & Assert
        with pytest.raises(OrderValidationError) as exc:
            order_service.create_order(sample_order_data)

        assert "Customer not found" in str(exc.value)

    def test_create_order_product_not_found(
        self,
        order_service,
        mock_customer_repo,
        mock_product_repo,
        sample_customer,
        sample_order_data,
    ):
        """Test order creation when product doesn't exist."""
        # Arrange
        mock_customer_repo.get_by_id.return_value = sample_customer
        mock_product_repo.get_by_id.return_value = None

        # Act & Assert
        with pytest.raises(OrderValidationError) as exc:
            order_service.create_order(sample_order_data)

        assert "Product not found" in str(exc.value)

    def test_create_order_insufficient_stock(
        self,
        order_service,
        mock_customer_repo,
        mock_product_repo,
        sample_customer,
        sample_order_data,
    ):
        """Test order creation when insufficient stock."""
        # Arrange
        low_stock_product = Product(
            id=1, name="Laptop", price=Decimal("999.99"), stock_quantity=1
        )
        mock_customer_repo.get_by_id.return_value = sample_customer
        mock_product_repo.get_by_id.return_value = low_stock_product

        # Act & Assert
        with pytest.raises(InventoryError) as exc:
            order_service.create_order(sample_order_data)

        assert "Insufficient stock" in str(exc.value)

    def test_get_order_by_id_success(self, order_service, mock_order_repo):
        """Test getting order by ID."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        order = order_service.get_order(1)

        # Assert
        mock_order_repo.get_by_id.assert_called_once_with(1)
        assert order == mock_order

    def test_get_order_by_id_not_found(self, order_service, mock_order_repo):
        """Test getting non-existent order."""
        # Arrange
        mock_order_repo.get_by_id.return_value = None

        # Act & Assert
        with pytest.raises(OrderValidationError) as exc:
            order_service.get_order(999)

        assert "Order not found" in str(exc.value)

    def test_update_order_status_success(self, order_service, mock_order_repo):
        """Test updating order status."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "pending"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        result = order_service.update_order_status(1, "confirmed")

        # Assert
        mock_order.confirm.assert_called_once()
        mock_order_repo.update.assert_called_once_with(mock_order)
        assert result == mock_order

    def test_update_order_status_invalid_transition(
        self, order_service, mock_order_repo
    ):
        """Test invalid order status transition."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "delivered"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act & Assert
        with pytest.raises(OrderStateError) as exc:
            order_service.update_order_status(1, "cancelled")

        assert "Cannot transition" in str(exc.value)

    def test_cancel_order_success(self, order_service, mock_order_repo):
        """Test canceling an order."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "pending"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        result = order_service.cancel_order(1, "Customer request")

        # Assert
        mock_order.cancel.assert_called_once_with("Customer request")
        mock_order_repo.update.assert_called_once_with(mock_order)
        assert result == mock_order

    def test_cancel_delivered_order_fails(self, order_service, mock_order_repo):
        """Test canceling a delivered order should fail."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "delivered"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act & Assert
        with pytest.raises(OrderStateError) as exc:
            order_service.cancel_order(1, "Too late")

        assert "Cannot cancel" in str(exc.value)

    def test_add_item_to_order_success(
        self, order_service, mock_order_repo, mock_product_repo
    ):
        """Test adding item to order."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "pending"
        mock_order_repo.get_by_id.return_value = mock_order

        mock_product = Mock(spec=Product)
        mock_product.stock_quantity = 10
        mock_product_repo.get_by_id.return_value = mock_product

        item_data = {"product_id": 1, "quantity": 2}

        # Act
        result = order_service.add_item_to_order(1, item_data)

        # Assert
        mock_order.add_item.assert_called_once()
        mock_order_repo.update.assert_called_once_with(mock_order)
        assert result == mock_order

    def test_add_item_to_non_pending_order_fails(self, order_service, mock_order_repo):
        """Test adding item to non-pending order."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "confirmed"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act & Assert
        with pytest.raises(OrderStateError) as exc:
            order_service.add_item_to_order(1, {"product_id": 1, "quantity": 1})

        assert "Cannot modify order" in str(exc.value)

    def test_remove_item_from_order_success(self, order_service, mock_order_repo):
        """Test removing item from order."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "pending"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        result = order_service.remove_item_from_order(1, "SKU-001")

        # Assert
        mock_order.remove_item.assert_called_once_with("SKU-001")
        mock_order_repo.update.assert_called_once_with(mock_order)
        assert result == mock_order

    def test_apply_discount_to_order(self, order_service, mock_order_repo):
        """Test applying discount to order."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "pending"
        mock_order.total_amount = Decimal("100.00")
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        result = order_service.apply_discount(1, Decimal("10.00"))

        # Assert
        mock_order.apply_discount.assert_called_once_with(Decimal("10.00"))
        mock_order_repo.update.assert_called_once_with(mock_order)
        assert result == mock_order

    def test_apply_discount_exceeding_total_fails(self, order_service, mock_order_repo):
        """Test applying discount exceeding order total."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "pending"
        mock_order.total_amount = Decimal("50.00")
        mock_order.apply_discount.side_effect = OrderValidationError(
            "Discount too high"
        )
        mock_order_repo.get_by_id.return_value = mock_order

        # Act & Assert
        with pytest.raises(OrderValidationError) as exc:
            order_service.apply_discount(1, Decimal("100.00"))

        assert "Discount too high" in str(exc.value)

    def test_get_orders_by_customer(self, order_service, mock_order_repo):
        """Test getting orders by customer ID."""
        # Arrange
        mock_orders = [Mock(spec=Order), Mock(spec=Order)]
        mock_order_repo.find_by_customer_id.return_value = mock_orders

        # Act
        results = order_service.get_customer_orders(1)

        # Assert
        mock_order_repo.find_by_customer_id.assert_called_once_with(1)
        assert len(results) == 2

    def test_get_orders_by_status(self, order_service, mock_order_repo):
        """Test getting orders by status."""
        # Arrange
        mock_orders = [Mock(spec=Order)]
        mock_order_repo.find_by_status.return_value = mock_orders

        # Act
        results = order_service.get_orders_by_status("pending")

        # Assert
        mock_order_repo.find_by_status.assert_called_once_with("pending")
        assert len(results) == 1

    def test_get_order_statistics(self, order_service, mock_order_repo):
        """Test getting order statistics."""
        # Arrange
        stats = {
            "total_orders": 100,
            "pending_orders": 10,
            "completed_orders": 90,
            "completion_rate": 90.0,
        }
        mock_order_repo.get_order_statistics.return_value = stats

        # Act
        result = order_service.get_statistics()

        # Assert
        mock_order_repo.get_order_statistics.assert_called_once()
        assert result == stats

    def test_process_order_workflow(self, order_service, mock_order_repo):
        """Test complete order workflow."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "pending"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act - Process through workflow
        order_service.update_order_status(1, "confirmed")
        order_service.update_order_status(1, "processing")
        order_service.ship_order(1, "TRACK123")
        order_service.deliver_order(1)

        # Assert
        assert mock_order.confirm.called
        assert mock_order.process.called
        assert mock_order.ship.called
        assert mock_order.deliver.called
        assert mock_order_repo.update.call_count == 4

    def test_ship_order_success(self, order_service, mock_order_repo):
        """Test shipping an order."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "processing"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        result = order_service.ship_order(1, "TRACK123")

        # Assert
        mock_order.ship.assert_called_once_with("TRACK123")
        mock_order_repo.update.assert_called_once_with(mock_order)
        assert result == mock_order

    def test_deliver_order_success(self, order_service, mock_order_repo):
        """Test delivering an order."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.status = "shipped"
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        result = order_service.deliver_order(1)

        # Assert
        mock_order.deliver.assert_called_once()
        mock_order_repo.update.assert_called_once_with(mock_order)
        assert result == mock_order

    def test_calculate_order_total_with_tax(self, order_service, mock_order_repo):
        """Test calculating order total with tax."""
        # Arrange
        mock_order = Mock(spec=Order)
        mock_order.total_amount = Decimal("100.00")
        mock_order.calculate_tax.return_value = Decimal("8.25")
        mock_order_repo.get_by_id.return_value = mock_order

        # Act
        total, tax = order_service.calculate_order_total_with_tax(1)

        # Assert
        assert total == Decimal("108.25")
        assert tax == Decimal("8.25")
