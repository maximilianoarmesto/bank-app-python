"""
Transaction DTOs — Application Layer

Data Transfer Objects for transaction-related use case inputs and outputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass(frozen=True)
class TransactionResponseDTO:
    """Output representation of a single transaction."""

    transaction_id: str
    account_id: str
    transaction_type: str
    amount: Decimal
    currency: str
    status: str
    reference: str
    created_at: datetime
    counterpart_account_id: Optional[str] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class GetAccountTransactionsDTO:
    """Input for the GetAccountTransactions query use case."""

    account_id: str
    limit: int = 50
    offset: int = 0


@dataclass(frozen=True)
class TransactionListResponseDTO:
    """Paginated list of transactions."""

    items: tuple[TransactionResponseDTO, ...]
    total: int
    limit: int
    offset: int
