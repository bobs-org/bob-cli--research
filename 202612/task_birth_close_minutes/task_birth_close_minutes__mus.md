# Task create/close times — design research (`__mus`)

> **Query:** `~/bob/bob.md#^task-create-close-times` — store creation time on all
> tasks, display it on the create date (e.g. `+1915` instead of `+today`), use it
> to gate note-bullet timestamps (stamp iff current minute ≠ creation minute),
> and store completion time too. Is this a good idea? Adjust what needs
> adjusting; end with a recommended solution.

## Verdict

**Build — yes, with adjustments. All three sub-requirements survive, but the
storage shape the task implies (a datetime in the date field) is not viable,
and the three requirements have a strict build order the task does not state.**

The one-sentence design: keep `[created::]` / `[completion::]` /
`[cancelled::]` date-only forever, add optional time-only siblings
`[created_at:: HH:MM]` / `[completion_at:: HH:MM]` placed immediately left of
their date sibling, render the time into the existing date marks
(`+ 19:15` for today, `at HH:MM` in tooltips), and suppress a follow-up note's
creation marker only when its write minute provably equals the task's birth
minute. No backfill, no times on `[repeat::]` tasks, no new field for cancels
(the Cancel Log already stamps the minute).

## The task as filed

From `~/bob/bob.md` (Next & In Progress, `^task-create-close-times`):

1. Start automatically storing the creation time for all tasks created.
2. Display this creation time when rendering the create date — e.g. `+1915`
   instead of `+today` (offered as an example, with "think hard" invited).
3. Use the creation time to decide when a note bullet gets a timestamp — iff the
   current minute ≠ the task creation minute.
4. Start storing the completion time too, as part of this change.

## Is this a good idea?

**Yes.** Each clause earns its keep:

- **Creation time** fills the only lifecycle gap that is currently unrecoverable.
  Day-grained `created` cannot order same-day captures, cannot answer "did I
  write this before or after lunch," and cannot support requirement 3 at all.
  Every other lifecycle event already has minute precision (log stamps,
  note-bullet stamps, Cancel Log entries); creation is the odd one out.
- **Displaying the time** (`+today` → time) is the right instinct and converges
  with the existing stamp language: `docs/date-marks.md` Stamps already renders
  "today shows the time, any other day shows the day" (`16:39` today,
  `Dec 8` otherwise). The created mark should speak the same language.
- **The same-minute gate** removes genuine noise. A note filed seconds after its
  task in a second gesture currently gets a `*HH:MM* —` lead that says nothing
  the task line doesn't already say. Suppression here is lossless: same minute
  means no information is lost.
- **Completion time** is the symmetric payoff: close sites already hold minute
  precision (see writers below), so it is nearly free, and it upgrades "when did
  this close" from day to minute plus enables durations (close − create) without
  log archaeology. Cancels need nothing new — see below.

## Hard constraints (verified, not hypothetical)

### 1. The Tasks parser cliff covers all three date fields, not just `created`

Prior consolidated research (`ref/chat/universal_created_property`,
`.bob/ref-sources/chat/universal_created_property--5a4043458d75/source.md`)
verified three independent ways that a datetime in task `[created::]` breaks the
Obsidian Tasks plugin. I corroborated the mechanism directly against the
installed bundle (`~/bob/.obsidian/plugins/obsidian-tasks-plugin/main.js`) and
found it is **wider than previously framed**:

- Tasks' Dataview-format table maps its done date to **`completion::`** and its
  cancelled date to **`cancelled::`** — the vault's exact keys:

```text
createdDateRegex => created:: *(\d{4}-\d{2}-\d{2})
scheduledDateRegex => scheduled:: *(\d{4}-\d{2}-\d{2})
doneDateRegex => completion:: *(\d{4}-\d{2}-\d{2})
cancelledDateRegex => cancelled:: *(\d{4}-\d{2}-\d{2})
```

- Every one is wrapped so the field must **end the remaining line**
  (`... (\d{4}-\d{2}-\d{2})`, optional spaces, `]` or `)`, optional `,`,
  end-of-string). `[created:: 2026-12-14 19:15]` and
  `[created:: 2026-12-14T19:15]` both fail to match — the time, the `T`, and the
  space are all fatal.
- The parse loop (`extractField`: leftmost `match`, delete hit, repeat ≤20×)
  strips recognized trailing fields iteratively. Consequence, verified by
  reading the loop rather than inferred: an **unrecognized field blinds every
  recognized field to its left** (they can never reach end-of-line), while
  recognized fields to its right still strip normally. This refines the prior
  "right-to-left, stops at first unrecognized" description — the practical rule
  is the same, the mechanism is more precise, and it yields the placement rule
  in the recommendation: **new time fields sit immediately left of their date
  sibling**, e.g. `[created_at:: 19:15] [created:: 2026-12-14]`.
- Recurrence breaks the same way for all three: with `setCreatedDate`
  (Bryan's setting), Tasks clones unrecognized field bytes onto the next
  occurrence and appends a fresh date-only field — duplicates on every cycle.

So: **no datetime ever lands in `created`, `completion`, `cancelled`
(or `scheduled`) on any task line.** This kills the literal reading of the
task ("store the time *in* the creation property") but fully preserves its
intent via sibling fields.

### 2. Dataview types only the `T` form, and bare times stay text

Adopted from the prior research (Dataview 0.5.68 parser runs, uncontested):
`2026-12-13T16:39` types as DateTime; the space form and any offset are plain
text. This is one more vote for **time-only `HH:MM` siblings**: zero-padded
`HH:MM` sorts correctly as plain text for same-day ordering, carries no
redundant date to drift out of sync, and keeps bytes short. Offsets and seconds
are out everywhere (the vault's minute convention,
`src/native/task_log_stamp.rs`).

### 3. The contract stack already says "field dates stay dates"

- `decisions:task-log-entries-are-stamped-at-write`: "Field dates
  (`[cancelled::]`, `[scheduled::]`, `[fresh::]`) stay dates; only the log
  stamp is new." Sibling *time* fields keep this decision literally true —
  no amendment needed, but the new convention needs its own decision record.
- `docs/reference/vault-format.md:97-99` (field table) and `:178` ("Field
  dates such as `[cancelled::]` stay dates").
- `docs/date-marks.md` Repair flag: a datetime value in any of the four date
  keys is flagged as a field Tasks cannot read. Time-only siblings introduce
  no new flag surface.
- `docs/capture.md#task-note-stamps` (§8262): notes added to an existing task
  lead with the write minute; birth notes carry none. The glossary
  (`note bullet`) restates it. The gate below refines this contract; it does
  not replace it.
- `decisions:task-block-anatomy` + `decisions:capture-bullets-mirror-the-task-block`:
  new fields are ordinary trailing-inline-field bytes; no new anatomy role,
  no writer-zone change.
- `decisions:task-reqs-are-met-with-their-task`: reqs never carry `created`
  (wording under amendment review in the universal-create-prop rollout).
  Time siblings must obey the same rule — no `created_at` on reqs, and
  conversion paths must not leak them (see `bob-cli-xy` below).
- `decisions:bob-cli-releases-ride-a-daily-train`: no version/CHANGELOG edits;
  the capture-contract byte change likely marks the commit `feat!`.
- `decisions:mac-capture-is-a-thin-client` + `decisions:capture-keystrokes-have-latency-budgets`:
  one clock snapshot per gesture (already the rule), bench capture lanes,
  macOS CI stays the gate for fixture drift.

## What exists today (census, 2026-12-14)

**Creation writes (all date-only, local day from `BOB_NOW`/`DATE`/clock):**

| Writer | Location |
| --- | --- |
| `format_task_line` / `format_pomodoro_task_line` (`created = date_string(today)`) | `src/native/capture/plan.rs:~2925,~7284` |
| Notebook / clip / Gmail / highlights / ref-task variants | `capture/notebook_note.rs:671`, `capture/notebook_create.rs:352,375`, `gmail/sync/file.rs:4747`, `highlights_ref/overwrite/book.rs:3218`, `capture_task_toggle` et al. |
| Task Split new-task path (`[created:: today]`) | `src/native/task_split/plan.rs:339` |

**Close writes (all date-only):**

| Writer | Location | Minute available? |
| --- | --- | --- |
| `add_or_replace_completion_field` | `src/native/task_complete/tree.rs:~280` | via callers |
| Offer-close path (`today: NaiveDate` **and** `stamp: &str` minute already side by side) | `src/native/task_complete/offer_close.rs:105-113,636` | yes |
| Settle path (`date_string`) | `src/native/task_status_hooks/settle.rs:348,368` | needs `now` plumbed |
| Cancel line (`[cancelled:: {date}]`, minute `stamp` in scope, strict) | `src/native/task_cancel/line.rs:37,169` | yes |
| Plugin toggle (completion + cancelled add/replace) | `bob-plugins/plugins/task-status-cycler/src/050-picker-and-links.js:565-587`, `010-core.js:18` | yes (host time) |
| Ref-task cancel path | `src/native/ref_tasks/line.rs:406` | check |

**Note stamping (the only stamp writers — direct Obsidian edits never stamp):**
`capture/plan.rs:7117-7130` → `capture/sub_bullet.rs::stamp_note_block` stamps
every unstamped top-level note row with the gesture's single write minute
(`task_log_stamp(now)`); birth notes (same draft as the task) are exempt by
construction. Live installed base of stamped task notes: 2 lines (per the
universal-create-prop census) — the feature is 1 day old.

**Readers (heterogeneous strictness — the plan must touch each):**

| Reader | Strictness |
| --- | --- |
| `task_status_hooks/parse.rs:181` (`valid_task_date`) | strict date-only; also governs what counts as trailing metadata |
| `capture_related/corpus.rs::created_date` (`parse_strict_calendar_date`) | strict date-only |
| `ref_tasks/dates.rs::close_date` (`bracket_task_date`) | tolerant: first whitespace token, so a trailing time would not break it — but Tasks breaks first, so this tolerance changes nothing |
| Tasks plugin (above) | strict date-only + end-anchored |
| Dataview / `date(created)` / `sort by created` (`dash.md:993`, short-mode boards) | date-typed; unaffected iff the date field is untouched |
| `docs/date-marks.md` eligibility (DN7) | datetime = repair pill; time siblings = new mark vectors needed |

**Prerequisite bug (READY, unfixed): `bob-cli-xy`** — Task Split leaks an
existing `[created::]` field into the new task's title, block ID, and stub
alias. Any new task-line field widens this bug's blast radius (ID minting must
strip the new keys exactly like it must strip `created`). It lands first.

**Neighbor beads:** `^universal-create-prop` (`[/]`, active — trailing
`[created:: datetime]` on *notes*), `^task-props-use-time` (`[?]`, P2-ish —
times for the remaining date properties, "needed for parity with projects?").
Three slices of one design; see sequencing below.

## Requirement adjustments

| Task as filed | Adjustment | Why |
| --- | --- | --- |
| Creation *datetime* on tasks | **Date stays in `created`; time goes in a `[created_at:: HH:MM]` sibling** | Datetime-in-field breaks Tasks on all three date keys (verified above, wider than prior research framed it); sibling keeps every consumer working |
| `+1915` instead of `+today` | **Yes, but `+ 19:15` (colon), and only when the task was created today** | Colon matches the one existing time language (stamp shorthand `16:39`); non-today keeps the date grammar with the time moved to the tooltip — the mark must stay truthful for legacy date-only tasks (`+ today` = day known, time unknown) |
| Stamp note iff minute ≠ creation minute | **Implement as suppression with a fail-closed fallback, and only in capture writers** | Suppression (emit no marker) rather than a different marker; if the task's birth minute is unknown (legacy task, unparsable field), stamp as today — never silently drop recency info (the `^revert-datetime-notes` rationale). Direct Obsidian edits never stamp; that gap is out of scope but must be named, not accidentally "fixed" |
| Store the completion time too | **Yes: `[completion_at:: HH:MM]` sibling, symmetric with creation; no new field for cancels** | Close sites already hold the minute (table above). Cancels already record minute precision in minute-stamped Cancel Log entries (`decisions:task-log-entries-are-stamped-at-write`) — a third key would duplicate that |
| (unstated) which tasks get times | **Never on `[repeat::]` tasks** | Tasks clones line bytes onto the next occurrence; a stale time would lie. Recurring tasks stay day-grained (`decisions:recurring-occurrences-walk-when-due` is day-grained) |
| (unstated) history | **No backfill, ever** | Unknown stays unknown (precision-aware reading: `instant`/`day`/`unknown`, never invent times); every neighboring rollout made the same call |
| (unstated) value shape | **Time-only `HH:MM`, local, zero-padded, no seconds, no offset** | No redundant date to drift; sorts correctly as plain text for same-day ordering; matches the vault minute convention |

## Recommended design

### Storage rule

> **A lifecycle date stays a date in its own key. Its time, when known, rides
> immediately to its left in a `_at` sibling. Logs keep leading stamps; notes
> and tasks keep trailing fields.**

```markdown
- [ ] #task Renew the parking pass [created_at:: 19:15] [created:: 2026-12-14] ^parking-pass
- [x] #task Renew the parking pass [created_at:: 09:02] [created:: 2026-12-10] [completion_at:: 19:40] [completion:: 2026-12-14] ^parking-pass
- [-] #task Old idea [created_at:: 11:20] [created:: 2026-12-01] [cancelled:: 2026-12-14] ^old-idea
```

- Time-before-date inside each pair is mandatory, not stylistic: anything
  Tasks-unrecognized blinds recognized fields to its left, so
  `[created:: D] [created_at:: T]` would hide `created` from Tasks while
  `[created_at:: T] [created:: D]` hides nothing.
- Writers are strict (emit only `HH:MM`, never date-only or datetime in an
  `_at` key; never emit `_at` without its date sibling; never on `repeat`
  lines). Readers are tolerant (accept `HH:MM`; defensively accept a full
  datetime and read its time; a lone `_at` with no date sibling resolves to
  unknown and is ignored — no new repair flag; writers make it unrepresentable).
- One shared resolver in Rust (`task_fields`-adjacent, JS twin, shared
  vectors per the anatomy precedent): `task_instants(line) -> { created:
  {day, time?}, closed: {day, time?} }`. The ~14 hand-rolled `[created`
  readers converge onto it over time; the universal-create-prop
  `note_created` resolver is its sibling, not its duplicate.
- Title/alias/block-ID derivation (`task_split`, JS twin
  `257-task-split-apply.js`, promotion paths) strips `_at` keys exactly like
  `created` — this is the `bob-cli-xy` fix extended by two keys.
- `close_date` needs no change (first-token tolerance already handles the
  untouched date fields — which is precisely why the date fields stay
  untouched).

### Display (bob-ledger-tools date marks; `docs/date-marks.md` owns the contract)

- **One mark per event, not per key.** The `_at` field never gets its own
  chip; it folds into its date sibling's mark (fold the whole
  `[created_at:: …]` span exactly like the existing whitespace-run folding).
  Source mode keeps showing bytes; plugins-off shows two short fields —
  same as every field today.
- **Created label grammar, extended:** Δ=0 with known time → `+ 19:15`;
  Δ=0 date-only → `+ today` (unchanged, and now explicitly means
  "today, time unknown"); every other Δ unchanged. Tooltip gains
  `at HH:MM`: `Created Sun, Dec 13 at 17:05 · yesterday`
  (mirrors the stamp tooltip `{short date}[ at HH:MM] · {relative}`).
- **Completion, symmetric:** closed-today with known time → `✓ 19:15`,
  else `✓ Dec 8` etc. as today; tooltip `Done … at HH:MM · …`. Resting
  tone unchanged. Cancelled marks gain nothing (the Cancel Log carries the
  minute; the mark tooltip may link that fact, not duplicate it).
- **Tasks query-result pass** needs no change (spans still end in the ISO
  date); short-mode boards are byte-identical. New DM/DN/RO-style vectors
  cover the time marks, midnight rollover, caret-reveal, and exact-copy.
- Deploy display to all machines before any writer flips (stale-host rule
  from the universal-create-prop rollout).

### The same-minute gate (refines `docs/capture.md#task-note-stamps`)

One rule replaces two exemptions: **a follow-up note carries no creation
marker when its write minute equals its task's birth minute.** Birth notes
(same draft, same clock snapshot) are just the degenerate case — the gate
unifies them instead of adding a second special case.

- Gate lives in `stamp_note_block`/plan-time stamping: per target task,
  resolve birth minute via the shared resolver; suppress iff equal to the
  gesture minute. Multi-target fanout resolves per target.
- Fail-closed: birth minute unknown → stamp (status quo). Explicit backdate
  grammar (`2026-12-01: text`) bypasses the gate (authored intent wins).
- The rule is byte-level, so it survives the universal-create-prop writer
  flip either way: today it suppresses the `*STAMP* —` lead; after trailing
  note fields land, it omits the note's `[created::]` (inheritance covers the
  day; the minute equals the task's and is recoverable from its line).
- Out of scope but named: direct-Obsidian note bullets are never stamped by
  anything, so same-minute notes typed by hand stay markerless regardless —
  consistent outcome, different mechanism, no action.

### Sequencing (do not parallelize)

Writers overlap in `capture/plan.rs`, `task_split`, and date-marks, so
parallel beads risk behavioral — not just textual — conflicts:

1. **Phase 0 — fix `bob-cli-xy`** (split field-stripping + promote
   truncation, Rust + JS twins + vectors). Unfixed, every new key
   multiplies the leak.
2. **Phase 1 — `^universal-create-prop`** (already `[/]`): note fields +
   shared `note_created` reader + display.
3. **Phase 2 — this bead:** `_at` writers (creation across the capture
   census + split/promotion paths; completion across the close census +
   plugin cycler), shared `task_instants` reader, date-marks time labels,
   same-minute gate, decision record for the sibling-time convention, no
   backfill. Alternatively fold Phase 2 into the same epic as Phase 1 —
   but sequence the writes, never interleave them.
4. **Phase 3 — `^task-props-use-time`** for `scheduled` et al., if the
   project-parity case still holds then.

Each phase: readers/vectors before writers; bench capture lanes against
`decisions:capture-keystrokes-have-latency-budgets`; exact-SHA macOS CI for
any fixture drift; `bob query` + Dataview smoke over the new keys
(`sort by created_at` as text for same-day order).

## Acceptance criteria

- Capturing at 19:15 writes
  `- [ ] #task … [created_at:: 19:15] [created:: 2026-12-14]`; every Tasks
  query (`sort by created`, short-mode boards, reschedule editor, recurrence
  cycling) behaves byte-for-byte as before on the same vault.
- Closing at 19:40 adds `[completion_at:: 19:40] [completion:: 2026-12-14]`;
  a recurring task gains no `_at` key at any point in its cycle.
- A note captured onto a task born in the same minute carries no marker; a
  note one minute later does; a note on a legacy (dateless-time) task does.
- Today-created tasks render `+ 19:15`, legacy today-created tasks still
  `+ today`; tooltips carry `at HH:MM`; caret reveals source; copy is exact;
  rollover relabels at midnight.
- Splitting/promoting a line with `_at` keys yields exactly one date-only
  `created`, a clean ID/alias, and no `_at` on reqs.
- `bob-cli-xy` closed first; capture latency within budget with
  before/after numbers; no history rewritten.

## Open questions (with defaults)

1. **Key names `created_at` / `completion_at`?** → Yes. Verbose but
   self-pairing and grep-friendly; the prior rejection of `created_at` was
   for *notes* (where a single datetime key won) — on task lines the Tasks
   cliff forces a second key, so the calculus differs. Fallback: `ctime`/
   `xtime` if Bryan wants shorter source bytes.
2. **Show the time for non-today dates in the label?** → No (tooltip only).
   `+ Dec 8` stays scannable; the mark is for triage, the tooltip for audit.
3. **Completion time on the day-strip / stats?** → Defer; durations are an
   agent/Dataview query away once the bytes exist. Don't build dashboards
   in this bead.
4. **Lone `_at` handling?** → Read as unknown, ignore. Revisit only if it
   ever appears in the wild (writers make it unrepresentable).

## Out of scope

Times in `scheduled`/`due`/`start` (`^task-props-use-time`); backfilling any
history; birth-note stamping; record journals / track mirrors / logs (keep
leads); frontmatter `created:` (Property Card's domain); forking or replacing
the Tasks plugin; a Mac Capture card; task→note demotion.
