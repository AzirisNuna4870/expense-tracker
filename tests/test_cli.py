"""Интеграционные тесты CLI."""

import json

from expense_tracker.cli import main


ADD = ["--db", "{db}", "add", "--date", "2026-12-01", "--category", "еда", "--amount", "100"]


def test_add_then_list(tmp_path, capsys):
    db = str(tmp_path / "expenses.csv")
    assert main([x.format(db=db) for x in ADD]) == 0
    assert main(["--db", db, "list"]) == 0
    out = capsys.readouterr().out
    assert "еда" in out and "100.00" in out


def test_add_invalid_amount_fails(tmp_path, capsys):
    db = str(tmp_path / "expenses.csv")
    code = main(["--db", db, "add", "--date", "2026-12-01", "--category", "еда", "--amount", "-1"])
    assert code == 1
    assert "Ошибка" in capsys.readouterr().out


def test_remove_unknown_returns_error(tmp_path, capsys):
    db = str(tmp_path / "expenses.csv")
    main([x.format(db=db) for x in ADD])
    assert main(["--db", db, "remove", "999"]) == 1


def test_export_json(tmp_path):
    db = str(tmp_path / "expenses.csv")
    main([x.format(db=db) for x in ADD])
    out = tmp_path / "out.json"
    assert main(["--db", db, "export", "--format", "json", "--out", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert data[0]["category"] == "еда"


def test_stats_on_empty_db(tmp_path, capsys):
    assert main(["--db", str(tmp_path / "none.csv"), "stats"]) == 0
    assert "Записей нет." in capsys.readouterr().out
