"""
Customer DTOs — Application Layer

Data Transfer Objects for customer-related use case inputs and outputs.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


# ---------------------------------------------------------------------------
# Input DTOs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class RegisterCustomerDTO:
    """Input for the RegisterCustomer use case."""

    first_name: str
    last_name: str
    email: str
    date_of_birth: date
    national_id: str
    phone_number: Optional[str] = None


@dataclass(frozen=True)
class UpdateCustomerEmailDTO:
    """Input for the UpdateCustomerEmail use case."""

    customer_id: str
    new_email: str


@dataclass(frozen=True)
class VerifyCustomerKYCDTO:
    """Input for the VerifyCustomerKYC use case."""

    customer_id: str


@dataclass(frozen=True)
class GetCustomerDTO:
    """Input for the GetCustomer query use case."""

    customer_id: str


# ---------------------------------------------------------------------------
# Output DTOs
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class CustomerResponseDTO:
    """Output returned by customer use cases."""

    customer_id: str
    first_name: str
    last_name: str
    email: str
    date_of_birth: date
    kyc_status: str
    created_at: datetime
    updated_at: datetime
    phone_number: Optional[str] = None
