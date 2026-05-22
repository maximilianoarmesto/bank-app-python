"""
Domain Exceptions — Domain Layer

Base hierarchy for all domain-level exceptions.
Application and interfaces layers can catch these to decide
on appropriate responses without reaching into the domain
implementation details.
"""


class DomainError(Exception):
    """Root exception for all domain errors."""


class EntityNotFoundError(DomainError):
    """Raised when a requested entity does not exist."""

    def __init__(self, entity: str, identifier: str) -> None:
        self.entity = entity
        self.identifier = identifier
        super().__init__(f"{entity} with identifier {identifier!r} was not found.")


class DuplicateEntityError(DomainError):
    """Raised when attempting to create an entity that already exists."""

    def __init__(self, entity: str, identifier: str) -> None:
        self.entity = entity
        self.identifier = identifier
        super().__init__(f"{entity} with identifier {identifier!r} already exists.")


class BusinessRuleViolationError(DomainError):
    """Raised when a domain invariant or business rule is violated."""


class UnauthorisedOperationError(DomainError):
    """Raised when an operation is not permitted for the current actor/state."""
