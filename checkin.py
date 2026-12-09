"""Audit a fixed snapshot of the U-M events feed for the proposal check-in."""

import json
from collections import Counter
from pathlib import Path


def main():
    """Print source quality counts for occurrences starting Dec 8–14, 2026."""
    path = Path(__file__).parent / "umich_events_dec08-14.json"
    rows = json.loads(path.read_text(encoding="utf-8"))
    in_range = [
        row for row in rows
        if "2026-12-08" <= row["date_start"] <= "2026-12-14"
    ]
    occurrences = {row["id"]: row for row in in_range}
    total = len(occurrences)
    no_building = sum(not (row["building_name"] or "").strip() for row in occurrences.values())
    no_location_text = sum(
        not ((row["building_name"] or "").strip() or (row["location_name"] or "").strip())
        for row in occurrences.values()
    )
    no_end = sum(not row["has_end_time"] for row in occurrences.values())
    by_event = Counter(row["permalink"] for row in occurrences.values() if row["permalink"])
    print(f"Feed rows loaded: {len(rows)}")
    print(f"Unique occurrences in date range: {total}")
    print(f"Repeated occurrence IDs: {len(in_range) - total}")
    print(f"Event URLs with multiple distinct occurrences: {sum(n > 1 for n in by_event.values())}")
    print(f"No building name: {no_building}/{total} ({no_building / total:.1%})")
    print(f"No building or location text: {no_location_text}/{total} ({no_location_text / total:.1%})")
    print(f"No explicit end time: {no_end}/{total} ({no_end / total:.1%})")


if __name__ == "__main__":
    main()
