"""Domain exceptions for the order management system."""


class DomainError(Exception):
    """Base exception for domain errors."""

    pass


class OrderValidationError(DomainError):
    """Raised when order validation fails."""

    pass


class OrderStateError(DomainError):
    """Raised when order state transition is invalid."""

    pass


class InventoryError(DomainError):
    """Raised when inventory operation fails."""

    pass


class CustomerValidationError(DomainError):
    """Raised when customer validation fails."""

    pass


class ProductValidationError(DomainError):
    """Raised when product validation fails."""

    pass


class PriceError(DomainError):
    """Raised when there is a pricing error."""

    pass


class RepositoryError(DomainError):
    """Raised when there is a repository error."""

    pass
