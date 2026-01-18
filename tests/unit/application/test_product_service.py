from src.udatracker.application.services.product_service import ProductService
import pytest
from decimal import Decimal
from unittest.mock import MagicMock, patch
from src.udatracker.domain.models.product import Product, ProductCategory
from src.udatracker.domain.exceptions import ProductValidationError, InventoryError


def test_product_service_list():
    svc = ProductService()
    assert svc.list_products() == []

    @pytest.fixture
    def mock_product_repository():
        return MagicMock()

    @pytest.fixture
    def product_service(mock_product_repository):
        return ProductService(mock_product_repository)

    @pytest.fixture
    def sample_product():
        return Product(
            name="Test Product",
            description="A test product",
            price=Decimal("10.00"),
            stock_quantity=5,
            sku="SKU123",
            category=ProductCategory.ELECTRONICS,
            weight_kg=1.0,
            dimensions={"length": 10, "width": 5, "height": 2},
        )

    def test_create_product_success(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.add.return_value = sample_product
        product_data = {
            "name": "Test Product",
            "description": "A test product",
            "price": "10.00",
            "stock_quantity": 5,
            "sku": "SKU123",
            "category": "electronics",
            "weight_kg": 1.0,
            "dimensions": {"length": 10, "width": 5, "height": 2},
        }
        product = product_service.create_product(product_data)
        assert product.name == "Test Product"
        mock_product_repository.add.assert_called_once()

    def test_create_product_invalid_category_defaults_to_other(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.add.return_value = sample_product
        product_data = {
            "name": "Test Product",
            "price": "10.00",
            "category": "invalid_category",
        }
        product_service.create_product(product_data)
        args, kwargs = mock_product_repository.add.call_args
        assert args[0].category == ProductCategory.OTHER

    def test_get_product_success(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.get_by_id.return_value = sample_product
        product = product_service.get_product(1)
        assert product == sample_product
        mock_product_repository.get_by_id.assert_called_once_with(1)

    def test_get_product_not_found_raises(product_service, mock_product_repository):
        mock_product_repository.get_by_id.return_value = None
        with pytest.raises(ProductValidationError):
            product_service.get_product(999)

    def test_update_product_success(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.get_by_id.return_value = sample_product
        mock_product_repository.update.return_value = sample_product
        updated = product_service.update_product(
            1, {"name": "Updated", "price": "20.00"}
        )
        assert updated.name == "Updated"
        mock_product_repository.update.assert_called_once()

    def test_update_product_invalid_category_keeps_existing(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.get_by_id.return_value = sample_product
        mock_product_repository.update.return_value = sample_product
        product_service.update_product(1, {"category": "invalid"})
        assert sample_product.category == ProductCategory.ELECTRONICS

    def test_update_stock_success(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.get_by_id.return_value = sample_product
        mock_product_repository.update.return_value = sample_product
        updated = product_service.update_stock(1, 10)
        assert updated.stock_quantity == 10
        mock_product_repository.update.assert_called_once()

    def test_update_stock_negative_raises(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.get_by_id.return_value = sample_product
        with pytest.raises(InventoryError):
            product_service.update_stock(1, -5)

    def test_update_price_success(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.get_by_id.return_value = sample_product
        mock_product_repository.update.return_value = sample_product
        updated = product_service.update_price(1, Decimal("15.00"))
        assert updated.price == Decimal("15.00")
        mock_product_repository.update.assert_called_once()

    def test_get_all_products(product_service, mock_product_repository, sample_product):
        mock_product_repository.get_all.return_value = [sample_product]
        products = product_service.get_all_products()
        assert products == [sample_product]
        mock_product_repository.get_all.assert_called_once()

    def test_get_products_by_category_valid(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.find_by_category.return_value = [sample_product]
        products = product_service.get_products_by_category("electronics")
        assert products == [sample_product]
        mock_product_repository.find_by_category.assert_called_once_with(
            ProductCategory.ELECTRONICS
        )

    def test_get_products_by_category_invalid_defaults_to_other(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.find_by_category.return_value = [sample_product]
        products = product_service.get_products_by_category("invalid")
        assert products == [sample_product]
        mock_product_repository.find_by_category.assert_called_once_with(
            ProductCategory.OTHER
        )

    def test_get_products_by_price_range(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.find_by_price_range.return_value = [sample_product]
        products = product_service.get_products_by_price_range(
            Decimal("5.00"), Decimal("15.00")
        )
        assert products == [sample_product]
        mock_product_repository.find_by_price_range.assert_called_once()

    def test_search_products(product_service, mock_product_repository, sample_product):
        mock_product_repository.search_by_name.return_value = [sample_product]
        products = product_service.search_products("Test")
        assert products == [sample_product]
        mock_product_repository.search_by_name.assert_called_once_with("Test")

    def test_get_in_stock_products(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.find_in_stock.return_value = [sample_product]
        products = product_service.get_in_stock_products()
        assert products == [sample_product]
        mock_product_repository.find_in_stock.assert_called_once()

    def test_get_low_stock_products(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.find_low_stock.return_value = [sample_product]
        products = product_service.get_low_stock_products(3)
        assert products == [sample_product]
        mock_product_repository.find_low_stock.assert_called_once_with(3)

    def test_activate_product(product_service, mock_product_repository, sample_product):
        mock_product_repository.get_by_id.return_value = sample_product
        mock_product_repository.update.return_value = sample_product
        with patch.object(sample_product, "activate") as mock_activate:
            product_service.activate_product(1)
            mock_activate.assert_called_once()
            mock_product_repository.update.assert_called_once_with(sample_product)

    def test_deactivate_product(
        product_service, mock_product_repository, sample_product
    ):
        mock_product_repository.get_by_id.return_value = sample_product
        mock_product_repository.update.return_value = sample_product
        with patch.object(sample_product, "deactivate") as mock_deactivate:
            product_service.deactivate_product(1)
            mock_deactivate.assert_called_once()
            mock_product_repository.update.assert_called_once_with(sample_product)

    def test_get_statistics(product_service, mock_product_repository, sample_product):
        # Setup: 1 active, in stock, not low stock
        sample_product.is_active = True
        sample_product.is_in_stock = MagicMock(return_value=True)
        sample_product.is_low_stock = MagicMock(return_value=False)
        mock_product_repository.get_all.return_value = [sample_product]
        stats = product_service.get_statistics()
        assert stats["total_products"] == 1
        assert stats["active_products"] == 1
        assert stats["in_stock_products"] == 1
        assert stats["low_stock_products"] == 0
        assert stats["out_of_stock_products"] == 0
        assert (
            Decimal(stats["total_inventory_value"])
            == sample_product.price * sample_product.stock_quantity
        )
