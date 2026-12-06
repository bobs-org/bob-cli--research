# Tracking every noteworthy gap in `## Gaps`: consolidated research on `^all-gaps-in-section`

> **Research query:** Is working the `^all-gaps-in-section` task in `~/bob/bob.md` truly
> desirable, and if so, what is the best implementation for it? Adjust any requirements
> that should change, and clearly call those adjustments out.

![Infographic: make unnoted gaps visible. Since launch 27 of 31 settled noteworthy gaps were noted, 4 were missed (5h 10m), and 1–2 unnoted gaps per day are expected; background calendar settles and a since-fixed client decode loss leave a blind spot; the preferred design stores pin-only empty gap bullets that turn into Gap Notes when text is added, with painted rows as the fallback; guardrails and the storage decision Bryan must approve first](unnoted_gap_inventory_infographic.png)

## Bottom line

**The feature is desirable — all five researchers independently confirmed the need with
[converging vault evidence](#evidence-that-the-need-is-real-and-prompts-cannot-meet-it).**
Since Gap Notes launched (2026-12-03), Bryan has noted **27
of 31** settled noteworthy gaps (87%), including 100% of the gaps that got an offer. The
four misses are the **largest** gaps (5h 10m total, median unnoted gap ≈ 52m vs ≈ 30m
noted), and every one arose where the offer engine is *designed* never to fire: two were
settled by `bob task reconcile` / `bob gcal sync` around off-clock calendar events
(`docs/gap-notes.md` offer rule, "Never" row — verified), and two were lost to a
since-fixed Mac Capture decode bug
(`research:202612/gap_note_prompt_missing_after_x_capture.md`). Better prompts cannot
close this hole; only a persistent, visible inventory of unnoted gaps can.

**The one real decision is [storage](#the-storage-fork).** The swarm split 3–2:

- **Painted, never written** (cdx, cld, mus): derive unnoted rows from the ledger at
  read time, paint them into (or as a virtual) `## Gaps`, and keep the file
  authored-prose-only.
- **Stored pin-only empty bullets** (grk, gem): Bob writes `- **HHMM**` rows (no text,
  no range, no duration) for unnoted noteworthy gaps and prunes them when the ledger
  moves on.

**Lead ruling: recommend the stored empty-bullet projection, contingent on Bryan
explicitly accepting a new decision record**, because (a) the vault is Vim-first
(`vimMode: true` — verified) and ghost widgets structurally cannot hold a Vim cursor or
appear in Source mode, mobile, git, or grep; (b) the one real production failure so far
was a *client-side* rendering/decode loss, and a stored row is the only inventory that
survives client failures; (c) gem's git-replay audit shows pin-only rows are cheap to
keep true (zero churn on the 27% of gaps whose *end* shifts; prune/re-pin handles the
rest), riding the exact atomic writes (`capture`, `reconcile`, `gcal sync`) that already
rewrite the daily note; and (d) the task as written asks for bullets that "transform"
into notes — stored rows implement Bryan's words, painted rows reinterpret them. The
derived design remains a fully specified fallback (see
[the fallback design](#fallback-design-with-hardened-painted-ghosts)) if Bryan prefers to
keep `## Gaps` authored-only, and the [requirement adjustments](#requirement-adjustments)
section lists the adjustments that hold **under either architecture** (threshold reuse,
never-counts-as-noted, no auto-backfill, quiet flagging, settled-gaps-only).

This supersedes parts of two accepted decisions (see
[what the governing decisions actually say](#what-the-governing-decisions-actually-say)),
which only Bryan can authorize — that is the first of the
[open questions for Bryan](#open-questions-for-bryan).

## The task as written

**Research question.** Is `~/bob/bob.md` `^all-gaps-in-section` — *"Track all >=15m
gaps in 'Gaps' section!"*, with child requirements to (1) add an **empty gap bullet**
concept to the Gap Note glossary entry, (2) add a **keymap for noting past gaps** that
transforms an empty gap bullet into a Gap Note, and (3) **flag empty gap bullets** —
truly desirable, and if so, what is the best implementation? Requirement adjustments
are called out explicitly in [Requirement adjustments](#requirement-adjustments).

`~/bob/bob.md:62-67`, Next & In Progress, created 2026-12-06, currently `[*]`:

```markdown
- [*] #task Track all >=15m gaps in "Gaps" section! [created::2026-12-06] ^all-gaps-in-section
	- [ ] Add concept of "empty gap bullet" to “gap note” glossary entry!
	- [ ] Add keymap to allow adding gap notes on past gaps! This should transform an empty gap bullet to a gap note!
	- [ ] Empty gap notes should be flagged somehow (so the user is aware that they should probably add a gap note).
	- **Notes**
		- Every gap >=15m should have a gap bullet in this section!
```

gem's git forensics date the motivation precisely: at 11:46 on 2026-12-06,
`bob task reconcile` auto-settled the off-clock `Swings!` MEET (`1130-1145`), silently
closing a **2h 55m** gap (08:35–11:30) with no prompt; Bryan filed this task 49 minutes
later. "Past gaps" means already-settled stretches — earlier today and older days — not
only the latest offer candidate.

## Evidence that the need is real and prompts cannot meet it

### Usage since launch

Lead-spot-checked against live `bob gaps list`.

| Date | Noteworthy (≥15m, settled) | Noted | Unnoted | Real `## Gaps` section |
| --- | ---: | ---: | ---: | --- |
| 2026-11-29 … 12-02 (pre-launch) | 9 / 6 / 8 / 6 | 0 | 29 | no |
| 2026-12-03 (launch) | 11 | 8 | 3 (30m + 30m + 1h 15m) | yes |
| 2026-12-04 | 7 | 7 | 0 | yes |
| 2026-12-05 | 10 | 10 | 0 | yes |
| 2026-12-06 (midday) | 3 | 2 | 1 (2h 55m) | yes |

Three conclusions all five reports share:

1. **Bryan treats Gap Notes as a complete daily accounting**, not an occasional
   annotation. The original design assumed high skip rates; real use disproved that.
2. **The misses are structural, not behavioral.** All four post-launch misses were
   either background-settled (the 12-03 Basketball and 12-06 Swings off-clock MEETs —
   the offer rule's "Never" row covers `bob gcal sync`, reconcile, fills, resizes, and
   hand edits; verified at `docs/gap-notes.md:193`) or lost to the Mac decode bug. gem's
   wider 14-day audit: 17 of 98 settled ≥15m gaps (17.3%) were bracketed by auto-settled
   off-clock events, and on 11 of 14 days the **final gap of the day** was — evening
   family events are exactly where the largest unnoted gaps accumulate.
3. **Steady-state volume is small.** Interactive gaps get noted at ~100%, so roughly
   **1–2 unnoted gaps per day** would wait for attention. The flag will usually say
   "1 needs note," not "8."

### What exists today and the four verified holes

Later annotation already has machinery: ghost rows (`＋ 14:15–14:50 · 35m`) paint
unnoted ≥threshold gaps in Live Preview and Reading view and open the Gap Note card on
click; the card API takes `{date, pin}` for any day; `bob gaps note -D DAY -a HHMM`
writes any day's note; the Day Strip ribbon has `n`/Alt+Click. The lead verified each
hole the swarm reported:

| Hole | Verification |
| --- | --- |
| **No section → nothing at all.** Without a real `## Gaps` heading, `join_contents` returns `None`, `day_span.gap_notes` is omitted, the plugin classifier returns null, and no ghosts render. Pre-launch days (29 unnoted noteworthy gaps) are fully invisible in-note, and `bob gaps check` reports them clean. | bob-cli `src/native/gap_notes/mod.rs:159-168`; plugin `278e` classifier |
| **Ghosts sit out of order, in one block, cursor-proof.** All ghosts render as a single CodeMirror `Decoration.widget({block: true})` appended after the last authored row, so early unnoted gaps sort below later notes, and a Vim-mode cursor cannot land on them (`vimMode: true` verified). They also vanish in Source mode, mobile, git, and grep. | `278e-plugin-gap-section-paint.js:839`; `.obsidian/app.json` |
| **The live open tail never ghosts.** `gapSectionGhosts` walks settled `segments` only; today's open tail lives in `live`. | `278d-plugin-gap-section-model.js:432-438` |
| **Zero keyboard entry points.** No `addCommand` in any plugin opens the Gap Note card; `]g`/`[g` are unbound; ghost Enter/Space requires focusing an uncursorable widget. | grep across bob-plugins |

Two live card defects (gem, lead-confirmed in `249y-plugin-gap-note-card-modal.js`):
opened by `{date, pin}` the card shows a bare `GAP · 08:35` kicker with no end/duration
or mini-ribbon, does **not prefill** existing text when editing, and renders the
`record it x=~HHMM ⧉` fill button **without any date gate**, offering an invalid
today-only fill on past days. These need fixing under either architecture (see
[Keymaps and card fixes](#keymaps-and-card-fixes)).

Also verified: hand-typed `- **0835**` with no text parses as `malformed` today
(`parse.rs`), the writer refuses blank text (`write.rs:33,82`), the daily template has
no `## Gaps`, and Bryan's config sets no `gaps:` keys, so the default
`gaps.note_prompt: 15` applies (the documented `off` fallback to the 5-minute numbering
floor is about the config contract, not Bryan's current state).

## The storage fork

### The two architectures

**Painted (cdx, cld, mus).** bob emits an additive `unnoted[]`/review block for every
day with a span; the plugin interleaves derived rows among authored notes in time
order, paints a *virtual* `## Gaps` section when no heading exists, and a command
(`]g`/`[g` or palette) opens the existing card, optionally sweeping through remaining
unnoted gaps. Nothing is ever written until a note is saved. Strengths: zero vault
churn, nothing can go stale, no decision records touched, lowest homework/guilt risk.
Weaknesses: invisible outside Live Preview/Reading (Source, mobile, git, grep, other
agents), dies with a cold/stale stats cache or a client bug (the one failure class
already observed in production), Vim cursor still cannot land on a gap, and the
virtual-section/interleaved multi-slot widget work is the fragile kind of CodeMirror
plumbing. (One cdx premise corrected: the current ghost paint already uses a
`StateField`, not a `ViewPlugin` — `278e:738` — so that migration risk is already
retired, but the interleave/virtual-section complexity stands.)

**Stored (grk, gem).** `- **HHMM**` with no text becomes a first-class
`GapRowKind::Empty`: a Bob-owned, pin-only projection of each settled unnoted
noteworthy gap, inserted in pin-sorted order by an idempotent set-reconciler that rides
the existing atomic daily-note writes (`bob capture`, `bob task reconcile`,
`bob gcal sync`), pruned or re-pinned when the ledger moves on, and transformed in
place into an authored Gap Note by the card, CLI, or direct typing. Strengths: real
buffer lines (Vim cursor, `A` to type, `j`/`k`), visible everywhere plain text is,
survives every client failure, renders with zero new widget machinery, and implements
the task's own "empty gap bullet → gap note" wording. Weaknesses: Bob now writes
scaffolding rows into a prose section (needs a sync engine plus twin-grammar and
vector updates), brief drift windows after raw hand edits until the next reconcile
(same windows authored-note follow repair already has), slightly more vault-sync
churn, and a mild homework/guilt risk.
[The client-failure diagram](#figure-inventory-survives-client-failure) traces both
paths: painted rows show only while the client and stats cache work, whereas the
proposed stored pin-only rows persist through client failures.

<div id="figure-inventory-survives-client-failure">

```mermaid
---
title: "Which proposed inventory survives a client failure?"
accTitle: "Painted versus stored unnoted-gap inventory"
accDescr: "Painted rows require a working client and cache. Proposed stored pin-only rows remain in the daily note through client failures; adopting storage requires approval."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 140
---
flowchart TB
  subgraph PAINT["Painted proposal (fallback)"]
    P["`**Unnoted gap**<br/>Read from ledger`"]
    PC{{"`**Client/cache works?**`"}}
    PA["`**Visible rows**<br/>Live Preview / Reading`"]
    PF["`**No inventory**<br/>Client/cache unavailable`"]
    P -.->|"derive at read time"| PC
    PC -.->|"Yes"| PA
    PC -.->|"No"| PF
  end
  subgraph STORE["Stored proposal (approval needed)"]
    S["`**Unnoted gap**<br/>Read from ledger`"]
    SF["`**Pin-only file rows**<br/>Real buffer lines`"]
    SA["`**Inventory remains**<br/>Vim · Source<br/>mobile · git`"]
    S -.->|"existing atomic write"| SF
    SF -.->|"even if client fails"| SA
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class P,PC,S focus
  class PA,PF muted
  class SF,SA outcome
  class P,PC,PA,PF,S,SF,SA proposed
  style PAINT fill:none,stroke:#3B78C2
  style STORE fill:none,stroke:#2E7D4F
```

_Stored pin-only rows preserve inventory through client failures; painted rows depend on client rendering. Storage remains subject to approval._

</div>

gem's git-replay audit (6 days, 45 final ≥15m gaps) is the decisive engineering
evidence on maintenance cost: 26.7% of gaps shift their **end** after settling (zero
file churn for a pin-only row), 20.0% vanish (auto-prune required), 4.4% shift their
start (re-pin), 0% split. Pin-only storage plus prune/re-pin covers every observed
mutation.

### What the governing decisions actually say

The lead re-read the records.

- `decisions:gap-time-is-read-from-the-ledger` — claim includes "Bob reads the ledger
  and **writes no gap rows or counters**"; rejected alternative: "persist gap rows or
  counters." Reopens when "**Bryan chooses** a different day envelope, or the ledger
  can no longer represent timed sessions faithfully."
- `decisions:gap-notes-are-pin-keyed-annotations` — claim includes the **sparse**
  `## Gaps` section and "**skipping writes nothing**"; rejected: stored ranges,
  generated phrase catalogs, prompting on every gap, and 🤷 bullets. Reopens when the
  ledger can't identify a gap by pin "or **Bryan chooses** to make Gap Notes alter time
  measures or prompting behavior."
- The original Gap Notes research (`research:202612/gap_notes/gap_notes.md`) rejected
  "a generated catalog **with ranges/durations**" because it "rots on every ledger
  edit," rejected a 🤷 placeholder **on skip**, and left the daily-template `## Gaps`
  heading as its open question 4 (recommended lazy at the time).

Honest reading: a pin-only empty bullet is *not* the rejected catalog (no ranges, no
durations, no counters — geometry stays read-time) and *not* a skip marker (skip still
writes no phrase; the inventory row exists because the **gap** is unnoted, written by
the ledger writers, not by Esc — that distinction is load-bearing). But "writes no gap
rows" and "sparse section" are plain words, and neither record's reopen clause names
this case except through "Bryan chooses." So the stored design requires a **new
accepted decision record** (proposed: `empty-gap-bullets-track-unnoted-gaps`) marking
both records partly superseded via `metadata.status`/`superseded_by` — never edited in
place. Filing `^all-gaps-in-section` signals Bryan wants this revisited; it is not yet
Bryan's acceptance. mus's dissent — that reopening needs new evidence — is answered by
the evidence in
[Evidence that the need is real](#evidence-that-the-need-is-real-and-prompts-cannot-meet-it):
the sparse design's core assumption (high skip rates, offers suffice) was disproved
within four days of real use.

### Ruling

Stored empty bullets, for the four reasons in [the bottom line](#bottom-line) —
contingent on Bryan accepting the decision change (question 1 of the
[open questions for Bryan](#open-questions-for-bryan)). If Bryan declines, build
[the fallback design](#fallback-design-with-hardened-painted-ghosts); it delivers the
task's *intent* (complete visible inventory + keymap + flag) while reinterpreting
"bullet" as a painted row, and that reinterpretation must then be called out on the
task itself.

## Requirement adjustments

Explicitly called out: adjustments to `^all-gaps-in-section` as written. A1 is the
architecture choice; A2–A9 hold under either architecture.

| # | Task said | Recommendation | Why |
| --- | --- | --- | --- |
| **A1** | "Every gap >=15m should have a gap **bullet** in this section" | Every settled noteworthy gap gets a **pin-only Bob-owned row** `- **HHMM**` (no text, no range, no duration), maintained by capture/reconcile/gcal-sync and a manual `bob gaps sync`. *(Fallback, [hardened painted ghosts](#fallback-design-with-hardened-painted-ghosts): a painted row, and the task wording changes to "appears in the Gaps inventory".)* | Real lines serve Vim, Source, mobile, git, and survive client failures; pin-only keeps all geometry read-time. Requires a new decision record ([governing decisions](#what-the-governing-decisions-actually-say)). |
| **A2** | ">=15m" hardcoded | Reuse **`gaps.note_prompt`** (default 15; `off` disables offers *and* empty bullets), plus an additive **`gaps.track_empty: true`** opt-out. Gaps under threshold with authored notes keep their rows. | One threshold across offers, `noteworthy`, `-u`, ghosts, and bullets; a second 15 would drift; the opt-out makes the whole feature reversible if it ever feels like homework. |
| **A3** | (implicit) all gaps, including the live tail | **Settled gaps only — never materialize today's live open tail.** Paint the tail as an unflagged "open" row once it crosses threshold (closing the verified ghost hole). | An unbracketed tail is outside Gap Time until bracketed; a stored tail bullet would need timer-driven writes and leave a zombie row at midnight. (grk dissented — include the tail at `since` — but the midnight/urgency cost outweighs the one-row benefit.) |
| **A4** | "Add concept of 'empty gap bullet' to gap note glossary" | Keep, as a **distinct row kind**, not a Gap Note: pin-only projection; never counts in `noted`/`noted_minutes`, never wears `◦`, never suppresses offers, never enters Log Recall. Draft text in [Memory and docs](#memory-and-docs). | Today blank text is `malformed` and the writer refuses it; the glossary must separate inventory from authored prose or every counter and recall surface lies. |
| **A5** | "Keymap … transforms an empty gap bullet to a gap note" | Keep the in-place transform. Ship **two entry points**: `Ctrl+Enter` on any `## Gaps` row (Bank Row muscle memory; gem verified conflict-free) and **`Alt+G`** "note gap" from anywhere on a daily note (gap picker when off a gap row; fits the `Alt+{F,N,P,Z}` card family). Direct typing after the pin is also a valid transform. *(Alternative: cld's `]g`/`[g` vimrc motions + card sweep — verified unbound — if Bryan prefers bracket motions; question 2 of the [open questions](#open-questions-for-bryan).)* | Zero gap commands exist today (verified); with stored rows the cursor can finally land on a gap, so both row-local and anywhere entry points become natural. |
| **A6** | "Empty gap notes should be flagged somehow" | **Quiet, layered, never red:** warning-tinted row paint + heading chip (`◦ 2 of 4 noted · 1 needs note`), an above-the-fold Day Strip caption, and the Mac idle count via `display.summary` — wording "needs a note"/"unnoted", never "missing"; exit-0 in `bob gaps check` (only *stale* bullets lint). Never flag the live tail. Optionally limit the tint to today+yesterday (cld's `gaps.flag_days`). | A gap is unrecorded time, not an error. Red is being claimed by `^worked-gap-time` for the Gap Time *amount*; "how much gap" and "how much is unexplained" are different facts and need different hues. `## Gaps` sits below the fold, so a top-of-note signal is required. |
| **A7** | (unspecified) day scope | Auto-sync **today** (and yesterday when `gcal sync` writes it); **never auto-backfill history**. Optional one-shot `bob gaps sync -D DAY \| -r RANGE` for chosen days. | Pre-feature days would sprout ~29–200 flagged rows overnight — manufactured homework. Unanimous across all five reports. |
| **A8** | (unspecified) lifecycle | **Childless empty bullets are Bob-owned scaffolding** (auto-pruned/re-pinned silently, no covered-warning); any text or indented child makes the row human prose Bob never deletes. Hand-deleting a bullet on today's note gets re-inserted while the gap stays unnoted (fill-instead is the dismiss gesture); a v2 tombstone (`- ~~**HHMM**~~`) is deferred. | gem's audit: 20% of gaps vanish and 4.4% re-pin during normal editing; without auto-prune, 1 in 5 bullets goes stale. |
| **A9** | (not asked) | Suppress ghost widgets wherever an empty bullet exists (ghosts remain the fallback for older bob or `track_empty: false`), and teach `bob gaps check`/`list` the `empty` counts. | Duplicate ghost+bullet rows would clutter; check currently reports section-less days clean. |

## Recommended design with stored empty gap bullets

### Grammar and semantics

```markdown
## Gaps

- **0620** Trying to get field/choice descriptions added to sase_blog_zettel
- **0735** Abby woke up (read her "The Lion Inside")
- **0835**
```

- New `GapRowKind::Empty` (JS twin `"empty"`) beside `Note`/`Malformed`, in the shared
  `tests/fixtures/gap_notes/vectors.json` so Rust and the JS twins (`065`, `066`)
  update together. Duplicate-pin detection spans both kinds.
- Join classifies empties against the day span (attached / below-threshold /
  already-noted / covered / outside) in a separate `empty` list; they never enter
  `attached`, `noted`, `noted_minutes`, offer suppression, `by_note`, or Log Recall
  (`log_history` skips them without raising `excluded.unparsed`).
- Writer: `ensure_empty(pin)` inserts sorted (creating `## Gaps` lazily, dropping the
  heading when the section empties, as today); `upsert(pin, text)` **replaces an empty
  row in place**, preserving children; blank text stays refused for authored writes. A
  gap whose only note sits mid-gap gets **no** bullet at its head — the first authored
  pin already owns the stretch (`decisions:gap-notes-follow-their-stretch`).
- Multiple authored pins partitioning one gap are untouched; ensure writes at most one
  bullet per fully unnoted gap, at the gap start.

### Sync lifecycle

![A settled unnoted gap of at least the threshold gets a Bob-written empty gap bullet; adding text turns it into an authored Gap Note; prune and re-pin keep childless bullets true to the ledger](empty-bullet-lifecycle.png)

*Empty bullets are disposable inventory: Bob prunes or re-pins childless rows as the
ledger moves, while any row with text or children becomes human prose Bob never
deletes. (Rendered 786.5 × 1006 px, fit 83.0%, mermaid-cli 12.0.0 under the PDF
config; source `empty-bullet-lifecycle.mmd` beside this report.)*

The reconciler is pure and idempotent: desired pin set = starts of settled noteworthy
gaps with zero authored notes; it touches only childless `Empty` rows in the first
`## Gaps` section, never rewrites rows with text, and runs inside the **same atomic
write** at these hook points (no extra commits on the normal path):

| Hook | Why it suffices |
| --- | --- |
| `bob capture` (after follow/`-g` staging) | Reuses the just-computed post-write day span; a `-g` note means no bullet; an Esc on the offered card leaves the bullet on disk — the file inventory no longer depends on the card surviving (the 12-03 decode incident class). |
| `bob task reconcile` | The background settle that created the 2h 55m hole writes its own bullet in the same commit; also heals drift from Obsidian hand edits on today. |
| `bob gcal sync` (today + yesterday) | Catches evening born-done MEETs before morning review without touching archives. |
| `bob gaps sync [-D DAY \| -r RANGE] [-d]` | Explicit opt-in for history; dry-run previews. (Name per `cli_rules.md` at implementation; `ensure` is the alternative.) |

### Keymaps and card fixes

- `Ctrl+Enter` on a `## Gaps` row: empty bullet → card for `{date, pin}`, transforming
  in place; authored note → card **prefilled** for edit; covered/outside bullet → clean
  refusal notice.
- `Alt+G` anywhere on a daily note: card directly when on a gap row; otherwise a
  keyboard-first gap picker from `bob gaps list -D DAY -f json` (works on past days
  with no section yet; from a non-daily note targets today).
- Card upgrades (needed regardless of architecture): full kicker
  `GAP · 08:35–11:30 · 2h 55m` + neighbour mini-ribbon when opened by `{date, pin}`;
  prefill on edit; **hide the `x=~HHMM` fill button when the date is not today** (live
  bug, lead-confirmed). Esc/blank Enter still write nothing; the fill-instead chip
  stays on today (shadow-ledger countermeasure).
- v1 keeps the card closing on save (most days have one empty bullet); cld's sweep
  (save/skip advances to the next unnoted gap, re-read from bob each step) is the
  natural follow-up if multi-bullet days prove common. No `]s` or new walk-family
  integration in v1 (`decisions:review-walk-is-tiered`).

### Contracts and JSON

Additive, no `!`, rides the daily train.

- `day_span.segments[].notes` / `live.notes` keep **authored notes only** — older
  plugins and Mac builds never draw false `◦` rings.
- `day_span.gap_notes` gains `empty_count`, `empty: [{at, line, start, end, minutes}]`,
  `stale_empty: [{at, line, reason}]`; `display.summary` gains `· N needs note` so Day
  Strip, heading chip, and Mac inherit the flag for free
  (`decisions:mac-capture-is-a-thin-client` — bob owns the set; clients never filter
  segments themselves).
- `bob gaps check`: valid attached bullets → `counts.empty`, exit 0; only stale
  bullets lint, with `bob gaps sync` as the fix command. `bob gaps list` marks
  needs-note rows.
- Stats per-file cache schema bump so `kind: "empty"` round-trips.
- Every existing geometry/golden must be byte-identical with and without bullets.

### Memory and docs

Glossary draft for `glossary:gap-note` (write via `/sase_memory_write` at
implementation, with the new decision record and the two partial supersessions):

> An **empty gap bullet** is a column-0 `- **HHMM**` row in `## Gaps` with no text:
> Bob-owned scaffolding for a settled unnoted gap of at least `gaps.note_prompt`
> minutes (default 15; `gaps.track_empty` opts out). It stores no range or duration,
> never counts as noted, never wears a `◦` ring, never suppresses offers, and never
> enters Log Recall. Adding text — card, keymap, `bob gaps note`, or typing on the
> line — turns it into a Gap Note in place. When a fill or edit covers its gap, shifts
> the start, or shrinks it below threshold, Bob re-pins or prunes a childless bullet
> silently; a row with text or children is human prose and is never deleted. Not a
> skip marker, a ghost widget, a hand-typed blank (still refused for authored writes),
> or a fill.

Docs: `docs/gap-notes.md` (row grammar, ensure/sync, check), `docs/gap-time.md` (the
"appears only when… real `## Gaps` section" sentence), configuration reference,
bob-ledger-tools reference. No `Cargo.toml`/`CHANGELOG.md` edits
(`decisions:bob-cli-releases-ride-a-daily-train`).

### Phasing and tests

| Phase | Repo | Scope |
| --- | --- | --- |
| **P0 (optional, ~1 min, no code)** | vault | Add `## Gaps` to `_templates/daily.md`: the existing ghosts then appear every day immediately, probing whether visibility alone closes most of the hole while P1–P2 are built. Reverses the prior research's open question 4 with four days of usage evidence. Remove it again once ensure owns section creation. (grk dissented — prefers staying lazy; the heading is harmless interim scaffolding either way.) |
| **P1** | bob-cli | [Grammar and semantics](#grammar-and-semantics) through [Contracts and JSON](#contracts-and-json): `Empty` kind, reconciler + hooks, `bob gaps sync`, check/list/JSON, config keys, vectors, cache bump, docs, glossary + decision records. |
| **P2** | bob-plugins | JS twins from shared vectors; on-line empty-row paint + flag layers; ghost dedup; Day Strip caption (+ dedup-key update so it repaints); `Ctrl+Enter` claim + `Alt+G` picker; card upgrades; `bob plugins sync`. |
| **P3 (small)** | bob-mac-capture | Decode `empty_count` additively for the idle ribbon count; exact-SHA macOS CI gate. The Mac card already transforms bullets after P1 with zero Swift changes. |

Key tests (merged from all five): no-section day emits the block and bullets; 14/15m
edge; mid-gap-note gap gets no head bullet; head backfill re-pins; whole fill prunes
without covered-warnings; bullet-with-children survives; sync idempotence; live tail
never stored/flagged and disappears at rollover; offers/dismissals unchanged; Esc
leaves the bullet; `noted`/`by_note`/Log Recall exclude empties; every `day_span`
numeric byte-identical; forced-colors flag legibility; older-bob fallback to ghosts.

## Fallback design with hardened painted ghosts

For use if the file must stay authored-only.

Keep "skip writes nothing" absolute: emit `day_span.gap_notes` for every day with a
span (gate on the span, not the section); add `unnoted[]` + counts; interleave ghost
rows chronologically; paint a virtual `## Gaps` at the trailing position when no
heading exists (and register it for the day's stats refresh — the no-section classifier
currently returns before subscribing); show the live tail as an unflagged open row; add
the same `Alt+G`/picker command and card fixes; flag via the same chip/Day
Strip/summary layers; optionally teach `check` an unnoted warning class (exit 0).
Costs: the inventory stays invisible in Source/mobile/git/grep and vanishes with cold
caches or client bugs; the Vim cursor still cannot land on a gap; the interleaved
multi-slot widget + virtual section is the project's most fragile CM6 work. Choose
this only if Bryan positively wants `## Gaps` to remain authored-prose-only.

## Risks and countermeasures

For the stored design.

- **Homework/guilt.** Quiet tone, "needs a note" wording, no red, no streaks, steady
  state 1–2 rows/day, `gaps.track_empty: false` escape hatch, no history backfill.
- **Shadow ledger** (typing "chill" instead of recording off-clock time). The card
  keeps fill-instead one gesture away; a note explains, a fill records — load-bearing
  for the `<=4 hours of gap time` intention.
- **Vault-sync churn.** Bullets ride existing atomic writes; watch conflicts for a
  week after P1 (named reopen condition of the new decision).
- **Twin drift.** `empty` lands in the shared `rows`/`write` vectors on day one; the
  JS twins copy byte-for-byte.
- **Stale windows after raw hand edits** (until next reconcile, ≤15m tick): same
  window authored-note follow repair already has; paint mutes stale bullets
  (`covered · run bob gaps sync`) so they never falsely nag.

## Where the researchers disagreed and the ruling

| Question | Positions | Ruling |
| --- | --- | --- |
| Store or paint? | Paint: cdx, cld, mus · Store: grk, gem | **Store** ([Ruling](#ruling)), gated on Bryan accepting the decision change; paint is the specified fallback. |
| Live open tail | Store it (grk) · settled-only (gem) · paint unflagged (cld, cdx) | **Settled-only stored; painted unflagged open row.** |
| Keymap | `Ctrl+Enter`+`Alt+G` (gem, verified) · `]g`/`[g`+sweep (cld, verified unbound) · context `n` (grk) · unnamed (cdx, mus) | **gem's pair** as default; `]g`/`[g` offered as the Vim-motion alternative (question 2 of the [open questions](#open-questions-for-bryan)); ribbon `n` unchanged. |
| Flag tone | Amber + `flag_days` window (cld) · warning-tint layers (gem) · quiet line cue (grk, cdx) · read-time only (mus) | **Layered quiet warning tint, never red**; `flag_days` optional refinement. |
| Template heading P0 | Do it now (cld) · never (grk A10) · prior research: lazy (open Q4) | **Optional interim probe**, removed once ensure owns the section. |
| `bob gaps check` on unnoted | Findings (grk) · exit-0 counts, stale-only lint (gem) · opt-in warning (mus) | **gem's shape**: pending ≠ error; stale lints. |
| Current ghost paint uses ViewPlugin (cdx) | — | **Incorrect premise**: already a `StateField` (`278e:738`); the interleave/virtual-section risk stands on its own. |
| Noting-rate framing | 87% (cld) vs ~100% (gem) | Both true: 100% of *offered* gaps, 87% of all settled noteworthy gaps — the 13% is exactly the unprompted class this feature exists for. |

## Open questions for Bryan

1. **Accept the decision change?** Stored pin-only empty bullets require a new record
   (`empty-gap-bullets-track-unnoted-gaps`) partly superseding
   `gap-time-is-read-from-the-ledger` ("writes no gap rows") and
   `gap-notes-are-pin-keyed-annotations` (sparse section). Yes →
   [the recommended design](#recommended-design-with-stored-empty-gap-bullets). No →
   [the fallback design](#fallback-design-with-hardened-painted-ghosts), and the
   task's "bullet" wording is reinterpreted as a painted row.
2. **Keymaps:** `Ctrl+Enter` on gap rows + `Alt+G` picker (recommended), or `]g`/`[g`
   vimrc motions with a card sweep instead?
3. **P0 template heading now,** as a free interim probe while P1–P2 are built?
4. **Launch-week backfill:** one-shot `bob gaps sync -r 2026-12-03..today` to
   materialize the four missed gaps (5h 10m), or start clean from ship day?
5. **Card flow on multi-bullet days:** close on save (recommended v1) or sweep to the
   next empty bullet?

## Provenance

**Consolidated** 2026-12-06 by the lead from five independent reports (`__cdx`,
`__cld`, `__grk`, `__mus`, `__gem`, in this directory) plus the lead's own
verification of every load-bearing disputed claim. Repos read: bob-cli `55c2f49f`,
bob-plugins `origin/master`, the Bob vault (read-only), and live `bob gaps` output.

- **Five swarm reports** in this directory (`unnoted_gap_inventory__{cdx,cld,grk,mus,gem}.md`),
  each read via its registered artifact reference; grk's three figures and sources
  moved alongside. No predecessor transcripts were read.
- **Lead verification (2026-12-06):** bob-cli `55c2f49f`
  `src/native/gap_notes/{mod.rs:151-168, parse.rs, write.rs:33-215}`,
  `docs/gap-notes.md:187-199`; bob-plugins `origin/master`
  `278d-plugin-gap-section-model.js:220-482`, `278e-plugin-gap-section-paint.js:738-839`,
  `249y-plugin-gap-note-card-modal.js:55-120`, `addCommand` sweep; vault
  `~/bob/bob.md:62-67`, `_templates/daily.md`, `.obsidian/app.json`,
  `~/.config/bob/config.yml`; live `bob gaps list -D 2026-12-06` / `-D 2026-12-03`.
- **Audited memory reads:** `roster:decisions`; decisions
  `gap-time-is-read-from-the-ledger`, `gap-notes-are-pin-keyed-annotations`,
  `gap-notes-follow-their-stretch`, `gap-fill-tokens-pin-the-clock`,
  `album-tracks-are-stored-projections`, `mac-capture-is-a-thin-client`; glossary
  `gap-note`, `gap-time`.
- **Prior research:** `research:202612/gap_notes/gap_notes.md` (sparse design, rejected
  alternatives, open question 4); `research:202612/gap_note_prompt_missing_after_x_capture.md`
  (cited by cld/gem for the decode incident).
- **Figure:** `empty-bullet-lifecycle.{mmd,svg,png}`, mermaid-cli 12.0.0, DejaVu Sans,
  strict security, PDF-mirroring config; reviewed from the PNG.
