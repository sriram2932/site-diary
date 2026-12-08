"""Summaries and reports for a site diary.

The summary is the honest arithmetic of the diary: manpower days, rain
days, progress per activity from the first day it appears to the last, and
issues by category. Nothing is smoothed over. If the diary says the work
fell behind, the report says so.
"""

from __future__ import annotations

from collections import Counter, OrderedDict

from .model import Entry


def summarise(entries: list) -> dict:
    """Roll up a list of entries into the numbers a weekly report needs."""
    entries = sorted(entries, key=lambda entry: entry.date)
    manpower_by_trade: Counter = Counter()
    plant_by_item: Counter = Counter()
    issues_by_category: Counter = Counter()
    weather_counts: Counter = Counter()
    total_manpower_days = 0
    total_rainfall = 0.0
    rain_days = 0
    work_affected_days = 0
    deliveries = 0
    visitors = 0
    photos = 0

    first_progress: OrderedDict = OrderedDict()
    last_progress: OrderedDict = OrderedDict()
    for entry in entries:
        total_manpower_days += entry.total_manpower
        total_rainfall += entry.rainfall_mm
        if entry.is_rain_day:
            rain_days += 1
        if entry.work_affected:
            work_affected_days += 1
        weather_counts[entry.weather] += 1
        manpower_by_trade.update(entry.manpower)
        plant_by_item.update(entry.plant)
        deliveries += len(entry.deliveries)
        visitors += len(entry.visitors)
        photos += len(entry.photos)
        for issue in entry.issues:
            issues_by_category[issue.category] += 1
        for activity in entry.activities:
            if activity.name not in first_progress:
                first_progress[activity.name] = (entry.date, activity.progress)
            last_progress[activity.name] = (entry.date, activity.progress)

    activity_progress = []
    for name, (first_date, first) in first_progress.items():
        last_date, last = last_progress[name]
        activity_progress.append(
            {
                "name": name,
                "first_date": first_date,
                "first": first,
                "last_date": last_date,
                "last": last,
                "change": round(last - first, 1),
            }
        )
    activity_progress.sort(key=lambda row: row["change"], reverse=True)

    return {
        "days": len(entries),
        "first_date": entries[0].date if entries else None,
        "last_date": entries[-1].date if entries else None,
        "total_manpower_days": total_manpower_days,
        "manpower_by_trade": dict(manpower_by_trade.most_common()),
        "plant_by_item": dict(plant_by_item.most_common()),
        "total_rainfall_mm": round(total_rainfall, 1),
        "rain_days": rain_days,
        "work_affected_days": work_affected_days,
        "weather_counts": dict(weather_counts),
        "deliveries": deliveries,
        "visitors": visitors,
        "photos": photos,
        "issues_total": sum(issues_by_category.values()),
        "issues_by_category": dict(issues_by_category.most_common()),
        "activity_progress": activity_progress,
    }


def _fmt_progress(value: float) -> str:
    if value == int(value):
        return f"{int(value)}%"
    return f"{value}%"


def _entry_lines(entry: Entry) -> list:
    lines = [f"{entry.date}  {entry.weather}"]
    if entry.rainfall_mm:
        lines[-1] += f", {entry.rainfall_mm} mm rain"
    if entry.temp_c is not None:
        lines[-1] += f", {entry.temp_c} C"
    if entry.work_affected:
        lines[-1] += " (work affected)"
    lines.append(f"  Manpower: {entry.total_manpower} on site")
    for trade, count in sorted(entry.manpower.items()):
        lines.append(f"    {trade}: {count}")
    if entry.plant:
        lines.append("  Plant: " + ", ".join(
            f"{item} x{count}" for item, count in sorted(entry.plant.items())
        ))
    for activity in entry.activities:
        line = f"  {activity.name}: {_fmt_progress(activity.progress)}"
        if activity.note:
            line += f" ({activity.note})"
        lines.append(line)
    for delivery in entry.deliveries:
        detail = delivery.item
        if delivery.quantity:
            detail += f" ({delivery.quantity})"
        if delivery.supplier:
            detail += f" from {delivery.supplier}"
        lines.append(f"  Delivery: {detail}")
    for visitor in entry.visitors:
        detail = visitor.name
        if visitor.organisation:
            detail += f", {visitor.organisation}"
        if visitor.purpose:
            detail += f" ({visitor.purpose})"
        lines.append(f"  Visitor: {detail}")
    for issue in entry.issues:
        lines.append(f"  Issue [{issue.category}]: {issue.description}")
    if entry.photos:
        lines.append(f"  Photos: {', '.join(entry.photos)}")
    if entry.remarks:
        lines.append(f"  Remarks: {entry.remarks}")
    return lines


def text_report(project: str, entries: list) -> str:
    """A plain text report for the given entries."""
    entries = sorted(entries, key=lambda entry: entry.date)
    summary = summarise(entries)
    lines = [f"Site diary: {project}"]
    if entries:
        lines[0] += f"  ({summary['first_date']} to {summary['last_date']})"
    lines.append("")
    lines.append(
        f"{summary['days']} days, {summary['total_manpower_days']} manpower-days, "
        f"{summary['total_rainfall_mm']} mm rain over {summary['rain_days']} days, "
        f"work affected on {summary['work_affected_days']} days"
    )
    lines.append(
        f"{summary['issues_total']} issues, "
        f"{summary['deliveries']} deliveries, "
        f"{summary['visitors']} visitors, "
        f"{summary['photos']} photos noted"
    )
    lines.append("")
    lines.append("Progress:")
    if summary["activity_progress"]:
        for row in summary["activity_progress"]:
            lines.append(
                f"  {row['name']}: {_fmt_progress(row['first'])} "
                f"({row['first_date']}) to {_fmt_progress(row['last'])} "
                f"({row['last_date']}), change {row['change']:+.1f} points"
            )
    else:
        lines.append("  No activities recorded.")
    lines.append("")
    lines.append("Manpower by trade (man-days):")
    if summary["manpower_by_trade"]:
        for trade, days in summary["manpower_by_trade"].items():
            lines.append(f"  {trade}: {days}")
    else:
        lines.append("  None recorded.")
    lines.append("")
    lines.append("Issues by category:")
    if summary["issues_by_category"]:
        for category, count in summary["issues_by_category"].items():
            lines.append(f"  {category}: {count}")
    else:
        lines.append("  None recorded.")
    lines.append("")
    lines.append("Daily entries:")
    for entry in entries:
        lines.extend(_entry_lines(entry))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def markdown_report(project: str, entries: list) -> str:
    """A Markdown report for the given entries."""
    entries = sorted(entries, key=lambda entry: entry.date)
    summary = summarise(entries)
    lines = [f"# Site diary: {project}"]
    if entries:
        lines.append("")
        lines.append(f"{summary['first_date']} to {summary['last_date']}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Days recorded: {summary['days']}")
    lines.append(f"- Manpower: {summary['total_manpower_days']} man-days")
    lines.append(
        f"- Rain: {summary['total_rainfall_mm']} mm over "
        f"{summary['rain_days']} days"
    )
    lines.append(f"- Days where rain affected the work: {summary['work_affected_days']}")
    lines.append(f"- Issues: {summary['issues_total']}")
    lines.append(f"- Deliveries: {summary['deliveries']}")
    lines.append(f"- Visitors: {summary['visitors']}")
    lines.append(f"- Photos noted: {summary['photos']}")
    lines.append("")
    lines.append("## Progress")
    lines.append("")
    lines.append("| Activity | First | Last | Change |")
    lines.append("| --- | --- | --- | --- |")
    for row in summary["activity_progress"]:
        lines.append(
            f"| {row['name']} | {_fmt_progress(row['first'])} "
            f"({row['first_date']}) | {_fmt_progress(row['last'])} "
            f"({row['last_date']}) | {row['change']:+.1f} points |"
        )
    lines.append("")
    lines.append("## Manpower by trade (man-days)")
    lines.append("")
    lines.append("| Trade | Man-days |")
    lines.append("| --- | --- |")
    for trade, days in summary["manpower_by_trade"].items():
        lines.append(f"| {trade} | {days} |")
    lines.append("")
    lines.append("## Issues by category")
    lines.append("")
    lines.append("| Category | Count |")
    lines.append("| --- | --- |")
    for category, count in summary["issues_by_category"].items():
        lines.append(f"| {category} | {count} |")
    lines.append("")
    lines.append("## Daily entries")
    for entry in entries:
        lines.append("")
        lines.append(f"### {entry.date} - {entry.weather}")
        lines.append("")
        weather_bits = []
        if entry.rainfall_mm:
            weather_bits.append(f"Rainfall {entry.rainfall_mm} mm")
        if entry.temp_c is not None:
            weather_bits.append(f"{entry.temp_c} C")
        if entry.work_affected:
            weather_bits.append("work affected by the weather")
        if weather_bits:
            lines.append("- " + ", ".join(weather_bits))
        lines.append(f"- Manpower on site: {entry.total_manpower}")
        for trade, count in sorted(entry.manpower.items()):
            lines.append(f"  - {trade}: {count}")
        if entry.plant:
            lines.append(
                "- Plant: "
                + ", ".join(
                    f"{item} x{count}"
                    for item, count in sorted(entry.plant.items())
                )
            )
        for activity in entry.activities:
            line = f"- {activity.name}: {_fmt_progress(activity.progress)}"
            if activity.note:
                line += f" ({activity.note})"
            lines.append(line)
        for delivery in entry.deliveries:
            detail = delivery.item
            if delivery.quantity:
                detail += f" ({delivery.quantity})"
            if delivery.supplier:
                detail += f" from {delivery.supplier}"
            lines.append(f"- Delivery: {detail}")
        for visitor in entry.visitors:
            detail = visitor.name
            if visitor.organisation:
                detail += f", {visitor.organisation}"
            if visitor.purpose:
                detail += f" ({visitor.purpose})"
            lines.append(f"- Visitor: {detail}")
        for issue in entry.issues:
            lines.append(f"- Issue [{issue.category}]: {issue.description}")
        if entry.photos:
            lines.append(f"- Photos: {', '.join(entry.photos)}")
        if entry.remarks:
            lines.append(f"- Remarks: {entry.remarks}")
    lines.append("")
    return "\n".join(lines)
