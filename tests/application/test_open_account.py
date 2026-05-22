"""
Unit tests for the OpenAccount use case.
"""

import pytest
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Optional, Sequence

from src.domain.entities.account import Account, AccountStatus
from src.domain.entities.customer import Customer, KYCStatus
from src.domain.exceptions import BusinessRuleViolationError, EntityNotFoundError
from src.domain.repositories.account_repository import AccountRepository
from src.domain.repositories.customer_repository import CustomerRepository
from src.domain.value_objects.email import Email
from src.application.dtos.account_dtos import OpenAccountDTO
from src.application.use_cases.open_account import OpenAccount


# ------------------------------------------------------------------
# In-memory stubs
# ------------------------------------------------------------------


class InMemoryAccountRepository(AccountRepository):
    def __init__(self) -> None:
        self._store: dict[str, Account] = {}

    async def save(self, account: Account) -> None:
        self._store[account.account_id] = account

    async def update(self, account: Account) -> None:
        self._store[account.account_id] = account

    async def find_by_id(self, account_id: str) -> Optional[Account]:
        return self._store.get(account_id)

    async def find_by_iban(self, iban: str) -> Optional[Account]:
        return next((a for a in self._store.values() if a.iban == iban), None)

    async def find_by_owner(self, owner_id: str) -> Sequence[Account]:
        return [a for a in self._store.values() if a.owner_id == owner_id]

    async def find_by_status(self, status: AccountStatus) -> Sequence[Account]:
        return [a for a in self._store.values() if a.status == status]

    async def exists(self, account_id: str) -> bool:
        return account_id in self._store

    async def delete(self, account_id: str) -> None:
        self._store.pop(account_id, None)


class InMemoryCustomerRepository(CustomerRepository):
    def __init__(self, customer: Optional[Customer] = None) -> None:
        self._store: dict[str, Customer] = {}
        if customer:
            self._store[customer.customer_id] = customer

    async def save(self, customer: Customer) -> None:
        self._store[customer.customer_id] = customer

    async def update(self, customer: Customer) -> None:
        self._store[customer.customer_id] = customer

    async def find_by_id(self, customer_id: str) -> Optional[Customer]:
        return self._store.get(customer_id)

    async def find_by_email(self, email: str) -> Optional[Customer]:
        return next((c for c in self._store.values() if c.email.address == email), None)

    async def find_by_national_id(self, national_id: str) -> Optional[Customer]:
        return next((c for c in self._store.values() if c.national_id == national_id), None)

    async def find_by_kyc_status(self, status: KYCStatus) -> Sequence[Customer]:
        return [c for c in self._store.values() if c.kyc_status == status]

    async def exists_by_email(self, email: str) -> bool:
        return any(c.email.address == email for c in self._store.values())

    async def exists_by_national_id(self, national_id: str) -> bool:
        return any(c.national_id == national_id for c in self._store.values())


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------


def make_verified_customer(customer_id: str = "cust-1") -> Customer:
    customer = Customer.register(
        first_name="Alice",
        last_name="Test",
        email=Email("alice@example.com"),
        date_of_birth=date(1990, 1, 1),
        national_id="ID-001",
    )
    customer.verify_kyc()
    # Patch ID for predictability
    object.__setattr__(customer, "_customer_id", customer_id)
    return customer


# ------------------------------------------------------------------
# Tests
# ------------------------------------------------------------------


@pytest.mark.asyncio
class TestOpenAccount:
    async def test_opens_account_for_verified_customer(self):
        customer = make_verified_customer()
        account_repo = InMemoryAccountRepository()
        customer_repo = InMemoryCustomerRepository(customer)
        use_case = OpenAccount(account_repo, customer_repo)

        dto = OpenAccountDTO(
            owner_id=customer.customer_id,
            account_type="checking",
            currency="EUR",
            iban="GB82WEST12345698765432",
        )
        result = await use_case.execute(dto)

        assert result.owner_id == customer.customer_id
        assert result.balance == Decimal("0")
        assert result.status == "active"
        assert result.currency == "EUR"

    async def test_non_existent_customer_raises(self):
        use_case = OpenAccount(InMemoryAccountRepository(), InMemoryCustomerRepository())
        dto = OpenAccountDTO(
            owner_id="does-not-exist",
            account_type="checking",
            currency="EUR",
            iban="GB82WEST12345698765432",
        )
        with pytest.raises(EntityNotFoundError):
            await use_case.execute(dto)

    async def test_unverified_customer_raises(self):
        customer = Customer.register(
            first_name="Bob",
            last_name="Test",
            email=Email("bob@example.com"),
            date_of_birth=date(1990, 1, 1),
            national_id="ID-002",
        )
        customer_repo = InMemoryCustomerRepository(customer)
        use_case = OpenAccount(InMemoryAccountRepository(), customer_repo)

        dto = OpenAccountDTO(
            owner_id=customer.customer_id,
            account_type="checking",
            currency="EUR",
            iban="GB82WEST12345698765432",
        )
        with pytest.raises(BusinessRuleViolationError):
            await use_case.execute(dto)

    async def test_invalid_account_type_raises(self):
        customer = make_verified_customer()
        use_case = OpenAccount(
            InMemoryAccountRepository(),
            InMemoryCustomerRepository(customer),
        )
        dto = OpenAccountDTO(
            owner_id=customer.customer_id,
            account_type="mortgage",  # invalid type
            currency="EUR",
            iban="GB82WEST12345698765432",
        )
        with pytest.raises(BusinessRuleViolationError):
            await use_case.execute(dto)
