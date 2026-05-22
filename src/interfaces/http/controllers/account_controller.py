"""
Account Controller — Interfaces Layer

Thin HTTP adapter for account-related use cases.
Input validation lives here; business rules live in the domain.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.application.dtos.account_dtos import (
    AccountResponseDTO,
    DepositFundsDTO,
    OpenAccountDTO,
    TransferFundsDTO,
    TransferResponseDTO,
    WithdrawFundsDTO,
)
from src.application.dtos.transaction_dtos import GetAccountTransactionsDTO
from src.application.use_cases.deposit_funds import DepositFunds
from src.application.use_cases.get_account import GetAccount, GetAccountDTO
from src.application.use_cases.get_account_transactions import GetAccountTransactions
from src.application.use_cases.open_account import OpenAccount
from src.application.use_cases.transfer_funds import TransferFunds
from src.application.use_cases.withdraw_funds import WithdrawFunds
from src.interfaces.http.dependencies import (
    get_deposit_funds_use_case,
    get_get_account_transactions_use_case,
    get_get_account_use_case,
    get_open_account_use_case,
    get_transfer_funds_use_case,
    get_withdraw_funds_use_case,
)
from src.interfaces.http.schemas.account_schemas import (
    AccountResponse,
    DepositRequest,
    OpenAccountRequest,
    TransactionListResponse,
    TransferRequest,
    TransferResponse,
    WithdrawRequest,
)

router = APIRouter(prefix="/accounts", tags=["Accounts"])


@router.post(
    "/",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Open a new bank account",
)
async def open_account(
    body: OpenAccountRequest,
    use_case: Annotated[OpenAccount, Depends(get_open_account_use_case)],
) -> AccountResponse:
    """
    Open a new bank account for a KYC-verified customer.

    - `account_type`: one of `checking`, `savings`, `credit`
    - `currency`: 3-letter ISO 4217 code (e.g. `EUR`, `USD`)
    - `iban`: must be a valid IBAN for a supported country
    """
    dto = OpenAccountDTO(
        owner_id=body.owner_id,
        account_type=body.account_type,
        currency=body.currency,
        iban=body.iban,
        credit_limit=body.credit_limit,
    )
    result: AccountResponseDTO = await use_case.execute(dto)
    return AccountResponse.from_dto(result)


@router.get(
    "/{account_id}",
    response_model=AccountResponse,
    summary="Get account by ID",
)
async def get_account(
    account_id: str,
    use_case: Annotated[GetAccount, Depends(get_get_account_use_case)],
) -> AccountResponse:
    """Retrieve account details by its unique ID."""
    result: AccountResponseDTO = await use_case.execute(GetAccountDTO(account_id=account_id))
    return AccountResponse.from_dto(result)


@router.post(
    "/{account_id}/deposit",
    response_model=AccountResponse,
    summary="Deposit funds",
)
async def deposit_funds(
    account_id: str,
    body: DepositRequest,
    use_case: Annotated[DepositFunds, Depends(get_deposit_funds_use_case)],
) -> AccountResponse:
    """Credit the given amount to the account."""
    dto = DepositFundsDTO(
        account_id=account_id,
        amount=body.amount,
        currency=body.currency,
        reference=body.reference,
        description=body.description,
    )
    result: AccountResponseDTO = await use_case.execute(dto)
    return AccountResponse.from_dto(result)


@router.post(
    "/{account_id}/withdraw",
    response_model=AccountResponse,
    summary="Withdraw funds",
)
async def withdraw_funds(
    account_id: str,
    body: WithdrawRequest,
    use_case: Annotated[WithdrawFunds, Depends(get_withdraw_funds_use_case)],
) -> AccountResponse:
    """Debit the given amount from the account."""
    dto = WithdrawFundsDTO(
        account_id=account_id,
        amount=body.amount,
        currency=body.currency,
        reference=body.reference,
        description=body.description,
    )
    result: AccountResponseDTO = await use_case.execute(dto)
    return AccountResponse.from_dto(result)


@router.post(
    "/transfer",
    response_model=TransferResponse,
    summary="Transfer funds between accounts",
)
async def transfer_funds(
    body: TransferRequest,
    use_case: Annotated[TransferFunds, Depends(get_transfer_funds_use_case)],
) -> TransferResponse:
    """
    Transfer funds between two accounts.

    Both accounts must be ACTIVE and share the same currency.
    A debit transaction is recorded on the source account and a
    credit transaction on the destination account.
    """
    dto = TransferFundsDTO(
        source_account_id=body.source_account_id,
        destination_account_id=body.destination_account_id,
        amount=body.amount,
        currency=body.currency,
        reference=body.reference,
        description=body.description,
    )
    result: TransferResponseDTO = await use_case.execute(dto)
    return TransferResponse.from_dto(result)


@router.get(
    "/{account_id}/transactions",
    response_model=TransactionListResponse,
    summary="List account transactions",
)
async def get_account_transactions(
    account_id: str,
    limit: int = 50,
    offset: int = 0,
    use_case: Annotated[
        GetAccountTransactions, Depends(get_get_account_transactions_use_case)
    ] = None,
) -> TransactionListResponse:
    """
    Return a paginated list of transactions for the given account,
    ordered newest first.
    """
    dto = GetAccountTransactionsDTO(
        account_id=account_id,
        limit=min(limit, 200),   # cap page size
        offset=max(offset, 0),
    )
    result = await use_case.execute(dto)
    return TransactionListResponse.from_dto(result)
