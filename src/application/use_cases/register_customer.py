"""
RegisterCustomer Use Case — Application Layer

Creates a new bank customer after validating uniqueness constraints.
"""

from __future__ import annotations

from src.domain.entities.customer import Customer
from src.domain.exceptions import DuplicateEntityError
from src.domain.repositories.customer_repository import CustomerRepository
from src.domain.value_objects.email import Email

from src.application.dtos.customer_dtos import RegisterCustomerDTO, CustomerResponseDTO
from src.application.mappers.customer_mapper import CustomerMapper


class RegisterCustomer:
    """
    Use Case: Register a new customer.

    Pre-conditions:
    - No customer with the same email may already exist.
    - No customer with the same national_id may already exist.

    Post-conditions:
    - A new Customer in PENDING KYC state is persisted.
    - A CustomerResponseDTO is returned.
    """

    def __init__(self, customer_repository: CustomerRepository) -> None:
        self._customer_repo = customer_repository

    async def execute(self, dto: RegisterCustomerDTO) -> CustomerResponseDTO:
        # 1. Validate email format via domain value object.
        email = Email(dto.email)

        # 2. Uniqueness checks.
        if await self._customer_repo.exists_by_email(email.address):
            raise DuplicateEntityError("Customer", f"email={dto.email}")

        if await self._customer_repo.exists_by_national_id(dto.national_id):
            raise DuplicateEntityError("Customer", f"national_id={dto.national_id}")

        # 3. Create the domain entity.
        customer = Customer.register(
            first_name=dto.first_name,
            last_name=dto.last_name,
            email=email,
            date_of_birth=dto.date_of_birth,
            national_id=dto.national_id,
            phone_number=dto.phone_number,
        )

        # 4. Persist.
        await self._customer_repo.save(customer)

        return CustomerMapper.to_response_dto(customer)
