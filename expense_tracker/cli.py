"""Интерфейс командной строки."""

import argparse
import sys

from . import report, stats
from .models import Expense
from .storage import CSVStorage
from .validators import CATEGORIES, ValidationError



def build_parser() -> argparse.ArgumentParser:
    """Собирает парсер команд."""
    parser = argparse.ArgumentParser(
        prog="expense-tracker", description="Консольный учёт личных расходов"
    )
    parser.add_argument("--db", default="expenses.csv", help="путь к CSV-файлу с данными")
    sub = parser.add_subparsers(dest="command", required=True)
    p_add = sub.add_parser("add", help="добавить расход")
    p_add.add_argument("--date", help="дата ГГГГ-ММ-ДД (по умолчанию — сегодня)")
    p_add.add_argument("--category", help="категория: " + ", ".join(CATEGORIES))
    p_add.add_argument("--amount", help="сумма, например 129.90")
    p_add.add_argument("--description", default="", help="описание")
    p_list = sub.add_parser("list", help="показать расходы")
    p_list.add_argument("--from", dest="date_from", help="начало периода ГГГГ-ММ-ДД")
    p_list.add_argument("--to", dest="date_to", help="конец периода ГГГГ-ММ-ДД")
    p_list.add_argument("--category", help="фильтр по категории")
    p_list.add_argument("--query", help="поиск по описанию")
    return parser



def cmd_add(storage, args) -> int:
    try:
        expense = Expense.create(0, args.date, args.category, args.amount, args.description)
    except ValidationError as e:
        print(f"Ошибка: {e}")
        return 1
    storage.add(expense)
    print(f"Добавлена запись id={expense.id}: {expense.date}, {expense.category}, {expense.amount:.2f}")
    return 0



def cmd_list(storage, args) -> int:
    expenses = storage.load()
    if not expenses:
        print("Записей нет.")
        return 0
    print(report.render_expenses(expenses))
    return 0


COMMANDS = {
    "add": cmd_add,
    "list": cmd_list,
}


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    storage = CSVStorage(args.db)
    return COMMANDS[args.command](storage, args)
