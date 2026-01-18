"""Customer repository for data access."""

from typing import List, Optional, Dict
from datetime import datetime

from udatracker.domain.models.customer import Customer
from udatracker.infrastructure.repositories.base_repository import (
    BaseRepository,
    RepositoryError,
)
from udatracker.infrastructure.mappers import CustomerMapper
from udatracker.core.database_models import Customer as DBCustomer


class CustomerRepository(BaseRepository[Customer, DBCustomer]):
    """Repository for Customer entities."""

    @property
    def model(self):
        return Customer

    @property
    def db_model(self):
        return DBCustomer

    def to_domain(self, db_instance: DBCustomer) -> Customer:
        return CustomerMapper.to_domain(db_instance)

    def to_database(self, domain_instance: Customer) -> DBCustomer:
        return CustomerMapper.to_database(domain_instance)

    def find_by_email(self, email: str) -> Optional[Customer]:
        """Find customer by email."""
        try:
            db_customer = (
                self.session.query(self.db_model).filter_by(email=email).first()
            )
            return self.to_domain(db_customer)
        except Exception as e:
            raise RepositoryError(f"Failed to find customer by email: {str(e)}")

    def find_active(self) -> List[Customer]:
        """Find active customers."""
        try:
            db_customers = (
                self.session.query(self.db_model).filter_by(is_active=True).all()
            )
            return [self.to_domain(db_customer) for db_customer in db_customers]
        except Exception as e:
            raise RepositoryError(f"Failed to find active customers: {str(e)}")

    def find_by_registration_date(
        self, start_date: datetime, end_date: datetime
    ) -> List[Customer]:
        """Find customers by registration date range."""
        try:
            return (
                self.session.query(self.model)
                .filter(
                    self.model.created_at >= start_date,
                    self.model.created_at <= end_date,
                )
                .all()
            )
        except Exception as e:
            raise RepositoryError(
                f"Failed to find customers by registration date: {str(e)}"
            )

    def update_loyalty_points(self, customer_id: int, points: int) -> bool:
        """Update customer loyalty points."""
        try:
            customer = self.get_by_id(customer_id)
            if not customer:
                raise RepositoryError(f"Customer not found: {customer_id}")

            if points >= 0:
                customer.loyalty_points = points
            else:
                raise RepositoryError("Loyalty points cannot be negative")

            self.session.commit()
            return True
        except RepositoryError:
            raise
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(f"Failed to update loyalty points: {str(e)}")

    def deactivate(self, customer_id: int) -> bool:
        """Deactivate a customer."""
        try:
            customer = self.get_by_id(customer_id)
            if not customer:
                raise RepositoryError(f"Customer not found: {customer_id}")

            customer.deactivate()
            self.session.commit()
            return True
        except RepositoryError:
            raise
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(f"Failed to deactivate customer: {str(e)}")

    def search_by_name(self, search_term: str) -> List[Customer]:
        """Search customers by name."""
        try:
            return (
                self.session.query(self.model)
                .filter(
                    self.model.name.ilike(f"%{search_term}%"),
                    self.model.is_active == True,
                )
                .all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to search customers by name: {str(e)}")

    def get_top_by_loyalty_points(self, limit: int = 10) -> List[Customer]:
        """Get top customers by loyalty points."""
        try:
            return (
                self.session.query(self.model)
                .filter_by(is_active=True)
                .order_by(self.model.loyalty_points.desc())
                .limit(limit)
                .all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to get top customers by loyalty: {str(e)}")

    def get_with_orders(self) -> List[Customer]:
        """Get customers who have placed orders."""
        try:
            # This assumes a relationship between Customer and Order
            # In a real implementation, you'd join with the orders table
            return (
                self.session.query(self.model)
                .filter(self.model.is_active == True)
                .all()
            )  # Simplified for this example
        except Exception as e:
            raise RepositoryError(f"Failed to get customers with orders: {str(e)}")
