"""
Customer Entity — Domain Layer

Represents a bank customer. Protects invariants around identity,
contact information, and KYC status.
"""

from __future__ import annotations

import uuid
from datetime import date, datetime, timezone
from enum import Enum
from typing import Optional

from src.domain.value_objects.email import Email
from src.domain.value_objects.money import Money


class KYCStatus(str, Enum):
    PENDING = "pending"
    VERIFIED = "verified"
    REJECTED = "rejected"


class CustomerError(Exception):
    """Base domain exception for customer-related errors."""


class Customer:
    """
    Bank customer entity.

    A customer can own one or more accounts. KYC verification
    status controls which operations are permitted.
    """

    def __init__(
        self,
        customer_id: str,
        first_name: str,
        last_name: str,
        email: Email,
        date_of_birth: date,
        national_id: str,
        kyc_status: KYCStatus,
        created_at: datetime,
        updated_at: datetime,
        phone_number: Optional[str] = None,
    ) -> None:
        if not customer_id:
            raise CustomerError("customer_id must not be empty.")
        if not first_name.strip():
            raise CustomerError("first_name must not be blank.")
        if not last_name.strip():
            raise CustomerError("last_name must not be blank.")
        if not national_id.strip():
            raise CustomerError("national_id must not be blank.")
        if date_of_birth >= datetime.now(tz=timezone.utc).date():
            raise CustomerError("date_of_birth must be in the past.")

        self._customer_id = customer_id
        self._first_name = first_name.strip()
        self._last_name = last_name.strip()
        self._email = email
        self._date_of_birth = date_of_birth
        self._national_id = national_id.strip()
        self._kyc_status = kyc_status
        self._created_at = created_at
        self._updated_at = updated_at
        self._phone_number = phone_number

    # ------------------------------------------------------------------
    # Factory
    # ------------------------------------------------------------------

    @classmethod
    def register(
        cls,
        first_name: str,
        last_name: str,
        email: Email,
        date_of_birth: date,
        national_id: str,
        phone_number: Optional[str] = None,
    ) -> "Customer":
        """Factory for creating a new customer in PENDING KYC state."""
        now = datetime.now(tz=timezone.utc)
        return cls(
            customer_id=str(uuid.uuid4()),
            first_name=first_name,
            last_name=last_name,
            email=email,
            date_of_birth=date_of_birth,
            national_id=national_id,
            kyc_status=KYCStatus.PENDING,
            created_at=now,
            updated_at=now,
            phone_number=phone_number,
        )

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def customer_id(self) -> str:
        return self._customer_id

    @property
    def first_name(self) -> str:
        return self._first_name

    @property
    def last_name(self) -> str:
        return self._last_name

    @property
    def full_name(self) -> str:
        return f"{self._first_name} {self._last_name}"

    @property
    def email(self) -> Email:
        return self._email

    @property
    def date_of_birth(self) -> date:
        return self._date_of_birth

    @property
    def national_id(self) -> str:
        return self._national_id

    @property
    def kyc_status(self) -> KYCStatus:
        return self._kyc_status

    @property
    def created_at(self) -> datetime:
        return self._created_at

    @property
    def updated_at(self) -> datetime:
        return self._updated_at

    @property
    def phone_number(self) -> Optional[str]:
        return self._phone_number

    # ------------------------------------------------------------------
    # Domain behaviour
    # ------------------------------------------------------------------

    def verify_kyc(self) -> None:
        if self._kyc_status == KYCStatus.VERIFIED:
            raise CustomerError("Customer is already KYC-verified.")
        self._kyc_status = KYCStatus.VERIFIED
        self._updated_at = datetime.now(tz=timezone.utc)

    def reject_kyc(self) -> None:
        if self._kyc_status == KYCStatus.REJECTED:
            raise CustomerError("Customer KYC is already rejected.")
        self._kyc_status = KYCStatus.REJECTED
        self._updated_at = datetime.now(tz=timezone.utc)

    def update_email(self, new_email: Email) -> None:
        self._email = new_email
        self._updated_at = datetime.now(tz=timezone.utc)

    def update_phone(self, phone_number: str) -> None:
        self._phone_number = phone_number
        self._updated_at = datetime.now(tz=timezone.utc)

    def is_kyc_verified(self) -> bool:
        return self._kyc_status == KYCStatus.VERIFIED

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Customer):
            return NotImplemented
        return self._customer_id == other._customer_id

    def __repr__(self) -> str:
        return (
            f"Customer(id={self._customer_id!r}, name={self.full_name!r}, "
            f"kyc={self._kyc_status.value!r})"
        )
