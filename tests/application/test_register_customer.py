"""
Unit tests for the RegisterCustomer use case.

Uses in-memory repository stubs — no database required.
"""

import pytest
from datetime import date, datetime, timezone
from typing import Optional, Sequence

from src.domain.entities.customer import Customer, KYCStatus
from src.domain.exceptions import DuplicateEntityError
from src.domain.repositories.customer_repository import CustomerRepository
from src.domain.value_objects.email import Email
from src.application.dtos.customer_dtos import RegisterCustomerDTO
from src.application.use_cases.register_customer import RegisterCustomer


class InMemoryCustomerRepository(CustomerRepository):
    """In-memory stub used for testing only."""

    def __init__(self) -> None:
        self._store: dict[str, Customer] = {}

    async def save(self, customer: Customer) -> None:
        self._store[customer.customer_id] = customer

    async def update(self, customer: Customer) -> None:
        self._store[customer.customer_id] = customer

    async def find_by_id(self, customer_id: str) -> Optional[Customer]:
        return self._store.get(customer_id)

    async def find_by_email(self, email: str) -> Optional[Customer]:
        return next(
            (c for c in self._store.values() if c.email.address == email.lower()),
            None,
        )

    async def find_by_national_id(self, national_id: str) -> Optional[Customer]:
        return next(
            (c for c in self._store.values() if c.national_id == national_id),
            None,
        )

    async def find_by_kyc_status(self, status: KYCStatus) -> Sequence[Customer]:
        return [c for c in self._store.values() if c.kyc_status == status]

    async def exists_by_email(self, email: str) -> bool:
        return any(c.email.address == email.lower() for c in self._store.values())

    async def exists_by_national_id(self, national_id: str) -> bool:
        return any(c.national_id == national_id for c in self._store.values())


@pytest.fixture
def repo() -> InMemoryCustomerRepository:
    return InMemoryCustomerRepository()


@pytest.fixture
def use_case(repo: InMemoryCustomerRepository) -> RegisterCustomer:
    return RegisterCustomer(repo)


_VALID_DTO = RegisterCustomerDTO(
    first_name="Alice",
    last_name="Marchetti",
    email="alice.marchetti@example.com",
    date_of_birth=date(1985, 7, 14),
    national_id="IT-RM-85L14H501Z",
    phone_number="+39 06 1234567",
)


@pytest.mark.asyncio
class TestRegisterCustomer:
    async def test_registers_customer_successfully(self, use_case, repo):
        result = await use_case.execute(_VALID_DTO)

        assert result.first_name == "Alice"
        assert result.last_name == "Marchetti"
        assert result.email == "alice.marchetti@example.com"
        assert result.kyc_status == "pending"
        assert result.customer_id

    async def test_customer_is_persisted(self, use_case, repo):
        result = await use_case.execute(_VALID_DTO)
        stored = await repo.find_by_id(result.customer_id)
        assert stored is not None
        assert stored.first_name == "Alice"

    async def test_duplicate_email_raises(self, use_case):
        await use_case.execute(_VALID_DTO)
        with pytest.raises(DuplicateEntityError):
            await use_case.execute(_VALID_DTO)

    async def test_duplicate_national_id_raises(self, use_case):
        await use_case.execute(_VALID_DTO)
        different_email_dto = RegisterCustomerDTO(
            first_name="Bob",
            last_name="Smith",
            email="bob@example.com",
            date_of_birth=date(1990, 1, 1),
            national_id="IT-RM-85L14H501Z",  # same national ID
        )
        with pytest.raises(DuplicateEntityError):
            await use_case.execute(different_email_dto)

    async def test_invalid_email_raises(self, use_case):
        bad_dto = RegisterCustomerDTO(
            first_name="Charlie",
            last_name="Brown",
            email="not-an-email",
            date_of_birth=date(1992, 3, 20),
            national_id="UNIQUE-ID-999",
        )
        with pytest.raises(Exception):  # EmailError from domain value object
            await use_case.execute(bad_dto)
