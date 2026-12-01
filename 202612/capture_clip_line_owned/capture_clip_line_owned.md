# `%c` in many more contexts: make the clip line-owned

> **Research query:** How should the `%c` capture directive be allowed in many more
> contexts than the limited set it is allowed in today, with a design that is
> intuitive, reliable, and beautiful? Is this a good idea, would a different approach
> be better, and which requirement adjustments are justified, ending with a
> recommended solution?

![Infographic: make %c belong to its line, contrasting today's refused screenshot draft with the proposed line-owned placement, one shared placement rule across menu, parse, preview, and commit, honest refusals, and the three-phase rollout](capture_clip_line_owned_infographic.png)

## Bottom line

**Build it — but not as "allow `%c` in more contexts."** Four of the five reports
independently converged on the same diagnosis: the refusals are symptoms, and the cause
is that `%c` is an **item-wide** directive that merely *looks* line-placed. Every `%c`
on any physical line is hoisted into one `ParsedCaptureText.clip` slot, so a multi-note
item has no answer to "which note owns the paste" and refuses, while a child-line `%c`
on a new task silently lands under the *parent*. The fix is one rule, not a longer
allowlist:

> **`%c` files the clipboard beneath the line it is typed on. A bullet that holds only
> `%c` is a slot: the clipboard lines take its place.**

That makes `%c` the content member of a three-scope `%` taxonomy — item directives
(`%n %t %l`) shape the whole item, task directives (`%f %s %z %p %o`) configure their
line's task (`decisions:capture-task-directives-are-line-owned`), and `%c` lands where
you type it. [The screenshot case](#what-the-screenshot-shows), requirements, drawers, nested notes, multi-note
items, non-close `@route:id` links, notebook notes, and project-note task rows all fall
out of [the one rule](#the-recommended-rule) with no per-context grammar.

Three more findings shape the [recommendation](#recommended-solution):

1. **The current model is not just limited — it is defective.** The lead reproduced
   [three pre-existing bugs](#confirmed-defects) the gem report uncovered, including silent clipboard **data
   loss** (`@route+id [ ] Fix issue %c` reports success, prints the clip line, and
   writes none of it). Filed as beads `bob-cli-so` and `bob-cli-sp`; the completion
   menu's unconditional `%c` row and the silent `capture-parse` (existing bead
   `bob-cli-gk`) complete the picture. "Reliable" is not hardening an expansion; it is
   fixing a model whose surfaces already disagree.
2. **Reliability fixes ship first and are not breaking** ([Phase 0](#phase-0-makes-the-surfaces-agree)): one shared
   placement resolver behind the menu, `capture-parse`, the dry-run preview, and the
   commit, plus honest disabled rows and refusal copy that uses the user's own route
   and text instead of `@foo+bar Call Morgan`.
3. **The expansion is [one deliberate grammar break](#phase-1-makes-the-clip-line-owned)** (revision 40 → 41,
   `feat(capture)!` on the release train,
   `decisions:bob-cli-releases-ride-a-daily-train`): a child-line `%c` under a new
   task moves from "under the parent" to "under its own line." The old result stays
   one edit away (put `%c` on the parent line), and the preview shows the new
   placement before anything is written.

## What the screenshot shows

```text
@bob+gap-time
- [ ] Fix issue %c
```

The intent is unambiguous: add the requirement "Fix issue" to the existing task
`^gap-time` (a first-level checkbox under a task is a Task Requirement, never a nested
`#task` — `decisions:task-reqs-are-met-with-their-task`,
`decisions:capture-bullets-mirror-the-task-block`), with the copied evidence beneath
that requirement. Surface by surface (cld, grk, confirmed by probe):

1. The `%` menu offers **Clip** as enabled — its only disabled reason today is the
   template one (`capture_complete/directives.rs:255-259`).
2. `capture-parse` reports no diagnostics, so the editor draws no red underline
   (bead `bob-cli-gk`).
3. Only the dry-run preview refuses, with `multi_note_marker`: *"`%c` decorates a
   single note: put the note on the `@foo+bar` line to clip it (`@foo+bar Call
   Morgan %c`)"* — generic placeholders instead of the user's route and text.
4. The Mac panel shows the same message twice (error block with a useless **Retry**,
   plus the preview pane) under "Preview failed."
5. The suggested rewrite is **lossy**: `@bob+gap-time Fix issue %c` writes a plain
   *note* titled "Fix issue," silently dropping the `- [ ]` requirement the user typed.

Worse than the refusal is the inconsistency it sits in. These three drafts look
identical where it counts and behave three different ways (cld's probes):

```text
@bob            Fix thing          @bob+gap-time
- text %c       - text %c          - text %c
→ under text    → under Fix thing  → refused
```

(The first works because a list header explodes each bullet into its own item.) No
rule a user can hold in their head produces those answers — that is the "intuitive"
failure, and whitelisting more contexts would deepen it.

## Ground truth today

Probe-verified across reports.

**Works:** new-task parent lines (`Fix issue %c`, with `%s`/`%p`/`#type` in any
terminal order); single-note `@route+id Call Morgan %c` (clip nests under the note);
clipboard notes `@route+id %c` / `@route+id#drawer %c` (clip lines directly under the
task or drawer, no wrapper); list bullets `@dev` / `- Fix A %c` (per-task); multi-target
fan-out `@a+x @b+y … %c` (one read, byte-identical at every target); `%n %c`;
`--clip` / `--no-clip`.

**Works but lands somewhere surprising (silent misplacement):** any child-line `%c`
under a new task hoists to the parent — `Fix thing` / `- child note %c` puts the clip
*after* `child note`, not under it; with requirements present the commit scoops it into
the `- **Notes**` drawer while the Mac preview shows a direct child (preview ≠ commit,
cld's new finding); a drawer-title `%c` ignores the drawer; a bare `- %c` placeholder's
position is ignored.

**Refused:** the screenshot family (any `%c` touching a multi-note `@route+id` item);
`%c` + `%s`/`%p` on note-less `@route+id`; non-close Pomodoro links `@route:id %c`
(even though links carry authored notes since grammar 34,
`decisions:existing-task-links-carry-notes`); project notes (`@route^id@` and task rows
within); record notes; notebook creation; Pomodoro operators (`x`, `x=`, `=`, `+N`,
`++N`, `=/`, `=*`), task complete `!`, toggle `@route+id!`, transfers `>`,
existing-task snooze, `%l`, templates (`template_clipboard`), list headers, and a
second `%c` anywhere in the item (`duplicate_capture_marker`).

**Invariants worth preserving unchanged** (all five reports agree): one live clipboard
read and one history read (at the largest requested `%c<N>`) per invocation; `%c<N>` is
a *count* (live + history, newest first), never an index; the 1.5 s history-agreement
wait, 5 s deadline, 16 MiB cap; content classification (inline bullet / flat-list
bullets / attachments with 10-file, 50/95 MiB, `.gitignore` guards / `file/clip-….md`
snippet); authored children render before clipboard children; whole-batch atomicity
with staged-file rollback; completion never reads the clipboard; `--no-clip` →
`clip_not_read`; `\%c` and mid-line `%` stay prose.

## Root cause

`DIRECTIVE_SPECS` gives `%c` `scope: DirectiveScope::Item` (`directive.rs:45`): the
lexer finds it at either edge of any physical line — the same edge rule as the
line-owned task directives — but `directive::resolve` folds every occurrence into one
item slot and discards the line. `AuthoredSubBullet` has depth, requirement, and drawer
information but **no clip field** (`model.rs`). `assemble_capture_block` always emits
parent → authored children → clip lines → schedule log; `resolve_sub_bullet_kind` and
`plan_multi_note_sub_bullet_item` refuse item-wide clips on multi-note shapes because
an item slot genuinely cannot say which note owns the paste —
`decisions:capture-bullets-mirror-the-task-block` rightly rejected *spreading* one
`%c` over every note. The draft, however, already answers the ownership question: the
note is the line `%c` is on. The editor resolver and completion never model these
refusals, and the Mac (a thin client, `decisions:mac-capture-is-a-thin-client`)
stitches its preview as `task_line` + children + `clip.lines`, which cannot express a
nested clip and is itself the source of the preview ≠ commit drift.
[The preview-ownership diagram](#figure-placement-preview-ownership) contrasts today's
hoisted clip and Mac-stitched preview with the proposed path, where Bob keeps each
clip's line anchor and sends exact preview rows that match the commit.

<div id="figure-placement-preview-ownership">

```mermaid
---
title: "Why must placement and preview change together?"
accTitle: "Current versus proposed clip ownership"
accDescr: "Today Bob loses the clip line and the Mac reconstructs the preview. The proposal keeps the anchor in Bob and sends exact preview rows to the Mac. Each column follows the clip representation from draft to preview."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 225
---
flowchart TB
  subgraph PROPOSAL["Proposed: line-owned clips"]
    direction TB
    PDRAFT["`**New-task draft**<br/>Child-line %c`"]
    PBOB["`**Bob placement**<br/>Keeps the line anchor`"]
    PWIRE["`**Bob output**<br/>Exact preview rows`"]
    PMAC["`**Mac preview**<br/>Renders supplied rows`"]
    PDRAFT -.->|"Retains the clip site"| PBOB
    PBOB -.->|"Assembles at the anchor"| PWIRE
    PWIRE -.->|"Mac uses exact rows"| PMAC
  end
  subgraph TODAY["Today"]
    direction TB
    TDRAFT["`**New-task draft**<br/>Child-line %c`"]
    TBOB["`**Bob placement**<br/>One item-wide clip`"]
    TWIRE["`**Bob output**<br/>Separate clip.lines`"]
    TMAC["`**Mac preview**<br/>Stitches parent, children, clip`"]
    TDRAFT -->|"Hoists; discards line"| TBOB
    TBOB -->|"Emits parent-level clip"| TWIRE
    TWIRE -->|"Mac reconstructs rows"| TMAC
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class TDRAFT,PDRAFT focus
  class TBOB,TWIRE,TMAC risk
  class PBOB,PWIRE,PMAC outcome
  class PDRAFT,PBOB,PWIRE,PMAC proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_For new-task child clips, Bob preserves the line anchor and supplies exact preview rows so the Mac displays the nesting Bob writes._

</div>

## Confirmed defects

Lead-verified, filed.

The gem report's audit claimed three pre-existing bugs; the lead reproduced all three
on the installed `bob 0.6.0` with fixture vaults and a scripted `BOB_CLIPBOARD_CMD`:

| Defect | Evidence | Tracking |
| --- | --- | --- |
| **Silent clipboard data loss** on same-line requirements: `@cash+goog-exit [ ] Fix issue %c` reads the clip, reports it in JSON and even prints `- COPIED EVIDENCE` nested under the requirement in the success output — and writes none of it to the vault. `render_same_line_req_block` (`plan.rs:4909` at `c0f1db2a`) never sees `clip_plan`. | Reproduced; vault diff shows the requirement added, no clip line | **`bob-cli-so`** (new, ready) |
| Notebook child bullet leaks **literal `%c`** into the note body while also filing the clip (`@dev_tools Note title` / `- child note %c` → `- child note %c` + `- COPIED EVIDENCE`); bodyless `@nb %c` / `@nb+id %c` writes an **empty `- ` wrapper bullet** above the clip | Both reproduced byte-for-byte | **`bob-cli-sp`** (new, ready) |
| Completion menu enables `%c` everywhere except templates, so every refused context shows a selectable Clip row (the screenshot's lie) | `directives.rs:255-259`, code-confirmed | [Phase 0](#phase-0-makes-the-surfaces-agree) below; extends **`bob-cli-gk`** |

These matter to the critique: the "limited contexts" are not a conservative, coherent
core. The boundary is already buggy, and the bugs are all ownership bugs — more
evidence that line ownership is the missing concept, not more exceptions.

## Is this a good idea?

**Yes — and it matters more than it looks.** `%c` is Bob's cheapest attach-evidence
gesture, and the places it is refused are where evidence belongs most: a note on an
existing task, a requirement's repro, a link into today's Pomodoro. `Cmd+V` is not a
substitute (gem): pasting raw text loses vault attachment ingestion with origin
journals and dedup, snippet overflow into `file/clip-….md`, counted history `%c<N>`,
live thumbnails, drawer-header defusal of copied `**Bold**` lines, and CLI/stdin
parity. The grammar's own recent history points the same way: capture bullets mirror
the task block, and `%s`/`%z`/`%p` became line-owned — `%c` is the last `%` directive
that ignores its line.

**But "allow it everywhere" is the wrong specification** (all five reports). Lines
that *write no block* — session operators, closes, toggles, transfers, snoozes, list
headers — have no natural clipboard destination; lifting those refusals means
inventing one, which is the opposite of intuitive. Templates (`%c` would repeat once
per row against a mutable clipboard) and opaque record `field:: value` scalars stay
out on their own merits. And simply deleting the refusals while keeping item scope
would actively *degrade* the screenshot case: the clip would file as a loose note on
`^gap-time`, detached from `- [ ] Fix issue`. The correct reframing: **every
note-bearing line takes `%c`; every line that writes nothing refuses honestly, in the
menu, before you type it.**

## The recommended rule

> **`%c` files the clipboard beneath the line it is typed on. A bullet that holds only
> `%c` is a slot: the clipboard lines take its place.**

One sentence per `%` scope teaches the whole family:

| Scope | Tokens | Sentence |
| --- | --- | --- |
| Item | `%n` `%t` `%l` | Shapes the whole item. |
| Content (line) | `%c` `%c<N>` | Lands where you type it. |
| Task | `%f` `%s` `%z` `%p` `%o` | Configures the task its line writes. |

```mermaid
---
title: "Where does the clipboard land when I type %c?"
accTitle: "Line-owned clip placement rule"
accDescr: "Two questions decide placement: whether the line names a note-bearing block, and whether the bullet holds only %c. Lines that write nothing refuse with a rewrite."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Does the line name a block?**`"}}
  Q2{{"`**Is the bullet only %c?**`"}}
  REFUSE["`**Refuse with a rewrite**<br/>operators, toggles, transfers,<br/>templates, list headers`"]
  SLOT["`**Splice in place**<br/>clip lines take the bullet's slot<br/>(never where a bullet mints a task)`"]
  UNDER["`**Beneath that line**<br/>after its own authored children`"]
  Q1 -->|"No"| REFUSE
  Q1 -->|"Yes: task, note, requirement,<br/>drawer, existing task"| Q2
  Q2 -->|"Yes"| SLOT
  Q2 -->|"No"| UNDER
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class SLOT,UNDER outcome
  class REFUSE risk
```

*Figure: Two questions decide where a clip lands — a line that names a note-bearing
block takes the clip beneath it after its authored children, a bullet of only `%c` is
replaced in place by the clip lines, and a line that writes nothing refuses with a
deterministic rewrite. (mermaid-cli 12.0.0 under the PDF config: 762.6 × 636 px, fit
85.6%.)*

### Placement matrix for Phase 1

Clipboard children indent as children of their anchor, using the target note's
dominant indent (the existing `clip_indent` plumbing), after that anchor's own
authored children.

| Anchor line | Clip lands |
| --- | --- |
| New-task parent line | Under the task (unchanged; with requirements present, in `- **Notes**` as today's commit does — and the preview now agrees) |
| Existing-task header `@route+id` / `@route+id#drawer` / non-close `@route:id`, with or without bullets | Clip notes directly under the task or drawer, after authored notes — the note-less form's bytes, now also legal with bullets present |
| Note bullet (new-task child, multi-note note, link note, notebook note) | Nested under that note |
| Requirement `- [ ] Fix issue %c` | That requirement's notes — **the screenshot** |
| Drawer title `- **Future Work** %c` / `- #future-work %c` | Entries of that drawer (a clip-only drawer is not empty, so "capture never creates an empty drawer" holds) |
| Nested bullet `  - detail %c` | Under the detail; clip lines are generated content, so the two-level *authoring* limit does not block them |
| Slot `- %c` / `  - %c` | Clip lines replace the bullet at its depth and position (order control; fills drawers via `- **X**` / `  - %c`) |
| Project-note task row (`@route^id@` draft) | Children of that `## Tasks` row |
| Multi-target fan-out | Unchanged: one read, same bytes at every explicitly selected target |

**The screenshot, after:**

```markdown
- [ ] #task Gap time … ^gap-time
	- [ ] Fix issue
		- <classified clipboard children>
```

**The one meaning change (the `!`):** `Fix thing` / `- child note %c` moves from
"clip under *Fix thing*, after the child" to "clip nested under *child note*." The
docs' own sentence — "capture clipboard content beneath the new task **or bullet**" —
already promised the new behavior; the implementation followed the directive table
instead. To keep today's result, write `Fix thing %c`.

**Imported content stays data** (cdx): clipboard values never re-enter the capture
parser. A copied `%c`, `@route`, `[ ]`, `#task`, block ID, or `**Bold**` title must
not create another operation, task, requirement, or drawer in any newly reachable
nesting context — the existing drawer-header defusal and task-text escaping extend to
every new placement, with explicit tests.

## Where the swarm disagreed and the resolutions

The five reports agree on the diagnosis and the core rule (cdx "row-owned," cld
"line-anchored," grk "line-owned," gem "line-owned + splice"; mus reaches the same
end-state as its named follow-up). The lead resolves the five real disagreements:

1. **How many `%c` per item.** cld would keep one per item (one clipboard, so two
   anchors duplicate bytes); cdx, grk, and gem allow one per *line*, many lines per
   item, sharing one snapshot. **Resolution: one per physical line.** Fan-out already
   places identical bytes at several explicitly selected targets, so explicit
   duplication is precedented and is not the "spreading" the bullets decision
   rejected; refusing `- Before %c` / `- After %c2` would recreate the arbitrary-
   refusal feel this feature exists to remove. Same-line duplicates stay refused, all
   sites share the one live read and one max-count history read, and identical
   attachment/snippet content reserves one vault path once.
2. **Bare `- %c` slots.** cdx, cld, and gem adopt the splice rule; grk would keep
   refusing (`empty hosts stay empty`, collision with the unwrapped `@route+id %c`
   form). **Resolution: adopt slots, with gem's guardrails** — a slot splices in
   place with *no wrapper bullet* (so it is the positional generalization of the
   note-less form, not a collision), it is refused where a first-level bullet would
   mint a `#task` or requirement (`@dev` lists, project `## Tasks` rows, `- [ ] %c`),
   and it takes no nested children. Today a slot is silently dropped and the clip
   lands last — grk's status quo is not actually a refusal.
3. **How big is v1.** mus recommends a minimal interim (item-wide `%c` allowed on
   exactly one child bullet), the other four go straight to line ownership; gem would
   also design records, notebook creation, and Pomodoro-close Work Logs now.
   **Resolution: line-owned core in one break** (mus's own analysis concedes the
   minimal form immediately invites the two-bullet ask and keeps the mental-model
   split), **with Work Logs under `x`/`x=`, record notes, and notebook-creation
   seeding as Phase 2**. Those lifts turn current refusals into successes, so they
   are additive and need no second grammar break; each has real open questions
   ([below](#open-questions-for-bryan)) that should not delay the screenshot fix. gem's designs for them are the
   Phase 2 starting point.
4. **`%s`/`%p` consistency** (mus's A2: don't ship line-scoped `%c` while `%s`/`%p`
   refuse on the same bullets). **Resolution: the three-scope taxonomy dissolves
   this.** `%s`/`%p` are *task* directives; on a note or requirement they are
   category errors and still refuse — but with per-line copy naming the actual line
   ("a note can't be scheduled"), not the shared "decorates a single note" parent
   rewrite. Retire that copy template for all three markers in Phase 0.
5. **Preview-to-submit clipboard identity** (cdx alone): the clipboard can change
   between the reviewed preview and submit. **Resolution: adopt as Phase 2
   hardening**, not a v1 gate — it is a pre-existing exposure, and the meeting-notes
   flow's SHA-256 expectation / `notes_changed` handshake is the local precedent. Bob
   returns an opaque expectation over the selected values; submit passes it back; a
   mismatch writes nothing and refreshes the preview.

Consensus items that are **not** open: no new spelling (`%C`, `%c>`, a Mac-only
paste — `decisions:capture-sigils-say-where-what-how`); `%c<N>` stays a count;
history-slot indexing deferred; `- [ ] %c` refused ("a requirement needs its own
text"); drawer-header `%c` allowed as shorthand; templates and pure actions stay
refused; completion keeps Clip first in the Item group of the `%` card (the
how-family research made reshuffling a binding lesson).

## Explicit requirement adjustments

| # | Adjustment to the original request | Justification |
| --- | --- | --- |
| A1 | Reframe "many more contexts" as "**`%c` is line-owned**"; the unlocked contexts are consequences, not a spec | One rule covers every context; an allowlist regrows the matrix |
| A2 | Accept **one deliberate meaning change** (`!`, grammar 41): child-line `%c` binds to its own line | Today's placement contradicts the draft and the docs; preview shows the change; old result one edit away |
| A3 | **Not every refusal goes**; lines that write nothing keep refusing — visibly, in the menu, with deterministic rewrites (`!bob:gap %c` → two items `@bob+gap %c` ⏎⏎ `!bob:gap`) | Inventing destinations for actions is anti-intuitive; menu honesty is the larger reliability win |
| A4 | One `%c` per line, many per item, one shared snapshot; same-line duplicates refuse | See [disagreement 1](#where-the-swarm-disagreed-and-the-resolutions) |
| A5 | **Reliability fixes are in scope, first, and non-breaking** (Phase 0): shared resolver (closes `bob-cli-gk`), honest completion, the `bob-cli-so`/`bob-cli-sp` bug fixes, personalized refusal copy | The screenshot's enabled menu row and the data-loss bug are defects of the current feature, not polish |
| A6 | **Bob owns the preview rows**: additive exact-bytes rows with roles on the wire; the Mac stops stitching | The Mac's stitching cannot place a nested clip and already drifts from the commit |
| A7 | Out of v1: templates, action lines, record `field::` values, notebook creation, Work Logs, history indexing, project-note *parent* `%c` (its home — `## Notes` vs `## Tasks` — stays the documented deliberate deferral until named) | Each needs its own semantics; none blocks the core rule |

## Recommended solution

### Phase 0 makes the surfaces agree

Non-breaking, ship first.

- One `clip_placement(item) → Result<ClipAnchor, Refusal>` resolver in
  `capture_language`, called by the item parser, `editor_parse`, and
  `capture_complete::directives` — closing `bob-cli-gk` *by construction* rather than
  with a fourth copy of the rule.
- `%c` completion goes through `probe_refusal` like `%n`/`%t`/`%l`: every context the
  commit refuses shows a **disabled** row carrying the commit's own sentence.
- Fix `bob-cli-so` (same-line requirement data loss — the fix nests the clip under the
  requirement, which is the line-owned placement) and `bob-cli-sp` (notebook literal
  `%c` leak, empty wrapper).
- Preview equals commit for the requirement `**Notes**` drawer; one diagnostic shown
  once (no Retry for deterministic grammar refusals; Retry stays for I/O failures).
- Refusal copy uses the user's route and text; retire `@foo+bar Call Morgan` for the
  whole `%s`/`%p`/`%c` multi-note family.
- A differential "**four surfaces agree**" corpus test: for every probe-table draft,
  assert menu-enabled ⇔ parse-clean ⇔ dry-run-succeeds ⇔ commit-succeeds, and
  dry-run preview rows byte-equal the committed block. This test would have caught the
  screenshot, the Notes-drawer drift, and the data-loss bug.

### Phase 1 makes the clip line-owned

Line-owned `%c`: grammar 41, `feat(capture)!`, one release day.

- **Parser:** keep the lexer, edge rule, masking, and `\%c`; give `%c` a new
  `DirectiveScope::Content`; stop absorbing child clips into the item slot
  (`AggregateMarkers`); add `clip: Option<ClipRequest>` to `AuthoredSubBullet`; keep a
  marker-only bullet as a `Slot` instead of dropping it. Item-level `parsed.clip`
  remains the parent-line request, so `--clip` (inject only when no `%c` anywhere in
  the item) and the note-less clipboard-notes form stay stable.
- **Planner:** `ClipSnapshot::for_batch` scans every clip site for the max history
  count; `PlannedCaptureItem.clip_plan` becomes `clip_plans: Vec<ClipPlan>` against
  shared `ClipReservations` (one saved file per distinct content, rollback of every
  created file on any failure); `assemble_capture_block` splices clip lines after each
  anchor's subtree; `plan_multi_note_sub_bullet_item` drops the `%c` refusal and
  anchors per note; non-close `PomodoroLink` leaves `refuse_clip_on_incompatible_kind`
  and routes through the same multi-note path grammar 34 built for authored notes; the
  requirement planner accepts clip lines as requirement notes; project-note task rows
  lift their guard (parent `@route^id@ %c` stays refused per [A7](#explicit-requirement-adjustments)).
- **Wire (additive, `schema_version` 1):** `capture-parse` clip spans gain
  `anchor: {line, kind, text}` (`kind ∈ task | note | requirement | drawer |
  existing_task | slot`); dry-run JSON gains exact `preview_rows[]`
  (`{text, depth, role: parent|authored|clip|log}`) and per-site `clips[]` with a
  `target` label, while legacy `clip` stays truthful for the single-site case. The
  Mac prefers `preview_rows` when present and falls back to stitching against older
  bobs; gate on the grammar revision and land the Mac change in step, watching the
  exact-SHA macOS CI run.
- **Beauty, computed by bob and rendered by the Mac** (thin client): the Clip menu row
  names its destination the way `%n` names its Pomodoro — "→ under 'Fix issue' ·
  requirement," "→ here, in place of this bullet," "→ notes under 'Gap time'";
  disabled rows carry the commit's reason; preview rows render the clip at its real
  indentation with the existing Clip-card tint, thumbnails deduplicated by saved
  path; optional gutter glyph on the anchor line from `anchor.line`.
- **Docs and memory:** `docs/capture.md` (directives table scope → content/line; fix
  the existing "any physical line" vs "item scope" contradiction), capture-syntax and
  completion references, clap help, Mac `docs/capture-previews.md`; a new decision
  record **"Capture clip lands on the line it is typed on"** (via `/sase_memory_write`
  at plan time), partly superseding the `%c` clauses of
  `capture-sigils-say-where-what-how`, `capture-bullets-mirror-the-task-block` (its
  rejection of *spreading* stays in force), and `existing-task-links-carry-notes`.

### Phase 2 adds more anchors and hardening

Additive.

- Work Log bullets under `x` / `x=` (clip nests under the stamped entry), record-note
  bullets and bold sections (field values stay opaque), notebook-creation seeding,
  bodyless `%n %c`, relationship-line `@route+id &dep %c` — each currently refuses, so
  each lift is non-breaking; gem's §4.2 is the design starting point, gated on the
  [open questions](#open-questions-for-bryan) below.
- Preview-to-submit clipboard expectation (cdx §6; meeting-notes SHA precedent).

### What stays refused permanently and honestly

Session operators, closes-with-`%c` (until [Phase 2](#phase-2-adds-more-anchors-and-hardening) Work Logs), task complete,
toggles, transfers, existing-task snooze, `%l`, templates, list headers, record
`field::` values, bare task-minting slots, titleless items. Every one: visible as a
disabled menu row *before* typing, same sentence at parse, preview, and commit, and a
one-click rewrite wherever one is deterministic.

### Verification that earns its keep

Union of the five matrices, deduplicated.

Screenshot draft end-to-end (text, multi-line, image, snippet, `%c3`,
`--dry-run --no-clip`); the `!` vector `Fix thing` / `- note %c`; parent-line `%c` +
authored children unchanged; `@route+id %c` byte-stability; req/drawer/slot/nested
placements; two lines sharing one live read and one `N=3` history read; fan-out
byte-identity with shared snippet paths; refused contexts make **zero** provider calls
and appear disabled with matching copy; empty clipboard and short history refuse
without partial writes; clipboard bytes containing routes, checkboxes, `%c`, and bold
titles stay inert in every new nesting context; attachment dedup, rollback on injected
write failure; `\%c` and mid-line `%` literal; same-line-req regression writes its
clip (proving `bob-cli-so` fixed); notebook child strips `%c` and bodyless forms emit
no wrapper (proving `bob-cli-sp` fixed); Mac stale-response, double-submit, and
light/dark/VoiceOver checks. Fixture vaults and deterministic providers throughout —
the observed bugs cross the parser/planner boundary, so parser unit tests alone are
insufficient.

## Open questions for Bryan

1. **The `!` ([A2](#explicit-requirement-adjustments)):** accept that `Fix thing` / `- note %c` now nests under the note?
   All five reports recommend yes; cld's fallback (multi-note items only, no meaning
   change) exists if not.
2. **Work Log placement (Phase 2):** should a clip on a Work Log bullet nest under
   that entry in *every* linked task's Work Log, or only under the task the `*`
   targets? And should bare `x %c` log clipboard lines as stamped entries (gem says
   yes — you typed it; cld phases it behind explicit text)?
3. **Record notes (Phase 2):** escape clipboard checkbox lines via
   `escape_bullet_start_checkbox` so capture always succeeds (gem's recommendation),
   or refuse like notebooks' `notebook_holds_no_tasks`?
4. **Project-note parent `%c`:** leave refused until its home is named (`## Notes` vs
   end of `## Tasks`)? All reports that address it say defer; naming the home reopens
   it.

## Provenance

> **Research question:** The `%c` capture directive is refused in many contexts — the
> 2026-12-01 08:39 screenshot shows `@bob+gap-time` / `- [ ] Fix issue %c` refused in
> Bob Mac Capture. How should Bob allow `%c` in many more contexts so the result is
> intuitive, reliable, and beautiful? Is the idea sound, would a different approach be
> better, and which requirement adjustments are justified?

Consolidated by the lead researcher from five independent swarm reports (sibling files
`capture_clip_line_owned__{cdx,cld,grk,mus,gem}.md`) plus the lead's own code reading
and fixture-vault probes, 2026-12-01. Reports inspected bob-cli at `125ba7fc` (grammar
revision 40); the lead verified on master `c0f1db2a` and the installed `bob 0.6.0`.

- **Inputs:** five independent swarm reports, read via `sase artifact read` and moved
  here as `capture_clip_line_owned__{cdx,cld,grk,mus,gem}.md` (grk's rendered figures
  accompany it in this directory). *Note: the registered `__mus` report is truncated
  mid-§5 in every stored copy (~3.9 KB lost at registration); its recommendation
  (Option 1 now, line-scoped Option 2 as the named follow-up, Option 0 gating fixes
  with either) survives in full.*
- **Lead verification (2026-12-01):** code reading at master `c0f1db2a`
  (`directive.rs` scopes, `directives.rs:255-259` completion gating, `plan.rs`
  `clip_plan` seam at 4056/4711/4909); fixture-vault probes on installed `bob 0.6.0`
  with scripted `BOB_CLIPBOARD_CMD` reproducing the same-line-requirement data loss
  and both notebook defects. Beads filed: `bob-cli-so`, `bob-cli-sp` (both ready,
  linked to `bob-cli-gk`).
- **Decisions:** roster read (`roster:decisions`); governing records as cited
  inline — `capture-sigils-say-where-what-how`,
  `capture-bullets-mirror-the-task-block`, `capture-task-directives-are-line-owned`,
  `existing-task-links-carry-notes`, `task-reqs-are-met-with-their-task`,
  `notebook-routes-write-notes`, `mac-capture-is-a-thin-client`,
  `bob-cli-releases-ride-a-daily-train`. A new decision record is required at plan
  time (`decisions:decision-rules-are-read-at-planning-time`).
- **Prior research:** `research:202611/capture_percent_how_family/…` (the `%s`/`%z`/`%p`
  line-owned seam and the "don't reshuffle the `%` card" lesson), as cited by cld,
  grk, and gem.
