# `%c` everywhere: let the clip land on the line you typed it on

> **Research question:** The `%c` capture directive is refused in many contexts (for
> example, on a requirement bullet under `@bob+gap-time`, per the 2026-12-01 08:39
> screenshot). How should Bob allow `%c` in many more contexts so the result is
> intuitive, reliable, and beautiful? Is this a good idea, would a different approach
> be better, and which requirement adjustments are justified?

## Bottom line

**Build it, but don't build it as "allow `%c` in more contexts."** The refusals are
symptoms. The cause is that `%c` is an **item** directive. You can type it on any line,
but it always means "under the item's parent line." That works for one-line captures.
It breaks as soon as an item has bullets. Today the same visible line `- text %c` means
three different things depending on its header:

- in an `@bob` list, it goes under *text*;
- under a new task, it goes under the *parent*, not under *text*;
- under `@bob+gap-time`, it is refused.

On top of that, the `%` menu offers `%c` in places where the commit then refuses it.

**Recommendation: make `%c` line-anchored.** One rule replaces the exception list:

> **`%c` files the clipboard beneath the line it is typed on. A bullet that holds only
> `%c` is a slot: the clipboard lines take its place.**

Task directives (`%f %s %z %p %o`) keep configuring the nearest task. `%c` is
*content*, and content goes where you put it. This one change unlocks, with no
per-context rules:

- notes under existing tasks (the screenshot case);
- requirements, nested notes, and drawer titles;
- the header line of a multi-note item;
- `@route:id` links with or without notes.

A second phase adds Work Log bullets under `x`/`x=`, project-note rows, and record
notes.

**Keep refusing** where a line writes nothing: session operators (`x`, `=X`, `+N`, `++N`,
`=/`, `=*`, `x=`), the `!` toggle, `>` transfers, template rows, and titleless items. But
the `%` menu must show each of these as disabled *before* you type it, and each refusal
should carry a one-click rewrite wherever one exists.

**Ship the reliability fixes first** (Phase 0, not breaking), because they are bugs today
whatever happens to the expansion:

- `capture-parse` must report what the commit refuses (open bead `bob-cli-gk`).
- The `%` menu must disable what the commit refuses.
- The preview must show the bytes the commit writes. This research found a new drift:
  on a task with requirements, the preview shows the clip as a direct child, but the
  commit files it under `- **Notes**`.

The expansion then ships as one `feat(capture)!` grammar revision (40 → 41) on the
release train (`decisions:bob-cli-releases-ride-a-daily-train`), together with a new
decision record.

## Contents

- [What the screenshot actually shows](#what-the-screenshot-actually-shows)
- [Where `%c` works today (probe-verified)](#where-c-works-today-probe-verified)
- [Root cause](#root-cause)
- [Is this a good idea? Critique](#is-this-a-good-idea-critique)
- [Requirement adjustments](#requirement-adjustments)
- [The design](#the-design)
- [Surfaces: where "beautiful" lives](#surfaces-where-beautiful-lives)
- [Contracts, docs, and the decision record](#contracts-docs-and-the-decision-record)
- [Implementation seam](#implementation-seam)
- [Phasing](#phasing)
- [Alternatives considered](#alternatives-considered)
- [Risks](#risks)
- [Open questions for Bryan](#open-questions-for-bryan)
- [Recommended solution](#recommended-solution)

## What the screenshot actually shows

The draft:

```text
@bob+gap-time
- [ ] Fix issue %c
```

What happened, surface by surface:

1. **The `%` menu offered `%c Clip` as enabled** under "CAPTURE AS · ITEM". The only
   `%c` disabled reason the completion engine knows is the template one
   (`src/native/capture_complete/directives.rs:256`).
2. **`capture-parse` was clean.** Running the same draft locally reported
   `mode: "sub_bullet"`, `needs: []`, `diagnostics: []`, and an ordinary `directive`
   span for `%c`. So the editor drew no red underline.
3. **Only the dry-run preview refused:** "`%c` decorates a single note: put the note on
   the `@foo+bar` line to clip it (`@foo+bar Call Morgan %c`)" (code
   `multi_note_marker`).
4. **The panel showed the message twice**: once as an error block with **Retry** and
   **Copy Diagnostic**, and again in the preview pane, with the footer reading
   "Preview failed".

Problems beyond the refusal itself:

- **Three surfaces disagree** (menu ✓, parse ✓, preview ✗). This breaks the claim in
  `decisions:capture-bullets-mirror-the-task-block` that "one resolver serves the menu,
  `capture-parse`, the dry-run preview, and the commit." It is already filed as
  `bob-cli-gk` ("capture-parse never reports multi_note_marker refusals that bob
  capture makes", READY since 2026-11-03).
- **The copy is generic.** It says `@foo+bar` and "Call Morgan" instead of
  `@bob+gap-time` and "Fix issue". Compare the list-header refusal, which already gets
  this right: "`@bob` heads a list, so it stands alone on its line: move `%c` to the
  bullet it configures (`- task a %c`)".
- **The suggested rewrite is lossy.** `@bob+gap-time Fix issue %c` writes a plain *note*
  called "Fix issue", not the `- [ ]` [requirement](#glossary) Bryan typed
  (`decisions:task-reqs-are-met-with-their-task`). Following the advice silently
  changes what the capture means.
- **Retry cannot help.** It resubmits a grammar refusal, which is deterministic.
- **The intent is unambiguous.** The bullet is the item's only content line, and `%c`
  sits at its edge. Nothing about the draft is ambiguous, so Bob should not refuse it.

## Where `%c` works today (probe-verified)

**Method.** I ran the installed `bob 0.6.0` (built 2026-11-30 23:33; workspace master
is `125ba7fc`) against a scratch vault with `BOB_CLIPBOARD_CMD` printing one line,
`https://example.com/log/123`. Each draft ran through `bob capture --dry-run`. Where
placement mattered, I also ran a real commit against a throwaway git copy of the
vault. Code references below are at `125ba7fc`.

### Works as expected

| Draft | Result |
| --- | --- |
| `Fix issue %c` · `%c Fix issue` | Clip under the new task |
| `@bob+gap Fix issue %c` | Clip under the new note |
| `@bob+gap %c` · `@bob+gap#future-work %c` · `@bob+gap` ⏎ `- %c` | [Clip notes](#glossary) directly under the task or drawer |
| `@bob+gap @bob+other Shared %c` | Fanned out to both targets from one read |
| `@bob` ⏎ `- task a %c` ⏎ `- task b` (list) | Under **task a** only, because each list bullet is its own item |
| `@nbk` ⏎ `- note a %c` ⏎ `- note b` (notebook list) | Under **note a** only |
| `Note %n %c` | Under the Pomodoro note |
| `Fix thing @bob:new-id %c` | Under the new, linked task |
| `Fix thing %s %c` | Composes with schedule |

### Works, but lands somewhere surprising

| Draft | Where the clip lands | Why it surprises |
| --- | --- | --- |
| `Fix thing` ⏎ `- child note %c` | Under **Fix thing**, after `child note` | The draft reads as "under child note" |
| `Fix thing` ⏎ `- note one` ⏎ `  - nested %c` | Under **Fix thing** | Two levels away from where it was typed |
| `Fix thing` ⏎ `- [ ] req a %c` | **Commit:** in Fix thing's `- **Notes**` drawer. **Preview:** a direct child after the requirements | Preview ≠ commit (new finding) |
| `Fix thing` ⏎ `- **Future Work** %c` ⏎ `  - idea` | Under Fix thing, *outside* the drawer | The title line was ignored |
| `Fix thing` ⏎ `- %c` ⏎ `- then bisect` | After `then bisect` | The placeholder's position was ignored |

### Refused

| Draft | Refusal | Notes |
| --- | --- | --- |
| `@bob+gap` ⏎ `- [ ] Fix issue %c` (the screenshot) | `multi_note_marker` | Parse is clean and the menu offers `%c` |
| `@bob+gap` ⏎ `- Fix issue %c` · `@bob+gap %c` ⏎ `- Fix issue` | `multi_note_marker` | Same |
| `@bob+gap#future-work` ⏎ `- note %c` · `@bob+gap` ⏎ `- **Future Work**` ⏎ `  - note %c` | `multi_note_marker` | Same |
| `@bob:gap %c` · `@bob:gap` ⏎ `- note %c` | "Pomodoro link capture cannot be combined with %c" | Links have accepted notes since grammar 34 |
| `@bob^new@ Ship it %c` · its `- first row %c` | "project-note capture cannot be combined with %c" | |
| `x %c` · `x` ⏎ `- * did a thing %c` | "Pomodoro close `x` cannot be combined with %c" | |
| `=build %c` and the other session operators | "…cannot be combined with %c; capture the … alone" | |
| `!bob:gap %c` | "task complete cannot be combined with %c" | |
| `@bob+gap! %c` | Explicit toggle is marker-only | |
| `{0} task %c %t` | `template_clipboard` | |
| `Parent %c` ⏎ `- child %c` | `duplicate_capture_marker` | |
| `@bob %c` ⏎ `- task a` (list header) | "move `%c` to the bullet it configures" | **This is the copy every refusal should match** |
| Notebook creation (`@p^id@ %n %c`) and record routes (`@dir/…`) | Refused in code (`notebook.rs:2511`, `record.rs:1245`) | Not probed |

### The telling row-set

These three drafts look identical where it counts, yet behave differently:

```text
@bob            Fix thing          @bob+gap
- text %c       - text %c          - text %c
→ under text    → under Fix thing  → refused
```

No rule a user can hold in their head produces those three answers. That is the
"intuitive" failure, and it is what makes the screenshot feel arbitrary.

## Root cause

1. **`%c` is lexed per line but resolved per item.** The `%c` entry in
   `DIRECTIVE_SPECS` has `scope: DirectiveScope::Item` (`directive.rs:40`).
   `directive::resolve` (`directive.rs:1399`) folds every occurrence into one
   `Directives.clip`. Each occurrence still carries its byte span, but the line it
   came from is discarded at that point.
2. **The planner has no idea of "under bullet *k*".** `assemble_capture_block`
   (`plan.rs:5756`) always emits parent, then authored children, then clip lines, then
   the schedule log. The clip planner, though, already accepts an indent prefix
   (`clip_indent`, `plan.rs:4004`), so rendering at a deeper level costs nothing.
3. **Multi-note items have no single parent, so they refuse.** `resolve_sub_bullet_kind`
   (`item.rs` near 3940) and `plan_multi_note_sub_bullet_item` (`plan.rs` near 6420)
   both refuse. `decisions:capture-bullets-mirror-the-task-block` rejected "spreading
   `s:`/`$`/`%c` over every note", and rightly so, because spreading duplicates bytes.
   Refusing was the cheapest safe answer to "which note?" But the draft already
   answers that question: the note is the line `%c` is on.
4. **The editor and the menu cannot warn.** `editor_parse.rs` does not model the
   multi-note refusal (`bob-cli-gk`), and the completion engine's only `%c`
   disabled reason is the template one. So the refusal can only surface at preview
   time.
5. **The Mac preview cannot express a nested clip.** It builds the block itself as
   `task_line` + authored children + `clip.lines` (bob-mac-capture
   `CapturePanelView.swift` near 7390; `docs/capture-previews.md` "Preview stack"). A
   clip under one bullet has no representation on the wire today.

## Is this a good idea? Critique

**Yes, and it matters more than it looks.** `%c` is Bob's cheapest "attach evidence"
gesture: screenshots, logs, links, and file paths become embedded attachments with
origin records. The places it is refused are where evidence belongs most:

- a note on an existing task;
- a requirement's repro;
- a Work Log entry's screenshot;
- a link into today's Pomodoro.

The recent direction of the grammar also points here:

- `decisions:capture-bullets-mirror-the-task-block`: the draft reads like the block it
  writes.
- `decisions:capture-task-directives-are-line-owned`: `%s`, `%z`, and `%p` became
  line-owned.

`%c` is the last `%` directive that ignores its line.

**But I would change the framing in three ways.**

1. **One placement rule, not a longer exception list.** Unlocking contexts one by one
   ("in multi-note items, `%c` on a bullet means …") grows the matrix in both
   directions. Every new form would need its own `%c` rule, and the three-meanings
   problem would get worse. Changing what `%c` *means* makes the contexts fall out on
   their own.
2. **Not every refusal should go.** A line that writes no block has nowhere to put a
   clip. Removing those refusals means inventing a destination: should `x %c` go under
   the Pomodoro row? the first linked task? every linked task? That is the opposite of
   intuitive.
3. **Reliability is a bigger win than reach.** "The menu offers it, then the commit
   refuses" teaches the user that the menu lies. That fix must ship even if the
   expansion never does.

## Requirement adjustments

Each of these changes or adds to the original request.

| # | Adjustment | Justification |
| --- | --- | --- |
| **A1** | **Reframe** "allow `%c` in more contexts" as "make `%c` line-anchored" | One rule covers every context. The unlocked list is a consequence, not a spec |
| **A2** | **Accept one deliberate meaning change (`!`):** under a new task, `%c` on a child line (`Fix thing` ⏎ `- note %c`) moves from under the parent to under that line | Today's placement contradicts the draft. The preview shows the new placement before commit. The old result stays one edit away: put `%c` on the parent line, or use a `- %c` slot |
| **A3** | **Keep the refusals for lines that write nothing**, but each one must be visible in the menu and in parse, and must carry a one-click rewrite where one exists | Reliability: no surface may promise what the commit refuses |
| **A4** | **Keep one `%c` per item** | A capture reads one live clipboard, so two anchors would duplicate the same bytes. The copy should name where the first one lands |
| **A5** | **Out of scope for v1:** `!note:id %c` (offer a two-item rewrite instead), notebook creation, templates, clipboard-into-field-value (`url:: %c`), and spreading history entries across bullets | Each needs its own semantics. None blocks the core rule |
| **A6** | **Added:** bob owns the preview rows (exact bytes, with roles), and the requirement Notes-drawer drift gets fixed | Line-anchored placement makes it impossible for the Mac's own preview stitching to be right |

## The design

### The rule

> **`%c` files the clipboard beneath the line it is typed on. A bullet that holds only
> `%c` is a slot: the clipboard lines take its place.**

These existing rules stay the same:

- `%c` sits at either edge of its line, and other markers may stand between it and the
  edge.
- `%c<N>` behaves the same way.
- `%c` appears at most once per item.
- `--clip` means "`%c` on the item's first line".
- One capture shares one live read and one history read.

One sentence teaches the whole `%` family:

- **Task directives** (`%f %s %z %p %o`) configure the nearest task.
- **`%c`** lands where you type it.
- **Item directives** (`%n %t %l`) shape the whole item.

```mermaid
---
title: "Where does the clipboard land when I type %c?"
accTitle: "Line-anchored clip placement"
accDescr: "Two questions decide placement: whether the line names a block, and whether the line is a bullet holding only %c."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Does the line name a block?**`"}}
  Q2{{"`**Is it a bullet of only %c?**`"}}
  REFUSE["`**Refuse with a rewrite**<br/>operators, toggles, transfers, titleless items`"]
  SLOT["`**Slot**<br/>clip lines fill this bullet's place`"]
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

*Figure: Two questions decide where a clip lands: a line that names a block takes the
clip beneath it, a bullet of only `%c` is replaced by the clip in place, and a line that
writes nothing refuses with a rewrite. (Rendered with mermaid-cli 12.0.0 under the PDF
config: 796 × 588 px, fit 82%.)*

### Placement details

- **Anchor.** The physical line that holds `%c`.
- **Depth.** One indent unit below the anchor, using the target note's dominant indent
  (`child_indent_unit`, passed into `capture_clip::plan_with_reservations` as
  `clip_indent`).
- **Order.** After the anchor's own authored children, applying today's "authored
  children render before clipboard children" rule per anchor. A slot keeps its
  position among its siblings, so a `- %c` written first puts the clip first.

| Anchor line | Where the clip lands |
| --- | --- |
| New-task parent line | Under the task (unchanged). On a task with requirements, inside its `- **Notes**` drawer, as today's commit does, and now the preview agrees |
| Existing-task header `@route+id` · `@route+id#drawer` · `@route:id`, with or without bullets | [Clip notes](#glossary) directly under the task or drawer, after any authored notes: the same bytes as today's note-less form |
| Note bullet (new task's child, a multi-note note, a link note) | Nested under that note |
| Requirement `- [ ] Fix issue %c` | The requirement's notes. Clip lines are flat, so "a requirement's note keeps one nested note level" still holds |
| Drawer title `- **Future Work** %c` | Entries of that drawer. A drawer whose only content is the clip is not empty, so "capture never creates an empty drawer" still holds |
| Nested bullet `  - detail %c` | Under the detail (output depth 3). The two-level limit is an *authoring* limit, and clip lines are not authored |
| Slot `- %c` · `  - %c` | Clip lines replace the bullet, at its depth and position |
| Multi-target fanout `@a+x @b+y Note %c` | Unchanged |
| List header `@bob %c` ⏎ bullets | Still refused, with today's good copy ("move `%c` to the bullet it configures") |

### Before and after

**The screenshot** (requirement under an existing task):

```text
@bob+gap-time
- [ ] Fix issue %c
```

```markdown
- [ ] #task … ^gap-time
	- [ ] Fix issue
		- https://example.com/log/123
```

The requirement-zone and Notes-drawer rules for an existing task apply exactly as they
do without `%c`; the clip only adds the nested line.

**Several notes, one clip, no ambiguity:**

```text
@bob+gap-time
- Repro steps %c
- Suspect the cache
```

```markdown
	- Repro steps
		- https://example.com/log/123
	- Suspect the cache
```

**A slot controls the order:**

```text
Fix the build
- %c
- then bisect
```

```markdown
- [ ] #task Fix the build [created::2026-12-01]
	- https://example.com/log/123
	- then bisect
```

Today the clip lands after `then bisect`.

**The one meaning change (A2):**

```text
Fix thing
- child note %c
```

- Today, the clip goes under `Fix thing`, after `child note`.
- Proposed, it nests under `child note`.
- To keep today's result, write `Fix thing %c` or `%c Fix thing`.

**A link that carries a clip:**

```text
@bob:gap-time %c
```

This links the task into today's Pomodoro exactly as today, and files the clip notes
under the task in the same transaction.

### Remaining refusals, rewritten to teach

| Draft | Why it still refuses | Rewrite Bob offers |
| --- | --- | --- |
| `!bob:gap %c` | Completing takes no content | **Two items**: `@bob+gap %c` ⏎⏎ `!bob:gap` (the same locator, so the rewrite is deterministic) |
| `@bob+gap! %c` | A toggle is marker-only | **Two items**: `@bob+gap %c` ⏎⏎ `@bob+gap!` |
| `x %c` | A close line writes no block | Phase 1: copy only. Phase 2: move `%c` onto a Work Log bullet (`x` ⏎ `- * <what you did> %c`) |
| `=build %c` · `+2 %c` · `++1 %c` · `=/ %c` · `=* %c` · `x= %c` | Session operators write no block | Copy: "capture the clip as its own item" |
| `@a+x > @b %c` | Transfers move whole blocks | Copy only |
| `{0} … %c %t` | `%c` would repeat once per row | Unchanged |
| A second `%c` in one item | One clipboard per capture | The copy names the first anchor ("`%c` already clips under “Repro steps” (line 2)"), and the rewrite deletes the second one |
| `@bob %c` ⏎ `- a` | A list header writes nothing | Unchanged (already exemplary) |

Every refusal uses the user's own route and text. Retire the `@foo+bar` / "Call
Morgan" template for the `%s`/`%p` multi-note copy at the same time.

## Surfaces: where "beautiful" lives

The thin-client rule holds (`decisions:mac-capture-is-a-thin-client`): bob computes
everything below, and the Mac renders it.

1. **`capture-parse` span.** The `directive` span with `directive: "clip"` gains an
   additive `anchor: {line, kind, text}`:
   - `kind` is one of `task | note | requirement | drawer | existing_task | slot`, plus
     `work_log` in Phase 2.
   - `text` is the anchor's display text, for example "Fix issue".
   - Refusals arrive as diagnostics on the `%c` span, with `rewrite` populated.
2. **The `%` menu row names the destination**, the way `%n` already names its Pomodoro
   ("→ 09:20–09:50 BUILD · running"). The Clip row's bob-authored detail becomes, for
   example:
   - `→ under “Fix issue” · requirement`
   - `→ here, in place of this bullet`
   - `→ notes under “Gap time work”`

   A refused context keeps the row, *disabled*, with the exact reason the commit would
   give. The menu never offers what the commit refuses.
3. **Bob-owned preview rows.** The dry-run JSON adds `clip.anchor` and an additive
   `preview_rows[]`: `{text, depth, role}` with role `parent | authored | clip | log`.
   These rows are the exact bytes and order the commit writes. The Mac renders the rows
   and tints clip rows with its existing Clip-card styling, instead of stitching
   `task_line` + children + `clip.lines` itself. That stitching cannot place a nested
   clip, and it is also the source of today's Notes-drawer drift.
4. **Gutter glyph (optional polish).** From `anchor.line`, the Mac can draw a faint
   clipboard glyph at the end of the anchor line. You can then see where the clip will
   go before the preview even returns.
5. **One error, shown once.** Grammar refusals render as one inline diagnostic with
   its rewrite button: no **Retry**, and no second copy in the preview pane. Retry
   stays for I/O and clipboard-read failures, where trying again can succeed.

A sketch of the screenshot draft under the proposal:

```text
╭──────────────────────────────────────────────────────────╮
│ @bob+gap-time                                            │
│ - [ ] Fix issue %c                                    ⎘  │  ← gutter: clip lands here
├──────────────────────────────────────────────────────────┤
│ ITEM                                                     │
│ %  %c  Clip        → under “Fix issue” · requirement     │
│        Add a count, such as %c3, to paste the last three │
├──────────────────────────────────────────────────────────┤
│ under [ ] Gap time work  ^gap-time                       │
│   - [ ] Fix issue                                        │
│       ⎘ https://example.com/log/123                      │  ← clip row, tinted
╰──────────────────────────────────────────────────────────╯
```

## Contracts, docs, and the decision record

- **Grammar 40 → 41, shipped as `feat(capture)!`.** The change in meaning for `%c` on
  child lines plus the lifted refusals make this a contract break. It rides the release
  train; agents never edit the `Cargo.toml` version or `CHANGELOG.md`.
- **Wire changes are all additive**: `capture-parse` `anchor`, the `capture-complete`
  detail and disabled reasons, and dry-run `clip.anchor` plus `preview_rows`.
- **Version skew between bob and the Mac:**
  - A Mac at grammar ≥ 41 reads `preview_rows`. Any older bob response falls back to
    today's stitching.
  - An older Mac paired with a new bob would show a nested clip at the end of the item.
    Ship the Mac change in step and watch its exact-SHA macOS CI run, per the
    bob-mac-capture repo rules.
- **Docs to update:**
  - `docs/capture.md`: the Directives table (scope column for `%c` → "line"), the
    Clipboard section, Clipboard notes, the multi-note section, and existing-task links
    with notes.
  - `bob capture --help`, plus the long text at `src/native/capture/cli.rs:589`.
  - Glossary *Capture*, if it names `%c` scope.
  - Mac `docs/capture-previews.md` ("Preview stack", "Clip card").
- **New decision record**, suggested title "Clip Lands Where It Is Typed" (keyword
  `capture-clip-lands-on-its-line`). It would partly supersede:
  - `capture-bullets-mirror-the-task-block`, which refuses multi-note `%c`. Its
    rejection of *spreading* stays in force, because anchoring is not spreading.
  - `capture-sigils-say-where-what-how`, which lists `%c` as an item directive.
  - `capture-task-directives-are-line-owned`, whose item/task split gains a third kind,
    content.
  - `existing-task-links-carry-notes`, which keeps the `%c` refusal on links.

  Write it through `/sase_memory_write` when the plan is accepted.

## Implementation seam

- **One placement function.** Add `clip_placement(item) -> Result<ClipAnchor,
  Refusal>` in `capture_language` and call it from all three of `editor_parse`,
  `capture_complete::directives`, and the item parser. This fixes `bob-cli-gk` *by
  construction*, rather than by adding a fourth copy of the rule.
- **Parser.** Keep the lexing (masking, `\%`, the menu). Give `%c` its own
  `DirectiveScope::Line` and return `clip: Option<(ClipRequest, ClipAnchor)>`, where
  `ClipAnchor` is `Parent | SubBullet(index) | Slot(index)`, derived from the
  occurrence span against the `AuthoredSubBullet` source lines. Today a marker-only
  bullet is dropped as a placeholder; keep it as a `Slot` instead.
- **Planner.**
  - Generalize `assemble_capture_block` to splice the clip lines after the anchor's
    subtree. `authored_level_groups` (`drawer_bullet.rs`) already computes subtree
    ranges.
  - In `plan_multi_note_sub_bullet_item`, delete the `%c` / `--clip` refusals and
    append the clip into the anchored note's rendered group. A header anchor reuses the
    clip-notes path.
  - Drop `PomodoroLink` from `refuse_clip_on_incompatible_kind` and send link notes
    through the same multi-note planner, as grammar 34 already does for authored notes.
  - Teach the requirement planner (`req_bullets.rs`) to accept clip lines as requirement
    notes.
- **Unchanged:** `FanoutClipboardRead`, history agreement, the 5-second and 16 MiB
  bounds, attachment and snippet classification, rollback of created files on a failed
  write, and `--no-clip` / `clip_not_read`.
- **The reliability test.** Add a differential "four surfaces agree" corpus test. For
  each draft, assert that:
  1. the menu row is enabled exactly when parse has no clip diagnostic, the dry-run
     succeeds, and the commit succeeds;
  2. the dry-run `preview_rows` equal the committed bytes.

  This test would have caught both the screenshot and the Notes-drawer drift. Seed the
  corpus with every row of the [probe tables](#where-c-works-today-probe-verified).

## Phasing

| Phase | Scope | Contract |
| --- | --- | --- |
| **0 — Make the surfaces agree** | `bob-cli-gk`; `%c` menu disabled reasons match the commit; preview equals commit for requirements and the Notes drawer; multi-note refusal copy uses the user's own route and text. Also check the human-output duplicate seen in probes (`@bob+gap` ⏎ `- note a` ⏎ `- note b` printed both notes twice while writing them once) | Not breaking |
| **1 — Line-anchored `%c`** | New-task children (notes, nested notes, requirements, drawer titles, slots); multi-note items; `@route:id` with or without notes; `anchor` and `preview_rows` on the wire; Mac rendering; docs; decision record | Grammar 41, `feat(capture)!` |
| **2 — More anchors** | Work Log bullets under `x` / `x=` (`- * did a thing %c` nests under the stamped Work Log entry); project-note rows and the `^prj` line; record-note notes. Each needs its own planner work | Additive |
| **Deferred** | `!` complete with `%c`, `%n` notebook creation, templates, field values, history spread across bullets | — |

## Alternatives considered

| Alternative | Verdict |
| --- | --- |
| **Minimal exception:** only in multi-note items, `%c` on a bullet belongs to that bullet | Fixes the screenshot with no break, but leaves `- text %c` with three meanings. **Use it as the fallback if Bryan rejects A2** |
| **Spread `%c` over every note** | Already rejected by decision record. It duplicates bytes |
| **Keep item scope and improve the error** | The rewrite is lossy for requirements (it drops `[ ]`) and adds no reach |
| **A second spelling for line scope** (`%C`, `%c^`, `%c.`) | Two clip spellings, against the lowercase-only `%` letters. It teaches a distinction nobody wants |
| **Have the Mac paste the clipboard as bullets in the draft** | WYSIWYG for short text, but it loses attachment copying, snippet files, history agreement, and the thin-client rule. Complementary at best |
| **Line-anchored `%c` with slots (recommended)** | One rule, the draft reads like the block, and most refusals disappear by construction |

## Risks

- **Muscle memory (A2).** Typing `%c` at the end of the last bullet currently means
  "under the task". Mitigations:
  - the menu row names the anchor;
  - the preview shows the nesting before commit;
  - the `!` changelog entry;
  - the old result is one edit away.
- **Slot ordering.** A lone `- %c` writes the same bytes as today. Only its position
  among siblings changes.
- **Deep anchors.** A clip under a nested bullet lands at depth 3 or more. Obsidian
  renders that fine, and Bob's task parsers read deeper bullets as notes.
- **Large clips under a requirement** become many requirement notes. The existing
  snippet fallback (more than ten lines, or structured text) collapses them into one
  link.
- **Wire skew** (covered above). Gate `preview_rows` on the grammar revision, and land
  the Mac change in step.

## Open questions for Bryan

1. **A2:** Should `- note %c` under a *new* task move to under the note? If not, ship
   the minimal exception (multi-note and link items only) and leave new-task children
   as they are.
2. **Work Log (Phase 2):** Should a clip on a Work Log bullet nest under that entry in
   every linked task's Work Log, or only under the task the `*` targets?
3. **Requirement slot `- [ ] %c`:** Refuse it ("a requirement needs a title"), which is
   the v1 proposal? Or make each clipboard line a requirement, turning a copied
   checklist into requirements?

## Recommended solution

1. **Phase 0 now, not breaking.**
   - One `clip_placement` resolver shared by `capture-parse`, the `%` menu, and the
     planner, which closes `bob-cli-gk`.
   - Disabled `%c` rows whose reasons match the commit.
   - Preview equals commit for the requirement Notes drawer.
   - Refusal copy that uses the user's own route and text.
   - A "four surfaces agree" corpus test.
2. **Phase 1, grammar 41, `feat(capture)!`: make `%c` line-anchored.**
   - *`%c` files the clipboard beneath the line it is typed on; a bullet that holds
     only `%c` is a slot.*
   - This unlocks notes under existing tasks (the screenshot), requirements, nested
     notes, drawer titles, multi-note headers, and `@route:id` links.
   - bob reports the anchor on the parse span, names it in the menu row
     ("→ under “Fix issue” · requirement"), and emits exact `preview_rows`, which the
     Mac renders with tinted clip rows. Optionally, the Mac adds a gutter glyph on the
     anchor line.
   - Record the decision "Clip Lands Where It Is Typed".
3. **Phase 2: add anchors where a line truly names a block.** Work Log bullets under
   `x`/`x=`, project-note rows, and record notes.
4. **Keep refusing** session operators, toggles, transfers, templates, `!` complete,
   and titleless items. Each refusal is visible in the menu ahead of time and offers a
   one-click rewrite wherever one is deterministic. For example, `!bob:gap %c` becomes
   `@bob+gap %c` ⏎⏎ `!bob:gap`.

## Glossary

- **Requirement (req):** a non-`#task` checkbox child of a task or of another
  requirement, written `- [ ] …` in a draft. It is met with its task
  (`glossary:task-requirement`).
- **Clip notes:** the note-less `@route+id %c` form, which files clipboard lines
  directly under an existing task or drawer, with no wrapper bullet
  (`docs/capture.md` "Clipboard notes").
- **Multi-note item:** a note-less `@route+id` (or `@route:id`) followed by first-level
  bullets. Each bullet becomes its own note under that task.
- **Drawer:** a bold-title child bullet of a task (`- **Future Work**`) with notes nested
  beneath it (`glossary:task-drawer`).
- **Anchor:** this report's term for the physical line `%c` is typed on, which decides
  where the clip lands.
- **Slot:** a bullet whose only text is `%c`. The clipboard lines replace it in place.

## Sources

- Probes: installed `bob 0.6.0` with `BOB_CLIPBOARD_CMD` on a scratch vault (dry runs,
  plus commits on a throwaway git copy), 2026-12-01.
- bob-cli at `125ba7fc`:
  - `src/native/capture_language/directive.rs` (`DIRECTIVE_SPECS`, `resolve`);
  - `src/native/capture_language/item.rs` (`refuse_clip_on_incompatible_kind`,
    `resolve_sub_bullet_kind`);
  - `src/native/capture_language/drawer_bullet.rs` (`multi_note_marker_error`);
  - `src/native/capture/plan.rs` (`assemble_capture_block`, `clip_indent`,
    `plan_multi_note_sub_bullet_item`);
  - `src/native/capture_complete/directives.rs`;
  - `docs/capture.md` (Directives, Clipboard, Clipboard notes).
- bob-mac-capture (linked repo, read-only): `Sources/CaptureCore/CaptureModels.swift`
  (`reportsClipDirective`), `Sources/BobMacCapture/CapturePanelView.swift` (error block
  and preview stack), and `docs/capture-previews.md`.
- Decisions:
  - `capture-bullets-mirror-the-task-block`
  - `capture-sigils-say-where-what-how`
  - `capture-task-directives-are-line-owned`
  - `existing-task-links-carry-notes`
  - `task-reqs-are-met-with-their-task`
  - `mac-capture-is-a-thin-client`
  - `bob-cli-releases-ride-a-daily-train`
- Bead: `bob-cli-gk` (capture-parse never reports `multi_note_marker` refusals).
- Prior research: `research:202611/capture_percent_how_family/capture_percent_how_family.md`
  (the line-owned seam for `%s`/`%z`/`%p`).
