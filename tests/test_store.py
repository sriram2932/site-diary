"""Tests for the diary store: load, save, and duplicate dates."""

import json

import pytest

from site_diary import store
from site_diary.model import DiaryError, Entry


def test_load_sample_diary(diary):
    assert diary["project"].startswith("Block A")
    assert len(diary["entries"]) == 10
    assert diary["entries"][0].date == "2026-10-12"
    assert diary["entries"][-1].date == "2026-10-23"


def test_load_sorts_entries_by_date(tmp_path):
    path = tmp_path / "diary.json"
    path.write_text(json.dumps({
        "project": "Test",
        "entries": [
            {"date": "2026-10-14", "weather": "Sunny"},
            {"date": "2026-10-12", "weather": "Sunny"},
        ],
    }), encoding="utf-8")
    diary = store.load(path)
    assert [entry.date for entry in diary["entries"]] == [
        "2026-10-12", "2026-10-14",
    ]


def test_load_missing_file():
    with pytest.raises(DiaryError, match="not found"):
        store.load("does-not-exist.json")


def test_load_bad_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{not json", encoding="utf-8")
    with pytest.raises(DiaryError, match="not valid JSON"):
        store.load(path)


def test_load_not_a_diary(tmp_path):
    path = tmp_path / "wrong.json"
    path.write_text(json.dumps({"hello": "world"}), encoding="utf-8")
    with pytest.raises(DiaryError, match="not a diary file"):
        store.load(path)


def test_load_rejects_duplicate_date(tmp_path):
    path = tmp_path / "dup.json"
    path.write_text(json.dumps({
        "project": "Test",
        "entries": [
            {"date": "2026-10-12", "weather": "Sunny"},
            {"date": "2026-10-12", "weather": "Cloudy"},
        ],
    }), encoding="utf-8")
    with pytest.raises(DiaryError, match="two entries for 2026-10-12"):
        store.load(path)


def test_save_and_reload_round_trip(tmp_path, diary):
    target = tmp_path / "copy.json"
    store.save(target, diary)
    reloaded = store.load(target)
    assert reloaded["project"] == diary["project"]
    assert [e.date for e in reloaded["entries"]] == [
        e.date for e in diary["entries"]
    ]
    assert reloaded["entries"][3].manpower == diary["entries"][3].manpower


def test_new_diary_rejects_empty_project():
    with pytest.raises(DiaryError):
        store.new_diary("  ")


def test_add_entry_refuses_duplicate_date(diary):
    with pytest.raises(DiaryError, match="already has an entry for 2026-10-12"):
        store.add_entry(diary, Entry(date="2026-10-12"))


def test_add_entry_keeps_date_order():
    diary = {"project": "Test", "entries": [
        Entry(date="2026-10-12"),
        Entry(date="2026-10-16"),
    ]}
    store.add_entry(diary, Entry(date="2026-10-14", weather="Sunny"))
    assert [e.date for e in diary["entries"]] == [
        "2026-10-12", "2026-10-14", "2026-10-16",
    ]


def test_entries_between_filters_both_ends(diary):
    week1 = store.entries_between(diary, "2026-10-12", "2026-10-16")
    assert len(week1) == 5
    assert week1[0].date == "2026-10-12"
    assert week1[-1].date == "2026-10-16"


def test_entries_between_open_ends(diary):
    assert len(store.entries_between(diary, None, None)) == 10
    assert len(store.entries_between(diary, "2026-10-19", None)) == 5
    assert len(store.entries_between(diary, None, "2026-10-13")) == 2
    assert store.entries_between(diary, "2026-11-01", "2026-11-30") == []
