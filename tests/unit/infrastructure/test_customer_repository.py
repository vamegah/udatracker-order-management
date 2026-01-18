"""Unit tests for CustomerRepository."""

import pytest
from unittest.mock import Mock
from datetime import datetime

from src.udatracker.domain.models.customer import Customer
from src.udatracker.infrastructure.repositories.customer_repository import (
    CustomerRepository,
)
from src.udatracker.infrastructure.repositories.base_repository import RepositoryError


class TestCustomerRepository:
    """Test CustomerRepository implementation."""

    @pytest.fixture
    def mock_db_session(self):
        """Create a mock database session."""
        return Mock()

    @pytest.fixture
    def sample_customer(self):
        """Create a sample customer."""
        return Customer(
            id=1, name="John Doe", email="john@example.com", phone="+1-555-123-4567"
        )

    def test_find_customer_by_email(self, mock_db_session, sample_customer):
        """Test finding customer by email."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            sample_customer
        )

        # Act
        result = repo.find_by_email("john@example.com")

        # Assert
        assert result == sample_customer

    def test_find_active_customers(self, mock_db_session, sample_customer):
        """Test finding active customers."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_customer
        ]

        # Act
        results = repo.find_active()

        # Assert
        assert len(results) == 1
        assert results[0].is_active is True

    def test_find_customers_by_registration_date(
        self, mock_db_session, sample_customer
    ):
        """Test finding customers by registration date range."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        start_date = datetime(2024, 1, 1)
        end_date = datetime(2024, 12, 31)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_customer
        ]

        # Act
        results = repo.find_by_registration_date(start_date, end_date)

        # Assert
        assert len(results) == 1

    def test_update_customer_loyalty_points(self, mock_db_session, sample_customer):
        """Test updating customer loyalty points."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            sample_customer
        )

        # Act
        result = repo.update_loyalty_points(1, 150)

        # Assert
        assert result is True
        assert sample_customer.loyalty_points == 150
        mock_db_session.commit.assert_called_once()

    def test_deactivate_customer(self, mock_db_session, sample_customer):
        """Test deactivating a customer."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            sample_customer
        )

        # Act
        result = repo.deactivate(1)

        # Assert
        assert result is True
        assert sample_customer.is_active is False
        mock_db_session.commit.assert_called_once()

    def test_search_customers_by_name(self, mock_db_session, sample_customer):
        """Test searching customers by name."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_customer
        ]

        # Act
        results = repo.search_by_name("john")

        # Assert
        assert len(results) == 1
        assert "john" in results[0].name.lower()

    def test_get_top_customers_by_loyalty(self, mock_db_session, sample_customer):
        """Test getting top customers by loyalty points."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        mock_db_session.query.return_value.order_by.return_value.limit.return_value.all.return_value = [
            sample_customer
        ]

        # Act
        results = repo.get_top_by_loyalty_points(limit=10)

        # Assert
        assert len(results) == 1

    def test_get_customers_with_orders(self, mock_db_session, sample_customer):
        """Test getting customers who have placed orders."""
        # Arrange
        repo = CustomerRepository(mock_db_session)
        mock_db_session.query.return_value.join.return_value.group_by.return_value.all.return_value = [
            sample_customer
        ]

        # Act
        results = repo.get_with_orders()

        # Assert
        assert len(results) == 1
