# Gap Notes: research, critique, and a recommended design

*Researcher: cld · 2026-12-02 · scope: bob-cli, bob-plugins, bob-mac-capture, Bob vault*

## TL;DR

- **Build it.** Gap Time already tells Bryan *how much* of each day went
  unrecorded: about 8 hours a day over the last 14 closed days. It never says
  *why*. A one-line, reusable reason turns that number into something he can
  diagnose. The vault shows the need directly: the 2026-12-01 reflection reads
  "Gap time is a big problem!", and today's headline reads "<=4 hours of gap time!".
- **Keep the core of the request.** That means an optional prompt, completion
  from earlier notes, a `## Gaps` H2 at the bottom of the daily note, a mark on
  every noted gap, and a glossary term.
- **Change these parts** (each is called out in §4):
  1. Ask when a gesture *settles* a gap (a start), not only on close. Bryan's
     own `^gap-notes` task says "whenever **starting** a pomodoro that would
     cause a gap".
  2. Ask only about gaps of **15 minutes or more** (configurable).
  3. Ask **after** the close or start has been written, so the prompt never
     blocks it.
  4. Ask **once per gap**.
  5. **Pin** each note to a clock minute (`- **1115** lunch`) and derive its
     gap at read time. Do not store the range.
  6. Provide completion as a new **Log Recall `gap` kind**, not a new engine.
  7. Make **adding a note later** (to a gap that was skipped or missed) a
     first-class path, not an afterthought.
- **The visual mark** is a small ring (`◦`) on the gap's hairline, in the same
  "thread and beads" language every day ribbon already uses. Wherever a single
  gap is shown, it gets a ring, and its note appears in the tooltip or row.
- **The glossary term** is **Gap Note**; the draft is in §5.1.

---

## 1. What already exists

Gap notes go on top of a lot of existing machinery. The design is mostly
"connect the existing parts".

| Fact | Evidence |
| --- | --- |
| Gap Time is computed from the ledger when it is read, and nothing is stored: "no gap rows, no `gap::` keys, no frontmatter counters". The day span runs from the first timed session to the last. Gaps are maximal uncovered intervals. An open gap (last end → now) counts only once a later session brackets it. | `bob-cli:docs/gap-time.md`; `decisions:gap-time-is-read-from-the-ledger` |
| One serializer emits the `day_span` block used by every surface. Gap segments carry `start/end/minutes/rank/labelled/fill`. | `bob-cli:src/native/day_span/schema.rs`; `compute.rs:144` (`GapInfo`) |
| **A clock-pin resolver already exists.** `x=~HHMM` names "the uncovered stretch containing that minute". It survives renumbering, and when the minute is occupied it reports the nearest stretch on each side. | `bob-cli:src/native/day_span/stretch.rs:120` (`resolve_clock_pin`); `decisions:gap-fill-tokens-pin-the-clock` |
| A **late close keeps the planned end**. `x` at 09:50 on `0900-0925` writes `0900-0925` and reports "ran 25m over", so the overrun becomes the open gap. An early or on-time close rounds up to the next 5-minute boundary and leaves no gap. | `bob-cli:src/native/capture_pomodoro_close/ledger.rs:187` (`close_timing`: `remaining < 5` returns the planned span) |
| `OPEN_HINT_MINUTES = 15` is the size at which Bob starts showing the fill hint for an open gap. Gaps of 5+ minutes are numbered. Gaps of 30+ minutes in the top 3 get a duration label. | `schema.rs:14`; `docs/gap-time.md` §Definition |
| **Log Recall** gives Schedule/Work/Rotten/Cancel prompts a "USED BEFORE" band. It is derived from the vault (`bob logs list`), ranked by frecency with a 7-day half-life and exact > prefix > word > substring tiers, kept in step by test vectors shared between Rust, JS, and Swift, and already built into both clients. | `bob-cli:docs/log-recall.md`; `bob-plugins:…/bob-navigation-hotkeys/src/184-log-recall-band.js` (kinds are a closed set at `:3-8`); Mac `LogRecallState`/`LogRecallRanking` |
| **`## Snoozed` is an exact precedent for a section bob writes in the daily note.** It sits after the ledger, holds column-0 `- **HHMM** …` rows sorted by time, carries child notes along when rows move, reports malformed rows without failing, and has a JS "twin" of its grammar that runs the shared vectors. | `bob-cli:docs/snooze.md` §Row grammar; `src/native/snooze/plan.rs:957`; `bob-plugins:…/block-id-prompt/src/091-snooze-rows-twin.js` |
| **In Obsidian, closes and starts are text edits with no `bob` call.** Ctrl+Enter runs `completeActivePomodoroTask` and then `finalizeClosedTasks` (successor offers). `se<X>`+Tab is a snippet expansion. | `bob-plugins:…/task-status-cycler/src/170-plugin-pomodoro.js:279-500` (`:492`); `…/bob-ledger-tools/src/300-plugin-vim-and-snippets.js:295-332` |
| The Obsidian ribbon copies only the segment fields it knows about, so new fields are dropped until added. Clicking a gap copies its `x=~HHMM` fill (today only). | `bob-ledger-tools/src/239-plugin-day-ribbon-model.js:233-250`, `:289-318` (dedup key); `239-plugin-day-ribbon-render.js:469-497` |
| **Mac Capture always hides after a successful write** (`completeSubmit` calls `panelDismisser()`). Every existing card (Pull-In, Move, Mail Close) runs before the write. The only "stay open after a write" flow is Event note mode. | `bob-mac-capture:Sources/BobMacCapture/CapturePanelModel.swift:21163`/`:21291`; `GcalNoteSession.swift:768-816` |
| The Mac ribbon is read-only by decision ("no clicks"). It decodes `day_span` with `decodeIfPresent`, so additive fields are safe, but it rejects any `version` other than 1. | `decisions:idle-capture-shows-day-ribbon`; `CaptureAgendaDaySpan.swift:237-284`, `:439-442` |

The decisions that govern this feature:

- `gap-time-is-read-from-the-ledger`
- `gap-fill-tokens-pin-the-clock` and `named-clock-pins-record-their-placeholder`
- `idle-capture-shows-day-ribbon`
- `mac-capture-is-a-thin-client`
- `task-log-entries-are-stamped-at-write` (the Log Recall input format)
- `capture-sigils-say-where-what-how`
- `private-event-notes-beat-google-per-field`, whose rejected alternatives are
  instructive: "Capture grammar is for tasks", and journals are kept for
  identities that have no note to live in.
- `q-and-ctrl-bracket-mirror-esc`
- `bob-cli-releases-ride-a-daily-train`

## 2. What the data says

All figures are read-only `bob stats show -a -g day -f json` output from this
vault.

**The last 14 closed days (2026-11-18 → 2026-12-01):** 145 gaps, 6,735 gap
minutes, or about **8h 01m of Gap Time per day**.

| Prompt threshold | Prompts per day | Share of gap minutes covered |
| --- | ---: | ---: |
| ≥ 5 min (every numbered gap) | 10.4 | 100% |
| ≥ 10 min | 8.6 | 98.2% |
| **≥ 15 min** | **7.3** | **95.4%** |
| ≥ 20 min | 6.4 | 92.5% |
| ≥ 30 min | 4.8 | 85.1% |
| ≥ 60 min | 2.8 | 68.5% |

**A worked example: 2026-12-01.**

- Day span 07:55–19:30 (11h 35m), 4h 30m tracked (39%), 7h 05m of Gap Time in
  13 gaps.
- Eight gaps are ≥ 15 min, and they hold 6h 35m of the 7h 05m:
  - 08:45–09:10 (25m)
  - 09:45–10:05 (20m)
  - 10:35–10:55 (20m)
  - 11:15–13:15 (2h)
  - 14:15–14:50 (35m)
  - 15:15–15:45 (30m)
  - 15:55–17:55 (2h)
  - 18:05–18:30 (25m)
- The two 2-hour gaps decide the day. Both sit between a session that closed
  and the next one that started. If those closes happened on time, the
  **close** leaves a 0-minute open gap and only the next **start** knows the
  gap was 2 hours. A prompt that fires only on close would never ask about the
  two gaps that matter most.

## 3. Critique: is this a good idea?

**Yes, and it fits the system well.**

- Gap Time was designed on purpose to be neutral ("absence of a session record,
  not evidence of idleness"). Neutral numbers don't change behaviour; reasons
  do.
- Completion that steers Bryan toward reusing a small vocabulary ("lunch",
  "school pickup", "Slack", "nap") makes notes *aggregatable*. A week then shows
  where gap time went, not only how much there was. That aggregate is the real
  payoff (§5.8). The prompt is just the cheapest way to collect the data.
- The daily `summary` is drafted by an agent from `bob periods brief`. Notes on
  the largest gaps give that summary its missing "why".

**Risks I would design against:**

1. **Prompt fatigue.** "Whenever" means about 10 prompts a day. Even at ≥ 15 min
   it is about 7. Mitigations:
   - ask after the gesture, never before it;
   - skipping takes one key (blank Enter or Esc);
   - ask once per gap;
   - make the threshold configurable, with `off` available.
2. **A judgmental tone.** The Gap Time visual rules say "no red, no hatch, no
   shame, and no score". The prompt must ask "What filled it?", not "Why the
   gap?", and it must never use warning styling.
3. **Overlap with fills.** "Lunch" could be a gap note or an off-clock fill
   (`x=lunch~1115=* @love:lunch`). They are different things:
   - a **fill** turns gap into tracked off-clock time and changes the measure;
   - a **note** explains time that stays a gap.

   Both are valid. The card should show the fill token next to the note field
   so the difference teaches itself.
4. **Notes drifting from geometry.** Gaps are derived and change shape whenever
   the ledger changes. A note that stores a *range* goes stale. One pinned to a
   *minute* (as fills already are) stays meaningful (§5.2).
5. **Three repos for one feature.** This follows the thin-client rule: bob-cli
   lands first with the whole contract, then the plugins and the Mac app add
   presentation.

**Would I take a different approach?** I would keep the same spirit but change
five things:

1. **Ask when the user returns.** That is the start, or a late close.
2. **Pin notes; never store ranges.**
3. **Reuse Log Recall** for completion.
4. **Let the user annotate any gap later.** Annotating is as important as the
   prompt.
5. **Build toward "where the gaps went".**

I considered and rejected a pure "batch review" alternative: no prompts, and
annotation of yesterday's gaps during morning review. Recall a day later is
much worse. The ghost rows in §5.7 still support that habit as a complement.

## 4. Requirement adjustments (explicit)

| # | Bryan asked | I recommend | Why |
| --- | --- | --- | --- |
| A1 | Prompt "whenever closing a pomodoro that would result in a new gap" | Prompt after **any session gesture that leaves or settles a gap**: a late close (`x`, Ctrl+Enter, `Nx`), any start (`=`, `=name`, link starts, `se<X>`+Tab), `x =`, and tail `x=` records. Don't prompt for clock-pinned fills or for resizes and shifts. | An on-time close leaves a 0-minute gap. A gap becomes Gap Time only when a later session brackets it. Bryan's own `^gap-notes` task says "whenever **starting**". On 12-01 the two biggest gaps can only be caught at a start (§2). |
| A2 | Every new gap | Only gaps ≥ **`gaps.note_prompt`**, default **15 min** (`off` disables). | 7.3 prompts a day still cover 95% of gap minutes. 15 is already Bob's `OPEN_HINT_MINUTES`. |
| A3 | "Prompt the user" (timing unspecified) | Prompt **after the write lands**. Esc or blank Enter skips. The close or start never waits on the note. | The note is optional, so it must not hold the main gesture hostage. A pre-write card's Esc cancels the whole capture (the Pull-In precedent), which would be surprising here. |
| A4 | (implicit) | **Ask once per gap.** A skip silences that gap on that client for the day, unless it later grows by at least the threshold. | A late close followed by a start would otherwise ask about the same gap twice. |
| A5 | H2 "Gaps" at the bottom | **Accepted.** Rows are `- **HHMM** text`, pinned to a minute, with the gap derived at read time. The section is created at the end of the note when it is first needed. | Same pin semantics as `x=~HHMM`. Robust to ledger edits. Readable raw. |
| A6 | "Excellent completion" from previous notes | A new Log Recall kind **`gap`** (both clients already have the band), plus a **time-of-day affinity** so "lunch" leads at 13:15. | One ranking engine, already tested, already in both clients. |
| A7 | Mark noted gaps "anywhere gaps are shown" | Ring every surface that draws **individual** gaps. Surfaces that show only totals (quarter/year span bars, `[GAPS …]`, the menu bar) have nothing per gap to mark; at most they show a count. | Avoids putting meaningless decoration on aggregates. |
| A8 | (not asked) | **Add later-annotation paths:** clicking a ribbon gap opens the gap card, `## Gaps` shows ghost rows for unnoted gaps, `bob gaps note`, and an optional Mac "Gap note mode". | Every skipped gap and every gap from before this feature would otherwise be impossible to annotate. |
| A9 | (not asked) | Notes **never** change Gap Time, coverage, Worked, or sessions. The card shows the fill token for when Bryan wants the time recorded as a session instead. | Keeps `gap-time-is-read-from-the-ledger` intact and makes the note/fill difference visible. |

## 5. Design

### 5.1 Glossary term: **Gap Note** (draft strand)

> **Gap Note** — *aka noted gap, gap reason*
>
> One short line Bryan writes about a gap in a day's [[gap-time]]: what filled
> an uncovered stretch between sessions. It is a column-0 row
> `- **HHMM** TEXT` in the daily note's `## Gaps` section. The row is pinned to
> a clock minute the way an `x=~HHMM` fill is: it names the uncovered stretch
> containing that minute, and bob derives that stretch from the ledger at read
> time. Several notes may pin one long gap; each owns the time from its pin to
> the next. A note never changes Gap Time, coverage, Worked, or any
> [[pomodoro]]. It explains absence; recording the time as a session is a
> fill. A pin that a later session covers is *covered*: it is kept and shown
> muted, never moved.
>
> After a start or a late close leaves or settles a gap of at least
> `gaps.note_prompt` minutes (default 15), Bob offers one optional prompt,
> with USED BEFORE completion from the Log Recall `gap` kind. Noted gaps wear
> a ring (`◦`) on every day ribbon. Not a [[note-bullet]], a Pomodoro note
> (`%n`), a private event note, an [[event-ack]], or an off-clock fill.

On the name:

- Keep **Gap Note**. It is Bryan's word, and the "X note = short authored text"
  pattern already exists (private event note).
- Don't call the visual mark a "knot". Mac Capture already uses "knot accent"
  for the relation `~` sigil (`docs/reference/mac-capture/relationship-pickers.md:179`),
  and 🪢 is a machine-text marker in Log Recall.
- The ring is described as the *head of the note's clock pin*, so data and
  visual share one image.

### 5.2 Where gap notes live: `## Gaps` in the daily note

**Raw Markdown.** This is what Bryan, git, Dataview, and every other tool see:

```markdown
## Gaps

- **0845** coffee with Sam
- **1115** lunch + school pickup
	- Abby's car was in the shop
- **1515** Slack rabbit hole
- **1555** nap
```

**Grammar.** This mirrors `## Snoozed` on purpose.

- **Section.** The section is the first `## Gaps` H2. It ends at the next `## `
  heading or at end of file. Parsing skips fences and frontmatter.
- **Creation.** Writers create `## Gaps` at the **end of the note** when it is
  first needed, after `## Snoozed` if present. Since Snoozed is inserted right
  after `## Pomodoros`, Gaps stays last either way.
- **Row shape.** A row is `- **HHMM** TEXT` at column 0.
  - Readers accept `HH:MM` and `H:MM` inside the bold; writers normalize to
    `**HHMM**`.
  - TEXT is one non-empty line of inline Markdown. `[[links]]` are allowed.
    The limit is 200 characters, matching Log Recall.
- **Children.** Child bullets are authored details. They travel with the row
  and are ignored by geometry and by recall.
- **Order.** Writers keep rows sorted by pin; ties keep file order.
- **Errors.** Malformed rows, indented row-like text, and rows inside fences
  are reported (`malformed`, `indented`) and never acted on.
- **Duplicates.** Two rows with the same pin: writers replace in place, and
  readers attach both and warn `duplicate_pin`.

**What a note attaches to.** This is decided at read time, on the same
snapshot as the `day_span`:

1. **Inside a gap.** If the pin lies in a gap `[start, end)`, the note
   attaches to that gap. Its **slice** runs from the pin to the next pin in the
   same gap, or to the gap's end. The first note's slice also takes in the gap's
   head. This partition is what makes "minutes per note" well defined (§5.8).
2. **Inside today's open gap.** The note attaches to the live open gap. When
   the next session starts, the same pin lands inside the settled gap, so there
   is no re-prompt and nothing to migrate.
3. **Covered.** If the pin lies inside a session, the note is `covered`. It is
   kept, reported with the covering session ("covered by BUILD 09:00–09:30"),
   shown muted, and excluded from ribbon rings. **Bob never moves a pin.**
4. **Outside.** If the pin lies before the span's start or after its end (an
   open tail on a past day that was never bracketed), the note is `outside`.
   It is kept and shown muted.

**Why a pin and not a range.**

- A range written at prompt time is wrong the moment the gap changes: an open
  gap keeps growing until the next start, a fill splits the gap, or a hand edit
  shifts an edge.
- A pin is the same key Bryan already sees everywhere:
  - `~1115 gap 1115-1315 · whole 2h 00m` in the capture picker;
  - `x=~1115` as the fill token;
  - `Gap 11:15–13:15` in the tooltip.
- Derived extents are painted next to each row (§5.7), so readability in
  Obsidian is not lost.
- Source mode still reads naturally: "at 11:15 — lunch + school pickup".

**Other homes considered:**

| Alternative | Verdict |
| --- | --- |
| Child bullet under the next Pomodoro (`- ┄ coffee`) | **Rejected.** Pomodoro children are Task Links and Work Logs, and session operators rewrite them. It also has no home for an open gap and breaks when rows move or merge. |
| Gap rows interleaved in `## Pomodoros` | **Rejected.** Column-0 rows in that section are sessions to every parser (bob, plugins, Dataview). This would be the riskiest grammar change possible. |
| Frontmatter map `gap_notes: {"1115": "lunch"}` | **Rejected.** Ugly in Properties, risky to merge, and it competes with the `intentions`/`summary` writers and their fingerprints. |
| Per-host journal `.bob/gaps/<host>.jsonl` | **Rejected.** Not visible or editable in Obsidian, not queryable with Dataview, and it fails "easily accessible". Journals are for preferences (themes, relations) and for identities with no note to live in (gcal notes). |
| A note file per gap or per day | **Rejected.** Too heavy for one line. |
| **`## Gaps` H2, pinned rows (recommended)** | Vault-native, greppable, Dataview-able (`file.lists` where `meta(L.section).subpath = "Gaps"`), git-synced, and fixable by hand. Log Recall derives from it for free. |

**The decision wording needs a small amendment.**
`gap-time-is-read-from-the-ledger` and `docs/gap-time.md` say Bob "writes no
gap rows". Gap notes are authored annotations that carry **no geometry and no
counters**: no end, no minutes, no `gap::` key. They therefore keep the spirit
of that decision. The letter should still be clarified by a new decision record
(§7) so a future reader doesn't take `## Gaps` for persisted Gap Time.

### 5.3 When bob asks: the offer rule

Bob decides; clients only render (`mac-capture-is-a-thin-client`, and "clients
may not recompute interval math" in `gap-time-is-read-from-the-ledger`).

**The rule.** After a gesture writes, take the sessions it *touched* and the
post-write `day_span` for **today**. Build one candidate per touched session:

- **Started** (`=`, `=name`, link starts, `se<X>`+Tab): the uncovered stretch
  that **ends at its start**. This is the gap the start just settled.
- **Closed** (`x`, `Nx`, Ctrl+Enter): the live **open gap starting at its
  end**, if there is one. This is what a late close leaves behind.
- **Recorded at the tail** (`x=`, `x=3`, `x=name`): the stretch that **ends at
  its start**.

Keep a candidate only if it has at least `gaps.note_prompt` minutes and no note
pinned inside it. Offer the one with the latest end (the open gap counts as
ending now). **There is at most one offer per gesture.**

| Gesture | Gap effect | Offer? |
| --- | --- | --- |
| `x` / Ctrl+Enter on time or early | open gap starts at about 0 min | No; the next start will ask |
| `x` / Ctrl+Enter late ("ran 25m over") | 25-min open gap since the planned end | **Yes** (open gap) |
| `Nx` sized close shorter than elapsed time | open gap since the sized end | **Yes** if ≥ threshold |
| `=`, `=name`, `^r:id=`, `se<X>`+Tab after an absence | brackets the stretch before → settled gap | **Yes** if unnoted |
| `x =` (or `x`, blank line, `=`) | late close plus bracket | **One** offer (the latest) |
| `x=` / `x=3` recorded at the tail | brackets the stretch before the record | **Yes** |
| `x=~HHMM` clock fill, `x=…s` placed record | shrinks or splits a gap | **No.** This is after-the-fact accounting. Bob **warns** if the fill covers a noted pin. |
| `+N` / `-N` / `++N` / `--N` | moves the running session's edges | No |
| Hand edits, `bob gcal sync`, reconcile settling events | anything | No (nobody is at the keyboard for that gesture) |

**Once per gap.** Each offer carries a stable `key` of `YYYY-MM-DD@HHMM`, where
the pin is the stretch start. That key is the same whether the gap is open or
settled.

- Clients keep an in-memory `dismissed[key] = minutes` for the day.
- They re-offer only if the gap has since grown by at least the threshold.
  Example: Bryan skips a 6-minute overrun, then is away for another hour.

Keeping dismissals in client memory (not in the vault or a journal) keeps the
vault clean. The cost is that two clients may each ask once about the same
skipped gap, which is acceptable and should be documented.

### 5.4 The prompt

**Shared anatomy** (Obsidian modal and Mac step). It is one small card, quiet
and in the ribbon's language:

```
╭────────────────────────────────────────────────────────────────╮
│ GAP · 11:15–13:15 · 2h 00m                                     │
│ MEET ▆▆▆━━━━━━━━━━━━━━━━━━ ◦ ━━━━━━━━━━━━━━━━━━━▆▆▆ BUILD · now │
│                                                                │
│ ┌────────────────────────────────────────────────────────────┐ │
│ │ What filled it?                                            │ │
│ └────────────────────────────────────────────────────────────┘ │
│ 🧵 USED BEFORE  ⌃N ⌃P                                           │
│    lunch + school pickup              14× · yesterday          │
│    Slack rabbit hole                   6× · 2d                 │
│    nap                                 3× · 4d                 │
│                                                                │
│ ↵ note it · esc skip            or record it: x=~1115 ⧉         │
╰────────────────────────────────────────────────────────────────╯
```

- **Kicker:** the copy-deck gap string. An open gap reads
  `OPEN GAP · since 09:25 · 25m`.
- **Mini ribbon:** the two neighbouring session beads in their lane hues, with
  the gap as the bare thread between them and the ring placed where the note
  will go. Bob sends the neighbours (`offer.before` / `offer.after`), so the
  client never computes intervals.
- **Field:** a single line with the placeholder *What filled it?* The question
  is about the time, not about Bryan.
- **USED BEFORE:** the existing Log Recall band with `kind: "gap"`. It follows
  the shared contract exactly:
  - Ctrl+N/P fills the field;
  - Esc first restores the draft;
  - Enter writes what is visible.
- **Footer:**
  - `↵ note it · esc skip`.
  - The fill chip appears **today only**, copying `x=~HHMM` the same way as
    `copy:` chips. It teaches the note-vs-fill difference without adding a mode.
- Enter on a blank field means skip. A second Esc (from an empty draft) also
  skips. Nothing is written on skip.

**Bob Mac Capture: a post-write step.**

- A successful `bob capture` whose JSON carries `gap_note.offer` (with a key
  not dismissed today) does **not** call `panelDismisser()`.
- Instead the panel shows a one-line receipt of what was written ("Closed BUILD
  09:00–09:25 · ran 25m over") above the gap card.
- Enter runs `bob gaps note -a 1115 -D 2026-12-01 -f json -- <text>` and then
  hides the panel. A bob error stays inline and leaves the panel open.
- Esc, Ctrl+[, blank Enter, or the panel losing focus dismisses the step and
  hides. Per `q-and-ctrl-bracket-mirror-esc`, `q` types inside the field.
- This is the second "stays open after a write" flow, after Event note mode,
  and it reuses that mode's session/phase pattern.
- It does not violate `mac-capture-is-a-thin-client`. The panel still hides
  only after bob reports success, the offer comes from bob, and the note is
  written by bob.

**Obsidian.** bob-ledger-tools exposes one helper, `api.gapNotes.offer(file,
line)`.

- **Callers:**
  - task-status-cycler after Ctrl+Enter, after `finalizeClosedTasks` and its
    successor UI;
  - bob-ledger-tools after `se<X>`+Tab and after any other plugin path that
    starts a session.
- **Steps:**
  1. `await view.save()`. Bank actions already save the view before calling
     bob.
  2. `bob gaps offer -l LINE -f json`.
  3. If an offer comes back and is not dismissed, open `GapNoteModal`. It
     subclasses `Modal`, like every other reason prompt, and uses
     `api.logRecall.attach({kind: "gap"})`.
  4. When the daily note is open in an editor, write the row **through the
     editor** with a small JS twin of the row writer: create the section, then
     do a sorted insert or replace. Shared vectors keep it identical to Rust,
     as the Snoozed twin does. Otherwise call `bob gaps note`.

**Terminal (`bob capture`).** There are no interactive prompts. `bob capture`
is flag-driven everywhere.

- **Human output** adds one dim line after the session block when there is an
  offer:
  `◦ gap 11:15–13:15 · 2h 00m · note it: bob gaps note -- <text>`
- **`-g, --gap-note TEXT`** writes the note for this batch's offer **in the
  same all-or-nothing commit**. If the batch makes no offer it refuses with
  `gap_note_unasked` and writes nothing, matching `-m` without `- ^^`
  (`move_choice_unasked`).

**Copy deck** (new strings, shared by every surface):

| Where | Text |
| --- | --- |
| Prompt kicker | `GAP · 11:15–13:15 · 2h 00m` / `OPEN GAP · since 09:25 · 25m` |
| Prompt placeholder | `What filled it?` |
| Prompt footer | `↵ note it · esc skip` and `or record it: x=~1115` |
| Noted gap tooltip | `Gap 11:15–13:15 · 2h 00m · ◦ lunch + school pickup` (several notes: `◦ lunch · ◦ 12:00 pickup`) |
| Unnoted gap tooltip | `Gap 14:15–14:50 · 35m · click to note it` (today adds `or fill it`) |
| Open gap tooltip, noted | `Open gap since 09:25 · 25m · ◦ coffee with Sam · counts once the next session starts` |
| `## Gaps` heading summary | `4 noted · 4h 55m of 7h 05m gap time` |
| Ghost row | `＋ 14:15–14:50 · 35m` |
| Covered / outside | `covered by BUILD 09:00–09:30` / `after the day's last session` |
| Spoken summary (`display.summary`) suffix | `; 4 gaps noted; largest noted lunch + school pickup` |
| CLI hint | `◦ gap 11:15–13:15 · 2h 00m · note it: bob gaps note -- <text>` |
| CLI written | `◦ noted 11:15 lunch + school pickup` |

### 5.5 Completion: Log Recall kind `gap`

- **Source.** Rows in the `## Gaps` section of canonical daily notes. Phrase =
  row TEXT. `last_used` = note day + pin, at minute precision. Children are
  ignored. The usual normalization, 200-character cap, and deduplication
  apply.
- **Catalog.** `bob logs list -l gap`. Label `Gap`, emoji `🧵` ("the day is a
  thread"; `🪢` is taken). The default "all kinds" list includes it.
- **Time-of-day affinity.** This is the one gap-specific refinement.
  - With `-a, --at HHMM`, bob boosts the `score` of phrases whose past pins fall
    within ±60 minutes of `HHMM`:
    `score × (1 + share_of_uses_near)`.
  - Clients pass the offer's pin, so the band is fetched once per prompt.
  - Clients' tiers stay unchanged. The affinity lives inside bob's `score`, so
    the JS and Swift rankers need no change beyond the shared vectors.
  - Result: at 13:15, "lunch + school pickup" leads; at 15:55, "nap" leads.
- **Client changes.**
  - Add `gap` to `LOG_RECALL_KIND_META` and `LOG_HISTORY_KINDS` in the plugins.
    An unknown kind falls back silently to `work` today, so a missed spot would
    show the wrong history.
  - Add `gap` to the kinds the Mac `LogRecallCatalog` loads.
- **Why not more.** Log Recall has no hide (Ctrl+D) because the catalog comes
  from the vault. A typo is fixed by editing the `## Gaps` row, which is one
  more reason the vault is the right home.

### 5.6 Marking noted gaps everywhere

**The visual rule.** The day is a thread, sessions are beads, and gaps are bare
thread (`docs/gap-time.md`). **A noted gap wears a ring on its thread.**

- **Position.** The ring is centred on the hairline at the midpoint of each
  note's slice, which for one note is the gap's midpoint.
- **Hairline.** The noted gap's hairline steps up from `--text-faint` to
  `--text-muted`.
- **Labels.** Where a duration label exists, it stays above the thread and the
  ring sits on the thread below it, so it reads like a tag hanging from the
  thread.
- **No colour signal.** There is no colour and no warning hue. The text
  equivalent is always in the tooltip or row.

| Surface | Treatment |
| --- | --- |
| **Obsidian Day Strip ribbon** (`bob stats show … day_spans[]`) | 5×5 px ring: 1 px `--text-muted` border on `--background-primary` (it "threads" the line). Noted tooltip. Forced colours: `CanvasText`. Add `notes` to `dayRibbonBuild` **and** `dayRibbonDedupKey`. |
| **Obsidian week "When" weave** (`charts.when.rows[].day_span`) | A 3 px solid dot (compact, not interactive). Only a cue. |
| **Stats Dash gap family** (ranked gaps, Largest gaps) | The note in italics after the range (`11:15–13:15 · 2h 00m · lunch + school pickup`). Add it to the `statsSpanRankedGaps` field allowlist. |
| **`## Gaps` section** (Live Preview and Reading view) | Each row gets a ring and a right-aligned muted extent pill (`11:15–13:15 · 2h 00m`). The heading gets a summary. Covered and outside rows are muted with their label. Ghost rows are listed for unnoted gaps (§5.7). |
| **Mac idle ribbon** (`CaptureAgendaDayRibbonView.drawGap`) | A 4 pt ring (`.secondary` stroke, background fill) when the gap is ≥ 6 pt wide. The compact text form appends `· ◦ 4 noted`. VoiceOver uses Bob's `display.summary`, which includes the noted count. |
| **Terminal ribbon** (`bob capture-pomodoros --tasks`, `bob gaps`) | `◦` in the slice's midpoint cell (gaps are `·`, off-clock `▒`, open `┄`). A dim glyph, so it is still clear when piped. |
| **Period brief** (`bob periods brief`, day facts `top_gaps`) | `notes` on each top gap, plus a "Noted gaps" line for the summary drafter. |
| Quarter/year span bars, `[GAPS …]` token, menu bar | **No per-gap mark**, because they show no individual gaps. The menu-bar dropdown may later add `◦ 4 noted`. |

Example, today's terminal ribbon with two noted gaps:

```
06:15 ·█·██··◦··▒·█··█····◦····█┄┄│ 12:15 · span 6h 00m · 25% tracked · 4h 30m gaps · ◦ 2 noted · ┄ 16m open
```

### 5.7 Adding notes later

A prompt alone is not enough. Gaps get skipped, gaps from before this feature
exist, and gaps are sometimes only understood in the evening review. All of
these paths go through the same card as §5.4:

1. **Click a ribbon gap.**
   - In Obsidian, a gap click opens the gap card (for today, with its fill
     chip). This **changes** today's one-click fill copy: the copy moves into
     the card's chip, one more key or click away. On past days there is no fill
     to copy, so the click is new behaviour.
   - Keyboard walking (←/→, then Enter) does the same.
   - If Bryan relies on one-click copy, the fallback is Alt+Click to open the
     note card (open question Q2).
2. **Ghost rows in `## Gaps`.**
   - Unnoted gaps at or above the threshold are painted as quiet
     `＋ 14:15–14:50 · 35m` lines between the noted rows, in time order.
     Clicking one opens the card.
   - This is decoration only. Nothing is written until a note is entered. The
     same idea as the Day and Period Card's `＋ Set intentions` ghost.
   - The section must exist for ghosts to show. Recommend adding an empty
     `## Gaps` to `_templates/daily.md` so every day has a place to annotate
     (open question Q4). Writers still create the section when it is missing.
3. **`bob gaps note`** works for any day and any pin (§5.9).
4. **Mac "Gap note mode"** (optional, later phase). It mirrors Event note
   mode: a list of today's and recent days' gaps (noted and unnoted) leading to
   the same editor with recall. It is opened from the status menu and a chord.
   The idle ribbon stays read-only, as decided.
5. **Search.** The rows are plain Markdown. Obsidian search and Dataview find
   them, and `bob gaps list -r 2026-W49` lists them.

**Obsidian `## Gaps` rendering (Live Preview), illustrated with 12-01's eight
gaps ≥ 15 min:**

```
## Gaps                                     4 noted · 4h 55m of 7h 05m gap time
- 08:45 ◦ coffee with Sam                                  08:45–09:10 · 25m
  ＋ 09:45–10:05 · 20m
  ＋ 10:35–10:55 · 20m
- 11:15 ◦ lunch + school pickup                          11:15–13:15 · 2h 00m
  ＋ 14:15–14:50 · 35m
- 15:15 ◦ Slack rabbit hole                                15:15–15:45 · 30m
- 15:55 ◦ nap                                            15:55–17:55 · 2h 00m
  ＋ 18:05–18:30 · 25m
```

### 5.8 The payoff: where the gaps went

Completion steers Bryan toward a reused vocabulary, and each note owns a
well-defined slice of minutes (§5.2). So Gap Time can be grouped by note:

- **`bob stats`:** `gap_time.by_note`, the top phrases by minutes over the
  window plus `unnoted` minutes. All are settled, so the open tail is excluded.
- **Stats Dash:** a "Where the gaps went" panel. It is a bar list in the
  neutral gap grey (bare, never red), and the last bar is "unnoted".
- **Week and day briefs:** the top noted phrases. This lets the agent's
  `summary` say "the 2h midday gap was school pickup".

This is the step that makes "<=4 hours of gap time" something Bryan can act on.
It is worth doing, but it is **phase 4**: the data has to exist first.

### 5.9 Contracts: CLI, JSON, config

**CLI** (`bob gaps` is a new top-level group). Its membership rule: "commands
about a day's Gap Time gaps and their Gap Notes". Per `cli_rules`, the bare
group runs the read-only `list`. Options mirror `bob gcal note`
(`-D/--day`, `-d/--dry-run`, `-c/--clear`).

```
bob gaps [list]  [-b DIR] [-D DAY] [-f human|json] [-r RANGE] [-u]
                 # day ribbon + chronological gap table with notes; -u: unnoted gaps ≥ threshold only
bob gaps note    [-a HHMM] [-b DIR] [-c] [-D DAY] [-d] [-e] [-f human|json] [-- TEXT...]
                 # write/replace (or -c clear) the note pinned at HHMM; no -a = today's current offer's pin
bob gaps offer   -l LINE [-b DIR] [-D DAY] [-f json]
                 # client protocol: the offer adjacent to the session on LINE (open row = started, closed = closed)
bob capture      ... [-g, --gap-note TEXT]      # note this batch's offer in the same commit
bob logs list    ... [-a, --at HHMM]            # time-of-day affinity for the gap kind
```

**`bob gaps note` behaviour:**

- **Pin resolution.** The pin is resolved with `resolve_clock_pin(..., Start)`
  on the target day:
  - a pin inside a session refuses `gap_note_pin_covered` and lists the nearest
    stretches, as fills do;
  - a pin before the span or after its end refuses `gap_note_outside_span`;
  - today, a pin at or after now refuses with the existing horizon error.
- **Replacing and clearing.**
  - Writing to an existing pin replaces its text and keeps its children.
  - `-c` removes the row and its children. Git history keeps them.
- **Writing and refusing.**
  - Writes are atomic and use the existing file coordination.
  - JSON mode returns `ok:false` with a `code`.
  - Every refusal writes nothing.

**`day_span`** (schema 1, `version: 1`, **additive only**). The Mac rejects
other versions and the plugins accept only `version: 1`.

- On a gap segment, present only when noted:
  `"notes": [{"at": "11:15", "text": "lunch + school pickup", "line": 118, "minutes": 120}]`
- On `live`, for the open gap: the same `notes` shape.
- At top level:
  `"gap_notes": {"noted": 4, "noted_minutes": 295, "unnoted_prompt": 4, "covered": [...], "outside": [...], "warnings": [...]}`
- `display.noted` (`"4 noted"`), plus the `display.summary` suffix.

**`bob capture` JSON** has a top-level `gap_note` on every success, so clients
can detect support:

```json
"gap_note": {
  "supported": true,
  "threshold_minutes": 15,
  "offer": {
    "key": "2026-12-01@1115", "date": "2026-12-01", "pin": "1115",
    "start": "11:15", "end": "13:15", "open": false, "minutes": 120,
    "before": {"name": "MEET", "start": "10:55", "end": "11:15", "clock": "worked", "hue": "…"},
    "after":  {"name": "BUILD", "start": "13:15", "end": "13:40", "running": true, "hue": "…"},
    "fill": "x=~1115",
    "display": {"kicker": "GAP · 11:15–13:15 · 2h 00m", "placeholder": "What filled it?"}
  },
  "written": null
}
```

- `written` echoes a note when `-g` was used.
- New warning `gap_note_covered` when a fill or record in the batch covers a
  noted pin.
- `bob gaps offer` returns the same `offer` object.

**Other JSON:**

- `bob stats show`: `gap_time.top_gaps[].notes`, and notes inside `day_spans[]`.
  Later: `gap_time.by_note`.
- **Stats cache:** the per-file stats facts must include the parsed notes, so
  `STATS_CACHE_SCHEMA` (`src/native/stats/index.rs:25`) bumps.
- `bob periods show` / `brief`: notes ride along in `day_span` and in brief
  `top_gaps`.

**Config.**

- `gaps.note_prompt: 15`: minutes, or `off`. It is the minimum gap for offers
  and ghost rows.
- It goes in a new `gaps:` namespace next to `snooze:`, `stats:`, and so on,
  because it changes behaviour, not stats display.

**Release.** Every change is additive, so there is no `!`. It rides the daily
train. Neither `Cargo.toml` nor `CHANGELOG.md` is edited.

## 6. Reliability and edge cases

| Case | Behaviour |
| --- | --- |
| Obsidian buffer not yet on disk when asking bob | `await view.save()` before `bob gaps offer` (precedent: bank actions). |
| In-editor write racing bob's own file writes | Obsidian writes rows through the editor with the JS twin plus shared vectors (precedent: Snoozed). It uses `bob gaps note` only when the note isn't open. |
| Offer goes stale while the card is open (another session started elsewhere) | The pin is re-resolved at write time. If it is now covered, the write refuses with the nearest stretches, and the card shows the error inline. |
| A later fill or hand edit covers a noted pin | The note is kept, marked `covered`, muted, and never moved. Capture warns `gap_note_covered` when its own fill does it. |
| Previous session extended over the pin (edge repair) | Same as covered. Clearing and re-adding the note is one gesture. |
| A session is deleted and two gaps merge | Both notes attach. The pins partition the merged gap. |
| A gap is split by a fill | The pin's piece keeps the note; the other piece is unnoted. |
| An open-gap note never bracketed (last close of the day) | It becomes `outside` on later reads ("after the day's last session"). That time was never Gap Time, so this is correct. |
| Pre-span head (before the first session) | Writes refuse with `gap_note_outside_span`. Gap Notes are about Gap Time. |
| Past days | Notes are allowed with `-D`. Offers are **today only**. |
| Midnight | Notes belong to the daily note's day. Pins run 0000–2359, and `span.end` `24:00` rules are unchanged. |
| Duplicate pins, malformed rows | Reported (`duplicate_pin`, `malformed`), never fatal, and never recalled. |
| Older clients | Additive fields are ignored. The Mac uses `decodeIfPresent`, and the plugin allowlists drop unknown fields, so no rings until updated and no breakage. |
| Older bob without `gaps` | Clients see no `gap_note` in capture JSON, or exit 2 from `bob gaps offer`, and skip prompts silently. |
| Vault git sync | Notes are ordinary note edits. Conflicts in `## Gaps` are rare one-line merges. |

## 7. Records, glossary, and docs to write at implementation time

All memory changes go through `/sase_memory_write` when implemented. This
report changes no memory.

**New decision records:**

1. `gap-notes-are-clock-pinned-annotations`.
   - Rows in `## Gaps` are pinned to a minute.
   - The extent is derived through the fill resolver.
   - Notes never change Gap Time or sessions.
   - Covered pins are kept, never moved.
   - It refines the "no gap rows" wording of
     `gap-time-is-read-from-the-ledger` without superseding it.
   - Rejected: child bullets, ledger interleave, frontmatter, journal, ranges.
2. `gap-notes-are-offered-after-the-gesture`.
   - Bob offers at most one note per gesture, for the stretch adjacent to the
     sessions it touched, at or above `gaps.note_prompt`, today only.
   - Clients prompt after the write lands, skip is Esc or blank Enter, and each
     gap is asked about once per client per day.
   - The Mac post-write step is the stated exception to "hide on success".
   - Rejected: pre-write cards, close-only triggers, every-gap prompts.
3. (Optional, can be folded into #1) `gap-note-recall-is-a-log-kind`. The
   `gap` kind uses time-of-day affinity inside bob's `score`.

**Glossary changes:**

- New strand `gap-note` (§5.1).
- Amend `gap-time` ("never written as gap rows or counters" → "…; Gap Notes
  annotate gaps without storing geometry").
- Amend `day-strip` (rings on noted gaps).
- Amend `capture` (gap note offers, `-g`).

**Docs:**

- **bob-cli:**
  - A new `docs/gap-notes.md` as the contract page. It covers grammar, pins,
    offer rule, JSON, and vectors, and is shaped like `docs/snooze.md`.
  - `docs/gap-time.md`: the "Nothing is ever written" paragraph, copy deck, and
    visual table.
  - `docs/log-recall.md`: kind table and `--at`.
  - `docs/reference/vault-format.md`: a `## Gaps` section beside Snoozed.
  - `docs/capture.md`: `-g` and the `gap_note` object.
  - `docs/reference/json-outputs.md`, `docs/reference/configuration.md`,
    `docs/stats.md`, `docs/periods.md`, and the command catalog / `bob --help`
    sections.
- **bob-plugins:** the `docs/bob-ledger-tools.md` visual language.
- **Mac:** `docs/keyboard.md` and `docs/capture-previews.md`.
- **Shared vectors:** `tests/fixtures/gap_notes/vectors.json` (rows, attach,
  offer, write), plus additions to `tests/fixtures/log_recall/vectors.json`
  and `tests/fixtures/day_span/`.

## 8. Phasing

bob-cli goes first, per `mac-capture-is-a-thin-client`.

| Phase | Repo | Scope |
| --- | --- | --- |
| **P1 Contract** | bob-cli | `## Gaps` grammar, parser, writer, attachment rules, and vectors; `day_span` notes; `bob gaps list/note/offer`; capture `gap_note` offer, `-g`, human hint, `gap_note_covered` warning; Log Recall `gap` plus `--at`; terminal ribbon ring; `gaps.note_prompt`; stats cache bump; docs, decisions, glossary. |
| **P2 Obsidian** | bob-plugins | `gap` recall kind; `GapNoteModal` and `api.gapNotes.offer` after Ctrl+Enter and `se<X>`+Tab; JS row twin; ribbon rings, tooltips, and click → card; `## Gaps` row paint, heading summary, ghost rows; Stats Dash notes. Then `bob plugins sync`. |
| **P3 Mac** | bob-mac-capture | Post-write gap step; `gap` recall; ribbon ring and compact count. Gated by the exact-SHA macOS CI run. |
| **P4 Insight** | all | `gap_time.by_note`, the "Where the gaps went" panel, brief phrases; Mac Gap note mode; tuning the affinity with real data. |

Each phase delivers value on its own. After P1, Bryan can already run
`x`, then `bob gaps note -- lunch`, and see rings in `bob capture-pomodoros`.

## 9. Rejected alternatives (summary)

- **Close-only prompts.** They miss settled gaps after on-time closes, which
  includes both 2-hour gaps on 12-01. They also contradict Bryan's own
  "starting" req.
- **Pre-write prompt card on the Mac.** Esc would cancel the close, the main
  gesture is delayed by an optional step, and all existing cards are
  confirmations, which this is not.
- **A new capture sigil or `%` directive for inline gap notes.** It is not a
  task property (`capture-sigils-say-where-what-how`). The gcal-note decision
  rejected the same move. `-g` and the card cover it.
- **Storing ranges** (`**1115-1315**`). They go stale when the gap changes,
  and they look like the persisted geometry the Gap Time decision rejected.
- **Fills only** ("just make off-clock fills easier"). Fills change the
  measure and need a task link to be off-clock. Many gaps (distraction,
  fatigue, interruptions) are things Bryan wants explained, not turned into
  sessions.
- **A dedicated gap-note completion engine.** Log Recall already covers this
  in both clients, with shared vectors.
- **A bob-side "skipped" journal.** It is more machinery for a one-key
  annoyance. Client-memory dismissal is enough.
- **Gap seams painted between rows in `## Pomodoros`.** This would show each
  gap as a hairline divider with its note inside the ledger. It is beautiful
  and plausible later, but it adds a new gap surface and plugin complexity.
  Revisit after P2 if the ribbon and `## Gaps` don't feel close enough at hand.

## 10. Open questions for Bryan

1. **Q1 Threshold:** 15 min (7 prompts a day, 95% of minutes) or 30 min (5 a
   day, 85%)? I recommend 15 to start, since the goal is to understand gap time.
2. **Q2 Ribbon click:** should click open the gap card, with the fill copy
   moving into it (recommended)? Or keep one-click fill copy and use Alt+Click
   for notes?
3. **Q3 Start prompts in Obsidian:** a modal right after `se<X>`+Tab interrupts
   a typing flow. Acceptable? I think yes, because it is the moment Bryan
   returns, but it could be limited to Ctrl+Enter plus Mac starts.
4. **Q4 Daily template:** add an empty `## Gaps` heading so ghost rows appear
   every day?
5. **Q5 Several notes per gap** (sub-pins such as `1115 lunch`, `1200 pickup`):
   keep? It costs almost nothing and makes "minutes per note" exact.
6. **Q6** Should the prompt also suggest Event Tasks that overlapped the gap
   (an unrecorded meeting) or standing off-clock tasks (as "record instead"
   rows)? This is P4 at the earliest, and it ties into the "forever tasks /
   routines" idea in `bob.md`.

## 11. Recommended solution

1. **Concept.** Add **Gap Note**: one short line explaining a Gap Time gap,
   pinned to a clock minute and never changing any measure (glossary draft
   §5.1).
2. **Home.** Bryan's **`## Gaps` H2 at the end of the daily note**, with rows
   `- **HHMM** text`. Bob derives each note's gap at read time through the same
   clock-pin resolver that `x=~HHMM` fills use. Covered pins are kept and
   muted, never moved. Several pins can split one long gap.
3. **When Bob asks.**
   - Bob offers once per gesture, for the gap adjacent to the sessions the
     gesture touched: a **late close** (open gap), any **start**, or a tail
     **record** (settled gap).
   - Only gaps of at least `gaps.note_prompt` (default 15 min) count, today
     only.
   - Clients prompt **after the write lands**. Esc or blank Enter skips, and
     each gap is asked about once.
4. **Prompt.**
   - One quiet card: a mini ribbon of the neighbouring beads with the gap's
     ring, the field *What filled it?*, and a **USED BEFORE** band from a new
     Log Recall kind `gap` ranked with time-of-day affinity.
   - Today's `x=~HHMM` fill chip sits in the corner, so "note it" and "record
     it as a session" are side by side.
   - Mac: a post-write step. Obsidian: a modal after Ctrl+Enter and `se<X>`+Tab,
     writing through the editor twin. Terminal: a hint line plus
     `bob capture -g` and `bob gaps note`.
5. **Marking.**
   - A **ring on the thread** of every noted gap wherever individual gaps are
     drawn: Day Strip, week weave, Mac idle ribbon, terminal ribbon.
   - Note text in tooltips, Stats Dash gap lists, and period briefs.
   - `## Gaps` rows painted with derived extents, a heading summary, and ghost
     rows for unnoted gaps.
6. **Adding notes later.** Ribbon click opens the card, ghost rows, `bob gaps
   note -D DAY -a HHMM`, Dataview and search, and later a Mac Gap note mode.
7. **Payoff (P4).** "Where the gaps went": Gap Time grouped by note across
   days, in Stats and the agent-drafted summaries.
8. **Order of work.** bob-cli contract first (P1), then Obsidian (P2), then
   Mac (P3), then insight (P4). Two new decision records and the glossary
   strand are written with P1.
