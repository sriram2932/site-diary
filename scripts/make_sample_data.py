"""Build the sample site diary: data/sample_diary.json.

Ten working days, Monday 12 October to Friday 23 October 2026, for a made
up 4-storey residential block with 48 units. The weather, the manpower, the
progress and the issues are all invented, to show the tool working on a
fortnight that has both good days and bad ones: a rain-stopped piling day,
a flooded excavation, a short rebar delivery, and a finished piling job.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def day(date, weather, rainfall, temp, affected, manpower, plant,
        activities, deliveries=(), visitors=(), issues=(), photos=(),
        remarks=""):
    entry = {
        "date": date,
        "weather": weather,
        "rainfall_mm": rainfall,
        "work_affected": affected,
        "manpower": manpower,
        "plant": plant,
        "activities": [
            {"name": name, "progress": progress, **({"note": note} if note else {})}
            for name, progress, note in activities
        ],
        "deliveries": [
            {"item": item, **({"supplier": supplier} if supplier else {}),
             **({"quantity": qty} if qty else {})}
            for item, supplier, qty in deliveries
        ],
        "visitors": [
            {"name": name, **({"organisation": org} if org else {}),
             **({"purpose": purpose} if purpose else {})}
            for name, org, purpose in visitors
        ],
        "issues": [
            {"category": category, "description": description}
            for category, description in issues
        ],
        "photos": list(photos),
    }
    if temp is not None:
        entry["temp_c"] = temp
    if remarks:
        entry["remarks"] = remarks
    return entry


SM = {"Site manager": 1}
ENG1 = {"Engineer": 1}
SUP = {"Supervisor": 1}

ENTRIES = [
    day(
        "2026-10-12", "Sunny", 0.0, 31.5, False,
        {**SM, **ENG1, **SUP, "General worker": 6, "Concretor": 6,
         "Steel fixer": 4, "Bar bender": 3, "Plant operator": 2},
        {"Piling rig": 1, "Crawler crane": 1, "Excavator": 1},
        [("Bored piling", 40, "12 of 30 piles done"),
         ("External drainage", 10, "trenching at the north boundary")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "48 m3"),
                    ("Reinforcement bars T16", "NatSteel", "12 t")],
        visitors=[("Ms Tan", "Resident Engineer", "weekly site walk")],
        photos=["piling-rig-01.jpg", "drainage-trench.jpg"],
        remarks="Piling started on programme. Crane erected without a hitch.",
    ),
    day(
        "2026-10-13", "Partly cloudy", 0.0, 31.0, False,
        {**SM, **ENG1, **SUP, "General worker": 6, "Concretor": 8,
         "Steel fixer": 4, "Bar bender": 3, "Plant operator": 2},
        {"Piling rig": 1, "Crawler crane": 1, "Excavator": 1},
        [("Bored piling", 55, "17 of 30 piles done"),
         ("External drainage", 15, "")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "60 m3")],
        photos=["piling-progress.jpg"],
    ),
    day(
        "2026-10-14", "Light rain", 4.2, 28.5, True,
        {**SM, **ENG1, **SUP, "General worker": 5, "Concretor": 6,
         "Steel fixer": 4, "Bar bender": 2, "Plant operator": 2},
        {"Piling rig": 1, "Crawler crane": 1},
        [("Bored piling", 70, "21 of 30 piles done, stopped at 3pm"),
         ("Pile caps", 5, "first cap excavated"),
         ("External drainage", 20, "")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "36 m3")],
        issues=[("Weather", "Rain stopped piling at 3pm, 2 piles short of the day target"),
                ("Delivery", "Ready-mix concrete arrived 2 hours late, pour finished after dark")],
        photos=["rain-site.jpg"],
        remarks="Concrete arrived late and the pour ran past 7pm. Lighting towers stayed up.",
    ),
    day(
        "2026-10-15", "Sunny", 0.0, 32.0, False,
        {**SM, "Engineer": 2, **SUP, "General worker": 6, "Concretor": 8,
         "Steel fixer": 5, "Bar bender": 3, "Plant operator": 2, "Carpenter": 4},
        {"Piling rig": 1, "Crawler crane": 1, "Excavator": 2},
        [("Bored piling", 90, "27 of 30 piles done"),
         ("Pile caps", 15, "3 caps excavated"),
         ("External drainage", 30, "pipe laying started")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "72 m3"),
                    ("Formwork timber", "Buildmate", "40 sheets")],
        visitors=[("Mr Lee", "Structural Engineer", "checked pile records")],
        issues=[("Plant", "Piling rig hydraulic leak, 3 hours down while the seal was changed")],
        photos=["pile-caps.jpg", "rig-repair.jpg"],
    ),
    day(
        "2026-10-16", "Cloudy", 0.0, 30.5, False,
        {**SM, **ENG1, **SUP, "General worker": 6, "Concretor": 6,
         "Steel fixer": 4, "Bar bender": 3, "Plant operator": 2, "Carpenter": 4},
        {"Piling rig": 1, "Crawler crane": 1, "Excavator": 1},
        [("Bored piling", 100, "all 30 piles done"),
         ("Pile caps", 30, "6 caps excavated"),
         ("Ground beams", 10, "first beam trench opened"),
         ("External drainage", 40, "")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "42 m3")],
        visitors=[("Ms Tan", "Resident Engineer", "signed off the piling records")],
        photos=["last-pile.jpg"],
        remarks="Piling finished, on the day the programme said it would. Rig demobilised.",
    ),
    day(
        "2026-10-19", "Overcast", 0.0, 29.5, False,
        {**SM, **ENG1, **SUP, "General worker": 6, "Concretor": 6,
         "Steel fixer": 4, "Carpenter": 5, "Plant operator": 2},
        {"Crawler crane": 1, "Excavator": 2, "Tower crane": 1},
        [("Pile caps", 45, "9 caps excavated"),
         ("Ground beams", 20, "steel fixing started"),
         ("Ground floor columns", 0, "setting out done"),
         ("External drainage", 45, "")],
        deliveries=[("Reinforcement bars T12 and T20", "NatSteel", "18 t"),
                    ("Drainage pipes 300 mm", "Samwoh", "24 lengths")],
        photos=["tower-crane.jpg"],
        remarks="Tower crane erected over the weekend and load tested this morning.",
    ),
    day(
        "2026-10-20", "Heavy rain", 18.6, 27.0, True,
        {**SM, **ENG1, **SUP, "General worker": 4, "Concretor": 4,
         "Steel fixer": 2, "Carpenter": 3, "Plant operator": 1},
        {"Crawler crane": 1, "Excavator": 1},
        [("Pile caps", 50, "no excavation, rain"),
         ("Ground beams", 25, "steel fixing under cover only"),
         ("Ground floor columns", 0, "setting out washed out, redo tomorrow"),
         ("External drainage", 45, "no progress, trenches flooded")],
        issues=[("Weather", "Heavy rain all morning, excavation flooded, pumping most of the day"),
                ("Safety", "Standing water near the live cable route, area barricaded off")],
        photos=["flooded-excavation.jpg"],
        remarks="Worst rain day of the fortnight. Half the gang sent home at lunch.",
    ),
    day(
        "2026-10-21", "Partly cloudy", 0.0, 30.0, False,
        {**SM, **ENG1, **SUP, "General worker": 6, "Concretor": 8,
         "Steel fixer": 5, "Carpenter": 5, "Plant operator": 2},
        {"Crawler crane": 1, "Excavator": 2, "Tower crane": 1},
        [("Pile caps", 75, "15 caps excavated"),
         ("Ground beams", 40, "first pour done"),
         ("Ground floor columns", 10, "starter bars fixed"),
         ("External drainage", 55, "trenches pumped dry, pipe laying resumed")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "54 m3"),
                    ("Reinforcement bars T16", "NatSteel", "10 t")],
        issues=[("Delivery", "Rebar delivery short 2 tonnes, balance due tomorrow")],
        visitors=[("Mr Ong", "Architect", "checked column setting out")],
        photos=["ground-beam-pour.jpg"],
    ),
    day(
        "2026-10-22", "Sunny", 0.0, 31.5, False,
        {**SM, "Engineer": 2, **SUP, "General worker": 6, "Concretor": 8,
         "Steel fixer": 5, "Carpenter": 6, "Plant operator": 2},
        {"Crawler crane": 1, "Excavator": 2, "Tower crane": 1},
        [("Pile caps", 95, "19 caps excavated"),
         ("Ground beams", 60, "second pour done"),
         ("Ground floor columns", 20, "formwork started"),
         ("External drainage", 65, ""),
         ("Backfilling", 20, "around completed caps")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "66 m3"),
                    ("Reinforcement bars T16", "NatSteel", "2 t")],
        issues=[("Material", "4 pile cap starter bars bent in transit, replaced from stock")],
        visitors=[("BCA officer", "BCA", "structural inspection, no findings")],
        photos=["column-formwork.jpg"],
        remarks="BCA inspection passed with no findings. The short rebar from yesterday arrived.",
    ),
    day(
        "2026-10-23", "Light rain", 2.1, 29.0, False,
        {**SM, **ENG1, **SUP, "General worker": 5, "Concretor": 5,
         "Steel fixer": 4, "Carpenter": 4, "Plant operator": 2},
        {"Crawler crane": 1, "Excavator": 1, "Tower crane": 1},
        [("Pile caps", 100, "all caps done"),
         ("Ground beams", 75, "third pour done"),
         ("Ground floor columns", 30, "first lift poured"),
         ("External drainage", 70, ""),
         ("Backfilling", 50, "half the caps backfilled")],
        deliveries=[("Ready-mix concrete Grade 30", "Island Concrete", "48 m3")],
        issues=[("Labour", "3 concretors absent, pour rescheduled to Monday"),
                ("Neighbour", "Resident complained about 7am piling noise, start moved to 8am")],
        visitors=[("Ms Tan", "Resident Engineer", "weekly site walk")],
        photos=["column-pour.jpg"],
        remarks="Pile caps finished. The pour that was planned for today moves to Monday.",
    ),
]


def main():
    data = {
        "project": "Block A, 4-storey residential, 48 units (sample)",
        "entries": ENTRIES,
    }
    out = ROOT / "data" / "sample_diary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {out} ({len(ENTRIES)} entries)")


if __name__ == "__main__":
    main()
