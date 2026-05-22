"""
Global Exception Handlers — Interfaces Layer

Maps domain and application exceptions to appropriate HTTP responses.
Business rule exceptions MUST never leak raw stack traces to clients.
"""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from src.domain.exceptions import (
    BusinessRuleViolationError,
    DomainError,
    DuplicateEntityError,
    EntityNotFoundError,
    UnauthorisedOperationError,
)
from src.domain.entities.account import (
    AccountClosedError,
    AccountFrozenError,
    InsufficientFundsError,
    InvalidAmountError,
)
from src.domain.services.transfer_service import TransferError


def _error_body(code: str, message: str) -> dict:
    return {"error": {"code": code, "message": message}}


def register_exception_handlers(app: FastAPI) -> None:
    """Attach all global exception handlers to the FastAPI app."""

    @app.exception_handler(EntityNotFoundError)
    async def handle_not_found(request: Request, exc: EntityNotFoundError) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content=_error_body("NOT_FOUND", str(exc)),
        )

    @app.exception_handler(DuplicateEntityError)
    async def handle_duplicate(request: Request, exc: DuplicateEntityError) -> JSONResponse:
        return JSONResponse(
            status_code=409,
            content=_error_body("CONFLICT", str(exc)),
        )

    @app.exception_handler(InsufficientFundsError)
    async def handle_insufficient_funds(
        request: Request, exc: InsufficientFundsError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body("INSUFFICIENT_FUNDS", str(exc)),
        )

    @app.exception_handler(AccountFrozenError)
    async def handle_frozen(request: Request, exc: AccountFrozenError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body("ACCOUNT_FROZEN", str(exc)),
        )

    @app.exception_handler(AccountClosedError)
    async def handle_closed(request: Request, exc: AccountClosedError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body("ACCOUNT_CLOSED", str(exc)),
        )

    @app.exception_handler(InvalidAmountError)
    async def handle_invalid_amount(
        request: Request, exc: InvalidAmountError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=_error_body("INVALID_AMOUNT", str(exc)),
        )

    @app.exception_handler(TransferError)
    async def handle_transfer_error(request: Request, exc: TransferError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body("TRANSFER_ERROR", str(exc)),
        )

    @app.exception_handler(UnauthorisedOperationError)
    async def handle_unauthorised(
        request: Request, exc: UnauthorisedOperationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=403,
            content=_error_body("FORBIDDEN", str(exc)),
        )

    @app.exception_handler(BusinessRuleViolationError)
    async def handle_business_rule(
        request: Request, exc: BusinessRuleViolationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body("BUSINESS_RULE_VIOLATION", str(exc)),
        )

    @app.exception_handler(DomainError)
    async def handle_domain_error(request: Request, exc: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=_error_body("DOMAIN_ERROR", str(exc)),
        )
