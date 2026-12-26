"""Тесты хранилища."""

import pytest

from expense_tracker.models import Expense
from expense_tracker.storage import CSVStorage, StorageError


@pytest.fixture()
def storage(tmp_path):
    return CSVStorage(tmp_path / "expenses.csv")


def _expense(**kwargs):
    params = dict(id=0, date="2026-12-01", category="еда", amount=100.0, description="обед")
    params.update(kwargs)
    return Expense(**params)


def test_missing_file_gives_empty_list(storage):
    assert storage.load() == []
    assert storage.warnings == []


def test_add_assigns_sequential_ids(storage):
    storage.add(_expense())
    second = storage.add(_expense(date="2026-12-02"))
    assert second.id == 2


def test_roundtrip_preserves_fields(storage):
    storage.add(_expense(amount=199.99, description="подарок"))
    loaded = storage.load()
    assert len(loaded) == 1
    assert loaded[0].amount == 199.99
    assert loaded[0].category == "еда"
    assert loaded[0].description == "подарок"


def test_remove_deletes_row(storage):
    created = storage.add(_expense())
    assert storage.remove(created.id) is True
    assert storage.load() == []


def test_remove_unknown_returns_false(storage):
    assert storage.remove(999) is False


def test_corrupted_rows_skipped_with_warning(storage):
    storage.add(_expense())
    content = storage.path.read_text(encoding="utf-8")
    content += "\n0,не-дата,еда,10,битая строка\n"
    storage.path.write_text(content, encoding="utf-8")
    loaded = storage.load()
    assert len(loaded) == 1
    assert storage.warnings


def test_empty_file_raises(storage):
    storage.path.write_text("", encoding="utf-8")
    with pytest.raises(StorageError):
        storage.load()


def test_wrong_header_raises(storage):
    storage.path.write_text("a,b,c\n1,2,3\n", encoding="utf-8")
    with pytest.raises(StorageError):
        storage.load()
