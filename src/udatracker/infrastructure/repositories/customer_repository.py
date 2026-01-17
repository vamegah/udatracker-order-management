from udatracker.domain.models.customer import Customer
from udatracker.infrastructure.repositories.base_repository import BaseRepository

class CustomerRepository(BaseRepository[Customer]):
    def add(self, entity: Customer) -> Customer:
        return entity

    def get(self, id: int) -> Customer | None:
        return None

    def list(self) -> list[Customer]:
        return []
