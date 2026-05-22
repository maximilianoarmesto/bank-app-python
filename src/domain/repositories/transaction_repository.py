"""
Transaction Repository Interface — Domain Layer

Defines the persistence contract for Transaction entities.
Transactions are append-only; there is no update method.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional, Sequence

from src.domain.entities.transaction import Transaction, TransactionStatus, TransactionType


class TransactionRepository(ABC):
    """Abstract repository for the Transaction aggregate (append-only ledger)."""

    @abstractmethod
    async def save(self, transaction: Transaction) -> None:
        """Append a new transaction to the ledger."""

    @abstractmethod
    async def find_by_id(self, transaction_id: str) -> Optional[Transaction]:
        """Return the transaction with the given ID, or None if not found."""

    @abstractmethod
    async def find_by_account(
        self,
        account_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> Sequence[Transaction]:
        """Return paginated transactions for the given account, newest first."""

    @abstractmethod
    async def find_by_reference(self, reference: str) -> Optional[Transaction]:
        """Return the transaction with the given external reference."""

    @abstractmethod
    async def find_by_status(
        self,
        status: TransactionStatus,
        limit: int = 100,
    ) -> Sequence[Transaction]:
        """Return transactions with the given status (e.g., all PENDING)."""

    @abstractmethod
    async def find_by_account_and_date_range(
        self,
        account_id: str,
        from_date: datetime,
        to_date: datetime,
    ) -> Sequence[Transaction]:
        """Return all transactions for an account within a date range."""

    @abstractmethod
    async def count_by_account(self, account_id: str) -> int:
        """Return the total number of transactions for the given account."""
