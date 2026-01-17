from typing import List
from udatracker.domain.models.order import Order

class OrderService:
    def list_orders(self) -> List[Order]:
        return []

    def get_order(self, order_id: int) -> Order | None:
        return None
