"""
GetAccount Use Case — Application Layer

Retrieves an account by ID and returns an AccountResponseDTO.
"""

from __future__ import annotations

from dataclasses import dataclass

from src.domain.exceptions import EntityNotFoundError
from src.domain.repositories.account_repository import AccountRepository

from src.application.dtos.account_dtos import AccountResponseDTO
from src.application.mappers.account_mapper import AccountMapper


@dataclass(frozen=True)
class GetAccountDTO:
    account_id: str


class GetAccount:
    """
    Use Case: Retrieve an account by its ID.

    Post-conditions:
    - Returns an AccountResponseDTO if found.
    - Raises EntityNotFoundError otherwise.
    """

    def __init__(self, account_repository: AccountRepository) -> None:
        self._account_repo = account_repository

    async def execute(self, dto: GetAccountDTO) -> AccountResponseDTO:
        account = await self._account_repo.find_by_id(dto.account_id)
        if account is None:
            raise EntityNotFoundError("Account", dto.account_id)
        return AccountMapper.to_response_dto(account)
