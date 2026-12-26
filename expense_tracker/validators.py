"""Валидация пользовательских данных."""

from datetime import date as _date

CATEGORIES = (
    "еда",
    "транспорт",
    "жильё",
    "развлечения",
    "здоровье",
    "образование",
    "прочее",
)
MAX_AMOUNT = 1_000_000_000.0


class ValidationError(ValueError):
    """Ошибка валидации пользовательских данных."""


def validate_date(value: str) -> str:
    """Проверяет дату формата ГГГГ-ММ-ДД. Даты из будущего запрещены."""
    if not isinstance(value, str):
        raise ValidationError(f"Дата должна быть строкой, получено: {type(value).__name__}")
    try:
        parsed = _date.fromisoformat(value)
    except ValueError:
        raise ValidationError(f"Некорректная дата {value!r}, ожидается ГГГГ-ММ-ДД") from None
    if parsed > _date.today():
        raise ValidationError(f"Дата {value} относится к будущему")
    return parsed.isoformat()


def validate_amount(value) -> float:
    """Проверяет сумму: положительное число, не больше MAX_AMOUNT."""
    try:
        amount = float(str(value).replace(",", ".").replace(" ", ""))
    except ValueError:
        raise ValidationError(f"Сумма должна быть числом, получено: {value!r}") from None
    if amount <= 0:
        raise ValidationError(f"Сумма должна быть положительной, получено: {amount}")
    if amount > MAX_AMOUNT:
        raise ValidationError(f"Сумма превышает допустимую ({MAX_AMOUNT:g})")
    return round(amount, 2)


def validate_category(value: str) -> str:
    """Проверяет категорию по справочнику CATEGORIES."""
    normalized = (value or "").strip().lower()
    if not normalized:
        raise ValidationError("Категория не может быть пустой")
    if normalized not in CATEGORIES:
        raise ValidationError(f"Неизвестная категория {normalized!r}. Доступно: {', '.join(CATEGORIES)}")
    return normalized


def validate_description(value: str) -> str:
    """Убирает лишние пробелы и ограничивает описание 200 символами."""
    return (value or "").strip()[:200]
