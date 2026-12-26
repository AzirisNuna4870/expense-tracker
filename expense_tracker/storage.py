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
        self.warnings: list[str] = []

    def load(self) -> list[Expense]:
        """Загружает записи. Некорректные строки пропускаются с предупреждением."""
        self.warnings = []
        if not self.path.exists():
            return []
        expenses: list[Expense] = []
        try:
            with self.path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                if reader.fieldnames is None:
                    raise StorageError("Файл пуст или не содержит заголовка")
                if reader.fieldnames != FIELDS:
                    raise StorageError(f"Неверный формат заголовка: {reader.fieldnames}")
                for line_no, row in enumerate(reader, start=2):
                    try:
                        expenses.append(Expense.from_row(row))
                    except (ValueError, KeyError, TypeError) as e:
                        self.warnings.append(f"строка {line_no} пропущена: {e}")
        except StorageError:
            raise
        except (OSError, UnicodeDecodeError) as e:
            raise StorageError(f"Не удалось прочитать {self.path}: {e}") from e
        expenses.sort(key=lambda e: e.id)
        return expenses

    def save(self, expenses: list[Expense]) -> None:
        """Перезаписывает файл данными."""
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=FIELDS)
                writer.writeheader()
                for exp in expenses:
                    writer.writerow(exp.to_row())
        except OSError as e:
            raise StorageError(f"Не удалось записать {self.path}: {e}") from e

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
