# How often does `bob tick` run `bob task tidy`?

_As of 2026-11-29 (bob-cli `master` at `e3933f25`)._

## Short answer

**Never.** `bob tick` has no `task tidy` step, so how often cron calls `bob tick`
makes no difference. `bob task tidy` runs only when you type it.

- **Tick runs a fixed list of seven commands, and tidy is not one of them.** The list
  is `STEPS` in `src/native/tick/catalog.rs`: snooze, gcal, gmail, gkeep, refs,
  projects, tasks.
- **Config cannot add tidy.** `tick.steps` accepts only names from that list. Any other
  name stops tick with `tick.steps.<name>: unknown step` (`src/native/tick/config.rs`).
- **None of tick's steps calls tidy indirectly.** The `tasks` step runs
  `bob task reconcile`, which updates statuses but never reorders task blocks. The docs
  say so directly: _"Nothing else ever reorders a block: no writer, no
  `bob task reconcile`, and no background pass"_ (`docs/task-requirements.md` §3.4).
- **This is deliberate.** Tidy is described as _"the explicit, on-request repair of
  layout drift."_ Hand edits in Obsidian are _"never reshuffled"_ automatically.

## The picture

```mermaid
---
title: "Does bob tick ever run bob task tidy?"
accTitle: "bob tick steps versus bob task tidy"
accDescr: "bob tick runs seven fixed child commands; none is bob task tidy. Task tidy runs only when a person invokes it."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TB
  subgraph TICK["bob tick · fixed 7-step catalog"]
    direction TB
    S1["`**1 snooze** · every 5m<br/>bob snooze wake`"]
    S2["`**2 gcal** · every 1h<br/>bob gcal sync`"]
    S3["`**3 gmail** · every 1h<br/>bob gmail sync`"]
    S4["`**4 gkeep** · manual<br/>bob gkeep pull`"]
    S5["`**5 refs** · every 15m<br/>bob ref scan -w`"]
    S6["`**6 projects** · every 15m<br/>bob projects sync`"]
    S7["`**7 tasks** · every 15m<br/>bob task reconcile`"]
    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7
  end
  subgraph MANUAL["Only on request"]
    direction TB
    YOU["`**You**<br/>type the command`"]
    TIDY["`**bob task tidy**<br/>dry run by default · -a applies`"]
    YOU -->|"runs"| TIDY
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class S1,S2,S3,S4,S5,S6,S7 focus
  class TIDY outcome
  class YOU muted
  style TICK fill:none,stroke:#3B78C2
  style MANUAL fill:none,stroke:#2E7D4F
```

_Figure 1. Arrows inside tick show the fixed run order. Each step runs only when its own
interval is due. No arrow leads from tick to `bob task tidy`. Its only trigger is a
person running it._

## What tick does run, and how often

These are the defaults. You can override each one in `~/.config/bob/config.yml` under
`tick.steps` with an interval from `5m` to `7d`, or with `manual` or `off`.

| # | Step | Child command | Default cadence | Reorders task blocks? |
| -: | --- | --- | --- | :-: |
| 1 | `snooze` | `bob snooze wake -q -f json` | every 5 min | no |
| 2 | `gcal` | `bob gcal sync -q -f json` | every 1 h | no |
| 3 | `gmail` | `bob gmail sync -q -f json` | every 1 h | no |
| 4 | `gkeep` | `bob gkeep pull -f json` | manual | no |
| 5 | `refs` | `bob ref scan -w -f json` | every 15 min | no |
| 6 | `projects` | `bob projects sync -f json` | every 15 min | no |
| 7 | `tasks` | `bob task reconcile --retry-timeout 120 -f json` | every 15 min | no |
| — | ~~`tidy`~~ | ~~`bob task tidy`~~ | **not in catalog** | — |

The live `bob tick --status` table on apollo lists the same seven steps and nothing
else.

## Where the tidy logic does run

The layout engine behind tidy is `plan_tidy` (`src/native/task_block_layout/tidy.rs`).
It has exactly three call sites. Something you did starts each one, and tick reaches
none of them:

| Caller | Scope | Who starts it |
| --- | --- | --- |
| `bob task tidy` | Every open `#task` block in scope | You |
| Capture: `canonicalize_new_req_block` | Only the new block being written, and only when it owns a requirement (the "first-req scoop") | You, by capturing |
| `bob task split` (carry) | The split task's block | You |

I searched every module behind tick's seven steps (`snooze`, `gcal`, `gmail`, `gkeep`,
`ref_library`, `projects`, and `task_status_hooks`) for `task_tidy`, `task_block_layout`,
`task_split`, `capture::plan`, and `capture_project_note`. The only match was a code
comment in `task_status_hooks/reconcile/apply.rs`.

## A look-alike that does run on a schedule

`bob nightly` runs a **records** step, `records::tidy::nightly_step`. That code tidies
Record Notes. It is not `bob task tidy`, and `bob nightly` is a separate command from
`bob tick`. Nightly's steps are vault-sync, task archive, prose notes, period notes,
areas, projects, notebooks, albums, records, and a final vault-sync. None of them
reorders the children inside an open task's block. Task archive moves whole done and
canceled tasks out of their notes. It does not reorder open blocks.

## If you want tidy to run automatically

Today you would need a separate cron entry, such as `bob task tidy -a`. Tick cannot be
configured to run it. Adding tidy to tick would change the code, because it would add a
new entry to `STEPS`. It would also reverse the documented rule that block order is
_"never a silent reorder."_

## Sources

- `src/native/tick/catalog.rs`: the `STEPS` list, with each step's argv, default
  cadence, and time ceiling
- `src/native/tick/config.rs`: `Config::parse`, which rejects unknown step names
- `src/runner.rs`: `task tidy` → `NativeCommand::TaskTidy`; `task reconcile` →
  `NativeCommand::TaskStatusHooks`
- `src/native/task_tidy/mod.rs`, `src/native/task_block_layout/tidy.rs`: callers of
  `tidy_note` and `plan_tidy`
- `src/native/nightly.rs`: nightly step list, including `records::tidy::nightly_step`
- `docs/tick.md`: "Steps and defaults" and "Configuration"
- `docs/task-requirements.md`: §3 "The NOTES rule" and §3.4 "Tidying task blocks"
