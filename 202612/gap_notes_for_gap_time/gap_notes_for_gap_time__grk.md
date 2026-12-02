# Gap notes: annotate derived gaps without writing gap rows

**Researcher:** grk · **Date:** 2026-12-02 · **Swarm suffix:** `__grk`
**Question:** How should Bob let Bryan add notes to particular gaps that make up a duration's Gap Time — including an optional prompt when a Pomodoro write would add a gap, excellent completion from previous notes, a durable home, a visual mark wherever gaps are shown, and a glossary term — and is the request as written a good idea?
**Peer reports:** not consulted (per swarm instructions).
**Input material:** `docs/gap-time.md`; `docs/log-recall.md`; `docs/stats.md` day-ribbon contract; `src/native/day_span/`; `src/native/capture_complete/pomodoros.rs`; `src/native/log_history/`; `src/native/capture_drawers.rs` `is_structural_h2_key`; glossary Gap Time, Day Strip, Off-Clock Pomodoro, Work Log, Cabinet; decisions `gap-time-is-read-from-the-ledger`, `gap-fill-tokens-pin-the-clock`, `mac-capture-is-a-thin-client`, `idle-capture-shows-day-ribbon`, `off-clock-pomodoros-count-apart`, `cabinets-absorb-catalogs-at-render-time`, `rotten-keeps-are-logged`, `bob-cli-releases-ride-a-daily-train`; prior research `research:202611/gap_time_tracking/gap_time_tracking.md` and `research:202611/log_reason_history/log_reason_history.md`; live vault `2026/20261202.md` plus `bob capture-pomodoros --tasks -f json` at 12:23; task `bob#^gap-notes`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | --- | --- |
| When to offer | 717.3 × 982 px | 90.9% |
| Pin-keyed join | 572.1 × 848 px | 100% |
| Fill versus note | 621.0 × 586 px | 100% |

## Bottom line

**Build it, with a different trigger, a sparse home, and a fill fork.** Naming the day's large holes is a real hole in Gap Time: the ribbon already *shows* them and `x=~HHMM` already *fills* them, but nothing records "that 2h 10m was the train" without promoting the stretch into a session. Today's daily note is the proof. W49's own intention is `<=4 hours of gap time!`, and by 12:15 the day already has **4h 30m settled Gap Time in six numbered gaps**, three of them labelled, the largest 09:50–12:00 at 2h 10m.

**The request as written would ship two bugs.** Closing a running Pomodoro does not add a settled gap; it opens the live tail. A `## Gaps` catalog of every computed interval would reopen `decisions:gap-time-is-read-from-the-ledger` ("writes no gap rows or counters") and go stale the first time a session is edited or filled.

**Recommended solution in one paragraph:** Treat a **gap note** as a pin-keyed annotation overlay, not a gap row. Store only `- ~HHMM phrase` bullets under a sparse, omitted-when-empty `## Gaps` at the bottom of the daily note (after `## Snoozed`). Join at read time to the `day_span` gap whose start equals the pin, else the gap that contains it. Offer the note when a **start or past-record brackets** a still-unnoted back-gap of **30 minutes or more**, with closing as a second chance for that same back-gap, never as a prompt for the open tail. The offer is name / **fill off-clock** / skip, because a known activity belongs on the timeline. Completion reuses Log Recall's USED BEFORE band over previous gap-note phrases. Every gap surface paints a quiet pebble and the phrase on noted gaps; click still copies `x=~HHMM`.

## Critique of the plan

The plan as stated: prompt whenever closing a Pomodoro would add a new gap; give that prompt excellent completion from previous gap notes; home the notes in a new H2 `## Gaps` at the bottom of daily files; mark noted gaps wherever gaps are shown; add a glossary term; lead a design that is intuitive, reliable, and beautiful.

**The idea is good.** Gap Time shipped as a calm derived measure with a fill gesture and a visual language of beads and bare thread (`docs/gap-time.md`, `decisions:gap-time-is-read-from-the-ledger`, `decisions:gap-fill-tokens-pin-the-clock`). The missing third gesture is *naming* a stretch you are not ready to promote to a session. That is a different job from Work Log (task-local), from Off-Clock (occupies the span), and from the open-gap hint (live tail, not history).

**The trigger is the wrong instant.** A running session already counts through now, so the interval behind it became a settled gap at **start**, not at close (`docs/gap-time.md` Definition; glossary Gap Time). Close of the running row creates the **open gap**, which is shown live and counted only once a later session brackets it. Prompting "whenever closing would add a new gap" either fires on every close (the open tail) or never fires for the common Mac `x`. Bryan's own task already says the geometric truth: the `bob#^gap-notes` req is "Prompt for gap note whenever **starting** a pomodoro that would cause a gap!" The swarm prompt says closing. Start is when the hole just ended and is still in muscle memory; close is 25 minutes later. Capture `=` can show the composer in the preview without blocking the start.

**A full Gaps catalog is the rejected alternative of Gap Time itself.** The governing decision's rejected list is explicit: persist gap rows or counters. An H2 that lists every computed gap is a gap-row catalog by another name. Rank, `~n`, start, and end all move when a session is inserted, extended, or filled. Bob would have to rewrite the section on every ledger edit, which is the opposite of "one ledger-derived measure keeps all renderers in agreement."

**Prompting every numbered gap would be hated.** Numbered gaps are ≥ 5 minutes. Today's noon snapshot has six of them; two are 10-minute breathing room between 5-minute FIX blocks. The original Gap Time research found that gaps ≥ 30 minutes hold ~80% of minutes and that the three largest hold ~81% on the median day. Today's labelled three hold **230 of 270 minutes (85%)**. Auto-offer only those. Smaller gaps stay nameable from the ribbon and from `## Gaps`, with no prompt.

**A gap note that replaces filling would fight this week's intention.** Naming "lunch" does not shrink Gap Time. Off-clock lunch does. The original research's lever was "labelling two or three large blocks per day — mostly *life*, which belongs off-clock." The composer must put **Fill** next to **Name**, or the feature becomes a journal of absences that leaves coverage stuck near 25–37%.

**Completion should not be invented.** Log Recall already shipped (`docs/log-recall.md`, `bob logs list`, capture-complete `work_log`, Obsidian USED BEFORE, Ctrl+N/P, newest-pinned-then-frecency, vault-derived, no phrase database). Gap notes are a fifth phrase kind with a different scanner, not a new widget.

I would take this overlay-plus-composer approach rather than a heavier one (frontmatter lists, `.bob/gaps/*.jsonl`, notes as Pomodoro children, a cabinet of every gap, or a post-`x` modal that keeps the Mac panel from hiding).

## Requirement adjustments explicitly called out

These preserve the request. Each one is a change to the prompt as written.

**ADJ-1 — Offer on bracketing, not on close.** The geometric event is a start (`=`) or past-record (`x=`) whose start sits after the previous timed end. Close of the running row is a **second chance** for that session's still-unnoted back-gap. Never prompt for the forward open tail. Matches the vault req on `bob#^gap-notes` and `docs/gap-time.md`'s open-gap rule. The swarm's "whenever closing" wording is the part that changes.

**ADJ-2 — Auto-offer only back-gaps ≥ 30 minutes.** Align with the labelled-gap *duration*, drop the rank ≤ 3 cap for offering (a fourth 45-minute hole still deserves a name). Sub-5-minute slivers stay unnumbered, unlabelled, and unprompted, as today.

**ADJ-3 — `## Gaps` holds only noted gaps.** It is not a bob-owned catalog of the day's geometry. Empty means omitted. First note inserts the heading at EOF, after `## Snoozed` when that section exists. Recent daily notes use only `## Events`, `## Pomodoros`, and sometimes `## Snoozed` (14 consecutive days checked: 14 / 14 / 4). Gaps is the appendix, not a fourth working surface.

**ADJ-4 — Store pin plus phrase; never store range, rank, or duration.** Identity is the fill clock pin (`~HHMM`), the same token `decisions:gap-fill-tokens-pin-the-clock` already made stable. Join at read time. Do not rewrite bullets when geometry moves.

**ADJ-5 — Skip writes nothing; never log 🤷.** Rotten Log's blank-reason `🤷 no reason given` is wrong here: a 🤷 bullet would mark the gap and destroy the pebble distinction. Esc / blank Enter / ignored composer = no bullet. Close and start still write.

**ADJ-6 — Fill is a first-class sibling of Name.** The composer is name / fill off-clock / skip. A known activity (lunch, gym, pickup, commute, swings walk) occupies the timeline. A gap note labels absence. This is load-bearing for W49's `<=4 hours of gap time!`.

**ADJ-7 — Mac: in-draft composer, same capture.** Do not add a post-success modal that fights "the panel hides only after bob reports success" (`decisions:mac-capture-is-a-thin-client`). Dry-run / complete exposes the offer; picking a phrase inserts a child bullet into the draft; submit is one `bob capture`. Obsidian Ctrl+Enter has no draft: a post-write Log Recall card, Esc skips.

**ADJ-8 — Do not cabinet `## Gaps`, and do not absorb it as a generated catalog.** Daily notes have no cabinet stack. `decisions:cabinets-absorb-catalogs-at-render-time` is for bob-owned catalogs whose stored bytes stay bob's. These bullets are Bryan-owned. Plugin pretty-render is allowed; hiding the H2 is not. Add `Gaps` to `is_structural_h2_key` so a project cannot grow a Gaps drawer.

**ADJ-9 — Additive JSON, no `!`.** `day_span` schema 1 grows an optional `note: {pin, text}` on gap segments and on `live` when an open gap is named. Clients `decodeIfPresent`. Grammar grows a child / item form; bump the capture grammar revision additively (`decisions:bob-cli-releases-ride-a-daily-train`).

**ADJ-10 — Out of scope for v1.** Auto-fill, calendar-explained gaps (0.8% overlap in the original audit), OS surveillance, numeric gap-note goals, period-note `## Gaps` sections, prompting inside bulk capture, and merging with the sibling `forever-tasks` / routines idea on `bob#^forever-tasks`.

## What the vault actually shows

### Today's day, as of 12:23

`bob capture-pomodoros --tasks -f json` on `2026/20261202.md`:

| Quantity | Value |
| --- | --- |
| Span | 06:15–12:15, 6h |
| Tracked | 1h 30m (75m worked + 15m off-clock Swings) |
| Settled Gap Time | 4h 30m in 6 numbered gaps, 25% coverage |
| Open gap | 8m since 12:15, `x=~1215` |
| Intention | `<=4 hours of gap time!` |

| Rank | Gap | Minutes | Labelled | Fill |
| --- | --- | --- | --- | --- |
| 1 | 09:50–12:00 | 130 | yes | `x=~0950` |
| 2 | 07:25–08:30 | 65 | yes | `x=~0725` |
| 3 | 09:10–09:45 | 35 | yes | `x=~0910` |
| 4 | 08:45–09:05 | 20 | no | `x=~0845` |
| 5 | 06:20–06:30 | 10 | no | `x=~0620` |
| 6 | 06:55–07:05 | 10 | no | `x=~0655` |

The labelled three are 85% of settled Gap Time. Prompting the two 10-minute FIX breathing rooms would be noise. The 2h 10m 09:50–12:00 hole is the one a note or an off-clock fill would actually explain. The 65m before Swings is the textbook fill-as-off-clock candidate (morning routine / getting to the workout).

Daily file H2s, last 16 days (20261117–20261202): **Events, Pomodoros, Snoozed**. No other H2. A bottom `## Gaps` would be a new appendix after Snoozed, which is the right stacking: Events and Pomodoros are the working timeline, Snoozed is still operational today, Gaps is reflective.

### Prior Gap Time audit (still the size of the problem)

From `research:202611/gap_time_tracking/gap_time_tracking.md`, two independent vault audits:

- Median daily Gap Time ~6h, ~58% of span; November median ~9h, ~35% coverage.
- Gaps ≥ 30 minutes hold ~80% of minutes; the three largest hold ~81% on the median day.
- Micro-gaps ≤ 15m are ~39% of gaps by count and ~8% by minutes.
- Calendar overlap with gaps: 0.8% of gap minutes.

Those numbers are why ADJ-2 and ADJ-6 exist. Visibility shipped. Filling shipped. Naming the large life-shaped holes is the remaining lever that is *not* a session.

### Close paths today (no prompt)

| Path | What it writes | Prompt today |
| --- | --- | --- |
| Mac / CLI `x` | Close running, hide panel on success | none |
| Obsidian Ctrl+Enter on a Pomodoro | Close, carry/park links, Work Log copy | none (Mail Close Card is Gmail-only) |
| `x=` past record | Fresh closed row, optional clock pin | segment picker, not a note |
| `x=~HHMM` fill | Occupies the stretch | none, by design |

Work Log already takes `x <text>` / `x * <text>` / `- 1 <text>` on the close line (`docs/capture.md`). A gap note cannot be trailing text on `x` without colliding. That is why the composer inserts a **child** (or a second capture item), not a close-line tail.

## Recommended design

### What a gap note is

A **gap note** is an optional one-line phrase on a derived Gap Time interval, keyed by that gap's clock pin, stored as a bullet Bryan owns. It is not a session, not Gap Time, not a counter, and not a Work Log entry. It does not change coverage. Filling the same pin later orphans the bullet; the plugin shows `filled · <phrase>` muted and never auto-deletes.

### Storage and join

Source bytes, only when at least one note exists:

```markdown
## Gaps

- ~0725 morning routine
- ~0950 lunch then train
```

- Pin is four digits, the same `HHMM` as `x=~HHMM`.
- Phrase is one line, collapsed whitespace, max 200 characters (Log Recall's cap).
- No range, no rank, no duration, no 🤷, no stamp. The daily file's date and the pin *are* the when.
- Heading is structural (`is_structural_h2_key`). Bullets are Bryan-owned. Bob inserts the heading on first note and removes it when the last bullet goes. Bob does not rewrite phrases or invent bullets for unnoted gaps.

Join, at read time, against that day's `day_span` gaps:

1. Exact start match (`~0950` ↔ gap starting 09:50).
2. Else the unique gap whose half-open interval contains the pin.
3. Else orphan (pin now inside a session, or the stretch was filled).

Do not join across days. Do not move a pin when the previous session's end changes; containing-pin still attaches if the hole grew earlier; exact-start still attaches if the hole's start is stable.

![How a gap note survives ledger edits: Pomodoro rows feed the day_span engine; Gaps bullets carry only a pin and a phrase; join at read time attaches the phrase to the derived gap or marks it orphaned](gap_notes_for_gap_time__grk_assets/join_model.png)

**Caption:** Store only a clock pin and a phrase. The ledger still has no gap rows. Join attaches the phrase to the derived gap that starts at or contains that pin.

`day_span` schema 1, additive on a gap segment:

```json
"note": {"pin": "0950", "text": "lunch then train"}
```

Clients that do not decode it keep today's ribbon. Spoken `display.summary` may append `; noted 09:50 lunch then train` when any note joins; keep that additive so older screen readers still get the current sentence.

### When Bob offers

![When Bob offers to name a gap: start or past-record that brackets an unnoted 30-minute back-gap offers name, fill, or skip; close is a second chance for that back-gap; fills and the open tail stay silent](gap_notes_for_gap_time__grk_assets/prompt_when.png)

**Caption:** Offer a note when a start or past-record brackets a still-unnoted back-gap of 30 minutes or more. Closing is a second chance for that same back-gap. Filling a gap and the open tail stay silent.

Worked on today's ledger:

- Starting BUILD at 12:00 after LAST 09:50 **would** offer (130m, unnoted).
- Closing that BUILD at 12:15 **would** second-chance the same 09:50 hole if still unnoted; it would **not** ask about the new open tail.
- Starting PLAN at 06:30 after 06:20 **would not** offer (10m).
- `x=~0725` to record the pre-Swings hole **would not** offer (it is a fill).

Bulk capture: no auto-offer (the draft is already a batch). The user can still type a Gaps child.

### The composer (name / fill / skip)

![A known activity fills off-clock and shrinks Gap Time; a gap note only labels absence; skip leaves the thread bare and writes no bullet](gap_notes_for_gap_time__grk_assets/fill_vs_note.png)

**Caption:** A known activity belongs off-clock so Gap Time shrinks. A gap note only labels absence. Skip leaves the thread bare.

Mac Capture (`decisions:mac-capture-is-a-thin-client`):

- `capture-complete` / dry-run reports `gap_note_offer: {pin, start, end, minutes, fill, labelled}` when ADJ-1/2 match.
- Auxiliary region shows a compact composer under the preview: range and duration as the heading (`Gap 09:50–12:00 · 2h 10m`), a phrase field, USED BEFORE, and a `Fill x=~0950` chip.
- Accepting a phrase inserts a first-level child into the draft, e.g. `=` plus `- ~0950 lunch then train`, then the existing Capture submit sends one run.
- Fill chip rewrites the draft to `x=~0950` (and, if the original gesture was a start, a second item `=`), so the hole is occupied and work still starts.
- Ignoring the composer and submitting = skip.
- The panel still hides only after bob reports success for the whole draft.

Obsidian:

- Ctrl+Enter close: after the close write, if the closed row's back-gap still matches ADJ-1/2, open a Log Recall card "Name the 2h 10m gap 09:50–12:00?". Esc skips. Enter writes the Gaps bullet. Fill copies `x=~HHMM` and focuses Capture / Command Mode rather than silently mutating.
- Starting from a placeholder in the daily note is rarer; if a start keymap remains in-tree, it uses the same card. Mac `=` is the primary start.

CLI `bob capture` stays non-interactive. `--gap-note TEXT` is unnecessary in v1; the child bullet is the contract. Human output may print `gap note offer: x=~0950 · 2h 10m` on stderr for a matching dry-run, never a TTY prompt.

### Completion

Reuse Log Recall (`docs/log-recall.md`) as a fifth kind `gap`:

- Scanner walks daily notes' `## Gaps` bullets `- ~HHMM phrase` (not task-log markers, not `done/` task copies).
- Same matching tiers (exact, prefix, word, substring), newest-pinned-then-frecency, 7-day half-life, 200-character cap.
- `bob logs list -l gap` is additive. Help text grows from "task logs" to "task logs and gap notes"; membership rule: reusable human phrases Bob did not machine-write. No `!`.
- Capture-complete context `gap_note` on the phrase (after two non-space characters, `initial_selection: "none"`, exact current phrase dropped), same shape as `work_log`.
- Obsidian card and Mac composer attach the existing USED BEFORE band (`logRecall` / `proseField` APIs already exist).
- Do not complete against Work Log phrases, Pomodoro names, or off-clock task titles. Those are different species; mixing them would suggest "BUILD" as a gap note.

`bob logs` already defaults to all kinds. Adding `gap` to the default set is correct once the kind exists; an older client that does not decode unknown kinds must ignore it (JSON kind discriminator).

### Home: `## Gaps` at the bottom, sparse

Bryan's instinct is right for **accessibility** and wrong as a **catalog**. The section is the home of notes, not of gaps. Gaps live on the ribbon.

Layout on a daily note:

1. Frontmatter + H1 + nav + GTD row + `bob-plan` (day strip is plugin chrome).
2. `## Events`
3. `## Pomodoros`
4. `## Snoozed` when present
5. `## Gaps` when at least one bullet exists

Plugin pretty-render of a joined bullet, Live Preview and Reading:

`09:50–12:00 · 2h 10m · lunch then train` with a quiet `x=~0950` copy chip.

Source mode and mobile keep the pin bullet. Orphans render `filled · lunch then train` or `unmatched ~0950 · lunch then train`, still editable.

Jump: Command Mode / `\\` notes already list H2s; `Gaps` becomes a Go To Notes row once the heading exists. Ribbon Enter on a noted segment jumps to the bullet (see marks).

Do not add `## Gaps` to week / quarter / year notes. Period When-weave tooltips can show the day's noted phrases from `day_span` later; that is a follow-up, not v1.

### Visual marks wherever gaps are shown

Keep the Gap Time copy deck's tone: no red, no hatch, no shame, no score (`docs/gap-time.md` Visual language). A noted gap is a pebble on the thread, not a warning.

| Surface | Unnoted gap today | Noted gap |
| --- | --- | --- |
| Day ribbon / idle ribbon / week When weave | 1 px hairline | hairline plus a 3 px muted pebble at the pin; labelled caption may append a truncated phrase when width ≥ 44 pt |
| Tooltip / spoken segment | `Gap 09:50–12:00 · 2h 10m` | `Gap 09:50–12:00 · 2h 10m · lunch then train` |
| Click (today) | copy `x=~0950` | **still copy fill**; pebble / Enter-on-noted-segment jumps to the `## Gaps` bullet |
| Stats Dash ranked gaps | range + minutes + fill | phrase as subtitle |
| Fill picker `pomodoro_past_segment` | `~0950 gap 0950-1200 · whole 2h 10m` | same, ` · lunch then train` |
| Day-strip GAPS fact | `4h 30m` | unchanged (it is a total). No `✎` count in v1; the pebbles carry that |
| Menu bar | idle `[GAPS 270m 25%]` | unchanged; too small for phrases |
| `## Gaps` section | absent | the notes themselves |

Forced-colours: pebble maps to `CanvasText` like beads; thread stays `GrayText`. Reduced motion: no pebble animation.

The idle capture ribbon currently has no click/copy (`docs/gap-time.md` Capture panel). v1 may paint pebbles on the Mac track without adding clicks; copy and jump stay Obsidian / fill-picker jobs unless a later Mac phase opts into them.

### Capture grammar (thin, additive)

v1 writer form, first-level child of a start / close / past item:

```
=
- ~0950 lunch then train
```

or, as a standalone item in the same draft:

```
~0950 lunch then train
```

Constraints:

- `x=~0950` remains a fill. The gap-note form has no `x=` / no blocks.
- Close-line `~<K>` remains drop-links (`x~1`). Gap-note `~` is a child or a whole item, never glued to `x`.
- `x lunch` remains Work Log. Gap notes never ride the close-line tail.
- Incomplete `~` / `~09` on a gap-note item opens `gap_note` / pin complete from today's ranked gaps.
- Refuse a pin that is not an uncovered stretch on this snapshot, with the same nearest-fill teaching `x=~HHMM` already uses.

Bump capture grammar revision (currently 42) additively. Mac decodes new complete context with `decodeIfPresent`.

## Glossary term

New strand `glossary:gap-note`. Draft:

```markdown
---
keyword: Gap Note
aliases:
  - gap note
  - named gap
---

An optional one-line annotation on a derived [[gap-time]] interval, keyed by
that gap's clock pin (`~HHMM`) and stored as a bullet under the daily note's
`## Gaps` section. Bob joins it at read time to the matching `day_span` gap;
it is not a session, not Gap Time itself, and does not change coverage. A
noted gap wears a pebble on every ribbon and carries the phrase in its
tooltip. Completion reuses Log Recall over previous gap notes. Skip writes
nothing. A known activity belongs in an [[off-clock-pomodoro]] fill
(`x=~HHMM`), which occupies the timeline; a gap note only labels absence.
Not a [[work-log]] entry, a [[note-bullet]] under a task, or a gap row.

See `docs/gap-time.md` and [[decisions:gap-time-is-read-from-the-ledger]],
[[decisions:gap-fill-tokens-pin-the-clock]].
```

Also patch, without reopening:

- **Gap Time** — one sentence: optional [[gap-note]]s overlay derived gaps; they are not gap rows or counters.
- **Day Strip** — tooltip/pebble clause once the ribbon contract lands.
- **Off-Clock Pomodoro** — already says off-clock shrinks Gap Time; add "prefer a fill over a [[gap-note]] when the stretch was a real activity."

`just docs-gen` publishes `docs/reference/glossary.md`. New decision `gap-notes-are-pin-keyed-annotations` records ADJ-3/4/5/6 so the ledger decision stays closed.

## Decisions that govern this

Cite these in the implementation plan; do not silently reopen them.

| Decision | What it forces |
| --- | --- |
| `decisions:gap-time-is-read-from-the-ledger` | No gap rows or counters. Notes are annotations with a new decision, not a catalog of geometry. |
| `decisions:gap-fill-tokens-pin-the-clock` | Identity is the clock pin, not `~n`. Fill and note share one pin. |
| `decisions:off-clock-pomodoros-count-apart` | Fill off-clock shrinks Gap Time without inflating Worked. The composer must offer it. |
| `decisions:mac-capture-is-a-thin-client` | Composer is presentation; draft bytes and `bob capture` are the write. |
| `decisions:idle-capture-shows-day-ribbon` | Idle ribbon paints bob's `day_span`; pebbles come from additive `note`, no Swift geometry. |
| `decisions:cabinets-absorb-catalogs-at-render-time` | Do not turn `## Gaps` into a generated catalog cabinet. |
| `decisions:bob-cli-releases-ride-a-daily-train` | Additive JSON and grammar. No `Cargo.toml` / CHANGELOG bump by agents. |
| `decisions:rotten-keeps-are-logged` | Prompt pattern only. Do **not** copy 🤷-on-blank. |
| Log Recall (`docs/log-recall.md`) | Vault-derived phrases, USED BEFORE, Ctrl+N/P, no side database. |

New record, after the plan is approved: **Gap Notes Are Pin-Keyed Annotations** (`gap-notes-are-pin-keyed-annotations`). Claim: a gap note is a user-authored pin-plus-phrase overlay joined at read time; Bob never writes unnoted gaps; skip writes nothing; fill remains the coverage gesture. Rejected alternatives: full Gaps catalog, notes as Pomodoro children, `.bob` jsonl, prompting the open tail, 🤷 bullets.

## Implementation sketch (for the later plan)

Phasing so each slice is shippable and additive:

1. **Join + home + JSON.** Parse/write `## Gaps` bullets; join into `day_span.segments[].note`; goldens on today's six-gap fixture; structural H2; omit empty heading.
2. **Marks.** Pebble + tooltip + fill-picker subtitle + Stats Dash subtitle. Click still copies fill; Enter on a noted segment jumps.
3. **Recall.** `bob logs list -l gap` + capture-complete `gap_note` + USED BEFORE on the new card/composer.
4. **Composer.** Offer on bracketing start/past and second-chance close; name / fill / skip; Mac in-draft child; Obsidian post-close card; no bulk-capture prompt.
5. **Docs + glossary + decision.** `docs/gap-time.md`, `docs/capture.md`, `docs/log-recall.md`, `docs/stats.md` day ribbon, plugin refs, `just docs-gen`.

Tests that must exist: join exact / contain / orphan / fill-orphan; 29m silent / 30m offer; close of running does not offer the open tail; skip writes no heading; second note creates no duplicate heading; `x=~HHMM` does not create a note; grammar child does not steal `x~1` drop; older clients ignore unknown `note`.

Repos: bob-cli first (engine, grammar, JSON, CLI), then bob-plugins (ribbon, card, pretty-render), then Bob Mac Capture (composer, pebble on idle track). Mac CI is the Swift gate (`decisions:mac-capture-is-a-thin-client`).

## Risks

- **Notes substituting for fills.** Mitigated by ADJ-6 and by W49's intention as a reopen condition: if a month of labelled gaps is mostly notes named `lunch` / `gym` / `pickup`, the composer is wrong and Fill should be the default.
- **Prompt fatigue.** Three offers on a morning like today is the ceiling. If skip rate exceeds ~70% (the Rotten 🤷 reopen threshold), raise the gate to 45 minutes or labelled-only (rank ≤ 3).
- **Orphans after edits.** Visible, muted, never auto-deleted. A later tidy could offer "attach to the fill session" — follow-up, not v1.
- **Grammar collisions.** Close-line `~`, Work Log tails, and `x=~HHMM` fills are already claimed. Child / whole-item `~HHMM` is the remaining slot; conformance vectors must pin it.
- **Shame creep.** Pebbles stay graphite. No red, no counts on the GAPS fact, no streak of "named gaps."

## Recommended solution

Ship **gap notes as pin-keyed annotations on derived Gap Time**.

1. Sparse `## Gaps` at the bottom of the daily note, noted bullets only, pin plus phrase.
2. Read-time join onto `day_span`; pebble and phrase on every gap surface; click still fills.
3. Offer on **bracketing** of an unnoted ≥ 30-minute back-gap (start / past), close as second chance, never the open tail.
4. Composer is **name / fill off-clock / skip**, with Log Recall completion, skip writing nothing.
5. Glossary term **Gap Note**; new decision that keeps `gap-time-is-read-from-the-ledger` closed.

That is intuitive (name the hole you just walked out of, or fill it if it was life), reliable (one pin, one join, no parallel geometry), and beautiful (bare thread, graphite pebble, no shame, Fill still the heroic gesture for a week whose intention is four hours of Gap Time).
