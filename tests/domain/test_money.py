"""
Unit tests for the Money value object.
"""

import pytest
from decimal import Decimal

from src.domain.value_objects.money import Money, MoneyError


class TestMoneyConstruction:
    def test_valid_construction(self):
        m = Money(Decimal("100.50"), "USD")
        assert m.amount == Decimal("100.50")
        assert m.currency == "USD"

    def test_currency_is_uppercased(self):
        m = Money(100, "eur")
        assert m.currency == "EUR"

    def test_amount_is_rounded_to_2dp(self):
        m = Money(Decimal("10.555"), "GBP")
        assert m.amount == Decimal("10.56")

    def test_integer_amount(self):
        m = Money(50, "EUR")
        assert m.amount == Decimal("50.00")

    def test_string_amount(self):
        m = Money("75.25", "USD")
        assert m.amount == Decimal("75.25")

    def test_invalid_currency_raises(self):
        with pytest.raises(MoneyError):
            Money(100, "US")

    def test_invalid_currency_non_alpha_raises(self):
        with pytest.raises(MoneyError):
            Money(100, "U1D")


class TestMoneyArithmetic:
    def test_addition(self):
        result = Money("100", "EUR") + Money("50.25", "EUR")
        assert result.amount == Decimal("150.25")
        assert result.currency == "EUR"

    def test_subtraction(self):
        result = Money("100", "USD") - Money("30", "USD")
        assert result.amount == Decimal("70.00")

    def test_multiplication(self):
        result = Money("10", "GBP") * 3
        assert result.amount == Decimal("30.00")

    def test_division(self):
        result = Money("90", "EUR") / 3
        assert result.amount == Decimal("30.00")

    def test_cross_currency_addition_raises(self):
        with pytest.raises(MoneyError):
            Money("100", "EUR") + Money("100", "USD")

    def test_cross_currency_subtraction_raises(self):
        with pytest.raises(MoneyError):
            Money("100", "EUR") - Money("50", "USD")


class TestMoneyComparison:
    def test_equality(self):
        assert Money("100", "EUR") == Money("100.00", "EUR")

    def test_inequality_different_amount(self):
        assert Money("100", "EUR") != Money("200", "EUR")

    def test_inequality_different_currency(self):
        assert Money("100", "EUR") != Money("100", "USD")

    def test_less_than(self):
        assert Money("50", "EUR") < Money("100", "EUR")

    def test_greater_than(self):
        assert Money("100", "EUR") > Money("50", "EUR")

    def test_hashable(self):
        s = {Money("100", "EUR"), Money("100", "EUR"), Money("50", "EUR")}
        assert len(s) == 2
