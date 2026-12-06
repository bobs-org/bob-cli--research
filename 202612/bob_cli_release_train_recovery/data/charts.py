#!/usr/bin/env python3
"""Render the report's data figures from ``data/derived/`` into ``figures/``.

Stdlib only for the SVGs; PNGs come from ``rsvg-convert`` (librsvg). Run after
``derive.py``:

    python3 data/charts.py

Palette: the dataviz reference palette. The ledger's four outcome hues (green, red,
yellow, violet) pass every all-pairs check of the dataviz validator in light mode;
every cell also carries a letter, so identity never rests on color alone. Each mark
has an SVG <title>, so hovering the SVG shows its value; the derived CSVs are the
table view.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import shutil
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
DERIVED = HERE / "derived"
FIGURES = HERE.parent / "figures"

FONT = "Inter, system-ui, -apple-system, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
INK, INK2 = "#191919", "#666666"
GRID, AXIS, SURFACE = "#e7e7e7", "#c2c2c2", "#ffffff"
NEAR_BLACK = "#0b0b0b"
GREEN, RED, YELLOW, VIOLET = "#008a17", "#ec4647", "#f2a600", "#6a4ce2"
BLUE, ORANGE, NEUTRAL = "#257de0", "#f47230", "#c2c2c2"
RAMP = ["#b6d5f8", "#6aabf1", "#257de0", "#1b64be", "#0e3d7e"]  # sequential blue
SOURCE = ("Source: GitHub Actions exports for bobs-org/bob-cli, collected 2026-12-06 "
          "(data/raw); derived tables in data/derived.")

LEDGER_START = dt.date(2026, 11, 5)
LEDGER_END = dt.date(2026, 12, 6)


def read_csv(name: str) -> list[dict]:
    with (DERIVED / name).open() as fh:
        return list(csv.DictReader(fh))


class Svg:
    def __init__(self, width: int, height: int, title: str, desc: str) -> None:
        self.width, self.height = width, height
        self.title, self.desc = title, desc
        self.parts: list[str] = []

    def add(self, fragment: str) -> None:
        self.parts.append(fragment)

    def text(self, x: float, y: float, value: str, size: float = 12, fill: str = INK,
             anchor: str = "start", weight: int = 400, extra: str = "") -> None:
        self.add(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
                 f'text-anchor="{anchor}" font-weight="{weight}"{extra}>{escape(value)}</text>')

    def line(self, x1: float, y1: float, x2: float, y2: float, stroke: str = GRID,
             width: float = 1, extra: str = "") -> None:
        self.add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke="{stroke}" stroke-width="{width}"{extra}/>')

    def rect(self, x: float, y: float, w: float, h: float, fill: str, rx: float = 0,
             tip: str | None = None, extra: str = "") -> None:
        title = f"<title>{escape(tip)}</title>" if tip else ""
        self.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                 f'rx="{rx}" fill="{fill}"{extra}>{title}</rect>')

    def header(self, title: str, subtitle: str) -> None:
        self.text(24, 30, title, size=17, weight=700)
        self.text(24, 50, subtitle, size=12.5, fill=INK2)

    def footer(self, note: str) -> None:
        self.text(24, self.height - 14, note, size=10.5, fill=INK2)

    def render(self) -> str:
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.width}" '
            f'height="{self.height}" viewBox="0 0 {self.width} {self.height}" role="img" '
            f'aria-labelledby="title desc" font-family="{FONT}">'
            f'<title id="title">{escape(self.title)}</title>'
            f'<desc id="desc">{escape(self.desc)}</desc>'
            f'<rect width="100%" height="100%" fill="{SURFACE}"/>'
            + "".join(self.parts) + "</svg>\n"
        )


def column_bar(x: float, y_top: float, width: float, height: float, round_top: bool) -> str:
    """Path for a column: 4px rounded data end at the top, square at the baseline."""
    r = min(4.0, width / 2, height) if round_top else 0.0
    bottom = y_top + height
    return (f"M{x:.1f},{bottom:.1f} L{x:.1f},{y_top + r:.1f} "
            f"Q{x:.1f},{y_top:.1f} {x + r:.1f},{y_top:.1f} "
            f"L{x + width - r:.1f},{y_top:.1f} "
            f"Q{x + width:.1f},{y_top:.1f} {x + width:.1f},{y_top + r:.1f} "
            f"L{x + width:.1f},{bottom:.1f} Z")


def save(svg: Svg, stem: str) -> None:
    FIGURES.mkdir(exist_ok=True)
    path = FIGURES / f"{stem}.svg"
    path.write_text(svg.render())
    if shutil.which("rsvg-convert") is None:
        raise SystemExit("rsvg-convert (librsvg) is required to render PNGs")
    subprocess.run(["rsvg-convert", "-z", "2", "-b", SURFACE, str(path),
                    "-o", str(FIGURES / f"{stem}.png")], check=True)
    print(f"wrote figures/{stem}.svg and .png")


def days(start: dt.date, end: dt.date) -> list[dt.date]:
    out, day = [], start
    while day <= end:
        out.append(day)
        day += dt.timedelta(days=1)
    return out


def day_axis(svg: Svg, cols: list[dt.date], x_of, y: float) -> None:
    for day in cols:
        svg.text(x_of(day), y, str(day.day), size=10.5, fill=INK2, anchor="middle")
        if day == cols[0] or day.day == 1:
            svg.text(x_of(day), y + 15, day.strftime("%b"), size=10.5, fill=INK2,
                     anchor="middle", weight=600)


# --- Figure 1: ledger -------------------------------------------------------------

OUTCOMES = [
    # key, fill, label ink, legend text
    ("shipped", GREEN, SURFACE, "Shipped"),
    ("ci_red", RED, SURFACE, "CI red · L lint, U Ubuntu tests, M macOS lint or tests"),
    ("infra", YELLOW, NEAR_BLACK, "Infrastructure · R runner never acquired, T job timed out"),
    ("push_rejected", VIOLET, SURFACE, "Bump push rejected · P master moved"),
    ("by_design", NEUTRAL, NEAR_BLACK, "No ship by design · G guard skip, D dry run"),
]


def ledger_cell(row: dict) -> tuple[str, str]:
    outcome = row["outcome"]
    if outcome == "shipped":
        return "shipped", "✓"
    if outcome == "ci_red":
        return "ci_red", row["jobs"]
    if outcome == "no_runner":
        return "infra", "R"
    if outcome == "timed_out":
        return "infra", "T"
    if outcome == "push_rejected":
        return "push_rejected", "P"
    if outcome == "guard_skip":
        return "by_design", "G"
    if outcome == "dry_run_green":
        return "by_design", "D"
    raise ValueError(outcome)


def figure_ledger(stats: dict) -> None:
    rows = read_csv("release_ledger.csv")
    cols = days(LEDGER_START, LEDGER_END)
    left, pitch_x, pitch_y, cell_w, cell_h = 132, 30, 30, 26, 26
    top = 150
    width = left + pitch_x * len(cols) + 30
    max_order = max(int(r["order_in_day"]) for r in rows)
    height = top + pitch_y * max_order + 104
    counts: dict[str, int] = {}
    for row in rows:
        key, _ = ledger_cell(row)
        counts[key] = counts.get(key, 0) + 1
    svg = Svg(width, height, "Ledger of every release.yml run, 2026-11-05 to 2026-12-06",
              f"{len(rows)} runs; {counts['shipped']} shipped, {counts['ci_red']} CI red, "
              f"{counts['infra']} infrastructure, {counts['push_rejected']} push rejected, "
              f"{counts['by_design']} no ship by design.")
    svg.header("Every release.yml run since Nov 5: three ships in 64 runs",
               "One column per New York day; each square is one run in creation order. "
               "Letters name the failing CI job or the reason.")
    # Legend: two lines, fixed order.
    lx, ly = 24, 78
    for i, (key, fill, ink, label) in enumerate(OUTCOMES):
        if i == 3:
            lx, ly = 24, ly + 22
        svg.rect(lx, ly - 11, 14, 14, fill, rx=3)
        text = f"{label} ({counts.get(key, 0)})"
        svg.text(lx + 20, ly, text, size=11.5)
        lx += 20 + len(text) * 6.2 + 26

    def x_of(day: dt.date) -> float:
        return left + (day - LEDGER_START).days * pitch_x + cell_w / 2

    for order in range(1, max_order + 1):
        y = top + (order - 1) * pitch_y + cell_h / 2 + 4
        svg.text(left - 12, y, f"Run {order} of the day", size=11, fill=INK2, anchor="end")
    v060_day = dt.date(2026, 11, 22)
    for row in rows:
        day = dt.date.fromisoformat(row["ny_date"])
        order = int(row["order_in_day"])
        key, glyph = ledger_cell(row)
        fill, ink = next((f, i) for k, f, i, _ in OUTCOMES if k == key)
        x = x_of(day) - cell_w / 2
        y = top + (order - 1) * pitch_y
        tip = (f"{row['ny_date']} run {order} · {row['event']} · {row['outcome']}"
               f"{' · jobs ' + row['jobs'] if row['jobs'] else ''} · {row['detail']} · "
               f"run {row['run_id']} · sha {row['sha']}")
        svg.rect(x, y, cell_w, cell_h, fill, rx=4, tip=tip)
        size = 9.5 if len(glyph) >= 3 else 11
        svg.text(x + cell_w / 2, y + cell_h / 2 + size * 0.36, glyph, size=size, fill=ink,
                 anchor="middle", weight=700)
        if key == "shipped":
            tag = row["detail"]
            svg.text(x + cell_w / 2, top - 10, tag, size=11, anchor="middle", weight=700)
    # Dec 1 had no run at all.
    empty = dt.date(2026, 12, 1)
    svg.text(x_of(empty), top + cell_h / 2 + 4, "none", size=9, fill=INK2, anchor="middle")
    grid_bottom = top + pitch_y * max_order
    day_axis(svg, cols, x_of, grid_bottom + 10)
    # Bracket: the stretch between v0.6.0 and the v0.7.0 dispatch.
    first = dt.date(2026, 11, 23)
    last = dt.date(2026, 12, 5)
    by = grid_bottom + 46
    x1, x2 = x_of(first) - cell_w / 2, x_of(last) + cell_w / 2
    svg.line(x1, by, x2, by, stroke=INK2, width=1)
    svg.line(x1, by - 5, x1, by, stroke=INK2)
    svg.line(x2, by - 5, x2, by, stroke=INK2)
    after = stats["ledger"]["since_v060_scheduled"] - 1  # minus the post-ship guard skip
    svg.text((x1 + x2) / 2, by + 16,
             f"{after} scheduled runs between v0.6.0 and the v0.7.0 dispatch: none shipped",
             size=11.5, anchor="middle", weight=600)
    svg.line(x_of(v060_day) + pitch_x / 2, top - 4, x_of(v060_day) + pitch_x / 2,
             grid_bottom, stroke=AXIS)
    svg.footer("Runs 1–2 on Dec 6 were manual dry runs; run 4 that day was the scheduled "
               "run, skipped by the guard after v0.7.0 shipped. " + SOURCE.split(";")[0] + ".")
    save(svg, "fig1_release_ledger")


# --- Figure 2: master push CI per day ---------------------------------------------

def figure_push_daily(stats: dict) -> None:
    rows = read_csv("push_ci_daily.csv")
    series = [("success", GREEN, "Green"), ("failure", RED, "Red (a job failed)"),
              ("cancelled", NEUTRAL, "Cancelled (superseded by a newer push)")]
    left, top, plot_h, pitch, bar_w = 64, 120, 260, 56, 24
    width = left + pitch * len(rows) + 40
    height = top + plot_h + 118
    totals = [sum(int(r[k]) for k, _, _ in series) for r in rows]
    y_max = 70
    svg = Svg(width, height, "Master push CI outcomes per New York day since v0.6.0",
              "Stacked columns of green, red and cancelled ci.yml push runs per day; "
              "no day from Nov 25 to Dec 5 had a green run.")
    svg.header("Master push CI per day: no green run for 11 straight days",
               "ci.yml runs on pushes to master, per New York day, Nov 22 (v0.6.0 ships) "
               "to Dec 6 (v0.7.0 ships).")
    lx = 24
    for _key, fill, label in series:
        svg.rect(lx, 70, 14, 14, fill, rx=3)
        svg.text(lx + 20, 81, label, size=11.5)
        lx += 20 + len(label) * 6.2 + 26

    def y_of(value: float) -> float:
        return top + plot_h - value / y_max * plot_h

    for tick in range(0, y_max + 1, 10):
        svg.line(left, y_of(tick), width - 30, y_of(tick), stroke=GRID if tick else AXIS)
        svg.text(left - 8, y_of(tick) + 4, str(tick), size=10.5, fill=INK2, anchor="end",
                 extra=' font-variant-numeric="tabular-nums"')
    svg.text(left - 8, top - 12, "runs", size=10.5, fill=INK2, anchor="end")
    for i, row in enumerate(rows):
        x = left + i * pitch + (pitch - bar_w) / 2
        base = 0.0
        present = [(k, f) for k, f, _ in series if int(row[k]) > 0]
        for j, (key, fill) in enumerate(present):
            value = int(row[key])
            is_top = j == len(present) - 1
            # A 2px surface gap separates each segment from the one stacked on it.
            y_top = y_of(base + value) + (0 if is_top else 2)
            h = y_of(base) - y_top
            path = column_bar(x, y_top, bar_w, max(h, 0.5), round_top=is_top)
            tip = f"{row['ny_date']}: {value} {key}"
            svg.add(f'<path d="{path}" fill="{fill}"><title>{escape(tip)}</title></path>')
            base += value
        svg.text(x + bar_w / 2, y_of(totals[i]) - 6, str(totals[i]), size=10, fill=INK2,
                 anchor="middle")
        day = dt.date.fromisoformat(row["ny_date"])
        svg.text(x + bar_w / 2, top + plot_h + 16, f"{day.day}", size=10.5, fill=INK2,
                 anchor="middle")
        if i == 0 or day.day == 1:
            svg.text(x + bar_w / 2, top + plot_h + 31, day.strftime("%b"), size=10.5,
                     fill=INK2, anchor="middle", weight=600)
        green = int(row["success"])
        svg.text(x + bar_w / 2, top + plot_h + 56, str(green), size=12,
                 fill=INK if green == 0 else GREEN_TEXT, anchor="middle", weight=700)
    svg.text(left - 8, top + plot_h + 56, "green", size=10.5, fill=INK2, anchor="end")
    drought = stats["push_ci"]["green_free_ny_days"]
    d0 = dt.date.fromisoformat(drought[0])
    d1 = dt.date.fromisoformat(drought[1])
    i0 = [r["ny_date"] for r in rows].index(d0.isoformat())
    i1 = [r["ny_date"] for r in rows].index(d1.isoformat())
    x1 = left + i0 * pitch + 6
    x2 = left + i1 * pitch + pitch - 6
    by = top + plot_h + 68
    svg.line(x1, by, x2, by, stroke=INK2)
    svg.line(x1, by - 5, x1, by, stroke=INK2)
    svg.line(x2, by - 5, x2, by, stroke=INK2)
    svg.text((x1 + x2) / 2, by + 15,
             f"{drought[2]} New York days in a row without one green push run",
             size=11.5, anchor="middle", weight=600)
    svg.text(left + (pitch - bar_w) / 2 + bar_w / 2, y_of(totals[0]) - 20, "v0.6.0",
             size=11, anchor="middle", weight=700)
    last_x = left + (len(rows) - 1) * pitch + (pitch - bar_w) / 2 + bar_w / 2
    svg.text(last_x, y_of(totals[-1]) - 20, "v0.7.0", size=11, anchor="middle", weight=700)
    svg.footer("Push CI cancels a run when a newer push to master starts, so most commits "
               "never got a verdict. Source: GitHub Actions exports (data/raw).")
    save(svg, "fig2_master_push_ci_daily")


GREEN_TEXT = "#006c10"


# --- Figure 3: what broke, when ----------------------------------------------------

def figure_heatmap() -> None:
    rows = read_csv("failing_groups_daily.csv")
    groups: dict[str, dict] = {}
    for row in rows:
        g = groups.setdefault(row["group"], {"kind": row["kind"], "jobs": row["jobs"],
                                             "total": int(row["group_total"]), "days": {}})
        g["days"][row["ny_date"]] = int(row["failed_runs"])
    tests = sorted((k for k, v in groups.items() if v["kind"] == "test"),
                   key=lambda k: -groups[k]["total"])[:14]
    # The two macOS defects the green-master phase fixed both get a row.
    tests += [k for k in ("native::ob", "albums_sync") if k not in tests]
    lint_rows = [k for k in ("rustfmt", "clippy (any gated lint)", "rustc deny lint",
                             "rustc build error", "script tests (Python)") if k in groups]
    other_rows = [k for k in ("bump push rejected", "runner never acquired", "job timed out",
                              "network or runner loss") if k in groups]
    sections = [("Tests: the 14 most-failed modules, plus the macOS albums_sync defect", tests),
                ("Lint and build steps", lint_rows),
                ("The race and infrastructure", other_rows)]
    cols = days(LEDGER_START, LEDGER_END)
    label_w, pitch_x, cell_w, row_h, cell_h = 300, 22, 19, 19, 15
    left = 24 + label_w
    top = 112
    n_rows = sum(len(r) for _, r in sections)
    height = top + n_rows * row_h + len(sections) * 26 + 66
    width = left + pitch_x * len(cols) + 70
    svg = Svg(width, height, "Failing nodes by New York day, 2026-11-05 to 2026-12-06",
              "Heatmap: rows are failing test modules, lint and build steps, push rejections "
              "and infrastructure failures; columns are days; darker cells mean more runs "
              "failed on that row that day.")
    svg.header("What broke, when: failures rotated instead of repeating",
               "Failed runs per row and New York day, counting release.yml gates and master "
               "push CI together. Darker = more failed runs.")
    bins = [(1, 1, "1"), (2, 3, "2–3"), (4, 7, "4–7"), (8, 15, "8–15"), (16, 10**6, "16+")]

    def color(value: int) -> str:
        for (lo, hi, _), fill in zip(bins, RAMP):
            if lo <= value <= hi:
                return fill
        return RAMP[-1]

    lx = 24
    svg.text(lx, 82, "Failed runs:", size=11.5, fill=INK2)
    lx += 80
    for (_, _, label), fill in zip(bins, RAMP):
        svg.rect(lx, 71, 14, 14, fill, rx=3)
        svg.text(lx + 19, 82, label, size=11.5)
        lx += 19 + len(label) * 7 + 18

    def x_of(day: dt.date) -> float:
        return left + (day - LEDGER_START).days * pitch_x + cell_w / 2

    y = top
    for title, names in sections:
        y += 20
        svg.text(24, y - 4, title, size=11.5, weight=700)
        for name in names:
            g = groups[name]
            svg.text(24, y + cell_h - 3.5, name, size=11)
            jobs = g["jobs"].replace("+", " · ")
            svg.text(left - 10, y + cell_h - 3.5, jobs, size=9.5, fill=INK2, anchor="end")
            for day in cols:
                value = g["days"].get(day.isoformat(), 0)
                x = x_of(day) - cell_w / 2
                if value:
                    svg.rect(x, y, cell_w, cell_h, color(value), rx=2,
                             tip=f"{name} · {day.isoformat()} · {value} failed run(s)")
                else:
                    svg.rect(x, y, cell_w, cell_h, "#f4f4f4", rx=2)
            svg.text(x_of(cols[-1]) + cell_w / 2 + 10, y + cell_h - 3.5, str(g["total"]),
                     size=10.5, fill=INK2, extra=' font-variant-numeric="tabular-nums"')
            y += row_h
        y += 6
    svg.text(x_of(cols[-1]) + cell_w / 2 + 10, top + 8, "total", size=10, fill=INK2)
    day_axis(svg, cols, x_of, y + 8)
    svg.footer("A test module counts once per run however many of its tests failed; job tags "
               "say where the row failed. Source: GitHub Actions exports (data/raw).")
    save(svg, "fig3_failing_nodes_heatmap")


# --- Figure 4: schedule delay ------------------------------------------------------

def figure_schedule(stats: dict) -> None:
    delays = read_csv("schedule_delay.csv")
    hours = {int(r["hour_utc"]): int(r["pushes"]) for r in read_csv("push_hours_utc.csv")}
    span_days = stats["push_hours"]["days"]
    by_slot = {r["cron_slot_utc"]: r for r in delays}
    first = dt.datetime.fromisoformat(delays[0]["cron_slot_utc"]).date()
    last = dt.datetime.fromisoformat(delays[-1]["cron_slot_utc"]).date()
    slot_days = days(first, last)
    left, right_pad, plot_w = 92, 40, 860
    x_min, x_max = 4.0, 32.0
    width = left + plot_w + right_pad
    top_panel_y, top_panel_h = 104, 80
    rows_y = top_panel_y + top_panel_h + 54
    row_h = 8.6
    n_rows = len(slot_days) * 2
    height = int(rows_y + n_rows * row_h + 78)
    svg = Svg(width, height, "Schedule delay of every scheduled release.yml run",
              "Dumbbells from each cron slot (08:17 or 10:47 UTC) to the time GitHub created "
              "the run; most runs were created 6 to 19 hours late, in master's busiest hours.")
    svg.header("The schedule fires late: runs land in master's busiest hours",
               "Hollow dot: cron slot (08:17 or 10:47 UTC). Filled dot: when GitHub created "
               "the run. Top: master pushes per hour of day.")

    def x_of(hour: float) -> float:
        return left + (hour - x_min) / (x_max - x_min) * plot_w

    # Top panel: pushes per hour (average per day), wrapped past midnight.
    peak = max(hours.values()) / span_days
    svg.text(left, top_panel_y - 10, "Master pushes per UTC hour, average per day "
             "(Nov 5 – Dec 6)", size=11, fill=INK2)
    base = top_panel_y + top_panel_h
    step = plot_w / (x_max - x_min)
    for h in range(int(x_min), int(x_max)):
        value = hours[h % 24] / span_days
        bh = value / peak * (top_panel_h - 14)
        bw = min(24.0, step * 0.62)
        x = x_of(h) + (step - bw) / 2
        svg.add(f'<path d="{column_bar(x, base - bh, bw, bh, True)}" fill="#9c9c9c">'
                f'<title>{h % 24:02d}:00–{h % 24:02d}:59 UTC: {value:.2f} pushes per day'
                f'</title></path>')
    svg.line(left, base, left + plot_w, base, stroke=AXIS)
    svg.text(left - 8, base - top_panel_h + 18, f"{peak:.1f}/day", size=10, fill=INK2,
             anchor="end")
    rows_bottom = rows_y + n_rows * row_h
    for hour, label in ((8 + 17 / 60, "08:17"), (10 + 47 / 60, "10:47")):
        svg.line(x_of(hour), top_panel_y, x_of(hour), rows_bottom, stroke=AXIS)
        svg.text(x_of(hour), rows_y - 8, f"{label} slot", size=10, fill=INK2,
                 anchor="middle")
    for i, day in enumerate(slot_days):
        y0 = rows_y + i * 2 * row_h
        if i:
            svg.line(left, y0, left + plot_w, y0, stroke="#f1f1f1")
        svg.text(left - 10, y0 + row_h + 3.5, day.strftime("%b %-d"), size=9.5, fill=INK2,
                 anchor="end")
        for k, (hh, mm) in enumerate(((8, 17), (10, 47))):
            slot = dt.datetime(day.year, day.month, day.day, hh, mm, tzinfo=dt.timezone.utc)
            y = y0 + k * row_h + row_h / 2
            hs = hh + mm / 60
            row = by_slot.get(slot.isoformat())
            if row is None:
                svg.add(f'<circle cx="{x_of(hs):.1f}" cy="{y:.1f}" r="3" fill="{SURFACE}" '
                        f'stroke="{AXIS}" stroke-width="1.2"><title>slot {slot:%Y-%m-%d %H:%M} '
                        f'UTC: no run matched</title></circle>')
                svg.text(x_of(hs) + 8, y + 3, "no run matched", size=8.5, fill=INK2)
                continue
            made = dt.datetime.fromisoformat(row["created_utc"])
            hc = hs + float(row["delay_hours"])
            tip = (f"slot {slot:%Y-%m-%d %H:%M} UTC → created {made:%Y-%m-%d %H:%M} UTC "
                   f"({float(row['delay_hours']):.1f} h late) · run {row['run_id']}")
            svg.add(f'<g><title>{escape(tip)}</title>'
                    f'<line x1="{x_of(hs):.1f}" y1="{y:.1f}" x2="{x_of(hc):.1f}" y2="{y:.1f}" '
                    f'stroke="#9dc8f7" stroke-width="2" stroke-linecap="round"/>'
                    f'<circle cx="{x_of(hs):.1f}" cy="{y:.1f}" r="3" fill="{SURFACE}" '
                    f'stroke="{INK2}" stroke-width="1.2"/>'
                    f'<circle cx="{x_of(hc):.1f}" cy="{y:.1f}" r="4" fill="{BLUE}" '
                    f'stroke="{SURFACE}" stroke-width="1.5"/></g>')
    axis_y = rows_bottom + 6
    svg.line(left, axis_y, left + plot_w, axis_y, stroke=AXIS)
    for h in range(int(x_min), int(x_max) + 1, 4):
        label = f"{h % 24:02d}:00" + (" +1 day" if h >= 24 else "")
        svg.text(x_of(h), axis_y + 16, label, size=10.5, fill=INK2, anchor="middle")
    svg.text(left + plot_w, axis_y + 34, "Hour of day, UTC (New York is UTC−5)", size=10.5,
             fill=INK2, anchor="end")
    s = stats["schedule"]
    svg.text(left + plot_w, rows_y - 8,
             f"median {s['delay_hours_median']:.1f} h late · max {s['delay_hours_max']:.1f} h "
             f"· {round(s['share_over_6h'] * 100)}% over 6 h", size=11, anchor="end",
             weight=600)
    svg.footer("GitHub does not record which cron entry fired a run; runs are matched to slots "
               "in order with the least total delay, so each delay is a lower bound.")
    save(svg, "fig4_schedule_delay")


# --- Figure 5: race odds ----------------------------------------------------------

def figure_race(stats: dict) -> None:
    odds = read_csv("race_odds.csv")
    ledger = read_csv("release_ledger.csv")
    rejected = [float(r["gate_minutes"]) for r in ledger if r["outcome"] == "push_rejected"]
    gate = stats["gate"]
    left, top, plot_w, plot_h = 72, 116, 760, 300
    width, height = left + plot_w + 150, top + plot_h + 84
    svg = Svg(width, height, "Probability master stays quiet for a CI gate of w minutes",
              "Two curves of the chance that no push lands on master within w minutes: from "
              "any moment from Nov 5 to Dec 6, and from the train's actual start times; the "
              "measured gate durations and the seven rejected bump pushes are marked.")
    svg.header("Race odds: a 60-minute gate rarely finds a quiet master",
               "Chance that no push lands on master during a CI gate of w minutes. "
               "Shaded: gate durations the train actually measured.")
    x_max = 180

    def x_of(w: float) -> float:
        return left + w / x_max * plot_w

    def y_of(p: float) -> float:
        return top + plot_h - p * plot_h

    svg.rect(x_of(gate["min_minutes"]), top, x_of(gate["max_minutes"]) -
             x_of(gate["min_minutes"]), plot_h, "#000000",
             extra=' fill-opacity="0.05"',
             tip=f"green gates: {gate['min_minutes']:.0f}–{gate['max_minutes']:.0f} min")
    svg.text((x_of(gate["min_minutes"]) + x_of(gate["max_minutes"])) / 2, top + 14,
             f"green gates measured: {gate['min_minutes']:.0f}–{gate['max_minutes']:.0f} min",
             size=10.5, fill=INK2, anchor="middle")
    for p in (0, 0.25, 0.5, 0.75, 1.0):
        svg.line(left, y_of(p), left + plot_w, y_of(p), stroke=GRID if p else AXIS)
        svg.text(left - 8, y_of(p) + 4, f"{int(p * 100)}%", size=10.5, fill=INK2,
                 anchor="end", extra=' font-variant-numeric="tabular-nums"')
    for w in range(0, x_max + 1, 30):
        svg.text(x_of(w), top + plot_h + 18, str(w), size=10.5, fill=INK2, anchor="middle")
    svg.text(left + plot_w, top + plot_h + 36, "CI gate length w (minutes)", size=10.5,
             fill=INK2, anchor="end")
    series = [("p_quiet_any_moment", BLUE, "From any moment, Nov 5 – Dec 6"),
              ("p_quiet_at_train_starts", ORANGE,
               f"From the train's {stats['race']['train_starts']} real start times")]
    lx = 24
    for _, stroke, label in series:
        svg.line(lx, 77, lx + 18, 77, stroke=stroke, width=2.5)
        svg.text(lx + 24, 81, label, size=11.5)
        lx += 24 + len(label) * 6.2 + 30
    svg.add(f'<path d="M{lx + 7:.1f},{71:.1f} l6,11 h-12 Z" fill="{VIOLET}"/>')
    svg.text(lx + 20, 81, "A bump push rejected after a gate of this length", size=11.5)
    for key, stroke, label in series:
        if key == "p_quiet_at_train_starts":
            pts = []
            prev = None
            for row in odds:
                w, p = float(row["window_minutes"]), float(row[key])
                if prev is not None and p != prev:
                    pts.append((w, prev))
                pts.append((w, p))
                prev = p
        else:
            pts = [(float(r["window_minutes"]), float(r[key])) for r in odds]
        d = " ".join(f"{'M' if i == 0 else 'L'}{x_of(w):.1f},{y_of(p):.1f}"
                     for i, (w, p) in enumerate(pts))
        svg.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="2" '
                f'stroke-linejoin="round" stroke-linecap="round"><title>{escape(label)}'
                f'</title></path>')
        end = float(odds[-1][key])
        svg.add(f'<circle cx="{x_of(x_max):.1f}" cy="{y_of(end):.1f}" r="4" fill="{stroke}" '
                f'stroke="{SURFACE}" stroke-width="2"/>')
        svg.text(x_of(x_max) + 10, y_of(end) + 4, f"{end * 100:.0f}% at 180 min", size=10.5,
                 fill=INK2)
    w60 = 60
    p_any = stats["race"]["p_any_moment"]["60"]
    p_start = stats["race"]["p_at_train_starts"]["60"]
    svg.line(x_of(w60), top + 24, x_of(w60), top + plot_h, stroke=INK2, width=1)
    for p, stroke in ((p_any, BLUE), (p_start, ORANGE)):
        svg.add(f'<circle cx="{x_of(w60):.1f}" cy="{y_of(p):.1f}" r="4.5" fill="{stroke}" '
                f'stroke="{SURFACE}" stroke-width="2"><title>{p * 100:.0f}% at 60 min'
                f'</title></circle>')
    svg.text(x_of(w60) + 9, y_of(p_any) - 6, f"{p_any * 100:.0f}%", size=12, weight=700)
    svg.text(x_of(w60) + 9, y_of(p_start) + 15, f"{p_start * 100:.0f}%", size=12,
             weight=700)
    svg.text(x_of(w60) + 6, top + 36, "Dec 6 gate ≈ 60 min", size=10.5, fill=INK2)
    for g in rejected:
        x = x_of(g)
        base = top + plot_h - 1
        svg.add(f'<path d="M{x:.1f},{base - 11:.1f} l5.5,10 h-11 Z" fill="{VIOLET}" '
                f'stroke="{SURFACE}" stroke-width="1"><title>bump push rejected after a '
                f'{g:.0f}-min gate</title></path>')
    svg.text(x_of(w60) - 6, top + plot_h - 18,
             f"{len(rejected)} rejected bump pushes, gates {min(rejected):.0f}–"
             f"{max(rejected):.0f} min", size=10.5, anchor="end")
    r = stats["race"]
    svg.footer(f"{r['pushes']:,} pushes to master, Nov 5 – Dec 6 (median gap "
               f"{r['median_gap_minutes']} min). Source: GitHub Actions exports (data/raw).")
    save(svg, "fig5_race_odds")


def main() -> int:
    stats = json.loads((DERIVED / "stats.json").read_text())
    figure_ledger(stats)
    figure_push_daily(stats)
    figure_heatmap()
    figure_schedule(stats)
    figure_race(stats)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
