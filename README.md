# CampusFlow

This folder contains the proposal check-in. Run from the repository root with Python 3:

```sh
python3 checkin.py
```

The bundled JSON is a field subset of the [official U-M event feed](https://events.umich.edu/feeds), retrieved December 8, 2026. The [source request](https://events.umich.edu/list/json?filter=all&range=2026-12-08to2026-12-14&v=2&max-results=2000) covers December 8–14, with some additional occurrences returned by the feed and excluded by the script. Occurrence IDs identify individual sessions, while several distinct occurrences can share an event URL. Building-name blanks and location-text blanks are separate checks. The proposed Streamlit app and schedule optimizer are future work.

## Event data and attribution

Event content comes from [Happening @ Michigan](https://events.umich.edu/), Student Life, University of Michigan. This independent, noncommercial course project uses the [feed terms](https://events.umich.edu/terms). Keep event content unchanged and show derived scores and recommendations separately. The project is independent of the university and carries no institutional endorsement.
