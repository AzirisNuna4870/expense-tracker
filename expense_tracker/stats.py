"""Статистика по расходам."""

from collections import defaultdict

from .models import Expense


def total(expenses: list[Expense]) -> float:
    """Сумма всех расходов."""
    return round(sum(e.amount for e in expenses), 2)


def by_category(expenses: list[Expense]) -> dict[str, float]:
    """Суммы по категориям, отсортированные по убыванию."""
    sums: dict[str, float] = defaultdict(float)
    for e in expenses:
        sums[e.category] += e.amount
    return dict(sorted(sums.items(), key=lambda kv: kv[1], reverse=True))


def in_period(expenses: list[Expense], start=None, end=None) -> list[Expense]:
    """Фильтр по периоду дат (включительно)."""
    return [
        e
        for e in expenses
        if (start is None or e.date >= start) and (end is None or e.date <= end)
    ]


def average_per_day(expenses: list[Expense]) -> float:
    """Средний расход в день. Для пустых данных возвращает 0.0."""
    if not expenses:
        return 0.0
    days = {e.date for e in expenses}
    return round(total(expenses) / len(days), 2)


def top_categories(expenses: list[Expense], n: int = 3) -> list[tuple[str, float]]:
    """Топ-N категорий по сумме."""
    return list(by_category(expenses).items())[:n]


def by_month(expenses: list[Expense]) -> dict[str, float]:
    """Суммы по месяцам (ГГГГ-ММ) в хронологическом порядке."""
    sums: dict[str, float] = defaultdict(float)
    for e in expenses:
        sums[e.date[:7]] += e.amount
    return dict(sorted(sums.items()))


def search(expenses: list[Expense], query: str) -> list[Expense]:
    """Поиск по подстроке в описании и категории."""
    q = (query or "").strip().lower()
    if not q:
        return list(expenses)
    return [
        e
        for e in expenses
        if q in e.description.lower() or q in e.category.lower()
    ]
