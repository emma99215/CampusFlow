"""Read the U-M snapshot without modifying original event fields."""
import json
from datetime import datetime
from pathlib import Path

from event import Event

SOURCE = Path(__file__).with_name("umich_events_dec08-14.json")
# Conservative exact matches only. See https://maps.umich.edu/
CENTRAL = {
    "Weiser Hall", "Hatcher Graduate Library", "Museum of Natural History",
    "Kelsey Museum of Archaeology", "Michigan League", "William Clements Library",
    "Michigan Union", "North Quad", "East Hall", "East Quadrangle", "LSA Building",
    "Lane Hall", "Burton Memorial Tower", "202 S. Thayer", "Mason Hall",
    "West Hall", "Rackham Graduate School (Horace H.)", "Hill Auditorium",
    "Tisch Hall", "Modern Languages Building", "Angell Hall", "Shapiro Library",
    "Haven Hall", "Biological Sciences Building", "South Quad", "Ross School of Business",
    "Dana Building", "1100 North University Building", "School of Kinesiology Building",
}
NORTH = {
    "Earl V. Moore Building", "Walgreen Drama Center", "Pierpont Commons",
    "Ford Robotics Building", "Duderstadt Center", "BBB", "Dance Building",
    "Lurie Ann & Robert H. Tower", "Industrial and Operations Engineering Building",
    "Lurie Biomedical Engineering (formerly ATL)", "Bursley Hall",
}


def load_rows(path=SOURCE):
    """Keep the last row per occurrence ID, not per series URL."""
    rows = json.loads(path.read_text(encoding="utf-8"))
    unique = {}
    for row in rows:
        if "2026-12-08" <= row["date_start"] <= "2026-12-14":
            unique[row["id"]] = row
    return sorted(unique.values(), key=lambda r: (r["date_start"], r["time_start"] or ""))


def assess(row):
    """Return (event, reason). Unusable times never remove a row from search."""
    try:
        start = datetime.fromisoformat(f"{row['date_start']}T{row['time_start']}")
    except ValueError:
        return None, "Invalid start"
    if row["has_end_time"] not in (1, "1"):
        return None, "No explicit end"
    try:
        end = datetime.fromisoformat(f"{row['date_end']}T{row['time_end']}")
    except ValueError:
        return None, "Invalid end"
    if end <= start:
        return None, "Invalid time order"
    if start.date() != end.date():
        return None, "Overnight"
    building = row["building_name"]
    if building in CENTRAL:
        campus = "Central"
    elif building in NORTH:
        campus = "North"
    else:
        return None, "Campus unconfirmed"
    return Event(row["id"], row["event_title"], row["event_type"], start, end,
                 building, campus, row["permalink"]), "Eligible"


def search(rows, keyword="", category="", place=""):
    """Match title, category and either location field."""
    return [r for r in rows if keyword.strip().casefold() in r["event_title"].casefold()
            and (not category or category == r["event_type"])
            and place.strip().casefold() in
            f"{r['building_name'] or ''} {r['location_name'] or ''}".casefold()]
