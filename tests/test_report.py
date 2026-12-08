"""Tests for the summary arithmetic and the reports.

The expected numbers are the real numbers from the sample diary, checked
by hand against data/sample_diary.json.
"""

from site_diary import report


def test_summarise_sample_diary(diary):
    summary = report.summarise(diary["entries"])
    assert summary["days"] == 10
    assert summary["first_date"] == "2026-10-12"
    assert summary["last_date"] == "2026-10-23"
    assert summary["total_manpower_days"] == 258
    assert summary["total_rainfall_mm"] == 24.9
    assert summary["rain_days"] == 3
    assert summary["work_affected_days"] == 2
    assert summary["issues_total"] == 9
    assert summary["deliveries"] == 14
    assert summary["visitors"] == 6
    assert summary["photos"] == 12


def test_summarise_manpower_by_trade(diary):
    by_trade = report.summarise(diary["entries"])["manpower_by_trade"]
    assert by_trade["Concretor"] == 65
    assert by_trade["General worker"] == 56
    assert by_trade["Steel fixer"] == 41
    assert by_trade["Carpenter"] == 31
    assert by_trade["Plant operator"] == 19
    assert by_trade["Bar bender"] == 14
    assert by_trade["Engineer"] == 12
    assert by_trade["Site manager"] == 10
    assert by_trade["Supervisor"] == 10
    assert sum(by_trade.values()) == 258


def test_summarise_issues_by_category(diary):
    by_category = report.summarise(diary["entries"])["issues_by_category"]
    assert by_category == {
        "Weather": 2,
        "Delivery": 2,
        "Plant": 1,
        "Safety": 1,
        "Material": 1,
        "Labour": 1,
        "Neighbour": 1,
    }


def test_summarise_activity_progress(diary):
    progress = {
        row["name"]: row
        for row in report.summarise(diary["entries"])["activity_progress"]
    }
    assert progress["Bored piling"]["first"] == 40.0
    assert progress["Bored piling"]["last"] == 100.0
    assert progress["Bored piling"]["change"] == 60.0
    assert progress["Pile caps"]["first"] == 5.0
    assert progress["Pile caps"]["last"] == 100.0
    assert progress["Pile caps"]["change"] == 95.0
    assert progress["Ground beams"]["change"] == 65.0
    assert progress["External drainage"]["change"] == 60.0
    assert progress["Ground floor columns"]["change"] == 30.0
    assert progress["Backfilling"]["change"] == 30.0
    # Biggest mover first.
    ordered = report.summarise(diary["entries"])["activity_progress"]
    assert ordered[0]["name"] == "Pile caps"


def test_summarise_empty_diary():
    summary = report.summarise([])
    assert summary["days"] == 0
    assert summary["total_manpower_days"] == 0
    assert summary["first_date"] is None
    assert summary["activity_progress"] == []


def test_summarise_week_one_only(diary):
    from site_diary import store

    week1 = store.entries_between(diary, "2026-10-12", "2026-10-16")
    summary = report.summarise(week1)
    assert summary["days"] == 5
    assert summary["total_manpower_days"] == 132
    assert summary["total_rainfall_mm"] == 4.2
    assert summary["rain_days"] == 1
    assert summary["work_affected_days"] == 1
    assert summary["issues_total"] == 3


def test_text_report_has_headline_and_days(diary):
    text = report.text_report(diary["project"], diary["entries"])
    assert "Site diary: Block A" in text
    assert "10 days, 258 manpower-days" in text
    assert "24.9 mm rain over 3 days" in text
    assert "2026-10-20" in text
    assert "Heavy rain" in text
    assert "Pile caps: 5% (2026-10-14) to 100% (2026-10-23)" in text


def test_markdown_report_has_tables(diary):
    text = report.markdown_report(diary["project"], diary["entries"])
    assert text.startswith("# Site diary: Block A")
    assert "| Pile caps | 5% (2026-10-14) | 100% (2026-10-23) | +95.0 points |" in text
    assert "| Concretor | 65 |" in text
    assert "| Weather | 2 |" in text
    assert "### 2026-10-20 - Heavy rain" in text
    assert "Standing water near the live cable route" in text
