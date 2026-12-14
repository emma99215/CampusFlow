"""Compare two policies on the same single-day candidate set."""
from collections import Counter


def candidates(events, day, start, end):
    """Require full containment, including equality at both window boundaries."""
    return [e for e in events if e.is_schedulable() and e.start_time.date() == day
            and start <= e.start_time.time() and e.end_time.time() <= end]


def ordered(events, same, cross):
    """Reject invalid inputs and break finish-time ties deterministically."""
    if min(same, cross) < 0:
        raise ValueError("Travel buffers must be nonnegative.")
    if any(not e.is_schedulable() for e in events) or len({e.start_time.date() for e in events}) > 1:
        raise ValueError("Expected eligible events from a single day.")
    return sorted(events, key=lambda e: (e.end_time, e.start_time, e.event_id))


def greedy(events, same=10, cross=30):
    """Take each feasible event in finish order. O(n log n) including sorting."""
    plan = []
    for event in ordered(events, same, cross):
        if not plan or event.can_follow(plan[-1], same, cross):
            plan.append(event)
    return plan


def optimal(events, same=10, cross=30):
    """Maximize score in O(n²) time and O(n) space. Keep first ties."""
    items = ordered(events, same, cross)
    if not items:
        return []
    # best[i] must end at i. Travel depends on the last campus visited.
    best = [e.score for e in items]
    parent = [None] * len(items)
    for i, event in enumerate(items):
        for j in range(i):
            if best[j] + event.score > best[i] and event.can_follow(items[j], same, cross):
                best[i] = best[j] + event.score
                parent[i] = j
    i = best.index(max(best))
    plan = []
    while i is not None:
        plan.append(items[i])
        i = parent[i]
    return plan[::-1]


def metrics(plan):
    """Summarize a chronological plan."""
    return {"Events": len(plan), "Score": sum(e.score for e in plan),
            "Campus switches": sum(a.campus != b.campus for a, b in zip(plan, plan[1:]))}


def hotspots(events):
    """Count concurrent events between boundaries using half-open intervals."""
    changes = Counter()
    for e in events:
        changes[e.start_time] += 1
        changes[e.end_time] -= 1
    times = sorted(changes)
    active = 0
    spans = []
    for a, b in zip(times, times[1:]):
        active += changes[a]
        if active >= 2:
            spans.append((a, b, active))
    return sorted(spans, key=lambda x: -x[2])
