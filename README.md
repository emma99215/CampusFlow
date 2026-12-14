# CampusFlow

A personalized campus event scheduler built with Python and Streamlit.

CampusFlow helps University of Michigan students discover campus events,
plan their free time, and prioritize activities based on their interests
while accounting for scheduling conflicts and travel time.

This project was developed for the SI 507 Capstone Project at the
University of Michigan.

## Features

### 1. Browse Events

- Search events by title, category, and location.
- Filter events based on available time.
- View scheduling eligibility and event details.
- Compare event availability across different dates.

### 2. Rate & Plan

- Assign preference scores from 1 to 5.
- Customize travel time within and across campuses.
- Generate a personalized schedule using dynamic programming.
- Identify why certain events were excluded from the schedule.

### 3. Compare Schedules

- Compare dynamic programming with an earliest-finish greedy algorithm.
- Evaluate preference scores, event counts, and campus switches.
- Explore scheduling conflicts through an interactive heatmap.

## Technologies

- Python
- Streamlit
- pytest
- JSON

## Installation

The application was developed and tested with Python 3.14.

### 1. Clone the repository

```bash
git clone https://github.com/emma99215/CampusFlow.git
cd CampusFlow
```

### 2. Create a virtual environment

macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Data

The dataset is included in the repository.

```text
umich_events_dec08-14.json
```

No additional downloads, API keys, or database configuration are required.

The dataset contains a snapshot of events from December 8–14, 2026,
retrieved from the official University of Michigan event feed.

To inspect the dataset and reproduce the initial data quality analysis,
run:

```bash
python checkin.py
```

### Dataset Summary

| Metric | Result |
|---|---:|
| Original feed records | 497 |
| Unique occurrences within the selected date range | 480 |
| Eligible events before user-defined time filtering | 206 |
| Events without building names | 179 |
| Events without explicit end times | 14 |

Events with incomplete scheduling information remain searchable.

## Running the Application

From the repository root, run:

```bash
python -m streamlit run app.py
```

The application should open automatically in your browser.

If it does not, open the local URL displayed in the terminal,
typically http://localhost:8501.

To stop the application, press Ctrl+C in the terminal.

## Example Usage

Try the following configuration to explore how preference scores
affect scheduling decisions.

| Setting | Value |
|---|---|
| Date | December 9, 2026 |
| Available from | 17:00 |
| Available until | 21:00 |
| Same-campus travel time | 20 minutes |
| Cross-campus travel time | 40 minutes |

1. Open **Browse events**, clear the search filters, and check
   **Show only schedulable sessions in my time window** to see 10 sessions.
2. Open **Rate & plan**.
3. Assign a score of 5 to Startup Career Series: VC Panel.
4. Keep all other preference scores at 1.
5. Open **Compare schedules** to compare both algorithms.

Expected results:

| Metric | Dynamic Programming | Greedy |
|---|---:|---:|
| Selected events | 1 | 2 |
| Total preference score | 5 | 2 |
| Campus switches | 0 | 0 |

The example demonstrates how a student may prefer attending one
highly valued event over attending multiple lower-rated events.

## Running Tests

Run the complete test suite:

```bash
python -m pytest -v
```

The test suite covers event validation, scheduling eligibility,
travel time constraints, data processing, algorithm correctness,
and Streamlit interface behavior.

To verify the optimality of the dynamic programming algorithm
against exhaustive search, run:

```bash
python -m pytest test_campusflow.py::test_optimal_matches_exhaustive_search -v
```

## Performance Benchmark

To compare the execution time and preference scores of both
scheduling algorithms, run:

```bash
python benchmark.py
```

The benchmark uses reproducible synthetic datasets containing
50, 200, and 1,000 events.

Each execution time is reported as the median of three runs.

Detailed benchmark results and algorithm complexity analysis
are available in [SPEC.md](SPEC.md).

## Project Structure

| File | Description |
|---|---|
| app.py | Streamlit user interface and visualizations |
| event.py | Event class and scheduling compatibility rules |
| catalog.py | Data loading, cleaning, filtering, and campus mapping |
| scheduler.py | Dynamic programming, greedy scheduling, and conflict analysis |
| benchmark.py | Algorithm performance evaluation |
| checkin.py | Initial data quality analysis |
| test_campusflow.py | Core functionality and algorithm tests |
| test_app.py | Streamlit interface tests |
| umich_events_dec08-14.json | Campus event dataset |
| requirements.txt | Python dependencies |
| SPEC.md | System specification and algorithm decisions |
| AI_LOG.md | Documentation of AI-assisted development |

## Limitations

- The application uses a fixed seven-day event snapshot.
- Automatic scheduling is limited to verified Central and North Campus locations.
- Travel times are configurable estimates.
- The application assumes full attendance at each selected event.
- Real-time transportation conditions, event cancellations, and
  registration availability are outside the current scope.

## Data Source and Attribution

Event information is provided by
[Happening @ Michigan](https://events.umich.edu/),
Student Life, University of Michigan.

- [Official Event Feed](https://events.umich.edu/feeds)
- [Original JSON Request](https://events.umich.edu/list/json?filter=all&range=2026-12-08to2026-12-14&v=2&max-results=2000)
- [Terms of Use](https://events.umich.edu/terms)

This is an independent, noncommercial academic project.
The University of Michigan does not endorse this application.
