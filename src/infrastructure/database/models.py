"""
Database Row Schemas — Infrastructure Layer

Plain dataclasses that mirror PostgreSQL table rows.
These are NEVER exposed beyond the infrastructure layer — they exist
solely as an intermediate representation for mapping DB rows → domain entities.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional


@dataclass
class AccountRow:
    account_id: str
    owner_id: str
    account_type: str
    currency: str
    balance: Decimal
    status: str
    iban: str
    created_at: datetime
    updated_at: datetime
    credit_limit: Optional[Decimal]


@dataclass
class CustomerRow:
    customer_id: str
    first_name: str
    last_name: str
    email: str
    date_of_birth: datetime   # stored as DATE, returned as datetime by asyncpg
    national_id: str
    kyc_status: str
    created_at: datetime
    updated_at: datetime
    phone_number: Optional[str]


@dataclass
class TransactionRow:
    transaction_id: str
    account_id: str
    transaction_type: str
    amount: Decimal
    currency: str
    status: str
    reference: str
    created_at: datetime
    counterpart_account_id: Optional[str]
    description: Optional[str]
    metadata: Optional[dict]
