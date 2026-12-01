# Expand `%c` by making clip line-owned

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should Bob let `%c` work in many more contexts than it does today, with the Mac Capture screenshot of `@bob+gap-time` / `- [ ] Fix issue %c` as the motivating case? Lead the design, critique the request, adjust requirements where justified, and recommend a solution that is intuitive, reliable, and beautiful.
- **Evidence:** bob-cli `src/native/capture_language/{directive,line,item,drawer_bullet,model,notebook}.rs`; `src/native/capture/{plan,project_note}.rs`; `src/native/capture_complete/directives.rs`; `src/native/capture/tests/grammar.rs`; `docs/capture.md` (directives, clipboard, clipboard notes, requirement bullets, lists, project-note, completion); `docs/reference/capture-syntax.md`; screenshot `~/tmp/screenshots/20261201_083916.png`; glossary Capture, Capture Panel, Task Requirement, Project Note Capture; `decisions:capture-sigils-say-where-what-how`, `decisions:capture-task-directives-are-line-owned`, `decisions:capture-bullets-mirror-the-task-block`, `decisions:mac-capture-is-a-thin-client`, `decisions:notebook-routes-write-notes`, `decisions:bob-cli-releases-ride-a-daily-train`; prior research `research:202611/capture_percent_how_family/capture_percent_how_family.md`; `cli_rules.md`; `docs.md`.
- **Date of evidence:** 2026-12-01 (bob-cli `125ba7fc`, capture grammar revision 40, capture-parse / capture-complete `schema_version` 1).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Today: item-wide clip | 517.641 × 700 px | 100.0% |
| Proposed: line-owned clip | 722.804 × 674 px | 90.3% |

## Bottom line

**Yes: expand `%c`. Do not do it by whitelisting more item kinds.**

The screenshot fails because clip is still an **item-wide** directive that happens to be **typed on a line**. The lexer and the `%` menu already treat `%c` as legal on `- [ ] Fix issue %c`. Planning then absorbs that token into one clip slot for the whole `@bob+gap-time` item and hits `multi_note_marker`: *"`%c` decorates a single note: put the note on the `@foo+bar` line to clip it (`@foo+bar Call Morgan %c`)"*.

That teaching error is honest about today's model and wrong about the user's intent. They did not want a note titled "Fix issue" on the parent line. They wanted clipboard content **under the thing the child line writes**.

The rule that makes the feature intuitive:

> **`%c` pastes clipboard content as children of the entity this physical line writes**, admitted exactly where an authored nested bullet would already be legal.

That is the same edge rule `%s` / `%z` / `%p` already use (`decisions:capture-task-directives-are-line-owned`), applied to content instead of task properties. It is *not* the rejected alternative in `decisions:capture-bullets-mirror-the-task-block` of spreading one parent `%c` across every note.

Keep refusing session ops, toggles, templates, notebook creation, and any line whose host cannot take children. Lift the screenshot, child notes, requirements, drawer headers, list bullets (already working), notebook notes, and project-note **task rows**. Ship `feat(capture)!` at grammar 41 because one currently-accepted shape changes meaning: a child-line `%c` on a new task with body currently pastes under the **parent**.

![Today the lexer and menu accept percent-c on a child line, then one item-wide clip slot either refuses a multi-note item or pastes under the parent.](today_item_wide_clip.png)

**Caption.** The screenshot is the Yes branch: a note-less `@route+id` with bullets, so item-wide `%c` refuses. The No branch is the quieter bug: the same child-line token pastes under the parent.

## The screenshot, read precisely

Mac Capture draft (2026-12-01, daily note `20261201` visible behind the panel):

```text
@bob+gap-time
- [ ] Fix issue %c
```

Observed:

- The caret sits on the child line after `%c`.
- The `%` card offers **Clip** in the Item group, summary "Paste clipboard content", detail about `%c3`. The row is **enabled**.
- Preview fails twice with `multi_note_marker` (parse and dry-run both print the same teaching error).
- Footer: "Preview failed".

Under today's grammar that draft is **one** `SubBullet` item targeting existing task `^gap-time` on `bob.md`, plus a first-level checkbox bullet. A checkbox directly under a task is a [task requirement](glossary:task-requirement), not a nested `#task` and not a sibling task on `bob.md` (`docs/capture.md` Requirement bullets). `%c` is then an item-wide marker on a note-less multi-note item, which `resolve_sub_bullet_kind` refuses (`item.rs` around the `parent_body_is_empty && !sub_bullets.is_empty` arm; copy from `drawer_bullet.rs` `multi_note_clip_error`).

Two nearby drafts **already work** and are the wrong rewrite for this screenshot:

| Draft | Today's write |
| --- | --- |
| `@bob+gap-time Fix issue %c` | One **note** titled "Fix issue" under the existing task, clipboard nested under that note |
| `@bob+gap-time %c` | **Clipboard notes**: clipboard lines land directly under the existing task, no wrapper |
| `@bob` then `- Fix issue %c` | **New sibling task** on `bob.md` with clipboard children (list explosion makes the bullet its own item) |

The screenshot used a checkbox under an existing-task route. The correct write, once `%c` is line-owned:

```markdown
- [ ] #task <gap-time title> … ^gap-time
  - [ ] Fix issue
    - <classified clipboard children>
```

A requirement named "Fix issue", clipboard as that requirement's notes. Same classifier as today (inline bullet, flat list, attachment, snippet file). Same "one live read per invocation" snapshot.

**Requirement adjustment (called out):** do not promote `- [ ]` under `@route+id` into a nested task. Bob's child of a task is a requirement, a note, or a drawer (`decisions:capture-bullets-mirror-the-task-block`). If the intent was a sibling task on `bob.md`, that draft is already `@bob` / `- Fix issue %c` and needs no new grammar.

## Is this a good idea?

**Yes, with a scope adjustment.** The request is right about the pain and too loose about "many more contexts."

### The pain is real

Three product facts, all verified on `125ba7fc`:

1. **The menu lies.** `capture_complete/directives.rs` disables `%c` only inside a template (`"%c would repeat once per row"`). Every other composition rule that execution refuses — multi-note, project-note, Pomodoro close, task toggle, notebook create — still shows an enabled Clip row. The screenshot is that lie: Item / Clip looks available, then Preview failed.
2. **The docs already sound line-owned.** `docs/capture.md` Clipboard: *"Append `%c` or `%c<N>` at either edge of **any physical line** to capture clipboard content beneath the new task **or bullet**."* The directives table on the same page still marks `%c` as **item** scope. Implementation follows the table, not the sentence.
3. **List bullets already got the good behavior by accident.** `@dev` / `- Deploy %c` works per task because a list header explodes each first-level bullet into its own capture item (`docs/capture.md` Lists: "`%c` work per task"). `@bob+gap-time` / `- [ ] Fix issue %c` is **one** item with children, so the same token hits `multi_note_marker`. Users cannot be expected to know which draft shape secretly becomes several items.

### Blindly allowing `%c` on every remaining kind is a bad idea

These refusals should stay. They name a kind that does not write a child-capable host:

| Kind | Today's copy (kept) |
| --- | --- |
| Pomodoro link, adjust, shift, split, merge, close, past, start | `… cannot be combined with %c; capture the … alone` |
| Task complete | `task complete cannot be combined with %c` |
| Task toggle `@route+id!` | `task toggle capture cannot be combined with %c` |
| Template rows | `a template can't capture the clipboard: `%c` would repeat once per row` |
| Notebook creation `@parent^id@ %n` | `notebook creation cannot be combined with %c` |
| Existing-task snooze | `an existing-task snooze takes no `%c`` |
| List **header** `@dev %c` | `list_header_marker`: the header stands alone |

Project-note **parent** `%c` is the one interesting keep: `docs/capture.md` says clipboard children under the captured parent have no unambiguous home, and calls that *"a deliberate deferral a future change can lift."* Line-owned clip lifts the deferral **on task rows inside the project-note draft**, where the home is that row. It does not invent a home for a parent-level `%c` on `@route^id@`.

### The rejected alternative we must not revive

`decisions:capture-bullets-mirror-the-task-block` rejected "spreading `s:` / `$` / `%c` over every note." That is this draft:

```text
@foo+bar %c
- note a
- note b
```

One parent clip, two notes, no fact about which note owns the paste. **Keep refusing that** with `multi_note_marker`. The screenshot is the other shape — `%c` on **one** child — and that is the shape to allow.

## Requirement adjustments (explicit)

1. **Line-own `%c`; do not add a second clip spelling.** No `%C`, no "clip under caret" Mac verb, no paste-into-draft that skips the classifier. `%c` / `%c<N>` / `--clip` stay the only clip gestures. Mac stays a thin client (`decisions:mac-capture-is-a-thin-client`).
2. **Admission = existing child-bullet admission.** Clipboard children are legal exactly where an authored nested bullet on that host is legal. No third nesting level for drawer notes, no nested `#task`, no new outline grammar. Reliability is "paste what you could have typed."
3. **The screenshot writes a requirement.** Checkbox under `@route+id` stays a requirement. Teaching copy may mention the sibling-task list form; it must not silently rewrite the checkbox into a note or a task.
4. **Host needs a title.** `- %c` and `- [ ] %c` stay `empty_child_after_markers`. Unwrapped clipboard dump remains the parent-line form `@route+id %c`. Wrapper form is `- Title %c`. Do not promote the first clipboard line into a title.
5. **Once per line, many lines per item.** Today's `duplicate_capture_marker` / `AggregateMarkers::absorb` forbids a second `%c` anywhere in the item (`line.rs`: "Each slot may be set by at most one line"). After this change, two child lines may each carry `%c`. They share **one** live clipboard snapshot and **one** history read at the largest requested `N`, matching today's multi-item rule. Clip is a snapshot, not a queue. Do not add history indexes.
6. **`--clip` stays parent-line injection.** The flag has no line. It still injects a live-clipboard request only when the item has no `%c` (`docs/capture.md`). A child-line `%c` counts as "has `%c`", so `--clip` does not add a second paste. `--no-clip` still forbids every read.
7. **Keep parent-line `%c` + sibling bullets refused.** That is the spreading case the 2026-11 bullets decision already rejected.
8. **Mark `feat(capture)!` and bump `GRAMMAR_REVISION` 40 → 41.** One currently-accepted draft changes meaning (see [Contracts](#contracts)). Additive JSON; `schema_version` stays 1.
9. **Completion honesty is in scope, not polish.** The screenshot's enabled Clip row is a defect of the current feature, not a follow-up. `%c` must use the same `probe_refusal` path `%n` / `%t` / `%l` already use, plus host-specific summaries.
10. **Project-note task rows are in v1; project-note parent `%c` stays refused.** Same line-owned rule, already-documented deferral on the parent.

## What exists today

Verified on `125ba7fc` unless noted.

**`%c` is an item directive with line placement.** `directive.rs` `DIRECTIVE_SPECS`: token `%c`, name "Clip", summary "Paste clipboard content", `scope: DirectiveScope::Item`. The lexer accepts it at either edge of **any** physical line, with only other markers between the token and the edge — the same edge rule task directives use. Item-wide `resolve()` keeps at most one `%c` per item. Task directives never enter that resolver; they apply through `apply_line_task_directives` onto that line's `TerminalMarkers`.

**Clip is stored only on the item.** `ParsedCaptureText.clip: Option<ClipRequest>`. `AuthoredSubBullet` has `body`, `depth`, `task_id`, `drawer`, `req` — **no clip field** (`model.rs`). Planning assembles one block: parent line, authored children, then clipboard children, then the schedule log (`plan.rs` `assemble_capture_block`).

**Child-line markers are absorbed upward.** `item.rs` walks every child, `resolve_line_with`, then `aggregate.absorb(outcome.markers, outcome.route)`. `AggregateMarkers` treats clip as one slot for the whole item. A `%c` typed on a child of a **new task with body** therefore pastes under the parent, after the authored children. A `%c` typed on a child of a **note-less `@route+id`** hits `multi_note_marker` instead. Same token, two outcomes, parent emptiness is the switch.

**`multi_note_marker` is a family.** `%s<N>`, `%p<N>`, `%c`, and `--clip` share the copy *"`{marker}` decorates a single note: put the note on the `@foo+bar` line to {verb} it (`@foo+bar Call Morgan {example}`)"*. For `%c` that rewrite destroys checkbox / requirement meaning. Tests lock the screenshot shape: `"@cash+id %c\n- a"` must contain "decorates a single note" (`capture/tests/grammar.rs` `clipboard_notes_parse_as_sub_bullet_without_text`).

**Clipboard notes are the one note-less success.** `@route+id %c` (and `@route+id#drawer %c`, and `--clip` on a marker-only Ensure-Next) files clipboard lines directly under the existing task or drawer, no wrapper, no status/link change (`docs/capture.md` Clipboard notes). `%c` plus `%s`/`%p` on that form still refuses.

**Classifier and snapshot rules stay.** Live `%c`; `%c<N>` is live plus history, N total, newest first; `%c1` ≡ `%c`; one live read and one history read per invocation; 1.5 s history-agrees-with-live wait; classification (one short line, 2–10 flat lines, 1–10 unordered list items, paths → attachments, else snippet file) is unchanged. The menu never reads the clipboard (`docs/capture.md` completion). Preserve all of this.

**`%z` already knows about child lines.** `apply_line_task_directives` refuses child-line snooze (`child_snooze_error`). Clip needs the opposite special case: child lines are the motivating surface.

**Grammar 40, schema 1.** Completion Item group order is Clip, Pomodoro note, Template, Listen; Task group follows. Muscle memory puts `%c` first. Do not reshuffle the card (`research:202611/capture_percent_how_family` made that a binding lesson).

## Governing decisions

| Decision | What it forces here |
| --- | --- |
| `decisions:capture-sigils-say-where-what-how` | `%` still says **how**. `%c` stays a `%` directive, not a new sigil, not a Mac-only paste. |
| `decisions:capture-task-directives-are-line-owned` | Edge rule is already shared. Clip should share **ownership** too, as a line directive, not as a task directive (notes, requirements, and drawers are not tasks). |
| `decisions:capture-bullets-mirror-the-task-block` | First-level checkbox under a task is a requirement. Do not spread one parent `%c` across every note. Keep two-level drawer notes. |
| `decisions:mac-capture-is-a-thin-client` | Grammar, completion rows, disabled copy, and dry-run preview all land in bob-cli first. The Mac already renders `disabled_reason`, host-specific `summary`/`detail`, and the preview tree. Zero Swift grammar. |
| `decisions:notebook-routes-write-notes` | Notebooks hold notes, never checkboxes. `%c` on a notebook note pastes note children; `%c` on notebook **creation** stays refused. |
| `decisions:bob-cli-releases-ride-a-daily-train` | `feat(capture)!`, no `Cargo.toml` / `CHANGELOG.md` edits, grammar 41 on the train. |
| `decisions:decision-rules-are-read-at-planning-time` | A new decision record is required: clip is line-owned. It partly supersedes the item-scope `%c` list in `capture-sigils-say-where-what-how`. |

## Recommended solution

### The user-facing rule

Three `%` scopes, one sentence each:

| Scope | Tokens | Sentence |
| --- | --- | --- |
| Item | `%n` `%t` `%l` | Shapes the whole item. |
| Line | `%c` `%c<N>` | Pastes under the entity this physical line writes. |
| Task | `%f` `%s` `%z` `%p` `%o` | Configures the task this physical line writes. |

On a one-line capture the three scopes coincide, which is why today's `%c` feels fine for `Fix issue %c @bob`. The screenshot is the first place they split.

Wire `group` for `%c` stays `"item"` so the Mac card does not reshuffle. Internally reclassify `%c` to a new `DirectiveScope::Line` (do not stuff it into `Task`: a note is not a task).

![Percent-c pastes under the entity its physical line writes, when that host can take children the same way an authored nested bullet would.](proposed_line_owned_clip.png)

**Caption.** Session ops and templates keep today's refusal. Every other line answers two questions: does it write a host, and can that host take children? The screenshot is Yes / Yes: a requirement can take notes.

### Admission matrix

Clipboard children indent as children of the host, using the target note's dominant indentation, after any authored children of **that host** (the current "authored then clipboard then schedule log" order, applied per host rather than once per item).

| Line writes | `%c` | Lands |
| --- | --- | --- |
| New task (parent line, list bullet, project-note task row) | allow | Children of that task |
| Existing-task parent, no body, no bullets (`@route+id %c`) | allow | Clipboard notes, unchanged |
| Existing-task parent + sibling bullets + parent `%c` | refuse | Spreading; keep `multi_note_marker` |
| First-level note under a task (`- Call Morgan %c`) | allow | Nested notes under that note |
| Requirement (`- [ ] Fix issue %c`) | allow | Notes of that requirement — **the screenshot** |
| Requirement's nested note, if an authored child would still be legal | allow | Nested note of that note |
| Drawer header (`- #future-work %c` or `- **Future Work** %c`) | allow | Notes inside that drawer |
| Drawer note (one-line grammar) | refuse | "Drawer notes stay one line; put `%c` on the drawer header" |
| Second-level plain note that cannot take a third authored level | refuse | Same `invalid_child_line` reason, plus "put `%c` on the host that can" |
| Notebook note | allow | Children of that note |
| Notebook create, session op, toggle, complete, template, list header, move/merge line, record field | refuse | Today's kind copy, now also on the menu row |

Fan-out `@a+x @b+y` plus `- note %c` pastes the **same** snapshot under that note on every member, matching today's "read once, fan out" rule and identical-snippet reuse.

### Beauty (the Mac panel, without Swift grammar)

The screenshot is ugly because the card says "Paste clipboard content" and the preview is a red teaching error about a note the user did not type. Beauty is honesty plus a tree.

1. **Host-specific summary**, still computed by bob, never by reading the clipboard:
   - new task / list bullet: `Paste under this task`
   - requirement: `Paste under this requirement`
   - first-level note: `Paste under this note`
   - drawer header: `Paste into this drawer`
   - clipboard-notes parent: `Paste as notes of this task`
   - Detail stays: `Add a count, such as `%c3`, to paste the last three clips.`
2. **Disabled rows print execution copy.** Reuse `probe_refusal` for `%c` (today it is hardcoded to templates only). On the screenshot draft **after** the grammar change, the row is enabled and the summary is "Paste under this requirement". On a Pomodoro close it is disabled with the same sentence `bob capture` would print.
3. **Preview is the picture.** Dry-run already returns the lines that would be written. Nest clip under the right host and the panel's preview becomes the design: requirement, then ghost-looking clipboard children. No new Mac widget. Optional later polish: a clip tint or paperclip on those preview lines, additive, Mac-only.
4. **Teaching errors name the host, not a fake parent-line rewrite.** Drop *"`%c` decorates a single note: put the note on the `@foo+bar` line"* for child-line cases that now succeed. Keep a spreading-specific sentence for parent `%c` plus sibling bullets: *"`%c` on `@foo+bar` would paste under every note; put `%c` on the note (or requirement) that should own the clipboard, or drop the bullets and write `@foo+bar %c`."* Offer `DiagnosticRewrite` only when the rewrite preserves kind (note stays note). Do not rewrite `- [ ] Fix issue %c` into `@foo+bar Fix issue %c`.
5. **Keep `%c` first in the card.** Do not invent a Line group that shoves Clip under Task.

### Implementation seam

Copy the task-directive line walker; do not put clip back into item-wide `resolve()`.

1. **Lexer.** `%c` / `%c<N>` stay in `directive.rs`. Change `scope` from `Item` to `Line`. `resolve()` no longer unique-checks or stores clip. `collect_item` still finds every occurrence so masking, spans (`kind: "directive"`, `directive: "clip"`, optional `count`), and `\%c` escaping stay one system.
2. **Per-line apply.** Extend `apply_line_task_directives` (or a sibling `apply_line_clip_directive`) to write `markers.clip` from the `%c` whose span sits on that line. Duplicate `%c` **on the same line** stays `duplicate_capture_marker`. Child-line `%c` is legal.
3. **Stop absorbing child clip.** `AggregateMarkers::absorb` takes clip only from the **parent** line. Child `markers.clip` copies onto `AuthoredSubBullet.clip` (new field, `None` for every older input). List-bullet items already treat the bullet as the parent line, so `@dev` / `- Fix issue %c` keeps working.
4. **Planner.** For each host with `clip: Some(...)`, run today's classifier and `assemble_capture_block` **on that host**: host line, its authored descendants, its clipboard children, then that host's schedule log if any. Item-level `parsed.clip` remains the parent-line request (and `--clip` injection) so clipboard-notes, JSON `clip.lines` at item level, and existing tests stay stable. Child hosts add clip lines in their own JSON objects.
5. **`resolve_sub_bullet_kind`.** `clip_present` for the **parent** still selects clipboard notes when body and bullets are empty. Parent `clip_present` plus first-level bullets still `multi_note_marker`. Child-line clip is invisible to that function.
6. **Completion.** `%c` `disabled_reason` from `probe_refusal` plus the template special case. Summary from a small host classifier on the current physical line (task / req / note / drawer / clipboard-notes / none). `replacement` empty when disabled, as today.

Downstream planners that only read `parsed.clip` keep parent-line behavior. The ~20 task-directive planners are untouched.

### Contracts

- **Grammar 41.** `feat(capture)!` on the daily train. No `Cargo.toml` / `CHANGELOG.md` edits.
- **Breaking write (the `!`):**

  ```text
  Fix the export
  - repro %c
  ```

  Today: task "Fix the export", child note "repro", clipboard **siblings of** "repro". After: clipboard **nested under** "repro". Docs already promised "beneath the … bullet"; the write now matches. Still a `!` because a currently-successful draft changes bytes.
- **Non-breaking adds:** every draft that currently errors (screenshot, two `%c` on two lines, requirement clip, drawer-header clip) becoming success.
- **JSON `schema_version` 1, additive.** `sub_bullets[]` may carry `clip` / `clip.lines` the way the item already does. Older Macs ignore unknown fields (`decodeIfPresent`). Parent-level `clip` unchanged for parent-line `%c` and `--clip`.
- **Spans unchanged.** Complete `%c` remains `kind: "directive"`, `directive: "clip"`.
- **Docs:** `docs/capture.md` directives table (scope: line), Clipboard, Clipboard notes, Requirement bullets, Lists, project-note, completion; `docs/reference/capture-syntax.md` `%c` section; `docs/completion.md`; clap help via `just docs-gen`. Read `docs.md` / `cli_rules.md` at edit time. Fix the "any physical line / item scope" contradiction in the same change.
- **Memory:** new decision **Capture clip is line-owned** via `/sase_memory_write`, partly superseding the item-scope `%c` clause in `capture-sigils-say-where-what-how`. Glossary Capture: `%c` pastes under the line's host. No new sigil.

### Tests that earn their keep

- Screenshot draft `@bob+gap-time\n- [ ] Fix issue %c`: requirement plus classified clip notes; dry-run preview tree; completion row enabled with "Paste under this requirement".
- New-task child-line `%c` nests under the child (the `!` vector), including a one-line clipboard and a flat list.
- Parent-line `%c` plus authored children: clip still **after** those children, under the parent (unchanged).
- `@route+id %c` clipboard notes unchanged; `@route+id %c\n- a` still `multi_note_marker`, with the spreading-specific sentence.
- Two child lines with `%c` share the live snapshot; `%c` plus `%c3` share one history read at N=3; each line takes its own count.
- Drawer header `%c` files inside the drawer; drawer-note `%c` refuses with the one-line sentence.
- List `@dev\n- Fix issue %c` byte-identical to today.
- Project-note task row `%c` allowed; `@route^id@ %c` still refused.
- Template, `x`, `@route+id!`, `@parent^id@ %n` (create), list header: menu **disabled** with execution copy.
- `--clip` on a child-`%c` item does not double-paste; `--no-clip` still `clip_not_read`.
- Fan-out `@a+x @b+y\n- note %c`: same clip bytes under that note on both tasks; identical snippets reuse one file.
- `\%c` and mid-line `50%` unchanged.

### Phasing

One release day so the `!` ships once:

1. Scope + per-line apply + stop absorbing child clip (tests for the `!` vector first).
2. Planner per-host assemble; screenshot + requirement + drawer cases.
3. Completion honesty and host-specific summaries.
4. Project-note task-row lift; spreading-error copy.
5. Docs, decision record, glossary.

Optional Mac tint after the train, additive.

## Alternatives rejected

| Alternative | Why not |
| --- | --- |
| Keep item-scope; whitelist more kinds | Does not fix the screenshot (the token is on a **child**). Leaves the quiet parent-attachment bug on new tasks. |
| New `%C` / "clip here" token | Two clip spellings. `%` already says how (`decisions:capture-sigils-say-where-what-how`). |
| Mac-only paste-under-caret | Second grammar in Swift. Spawn preview already exists; the classifier and `%c3` would be missing from CLI. |
| Literal paste into the draft | Loses classification (attachments, snippets, list flattening), `%c3` history, and dry-run planning. |
| Auto-rewrite the screenshot to `@bob+gap-time Fix issue %c` | Turns a requirement into a note. The current teaching error already proposes this, and it is why the panel feels hostile. |
| Promote `- [ ]` under `@route+id` to a nested task | Conflicts with requirement grammar and `decisions:capture-bullets-mirror-the-task-block`. |
| Spread parent `%c` across every child note | Already rejected. Ambiguous ownership. |
| Allow `- %c` as an untitled dump | Collides with `@route+id %c` (unwrapped) vs `- Title %c` (wrapped). Empty hosts stay empty. |
| History indexes (`%c` = live, `%c2` = second entry) | `%c<N>` is a **count**, documented and tested. Changing it is a different feature. |
| Read the clipboard in the `%` menu for a live peek | Explicitly forbidden today; keeps completion fast and side-effect free. Preview (dry-run) is the peek. |

## Open questions for Bryan

1. **Screenshot intent.** This report treats `- [ ] Fix issue %c` under `@bob+gap-time` as a **requirement** of `^gap-time` with clipboard notes. Confirm that, versus "I wanted a sibling task on `bob.md`" (already `@bob` / `- Fix issue %c`) or "I wanted a wrapper note" (`@bob+gap-time Fix issue %c`).
2. **The `!` vector.** `Fix the export` / `- repro %c` will nest clipboard under "repro" instead of leaving it a sibling of "repro". That matches the docs' "beneath the … bullet" sentence. Accept the `!`, or keep a compatibility quirk for new-task parents (this report recommends the `!`).
3. **Untitled dump.** Keep refusing `- %c`, or treat it as an alias of parent-line clipboard notes? This report refuses.
4. **Project-note parent.** Leave parent-level `%c` refused until a home is named (`## Notes` vs end of `## Tasks`), even after task rows work.

## Risks

- **Fresh-washing's cousin, clip-washing.** Easy `%c` on every requirement can dump huge snippets under small hosts. Bounded by existing size limits (`attachment_large` / `attachment_too_large`, 16 MiB clipboard cap, snippet files) and by `--dry-run` showing the tree before commit.
- **Nesting surprises.** A flat clipboard list under a requirement becomes several notes of that requirement, not several requirements. The classifier already works that way under a new task; document it next to the screenshot example.
- **Completion-copy drift.** Host summaries and disabled reasons must come from the same admission function planning uses, the way how-family insisted live `%s` / `%p` details come from one place.
- **Mac double error.** The screenshot prints the same refusal twice. After this change the happy path hides it; leftover double-print on real refusals is a separate Mac defect, not this grammar.

## Sources and provenance

Independent pass, 2026-12-01. Did not read sibling swarm reports (`__cdx`, `__cld`, `__mus`, `__gem`). Governing decisions were read through `sase memory read roster:decisions` and the capture-related records named above. Prior how-family synthesis was read as `sase artifact read research:202611/capture_percent_how_family/capture_percent_how_family.md` for the line-owned seam and "do not reshuffle the `%` card" lesson.

Figures authored and render-verified by grk with `@mermaid-js/mermaid-cli@12.0.0` and the PDF-mirroring config (DejaVu Sans, `useMaxWidth: false`, fit ≥ 75%).
