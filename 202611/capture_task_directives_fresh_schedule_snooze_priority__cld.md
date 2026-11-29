# Capture task directives: `%f` fresh, and moving `s:` / `z:` / `$` to `%s` / `%z` / `%p`

*Researcher `cld` · 2026-11-29 · bob-cli at `0b5ea0fd` (grammar revision 34), with Bob Mac
Capture and bob-plugins at `origin/master`.*

## TL;DR

- **Yes, build `%f`.** It closes a real gap: a task you have just thought through still
  lands in the next `]s` walk, as NEW (Ready) or as a due NEXT row (Next), and costs a
  pointless Alt+F. The cleanest way to think about it is **"Alt+N at birth"** (`%f`: Next
  plus `[fresh:: today]`) and **"Alt+F at birth"** (`%f0`: Ready plus
  `[fresh:: today]`). Bob already writes this exact line shape: a new task captured with
  `z:19` is born `- [*] #task … [fresh:: D] [created::D] ^id`. `%f` is that same line
  without the Snoozed row.
- **Yes, do the migration**, but treat it as one breaking grammar revision (34 → 35) and
  give every retired spelling a teaching error, as `p:` got. The case for it: one sigil
  answers "how" (the decision `capture-sigils-say-where-what-how` already says so), one
  menu shows every option, one escape (`\%`) covers all of them, the Mac `\` → `%` alias
  makes every option shift-free, `$` no longer needs shell quoting, and prices like
  `Pay Bob $3` stop being read as a priority. The cost: this is the third priority
  spelling in six weeks, and the old markers appear about 110 times across about 20 doc
  pages.
- **I'd adjust the requirements in eight small ways** (§5). The two that matter most:
  1. The new directives belong to **the line whose task they configure**. They are not
     item-wide like `%c`. This keeps today's per-bullet behaviour for list bullets,
     project-note seeds, and multi-target items.
  2. `%f` stamps the task, but **status-deciding markers keep deciding status**. A
     schedule or prerequisite still starts the task Blocked, and only the explicit
     contradiction (`%f0` together with a marker that forces Next) is refused.
- **Completion should come as `directive`-context rows that open one level at a time.**
  The bare `%` menu shows one row per directive. Typing the letter (`%s`, `%p`, `%z`,
  `%f`) expands that directive's choices, and each choice gets a description bob
  computes from the clock and config ("back in NEXT tomorrow, Mon Nov 30"). The Mac
  already renders directive rows, so this needs **no Mac change**. It also fixes a gap I
  found: bob has a `z:` time picker, but the Mac never decodes it, so Mac users have
  never seen it.

The full recommendation is in §8.

---

## 1. What exists today (verified)

Probes ran with the installed `bob` 0.6.0 in a throwaway vault (`BOB_NOW=2026-11-25 12:03`).
Code references are to bob-cli HEAD.

### 1.1 Two marker families answer "how"

| Family | Tokens | Where it is recognized | Scope | Code |
| --- | --- | --- | --- | --- |
| `%` directives | `%c`/`%c<N>`, `%n`, `%t`, `%l` | Either edge of **any** physical line of the item | Item-wide | `src/native/capture_language/directive.rs` |
| Terminal markers | `s:<N>`, `$`/`$<N>`, `z:<when>` (and the retired `p:<N>`) | Trailing token region only, on either side of a trailing route | The line's own task or bullet | `src/native/capture_language/markers.rs` (`extract_terminal_markers`) |

Observed behaviour:

- Any other `%x` at an edge is refused. `Fix sink @jobs %f` gives `` `%f` is not a capture
  directive; write `%c`, `%n`, `%t`, or `%l` ``. That means `%f`, `%s`, `%z`, and `%p` are
  currently errors, not prose, so **no existing draft text changes meaning** when they
  become directives.
- Terminal markers are trailing-only. `s:3 Fix sink @jobs` writes the literal task
  `s:3 Fix sink`.
- Terminal markers are **per line**. A list bullet `- Call the bank s:2 #fix :call-bank`
  schedules that bullet's task. A project-note seed bullet becomes `[?]` when scheduled.
  `@a+x @b+y note s:3` applies to each target. `$<N>` on a `^prj` writes the priority
  inline. Sub-bullets and section bullets also take `[scheduled::]` and `[priority::]`
  (`format_sub_bullet_line` and `format_bullet_line` in `src/native/capture/plan.rs`).
  Roughly 20 planner files read `scheduled_offset`, `priority_level`, or `snooze`.

### 1.2 What new tasks look like now

| Draft | Line written | Walk consequence |
| --- | --- | --- |
| `Fix sink @jobs` | `- [ ] #task Fix sink [created::D]` | NEW tier in today's walk |
| `Fix sink @jobs:fix-sink` | `- [*] #task Fix sink [created::D] ^fix-sink` (**no stamp**) | Today-linked, so out of today's walk; a due NEXT row once it is unlinked |
| `Fix sink @jobs z:19` | `- [*] #task Fix sink [fresh:: D] [created::D] ^fix-sink` (**stamped**) | Snoozed today; NEXT tier tomorrow |
| `Fix sink @jobs s:3` | `- [?] #task Fix sink [created::D] [scheduled::D+3]` | Blocked, then NEW when it returns (unstamped) |
| `Fix sink @jobs s:0` | `- [?] … [scheduled::D]` | Blocked until the next hooks run, though the derived rule says Blocked means "scheduled after today" |

`docs/freshness.md` §5 says `bob capture` never stamps "new tasks on any route". That is
already false for new-task `z:` captures: `snooze::plan_add` raises Ready to Next through
`plan_task_link`, which stamps. The `%f` work should fix the §5 table either way.

### 1.3 What the walk does with a stamp (`docs/freshness.md` §4)

- An unstamped Ready task is `state NEW`, so it is in the **NEW** tier today.
- An unstamped Next task has `lane_due` true (there is no fresh date), so it is a due
  **NEXT** row today. In other words, a plain new Next task would also walk today, just
  in a different tier.
- A Next task stamped today next comes due at `fresh + next_interval` (default 1), which
  means **tomorrow**.
- A Ready task stamped today is `FRESH` until `fresh + interval(t)`. The interval comes
  from `[refresh::]`, then the note's `task_refresh`, then `freshness.interval` (7). It is
  a **ROTTEN** row on that day, and it shows in dash READY immediately instead of NEW.
- A stamped task that was deferred returns as **RESURFACED / TICKLER**:
  `fresh < scheduled ≤ today`, or an `[unblocked::]` recovery. An unstamped one returns
  as NEW. This also changes keep counting: keeps on TICKLER rows count toward the decay
  ladder, keeps on NEW rows do not.
- `upkeep_today` counts stamps made today on tasks whose status is neither `/` nor `*`.
  A `%f0` capture therefore adds one to the `✓ N today` meter.

### 1.4 Completion today

- `capture-complete` at `%` returns `context: "directive"` rows with these fields:
  `token`, `name`, `summary`, `detail`, `disabled_reason`, `replacement`, and
  `cursor_after`. The `%n` detail is already computed live
  (`→ 12:00–12:30 RUNNING · running`). See `src/native/capture_complete/directives.rs`.
- `z:` has its own `snooze` context with event-end, relative, and used-today times
  (`src/native/capture_complete/snooze.rs`). **Bob Mac Capture never shows it.**
  `CaptureCompletionContext(rawContext:)` has no `snooze` case, and `snooze` is missing
  from the panel's `completionNeeds` set. The Mac only tints `z:` spans in the schedule
  hue (`CompletionRowContent.swift:136`; Mac `docs/protocol.md:368`).
- `s:` and `$` have **no completion at all**.
- The Mac directive menu is titled `CAPTURE AS` and renders `token  name`, then the
  summary, then the detail, then any disabled badge.

### 1.5 History and governing decisions

- `p:<N>` became `$<N>` on 2026-10-16 (`df4e1208`), and `p:2` still teaches `$2`.
- Trailing `#` became `%n`, and URL `%`/`@` became `%l`, on 2026-10-31 (`4c011cd7`,
  `feat(capture)!`). There is solid precedent both for moving markers into `%` and for
  teaching-error retirements.
- Governing decisions: `capture-sigils-say-where-what-how` (`%` says how; "reopens when
  Bryan adds a sigil", and this change adds none), `ready-is-freshness-gated` (no
  *automatic* confirmation), `review-walk-is-tiered` and
  `recurring-occurrences-walk-when-due` (the tier rules), `task-lanes-are-sticky` (Blocked
  overrides lanes and there is no hidden pre-block status), `task-decay-is-one-ladder`
  (WIP → Next → Ready/P0 → P1…P4; the `0` in `%f0` reads naturally as P0),
  `mac-capture-is-a-thin-client`, `capture-reserves-clock-tags` (which rejected a `%`
  directive for clocks, an unrelated case), and `bob-cli-releases-ride-a-daily-train`
  (mark the break with `!`).

---

## 2. Is `%f` a good idea?

**Yes, as an explicit per-item gesture.**

Why it is right:

1. **It is a human confirmation, not automation.** Freshness is "the date a human last
   confirmed the task still needs doing as written". Typing `%f` is exactly that. It does
   not violate `ready-is-freshness-gated`, which rejects *automatic* confirmation.
2. **It matches gestures that already stamp.** Alt+N commit stamps and moves the task to
   Next. Alt+F stamps and keeps it where it is. New-task `z:` already stamps. `%f` lets
   you make that decision at capture time instead of twelve hours later in the walk.
3. **The default (Next) is the safe direction.** A `%f` task comes back **tomorrow** in
   NEXT, so nothing disappears for long. `%f0` is the deliberate long leash: back in 7
   days (or the note's `task_refresh`) as ROTTEN.

Risks to name, none of them blocking:

- **"Fresh-washing."** If `%f` becomes reflexive, NEW stops catching hasty captures. Keep
  it opt-in per item: no config default and no draft-wide `@@`-style form in v1. Because
  the default is a one-day leash, the damage stays small.
- **Lane pressure.** `%f` adds to Next, and the `w` mark already flags Next above its
  soft cap. `%f` can also be used to get around the per-note Ready cap
  (`note-ready-cap-counts-the-lane`), since a Next task is outside the Ready lane.
  Showing the lane count in the completion row would make this visible (§4.5).
- **The `upkeep_today` meter counts `%f0` captures.** Accept this (the budget is off by
  default), or file a follow-up so `created == fresh == today` does not count. That fix
  would touch both evaluators under the shared vectors.
- **It needs a decision record and a §5 contract edit.** This is governed behaviour
  ("creation never stamps").

## 3. Is the migration a good idea?

**Yes.** It trades a one-time break for a permanently simpler grammar.

| | `s:3` / `z:1530` / `$2` today | `%s3` / `%z1530` / `%p2` |
| --- | --- | --- |
| Sigil families for "how" | 2 (`%…` plus keyword-colon and `$`) | 1 |
| Discoverability | None for `s:` and `$`; the `z:` picker exists but is invisible on the Mac | One `%` menu lists every option |
| Position | Trailing only (a leading `s:3` silently becomes prose) | Either edge of the task's line |
| Shell | `$2` must be single-quoted | `%p2` is safe unquoted in zsh (`%` is special only to job builtins) |
| Prose collisions | `Pay Bob $3` sets priority 3 unless escaped | Prices are prose (once the teaching window ends, §5 A3) |
| Mac keystrokes | `$2` uses shift; `s:3` and `z:` use shift for `:` | `\p2`, `\s3`, `\z1530`, `\f0` are shift-free through the existing `\` → `%` alias |
| Escape | `\$` (special-cased), no escape for `s:`/`z:` | `\%` for everything |

Costs:

- **Churn.** This is the third priority spelling since 2026-10-16, so muscle memory pays
  twice.
- **Scale.** About 86 mentions in `docs/capture.md` and about 25 more across
  `reference/capture-syntax.md`, `projects.md`, `snooze.md`, the snooze guide,
  `vault-format.md`, `configuration.md`, `compatibility.md`, the glossary page, and the
  clap help. Two glossary strands (`schedule-log`, `snoozed-task`) and one decision
  (`capture-bullets-mirror-the-task-block`) also mention the old forms. Large test
  suites assert them as well.
- **Saved Mac templates.** The shelf at `~/.local/state/bob-cli/capture/templates.json`
  on the Mac may hold `s:`/`$` text. A teaching error makes those fail loudly rather than
  silently, which is acceptable.

### Alternatives I considered

| Alternative | Verdict |
| --- | --- |
| Add only `%f` and keep `s:`/`z:`/`$` | Least churn, but it leaves two grammars for "how" and still no completion for `s:`/`$`. It is the fallback if Bryan wants zero churn this month. |
| `f:` / `f:0` keyword marker | Rejected. It entrenches the colon family, gets no menu, and is more likely to collide with prose. |
| Keep the old spellings as permanent aliases | Rejected. Two spellings mean doubled docs and completion, and it contradicts "one sigil per question". |
| `%f` stamps only, plus a separate lane directive | More orthogonal, but the common case would need two tokens. A new *unstamped* Next task has no use case, since it walks today anyway (§1.3). |
| `%f<N>` covering P-levels (`%f2` = fresh P2) | Rejected. It overloads `%f` with priority; `%f %p2` already says it. |
| Move the new tokens into the item-wide directive lexer | Rejected as the *implementation*. It would break per-line ownership (§4.9). |

---

## 4. Recommended design

### 4.1 The rule users learn

> **`@` says where. `#` names a place or a type. `%` says how.**
> Item directives (`%c %n %t %l`) shape the whole item. Task directives (`%f %s %z %p`)
> configure the task or bullet **their own line writes**, at either edge of that line.

For a one-line capture, which covers most real drafts, the two scopes are identical.
They differ only on multi-line items, and there the task-directive rule matches what
`s:`/`$` already do.

### 4.2 Token grammar

| Token | Meaning | Default and range | Refusals (code, then message) |
| --- | --- | --- | --- |
| `%f` | Fresh **Next**: `[*]` plus `[fresh:: today]` | — | Not a new task: `fresh_needs_new_task` |
| `%f0` | Fresh **Ready (P0)**: `[ ]` plus `[fresh:: today]` | — | `%f1`–`%f9`: `` `%f2` is not a fresh lane: `%f` is Next, `%f0` is Ready; add `%p2` for priority `` |
| `%s` / `%s<N>` | `[scheduled:: today+N]` | `%s` = `%s1` (tomorrow); `%s0` = today; no upper bound beyond the calendar | Leading zeros (`%s03`) and overflow give the existing `scheduled offset is out of range` |
| `%z<when>` | Snooze until a time later today | Shared snooze time grammar: `%z1530`, `%z15:30`, `%z3:30p`, `%z3p`, `%z19`, `%z+45m`, `%z+1h30m` | Bare `%z` is **incomplete** (`` `%z` needs a time today: `%z1530`, `%z3p`, `%z+45m` ``); past, tomorrow, and DST-gap times keep today's messages |
| `%p` / `%p<N>` | Priority level N from config, plus a rolled date and Schedule Log | `%p` = `%p1` | `%p0`: `` `%p0` is a new task's default (P0, Ready); drop it ``; out of range: `` `%p5` is not a configured priority level; use `%p` or `%p1`–`%p4` (P1 high · P2 medium · P3 low · P4 lowest) `` |

All tokens are lowercase only, at most once per line (`duplicate_capture_marker`), and
`\%s3` keeps the literal text. The values and semantics behind `%s`, `%p`, and `%z` are
**byte-identical** to `s:`, `$`, and `z:`. Only the spelling and the position change.

### 4.3 How they compose

Principle: **`%f` always stamps. Its lane is a default.** Markers that decide status
(a schedule, a prerequisite, a link, a snooze) keep deciding it, exactly as they do
without `%f`. Only an explicit contradiction on the same line is refused.

| With | `%f` (Next) | `%f0` (Ready) |
| --- | --- | --- |
| nothing | `[*]` stamped; NEXT tomorrow | `[ ]` stamped; ROTTEN in 7 days |
| `%s<N≥1>` or `%p<N>` | `[?]` stamped; returns **Ready as TICKLER** (Blocked overrides lanes, and there is no pre-block status) | Same |
| `&note:id` (new task with a prerequisite) | `[?]` stamped; returns as TICKLER through `[unblocked::]` | Same |
| `:id` link (`@r:id`) | `[*]` linked, stamped (a no-op in walk terms) | **Refuse** `fresh_lane_conflict`: `` `%f0` keeps it in Ready, but `:fix-sink` links it Next today; drop the `0` `` |
| `%z<when>` | Same line as plain `%z` (which already stamps) | **Refuse** `fresh_lane_conflict` |
| `*note:id` where the target is Next or WIP | Next (`max(%f, inherited)`) | **Refuse** `fresh_lane_conflict` (the inherited Next would override the explicit 0) |
| `#type`, `%c`, `%t` rows, list bullets, project-note seed bullets (`- T ^id`, `- T :id`), `<` merge-in target | Allowed, per line | Allowed, except `- T :id`, which is refused |
| Existing task (`@r+id`, solo `@r:id`, `^r:id`, `!`, an existing `&`/`*` owner) | **Refuse** `fresh_needs_new_task`: `` `%f` marks a new task fresh; `@jobs+fix-sink` adds to an existing task — press Alt+F on it `` | Same |
| A bullet, sub-bullet, `%n` note, record, notebook, bare-URL reference, session operator, or new `^prj` (v1) | **Refuse** `fresh_needs_new_task`, naming what the item writes instead | Same |

`%s`, `%p`, and `%z` keep today's combination rules: `%s` wins the date over `%p`; `%z`
refuses with `%s`, `%p`, a Pomodoro name, session operators, and `!`; `%z` still works on
existing tasks.

### 4.4 Retired spellings

Each retired spelling gets a teaching error in exactly the positions where it used to
be recognized, so a stale draft never silently writes a junk task like
"Fix sink s:3":

- `s:3`: `` `s:3` is retired; write `%s3` to schedule 3 days out (a bare `%s` means tomorrow) ``
- `z:1530`: `` `z:1530` is retired; write `%z1530` to snooze until 15:30 ``
- `$2`: `` `$2` is retired; write `%p2` for priority level 2 (a bare `%p` means `%p1`), or `\$2` to keep the amount ``
- `p:2` now teaches `%p2` instead of `$2`.

`capture-parse` reports these as `retired_schedule_marker`, `retired_snooze_marker`,
`retired_priority_marker` (the existing code), and so on, so the Mac shows them inline
while you type.

### 4.5 Completion: opening one level at a time, with descriptions bob computes

All rows stay in the existing `directive` context, so **the current Mac renders them
unchanged**. Name and summary become owned strings internally (`DirectiveCandidate.name`
and `summary` are `&'static str` today), and the wire format does not change.

**Bare `%`** shows one row per directive. A task-creating item shows these (the
URL-only `%l` row appears as today):

```text
CAPTURE AS
%c  Clip            Paste clipboard content
%n  Pomodoro note   Add a note to a Pomodoro           → 12:00–12:30 RUNNING
%t  Template        Expand this draft once per row
TASK
%f  Fresh           Reviewed now · Next — walks again tomorrow
%s  Schedule        Tomorrow, Mon Nov 30 — %s3 for three days
%z  Snooze          Later today — pick a time
%p  Priority        P1 · high — rolls a date 2–7 days out
```

Accepting a row inserts its default token (`%f`, `%s`, `%p`), which is already valid. For
`%z`, it inserts `%z` with no trailing space. The draft is then incomplete, so the next
parse reports `needs: ["directive"]` and the time choices open by themselves. An optional
additive `group` field (`capture_as` / `task`) gives a newer Mac the `TASK` header; an
older Mac shows everything under `CAPTURE AS`, which still reads acceptably.

**`%f`** (the dates assume a Sunday, Nov 29 capture):

```text
%f   Fresh · Next    Skip today's walk — back in NEXT tomorrow, Mon Nov 30   Next 9/15
%f0  Fresh · Ready   Skip the walk for 7 days — back in ROTTEN Sun Dec 6
```

The detail line is computed from the actual config and destination:

- `next_interval`; `false` gives "Next isn't walked".
- The routed note's `task_refresh` and `freshness.interval`.
- The other markers on the line, for example "`%s3` blocks it until Wed Dec 2; it
  returns Ready as a TICKLER, not NEW".
- Optionally, the current Next count against its soft cap.

**`%s`** (choices labelled by weekday, so you get weekday ergonomics without new
grammar):

```text
%s    Tomorrow     Mon Nov 30 · starts Blocked, back as NEW
%s2   Tuesday      Dec 1
%s3   Wednesday    Dec 2
%s4   Thursday     Dec 3
%s5   Friday       Dec 4
%s6   Saturday     Dec 5
%s7   Next Sunday  Dec 6
%s14  In 2 weeks   Sun Dec 13
%s30  In 30 days   Tue Dec 29
```

A typed number is echoed exactly as the first row (`%s10` gives `Wed Dec 9`). When `%f`
is on the line, "back as NEW" becomes "back as TICKLER". When `%p` is on the line, the
detail says "`%s` sets the date; `%p2` still writes P2".

**`%p`** (rows come from the priority config; with no config they are disabled, with
today's reason):

```text
%p1  P1 · high     2–7 days     rolls Tue Dec 1 – Sun Dec 6 · 🎲 Schedule Log
%p2  P2 · medium   8–30 days    Mon Dec 7 – Tue Dec 29
%p3  P3 · low      31–90 days   Wed Dec 30 – Sat Feb 27
%p4  P4 · lowest   91–365 days  Sun Feb 28 – Mon Nov 29 2027
```

**`%z`** reuses `snooze::candidates` unchanged and maps each one to a full token, with
the replacement still a literal HHMM:

```text
%z1300  13:00   after Yogi interview
%z1233  12:33   +30m
%z1303  13:03   +1h
```

This also finally gives Mac users the snooze time picker, with no new Mac context.

**Disabled rows teach.** Each row on an item where it cannot apply carries the same
message the refusal would print. For example, on `@jobs+fix-sink` the `%f` row reads
"adds to an existing task — press Alt+F on it".

### 4.6 Wire contracts (additive, except for the grammar bump)

- **`capture-parse` spans** keep their *semantic* kinds: `%s3` is a `schedule` span,
  `%p2` a `priority` span, and `%z1530` a `snooze` span. An older Mac therefore tints
  them correctly with no change. `%f` is a new `fresh` span with `lane: next | ready`.
  An older Mac draws it neutral; a newer one can use the freshness-mark hue.
- **The capture result** gains additive `fresh: "YYYY-MM-DD"` and
  `fresh_lane: "next" | "ready"` fields. `status_name` already exists.
- **Human output**, for example:

  ```text
  ok captured · Next · fresh  jobs.md
    - [*] #task Fix sink [fresh:: 2026-11-29] [created::2026-11-29]
  ```

- `grammar: 35`, shipped with a `feat(capture)!` commit on the release train.

### 4.7 Implementation architecture

Make the new tokens **a spelling swap inside the existing per-line terminal-marker
extractor** (`markers.rs`), extended to the line's leading edge. Do **not** add them to
the item-wide `directive.rs` resolver.

- `extract_terminal_markers` recognizes `%s…`, `%p…`, and `%z…`, and fills the **same**
  `TerminalMarkers` fields (`scheduled_offset`, `priority_level`, `snooze`). The roughly
  20 planners downstream (project notes, list bullets, multi-target items, `^prj`,
  sub-bullets, the transfer flow) keep working without edits. Add a `fresh: Option<FreshLane>`
  field next to those.
- `directive.rs` learns these four letters as **known tokens owned by the line**. It
  stops reporting them as `unknown_directive` and keeps them out of item-wide
  resolution. Its menu still offers them.
- The old `s:`, `$`, and `z:` branches become `ExtractedTerminal::Retired`, as `p:`
  already is.
- **Planner for `%f`:** choose the base status before `capture_task_status`, with
  `[*]` for `%f` and `[ ]` for `%f0`; a schedule still yields `[?]`. Then call
  `freshness::placement::stamp_fresh` as the **last** transformation of the new line,
  after the `#type` marker and the block ID. This follows the §5 placement rule, and it
  produces exactly the line `z:` writes today.
- Update `is_trailing_transparent` (which lets `&`/`*` runs see past markers), the
  `\` → `%` rewrite positions, and the `%c`-only "clip directive" checks the Mac relies on
  (`reportsClipDirective` stays correct because `%s` is not a `directive` span).

### 4.8 The Mac

No change is required. The rows, spans, and errors all arrive through existing shapes.
Optional polish for a later Mac phase (the macOS CI gate applies):

- A `fresh` tint.
- The `TASK` group header.
- Updating `docs/protocol.md` and `docs/keyboard.md` for `%z`.
- Probably removing the now-dead `z:` notes.

### 4.9 Docs, memory, and decisions

- **Contracts:**
  - `docs/capture.md`: the grammar table, "Scheduling and priority", the snooze
    section, the directives table, and "`p:` is retired".
  - `docs/reference/capture-syntax.md`.
  - `docs/freshness.md` §5: `bob capture` stamps a new task carrying `%f`/`%f0` and a
    new-task `%z`.
  - `docs/snooze.md` and its guide.
  - `docs/projects.md`, `vault-format.md`, `configuration.md`, `compatibility.md`.
  - The clap help.
- **Memory** (through `/sase_memory_write`):
  - Glossary `schedule-log` (`$<N>` → `%p<N>`).
  - Glossary `snoozed-task` (`z:` → `%z`).
  - Glossary `task-freshness` ("creation never stamps" gets the `%f` exception).
  - Glossary `capture-alias` examples, if needed.
- **Decisions:**
  - A new record, **"Capture task properties are line-owned `%` directives"**, partly
    superseding `capture-sigils-say-where-what-how` (its directive list).
  - **"`%f` confirms a task at birth"**, partly superseding the §5 "creation never
    stamps" contract and linking `ready-is-freshness-gated`.

---

## 5. Requirement adjustments (called out)

| # | Your requirement | My adjustment | Why |
| --- | --- | --- | --- |
| A1 | New directives work like `%` directives | They are **line-owned**: they configure the task their own line writes, at either edge of that line, not item-wide like `%c` | Keeps today's per-bullet behaviour for list bullets, project-note seeds, and multi-target items, and keeps all ~20 planners unchanged |
| A2 | `%f` = Next, `%f0` = Ready | `%f`'s lane is a *default*: a schedule, prerequisite, or `%p` still starts it Blocked (it returns Ready as TICKLER); only `%f0` plus a marker that forces Next (`:id`, `%z`, `*` to a Next/WIP target) is refused | Blocked overrides lanes and no pre-block status is stored (`task-lanes-are-sticky`); `@r:id s:3` already lets the schedule win over the link's Next |
| A3 | Migrate `s:`/`z:`/`$` | Retire them with **teaching errors**, and re-point `p:` at `%p`. Optionally lift the `$` teaching error after a few weeks so trailing prices become prose | Silent fallback would write junk tasks; this follows the `p:` precedent |
| A4 | `%p<N>` | `%p0` refuses with a teaching message, and `%f1`–`%f9` refuse, pointing at `%p` | One way to say each thing; `0` means P0 everywhere |
| A5 | `%z<Z>` | Bare `%z` is **incomplete** (it opens the time picker) and has no default, unlike `%s`/`%p` | A snooze time has no natural default |
| A6 | "Excellent completion" | Deliver choices as `directive`-context rows that open one level at a time, with live descriptions; no new completion context | Zero Mac changes, and it fixes the Mac's missing `z:` picker as a side effect |
| A7 | `%f` only on new tasks | Yes, and v1 excludes a new `^prj` (project creation) | `^prj` review is the PROJECTS tier with its own semantics; revisit if wanted |
| A8 | (none) | Ship everything as **one** grammar revision (35) | One break, one release note, and the docs only churn once |

## 6. Side findings (not required, worth a look)

1. **`docs/freshness.md` §5 is out of date.** New-task `z:` captures are stamped; the
   doc says new tasks never are. Fix it in the same change.
2. **The Mac never shows bob's `z:` time picker.** Its context set lacks `snooze`. A6
   makes this moot.
3. **`s:0` starts `[?]`** even though the derived Blocked rule needs `scheduled > today`;
   the hooks flip it to `[ ]` within 15 minutes. This is documented as intentional, so
   keep parity in `%s0` unless Bryan wants Ready.
4. **New `:`-linked tasks are not stamped, but new `z:` tasks are.** This is harmless,
   because both walk tomorrow, but it is an inconsistency to settle in the new decision
   record.

## 7. Open questions for Bryan

1. Should the `$` teaching error be permanent, like `p:`, or should it expire so that
   `Pay Bob $3` becomes prose?
2. Should `%f` show the Next lane count, such as `Next 9/15`, in its completion row? It
   needs a cheap cached lane count.
3. Should `%f0` captures count toward `upkeep_today` (the `✓ N today` meter)?
4. Should `%f` ever be allowed on a header line (`@home %f` above bullets) to apply to the
   whole list? I'd defer this, to protect NEW.

## 8. Recommended solution

Ship one breaking grammar revision (35) in bob-cli, followed by optional Mac polish:

1. **Grammar.**
   - Add the line-owned task directives `%f`/`%f0`, `%s[N]`, `%z<when>`, and `%p[N]`,
     recognized at either edge of the line whose task they configure.
   - Implement them inside the existing terminal-marker extractor so every downstream
     planner is unchanged.
   - Retire `s:`, `z:`, and `$` with teaching errors, and point `p:` at `%p`.
2. **`%f` semantics.**
   - `%f` gives `[*]` and `%f0` gives `[ ]`, each stamped `[fresh:: today]` through
     `stamp_fresh` as the last line transform ("Alt+N / Alt+F at birth"). The result is
     the same line a new-task snooze writes today.
   - Schedules, prerequisites, and links keep deciding status.
   - Refuse only `%f0` combined with a marker that forces Next, and `%f` on anything
     that is not a new task, each with a teaching message.
3. **Completion.**
   - Use `directive`-context rows that open one level at a time: the families at bare
     `%`, then each directive's choices after its letter.
   - Every row carries a description bob computes for this draft (dates, intervals,
     return tier, P-level windows, meeting ends) and a disabled reason that matches the
     refusal text.
   - No Mac change is needed.
4. **Contracts and records.**
   - Use semantic span kinds (`schedule`, `priority`, `snooze`, plus the new `fresh`),
     the additive `fresh`/`fresh_lane` result fields, and `grammar: 35` shipped as
     `feat(capture)!`.
   - Update the docs listed in §4.9, the three glossary strands, and the §5 freshness
     table.
   - Write two decision records: line-owned `%` task directives, and `%f` confirming a
     task at birth.
5. **Later.**
   - Mac polish (a `fresh` tint, a `TASK` header, protocol docs) behind macOS CI.
   - Optionally lift the `$` teaching error and decide the `upkeep_today` treatment.

Suggested phases for a `/sase_plan` epic:

1. Lexer, extractor, and retirements.
2. The `%f` planner, the freshness contract, and the decision records.
3. Completion rows and their descriptions.
4. The docs and glossary sweep.
5. Optional Mac polish.

Land phases 1–3 on the same release day so the break ships once.
