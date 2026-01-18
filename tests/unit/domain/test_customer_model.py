"""Unit tests for Customer domain model."""

import pytest
from datetime import datetime
import re

from src.udatracker.domain.models.customer import Customer
from src.udatracker.domain.exceptions import CustomerValidationError


class TestCustomer:
    """Test Customer domain model."""

    def test_customer_creation_with_valid_data(self):
        """Test creating a customer with valid data."""
        # Arrange & Act
        customer = Customer(
            name="John Doe", email="john.doe@example.com", phone="+1-555-123-4567"
        )

        # Assert
        assert customer.name == "John Doe"
        assert customer.email == "john.doe@example.com"
        assert customer.phone == "+1-555-123-4567"
        assert customer.is_active is True
        assert isinstance(customer.created_at, datetime)
        assert customer.updated_at is not None

    def test_customer_creation_with_minimal_data(self):
        """Test creating a customer with only required fields."""
        # Arrange & Act
        customer = Customer(name="Jane Smith", email="jane@example.com")

        # Assert
        assert customer.name == "Jane Smith"
        assert customer.email == "jane@example.com"
        assert customer.phone is None
        assert customer.is_active is True

    def test_customer_creation_with_invalid_email(self):
        """Test that invalid email raises validation error."""
        # Arrange, Act & Assert
        with pytest.raises(CustomerValidationError) as exc:
            Customer(name="John Doe", email="invalid-email")

        assert "Invalid email format" in str(exc.value)

    def test_customer_creation_with_empty_name(self):
        """Test that name cannot be empty."""
        # Arrange, Act & Assert
        with pytest.raises(CustomerValidationError) as exc:
            Customer(name="", email="john@example.com")

        assert "Name cannot be empty" in str(exc.value)

    def test_customer_creation_with_invalid_phone(self):
        """Test that invalid phone format raises validation error."""
        # Arrange, Act & Assert
        with pytest.raises(CustomerValidationError) as exc:
            Customer(name="John Doe", email="john@example.com", phone="invalid-phone")

        assert "Invalid phone number format" in str(exc.value)

    def test_valid_phone_formats(self):
        """Test various valid phone formats."""
        valid_phones = [
            "+1-555-123-4567",
            "+44 20 7946 0958",
            "+33 1 23 45 67 89",
            "555-123-4567",  # Local format
            "(555) 123-4567",
            "5551234567",
        ]

        for phone in valid_phones:
            customer = Customer(
                name="Test Customer", email="test@example.com", phone=phone
            )
            assert customer.phone == phone

    def test_customer_deactivation(self):
        """Test deactivating a customer."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        # Act
        customer.deactivate()

        # Assert
        assert customer.is_active is False
        assert customer.deactivated_at is not None

    def test_customer_reactivation(self):
        """Test reactivating a customer."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")
        customer.deactivate()

        # Act
        customer.activate()

        # Assert
        assert customer.is_active is True
        assert customer.deactivated_at is None

    def test_update_customer_email(self):
        """Test updating customer email."""
        # Arrange
        customer = Customer(name="John Doe", email="old@example.com")

        # Act
        customer.update_email("new@example.com")

        # Assert
        assert customer.email == "new@example.com"
        assert customer.email_verified is False
        assert customer.updated_at is not None

    def test_update_customer_email_invalid(self):
        """Test that invalid email update raises error."""
        # Arrange
        customer = Customer(name="John Doe", email="old@example.com")

        # Act & Assert
        with pytest.raises(CustomerValidationError) as exc:
            customer.update_email("invalid-email")

        assert "Invalid email format" in str(exc.value)

    def test_verify_customer_email(self):
        """Test verifying customer email."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        # Act
        customer.verify_email()

        # Assert
        assert customer.email_verified is True
        assert customer.email_verified_at is not None

    def test_add_shipping_address(self):
        """Test adding a shipping address."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        address = {
            "street": "123 Main St",
            "city": "Anytown",
            "state": "CA",
            "zip_code": "12345",
            "country": "USA",
            "is_default": True,
        }

        # Act
        customer.add_shipping_address(**address)

        # Assert
        assert len(customer.shipping_addresses) == 1
        assert customer.shipping_addresses[0]["street"] == "123 Main St"
        assert customer.shipping_addresses[0]["is_default"] is True

    def test_add_multiple_shipping_addresses(self):
        """Test adding multiple shipping addresses."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        # Act
        customer.add_shipping_address(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="12345",
            country="USA",
            is_default=True,
        )

        customer.add_shipping_address(
            street="456 Oak Ave",
            city="Othertown",
            state="NY",
            zip_code="67890",
            country="USA",
            is_default=False,
        )

        # Assert
        assert len(customer.shipping_addresses) == 2
        assert customer.get_default_shipping_address()["street"] == "123 Main St"

    def test_update_default_shipping_address(self):
        """Test updating default shipping address."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        customer.add_shipping_address(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="12345",
            country="USA",
            is_default=True,
        )

        customer.add_shipping_address(
            street="456 Oak Ave",
            city="Othertown",
            state="NY",
            zip_code="67890",
            country="USA",
            is_default=False,
        )

        # Act
        customer.set_default_shipping_address(1)  # Second address

        # Assert
        assert customer.shipping_addresses[0]["is_default"] is False
        assert customer.shipping_addresses[1]["is_default"] is True

    def test_customer_loyalty_points(self):
        """Test customer loyalty points management."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        # Act
        customer.add_loyalty_points(100)

        # Assert
        assert customer.loyalty_points == 100

    def test_customer_loyalty_points_negative(self):
        """Test that loyalty points cannot go negative."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        # Act & Assert
        with pytest.raises(CustomerValidationError) as exc:
            customer.deduct_loyalty_points(100)

        assert "Insufficient loyalty points" in str(exc.value)

    def test_customer_loyalty_points_deduction(self):
        """Test deducting loyalty points."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")
        customer.add_loyalty_points(200)

        # Act
        customer.deduct_loyalty_points(150)

        # Assert
        assert customer.loyalty_points == 50

    def test_customer_to_dict(self):
        """Test customer serialization to dictionary."""
        # Arrange
        customer = Customer(
            id=1, name="John Doe", email="john@example.com", phone="+1-555-123-4567"
        )

        customer.add_shipping_address(
            street="123 Main St",
            city="Anytown",
            state="CA",
            zip_code="12345",
            country="USA",
            is_default=True,
        )

        customer.add_loyalty_points(100)
        customer.verify_email()

        # Act
        customer_dict = customer.to_dict()

        # Assert
        assert customer_dict["id"] == 1
        assert customer_dict["name"] == "John Doe"
        assert customer_dict["email"] == "john@example.com"
        assert customer_dict["is_active"] is True
        assert customer_dict["email_verified"] is True
        assert customer_dict["loyalty_points"] == 100
        assert len(customer_dict["shipping_addresses"]) == 1
        assert customer_dict["shipping_addresses"][0]["street"] == "123 Main St"

    def test_customer_from_dict(self):
        """Test creating customer from dictionary."""
        # Arrange
        customer_data = {
            "id": 1,
            "name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-123-4567",
            "is_active": True,
            "loyalty_points": 100,
            "shipping_addresses": [
                {
                    "street": "123 Main St",
                    "city": "Anytown",
                    "state": "CA",
                    "zip_code": "12345",
                    "country": "USA",
                    "is_default": True,
                }
            ],
        }

        # Act
        customer = Customer.from_dict(customer_data)

        # Assert
        assert customer.id == 1
        assert customer.name == "John Doe"
        assert customer.email == "john@example.com"
        assert customer.loyalty_points == 100
        assert len(customer.shipping_addresses) == 1

    def test_customer_equality(self):
        """Test that two customers with same ID are equal."""
        # Arrange
        customer1 = Customer(id=1, name="John", email="john@example.com")
        customer2 = Customer(id=1, name="Jane", email="jane@example.com")

        # Assert
        assert customer1 == customer2
        assert hash(customer1) == hash(customer2)

    def test_customer_str_representation(self):
        """Test string representation of customer."""
        # Arrange
        customer = Customer(name="John Doe", email="john@example.com")

        # Act
        str_repr = str(customer)

        # Assert
        assert "John Doe" in str_repr
        assert "john@example.com" in str_repr
