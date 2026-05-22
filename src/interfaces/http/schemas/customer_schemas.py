"""
Customer HTTP Schemas — Interfaces Layer

Pydantic models for request validation and response serialisation.
These are DISTINCT from domain entities and application DTOs —
they are an HTTP-specific representation.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from src.application.dtos.customer_dtos import CustomerResponseDTO


class RegisterCustomerRequest(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100, examples=["Alice"])
    last_name: str = Field(..., min_length=1, max_length=100, examples=["Marchetti"])
    email: EmailStr = Field(..., examples=["alice.marchetti@example.com"])
    date_of_birth: date = Field(..., examples=["1985-07-14"])
    national_id: str = Field(..., min_length=1, max_length=50, examples=["IT-RM-85L14H501Z"])
    phone_number: Optional[str] = Field(None, examples=["+39 06 1234567"])

    model_config = {"json_schema_extra": {"example": {
        "first_name": "Alice",
        "last_name": "Marchetti",
        "email": "alice.marchetti@example.com",
        "date_of_birth": "1985-07-14",
        "national_id": "IT-RM-85L14H501Z",
        "phone_number": "+39 06 1234567",
    }}}


class CustomerResponse(BaseModel):
    customer_id: str
    first_name: str
    last_name: str
    email: str
    date_of_birth: date
    kyc_status: str
    created_at: datetime
    updated_at: datetime
    phone_number: Optional[str] = None

    @classmethod
    def from_dto(cls, dto: CustomerResponseDTO) -> "CustomerResponse":
        return cls(
            customer_id=dto.customer_id,
            first_name=dto.first_name,
            last_name=dto.last_name,
            email=dto.email,
            date_of_birth=dto.date_of_birth,
            kyc_status=dto.kyc_status,
            created_at=dto.created_at,
            updated_at=dto.updated_at,
            phone_number=dto.phone_number,
        )
