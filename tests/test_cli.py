"""Tests for the CLI: every command, happy path and error cases."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

from site_diary.cli import main


def run_cli(*args):
    return main(list(args))


def test_cli_list(diary_path, capsys):
    assert run_cli("list", str(diary_path)) == 0
    out = capsys.readouterr().out
    assert "2026-10-12" in out
    assert "2026-10-23" in out
    assert "Heavy rain" in out


def test_cli_list_range(diary_path, capsys):
    assert run_cli("list", str(diary_path), "--from", "2026-10-19",
                   "--to", "2026-10-21") == 0
    out = capsys.readouterr().out
    assert "2026-10-19" in out and "2026-10-21" in out
    assert "2026-10-12" not in out


def test_cli_list_empty_range(diary_path, capsys):
    assert run_cli("list", str(diary_path), "--from", "2026-11-01") == 0
    assert "no entries in that range" in capsys.readouterr().out


def test_cli_show(diary_path, capsys):
    assert run_cli("show", str(diary_path), "2026-10-20") == 0
    out = capsys.readouterr().out
    assert "Heavy rain, 18.6 mm rain" in out
    assert "Manpower: 17 on site" in out
    assert "Standing water near the live cable route" in out


def test_cli_show_unknown_date(diary_path, capsys):
    assert run_cli("show", str(diary_path), "2026-10-25") == 2
    assert "no entry for 2026-10-25" in capsys.readouterr().err


def test_cli_show_bad_date(diary_path, capsys):
    assert run_cli("show", str(diary_path), "25-10-2026") == 2
    assert "error" in capsys.readouterr().err


def test_cli_summary(diary_path, capsys):
    assert run_cli("summary", str(diary_path)) == 0
    out = capsys.readouterr().out
    assert "10 days (2026-10-12 to 2026-10-23)" in out
    assert "Manpower: 258 man-days" in out
    assert "Rain: 24.9 mm over 3 days" in out


def test_cli_report_text(diary_path, capsys):
    assert run_cli("report", str(diary_path)) == 0
    assert "Site diary: Block A" in capsys.readouterr().out


def test_cli_report_range(diary_path, capsys):
    assert run_cli("report", str(diary_path), "--from", "2026-10-12",
                   "--to", "2026-10-16") == 0
    out = capsys.readouterr().out
    assert "5 days, 132 manpower-days" in out
    assert "2026-10-19" not in out


def test_cli_report_empty_range(diary_path, capsys):
    assert run_cli("report", str(diary_path), "--from", "2026-11-01") == 2
    assert "no entries in that range" in capsys.readouterr().err


def test_cli_report_markdown(tmp_path, diary_path, capsys):
    out_file = tmp_path / "week.md"
    assert run_cli("report", str(diary_path), "--markdown", str(out_file)) == 0
    assert "# Site diary: Block A" in out_file.read_text()
    assert "wrote Markdown report" in capsys.readouterr().out


def test_cli_report_json(tmp_path, diary_path):
    out_file = tmp_path / "summary.json"
    assert run_cli("report", str(diary_path), "--json", str(out_file)) == 0
    data = json.loads(out_file.read_text())
    assert data["total_manpower_days"] == 258
    assert data["days"] == 10


def test_cli_add_full_entry(tmp_path, diary_path):
    target = tmp_path / "copy.json"
    target.write_text(diary_path.read_text(), encoding="utf-8")
    assert run_cli(
        "add", str(target), "--date", "2026-10-26", "--weather", "Sunny",
        "--rainfall", "0", "--temp", "31",
        "--manpower", "Concretor=6,Steel fixer=4",
        "--plant", "Tower crane=1",
        "--activity", "Ground beams=80",
        "--activity", "Pile caps=100:all done",
        "--delivery", "Ready-mix concrete Grade 30|Island Concrete|48 m3",
        "--visitor", "Ms Tan|Resident Engineer|weekly site walk",
        "--issue", "Labour|2 concretors absent",
        "--photo", "pour.jpg",
        "--remarks", "Good day.",
    ) == 0
    data = json.loads(target.read_text())
    entry = [e for e in data["entries"] if e["date"] == "2026-10-26"][0]
    assert entry["manpower"] == {"Concretor": 6, "Steel fixer": 4}
    assert entry["activities"][1] == {
        "name": "Pile caps", "progress": 100.0, "note": "all done",
    }
    assert entry["deliveries"][0]["supplier"] == "Island Concrete"
    assert entry["issues"][0]["category"] == "Labour"
    assert entry["photos"] == ["pour.jpg"]


def test_cli_add_refuses_duplicate_date(tmp_path, diary_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(diary_path.read_text(), encoding="utf-8")
    assert run_cli("add", str(target), "--date", "2026-10-12") == 2
    assert "already has an entry for 2026-10-12" in capsys.readouterr().err


def test_cli_add_rejects_bad_progress(tmp_path, diary_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(diary_path.read_text(), encoding="utf-8")
    assert run_cli("add", str(target), "--date", "2026-10-26",
                   "--activity", "Piling=150") == 2
    assert "error" in capsys.readouterr().err


def test_cli_add_rejects_bad_issue_category(tmp_path, diary_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(diary_path.read_text(), encoding="utf-8")
    assert run_cli("add", str(target), "--date", "2026-10-26",
                   "--issue", "Aliens|UFO over the crane") == 2
    assert "error" in capsys.readouterr().err


def test_cli_add_rejects_bad_manpower(tmp_path, diary_path, capsys):
    target = tmp_path / "copy.json"
    target.write_text(diary_path.read_text(), encoding="utf-8")
    assert run_cli("add", str(target), "--date", "2026-10-26",
                   "--manpower", "Concretor=six") == 2
    assert "error" in capsys.readouterr().err


def test_cli_add_rejects_bad_weather(tmp_path, diary_path):
    target = tmp_path / "copy.json"
    target.write_text(diary_path.read_text(), encoding="utf-8")
    with pytest.raises(SystemExit):
        run_cli("add", str(target), "--date", "2026-10-26",
                "--weather", "Snowing")


def test_cli_init_empty(tmp_path):
    target = tmp_path / "new.json"
    assert run_cli("init", str(target), "--project", "My job") == 0
    data = json.loads(target.read_text())
    assert data["project"] == "My job"
    assert data["entries"] == []


def test_cli_init_refuses_existing(tmp_path, diary_path, capsys):
    assert run_cli("init", str(diary_path), "--project", "Other") == 2
    assert "already exists" in capsys.readouterr().err


def test_cli_init_needs_project_or_sample(tmp_path, capsys):
    target = tmp_path / "new.json"
    assert run_cli("init", str(target)) == 2
    assert "give --project" in capsys.readouterr().err


def test_cli_init_from_sample(tmp_path):
    target = tmp_path / "from-sample.json"
    assert run_cli("init", str(target), "--sample") == 0
    data = json.loads(target.read_text())
    assert len(data["entries"]) == 10
    assert data["entries"][0]["date"] == "2026-10-12"


def test_cli_missing_diary(capsys):
    with pytest.raises(SystemExit) as excinfo:
        run_cli("list", "does-not-exist.json")
    assert excinfo.value.code == 2
    assert "not found" in capsys.readouterr().err


def test_module_runs_as_script(diary_path):
    repo_root = Path(__file__).resolve().parent.parent
    result = subprocess.run(
        [sys.executable, "-m", "site_diary", "summary", str(diary_path)],
        capture_output=True, text=True, cwd=str(repo_root),
    )
    assert result.returncode == 0
    assert "Manpower: 258 man-days" in result.stdout
