from typing import Generic, TypeVar, List

T = TypeVar('T')

class BaseRepository(Generic[T]):
    def add(self, entity: T) -> T:
        raise NotImplementedError

    def get(self, id: int) -> T | None:
        raise NotImplementedError

    def list(self) -> List[T]:
        raise NotImplementedError
