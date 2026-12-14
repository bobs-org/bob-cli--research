# One `created` property for notes and tasks — consolidated design research

> **Research query:** What is the best way to implement the `^universal-create-prop`
> task in `~/bob/bob.md`, with a design that is intuitive, reliable, and beautiful? Is
> the plan a good idea in general, or would a different approach be better? Adjust the
> requirements where justified, call those adjustments out clearly, and end with a
> recommended solution.

![Infographic summarizing the recommendation to build one created property with adjustments: notes store a datetime and tasks store a date, notes read prose-first with a trailing mark, a proposed conversion card prompts only when two or more actions are legal, the bob-cli-xy split bug is fixed first, and readers ship before writers across five phases](universal_created_property_infographic.png)

## Bottom line

**Verdict: BUILD — now, with adjustments.** All five
[researchers](#sources-and-method) (`cdx`, `cld`, `grk`, `mus`, `gem`) independently
reached "yes, do this — but not literally as written," and the
[adjustments](#requirement-adjustments) they converged on are nearly identical. The
consolidated recommendation:

1. **The property is `created`, never `create`.** (Unanimous, 5/5.)
2. **Task notes move from the leading italic stamp to a trailing
   `[created:: YYYY-MM-DDTHH:MM]` inline field**; new notebook top-level notes use
   the same datetime form. (Majority direction: `cld` + `gem`; adopted over
   `grk`/`mus`'s keep-both-surfaces counter-proposal — see
   [why the trailing field wins](#why-the-trailing-field-wins).)
3. **Task lines keep date-only `[created::YYYY-MM-DD]`.** A datetime on a `#task`
   line [breaks the Obsidian Tasks plugin](#the-obsidian-tasks-parser-cliff), including
   recurrence. (Unanimous; verified three independent ways.)
4. **Logs and dated record journals keep their leading italic stamps.** (Unanimous.)
5. **Agent provenance moves to a sibling `[by:: host.agent]` field.** (3/5 proposed
   it independently; no dissent.)
6. **`Ctrl+Shift+T` becomes a compact, keyboard-first
   [conversion card](#the-conversion-card)** that only appears when more than one action
   is legal, with **Enter preserving today's behavior** (split). `Ctrl+]` stays
   untouched. Ships as the final, independently shippable phase.
7. **A real [pre-requisite bug](#the-prerequisite-split-bug) exists and is already
   filed:** `bob-cli-xy` — Task Split leaks an existing `[created::]` field into the new
   task's title, block ID, and stub alias. It must land before notes start carrying the
   field.

This is also the cheapest week this will ever be: the italic lead on task notes
shipped on Dec 13 and **exactly 2 live task notes carry it** (`bob.md:68`,
`bob.md:78` — verified by the lead on 2026-12-14; all other italic leads in `bob.md`
are log rows, which keep their stamps).

## Requirement adjustments

The subject is `~/bob/bob.md#^universal-create-prop` — *"All note bullets and tasks
should use the same (`create`?) property for their creation datetime!"* — plus its
sub-requirement to rework `Ctrl+Shift+T` into an action prompt. These are the
adjustments to the task as filed, clearly called out:

| Task as filed | Adjustment | Why |
| --- | --- | --- |
| Property named `create`? | **`created`** | Already the key on ~5,500+ task lines, notebook notes, Tasks, Dataview, date-marks, stats; `create` adds a third spelling and zero compatibility benefit (unanimous) |
| Creation *datetime* on tasks and notes | **Datetime on notes; date-only on tasks** | Tasks plugin parser cliff + recurrence corruption (verified 3×); task consumers (freshness, decay, walk, stats) are day-grained; defer task times to `^task-props-use-time` |
| "All note bullets" | **Task follow-up notes + notebook top-level notes.** Logs, dated record journals, track mirrors, birth notes, nested bullets, Gmail wires, generated/managed lines, and arbitrary prose lists excluded | Logs/journals: the date is the subject and ~39% of record stamps are deliberate backdates — forcing them into `created` would make it lie; birth notes inherit the task's day (`cdx`'s stamp-and-suppress dissent noted; 4/5 keep the shipped contract) |
| (unstated) agent signatures | **`[by:: host.agent]` sibling field** | The agent name lived inside the lead that is going away; a separate field keeps `created` purely temporal and is queryable (no `by` collisions in the vault) |
| (unstated) backdates | **Keep the date-colon grammar; it now writes clean date-only/datetime fields** | Kills the `00:00` sentinel; backdating stays explicit |
| (unstated) history | **No backfill, ever** | Existing no-backfill precedent; unknown stays unknown |
| `Ctrl+Shift+T` "just convert to a task req if already a note bullet" | **Never promptless-convert; card with Enter=split** | A promptless convert would destroy single-note splitting and leave no chord for it (`cld`, `gem`, `grk` all flagged this independently) |
| `Ctrl+Shift+T` bundled in this task | **Final phase, independently shippable** (or its own linked bead) | Different code, risk, and tests; must not gate the data-model win |

## What exists today

This is the reconciled census, 2026-12-14. Creation time is currently stored two ways,
and note bullets alone use both:

| Line | Stored form | Precision | Dataview-typed? | Count |
| --- | --- | --- | --- | --- |
| Task line | trailing `[created::YYYY-MM-DD]` | day | yes (date) | ~5,500–5,900 incl. `done/` |
| Notebook / plain captured bullet | trailing `[created::YYYY-MM-DD]` | day | yes (date) | ~183–306 live |
| Note added to an existing task (since Dec 13) | leading `*YYYY-MM-DD HH:MM* — ` | minute | **no** | **2** |
| Record note in a dated album | same italic lead | minute | no | ~485 (+1,109 generated track mirrors) |
| Work/Rotten/Schedule/Cancel/Reopen log row | same italic lead | minute | no | ~800 |
| Note written with its task ("birth note") | none — inherits the task's day | — | — | by construction |
| Note-file frontmatter | YAML `created:` datetime | second | yes | ~1,237 files |

### Count reconciliation

`grk` reported "1,598 note stamps" as evidence that the italic lead "won on disk." That
figure conflates record notes (485), generated album track mirrors (1,109), and the 2
task notes, plus log rows counted separately. Since records, mirrors, and logs keep
their leads under every proposal, the number that matters for this design is **2**. The
lead's own scan confirms it. Task counts vary across reports (5,521–5,920) by whether
`done/`, conflict copies, and spaced/unspaced field forms are included; the order of
magnitude is what matters.

## Hard constraints

These are verified, not hypothetical.

### The Obsidian Tasks parser cliff

Three researchers verified this independently and consistently: `cld` ran the installed
Tasks 8.6.0 bundle with Bryan's real settings; `gem` read the installed plugin's
`main.js`; `cdx` executed the upstream regex from a Tasks checkout. Findings agree:

- Tasks matches `created:: *(\d{4}-\d{2}-\d{2})` only — a datetime or a `create` key
  does not match.
- Tasks parses fields **right-to-left and stops at the first unrecognized field**.
  Its own canonical order puts `id`, `dependsOn`, `priority`, and `repeat` *before*
  `created`, so an unrecognized trailing value also blinds Tasks to those fields.
- With `setCreatedDate: true` (Bryan's setting), completing a recurring task whose
  `created` holds a datetime clones the bad field into the next occurrence **and**
  appends a fresh date-only `created` — duplicate fields on every recurrence. `cld`
  measured the blast radius: 23 of 24 open recurring tasks have `repeat` left of
  `created`, so recurrence genuinely stops working.
- `dash.md:993` runs `sort by created`; `rotten.md`/`crowded.md`/`blocked.md` run
  `short mode` — all degrade if `created` stops parsing.

### Dataview needs the T and offsets break it

`cld` ran the installed Dataview 0.5.68 parser:

- `2026-12-13T16:39` → date+time
- `2026-12-13 16:39` → plain text
- `2026-12-13T16:39-05:00` → **plain text**

This kills `cdx`'s RFC-3339 offset-bearing format on arrival. The note form is
`YYYY-MM-DDTHH:MM`, local time, no seconds, no offset. (Readers should tolerate the
space form defensively.)

### The requirement contract

`decisions:task-reqs-are-met-with-their-task` and `docs/task-requirements.md`: a req
never carries `#task`, `[created::]`, lane, freshness, priority, schedule, or
dependencies. Any design touching note↔req conversion must either strip the field or
amend this contract deliberately (see [the conversion rules](#conversion-rules)).

### Logs are not creation metadata

`decisions:task-log-entries-are-stamped-at-write` gives log rows their leading minute
stamp by contract. No proposal moves them.

### Release train

`decisions:bob-cli-releases-ride-a-daily-train`: no version/CHANGELOG edits; CLI or JSON
contract breaks are marked `!`. The writer flip changes the documented capture contract
(`docs/capture.md` §Task-note stamps), so the planner should treat that commit as
`feat!` unless the release decision says documented output-byte changes don't qualify.

### Mac Capture is a thin client

`decisions:mac-capture-is-a-thin-client`: it renders Bob's bytes. No Mac-side grammar or
card; at most fixture updates, gated by the exact-SHA macOS CI run. Capture latency
budgets (`decisions:capture-keystrokes-have-latency-budgets`) remain binding: one clock
snapshot per committed gesture, bench before/after.

## Why the trailing field wins

The core disagreement is **field vs. lead**:

- `cld` and `gem` move task notes onto a trailing `[created::datetime]` field.
- `grk` and `mus` keep both byte forms and unify only the *reader* (one
  `created_instant()` resolver over field, lead, and inheritance).
- `cdx` adds a new `created_at` key everywhere while keeping task `created`.

**Resolution: trailing field (cld/gem direction).** Reasons:

1. **It is what Bryan asked for.** "Use the same property" names a property. The
   reader-only unification is a thoughtful counter-proposal, but it answers a
   different question than the task asks, and it leaves agents and Dataview needing
   two grammars at the byte level forever.
2. **The strongest keep-the-lead argument was a miscount.** With records, mirrors,
   and logs out of scope under every proposal, the lead's installed base on task
   notes is 2 lines (see [the count reconciliation](#count-reconciliation)).
3. **Beauty favors the field.** Leading timestamps push prose right and make notes
   look like log rows; a trailing quiet `+ 16:39` mark keeps every note's words
   left-aligned at the same column and reuses the exact mark family tasks already
   wear. Meanwhile logs *keep* their leading stamps — so authored notes and
   machine/audit logs become visually distinct, which Bryan separately asked for
   (`^distinct-log-lines`, done Dec 14).
4. **It deletes complexity rather than adding it.** Four plugins carry byte-identical
   `note-stamp-twin.js` copies solely to strip leading stamps for splits, promotions,
   and block-ID minting. Trailing inline fields are already ordinary field cleanup in
   both Rust (`task_fields`) and JS.
5. **It makes recency machine-readable**, which is the whole point: the
   `^revert-datetime-notes` cancellation ("agents can see which notes are most
   recent") is the requirement. A Dataview-native `DateTime` beats italic prose for
   every consumer.

### What was rejected and what was adopted

- **`cdx`'s `created_at` is rejected** (second key on every task, seconds+offset format
  that Dataview can't type, no consumer needs it). Its lasting contributions are
  adopted elsewhere: precision-aware reading (`instant`/`day`/`unknown` — never invent
  times), no inference from frontmatter/ctime/git, one clock snapshot per gesture,
  suppression-not-deletion for redundant display, and the WAI-ARIA-style card focus
  rules.
- **`grk`'s notebook-notes-to-leads migration is rejected** (opposite direction from
  the task).
- **`mus`'s read-only lint** (report notes where forms disagree, reqs carrying
  `created`, malformed fields) **is adopted** as a cheap reliability backstop.
- **`grk`/`mus`'s shared-resolver idea is adopted** as the implementation core: one
  `note_created(line) -> { date, time?, by?, source: field|lead|inherited|none }`
  reader in Rust with a JS twin, since legacy leads (records, old notes) must be read
  forever. See [the shared reader](#one-shared-reader).

## Recommended design

### Storage rule

> **In a log or dated record journal, the time is the headline — it leads the line.
> On a note or a task, it is metadata — it trails the line, in `created`.**

| Line | Stored form |
| --- | --- |
| Task line | `[created::YYYY-MM-DD]` — unchanged |
| Note added to an existing task (incl. `^prj` `## Notes`, drawer entries, notes under reqs) | trailing `[created:: YYYY-MM-DDTHH:MM]`, before any `^block-id` |
| New notebook top-level note / clip row | same datetime form (legacy date-only stays valid forever) |
| Agent-authored note | `[by:: host.agent]` beside `created` |
| Backdated note typed `2026-12-01: text` | `[created:: 2026-12-01]` — date-only, **no `00:00` sentinel** |
| Backdated note typed `2026-12-01 18:30: text` | `[created:: 2026-12-01T18:30]` |
| Log row, dated record note, generated track mirror | leading italic stamp — unchanged |
| Birth note (written with its task), nested bullet, Gmail wire, managed/generated line | no stamp — unchanged |
| Requirement | Bob never writes `created`; see [conversion rules](#conversion-rules) |

Example:

```markdown
- [/] #task Zettel Albums [created::2026-12-13] ^zettel-albums
	- Should anchor and fold be their own fields? [created::2026-12-13T17:05]
	- Checked the schema; both fit. [created::2026-12-14T08:28] [by::athena.foo]
```

**Backdated notes.** `gem`'s keep-the-grammar position is adopted over `cld`'s
typed-dates-stay-as-prose position. The date-colon grammar is a documented,
deliberate gesture; routing it into a date-only `created` removes the `00:00`
"no time given" hack (`docs/date-marks.md:282`) instead of perpetuating it. `cld`'s
underlying concern (never backdate *by accident*) is preserved: only the explicit
grammar backdates.

### Display

Display lives in the bob-ledger-tools date marks. Extend the existing mark family — no
new chip system (`cdx`'s point; the renderer from `^datetime-shorthands` is the
foundation):

- One quiet `+` mark, same glyph tasks already wear. Notes rest slightly quieter
  (`gem`: opacity ~0.62 vs 0.7 on task headlines).
- Label grammar unchanged: today shows the time (`+ 16:39`), date-only today shows
  `+ today`, else `+ yesterday` / `+ Dec 8` / `+ Jul 7, 2025`. Hover:
  `Created Sun, Dec 13 at 17:05 · yesterday`. Caret-on-mark reveals source bytes;
  copy returns full bytes; midnight rollover relabels live.
- `[by:: host.agent]` renders as a compact quiet robot pill beside the mark.
- **Truthful repair flag:** datetime in `created` marks cleanly on non-task lines
  (`allowCreatedDatetime: !isTaskLine`) but stays the dashed orange repair pill on
  `#task` lines, because Tasks truly cannot read it there. (Today DN7 makes a
  datetime a non-mark everywhere; that vector changes for non-task lines only.)

Before/after on a task block (evaluated today):

```text
Before:  • 16:39 — The research swarm should think hard!
         • 15:02 · 🤖 athena.foo — Verified nesting rules.
After:   • The research swarm should think hard!             + 16:39
         • Verified nesting rules.          🤖 athena.foo    + 15:02
```

Prose first, metadata last, logs still lead with their stamp — three roles, three
silhouettes.

### One shared reader

A single resolver in bob-cli (built on/next to `note_stamp.rs` and `task_fields`),
with a JS twin and shared vectors:

- Accepts trailing `created` field (date or datetime, `T` or space), the legacy
  italic lead (signed or not), and birth-note inheritance from the owning task;
  otherwise returns unknown. **No guessing**: no inference from frontmatter, file
  times, git, or ancestors; legacy `00:00` reads as "no time given," never as
  midnight.
- Notebook Card's `latest_created_date` already tolerates a time suffix (verified in
  `src/native/notebooks/scan.rs`); extend it to italic leads so legacy content keeps
  reporting.
- ~14 Rust files currently hand-roll `[created` handling; they converge on the
  resolver over time.

### Conversion rules

These rules are the reliability core.

| Change | `created` / `by` behavior |
| --- | --- |
| Note → task (split / `Ctrl+Shift+T`) | Field stripped from title, alias, and block ID; new task gets `[created:: today]`, date-only, entering NEW (no `fresh`, per `decisions:fresh-confirms-at-birth`). Idea age stays on the source stub. |
| Note → task (in-place promote, `Ctrl+Shift+]`) | Datetime truncated to date-only so the task line stays Tasks-safe. |
| Note ↔ requirement (`Ctrl+]` or card) | **Field bytes untouched** — toggling twice restores the line exactly. |
| Move, merge, tidy, scoop | Bytes unchanged (existing contract). |

The note↔req rule adopts `cld`/`cdx` (lossless) over `gem` (strip): the requirement
contract's *wording* changes from "a req never has `created`" to "**Bob never adds
`created` to a req and ignores one that is there**." This is a deliberate, minimal
[contract](#the-requirement-contract) amendment — it changes no lane/freshness/stats
behavior, and it is what makes the conversion card trustworthy. It needs a
decision-record update via `/sase_memory_write` in the plan. Fallback if rejected: strip
on note→req and accept the lossy round-trip (then the card copy must say so).

### The prerequisite split bug

**`bob-cli-xy`** (READY, filed by `cld`, independently verified by the lead): splitting
`- Ping Alice [created::2026-12-01]` today plans block ID `ping-alice-created`, alias
`Ping Alice created::2026-12-01`, and a task with two `created` fields (Tasks reads the
older date). `task_split/plan.rs` strips the italic lead but not the field; the JS twin
(`257-task-split-apply.js`) matches. Fix lands first, in both repos, with shared
vectors. The `Ctrl+Shift+]` promote path has the matching datetime gap.

### The conversion card

This is the new `Ctrl+Shift+T`: a consensus design across all five reports, reconciled.

- **A compact, keyboard-first card** modeled on existing Bob cards
  (`FreshnessDecayCardModal` / `CopyCardModal`): no search box, cleaned excerpt as
  title, 2 action rows with keycap badges and honest consequence subtitles computed
  from dry-runs of the real planners, muted key-hint footer.
- **Prompts only when ≥2 actions are legal**: a single-cursor authored note under a
  task (Split / Make requirement) and — adopting `gem`/`cld` over `grk`'s
  notes-only scope, since the task's own text names "convert to note" — a
  single-cursor open requirement (Split-carry / Convert to note; the note row
  disabled-with-reason when nested reqs make it illegal).
- **Enter = today's action.** On a note Enter splits; on a req Enter carries.
  Pressing the chord twice does what one press does now — muscle memory survives
  (every report insisted on this; `gem`'s req-default-Enter-converts variant is
  rejected for breaking it).
- Accelerators: `t` task, `r` requirement, `n` note. `j`/`k`/arrows/`Ctrl+N`/`Ctrl+P`
  move; Esc/`q`/`Ctrl+[` cancel with zero writes
  (`decisions:q-and-ctrl-bracket-mirror-esc`); focus restored on cancel, cursor
  lands on the result on success; one undo step.
- **Zero-ceremony bypasses, all unchanged:** counted `N<chord>` and visual selections
  split immediately; section bullets and nested notes (single legal action) run
  directly; task headline / drawer title keep the existing Tab-mark picker; Close
  Card carry stays direct; managed/log rows keep their teaching refusals.
- **`Ctrl+]` stays** the one-chord note↔req toggle; the card's `r` is the same
  writer (deliberate teaching redundancy).
- **Task → note demotion is out of scope** (merge/demote territory; the card can
  name `bob task merge` in its refusal copy). `gem`'s observation stands that this
  card later gives `^no-more-ctrl-shift-bracket` a clean retirement path.
- The card is plugin chrome over existing planners (`task_split` dry-run +
  `toggle_note_req`); bob-cli owns the planning, the plugin never re-parses anatomy.

[The conversion-card routing diagram](#figure-conversion-card-routing) traces how the
proposed chord would branch from an eligible single cursor to a prompt, an existing
bypass, or a cancel with zero writes.

<div id="figure-conversion-card-routing">

```mermaid
---
title: "Proposed Ctrl+Shift+T: prompt or bypass?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  ELIG{{"`**Eligible single cursor?**<br/>Note under task / open requirement`"}}
  LEGAL{{"`**Two or more<br/>legal actions?**`"}}
  BYPASS["`**Existing routing**<br/>Direct action, picker or refusal`"]
  DIRECT["`**Single legal action**<br/>Run directly`"]
  CARD["`**Proposed conversion card**<br/>Real planner previews`"]
  TASK["`**Task action**<br/>Note: split; requirement: carry`"]
  TOGGLE["`**Toggle note / requirement**<br/>Existing writer`"]
  CANCEL["`**Cancel**<br/>Zero writes; restore focus`"]
  ELIG -->|No| BYPASS
  ELIG -->|Yes| LEGAL
  LEGAL -->|No| DIRECT
  LEGAL -.->|Yes: proposed| CARD
  CARD -.->|Enter / t| TASK
  CARD -.->|r: requirement / n: note| TOGGLE
  CARD -.->|"Esc / q / Ctrl+["| CANCEL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ELIG,LEGAL decision
  class CARD focus
  class CARD proposed
  class BYPASS,DIRECT,TASK,TOGGLE,CANCEL outcome
```

_The proposed card appears only for eligible single-cursor choices; Enter preserves split or carry, and cancellation writes nothing._

</div>

## Rollout

Readers ship before writers, on every machine.

1. **Phase 0 — fix `bob-cli-xy`** ([the split bug](#the-prerequisite-split-bug): split
   field-stripping + promote datetime truncation, Rust + JS twins + shared vectors).
2. **Phase 1 — contract + reader (bob-cli).** `note_created` resolver + vectors;
   contract text in `docs/date-marks.md` (owner of display) referenced from
   `capture.md`, `task-anatomy.md`, `task-split.md`, `task-requirements.md`
   (amended wording), `notebooks.md`; additive JSON only. Optional read-only lint
   (`mus`).
3. **Phase 2 — display (bob-plugins).** Date-marks accept datetime `created` on
   non-task lines; `by` pill; truthful repair flag; DM/DN/RO vector updates; deploy
   via `bob plugins sync` to **all machines** before any writer changes (otherwise
   stale hosts show raw pills — `cld`).
4. **Phase 3 — writers (both repos).** Capture task-note/notebook writers,
   `Ctrl+Shift+O` / `o`/`O` settle stamping (one isolated CM6 transaction; one `u`
   removes only the stamp), backdate grammar; migrate the **2** existing task-note
   leads; keep legacy-lead reading forever. One clock snapshot per gesture
   (`BOB_NOW`-deterministic); bench capture lanes before/after. Likely `feat!` (see
   [the release train constraint](#release-train)). Record a decision (e.g. *created is
   the one creation key; notes trail, logs lead*) and update the Note Bullet glossary
   entry — both via `/sase_memory_write`.
5. **Phase 4 — conversion card** (bob-plugins + any bob-cli dry-run support).
   Routing matrix tests, disabled-row reasons, stale-snapshot guard, single-undo,
   light/dark goldens.

### Watch items

- Bob Mac Capture needs no code (thin client) but any capture preview/fixture drift must
  ride the exact-SHA macOS CI gate.
- `bob query` over note `created` should be smoke-tested explicitly (`cld`'s one
  native-engine attempt returned an empty table, unexplained).

## Acceptance criteria

Condensed:

- Capture at 15:02 writes `- Ping Alice [created::2026-12-14T15:02]`; splitting it
  yields ID `ping-alice`, exactly one date-only `created`, today's date; promoting
  in place yields a Tasks-readable task; completing a recurring task still creates
  the next occurrence with a single `created`.
- One Dataview/`bob query` lists notes by creation time without knowing two
  grammars; legacy leads and date-only fields still resolve.
- `2026-12-01: Talked to Bob` → `[created:: 2026-12-01]` (no `00:00`); an agent
  note carries `[by::]`; `Ctrl+]` twice restores the original bytes.
- Notes render prose-first with a quiet trailing `+` mark (today → time, else day;
  hover full datetime; caret reveals bytes; rollover relabels); datetime `created`
  on a `#task` line still shows the orange repair pill; logs and record notes are
  byte-for-byte unchanged.
- Card: Enter on a note splits; `r` makes a req in one undo step; `q`/`Ctrl+[`/Esc
  write nothing; counted/visual/picker/Close-Card paths behave exactly as today.
- Capture lanes stay inside latency budgets with before/after bench numbers; macOS
  CI green on the exact SHA for any bob-mac-capture fixture drift.

## Open questions and recommended defaults

1. **Key name?** → `created`. Closed unless Bryan objects.
2. **Times on task lines?** → No; defer to `^task-props-use-time`. If Bryan wants
   same-day task ordering sooner, the safe shape is a separate time field placed
   left of Tasks' fields and never written on recurring tasks (`cld` option D) —
   not a datetime in `created`.
3. **Field or lead for task notes?** → Trailing field (see
   [why it wins](#why-the-trailing-field-wins)). If Bryan vetoes the look after seeing
   Phase 2 mockups on long wrapped notes, the fallback is `grk`/`mus`'s shared reader
   with leads kept — Phases 0–1 are identical either way, so nothing is wasted.
4. **Note→req round-trip?** → Keep `created` bytes; amend the req contract wording
   ("never adds, ignores one present"). Fallback: strip, and say so in the card.
5. **Backdate grammar?** → Keep it; it writes date-only/datetime fields now.
6. **Notebook notes gain minutes?** → Yes for new notes; legacy date-only valid
   forever; no migration (an optional previewed tidy is a separate later bead).
7. **Card scope v1?** → Single-cursor notes *and* single-cursor open reqs; every
   batch/picker/managed path bypasses. If card fatigue appears, retreat to
   `grk`'s notes-only scope (a config nobody needs yet is worse than a scope cut).
8. **Birth notes?** → Stay unstamped (inherit the task's day). Revisit only in the
   blocked "create date to any captured note" task.
9. **Record journals / track mirrors?** → Keep leads now; any migration is its own
   future task with an audited preview.
10. **Same bead or split?** → One epic, with Phase 4 (card) independently
    shippable; splitting the card into its own linked bead is equally acceptable
    if the planner prefers smaller reviews.

## Out of scope

Keep these off the bead:

- Renaming `created`
- Datetimes in task `[created::]` (`^task-props-use-time`)
- Backfilling history
- Task→note demotion
- Stamping birth notes / `%n` / Gap Notes / event descriptions
- A Mac Capture card
- Frontmatter YAML `created:` (file-level, Property Card's domain)
- Replacing or forking the Tasks plugin

## Sources and method

This is a lead consolidation of five independent swarm reports (`cdx`, `cld`, `grk`,
`mus`, `gem`) plus the lead's own verification, 2026-12-14.

- Five swarm reports in this directory (`__cdx`, `__cld`, `__grk`, `__mus`,
  `__gem`); `grk`'s figures (`today_encodings.png`, `conversion_routing.png`) ship
  alongside.
- Lead verification (2026-12-14): `~/bob/bob.md` task + linked tasks; live-vault
  scan isolating the 2 italic-lead task notes from log rows; `sase bead read
  bob-cli-xy`; bob-cli `48ca45ad` — `src/native/task_split/plan.rs` (lead stripped,
  field not), `src/native/notebooks/scan.rs` (`extract_created_dates` tolerates a
  time suffix), `docs/date-marks.md` (DN7 datetime non-mark; `00:00` sentinel at
  :282); decisions roster (124 records).
- Governing decisions: `task-block-anatomy`,
  `task-reqs-are-met-with-their-task` (amended wording proposed),
  `task-log-entries-are-stamped-at-write`, `fresh-confirms-at-birth`,
  `notebook-routes-write-notes`, `capture-bullets-mirror-the-task-block`,
  `q-and-ctrl-bracket-mirror-esc`, `mac-capture-is-a-thin-client`,
  `capture-keystrokes-have-latency-budgets`,
  `bob-cli-releases-ride-a-daily-train`, `drawers-keep-their-names`,
  `card-editors-cover-authored-type-fields`.
- External (from the reports): Tasks issue #3372 (date format configurability
  closed "not planned", 2026-06); Tasks Dataview-format docs; Dataview
  types-of-metadata docs; WAI-ARIA modal-dialog pattern.
