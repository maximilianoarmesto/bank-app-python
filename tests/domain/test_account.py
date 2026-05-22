"""
Unit tests for the Account entity.
"""

import pytest
from decimal import Decimal

from src.domain.entities.account import (
    Account,
    AccountClosedError,
    AccountError,
    AccountFrozenError,
    AccountStatus,
    AccountType,
    InsufficientFundsError,
    InvalidAmountError,
)


class TestAccountOpen:
    def test_open_creates_active_account_with_zero_balance(self):
        account = Account.open(
            owner_id="owner-1",
            account_type=AccountType.CHECKING,
            currency="EUR",
            iban="GB82WEST12345698765432",
        )
        assert account.balance == Decimal("0")
        assert account.status == AccountStatus.ACTIVE
        assert account.currency == "EUR"

    def test_open_generates_unique_ids(self):
        a1 = Account.open("o1", AccountType.CHECKING, "EUR", "GB82WEST12345698765432")
        a2 = Account.open("o2", AccountType.CHECKING, "EUR", "GB82WEST12345698765432")
        assert a1.account_id != a2.account_id

    def test_missing_owner_raises(self):
        with pytest.raises(AccountError):
            Account.open("", AccountType.CHECKING, "EUR", "GB82WEST12345698765432")


class TestAccountDeposit:
    def setup_method(self):
        self.account = Account.open("owner-1", AccountType.CHECKING, "EUR", "GB82WEST12345698765432")

    def test_deposit_increases_balance(self):
        self.account.deposit(Decimal("500"))
        assert self.account.balance == Decimal("500")

    def test_deposit_zero_raises(self):
        with pytest.raises(InvalidAmountError):
            self.account.deposit(Decimal("0"))

    def test_deposit_negative_raises(self):
        with pytest.raises(InvalidAmountError):
            self.account.deposit(Decimal("-10"))

    def test_deposit_on_frozen_account_raises(self):
        self.account.freeze()
        with pytest.raises(AccountFrozenError):
            self.account.deposit(Decimal("100"))

    def test_deposit_on_closed_account_raises(self):
        self.account.close()  # balance is zero — can close immediately
        with pytest.raises(AccountClosedError):
            self.account.deposit(Decimal("100"))


class TestAccountWithdraw:
    def setup_method(self):
        self.account = Account.open("owner-1", AccountType.CHECKING, "EUR", "GB82WEST12345698765432")
        self.account.deposit(Decimal("1000"))

    def test_withdraw_reduces_balance(self):
        self.account.withdraw(Decimal("300"))
        assert self.account.balance == Decimal("700")

    def test_withdraw_full_balance(self):
        self.account.withdraw(Decimal("1000"))
        assert self.account.balance == Decimal("0")

    def test_withdraw_exceeds_balance_raises(self):
        with pytest.raises(InsufficientFundsError):
            self.account.withdraw(Decimal("1001"))

    def test_withdraw_on_frozen_raises(self):
        self.account.freeze()
        with pytest.raises(AccountFrozenError):
            self.account.withdraw(Decimal("100"))


class TestAccountStatusTransitions:
    def setup_method(self):
        self.account = Account.open("owner-1", AccountType.CHECKING, "EUR", "GB82WEST12345698765432")

    def test_freeze_and_unfreeze(self):
        self.account.freeze()
        assert self.account.status == AccountStatus.FROZEN
        self.account.unfreeze()
        assert self.account.status == AccountStatus.ACTIVE

    def test_cannot_unfreeze_active_account(self):
        with pytest.raises(AccountError):
            self.account.unfreeze()

    def test_close_requires_zero_balance(self):
        self.account.deposit(Decimal("100"))
        with pytest.raises(AccountError):
            self.account.close()

    def test_close_with_zero_balance_succeeds(self):
        self.account.close()
        assert self.account.status == AccountStatus.CLOSED

    def test_cannot_freeze_closed_account(self):
        self.account.close()
        with pytest.raises(AccountClosedError):
            self.account.freeze()


class TestCreditAccount:
    def test_credit_account_can_withdraw_up_to_limit(self):
        account = Account.open(
            owner_id="owner-1",
            account_type=AccountType.CREDIT,
            currency="EUR",
            iban="GB82WEST12345698765432",
            credit_limit=Decimal("5000"),
        )
        account.withdraw(Decimal("5000"))
        assert account.balance == Decimal("-5000")

    def test_credit_account_cannot_exceed_limit(self):
        account = Account.open(
            owner_id="owner-1",
            account_type=AccountType.CREDIT,
            currency="EUR",
            iban="GB82WEST12345698765432",
            credit_limit=Decimal("1000"),
        )
        with pytest.raises(InsufficientFundsError):
            account.withdraw(Decimal("1001"))
