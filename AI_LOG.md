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

## December 9, 2026 — Implementation and tests

I asked Codex to generate a working Python version for me to
review. It built on my Event class, fixed the indentation of
can_follow(), and drafted the data loader, scheduling algorithms,
Streamlit interface, benchmark, and pytest tests.

I kept the one-week snapshot because it provided enough choices
for a single-day planner. I reviewed the Central and North Campus
building assignments. I kept unmapped sessions searchable so
students could still find their official listings.

I ran the initial 14 tests and benchmarked both algorithms on
50, 200, and 1,000 synthetic events. I kept the exhaustive check
on small cases because a feasible schedule can still have a
lower score than another feasible schedule.

## December 9, 2026 — Comparing schedules

I asked Codex to check my December 9 evening example with
20 minutes for travel within a campus and 40 minutes across
campuses.

I used these values for the example and kept the original
defaults configurable.

With the VC Panel rated 5 and all other sessions rated 1,
dynamic programming selected one session worth 5 points.
Greedy selected two worth 2.

I asked for direct numeric ratings and clearly labeled schedules
because the original comparison showed only the greedy itinerary
beneath the summary. Codex implemented those changes.

## December 14, 2026 — Browsing and conflict analysis

I asked Codex to finish the browse filters and replace the
overlap bar chart with a weekly heatmap.

I kept the separate counts for search matches and schedulable
sessions because students can discover more activities than
they can fit into a plan.

I kept exact overlap intervals alongside the half-hour peaks
so readers can see when a conflict actually starts and ends.

I ran all 15 tests and tried my own ratings in Streamlit.
I asked why both algorithms selected two events.

The time window and travel buffers limited attendance to two,
but my recommended schedule scored 6 compared with 3 for greedy.

I changed the recommendation heading to spell out Dynamic
Programming for clarity.

## December 14, 2026 — Documentation and file review

I asked Codex to draft SPEC.md and README.md using the course
requirements and my test results.

I kept the two different examples because one shows a trade-off
in event count and the other shows a score gain with the same
number of events.

I also asked Codex to review the Python files, dependencies,
and data, and to draft this log from our previous work.

The review identified a nested project folder that would prevent
the documented commands from working at the repository root.

## December 14, 2026 — Final verification and video preparation

I asked Codex to verify the final GitHub repository by cloning
it into a fresh environment and following the installation
instructions in README.md.

The clean-clone test confirmed that the dependencies installed
successfully, the dataset loaded correctly, all 15 tests passed,
and the Streamlit application started successfully.

I also asked Codex to explain the dynamic programming and greedy
algorithms, including the role of the best and parent lists,
backtracking, time complexity, and exhaustive-search testing.

Codex helped me draft and revise the video narration. I adjusted
the script length after practicing the demonstration to fit the
required time limit. I kept the scheduling example and algorithm
comparison because they clearly demonstrate how user preferences
affect the recommended schedule.
