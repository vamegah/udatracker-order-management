"""Base repository for data access."""

from abc import ABC, abstractmethod
from typing import TypeVar, Generic, List, Optional, Any
from datetime import datetime

from udatracker.core.database import db

T = TypeVar("T")
D = TypeVar("D")  # Database model type


class RepositoryError(Exception):
    """Base exception for repository errors."""

    pass


class BaseRepository(Generic[T, D], ABC):
    """Abstract base repository implementing CRUD operations."""

    def __init__(self, session=None):
        self.session = session or db.session

    @property
    @abstractmethod
    def model(self):
        """Return the domain model class for this repository."""
        pass

    @property
    @abstractmethod
    def db_model(self):
        """Return the database model class for this repository."""
        pass

    @abstractmethod
    def to_domain(self, db_instance: D) -> T:
        """Convert database instance to domain model."""
        pass

    @abstractmethod
    def to_database(self, domain_instance: T) -> D:
        """Convert domain model to database instance."""
        pass

    def add(self, entity: T) -> T:
        """Add a new entity."""
        try:
            db_entity = self.to_database(entity)
            self.session.add(db_entity)
            self.session.commit()
            self.session.refresh(db_entity)
            return self.to_domain(db_entity)
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(f"Failed to add {self.model.__name__}: {str(e)}")

    def get_by_id(self, entity_id: Any) -> Optional[T]:
        """Get entity by ID."""
        try:
            db_entity = (
                self.session.query(self.db_model).filter_by(id=entity_id).first()
            )
            return self.to_domain(db_entity) if db_entity else None
        except Exception as e:
            raise RepositoryError(
                f"Failed to get {self.model.__name__} by ID: {str(e)}"
            )

    def get_all(self) -> List[T]:
        """Get all entities."""
        try:
            db_entities = self.session.query(self.db_model).all()
            return [self.to_domain(e) for e in db_entities]
        except Exception as e:
            raise RepositoryError(f"Failed to get all {self.model.__name__}s: {str(e)}")

    def update(self, entity: T) -> T:
        """Update an existing entity."""
        try:
            # Get existing database entity
            db_entity = (
                self.session.query(self.db_model).filter_by(id=entity.id).first()
            )
            if not db_entity:
                raise RepositoryError(f"{self.model.__name__} not found")

            # Update fields
            updated_db_entity = self.to_database(entity)

            # Merge changes
            for key, value in vars(updated_db_entity).items():
                if not key.startswith("_") and key != "id":
                    setattr(db_entity, key, value)

            self.session.commit()
            self.session.refresh(db_entity)
            return self.to_domain(db_entity)
        except RepositoryError:
            raise
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(f"Failed to update {self.model.__name__}: {str(e)}")

    def delete(self, entity_id: Any) -> bool:
        """Delete an entity by ID."""
        try:
            db_entity = (
                self.session.query(self.db_model).filter_by(id=entity_id).first()
            )
            if not db_entity:
                return False

            self.session.delete(db_entity)
            self.session.commit()
            return True
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(f"Failed to delete {self.model.__name__}: {str(e)}")

    def exists(self, entity_id: Any) -> bool:
        """Check if entity exists by ID."""
        try:
            return (
                self.session.query(self.db_model).filter_by(id=entity_id).first()
                is not None
            )
        except Exception as e:
            raise RepositoryError(
                f"Failed to check existence of {self.model.__name__}: {str(e)}"
            )

    def count(self) -> int:
        """Count total entities."""
        try:
            return self.session.query(self.db_model).count()
        except Exception as e:
            raise RepositoryError(f"Failed to count {self.model.__name__}s: {str(e)}")

    def bulk_insert(self, entities: List[T]) -> List[T]:
        """Bulk insert entities."""
        try:
            db_entities = [self.to_database(e) for e in entities]
            self.session.bulk_save_objects(db_entities)
            self.session.commit()

            # Refresh to get IDs
            for db_entity in db_entities:
                self.session.refresh(db_entity)

            return [self.to_domain(e) for e in db_entities]
        except Exception as e:
            self.session.rollback()
            raise RepositoryError(
                f"Failed to bulk insert {self.model.__name__}s: {str(e)}"
            )

    def get_paginated(self, page: int = 1, per_page: int = 10) -> List[T]:
        """Get paginated results."""
        try:
            offset = (page - 1) * per_page
            db_entities = (
                self.session.query(self.db_model).limit(per_page).offset(offset).all()
            )
            return [self.to_domain(e) for e in db_entities]
        except Exception as e:
            raise RepositoryError(
                f"Failed to get paginated {self.model.__name__}s: {str(e)}"
            )
