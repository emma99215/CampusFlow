"""Run with python3 -m streamlit run app.py."""
from collections import Counter
from datetime import date, datetime, time, timedelta

import streamlit as st

from catalog import assess, load_rows, search
from scheduler import candidates, greedy, hotspots, metrics, optimal

def draw_heatmap(by_day, start, end, selected):
    """Show the peak concurrent count per half hour, including partial bins."""
    peaks = {}
    for day, sessions in by_day.items():
        # Only start times can increase concurrency. Include the left boundary
        # to count sessions that began in an earlier bin.
        cursor = datetime.combine(date.fromisoformat(day), start)
        limit = datetime.combine(cursor.date(), end)
        while cursor < limit:
            stop = min(cursor + timedelta(minutes=30), limit)
            times = [cursor] + [e.start_time for e in sessions if cursor < e.start_time < stop]
            peak = max(sum(e.start_time <= t < e.end_time for e in sessions) for t in times)
            interval = f"{cursor:%H:%M}–{stop:%H:%M}"
            peaks.setdefault(interval, {})[day] = peak
            cursor = stop

    colors = ["#eef2f6", "#d6e9fb", "#93c5fd", "#4387cf", "#23549b", "#122e60"]
    headings = "".join(f'<th scope="col">{"● " if d == selected else ""}{d[5:]}</th>'
                       for d in by_day)
    body = []
    for interval, values in peaks.items():
        cells = []
        for count in values.values():
            bg = colors[min(count, 5)]
            fg = "#102239" if count < 4 else "white"
            cells.append(f'<td style="background:{bg};color:{fg};text-align:center">{count}</td>')
        body.append(f'<tr><th scope="row">{interval}</th>{"".join(cells)}</tr>')
    st.html('<div style="max-height:430px;overflow:auto"><table style="width:100%;min-width:580px;'
            'border-spacing:3px;border-collapse:separate;font-size:14px">'
            '<thead style="position:sticky;top:0;background:#162d47;color:white">'
            f'<tr><th>Time</th>{headings}</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


st.set_page_config(page_title="CampusFlow", layout="wide")
st.title("CampusFlow")
st.caption("Happening @ Michigan · Student Life, University of Michigan · December 8–14, 2026 "
           "· Ann Arbor local time · Independent noncommercial project, not endorsed by U-M.")
rows = load_rows()
days = sorted({r["date_start"] for r in rows})
with st.sidebar:
    st.header("Find your free block")
    day = st.selectbox("Date", days, index=1)
    start = st.time_input("Available from", time(8))
    end = st.time_input("Available until", time(23))
    same = st.number_input("Same campus (minutes)", 0, 120, 10)
    cross = st.number_input("Across campuses (minutes)", 0, 180, 30)
    st.caption("Travel times are planning assumptions. Check the actual route before leaving.")
    st.link_button("Official event calendar", "https://events.umich.edu/")

browse, plan, insights = st.tabs(["1 · Browse events", "2 · Rate & plan", "3 · Compare schedules"])
today = [r for r in rows if r["date_start"] == day]
with browse:
    st.subheader("Explore the day")
    st.caption("Filters apply to all tabs. Search includes events that cannot be scheduled.")
    a, b, c = st.columns(3)
    keyword = a.text_input("Title contains")
    category = b.selectbox("Event type", [""] + sorted({r["event_type"] for r in rows}),
                           format_func=lambda x: x or "All types")
    place = c.text_input("Building or location contains")
    matches = search(today, keyword, category, place)
    assessed = [(r, *assess(r)) for r in matches]
    events = [e for _, e, _ in assessed if e]
    pool = candidates(events, date.fromisoformat(day), start, end)
    eligible = {e.event_id for e in pool}
    total, found, fits = st.columns(3)
    total.metric("Sessions today", len(today))
    found.metric("Search matches", len(matches))
    fits.metric("Schedulable in your window", len(pool))
    only_fit = st.checkbox("Show only schedulable sessions in my time window",
                           help="This changes the browse table only. Plans already use these sessions.")
    details = []
    for row, event, reason in assessed:
        inside = row["id"] in eligible
        if only_fit and not inside:
            continue
        finish = (row["time_end"] or "")[:5] if row["has_end_time"] in (1, "1") else ""
        if finish and row["date_end"] and row["date_end"] != day:
            finish += f" ({row['date_end'][5:]})"
        status = event.campus if inside else ("Outside window" if event else reason)
        details.append({"Title": row["event_title"], "Start": (row["time_start"] or "")[:5],
                        "End": finish or "Unknown", "Planning": status, "Source": row["permalink"],
                        "Type": row["event_type"], "Building": row["building_name"],
                        "Location": row["location_name"]})
    if details:
        st.caption("Select a row to read the full title and location. End dates appear only when different.")
        selection = st.dataframe(details, hide_index=True, on_select="rerun",
                                 selection_mode="single-row", column_config={
            "Title": st.column_config.TextColumn(width="large"),
            "Source": st.column_config.LinkColumn("Source", display_text="Details")})
        if selection.selection.rows:
            item = details[selection.selection.rows[0]]
            st.text(item["Title"])
            st.text(" · ".join(x for x in (item["Type"], item["Building"], item["Location"]) if x))
    elif matches:
        st.info("No sessions fit. Uncheck the box to see all search matches.")
    else:
        st.info("Clear a filter or try another date.")
    if matches:
        with st.expander("Scheduling eligibility before applying your time window"):
            reasons = Counter(reason for _, _, reason in assessed)
            st.table([{"First matching status": k, "Sessions": v} for k, v in reasons.items()])

if start >= end:
    st.warning("Choose an end time later than the start time on the same day.")
    st.stop()
week = [assess(r)[0] for r in search(rows, keyword, category, place)]
week = [e for e in week if e is not None]
with browse:
    st.subheader("Which day has the most options?")
    st.caption("Full sessions that fit the same time window and search filters on each date.")
    by_day = {d: candidates(week, date.fromisoformat(d), start, end) for d in days}
    counts = {d: len(items) for d, items in by_day.items()}
    st.bar_chart([{"Date": d, "Options": count} for d, count in counts.items()],
                 x="Date", y="Options")
    if max(counts.values()) > counts[day]:
        other = max(counts, key=counts.get)
        st.info(f"{counts[day]} fit on {day}. Try {other} for {counts[other]} options.")
if not pool:
    for tab in (plan, insights):
        tab.info("No eligible sessions fit. Widen your time window or clear the search filters.")
    with insights:
        draw_heatmap(by_day, start, end, day)
    st.stop()


def label(e):
    """Distinguish individual sessions, including repeated titles."""
    return f"{e.start_time:%H:%M}–{e.end_time:%H:%M} · {e.campus} · {e.title}"


def show_plan(items):
    """Show the selected order with links to the unmodified source."""
    st.dataframe([{"Start": f"{e.start_time:%H:%M}", "End": f"{e.end_time:%H:%M}",
                   "Event": e.title, "Score": e.score, "Campus": e.campus,
                   "Building": e.building, "Source": e.url} for e in items],
                 hide_index=True, column_config={"Source": st.column_config.LinkColumn(
                     "Source", display_text="Details")})


with plan:
    st.subheader("Rate your options")
    st.write(f"{len(pool)} sessions fit. Type a score from 1 (low) to 5 (high) and press Enter. Both plans update automatically.")
    scores = st.session_state.setdefault("ratings", {})
    if st.button("Reset visible scores to 1"):
        for e in pool:
            scores[e.event_id] = 1
            st.session_state["rating_" + e.event_id] = 1
    with st.container(height=390):
        for e in pool:
            key = "rating_" + e.event_id
            if key not in st.session_state:
                st.session_state[key] = scores.get(e.event_id, 1)
            score, title, location = st.columns([1.4, 4, 2], vertical_alignment="center")
            e.score = score.number_input("Score for " + label(e), 1, 5, step=1,
                                         key=key, label_visibility="collapsed")
            scores[e.event_id] = e.score
            title.text(e.title)
            location.caption(f"{e.start_time:%H:%M}–{e.end_time:%H:%M} · {e.campus}")
    best = optimal(pool, same, cross)
    baseline = greedy(pool, same, cross)
    st.subheader("Your recommended schedule")
    st.write(f"{len(best)} selected · {metrics(best)['Score']} preference points")
    st.caption("Open Compare schedules to see how your ratings changed the plan.")
    show_plan(best)
    with st.expander("Which sessions did the plan leave out?"):
        for e in pool:
            if e not in best:
                blockers = [p.title for p in best if not (
                    e.can_follow(p, same, cross) or p.can_follow(e, same, cross))]
                st.text(label(e))
                st.write("Time or travel conflict with " + " / ".join(blockers)
                         if blockers else "Not in the selected combination.")

with insights:
    st.subheader("Compare schedules")
    st.caption(f"{day} · {start:%H:%M}–{end:%H:%M} · {same} min within campus · {cross} min across campuses")
    delta = metrics(best)["Score"] - metrics(baseline)["Score"]
    difference = len(best) - len(baseline)
    if best == baseline:
        st.info("Both methods chose the same sessions. Try increasing a rating in Rate & plan.")
    else:
        st.info(f"Compared with earliest finish, your recommended plan changes the score by {delta:+d} "
                f"and the event count by {difference:+d}.")
    for name, explanation, items in [
        ("Your recommended schedule (Dynamic Programming)", "Maximizes your total preference score.", best),
        ("Earliest finish (Greedy)", "Takes the next feasible event that finishes first, regardless of rating.", baseline),
    ]:
        with st.container(border=True):
            st.markdown(f"#### {name}")
            stats = metrics(items)
            st.write(f"{stats['Events']} selected · {stats['Score']} points · Campus switches: {stats['Campus switches']}")
            st.caption(explanation)
            show_plan(items)

with insights:
    st.subheader("Conflict hotspots")
    st.caption("Each cell shows the peak number of simultaneous sessions in that interval. "
               "Darker blue means more overlap. Counts of 5 or more share the darkest shade. "
               "The dot marks your selected date. Travel and attendance are excluded.")
    draw_heatmap(by_day, start, end, day)
    spans = hotspots(pool)
    if spans:
        a, b, peak = spans[0]
        st.write(f"First peak on {day} · {a:%H:%M}–{b:%H:%M} · {peak} simultaneous sessions")
        with st.expander("Exact overlap intervals for the selected day"):
            st.table([{"Interval": f"{a:%H:%M}–{b:%H:%M}", "Sessions": n}
                      for a, b, n in sorted(spans)])
    else:
        st.info("No sessions overlap on the selected day.")
