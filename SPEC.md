# CampusFlow — proposed design

## Purpose
Students will browse events, build a single-day schedule within one time window, and compare plans by event count, total preference score and campus changes.

## Data contract
[Happening @ Michigan](https://events.umich.edu/feeds), Student Life, University of Michigan, provides the event content for this noncommercial course project. Follow the [terms of use](https://events.umich.edu/terms). Preserve source text, attribute the feed in the interface, and keep all derived fields separate. The university does not endorse this project.

Use the bundled December 8–14, 2026 snapshot. Filter by local start date and deduplicate by occurrence ID. Preserve distinct sessions sharing a permalink. Display event title, type, time, building and location as provided. Only schedule same-day sessions with valid, explicit start and end times and a verified Central or North Campus mapping. Keep other sessions searchable. Use user-specified travel buffers and preference scores.

## Algorithm decision
For n eligible sessions, sort by end time in O(n log n). For each possible last event, consider all earlier compatible predecessors, including the campus buffer. Store the best total and predecessor, then trace back the best schedule. This takes O(n²) time and O(n) extra space, including O(n) reconstruction. Compare with a greedy scan that accepts the earliest finishing feasible event in O(n) after sorting. Greedy can miss the highest score. For small test cases, check the optimum by enumerating subsets.

## Falsification
The scoring guarantee fails if any feasible subset in a small test case has a higher total preference score than the returned schedule.
