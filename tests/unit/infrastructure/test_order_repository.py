"""Unit tests for OrderRepository."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from decimal import Decimal
from datetime import datetime

from src.udatracker.domain.models.order import Order, OrderItem
from src.udatracker.domain.models.customer import Customer
from src.udatracker.infrastructure.repositories.order_repository import OrderRepository
from src.udatracker.infrastructure.repositories.base_repository import RepositoryError


class TestOrderRepository:
    """Test OrderRepository implementation."""

    @pytest.fixture
    def mock_db_session(self):
        """Create a mock database session."""
        return Mock()

    @pytest.fixture
    def sample_customer(self):
        """Create a sample customer."""
        return Customer(id=1, name="John Doe", email="john@example.com")

    @pytest.fixture
    def sample_order_items(self):
        """Create sample order items."""
        return [
            OrderItem(
                product_id=1,
                product_name="Product A",
                quantity=2,
                unit_price=Decimal("25.99"),
            )
        ]

    @pytest.fixture
    def sample_order(self, sample_customer, sample_order_items):
        """Create a sample order."""
        return Order(
            id=1,
            customer=sample_customer,
            items=sample_order_items,
            shipping_address="123 Main St",
        )

    def test_repository_initialization(self, mock_db_session):
        """Test repository initialization."""
        # Arrange & Act
        repo = OrderRepository(mock_db_session)

        # Assert
        assert repo.session == mock_db_session
        assert repo.model == Order

    def test_add_order(self, mock_db_session, sample_order):
        """Test adding an order to repository."""
        # Arrange
        repo = OrderRepository(mock_db_session)

        # Act
        result = repo.add(sample_order)

        # Assert
        mock_db_session.add.assert_called_once_with(sample_order)
        mock_db_session.commit.assert_called_once()
        assert result == sample_order

    def test_add_order_with_error(self, mock_db_session, sample_order):
        """Test adding an order when database error occurs."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.commit.side_effect = Exception("Database error")

        # Act & Assert
        with pytest.raises(RepositoryError) as exc:
            repo.add(sample_order)

        assert "Failed to add order" in str(exc.value)
        mock_db_session.rollback.assert_called_once()

    def test_get_order_by_id(self, mock_db_session, sample_order):
        """Test getting an order by ID."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            sample_order
        )

        # Act
        result = repo.get_by_id(1)

        # Assert
        assert result == sample_order
        mock_db_session.query.assert_called_once_with(Order)

    def test_get_order_by_id_not_found(self, mock_db_session):
        """Test getting a non-existent order."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = None

        # Act
        result = repo.get_by_id(999)

        # Assert
        assert result is None

    def test_get_all_orders(self, mock_db_session, sample_order):
        """Test getting all orders."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.all.return_value = [sample_order]

        # Act
        results = repo.get_all()

        # Assert
        assert len(results) == 1
        assert results[0] == sample_order

    def test_update_order(self, mock_db_session, sample_order):
        """Test updating an order."""
        # Arrange
        repo = OrderRepository(mock_db_session)

        # Act
        result = repo.update(sample_order)

        # Assert
        mock_db_session.commit.assert_called_once()
        assert result == sample_order

    def test_update_order_not_found(self, mock_db_session):
        """Test updating a non-existent order."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        order = Order(
            id=999,
            customer=Customer(id=1, name="Test", email="test@example.com"),
            items=[
                OrderItem(
                    product_id=1,
                    product_name="Test",
                    quantity=1,
                    unit_price=Decimal("10.00"),
                )
            ],
            shipping_address="Test",
        )

        # Act & Assert
        with pytest.raises(RepositoryError) as exc:
            repo.update(order)

        assert "Order not found" in str(exc.value)

    def test_delete_order(self, mock_db_session, sample_order):
        """Test deleting an order."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            sample_order
        )

        # Act
        result = repo.delete(1)

        # Assert
        assert result is True
        mock_db_session.delete.assert_called_once_with(sample_order)
        mock_db_session.commit.assert_called_once()

    def test_delete_order_not_found(self, mock_db_session):
        """Test deleting a non-existent order."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = None

        # Act
        result = repo.delete(999)

        # Assert
        assert result is False

    def test_find_orders_by_customer_id(self, mock_db_session, sample_order):
        """Test finding orders by customer ID."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_order
        ]

        # Act
        results = repo.find_by_customer_id(1)

        # Assert
        assert len(results) == 1
        assert results[0].customer.id == 1

    def test_find_orders_by_status(self, mock_db_session, sample_order):
        """Test finding orders by status."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_order
        ]

        # Act
        results = repo.find_by_status("pending")

        # Assert
        assert len(results) == 1
        assert results[0].status == "pending"

    def test_find_orders_by_date_range(self, mock_db_session, sample_order):
        """Test finding orders by date range."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 12, 31)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_order
        ]

        # Act
        results = repo.find_by_date_range(start_date, end_date)

        # Assert
        assert len(results) == 1

    def test_count_orders(self, mock_db_session):
        """Test counting orders."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.count.return_value = 5

        # Act
        count = repo.count()

        # Assert
        assert count == 5

    def test_exists_by_id(self, mock_db_session):
        """Test checking if order exists by ID."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            Mock()
        )

        # Act
        exists = repo.exists(1)

        # Assert
        assert exists is True

    def test_bulk_insert_orders(self, mock_db_session, sample_order):
        """Test bulk inserting orders."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        orders = [sample_order, sample_order]

        # Act
        results = repo.bulk_insert(orders)

        # Assert
        assert len(results) == 2
        assert mock_db_session.bulk_save_objects.called

    def test_get_with_pagination(self, mock_db_session, sample_order):
        """Test getting orders with pagination."""
        # Arrange
        repo = OrderRepository(mock_db_session)
        mock_db_session.query.return_value.limit.return_value.offset.return_value.all.return_value = [
            sample_order
        ]

        # Act
        results = repo.get_paginated(page=1, per_page=10)

        # Assert
        assert len(results) == 1
        mock_db_session.query.return_value.limit.assert_called_with(10)
        mock_db_session.query.return_value.offset.assert_called_with(0)
