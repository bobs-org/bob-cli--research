# Task req creation timestamps — design research (`mus`)

Researcher: `mus` (independent swarm member; no peer report consulted).
Request: `~/bob/bob.md` `^task-req-create-times` (2026-12-15):

> Start adding creation timestamp to task reqs when it differs from the parent
> task's creation time!
> - The approprate `+<create_datetime>` text should be rendered next to the task req.
> - We already do something similar to this for note bullets.
> - `![[vid/20261215_122426.mp4|400]]`

Sources: the task line and its 17 s video; `docs/capture.md` (requirement
bullets, task-note stamps, birth minute), `docs/task-requirements.md` (§1–§9),
`docs/task-instants.md` (storage/validity/witness/Never-on),
`docs/date-marks.md` (created-mark grammar, minutes, stamps),
`docs/task-anatomy.md` (roles); `src/native/task_reqs.rs`,
`src/native/task_instants.rs`; prior research `202612/universal_created_property__mus.md`,
`202612/task_birth_close_minutes__mus.md`; `decisions` roster;
`glossary:task-requirement`.

## 0. TL;DR and verdict

Yes, do this — but not literally as filed. The literal ask (render
`+<create_datetime>` next to late-added reqs) is the right display and the
right condition. What is missing is storage: requirements today carry no
timestamp of their own, and two contract lines forbid the obvious storages, so
"just render it" is unimplementable without a storage decision.

Recommended solution:

1. **Store** a late-added req's creation minute by reusing the note-stamp lead
   bytes (`*YYYY-MM-DD HH:MM* — `) at the head of the req text. No new inline
   field, no companion on the req line.
2. **Show** it as a suffix `+` mark reusing the task-created date-mark grammar
   (`+ 12:24` today, `+ yesterday`, `+ Dec 8`, tooltip with exact datetime):
   same plus glyph, same quiet ink, same caret-reveal / copy-exact / toggle
   rules. Never a prefix — reqs are orders, metadata goes suffix.
3. **Stamp rule (mirror of the note birth-minute rule):** a req written in the
   same gesture as its owner's birth is never stamped; otherwise it is stamped
   unless its minute exactly equals the owner's valid `created_at` minute; an
   owner with no valid `created_at` always stamps its new reqs. Full-instant
   compare (`YYYY-MM-DDTHH:MM`), no grace minute, no backfill.

Adjustments to the filed requirements (justified in §5): A1 stamp-lead
storage instead of a new field/companion; A2 suffix-`+` display instead of a
note-style prefix; A3 minute-instant compare with always-stamp on minuteless
owners; A4 no backfill, no tidy rewrite of reqs, no agent signer, no req
backdate grammar; A5 writer scope = capture existing-task req inserts +
Obsidian `o`/`O` req continuations (verify project-note rows during planning);
A6 additive JSON/Mac annotation (no `!` break expected).

Governing decisions cited: `decisions:task-reqs-are-met-with-their-task`,
`decisions:task-block-anatomy`, `decisions:capture-bullets-mirror-the-task-block`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:bob-cli-releases-ride-a-daily-train`.
Glossary: Task Requirement, Note Bullet, Task Drawer, Task Split, Capture.

## 1. What the filed task actually asks

One task line with three sub-bullets (quoted above). Parse:

- **Condition:** "when it differs from the parent task's creation time" — a
  relative display: reqs born with the task show nothing; reqs added later
  show their own time. This is exactly the note birth-minute rule
  (`docs/capture.md` §A-note-in-its-tasks-birth-minute): a note filed in its
  task's `created_at` minute is bare; any other minute is stamped.
- **Display:** "The approprate `+<create_datetime>` text should be rendered
  next to the task req" (typo in the original). The `+` is the created-mark
  glyph from `docs/date-marks.md` (`+ Dec 12`, `+ 12:12`). "Rendered" (not
  "written") matches the date-marks split: stored bytes ≠ shown text.
- **Precedent:** "We already do something similar to this for note bullets" —
  the `*datetime* — ` stamp lead + shorthand display shipped under
  `^note-bullet-datetimes` / `^datetime-shorthands` (both done 2026-12-14; the
  `^revert-datetime-notes` cancellation confirms Bryan values recency
  visibility).

## 2. What the video shows

`~/bob/vid/20261215_122426.mp4` (17.3 s, silent Mac screen recording with a
`Keystrokes` subtitle track: `foobar`, `⌃[`, `^⇧K`, `^⇧O`, `foobar`, `⌃[`).
Frames at 2 s / 8 s / 14 s show an Obsidian note with a highlighted parent
task line reading (approximately):

```text
Start requiring that certain agents … commits! + 12:12 ^coders-must-commit-or-var
◇ Agents should be given the ability to opt-out …
◇ Agents that are expected to commit …
◇ foobar
▤ Notes
  • I think a finalizer could probably be used for this?
  • 12:24 — foobar
```

Reading: the parent is itself a task born today at 12:12 (its own `+ 12:12`
created mark). The user types `foobar` as a new diamond req (`◇ foobar`);
under `Notes` a note stamped `12:24 — foobar` demonstrates the existing
note-bullet behavior. The gap being demoed: the new req carries no temporal
information while the contemporaneous note does. The requested feature closes
exactly that gap: the `◇ foobar` row should read something like
`◇ foobar + 12:24`.

Two display facts corroborate the suffix-`+` ask: the parent's own `+ 12:12`
sits suffix-position before its `^anchor`, and the lower visible task
(`Clean up and finish sase-bob! … today + 09:26 ^bob`) shows the same
`+ HH:MM`-today grammar. The req mark should join that existing visual
language, not invent a new one.

## 3. Current state

### 3.1 Reqs carry no time (by contract)

- `docs/task-requirements.md` §1: "A req **never has**: `#task`,
  `[created::]`, a lane, freshness, priority, a schedule, or dependencies…"
- `docs/task-instants.md` §Never-on: "Companions belong to `#task` lines
  only. They never go on requirements, drawers, managed link rows, log rows,
  or note bullets. A requirement is met with its task, so it has no close
  minute of its own."
- `docs/capture.md` §Requirement-bullets: "Requirements and their authored
  children are never stamped; the notes are." Plus the stamps table row:
  "Requirements and any bullets written under them in the same gesture | No".
- `src/native/task_reqs.rs` `clean_req_text` strips only checkbox + trailing
  `^anchor`; there is no timestamp concept in the recognizer.

So today there is nothing to render: the owner has `[created::]` +
`created_at`, the req has bare text. Any implementation must first choose
storage, and two of the three obvious storages are contract-forbidden (inline
`[created::]` on a req; `created_at`/`closed_at` companion on a req).

### 3.2 The half-open door: stamped requirements already exist as a shape

Two places already contemplate stamp leads on req lines:

- `docs/capture.md` (task-note stamps, JSON section): "A stamped requirement
  that becomes a task through project or book promotion loses the stamp from
  its title too."
- `docs/task-requirements.md` §8 (promotion): "A req's task-note stamp is
  dropped from the new row's title."

And Task Split drops the stamp from a promoted title the same way. So while
no writer emits a stamped req today, the readers that must tolerate one
(carry, promotion) already do. That makes the stamp lead the only storage with
existing strip paths — every other option needs new strip code in
carry/promotion/close-card/CLI-cards.

### 3.3 Display machinery to reuse

`docs/date-marks.md` owns the full contract: plus glyph (`M8 3.25v9.5 M3.25
8h9.5`), label grammar (today → `HH:MM`, yesterday/tomorrow words, weekday
for +2…+6, `Oct 22` same-year), tooltip lines, quiet ink (0.7, muted),
caret-reveal, copy-exact, session toggle, Repair-flag for leftovers. A req
`+` mark is a fifth consumer of that grammar (after task dates, minutes,
stamps, recurrence-adjacent work) — same CSS masks, same tabular-numeral
no-shift property (`today` and `19:15` are both 5 chars).

## 4. Options considered

| # | Storage | Display | Verdict |
|---|---------|---------|---------|
| A | Stamp lead `*M* — ` on req text (note bytes) | Suffix `+` mark (fold lead → chip) | **Recommend.** Reuses writers/vectors/strip-paths; zero new field grammar; raw fallback (italic time) already familiar. |
| B | New trailing field, e.g. `[added:: …]` | Suffix `+` mark (fold like companions) | Rejected: whole new key grammar (gate/placement/validity/tidy/twins/Mac/Dataview indexing), uglier raw fallback (pill on req lines), new strip code in carry/promotion. |
| C | Reuse `[created::]` / `created_at` on req | Suffix `+` mark | Rejected: explicitly forbidden twice (§3.1); risks Tasks/Dataview misreading req lines; companion validity matrix assumes `#task` lines. |
| D | Prefix display `12:24 — text` (note-style) on stamp lead | Prefix shorthand | Rejected for display: reqs are imperative orders; a time prefix reads as content. The ask says `+` rendering, and the video shows suffix position. (Storage half of D is option A.) |
| E | No storage; derive/hide | — | Rejected: without bytes the time is unknowable (no backfill from file/git per witness rule); hiding is the status quo. |

Why A-over-B on beauty: with the plugin on both look identical (`◇ text + 12:24`);
with the plugin off A degrades to the already-accepted italic stamp while B
degrades to a bare `[added:: …]` pill — a field kind that has never existed on
req lines. A keeps one storage language for "added later" across notes and
reqs, and one display language (`+` family) for "created/added" across tasks
and reqs.

## 5. Critique of the plan as filed

**Is it a good idea? Yes.** Scope-creep invisibility is real: a task born Dec
1 with reqs added Dec 15 looks identical to one fully scoped Dec 1. A quiet
`+` mark answers "when did this scope appear?" for GTD review, for agents
(Bryan already kept note recency over cleanliness in
`^revert-datetime-notes`), and for close-card auditing (a req added five
minutes before close deserves a glance). The condition ("only when it
differs") keeps birth-time scope clean, exactly like the note rule.

**What is wrong or missing:**

1. No storage is specified, and the two obvious ones are forbidden — the plan
   as written is unimplementable without §4's decision.
2. `+<create_datetime>` is ambiguous on precision/format; it should name the
   date-marks label grammar + minute rule instead.
3. No writer scope (capture? `o`/`O`? promotion seeds? Mac?), no witness rule,
   no minuteless-owner rule, no backfill rule, no closed/recurring-task rule.
4. No reader scope (Live Preview, Reading, Tasks rows, close card, CLI cards,
   JSON, Mac annotation, twins) and no vectors.
5. Typo ("approprate") and no contract-break analysis (`!`) for the release
   train.

## 6. Adjustments (called out)

- **A1 — storage:** reuse the note-stamp lead `*YYYY-MM-DD HH:MM* — ` at the
  head of the req text. Amend `capture.md` §Requirement-bullets ("never
  stamped") and the stamps-table row 8337; add a "Req stamps" subsection
  mirroring task-note stamps. Do NOT put `[created::]` or companions on reqs
  (leaves `task-instants.md` §Never-on intact).
- **A2 — display:** suffix `+` mark per date-marks grammar (glyph, labels,
  quiet ink, tooltip, caret, copy, toggle). Tooltip verb **`Added`** (not
  `Created`): same glyph, distinct verb — `Added Tue, Dec 15 at 12:24 · 2
  hours ago` — so req-added never reads as task-born. Gate under the existing
  date-marks session toggle; no new setting.
- **A3 — stamp rule:** full-instant compare against the owner's valid
  `created_at`; equal minute → bare; different minute → stamp; owner without
  a valid `created_at` → always stamp (minuteless owners are all legacy: any
  new req is newer; and a shown time is never wrong while a hidden one might
  be — stamp when uncertain). Same-draft-as-birth → never stamp, even across
  minute rollover (note rule #1). No grace minute.
- **A4 — what req stamps are not:** no backfill; tidy never rewrites req
  bytes (companions-only repair stays); closed-task reqs keep bytes (no new
  refusals proposed); no agent signer on req stamps (timestamp only, no
  authorship invention); no backdate grammar on reqs (leading dates stay
  literal text).
- **A5 — writer scope:** capture existing-task req inserts (note-less
  `@route+id` first-level groups, same-line `[ ]` form, with authored
  children unstamped per current rule) + Obsidian `o`/`O` req continuations
  (stamp at line commit; without ledger-tools stamp always, mirroring the
  note fallback). During planning verify: project-note task-row req seeds,
  Pomodoro-created tasks, and `Ctrl+]` note→req toggles (proposed: toggle
  keeps an existing stamp, mints none — role change, not an add).
- **A6 — contracts:** additive-only JSON (`req: {depth, state}` gains optional
  `added`; omitted when bare) and Mac annotation (bob reports per-line req
  creation minute; Mac draws, never parses) — no `!` break expected; plan
  review to confirm. Capture grammar revision bump per repo convention.
  Shared vectors for both (new `req_stamp` fixture + NS-style twins in the
  three plugins); docs-first in the same change per repo rule.

## 7. Recommended solution (phased)

1. **Contracts + vectors:** amend `capture.md` + `task-requirements.md` §4/§8;
   date-marks cross-ref for the req `+` mark; new `req_stamp` vectors (stamp /
   bare / same-minute / minuteless-owner / nested-depth / drop-restore-carry
   preservation / promotion-strip); grammar bump.
2. **Writers (Rust + Obsidian):** capture req inserts + `o`/`O` continuations
   per A3/A5; one clock sample per gesture shared with sibling stamps/logs.
3. **Display (Obsidian):** Live Preview fold (lead → suffix `+` chip),
   Reading/embeds post-processing, Tasks-row handling (verify req rows don't
   double-render), close-card + CLI human cards (`◇ text + 12:24`), repair
   pill for malformed leads, JSON `added`.
4. **Mac:** annotation passthrough + teal `+` mark in draft/preview/agenda/pull-in
   per `mac-capture-is-a-thin-client`; nothing parsed client-side.
5. **Record:** new `decisions:req-creation-stamps` entry (claim/why/cost/reopens
   + evidence links) since this extends the req and stamp contracts; release
   via the normal daily train (no version/changelog edits).

## 8. Open questions for the plan (not blockers)

1. Req rows inside Obsidian Tasks query results: do they render through the
   Tasks row renderer (which owns its date components) or the section-info
   path — and does the `+` mark survive both?
2. `[repeat::]` owners: proposal says stamp always (no owner minute); verify
   Tasks recurrence doesn't duplicate req children in a way that multiplies
   marks.
3. `Ctrl+]` note→req toggle on a stamped note and req→note toggle on a stamped
   req: exact byte mapping (keep vs move stamp) needs one vectored decision.
4. Same-line `@route+id [ ] text` with authored children + project-note seeds:
   confirm the "children unstamped, notes stamped" split holds byte for byte.

## 9. Evidence log

- Task: `~/bob/bob.md` line 40 (`^task-req-create-times`) + video
  `~/bob/vid/20261215_122426.mp4` (frames §§2, Keystrokes track).
- Prior art: `bob.md` `^note-bullet-datetimes`, `^datetime-shorthands`,
  `^revert-datetime-notes` (cancel reason), `^universal-create-prop`.
- Contracts: `docs/capture.md` §§Requirement-bullets, Task-note-stamps
  (incl. lines 8400–8403, table row 8337, line 1505), `docs/task-requirements.md`
  §§1/4/8, `docs/task-instants.md` §§Witness-rule/Never-on,
  `docs/date-marks.md` §§Label-grammar/Minutes/Stamps.
- Code: `src/native/task_reqs.rs` (`clean_req_text`), `src/native/task_instants.rs`.
