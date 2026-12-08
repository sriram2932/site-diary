"""Shared fixtures for the site diary tests."""

from pathlib import Path

import pytest

from site_diary import store


@pytest.fixture
def diary_path(tmp_path):
    """A copy of the sample diary, safe to change."""
    source = Path(__file__).resolve().parent.parent / "data" / "sample_diary.json"
    target = tmp_path / "diary.json"
    target.write_text(source.read_text(), encoding="utf-8")
    return target


@pytest.fixture
def diary(diary_path):
    return store.load(diary_path)
