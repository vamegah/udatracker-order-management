from udatracker.domain.models.order import Order
from udatracker.infrastructure.repositories.base_repository import BaseRepository

class OrderRepository(BaseRepository[Order]):
    def add(self, entity: Order) -> Order:
        return entity

    def get(self, id: int) -> Order | None:
        return None

    def list(self) -> list[Order]:
        return []
