# Ranked real-bug task beads for a sequential epic

Researcher: `research.6i.grk` (independent swarm member).
Project: `bob-cli`.
Query time: 2026-12-12.
Trees checked: bob-cli `9ce4b7f3`, bob-plugins `27ad994a`, bob-mac-capture `b2e9b35e`, installed `bob 0.8.0`, live vault `~/bob`.

## Question

Which open task beads are **real product bugs** that a planner-created epic should fix, one phase after another, in a ranked list of at most ten?

## Method

1. Listed every task bead with `sase bead list -t task -s all -n 0 -f json` (798 tasks).
2. Restricted ranking to `task_type=bug` in `ready` or `open` (108 beads). Flakes, CI failures, features, memory notes, and snoozed work were scored separately and kept out of the ten unless the description itself is a user-visible product defect with a still-present mechanism.
3. Ranked candidates by **user-visible or vault-integrity impact**, then by **independent confirmation on today's trees**, then by size (small/medium fit sequential phases; large unlocalized work was deferred).
4. Audited `sase bead read` on 30 candidates. Rechecked claimed locations in bob-cli, bob-plugins, and bob-mac-capture. Live-reproduced six capture/vault claims against installed `bob 0.8.0` and `~/bob`.
5. Cited `decisions:consumption-keeps-notes-and-recorded-time` for the reconcile data-loss case.

Peer swarm reports were not read.

## Corpus

| Slice | Count |
|---|---|
| All task beads | 798 |
| Ready | 404 |
| Closed | 379 |
| Snoozed | 14 |
| Open draft | 1 |
| Ready/open `bug` | **108** |
| Ready `ci` | 40 |
| Ready `flake` | 33 |
| Ready `feature` | 185 |
| Ready `memory` | 38 |

Plus-one counts on ready bugs are thin: one bead at +5 (`bob-cli-cd`), one at +3, two at +2, and the rest at 0–1. Corroboration is a recurrence signal. Ranking still requires a still-present defect.

## Inclusion rule

A bead enters the ten when all of these hold:

- Status is `ready` (or a still-open draft with a concrete defect).
- `task_type` is `bug`.
- The claimed mechanism is still in today's source or a live command reproduces it.
- Impact is vault integrity, capture/editor honesty, daily GTD surfaces, or host-overwrite of deployed plugins.
- Size is small or medium, so one sequential phase can finish it.

A bead stays out of the ten when it is already fixed on master, is a flake or stale test, is docs-only, is an investigation without a localized cause, or is a SASE-host/chezmoi operations defect that this bob-cli epic cannot land.

## Ranked ten

Recommended epic phase order equals this rank order. None of the ten has a hard bead-level dependency on another; the order is impact then cluster locality (vault writers, then capture parser/editor, then mail/briefs/deploy).

![What is the sequential fix order?](real_bug_task_beads_ranked__grk.png)

**Figure 1.** Sequential phase order for the ten beads. Left column is phases 1–5 (vault integrity, then the first capture fixes). Right column is phases 6–10 (remaining capture editor gaps, Gmail list, Rotten Log walkers, vault plugin ignore). Rendered size: 514.2 × 481 px; fit scale 100%. Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`.

| Rank | Bead | Size | +1 | Surface | Confirmation |
|---|---|---|---|---|---|
| 1 | `bob-cli-v8` | medium | 0 | `bob task reconcile` | Source + accepted decision |
| 2 | `bob-cli-j7` | medium | 0 | `bob projects sync` | Source + live vault parents |
| 3 | `bob-cli-t4` | medium | 0 | task tidy / `%c` | Source |
| 4 | `bob-cli-ws` | medium | 0 | capture-parse / Mac | Live `bob capture-parse` |
| 5 | `bob-cli-jp` | small | 0 | capture-rewrite | Live `bob capture-rewrite` |
| 6 | `bob-cli-t3` | small | 0 | capture-parse vs execute | Live parse vs dry-run |
| 7 | `bob-cli-pe` | medium | 0 | capture-complete | Live `bob capture-complete` |
| 8 | `bob-cli-ic` | small | 0 | `bob gmail list -r` | Source |
| 9 | `bob-cli-rx` | small | 0 | `bob periods brief` | Source |
| 10 | `bob-cli-cd` | small | 5 | vault `.gitignore` | Live `git ls-files` |

### 1. `bob-cli-v8` — reconcile deletes authored Pomodoro notes

`src/native/task_status_hooks/structure.rs` (lines 208–240) still comments “Cancellation owns the complete list-item subtree” and does `deleted_lines.extend(bullet.line_index..bullet.end_line)` for every open-Pomodoro bullet whose links are all canceled. Authored child notes under that bullet go with it.

`decisions:consumption-keeps-notes-and-recorded-time` already rejects that cleanup: a consumed link-only bullet with authored notes must keep the notes. Closed sibling `bob-cli-7q` covered blocked-link consumption; this canceled-reference pass is the remaining hole. Silent vault data loss on `bob task reconcile` after a hand/mobile/Tasks cancel.

Phase: keep-notes (or keep-and-relabel) in the canceled-reference pass; add a fixture with a canceled link plus a child note; update `docs/task-status-hooks.md` if it still describes the drop.

### 2. `bob-cli-j7` — `[[love.md|love]]` parents never join the project graph

`wikilink_target` → `wikilink_ref_from_inner` takes the last path component **with** the `.md` suffix (`love.md`). Project `link_name` uses `file_stem` (`love`). Those strings never match.

Live vault, 2026-12-12:

- `~/bob/_templates/new_note.md` writes `[[${path}|${linkText}]]` where `path` still has `.md`.
- `family.md` and `vacation.md` have `parent: "[[love.md|love]]"`.
- `haircut.md` has `parent: "[[body.md|body]]"`.
- `groceries.md` has `parent: "[[eat.md|eat]]"`.

Typed areas created from the template sit off the parent graph. Strip a trailing `.md` in `wikilink_ref_from_inner` (and keep `wikilink_path_target` path-preserving), then add a `[[stem.md|stem]]` parent fixture.

### 3. `bob-cli-t4` — a `#task` token without a checkbox is treated as a nested task

`classify_direct_children_by_filter` passes `|_| Some(true)` for every child. Any list-item body token equal to the global filter becomes `TaskChildKind::NestedTask`. `task_block_layout.rs` uses that classifier; `is_loose_note` is only `TaskChildKind::Authored`; `scoop_loose_notes` therefore leaves `hello #task` outside `**Notes**`.

Clipboard `%c` rows and typed notes that mention `#task` without a checkbox escape the Notes drawer and leave tidy debt. Require a checkbox (the same rule Obsidian Tasks uses) before classifying a nested task, and check the TypeScript twins in bob-plugins.

### 4. `bob-cli-ws` — lone `@notebook` reports `notebook_holds_no_tasks`

Live, installed `bob 0.8.0`:

```text
bob capture-parse -f json -- '@python'
```

returns `mode: notebook_note`, `needs: []`, and an **error** diagnostic `notebook_holds_no_tasks` (“python.md is a notebook and holds no tasks — use its owner @dev”). `@python note` is clean.

The editor treats a bodyless `@<notebook>` as an empty task-list header and runs `notebook_task_route_error`. Mac Capture shows that error as soon as the user accepts a notebook row. `awaits_first_notebook_note` in `auto_apply.rs` already special-cases this diagnostic. Report a `notebook_note` need instead; delete the exception once tests stay green.

### 5. `bob-cli-jp` — mid-line `^` / `:` on a transfer source rewrites `+id` away

Live:

```text
bob capture-rewrite -c 13 -f json -- '@inbox+bench^ > @db'
# text: "@inbox^bench > @db", rule: switch_block_id_separator
```

`switch_block_id_separator` in `rewrite.rs` runs the `transfer_claims_marker` guard only when `trigger == b'.'`. Typed `^` or `:` skip it, so a valid transfer becomes `transfer_source_marker`. Help and `docs/capture.md` already promise those keys stay literal after a transfer `+id`. Run the guard for every non-`+` trigger when the separator is `+`, and add the mid-line source cases to the transfer-literal unit test.

### 6. `bob-cli-t3` — `%f` / `%o` on a multi-note existing-task item parse clean and execute dirty

Live:

- `bob capture-parse -f json -- $'@bob+gap-time %f\n- a'` → `ok: true`, empty `diagnostics`, empty `needs`.
- `bob capture --dry-run -f json --` same input → `ok: false`, “`%f` marks a new task fresh; this item edits an existing task”.

Mac Capture and the `%` menu therefore treat the draft as valid until submit. Mirror the existing `%s` / `%p` multi-note editor diagnostics onto `%f` / `%o`, with a coded refusal.

### 7. `bob-cli-pe` — child-line `&` / `*` / `~` / `@` open no picker

Live, cursor at end of `  - note &wo` under `@work\n- task one`:

```text
bob capture-complete -f json -c 29 -- $'@work\n- task one\n  - note &wo'
# context: null, candidates: []
```

`completion_field_at_with` drops nested lines with no earlier first-level authored item (`has_previous_first_level_authored_item`). A task-list item's children sit at raw level 2, so every one of them looks like an orphan. Execution accepts the completed `&note:block-id` form. Admit those child lines for parent-task selectors and emit a matching `needs` entry from capture-parse.

### 8. `bob-cli-ic` — `bob gmail list -r` dies on the first unreadable thread

`list.rs` calls `search_peek::remote_message_count(...)?` inside the per-row loop. `remote_message_count` returns `Err` on a deleted Gmail thread or identity mismatch. One bad saved note fails the entire listing, which is the only way to see which mail notes have fallen behind. Continue on per-row errors, record a skip, and keep the rest of the page.

### 9. `bob-cli-rx` — Rotten Log walkers never leave the log and pick the oldest reason

`periods/brief.rs` `rotten_entries_as_of` (~2024–2053) sets `in_rotten = true` on `ROTTEN LOG` and never clears it. A later sibling `SCHEDULE LOG` / `WORK LOG` / `CANCEL LOG` / `REOPEN LOG` at deeper indent is swallowed as Rotten keeps. The “latest reason” assignment is last-seen; Rotten Logs are newest-first, so last-seen is the oldest entry.

Period briefs can push a task over the ≥3 “kept” threshold and show a stale reason. Reset `in_rotten` on a sibling managed-log marker; read the first dated entry as latest; add a newest-first fixture with a sibling log after Rotten.

### 10. `bob-cli-cd` — custom-plugin ignore list still misses `bob-emoji`

The bead title names `bob-articles`. That folder **is** ignored today (`.gitignore:81`; `git check-ignore` matches `main.js`). The live hole is the same hand-maintained list:

```text
git ls-files .obsidian/plugins/bob-emoji
# data.json, main.js, manifest.json, styles.css
git check-ignore -v .obsidian/plugins/bob-emoji/main.js
# (no match)
```

Five independent +1s (2026-11-12 through 2026-12-01) reproduce `bob-emoji` as tracked. Each host's `bob plugins sync` can vault-commit those four files and overwrite another host's deploy. Phase scope: add `.obsidian/plugins/bob-emoji/` to the custom-plugin ignore block and untrack in **one coordinated** athena/apollo/mac step (the original close note is the runbook). A later follow-up can generate the ignore block from deployed plugin ids so the next plugin cannot repeat this.

This phase needs a vault-sync gate. It is still a bob-cli project task, and it is the only ready bug with five corroborations.

## Sequential epic shape

Ten phases, one bead each, in rank order. All are small or medium.

| Phase | Bead | Likely repo | Gate |
|---|---|---|---|
| 1 | `bob-cli-v8` | bob-cli | `just check` + reconcile fixture |
| 2 | `bob-cli-j7` | bob-cli | projects scan/sync tests |
| 3 | `bob-cli-t4` | bob-cli (+ plugin twin if present) | tidy/`%c` tests |
| 4 | `bob-cli-ws` | bob-cli | `capture-parse` + route-scope tests |
| 5 | `bob-cli-jp` | bob-cli | capture-rewrite unit test |
| 6 | `bob-cli-t3` | bob-cli | capture-parse vs capture dry-run |
| 7 | `bob-cli-pe` | bob-cli | capture-complete + capture-parse needs |
| 8 | `bob-cli-ic` | bob-cli | gmail list unit with one failing thread |
| 9 | `bob-cli-rx` | bob-cli | periods brief fixtures |
| 10 | `bob-cli-cd` | vault `~/bob` | coordinated ignore + untrack; `bob plugins list` |

Phases 4–7 share capture-language code. Running them back-to-back keeps that context in one epic without requiring parallel workers. Phase 10 is last because it is a cross-host vault mutation.

## Near-misses (confirmed, left out of the ten)

| Bead | Why it is real | Why it is outside the ten |
|---|---|---|
| `bob-cli-oi` | `successorShakeRow` returns when `querySelector` **is** a function (inverted guard). Confirmed in bob-plugins `206d-successor-picker-verdict-render.js:216`. | Tiny UX; no data loss. Cheap add-on if a plugin phase has slack. |
| `bob-cli-hw` | Live: `x=build@3-1` teaches `x=build3=-1`, which then errors as “not a task list”. | Retired `@` timing; low frequency. |
| `bob-cli-o7` / `bob-cli-o8` | Nested-list Live Preview regex; copy-chip fence closer ignores indented `` ``` ``. | Plugin polish; payload loss is rare. |
| `bob-cli-qs` (+2) | Reading-view Today 🍅 never appears in real Obsidian; Live Preview is fine. | Large, root cause unlocalized. Pair later with `bob-cli-gi` / `bob-cli-sv`. |
| `bob-cli-g2` | Titled Keep 💡 badges still match only `"Open in Google Keep"`; Ctrl+L captures through the first `)`. | Large; provenance parser and migrate-tasks must move together. |
| `bob-cli-k4` | Stale Gmail Reply drafts cannot be retargeted or discarded. | Large compose state machine. |
| `bob-cli-wn` | Local PDF intake still uses `lopdf::Document::load`. | Medium; needs a fallback loader, higher implementation risk. |

## Already fixed or out of scope

**`bob-cli-tp` is already fixed.** bob-mac-capture `b05e8c2f` (2026-12-03, same day as the bead) added `decodeIfPresent(Bool.self, forKey: .running) ?? false` on `CaptureGapNoteBead`. The bead's exact patch is on master. Close it as `done`; it does not need a phase.

Out of this epic's reach:

- Flakes (`bob-cli-3w` +36, `bob-cli-m1` +13, `bob-cli-fz` +12, and 30 others) — test isolation, not product defects.
- CI hygiene (`bob-cli-x6` glossary drift, `bob-cli-tf` clippy, `bob-cli-x3` stale book-birth assertions, `bob-cli-ul` pandoc 3.1.3).
- Docs-only (`bob-cli-l6`, `bob-cli-uu`, `bob-cli-wq`).
- SASE host / chezmoi (`bob-cli-gy` plan-archive leak into `~/bob/sdd/plans/`, `bob-cli-wv` apollo `settings.json`, `bob-cli-ew` gcal writer label, `bob-cli-sj` attachment outbox).
- Open draft `bob-cli-hh` (Mac numeric close lists) — still `open`, not triaged `ready`.
- Large “investigate” beads (`bob-cli-wl` daily-note renames, `bob-cli-ug` stale release binaries, `bob-cli-ge` fixture audit).

## Risks for the planner

- **Phase 10 (`bob-cli-cd`)** mutates vault git across three hosts. A one-host `git rm --cached` deletes plugin files on the other hosts at their next pull. The original close note already has the coordinated runbook.
- **Installed `bob 0.8.0` vs workspace `9ce4b7f3`.** Live capture repros used the installed binary. Source reads used the workspace tree. Both still showed the capture defects.
- **Active epics.** Fifteen plan beads are `in_progress`. None of the ten is an obvious child of those epics; `bob-cli-w6` (named parent for queued capture refs) is adjacent to capture routing and should be named in the plan so workers do not fight it.
- **Plugin twins.** `bob-cli-t4` may need a matching classifier change in bob-plugins. Treat that as part of phase 3, still sequential.

## Sources

- `sase bead list -t task -s all -n 0 -f json` (798 tasks, 2026-12-12).
- `sase bead read` on `bob-cli-v8`, `tp`, `ws`, `j7`, `ic`, `g2`, `cd`, `qs`, `jp`, `t4`, `oi`, `o7`, `wn`, `gy`, `sv`, `k4`, `rx`, `pe`, `hw`, `st`, `t3`, `wp`, `se`, `p7`, `fm`, `gi`, `o8`.
- bob-cli `src/native/task_status_hooks/structure.rs`, `projects/scan.rs`, `projects/output.rs`, `task_children.rs`, `task_block_layout.rs`, `capture_language/{rewrite,notebook,completion}.rs`, `gmail/list.rs`, `gmail/search_peek.rs`, `periods/brief.rs`, `gkeep/render.rs`, `gap_notes/offer.rs`.
- bob-plugins `plugins/bob-navigation-hotkeys/src/206d-successor-picker-verdict-render.js`, `plugins/bob-chips/src/050-live-preview.js`.
- bob-mac-capture `Sources/CaptureCore/GapNoteModels.swift` (custom decoder at `b05e8c2f`).
- Live vault `~/bob/.gitignore`, `git ls-files .obsidian/plugins/bob-emoji`, `~/bob/_templates/new_note.md`, parent frontmatter on `family.md` / `vacation.md` / `haircut.md` / `groceries.md`.
- Live CLI: `bob capture-parse`, `bob capture-rewrite`, `bob capture --dry-run`, `bob capture-complete`.
- `sase memory read decisions:consumption-keeps-notes-and-recorded-time`.
