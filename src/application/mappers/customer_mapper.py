"""
Customer Mapper — Application Layer

Converts Customer domain entities to CustomerResponseDTO.
"""

from __future__ import annotations

from src.domain.entities.customer import Customer
from src.application.dtos.customer_dtos import CustomerResponseDTO


class CustomerMapper:
    """Stateless mapper between Customer entity and CustomerResponseDTO."""

    @staticmethod
    def to_response_dto(customer: Customer) -> CustomerResponseDTO:
        return CustomerResponseDTO(
            customer_id=customer.customer_id,
            first_name=customer.first_name,
            last_name=customer.last_name,
            email=customer.email.address,
            date_of_birth=customer.date_of_birth,
            kyc_status=customer.kyc_status.value,
            created_at=customer.created_at,
            updated_at=customer.updated_at,
            phone_number=customer.phone_number,
        )
