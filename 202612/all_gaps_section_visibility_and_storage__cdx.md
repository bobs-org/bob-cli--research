# All gaps in the daily section: desirable visibility, unnecessary stored blanks

Independent research by **cdx**, 2026-12-06. Subject: `bob.md#^all-gaps-in-section`.

## Recommendation

**Yes to a complete, actionable Gaps view; no to automatically writing an empty Markdown bullet for every gap.** Preserve the sparse, authored `## Gaps` format and render unnoted intervals from Bob's existing ledger-derived data. Make that view available before the first Gap Note exists. Add a keyboard command that selects a gap in the active daily note and opens the existing note card, including for historical days.

The request identifies a real visibility problem. Much of its mechanism already exists: CLI listing, past-day note writing, clickable unnoted “ghost” rows, and the note card. The highest-value work is completing their availability and keyboard access. A new persisted “empty gap note” would instead change parsers, writers, synchronization, linting, and annotation semantics to maintain information Bob already computes.

Confidence is **high** in the storage recommendation and the identified source-level limitations; **moderate** in the preferred interaction. I inspected source, ran small model probes, and sampled existing ledger data, but did not observe Bryan using Obsidian or verify the currently deployed plugin in a live UI.

## What the task actually asks

I read the task through the read-only `bob query` interface, ultimately selecting exactly:

```dataview
TASK
WHERE file.path = "bob.md" AND blockId = "all-gaps-in-section"
```

It says:

> Track all >=15m gaps in "Gaps" section!

Its children request an “empty gap bullet” concept in the Gap Note glossary, a keymap for adding notes to past gaps that transforms an empty bullet into a note, and a flag indicating an empty note probably deserves annotation. The Notes child repeats that every gap of at least 15 minutes should have a bullet.

The underlying job appears to be: **while reviewing a day, see which substantial stretches lack an explanation and annotate a chosen stretch without remembering clock syntax.** That is my interpretation, not an additional requirement supplied by Bryan. “Past gaps” should cover both earlier intervals today and intervals on older daily notes.

## Evidence: this is an extension of existing behavior

The inspected revisions were:

- bob-cli: `55c2f49f6a8bd460238c685a3b91e840cb7d8f35`.
- bob-plugins: `dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead`.
- Installed CLI used for read-only observations: `bob 0.6.0`; its exact build SHA was not established, so runtime observations and source inspection are separate evidence.

### Current capabilities and the remaining holes

| Capability | What exists | Implication |
| --- | --- | --- |
| Enumerate intervals | `bob gaps list -D DAY -f json` includes every settled gap and today's separate live tail, even with no authored section. Each row has `noteworthy` and attached notes. | No new gap-computation engine or CLI command is needed. |
| Explain an older day | `bob gaps note -D DAY -a HHMM -- TEXT` validates a pin and writes a note. The card accepts `{date, pin}`. | Past-day support is primarily an access/selection problem. |
| Display unnoted gaps | `gapSectionGhosts()` builds clickable rows for unnoted settled segments meeting the threshold. | The proposed “empty” UI already has a representation. |
| Open the card by keyboard | Existing ghost elements have `role=button`, `tabindex=0`, and Enter/Space handlers. | Improve discoverability and command/Vim entry, rather than claiming keyboard activation is entirely absent. |
| Display before first note | `gapSectionClassify()` returns null if no `## Gaps` section exists. | A day can have many eligible gaps and no section view. |
| Obtain threshold before first note | `GapNotesInputs::join()` returns `None` without a section; `day_span.gap_notes` is omitted. The plugin's decoder takes its threshold from that block. | Adding a virtual heading alone will not fix the problem. |
| Display an unnoted live tail | Ghost selection traverses `segments`, while the live tail is in `live`. | A qualifying live tail does not become a ghost through the current selector. |
| Store an empty row | The grammar requires nonblank TEXT. `- **1000**` is malformed. | Persisted blanks are a schema change, not merely inserting more existing rows. |

These findings are grounded in the CLI contract and implementation [S2–S5], the plugin model/renderer [S6–S8], and the existing card [S9]. Current ghosts are appended after authored rows rather than interleaved into one chronology; completing visibility does not require reordering authored prose.

### Small reproducible model probes

I evaluated the committed row-parser, gap-section model, and classifier fragments in an isolated Node VM, without loading Obsidian, writing files, or running application mutations. The results were:

| Input | Observed result |
| --- | --- |
| Valid daily-path document with Pomodoros but no Gaps heading | classifier returned `null` |
| Day-span object without `gap_notes` | note-metadata decoder returned `null` |
| Unnoted settled gaps of 14 and 15 minutes, plus a noted 16-minute gap; threshold 15 | one ghost, pinned at the 15-minute gap's start |
| Today with a 30-minute open tail, no settled gaps, threshold metadata present | zero ghosts |
| `## Gaps` followed by `- **1000**` | parser returned `kind: malformed` |

These establish model behavior, not successful rendering in a real editor. They do not establish that any particular screenshot failure or deployed behavior has this cause.

### Recent usage supports the annotation feature, not an obligation to explain everything

I ran `bob gaps list -D DATE -f json` read-only for seven dates and retained only counts. “Eligible” here means a settled interval of at least 15 minutes, matching the request; it is not a claim about every possible configuration.

| Date | Eligible gaps | Eligible gaps without notes | Attached note slices | `day_span.gap_notes` present |
| --- | ---: | ---: | ---: | --- |
| 2026-11-29 | 9 | 9 | 0 | No |
| 2026-11-30 | 6 | 6 | 0 | No |
| 2026-12-01 | 8 | 8 | 0 | No |
| 2026-12-02 | 6 | 6 | 0 | No |
| 2026-12-03 | 11 | 3 | 8 | Yes |
| 2026-12-04 | 7 | 0 | 8 | Yes |
| 2026-12-05 | 10 | 0 | 10 | Yes |

All seven CLI reports had `quality: ok`, with no covered or outside notes. There were 57 eligible gaps; 32 were unnoted. On December 3–5 specifically, 25 of 28 eligible gaps were noted. Note slices need not equal gap counts: several pins can describe one interval, and short intervals can have authored notes.

This is useful evidence of recent adoption and of days for which the missing-section branch matters. It is **not** evidence that the older days should become an annotation backlog, that every gap is wasted time, or that the new UI will improve productivity. These dates form a small convenience sample, not an experiment or a personal time-use assessment.

## Desirability and tradeoffs

A complete view reduces the need to reconstruct missing intervals from session endpoints. A selectable row exposes the clock and action together. This is consistent with the general usability principles of visible state, recognition over recall, and expert shortcuts. Those principles also favor restraint: extra information competes with the main activity, so cues should be quiet and available in context. They support the direction, not a scientifically proven 15-minute threshold or a measured outcome for Bob. [Nielsen's usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/)

A gap is **unrecorded time**, not evidence of distraction. A note explains it but does not record it, reduce Gap Time, or increase Worked. A flagged blank could otherwise suggest a missing required field, encourage speculative explanations, or create a second review backlog. Use “Unnoted · Add note” and a visible symbol/text label, not warning-red styling, task checkboxes, lint errors, streaks, or global overdue counts.

The main downside of a rendered view is portability: Source mode and external Markdown readers show authored notes only. That is a deliberate tradeoff, and `bob gaps list` remains the complete read-only fallback. If Bryan's actual requirement is **complete gap enumeration in raw Markdown without Bob**, the recommendation must be revisited. The task does not currently establish that need.

| Approach | Benefits | Costs | Judgment |
| --- | --- | --- | --- |
| Keep existing behavior | No implementation | No first-note discovery; no dedicated gap picker | Insufficient for the expressed job |
| Add only a keyboard picker | Smallest useful improvement; works with no section | In-note completeness still missing | Good first increment, incomplete final outcome |
| Complete derived section plus picker | Uses canonical geometry, supports history, avoids maintenance writes | Requires missing-section rendering, metadata, and freshness work | **Recommended** |
| Persist empty bullets on every relevant mutation | Raw Markdown exposes gaps | Parser changes, reconciliation ownership, split/merge rules, sync churn, stale blanks, template/history implications | Reject unless raw-Markdown completeness is explicitly essential |
| Materialize an entire managed gap table | Portable frozen projection | Adds a generated document writer and can obscure authored notes | Larger than this problem warrants |

Persisted blanks are especially awkward when a later session splits a gap or a hand edit merges two gaps: what owns each placeholder, what gets deleted, and how are children retained? Generated rows must also be kept out of Log Recall and “noted” counts. The derived model already resolves these cases without invented annotation records.

## Requirements I would change

These are proposed changes to the task, **not changes made to the vault, glossary, or accepted decisions**.

| Original or implicit requirement | Recommended replacement | Why |
| --- | --- | --- |
| Every >=15m gap has a stored bullet | Every qualifying gap is visible in the daily Gaps view, whether noted or unnoted | Separates availability from persistence |
| Introduce “empty gap bullet” as a Gap Note concept | Call it an **unnoted gap row** in interface/help copy; it is not a Gap Note | Existing Gap Note definition requires authored text; no new stored entity is needed |
| A shortcut transforms the empty bullet | A command selects `{date, pin}`, opens the existing card, and stores a normal note only on save | Cancellation leaves no placeholder or empty section |
| Empty notes should be flagged as something to fix | Neutral “Unnoted · Add note” cue and section-local count | An unrecorded interval is not invalid data |
| Fixed 15-minute rule | Preserve the existing effective noteworthy threshold, default 15, and show smaller authored notes too | Avoid conflicting filters and hiding authored prose |
| “Past gaps” left ambiguous | Earlier today and older daily notes; target the active note's date | Prevent accidental writes to today |
| First-note dependency unspecified | View and picker work with zero authored notes and no heading | Fixes the most important discovery hole |
| Open tails unspecified | Show a qualifying tail separately as “Open since …”; keep it outside settled totals | Preserves time accounting |
| Historical completion unspecified | History is available on demand; no backfill, review queue, or automated prompting for old days | Avoid manufacturing a backlog |

Threshold caveat: existing `gaps.note_prompt: off` disables offers but gives read-time noteworthy/ghost behavior a five-minute floor. Preserve that documented behavior in the initial implementation, and state it in help. If Bryan wants “always show 15m gaps even when offers are off,” separating display and prompt thresholds is a distinct requirement change; do not silently hardcode 15 in the plugin.

Suggested task wording:

> Make the daily Gaps view list all noteworthy settled gaps, with authored notes or a neutral Add note action, even before the first note exists. Show today's noteworthy open tail separately. Provide a keyboard command for selecting and annotating a gap in the active daily note, including older dates. Persist only authored notes; preserve all time metrics and existing annotation-following rules.

## Recommended implementation

### Retain the current source of truth

Continue using `day_span` for interval geometry and `gap_notes::join` for note attachment. Persist only `- **HHMM** TEXT` and its children in the lazy trailing section. Do not introduce empty text as a new parser state, generate notes during reconcile, or update the daily template.

Applicable decisions read for this research:

- `decisions:gap-time-is-read-from-the-ledger`: no generated gap rows/counters; live tails stay outside settled totals; overlap counts once.
- `decisions:gap-notes-are-pin-keyed-annotations`: sparse authored pin+phrase storage, read-time joining, optional offers, and skip writes nothing.
- `decisions:gap-notes-follow-their-stretch`: preserve existing following and spent-note semantics; never discard authored prose.
- `decisions:gap-fill-tokens-pin-the-clock`: resolve current clock pins, never persist ordinal gap identity.
- `decisions:start-now-shows-the-gap-it-brackets`: a live elapsed tail is different from the projected gap a rounded start would bracket. This section must not label one as the other.

The recommendation does not require changing those decisions. Persisted blanks would contradict the first two; user authorization to research is not acceptance of that architectural reversal.

### Reuse the existing list/card for keyboard access

Add one command, provisionally **“Gap Notes: Add or edit for this day.”** From an authored row or focused virtual row, target that row. Else show a chronological picker for the active canonical daily note, placing focus on an unnoted qualifying interval. Include an explicit way to show smaller intervals; retain already-authored notes regardless of duration. Outside a daily note, an explicitly labeled today fallback is reasonable.

The picker can use the existing `bob gaps list -D DAY -f json` protocol. Reuse `gapNotesOpen({date, pin})`, note recall, blank-Enter/Esc cancellation, and guarded saves. No new mutation command is necessary. Use a command-palette entry plus a configurable shortcut; choose the shipped chord only after checking Bryan's actual Obsidian and OS bindings. The repository search did not establish a collision-free global chord, so this report does not invent one.

Keep gap identity as date plus a clock pin, not a line number or `~n` ordinal. An authored note edit targets its authored pin; an unnoted interval starts with the interval start. The first authored pin already owns a gap's head—do not fabricate an “unnoted prefix” before it. Existing multiple-pin slices must survive unchanged.

For historical gaps, reuse `-D` note writing. Do not offer an unqualified today-only `x=~HHMM` fill for an old day. Render fill actions only when the backend supplies an applicable action. This feature does not need to invent historical filling.

### Remove both missing-section gates

The cheapest complete route is to extend the existing Gaps surface, not build a second time dashboard.

1. On a daily note without the heading, render a **virtual Gaps section at the trailing note position** when qualifying data exists. With an authored section, place unnoted rows within that section. Never insert a heading merely because the day was opened. Saving the first note uses the existing writer, and the virtual section then hands over to the real section without duplication.
2. Supply read-time threshold and review-summary metadata even when there are no authored notes. A small additive `day_span.gap_review` block is a reasonable design: effective threshold, eligible unnoted count, and backend-authored summary text. Reuse `segments`/`live` and attached notes for rows; do not duplicate interval geometry into the new block. The exact field name is a proposal, not an existing API.
3. Keep the existing conditional `gap_notes` block and its authored-section meaning intact. Simply making it always present would change a documented contract and the no-section golden tests. Derive the new metadata through the same empty-note join already used by `execute_list()`, with configuration loaded once. An on-demand picker can ship before this metadata extension because the existing list protocol already handles no-section days.
4. Update no-section cache subscriptions as well as drawing. Today's classifier returns before assigning a date/request key. A virtual section must register for the selected day's shared stats refresh even when no authored rows exist.

Expose the new block consistently through the shared serializer rather than only one stats branch. Older clients can ignore it; new clients should degrade to existing behavior and the read-only list/picker if it is absent. Update the contract and focused goldens to make the added behavior explicit.

A minimal layout could keep **authored notes in their existing order**, followed by a clearly labeled chronological “Unnoted” list and a separate “Open” row. This completes coverage without moving prose. A single interleaved timeline is attractive but should not be the first implementation: placing synthetic rows around authored children and duplicate sections is more complex than the job requires.

### Render safely and refresh deliberately

Reuse the shared Day Strip stats cache, day-scoped invalidation, pin-mismatch safeguards, and minute ticker. No process per row, no full-vault work per keystroke, and no writes from painting. Refresh after ledger edits, note saves, relevant config changes, focus/visibility changes, and rollover. Keep the selected date explicit and discard out-of-order responses.

Live advancement is permitted only at the live edge of a still-valid snapshot. At midnight the old tail disappears; it must not persist as yesterday's “unnoted gap.” When quality is partial, retain the backend warning/uncertainty instead of presenting a precise, obligatory review list. Loading/failure is different from zero gaps. Retain authored text during stale/unsupported states and revalidate the target before saving.

One concrete engineering caution: the current Live Preview implementation constructs `block: true` ghosts from a `ViewPlugin` decoration provider, and its unit harness mocks CodeMirror. Obsidian's guidance calls for state-field decorations when changing vertical layout. Use a directly provided StateField for a virtual multi-line section and verify it in a real editor; do not copy the current pattern unquestioningly. This is a source-level integration risk, not a reproduced production error in this investigation. [Obsidian decoration guidance](https://docs.obsidian.md/Plugins/Editor/Decorations); [CodeMirror maintainer explanation](https://discuss.codemirror.net/t/preferred-way-to-create-multi-line-widget/4865).

Reading view needs the equivalent virtual mount, scoped per Markdown view and cleaned up on rerender. Source mode remains plain authored Markdown, with command/picker access as its complete-gap route. Existing ghost focus/Enter/Space behavior should remain accessible. This work belongs principally in bob-cli and bob-plugins; a Mac Capture redesign is unnecessary for the stated daily-note task.

## Acceptance checks and a useful stopping point

The change should be considered complete when the following behaviors are demonstrated, not merely when new rows appear in a mocked renderer:

- A no-section daily note with an eligible gap shows it in Live Preview and Reading view. Opening, scrolling, refreshing, cancelling, and midnight rollover leave file bytes unchanged.
- A gap at 14 minutes stays below the default cutoff; one at 15 appears. Configured thresholds and the existing `off` fallback are exercised. Authored shorter notes remain visible.
- Keyboard selection works for earlier today and a past date; save changes only the selected daily note. Esc and blank Enter write nothing. Source mode can reach the picker.
- A live tail crosses the display threshold, grows, becomes settled after a later start, and disappears on rollover without duplication or adding its unbracketed time to totals.
- First-note save creates exactly one real section; clearing the last note returns to a virtual view if eligible gaps remain, without immediately recreating stored text.
- Partial fill, whole fill, split, merge, multiple pins, duplicate sections, and child bullets preserve authored content and the existing follow rules. Spent/outside notes remain visible separately from active gaps.
- Old responses, note edits while the card is open, cold caches, older Bob, missing daily notes, and backend failures have explicit non-destructive behavior. Actions are revalidated against current data.
- Geometry, coverage, Worked, and off-clock accounting remain identical before and after merely viewing/annotating. Use existing day-span/join fixtures rather than a second client calculation.
- Real CodeMirror and Reading-view checks cover multi-line widgets, focus retention, scrolling, folding, and the first-note transition; mocked unit tests alone are insufficient. Confirm bounded refresh/process counts.

A focused implementation sequence is keyboard picker first, missing-section metadata and rendering second, then live-tail/freshness and accessibility verification. This is implementation guidance, not an approved SASE plan or a request to modify the glossary.

For product validation, try the completed view during several ordinary daily reviews. The useful questions are whether Bryan can locate a gap without reconstructing clocks, annotate yesterday without memorizing syntax, and skip unknown time without feeling he has left an error. More notes alone is not success. If the existing command and better first-note discovery are sufficient, stop there rather than adding a broader review workflow.

## Sources and limitations

[S1] Requested task, `bob.md#^all-gaps-in-section`, read through the exact Dataview query above. No vault mutation. Dataview emitted unrelated ambiguous-link warnings; the exact task and children were returned.

[S2] bob-cli [Gap Time contract](https://github.com/bobs-org/bob-cli/blob/55c2f49f6a8bd460238c685a3b91e840cb7d8f35/docs/gap-time.md) and [Gap Notes contract](https://github.com/bobs-org/bob-cli/blob/55c2f49f6a8bd460238c685a3b91e840cb7d8f35/docs/gap-notes.md), read locally.

[S3] bob-cli [`src/native/gap_notes/cli.rs`](https://github.com/bobs-org/bob-cli/blob/55c2f49f6a8bd460238c685a3b91e840cb7d8f35/src/native/gap_notes/cli.rs), especially `execute_list()` and `gap_entries()`; [`gap_notes/mod.rs`](https://github.com/bobs-org/bob-cli/blob/55c2f49f6a8bd460238c685a3b91e840cb7d8f35/src/native/gap_notes/mod.rs), `GapNotesInputs::join()` and `threshold_minutes()`.

[S4] bob-cli [`gap_notes/join.rs`](https://github.com/bobs-org/bob-cli/blob/55c2f49f6a8bd460238c685a3b91e840cb7d8f35/src/native/gap_notes/join.rs) and [`day_span/schema.rs`](https://github.com/bobs-org/bob-cli/blob/55c2f49f6a8bd460238c685a3b91e840cb7d8f35/src/native/day_span/schema.rs).

[S5] bob-cli [`tests/cli/gap_notes_join.rs`](https://github.com/bobs-org/bob-cli/blob/55c2f49f6a8bd460238c685a3b91e840cb7d8f35/tests/cli/gap_notes_join.rs), including `day_without_gaps_section_omits_note_keys()`, and existing CLI help/contracts for `bob gaps`.

[S6] bob-plugins [`278d-plugin-gap-section-model.js`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/plugins/bob-ledger-tools/src/278d-plugin-gap-section-model.js): `gapSectionDecodeNotes`, `gapSectionGhosts`, `gapSectionPaintModel`, `buildGapSectionGhostElement`.

[S7] bob-plugins [`278e-plugin-gap-section-paint.js`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/plugins/bob-ledger-tools/src/278e-plugin-gap-section-paint.js), [`278f-plugin-gap-section-paint-reading.js`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/plugins/bob-ledger-tools/src/278f-plugin-gap-section-paint-reading.js), and [`278g-plugin-gap-section-freshness.js`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/plugins/bob-ledger-tools/src/278g-plugin-gap-section-freshness.js).

[S8] bob-plugins [`065-gap-notes-rows-twin.js`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/plugins/bob-ledger-tools/src/065-gap-notes-rows-twin.js) and [`test-ledger-tools-gap-section.cjs`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/scripts/test-ledger-tools-gap-section.cjs).

[S9] bob-plugins [`249x-plugin-gap-note-card-model.js`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/plugins/bob-ledger-tools/src/249x-plugin-gap-note-card-model.js), `gapNoteOpenRequest()`, and [`249z-plugin-gap-note-card-api.js`](https://github.com/bobs-org/bob-plugins/blob/dcfbc0daee69c75f61d2d7ff4200c52a21ce1ead/plugins/bob-ledger-tools/src/249z-plugin-gap-note-card-api.js), `gapNoteCardSave()`.

[S10] Audited SASE memory reads: the decisions roster; the five governing decision records listed above; `glossary:gap-time`, `glossary:gap-note`; vault and artifact conventions. These are policy evidence, not a substitute for source/runtime observations.

[S11] Read-only installed-CLI sample and isolated source-model probes described above. No full application suite was run, no implementation was changed, and no live Obsidian rendering was inspected. The seven-day sample does not establish long-term habits or causality. Current deployed versions, global shortcut collisions, and the desired meaning of raw-Markdown completeness remain unverified.

This report was researched independently. No other report, transcript, summary, or finding from the current swarm was consulted.
