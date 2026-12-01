# Allowing `%c` in Many More Contexts — Research (`mus`)

**Question.** Bryan wants the `%c` capture directive to work in "many more contexts":
today it is limited, and the screenshot (`~/tmp/screenshots/20261201_083916.png`)
shows the characteristic refusal. Lead the design: intuitive, reliable, beautiful.
Critique the idea, adjust requirements as justified, and recommend an implementation.

**Screenshot (recap).** Mac Capture draft:

```text
@bob+gap-time
- [ ] Fix issue %c
```

Completion offers `%c / Clip / CAPTURE AS / Paste clipboard content / Add a count,
such as '%c3'`. On submit both the inline diagnostic and the preview pane refuse:

> `capture item 1 starting on line 1: '%c' decorates a single note: put the note
> on the '@foo+bar' line to clip it ('@foo+bar Call Morgan %c')`

That string is `multi_note_clip_error()` in
`src/native/capture_language/drawer_bullet.rs:357-358`, surfaced through
`resolve_sub_bullet_kind()` in `src/native/capture_language/item.rs:3963-3996`
and code `multi_note_marker` (`drawer_bullet.rs:372`). In other words the draft
parsed fine as far as the lexer goes; the *planner* refused it because the item
is multi-note shaped.

**Scope of this report.** bob-cli checkout at `bob-cli_19` (`docs/capture.md`,
`docs/reference/capture-syntax.md`, `src/native/capture_language/{directive,item,
drawer_bullet,line,model}.rs`, `src/native/capture/plan.rs`,
`src/native/capture_complete/directives.rs`, plus grammar/CLI tests). Decisions
roster read (`roster:decisions`); governing records
`decisions:capture-task-directives-are-line-owned`,
`decisions:capture-bullets-mirror-the-task-block`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:capture-sigils-say-where-what-how` consulted. No peer swarm reports
consulted.

---

## 1. What `%c` does today (the contract as built)

### 1.1 Lexer: generous; planner: strict

The `%` lexer (`directive.rs:1-200`) is deliberately permissive: `%c` / `%c<N>`
is recognized at *either edge of any physical line* with only other markers
between token and edge. Mid-line `%` (`50%`, `%25`, `\%c`) stays prose. Letters
are lowercase-only; `%c0`, `%c01`, overflow are `unknown_directive`; a second
`%c` in one item is `duplicate_capture_marker` (`directive (%c)`).

Scope is **item-wide** (`DirectiveScope::Item`, `directive.rs:39-46`). `%c` is
grouped with `%n` / `%t` / `%l` (item directives that "shape the whole item"),
in contrast to the line-owned task family `%f` / `%s` / `%z` / `%p` / `%o`
(`decisions:capture-task-directives-are-line-owned`). `docs/capture.md:1478-1509`
states this explicitly: item directives shape the whole item; task directives
configure the task their own physical line writes — but `%c` still uses the
*same edge rule* as the task directives, which is the first source of the
"why didn't it work here?" surprise.

One invocation shares one live read and one history read: every `%c` item sees
the same live value; every `%c<N>` item takes the first N values of one history
read at the largest requested count (`docs/capture.md:247`, `plan.rs:174-203`).
History waits up to 1.5 s for provider agreement, has stable JSON codes
(`clipboard_history_mismatch/short/not_text/unavailable`), a 5 s deadline, and
a 16 MiB cap. Content is classified per value: 1-line → inline child bullet;
2–10 flat lines → child bullets; 1–10 top-level `-/*/ +` list items → normalized
child bullets; absolute paths → attachments (`img/`/`vid/`/`file/`, 10 max,
50/95 MiB guards, `.gitignore` refusal); everything else structured → one
`file/clip-…md` snippet. Clipboard children render *after* authored children,
then the schedule log (`docs/capture.md:1278`). Indent follows the target
note's dominant tab-or-two-space rule. Target-run fanout (`@a+x @b+y <note> %c`,
`@a+x @b+y %c`) reads once and fans out byte-identically, including shared
snippet paths (`docs/capture.md:240-260,1598`).

### 1.2 Where `%c` works today

| Context | Status | Evidence |
|---|---|---|
| New task: `body %c @route`, `body %c3 %s2 @groceries`, any terminal order with `%s/%p/#type` | works | `grammar.rs:236-375`, `docs/capture.md:1513-1520` |
| New task on explicit ID: `Do thing %c @Dev:Foo-Bar`, `Called today %c @Cash+Goog-Exit` | works | `grammar.rs:611,702` |
| Pomodoro-routed task: `Pomodoro parent %c @dev:clip-id` | works | `tests/cli/capture/clip.rs:236` |
| Note-less `@route+id %c` / `%c @route+id` / `@route+id %c3` (also `#drawer` variant) — clipboard lines filed as notes directly under the task, no wrapper bullet | works (the one blessed multi-note exception) | `grammar.rs:888-940`, `docs/capture.md:clipboard-notes` |
| Target runs: `@a+x @b+y <note> %c` (shared content under the child note), `@a+x @b+y %c` (notes directly under each task) | works | `docs/capture.md:258-259`, `item.rs` fanout |
| `-c/--clip` forced injection when the item has no `%c` (`%c3 --clip` still reads 3) | works | `docs/capture.md:use -c` |
| `-n/--no-clip` dry-run reports `clip: {status:not_read}`; real capture refuses `clip_not_read` | works | same |
| Clipboard-shaped bullets under notebook `%n` bodies / `@nb` section bullets | works (clipboard children are notes like any other) | `notebook.rs:1720,1827` |

### 1.3 Where `%c` is refused today (the "limited contexts" complaint)

| Context | Error / code | Rationale in code |
|---|---|---|
| **Multi-note sub-bullet items** — the screenshot: note-less `@route+id` parent + authored first-level bullets, with `%c` anywhere (parent edge + bullets, or on one bullet like `- [ ] Fix issue %c`) | `multi_note_marker`: "`%c` decorates a single note…" | `item.rs:3983-4020`: item-wide single-note markers refused when `parent_body` empty + `sub_bullets` non-empty; `@cash+id %c` + `- a` explicitly refused (`grammar.rs:958`) |
| Same but with drawer: `@route+id#drawer` + bullets + `%c` | same `multi_note_marker` | `item.rs:4003-4020` |
| `%c` + `%s/%p` on a note-less `@route+id` (`@cash+id %c %s2`) | same | `grammar.rs:930-940` |
| Explicit toggle `@route+id! %c` | `explicit toggle` | `grammar.rs:953` |
| Pomodoro operators: link / adjust `+N/-N` / shift `++/--` / split `=/` / merge `=*` / close `x` / past `x=` / start `=` | "`…` cannot be combined with %c; capture … alone" | `item.rs:2136-2178` (`refuse_clip_on_incompatible_kind`) |
| Task complete `!note:id %c` | "task complete cannot be combined with %c" | same |
| Project-note `@route:id@` / `@route^id@` + `%c` | "project-note capture cannot be combined with %c" | same |
| Record notes/updates + `%c`/`--clip` | `record_marker_unsupported`: "record notes do not support task clipboard modifiers" | `plan.rs:283-302` |
| Template draft (`%t` anywhere) + `%c`/`--clip` | `template_clipboard`: "a template can't capture the clipboard: `%c` would repeat once per row" | `plan.rs:304-307`; completion disables `%c` with same copy (`directives.rs:256`) |
| `%l` listen + `%c` (also `%l`+%n) | `directive_not_applicable` | `item.rs:2802-2826` |
| Bare-URL reference items + `%c` (`--clip URL` keeps the task path instead) | stays a task / `directive_not_applicable` | `item.rs:2812-2840`, `docs/capture.md:saving-links` |
| Second `%c`, `%c0`, `%c01`, `%C`, `%clip` | `duplicate_capture_marker` / `unknown_directive` | `directive.rs`, `grammar.rs:421-435` |

Two observations matter for design:

1. **The refusal family is shared.** `%s` / `%p` refuse on multi-note items with
   the *identical* `decorates a single note` copy (only the verb changes:
   schedule / prioritize / clip). So the screenshot is not a `%c`-only quirk;
   it is the single-note-marker rule firing. Any `%c` fix that leaves
   `%s`/`%p` refusing in the same position preserves an inconsistency users
   will re-hit immediately.
2. **Completion over-promises.** `capture_complete/directives.rs:200-280`
   disables `%c` only for templates. In every other refused context (`%l`,
   pomodoro operators, records, project-notes, multi-note bullets) the `%`
   menu still offers `%c` as enabled and the failure arrives at submit/preview
   time. Mac Capture being a thin client (`decisions:mac-capture-is-a-thin-client`)
   can only render what `capture-complete` returns, so this is a bob-cli
   contract gap, not an app bug.

---

## 2. Why it is limited (and why those limits exist)

- **One-read / atomic-transaction model.** The whole draft is planned before
  anything is written; clipboard files staged then either all land or (on any
  item failure) nothing does, with staged files cleaned up
  (`docs/capture.md:898-901`). Item-wide `%c` keeps this tractable: one live
  value, one history slice, one classification, one reservation set
  (`ClipReservations` / `ClipSnapshot` in `plan.rs:438-439`). Per-bullet
  clipboard would multiply attachment/snippet reservations and failure modes
  (10-attachment cap × N bullets, 95 MiB refusal × N, snippet slug collisions).
- **Placement ambiguity on multi-note items.** `decisions:capture-bullets-mirror-the-task-block`
  says each first-level bullet under a note-less `@route+id` is its own note,
  in draft order. An item-wide `%c` has no single note to hang under — hence
  the refusal. The blessed exception (`@route+id %c` with *no* bullets and *no*
  body) works precisely because there is exactly one implicit note set: the
  clipboard itself.
- **Template fanout explosion.** `%t` expands one capture per row; `%c` would
  repeat "once per row" with identical ambient content pasted N times while
  the clipboard may have changed between preview and commit. Refusal is
  correct; no design should reopen it without a frozen-per-row semantic nobody
  asked for.
- **Pomodoro/record/listen/project-note semantics.** Each has its own
  single-purpose line grammar (close/start/link/adjust, record fields, `URL %l`
  intake job, project seal). Clipboard children have no defined nesting under
  a close row, a record cell, or an intake job, and `--clip URL` already chose
  the task path deliberately. These refusals are load-bearing, not gaps.
- **History volatility.** Counted `%c<N>` requires provider agreement within
  1.5 s and fails the whole capture on mismatch/short/non-text. Widening `%c`
  to more lines without changing this all-or-nothing rule widens the blast
  radius of a flaky clipboard manager.

In short: half the limits are *semantic* (no defined placement), half are
*reliability* (shared mutable ambient input + atomic writes). A design that
ignores either half will look general in the menu and fail in the vault.

---

## 3. Critique — is " `%c` everywhere" a good idea?

**Good instinct, too broad as stated.** The screenshot case is genuinely
broken-feeling: the user's mental model ("`%c` pastes here, where I typed it")
is reasonable, the menu offered `%c`, and the fix ("move the note to the parent
line") forces a rewrite of an otherwise fine draft. Fixing *that* is clearly
worth it.

But "many more contexts" without a scoping rule is the wrong requirement:

1. **Intuition cuts against item-wide `%c`.** Users type `%c` at a line edge
   and expect it to affect *that line's note* — exactly how `%s` / `%p` read
   after `decisions:capture-task-directives-are-line-owned`. Keeping `%c`
   item-wide while letting it *appear* on any line guarantees more screenshot
   moments, not fewer. Either `%c` becomes line-scoped too, or its allowed
   positions must stay narrow and the menu must stop offering it elsewhere.
2. **Reliability gets worse before it gets better.** Every new allowed position
   is a new way for one flaky history read, one 95 MiB image, or one
   `.gitignore`'d `img/` to fail an entire draft. The current all-or-nothing
   rule is the right default for a capture tool, but it means each expansion
   must be paired with unchanged atomicity + a preview that shows *where* each
   value will land.
3. **Beauty lives in the menu and the error, not the grammar table.**
   Per `decisions:mac-capture-is-a-thin-client`, Mac Capture never decides
   syntax. A `%c` that parses in 12 places but completes wrongly in 6 of them,
   or refuses with `decorates a single note` (which describes the implementor's
   model, not the user's draft), fails the "beautiful" bar even if the grammar
   is general. The cheapest beauty win is not a new position at all: make
   `capture-complete` disable `%c` with a one-line why everywhere `capture`
   will refuse it, mirroring the existing template row.

**Adjustments to the requirement (proposed, flagged as changes):**

- [A1] **Narrow "everywhere" to "every note-writing position".** Explicitly
  *out of scope*: pomodoro operators, task-complete `!`, project-note seals,
  record notes, `%t` templates, `%l` listen jobs, bare-URL refs. These have no
  note to clip into; pasting there is a category error. Keep their refusals
  (with better menu gating — see recommendation).
- [A2] **Treat `%s` / `%p` consistency as part of this feature, or defer the
  whole thing.** Shipping line-scoped `%c` while `%s`/`%p` still refuse on the
  same bullets trades one confusing refusal for another. Either scope all
  three to the owning line together, or keep all three item-wide and fix only
  menu gating + error copy.
- [A3] **No new spelling.** Do not add `%c>` / `%c>>` / `%cc` placement
  operators or a `clip:` field. The edge rule plus "the note on this line"
  already names the placement; new sigils fail the
  `decisions:capture-sigils-say-where-what-how` economy (`@` where, `#`
  what-place, `%` how).

---

## 4. Design space considered

### Option 0 — Status quo + better gating and copy (baseline)

Keep item-wide single `%c`; add `probe_refusal`-style disabled rows for `%c`
in every refused context (pomodoro kinds, `!`, project-note, record, `%l`,
multi-note bullets) and rewrite `multi_note_marker` copy to name the actual
draft shape ("this item files one note per bullet, so `%c` has nowhere to go;
put the note and `%c` on the `@…` line, or file the clipboard alone with
`@… %c`"). Zero grammar risk; fixes the "menu said yes, capture said no"
beauty bug. Leaves the screenshot draft still refused — so it answers
reliability/beauty but not the intuition ask.

### Option 1 — Position-flexible, still item-wide (minimal grammar change)

`%c` may sit on the parent edge *or* on exactly one child bullet edge, but
still means "clipboard children of this item's single note". Multi-note items
with authored bullets stay refused *unless* the item has exactly one note
bullet (one first-level bullet, or one req `- [ ]` bullet) carrying the `%c`.
`@bob+gap-time` + `- [ ] Fix issue %c` would then parse: one note, one `%c`,
unambiguous placement (clipboard nests under that req/note). Two bullets with
`%c`, or `%c` on two lines, stays `duplicate_capture_marker`. History/fanout/
atomicity code paths are unchanged (still one read, one plan, one reservation
set); only the resolver learns "the note is the `%c` line when the parent body
is empty".

*Pros:* smallest diff; screenshot fixed; no new multiplicity semantics.
*Cons:* still refuses the natural next draft (`- Fix a %c` + `- Fix b %c`);
users will immediately ask for two. Keeps the item-vs-line mental-model split
with `%s`/`%p`.

### Option 2 — Line-scoped `%c` (each `%c` clips into its own line's note)

`%c` joins the line-owned family: it may appear on the parent line and/or on
any note/req/drawer-section child bullet that owns a task note, each occurrence
expanding the *shared single live/history read* beneath that line's note.
`@bob+gap-time` + `- [ ] Fix issue %c` + `- [ ] Other` pastes under "Fix issue"
only. `@route+id %c` (note-less, bullet-less) keeps its current meaning.
Multiple `%c` lines in one item share the same values (duplicated fanout, like
target runs today) — no splitting of `%c3` across lines, no per-line counts.

*Pros:* matches the typed position ("paste here"); generalizes the already
shipped target-run fanout (`@a+x @b+y <note> %c`) from runs to bullets;
`%s`/`%p` precedent exists.
*Cons:* medium planner work (per-line clip plans, per-line indent, per-line
attachment caps, duplicate-snippet sharing across lines); must decide
duplicates (recommend: allow repeats, same content — refusal would re-create
the screenshot for two-bullet drafts); preview/JSON must show per-line
placement or reliability suffers.

### Option 3 — Full generality (`%c` on closes, records, templates, listen)

Rejected. No defined nesting, breaks atomicity, contradicts explicit prior
decisions, and multiplies history-flake blast radius. Recorded here only so a
future "why not `x %c`?" has an answer.

---

## 5. Recommended solution

**Ship Option 1 now, design Option 2 as the named follow-up, and ship the
Option 0 gating/copy fixes with either.**

Concretely, in priority order:

1. **Menu honesty + error beauty (both options, do first).**
   - `capture_complete/directives.rs`: disabled `%c` rows everywhere `capture`
     will refuse (pomodoro kinds, `!`, project-note, record, `%l`, template —
     template already done — and multi-note-bullet positions with >1 note).
     Each names the reason in one line; shell completion omits unavailable
     rows (already the contract in `capture-syntax.md:1549`).
   - Rewrite `multi_note_marker` copy: name the draft ("this item files one
     note per bullet"), name the two valid rewrites (`@… note %c` on the
     parent line; `@… %c` alone for clipboard-as-notes), and offer the
     `DiagnosticRewrite` Mac Capture already uses for retired markers.
     Keep the `multi_note_marker` code so existing tests/analyti
...[truncated 3881 chars]