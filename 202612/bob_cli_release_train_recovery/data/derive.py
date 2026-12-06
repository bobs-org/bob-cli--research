#!/usr/bin/env python3
"""Derive the report's tables from the committed raw exports in ``data/raw/``.

Stdlib only; makes no network calls. Writes ``data/derived/*.csv`` plus
``data/derived/stats.json`` (every number the report quotes). Run it after
``collect.py`` and before ``charts.py``:

    python3 data/derive.py
"""

from __future__ import annotations

import bisect
import collections
import csv
import datetime as dt
import json
import statistics
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
OUT = HERE / "derived"
NY = ZoneInfo("America/New_York")
UTC = dt.timezone.utc
CUTOFF = dt.datetime(2026, 12, 6, 18, 0, tzinfo=UTC)  # matches collect.py
V060 = dt.datetime(2026, 11, 22, 18, 18, 25, tzinfo=UTC)  # bob-obsidian-v0.6.0 published
CRON_SLOTS = ((8, 17), (10, 47))  # release.yml schedule, unchanged since 2026-10-21
SHIPPING_RUN = 47672725238
# workflow_dispatch runs started with dry_run=true (bead bob-cli-us.1 notes #1 and #5).
# The run list API does not expose dispatch inputs, so these are named here.
DRY_RUNS = {47646226134, 47666049423}
JOB_LETTER = {"lint": "L", "test (ubuntu-latest)": "U", "test (macos-latest)": "M",
              "package": "P"}


def ts(value: str) -> dt.datetime:
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def ny_date(moment: dt.datetime) -> dt.date:
    return moment.astimezone(NY).date()


def minutes(delta: dt.timedelta) -> float:
    return round(delta.total_seconds() / 60, 2)


def load_json(name: str):
    return json.loads((RAW / name).read_text())


def write_csv(name: str, header: list[str], rows: list[list]) -> None:
    OUT.mkdir(exist_ok=True)
    with (OUT / name).open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(header)
        writer.writerows(rows)


def short_job(name: str) -> str:
    return name.removeprefix("ci / ")


def classify(run: dict, jobs: list[dict], releases: list[dict]) -> tuple[str, str, str]:
    """Return (outcome, letters, detail) for one release.yml run."""
    by_name = {j["name"]: j for j in jobs}
    start, end = ts(run["createdAt"]), ts(run["updatedAt"])
    for rel in releases:
        published = ts(rel["publishedAt"])
        if start <= published <= end and by_name.get("release", {}).get("conclusion") == "success":
            return "shipped", "", rel["tagName"]
    ci = [j for j in jobs if j["name"].startswith("ci / ")]
    red = [j for j in ci if j["conclusion"] == "failure" and j["steps"]]
    if red:
        letters = "".join(JOB_LETTER[short_job(j["name"])] for j in
                          sorted(red, key=lambda j: "LUMP".index(JOB_LETTER[short_job(j["name"])])))
        steps = sorted({s["name"] for j in red for s in j["steps"] if s["conclusion"] == "failure"})
        return "ci_red", letters, "; ".join(steps)
    no_runner = [j for j in ci if j["conclusion"] in ("failure", "cancelled") and not j["steps"]]
    if no_runner:
        letters = "".join(JOB_LETTER[short_job(j["name"])] for j in no_runner)
        notes = {a["message"] for j in no_runner for a in j.get("annotations", [])
                 if a["annotation_level"] == "failure"}
        return "no_runner", letters, "; ".join(sorted(notes))
    timed_out = [j for j in ci if j["conclusion"] == "cancelled"]
    if timed_out:
        letters = "".join(JOB_LETTER[short_job(j["name"])] for j in timed_out)
        return "timed_out", letters, "job deadline exceeded mid-step"
    release = by_name.get("release")
    if release and release["conclusion"] == "failure":
        return "push_rejected", "", "Bump version and changelog: non-fast-forward"
    if ci and all(j["conclusion"] == "success" for j in ci):
        if run["databaseId"] in DRY_RUNS:
            return "dry_run_green", "", "dry run: guard GO, preview only"
        return "other", "", "CI green, release did not run"
    if not ci:
        return "guard_skip", "", "guard: already released today"
    return "other", "", run["conclusion"]


def gate_minutes(jobs: list[dict]) -> float | None:
    ci = [j for j in jobs if j["name"].startswith("ci / ")]
    if len(ci) != 4 or any(not j["steps"] or j["conclusion"] != "success" for j in ci):
        return None
    return minutes(max(ts(j["completedAt"]) for j in ci) - min(ts(j["startedAt"]) for j in ci))


def match_slots(created: list[dt.datetime]) -> list[dt.datetime]:
    """Match scheduled runs to cron slots in order with the least total delay.

    GitHub does not record which cron entry fired a run. Runs fire in slot order and a
    slot fires at most once, so this is a monotone matching; minimizing total delay
    makes every delay a lower bound.
    """
    first = (created[0] - dt.timedelta(days=2)).date()
    last = created[-1].date()
    slots = []
    day = first
    while day <= last:
        for hour, minute in CRON_SLOTS:
            slots.append(dt.datetime(day.year, day.month, day.day, hour, minute, tzinfo=UTC))
        day += dt.timedelta(days=1)
    n, m = len(created), len(slots)
    inf = float("inf")
    # best[i][j]: least total delay matching runs[:i] to slots[:j].
    best = [[inf] * (m + 1) for _ in range(n + 1)]
    take = [[False] * (m + 1) for _ in range(n + 1)]
    for j in range(m + 1):
        best[0][j] = 0.0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            best[i][j] = best[i][j - 1]
            if slots[j - 1] <= created[i - 1] and best[i - 1][j - 1] < inf:
                cost = best[i - 1][j - 1] + (created[i - 1] - slots[j - 1]).total_seconds()
                if cost < best[i][j]:
                    best[i][j], take[i][j] = cost, True
    matched: list[dt.datetime] = [slots[0]] * n
    i, j = n, m
    while i > 0:
        if take[i][j]:
            matched[i - 1] = slots[j - 1]
            i, j = i - 1, j - 1
        else:
            j -= 1
    return matched


def test_group(node: str) -> str:
    parts = node.split("::")
    if "tests" in parts:
        parts = parts[: parts.index("tests")]
    else:
        parts = parts[:-1]
    if parts:
        return "::".join(parts[-2:])
    return node.split("_")[0] + "_*"


def node_group(kind: str, node: str) -> str | None:
    if kind == "test":
        return test_group(node)
    return {
        "clippy": "clippy (any gated lint)",
        "rustc-lint": "rustc deny lint",
        "rustc": "rustc build error",
        "rustfmt": "rustfmt",
        "script-test": "script tests (Python)",
        "push": "bump push rejected",
        "infra": "network or runner loss",
    }.get(kind)


def job_os(name: str) -> str:
    job = short_job(name)
    return ("macOS" if "macos" in job else "lint" if job == "lint"
            else "Ubuntu" if "ubuntu" in job else job)


def infra_group(job: dict) -> str | None:
    """Name a job that failed without a code cause: no runner, or the deadline hit."""
    if job["conclusion"] not in ("failure", "cancelled"):
        return None
    if not job["steps"]:
        messages = " ".join(a["message"] for a in job.get("annotations", []))
        if "not acquired" in messages:
            return "runner never acquired"
        if "maximum execution time" in messages:
            return "runner never acquired"  # queued past the deadline without a runner
        return None
    if job["conclusion"] == "cancelled":
        ran = ts(job["completedAt"]) - ts(job["startedAt"])
        if ran >= dt.timedelta(minutes=44):  # the 45-minute job deadline of that era
            return "job timed out"
    return None


def main() -> int:
    releases = load_json("releases.json")
    release_runs = load_json("release_runs.json")
    release_jobs = load_json("release_run_jobs.json")
    push_runs = load_json("master_push_ci_runs.json")
    push_times = sorted(ts(r["createdAt"]) for r in push_runs)
    stats: dict = {"cutoff": CUTOFF.isoformat()}

    # 1. Ledger of every release.yml run.
    ledger = []
    per_day: collections.Counter = collections.Counter()
    for run in release_runs:
        jobs = release_jobs[str(run["databaseId"])]
        outcome, letters, detail = classify(run, jobs, releases)
        created = ts(run["createdAt"])
        day = ny_date(created)
        per_day[day] += 1
        plan = next(j for j in jobs if j["name"] == "plan")
        plan_start = ts(plan["startedAt"])
        nxt = bisect.bisect_right(push_times, plan_start)
        quiet = minutes(push_times[nxt] - plan_start) if nxt < len(push_times) else ""
        ledger.append([
            run["databaseId"], f"https://github.com/bobs-org/bob-cli/actions/runs/{run['databaseId']}",
            run["event"], run["createdAt"], day.isoformat(), per_day[day], outcome, letters,
            detail, run["databaseId"] in DRY_RUNS, gate_minutes(jobs) or "", quiet,
            run["headSha"][:9],
        ])
    write_csv("release_ledger.csv",
              ["run_id", "url", "event", "created_at", "ny_date", "order_in_day", "outcome",
               "jobs", "detail", "dry_run", "gate_minutes", "quiet_minutes_after_plan", "sha"],
              ledger)
    outcomes = collections.Counter(row[6] for row in ledger)
    since_v060 = [row for row in ledger if ts(row[3]) > V060]
    stats["ledger"] = {
        "runs": len(ledger),
        "outcomes": dict(outcomes),
        "since_v060_scheduled": sum(1 for r in since_v060 if r[2] == "schedule"),
        "since_v060_outcomes": dict(collections.Counter(r[6] for r in since_v060)),
        "ci_red_jobs": dict(collections.Counter(
            letter for r in ledger if r[6] == "ci_red" for letter in r[7])),
    }

    # 2. Gate durations and race odds.
    gates = [[r[0], r[3], r[6], r[10]] for r in ledger if r[10] != ""]
    write_csv("gate_durations.csv", ["run_id", "created_at", "outcome", "gate_minutes"], gates)
    gate_values = [float(g[3]) for g in gates]
    rejected = [r for r in ledger if r[6] == "push_rejected"]
    stats["gate"] = {
        "green_gates": len(gate_values),
        "min_minutes": min(gate_values), "max_minutes": max(gate_values),
        "december_minutes": [float(g[3]) for g in gates if g[1] >= "2026-12-01"],
        "rejected_gate_minutes": [float(r[10]) for r in rejected],
        "rejected_quiet_minutes": [float(r[11]) for r in rejected],
    }
    def quiet_odds(start: dt.datetime, end: dt.datetime) -> tuple[list[float], dict]:
        """P(no push within w minutes of a uniformly random moment in [start, end))."""
        inside = [t for t in push_times if start <= t < end]
        edges = [start, *inside, end]
        spans = [minutes(b - a) for a, b in zip(edges, edges[1:])]
        total = minutes(end - start)
        gaps = [minutes(b - a) for a, b in zip(inside, inside[1:])]
        curve = [sum(max(0.0, s - w) for s in spans) / (total - w) for w in range(181)]
        return curve, {"window": [start.isoformat(), end.isoformat()], "pushes": len(inside),
                       "median_gap_minutes": round(statistics.median(gaps), 1),
                       "p_any_moment": {w: round(curve[w], 4) for w in (30, 45, 60, 75, 90)}}

    ledger_start = dt.datetime(2026, 11, 5, tzinfo=NY).astimezone(UTC)
    anytime, race_all = quiet_odds(ledger_start, CUTOFF)
    _, race_v060 = quiet_odds(V060, CUTOFF)
    quiet_at_starts = [float(r[11]) for r in ledger if r[11] != ""]
    odds = []
    for w in range(181):
        at_starts = sum(q >= w for q in quiet_at_starts) / len(quiet_at_starts)
        odds.append([w, round(anytime[w], 4), round(at_starts, 4)])
    write_csv("race_odds.csv", ["window_minutes", "p_quiet_any_moment", "p_quiet_at_train_starts"],
              odds)
    stats["race"] = {
        **race_all,
        "since_v060": race_v060,
        "train_starts": len(quiet_at_starts),
        "p_at_train_starts": {w: odds[w][2] for w in (30, 45, 60, 75, 90)},
    }

    # 3. Master push CI outcomes per New York day since v0.6.0's day.
    daily: dict[dt.date, collections.Counter] = collections.defaultdict(collections.Counter)
    first_day = ny_date(V060)
    for run in push_runs:
        day = ny_date(ts(run["createdAt"]))
        if day >= first_day:
            daily[day][run["conclusion"]] += 1
    days = []
    day = first_day
    while day <= ny_date(CUTOFF):
        days.append(day)
        day += dt.timedelta(days=1)
    write_csv("push_ci_daily.csv", ["ny_date", "success", "failure", "cancelled"],
              [[d.isoformat(), daily[d]["success"], daily[d]["failure"], daily[d]["cancelled"]]
               for d in days])
    after = [r for r in push_runs if ts(r["createdAt"]) > V060]
    greens = sorted(ts(r["createdAt"]) for r in after if r["conclusion"] == "success")
    # Longest stretch of consecutive New York days with no green push run.
    drought: list[dt.date] = []
    current: list[dt.date] = []
    for d in days:
        current = current + [d] if daily[d]["success"] == 0 else []
        if len(current) > len(drought):
            drought = current
    stats["push_ci"] = {
        "since_v060": dict(collections.Counter(r["conclusion"] for r in after)),
        "green_after_v060": [g.isoformat() for g in greens],
        "green_free_ny_days": [drought[0].isoformat(), drought[-1].isoformat(), len(drought)]
        if drought else [],
        "all_since_ledger_start": dict(collections.Counter(r["conclusion"] for r in push_runs)),
    }

    # 4. Failing node groups per New York day (train runs and master push CI).
    created_of = {r["databaseId"]: r["createdAt"] for r in release_runs + push_runs}
    cells: dict[tuple[str, dt.date], set] = collections.defaultdict(set)
    where: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    kind_of: dict[str, str] = {}
    with (RAW / "failed_job_nodes.csv").open() as fh:
        for row in csv.DictReader(fh):
            group = node_group(row["kind"], row["node"])
            if group is None:
                continue
            day = ny_date(ts(created_of[int(row["run_id"])]))
            cells[(group, day)].add(row["run_id"])
            where[group][job_os(row["job"])] += 1
            kind_of[group] = row["kind"]
    push_jobs = load_json("master_push_ci_failed_jobs.json")
    for source in (release_jobs, push_jobs):
        for run_id, jobs in source.items():
            day = ny_date(ts(created_of[int(run_id)]))
            for job in jobs:
                group = infra_group(job)
                if group:
                    cells[(group, day)].add(run_id)
                    where[group][job_os(job["name"])] += 1
                    kind_of[group] = "infra"
    totals = collections.Counter()
    for (group, _), run_ids in cells.items():
        totals[group] += len(run_ids)
    rows = []
    for (group, day), run_ids in sorted(cells.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        rows.append([group, kind_of[group], "+".join(sorted(where[group])), day.isoformat(),
                     len(run_ids), totals[group]])
    write_csv("failing_groups_daily.csv",
              ["group", "kind", "jobs", "ny_date", "failed_runs", "group_total"], rows)

    # 5. Schedule delay of every scheduled run.
    scheduled = [r for r in release_runs if r["event"] == "schedule"]
    created = [ts(r["createdAt"]) for r in scheduled]
    slots = match_slots(created)
    delays = []
    for run, made, slot in zip(scheduled, created, slots):
        delays.append([run["databaseId"], slot.isoformat(), made.isoformat(),
                       round((made - slot).total_seconds() / 3600, 3)])
    write_csv("schedule_delay.csv", ["run_id", "cron_slot_utc", "created_utc", "delay_hours"],
              delays)
    hours = [d[3] for d in delays]
    fired = {slot for slot in slots}
    slot_days = sorted({s.date() for s in slots})
    missing = [dt.datetime(d.year, d.month, d.day, h, m, tzinfo=UTC).isoformat()
               for d in slot_days for h, m in CRON_SLOTS
               if dt.datetime(d.year, d.month, d.day, h, m, tzinfo=UTC) not in fired
               and dt.datetime(d.year, d.month, d.day, h, m, tzinfo=UTC) < max(created)]
    stats["schedule"] = {
        "scheduled_runs": len(delays),
        "delay_hours_min": min(hours), "delay_hours_median": statistics.median(hours),
        "delay_hours_max": max(hours),
        "share_over_6h": round(sum(h > 6 for h in hours) / len(hours), 3),
        "slots_without_a_run_before_last_run": missing,
    }
    hour_counts = collections.Counter(t.hour for t in push_times)
    write_csv("push_hours_utc.csv", ["hour_utc", "pushes"],
              [[h, hour_counts[h]] for h in range(24)])
    per_hour_days = (CUTOFF - ts(push_runs[0]["createdAt"])).total_seconds() / 86400
    stats["push_hours"] = {"days": round(per_hour_days, 2),
                           "busiest_hours_utc": [h for h, _ in hour_counts.most_common(6)]}

    # 6. The shipping run's job graph.
    ship_jobs = release_jobs[str(SHIPPING_RUN)]
    write_csv("shipping_run_jobs.csv", ["job", "conclusion", "started_at", "completed_at",
                                        "minutes"],
              [[j["name"], j["conclusion"], j["startedAt"], j["completedAt"],
                minutes(ts(j["completedAt"]) - ts(j["startedAt"]))
                if j["conclusion"] != "skipped" else 0]
               for j in ship_jobs])

    (OUT / "stats.json").write_text(json.dumps(stats, indent=2, default=str) + "\n")
    print(json.dumps(stats, indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
