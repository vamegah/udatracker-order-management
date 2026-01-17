from typing import List
from udatracker.domain.models.customer import Customer

class CustomerService:
    def list_customers(self) -> List[Customer]:
        return []

    def get_customer(self, customer_id: int) -> Customer | None:
        return None
