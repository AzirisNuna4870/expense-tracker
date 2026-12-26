"""Формирование отчётов для консольного вывода."""

from .models import Expense
from .stats import by_category, by_month, total


def _col_widths(headers: list[str], rows: list[list]) -> list[int]:
    """Ширины колонок по самому длинному значению."""
    widths = []
    for i, header in enumerate(headers):
        widest = max((len(str(row[i])) for row in rows), default=0)
        widths.append(max(len(header), widest))
    return widths



def render_table(headers: list[str], rows: list[list]) -> str:
    """Текстовая таблица с рамкой."""
    widths = []
    for i, header in enumerate(headers):
        widest = max((len(str(row[i])) for row in rows), default=0)
        widths.append(max(len(header), widest))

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
