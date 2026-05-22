"""
Account HTTP Schemas — Interfaces Layer

Pydantic models for request validation and response serialisation.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field, field_validator

from src.application.dtos.account_dtos import AccountResponseDTO, TransferResponseDTO
from src.application.dtos.transaction_dtos import TransactionListResponseDTO, TransactionResponseDTO


# ---------------------------------------------------------------------------
# Request schemas
# ---------------------------------------------------------------------------


class OpenAccountRequest(BaseModel):
    owner_id: str = Field(..., examples=["cust-0000-0000-0000-000000000001"])
    account_type: str = Field(..., examples=["checking"])
    currency: str = Field(..., min_length=3, max_length=3, examples=["EUR"])
    iban: str = Field(..., examples=["GB82WEST12345698765432"])
    credit_limit: Optional[Decimal] = Field(None, ge=Decimal("0"), examples=[5000.00])

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, v: str) -> str:
        return v.upper()

    @field_validator("account_type")
    @classmethod
    def validate_account_type(cls, v: str) -> str:
        allowed = {"checking", "savings", "credit"}
        if v not in allowed:
            raise ValueError(f"account_type must be one of {sorted(allowed)}")
        return v


class DepositRequest(BaseModel):
    amount: Decimal = Field(..., gt=Decimal("0"), examples=[500.00])
    currency: str = Field(..., min_length=3, max_length=3, examples=["EUR"])
    reference: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=255)

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, v: str) -> str:
        return v.upper()


class WithdrawRequest(BaseModel):
    amount: Decimal = Field(..., gt=Decimal("0"), examples=[200.00])
    currency: str = Field(..., min_length=3, max_length=3, examples=["EUR"])
    reference: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=255)

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, v: str) -> str:
        return v.upper()


class TransferRequest(BaseModel):
    source_account_id: str = Field(..., examples=["acct-0000-0000-0000-000000000001"])
    destination_account_id: str = Field(..., examples=["acct-0000-0000-0000-000000000002"])
    amount: Decimal = Field(..., gt=Decimal("0"), examples=[150.00])
    currency: str = Field(..., min_length=3, max_length=3, examples=["EUR"])
    reference: str = Field(..., min_length=1, max_length=100, examples=["REF-2024-001"])
    description: Optional[str] = Field(None, max_length=255)

    @field_validator("currency")
    @classmethod
    def uppercase_currency(cls, v: str) -> str:
        return v.upper()


# ---------------------------------------------------------------------------
# Response schemas
# ---------------------------------------------------------------------------


class AccountResponse(BaseModel):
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

    @classmethod
    def from_dto(cls, dto: AccountResponseDTO) -> "AccountResponse":
        return cls(
            account_id=dto.account_id,
            owner_id=dto.owner_id,
            account_type=dto.account_type,
            currency=dto.currency,
            balance=dto.balance,
            status=dto.status,
            iban=dto.iban,
            created_at=dto.created_at,
            updated_at=dto.updated_at,
            credit_limit=dto.credit_limit,
        )


class TransferResponse(BaseModel):
    debit_transaction_id: str
    credit_transaction_id: str
    source_account_id: str
    destination_account_id: str
    amount: Decimal
    currency: str
    reference: str

    @classmethod
    def from_dto(cls, dto: TransferResponseDTO) -> "TransferResponse":
        return cls(
            debit_transaction_id=dto.debit_transaction_id,
            credit_transaction_id=dto.credit_transaction_id,
            source_account_id=dto.source_account_id,
            destination_account_id=dto.destination_account_id,
            amount=dto.amount,
            currency=dto.currency,
            reference=dto.reference,
        )


class TransactionResponse(BaseModel):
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

    @classmethod
    def from_dto(cls, dto: TransactionResponseDTO) -> "TransactionResponse":
        return cls(
            transaction_id=dto.transaction_id,
            account_id=dto.account_id,
            transaction_type=dto.transaction_type,
            amount=dto.amount,
            currency=dto.currency,
            status=dto.status,
            reference=dto.reference,
            created_at=dto.created_at,
            counterpart_account_id=dto.counterpart_account_id,
            description=dto.description,
        )


class TransactionListResponse(BaseModel):
    items: list[TransactionResponse]
    total: int
    limit: int
    offset: int

    @classmethod
    def from_dto(cls, dto: TransactionListResponseDTO) -> "TransactionListResponse":
        return cls(
            items=[TransactionResponse.from_dto(tx) for tx in dto.items],
            total=dto.total,
            limit=dto.limit,
            offset=dto.offset,
        )
