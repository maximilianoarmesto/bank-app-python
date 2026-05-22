"""
Transaction Entity — Domain Layer

Represents an immutable financial transaction record.
Once created, transactions are never mutated (append-only ledger pattern).
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Optional

from src.domain.value_objects.money import Money


class TransactionType(str, Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER_DEBIT = "transfer_debit"
    TRANSFER_CREDIT = "transfer_credit"
    FEE = "fee"
    INTEREST = "interest"


class TransactionStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REVERSED = "reversed"


class TransactionError(Exception):
    """Base domain exception for transaction-related errors."""


class Transaction:
    """
    Immutable financial transaction.

    Transactions follow an append-only ledger pattern — once
    recorded they cannot be edited, only reversed via a new
    compensating transaction.
    """

    def __init__(
        self,
        transaction_id: str,
        account_id: str,
        transaction_type: TransactionType,
        amount: Money,
        status: TransactionStatus,
        created_at: datetime,
        reference: str,
        counterpart_account_id: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> None:
        if not transaction_id:
            raise TransactionError("transaction_id must not be empty.")
        if not account_id:
            raise TransactionError("account_id must not be empty.")
        if amount.amount <= Decimal("0"):
            raise TransactionError("Transaction amount must be positive.")
        if not reference:
            raise TransactionError("reference must not be empty.")

        self._transaction_id = transaction_id
        self._account_id = account_id
        self._transaction_type = transaction_type
        self._amount = amount
        self._status = status
        self._created_at = created_at
        self._reference = reference
        self._counterpart_account_id = counterpart_account_id
        self._description = description
        self._metadata = metadata or {}

    # ------------------------------------------------------------------
    # Factory
    # ------------------------------------------------------------------

    @classmethod
    def create(
        cls,
        account_id: str,
        transaction_type: TransactionType,
        amount: Money,
        reference: Optional[str] = None,
        counterpart_account_id: Optional[str] = None,
        description: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> "Transaction":
        """Create a new pending transaction."""
        return cls(
            transaction_id=str(uuid.uuid4()),
            account_id=account_id,
            transaction_type=transaction_type,
            amount=amount,
            status=TransactionStatus.PENDING,
            created_at=datetime.now(tz=timezone.utc),
            reference=reference or str(uuid.uuid4()),
            counterpart_account_id=counterpart_account_id,
            description=description,
            metadata=metadata,
        )

    # ------------------------------------------------------------------
    # Properties (all read-only — transactions are immutable)
    # ------------------------------------------------------------------

    @property
    def transaction_id(self) -> str:
        return self._transaction_id

    @property
    def account_id(self) -> str:
        return self._account_id

    @property
    def transaction_type(self) -> TransactionType:
        return self._transaction_type

    @property
    def amount(self) -> Money:
        return self._amount

    @property
    def status(self) -> TransactionStatus:
        return self._status

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def reference(self) -> str:
        return self._reference

    @property
    def counterpart_account_id(self) -> Optional[str]:
        return self._counterpart_account_id

    @property
    def description(self) -> Optional[str]:
        return self._description

    @property
    def metadata(self) -> dict:
        return dict(self._metadata)

    # ------------------------------------------------------------------
    # Status transitions (only permitted state changes)
    # ------------------------------------------------------------------

    def complete(self) -> "Transaction":
        """Return a new completed copy of this transaction."""
        if self._status != TransactionStatus.PENDING:
            raise TransactionError(
                f"Only PENDING transactions can be completed; current={self._status.value}"
            )
        return Transaction(
            transaction_id=self._transaction_id,
            account_id=self._account_id,
            transaction_type=self._transaction_type,
            amount=self._amount,
            status=TransactionStatus.COMPLETED,
            created_at=self._created_at,
            reference=self._reference,
            counterpart_account_id=self._counterpart_account_id,
            description=self._description,
            metadata=self._metadata,
        )

    def fail(self) -> "Transaction":
        """Return a new failed copy of this transaction."""
        if self._status != TransactionStatus.PENDING:
            raise TransactionError(
                f"Only PENDING transactions can be marked failed; current={self._status.value}"
            )
        return Transaction(
            transaction_id=self._transaction_id,
            account_id=self._account_id,
            transaction_type=self._transaction_type,
            amount=self._amount,
            status=TransactionStatus.FAILED,
            created_at=self._created_at,
            reference=self._reference,
            counterpart_account_id=self._counterpart_account_id,
            description=self._description,
            metadata=self._metadata,
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Transaction):
            return NotImplemented
        return self._transaction_id == other._transaction_id

    def __repr__(self) -> str:
        return (
            f"Transaction(id={self._transaction_id!r}, type={self._transaction_type.value!r}, "
            f"amount={self._amount!r}, status={self._status.value!r})"
        )
