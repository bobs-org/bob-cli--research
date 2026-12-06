# Data for the release-train recovery report

Everything the report and its figures quote regenerates from the files here.

| Path                      | What it holds                                                                                                                                                                                                     |
| ------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `raw/release_runs.json`   | Every `release.yml` run since 2026-11-05 (`gh run list`), cut off at 2026-12-06T18:00Z                                                                                                                            |
| `raw/release_run_jobs.json` | Jobs and steps of each of those runs, with check-run annotations for jobs that never started a step                                                                                                            |
| `raw/master_push_ci_runs.json` | Every `ci.yml` push run on master in the same window                                                                                                                                                       |
| `raw/master_push_ci_failed_jobs.json` | Jobs and steps of every failed push run                                                                                                                                                             |
| `raw/failed_job_nodes.csv` | Failing nodes parsed from the 930 failed-job logs: tests (`test X ... FAILED`), gated clippy and rustc lints, rustfmt, script tests, rejected pushes, and network or runner loss. The logs themselves (over 1 GB) are not committed |
| `raw/master_first_parent.csv` | First-parent master commits since 2026-11-05: SHA, committer time, Conventional Commit type, breaking flag                                                                                                    |
| `raw/releases.json`       | `gh release list`                                                                                                                                                                                                 |
| `derived/*.csv`           | The table view of every figure                                                                                                                                                                                    |
| `derived/stats.json`      | Every number the report quotes                                                                                                                                                                                    |

## Regenerate

From the report directory, with an authenticated `gh`, a bob-cli checkout, librsvg
(`rsvg-convert`), Node (for `npx @mermaid-js/mermaid-cli@12.0.0`), Chrome, and Pillow:

```bash
python3 data/collect.py --bob-cli <bob-cli checkout>   # gh exports; caches jobs and logs in /tmp/us4
python3 data/collect.py --bob-cli <bob-cli checkout> --offline   # re-parse logs from the cache only
python3 data/derive.py                                   # data/derived/*.csv and stats.json
python3 data/charts.py                                   # figures/fig1-fig5 (.svg and .png)
bash data/render_diagrams.sh                             # figures/fig6a, fig6b, fig7 from figures/*.mmd
google-chrome --headless=new --no-sandbox --hide-scrollbars --force-device-scale-factor=1 \
  --window-size=1100,1800 --screenshot=/tmp/infographic.png "file://$PWD/data/infographic.html"
python3 data/trim_png.py /tmp/infographic.png bob_cli_release_train_recovery_infographic.png
```

`collect.py` caches completed runs' jobs and every failed-job log, because a cold run
makes roughly 1,400 API calls against the shared hourly budget of 5,000. Rerun it with
`--offline` after changing the log parser.
