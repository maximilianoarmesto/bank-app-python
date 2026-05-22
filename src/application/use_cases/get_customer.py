"""
GetCustomer Use Case — Application Layer

Retrieves a customer by ID and returns a CustomerResponseDTO.
"""

from __future__ import annotations

from src.domain.exceptions import EntityNotFoundError
from src.domain.repositories.customer_repository import CustomerRepository

from src.application.dtos.customer_dtos import GetCustomerDTO, CustomerResponseDTO
from src.application.mappers.customer_mapper import CustomerMapper


class GetCustomer:
    """
    Use Case: Retrieve a customer by their ID.

    Post-conditions:
    - Returns a CustomerResponseDTO if found.
    - Raises EntityNotFoundError if the customer does not exist.
    """

    def __init__(self, customer_repository: CustomerRepository) -> None:
        self._customer_repo = customer_repository

    async def execute(self, dto: GetCustomerDTO) -> CustomerResponseDTO:
        customer = await self._customer_repo.find_by_id(dto.customer_id)
        if customer is None:
            raise EntityNotFoundError("Customer", dto.customer_id)
        return CustomerMapper.to_response_dto(customer)
