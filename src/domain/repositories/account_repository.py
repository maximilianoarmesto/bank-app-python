"""
Account Repository Interface — Domain Layer

Defines the contract for persisting and retrieving Account entities.
The domain has NO knowledge of how this is implemented (Postgres, in-memory, etc.).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Optional, Sequence

from src.domain.entities.account import Account, AccountStatus


class AccountRepository(ABC):
    """Abstract repository for the Account aggregate."""

    @abstractmethod
    async def save(self, account: Account) -> None:
        """Persist a new account (insert)."""

    @abstractmethod
    async def update(self, account: Account) -> None:
        """Persist changes to an existing account (update)."""

    @abstractmethod
    async def find_by_id(self, account_id: str) -> Optional[Account]:
        """Return the account with the given ID, or None if not found."""

    @abstractmethod
    async def find_by_iban(self, iban: str) -> Optional[Account]:
        """Return the account with the given IBAN, or None if not found."""

    @abstractmethod
    async def find_by_owner(self, owner_id: str) -> Sequence[Account]:
        """Return all accounts belonging to the given customer."""

    @abstractmethod
    async def find_by_status(self, status: AccountStatus) -> Sequence[Account]:
        """Return all accounts with the given status."""

    @abstractmethod
    async def exists(self, account_id: str) -> bool:
        """Return True if an account with the given ID exists."""

    @abstractmethod
    async def delete(self, account_id: str) -> None:
        """Hard-delete an account record (use sparingly; prefer closing)."""
