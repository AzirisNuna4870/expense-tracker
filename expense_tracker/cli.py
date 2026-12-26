"""Интерфейс командной строки."""

import argparse
import csv
import json
import sys
from datetime import date as _today
from pathlib import Path

from . import report, stats
from .models import Expense
from .storage import CSVStorage
from .validators import CATEGORIES, ValidationError, validate_date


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

    p_remove = sub.add_parser("remove", help="удалить расход по id")
    p_remove.add_argument("id", type=int)

    p_stats = sub.add_parser("stats", help="сводка по расходам")
    p_stats.add_argument("--from", dest="date_from", help="начало периода ГГГГ-ММ-ДД")
    p_stats.add_argument("--to", dest="date_to", help="конец периода ГГГГ-ММ-ДД")
    p_stats.add_argument("--top", type=int, default=3, help="сколько топ-категорий показать")

    p_export = sub.add_parser("export", help="экспорт данных в JSON или CSV")
    p_export.add_argument("--format", choices=("csv", "json"), default="json")
    p_export.add_argument("--out", required=True, help="файл результата")
    return parser


def _fill_interactive(args) -> None:
    """Дозапрашивает недостающие поля команды add."""
    if args.date is None:
        args.date = _today.today().isoformat()
    if args.category is None:
        args.category = input(f"Категория ({', '.join(CATEGORIES)}): ")
    if args.amount is None:
        args.amount = input("Сумма: ")


def _period_filter(expenses, args) -> list:
    """Применяет фильтр периода, если задан."""
    if not (args.date_from or args.date_to):
        return expenses
    start = validate_date(args.date_from) if args.date_from else None
    end = validate_date(args.date_to) if args.date_to else None
    return stats.in_period(expenses, start, end)


def cmd_add(storage, args) -> int:
    _fill_interactive(args)
    try:
        expense = Expense.create(0, args.date, args.category, args.amount, args.description)
    except ValidationError as e:
        print(f"Ошибка: {e}")
        return 1
    storage.add(expense)
    print(f"Добавлена запись id={expense.id}: {expense.date}, {expense.category}, {expense.amount:.2f}")
    return 0


def cmd_list(storage, args) -> int:
    try:
        expenses = _period_filter(storage.load(), args)
    except ValidationError as e:
        print(f"Ошибка: {e}")
        return 1
    for warning in storage.warnings:
        print(f"Предупреждение: {warning}", file=sys.stderr)
    if args.category:
        wanted = args.category.strip().lower()
        expenses = [e for e in expenses if e.category == wanted]
    if args.query:
        expenses = stats.search(expenses, args.query)
    if not expenses:
        print("Записей нет.")
        return 0
    print(report.render_expenses(expenses))
    return 0


def cmd_remove(storage, args) -> int:
    if storage.remove(args.id):
        print(f"Запись id={args.id} удалена.")
        return 0
    print(f"Запись id={args.id} не найдена.")
    return 1


def cmd_stats(storage, args) -> int:
    try:
        expenses = _period_filter(storage.load(), args)
    except ValidationError as e:
        print(f"Ошибка: {e}")
        return 1
    print(report.render_summary(expenses))
    if expenses:
        top = stats.top_categories(expenses, max(args.top, 0))
        if top:
            print("Топ-" + str(len(top)) + ": " + ", ".join(f"{c} ({a:.2f})" for c, a in top))
    return 0


def cmd_export(storage, args) -> int:
    expenses = storage.load()
    out = Path(args.out)
    try:
        if args.format == "json":
            out.write_text(
                json.dumps([e.to_row() for e in expenses], ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        else:
            with out.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["id", "date", "category", "amount", "description"])
                writer.writeheader()
                for e in expenses:
                    writer.writerow(e.to_row())
    except OSError as e:
        print(f"Ошибка записи {out}: {e}")
        return 1
    print(f"Экспортировано записей: {len(expenses)} -> {out}")
    return 0


COMMANDS = {
    "add": cmd_add,
    "list": cmd_list,
    "remove": cmd_remove,
    "stats": cmd_stats,
    "export": cmd_export,
}


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    storage = CSVStorage(args.db)
    return COMMANDS[args.command](storage, args)
