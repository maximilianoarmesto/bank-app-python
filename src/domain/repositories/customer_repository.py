"""
Customer Repository Interface — Domain Layer

Defines the persistence contract for Customer entities.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Sequence

from src.domain.entities.customer import Customer, KYCStatus


class CustomerRepository(ABC):
    """Abstract repository for the Customer aggregate."""

    @abstractmethod
    async def save(self, customer: Customer) -> None:
        """Persist a new customer (insert)."""

    @abstractmethod
    async def update(self, customer: Customer) -> None:
        """Persist changes to an existing customer (update)."""

    @abstractmethod
    async def find_by_id(self, customer_id: str) -> Optional[Customer]:
        """Return the customer with the given ID, or None if not found."""

    @abstractmethod
    async def find_by_email(self, email: str) -> Optional[Customer]:
        """Return the customer with the given email, or None if not found."""

    @abstractmethod
    async def find_by_national_id(self, national_id: str) -> Optional[Customer]:
        """Return the customer with the given national ID, or None if not found."""

    @abstractmethod
    async def find_by_kyc_status(self, status: KYCStatus) -> Sequence[Customer]:
        """Return all customers with the given KYC status."""

    @abstractmethod
    async def exists_by_email(self, email: str) -> bool:
        """Return True if a customer with the given email already exists."""

    @abstractmethod
    async def exists_by_national_id(self, national_id: str) -> bool:
        """Return True if a customer with the given national ID already exists."""
