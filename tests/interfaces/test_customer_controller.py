"""
Integration tests for the /api/v1/customers endpoints.

Uses FastAPI's TestClient (via httpx) with dependency overrides
— no real database is required.
"""

import pytest
from datetime import date, datetime, timezone
from typing import Optional, Sequence

from fastapi.testclient import TestClient

from src.domain.entities.customer import Customer, KYCStatus
from src.domain.exceptions import DuplicateEntityError
from src.domain.repositories.customer_repository import CustomerRepository
from src.domain.value_objects.email import Email
from src.interfaces.http.app import create_app
from src.interfaces.http.dependencies import (
    get_register_customer_use_case,
    get_get_customer_use_case,
    get_verify_kyc_use_case,
)
from src.application.use_cases.register_customer import RegisterCustomer
from src.application.use_cases.get_customer import GetCustomer
from src.application.use_cases.verify_customer_kyc import VerifyCustomerKYC


# ------------------------------------------------------------------
# Minimal in-memory repository stub
# ------------------------------------------------------------------


class StubCustomerRepository(CustomerRepository):
    def __init__(self) -> None:
        self._store: dict[str, Customer] = {}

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
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture
def client():
    """FastAPI test client with dependency overrides."""
    repo = StubCustomerRepository()

    app = create_app()

    async def override_register():
        return RegisterCustomer(repo)

    async def override_get():
        return GetCustomer(repo)

    async def override_verify():
        return VerifyCustomerKYC(repo)

    app.dependency_overrides[get_register_customer_use_case] = override_register
    app.dependency_overrides[get_get_customer_use_case] = override_get
    app.dependency_overrides[get_verify_kyc_use_case] = override_verify

    with TestClient(app, raise_server_exceptions=True) as c:
        yield c


_REGISTER_PAYLOAD = {
    "first_name": "Alice",
    "last_name": "Marchetti",
    "email": "alice.marchetti@example.com",
    "date_of_birth": "1985-07-14",
    "national_id": "IT-RM-85L14H501Z",
    "phone_number": "+39 06 1234567",
}


class TestRegisterCustomerEndpoint:
    def test_returns_201_on_success(self, client):
        response = client.post("/api/v1/customers/", json=_REGISTER_PAYLOAD)
        assert response.status_code == 201

    def test_response_contains_customer_id(self, client):
        response = client.post("/api/v1/customers/", json=_REGISTER_PAYLOAD)
        body = response.json()
        assert "customer_id" in body
        assert body["kyc_status"] == "pending"

    def test_duplicate_email_returns_409(self, client):
        client.post("/api/v1/customers/", json=_REGISTER_PAYLOAD)
        response = client.post("/api/v1/customers/", json=_REGISTER_PAYLOAD)
        assert response.status_code == 409

    def test_invalid_email_returns_422(self, client):
        payload = {**_REGISTER_PAYLOAD, "email": "not-an-email"}
        response = client.post("/api/v1/customers/", json=payload)
        assert response.status_code == 422


class TestGetCustomerEndpoint:
    def test_returns_customer_by_id(self, client):
        created = client.post("/api/v1/customers/", json=_REGISTER_PAYLOAD).json()
        response = client.get(f"/api/v1/customers/{created['customer_id']}")
        assert response.status_code == 200
        assert response.json()["email"] == "alice.marchetti@example.com"

    def test_unknown_id_returns_404(self, client):
        response = client.get("/api/v1/customers/does-not-exist")
        assert response.status_code == 404


class TestVerifyKYCEndpoint:
    def test_kyc_verification_returns_verified_status(self, client):
        created = client.post("/api/v1/customers/", json=_REGISTER_PAYLOAD).json()
        response = client.post(f"/api/v1/customers/{created['customer_id']}/kyc/verify")
        assert response.status_code == 200
        assert response.json()["kyc_status"] == "verified"
