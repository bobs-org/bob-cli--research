# Track every noteworthy gap as a Gaps-section row

> **Research query:** Is `bob.md` `^all-gaps-in-section` (“Track all >=15m gaps in the Gaps section”: empty gap bullets, a keymap that turns an empty bullet into a Gap Note, and a flag on empties) truly desirable, and if so what is the best implementation? Adjust requirements that should change and call those adjustments out.

## Bottom line

**Yes — the desire is real. Implement it as a Bob-owned empty-pin projection, not as skip-shrug markers and not as paint-only ghosts.**

Gap Notes already work when Bryan is at the keyboard and in the habit: 2026-12-04 and 2026-12-05 noted **8/8** and **10/10** noteworthy gaps. The hole is every gap the offer engine never sees. Today (2026-12-06, as of 12:58) the stored `## Gaps` section holds two morning notes (55m) while the day has **four** noteworthy gaps (3h 50m settled plus a 1h 13m open tail). The missing 08:35–11:30 stretch is **2h 55m**, created when reconcile settled the off-clock Swings MEET (`decisions:settled-events-fill-their-buffers`). Offers never fire on gcal sync or reconcile (`docs/gap-notes.md` Offer rule, Never row).

Ghost rows already paint unnoted threshold gaps in Live Preview and Reading. They are **not buffer lines**: vim `j`/`k` cannot land on them, Source mode cannot show them, and `gapSectionGhosts` never includes the live open tail. That is why a keymap “on an empty gap bullet” cannot be a widget click.

**Recommended product:** `- **HHMM**` with no TEXT is an **empty gap bullet**, a stored projection of each unnoted ≥15m gap (including today’s live tail). Capture and reconcile maintain the inventory. The existing Gap Note card, or typing the phrase on the line, fills TEXT and the row becomes a Gap Note. Filling or dropping the gap **deletes** the empty pin. Authored notes still follow-and-keep (`decisions:gap-notes-follow-their-stretch`). Skip still writes **no phrase**.

This reopens, in part, `decisions:gap-time-is-read-from-the-ledger` (Bob writes no gap rows) and `decisions:gap-notes-are-pin-keyed-annotations` (skip writes nothing; 🤷 bullets rejected; writers refuse blank). A new decision is required. Empty pins store **no range and no duration**; geometry stays read-time.

## The request as written

From `~/bob/bob.md`, Next & In Progress, created 2026-12-06, currently `[*]` and linked under today’s BUILD Pomodoro:

```
- [*] #task Track all >=15m gaps in "Gaps" section! [created::2026-12-06] ^all-gaps-in-section
	- [ ] Add concept of "empty gap bullet" to “gap note” glossary!
	- [ ] Add keymap to allow adding gap notes on past gaps! This should transform an empty gap bullet to a gap note!
	- [ ] Empty gap notes should be flagged somehow (so the user is aware that they should probably add a gap note).
	- **Notes**
		- Every gap >=15m should have a gap bullet in this section!
```

Four requirements, one inventory rule. “Past gaps” here means already-settled stretches (including earlier today and other days), not only the latest offer.

## Live census (2026-12-06)

`bob gaps list -D 2026-12-06 -f json` at 12:58:

| Meter | Value |
| --- | --- |
| Span | 05:55–11:45 · 5h 50m |
| Tracked / coverage | 2h 00m · 34% |
| Settled Gap Time | 3h 50m in 3 gaps |
| Live open tail | 1h 13m since 11:45 |
| Noteworthy (≥15m) | 4 |
| Noted | 2 · 55m |
| Unnoted | 08:35–11:30 · 2h 55m; 11:45–now · 1h 13m |

Stored section:

```markdown
## Gaps

- **0620** Trying to get field/choice descriptions added to sase_blog_zettel
- **0735** Abby woke up (read her "The Lion Inside")
```

![Today's stored Gaps section holds two morning notes; the 08:35 2h 55m MEET-settled hole and the 11:45 live open tail have no rows](today-hole.png)

_The stored section matches the two morning notes. The day’s largest hole and the live tail have no rows. Rendered 847 × 274 px, fit 77.1 %, mermaid-cli 12.0.0._

Eight-day census (`bob gaps list -D` per day). `section` is whether the daily note contains a real `## Gaps` heading. Unnoted minutes are noteworthy gaps with no attached note.

| Date | Noteworthy | Noted | Unnoted | Unnoted min | `## Gaps` |
| --- | ---: | ---: | ---: | ---: | --- |
| 2026-11-29 | 9 | 0 | 9 | 475 | no |
| 2026-11-30 | 6 | 0 | 6 | 400 | no |
| 2026-12-01 | 8 | 0 | 8 | 395 | no |
| 2026-12-02 | 6 | 0 | 6 | 600 | no |
| 2026-12-03 | 11 | 8 | 3 | 135 | yes |
| 2026-12-04 | 8 | 8 | 0 | 0 | yes |
| 2026-12-05 | 10 | 10 | 0 | 0 | yes |
| 2026-12-06 (so far) | 4 | 2 | 2 | 251 | yes |

Once notes started (12-03), coverage on full days hit 100%. The remaining holes are unprompted gaps and the live tail, not prompt fatigue. `bob gaps list -r 7d` ranks **unnoted** last at **59 slices / 2190 minutes**. `bob gaps check -r 7d` reports **zero findings** on 11-29 through 12-02: a note with no `## Gaps` is treated as clean (`docs/gap-notes.md`).

## Current model

Governing records: `decisions:gap-time-is-read-from-the-ledger`, `decisions:gap-notes-are-pin-keyed-annotations` (partly superseded by follow-stretch), `decisions:gap-notes-follow-their-stretch`, `decisions:gap-fill-tokens-pin-the-clock`. Contract: `docs/gap-notes.md`. Original design: `research:202612/gap_notes/gap_notes.md`.

A Gap Note is authored prose: column-0 `- **HHMM** TEXT` in a lazy trailing `## Gaps` section. The pin is the same clock identity `x=~HHMM` uses. Bob joins the pin to the containing gap at read time. Notes never change span, tracked time, Gap Time, coverage, or Worked.

What already exists for later annotation:

| Surface | Behavior | Limit |
| --- | --- | --- |
| Post-write card | After a start, unplaced `x=`, or late close, if the settled stretch is ≥ `gaps.note_prompt` (15) and unnoted | Never on gcal sync, reconcile, fills, resizes, hand edits |
| `bob gaps note -a HHMM` | Writes any day’s pin | CLI, not a daily-note keymap |
| Ribbon `n` / Alt+Click | Opens the card for a focused gap; past-day plain click opens the card | Requires ribbon focus |
| Stats Dash Add/Edit | Chips beside Copy fill | Dash, not the daily note |
| Ghost rows | `＋ 14:15–14:50 · 35m` widgets; click opens the card; paint never writes | LP/Reading only |

Ghost implementation (`bob-plugins` `278d-plugin-gap-section-model.js`, `278e-plugin-gap-section-paint.js`):

1. **Decoration only.** “Ghost rows are decoration only and never write.”
2. **After the last row.** Block widget at `anchor.to` of the last parsed row (or the heading when the section is empty). Unnoted early gaps sort below later notes.
3. **No live tail.** `gapSectionGhosts` walks `ribbon.segments` of `kind === "gap"` and skips any segment with notes. Today’s open gap lives in `day_span.live`, not in that list.
4. **Lazy section.** No `## Gaps` heading means no ghosts. 11-29 through 12-02 have no heading.
5. **Not a buffer line.** Source, git, mobile, and vim motions never see them.
6. **Pin mismatch drops ghosts.** Stale join suppresses ghosts for the affected gap.

Writers refuse blank TEXT (`WriteRefusal::Empty`, JS twin `gapNotesWriterRefusal` → `"empty"`). The parser treats `- **0835**` with no TEXT as `malformed` (Rust `parse.rs` and JS `065-gap-notes-rows-twin.js`). Log Recall indexes first-line summaries; empty rows must never enter the `gap` kind.

The original Gap Notes research **rejected** stored catalogs of every gap, prompting on every gap, and 🤷 bullets. Ghosts were the designed answer to “later annotation is first-class.” Four days of use show that answer is incomplete for Source/vim review and for gaps nobody prompted.

A 2026-12-03 incident (`research:202612/gap_note_prompt_missing_after_x_capture.md`) dropped **every** Mac offer because Capture required a `running` field bob omits. The file is the only inventory that survives a lost card.

## Critique of the request

The inventory rule is right. The 🤷-shaped reading of it is wrong.

**Desirable.** Looking at `## Gaps` should answer “where did today go?” The heading chip already says `◦ 2 of 4 noted · 55m of 3h 50m`, but the body still reads as two small notes. Bryan’s `<=4 hours of gap time` intention needs the holes in the same list as the notes, including the 2h 55m MEET-settled stretch the card never asked about.

**Vim-first.** Bob’s daily-note motions are line motions. A transform keymap needs a real `- **HHMM**` line. Ghost widgets cannot be that keymap’s target.

**Not a skip marker.** `decisions:gap-notes-are-pin-keyed-annotations` rejected 🤷 bullets so skipping the card would not write homework into the file. An empty pin is the **gap’s** inventory row, written by the ledger writer, not by Esc. The card skip still writes no phrase. That distinction is load-bearing.

**Not geometry.** The empty row is a pin, the same as a Gap Note. Extent pills stay paint. Span math stays ledger-derived. The set of empty pins is a projection of current unnoted noteworthy starts, in the same family as `decisions:album-tracks-are-stored-projections` (one Bob writer, Source-visible). Ghosts are the render-time catalog (`decisions:cabinets-absorb-catalogs-at-render-time`); they stay as overlay **on** empty rows.

**Shadow-ledger risk stays.** An empty pin must not feel like “logged.” Flagging is “needs a note,” never red failure. The note card keeps the fill chip (`x=~HHMM`). Recording lunch still means an off-clock session; the empty pin is context, not coverage.

## Requirement adjustments

Called out against `^all-gaps-in-section` as written.

| # | Request said | Recommendation | Why |
| --- | --- | --- | --- |
| **A1** | Every ≥15m gap has a gap **bullet** in `## Gaps` | **Keep**, as a Bob-owned empty pin `- **HHMM**` with no TEXT. One writer: capture + reconcile (and `bob gaps ensure`). | Source, git, mobile, and vim need a line. Ghosts cannot be that line. |
| **A2** | Glossary: “empty gap bullet” on the Gap Note strand | **Keep**, as a distinct kind: pin-only projection of an unnoted noteworthy gap. Filling TEXT turns it into a Gap Note. Not a skip marker, not 🤷, not a range. | Today empty TEXT is malformed. The strand must say so. |
| **A3** | Keymap transforms empty bullet → Gap Note | **Keep** the transform. **Adjust** the chord: context-sensitive `n` on a Gaps empty row (same letter as the ribbon), plus inline typing after the pin. Reuse `api.gapNotes.open({ date, pin })`. | Ribbon `n` already means “note this gap.” A new global chord is extra. Inline typing is the Source transform. |
| **A4** | Flag empty gap notes | **Keep**, quiet “needs a note” tone and heading counts. **Adjust:** not red. Red belongs to `^worked-gap-time` (worked/gap facts), not to missing prose. | Original research barred warning glyphs on notes. Empty is incomplete context. |
| **A5** | (implicit) Skip / empty are the same write | **Change.** Skip writes no phrase. Ensure writes the empty pin when the ledger exposes an unnoted ≥15m gap, including when there was no offer. | Skip-shrug was rejected. Inventory is independent of the card. |
| **A6** | (implicit) Keep empty rows once spent | **Change.** Delete an empty pin when its stretch is recorded or the gap disappears. Authored notes still follow, then stay muted. | Empty is not authored prose. Muted empties would accumulate junk. |
| **A7** | (implicit) Empty counts as a note | **Change.** Empty does not suppress offers, does not add `noted` / `noted_minutes`, and does not enter Log Recall. | Offer rule is “has no attached note.” Empty is the invitation. |
| **A8** | Track all ≥15m gaps | **Keep** the 15-minute floor (`gaps.note_prompt`). Include the live open tail once it crosses the floor. Do not materialize 5-minute numbered slivers. | Matches `OPEN_HINT_MINUTES` and current `noteworthy`. Ghosts currently miss the tail. |
| **A9** | (not asked) Past-day backfill | **Do not** auto-ensure closed days. Optional `bob gaps ensure -D DAY` for a chosen day. 11-29 through 12-02 stay history. | Four pre-feature days would sprout ~29 empty rows overnight. |
| **A10** | (not asked) Daily template heading | **Do not** add a static empty `## Gaps` to the daily template. The first empty or noted pin creates the section, as today. | Lazy create stays; the inventory fills it. |
| **A11** | (not asked) `bob gaps check` | **Add** unnoted noteworthy gaps as findings, including days with no section. | Check currently reports clean on 11-29–12-02. |
| **A12** | (fallback) If Source rows are refused | Harden ghosts: live tail, pin-order interleave, heading even with zero notes, keymap on the widget, check flags unnoted. Adjust A1 to “every noteworthy gap appears in the Gaps **inventory**.” | Does not reopen the two decisions. Leaves Source sparse. |

![If Source rows are not required, harden paint-only ghosts. If they are, store Bob-owned empty pins with no phrase. Skip-shrug markers stay rejected.](storage-choice.png)

_Source completeness is the fork. Skip-shrug markers stay rejected. Rendered 662 × 540 px, fit 98.6 %, mermaid-cli 12.0.0._

## Options compared

### Option 0 — Do nothing

Leave sparse notes, post-write offers, ghosts, ribbon `n`, and `bob gaps note`. Rejected: today’s 2h 55m hole is invisible in Source, check is silent on section-less days, and the live tail has no ghost.

### Option 1 — Paint-only ghosts, hardened (fallback)

Keep “skip writes nothing.” Always show `## Gaps` (ensure heading, or paint a virtual section). Interleave ghosts by clock. Include the live tail. Bind `n`/Enter on the widget. Teach `bob gaps check` to flag unnoted.

Delivers flagging and a keymap without stored geometry. Fails A1 as written: Source, git, and vim still have no bullet. Ghosts remain second-class for a vim daily-note workflow.

### Option 2 — Skip-shrug markers

On card skip, write `- **HHMM** 🤷` or a placeholder phrase. Rejected by `decisions:gap-notes-are-pin-keyed-annotations` and by `decisions:rotten-keeps-are-logged`’s deliberate non-copy. Pollutes Log Recall. Reads as homework.

### Option 3 — Empty-pin projection (recommended)

Bob maintains one empty pin per unnoted noteworthy gap. That is A1–A8. Precedent: album tracks are stored projections with one writer (`decisions:album-tracks-are-stored-projections`). Cost: a new decision, twin grammar, capture/reconcile writes, and follow-delete for empties.

## Recommended design

### Empty gap bullet

New kind beside Gap Note, same section, same pin grammar:

```markdown
## Gaps

- **0620** Trying to get field/choice descriptions added to sase_blog_zettel
- **0735** Abby woke up (read her "The Lion Inside")
- **0835**
- **1145**
```

- Column 0 `- **HHMM**` with no TEXT (trailing space optional; writers emit `- **HHMM**` with no suffix).
- Pin identity unchanged: `resolve_clock_pin` / join attach it to the containing gap or live tail.
- Several pins may still partition one long gap. Ensure places **one** empty pin at the gap start (or live `since`) only when that gap has **no** Gap Note. A mid-gap authored note already owns the head (`docs/gap-notes.md` Following).
- Children are not used on empty rows.

Parser: `GapRowKind::Empty` (JS `"empty"`). Duplicate-pin, indented, and malformed rules unchanged. Writers: `ensure_empty(pin)` is a new operation; `upsert(pin, text)` still refuses blank; `upsert` on an empty pin **replaces** it with a note and keeps no children. `clear(pin)` on empty deletes the row.

### Ensure

`bob gaps ensure [-D DAY] [-d] [-f human|json]` under the existing `bob gaps` group (membership: a day’s Gap Time gaps and their Gap Notes; `sase/memory/cli_rules.md` already allows this nest). Bare `bob gaps` stays read-only list.

Ensure, for the selected day (default today):

1. Join the ledger at now.
2. For each noteworthy unnoted gap, including today’s live tail ≥ threshold, insert a sorted empty pin at the gap start if none exists.
3. Delete every empty pin that is no longer on a real noteworthy unnoted stretch (covered, outside, sub-threshold, or the gap now has a Gap Note).
4. Never delete or rewrite a row with TEXT.
5. Create `## Gaps` on the first insert; remove the heading when the section empties, as today.

Call sites: successful real `bob capture` after follow; `bob task reconcile` after settle/follow; optional CLI. Dry-run previews. JSON additive: `ensured: { inserted: [...], removed: [...] }`.

Capture that also offers a card inserts the empty pin in the same all-or-nothing batch. The card save fills that pin (`-g` / `bob gaps note`). Esc leaves the empty pin. That is A5, not a skip-shrug.

### Transform keymap

On a canonical daily note, cursor on an empty Gaps row:

- `n` opens `api.gapNotes.open({ date, pin })` (USED BEFORE, fill chip, skip).
- Typing after the pin in Source is a valid transform; the next parse sees TEXT and the row is a Gap Note. LP paint must not steal that edit.
- Ribbon `n` / Alt+Click / past-day click stay.
- No new `]g` walk in v1: the section **is** the list, in pin order, and `j`/`k` move through it.

“Past gaps” on other days: `n` on an empty row there, after an explicit `bob gaps ensure -D`, or ribbon/Stats as today. No automatic history backfill (A9).

### Flagging

Paint empty rows with the current ghost language **on the line**: quiet `＋ HH:MM–HH:MM · Nm`, “needs a note” accessible name, heading chip unchanged (`◦ 2 of 4 noted`). Covered/outside empties should not exist after ensure. Do not use 🤷, red, or `◆` (doubtful-data glyph).

Ghost widgets at the bottom of the section **retire** once empty rows exist; they duplicate and mis-order. Until ensure has run, keep ghosts as a fallback overlay.

### Follow and spend

![Ensure writes an empty pin for each unnoted noteworthy gap. Saving TEXT turns it into a Gap Note. Filling or dropping the gap deletes the empty pin. Spent notes stay muted.](empty-lifecycle.png)

_Empty pins are disposable inventory. Authored notes still follow their stretch and stay when spent. Rendered 604 × 670 px, fit 100 %, mermaid-cli 12.0.0._

Write-basis and ledger-basis follow apply to empty pins, with one change: if the remaining slice is under the 5-minute floor (or gone), **delete** the empty row instead of marking it spent. A Gap Note on the same stretch still follows, then stays muted.

### Glossary draft (A2)

Add to `glossary:gap-note` (via `/sase_memory_write` at implementation):

> An **empty gap bullet** is a pin-only `## Gaps` row `- **HHMM**` with no TEXT. Bob maintains one per unnoted gap at or above `gaps.note_prompt` (default 15), including today’s live open tail. It stores no range or duration. Filling TEXT — Gap Note card, capture `-g`, `bob gaps note`, or typing on the line — turns it into a Gap Note. When recorded time covers the pin or the gap disappears, Bob deletes the empty row. Empty rows are not Gap Notes: they do not count as noted, do not suppress offers, and do not enter Log Recall. Not a skip 🤷, a ghost widget, or a fill.

### New decision

**Empty gap bullets are a stored projection of unnoted noteworthy gaps.** Applies to bob-cli, bob-plugins, Bob Mac Capture (card save fills TEXT; the app does not compute pins). Claim: Bob writes pin-only rows for unnoted ≥ threshold gaps; geometry stays read-time; skip writes no phrase; empty spent rows are deleted. Rejected: 🤷 skip markers, persisting ranges, counting empties as notes, auto-backfill of closed days. Cost: capture/reconcile rewrite `## Gaps` when the noteworthy-unnoted set changes; a new twin kind. Reopens when Bryan wants the Gaps body to stay authored-only, or when empty-pin churn shows up in vault-sync conflicts.

Mark `gap-time-is-read-from-the-ledger` and `gap-notes-are-pin-keyed-annotations` partly refined (immutable-decision convention: new record + `metadata.status` / `superseded_by`, bodies untouched).

### CLI, JSON, docs

- `bob gaps ensure` as above. Short `-e` is taken nowhere obvious under `gaps`; give `ensure` a short alias per `cli_rules.md` (`-n` is `note`; `-E` is free).
- `bob gaps list` already prints unnoted rows with a teaching hint; empty pins in the file make that list match Source.
- `bob gaps check` gains `unnoted` findings with `bob gaps note -a HHMM -- …` (A11).
- `bob gaps note` on an empty pin with TEXT is the transform (already `upsert`). `--clear` on empty deletes; ensure may put it back if the gap remains.
- JSON: `notes[]` entries may have `empty: true` and omitted or empty `text`. Additive, no `!`.
- Docs: `docs/gap-notes.md` row grammar, writer rules, ensure, check; plugin Gaps paint; Mac card unchanged except it may land on a pre-inserted pin.
- Vectors: new `empty` cases in shared `rows`/`write`; Rust-only `ensure` / follow-delete. JS twin copies `rows`/`write` byte-for-byte.

### Phasing

Bob-cli first (`decisions:mac-capture-is-a-thin-client`).

| Phase | Repo | Scope |
| --- | --- | --- |
| P0 Fallback (if the new decision is refused) | bob-cli + bob-plugins | Live-tail ghosts, pin-order interleave, heading-with-zero-notes, check `unnoted`, widget keymap |
| P1 Contract | bob-cli | Empty kind, ensure, capture/reconcile hook, check, vectors, docs, glossary, decision |
| P2 Obsidian | bob-plugins | Twin parse/write, paint empty-on-the-line, `n` on empty rows, retire bottom ghosts |
| P3 Mac | bob-mac-capture | No new UI. Card save still `bob gaps note`. Empty pins appear in the vault after capture/reconcile |

P0 is independently useful and is the whole answer if A1 is adjusted. P1–P3 are the request as adjusted here.

## Risks

- **Skip guilt.** An empty pin after Esc can feel like a leftover 🤷. Mitigation: the same pin appears for unprompted MEET settles; copy is “needs a note,” not “skipped.”
- **Vault-sync churn.** Each session that opens or closes a noteworthy gap inserts or deletes one sorted line in a trailing section. Daily notes already churn from Pomodoros. Watch conflicts for a week.
- **Hand-deleted empty pin.** Ensure puts it back while the gap is unnoted. That is the inventory rule. There is no “dismiss this hole” gesture; fill-instead removes it.
- **Open-tail growth.** Pin stays at `since`; minutes are paint. No rewrite as the tail grows.
- **Twin drift.** Empty must land in shared `rows`/`write` vectors on day one (`docs/gap-notes.md` Conformance).

## Open questions for Bryan

1. **Source completeness vs decision cost.** Confirm A1 (stored empty pins, new decision) rather than A12 (hardened ghosts only).
2. **Ensure on past days.** Recommended off. Say if last week should be backfilled once.
3. **`n` vs inline-only.** Recommended both. Say if LP should prefer the card and Source prefer typing.
4. **Live tail in the section.** Recommended yes once ≥15m. A growing empty `**1145**` at the bottom is the day’s open question.

## Governing decisions and sources

Read via `sase memory read` / `sase artifact read` / vault and code:

- `decisions:gap-time-is-read-from-the-ledger`
- `decisions:gap-notes-are-pin-keyed-annotations`
- `decisions:gap-notes-follow-their-stretch`
- `decisions:gap-fill-tokens-pin-the-clock`
- `decisions:settled-events-fill-their-buffers`
- `decisions:mac-capture-is-a-thin-client`
- `decisions:album-tracks-are-stored-projections`
- `decisions:cabinets-absorb-catalogs-at-render-time`
- `glossary:gap-note`, `glossary:gap-time`, `glossary:day-strip`, `glossary:off-clock-pomodoro`, `glossary:event-task`, `glossary:snoozed-task`
- `research:202612/gap_notes/gap_notes.md`
- `docs/gap-notes.md`, `docs/gap-time.md`, `docs/reference/cli/gaps.md`
- bob-cli `src/native/gap_notes/{parse,write,join,cli}.rs`
- bob-plugins `065-gap-notes-rows-twin.js`, `066-gap-notes-write-twin.js`, `278d-plugin-gap-section-model.js`, `278e-plugin-gap-section-paint.js`, `239-plugin-day-ribbon-render.js`
- Vault: `~/bob/bob.md` `^all-gaps-in-section`; `~/bob/2026/20261206.md` Pomodoros, Events, Gaps; `bob gaps list` / `check` 2026-11-29–2026-12-06

Figures: mermaid-cli 12.0.0, DejaVu Sans, Highlights PDF config, `securityLevel: strict`. Sources `today-hole.mmd`, `storage-choice.mmd`, `empty-lifecycle.mmd` sit beside this report.
