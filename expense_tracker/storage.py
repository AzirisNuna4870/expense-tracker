"""Хранение расходов в CSV-файле."""

import csv
from pathlib import Path

from .models import Expense

FIELDS = ["id", "date", "category", "amount", "description"]


class StorageError(RuntimeError):
    """Ошибка работы с хранилищем."""


class CSVStorage:
    """Читает и записывает список расходов в CSV."""

    def __init__(self, path):
        self.path = Path(path)

    def load(self) -> list[Expense]:
        """Загружает записи из файла."""
        if not self.path.exists():
            return []
        expenses = []
        with self.path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                expenses.append(Expense.from_row(row))
        return expenses


    def save(self, expenses: list[Expense]) -> None:
        """Перезаписывает файл данными."""
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            for exp in expenses:
                writer.writerow(exp.to_row())


    def add(self, expense: Expense) -> Expense:
        """Добавляет запись, назначая следующий свободный id."""
        expenses = self.load()
        expense.id = max((e.id for e in expenses), default=0) + 1
        expenses.append(expense)
        self.save(expenses)
        return expense


    def remove(self, id_: int) -> bool:
        """Удаляет запись по id. Возвращает True, если запись была найдена."""
        expenses = self.load()
        remaining = [e for e in expenses if e.id != id_]
        if len(remaining) == len(expenses):
            return False
        self.save(remaining)
        return True
