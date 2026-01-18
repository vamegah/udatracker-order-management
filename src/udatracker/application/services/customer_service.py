"""Customer service implementing business logic."""

from typing import List, Dict, Any, Optional

from udatracker.domain.models.customer import Customer
from udatracker.infrastructure.repositories.customer_repository import (
    CustomerRepository,
)
from udatracker.domain.exceptions import CustomerValidationError


class CustomerService:
    """Service for customer business logic."""

    def __init__(self, customer_repository: CustomerRepository):
        self.customer_repository = customer_repository

    def create_customer(self, customer_data: Dict[str, Any]) -> Customer:
        """Create a new customer."""
        customer = Customer(
            name=customer_data["name"],
            email=customer_data["email"],
            phone=customer_data.get("phone"),
        )

        return self.customer_repository.add(customer)

    def get_customer(self, customer_id: int) -> Customer:
        """Get customer by ID."""
        customer = self.customer_repository.get_by_id(customer_id)
        if not customer:
            raise CustomerValidationError(f"Customer not found: {customer_id}")
        return customer

    def update_customer(
        self, customer_id: int, customer_data: Dict[str, Any]
    ) -> Customer:
        """Update customer."""
        customer = self.get_customer(customer_id)

        if "name" in customer_data:
            customer.name = customer_data["name"]

        if "phone" in customer_data:
            customer.phone = customer_data["phone"]

        return self.customer_repository.update(customer)

    def update_email(self, customer_id: int, new_email: str) -> Customer:
        """Update customer email."""
        customer = self.get_customer(customer_id)
        customer.update_email(new_email)
        return self.customer_repository.update(customer)

    def update_loyalty_points(self, customer_id: int, points: int) -> Customer:
        """Update customer loyalty points."""
        customer = self.get_customer(customer_id)

        if points >= 0:
            customer.loyalty_points = points
        else:
            raise CustomerValidationError("Loyalty points cannot be negative")

        return self.customer_repository.update(customer)

    def add_loyalty_points(self, customer_id: int, points: int) -> Customer:
        """Add loyalty points to customer."""
        customer = self.get_customer(customer_id)
        customer.add_loyalty_points(points)
        return self.customer_repository.update(customer)

    def deduct_loyalty_points(self, customer_id: int, points: int) -> Customer:
        """Deduct loyalty points from customer."""
        customer = self.get_customer(customer_id)
        customer.deduct_loyalty_points(points)
        return self.customer_repository.update(customer)

    def add_shipping_address(
        self, customer_id: int, address_data: Dict[str, Any]
    ) -> Customer:
        """Add shipping address to customer."""
        customer = self.get_customer(customer_id)

        customer.add_shipping_address(
            street=address_data["street"],
            city=address_data["city"],
            state=address_data["state"],
            zip_code=address_data["zip_code"],
            country=address_data["country"],
            is_default=address_data.get("is_default", False),
        )

        return self.customer_repository.update(customer)

    def activate_customer(self, customer_id: int) -> Customer:
        """Activate customer account."""
        customer = self.get_customer(customer_id)
        customer.activate()
        return self.customer_repository.update(customer)

    def deactivate_customer(self, customer_id: int) -> Customer:
        """Deactivate customer account."""
        customer = self.get_customer(customer_id)
        customer.deactivate()
        return self.customer_repository.update(customer)

    def verify_email(self, customer_id: int) -> Customer:
        """Verify customer email."""
        customer = self.get_customer(customer_id)
        customer.verify_email()
        return self.customer_repository.update(customer)

    def get_all_customers(self) -> List[Customer]:
        """Get all customers."""
        return self.customer_repository.get_all()

    def get_active_customers(self) -> List[Customer]:
        """Get active customers."""
        return self.customer_repository.find_active()

    def search_customers(self, search_term: str) -> List[Customer]:
        """Search customers by name."""
        return self.customer_repository.search_by_name(search_term)

    def get_top_customers_by_loyalty(self, limit: int = 10) -> List[Customer]:
        """Get top customers by loyalty points."""
        return self.customer_repository.get_top_by_loyalty_points(limit)

    def get_statistics(self) -> Dict[str, Any]:
        """Get customer statistics."""
        all_customers = self.get_all_customers()
        active_customers = self.get_active_customers()

        total_loyalty_points = sum(c.loyalty_points for c in all_customers)
        avg_loyalty_points = (
            total_loyalty_points / len(all_customers) if all_customers else 0
        )

        return {
            "total_customers": len(all_customers),
            "active_customers": len(active_customers),
            "inactive_customers": len(all_customers) - len(active_customers),
            "total_loyalty_points": total_loyalty_points,
            "average_loyalty_points": round(avg_loyalty_points, 2),
            "email_verified_customers": len(
                [c for c in all_customers if c.email_verified]
            ),
        }
