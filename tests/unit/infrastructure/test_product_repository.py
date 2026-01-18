"""Unit tests for ProductRepository."""

import pytest
from unittest.mock import Mock
from decimal import Decimal

from src.udatracker.domain.models.product import Product, ProductCategory
from src.udatracker.infrastructure.repositories.product_repository import (
    ProductRepository,
)
from src.udatracker.infrastructure.repositories.base_repository import RepositoryError


class TestProductRepository:
    """Test ProductRepository implementation."""

    @pytest.fixture
    def mock_db_session(self):
        """Create a mock database session."""
        return Mock()

    @pytest.fixture
    def sample_product(self):
        """Create a sample product."""
        return Product(
            id=1,
            name="Laptop",
            description="High-performance laptop",
            price=Decimal("999.99"),
            stock_quantity=50,
            sku="LAP-001",
            category=ProductCategory.ELECTRONICS,
        )

    def test_find_products_by_category(self, mock_db_session, sample_product):
        """Test finding products by category."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_product
        ]

        # Act
        results = repo.find_by_category(ProductCategory.ELECTRONICS)

        # Assert
        assert len(results) == 1
        assert results[0].category == ProductCategory.ELECTRONICS

    def test_find_products_by_sku(self, mock_db_session, sample_product):
        """Test finding products by SKU."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            sample_product
        )

        # Act
        result = repo.find_by_sku("LAP-001")

        # Assert
        assert result == sample_product

    def test_find_products_in_stock(self, mock_db_session, sample_product):
        """Test finding products that are in stock."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_product
        ]

        # Act
        results = repo.find_in_stock()

        # Assert
        assert len(results) == 1
        assert results[0].stock_quantity > 0

    def test_find_products_low_stock(self, mock_db_session, sample_product):
        """Test finding products with low stock."""
        # Arrange
        low_stock_product = Product(
            id=2,
            name="Low Stock Item",
            price=Decimal("10.00"),
            stock_quantity=5,
            low_stock_threshold=10,
        )
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            low_stock_product
        ]
        repo = ProductRepository(mock_db_session)

        # Act
        results = repo.find_low_stock()

        # Assert
        assert len(results) == 1
        assert results[0].is_low_stock() is True

    def test_update_stock_quantity(self, mock_db_session, sample_product):
        """Test updating product stock quantity."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = (
            sample_product
        )

        # Act
        result = repo.update_stock(1, 25)

        # Assert
        assert result is True
        assert sample_product.stock_quantity == 25
        mock_db_session.commit.assert_called_once()

    def test_update_stock_quantity_not_found(self, mock_db_session):
        """Test updating stock for non-existent product."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.first.return_value = None

        # Act & Assert
        with pytest.raises(RepositoryError) as exc:
            repo.update_stock(999, 10)

        assert "Product not found" in str(exc.value)

    def test_bulk_update_prices(self, mock_db_session, sample_product):
        """Test bulk updating product prices."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        products = [sample_product]

        # Act
        updated = repo.bulk_update_prices(products, Decimal("1099.99"))

        # Assert
        assert updated == 1
        assert sample_product.price == Decimal("1099.99")
        mock_db_session.commit.assert_called_once()

    def test_search_products_by_name(self, mock_db_session, sample_product):
        """Test searching products by name."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_product
        ]

        # Act
        results = repo.search_by_name("laptop")

        # Assert
        assert len(results) == 1
        assert "laptop" in results[0].name.lower()

    def test_get_products_by_price_range(self, mock_db_session, sample_product):
        """Test getting products by price range."""
        # Arrange
        repo = ProductRepository(mock_db_session)
        mock_db_session.query.return_value.filter.return_value.all.return_value = [
            sample_product
        ]

        # Act
        results = repo.find_by_price_range(Decimal("500.00"), Decimal("1500.00"))

        # Assert
        assert len(results) == 1
        assert Decimal("500.00") <= results[0].price <= Decimal("1500.00")
