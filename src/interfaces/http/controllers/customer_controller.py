"""
Customer Controller — Interfaces Layer

Thin HTTP adapter for customer-related use cases.
Responsibilities: validate input → call use case → serialize output.
Zero business logic lives here.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.application.dtos.customer_dtos import (
    CustomerResponseDTO,
    GetCustomerDTO,
    RegisterCustomerDTO,
    VerifyCustomerKYCDTO,
)
from src.application.use_cases.get_customer import GetCustomer
from src.application.use_cases.register_customer import RegisterCustomer
from src.application.use_cases.verify_customer_kyc import VerifyCustomerKYC
from src.interfaces.http.dependencies import (
    get_get_customer_use_case,
    get_register_customer_use_case,
    get_verify_kyc_use_case,
)
from src.interfaces.http.schemas.customer_schemas import (
    RegisterCustomerRequest,
    CustomerResponse,
)

router = APIRouter(prefix="/customers", tags=["Customers"])


@router.post(
    "/",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new customer",
)
async def register_customer(
    body: RegisterCustomerRequest,
    use_case: Annotated[RegisterCustomer, Depends(get_register_customer_use_case)],
) -> CustomerResponse:
    """
    Register a brand-new bank customer.

    The customer is created in **PENDING** KYC state.
    A KYC verification step must follow before account opening is permitted.
    """
    dto = RegisterCustomerDTO(
        first_name=body.first_name,
        last_name=body.last_name,
        email=body.email,
        date_of_birth=body.date_of_birth,
        national_id=body.national_id,
        phone_number=body.phone_number,
    )
    result: CustomerResponseDTO = await use_case.execute(dto)
    return CustomerResponse.from_dto(result)


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    summary="Get customer by ID",
)
async def get_customer(
    customer_id: str,
    use_case: Annotated[GetCustomer, Depends(get_get_customer_use_case)],
) -> CustomerResponse:
    """Retrieve full customer details by their unique ID."""
    dto = GetCustomerDTO(customer_id=customer_id)
    result: CustomerResponseDTO = await use_case.execute(dto)
    return CustomerResponse.from_dto(result)


@router.post(
    "/{customer_id}/kyc/verify",
    response_model=CustomerResponse,
    summary="Mark customer as KYC-verified",
)
async def verify_customer_kyc(
    customer_id: str,
    use_case: Annotated[VerifyCustomerKYC, Depends(get_verify_kyc_use_case)],
) -> CustomerResponse:
    """
    Mark a customer's KYC as verified.

    Once verified, the customer is eligible to open bank accounts.
    """
    dto = VerifyCustomerKYCDTO(customer_id=customer_id)
    result: CustomerResponseDTO = await use_case.execute(dto)
    return CustomerResponse.from_dto(result)
