"""Модель данных: запись о расходе."""

from dataclasses import dataclass

from .validators import validate_amount, validate_category, validate_date, validate_description


@dataclass
class Expense:
    """Одна запись о расходе."""

    id: int
    date: str
    category: str
    amount: float
    description: str = ""

    @classmethod
    def create(cls, id_, date_, category, amount, description="") -> "Expense":
        """Создаёт запись, проверяя все поля."""
        return cls(
            id=int(id_),
            date=validate_date(date_),
            category=validate_category(category),
            amount=validate_amount(amount),
            description=validate_description(description),
        )

    @classmethod
    def from_row(cls, row: dict) -> "Expense":
        """Собирает запись из строки CSV."""
        return cls.create(
            row["id"],
            row["date"],
            row["category"],
            row["amount"],
            row.get("description", ""),
        )

    def to_row(self) -> dict:
        """Преобразует запись в строку CSV."""
        return {
            "id": self.id,
            "date": self.date,
            "category": self.category,
            "amount": f"{self.amount:.2f}",
            "description": self.description,
        }
