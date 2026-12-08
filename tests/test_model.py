"""Tests for the diary model: validation and derived values."""

import pytest

from site_diary.model import (
    Activity,
    DiaryError,
    Entry,
    Issue,
    Visitor,
    validate_date,
    validate_progress,
)


def test_valid_date_passes():
    assert validate_date("2026-10-12") == "2026-10-12"


def test_date_must_be_iso_format():
    with pytest.raises(DiaryError):
        validate_date("12/10/2026")
    with pytest.raises(DiaryError):
        validate_date("2026-10-12T00:00:00")


def test_date_must_be_real():
    with pytest.raises(DiaryError):
        validate_date("2026-02-30")
    with pytest.raises(DiaryError):
        validate_date("2026-13-01")


def test_progress_bounds():
    assert validate_progress(0) == 0.0
    assert validate_progress(100) == 100.0
    assert validate_progress(45.5) == 45.5
    with pytest.raises(DiaryError):
        validate_progress(-1)
    with pytest.raises(DiaryError):
        validate_progress(101)
    with pytest.raises(DiaryError):
        validate_progress("50")
    with pytest.raises(DiaryError):
        validate_progress(True)


def test_entry_total_manpower():
    entry = Entry(date="2026-10-12", manpower={"Concretor": 6, "Carpenter": 4})
    assert entry.total_manpower == 10


def test_entry_is_rain_day():
    assert Entry(date="2026-10-12", rainfall_mm=2.0).is_rain_day
    assert not Entry(date="2026-10-12", rainfall_mm=0.0).is_rain_day


def test_entry_rejects_bad_weather():
    with pytest.raises(DiaryError):
        Entry(date="2026-10-12", weather="Snowing")


def test_entry_rejects_negative_rainfall():
    with pytest.raises(DiaryError):
        Entry(date="2026-10-12", rainfall_mm=-1)


def test_entry_rejects_wild_temperature():
    with pytest.raises(DiaryError):
        Entry(date="2026-10-12", temp_c=60)
    with pytest.raises(DiaryError):
        Entry(date="2026-10-12", temp_c=-20)


def test_entry_rejects_negative_manpower():
    with pytest.raises(DiaryError):
        Entry(date="2026-10-12", manpower={"Concretor": -2})


def test_entry_rejects_fractional_manpower():
    with pytest.raises(DiaryError):
        Entry(date="2026-10-12", manpower={"Concretor": 2.5})


def test_activity_rejects_bad_progress():
    with pytest.raises(DiaryError):
        Activity(name="Piling", progress=120)


def test_activity_rejects_empty_name():
    with pytest.raises(DiaryError):
        Activity(name="  ", progress=10)


def test_issue_rejects_bad_category():
    with pytest.raises(DiaryError):
        Issue(category="Aliens", description="UFO over the crane")


def test_issue_rejects_empty_description():
    with pytest.raises(DiaryError):
        Issue(category="Weather", description="  ")


def test_entry_round_trip_through_dict():
    entry = Entry(
        date="2026-10-12",
        weather="Sunny",
        rainfall_mm=0.0,
        temp_c=31.5,
        manpower={"Concretor": 6},
        activities=[Activity(name="Piling", progress=40, note="12 of 30 done")],
        visitors=[Visitor(name="Ms Tan", organisation="RE", purpose="walk")],
        issues=[Issue(category="Weather", description="Rain at 3pm")],
        photos=["a.jpg"],
        remarks="Good day.",
    )
    restored = Entry.from_dict(entry.to_dict())
    assert restored == entry


def test_entry_to_dict_omits_empty_optionals():
    entry = Entry(date="2026-10-12")
    data = entry.to_dict()
    assert "temp_c" not in data
    assert "remarks" not in data
    assert data["weather"] == "Cloudy"
    assert data["rainfall_mm"] == 0.0
