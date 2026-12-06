#!/usr/bin/env python3
"""Collect the GitHub Actions evidence behind the release-train recovery report.

Every file this writes lands in ``data/raw/`` next to this script, so each figure
regenerates from committed data with ``python3 data/charts.py``. Collection needs an
authenticated ``gh`` CLI and a local bob-cli checkout (for first-parent master
history). Job JSON and failed-job logs are cached outside the repo (``--cache``):
the logs total over a gigabyte, so only the parsed failing nodes are committed, and
the cache keeps a rerun inside GitHub's shared API budget.

Usage:
    python3 data/collect.py --bob-cli <path-to-bob-cli-checkout> [--cache DIR] [--offline]
"""

from __future__ import annotations

import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = "bobs-org/bob-cli"
LEDGER_SINCE = "2026-11-05"
# Data cutoff: the report covers runs created before this instant, so a rerun of
# this script reproduces the committed exports instead of growing them.
CUTOFF = "2026-12-06T18:00:00Z"
HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"

RUN_FIELDS = (
    "databaseId,event,status,conclusion,createdAt,startedAt,updatedAt,"
    "headSha,headBranch,attempt,workflowName"
)


def gh(*args: str) -> str:
    """Run gh and return stdout; raise with stderr on failure."""
    proc = subprocess.run(["gh", *args], capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


def gh_json(*args: str):
    return json.loads(gh(*args))


def list_runs(workflow: str, extra: list[str]) -> list[dict]:
    # GitHub caps a filtered run listing at 1,000 results, so page by week.
    start = dt.date.fromisoformat(LEDGER_SINCE)
    stop = dt.date.fromisoformat(CUTOFF[:10])
    runs: dict[int, dict] = {}
    while start <= stop:
        end = min(start + dt.timedelta(days=6), stop)
        page = gh_json(
            "run", "list", "-R", REPO, "--workflow", workflow,
            "--created", f"{start.isoformat()}..{end.isoformat()}", "--limit", "1000",
            "--json", RUN_FIELDS, *extra,
        )
        if len(page) >= 1000:
            raise RuntimeError(f"{workflow} {start}..{end}: page hit the 1,000-run cap")
        runs.update({r["databaseId"]: r for r in page})
        start = end + dt.timedelta(days=1)
    kept = [r for r in runs.values() if r["createdAt"] < CUTOFF]
    return sorted(kept, key=lambda r: r["createdAt"])


JOB_CACHE: Path | None = None


def run_jobs(run_id: int) -> list[dict]:
    # Completed runs never change, so cache their jobs (the API budget is shared).
    cached = JOB_CACHE / f"{run_id}.json" if JOB_CACHE else None
    if cached and cached.exists():
        return json.loads(cached.read_text())
    data = gh_json("run", "view", str(run_id), "-R", REPO, "--json", "jobs")
    jobs = data["jobs"]
    for job in jobs:
        # A job that never got steps either was skipped or never reached a runner.
        if job["conclusion"] in ("failure", "cancelled") and not job["steps"]:
            job["annotations"] = gh_json(
                "api", f"repos/{REPO}/check-runs/{job['databaseId']}/annotations"
            )
    if cached:
        cached.write_text(json.dumps(jobs))
    return jobs


ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
STAMP = re.compile(r"^﻿?\d{4}-\d\d-\d\dT[0-9:.]+Z ?")
TEST_FAILED = re.compile(r"^test (.+?) \.\.\. FAILED\s*$")
LINT_URL = re.compile(r"rust-clippy/(?:master|stable|rust-[0-9.]+)/index\.html#(\w+)")
DENY = re.compile(r"`-D ([\w:-]+)`|#\[deny\(([\w:]+)\)\]")
ERROR_CODE = re.compile(r"^error\[(E\d{4})\]")
PY_FAIL = re.compile(r"^(?:FAIL|ERROR): (\w+) \(([\w.]+)\)")
RECIPE = re.compile(r"error: [Rr]ecipe `([\w-]+)` failed")
# Substring -> (kind, node) for failures that are not code: the race and infrastructure.
INFRA = (
    ("[rejected]", "push", "bump push rejected (non-fast-forward)"),
    ("runner has received a shutdown signal", "infra", "runner shutdown"),
    ("Temporary failure resolving", "infra", "apt or network download"),
    ("The requested URL returned error: 5", "infra", "tool download HTTP 5xx"),
)
SUMMARY_ERRORS = ("error: could not compile", "error: aborting due to", "error: Recipe",
                  "error: recipe", "error: test failed", "error: 1 target failed")


def clean_lines(text: str):
    for raw in text.splitlines():
        line = STAMP.sub("", ANSI.sub("", raw)).rstrip()
        yield line


def parse_nodes(text: str) -> list[tuple[str, str]]:
    """Return unique (kind, node) pairs that explain why a job's log failed."""
    nodes: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()

    def add(kind: str, node: str) -> None:
        if (kind, node) not in seen:
            seen.add((kind, node))
            nodes.append((kind, node))

    block_is_error = False
    block_lint: str | None = None
    block_code: str | None = None

    def close_block() -> None:
        if block_is_error:
            if block_lint:
                add("clippy" if block_lint.startswith("clippy::") else "rustc-lint", block_lint)
            elif block_code:
                add("rustc", block_code)

    recipes: list[str] = []
    for line in clean_lines(text):
        m = TEST_FAILED.match(line)
        if m:
            add("test", m.group(1))
            continue
        m = PY_FAIL.match(line)
        if m:
            add("script-test", f"{m.group(2)}")
            continue
        if line.startswith("Diff in ") or line.startswith("Error writing files:"):
            add("rustfmt", "rustfmt")
            continue
        for needle, kind, node in INFRA:
            if needle in line:
                add(kind, node)
        m = RECIPE.search(line)
        if m:
            recipes.append(m.group(1))
        starts_block = (line.startswith("error") or line.startswith("warning")) and (
            line.startswith("error:") or line.startswith("error[") or line.startswith("warning:")
        )
        is_summary = any(line.startswith(s) for s in SUMMARY_ERRORS)
        if starts_block and not is_summary:
            close_block()
            block_is_error = line.startswith("error")
            block_lint = None
            m = ERROR_CODE.match(line)
            block_code = m.group(1) if m else None
            continue
        if block_is_error and block_lint is None:
            m = LINT_URL.search(line)
            if m:
                block_lint = f"clippy::{m.group(1)}"
            else:
                m = DENY.search(line)
                if m:
                    lint = (m.group(1) or m.group(2)).replace("-", "_")
                    block_lint = lint if lint.startswith("clippy::") else f"rustc::{lint}"
    close_block()
    for recipe in recipes:
        add("recipe", recipe)
    return nodes


def job_log(job_id: int, cache: Path) -> str:
    path = cache / "logs" / f"{job_id}.log"
    if path.exists():
        return path.read_text(errors="replace")
    text = gh("api", "--allow-escape-sequences", f"repos/{REPO}/actions/jobs/{job_id}/logs")
    path.write_text(text)
    return text


def first_parent_history(bob_cli: Path) -> list[dict]:
    out = subprocess.run(
        ["git", "-C", str(bob_cli), "log", "--first-parent", "origin/master",
         f"--since={LEDGER_SINCE}T00:00:00Z", f"--until={CUTOFF}",
         "--format=%H%x09%cI%x09%s"],
        capture_output=True, text=True, check=True,
    ).stdout or ""
    rows = []
    for line in out.splitlines():
        sha, committed, subject = line.split("\t", 2)
        kind = re.match(r"^(\w+)(\([^)]*\))?(!)?:", subject)
        rows.append({
            "sha": sha,
            "committed_at": committed,
            "type": kind.group(1) if kind else "other",
            "breaking": bool(kind and kind.group(3)),
        })
    return sorted(rows, key=lambda r: r["committed_at"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bob-cli", type=Path, required=True)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/us4"),
                        help="cache for job JSON (jobs/) and failed-job logs (logs/)")
    parser.add_argument("--offline", action="store_true",
                        help="reuse the committed run listings and the cache; no listing calls")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()
    global JOB_CACHE
    RAW.mkdir(parents=True, exist_ok=True)
    JOB_CACHE = args.cache / "jobs"
    for sub in ("jobs", "logs"):
        (args.cache / sub).mkdir(parents=True, exist_ok=True)

    if args.offline:
        release_runs = json.loads((RAW / "release_runs.json").read_text())
        push_runs = json.loads((RAW / "master_push_ci_runs.json").read_text())
    else:
        releases = gh_json("release", "list", "-R", REPO, "-L", "50",
                           "--json", "tagName,name,publishedAt,isLatest")
        (RAW / "releases.json").write_text(json.dumps(releases, indent=1) + "\n")
        release_runs = list_runs("release.yml", [])
        push_runs = list_runs("ci.yml", ["--branch", "master", "--event", "push"])
        (RAW / "release_runs.json").write_text(json.dumps(release_runs, indent=1) + "\n")
        (RAW / "master_push_ci_runs.json").write_text(json.dumps(push_runs, indent=1) + "\n")
    print(f"release runs {len(release_runs)}, master push CI runs {len(push_runs)}",
          file=sys.stderr)

    wanted = [r["databaseId"] for r in release_runs]
    wanted += [r["databaseId"] for r in push_runs if r["conclusion"] == "failure"]
    with cf.ThreadPoolExecutor(args.workers) as pool:
        jobs = dict(zip(wanted, pool.map(run_jobs, wanted)))
    release_ids = {r["databaseId"] for r in release_runs}
    (RAW / "release_run_jobs.json").write_text(json.dumps(
        {str(k): v for k, v in jobs.items() if k in release_ids}, separators=(",", ":")) + "\n")
    (RAW / "master_push_ci_failed_jobs.json").write_text(json.dumps(
        {str(k): v for k, v in jobs.items() if k not in release_ids}, separators=(",", ":")) + "\n")

    failed = []
    for run_id, run_jobs_ in jobs.items():
        for job in run_jobs_:
            if job["conclusion"] == "failure" and job["steps"]:
                failed.append((run_id, job))
    print(f"parsing {len(failed)} failed job logs", file=sys.stderr)

    def parse(item):
        run_id, job = item
        try:
            text = job_log(job["databaseId"], args.cache)
        except RuntimeError as err:
            return run_id, job, [("unavailable", str(err)[:120])]
        return run_id, job, parse_nodes(text)

    workflow_of = {r["databaseId"]: "release.yml" for r in release_runs}
    workflow_of.update({r["databaseId"]: "ci.yml push" for r in push_runs})
    created_of = {r["databaseId"]: r["createdAt"] for r in release_runs + push_runs}
    with cf.ThreadPoolExecutor(args.workers) as pool, \
            (RAW / "failed_job_nodes.csv").open("w", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["workflow", "run_id", "run_created_at", "job_id", "job",
                         "failed_step", "kind", "node"])
        rows = []
        for run_id, job, nodes in pool.map(parse, failed):
            step = next((s["name"] for s in job["steps"] if s["conclusion"] == "failure"), "")
            for kind, node in nodes or [("unparsed", step)]:
                rows.append([workflow_of[run_id], run_id, created_of[run_id],
                             job["databaseId"], job["name"], step, kind, node])
        rows.sort(key=lambda r: (r[2], r[1], r[4], r[6], r[7]))
        writer.writerows(rows)

    history = first_parent_history(args.bob_cli)
    with (RAW / "master_first_parent.csv").open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["sha", "committed_at", "type", "breaking"])
        writer.writeheader()
        writer.writerows(history)
    print("done", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
