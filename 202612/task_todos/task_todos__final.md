# Task TODOs in Bob — consolidated design research

**Bead** `bob-cli-13l` · task `sase_bob.md#^tasks-todos` · lead consolidation of four
independent reports (`task_todos__cdx.md`, `task_todos__cld.md`, `task_todos__grk.md`,
`task_todos__gem.md`) plus the lead's own verification · 2026-12-22.

## Verdict: build it

All four researchers and the lead agree: **build this, as one small feature, not a new
task system.** A task tagged `#agent` is a prompt handed verbatim to an LLM worker, and
SASE already proved the idiom for exactly this risk: highlight draft markers, show a
`TODO N` count, and confirm before launch. Bob's gap is real — nothing today tells you,
at the task line, at a link to it, or at the moment you arm `#agent`, that the task is
still half-written. TODOs stay **derived, display-and-guard only**: no new tag, field,
anatomy role, lane effect, status, walk, or dashboard. The bead's one formal
requirement (warn before `#agent`) is the spine; the notes (render differently, count
on links, highlight) are the same feature seen from three surfaces, and all of it
should ride **one shared detector** so what is lit is what is counted and what is
counted is what warns.

The feature is rare-by-design: the vault has exactly **two open tasks with a real TODO
today, and zero agent-armed tasks with one**. That argues for a warning and quiet
marks, and against anything heavier.

## Evidence base

### The vault (three independent scans, convergent)

- **Real TODOs are colon-prefixed.** Every authored placeholder found in live tasks and
  in the git history of the main task notes begins `TODO:` — e.g.
  `TODO: describe what this would be used for!` (open since 2026-11-08) and
  `TODO: good support for "took panel"` (cld found four of four in history; cdx's
  687-open-task sample found the same two live ones; the lead re-confirmed both lines
  via read-only `bob query`).
- **Bare-word matches are prose *about* TODOs.** The only standalone bare `TODO` hits
  are this bead's own note (“Any task containing a TODO should be treated…”), a legacy
  `@TODO:` import on a cancelled task, and a one-word stub line in a prompt note. A
  substring match (`TODOs`, `TODO2`) would also flag this bead's title.
- **Scale:** ~690 open tasks, ~7,700 notes, only ~131 notes contain the string `TODO`
  at all (cld) — detectors can use a cheap substring prefilter, and false positives are
  *permanent* (a vault note lives for years; a SASE composer prompt lives for minutes).

### SASE's shipped contract (what to copy, what to adapt)

From `_todo_highlight.py`, `prompt-input.md`, and its commit history
(`5839250965`…`dc6ef5fade`): one function drives the chip, the `TODO N` pill, and the
pre-launch confirmation; headers are bold navy `#00005F` on gold `#FFD700` (~11.5–12.9:1
contrast, both themes); only a header ending in `:` warms the rest of the line in
italic, and an exact bullet-leading `- TODO:` tints that whole list item; inline and
fenced code never count; lowercase and non-boundary identifiers never count; the
confirmation is neutral, defaults to *Keep editing*, and approval launches the text
**unchanged**. Two SASE details must *not* carry over: the 80,000-byte/1,200-line
display cutoff must never gate a write (cdx), and SASE's *bare* `TODO` match is wrong
for a long-lived vault (see the adjudication below).

### Bob facts the lead verified in-repo

- **The mail-close card is Bob's existing confirm grammar** and it mirrors this problem
  exactly: one calm card per gesture, only a deliberate `y` (Mac `Y`) confirms, every
  other key keeps the task, dry-run returns a digest and writes nothing, a real run
  without the digest refuses (`docs/mail-close-card.md`;
  `src/native/capture/mail_close.rs`). **Correction to cdx and gem:** the refusal is
  `CaptureErrorKind::Io` — **exit 1**, not exit 2 — with codes
  `mail_close_confirmation_required` / `mail_close_confirmation_mismatch` and the
  payload repeated on the error. The TODO gate should mirror this byte for byte.
- **`bob agents requests` is `schema_version: 3`** and its JSON fields are documented
  as additive (`docs/agents.md:744–790`), so `todo_count` / `todos[]` land without a
  schema bump. Requests already report the `sase_block` with a `sha256:` revision.
- **Shared-vector twins are the established cure** for cross-language parsers
  (`tests/fixtures/task_anatomy/vectors.json`, `tests/fixtures/mail_close/vectors.json`
  — “bob-plugins copies them byte for byte”).
- **Link-mark placement contract** (`docs/task-link-marks.md`): ledger rows wear no
  status ring (v1 `ledger_rows = skip`), but under `ledger_rows = show` an agent robot
  mark already renders after the link and before the off-clock chip — the TODO pill
  slots into that same trailing group.
- **Three namespace collisions to document, not fight:** `TODO` is the Tasks status
  type string for Ready (`docs/reference/vault-format.md:58`); the READY lane docs call
  the backlog the “visible TODO pool”; and `bob prose` already treats `TODO`/`TBD`
  case-insensitively as an empty-section stub (`src/native/prose/outline.rs:278`).
  This feature is none of those; `docs/task-todos.md` must say so.
- **Governing decisions** (roster read; full texts of the three disputed ones read):
  `decisions:task-block-anatomy` (closed role set, display-only marks, one Rust
  authority; explicitly *rejected* rails and zone washes),
  `decisions:task-owned-sase-blocks` (payload opaque, no SASE import),
  `decisions:capture-edits-sase-blocks` + `decisions:machine-owns-agent-request`
  (capture grammar is now 54; `%o:agent` can arm and set the recipe in one write),
  `decisions:capture-tags-existing-tasks`, `decisions:task-card-tags-toggle-catalog`,
  `decisions:task-reqs-are-met-with-their-task`, `decisions:task-lanes-are-sticky`,
  `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets`,
  `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:bob-cli-releases-ride-a-daily-train`.
- **Small citation fixes:** `capture_flag_guard.rs` (cited by cdx) does not exist — the
  new flag registers in `capture/cli.rs`, help, completions, and the compatibility
  tests; the capture guards that do exist are `link_guard.rs` / `shell_guard.rs`.

## The one real disagreement: what counts as a TODO

| Position | Held by | Core argument |
| --- | --- | --- |
| SASE parity: bare `TODO` counts | cdx, grk | One grammar across SASE and Bob; the stub line whose whole text is `TODO` stays caught; accept this bead's own note as a tolerable false positive |
| Colon required: `TODO:` / `TODO(owner):` only | gem | 100% of real vault TODOs use the colon; a vault false positive is permanent, stamps `TODO 1` on every link, and fires the `#agent` warning forever |
| Colon required **plus** a standalone stub row | cld | Same evidence as gem, but a row whose entire text is `TODO` is a real placeholder and should count |

**Adjudication: cld's hybrid.** A TODO marker is:

1. `TODO:` or `TODO(owner):` — uppercase, case-sensitive, anywhere in eligible prose:
   `(?<![\w#@])TODO(?:\([^()\n]+\))?:(?!:)`; or
2. a **stub row**: a list item whose entire content (after the bullet/checkbox and an
   optional capture note stamp) is exactly `TODO` or `TODO(owner)`, with optional
   trailing `.` `!` `?` `…`.

Why this beats SASE parity here: the composer is ephemeral and the vault is not; the
false positive is not hypothetical (it is this very bead, which would wear a permanent
wrong badge and warn on its own delegation); all real usage already has the colon; and
the rule teaches itself — the marker lights the moment the colon is typed. The one cost
is that `- TODO write the copy` (bare word plus prose, no colon) stays unlit; cld
measured zero instances of that form in the vault. The owner suffix is literal text
(no people lookup); empty parens `TODO():` leave a bare non-marker; `@TODO:`/`#TODO:`
are excluded by the look-behind. Implement the boundary checks explicitly in Rust and
JS — Python/JS/Rust `\w` differ on Unicode — and pin fixtures on émoji/accented
neighbors (cdx). This is **reversible in one regex** if Bryan prefers strict SASE
parity; flagging that trade is the point of calling it out.

## Scope: which text counts (consensus, two adjudications)

The count means **markers in the task's retained authored prose** — approximately the
text `bob agents requests` would hand an agent. Each surface must consume the same
classifier output (`task_anatomy` roles), never re-derive it from bytes.

| Counts | Never counts |
| --- | --- |
| Task title line (outside code/comments/link targets/`[k:: v]` fields) | Nested `#task` subtasks — each owns its own count; never rolls up (also terminates cycles) |
| Open requirements at any depth, and their notes/continuations | Dropped `[-]` / carried `[>]` requirement subtrees |
| Note bullets — loose, under reqs, inside drawers | **Drawer titles** (a drawer named `TODO` is a name, per `decisions:drawers-keep-their-names`; grk's inclusion is outvoted) |
| Unchecked checklist rows | Checked/cancelled checklist rows |
| Authored continuation lines | Managed logs, link lines (`DEPENDS ON:` …), Gmail wires, `⚠️ AGENT:` refusal rows, stamps, attachments |
| **The task's direct ```` ```sase ```` recipe fence, as raw text** (see below) | Ordinary code fences, inline code, `%% %%` comments, struck text, URLs, complete wiki/Markdown links incl. aliases, embeds, frontmatter |
| | Closed tasks: count 0, no pill; inline chips render faded (matches the closed-owner fade and link-marks' “closed targets show no mark”) |

**Adjudication — the SASE fence is in (grk + gem over cdx/cld).** The recipe *is* the
agent's prompt, and `@route+id %o:agent %sase: …` arms and writes it in one capture
gesture — a `TODO: pick model` there is precisely the half-baked handoff Requirement 1
exists to catch. A substring scan of `sase_block.text` parses no SASE grammar, so
`decisions:task-owned-sase-blocks` opacity holds. Code fences nested inside the payload
are still skipped. Inline *highlighting* inside the fence is delegated to the bob-sase
plugin using the same CSS classes (gem), or deferred — but the **count and the warning
include it** from day one.

Resolving a TODO is deleting or rewriting the marker (or checking off its checklist
row); mentioning one literally takes backticks. Nothing is ever written to the vault
to store a count.

## Rendering: one mark, one pill, three surfaces

Keep every existing Bob mark untouched (checkbox, ring, diamond, tray, dot, robot,
off-clock chip). Color is never the only signal — the word `TODO` and the numeral carry
the meaning in grayscale and forced colors.

1. **Inline marker chip.** A `Decoration.mark` (never `replace`) over the literal
   header: bold `--bob-todo-ink: #00005f` on `--bob-todo-bg: #ffd700`, small radius,
   padding balanced by negative margin so nothing shifts; a thin ochre hairline keeps
   gold crisp on light themes (gem's theme-hook CSS is the reference). Caret, Vim
   motions, selection, search, and copy stay native; selection wins over the chip (a
   bug SASE fixed once already). **Keep the colon-gated warm-italic body** (cdx, grk,
   gem over cld's drop): foreground-only blend toward gold, one physical line, except
   the exact bullet-leading `- TODO:` item, whose body flows through that item's own
   continuations — and always stops before a nested `#task` or excluded subtree.
   Reading view gets the same classes via a post-processor.
2. **Task-line pill.** A `TODO N` capsule (tabular digits, ~0.76–0.82em, `TODO 1` even
   at one — a bare numeral reads as priority or link count) after the title content,
   before trailing metadata, visible even when children are folded. If the line carries
   a live `#agent` request tag, the pill upgrades to a warning-ringed `⚠ TODO N` (gem)
   — this is the whole hand-typed-tag story in one glance. Clicking the pill unfolds
   and jumps to the first marker (polish; keep `Mod+click` semantics consistent with
   link marks). **No dashed left rail** — `decisions:task-block-anatomy` already
   rejected rails and washes for exactly this surface; gem's option 2 is out.
3. **Task-link pill.** Same capsule in the trailing group **after** the link, after the
   agent robot, **before** the off-clock chip — on prose links that qualify for a
   status ring, on query/popover/transclusion renders, and on dedicated Pomodoro ledger
   Task Link rows (which keep their no-ring rule; the pill follows the agent-mark
   precedent at `docs/task-link-marks.md:107–112`). Closed, unresolved, ambiguous, or
   embed targets show nothing. Managed `DEPENDS ON:`/`LINKS:` chips are Phase-2+
   (render inside the chip renderer, never by running the prose decorator through
   managed rows — cdx). Tooltip: up to three short plain-text excerpts then `+N more`,
   `::` sanitized, count-only on cross-note links read aloud (don't leak note text into
   unrelated pages' accessibility tree). **No pill while the count is unknown** — a
   confident wrong zero is the worst failure; render nothing, then refresh.

**Cross-note counts need a new index** (the link resolver only proves the target line).
Consensus design, best articulated by gem's three tiers with cdx's cache discipline:
live open editor documents first (same-frame, unsaved edits included); then a bounded
LRU per-note cache keyed by path+revision+settings, filled off the render path by one
coalesced `cachedRead` per visible target note, with an `includes("TODO")` fast path
(≥98% of notes exit on one substring check); invalidated via `metadataCache.on
("changed")` (re-parse the delivered string — zero disk I/O), rename/delete/close, and
child-only edits; zeros cached only after a complete scan; late results dropped by
generation check (the pattern already lives in `279-plugin-task-theme-api.js`). Never
read disk during paint; never spawn per link. Budgets: hold the existing ~25 ms
1,000-line/2,000-link viewport benchmark; capture keystroke cost is **0 ms** because
detection runs only at preview/commit (`decisions:capture-keystrokes-have-latency-budgets`).

## The warning: one trigger, one card, every Bob writer

**Trigger predicate** (cdx's formulation, unanimously endorsed in substance):

```text
newly_armed = final staged text carries live #agent
              AND (new task | previously untagged | closed tagged task reopened)
warn        = newly_armed AND todo_count(final staged task block) > 0
```

Evaluate the **final composed text** per target, after directive and unique-prefix
expansion (`decisions:task-tags-expand-unique-matches`), immediately before the write —
never a six-character search for `#agent`, never aggregate tag deltas (a remove+add
across two tasks nets zero — cdx). Tag removal, re-adding an existing tag, moving an
armed task, or adding a TODO to an already-armed task never asks (the last shows the
`⚠` pill instead). Existing hard refusals (retired tags, signed-agent rules,
`tag_conflict`) always win; the card never jumps that queue.

**Grammar: the mail-close card, not a new dialog** (grk's position, adopted). Bob users
already have one set of fingers for “dangerous write asks first”: a calm card, `y`
confirms, Enter/Esc/`q`/Ctrl+[/every other key keeps, `event.repeat` ignored, one card
per gesture, an upstream confirmation travels down so nothing asks twice. SASE's
*Keep editing*-focused dialog has the same safety property, but Bob should speak Bob.
Approval sends the task **as written** — markers included — because sometimes resolving
the marked question is exactly the agent's job (unanimous: warn, never refuse).
Approval binds to content: the digest covers the ordered marker spans and staged text,
so editing any marker (even swap-one-for-another at equal count — cdx) invalidates it.

```text
Arm #agent on a task with 2 TODOs?
sase_bob.md · Add new `!!` capture syntax…

  TODO: good support for "took panel"
  TODO(bryan): pick the confirm copy

[ Keep untagged ]        [ Arm anyway  y ]
y arms the task · every other key leaves #agent off
```

```mermaid
---
title: "When does Bob ask before arming #agent?"
accTitle: "Confirm gate for arming a task that still has TODO markers"
accDescr: "A Bob write that would newly add the agent tag scans the final staged task text. Zero markers writes the tag exactly as today. One or more markers show one mail-close-style confirm card; a deliberate y arms the task and any other key writes nothing."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  WRITE["`**Bob write**<br/>would newly add #agent`"]
  SCAN["`**One scanner**<br/>final staged task text`"]
  Q{{"`**Any TODO markers?**`"}}
  ARM["`**Write #agent**<br/>bytes match today's`"]
  CARD["`**Confirm card**<br/>count and excerpts`"]
  Q2{{"`**Deliberate y?**`"}}
  KEEP["`**Write nothing**<br/>draft and focus kept`"]
  WRITE --> SCAN --> Q
  Q -->|"No"| ARM
  Q -->|"Yes"| CARD --> Q2
  Q2 -->|"Yes"| ARM
  Q2 -->|"No"| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class WRITE,SCAN,CARD focus
  class Q,Q2 decision
  class ARM outcome
  class KEEP muted
```

*Both routes into **Write #agent** (no markers, or a deliberate `y`) produce the same
bytes a tag write produces today; cancelling writes nothing and keeps the draft,
selection, and focus.* (Rendered with Mermaid CLI 12.0.0 under the PDF config:
444×874 px, fit 100%.)

### Per entry point

- **Capture (`bob capture` CLI, Obsidian panel, Bob Mac Capture).** Mirror
  `mail_close.rs` exactly: after batch staging, scan every task that newly gains
  `#agent` (new `#agent` task, `%o:agent` on an existing target, unique-prefix
  expansion, a later bulk item or clipboard expansion that adds the only marker — check
  the final staged Markdown, not per-item syntax). Dry-run adds an additive
  `agent_todo` object `{ digest, total, tasks: [{path, line, block_id, title, count,
  excerpts[]}] }` plus per-row `todo_spans` for thin-client painting; a live run
  without `--agent-todos <DIGEST>` refuses **Io-class, exit 1,
  `agent_todo_confirmation_required`** (mismatch: `…_mismatch`), writing nothing; an
  interactive TTY prompts `[y/N]` default No. The digest hashes the staged marker
  spans and plan identity, not the clock minute (grk; test across a minute boundary —
  cdx). The Mac renders the banner and card from bob's JSON only
  (`decisions:mac-capture-is-a-thin-client`), resubmits once with the digest, and shows
  a clear upgrade message on an old executable; old clients against new bob get the
  safe refusal. Register the flag in `capture/cli.rs`, help, completions, and
  compatibility tests. New refusals on formerly-successful submissions are a contract
  break: **mark `feat(capture)!`**, never touch versions or CHANGELOG
  (`decisions:bob-cli-releases-ride-a-daily-train`). No new sigil, no grammar bump.
- **Task Card → Tags (`g`).** The stage already holds target note text and a
  `confirmArmed` two-step for ≥2 additions. Extend its arming condition to “any target
  gaining `#agent` has markers”, show the counts and first excerpts in the footer the
  moment `#agent` is toggled, and resolve the final per-note text against the complete
  current documents **before** the commit path, with the mail-close-style explicit
  confirm (batch copy: “Add #agent to 3 tasks? 2 of them contain 4 TODOs.”). Recheck
  inside the synchronous `vault.process` callback; a stale child edit (same title, new
  marker) must void the approval (cdx's sharpest test). Honor existing skip semantics,
  undo grouping, and `decisions:q-and-ctrl-bracket-mirror-esc`.
- **Task Card → Delegate (`d`).** The banner shows the TODO summary as soon as the
  stage opens; choosing Do/Plan/Research enters the existing pending sub-stage, which
  lists the markers **and** any recipe diff on one screen — never two stacked
  confirmations (cld's “never ask twice” + mail-close “one card per gesture”).
- **Other writers.** Inventory the long tail where a write can create an armed task —
  task restore, recurring spawn carrying a recipe, promotion of a tagged bullet, gkeep
  import (cdx's list: `task_status_hooks_write/apply.rs`, `task_move/restore.rs`,
  `task_recur/spawn.rs`, `gkeep/pull.rs`). For an unattended path with no way to ask,
  hold that one operation with an actionable reason rather than silently stripping the
  tag or silently writing it.
- **Hand-typed `#agent` (Obsidian, Vim, mobile, git sync).** **No modal, ever** —
  CodeMirror filters are synchronous and replay-unsafe, and at the final `t` of
  `#agent` the user may be typing `#agents` (cdx). The armed `⚠ TODO N` pill appears
  the instant the tag lands; `bob agents requests` reports the count; the sase-bob
  launch gate shows it. This is the honest limit of “before” (adjustment 3 below).

### After `y`: tell the agent (defense in depth)

`bob agents requests` gains additive `todo_count` and a short `todos[]`
(header + excerpt + location) per request; human output shows the count beside the
task. The sase-bob bridge can then prepend one line to the worker prompt — “This task
has 2 open TODOs; treat them as open questions and say how you resolved each” (cld) —
and `launch_gate.py` appends a count-only `· ⚠ N TODOs` to `Launch <bead>?`, which
catches hand-typed and synced tags while preserving the gate's no-vault-text invariant
(gem). Dispatch is **never** held or skipped (unanimous): the tag is already an
explicit arm, and stalling the bridge would trap “TODO: fix the failing test” tasks.
Both sase-bob touches are a separate repo's change — file a coordination bead; the
schema tolerance of the bridge to unknown request keys is the one unverified consumer
(grk, cld).

## Explicit adjustments to the brief

| # | Brief said | Adjusted to | Why |
| --- | --- | --- | --- |
| 1 | “a TODO” (undefined) | `TODO:` / `TODO(owner):` anywhere in eligible prose, plus a standalone `TODO` stub row; uppercase; code/comments/links never count | The word alone mis-flags 2 of 4 historical tasks including this bead itself; every real marker has the colon; deliberate divergence from SASE's bare-word rule, reversible in one regex |
| 2 | “warned” | Warn-and-confirm (mail-close card, `y` arms, text sent unchanged); never refuse, never strip the tag, no “always allow” | Research agents are often sent precisely to resolve the open question; Bob already owns this confirm grammar |
| 3 | “before adding” | Guaranteed pre-write only for Bob-controlled writes (capture on every surface, Task Card Tags/Delegate, tag-writing maintenance paths); hand-typed/synced tags warn immediately *after* via the `⚠` pill, `bob agents requests`, and the launch-gate count | No sane interrupt exists mid-keystroke; a true any-source guarantee would need durable cross-machine consent state at dispatch intake — a different, heavier decision nobody recommends (cdx) |
| 4 | “task link … how many” | The count also renders on the task's own line (folded included) and on Pomodoro ledger Task Link rows | The row you edit and the Today surface you scan should wear the same fact as the links |
| 5 | “any task containing” | Scoped to retained authored prose incl. the SASE recipe fence as raw text; subtasks, logs, managed rows, drawer titles, dropped/checked items, code, and closed tasks excluded | Otherwise history, quotes, and other tasks' titles inflate the number; the recipe is the prompt being armed |
| 6 | (silent) | The agent is told about surviving TODOs (`todo_count`/`todos` on requests, bridge prompt line, count-only launch-gate chip) | Makes “arm anyway” safe and covers the hand-typed path |
| 7 | “treated differently” | Display and guard only: no lane/status/freshness/walk/close effects, no new anatomy role, no stored counter, no `TBD`/`FIXME`, no dashboard | Upholds `task-block-anatomy`, `task-lanes-are-sticky`, `task-status-is-derived`; tasks with TODOs must stay plannable |
| 8 | (silent) | Highlighting is task-scoped | Prose notes already have their own `TODO`/`TBD` stub feature in `bob prose` |

**Rejected alternatives** (all four reports concur): a `#todo` tag / stored field /
new status or drawer (goes stale; TODOs vanish by deletion); deriving Blocked
(lanes are Bryan's); hard refusal anywhere; a hold at dispatch or a second confirm at
`bind` (the human confirm belongs where the tag is added); promoting TODOs to
requirements (a req describes the work; a TODO says the description is unfinished);
importing SASE's detector code (shared *vectors*, separate twins); counting a target's
TODOs into the host task via links (no import across links, ever).

## Conformance vectors and acceptance

One pure Rust authority `src/native/task_todos.rs` composed over `note_tasks::scan` +
`task_reqs` + `task_anatomy`, returning per-owner count and ordered hits with row kind,
line, and half-open UTF-8 header/body spans relative to the raw line (never normalize
before matching — cdx). Shared fixtures at `tests/fixtures/task_todos/vectors.json`;
byte-identical JS twins in bob-plugins run them verbatim. Merge gem's TTD1–16 with
cdx's boundary set; the load-bearing rows:

| Case | Count |
| --- | --- |
| `- TODO: pick API` · `- [ ] TODO: measure p95` · `TODO(bryan): check` | 1 each, body spans |
| Stub row `- TODO` / stamped `- *2026-12-22 14:30* — TODO: check` (+subtree) | 1 each |
| This bead verbatim: title `…TODOs!`, note “a TODO should be treated…” | **0** |
| `- TODO write the copy` · `@TODO: legacy` · `#TODO:` · `todo:` · `TODO()` | 0 |
| `` `TODO: x` `` · fenced · `%% TODO: x %%` · `~~TODO: x~~` · `[[TODO#^a\|TODO: alias]]` | 0 |
| Direct ```` ```sase ```` fence containing `TODO: pick model` (nested code fence inside: 0) | 1 |
| Work-log / LINKS row / drawer titled `TODO` / dropped req subtree / checked item | 0 |
| Nested `#task` child with own marker | parent 0, child 1 |
| Two headers one line `TODO: a TODO(ops): b` | 2, bodies don't overlap |
| Closed task with leftover marker | 0, faded paint, no pill |
| Unicode neighbors (`éTODO`), CRLF, unclosed fence, marker past SASE's 80 KB display cutoff | per-rule; the cutoff never gates a write |

End-to-end acceptance is this bead itself: its title and notes contribute zero; adding
`TODO:`-colon markers lights them; `%o:agent` on it raises the card; Enter leaves it
untagged; `y` writes exactly the normal bytes. Interaction tests: stale-approval
(child edited under an open card), add+remove swap across two tasks, fast Return
beating the Mac preview, duplicate block IDs staying neutral, fold/alias/same-note
links tracking the live owner, and the light/dark/forced-colors/screen-reader pass
(cdx's readiness table is the fullest checklist; adopt it).

## Build order

1. **bob-cli core:** `task_todos.rs`, shared vectors, `docs/task-todos.md` (grammar,
   scope, the three name collisions, display contract), `todo_count`/`todos` on
   requests.
2. **bob-plugins:** JS twin + TaskTodoIndex + the three surfaces (bob-ledger-tools,
   session toggle `Toggle task TODO marks`, default on) and the Task Card `g`/`d`
   guards (bob-navigation-hotkeys). Delivers Requirement 1 for the common path; ship
   via `bob plugins sync`.
3. **bob-cli capture gate + Mac:** `agent_todo` dry-run object, digest flag, refusal
   codes (`feat(capture)!`); Mac banner/card in bob-mac-capture (coordinated release;
   `Scripts/macos-ci-check` before landing Swift and `--landed` after push, through
   `/sase_monitor`). Bench capture p95 before/after; hold the viewport benchmark.
4. **sase-bob (coordination bead) + polish:** bridge prompt line, launch-gate count,
   dep-chip sub-badges, pill click-to-jump.

Rollback: the visual toggle disables paint independently; CLI enforcement stays while
clients update. After landing, record two decision records (via the memory-write flow):
*what counts as a task TODO marker* and *TODOs warn but never block*.

## Open questions, each with a recommended default

1. **Bare `TODO` mid-prose counts?** Default **no** (colon or standalone stub). The
   single judgment call Bryan may want to overrule; one-regex reversal, vectors ready
   for both.
2. **SASE recipe fence in the count?** Default **yes**, raw-text scan only; fence
   highlighting delegated to bob-sase.
3. **Confirm grammar?** Default **mail-close card** (`y` arms) on every surface,
   folded into existing Tags/Delegate confirm stages so a gesture asks once.
4. **Closed tasks?** Default count 0, no pill, faded chips; reopening restores.
5. **Hand-typed tag feedback?** Default `⚠ TODO N` pill + requests + gate only; no
   notice, no auto-strip, no dispatch hold.
6. **Launch-gate chip and bridge prompt line (sase-bob)?** Default yes, count-only in
   the gate; verify the bridge tolerates unknown request keys before relying on it.
7. **`TBD`/`FIXME`, walks, dashboards, dep-chip badges, close guards?** Default no for
   v1; revisit if open tasks with TODOs grow well past today's two.

**Recommendation to the planner:** build exactly this — one Rust detector with shared
vectors, SASE's navy-on-gold visual grammar behind Bob's theme hooks, a `TODO N` pill
on the task line and its links, and one mail-close-style confirmation wherever Bob
itself would newly arm `#agent` — and nothing more until usage earns it.

## Sources

Predecessor reports (this directory): `task_todos__cdx.md` (edge-case authority:
ownership, caching, approval freshness, Unicode, writer inventory),
`task_todos__cld.md` (vault/history evidence, colon rule, four-step build, mockup in
`task_todo_markers__cld_assets/`), `task_todos__grk.md` (mail-close grammar, SASE-fence
inclusion, vectors; specimen PNGs alongside), `task_todos__gem.md` (TaskTodoIndex,
theme CSS, entry-point map, TTD vectors, phased roadmap). Lead verification: bob-cli
`453140b9` — `src/native/capture/mail_close.rs`, `src/native/capture/cli.rs:858`,
`src/native/capture/output.rs` (exit classes), `src/native/agents/requests.rs:109`,
`src/native/prose/outline.rs:278`, `docs/mail-close-card.md`,
`docs/task-link-marks.md:11,95–135`, `docs/agents.md:744–814`,
`docs/reference/vault-format.md:58`, `tests/fixtures/{task_anatomy,mail_close}/`;
decisions roster plus full texts of `task-block-anatomy`, `task-owned-sase-blocks`,
`capture-edits-sase-blocks`; read-only `bob query` against `~/bob` (2026-12-22).
