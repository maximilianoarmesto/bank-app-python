"""
Transaction Mapper — Application Layer

Converts Transaction domain entities to TransactionResponseDTO.
"""

from __future__ import annotations

from src.domain.entities.transaction import Transaction
from src.application.dtos.transaction_dtos import TransactionResponseDTO


class TransactionMapper:
    """Stateless mapper between Transaction entity and TransactionResponseDTO."""

    @staticmethod
    def to_response_dto(transaction: Transaction) -> TransactionResponseDTO:
        return TransactionResponseDTO(
            transaction_id=transaction.transaction_id,
            account_id=transaction.account_id,
            transaction_type=transaction.transaction_type.value,
            amount=transaction.amount.amount,
            currency=transaction.amount.currency,
            status=transaction.status.value,
            reference=transaction.reference,
            created_at=transaction.created_at,
            counterpart_account_id=transaction.counterpart_account_id,
            description=transaction.description,
        )
