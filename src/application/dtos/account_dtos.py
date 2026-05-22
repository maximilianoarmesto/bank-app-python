"""
Account DTOs — Application Layer

Data Transfer Objects for account-related use case inputs and outputs.
These are plain data classes with no business logic.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional


# ---------------------------------------------------------------------------
# Input DTOs (commands flowing into use cases)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class OpenAccountDTO:
    """Input for the OpenAccount use case."""

    owner_id: str
    account_type: str          # "checking" | "savings" | "credit"
    currency: str              # ISO 4217, e.g. "USD"
    iban: str
    credit_limit: Optional[Decimal] = None


@dataclass(frozen=True)
class DepositFundsDTO:
    """Input for the DepositFunds use case."""

    account_id: str
    amount: Decimal
    currency: str
    reference: Optional[str] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class WithdrawFundsDTO:
    """Input for the WithdrawFunds use case."""

    account_id: str
    amount: Decimal
    currency: str
    reference: Optional[str] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class TransferFundsDTO:
    """Input for the TransferFunds use case."""

    source_account_id: str
    destination_account_id: str
    amount: Decimal
    currency: str
    reference: str
    description: Optional[str] = None


@dataclass(frozen=True)
class FreezeAccountDTO:
    """Input for the FreezeAccount use case."""

    account_id: str
    reason: Optional[str] = None


@dataclass(frozen=True)
class CloseAccountDTO:
    """Input for the CloseAccount use case."""

    account_id: str


# ---------------------------------------------------------------------------
# Output DTOs (responses flowing out of use cases)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class AccountResponseDTO:
    """Output returned by most account use cases."""

    account_id: str
    owner_id: str
    account_type: str
    currency: str
    balance: Decimal
    status: str
    iban: str
    created_at: datetime
    updated_at: datetime
    credit_limit: Optional[Decimal] = None


@dataclass(frozen=True)
class TransferResponseDTO:
    """Output returned by the TransferFunds use case."""

    debit_transaction_id: str
    credit_transaction_id: str
    source_account_id: str
    destination_account_id: str
    amount: Decimal
    currency: str
    reference: str
