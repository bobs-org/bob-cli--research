# All-gaps-in-section: should every ≥15m gap get a bullet?

**Date:** 2026-12-06
**Question:** Is `^all-gaps-in-section` in `~/bob/bob.md` desirable, and if so what is the best implementation? Task text:

> Track all >=15m gaps in "Gaps" section! Every gap >=15m should have a gap bullet in this section!
> - Add concept of "empty gap bullet" to gap note glossary entry
> - Add keymap to allow adding gap notes on past gaps! This should transform an empty gap bullet to a gap note
> - Empty gap notes should be flagged somehow

**Bottom line:** the underlying need is real — today's ledger proves it (`08:35–11:30 · 2h 55m` sits unnoted in `bob gaps list -u` while `## Gaps` in `2026/20261206.md` shows only two noted rows) — but the proposal as written should **not** land. Persisting one authored-looking bullet per unnoted gap reverses a deliberate sparse/lazy design and re-opens an explicitly rejected alternative (`decisions:gap-notes-are-pin-keyed-annotations` rejects "prompting on every gap; and 🤷 bullets"). The cheaper fix that keeps every invariant is: **read-time ghosts + lint + keymap, no new persisted empty rows.** If Bryan still wants persistence after seeing ghosts, persist only on explicit demand with a deliberately non-note syntax.

**Governing decisions consulted:** `decisions:gap-notes-are-pin-keyed-annotations`, `decisions:gap-notes-follow-their-stretch`, `decisions:gap-time-is-read-from-the-ledger`, `decisions:gap-fill-tokens-pin-the-clock`. **Glossary:** `glossary:gap-note`, `glossary:gap-time`, `glossary:day-strip`, `glossary:work-log`. **Reference:** `docs/gap-notes.md` (contract), `docs/gap-time.md`, `docs/reference/vault-format.md#gaps-section`, `cli_rules.md`, `docs.md`.

---

## 1. Current contract (what would change)

- `## Gaps` is **sparse and lazy**: created on first `upsert`, removed when the last row is cleared (`src/native/gap_notes/write.rs:drop_empty_section`). Daily template has no `## Gaps`. Two rows today (`0620`, `0735`) cover two of four gaps; the 2h55m gap has no file presence.
- A row is `- **HHMM** TEXT` at column 0, pin-keyed, joined at read time (`src/native/gap_notes/parse.rs`, `join.rs`). Writers refuse `empty`/`multiline`/`too_long` (`write.rs:79-89`). Blank text is a refusal (`a gap note needs one line of text`), not a state.
- Offers are **at most one, after the write, today only**, ≥ `gaps.note_prompt` (default 15, `off` disables) with no note (`docs/gap-notes.md#offer-rule`, `src/native/gap_notes/offer.rs`). Head stretch never offers. `bob capture` prints one dim hint; clients dedupe by `YYYY-MM-DD@HHMM` key.
- Notes **explain, never record** time. Span/tracked/Gap Time/coverage/Worked are identical with or without notes (`decisions:gap-time-is-read-from-the-ledger`). Filling is `x=~HHMM` or off-clock session.
- Covered pins **follow their stretch** (exact write basis + ledger-basis repair in `follow.rs`; reconcile repairs today only). Spent notes are kept muted, never deleted.
- `bob gaps list [-u]`, `check`, `note`, `offer` plus `day_span.gap_notes.{noted,noteworthy}` already expose unnoted ≥threshold gaps without writing them. Observed today:

```text
$ bob gaps list
Gaps - Sun Dec 6 · 3h 50m in 4 gaps · ◦ 2 of 4 noted (55m)
  ◦ 06:20–06:55    35m      Trying to get ...
  ◦ 07:35–07:55    20m      Abby woke up ...
  · 08:35–11:30    2h 55m   bob gaps note -a 0835 -- …
  ┄ 11:45–now      1h 11m   open

$ bob gaps check
✓ Gap Notes check · Sun Dec 6 · 2 notes, all on their gaps
```

`check` is clean by design: unnoted is not a finding. `list -u` is the only pull surface.

## 2. Is it desirable?

### The real pain (yes, solve something)

1. **Invisible large gaps.** The 2h55m gap is the day's largest segment and the file says nothing about it. Ribbon + `list -u` show it; the note does not. Recall decays: `USED BEFORE` Log Recall `gap` phrases only exist if someone noted before.
2. **Offer miss = silent loss.** `research:202612/gap_note_prompt_missing_after_x_capture.md` shows both 30m `x=` offers on 2026-12-03 were computed correctly and then dropped by Mac Capture decode (`running` missing). Opt-in post-write cards have at least two single points of failure (dismissal memory, client decode). A persistent or pull-visible backlog survives that.
3. **Past-day gap has no path.** `bob gaps note -D yesterday -a HHMM` exists, but discovery is `list -D/-r` + hand-typed pin. No keymap, no in-note affordance.

### Why "every gap gets a persisted bullet" is the wrong shape

1. **It reverses a recorded rejection.** `gap-notes-are-pin-keyed-annotations` lists rejected: stored ranges, prompting on every gap, 🤷 bullets. The proposal is prompting-on-every-gap made durable (a 🤷 bullet by another name). Reopen requires new evidence, not just one big unnoted gap — and the decision names the reopen condition: ledger can no longer identify a gap by pin, or Bryan chooses notes to alter measures. Neither holds.
2. **Authored prose invariant breaks.** `## Gaps` rows are authored prose: duplicates still read, later sections still read, spent notes never deleted, hand edits tolerated (`docs/gap-notes.md#row-grammar`). A writer-owned empty placeholder in the same grammar is indistinguishable from user prose to every future reader, merger, and `join`. Either it parses as a note (then `noted` counts, Log Recall, `by_note`, ribbons lie) or as malformed (then `check` errors on every clean day).
3. **Churn and conflicts.** Gaps renumber on every ledger write (session insert/delete/resize splits and merges gaps). A persisted per-gap bullet needs a writer on every path that changes geometry: capture starts/closes/records/resizes, `gcal sync` born-done, `snooze wake`, reconcile settle, hand edits, Obsidian snippets. Miss one and placeholders go stale (covered/outside/duplicate) — exactly the class `check` + `follow` was built to shrink. Vault git sync then commits ledger + placeholder churn in the same note, doubling conflict surface on the daily note (the hottest file).
4. **Threshold/`off`/past/open-tail semantics get messy.** Does `off` delete placeholders? Do past days backfill? Does the live open tail get a placeholder that slides every minute? Does a 14m59s gap flicker in and out? The current `threshold_minutes(off→5m)` fallback exists precisely so read paths stay total without writes.
5. **Thin-client cost.** Per `decisions:mac-capture-is-a-thin-client`, every new row kind, flag, and fix command must be mirrored in `bob-ledger-tools` JS twins (`rows`+`write` vectors copied byte-for-byte), Obsidian `bob-ledger-tools`, and Mac Capture decoders with tolerant additive fields. The 2026-12-03 outage was one missing optional `running`; a new empty-row state multiplies that surface.

Net: **desirable to make unnoted ≥15m gaps visible and completable from the note; undesirable to persist one bullet per gap.**

## 3. Options considered

| Option | Shape | Verdict |
|---|---|---|
| A. Persisted empty bullets (`- **HHMM**` / `- **HHMM** ◦` / checkbox) written by reconcile/capture | File always mirrors `list -u` | Reject. Breaks sparse invariant, churn, stale states, Log Recall/vectors/contract churn. |
| B. Read-time ghosts (recommended) | Render unnoted ≥threshold gaps as ghost rows in `list`, day ribbon/strip, Obsidian lens; never write | Adopt. Zero vault churn, honors `off`, handles renumbering for free. |
| C. Lint + keymap only | `check` warns on unnoted ≥threshold; keymap runs `note`/`move` on cursor gap | Adopt alongside B. Smallest change, fixes past-day path. |
| D. On-demand backfill command | `bob gaps note --backfill` writes real notes interactively, skips `off` | Acceptable follow-up, not default. Explicit beats automatic. |

## 4. Recommended implementation (adjusted requirements)

Keep the task's intent, change its mechanism. Proposed adjusted requirements (changes from `^all-gaps-in-section` called out):

1. **[CHANGED] No persisted "empty gap bullet".** Do not add empty rows to vault grammar or glossary as stored rows. Instead define **ghost row** as a read-time projection: an unnoted settled gap ≥ `threshold_minutes` (or live tail, marked `open`) rendered by `bob gaps list`, day strip/ribbon, and Obsidian lens. Ghosts never enter `day_span.gap_notes.noted`, `by_note`, Log Recall, or `noted_minutes`. This keeps `gap-time-is-read-from-the-ledger` intact.
2. **[KEPT, RESCOPED] Flagging.** Flag ghosts at read time, not in the file: keep `·` vs `◦` in `list`, hollow-ring on ribbons stays noted-only, add `noteworthy_unnoted` count to `day_span.gap_notes` JSON (additive, Mac-tolerant) and a `bob gaps list -u` teaching hint that already exists. Optionally surface one `check --unnoted` warning class (default off or warning-only, never error, never exit-1 on clean noted days) so `check -r 30d` can audit recall without failing CI-like gates.
3. **[KEPT] Keymap for past gaps.** Add Obsidian + Mac affordance that resolves cursor/selected gap → `bob gaps note -a PIN -- TEXT` (or `-m` for covered moves via `check` fix commands). Transform is read→write on demand, not placeholder→note. Must work with `-D` for past days and refuse head-stretch/outside pins with nearest-gap errors that already exist (`gap_note_pin_covered`, `gap_note_outside_span`, `gap_note_no_gap`).
4. **[ADDED] No auto-write on any ledger path.** Capture, reconcile, `gcal sync`, `snooze wake` gain no gap-bullet writes. `follow`/`repair` unchanged. `off` keeps current behavior (no offers, 5m numbering floor) and ghosts disappear.

If Bryan insists on persistence after B+C, the only safe persisted form is **explicit opt-in backfill**: `bob gaps backfill [--dry-run]` (name TBD per `cli_rules.md`: short alias, alphabetical, no `capture/*` nesting) that prompts per unnoted gap and writes only confirmed real notes. Never auto-run, never on tick.

## 5. What changes where (if B+C adopted)

- `join.rs`/`cli.rs`: expose `ghosts: [{pin,start,end,minutes,fill,open}]` in `list` human+JSON; add `noteworthy_unnoted` to `gap_notes` display/JSON. `-u` stays; `check` gains opt-in unnoted warning (no fix command beyond `note -a` hint).
- `day_span` serializer: additive ghost/unnoted fields only; no geometry change.
- Obsidian `bob-ledger-tools`: render ghost rows muted with `note it` action; keymap (e.g. `Mod+Shift+G` — confirm against existing map) calls `gaps note`/`offer -l LINE`. Mac Capture: same via `offer` protocol, tolerant decode per thin-client decision.
- Docs: `docs/gap-notes.md` (ghost vs note, keymap), `docs/gap-time.md` (no totals change), `vault-format.md#gaps-section` (section stays sparse), glossary `gap-note` (mention ghosts as projection, not row kind). No `Cargo.toml`/`CHANGELOG` edits (daily train).
- Vectors/tests: extend `join`/`offer` Rust vectors for ghost counts; leave shared `rows`/`write` byte-identical for JS twin. Add `check` golden for unnoted-warning off/on.

## 6. Risks and open questions

- Ghost fatigue: days with many 15m+ gaps (meeting-heavy days) could render 5–10 ghost rows. Mitigate with `-u` default in-note collapsed to count + expandable, full list in CLI.
- Threshold tuning: 15m default is right for offers; ghosts at same threshold inherit it. Do not lower to 5m numbering floor without Bryan's call — noise scales fast.
- Past-day ghosts vs closed periods: Stats `by_note.unnoted` already aggregates; in-note ghosts for past days should reuse `list -D`, not backfill the file.
- Keymap collision: Obsidian `Mod+Shift+G` and Mac panel shortcuts need audit against `bob-command-mode`/review walks before naming.

## 7. Suggested next step

Close `^all-gaps-in-section` as "solved by ghosts + keymap, no empty bullets": implement B+C behind existing `gaps.note_prompt`, verify with `bob gaps list -u`, `bob gaps check`, and one Obsidian keymap pass. Revisit explicit backfill only if ghosts prove insufficient after a week of the 2h55m-class gaps staying visible.

*Evidence: `~/bob/bob.md:62-67`, `~/bob/2026/20261206.md:77-80`, `bob gaps list` + `-f json` + `-u` + `check` outputs above (2026-12-06), `docs/gap-notes.md`, `src/native/gap_notes/{parse,write,join,offer,follow,insight}.rs`, `sase/memory read roster:decisions`.*
