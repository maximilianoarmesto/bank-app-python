"""
Account Mapper — Application Layer

Converts Account domain entities to AccountResponseDTO.
Never exposes raw domain entities beyond the application boundary.
"""

from __future__ import annotations

from src.domain.entities.account import Account
from src.application.dtos.account_dtos import AccountResponseDTO


class AccountMapper:
    """Stateless mapper between Account entity and AccountResponseDTO."""

    @staticmethod
    def to_response_dto(account: Account) -> AccountResponseDTO:
        return AccountResponseDTO(
            account_id=account.account_id,
            owner_id=account.owner_id,
            account_type=account.account_type.value,
            currency=account.currency,
            balance=account.balance,
            status=account.status.value,
            iban=account.iban,
            created_at=account.created_at,
            updated_at=account.updated_at,
            credit_limit=account.credit_limit,
        )
