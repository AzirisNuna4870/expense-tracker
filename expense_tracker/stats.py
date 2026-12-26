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
