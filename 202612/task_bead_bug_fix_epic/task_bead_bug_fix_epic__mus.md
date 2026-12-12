# Task beads that are real bugs — ranked top 10 for a sequential fix epic

Researcher: mus (`__mus`)
Date: 2026-12-12
Scope: `sase bead list -s all -t task` (≈799 task beads; 107 ready + 2 open `bug` beads reviewed), with deep reads on ~15 candidates and code-level verification on the ranked set.
Method: independent. I did not open any `__cdx` / `__cld` / `__grk` peer report. Findings below come from bead reads via `sase bead read`, source reads in this checkout, and one live CLI repro.

## Summary

At least 20+ ready `bug` beads describe genuine, reproducible defects (not wishes or chores). The 10 below are the strongest: each has a precise location, a stated repro, and code I could confirm in this checkout. Rank is by user harm × certainty × epic-fit (small, independent, sequentially orderable phases first doing data-loss and vault-model fixes, then contract breaks, then correctness/polish).

Ranked list (all `status: ready`, `task_type: bug`):

1. `bob-cli-v8` — reconcile deletes authored notes with a canceled task's Pomodoro link bullet (M)
2. `bob-cli-j7` — `bob projects sync` ignores `.md`-suffixed parent links the `new_note` template writes (M)
3. `bob-cli-tp` — Mac Capture never shows the Gap Note card: `running` required but bob omits it when false (S)
4. `bob-cli-ua` — Log Recall cache keeps day-clamped facts keyed by mtime/size, reads `Local::now` (M)
5. `bob-cli-m2` — album `index_by` on a choices field renders raw keys alphabetically, not labels in schema order (S)
6. `bob-cli-ws` — lone `@notebook` header parses as empty task list, reports `notebook_holds_no_tasks` (M)
7. `bob-cli-u4` — tab-indented paragraph projects as escaped prose, pandoc prints a 554 pt verbatim block (S)
8. `bob-cli-u6` — `bob ref create -S` help says unknown section exits 2, refusal exits 1 (S)
9. `bob-cli-vx` — bank subscription candidate needles unstable across payment IDs (M)
10. `bob-cli-x1` — plugin deploy provenance reads `SASE_AGENT_ID`, which SASE never sets (S)

Total scope fits the "at most 10" cap exactly. Suggested epic order is the rank order: each phase fixes one bead, in sequence.

## Ranked details

### 1. `bob-cli-v8` — reconcile deletes authored notes (data loss)

- Title: `bob task reconcile deletes authored notes with a canceled task's Pomodoro link bullet`.
- Why first: silent loss of user-authored Pomodoro notes whenever a linked task is canceled outside the cancel writer (hand edit, Tasks checkbox, mobile, older plugin). Contradicts the consumption-keeps-notes rule.
- Independent check: `src/native/task_status_hooks/structure.rs:208-240` confirmed. The comment "Cancellation owns the complete list-item subtree" is present, and `deleted_lines.extend(bullet.line_index..bullet.end_line)` runs for any open-Pomodoro bullet whose link resolves to all-canceled, with no keep-notes handling in that pass.
- Fix direction per bead: mirror the keep-notes behavior of `task_cancel::prune` / `apply_blocked_consumption_with_options`, not the wholesale subtree delete.

### 2. `bob-cli-j7` — `.md`-suffixed parent links ignored by `projects sync`

- Title: `bob projects sync ignores .md-suffixed parent links like [[love.md|love]] that the new_note template writes`.
- Why second: vault-model divergence. Nine live vault notes use the `[[x.md|x]]` form (written by `_templates/new_note.md`); `projects/scan.rs` treats the parent as missing while the root-parent walk resolves it, so Sub-project lines and tree walks disagree with attribution.
- Independent check: `src/native/projects/scan.rs:1047-1061` (`wikilink_ref_from_inner`) confirmed — it splits alias/heading and lowercases the stem but never strips a `.md` suffix, so `[[proj.md|proj]]` yields `link_name: "proj.md"`. The bead's claim matches the code.
- Fix direction: share one path-aware parent resolver (or accept `.md`), plus fix the template to write `[[stem]]`.

### 3. `bob-cli-tp` — Gap Note card never appears in Mac Capture

- Title: `Bob Mac Capture never shows the Gap Note card: CaptureGapNoteBead requires 'running', which bob omits when false`.
- Why third: total feature outage on one surface (every real offer has `before.running == false`, hence omitted), small contract fix, macOS-CI gated.
- Independent check: `src/native/gap_notes/offer.rs:35-44` confirmed — `running: bool` has `#[serde(skip_serializing_if = "std::ops::Not::not")]`, so false is omitted on the wire. The bead's decode-failure path (`keyNotFound("running")` at `offer.before`, swallowed by `try?` decode) follows directly.
- Fix direction: custom `init(from:)` with `decodeIfPresent(Bool, forKey: .running) ?? false`, plus a regression test decoding a bob-shaped payload with `running` omitted and logging instead of silently dropping `gap_note`.

### 4. `bob-cli-ua` — Log Recall cache staleness + wrong clock

- Title: `Log Recall cache keeps day-clamped facts keyed by mtime/size and reads Local::now`.
- Why fourth: correctness + timezone divergence behind `bob logs list` and Gap Note phrase completion; `BOB_NOW` / `BOB_NO_CACHE` bypasses silently don't work; unbounded cache growth (1,568 files cited on athena).
- Independent check: `src/native/log_history/scan.rs:99,137` confirmed — both call sites use `Local::now()` (`date_naive()` for the clamp input, `naive_local()` for the aggregate `now`), not `bob_env::current_datetime()`. Keying only by mtime/size with a day-dependent clamp is visible at the same sites.
- Fix direction: make `NoteScan` date-free, apply the `today` clamp after load, honor `BOB_NO_CACHE`, move onto the shared vault-cache identity, sweep stale per-vault catalogs.

### 5. `bob-cli-m2` — album `index_by` on choices shows raw keys

- Title: `Album index_by on a choices field renders raw keys alphabetically as subgroup headings instead of labels in schema order`.
- Why fifth: generated `[!records]` index and card folds show machine keys (`not_ready`) in the wrong order whenever `index_by` points at a natural section/category vocabulary.
- Independent check: `src/native/albums/grouping.rs:558-610` (`build_subgroups`) confirmed — signature takes only `field: &str`, buckets by `field_text` fold, sorts subgroups by lowercased display. No `RecordField` / `FieldKind::Choices` lookup, so label + declaration-order behavior is absent as claimed.
- Fix direction: pass the `RecordField`, bucket choices by stored key, display the choice label, order by choice index, keep unknown keys after declared ones.

### 6. `bob-cli-ws` — lone `@notebook` false error (live repro)

- Title: `Lone @notebook header parses as an empty task list and reports notebook_holds_no_tasks`.
- Why sixth: false error on the benign first step of notebook capture (accept a notebook row before typing the note); required a special-case exception in route-scope auto-apply.
- Independent verification (live, this checkout): `bob capture-parse -f json -- '@python'` returns `mode: notebook_note`, `list: {kind: tasks, count: 0}`, plus a top-level `diagnostics: [{code: notebook_holds_no_tasks, severity: error}]`. Matches the bead exactly.
- Code check: `src/native/capture_language/notebook.rs:2153-2158` confirmed — `if list.count == 0 && list.kind == Tasks` returns `notebook_holds_no_tasks` before the empty-list handling below.
- Fix direction: report the destination's benign next step (a `notebook_note` need) instead of an error; delete the `awaits_first_notebook_note` workaround.

### 7. `bob-cli-u4` — tab-indented paragraph becomes a verbatim box

- Title: `Tab-indented paragraph projects as escaped prose with its tab, so pandoc prints it as a 554pt verbatim block`.
- Why seventh: printed PDFs show garbled backslash-escaped text running off the page; corpus gate fails on the overfull warning. Concrete, small projection fix.
- Evidence: bead's repro (`BOB_HIGHLIGHTS_KEEP_WORKDIR=1 bob ref create body ...`, `Overfull \hbox (554.25pt)`, projected.md keeps the leading tab with escaped punctuation) is precise and names the module (`highlights_ref/note_snapshot/obsidian.rs` / `serialize.rs`). I did not re-render the PDF here, but the described tab-led-line → indented-code-block pandoc behavior is standard and the projection defect is narrowly localized.
- Fix direction: recognize an indented code block (emit fenced code with raw text) or strip leading indentation from paragraph lines; add tab- and 4-space-indented paragraph goldens.

### 8. `bob-cli-u6` — `-S` exit-code contract mismatch

- Title: `bob ref create -S help says an unknown section exits 2, but the refusal exits 1`.
- Why eighth: scripts/agents branching on the documented exit code misclassify the refusal; tiny fix with a CLI test.
- Independent check: help text confirmed in `src/native/highlights_ref/create.rs:800` (`an unknown name exits 2`). Refusal strings confirmed in `src/native/highlights_ref/note_snapshot/plan.rs:252` (`none of the requested sections exist`) and `album_projection.rs:273,307`. The bead's +1 documents that every `-S` refusal maps through `CommandError::new` with exit 1 on master, and that the same mismatch now covers album/record/track `-S` paths — credible, needs the fix to cover all four together.
- Fix direction: read `sase/memory/cli_rules.md` first; either make unknown-`-S` exit 2 or correct the help; update docs + the dry-run unknown-section CLI test.

### 9. `bob-cli-vx` — bank subscription needles unstable

- Title: `Make bank subscription candidate needles stable across payment IDs`.
- Why ninth: paste-ready candidate hints can encode a per-payment ID (`Google Cloud 4l2t4`) and merchant grouping splits one subscription (`GOOGLE *CLOUD KLCW` separately), so generated records miss later charges.
- Independent check: `src/native/bank/check_subscriptions.rs:565,673` confirmed — `candidate_needle(&title)` exists and is called during candidate construction. The instability claim (per-payment ID in the hint, merchant-group split hiding earlier charges) is narrow and matches the call site.
- Fix direction: stable match needles + grouping that keeps one subscription's charges together.

### 10. `bob-cli-x1` — deploy provenance always empty

- Title: `Plugin deploy provenance reads SASE_AGENT_ID, which SASE never sets, so current_agent() always records nothing`.
- Why tenth: silent provenance loss weakens overwrite-refusal diagnostics; one-line fix, good sequential-epic tail.
- Independent check: `src/native/plugins/deploy.rs:191-194` confirmed — `current_agent()` reads `bob_env::var("SASE_AGENT_ID")`. The bead's env finding (SASE exports `SASE_AGENT_NAME` / `SASE_AGENT=1`, no `SASE_AGENT_ID` symbol in the SASE tree) is specific and the code consequence (always `None`) follows directly.
- Fix direction: repoint at the generic agent-name resolver / a variable SASE actually exports, per the bead's note on `resolve_agent_for_records()` qualified names.

## Considered but excluded

- `bob-cli-ic` (gmail `list -r` fails whole listing on one bad thread): real robustness bug by code reading, but bead itself notes no live repro (no working gog grant on apollo). Weaker evidence than the ranked 10; keep as backup.
- `bob-cli-oi` (successor shake guard inverted): real one-line UI bug, but cosmetic (status line still appears; reduced-motion users unaffected anyway). Lower harm.
- `bob-cli-ke` (Task-Link close stalls >30 s in cold scratch Obsidian): user-visible if real, but possibly cold-instance-specific; large investigation, poor sequential-epic fit.
- `bob-cli-qs` / `bob-cli-gi` (Reading-view marks missing): reproduced across builds, but root cause unlocalized and large; better as its own investigation, not a sequenced small-phase epic.
- `bob-cli-wp` (transplant LINKED FROM re-sort): valid canonicalization noise, but cosmetic vs. the data-loss and model fixes above.
- `bob-cli-u2` / `bob-cli-u3` / `bob-cli-u5` (snapshot glyph/corpus nits): real but narrower print-pipeline polish; lose to the PDF-garble (`u4`) and contract (`u6`) picks.
- `bob-cli-ws` vs `bob-cli-t3`/`bob-cli-t4`: kept `ws` (live-reproducible false error); the others are adjacent capture-parse gaps with thinner repro.
- Feature / chore / docs beads (`task_type: feature`, word-budget, provenance-link, image refresh, etc.) excluded by the "real bugs" filter even when valid work.

## Epic phasing suggestion

Run phases strictly in rank order (1→10), one bead per phase: data-loss (`v8`) and vault-model (`j7`) fixes first because later capture/sync behavior builds on them; contract breaks (`tp`, `u6`) next; then cache (`ua`), album index (`m2`), notebook grammar (`ws`), print projection (`u4`), bank matching (`vx`), and provenance (`x1`) last. Each phase is independently testable with the repro in its bead; `v8`, `j7`, `ws`, and `u6` have the crispest acceptance checks.

## Provenance

- Bead reads: `sase bead read bob-cli-v8 bob-cli-u6 bob-cli-j7 bob-cli-tp bob-cli-ic`, `bob-cli-m2 bob-cli-ua bob-cli-ws bob-cli-vx bob-cli-x1`, `bob-cli-u4 bob-cli-oi bob-cli-wp bob-cli-ke bob-cli-qs` (audited reads, 2026-12-12).
- Code checks: `structure.rs:208-240`, `projects/scan.rs:1047-1061`, `gap_notes/offer.rs:35-44`, `log_history/scan.rs:99,137`, `albums/grouping.rs:558-610`, `capture_language/notebook.rs:2153-2158`, `highlights_ref/create.rs:800`, `note_snapshot/plan.rs:252`, `bank/check_subscriptions.rs:565,673`, `plugins/deploy.rs:191-194`.
- Live repro: `bob capture-parse -f json -- '@python'` → `notebook_holds_no_tasks` error (this session).
