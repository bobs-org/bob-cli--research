# Universal `created` for tasks and note bullets — design research (`mus`)

Researcher: `mus` (independent swarm member). Sources: `~/bob/bob.md` `^universal-create-prop`
plus linked `^revert-datetime-notes`, `^note-bullet-datetimes`, `^datetime-shorthands`;
`bob-cli` tree (`docs/`, `src/native/`); `bob-plugins` tree (`plugins/*/src`, `docs/`);
`decisions` roster; `glossary`.

## 0. TL;DR and verdict

Yes, do this — but not literally as written.

The task as filed says:

> All note bullets and tasks should use the same (`create`?) property for their creation datetime!

plus one checkbox:

> `<ctrl+shift+t>` keymap should be re-worked to prompt for action (e.g. split out task or convert to note, or just convert to a task req if already a note bullet)!

Both halves are worth doing. The first half is right about the model and wrong
about the bytes. The second half is a separate UX task that should not gate the
first.

Recommended solution:

1. Keep the stored name `created`, not `create`. `created` is already the
   vault-wide contract (Tasks, Dataview, capture, split, stats, notebooks scan).
   A rename is pure churn and violates the no-hard-rename rule.
2. Keep two stored shapes, unify one queryable model. Tasks (and notebook
   top-level notes) keep trailing `[created::YYYY-MM-DD]`. Task notes added
   after their task exists keep the minute-precision italic lead
   `*YYYY-MM-DD HH:MM* — ` (or agent-signed `*YYYY-MM-DD HH:MM · 🤖 NAME* — `).
   Define `created` once as "creation datetime, stored as field OR stamp lead,
   with precedence", and project both into the same index, JSON, Dataview, and
   shorthand display.
3. Do NOT mass-rewrite thousands of `*stamp* — ` leads into `[created::]`
   suffixes now. The lead is the beautiful path (it folds to `14:02` / `Tue` /
   hover-full-datetime today without touching bytes); a suffix field on every
   note is the noisy path and breaks minute ordering, backdate grammar,
   agent signatures, and the plugins-off readability contract.
4. Split the `<ctrl+shift+t>` prompt into its own bead with its own picker
   design. Ship the data-model unification first; the picker rides on top.

Adjustments to the filed requirements (justified below):

- A1: `create` → `created`. No rename.
- A2: "same property" means same logical property + same shorthand rendering,
  not same byte suffix on every line.
- A3: date-only stays for tasks; minute precision stays for task notes.
  Do not force one precision on both.
- A4: no backfill. Old notes keep bytes (same rule as `docs/capture.md`
  §Task-note stamps: "Nothing is backfilled").
- A5: move the `<ctrl+shift+t>` checkbox out of this bead.

Governing decisions cited: `decisions:task-block-anatomy`,
`decisions:task-reqs-are-met-with-their-task`,
`decisions:notebook-routes-write-notes`, `decisions:capture-bullets-mirror-the-task-block`,
`decisions:capture-task-directives-are-line-owned`,
`decisions:capture-clip-is-line-owned`, `decisions:bob-cli-releases-ride-a-daily-train`,
`decisions:decision-rules-are-read-at-planning-time`.
Glossary: Note Bullet, Task Requirement, Task Drawer, Task Split, Capture,
Task Freshness, Notebook.

## 1. What the filed task actually asks

From `~/bob/bob.md` (2026-12-14 snapshot, 837 lines):

```markdown
- [/] #task All note bullets and tasks should use the same (`create`?) property
  for their creation datetime! [fresh:: 2026-12-14] [created::2026-12-13]
  ^universal-create-prop
  - 🪢 **LINKS:** [[#^revert-datetime-notes]] • [[#^datetime-shorthands]]
  - [ ] `<ctrl+shift+t>` keymap should be re-worked to prompt for action
    (e.g. split out task or convert to note, or just convert to a task req
    if already a note bullet)!
```

Linked context in the same file:

- `^note-bullet-datetimes` (done 2026-12-14): "Start adding datetime prefix to
  all note bullets added to tasks after the creation of that task (i.e. not at
  creation)!" — this created the current `*YYYY-MM-DD HH:MM* — ` lead system.
- `^datetime-shorthands` (done 2026-12-14): "Start rendering note bullet
  datetimes using shorthands when possible!" — this created the
  fold-to-`14:02`-style display.
- `^revert-datetime-notes` (cancelled 2026-12-14): "Revert
  `[[bob#^note-bullet-datetimes]]`?" Cancel reason: "I think it adds useful
  information (agents can see which notes are most recent)". So Bryan already
  decided recency visibility is worth the bytes. That decision stands; this
  research does not reopen it.

So `^universal-create-prop` is the follow-up: keep the recency win, but remove
the two-mental-models cost (field for tasks, lead for notes).

## 2. Current state (two systems, both load-bearing)

### 2.1 Tasks: `[created::YYYY-MM-DD]` date-only inline field

Canonical. Examples across the tree:

```markdown
- [ ] #task Upgrade Postgres [created::2026-07-31] ^bar
- [ ] #task Ship the exporter [created::2026-06-15]
- [ ] Read [[ref/books/ideas|Ideas]]! #task #prj #ref [type:: READ] [created::2026-11-06] #hide ^prj
```

Consumers (all in-repo, all load-bearing):

- `docs/capture.md`: new tasks get `[created::YYYY-MM-DD]` (or `[?]` when a
  scheduled/tickler variant applies); capture JSON emits `task_line` with the
  field plus `created: false|true` placement flags.
- `docs/task-split.md` §2: split writes `- [ ] #task <text> [created:: today] ^<id>`,
  "exactly the line capture writes", entering the NEW tier; stamp lead is
  dropped from title/alias/ID before the stub check.
- `src/native/notebooks/scan.rs:983-1006` (`latest_created_date`,
  `extract_created_dates`): notebook `last_note` report parses
  `[created::...]` with optional time suffix, date-prefix taken.
- `src/native/stats/index.rs`, `compute.rs`, `metrics.rs`: `[created::]` feeds
  homes, Ready/NEW/rotten classification, off-clock accounting.
- `src/native/task_split/plan.rs:339`: `"- [ ] #task {} [created:: {}] ^{}\n"`.
- `src/native/books/plan.rs:63,230,278`: chapters born with `[created::DATE]`.
- `src/native/ref_library/migrate_tasks/line.rs:68-70`: ensures
  `[created::DATE]` when missing.
- `docs/date-marks.md` DM1–DM25: `[created::]` folds to quiet `Created ...`
  marks (`plus` ➕, fold 1–2, hush on closed tasks). DN5–DN9 define the strict
  grammar (`[created:: 2026-10-01]` marks; `[created :: ...]`,
  `[created:: 2026-10-01T09:30]`, code spans do not).
- Plugins: `plugins/task-status-cycler/src/030-task-toggles.js:282,350`
  (`CREATED_FIELD_RE = /\[created::\s*[^\]\n]*\]/`), `010-core.js:87`,
  `199b-open-line-plan.js:22` (open-line
  `- [ ] #task  [created::YYYY-MM-DD]`), `bob-ledger-tools/src/030-snippets.js:40`
  (`#task  [created::DATE]` snippet), `bob-navigation-hotkeys/src/100-yank-and-paths.js:527`,
  `111-project-seed-reqs.js:72`, `257-task-split-apply.js:516`.

Precision is day-granular by design. Freshness (`[fresh::]`), decay ladder,
`scheduled`, walk tiers (PRE → NEW → PROJECTS → PENDING → NEXT → RECURRING →
TICKLER → ROTTEN → POST), and `rotten.md` all key off dates, not minutes.
A minute on a task buys nothing and breaks the quiet `Created ...` chip.

### 2.2 Notebook top-level notes: `[created::YYYY-MM-DD]` suffix field

```markdown
- Use <C-x><C-e> to edit the current command in $EDITOR [created::2026-11-09]
- Existing note [created::2026-11-08] ^existing
```

Per `docs/notebooks.md:17-29,61,152-157` and
`src/native/notebooks/tests.rs:37`,
`src/native/notebooks/create.rs:42-58`: notebook routes file each bullet as
its own stamped note with `[created::DATE]`; `last_note` is the latest valid
date; block-id naming (`docs/block-id-defaults.md:18,25-26`,
`docs/block-id-prompt.md:217-219`, `docs/notebook-gestures.md:14-15`,
`docs/notebook-card.md:17`) explicitly ignores the `[created::]` stamp when
minting slugs. This is the one note family that already uses the task shape,
and it works because notebook notes are day-granular logs, not intra-day
narratives.

### 2.3 Task notes added after task creation: `*YYYY-MM-DD HH:MM* — ` lead

Per `docs/capture.md` §Task-note stamps (`#task-note-stamps`, lines
8262–8400) and `docs/task-anatomy.md:15-18,62-63,90`:

```markdown
- [ ] #task Upgrade Postgres [created::2026-07-31] ^bar
  - *2026-07-31 11:22* — Ping Alice about the cutover
  - *2026-07-31 11:22* — Benchmarks look fine
    - p99 under 40 ms
```

Rules today:

- Stamped: top-level note under existing task / drawer / `^prj` `## Notes`,
  each top-level clip row, note directly under existing req. One draft shares
  one minute across targets and logs.
- Not stamped: nested bullets (belong to parent note), reqs + bullets under
  them in same gesture, drawer headers / managed lines / logs / subtasks,
  notes born with their task, Gmail wires, notebook/Pomodoro/Gap/event-desc
  bullets, moved/tidied/promoted/scooped notes (bytes unchanged).
- Backdate grammar: `2026-12-01: ...` → `*2026-12-01 00:00* — ...`;
  `2026-12-01 18:30: ...` → `*2026-12-01 18:30* — ...`; canonical lead typed
  verbatim passes through; one-line capture escapes leading `*` as `\*`.
- Agent-signed variant: `*YYYY-MM-DD HH:MM · 🤖 NAME* — ` (see
  `docs/capture.md` agent-signed section, `records.md#agent-signed-notes`).
- Split drops the canonical lead from title/alias/ID; children keep bytes
  (`docs/task-split.md` §2, `docs/capture.md` §Task-note stamps last para).

Display is the `^datetime-shorthands` win: `docs/date-marks.md` §Stamps
(lines 261–310, 333, 404–427, 443–451, 557–584) plus
`plugins/bob-ledger-tools/src/136-stamp-marks.js` (pure mark-core: lead
detection, `stampParseInside`, shorthand label grammar, tooltips, DOM builder,
Live Preview widget; deliberately no writer) and `136-note-stamp-twin.js`
(shared `parseNoteStampCalendar`, `isNoteStampAgentName`). Stored bytes never
change; Live Preview/Reading view fold the lead to `14:02` / `Tue` / relative
phrase with full datetime on hover/rollover; caret-on-stamp shows source
(SC1/SC2); typing never re-folds. Vectors `ST`/`SL`/`SN` keep stamps distinct
from schedule/log shapes.

Why the lead won over a field (evidence from the tree):

- Narrative order: minute precision orders same-day notes; date-only cannot.
- Readability plugins-off: `*2026-12-13 15:02* — Ping Alice` is ordinary
  Markdown emphasis + dash; a trailing `[created::2026-12-13 15:02]` on every
  note is field noise and (per DN7) currently a non-mark (`T09:30` form
  rejected), so it would render raw.
- Tasks-plugin safety: Tasks reads `#task` lines, not plain bullets; a field
  on a note is inert there either way, but a time-in-field risks Dataview
  misparses where the lead has a dedicated, tested parser.
- Cost: the vault already holds thousands of leads; a byte migration churns
  git, block contexts, and every JS/Rust twin at once.

### 2.4 Reqs never carry `created`

Closed set per `decisions:task-block-anatomy` and `docs/task-requirements.md`:
a req "never has `#task`, `[created::]`, a lane, freshness, priority, a
schedule, dependencies, Task Links, walk rows, Ready-cap or Today membership,
or stats" (also `task-reqs_design__final.md:171,439`, `explicit_micro_tasks.md:171`).
Reqs are met/moot with their owner; only drop/restore/carry rewrite them.
Any "universal" scheme must exempt reqs explicitly, or `bob task tidy`,
`task_block_layout/tidy.rs` (`NOTES was created only when a note lands`),
and the req writers (`698-task-reqs-writers-twin.js`) all break.

## 3. Critique: is the plan a good idea?

Yes in intent, no in letter. Scorecard against Bryan's own bar
(intuitive, reliable, beautiful):

| Lens | Dual system today | Literal "one suffix everywhere" | Recommended "one model, two stores" |
|---|---|---|---|
| Intuitive | Poor: two rules to teach | Good model, bad bytes | Good: one `created` story |
| Reliable | Proven: strict grammars, twins, no-backfill | Risky: mass rewrite, timezone/time-in-field, twin drift | Safest: additive index, no rewrite |
| Beautiful | Good: leads fold to shorthand | Poor: field noise on every note | Best: same fold for both shapes |

The filed plan's failure modes if taken literally:

1. `create` vs `created`. The vault, Tasks, Dataview, capture JSON
   (`task_line`, `created: bool`), stats, books, refs, and every snippet use
   `created`. There is also frontmatter `created:` (notebook/project `created:
   2026-11-09T09:14:00-0500`) which is a different key in a different layer.
   Introducing bare `create` creates a third name for one concept. Keep
   `created`.
2. Precision trap. Day for tasks, minute for notes — each is load-bearing
   (§2.1 vs §2.3). One precision for both either starves note ordering or
   spams task chips with times that freshness/decay/walk ignore.
3. Beauty regression. The shorthand system was just built (`^datetime-shorthands`)
   to hide full stamps behind `14:02`-style labels. A trailing
   `[created::YYYY-MM-DD HH:MM]` on every note re-exposes what was just folded,
   unless `date-marks` is extended to fold note fields too — which is real work
   duplicated for zero user gain over the lead fold that already ships.
4. Migration blast radius. Touch list for a byte migration: `capture/plan.rs`
   + `output.rs` stamp writer, `task_split/plan.rs` + `257-task-split-apply.js`,
   `task_block_layout/{tidy,writers}.rs`, `notebooks/{create,scan}.rs`,
   `task_tidy`, `books/plan.rs`, `ref_library/migrate_tasks/line.rs`,
   `stats/*`, all three `*-twin.js` stamp readers, `136-stamp-marks.js`,
   `date-marks.md`, `task-anatomy.md`, `capture.md` §stamps, `task-split.md` §2,
   `notebooks.md`, Dataview pills (`task-created` CSS), plus every fixture
   under `scripts/fixtures/{note_stamp,task_reqs}`. That is a `!`-marked CLI/JSON
   contract break under `decisions:bob-cli-releases-ride-a-daily-train` (at most
   one version per New York day, full CI on exact SHA, no release PR,
   never-edit-`Cargo.toml`-or-`CHANGELOG.md`). High cost for a display wash.
5. The `<ctrl+shift+t>` checkbox is unrelated. Today `Ctrl+Shift+T` splits the
   bullet under cursor / counted siblings / visual selection into task(s),
   leaving a live-link stub (`docs/bob-navigation-hotkeys.md` long entry;
   `docs/task-split.md:212-213`; `257-task-split-apply.js:516`). "Prompt for
   action (split vs convert-to-note vs convert-to-req)" is a picker UX task with
   its own scope (drawer-entry vs loose-note vs req contexts, `split_*` error
   codes, undo). Gating the data model on the picker delays the model win.

What the plan gets right and must keep:

- One name for "when was this authored" across tasks and notes (agents already
  rely on it; the `^revert-datetime-notes` cancel proves Bryan wants recency
  visible to agents).
- Queryability: Dataview/`bob` JSON should answer "newest notes" without
  knowing two grammars. Today `notebooks/scan.rs` knows `[created::]` and
  stamp code knows leads; nothing exposes both as one field.
- The prompt instinct for `Ctrl+Shift+T` is right — the gesture is overloaded
  (note→task, drawer-entry→task, req→carry, section-bullet→task) and currently
  guesses. A picker is the honest UI. It just belongs in its own bead.

## 4. Options considered (and rejected paths)

- O1 — Suffix-everywhere (`[created::YYYY-MM-DD HH:MM]` on each note, drop
  leads). Rejected: ugly, breaks DN7/time-in-field, duplicates backdate +
  agent-sign grammar, mass churn, `!` break for no query gain over O3.
- O2 — Lead-everywhere (`*stamp* — ` on tasks too). Rejected: tasks need
  Dataview/Tasks-parseable fields; a lead on a `#task` line breaks
  `capture.md` grammar, `task_line` contract, and every `CREATED_FIELD_RE`
  consumer.
- O3 — Dual store, unified model (recommended, §5). Additive, no rewrite,
  same shorthand for both, one query surface. Only cost is maintaining two
  parsers — which already exist and are already twinned.
- O4 — Query-layer-only (virtual `created`, no doc change). Rejected as
  insufficient: without a written contract (`date-marks.md` Stamps +
  `task-anatomy.md` + `capture.md` §stamps + `task-split.md` §2 naming the
  precedence), the next writer invents a third shape. O3 is O4 plus the spec.
- O5 — Frontmatter-per-bullet (YAML on list items). Rejected: not Markdown,
  breaks plugins-off, breaks Tasks, no renderer support.

## 5. Recommended solution

### 5.1 Contract (one paragraph for the docs)

> `created` is the creation datetime of every task and every note bullet.
> Tasks and notebook top-level notes store it as a trailing inline field
> `[created::YYYY-MM-DD]` (date-only). Task notes added after their task
> exists store it as a leading italic stamp `*YYYY-MM-DD HH:MM* — ` (or
> agent-signed `*YYYY-MM-DD HH:MM · 🤖 NAME* — `). Notes born with their task
> are unstamped and inherit the task's `created`. Requirements never carry
> `created`. When both shapes are present the lead wins for notes, the field
> wins for tasks; on conflict the writer keeps the earlier of the two and
> lints. Display folds both to the same shorthand; queries expose both as one
> `created`.

Write this once in `docs/date-marks.md` §Stamps (owner of the display
contract per `136-stamp-marks.js:1-11`), then normatively reference it from
`docs/task-anatomy.md`, `docs/capture.md` §Task-note stamps,
`docs/task-split.md` §2, `docs/notebooks.md`, and `docs/task-requirements.md`.
That satisfies `decisions:decision-rules-are-read-at-planning-time` for the
next planner.

### 5.2 No byte migration; additive unification

- Parsers: keep `extract_created_dates` (field) and `stampParseInside` /
  `parseNoteStampCalendar` (lead) as the two canonical readers. Add one
  documented resolver `note_created(line) -> { date, time?, source: field|lead|inherited|none }`
  in Rust + a JS twin, with the precedence from §5.1. Pure, synchronous,
  never-throws (mirror `136-stamp-marks.js` discipline).
- Index/JSON: expose resolved `created` for notes in the same places tasks
  already expose it: `bob capture --dry-run`/`task_blocks` note rows,
  `notebooks scan` `last_note`, and any `list`/stats JSON that reports notes.
  No existing `task_line` changes; new keys only (additive under
  `decisions:bob-cli-releases-ride-a-daily-train`, no `!` needed for this phase).
- Display: keep folding leads (shipped) and folding `[created::]` task fields
  (shipped, DM1–DM25). Add one missing fold only if cheap: trailing
  `[created::DATE]` on a plain (non-task) bullet already marks per DM17
  (`- Idea for later [created::2026-07-03]` → `Jul 3`); keep that behavior as
  the escape hatch for hand-stamped notebook-style notes. Do not invent a
  minute-in-field fold until a real note needs it.
- Writers: no change to capture stamp writer, split title-drop, tidy/scoop,
  promotion, or move/merge (bytes unchanged). Only change is that each writer
  cites the §5.1 precedence instead of its local rule.
- Lint (new, read-only first): `bob notebooks check`-style reporter that lists
  notes where lead and field disagree, reqs carrying `created`, and
  time-in-field notes. Human output first, `--fix` explicitly deferred to a
  later bead. This gives Bryan the "same property" audit without the rewrite
  risk.

### 5.3 Explicit non-goals for this bead

- No `create` rename. No `Cargo.toml`/`CHANGELOG.md` edits (release train owns them).
- No backfill of old notes (precedent: `docs/capture.md` §stamps).
- No minute precision on tasks; no date-only downgrade for task notes.
- No `bob capture` subcommand (frozen per `cli_rules.md`); any lint is a new
  top-level read-only verb or a flag on an existing noun (`task`/`notebooks`),
  with `-h` excellence, alphabetical options, short aliases, and hidden-alias
  discipline if anything is ever renamed.
- No change to req shape (`decisions:task-reqs-are-met-with-their-task`),
  drawer birth (`NOTES ... created only when a note lands`),
  route scoping, clip ownership (`decisions:capture-clip-is-line-owned`),
  or lane/freshness derivation.

### 5.4 The `<ctrl+shift+t>` follow-up (own bead)

Filed checkbox, slightly reshaped:

- Picker on `Ctrl+Shift+T` with context-aware default: note/drawer-entry →
  "Split into task" (default); req → "Carry into task" (default, today's
  `split` carry path); already-`#task` → refuse with teaching notice
  (`split_already_task`); managed/log/Pomodoro/checked/dropped/carried →
  existing `split_*` codes, unchanged.
- Non-default rows: "Convert to note here" (drop checkbox/task-ness, keep
  stamp per §5.1), "Convert to req here" (only under a task; checkbox without
  `#task`, no `created`, per req contract). Preview + one-undo, counted and
  visual-selection semantics unchanged (`N<Ctrl+Shift+T>`, innermost-candidate).
- Why separate: different risk (keymap/UX vs data model), different tests
  (picker fixtures vs parser vectors), different docs
  (`bob-navigation-hotkeys.md`, `task-split.md` §1–§2, `task-requirements.md` §6).

### 5.5 Rollout (release-train safe)

1. Docs PR: §5.1 paragraph + precedence table + backdate/signed examples.
   No code. Proves the model without a `!`.
2. Resolver + twins + vectors: `note_created` in Rust + JS twins, fixture
   additions under `scripts/fixtures/note_stamp`, `task_reqs`; `just check`
   green on exact SHA.
3. JSON/index exposure (additive keys) + read-only lint reporter.
4. Only then, if Bryan still wants byte unity: a gated
   `--migrate-notes-to-field` experiment behind explicit opt-in, dry-run first,
   with `UNRELATED_SCREENSHOT_UPDATES`-clean goldens and a `!` commit subject.
   Default stays dual-store. My recommendation is to never take this step —
   the lead is the prettier store and the model already unifies queries.

## 6. What to verify before building

- Dataview: confirm `TASK ... WHERE created` and plain-bullet
  `[created::DATE]` (DM17) behave as `docs/dataview.md` claims on a scratch
  vault; record the exact Dataview version (no vault writes, read-only probe).
- Tasks plugin: confirm minute-in-field on a scratch `#task` does not improve
  sorting (expected: ignored) — the empirical nail in O1.
- `BOB_NOW` determinism: stamp writer + field writer share one clock in the
  same draft (already true for stamps: "Every note in one draft shares it");
  assert the same for any new resolver test.
- Timezone: notebook `created:` frontmatter uses Bob's zone (`create.rs:79`);
  task-note stamps are local minute; document that `created` resolution never
  converts — it compares calendar dates, and ties break by minute when present.

## 7. Open questions for Bryan (need answers before a plan)

1. Name: I recommend `created` unconditionally. Objection to closing the
   "`create`?" with `created`?
2. Scope: keep reqs exempt (no `created` ever)? Any scenario where you want a
   req birth date? (My read: no — use the owner task's `created` + Work Log.)
3. Backfill: confirm zero backfill (old notes keep bytes, only new writes
   follow §5.1)?
4. Picker: for the split-out bead, which default do you want on a plain note —
   modal picker every time, or Enter-split with `Tab`-to-convert (faster for
   the common split case)?

## 8. Evidence consulted (for the synthesizer)

- Vault task: `~/bob/bob.md:56` (`^universal-create-prop`), `:733-748`
  (revert/datetimes/shorthands cluster).
- CLI contracts: `docs/capture.md` §Task-note stamps (8262–8400), §Several
  notes at once, §Clipboard notes; `docs/date-marks.md` (DM1–DM25, DN5–DN9,
  ST/SC vectors, Stamps §261–310); `docs/task-anatomy.md` (classifier, note
  homes, §3 drawer rule); `docs/task-split.md` §§1–2; `docs/task-requirements.md`
  §3/§6; `docs/notebooks.md`; `docs/cli` rules via `cli_rules.md`.
- Code: `src/native/task_split/plan.rs:339`; `src/native/notebooks/scan.rs:983-1006`,
  `create.rs:42-58,79`; `src/native/task_block_layout/{tidy,writers}.rs`;
  `src/native/books/plan.rs:63,230`; `src/native/ref_library/migrate_tasks/line.rs:68-70`;
  `src/native/stats/*`; `plugins/task-status-cycler/src/{010-core,030-task-toggles,199b-open-line-plan,021-note-stamp-twin}.js`;
  `plugins/bob-ledger-tools/src/{136-stamp-marks,136-note-stamp-twin,030-snippets}.js`;
  `plugins/bob-navigation-hotkeys/src/{100-yank-and-paths,111-project-seed-reqs,257-task-split-apply}.js`;
  `plugins/block-id-prompt` stamp-ignoring namers.
- Memory: `decisions` roster (task-block-anatomy, task-reqs-are-met-with-their-task,
  notebook-routes-write-notes, capture-*-line-owned, release-train);
  `glossary` Note Bullet + Task Freshness + linked Drawer/Requirement/Keep Streak.

---

*Independent `mus` report. No peer report was located, opened, or consulted.
Filenames of peers were not enumerated; only this report's own output name was checked for collision.*
