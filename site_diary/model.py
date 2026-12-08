"""Data model for a site diary entry, with validation.

A site diary is the daily record a site team keeps: the weather, who was
on site, what work got done, what arrived, who visited, and what went
wrong. One entry covers one day. The diary is a plain JSON file so it can
live in version control next to the programme and the BOQ.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

WEATHER_CONDITIONS = (
    "Sunny",
    "Partly cloudy",
    "Cloudy",
    "Overcast",
    "Light rain",
    "Heavy rain",
    "Thunderstorm",
)

ISSUE_CATEGORIES = (
    "Weather",
    "Delivery",
    "Plant",
    "Material",
    "Labour",
    "Design",
    "Safety",
    "Neighbour",
    "Other",
)

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class DiaryError(ValueError):
    """Raised when diary data fails validation."""


def validate_date(value: str) -> str:
    """Check a date string is a real calendar date in YYYY-MM-DD form."""
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise DiaryError(f"date must be YYYY-MM-DD, got {value!r}")
    year, month, day = (int(part) for part in value.split("-"))
    try:
        import datetime

        datetime.date(year, month, day)
    except ValueError:
        raise DiaryError(f"not a real date: {value}") from None
    return value


def validate_progress(value) -> float:
    """Progress is a percent, 0 to 100."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DiaryError(f"progress must be a number, got {value!r}")
    if value < 0 or value > 100:
        raise DiaryError(f"progress must be 0 to 100, got {value}")
    return float(value)


def _validate_counts(mapping, label: str) -> dict:
    if not isinstance(mapping, dict):
        raise DiaryError(f"{label} must be a mapping of name to count")
    out = {}
    for name, count in mapping.items():
        if not isinstance(name, str) or not name.strip():
            raise DiaryError(f"{label} names must be non-empty text")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise DiaryError(
                f"{label} count for {name!r} must be a whole number of 0 or more"
            )
        out[name.strip()] = count
    return out


@dataclass
class Activity:
    """One piece of work tracked on the day, with its progress percent."""

    name: str
    progress: float
    note: str = ""

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise DiaryError("activity name must be non-empty text")
        self.name = self.name.strip()
        self.progress = validate_progress(self.progress)
        self.note = str(self.note or "")

    def to_dict(self) -> dict:
        data = {"name": self.name, "progress": self.progress}
        if self.note:
            data["note"] = self.note
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Activity":
        if not isinstance(data, dict):
            raise DiaryError("activity must be an object")
        return cls(
            name=data.get("name", ""),
            progress=data.get("progress"),
            note=data.get("note", ""),
        )


@dataclass
class Delivery:
    """A delivery that arrived on site."""

    item: str
    supplier: str = ""
    quantity: str = ""

    def __post_init__(self):
        if not isinstance(self.item, str) or not self.item.strip():
            raise DiaryError("delivery item must be non-empty text")
        self.item = self.item.strip()
        self.supplier = str(self.supplier or "")
        self.quantity = str(self.quantity or "")

    def to_dict(self) -> dict:
        data = {"item": self.item}
        if self.supplier:
            data["supplier"] = self.supplier
        if self.quantity:
            data["quantity"] = self.quantity
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Delivery":
        if not isinstance(data, dict):
            raise DiaryError("delivery must be an object")
        return cls(
            item=data.get("item", ""),
            supplier=data.get("supplier", ""),
            quantity=data.get("quantity", ""),
        )


@dataclass
class Visitor:
    """Someone who visited site that day."""

    name: str
    organisation: str = ""
    purpose: str = ""

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise DiaryError("visitor name must be non-empty text")
        self.name = self.name.strip()
        self.organisation = str(self.organisation or "")
        self.purpose = str(self.purpose or "")

    def to_dict(self) -> dict:
        data = {"name": self.name}
        if self.organisation:
            data["organisation"] = self.organisation
        if self.purpose:
            data["purpose"] = self.purpose
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Visitor":
        if not isinstance(data, dict):
            raise DiaryError("visitor must be an object")
        return cls(
            name=data.get("name", ""),
            organisation=data.get("organisation", ""),
            purpose=data.get("purpose", ""),
        )


@dataclass
class Issue:
    """Something that went wrong or held the work up."""

    category: str
    description: str

    def __post_init__(self):
        if self.category not in ISSUE_CATEGORIES:
            raise DiaryError(
                f"issue category must be one of {', '.join(ISSUE_CATEGORIES)}, "
                f"got {self.category!r}"
            )
        if not isinstance(self.description, str) or not self.description.strip():
            raise DiaryError("issue description must be non-empty text")
        self.description = self.description.strip()

    def to_dict(self) -> dict:
        return {"category": self.category, "description": self.description}

    @classmethod
    def from_dict(cls, data: dict) -> "Issue":
        if not isinstance(data, dict):
            raise DiaryError("issue must be an object")
        return cls(
            category=data.get("category", ""),
            description=data.get("description", ""),
        )


@dataclass
class Entry:
    """One day in the site diary."""

    date: str
    weather: str = "Cloudy"
    rainfall_mm: float = 0.0
    temp_c: float | None = None
    work_affected: bool = False
    manpower: dict = field(default_factory=dict)
    plant: dict = field(default_factory=dict)
    activities: list = field(default_factory=list)
    deliveries: list = field(default_factory=list)
    visitors: list = field(default_factory=list)
    issues: list = field(default_factory=list)
    photos: list = field(default_factory=list)
    remarks: str = ""

    def __post_init__(self):
        self.date = validate_date(self.date)
        if self.weather not in WEATHER_CONDITIONS:
            raise DiaryError(
                f"weather must be one of {', '.join(WEATHER_CONDITIONS)}, "
                f"got {self.weather!r}"
            )
        if isinstance(self.rainfall_mm, bool) or not isinstance(
            self.rainfall_mm, (int, float)
        ):
            raise DiaryError("rainfall must be a number")
        if self.rainfall_mm < 0:
            raise DiaryError("rainfall cannot be negative")
        self.rainfall_mm = float(self.rainfall_mm)
        if self.temp_c is not None:
            if isinstance(self.temp_c, bool) or not isinstance(
                self.temp_c, (int, float)
            ):
                raise DiaryError("temperature must be a number")
            if self.temp_c < -10 or self.temp_c > 45:
                raise DiaryError(f"temperature looks wrong: {self.temp_c}")
            self.temp_c = float(self.temp_c)
        if not isinstance(self.work_affected, bool):
            raise DiaryError("work_affected must be true or false")
        self.manpower = _validate_counts(self.manpower, "manpower")
        self.plant = _validate_counts(self.plant, "plant")
        self.activities = [
            a if isinstance(a, Activity) else Activity.from_dict(a)
            for a in self.activities
        ]
        self.deliveries = [
            d if isinstance(d, Delivery) else Delivery.from_dict(d)
            for d in self.deliveries
        ]
        self.visitors = [
            v if isinstance(v, Visitor) else Visitor.from_dict(v)
            for v in self.visitors
        ]
        self.issues = [
            i if isinstance(i, Issue) else Issue.from_dict(i)
            for i in self.issues
        ]
        if not isinstance(self.photos, list) or any(
            not isinstance(p, str) or not p.strip() for p in self.photos
        ):
            raise DiaryError("photos must be a list of file names")
        self.photos = [p.strip() for p in self.photos]
        self.remarks = str(self.remarks or "")

    @property
    def total_manpower(self) -> int:
        """Everyone on site that day, across all trades."""
        return sum(self.manpower.values())

    @property
    def is_rain_day(self) -> bool:
        """Any rain at all fell that day."""
        return self.rainfall_mm > 0

    def to_dict(self) -> dict:
        data = {
            "date": self.date,
            "weather": self.weather,
            "rainfall_mm": self.rainfall_mm,
            "work_affected": self.work_affected,
            "manpower": self.manpower,
            "plant": self.plant,
            "activities": [a.to_dict() for a in self.activities],
            "deliveries": [d.to_dict() for d in self.deliveries],
            "visitors": [v.to_dict() for v in self.visitors],
            "issues": [i.to_dict() for i in self.issues],
            "photos": self.photos,
        }
        if self.temp_c is not None:
            data["temp_c"] = self.temp_c
        if self.remarks:
            data["remarks"] = self.remarks
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "Entry":
        if not isinstance(data, dict):
            raise DiaryError("entry must be an object")
        return cls(
            date=data.get("date", ""),
            weather=data.get("weather", "Cloudy"),
            rainfall_mm=data.get("rainfall_mm", 0.0),
            temp_c=data.get("temp_c"),
            work_affected=data.get("work_affected", False),
            manpower=data.get("manpower", {}),
            plant=data.get("plant", {}),
            activities=data.get("activities", []),
            deliveries=data.get("deliveries", []),
            visitors=data.get("visitors", []),
            issues=data.get("issues", []),
            photos=data.get("photos", []),
            remarks=data.get("remarks", ""),
        )
