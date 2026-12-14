"""Measure both policies on reproducible synthetic single-day workloads."""
from datetime import datetime, timedelta
from random import Random
from statistics import median
from timeit import repeat

from event import Event
from scheduler import greedy, metrics, optimal


def sample(size):
    """Generate overlapping sessions for timing only, never for recommendations."""
    rng = Random(507)
    base = datetime(2026, 12, 9, 8)
    events = []
    for i in range(size):
        start = base + timedelta(minutes=rng.randrange(720))
        events.append(Event(str(i), "Benchmark", "Synthetic", start,
                            start + timedelta(minutes=rng.randint(15, 90)), "",
                            rng.choice(["Central", "North"]), "", rng.randint(1, 5)))
    return events


if __name__ == "__main__":
    print("Sessions | Method | Median of 3 runs (ms) | Score")
    for size in (50, 200, 1000):
        events = sample(size)
        for method in (greedy, optimal):
            elapsed = median(repeat(lambda: method(events), number=1, repeat=3))
            print(f"{size} | {method.__name__} | {elapsed * 1000:.3f} | {metrics(method(events))['Score']}")
