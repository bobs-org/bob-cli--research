# Later requirements wear the note-stamp lead

> **Research query:** How should Bob implement `^task-req-create-times` from
> `~/bob/bob.md` — add a creation timestamp to a task requirement when it
> differs from the parent task’s creation time, render the appropriate
> `+<create_datetime>` text next to the req, following the note-bullet
> precedent — so the feature is intuitive, reliable, and beautiful? Critique
> the plan, call out justified requirement changes, and end with a
> recommended solution.

**Researcher:** `grk` (independent swarm report). Vault task
`^task-req-create-times` on `bob.md`, created 2026-12-15T12:27, Next. Attached
video `vid/20261215_122426.mp4`. bob-cli capture grammar **49**. Peer reports
were not consulted.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config
(DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Storage | 840.797 × 740 px | 77.6% |
| Stamp gate | 691.183 × 944 px | 94.4% |

## Bottom line

**Build this. Close a writer gap. Do not give requirements their own Tasks
fields.**

The task is the right product. A requirement added later is the same kind of
fact as a note added later: the owner’s `+ 12:27` no longer says when *this
line* arrived. Bob already has the grammar, the gate, the display, and the
promotion/carry strip for that fact. Capture simply refuses to write it on a
req (`docs/capture.md`: “Requirements and their authored children are never
stamped; the notes are”), and the editor’s leave-insert stamp runs only when
`scaffold.kind === "note"`.

Store the existing italic lead on the req body,
`*YYYY-MM-DD HH:MM* — title`. Show it with the existing stamp shorthand
(`12:24 — foobar`). Gate it with `stamp_task_note_text` against the **owner
task’s** `created_at`. Leave same-draft and same-birth-minute reqs plain.
Do not write `[created::]` or `[created_at::]` on a req.

The attached video is the brief. On `sase.md`, a later note already reads
`12:24 — foobar`. The later diamond req `foobar` sits above it with no
when. That is the hole.

## Critique of the plan

**This is a good idea.** A later requirement without a minute is a silent
lie: the block looks contemporaneous with the owner. The note-stamp
precedent is already the house style for “this child arrived after the
parent was born” (`decisions:task-lines-carry-birth-and-close-minutes`,
`docs/capture.md#task-note-stamps`). Reliability is unusually high because
most of the machinery already treats a stamped checkbox line as valid:

- Date-mark vector **ST7** already shortens `_2026-10-07 16:39_ — x` on a
  `- [ ]` line to `16:39` (`docs/date-marks.md`). `dateMarkContentStart`
  skips a one-character checkbox; `stampLeadParse` then reads the italic
  lead.
- Task Split **SP59** already carries “a stamped requirement” with a clean
  title (`docs/task-split.md`).
- Capture already documents that a stamped requirement which becomes a
  task through project or book promotion loses the stamp from its title
  (`docs/capture.md#task-note-stamps`).
- `strip_note_stamp` already feeds carry, split, and promotion.
- Ctrl+] is a checkbox rewrite. A stamped note that becomes a req already
  keeps the lead; ST7 already draws it. That path works today, hidden.

The raw write-up is weaker than the idea in three places.

1. **`+<create_datetime>` as a plus glyph.** Task *created* marks are the
   plus (`+ 19:15`, `+ Aug 31`) from `[created::]` plus optional
   `[created_at::]` (`docs/date-marks.md`, `docs/task-instants.md`). The
   attached video and the sentence “We already do something similar to this
   for note bullets” point at the **stamp shorthand**, not the plus. A plus
   on a req would reuse Tasks identity on a line that is forbidden to be a
   task (`decisions:task-reqs-are-met-with-their-task`: a req never has
   `[created::]`). The diamond already occupies the marker slot. Notes wear
   the time as a quiet lead in the text; reqs should too.
2. **“Parent task’s creation time” read as the structural parent.** A
   nested req’s structural parent can be another req. Nested notes already
   read the **owner task’s** `created_at`, never a parent note
   (`docs/capture.md#a-note-in-its-tasks-birth-minute`). Reqs must use the
   same owner. A parent req has no minute companion
   (`docs/task-instants.md` “Never on”).
3. **Capture-only, or display-only.** The pin test
   `capture_keeps_requirement_blocks_plain_and_stamps_the_following_note`
   is the capture hole. The editor hole is equal: `- [` plus Space expands
   to `- [ ] `, rehomes into the reqs zone, and never stamps on leave-insert.
   A display-only overlay with no stored bytes cannot survive reload
   honestly; mtime and git invent minutes, which
   `decisions:task-lines-carry-birth-and-close-minutes` already rejected
   for notes.

I would not make reqs mini-tasks. I would not invent a `[req_created::]`
field. I would not backfill. I would not expand this task to stamp
direct-typed notes (the first unstamped `foobar` in the video, and the
blocked sibling “Start adding create date to any captured note!”). I would
not stamp on Ctrl+]: that gesture is a role toggle, not a birth.

## Justified requirement adjustments

Call these out as changes to the task text, not silent scope.

| # | Adjustment | Why it is justified |
| --- | --- | --- |
| A1 | **Store the note-stamp lead on the req body**, `*YYYY-MM-DD HH:MM* — title`. Do not write `[created::]` or `[created_at::]` on a req. | `research:202611/task_reqs_design/task_reqs_design.md` ruled “checkbox bytes, never a stored `##` and never a new inline field.” `decisions:task-reqs-are-met-with-their-task` reopens when “reqs need their own fields.” An italic lead is the existing note grammar, not a new field. Promotion, split, and ST7 already know it. |
| A2 | **Compare against the owner task’s `created_at`**, never a parent req. | Nested notes already do this. A parent req has no companion (`docs/task-instants.md` “Companions belong to `#task` lines only”). |
| A3 | **Reuse the note birth-minute gate and the written-with-its-task exemption.** Same draft as the owner, or a write in the owner’s recorded minute, stays plain. A missing or invalid `created_at` stamps, as notes do. | `docs/capture.md#a-note-in-its-tasks-birth-minute` rules 1–4. The owner’s `+ HH:MM` already says when. A one-minute grace was rejected for notes; do not invent one for reqs. |
| A4 | **No backfill.** Existing unstamped reqs stay as written. | Same as notes and log stamps. Vault scan this pass: no live indented checkbox already carries an italic stamp or a `created` companion, so there is nothing to migrate. |
| A5 | **Every creating writer stamps**, not capture alone: existing-task capture `insert_reqs`, new-task req *roots* (then A3 may leave them plain), plugin `- [` leave-insert, Mac via bob. Merge, carry, split, promotion, tidy, drop, and restore are not creating writes. | `decisions:mac-capture-is-a-thin-client`: Mac never writes the vault itself. `decisions:capture-bullets-mirror-the-task-block`: a `- [ ]` under a task is a req. The editor’s `- [` assist is how Bryan types reqs in the vault. |
| A6 | **Nested reqs in the same authored block stay unstamped**, matching nested notes. A later nested req added in its own gesture is a creating write of that root and stamps. | Capture table: “Bullets nested under a note — No; they belong to that note.” “Requirements and any bullets written under them in the same gesture — No” stays true for the children; it becomes false for the inserted req *root*. |
| A7 | **Display is the stamp shorthand, not the Tasks plus glyph.** Read `+<create_datetime>` as informal “add the create datetime.” Confirm with Bryan only if he wants a plus overlay later. | The video’s note is `12:24 — foobar`, not `+ 12:24`. Date-marks already say “there is no icon: the row already has a marker, and position says what the label is.” The req’s marker is the diamond. |
| A8 | **Stamp on leave-insert of a req born through `- [` typing assist** (after the title is typed), using the same gate. Expansion at Space must not stamp: the body is still empty, and `stamp_note_text` refuses a blank body. | Notes get Ctrl+Shift+O leave-insert. Reqs get `- [` then Space, then a title. `flushOpenLineScaffold` today stamps only `kind === "note"`. |
| A9 | **Ctrl+] does not stamp.** Keep existing bytes. A stamped note becomes a stamped req; a plain note becomes a plain req. | `toggle_note_req` is a role rewrite. Stamping on toggle would make the round-trip noisy and would stamp a same-draft note that was correctly left plain. |
| A10 | **Write a new decision record.** Do not edit `decisions:task-reqs-are-met-with-their-task` in place. | Decisions are immutable once accepted. The new record: a later req wears the note-stamp lead; it still never has `[created::]`, a lane, or stats. Cite the old record. |

## What the task actually asks

Live bytes on `bob.md` (Next, `^task-req-create-times`):

- Title: “Start adding creation timestamp to task reqs when it differs from
  the parent task’s creation time!”
- “The approprate `+<create_datetime>` text should be rendered next to the
  task req.” (typo in the vault)
- “We already do something similar to this for note bullets.”
- Embedded video `![[vid/20261215_122426.mp4|400]]`

That is a *writer-plus-display* task on top of a finished stamp system, not
a request to invent req metadata.

## Video evidence

`vid/20261215_122426.mp4` (~17 s) is the note-stamp precedent, captured on
the same minute as the task (12:24). On `sase.md` under **Next & In
Progress**, a later diamond req reads `foobar` with no when. Under
**Notes**, a later note reads `12:24 — foobar` in the stamp shorthand
(upright, muted, tabular). The work log under the same task already uses
the italic lead. The first typed `foobar` in the clip is a direct-typed
note without Ctrl+Shift+O; it stays unstamped. That last gap is the blocked
sibling task about captured notes, not this one.

![A later note already shows 12:24 — foobar; the later requirement above it does not](task_req_create_times__grk_assets/note_stamp_precedent.jpg)

**Caption.** The product is already on the page for notes. The requirement
row is the missing twin: same “added later” fact, still no minute.

## What exists today

Verified this pass against bob-cli grammar 49, bob-plugins twins, and the
202611 req design.

**A req is still not a task.** `docs/task-requirements.md` and
`glossary:task-requirement`: checkbox, no `#task`, owner is the nearest
`#task`, met/moot derived. A req **never has** `#task`, `[created::]`, a
lane, freshness, priority, a schedule, deps, Task Links, walk rows,
Ready-cap, Today, or stats. It **may have** child notes, child reqs, a
trailing `^anchor`, and a Cancel Log when dropped. Display: one diamond in
the owner’s ink, identity by shape, state by fill (`data-bob-req`).

**Note stamps are the child-minute grammar.** Human form
`*YYYY-MM-DD HH:MM* — body`; agent form `*STAMP · 🤖 NAME* — body`.
`stamp_task_note_text` in `src/native/note_stamp.rs` applies the
birth-minute gate after callers apply the written-with-its-task exemption.
Plugin twin: `stampTaskNoteText`. Obsidian shortens through
`136-stamp-marks.js`. **Today shows the time. Any other day shows the
day.** Tooltip has no “Created” verb, because a backdate is not when the
note was written.

**ST7 already paints a stamped checkbox.** Eligibility is “italic span at
the very start of a list item,” and `dateMarkContentStart` skips `[c]`.
The renderer does not care that the line is a req. Shipping storage is
enough for Live Preview and Reading view.

**Capture currently forbids the write.**
`capture_keeps_requirement_blocks_plain_and_stamps_the_following_note`
asserts `\t- [ ] Need a review\n` and nested `- Include edge cases` stay
plain, while the following note is stamped. `insert_reqs` copies authored
blocks byte-for-byte. `stamp_note_block` stamps only stampable note text
(rows that strip to a `- ` body and are not gmail wires).

**Editor currently forbids the write for reqs.**
`flushOpenLineScaffold` / `planOpenLineNoteStamp` run only when
`scaffold.kind === "note"`. `- [` typing assist expands, absorbs `]` and
space, atomically Backspaces, and rehomes a direct child into the reqs
zone (`cyclerReqTypingRehomePlan` → `taskReqToggle`). It never stamps.

**Downstream already expects stamped reqs.** Split SP59, promotion copy in
`docs/capture.md`, `strip_note_stamp` on carry. The 202611 storage ruling
was checkbox bytes and no new inline field — not “the body must be a bare
title.”

**Instants stay `#task`-only.** A `[created_at::]` on a req is invalid on
a non-task line, repair-flagged, and never a minute. Tasks
`globalFilter` is `#task`, so a req with `[created::]` still would not
enter Tasks queries; it would still *look* like a task and would reopen
the governing decision.

## Storage: three options

**Reader question:** How should a later requirement remember when it was
added?

![Three storage options; the note-stamp lead is the only path that reuses the existing gate and does not reopen req identity](task_req_create_times__grk_assets/storage.png)

**Caption.** Remember a later requirement as a note-stamp lead. Tasks
`created` fields reopen “never has `[created::]`” and make a req look like
a task. A display-only overlay cannot persist a minute honestly.
Rendered 840.797 × 740 px, fit 77.6%, Mermaid CLI 12.0.0, PDF-mirroring
config. Stored bytes are italic markdown `*YYYY-MM-DD HH:MM* — title`
(the figure’s asterisks render as emphasis).

| Option | Bytes | Display today | Verdict |
| --- | --- | --- | --- |
| **Note-stamp lead** | `- [ ] *2026-12-15 12:24* — foobar` | ST7 → `12:24 — foobar` | **Recommended.** Reuses gate, shorthand, strip, JSON split. |
| **Tasks created fields** | `- [ ] foobar [created_at:: …] [created::…]` | Plus glyph `+ 12:24` | **Rejected.** Reopens `decisions:task-reqs-are-met-with-their-task`. Companions are `#task`-only. Plus competes with the diamond. |
| **Display-only overlay** | unchanged | invented `+ 12:24` | **Rejected.** mtime/git/frontmatter are not birth minutes. Nothing survives a reload honestly. |

A hybrid “store italic, paint a trailing plus” is worse than either parent:
caret reveal unfolds a lead at the **start** of the line while the widget
sits at the **end**. Date-marks already teach that position says what the
label is. Do not split them.

## When a new requirement gets a stamp

**Reader question:** When does a new requirement get a create stamp?

![A creating write stays plain when it is written with the owner, in the owner birth minute, or nested in the same authored block; only an inserted req root added later is stamped](task_req_create_times__grk_assets/gate.png)

**Caption.** Same-draft reqs, same-birth-minute reqs, and nested children
of this insert stay plain — the owner’s `+ HH:MM` already says when.
Any other creating write of a req root gets the note-stamp lead.
Rendered 691.183 × 944 px, fit 94.4%, Mermaid CLI 12.0.0, PDF-mirroring
config. The figure’s “O scaffold” is the note analog; for reqs the first
exemption is “same draft that creates the owner,” including new-task req
bullets.

Worked examples, owner born `2026-12-15T12:27`:

| Gesture | Written |
| --- | --- |
| New task with req bullets in the same capture draft | `- [ ] Handles CRLF` (plain) |
| Existing-task capture `@work+parent` then `- [ ] Need a review` at 12:40 | `- [ ] *2026-12-15 12:40* — Need a review` |
| Same insert, nested `- [ ] Windows files` | nested req stays plain (belongs to that insert) |
| Same insert, following note `- context` | note still stamps (today’s rule) |
| Existing-task capture in the owner’s birth minute 12:27 | req stays plain |
| Legacy owner with no valid `created_at` | req stamps |
| `- [` Space, type `foobar`, leave insert at 12:24 | `- [ ] *2026-12-15 12:24* — foobar` |
| Ctrl+] on a stamped note | req keeps the lead |
| Ctrl+] on a plain note | req stays plain |
| Agent later adds a req | signed lead `*STAMP · 🤖 NAME* — title` |

## Display and beauty

Intuitive means one “added later” language for every child that is not a
task. Notes already speak it. Logs already speak it. Reqs should join
that family, not the task-created family.

- **Marker slot:** diamond. Never a plus, never a dot
  (`decisions:task-block-anatomy`: only notes wear the dot).
- **When:** stamp shorthand in the text, 0.88em, muted, tabular, faint
  dash, no icon (`docs/date-marks.md` Stamps).
- **Today:** `12:24 — foobar`. Other day: `Dec 8 — foobar`. Hover: `Mon,
  Dec 15 at 12:24 · today` (no “Created” verb).
- **Caret:** shorthand stays while typing the title; cursor on the stamp
  reveals `*2026-12-15 12:24*`. Copy is the full datetime.
- **Plugins off / GitHub / mobile:** italic markdown, same as notes. That
  is the accepted cost of the stamp grammar.
- **Mac Capture preview:** italic markdown without Obsidian shorthand.
  Acceptable under `decisions:mac-capture-is-a-thin-client`. Do not port
  stamp folding into Swift.

Beautiful here is quiet sameness, not a new glyph. A plus on a diamond
would shout “this req is a little task.” A stamp on a diamond says “this
child arrived later,” which is the truth.

## Writers, JSON, and docs

**Shared helper.** Wrap `stamp_task_note_text` so it sees the body after
the checkbox and optional trailing space. Callers pass the owner’s
`task_birth_minute`. Nested lines in the same block are not passed in.

**Capture.** Stamp each inserted req *root* after the written-with-task
and birth-minute gates. Invert
`capture_keeps_requirement_blocks_plain_and_stamps_the_following_note` for
the later-added root; keep nested children and same-draft new-task reqs
plain. Add vectors next to NS18–NS36.

**JSON.** Follow the note split already in `docs/capture.md`: `text` /
`sub_bullets` stay the typed text; `task_line` / `task_blocks` / the
written vault bytes carry the stamp. A dry run shows what a commit at
that minute writes. This is a capture *write-contract* change to the
sentence “Requirements and their authored children are never stamped.”
It is not a new parse span. Do **not** bump the capture grammar letter
unless `capture-parse` spans change. Mark a JSON `!` only if a published
schema promised that req `task_blocks` equal authored text; the honest
parallel is notes, which already split those fields. `cli_rules.md`: no
new `bob capture` subcommand.

**Plugin.** Leave-insert on a req line born through `- [` (and the rehome
write) once the body is nonblank. Reuse `stampTaskNoteText` and the
owner’s `taskInstants`. Do not stamp paste, templates, or programmatic
edits (the typing assist already ignores those). Twin the new vectors.

**Mac.** No Swift grammar. bob writes the stamp; the app renders the
preview bob returns.

**Docs route** (`docs.md`): behavior contracts in `docs/capture.md`
(task-note stamps + requirement bullets), `docs/task-requirements.md`
(body may carry a stamp; still never `[created::]`),
`docs/date-marks.md` (ST7 already covers the checkbox case; add a req
example), `docs/task-instants.md` untouched on “Never on.” Glossary
Task Requirement: a later req may lead with the note stamp. New
decision record. Guides only if a how-to step becomes wrong.

**Not a grammar `!` for the daily train** unless parse/complete JSON
grows a new span kind. The write image of `task_blocks` changing is the
same class as note stamps.

## Recommended solution

One paragraph, then the landing list.

Reuse the note-stamp lead, gate, shorthand, JSON split, and
promotion/carry strip. A creating write of a requirement **root** that is
not written with its owner and not in the owner’s recorded birth minute
stores `*YYYY-MM-DD HH:MM* — title` after the checkbox. Nested children
of that write stay plain. Ctrl+] keeps bytes. Nothing is backfilled.
Display is ST7, already shipping. Identity stays the diamond. Do not
give reqs `[created::]`.

Land in this order:

1. **Shared stamp helper** over checkbox bodies, Rust + JS twin, vectors
   for same-draft / birth-minute / missing `created_at` / nested child /
   signed agent / existing canonical lead / date-colon backdate.
2. **Capture `insert_reqs` and new-task req roots** through that helper.
   Invert the plain-req pin for later-added roots. Keep
   `sub_bullets` authored and `task_blocks` stamped.
3. **Plugin leave-insert** for `- [` born reqs, after the title exists.
4. **Docs + glossary + new decision**, citing
   `decisions:task-reqs-are-met-with-their-task`,
   `decisions:task-lines-carry-birth-and-close-minutes`,
   `decisions:task-block-anatomy`,
   `decisions:capture-bullets-mirror-the-task-block`,
   `decisions:mac-capture-is-a-thin-client`.
5. **Mac inherits** through bob. No Swift work in v1.

Confirm A7 with Bryan only if he insists the plus glyph is load-bearing.
If he does, still **store** the italic lead (A1); a trailing plus is a
later overlay, not `[created::]`. v1 should not build that overlay.

## What not to do

- Do not put `[created::]` / `[created_at::]` on a req.
- Do not edit the immutable reqs decision in place.
- Do not backfill from git, mtime, or Work Log.
- Do not stamp nested same-block children.
- Do not stamp Ctrl+], merge, carry, split, promotion, or tidy.
- Do not expand this task to stamp direct-typed notes.
- Do not add a req-created renderer, a plus in the marker slot, or a
  `[req_created::]` key.
- Do not teach Mac Capture to fold stamps.

## Sources

- Vault task `~/bob/bob.md` `^task-req-create-times`; video
  `~/bob/vid/20261215_122426.mp4`; live gap on `~/bob/sase.md`.
- `docs/task-requirements.md`, `docs/capture.md` §requirement-bullets and
  §task-note-stamps, `docs/date-marks.md` Stamps (ST7),
  `docs/task-instants.md` Validity and Never on, `docs/task-split.md` SP59,
  `docs/task-anatomy.md`.
- `src/native/note_stamp.rs`, `src/native/capture/sub_bullet.rs`,
  `src/native/task_block_layout/writers.rs` (`insert_reqs`,
  `toggle_note_req`),
  `src/native/capture/tests/clip_sites.rs`
  `capture_keeps_requirement_blocks_plain_and_stamps_the_following_note`.
- bob-plugins: `136-stamp-marks.js`, `136-date-marks.js`
  `dateMarkContentStart`, `141-plugin-open-line.js` /
  `199b-open-line-plan.js` (`kind === "note"`), `199a-req-typing.js`.
- Decisions: `task-reqs-are-met-with-their-task`,
  `task-lines-carry-birth-and-close-minutes`, `task-block-anatomy`,
  `capture-bullets-mirror-the-task-block`, `mac-capture-is-a-thin-client`,
  `task-log-entries-are-stamped-at-write`.
- Glossary: Task Requirement, Note Bullet, Capture, Task Drawer.
- Prior research: `research:202611/task_reqs_design/task_reqs_design.md`
  (storage: checkbox bytes, never a new inline field).
- `sase/memory/docs.md`, `sase/memory/cli_rules.md`.
