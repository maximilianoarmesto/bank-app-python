"""
OpenAccount Use Case — Application Layer

Orchestrates the creation of a new bank account for an existing,
KYC-verified customer.
"""

from __future__ import annotations

from src.domain.entities.account import Account, AccountType
from src.domain.entities.customer import KYCStatus
from src.domain.exceptions import EntityNotFoundError, BusinessRuleViolationError
from src.domain.repositories.account_repository import AccountRepository
from src.domain.repositories.customer_repository import CustomerRepository

from src.application.dtos.account_dtos import OpenAccountDTO, AccountResponseDTO
from src.application.mappers.account_mapper import AccountMapper


class OpenAccount:
    """
    Use Case: Open a new bank account.

    Pre-conditions:
    - The customer must exist and be KYC-verified.
    - account_type must be a valid AccountType value.

    Post-conditions:
    - A new Account is persisted with ACTIVE status and zero balance.
    - An AccountResponseDTO is returned.
    """

    def __init__(
        self,
        account_repository: AccountRepository,
        customer_repository: CustomerRepository,
    ) -> None:
        self._account_repo = account_repository
        self._customer_repo = customer_repository

    async def execute(self, dto: OpenAccountDTO) -> AccountResponseDTO:
        # 1. Verify that the customer exists.
        customer = await self._customer_repo.find_by_id(dto.owner_id)
        if customer is None:
            raise EntityNotFoundError("Customer", dto.owner_id)

        # 2. Enforce KYC requirement before opening an account.
        if not customer.is_kyc_verified():
            raise BusinessRuleViolationError(
                f"Customer {dto.owner_id!r} must be KYC-verified before opening an account."
            )

        # 3. Validate account type.
        try:
            account_type = AccountType(dto.account_type)
        except ValueError:
            raise BusinessRuleViolationError(
                f"Invalid account type: {dto.account_type!r}. "
                f"Must be one of: {[t.value for t in AccountType]}."
            )

        # 4. Create the domain entity (invariants enforced inside Account.open).
        account = Account.open(
            owner_id=dto.owner_id,
            account_type=account_type,
            currency=dto.currency,
            iban=dto.iban,
            credit_limit=dto.credit_limit,
        )

        # 5. Persist.
        await self._account_repo.save(account)

        # 6. Return DTO — never expose the domain entity directly.
        return AccountMapper.to_response_dto(account)
