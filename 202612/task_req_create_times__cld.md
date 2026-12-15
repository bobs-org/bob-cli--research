# Requirement birth minutes: when a criterion joined its task

**Researcher:** cld (one of five independent swarm reports)
**Subject:** `~/bob/bob.md#^task-req-create-times`: *"Start adding creation timestamp
to task reqs when it differs from the parent task's creation time!"* Two sub-notes
come with it: *"The appropriate `+<create_datetime>` text should be rendered next to the
task req"* and *"We already do something similar to this for note bullets."* A screen
recording is attached (`vid/20261215_122426.mp4`).
**Date:** 2026-12-15

---

## TL;DR

- **Build it, but don't copy the note stamp.** Notes are a timeline, so their time
  leads (`12:24 — text`). Reqs are a checklist, so their time should trail as the same
  `+` mark the task line wears (`◇ foobar  + 12:24`). Bryan's own `+<create_datetime>`
  already points this way.
- **Storage.** Store one trailing `[created_at:: YYYY-MM-DDTHH:MM]` field on the req
  line, left of any `^anchor`. Use the same key and strict minute grammar as the task
  companion, with no `[created::]` partner (a req is not a Tasks task). This reverses
  an explicit earlier rule (*"Requirements… gain neither key"*), so it needs a new
  decision record.
- **Write rule ("only when it's news").** A req gets the field only when three things
  hold. It was not written in the same gesture as its parent. Its owner task is not
  recurring. Its minute differs from the nearest ancestor that already records one (a
  parent req's field, otherwise the owner's `created_at`). If no ancestor records a
  minute (a legacy task), it gets the field. The timing comparison is strict to the
  minute, as for notes.
- **Display rule (adjustment).** A req's mark appears only when its label differs from
  its reference's label. Today `◇ foobar + 12:24` sits under a task marked `+ 12:12`.
  Tomorrow both would read `+ yesterday`, so the req's mark goes quiet. On the day it
  was added, the mark shows; later, it shows only when it adds information.
- **Evidence.** Vault git history covers 178 of the 215 live reqs. 48% were born in
  the same commit as their task. 33% were added more than 30 minutes later, and 40% of
  owners with a matched req (39 of 98) gained one that late. Scope growth is common
  and invisible today. Only about 8% of reqs fall in the noisy 1–30 minute window.
- **Rollout order matters.** Ship the renderer before any writer. Otherwise new req
  fields show as orange repair pills, because the current date-mark repair flag treats
  any stray `created_at` pill as broken.

---

## 1. What was asked, and what the video shows

The video (17 s, keystrokes `foobar ⌃[ ⌃⇧K ⌃⇧O foobar ⌃[`) shows the
`^coders-must-commit-or-var` task in `sase.md`, which reads `+ 12:12` (born 12:12
today):

1. A new req is typed, `◇ foobar`, and Esc leaves it exactly as typed, with no time.
2. A note is then opened in the task's **Notes** drawer and typed as `foobar`. Esc
   stamps it, and it renders as `12:24 — foobar`.

The asymmetry is the bug. A note added later says when it was added; a req added
later does not, so it reads as if it had always been part of the task's definition.

## 2. What exists today (verified in code and docs)

| Piece | Where | Relevance |
| --- | --- | --- |
| Task birth minute `[created_at::]`, rendered `+ 19:15` today and `+ Dec 8` later | `docs/task-instants.md`, `docs/date-marks.md#minutes`, `src/native/task_instants.rs` | The mark and grammar we want to reuse |
| **"Never on" rule**: *"Companions belong to `#task` lines only. They never go on requirements…"* | `docs/task-instants.md` §Never on; the earlier birth-minute swarm's final report: *"Requirements, drawers, managed rows, and logs gain neither key"* | Must be explicitly superseded |
| Req contract: *"A req never has `#task`, `[created::]`, a lane, …"*; it may have child notes, child reqs, `^anchor`, a Cancel Log | `docs/task-requirements.md` §1; `decisions:task-reqs-are-met-with-their-task` (reopens when *"reqs need their own fields"*) | This feature is that reopen trigger. `created_at` is not `created`, but it is a req field |
| Note stamp gate: no lead when a plain note lands in the owner's exact `created_at` minute; strict minute, no grace | `src/native/note_stamp.rs` (`task_birth_minute`, `in_birth_minute`, `stamp_task_note_text`); `docs/capture.md#a-note-in-its-tasks-birth-minute`; NS18–NS36 vectors | Reuse the comparison as is |
| Capture's existing-task req writes go through `insert_reqs` | `src/native/capture/sub_bullet.rs` `plan_insert_reqs_capture` → `src/native/task_block_layout/writers.rs:776` | One choke point for capture-born reqs |
| Obsidian `o`/`O` scaffolds: `note`, `req`, `task`. On Esc/blur/leaf change, `flushOpenLineScaffold` stamps a **note** scaffold (every eligible line between the captured prefix and suffix, at the flush minute). A **req** scaffold falls through and nothing happens | `bob-plugins: plugins/task-status-cycler/src/141-plugin-open-line.js` (`armOpenLineScaffold`, `flushOpenLineScaffold`), `199b-open-line-plan.js` (`openLineHeadlineReqPlan`, `planOpenLineNoteStamp`) | The exact hook for the Obsidian writer |
| Task Split title cleaning already strips *"every agent link and bracketed inline field"* plus a stamp lead | `src/native/task_split/plan.rs` `clean_split_title` (≈ line 1497) | Carry and promotion won't leak the field into a new task's title (the JS twin needs checking) |
| Ctrl+] `toggle_note_req` keeps line bytes | `writers.rs:397`; `docs/task-requirements.md` §3.3 | A stamped note toggled to a req keeps a *lead* stamp today, which matters for consistency |
| Mac Capture never renders `created_at`; it strips inline fields from agenda text | `bob-mac-capture: Sources/CaptureCore/CaptureAgendaInlineText.swift`, `CaptureTogglePresentation.swift` | v1 Mac shows nothing. That is quiet, not wrong |
| Repair flag: *"any leftover `created_at` Dataview pill in Live Preview"* is flagged | `docs/date-marks.md#repair-flag` | A req field would render orange until the renderer learns about reqs |

## 3. Evidence from the vault

**Inventory (live vault, 2026-12-15).** 215 reqs under 111 owner tasks. 207 are depth
1 and 8 are depth 2. 57% of owners (63 of 111) have a single req. **Zero reqs carry a stamp of
any kind** (no lead stamps, and only one req has an inline field at all). No vault
Dataview query references `created_at`.

**When were existing reqs added?** The vault is git-synced roughly every minute, so I
replayed every added line since 2026-10-25 (`git log -p --unified=0`). I matched each
current req's exact text to the first commit that added it, and each owner's title
(with fields stripped) to the first commit that added the task line.

| Req added after its task's birth | Reqs | Share |
| --- | ---: | ---: |
| ≤ 1 min (same commit; "born with the task") | 86 | 48% |
| 1–5 min | 9 | 5% |
| 5–30 min | 6 | 3% |
| 30 min – 1 day | 29 | 16% |
| 1–7 days | 19 | 11% |
| > 7 days | 11 | 6% |
| text predates the task line (retitled task, moved text) | 18 | 10% |
| **matched** | **178 of 215** | |

- Of the 74 reqs added more than a minute late, **34 came the same local day and 40 on
  a later day**.
- Of 98 matched owners, **39 (40%) gained at least one req more than 30 minutes after
  birth**. 56 had every req within 5 minutes.
- Caveats: commit batching makes "≤ 1 min" generous. Exact-text matching dates an
  edited req by its last edit. The window starts 2026-10-25.

**What this tells the design:**

1. The feature has real signal. A third of criteria are later additions, which is
   scope growth Bryan cannot see today.
2. A strict-minute gate is cheap in noise. Only about 8% of reqs sit in the ambiguous
   1–30 minute "still writing the task" window. That matches the no-grace decision for
   notes (`decisions:task-lines-carry-birth-and-close-minutes`).
3. Day-level redundancy is the bigger noise source. On later days, 34 of 74 stamped
   reqs would read `+ Dec 15` beside a task that also reads `+ Dec 15`. This drives
   the display adjustment in §5.4.

## 4. Is this a good idea?

**Yes, with three conditions.**

*For:*

- It closes a real asymmetry. Every authored child kind except reqs can already say
  when it arrived: notes have stamps, logs have stamps, subtasks have `created_at`.
- A req is a *commitment*: the task is not done until every req is met. "When was this
  added?" matters more for commitments than for notes. It is what makes scope creep
  visible, and it matters at the close card when you audit pending reqs.
- It is quiet by construction. Half of all reqs are born with their task and never get
  a field.

*Against, and how to contain it:*

| Risk | Containment |
| --- | --- |
| **Identity creep.** Reqs gain a field today, and tomorrow someone asks for `closed_at`, a schedule, or a lane. That is the slope `decisions:task-reqs-are-met-with-their-task` guards against. | The new decision record states narrowly that the *only* field a req carries is its birth minute. Met and moot stay derived. Any other field still means "carry it into a task". |
| **Absence starts to mean something.** After rollout, "no field" reads as "born with its parent". For legacy reqs it means "unknown". Task Merge moves reqs to a new owner with different semantics. | No surface ever *claims* anything from absence. The renderer shows nothing and the tooltip says nothing, so absence is never false. No backfill. |
| **Bytes.** About 33 more source characters on each later req, plus a Dataview pill with plugins off or on GitHub. | The task line has paid the same cost since the earlier epic. Only about 40–50% of reqs get one. |
| **Two "when" grammars in one block.** Notes lead with time; reqs trail it. | This is deliberate (§5.1), and Ctrl+] translates between them (§6.6). |
| **Three repos.** Rust contract and writers, plugin renderer and writers, and optionally the Mac. | Vectors-first, render-before-write phasing (§8). |

**Would I take a different approach?** I seriously weighed the cheapest path: let reqs
take the existing note-style lead stamp (`- [ ] *2026-12-15 12:24* — foobar`). It needs
almost no new code. The note stamper would just accept req scaffolds and capture's
`stamp_task_note_text` would accept req heads. The renderer, Task Split's stamp strip,
and promotion's stamp strip already handle it. I reject it as the destination for four
reasons:

- It pushes every later criterion's text right, breaking the checklist's left edge.
- It makes criteria read like log entries.
- It is not the `+` mark Bryan asked for.
- It cannot use the `+` grammar the task line uses one row above.

If Bryan wants a one-day stopgap, that is the version to ship. I recommend going
straight to the trailing mark.

## 5. Design space and choices

### 5.1 Where the time lives (storage)

| Option | Shape | Verdict |
| --- | --- | --- |
| **A. Trailing companion** (recommended) | `- [ ] foobar [created_at:: 2026-12-15T12:24] ^anchor` | One key and one strict grammar shared with tasks. Dataview types it as a DateTime. Folds into a `+` mark exactly where the task's mark sits. Obsidian Tasks never sees it (reqs lack `#task`). |
| B. Note-style lead stamp | `- [ ] *2026-12-15 12:24* — foobar` | Cheapest, since it already renders. But it breaks checklist alignment, reads as a log, and is not a `+` mark. Stopgap only. |
| C. Task-style pair | `[created_at:: …] [created:: 2026-12-15]` | Doubles the bytes. `created` is a Tasks/Dataview task field, and reqs must not look like tasks to `created` queries. Violates the req contract. |
| D. Sidecar journal | `.bob/reqs/<host>.jsonl` keyed by req row key | Reqs have no stable identity (row keys are line digests), so moves, edits, and merges orphan the record. Invisible with plugins off. |
| E. Infer from vault git | Render-time `git log` | Unavailable on mobile or in the renderer, slow, imprecise under batching, and breaks on edits. It violates "never invent precision". |
| F. Custom token | `+2026-12-15T12:24`, `⊕12:24` | New grammar that Dataview can't type. Collides with capture's `+N` and `@route+id`. |

Why the **same key** `created_at` and not `added_at`: it is the same fact ("the minute
this line was born"), the same glyph (`+`), and the same strict value grammar. The
resolver only needs a *req mode*: no partner, a different slot, and req-line context.
Two keys for one concept would double the vocabulary.

Why **no partner date**: the minute already contains the date, and `[created::]` is an
Obsidian Tasks field the req contract explicitly forbids.

### 5.2 What "differs from the parent task's creation time" should mean

| Question | Options | Choice |
| --- | --- | --- |
| Compared to whom? | (a) always the owner task, as the note gate does; (b) **the nearest ancestor that records a minute**: the parent req's field, else the owner's `created_at` | **(b).** For depth-1 reqs (96% of today's reqs) it *is* the owner rule. It also stops a nested req added in the same minute as its stamped parent from repeating `+ 14:05` twice. |
| Precision? | strict minute; or a grace window (5/15 min) | **Strict**, matching notes. Grace was rejected for notes because it hides genuinely later items, and the data shows the 1–30 min band is only about 8%. |
| Written in the same gesture? | stamp or not | **Never stamp.** This covers capture items that create a task with its reqs, a req written with nested reqs, and every line typed in one `o` session. Same exemption as notes. |
| Owner has no `created_at` (legacy, or a `^prj` line, which stays date-only)? | stamp or not | **Stamp.** Unknown is not equal (fail-open, as the note gate does). |
| Owner recurring (`[repeat::]`)? | stamp or not | **Never.** Mirrors "never on `[repeat::]` lines": the reqs are a reusable checklist, and a minute would be noise. |
| Agent-written req? | plain minute, or signed | Plain minute in v1. A trailing field can't carry a signer (open question Q3). |

```mermaid
---
title: "Does a newly written requirement get a birth minute?"
accTitle: "Requirement birth-minute write gate"
accDescr: "Three checks decide whether a requirement written now records a created_at minute: same gesture as its parent, a recurring owner, and whether its minute equals the nearest recorded ancestor minute."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  NEW["`**New requirement line**<br/>written by capture or Obsidian`"]
  Q1{{"`**Written with its parent?**`"}}
  Q2{{"`**Owner task recurring?**`"}}
  Q3{{"`**Nearest ancestor minute known?**`"}}
  Q4{{"`**Same minute as ancestor?**`"}}
  QUIET["`**No stamp**<br/>line stays as typed`"]
  STAMP["`**Write created_at**<br/>gesture's minute, trailing`"]
  NEW --> Q1
  Q1 -->|"Yes: same draft or session"| QUIET
  Q1 -->|No| Q2
  Q2 -->|Yes| QUIET
  Q2 -->|No| Q3
  Q3 -->|"No: legacy owner"| STAMP
  Q3 -->|Yes| Q4
  Q4 -->|Yes| QUIET
  Q4 -->|No| STAMP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class NEW focus
  class Q1,Q2,Q3,Q4 decision
  class QUIET,STAMP outcome
```

*Figure 1. A req records its birth minute only when that minute is news: not written
with its parent, not under a recurring owner, and different from the nearest
ancestor's recorded minute (or no ancestor records one). Rendered 760 × 1070 px; fit
83%.*

### 5.3 Which minute

- **Capture (CLI, Mac, agents):** the draft's single clock, the same minute its notes
  and logs share (`decisions:task-log-entries-are-stamped-at-write`).
- **Obsidian `o`/`O` req scaffold:** the **flush minute** (Esc, blur, or leaf change).
  This matches how note scaffolds sample `getTaskLogStamp()` today, so a req and a note
  finished in the same instant agree.

### 5.4 How it looks: always show, or only when it's news?

The task line uses the date-mark label grammar: `HH:MM` today, then `yesterday`, then
`Dec 15` for older days. Applied naively to reqs, it makes rollover noisy:

```text
Dec 16, naive                                 Dec 16, echo-suppressed (recommended)
▣ Start requiring … commits!  + yesterday     ▣ Start requiring … commits!  + yesterday
  ◇ Agents should be given …                    ◇ Agents should be given …
  ◇ foobar  + yesterday        ← says nothing   ◇ foobar
  ◇ Handles CRLF  + Dec 18 …                    ◇ Handles CRLF  + Dec 18 …
```

**Recommended rule (echo suppression):** a req's mark renders only when its label
differs from its reference's label (the same reference as the write gate). This is
Bryan's write-time rule ("when it differs") applied at display granularity. The bytes
are untouched, and a cursor on the field still reveals it raw. Trailing marks can
vanish without shifting any text, which leading stamps cannot do. That is part of why
the trailing form is the right one.

Applied to the vault data, about 42% of reqs carry a field. On the day they are added
they all show. Afterwards only about 22% show (the 40 later-day additions out of 178).
Those are the ones that actually changed the task's scope.

## 6. Recommended design (the spec)

### 6.1 Storage and placement

```markdown
- [/] #task Start requiring … commits! [created_at:: 2026-12-15T12:12] [created::2026-12-15] ^coders-must-commit-or-var
	- [ ] Agents should be given the ability to opt-out …
	- [ ] Agents that are expected to commit should …
	- [ ] foobar [created_at:: 2026-12-15T12:24]
	- [ ] Handles CRLF [created_at:: 2026-12-18T09:03] ^crlf
		- [ ] Preserves BOM                       ← written with its parent: no field
```

- **Key and value.** `[created_at:: YYYY-MM-DDTHH:MM]`, the bracket form only, with
  exactly the task-instants minute grammar. `T00:00` is real midnight.
- **Slot.** The trailing run of the req's text: only whitespace, other bracketed
  inline fields, and an optional trailing `^anchor` may follow it. Writers emit
  ` [created_at:: M]` right before the `^anchor` (or at the end of the line).
- **Valid iff:** the line is a req (by the anatomy classifier), there is exactly one
  gated occurrence, it is canonical, and it sits in the slot. Invalid means ignored and
  shown raw. Reuse the codes `task_time_duplicate`, `task_time_malformed`, and
  `task_time_misplaced`.
- **Never** a `[created::]` partner, and never on drawers, notes, link rows, logs, or
  stubs created by other writers. The task-instants "never on" list shrinks by exactly
  one role.

### 6.2 Writers

| Writer | v1 behavior |
| --- | --- |
| `bob capture` new task with reqs, Pomodoro-created, list, project-note row births | Same gesture, so no field |
| `bob capture` onto an existing task: `@route+id` req groups, same-line `@route+id [ ] text`, `@route:id`/`^route:id` link plus req bullets | Gate each **depth-1 block head** with the draft minute before `insert_reqs`. Nested reqs in the block were written with their parent, so no field |
| Obsidian `o` on the task headline, `o`/`O` on a req line | Arm the req scaffold with surroundings, as notes do. On flush, gate every *new* req line in the middle region whose parent is not also new |
| Obsidian Ctrl+] note → req / req → note | Translate the time (§6.6) |
| Task Split / Close Card carry (Ctrl+Shift+T) | The new task is born at the carry minute (already the rule), and `clean_split_title` already strips bracketed fields from its title. **The `[>]` stub keeps the req's field**, so the owner's scope timeline survives the carry |
| Promotion (Ctrl+Shift+Alt+N) | Outer reqs become `## Tasks` rows: strip the field from the title. Nested reqs stay reqs and keep their bytes |
| Task Merge, move, tidy scoop | Bytes move unchanged. Nothing is ever restamped or backfilled |
| `bob task tidy` | Open owners only: re-place a misplaced valid field (for example one left after `^anchor` by a hand edit), and drop duplicates or malformed fields as the task-instants tidy rules do. Closed owners are history and stay untouched |
| Paste, raw typing outside a scaffold (`A` then Enter on a req), templates, outside-text writers | **No field in v1.** This is the same gap notes have today (§7) |

### 6.3 Rendering in Obsidian (bob-ledger-tools date marks)

- **Mark.** The existing `.bob-date-mark` with the `+` glyph, tagged
  `data-field="created"` and `data-subject="req"`, folded over the companion and its
  leading space run exactly like the task mark. Use the same metrics, `tabular-nums`,
  and quiet tone (0.7).
- **Label.** The date-mark label grammar with `HH:MM` on day 0, plus echo suppression
  (§5.4).
- **Tooltip and aria-label.** Line 1 is `Added Tue, Dec 15 at 12:24 · today`. The verb
  is **Added** rather than *Created*, because a req mark only exists when it was added
  after its parent. Line 2 reuses the close mark's lead grammar:
  `12m after the task` (or `… after its parent requirement` for a nested reference).
- **Tone by req state.** Pending is quiet (0.7). Met, moot, dropped, and excluded rows
  rest (`--text-faint`, 0.75), keyed off `[data-bob-req-state]`, because the req's own
  `data-task` is `" "` even under a closed owner. Carried stubs stay quiet. Never
  struck, never colored.
- **Reading view.** Use the same carrier pattern as task companions: resolve the row's
  source line through section info, confirm the field, and hide it with the clip
  pattern so copy stays exact.
- **Repair flag.** Exempt a *valid* req companion. An invalid one stays an orange
  repair pill, which is still useful.
- **Unchanged.** The caret reveals the raw field, copy is byte-exact, source mode shows
  raw text, the tag-marks toggle restores pills, and with plugins off it is a plain
  Dataview field.

### 6.4 What Bryan sees (today, Dec 15)

```text
▣ ● Start requiring that certain agents … commits!  + 12:12  ^coders-must-commit-or-var
  ◇ Agents should be given the ability to opt-out of this "expected commit" …
  ◇ Agents that are expected to commit should be instructed …
  ◇ foobar  + 12:24                                    ← hover: Added Tue, Dec 15 at 12:24 · today
                                                                 12m after the task
  ▭ Notes
     • I think a finalizer could probably be used for this?
     • 12:24 — foobar
```

The two "when" marks now differ in a way that means something. The note *leads* with
its time because a Notes drawer is a timeline. The req *trails* its time, in the same
place and glyph as its task's `+ 12:12`, because a req list is a checklist.

### 6.5 JSON and other surfaces (all additive and optional)

- `req: {depth, state}` annotations on capture preview block lines and idle-agenda
  lines gain an optional `created_at` (the minute). Successor/close-card req rows gain
  the same. A client that ignores it is unchanged (`decisions:mac-capture-is-a-thin-client`).
- The close card can show `◇ Handles CRLF  + Dec 18` on Pending rows. When you audit
  criteria at Done, seeing which ones crept in is exactly the useful context.
- Mac v1 stays quiet, since it already strips inline fields. A later phase draws the
  label bob reports.
- Plain-text CLI cards print `◇ Handles CRLF  + Dec 18`, using the same suppression.

### 6.6 Ctrl+] translates the time between the two native forms

- **Note → req.** A plain, unsigned lead `*YYYY-MM-DD HH:MM* — body` with HH:MM ≠ 00:00
  becomes `body [created_at:: YYYY-MM-DDTHH:MM]`, then passes through the req gate (an
  in-reference-minute result drops it). A `00:00` (day-only) lead, an agent-signed
  lead, or a date-colon lead stays verbatim, because those cannot be expressed as a
  minute.
- **Req → note.** `body [created_at:: M]` becomes `*M* — body` through the note gate.
- The round trip is lossless for every case the vault actually has: zero reqs carry
  leads today.

## 7. Edge cases

| Case | Behavior |
| --- | --- |
| Req added at 12:12 to a task born 12:12 | No field |
| Req added 12:13 after `O` at 12:12 and Esc at 12:13 | `+ 12:13` today, quiet tomorrow (strict minute; the noise band is about 5%) |
| Req added to a pre-Dec-14 task (no `created_at`) | Field written; shows `+ 14:05` against the owner's `+ Dec 1` |
| Nested req added later under a stamped req | Compared against the parent req's minute |
| Same req text copied to another task | The field travels with the text (it records when the text was born). No restamp |
| Owner reopened, closed, or cancelled | No change; the field is birth-only |
| Req dropped (`[-]`) | Field stays; the mark rests faint and is never struck |
| Req toggled to a note and back | Lossless via §6.6 |
| Insert-mode Enter on an existing req, or paste | Not stamped in v1. Follow-up: an "insert-session witness" that snapshots the task block on insert-enter and stamps new notes **and** new reqs on insert-leave. That closes the same gap for notes |
| Notes filed under a stamped req | Recommended follow-up: the note gate also uses the nearest-dated-ancestor reference, so a note written in its req's minute stays unstamped (Q4) |
| Dataview `TASK` queries | Reqs gain a `created_at` field. No vault query uses it today |

## 8. Rollout (vectors first, render before write)

1. **Contract (bob-cli).**
   - Write a new decision record, *"Requirements Carry Their Birth Minute Only When It
     Is News"*. It partly supersedes `task-lines-carry-birth-and-close-minutes` (the
     never-on-reqs clause) and touches `task-reqs-are-met-with-their-task` (fields).
   - Update the glossary terms Task Requirement and Note Bullet. These are memory
     edits, so route them through `/sase_memory_write`.
   - Update `docs/task-instants.md` (a new *Requirement births* section replacing
     *Never on*), `docs/task-requirements.md` §1 ("may have"), `docs/date-marks.md`
     (*Requirement marks*), and the `docs/capture.md` task-note-stamp table.
   - Add vectors (`tests/fixtures/task_instants/vectors.json` gains `RB*` cases for
     resolve, place, gate, and toggle-translate), plus a Rust `req_birth` resolver,
     placer, and gate reusing `in_birth_minute`.
2. **Renderer (bob-plugins: bob-ledger-tools).** Twin resolver (`api.taskInstants`
   v2, `resolveReq`), the req mark, echo suppression, carriers, and the repair-flag
   exemption. Deploy with `bob plugins sync` **before** any writer emits a field.
3. **Writers.**
   - Rust: capture gating in `plan_insert_reqs_capture`, the `toggle_note_req`
     translation, the carry stub keeping its field, the promotion strip, tidy repair,
     and the additive JSON. These ride the daily release train; no version edits.
   - Plugins: the req branch in `flushOpenLineScaffold` with a `planOpenLineReqStamp`
     twin, surroundings armed for req scaffolds, the Ctrl+] translation twin, and a
     check of the carry and promotion strips.
4. **Optional:** close-card and Mac marks from the JSON minute.
5. **Follow-up tasks:** the insert-session witness for notes and reqs, and the
   nearest-ancestor note gate.

Steps 1–3 are about the size of one phase of the earlier birth-minute epic, smaller
than its close-minute half: one key, one writer family per repo, and one mark variant.

## 9. Requirement adjustments (explicitly called out)

| # | As filed | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 | "Something similar to note bullets" | A **trailing** `[created_at::]` companion rendered as the task's `+` mark, not a leading note stamp | Checklist alignment, Bryan's own `+` wording, and the same mark as the task one row up |
| R2 | "differs from the parent task's creation time" | Differs from the **nearest ancestor that records a minute** (the owner for depth 1) | Prevents duplicate marks on nested reqs; identical to the request for 96% of reqs |
| R3 | (implicit) | **Strict minute**, plus the **written-with-its-parent** exemption | Parity with the accepted note gate; the data shows little noise |
| R4 | "rendered next to the task req" | Rendered **only when its label differs from its reference's label** (quiet after rollover when same-day) | The write rule applied at display granularity; removes 34 of 74 redundant later-day marks |
| R5 | (silent) | **Never on reqs of recurring owners** | Mirrors the `[repeat::]` rule |
| R6 | (silent) | **Ctrl+] translates** the lead stamp and the trailing field | One moment, two native forms, lossless |
| R7 | (silent) | Carry **stub keeps** the field; promotion **strips** it from new task titles | Keeps the owner's timeline; avoids `task_time_duplicate` on the new task |
| R8 | (silent) | Tooltip verb **Added**, plus "{lead} after the task" | Says what the mark means |
| R9 | (silent) | **No backfill**, including from git (even though §3 shows it is possible) | "Never invent precision"; commit batching is too coarse |
| R10 | (silent) | Requires a **new decision record**; reverses "Requirements gain neither key" | Decision records are immutable; this is their reopen trigger |

## 10. Open questions for Bryan

1. **Echo suppression (R4)** or always show? I recommend suppression. Its cost is that
   a same-day req's mark "disappears" at midnight; the field is still there on caret
   or hover.
2. **Carry stub keeps the minute (R7)?** I recommend yes. Dropping it is simpler but
   loses when the criterion joined.
3. **Agent-born reqs.** Is a plain minute enough, or should an agent-added criterion be
   visibly signed somehow? I recommend a plain minute for now.
4. **Should notes under a req also gate on that req's minute** (nearest-ancestor
   reference for the note gate)? I recommend yes, as a small follow-up.

## 11. Recommendation

Build it as **"requirement birth minutes, shown only when they're news"**:

- Store one trailing `[created_at:: YYYY-MM-DDTHH:MM]` on a req, written by capture and
  by Obsidian's `o`/`O` req scaffold.
- Write it only when the req was not written with its parent, the owner is not
  recurring, and its minute differs from the nearest ancestor's recorded minute.
- Render it as the task's quiet `+` mark at the end of the req row, `HH:MM` today. On
  later days show it only when its label differs from its reference's.
- Ctrl+] translates the minute between a note's lead stamp and a req's trailing mark.
  Carry keeps it on the stub, promotion strips it from new task titles, and nothing is
  backfilled.
- Ship vectors and the decision record first, the renderer second, writers third.

The result fits the existing design language exactly: the same glyph, grammar, and
witness rule as the task line. It adds one honest new fact, that this criterion arrived
later, and it stays silent whenever that fact isn't new.

---

### Method and sources

- Read: `docs/task-instants.md`, `docs/date-marks.md` (§Minutes, §Stamps, §Repair
  flag), `docs/task-requirements.md` (§1–§8), `docs/capture.md` (§Task-note stamps);
  `src/native/note_stamp.rs`, `src/native/capture/sub_bullet.rs`,
  `src/native/task_block_layout/writers.rs`, `src/native/task_split/plan.rs`.
- bob-plugins: `task-status-cycler/src/141-plugin-open-line.js`, `199b-open-line-plan.js`;
  `bob-ledger-tools/src/136-stamp-marks.js`.
- bob-mac-capture: an inline-field grep.
- Decisions: `task-lines-carry-birth-and-close-minutes`,
  `task-reqs-are-met-with-their-task`, `task-block-anatomy`,
  `task-log-entries-are-stamped-at-write`. Prior research:
  `research:202612/task_birth_close_minutes/task_birth_close_minutes__final.md`.
- Vault scan: a structural req recognizer over all `~/bob/**/*.md` (fences skipped).
  Git replay: `git log --since=2026-10-25 -p --unified=0` (≈462k added lines), with
  exact-text first-addition matching. Scripts were kept in a scratch directory; no
  vault writes.
- Video: `vid/20261215_122426.mp4` keystroke track and contact sheets.
- Figure rendered with `@mermaid-js/mermaid-cli` 12.0.0 under the research-PDF config.
