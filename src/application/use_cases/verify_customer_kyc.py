"""
VerifyCustomerKYC Use Case — Application Layer

Marks a customer as KYC-verified, enabling account opening.
"""

from __future__ import annotations

from src.domain.exceptions import EntityNotFoundError
from src.domain.repositories.customer_repository import CustomerRepository

from src.application.dtos.customer_dtos import VerifyCustomerKYCDTO, CustomerResponseDTO
from src.application.mappers.customer_mapper import CustomerMapper


class VerifyCustomerKYC:
    """
    Use Case: Mark a customer as KYC-verified.

    Pre-conditions:
    - Customer must exist.
    - Customer must not already be verified (enforced by domain).

    Post-conditions:
    - Customer KYC status changed to VERIFIED.
    """

    def __init__(self, customer_repository: CustomerRepository) -> None:
        self._customer_repo = customer_repository

    async def execute(self, dto: VerifyCustomerKYCDTO) -> CustomerResponseDTO:
        customer = await self._customer_repo.find_by_id(dto.customer_id)
        if customer is None:
            raise EntityNotFoundError("Customer", dto.customer_id)

        # Domain entity enforces the transition rules.
        customer.verify_kyc()

        await self._customer_repo.update(customer)

        return CustomerMapper.to_response_dto(customer)
