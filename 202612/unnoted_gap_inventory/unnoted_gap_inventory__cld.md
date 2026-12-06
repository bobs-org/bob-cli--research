# Every noteworthy gap in `## Gaps`: is `^all-gaps-in-section` worth building, and how?

> **Research query.** `~/bob/bob.md` `^all-gaps-in-section` (Next, created 2026-12-06):
> *"Track all >=15m gaps in 'Gaps' section!"* with three reqs: (1) add an **empty gap
> bullet** concept to the Gap Note glossary entry, (2) add a **keymap to add gap notes on
> past gaps**, which turns an empty gap bullet into a gap note, and (3) **flag empty gap
> notes** so Bryan knows to add one. Note: *"Every gap >=15m should have a gap bullet in
> this section!"* Is this worth doing? If so, what is the best way to build it, and which
> requirements should change?

**Researcher:** cld · **Date:** 2026-12-06 · **Repos read:** bob-cli `55c2f49f`,
bob-plugins `origin/master` (bob-ledger-tools 1.187.11; vault has 1.187.8), Bob vault
(read-only).

---

## Bottom line

**Build it.** The feature is worth having. But change one core requirement: **empty gap
bullets should be rows that Bob paints, not Markdown lines that Bob writes.** Here is the
case in five points:

1. **The need is real, and prompts can't meet it.** Since Gap Notes shipped (2026-12-03 →
   today), Bryan has noted **27 of 31** gaps of 15 minutes or more (87%). The 4 he missed
   are the big ones: **5h 10m**, or 18% of all minutes in those gaps. Every miss happened
   in a way a prompt could not catch. Two were lost to a Mac Capture decode bug. The other
   two (1h 15m on 12-03 and 2h 55m today) ended at off-clock Google Calendar meetings
   that reconcile or `bob gcal sync` settled with nobody at the keyboard. The offer rule
   never prompts for those, by design (`docs/gap-notes.md` § Offer rule: "Never … `bob
   gcal sync`, reconcile"). **A lasting, visible leftover is the only thing that catches
   every miss.** That is what this task asks for.
2. **Most of it already exists, but it's hidden.** bob-ledger-tools already paints
   **ghost rows** (`＋ 14:15–14:50 · 35m`) for unnoted gaps at or above the threshold, and
   clicking one opens the Gap Note card. Three things keep them out of sight:
   - **No section, no ghosts.** They appear only when a `## Gaps` heading already exists.
     bob's `join_contents` returns `None` without one, and the plugin's
     `gapSectionClassify` returns `null`.
   - **Not in time order.** They sit in one block below the noted rows.
   - **No keyboard path.** They are CodeMirror block widgets, which a Vim-mode cursor
     (`vimMode: true`) can't land on, and they are styled quietly on purpose.
3. **Writing stub bullets into the file is the wrong fix.** It would contradict
   `decisions:gap-time-is-read-from-the-ledger` ("writes no gap rows") and
   `decisions:gap-notes-are-pin-keyed-annotations` (which rejected "generated catalogs"
   and "🤷 bullets"). It would also need a new engine to keep the stubs in sync with the
   ledger, because every fill, split, merge, or resize changes which stubs should exist.
   Obsidian's pure-JS edits would leave stubs stale for up to 15 minutes until the next
   tick. Bob would be rewriting today's daily note while Bryan types in it. And opening
   older notes would mean writing about 200 stubs into pre-feature days.
4. **Recommended design: "empty gap rows".** Every gap of at least
   `gaps.note_prompt` minutes that has no note gets a row in `## Gaps`:
   - **In order:** placed in time order among the noted rows.
   - **Always shown:** on every daily note with such a gap, even before a heading exists.
   - **Derived:** computed by bob, never stored.
   - **Flagged:** amber, for today and yesterday only.

   One **Note gap** command (mapped to `]g` / `[g`) opens the existing card on the next
   empty gap. A **sweep** chains the card through the rest of them. Saving writes a real
   `- **HHMM** text` row in the same slot, so the empty row visibly becomes a gap note.
5. **Cheap first step, no code:** add `## Gaps` to `_templates/daily.md` today. Bob then
   emits the `gap_notes` block every day, and the existing ghost rows show up every day.
   That tests whether visibility alone closes most of the gap before the code work starts.

---

## 1. What exists today and what's missing

Verified in code and docs, not taken from summaries:

| Request piece | What exists now | Where it falls short |
| --- | --- | --- |
| "Every ≥15m gap has a bullet in `## Gaps`" | **Ghost rows** for unnoted gaps at or above `gaps.note_prompt` (default 15): `gapSectionGhosts` in `278d-plugin-gap-section-model.js`, painted in Live Preview and Reading view. | **Gated on a real `## Gaps` heading.** `join_contents` returns `None` without one (`src/native/gap_notes/mod.rs:160`), so `day_span.gap_notes` is missing (`docs/gap-time.md`: "appears only when the daily note has a real `## Gaps` section"), so the plugin has no threshold and draws no ghosts. They are also **one block after the last row** (`278e…paint.js:662`), so they're out of time order. The live open tail is skipped. |
| "Empty gap bullet" concept | None. A hand-typed `- **0835**` with no text parses as **`malformed`** (`parse.rs:386`), which is an error in `bob gaps check`. | The concept doesn't exist, and the nearest text form counts as an error. |
| Keymap to note past gaps | Many mouse and CLI paths: click a ghost row; on the Day Strip ribbon, `n` or Alt+Click on a focused gap (plain click on past days); Stats Dash **Add/Edit note**; `bob gaps note -D DAY -a HHMM`. The card API takes `{date, pin}` for any day (`249z-plugin-gap-note-card-api.js`). | **No editor-cursor command and no vimrc mapping.** Ghost rows have `tabindex=0` and respond to Enter/Space, but in Vim mode you can't `j` onto a block widget. `]g` / `[g` are unbound (checked `obsidian_vimrc.md` and every `]x` in bob-plugins). |
| Flag unnoted gaps | Counts already exist: `gap_notes.{noted, noteworthy}` → `◦ 8 of 11 noted`; Day Strip `◦ N noted` caption; `bob gaps list -u`. | **Nothing flags them.** The Gap Notes research chose a deliberately quiet tone ("no red, no warning glyphs"), and the count disappears on days without a section. |

### Why the misses happen

| Day | Unnoted gap (≥15m) | What ended it | Could an offer have fired? |
| --- | --- | --- | --- |
| 12-03 | 06:55–07:25 · 30m | Mac `x=` capture | Yes. bob sent the offer, but Mac Capture dropped it (decode bug; `research:202612/gap_note_prompt_missing_after_x_capture.md`, bead `bob-cli-tp`, since fixed). |
| 12-03 | 07:30–08:00 · 30m | Mac `x=` capture | Same bug. |
| 12-03 | 17:45–19:00 · 1h 15m | `[off:: 30m]` MEET 19:00, gcal event "Basketball" (`root:: abby`) | **No.** Synced events and reconcile settles never offer. |
| 12-06 | 08:35–11:30 · 2h 55m | `[off:: 15m]` MEET 11:30, gcal event "Swings!" (`root:: abby`) | **No.** Same reason. |

The earlier Gap Notes research predicted this: about 14% of gaps are bracketed by
background writers. Bryan's off-clock family events are exactly where the largest
unnoted gaps build up. **Better prompts won't help; only a persistent, visible residue
will.**

---

## 2. Is it worth it?

**Yes.** The evidence:

- **Bryan uses Gap Notes.** He wrote 8, 8, 10, and (so far) 2 notes per day since
  12-03, with real reflection ("I have no idea. Just having a hard time getting started
  reading I guess."). Making the remaining gaps visible serves a habit he already has.
  It doesn't create a new chore.
- **The volume is small and stays small.** 28 closed days (11-08 → 12-05): median 12
  gaps/day, **median 8 gaps of 15m or more per day** (mean 8.3, range 4–15), and those
  hold **95%** of all gap minutes. Since adoption, the leftover is about **1 empty row
  per day**. The flag will usually say "1 unnoted", not "8 unnoted".
- **The payoff is bigger than the count suggests.** The missed gaps are the long ones
  (median unnoted gap ≈ 52m vs. 30m for noted gaps), so finishing them is what makes "Where the gaps
  went" (`gap_time.by_note`) trustworthy.
- **Bryan already wants color here.** `^worked-gap-time` (In Progress, today) makes gap
  time red in the Day Strip, matching the capture panel (`^gap-work-red-green`, done
  12-04). So the old "no colour signal" rule for Gap Notes is already being relaxed by
  him. A flag fits where things are heading. It should use **amber** so it doesn't
  collide with that red (§5.4).

**Risks and what limits them:**

| Risk | Countermeasure |
| --- | --- |
| **Homework or guilt.** Old notes full of amber "you didn't explain this" rows. | Flag only **today and yesterday** (`gaps.flag_days: 2`). Older days show empty rows quietly. Never flag the live tail. Wording stays "unnoted", never "missing" or "unexplained". Per `docs/gap-time.md`, a gap is "absence of a session record, not evidence of idleness". |
| **Shadow ledger.** Clearing the flag by typing "chill" instead of recording an off-clock session. Saturday's "Walked to Cranford to chill" (2h 35m) and "Fanwood to chill" (3h 05m) are cases where an off-clock session would be the honest record. | The sweep card keeps the **fill-instead** chip (`x=~HHMM`) on every row of the sweep, today only, as it does now. Notes explain; fills record. |
| **Junk notes just to clear the flag.** | Accepted. Any text, "?" included, is an honest note. No 🤷 placeholder is written for you. That alternative was rejected before and stays rejected. |
| **Clutter on old days.** Pre-feature days have about 8 empty rows each, 204 over 11-08 → 12-02. | Show them, muted and unflagged. They are derived, so nothing is written. This is also a fair way to backfill old days if Bryan ever wants to. |

---

## 3. Requirement changes (called out)

| # | The request said | Recommendation | Why |
| --- | --- | --- | --- |
| **R1** | "Every gap ≥15m should have a gap **bullet** in this section." | Every **noteworthy** gap gets a **row** in `## Gaps`. Rows with no note are **painted from bob's join, never written** to the file. | Keeps `decisions:gap-time-is-read-from-the-ledger` and `decisions:gap-notes-are-pin-keyed-annotations` intact. A derived row can't go stale. It needs no sync engine, no write races with an open editor, and no 200-stub backfill. See §4. |
| **R2** | "≥15m" | Use **`gaps.note_prompt`** (default 15), the floor offers, ghosts, `-u`, and `noteworthy` already use. Small gaps that already have a note keep their rows. | One threshold everywhere. A second hard-coded 15 would drift. |
| **R3** | Add **"empty gap bullet"** to the glossary | Add **"empty gap row"** (aliases: *empty gap bullet*, *unnoted gap*) to the `gap-note` strand. | It isn't a Markdown bullet, and the name should say so. The alias keeps Bryan's wording findable. Draft text in §5.1. |
| **R4** | (implicit) rows in the section | Rows go **in time order** among the noted rows. Show them on **every daily note that has a noteworthy gap**: if `## Gaps` doesn't exist yet, the plugin paints a virtual section at the end of the file. The first saved note writes the real heading, as today. | "Track all gaps in the section" means one ordered list. The lazy-heading rule stays (no file churn). |
| **R5** | "Keymap … should **transform** an empty gap bullet to a gap note" | One **Note gap** command that picks its target from the cursor (§5.3), plus a **sweep**: after a save or skip, the card moves to the next empty gap. vimrc maps `]g` / `[g`. Saving writes `- **HHMM** text` in that row's slot, so the transformation happens on screen. | In Vim mode the cursor can't land on a painted row, so the command shouldn't require it to. A sweep with USED BEFORE completion takes one keystroke per gap, which is faster than editing stubs by hand and keeps the existing card's completion. |
| **R6** | "Flagged somehow" | **Amber** tone on settled empty rows for **today and yesterday** (`gaps.flag_days`, default 2, `0` turns flagging off). Amber `· N unnoted` on the `## Gaps` heading chip and the Day Strip GAPS caption. The live tail is never flagged. Older days show muted empty rows. | Visible where Bryan looks (top of the note and the section) without nagging about history, and without clashing with the red gap time coming in `^worked-gap-time`. |
| **R7** | (not asked) | bob owns the list of empty rows: new `gap_notes.unnoted[]`. Clients stop filtering segments themselves. | Follows `decisions:mac-capture-is-a-thin-client` and the rule in `decisions:gap-time-is-read-from-the-ledger` that clients can't recompute interval math. Mac and CLI see the same set. `bob gaps list -u` already computes it. |
| **R8** | (not asked) | Keep a hand-typed blank row (`- **0835**`) **malformed**, as today. Don't add a stored "empty" row kind. | One meaning for "unnoted". Avoids changing the shared JS/Rust vectors. The paint already labels it "needs **HHMM** text". |

---

## 4. Options compared

| Option | What it is | Complete, in order | Vim-friendly | Stays right after edits | Fits decisions | Cost |
| --- | --- | --- | --- | --- | --- | --- |
| **A. Stored stubs** (literal request) | bob writes `- **HHMM**` placeholders through reconcile and capture, and deletes or moves them as the ledger changes. | ✅ Real lines | ✅ Cursor lands; `A` to type | ❌ Stale for up to 15m after JS or hand edits (tick runs reconcile every `15m`, `docs/tick.md`); stubs fight follow and partition rules | ❌ Reopens two decisions (gap rows; 🤷 / catalogs) | High: new bob-owned row kind, stub-sync engine, changes to JS twin and vectors, Log Recall and offer exclusions, editor-race handling, backfill policy |
| **A′. Stubs for closed days only** | Same as A, but written once for yesterday by the first reconcile after midnight, when the ledger has settled. | ✅ for past days, ❌ today | ✅ | ◐ Rare churn | ❌ Same conflicts | Medium-high. Leaves out today, which the request includes. |
| **B. Template heading only** | Add `## Gaps` to `_templates/daily.md`. | ◐ Ghosts appear daily, but still in one block at the bottom | ❌ | ✅ | ✅ (this was open question 4 in the Gap Notes research) | **Nearly free** |
| **C. Derived empty rows + flag + Note gap + sweep** (**recommended**) | bob emits `unnoted[]`; the plugin interleaves rows, paints a virtual section, flags amber, and adds the command and sweep. | ✅ | ✅ via command and sweep (not cursor-on-row) | ✅ Derived, so never stale | ✅ Additive; one new decision record | Medium: mostly bob-ledger-tools, small bob JSON change |
| **D. Accept hand-typed blank rows** | Parse `- **HHMM**` as an "empty" row instead of malformed. | ❌ The user writes them | ✅ | ◐ | ◐ | Medium (shared vectors), for little gain |
| **E. Do nothing** | Rely on `bob gaps list -u` and Stats Dash. | ❌ | ❌ | ✅ | ✅ | 0. But misses keep happening unseen (§1). |

**Recommendation: B now, then C.** B is a one-line vault change that makes the existing
ghosts show up every day immediately. C turns them into the experience the task describes.

**When to switch to A or A′ instead:** if Bryan needs empty rows as plain text, meaning
visible on **Obsidian mobile** (no bob there), in **Source mode**, or to `grep` and git.
If so, take **A′** (closed days only, written once after midnight) and not A. Settled
past ledgers barely change, so A′ avoids most of A's churn and race problems.

---

## 5. Recommended design (Option C)

### 5.1 Concept and glossary text

Proposed addition to the `glossary:gap-note` strand. Write it with `/sase_memory_write`
during implementation; this report doesn't edit memory.

> An **empty gap row** (aka empty gap bullet, unnoted gap) is the row Bob paints in a
> daily note's `## Gaps` section for each settled gap of at least `gaps.note_prompt`
> minutes that no Gap Note covers. It sits in time order among the note rows. Bob derives
> it from the ledger at read time and **never writes it**. When the section doesn't exist
> yet, Bob paints it at the end of the note. Saving a note on it writes an ordinary
> `- **HHMM** TEXT` row at the gap's start, so the empty row becomes a Gap Note in place.
> Empty rows are flagged (amber) for today and yesterday (`gaps.flag_days`), and muted on
> older days. Today's live open tail shows as an unflagged row once it reaches the
> threshold. An empty gap row is not a hand-typed blank `- **HHMM**`, which stays
> malformed.

### 5.2 bob-cli contract (P1, additive, no `!`)

Read `sase/memory/cli_rules.md` and `sase/memory/docs.md` before implementing. All of
this rides the daily train, with no `Cargo.toml` or `CHANGELOG.md` edits.

1. **Emit `day_span.gap_notes` for every day that has a span,** not only days with a
   `## Gaps` section. Gate `join_contents` on the span, not the section (an empty row set
   joins fine). This changes the `docs/gap-time.md` sentence "A day without the section
   is byte-identical to schema 1…". Goldens for days without a section will gain the
   block. It's additive: older clients ignore it, and the older plugin still draws nothing
   without a section, because `gapSectionClassify` checks for the heading.
2. **Add `gap_notes.unnoted[]`:** `{pin, start, end, minutes, open, flagged}` for each
   settled gap at or above the threshold with no attached note, plus today's live tail as
   `open: true, flagged: false` once it reaches the threshold. This is the same set
   `bob gaps list -u` prints. Also add `unnoted` and `unnoted_minutes` counts, which count
   settled gaps only.
3. **Make bob decide `flagged`:** true when the note's date is within `gaps.flag_days`
   days of today (default 2, meaning today and yesterday; `0` turns it off) and the gap
   is settled. The flag is computed when read, never stored.
4. **`display.summary` gains** `· N unnoted` when settled unnoted > 0, for example
   `◦ 2 of 4 noted · 2 unnoted (3h 10m) · …`. This reaches the Day Strip caption, the
   heading chip, and the Mac compact text through the existing `display.summary` path.
5. **Config:** add `gaps.flag_days` (whole days 0–7) to the existing `gaps:` namespace.
   Invalid values exit 2 before any write, like `gaps.note_prompt`.
6. **CLI:** no new subcommand is needed. `bob gaps list` already marks unnoted rows `·`.
   Optionally mark flagged ones with an amber `·` and print a one-line
   `N unnoted · note the next: bob gaps note -a HHMM -- …` hint.
7. **Stats cache:** the per-file stats cache already keys gap-note inputs
   (`GapNotesInputs::from_contents`). Check that the "no section" case still caches
   correctly after the gate change.

### 5.3 bob-ledger-tools (P2): paint, command, sweep

**Layout.** Rows go in time order. The virtual heading appears only when the file has no
`## Gaps` yet:

```text
## Gaps                                    ◦ 2 of 4 noted · 2 unnoted (3h 10m)
◦ 06:20  Trying to get field/choice descriptions…            06:20–06:55 · 35m
◦ 07:35  Abby woke up (read her "The Lion Inside")           07:35–07:55 · 20m
＋ 08:35–11:30 · 2h 55m   unnoted · ]g to note                      ← amber
┄ 11:45–now · 1h 11m     open                                        ← muted, never flagged
```

- **Interleaving.** Each empty row anchors after the last first-section note row whose pin
  is earlier than the row's start, or after the heading if there is none. Rows sharing an
  anchor go in one block widget; different anchors get different widgets. Reading view
  mirrors this. Replace `gapSectionGhosts` with bob's `unnoted[]`, keeping the segment
  filter as a fallback for older bob.
- **Virtual section.** When there's no heading but `unnoted[]` isn't empty, paint a
  heading-styled block at the end of the document (`aria-label` "Gaps, not yet written").
  It's required in Live Preview and best-effort in Reading view. Nothing is written.
- **Tones.** Flagged rows: amber text and a thin amber left rule, glyph `＋` (the ghost
  glyph already in use). Don't use `◌`, which already means off-clock in text ribbons.
  Unflagged rows keep today's muted ghost style. The heading chip and Day Strip GAPS
  caption turn amber when `unnoted > 0` on a flagged day. Forced-colors mode falls back
  to `CanvasText` with the "unnoted" word, so the flag never depends on color alone.
- **Note gap command** (`bob-ledger-tools:note-gap`, plus prev/next variants). It works
  in any daily note (today if you're not in one) and picks its target from the cursor:

  | Cursor on… | `]g` (next) | `[g` (previous) |
  | --- | --- | --- |
  | A `## Gaps` note row | Next empty row after this pin | Previous empty row before this pin |
  | A timed `## Pomodoros` row | The gap that starts at this row's end, noted or not (edit if noted) | The gap that ends at this row's start |
  | Anywhere else, or the heading | First empty row of the day | Last empty row of the day |
  | No empty rows | Notice: "All N noteworthy gaps noted ◦" | same |

  A separate **Edit gap note** action is already covered: running Note gap on a note row
  with the cursor *in* it (not `]g`) opens the card prefilled for that pin. One command
  with a `mode` argument is enough; the vimrc maps `]g`, `[g`, and optionally one key
  for edit. These open the card instead of moving the cursor, so they **don't join the
  `]]` / `[[` repeat family**. Document that difference.
- **Sweep.** Pass `api.gapNotes.open({date, pin}, {sweep: true})`. The kicker gains
  `1 of 3 unnoted`. The card's existing keys keep their meaning: **Enter with text**
  saves and moves to the next empty row, **blank Enter** skips to the next one (without
  remembering a dismissal; that only happens for offers), and **Esc** ends the sweep.
  Saving uses the existing writer: the JS twin in the active editor (undo-safe), or
  `bob gaps note -D` otherwise. After each save the next target is re-read from bob's
  fresh `unnoted[]`, never computed in JS. The fill chip stays visible today.
- **Prompts are unchanged.** Offers, dismissals, and `{key: minutes}` memory work as
  before. The flag and offers are independent: skipping an offer leaves the row flagged,
  which is the point.

### 5.4 Coordinate with `^worked-gap-time`

That task makes Day Strip gap time **red** to match the capture panel. The unnoted flag
should be **amber** and sit on the caption (`· 2 unnoted`), not on the Gap Time number.
"How much gap" (red) and "how much is still unexplained" (amber) are different facts.
Whichever change lands second must keep the two hues apart.

### 5.5 Bob Mac Capture (P3, optional)

Under `decisions:mac-capture-is-a-thin-client`, the Mac picks up `· N unnoted` for free
through `display.summary`. Optional extra: tint flagged gap threads amber on the idle
ribbon, using bob's `unnoted[].flagged`. A Mac sweep is out of scope. The Mac card
already exists for prompts, and noting past gaps belongs in Obsidian.

### 5.6 Deferred: a `g` walk-attention family

A real `g` family in `bob walks` (with a walker-footer chip and a Mac idle mark,
`docs/walks.md`) would nudge Bryan from anywhere. Leave it out of v1: the Day Strip and
section flag sit right where gaps are noted. Revisit if flagged rows sit unanswered for
more than about 2 days.

---

## 6. Decisions and memory

- **Governing decisions (cited):**
  - `decisions:gap-time-is-read-from-the-ledger`: kept. Empty rows are derived.
  - `decisions:gap-notes-are-pin-keyed-annotations`: kept. No stored range, stub, or
    🤷. Its "Reopens when" says *"Bryan chooses to make Gap Notes alter … prompting
    behavior"*. Flagging isn't prompting, so this adds to the decision rather than
    reopening it.
  - `decisions:gap-notes-follow-their-stretch`: unchanged. Empty rows have no pin to
    follow.
  - `decisions:mac-capture-is-a-thin-client`: bob owns `unnoted[]` and `flagged`.
  - `decisions:gap-fill-tokens-pin-the-clock`: the sweep keeps the `x=~HHMM` chip.
  - `decisions:decision-rules-are-read-at-planning-time`: the planner must re-read the
    roster.
- **New decision record (proposed): `unnoted-gaps-are-painted-never-written`.**
  - **Claim:** every noteworthy gap has a row in `## Gaps`. Unnoted rows are derived from
    bob's join and painted in time order, never stored. They are flagged amber for
    `gaps.flag_days`.
  - **Rejected:** stored stubs (A), stubs for closed days only (A′), accepting blank rows
    (D), red flags, flagging every past day, and flagging the live tail.
  - **Reopens when:** Bryan needs empty rows outside the plugin (mobile, Source mode,
    grep).
  - **Evidence:** this report.
- **Glossary:** `gap-note` gains the §5.1 paragraph. `day-strip` gains the amber
  `unnoted` caption. Write both with `/sase_memory_write`.
- **Docs:** `docs/gap-notes.md` (empty rows, `unnoted[]`, Note gap and sweep),
  `docs/gap-time.md` (the `gap_notes` gating sentence and summary format),
  `docs/reference/configuration.md` (`gaps.flag_days`), and bob-ledger-tools reference
  docs (Gaps section paint, Gap Note card).

---

## 7. Phasing

| Phase | Repo | Scope | Ships value alone? |
| --- | --- | --- | --- |
| **P0** (today, about 1 minute) | vault | Add `## Gaps` as the last line of `_templates/daily.md`. Note that a managed clear that empties the section removes the heading again (`docs/gap-notes.md` § Writer rules). That's acceptable, or the writer could keep a heading that came from the template. | ✅ Ghost rows appear every new day. |
| **P1** | bob-cli | §5.2 items 1–7, conformance cases (`join` group: an `unnoted` list with and without a section, flag window, live tail), docs, and memory. | ✅ The CLI and every `display.summary` reader show `N unnoted`. |
| **P2** | bob-plugins | §5.3: interleaved rows, virtual section, tones, Note gap command, sweep, the `]g` / `[g` vimrc lines (vault `obsidian_vimrc.md`), and `bob plugins sync`. | ✅ The full experience. |
| **P3** (optional) | bob-mac-capture | Amber threads. Gate on exact-SHA macOS CI. | Nice to have. |

**Tests that must exist:**
- A no-section day emits `gap_notes` with `unnoted[]`.
- The 14 / 15-minute threshold edge.
- Flag window edges: today, yesterday, and 2 days ago.
- The live tail is never flagged.
- A gap whose only note is mid-gap isn't listed (the first pin owns the head).
- Interleaving anchors work when rows share a gap, sit before the first note, or the
  section is empty.
- The virtual section draws nothing when there are 0 unnoted.
- The sweep re-reads after each save, including when a save turns the next target into a
  covered or stale pin (it refuses inline and the sweep moves on).
- Older bob falls back to the segment filter.
- Forced-colors mode works.
- No geometry changes: every numeric `day_span` field is byte-identical with and without
  the `unnoted` work.

---

## 8. Open questions for Bryan

1. **Mobile or plain text?** Do you need empty rows on Obsidian mobile, in Source mode,
   or in grep/git? If yes, switch to **A′** (stubs written once per closed day). If no,
   **C** as recommended.
2. **Flag window:** today and yesterday (recommended), today only, or the whole current
   week?
3. **`]g` / `[g`:** OK for keys that open the card instead of moving the cursor? Or would
   you rather have one Obsidian hotkey, plus `]g` kept free for a future real walk?
4. **P0 now?** Add `## Gaps` to the daily template today, before the code lands?

---

## Provenance

- **Vault (read-only):**
  - `~/bob/bob.md:62-67` (`^all-gaps-in-section`) and `:72-77` (`^worked-gap-time`).
  - `~/bob/done/bob_done.md` (gap history tasks).
  - Daily notes `2026/20261203–20261206.md` (`## Gaps`, `## Pomodoros`, and `## Events`
    rows for the 19:00 Basketball and 11:30 Swings events).
  - `_templates/daily.md`, `.obsidian/app.json` (`vimMode: true`), `obsidian_vimrc.md`,
    `.obsidian/hotkeys.json`.
- **Measurements:** `bob gaps list -D DAY -f json` (bob 0.6.0) for every day
  2026-11-08 → 2026-12-06. Counts of gaps, gaps of 15m or more, noted, unnoted, and
  minutes were summarized with throwaway scripts. Numbers are in §2.
- **bob-cli `55c2f49f`:**
  - `docs/gap-notes.md` (all of it), `docs/gap-time.md` (definition and `gap_notes`
    block), `docs/tick.md` (reconcile every 15m), `docs/walks.md`.
  - `docs/reference/plugins/bob-ledger-tools.md` (Gap Note card, prompts, Gaps section
    paint, Day Strip).
  - `src/native/gap_notes/{mod.rs:160 join_contents, parse.rs:386 blank text → malformed,
    join.rs}`, `src/native/stats/span.rs` (join gating).
- **bob-plugins `origin/master`:**
  - `plugins/bob-ledger-tools/src/278d-plugin-gap-section-model.js` (`gapSectionGhosts`,
    `buildGapSectionGhostElement`).
  - `278e-plugin-gap-section-paint.js` (`gapSectionClassify` returns null with no
    section; one ghost block after the last row, `:662`).
  - `249z-plugin-gap-note-card-api.js` (`open({date, pin})`).
  - `248m-plugin-schema-double-equals.js` (the bare `+` / `-` / `=` gate is taken on card
    notes, so the command shouldn't use `+`).
- **Memory (audited reads):**
  - `roster:decisions`.
  - Decisions `gap-time-is-read-from-the-ledger`, `gap-notes-are-pin-keyed-annotations`,
    `gap-notes-follow-their-stretch`, `gap-fill-tokens-pin-the-clock`,
    `start-now-shows-the-gap-it-brackets`, `named-clock-pins-record-their-placeholder`.
  - Glossary `gap-note`, `gap-time`, `day-strip`, `pomodoro`, `off-clock-pomodoro` (with
    linked strands).
- **Prior research (audited reads):** `research:202612/gap_notes/gap_notes.md`
  (consolidated Gap Notes design, including open question 4 on the daily-template
  heading, and the rejected 🤷 and catalog options) and
  `research:202612/gap_note_prompt_missing_after_x_capture.md` (the Mac decode bug behind
  the two 12-03 misses).
