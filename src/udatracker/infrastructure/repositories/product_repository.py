from udatracker.domain.models.product import Product
from udatracker.infrastructure.repositories.base_repository import BaseRepository

class ProductRepository(BaseRepository[Product]):
    def add(self, entity: Product) -> Product:
        return entity

    def get(self, id: int) -> Product | None:
        return None

    def list(self) -> list[Product]:
        return []
