"""Unit tests for Product domain model."""

import pytest
from decimal import Decimal
from datetime import datetime

from src.udatracker.domain.models.product import Product, ProductCategory
from src.udatracker.domain.exceptions import (
    ProductValidationError,
    InventoryError,
    PriceError,
)


class TestProductCategory:
    """Test ProductCategory enum."""

    def test_product_category_values(self):
        """Test product category enum values."""
        assert ProductCategory.ELECTRONICS.value == "electronics"
        assert ProductCategory.CLOTHING.value == "clothing"
        assert ProductCategory.BOOKS.value == "books"
        assert ProductCategory.HOME.value == "home"
        assert ProductCategory.SPORTS.value == "sports"
        assert ProductCategory.OTHER.value == "other"

    def test_product_category_from_string(self):
        """Test creating ProductCategory from string."""
        assert ProductCategory("electronics") == ProductCategory.ELECTRONICS
        assert ProductCategory("clothing") == ProductCategory.CLOTHING
        assert ProductCategory("other") == ProductCategory.OTHER

    def test_product_category_invalid_string(self):
        """Test that invalid string raises ValueError."""
        with pytest.raises(ValueError):
            ProductCategory("invalid_category")


class TestProduct:
    """Test Product domain model."""

    def test_product_creation_with_valid_data(self):
        """Test creating a product with valid data."""
        # Arrange & Act
        product = Product(
            name="Laptop",
            description="High-performance laptop",
            price=Decimal("999.99"),
            stock_quantity=50,
            sku="LAP-001",
            category=ProductCategory.ELECTRONICS,
            weight_kg=2.5,
            dimensions="15x10x1 inches",
        )

        # Assert
        assert product.name == "Laptop"
        assert product.description == "High-performance laptop"
        assert product.price == Decimal("999.99")
        assert product.stock_quantity == 50
        assert product.sku == "LAP-001"
        assert product.category == ProductCategory.ELECTRONICS
        assert product.weight_kg == 2.5
        assert product.dimensions == "15x10x1 inches"
        assert product.is_active is True
        assert product.created_at is not None

    def test_product_creation_with_minimal_data(self):
        """Test creating a product with only required fields."""
        # Arrange & Act
        product = Product(
            name="Basic Product", price=Decimal("10.00"), stock_quantity=0
        )

        # Assert
        assert product.name == "Basic Product"
        assert product.price == Decimal("10.00")
        assert product.stock_quantity == 0
        assert product.description == ""
        assert product.sku is None
        assert product.category == ProductCategory.OTHER
        assert product.is_active is True

    def test_product_creation_with_invalid_price(self):
        """Test that price must be positive."""
        # Arrange, Act & Assert
        with pytest.raises(ProductValidationError) as exc:
            Product(name="Test Product", price=Decimal("-10.00"), stock_quantity=10)

        assert "Price must be positive" in str(exc.value)

    def test_product_creation_with_invalid_stock(self):
        """Test that stock quantity cannot be negative."""
        # Arrange, Act & Assert
        with pytest.raises(ProductValidationError) as exc:
            Product(name="Test Product", price=Decimal("10.00"), stock_quantity=-5)

        assert "Stock quantity cannot be negative" in str(exc.value)

    def test_product_creation_with_empty_name(self):
        """Test that name cannot be empty."""
        # Arrange, Act & Assert
        with pytest.raises(ProductValidationError) as exc:
            Product(name="", price=Decimal("10.00"), stock_quantity=10)

        assert "Name cannot be empty" in str(exc.value)

    def test_product_sku_validation(self):
        """Test SKU validation."""
        # Test valid SKU
        product = Product(
            name="Test Product",
            price=Decimal("10.00"),
            stock_quantity=10,
            sku="ABC-123-XYZ",
        )
        assert product.sku == "ABC-123-XYZ"

        # Test invalid SKU format (should still work, just warn)
        product2 = Product(
            name="Test Product 2",
            price=Decimal("10.00"),
            stock_quantity=10,
            sku="invalid sku",
        )
        assert product2.sku == "invalid sku"

    def test_update_price(self):
        """Test updating product price."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act
        product.update_price(Decimal("120.00"))

        # Assert
        assert product.price == Decimal("120.00")
        assert product.updated_at is not None

    def test_update_price_invalid(self):
        """Test that price update with invalid value raises error."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act & Assert
        with pytest.raises(PriceError) as exc:
            product.update_price(Decimal("-10.00"))

        assert "Price must be positive" in str(exc.value)

    def test_apply_discount_percentage(self):
        """Test applying percentage discount to product."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act
        discounted_price = product.apply_discount(percentage=20)  # 20% off

        # Assert
        assert discounted_price == Decimal("80.00")
        assert product.price == Decimal("100.00")  # Original price unchanged

    def test_apply_discount_amount(self):
        """Test applying fixed amount discount to product."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act
        discounted_price = product.apply_discount(fixed_amount=Decimal("25.00"))

        # Assert
        assert discounted_price == Decimal("75.00")

    def test_apply_discount_both_methods(self):
        """Test that discount with both methods raises error."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act & Assert
        with pytest.raises(ProductValidationError) as exc:
            product.apply_discount(percentage=10, fixed_amount=Decimal("5.00"))

        assert "Use either percentage or fixed amount" in str(exc.value)

    def test_apply_discount_invalid_percentage(self):
        """Test that invalid percentage raises error."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act & Assert
        with pytest.raises(ProductValidationError) as exc:
            product.apply_discount(percentage=150)  # More than 100%

        assert "Discount percentage must be between 0 and 100" in str(exc.value)

    def test_apply_discount_negative_amount(self):
        """Test that negative fixed amount raises error."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act & Assert
        with pytest.raises(ProductValidationError) as exc:
            product.apply_discount(fixed_amount=Decimal("-10.00"))

        assert "Discount amount cannot be negative" in str(exc.value)

    def test_increase_stock(self):
        """Test increasing product stock."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act
        product.increase_stock(15)

        # Assert
        assert product.stock_quantity == 25

    def test_increase_stock_invalid(self):
        """Test that increasing stock with negative amount raises error."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act & Assert
        with pytest.raises(InventoryError) as exc:
            product.increase_stock(-5)

        assert "Increase amount must be positive" in str(exc.value)

    def test_decrease_stock(self):
        """Test decreasing product stock."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=50
        )

        # Act
        product.decrease_stock(20)

        # Assert
        assert product.stock_quantity == 30

    def test_decrease_stock_insufficient(self):
        """Test that decreasing stock below zero raises error."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act & Assert
        with pytest.raises(InventoryError) as exc:
            product.decrease_stock(15)

        assert "Insufficient stock" in str(exc.value)
        assert "Available: 10" in str(exc.value)

    def test_decrease_stock_invalid(self):
        """Test that decreasing stock with negative amount raises error."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act & Assert
        with pytest.raises(InventoryError) as exc:
            product.decrease_stock(-5)

        assert "Decrease amount must be positive" in str(exc.value)

    def test_check_stock_availability(self):
        """Test checking stock availability."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=25
        )

        # Act & Assert
        assert product.is_in_stock() is True
        assert product.is_in_stock(10) is True
        assert product.is_in_stock(25) is True
        assert product.is_in_stock(30) is False

    def test_product_deactivation(self):
        """Test deactivating a product."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )

        # Act
        product.deactivate()

        # Assert
        assert product.is_active is False
        assert product.deactivated_at is not None

    def test_product_reactivation(self):
        """Test reactivating a product."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )
        product.deactivate()

        # Act
        product.activate()

        # Assert
        assert product.is_active is True
        assert product.deactivated_at is None

    def test_cannot_modify_inactive_product(self):
        """Test that inactive product cannot be modified."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=10
        )
        product.deactivate()

        # Act & Assert
        with pytest.raises(ProductValidationError) as exc:
            product.update_price(Decimal("120.00"))

        assert "Cannot modify inactive product" in str(exc.value)

    def test_update_product_description(self):
        """Test updating product description."""
        # Arrange
        product = Product(
            name="Test Product",
            price=Decimal("100.00"),
            stock_quantity=10,
            description="Old description",
        )

        # Act
        product.update_description("New and improved description")

        # Assert
        assert product.description == "New and improved description"

    def test_update_product_category(self):
        """Test updating product category."""
        # Arrange
        product = Product(
            name="Test Product",
            price=Decimal("100.00"),
            stock_quantity=10,
            category=ProductCategory.OTHER,
        )

        # Act
        product.update_category(ProductCategory.ELECTRONICS)

        # Assert
        assert product.category == ProductCategory.ELECTRONICS

    def test_product_to_dict(self):
        """Test product serialization to dictionary."""
        # Arrange
        product = Product(
            id=1,
            name="Laptop",
            description="High-performance laptop",
            price=Decimal("999.99"),
            stock_quantity=50,
            sku="LAP-001",
            category=ProductCategory.ELECTRONICS,
            weight_kg=2.5,
            dimensions="15x10x1 inches",
        )

        # Act
        product_dict = product.to_dict()

        # Assert
        assert product_dict["id"] == 1
        assert product_dict["name"] == "Laptop"
        assert product_dict["description"] == "High-performance laptop"
        assert product_dict["price"] == "999.99"
        assert product_dict["stock_quantity"] == 50
        assert product_dict["sku"] == "LAP-001"
        assert product_dict["category"] == "electronics"
        assert product_dict["weight_kg"] == 2.5
        assert product_dict["dimensions"] == "15x10x1 inches"
        assert product_dict["is_active"] is True

    def test_product_from_dict(self):
        """Test creating product from dictionary."""
        # Arrange
        product_data = {
            "id": 1,
            "name": "Laptop",
            "description": "High-performance laptop",
            "price": "999.99",
            "stock_quantity": 50,
            "sku": "LAP-001",
            "category": "electronics",
            "weight_kg": 2.5,
            "dimensions": "15x10x1 inches",
            "is_active": True,
        }

        # Act
        product = Product.from_dict(product_data)

        # Assert
        assert product.id == 1
        assert product.name == "Laptop"
        assert product.price == Decimal("999.99")
        assert product.category == ProductCategory.ELECTRONICS
        assert product.is_active is True

    def test_product_low_stock_warning(self):
        """Test low stock warning."""
        # Arrange - Set low stock threshold to 10
        product = Product(
            name="Test Product",
            price=Decimal("100.00"),
            stock_quantity=5,
            low_stock_threshold=10,
        )

        # Act & Assert
        assert product.is_low_stock() is True
        assert product.get_stock_status() == "low"

        # Increase stock above threshold
        product.increase_stock(10)
        assert product.is_low_stock() is False
        assert product.get_stock_status() == "in_stock"

        # Set stock to zero
        product.decrease_stock(15)
        assert product.get_stock_status() == "out_of_stock"

    def test_product_reserve_stock(self):
        """Test reserving stock for an order."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=50
        )

        # Act
        product.reserve_stock(10, "order-123")

        # Assert
        assert product.stock_quantity == 40
        assert product.reserved_stock == 10
        assert len(product._reservations) == 1
        assert product._reservations[0]["order_id"] == "order-123"

    def test_product_release_reserved_stock(self):
        """Test releasing reserved stock."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=50
        )
        product.reserve_stock(10, "order-123")

        # Act
        product.release_reserved_stock("order-123")

        # Assert
        assert product.stock_quantity == 50
        assert product.reserved_stock == 0
        assert len(product._reservations) == 0

    def test_product_commit_reserved_stock(self):
        """Test committing reserved stock."""
        # Arrange
        product = Product(
            name="Test Product", price=Decimal("100.00"), stock_quantity=50
        )
        product.reserve_stock(10, "order-123")

        # Act
        product.commit_reserved_stock("order-123")

        # Assert
        assert product.stock_quantity == 40
        assert product.reserved_stock == 0
        assert product._reservations[0]["status"] == "committed"

    def test_product_str_representation(self):
        """Test string representation of product."""
        # Arrange
        product = Product(name="Laptop", price=Decimal("999.99"), stock_quantity=10)

        # Act
        str_repr = str(product)

        # Assert
        assert "Laptop" in str_repr
        assert "999.99" in str_repr
        assert "10" in str_repr
