"""
Account Entity — Domain Layer

Represents a bank account with its core identity and lifecycle.
All invariants are enforced inside the constructor and mutating methods.
No dependencies on any outside layer.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Optional


class AccountStatus(str, Enum):
    ACTIVE = "active"
    FROZEN = "frozen"
    CLOSED = "closed"


class AccountType(str, Enum):
    CHECKING = "checking"
    SAVINGS = "savings"
    CREDIT = "credit"


class AccountError(Exception):
    """Base domain exception for account-related errors."""


class InsufficientFundsError(AccountError):
    """Raised when a debit exceeds the available balance."""


class AccountFrozenError(AccountError):
    """Raised when an operation is attempted on a frozen account."""


class AccountClosedError(AccountError):
    """Raised when an operation is attempted on a closed account."""


class InvalidAmountError(AccountError):
    """Raised when a monetary amount is invalid (zero or negative)."""


class Account:
    """
    Core bank account entity.

    Identity is established by ``account_id``.
    All business invariants (non-negative balance, valid status transitions,
    etc.) are enforced here — never delegated to the application layer.
    """

    def __init__(
        self,
        account_id: str,
        owner_id: str,
        account_type: AccountType,
        currency: str,
        balance: Decimal,
        status: AccountStatus,
        iban: str,
        created_at: datetime,
        updated_at: datetime,
        credit_limit: Optional[Decimal] = None,
    ) -> None:
        if not account_id:
            raise AccountError("account_id must not be empty.")
        if not owner_id:
            raise AccountError("owner_id must not be empty.")
        if balance < Decimal("0") and account_type != AccountType.CREDIT:
            raise AccountError("Balance cannot be negative for non-credit accounts.")
        if len(currency) != 3:
            raise AccountError("currency must be a 3-letter ISO 4217 code.")
        if not iban:
            raise AccountError("iban must not be empty.")

        self._account_id = account_id
        self._owner_id = owner_id
        self._account_type = account_type
        self._currency = currency.upper()
        self._balance = balance
        self._status = status
        self._iban = iban
        self._created_at = created_at
        self._updated_at = updated_at
        self._credit_limit = credit_limit

    # ------------------------------------------------------------------
    # Factory
    # ------------------------------------------------------------------

    @classmethod
    def open(
        cls,
        owner_id: str,
        account_type: AccountType,
        currency: str,
        iban: str,
        credit_limit: Optional[Decimal] = None,
    ) -> "Account":
        """Factory method for opening a brand-new account."""
        now = datetime.now(tz=timezone.utc)
        return cls(
            account_id=str(uuid.uuid4()),
            owner_id=owner_id,
            account_type=account_type,
            currency=currency,
            balance=Decimal("0"),
            status=AccountStatus.ACTIVE,
            iban=iban,
            created_at=now,
            updated_at=now,
            credit_limit=credit_limit,
        )

    # ------------------------------------------------------------------
    # Read-only properties
    # ------------------------------------------------------------------

    @property
    def account_id(self) -> str:
        return self._account_id

    @property
    def owner_id(self) -> str:
        return self._owner_id

    @property
    def account_type(self) -> AccountType:
        return self._account_type

    @property
    def currency(self) -> str:
        return self._currency

    @property
    def balance(self) -> Decimal:
        return self._balance

    @property
    def status(self) -> AccountStatus:
        return self._status

    @property
    def iban(self) -> str:
        return self._iban

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    @property
    def credit_limit(self) -> Optional[Decimal]:
        return self._credit_limit

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def _assert_operational(self) -> None:
        if self._status == AccountStatus.FROZEN:
            raise AccountFrozenError(
                f"Account {self._account_id} is frozen and cannot be operated on."
            )
        if self._status == AccountStatus.CLOSED:
            raise AccountClosedError(
                f"Account {self._account_id} is closed and cannot be operated on."
            )

    def _assert_positive_amount(self, amount: Decimal, label: str) -> None:
        if amount <= Decimal("0"):
            raise InvalidAmountError(f"{label} must be a positive value.")

    def _available_limit(self) -> Decimal:
        """Returns the maximum amount that can be debited from this account."""
        if self._account_type == AccountType.CREDIT and self._credit_limit is not None:
            return self._balance + self._credit_limit
        return self._balance

    def deposit(self, amount: Decimal) -> None:
        """Credit the account with the given amount."""
        self._assert_operational()
        self._assert_positive_amount(amount, "Deposit amount")
        self._balance += amount
        self._updated_at = datetime.now(tz=timezone.utc)

    def withdraw(self, amount: Decimal) -> None:
        """Debit the account by the given amount."""
        self._assert_operational()
        self._assert_positive_amount(amount, "Withdrawal amount")
        if amount > self._available_limit():
            raise InsufficientFundsError(
                f"Insufficient funds: requested {amount}, available {self._available_limit()}."
            )
        self._balance -= amount
        self._updated_at = datetime.now(tz=timezone.utc)

    def freeze(self) -> None:
        """Freeze the account, disabling all financial operations."""
        if self._status == AccountStatus.CLOSED:
            raise AccountClosedError("Cannot freeze a closed account.")
        self._status = AccountStatus.FROZEN
        self._updated_at = datetime.now(tz=timezone.utc)

    def unfreeze(self) -> None:
        """Restore a frozen account to active status."""
        if self._status != AccountStatus.FROZEN:
            raise AccountError("Only a frozen account can be unfrozen.")
        self._status = AccountStatus.ACTIVE
        self._updated_at = datetime.now(tz=timezone.utc)

    def close(self) -> None:
        """Permanently close the account."""
        if self._balance != Decimal("0"):
            raise AccountError(
                "Account must have a zero balance before it can be closed."
            )
        self._status = AccountStatus.CLOSED
        self._updated_at = datetime.now(tz=timezone.utc)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Account):
            return NotImplemented
        return self._account_id == other._account_id

    def __repr__(self) -> str:
        return (
            f"Account(id={self._account_id!r}, type={self._account_type.value!r}, "
            f"balance={self._balance}, status={self._status.value!r})"
        )
