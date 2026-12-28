#!/usr/bin/env python3
"""Is a release overdue? Draft check for a standing release task. It only reads.

    release_overdue.py bob-cli --repo <bob-cli checkout>
    release_overdue.py sase --repo <sase checkout>

Prints one JSON object. Exit 0: up to date, paused, or nothing to ship.
Exit 1: overdue, so start a run. Exit 2: could not tell, so start nothing.
"""

import argparse
import datetime as dt
import json
import re
import subprocess
import sys
import urllib.request

RELEASABLE = re.compile(r"^(feat|fix|perf|revert)(\(.+\))?!?:|^[a-z]+(\(.+\))?!:")
RULES = {
    "bob-cli": {"github": "bobs-org/bob-cli", "days": 4, "source": "github"},
    "sase": {"github": "sase-org/sase", "days": 8, "source": "pypi"},
}


def run(*cmd):
    return subprocess.run(
        cmd, check=True, capture_output=True, text=True, timeout=60
    ).stdout.strip()


def when(text):
    parsed = dt.datetime.fromisoformat(text.replace("Z", "+00:00"))
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)


def newest_github(repo):
    rows = json.loads(run("gh", "api", f"repos/{repo}/releases?per_page=30"))
    rows = [
        (when(r["published_at"]), r["tag_name"])
        for r in rows
        if not r["draft"] and not r["prerelease"]
    ]
    return max(rows)


def newest_pypi(name):
    request = urllib.request.Request(
        f"https://pypi.org/pypi/{name}/json", headers={"User-Agent": "release-check"}
    )
    with urllib.request.urlopen(request, timeout=30) as reply:
        files = json.load(reply)["releases"]
    return max(
        (when(f[0]["upload_time_iso_8601"]), f"v{version}")
        for version, f in files.items()
        if f
    )


def check(name, checkout):
    rule = RULES[name]
    source = newest_github if rule["source"] == "github" else newest_pypi
    released, tag = source(rule["github"] if rule["source"] == "github" else name)
    run("git", "-C", checkout, "fetch", "--quiet", "--tags", "origin", "master")
    log = run("git", "-C", checkout, "log", "--format=%s", f"{tag}..origin/master")
    waiting = sum(bool(RELEASABLE.match(line)) for line in log.splitlines())
    age = (dt.datetime.now(dt.timezone.utc) - released).total_seconds() / 86400
    paused = False
    if name == "bob-cli":
        # Same fail-closed rule as tools/release/train_guard.py: anything but "false" is paused.
        paused = (
            run("gh", "variable", "get", "RELEASES_PAUSED", "-R", rule["github"])
            != "false"
        )
    return {
        "package": name,
        "newest": tag,
        "released": released.date().isoformat(),
        "days_since": round(age, 1),
        "limit_days": rule["days"],
        "waiting": waiting,
        "paused": paused,
        "overdue": bool(waiting and age > rule["days"] and not paused),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("package", choices=sorted(RULES))
    parser.add_argument("--repo", required=True, help="a checkout with an origin remote")
    args = parser.parse_args()
    try:
        result = check(args.package, args.repo)
    except (subprocess.SubprocessError, OSError, ValueError, KeyError) as error:
        print(f"could not tell: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result))
    return 1 if result["overdue"] else 0


if __name__ == "__main__":
    sys.exit(main())
