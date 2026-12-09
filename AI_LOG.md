# AI use log

## December 8, 2026 — Topic selection and check-in
I asked Codex to compare project ideas and check whether the U-M event feed could support scheduling. I chose CampusFlow because it addresses a scheduling problem students face and has accessible event data. Codex drafted a proposal and wrote and ran the initial Python audit. The audit keeps separate occurrences of the same event because students can attend different sessions.

## December 8, 2026 — Scheduling design
I asked Codex to review the feed fields, usage terms, and algorithm options. The revised design compares dynamic programming with an earliest-finish greedy baseline. I prioritized a feasible schedule over registration predictions because the feed lacks consistent enrollment counts.

## December 8, 2026 — Repository preparation
I asked Codex to prepare the English repository and add the link to the proposal. The scope includes comparing event counts, scores, and campus switches. A conflict heatmap remains optional to keep the project manageable.


## December 9, 2026 — Event model and scheduling rules

I asked Codex to help document the Event class and review my scheduling logic. I kept validation for the occurrence ID, preference score (1–5), and time order. I corrected the Python syntax in is_schedulable() and checked for a missing end time before calling date() so incomplete events can stay searchable without entering the schedule.

I wrote can_follow() and asked Codex to review my use of timedelta. I kept configurable defaults of 10 minutes within a campus and 30 minutes between campuses as planning assumptions. I used >= because a gap exactly equal to the required travel time is sufficient. The review covered code snippets. Automated tests are still pending.
