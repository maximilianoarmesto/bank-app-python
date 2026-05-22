"""
Unit tests for the TransferService domain service.
"""

import pytest
from decimal import Decimal

from src.domain.entities.account import Account, AccountType
from src.domain.services.transfer_service import TransferError, TransferService
from src.domain.value_objects.money import Money


def make_account(
    owner_id: str = "owner-1",
    account_type: AccountType = AccountType.CHECKING,
    currency: str = "EUR",
    balance: Decimal = Decimal("0"),
    iban: str = "GB82WEST12345698765432",
) -> Account:
    account = Account.open(owner_id, account_type, currency, iban)
    if balance > Decimal("0"):
        account.deposit(balance)
    return account


class TestTransferService:
    def setup_method(self):
        self.service = TransferService()

    def test_successful_transfer(self):
        source = make_account(balance=Decimal("1000"))
        dest = make_account(owner_id="owner-2")

        result = self.service.execute(
            source=source,
            destination=dest,
            amount=Money("300", "EUR"),
            reference="REF-001",
        )

        assert source.balance == Decimal("700")
        assert dest.balance == Decimal("300")
        assert result.debit_transaction.amount.amount == Decimal("300")
        assert result.credit_transaction.amount.amount == Decimal("300")

    def test_same_account_raises(self):
        account = make_account(balance=Decimal("1000"))
        with pytest.raises(TransferError, match="different"):
            self.service.execute(account, account, Money("100", "EUR"), "REF-002")

    def test_currency_mismatch_raises(self):
        source = make_account(currency="EUR", balance=Decimal("1000"))
        dest = make_account(owner_id="owner-2", currency="USD")
        with pytest.raises(TransferError, match="currency"):
            self.service.execute(source, dest, Money("100", "EUR"), "REF-003")

    def test_insufficient_funds_raises(self):
        source = make_account(balance=Decimal("100"))
        dest = make_account(owner_id="owner-2")
        with pytest.raises(TransferError):
            self.service.execute(source, dest, Money("500", "EUR"), "REF-004")

    def test_source_balance_rolled_back_on_dest_failure(self):
        """If destination deposit fails, source balance must be restored."""
        source = make_account(balance=Decimal("1000"))
        dest = make_account(owner_id="owner-2")
        dest.freeze()  # Make destination reject the deposit

        original_balance = source.balance
        with pytest.raises(TransferError):
            self.service.execute(source, dest, Money("100", "EUR"), "REF-005")

        assert source.balance == original_balance
