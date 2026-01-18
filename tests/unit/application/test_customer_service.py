from src.udatracker.application.services.customer_service import CustomerService
import pytest
from unittest.mock import MagicMock
from src.udatracker.domain.models.customer import Customer


def test_customer_service_list():
    svc = CustomerService()
    assert svc.list_customers() == []

    @pytest.fixture
    def mock_customer_repository():
        return MagicMock()

    @pytest.fixture
    def customer_service(mock_customer_repository):
        return CustomerService(mock_customer_repository)

    def test_search_customers_returns_matching_customers(
        customer_service, mock_customer_repository
    ):
        mock_customers = [
            Customer(name="Alice Smith", email="alice@example.com"),
            Customer(name="Alicia Jones", email="alicia@example.com"),
        ]
        mock_customer_repository.search_by_name.return_value = mock_customers

        result = customer_service.search_customers("Ali")

        mock_customer_repository.search_by_name.assert_called_once_with("Ali")
        assert result == mock_customers

    def test_search_customers_returns_empty_list_when_no_match(
        customer_service, mock_customer_repository
    ):
        mock_customer_repository.search_by_name.return_value = []

        result = customer_service.search_customers("Nonexistent")

        mock_customer_repository.search_by_name.assert_called_once_with("Nonexistent")
        assert result == []
