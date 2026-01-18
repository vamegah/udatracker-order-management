"""Customer domain model."""

import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional, Dict, Any
import uuid

from udatracker.domain.models.base import BaseModel
from udatracker.domain.exceptions import CustomerValidationError


class Customer(BaseModel):
    """Customer domain entity."""

    # Email validation regex
    EMAIL_REGEX = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

    # Phone validation regex (supports a variety of international and local formats)
    # Accepts optional country code and flexible grouping of digits and separators.
    PHONE_REGEX = r"^(\+\d{1,3}[-.\s]?)?[\d\s().-]{7,20}$"

    def __init__(
        self,
        name: str,
        email: str,
        id: Optional[int] = None,
        phone: Optional[str] = None,
        is_active: bool = True,
        loyalty_points: int = 0,
        email_verified: bool = False,
        email_verified_at: Optional[datetime] = None,
        deactivated_at: Optional[datetime] = None,
        shipping_addresses: Optional[List[Dict[str, Any]]] = None,
    ):
        super().__init__(id)
        self.name = name
        self.email = email
        self.phone = phone
        self.is_active = is_active
        self.loyalty_points = loyalty_points
        self.email_verified = email_verified
        self.email_verified_at = email_verified_at
        self.deactivated_at = deactivated_at
        self.shipping_addresses = shipping_addresses or []

        self._validate()

    def _validate(self):
        """Validate customer data."""
        if not self.name or not self.name.strip():
            raise CustomerValidationError("Name cannot be empty")

        if not re.match(self.EMAIL_REGEX, self.email):
            raise CustomerValidationError(f"Invalid email format: {self.email}")

        if self.phone and not re.match(self.PHONE_REGEX, self.phone):
            raise CustomerValidationError(f"Invalid phone number format: {self.phone}")

        if self.loyalty_points < 0:
            raise CustomerValidationError("Loyalty points cannot be negative")

    def update_email(self, new_email: str):
        """Update customer email and reset verification status."""
        if not re.match(self.EMAIL_REGEX, new_email):
            raise CustomerValidationError(f"Invalid email format: {new_email}")

        self.email = new_email
        self.email_verified = False
        self.email_verified_at = None
        self.updated_at = datetime.utcnow()

    def verify_email(self):
        """Verify customer email."""
        self.email_verified = True
        self.email_verified_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def deactivate(self):
        """Deactivate customer account."""
        if not self.is_active:
            raise CustomerValidationError("Customer is already deactivated")

        self.is_active = False
        self.deactivated_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()

    def activate(self):
        """Activate customer account."""
        if self.is_active:
            raise CustomerValidationError("Customer is already active")

        self.is_active = True
        self.deactivated_at = None
        self.updated_at = datetime.utcnow()

    def add_shipping_address(
        self,
        street: str,
        city: str,
        state: str,
        zip_code: str,
        country: str,
        is_default: bool = False,
    ):
        """Add a shipping address for the customer."""
        if not all([street, city, state, zip_code, country]):
            raise CustomerValidationError("All address fields are required")

        address = {
            "id": len(self.shipping_addresses) + 1,
            "street": street.strip(),
            "city": city.strip(),
            "state": state.strip(),
            "zip_code": zip_code.strip(),
            "country": country.strip(),
            "is_default": is_default,
        }

        # If this is set as default, unset any existing default
        if is_default:
            for addr in self.shipping_addresses:
                addr["is_default"] = False

        self.shipping_addresses.append(address)
        self.updated_at = datetime.utcnow()

    def get_default_shipping_address(self) -> Optional[Dict[str, Any]]:
        """Get the default shipping address."""
        for address in self.shipping_addresses:
            if address.get("is_default"):
                return address
        return None if not self.shipping_addresses else self.shipping_addresses[0]

    def set_default_shipping_address(self, address_id: int):
        """Set a shipping address as default."""
        found = False
        for address in self.shipping_addresses:
            if address["id"] == address_id:
                address["is_default"] = True
                found = True
            else:
                address["is_default"] = False

        if not found:
            raise CustomerValidationError(
                f"Shipping address with ID {address_id} not found"
            )

        self.updated_at = datetime.utcnow()

    def add_loyalty_points(self, points: int):
        """Add loyalty points to customer."""
        if points <= 0:
            raise CustomerValidationError("Points must be positive")

        self.loyalty_points += points
        self.updated_at = datetime.utcnow()

    def deduct_loyalty_points(self, points: int):
        """Deduct loyalty points from customer."""
        if points <= 0:
            raise CustomerValidationError("Points must be positive")

        if points > self.loyalty_points:
            raise CustomerValidationError(
                f"Insufficient loyalty points. "
                f"Available: {self.loyalty_points}, Requested: {points}"
            )

        self.loyalty_points -= points
        self.updated_at = datetime.utcnow()

    def to_dict(self) -> Dict[str, Any]:
        """Convert customer to dictionary."""
        return {
            **super().to_dict(),
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "is_active": self.is_active,
            "loyalty_points": self.loyalty_points,
            "email_verified": self.email_verified,
            "email_verified_at": (
                self.email_verified_at.isoformat() if self.email_verified_at else None
            ),
            "deactivated_at": (
                self.deactivated_at.isoformat() if self.deactivated_at else None
            ),
            "shipping_addresses": self.shipping_addresses.copy(),
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Customer":
        """Create customer from dictionary."""
        email_verified_at = None
        if data.get("email_verified_at"):
            email_verified_at = datetime.fromisoformat(data["email_verified_at"])

        deactivated_at = None
        if data.get("deactivated_at"):
            deactivated_at = datetime.fromisoformat(data["deactivated_at"])

        return cls(
            id=data.get("id"),
            name=data["name"],
            email=data["email"],
            phone=data.get("phone"),
            is_active=data.get("is_active", True),
            loyalty_points=data.get("loyalty_points", 0),
            email_verified=data.get("email_verified", False),
            email_verified_at=email_verified_at,
            deactivated_at=deactivated_at,
            shipping_addresses=data.get("shipping_addresses", []),
        )

    def __str__(self):
        return f"Customer(id={self.id}, name='{self.name}', email='{self.email}')"
