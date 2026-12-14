# CampusFlow — System Specification

## 1. System Claims

### Purpose

CampusFlow helps University of Michigan students discover campus
events and build a personalized daily schedule based on their
availability, interests, and travel time.

Students often face multiple overlapping events and limited free
time. CampusFlow addresses this problem by finding a feasible
schedule that maximizes the total preference score while accounting
for travel between campuses.

### Inputs

- A snapshot of University of Michigan campus events from
  December 8–14, 2026.
- A selected date and available time window.
- Optional filters for event title, event type, and location.
- A preference score from 1 to 5 for each eligible event.
- User-defined travel buffers within and across campuses.

### Outputs

The Streamlit application provides three ways to explore the data.

1. **Browse Events**
   - Search and filter campus events.
   - View event details and scheduling eligibility.
   - Compare the number of eligible events across different dates.

2. **Rate & Plan**
   - Assign preference scores to eligible events.
   - Generate a personalized schedule using dynamic programming.
   - Identify conflicts between selected and excluded events.

3. **Compare Schedules**
   - Compare dynamic programming and greedy schedules.
   - Evaluate total preference scores, event counts, and campus switches.
   - Each heatmap cell shows the peak number of simultaneous eligible
  sessions during a 30-minute interval or the remaining part of the
  window. Counts exclude travel time and do not measure attendance.

### System Guarantees and Limitations

The recommended schedule must satisfy the following conditions.

- Every selected event falls entirely within the user's available
  time window.
- Selected events do not overlap.
- Consecutive events satisfy the specified travel buffer.
- The total preference score is maximized among all feasible
  schedules.

The system assumes that students attend each selected event in full.
It does not account for real-time transportation delays, event
cancellations, registration availability, or actual walking distances.

## 2. Data Contract

### Data Source

The primary data source is
[Happening @ Michigan](https://events.umich.edu/feeds),
provided by Student Life at the University of Michigan.

The project uses a saved JSON snapshot retrieved on December 8,
2026, covering events starting between December 8 and December 14,
2026.

- Data file: `umich_events_dec08-14.json`
- Format: JSON
- Time zone: America/Detroit
- Source: [Original JSON feed](https://events.umich.edu/list/json?filter=all&range=2026-12-08to2026-12-14&v=2&max-results=2000)

The saved snapshot allows the application and tests to run
consistently without relying on a live API connection.

### Fields

| Field | Description |
|---|---|
| id | Unique event occurrence identifier |
| event_title | Original event title |
| event_type | Event category |
| date_start | Event start date |
| date_end | Event end date |
| time_start | Event start time |
| time_end | Event end time |
| has_end_time | Indicates whether an explicit end time exists |
| building_name | Building associated with the event |
| location_name | Additional location information |
| permalink | Link to the original event page |

### Data Cleaning and Transformation

1. Filter records by their local start date.
2. Remove duplicate occurrence IDs while keeping the last record
   for each ID.
3. Preserve separate occurrences that share the same event URL.
4. Convert valid date and time strings into Python datetime objects.
5. Assign campus labels using a manually reviewed building-to-campus
   mapping.
6. Separate searchable events from events eligible for automatic
   scheduling.

### Data Quality

The initial data inspection produced the following results.

| Metric | Result |
|---|---:|
| Original feed records | 497 |
| Unique occurrences within the selected date range | 480 |
| Duplicate occurrence IDs within the date range | 0 |
| Event URLs with multiple distinct occurrences | 50 |
| Missing building names | 179 (37.3%) |
| Missing both building and location information | 23 (4.8%) |
| Missing explicit end times | 14 (2.9%) |

These categories may overlap.

Events with incomplete scheduling information remain searchable
so that users can still discover them and access their original
event pages.

### Scheduling Eligibility

An event is eligible for automatic scheduling only when it meets
all of the following conditions.

- It has a valid start time and an explicit end time.
- Its end time is later than its start time.
- It starts and ends on the same calendar day.
- Its building is mapped to Central Campus or North Campus.
- It fits entirely within the user's selected time window.

### Assumptions

- Event dates follow the YYYY-MM-DD format.
- Event times follow the HH:MM:SS format.
- Each occurrence ID identifies one event session.
- Event times are interpreted in Ann Arbor local time.
- Building names are matched against a manually reviewed mapping.
- Events with unconfirmed campus locations are excluded from
  automatic scheduling.
- Preference scores are integers from 1 to 5, with a default of 1.
- Travel buffers are nonnegative and configurable by the user.

The default travel buffers are 10 minutes within the same campus
and 30 minutes between campuses. These values are planning
assumptions rather than measured travel times.

### Data Attribution

Event content is provided by Student Life at the University of
Michigan through Happening @ Michigan.

Original event content is preserved, and derived information such
as campus labels, preference scores, and scheduling recommendations
is maintained separately.

This is an independent, noncommercial academic project and is not
endorsed by the University of Michigan.

[Terms of Use](https://events.umich.edu/terms)

## 3. Data Structure and Algorithm Decision

### Problem Definition

The scheduling problem is a variation of weighted interval
scheduling with additional travel time constraints.

Each event has a start time, an end time, a campus location,
and a preference score.

The objective is to select a feasible sequence of events that
maximizes the sum of preference scores.

### Data Structures

- **Event objects** represent individual event occurrences and
  provide methods for checking scheduling eligibility and
  compatibility.
- **Dictionaries** support occurrence deduplication and preference
  score storage.
- **Sets** support building-to-campus membership checks.
- **Lists** store candidate events, optimal scores, predecessor
  indices, and reconstructed schedules.

### Chosen Algorithm — Dynamic Programming

I chose dynamic programming because selecting an event affects
which future events remain available.

The algorithm works as follows.

1. Sort eligible events by their end times.
2. Initialize the best score for each event using its individual
   preference score.
3. For each event, examine all earlier events that can precede it
   under the travel time constraints.
4. Update the best achievable score ending at the current event.
5. Store the predecessor index whenever a better score is found.
6. Trace back through the predecessor indices to reconstruct the
   optimal schedule.

Let `best[i]` represent the maximum total preference score of a
feasible schedule ending at event `i`.

The recurrence is:

    best[i] = score[i] + max(0, best[j] for all compatible j < i)

An earlier event `j` is compatible with event `i` when:

    end[j] + travel_buffer(j, i) <= start[i]

The travel buffer depends on whether the two events occur on
the same campus.

If no compatible predecessor exists, the best schedule ending
at event `i` contains only that event.

The final result is the schedule ending at the event with the
highest value in `best`. An empty candidate list returns an
empty schedule.

### Correctness Rationale

Every feasible schedule ending at event `i` either contains
only event `i` or extends a feasible schedule ending at a
compatible predecessor.

Because travel time depends on the campuses of consecutive
events, the algorithm keeps a separate best score for each
possible last event.

Examining every compatible predecessor ensures that the
algorithm considers the best feasible way to reach each event.

Selecting the highest final score and tracing its predecessors
therefore produces a schedule with the maximum total preference
score under the stated assumptions.

### Alternative Algorithm — Earliest-Finish Greedy

The greedy algorithm sorts events by end time and repeatedly
selects the earliest-finishing event that is compatible with
the previously selected event.

This approach is computationally efficient and provides a useful
baseline. However, it ignores preference scores when selecting
events and may exclude a more valuable combination.

### Example Comparison

Consider the following user settings.

- Date: December 9, 2026
- Available time: 17:00–21:00
- Same-campus travel buffer: 20 minutes
- Cross-campus travel buffer: 40 minutes

The user assigns the following preference scores.

| Event | Score |
|---|---:|
| After Hours Study Session | 3 |
| Beating the Winter Blues at South Quad | 2 |
| Afro-Cuban Drumming End-of-Term Performance | 4 |
| Exhibition: 3D Tech Art & Animation Showcase | 2 |
| Finals Study Tables at East Quad | 2 |
| All other eligible events | 1 |

The application produces the following results.

| Metric | Dynamic Programming | Greedy |
|---|---:|---:|
| Number of events | 2 | 2 |
| Total preference score | 6 | 3 |
| Campus switches | 0 | 0 |

Both algorithms select Beating the Winter Blues at South Quad.

The greedy algorithm then selects the Pre-Concert Lecture because
it finishes earlier. Dynamic programming selects the Afro-Cuban
Drumming performance because it provides a higher preference score.

In this example, dynamic programming doubles the total preference
score while maintaining the same number of events and campus
switches.

### Time and Space Complexity

Let `n` be the number of eligible candidate events after filtering.

| Operation | Dynamic Programming | Greedy |
|---|---:|---:|
| Sorting events | O(n log n) | O(n log n) |
| Single compatibility check | O(1) | O(1) |
| Schedule selection | O(n²) | O(n) |
| Schedule reconstruction | O(n) | Included in selection |
| Calculating schedule metrics | O(n) | O(n) |
| Overall time complexity | O(n²) | O(n log n) |
| Auxiliary space including sorted lists | O(n) | O(n) |

Dynamic programming requires additional computation because
each event may need to be compared with every earlier event.

The greedy algorithm performs a single scan after sorting.

### Performance Evaluation

I evaluated both algorithms using reproducible synthetic datasets
containing 50, 200, and 1,000 events.

The benchmark uses a fixed random seed of 507. Each reported
execution time is the median of three runs on my local computer.

| Events | Greedy (ms) | DP (ms) | Greedy Score | DP Score |
|---:|---:|---:|---:|---:|
| 50 | 0.041 | 0.307 | 27 | 33 |
| 200 | 0.157 | 3.090 | 50 | 61 |
| 1,000 | 0.847 | 36.887 | 67 | 83 |

The greedy algorithm was faster at every tested input size.
Dynamic programming achieved a higher total preference score
in all three benchmark datasets.

Even with 1,000 candidate events, dynamic programming completed
in approximately 37 milliseconds on my computer.

Given the size of the actual campus event dataset, this
performance trade-off is reasonable for an interactive
scheduling application.

The benchmark measures scheduling computation only.
Actual execution times may vary across machines.

Synthetic events are used exclusively for performance testing.
User recommendations are generated from the real campus
event dataset.

### Correctness Evaluation

The pytest suite includes tests for invalid event data,
travel time boundaries, empty schedules, overlapping events,
and preference optimization.

To verify optimality independently, I compare the dynamic
programming result against an exhaustive search over all
possible subsets of small event datasets.

The exhaustive search evaluates 40 reproducible test cases,
each containing eight events.

It checks whether the returned schedule is feasible and
whether its total preference score equals the highest score
among all feasible subsets.

This test can detect an implementation that returns a feasible
schedule with a suboptimal preference score.

## 4. Falsification Line

If any feasible subset of events in the exhaustive-search test
has a higher total preference score than the schedule returned
by dynamic programming, CampusFlow fails its optimality claim.
