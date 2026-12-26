"""Тесты статистики."""

from expense_tracker.models import Expense
from expense_tracker.stats import (
    average_per_day,
    by_category,
    by_month,
    in_period,
    search,
    top_categories,
    total,
)


def _expense(date_, category, amount, description=""):
    return Expense(0, date_, category, amount, description)


def test_total_sums_amounts():
    data = [_expense("2026-11-01", "еда", 100), _expense("2026-11-02", "еда", 50.5)]
    assert total(data) == 150.5


def test_total_empty_is_zero():
    assert total([]) == 0.0


def test_by_category_sorted_desc():
    data = [_expense("2026-11-01", "еда", 100), _expense("2026-11-02", "транспорт", 300)]
    assert list(by_category(data)) == ["транспорт", "еда"]


def test_by_category_empty():
    assert by_category([]) == {}


def test_in_period_filters_by_bounds():
    data = [_expense("2026-11-01", "еда", 10), _expense("2026-12-01", "еда", 20)]
    filtered = in_period(data, "2026-11-01", "2026-11-30")
    assert [e.date for e in filtered] == ["2026-11-01"]


def test_in_period_open_bounds():
    data = [_expense("2026-11-01", "еда", 10), _expense("2026-12-01", "еда", 20)]
    assert len(in_period(data, None, None)) == 2


def test_average_per_day_empty_is_zero():
    assert average_per_day([]) == 0.0


def test_average_per_day_counts_unique_days():
    data = [_expense("2026-11-01", "еда", 100), _expense("2026-11-02", "еда", 100)]
    assert average_per_day(data) == 100.0
    same_day = [_expense("2026-11-01", "еда", 100), _expense("2026-11-01", "еда", 100)]
    assert average_per_day(same_day) == 200.0


def test_by_month_groups_chronologically():
    data = [_expense("2026-11-01", "еда", 10), _expense("2026-12-01", "еда", 20)]
    assert by_month(data) == {"2026-11": 10.0, "2026-12": 20.0}


def test_search_matches_description_case_insensitive():
    data = [_expense("2026-11-01", "еда", 10, "Кофе"), _expense("2026-12-01", "еда", 20, "Обед")]
    assert [e.description for e in search(data, "кофе")] == ["Кофе"]


def test_search_empty_query_returns_all():
    data = [_expense("2026-11-01", "еда", 10)]
    assert search(data, "  ") == data


def test_top_categories_limits_output():
    data = [
        _expense("2026-11-01", "еда", 10),
        _expense("2026-11-02", "транспорт", 20),
        _expense("2026-11-03", "жильё", 30),
    ]
    top = top_categories(data, 2)
    assert top[0][0] == "жильё"
    assert len(top) == 2
