"""Order repository for data access."""

from typing import Dict, List, Optional, Tuple
from datetime import datetime

from udatracker.domain.models.order import Order
from udatracker.infrastructure.repositories.base_repository import (
    BaseRepository,
    RepositoryError,
)


class OrderRepository(BaseRepository[Order, object]):
    """Repository for Order entities."""

    @property
    def model(self):
        return Order

    def find_by_customer_id(self, customer_id: int) -> List[Order]:
        """Find orders by customer ID."""
        try:
            return (
                self.session.query(self.model).filter_by(customer_id=customer_id).all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to find orders by customer ID: {str(e)}")

    def find_by_status(self, status: str) -> List[Order]:
        """Find orders by status."""
        try:
            return self.session.query(self.model).filter_by(status=status).all()
        except Exception as e:
            raise RepositoryError(f"Failed to find orders by status: {str(e)}")

    def find_by_date_range(
        self, start_date: datetime, end_date: datetime
    ) -> List[Order]:
        """Find orders within a date range."""
        try:
            return (
                self.session.query(self.model)
                .filter(
                    self.model.order_date >= start_date,
                    self.model.order_date <= end_date,
                )
                .all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to find orders by date range: {str(e)}")

    def find_recent_orders(self, limit: int = 10) -> List[Order]:
        """Find recent orders."""
        try:
            return (
                self.session.query(self.model)
                .order_by(self.model.order_date.desc())
                .limit(limit)
                .all()
            )
        except Exception as e:
            raise RepositoryError(f"Failed to find recent orders: {str(e)}")

    def get_order_statistics(self) -> Dict:
        """Get order statistics."""
        try:
            # This is a simplified example - in production, you might use SQL functions
            total_orders = self.count()
            pending_orders = len(self.find_by_status("pending"))
            completed_orders = len(self.find_by_status("delivered"))

            return {
                "total_orders": total_orders,
                "pending_orders": pending_orders,
                "completed_orders": completed_orders,
                "completion_rate": (
                    (completed_orders / total_orders * 100) if total_orders > 0 else 0
                ),
            }
        except Exception as e:
            raise RepositoryError(f"Failed to get order statistics: {str(e)}")
