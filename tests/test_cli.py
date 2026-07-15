import csv

from inbox_action_extractor import cli
from inbox_action_extractor.models import ActionItem


def test_run_writes_markdown_and_csv(tmp_path, monkeypatch):
    monkeypatch.setattr(
        cli.llm,
        "extract_action_items",
        lambda thread_text, provider=None: [
            ActionItem(description="Send the report", owner="Alice", deadline="Friday")
        ],
    )

    input_path = tmp_path / "thread.txt"
    input_path.write_text("Alice, please send the report by Friday.", encoding="utf-8")
    out_md = tmp_path / "out.md"
    out_csv = tmp_path / "out.csv"

    exit_code = cli.run([str(input_path), "--out-md", str(out_md), "--out-csv", str(out_csv)])

    assert exit_code == 0
    assert "Send the report" in out_md.read_text(encoding="utf-8")
    rows = list(csv.reader(out_csv.open(encoding="utf-8")))
    assert rows[1] == ["Send the report", "Alice", "Friday"]


def test_run_fails_cleanly_on_empty_input(tmp_path, capsys):
    input_path = tmp_path / "empty.txt"
    input_path.write_text("   ", encoding="utf-8")

    exit_code = cli.run([str(input_path)])

    assert exit_code == 1
    assert "no input text" in capsys.readouterr().err


def test_run_reports_provider_error_cleanly(tmp_path, monkeypatch, capsys):
    def boom(thread_text, provider=None):
        raise RuntimeError("No LLM provider configured.")

    monkeypatch.setattr(cli.llm, "extract_action_items", boom)

    input_path = tmp_path / "thread.txt"
    input_path.write_text("Please send the report.", encoding="utf-8")

    exit_code = cli.run([str(input_path)])

    assert exit_code == 1
    assert "No LLM provider configured" in capsys.readouterr().err


def test_run_reports_sdk_errors_cleanly_instead_of_a_traceback(tmp_path, monkeypatch, capsys):
    def boom(thread_text, provider=None):
        raise ConnectionError("invalid x-api-key")

    monkeypatch.setattr(cli.llm, "extract_action_items", boom)

    input_path = tmp_path / "thread.txt"
    input_path.write_text("Please send the report.", encoding="utf-8")

    exit_code = cli.run([str(input_path)])

    assert exit_code == 1
    assert "LLM call failed" in capsys.readouterr().err
