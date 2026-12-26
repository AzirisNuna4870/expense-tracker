"""Интерфейс командной строки."""

import argparse
import sys

from . import report, stats
from .models import Expense
from .storage import CSVStorage
from .validators import CATEGORIES, ValidationError



def main(argv=None) -> int:
    """Точка входа пакета."""
    print("Укажите команду: add, list, stats, remove, export.")
    return 1
