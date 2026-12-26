"""Формирование отчётов для консольного вывода."""

from .stats import by_category, by_month, total
from .models import Expense


def _col_widths(headers: list[str], rows: list[list]) -> list[int]:
    """Ширины колонок по самому длинному значению."""
    widths = []
    for i, header in enumerate(headers):
        widest = max((len(str(row[i])) for row in rows), default=0)
        widths.append(max(len(header), widest))
    return widths


def render_table(headers: list[str], rows: list[list]) -> str:
    """Текстовая таблица с рамкой."""
    widths = _col_widths(headers, rows)

    def fmt_row(row):
        cells = [f" {str(value):<{widths[i]}} " for i, value in enumerate(row)]
        return "|" + "|".join(cells) + "|"

    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    out = [border, fmt_row(headers), border]
    out.extend(fmt_row(row) for row in rows)
    out.append(border)
    return "\n".join(out)


def render_expenses(expenses: list[Expense]) -> str:
    """Таблица записей."""
    rows = [[e.id, e.date, e.category, f"{e.amount:.2f}", e.description] for e in expenses]
    return render_table(["id", "дата", "категория", "сумма", "описание"], rows)


def render_summary(expenses: list[Expense]) -> str:
    """Сводка: общая сумма, разбивка по категориям и месяцам."""
    if not expenses:
        return "Записей нет."
    grand = total(expenses)
    lines = [f"Всего записей: {len(expenses)}", f"Общая сумма: {grand:.2f}"]
    lines.append("По категориям:")
    for cat, amount in by_category(expenses).items():
        share = amount / grand * 100 if grand else 0.0
        lines.append(f"  {cat:<12} {amount:>10.2f}  ({share:5.1f}%)")
    months = by_month(expenses)
    if months:
        lines.append("По месяцам:")
        for month, amount in months.items():
            lines.append(f"  {month}  {amount:>10.2f}")
    return "\n".join(lines)
