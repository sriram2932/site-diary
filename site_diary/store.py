"""Load and save a site diary JSON file.

The diary file is one JSON object: the project name and a list of entries
sorted by date. One entry per day; adding a second entry for the same date
is refused, so a day is never recorded twice by accident.
"""

from __future__ import annotations

import json
from pathlib import Path

from .model import DiaryError, Entry


def new_diary(project: str) -> dict:
    """An empty diary for a project."""
    if not isinstance(project, str) or not project.strip():
        raise DiaryError("project name must be non-empty text")
    return {"project": project.strip(), "entries": []}


def load(path: str | Path) -> dict:
    """Read a diary file, validating every entry."""
    path = Path(path)
    if not path.exists():
        raise DiaryError(f"diary file not found: {path}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise DiaryError(f"{path} is not valid JSON: {exc}") from None
    if not isinstance(raw, dict) or "project" not in raw or "entries" not in raw:
        raise DiaryError(f"{path} is not a diary file: need project and entries")
    entries = [Entry.from_dict(item) for item in raw["entries"]]
    dates = [entry.date for entry in entries]
    if len(dates) != len(set(dates)):
        seen = set()
        for date in dates:
            if date in seen:
                raise DiaryError(f"diary has two entries for {date}")
            seen.add(date)
    entries.sort(key=lambda entry: entry.date)
    return {"project": raw["project"], "entries": entries}


def save(path: str | Path, diary: dict) -> None:
    """Write a diary file, entries in date order."""
    path = Path(path)
    entries = sorted(diary["entries"], key=lambda entry: entry.date)
    data = {
        "project": diary["project"],
        "entries": [entry.to_dict() for entry in entries],
    }
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def add_entry(diary: dict, entry: Entry) -> None:
    """Add one entry, refusing a date that is already recorded."""
    if any(existing.date == entry.date for existing in diary["entries"]):
        raise DiaryError(f"diary already has an entry for {entry.date}")
    diary["entries"].append(entry)
    diary["entries"].sort(key=lambda item: item.date)


def entries_between(diary: dict, start: str | None, end: str | None) -> list:
    """Entries in a date range, both ends included. Either end may be open."""
    out = []
    for entry in diary["entries"]:
        if start and entry.date < start:
            continue
        if end and entry.date > end:
            continue
        out.append(entry)
    return out
