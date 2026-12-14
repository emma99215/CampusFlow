"""Regression tests, including an independent exhaustive scheduling oracle."""
import json
from datetime import datetime, time, timedelta
from itertools import combinations
from random import Random

import pytest

from catalog import assess, load_rows, search
from event import Event
from scheduler import candidates, greedy, hotspots, metrics, optimal

BASE = datetime(2026, 12, 9, 9)


def session(key, start, end, campus="Central", score=1):
    return Event(key, key, "Test", BASE + timedelta(minutes=start),
                 None if end is None else BASE + timedelta(minutes=end),
                 "Test hall", campus, "", score)


@pytest.mark.parametrize("score", [0, 6, True, 1.5])
def test_invalid_score(score):
    with pytest.raises(ValueError):
        session("A", 0, 20, score=score)


def test_invariants():
    with pytest.raises(ValueError):
        session(" ", 0, 30)
    with pytest.raises(ValueError):
        session("X", 30, 30)
    assert not session("A", 0, None).is_schedulable()
    assert not session("B", 0, 30, "Unknown").is_schedulable()
    assert not session("C", 0, 1000).is_schedulable()


def test_exact_buffers_and_dates():
    a = session("a", 0, 30)
    assert session("b", 40, 50).can_follow(a)
    assert not session("b", 39, 50).can_follow(a)
    assert session("c", 60, 70, "North").can_follow(a)
    assert not session("c", 59, 70, "North").can_follow(a)
    assert not session("d", 1440, 1500).can_follow(a)


def test_window_and_empty():
    a = session("a", 0, 60)
    assert candidates([a], BASE.date(), time(9), time(10)) == [a]
    assert candidates([a], BASE.date(), time(9), time(9, 59)) == []
    assert optimal([]) == greedy([]) == []


def test_greedy_counterexample():
    pair = [session("a", 0, 20), session("b", 30, 60)]
    long = session("c", 0, 60, score=5)
    assert greedy(pair + [long]) == pair
    assert optimal(pair + [long]) == [long]


def test_campus_sensitive_predecessor():
    # The earlier finish is too far away. A later local finish still works.
    a = session("a", 0, 30, "North", 4)
    b = session("b", 0, 40, "Central", 3)
    c = session("c", 50, 90, "Central", 5)
    assert optimal([c, a, b]) == [b, c]
    assert metrics(optimal([c, a, b], 10, 20)) == {
        "Events": 2, "Score": 9, "Campus switches": 1}


def feasible(plan, same, cross):
    return all((b.start_time - a.end_time).total_seconds() >=
               60 * (same if a.campus == b.campus else cross)
               for a, b in zip(plan, plan[1:]))


def test_optimal_matches_exhaustive_search():
    rng = Random(507)
    for _ in range(40):
        same, cross = rng.randrange(16), rng.randrange(41)
        events = []
        for i in range(8):
            start = rng.randrange(180)
            events.append(session(str(i), start, start + rng.randrange(1, 70),
                                  rng.choice(["North", "Central"]), rng.randint(1, 5)))
        plan = optimal(events, same, cross)
        assert feasible(plan, same, cross)
        assert set(plan) <= set(events) and len(set(plan)) == len(plan)
        ordered = sorted(events, key=lambda e: e.start_time)
        maximum = max(sum(e.score for e in subset) for k in range(9)
                      for subset in combinations(ordered, k) if feasible(subset, same, cross))
        assert sum(e.score for e in plan) == maximum


def test_hotspot_boundaries():
    a, b = session("a", 0, 20), session("b", 20, 40)
    assert not hotspots([a, b])
    assert hotspots([a, session("c", 10, 30)]) == [(BASE + timedelta(minutes=10), a.end_time, 2)]


def test_snapshot():
    rows = load_rows()
    assert len(rows) == 480
    assert sum(not r["has_end_time"] for r in rows) == 14
    assert all(assess(r)[0] is None for r in rows if not r["has_end_time"])
    assert search(rows, place="WEISER")
    assert not search(rows, keyword="no_such_event_507")


def test_occurrences_and_invalid_times(tmp_path):
    row = dict(load_rows()[0], id="x", time_start="10:00:00", time_end="09:00:00")
    path = tmp_path / "rows.json"
    path.write_text(json.dumps([row, row, dict(row, id="y"), dict(row, id="z", date_start="2026-12-15")]))
    assert len(load_rows(path)) == 2
    assert assess(row)[1] == "Invalid time order"
    assert assess(dict(row, time_start=""))[1] == "Invalid start"
