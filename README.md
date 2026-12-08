# Site Diary

On most jobs I worked on, the site diary was a notebook in the site office, or a Word file that nobody could search. When a claim came up months later, nobody could prove what the weather was on a given day, how many men were on site, or what actually went wrong. This tool is the diary I wish those jobs had: one structured record per day, kept in a plain JSON file, with a weekly report you can hand to the team or paste into a claim.

Each day records the weather and rainfall, who was on site by trade, what plant was running, what work got done and how far it got, what was delivered, who visited, what went wrong, which photos were taken, and any remarks. The report rolls it up: manpower days, rain days, progress per activity from the first day it appears to the last, and issues by category.

## What it does

- **Starts a diary**: for your own project, or from the sample diary in this repo.
- **Adds one day at a time**: date, weather, rainfall, temperature, manpower by trade, plant, activities with a progress percent, deliveries, visitors, issues and photo names. One entry per day, so a day is never recorded twice by accident.
- **Lists the days**: date, weather, rain, how many were on site, how many activities and issues, with an optional date range.
- **Shows one day in full**: everything recorded for that date.
- **Summarises the whole diary**: days, manpower days, rain, work affected days, issues, deliveries, visitors and photos.
- **Writes a report for any date range**: plain text on the screen, or Markdown and JSON to a file. The report shows progress per activity, manpower by trade, issues by category, and every daily entry in full.

## The results

These are the real numbers from the sample diary in this repo: a made up 4-storey residential block with 48 units, ten working days from Monday 12 October to Friday 23 October 2026.

### The headline

Ten days, 258 man-days on site, 24.9 mm of rain over 3 days, and the weather held the work up on 2 of them. Nine issues were logged, 14 deliveries arrived, 6 visitors came to site, and 12 photos were noted. The biggest day was Thursday 15 October with 32 people on site; the smallest was Tuesday 20 October with 17, when heavy rain flooded the excavation and half the gang went home at lunch.

### Progress

| Activity | First | Last | Change |
| --- | --- | --- | --- |
| Pile caps | 5% (14 Oct) | 100% (23 Oct) | +95 points |
| Ground beams | 10% (16 Oct) | 75% (23 Oct) | +65 points |
| Bored piling | 40% (12 Oct) | 100% (16 Oct) | +60 points |
| External drainage | 10% (12 Oct) | 70% (23 Oct) | +60 points |
| Ground floor columns | 0% (19 Oct) | 30% (23 Oct) | +30 points |
| Backfilling | 20% (22 Oct) | 50% (23 Oct) | +30 points |

Bored piling finished on Friday 16 October, the day the programme said it would, all 30 piles done. Pile caps went from the first cap excavated on Wednesday 14 October to all caps done by Friday 23 October. The honest picture is in the bad days too: on Tuesday 20 October the ground floor columns went backwards in practice, because the setting out was washed out and had to be redone, and external drainage sat at 45% for two days while the trenches were pumped dry.

### Manpower

Concretors carried the fortnight at 65 man-days, then general workers at 56, steel fixers at 41, carpenters at 31, plant operators at 19, bar benders at 14, engineers at 12, and the site manager and supervisor at 10 each. That shape is what a substructure job looks like: concrete and steel first, carpentry growing as the formwork starts.

### Issues

Nine issues across seven categories: 2 Weather, 2 Delivery, and 1 each for Plant, Safety, Material, Labour and Neighbour. The two that cost the most time were the rain stopping piling at 3pm on 14 October and the flooded excavation on 20 October. The two delivery issues both got fixed the next day: the short rebar arrived on 22 October, and the bent starter bars were replaced from stock. The neighbour complaint about 7am piling noise ended with the start moved to 8am, which is the kind of small change a diary proves was agreed.

## Sample data

- `data/sample_diary.json` holds the 10 sample days for the made up 4-storey block.
- `examples/fortnight_report.md` is the Markdown report for the whole fortnight, and `examples/fortnight_summary.json` is the same summary as JSON.
- `examples/week1_report.md` is the report for the first week only, 12 to 16 October.
- `scripts/make_sample_data.py` is the script that built the sample diary. It is only used to build the sample data, it is not part of the tool.
- The project, the people, the weather and the issues are all made up, to show the tool working. Nothing here is a real project or a real site.

## How to run it

```bash
pip install -r requirements-dev.txt
python -m site_diary init my-diary.json --sample
python -m site_diary list my-diary.json
python -m site_diary show my-diary.json 2026-10-20
python -m site_diary summary my-diary.json
python -m site_diary report my-diary.json --from 2026-10-12 --to 2026-10-16 --markdown week1.md
```

Start from an empty diary instead of the sample:

```bash
python -m site_diary init my-diary.json --project "Block C, 24 units"
python -m site_diary add my-diary.json --date 2026-10-26 --weather Sunny --rainfall 0 --temp 31 \
    --manpower "Concretor=6,Steel fixer=4,General worker=5" \
    --plant "Tower crane=1,Excavator=1" \
    --activity "Ground beams=80" \
    --delivery "Ready-mix concrete Grade 30|Island Concrete|48 m3" \
    --visitor "Ms Tan|Resident Engineer|weekly site walk" \
    --photo "beams-pour.jpg" --remarks "Pour finished by 4pm."
```

Add a bad day, with the weather flag and an issue:

```bash
python -m site_diary add my-diary.json --date 2026-10-27 --weather "Heavy rain" --rainfall 15.4 --work-affected \
    --manpower "Concretor=3,General worker=4" \
    --activity "Ground beams=80:no progress, rain" \
    --issue "Weather|Rain stopped the pour, concrete wasted"
```

The diary is a plain JSON file, so it can live in version control next to the programme and the BOQ, and a diff shows exactly which days changed.

## How the numbers work

**Progress.** Each activity is tracked by its progress percent, 0 to 100, recorded on the days it was worked on. The report shows the first recorded percent and the last, and the change in points between them. An activity that was never recorded does not appear. A day with no progress on an activity is not the same as a day the activity went backwards: if the work was washed out, say so in the note, as the sample does on 20 October.

**Manpower days.** One man-day is one person on site for one day. The total is the sum of every trade count across every day in the report, and the by-trade table is the same sum split by trade. The site manager and the supervisor count the same as everyone else: they were on site, so they count.

**Rain days.** A rain day is any day with rainfall above zero. A work affected day is a day the weather held the work up, which you flag yourself with `--work-affected`. The two are kept apart on purpose: light rain that did not stop anything is still rain, and it still matters for a claim, but it is not a lost day.

**Issues.** Each issue has one category from a fixed list: Weather, Delivery, Plant, Material, Labour, Design, Safety, Neighbour, or Other. The report counts them by category so the pattern shows up: in the sample fortnight the pattern is weather and deliveries, not defects.

## Run the tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -v
```

Tests cover the model validation (dates, progress, counts, weather and issue categories), the store (round trip, duplicate dates, bad files), the summary arithmetic against the sample diary, the text and Markdown reports, and the CLI, including its error exit codes.

## Scope, honestly

This is a portfolio tool, not a site record for a live job. It keeps a diary, adds the numbers up, and writes the report. It does not prove anything on its own: a diary only stands up in a claim if the person who wrote it was actually there, the photos exist, and the delivery dockets match. What is real here is the method: write the day down on the day, record the weather and the numbers instead of remembering them later, and keep the bad days in the record instead of leaving them out. That is the discipline this tool is built to support, and it is the piece I built because the rest of the portfolio covers cost, time and risk, while the daily record is the evidence all three of them rest on.
