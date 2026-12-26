"""Тесты валидации данных."""

from datetime import date, timedelta

import pytest

from expense_tracker.validators import (
    CATEGORIES,
    ValidationError,
    validate_amount,
    validate_category,
    validate_date,
    validate_description,
)


def test_accepts_today():
    today = date.today().isoformat()
    assert validate_date(today) == today


def test_rejects_future_date():
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    with pytest.raises(ValidationError):
        validate_date(tomorrow)


def test_rejects_bad_format():
    with pytest.raises(ValidationError):
        validate_date("31.12.2026")


def test_accepts_comma_as_decimal_separator():
    assert validate_amount("129,90") == 129.90
    assert validate_amount(42) == 42.0


def test_rejects_zero_negative_and_garbage():
    for value in ("0", "-5", "abc", ""):
        with pytest.raises(ValidationError):
            validate_amount(value)


def test_accepts_known_category():
    assert validate_category("Еда") == "еда"
    assert len(CATEGORIES) > 0


def test_rejects_unknown_category():
    with pytest.raises(ValidationError):
        validate_category("космос")


def test_rejects_empty_category():
    with pytest.raises(ValidationError):
        validate_category("   ")


def test_description_trimmed_and_limited():
    assert validate_description("  кофе с молоком  ") == "кофе с молоком"
    assert len(validate_description("а" * 500)) == 200
