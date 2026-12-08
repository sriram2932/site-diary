"""Command line interface for the site diary.

Usage:

    python -m site_diary init diary.json --project "Block A, 48 units"
    python -m site_diary init diary.json --sample
    python -m site_diary add diary.json --date 2026-10-12 --weather Sunny \\
        --rainfall 0 --manpower "Concretor=8,Steel fixer=6" \\
        --activity "Bored piling=40" --issue "Weather|Rain stopped piling at 3pm"
    python -m site_diary list diary.json
    python -m site_diary show diary.json 2026-10-12
    python -m site_diary summary diary.json
    python -m site_diary report diary.json --from 2026-10-12 --to 2026-10-16
    python -m site_diary report diary.json --markdown week1.md

Exit codes: 0 ok, 2 usage or data error.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import report as report_mod
from . import store
from .model import (
    Activity,
    Delivery,
    DiaryError,
    Entry,
    Issue,
    Visitor,
    WEATHER_CONDITIONS,
    validate_date,
)

SAMPLE_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_diary.json"


def _parse_counts(text: str, label: str) -> dict:
    """Parse "Name=3,Other=2" into a dict of counts."""
    out = {}
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise DiaryError(
                f"{label} must look like Name=3, got {part!r}"
            )
        name, count_text = part.split("=", 1)
        name = name.strip()
        try:
            count = int(count_text.strip())
        except ValueError:
            raise DiaryError(
                f"{label} count for {name!r} must be a whole number"
            ) from None
        out[name] = count
    return out


def _parse_activity(text: str) -> Activity:
    """Parse "Name=45" or "Name=45:note" into an Activity."""
    if "=" not in text:
        raise DiaryError(
            f"activity must look like Name=45, got {text!r}"
        )
    name, rest = text.split("=", 1)
    if ":" in rest:
        progress_text, note = rest.split(":", 1)
    else:
        progress_text, note = rest, ""
    try:
        progress = float(progress_text.strip())
    except ValueError:
        raise DiaryError(
            f"activity progress for {name!r} must be a number"
        ) from None
    return Activity(name=name.strip(), progress=progress, note=note.strip())


def _parse_piped(text: str, parts: int, label: str) -> list:
    """Split "A|B|C" into a list of that many parts, padding with blanks."""
    values = [part.strip() for part in text.split("|")]
    if len(values) > parts:
        raise DiaryError(f"{label} has too many | parts: {text!r}")
    while len(values) < parts:
        values.append("")
    return values


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="site_diary",
        description="Keep a site diary: weather, manpower, progress, issues.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Start a new diary file.")
    p_init.add_argument("path")
    p_init.add_argument("--project", help="Project name.")
    p_init.add_argument(
        "--sample", action="store_true",
        help="Start from the sample diary in this repo.",
    )

    p_add = sub.add_parser("add", help="Add one day to the diary.")
    p_add.add_argument("path")
    p_add.add_argument("--date", required=True, help="Date, YYYY-MM-DD.")
    p_add.add_argument("--weather", default="Cloudy",
                       choices=list(WEATHER_CONDITIONS))
    p_add.add_argument("--rainfall", type=float, default=0.0,
                       help="Rainfall in mm.")
    p_add.add_argument("--temp", type=float, default=None,
                       help="Temperature in Celsius.")
    p_add.add_argument("--work-affected", action="store_true",
                       help="The weather held the work up.")
    p_add.add_argument("--manpower", default="",
                       help='Trades on site, like "Concretor=8,Carpenter=6".')
    p_add.add_argument("--plant", default="",
                       help='Plant on site, like "Tower crane=1,Excavator=2".')
    p_add.add_argument("--activity", action="append", default=[],
                       help='Work done, like "Bored piling=40". Repeatable.')
    p_add.add_argument("--delivery", action="append", default=[],
                       help='"Item|Supplier|Quantity". Repeatable.')
    p_add.add_argument("--visitor", action="append", default=[],
                       help='"Name|Organisation|Purpose". Repeatable.')
    p_add.add_argument("--issue", action="append", default=[],
                       help='"Category|Description". Repeatable.')
    p_add.add_argument("--photo", action="append", default=[],
                       help="Photo file name noted for the day. Repeatable.")
    p_add.add_argument("--remarks", default="")

    p_list = sub.add_parser("list", help="List the days in the diary.")
    p_list.add_argument("path")
    p_list.add_argument("--from", dest="from_date", default=None)
    p_list.add_argument("--to", dest="to_date", default=None)

    p_show = sub.add_parser("show", help="Show one day in full.")
    p_show.add_argument("path")
    p_show.add_argument("date")

    p_summary = sub.add_parser("summary", help="Totals for the whole diary.")
    p_summary.add_argument("path")

    p_report = sub.add_parser("report", help="Write a report for a date range.")
    p_report.add_argument("path")
    p_report.add_argument("--from", dest="from_date", default=None)
    p_report.add_argument("--to", dest="to_date", default=None)
    p_report.add_argument("--markdown", default=None,
                          help="Write a Markdown report to this file.")
    p_report.add_argument("--json", default=None,
                          help="Write the summary as JSON to this file.")
    return parser


def _load_or_die(path: str) -> dict:
    try:
        return store.load(path)
    except DiaryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2) from None


def _cmd_init(args) -> int:
    path = Path(args.path)
    if path.exists():
        print(f"error: {path} already exists", file=sys.stderr)
        return 2
    if args.sample:
        if not SAMPLE_PATH.exists():
            print("error: sample diary not found in this repo", file=sys.stderr)
            return 2
        diary = store.load(SAMPLE_PATH)
        store.save(path, diary)
        print(f"started {path} from the sample diary ({len(diary['entries'])} days)")
        return 0
    if not args.project:
        print("error: give --project, or --sample to start from the sample",
              file=sys.stderr)
        return 2
    try:
        diary = store.new_diary(args.project)
    except DiaryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    store.save(path, diary)
    print(f"started {path} for {args.project}")
    return 0


def _cmd_add(args) -> int:
    diary = _load_or_die(args.path)
    try:
        entry = Entry(
            date=validate_date(args.date),
            weather=args.weather,
            rainfall_mm=args.rainfall,
            temp_c=args.temp,
            work_affected=args.work_affected,
            manpower=_parse_counts(args.manpower, "manpower") if args.manpower else {},
            plant=_parse_counts(args.plant, "plant") if args.plant else {},
            activities=[_parse_activity(text) for text in args.activity],
            deliveries=[
                Delivery(*_parse_piped(text, 3, "delivery"))
                for text in args.delivery
            ],
            visitors=[
                Visitor(*_parse_piped(text, 3, "visitor"))
                for text in args.visitor
            ],
            issues=[
                Issue(*_parse_piped(text, 2, "issue"))
                for text in args.issue
            ],
            photos=args.photo,
            remarks=args.remarks,
        )
        store.add_entry(diary, entry)
    except DiaryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    store.save(args.path, diary)
    print(f"added {entry.date}: {entry.total_manpower} on site, "
          f"{len(entry.activities)} activities, {len(entry.issues)} issues")
    return 0


def _cmd_list(args) -> int:
    diary = _load_or_die(args.path)
    entries = store.entries_between(diary, args.from_date, args.to_date)
    if not entries:
        print("no entries in that range")
        return 0
    print(f"{'Date':<12}{'Weather':<14}{'Rain':>6}  {'On site':>7}  "
          f"{'Activities':>10}  {'Issues':>6}")
    for entry in entries:
        print(f"{entry.date:<12}{entry.weather:<14}"
              f"{entry.rainfall_mm:>5.1f}  {entry.total_manpower:>7}  "
              f"{len(entry.activities):>10}  {len(entry.issues):>6}")
    return 0


def _cmd_show(args) -> int:
    diary = _load_or_die(args.path)
    try:
        validate_date(args.date)
    except DiaryError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    found = [entry for entry in diary["entries"] if entry.date == args.date]
    if not found:
        print(f"error: no entry for {args.date}", file=sys.stderr)
        return 2
    print("\n".join(report_mod._entry_lines(found[0])))
    return 0


def _cmd_summary(args) -> int:
    diary = _load_or_die(args.path)
    summary = report_mod.summarise(diary["entries"])
    print(f"Site diary: {diary['project']}")
    print(f"{summary['days']} days "
          f"({summary['first_date']} to {summary['last_date']})")
    print(f"Manpower: {summary['total_manpower_days']} man-days")
    print(f"Rain: {summary['total_rainfall_mm']} mm over "
          f"{summary['rain_days']} days, work affected on "
          f"{summary['work_affected_days']} days")
    print(f"Issues: {summary['issues_total']}, "
          f"deliveries: {summary['deliveries']}, "
          f"visitors: {summary['visitors']}, photos: {summary['photos']}")
    return 0


def _cmd_report(args) -> int:
    diary = _load_or_die(args.path)
    entries = store.entries_between(diary, args.from_date, args.to_date)
    if not entries:
        print("error: no entries in that range", file=sys.stderr)
        return 2
    if args.markdown:
        Path(args.markdown).write_text(
            report_mod.markdown_report(diary["project"], entries),
            encoding="utf-8",
        )
        print(f"wrote Markdown report to {args.markdown}")
    if args.json:
        summary = report_mod.summarise(entries)
        summary["project"] = diary["project"]
        Path(args.json).write_text(
            json.dumps(summary, indent=2) + "\n", encoding="utf-8"
        )
        print(f"wrote JSON summary to {args.json}")
    if not args.markdown and not args.json:
        print(report_mod.text_report(diary["project"], entries), end="")
    return 0


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "init":
        return _cmd_init(args)
    if args.command == "add":
        return _cmd_add(args)
    if args.command == "list":
        return _cmd_list(args)
    if args.command == "show":
        return _cmd_show(args)
    if args.command == "summary":
        return _cmd_summary(args)
    if args.command == "report":
        return _cmd_report(args)
    parser.print_help()
    return 2
