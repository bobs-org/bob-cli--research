# Merge Beats into the Outline cabinet — consolidated research

> **Research query:** What is the best way to implement the `^merge-beats-outline` task in
> `~/bob/bob.md`? Critique the plan in general — is it a good idea, and would a different
> approach be better? — clearly calling out any justified requirement adjustments, and end
> with a recommended solution.

![Infographic: replace the duplicated Beats and Outline cabinets with one Outline cabinet, match headings to section choices, preview then apply an album-only Align with g B Enter, and ship in capability-gated stages](outline_beats_merge_infographic.png)

## Bottom line

**Verdict: BUILD — with the requirements reframed.** All five researchers independently
reached the same verdict, and the lead's verification confirms it. The task's goal is
right and the pain is real, but two of its three requirements name the wrong thing (see
[the requirement adjustments](#requirement-adjustments)):

1. **"Merge beats into outline cabinet"** is correct as written. Build
   [one Outline cabinet on a bound prose note](#one-merged-outline-cabinet-on-bound-prose-notes)
   that shows the authored heading tree with beat coverage folded in; retire the
   standalone Beats cabinet there. Keep the Beats sheet (`gb`) and the `📇 5/71 placed`
   pill.
2. **"Sync the section headers with records in the album"** pairs the wrong unit and,
   read literally, violates an [accepted decision](#governing-decisions). Headings
   correspond to album **section choices**, not to records; and
   `decisions:prose-albums-bind-one-authored-note` says bob "writes zero bytes" into the
   bound note. Build an explicit, previewed **Align** gesture (`gB`, a header button, and
   a new [`bob prose align NOTE` command](#the-prose-align-command)) that writes the
   [**album side only** in v1](#may-align-write-the-post).
3. **"Link to the album next to the Outline title"** is correct and cheap; the exact
   DOM shape for `<ctrl+l>` compatibility is
   [settled below](#album-link-and-reciprocal-visibility), plus reciprocal album-side
   visibility.

## What the task asks and the evidence it is real

`~/bob/bob.md:48` (`[/]`, Next & In Progress, created 2026-12-14):

> Merge beats into outline cabinet!
> - Add a button to this cabinet, a corresponding keymap (`gB`?), and a corresponding
>   CLI command that syncs/matches the section headers in the prose note with records
>   in the album! … incredibly easy … keyboard-only … very few keypresses.
> - Add link to album note next to "Outline" cabinet title! … make this connection
>   clearer from both ends … work with the `<ctrl+l>` keymap!
> - Notes: It should be clear which sections have a corresponding record note, which
>   have a corresponding section in the prose note, and which have both. Make sure you
>   design this feature so it is intuitive, reliable, and beautiful!

The screenshot (`img/20261214_184110.png`, verified by the lead) shows the Prose Card
for `sase_blog_contents`: the **Beats** cabinet (14 numbered sections + `🪝 Intro`,
`placed/active` counts, `Parked · 2 seeds · 3 cut`, `Open sheet`) and, below
`Snapshots`, the **Outline** cabinet (the *same* 14 numbered sections with
`to write` / `≈ N words`). Roughly 30 rows painting one 14-section spine twice, and
each cabinet is blind to the other's facts: Beats shows no word counts and hides
post-only headings; Outline shows no beats and drops the 210-word preamble that Beats
shows as `🪝 Intro`. Neither surface links to the album. That duplication is the bug.
[The merged-cabinet diagram](#figure-cabinet-union) sets today's two cabinets beside the
proposed single Outline, which shows word counts, expandable beats, the opening, and
unmatched sections in one view.

<div id="figure-cabinet-union">

```mermaid
---
title: "What changes when Beats joins Outline?"
accTitle: "Today's duplicated cabinets and the proposed merged Outline"
accDescr: "Today Beats and Outline each display the section spine with different facts. The proposed Outline combines word counts and expandable beats, includes the opening, and shows unmatched sections. Boxes show view membership, not data flow."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 165
---
flowchart TB
  subgraph TODAY["Today — bound prose note"]
    direction LR
    subgraph BEATS["Beats cabinet"]
      direction TB
      B_SPINE["`**Section spine**<br/>Beat counts`"]
      B_INTRO["`**Opening**<br/>Beat counts`"]
      B_SPINE ~~~ B_INTRO
    end
    subgraph OLD_OUTLINE["Outline cabinet"]
      O_SPINE["`**Section spine**<br/>Word counts`"]
    end
    B_INTRO ~~~ O_SPINE
  end
  subgraph PROPOSED["Proposed — one Outline cabinet"]
    direction LR
    N_SPINE["`**Section spine**<br/>Words + expandable beats`"]
    N_INTRO["`**Opening**<br/>Words + beats`"]
    N_UNMATCHED["`**Unmatched sections**<br/>Post-only and album-only`"]
    N_SPINE ~~~ N_INTRO ~~~ N_UNMATCHED
  end
  TODAY ~~~ PROPOSED
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class B_SPINE,B_INTRO,O_SPINE focus
  class N_SPINE,N_INTRO,N_UNMATCHED outcome
  class N_SPINE,N_INTRO,N_UNMATCHED proposed
  style TODAY fill:none,stroke:#3B78C2
  style BEATS fill:none,stroke:#3B78C2
  style OLD_OUTLINE fill:none,stroke:#3B78C2
  style PROPOSED fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_One proposed Outline cabinet combines word counts and beat coverage while keeping the opening and unmatched sections visible._

</div>

Live numbers (converging across reports; the screenshot confirms `5/71`): 14 authored
headings + unheaded opening; 15 album section choices (incl. `intro → preamble`); 71
active beats, 5 placed; 2 seeds, 3 cut parked; all 15 choices currently `matched` or
`preamble`, `attention` empty. Two structural facts matter for the design: "3. SASE's
Abstractions" is a matched **umbrella with 0 direct beats** (its ~40 beats live in 8
child sections), and labels vs headings already diverge intentionally (`🔁 Turn,
Session, Clan, Tribe, Tab` matches `### 3.3 Turn < Session < Clan < Tribe < Tab` only
because matching compares normalized words). One heading can never mean one record.

## Verified current state

The lead re-checked every load-bearing claim.

| Fact | Evidence |
| --- | --- |
| Heading↔choice matching is already in Rust, words-only, with `prose.sections` exceptions and first-occurrence-wins on duplicates | `src/native/albums/prose_plan.rs:953` `match_sections` |
| **Post-only headings are invisible to the contract.** `match_sections` iterates album choices only; "Extra headings are never reported" | `prose_plan.rs:953` loop over `outline.preorder()`; `docs/records.md:1206` |
| `bob albums check` findings are `album_prose_heading_missing` / `_duplicate` / `_placement_missing`, all info; drift is reported, never fixed | `src/native/albums/prose_report.rs` |
| `albums update` is **Excluded from Command Mode** ("JSON-input schema edit owned by the Schema Card") — a keymap/button needs a named user-facing command | `src/native/catalog/table.rs:1899` |
| `gB` is free; `gb`=Beats sheet, `gs`=Snapshot, `gy`=yank chip | `~/bob/obsidian_vimrc.md:94–102` |
| `<ctrl+l>` = `mrj-jump-to-link`; it collects `querySelectorAll('a, .metadata-link-inner')`, treats `internal-link` + `data-href` as vault jumps, and appends its hint badge **inside** the `<a>` | `~/bob/.obsidian/hotkeys.json`; `mrj-jump-to-link/main.js` |
| The cabinet noun sits **inside** the toggle `<button>`; a link "next to the title" must go in the header trail/extras — `<a>` nested in `<button>` is invalid HTML | `240wk-plugin-cabinet-chrome.js` |
| **Latent JS/Rust normalizer divergence**: Rust `heading_words` joins apostrophes (`what's`→`whats`), strips links/footnotes/`^block-id`, NFC; the plugin's `beatsHeadingWords` splits on apostrophes (`what s`), strips none of those, NFKC | `src/native/prose/sections.rs:44` vs `241tl-plugin-beats-model.js:40` (lead-verified side by side) |
| `bob prose` subcommands today: adopt, cues, diff, extract, format, inline, outline, snapshot, snapshots — `align` slots in alphabetically | `src/native/prose/cli.rs` |
| Album writes are already typed, guarded, invertible ops (`choice.add/set/move/remove`, `prose.set`) in one envelope with `inverse_ops` | `src/native/albums/update/*`; `docs/records.md` op table |
| The plugin already has the needed primitives: hintable heading rows, disclosure, guarded record writes with Undo, refusal recovery, caret-section logic, the Beats sheet | `249p`, `241tn`, `241tm`, `242s*` modules |

Timings (cld): `bob albums list -f json` ≈ 0.29 s, `bob prose cues` ≈ 0.21 s, report
regenerates on markdown modify — a merged view lags a saved heading edit by well under
a second. Cabinet painting must stay synchronous from caches and spawn no process.

### Governing decisions

These were read in full by the lead and researchers.

| Decision | Consequence here |
| --- | --- |
| `prose-albums-bind-one-authored-note` | One-way binding, no back-pointer on the note; bob reads the note only to match choices with headings and **"writes zero bytes into it: no headings, cues, managed regions, or section files"**; "headings generated from section choices" is a *named rejected alternative*; drift is reported, not fixed. |
| `prose-notes-are-owned-prose` | Prose notes are author-owned; bob formats layout/numbers but never adds structure. |
| `placement-facts-live-on-the-record` | Role/host/cue/order live on records; coverage is never inferred from heading existence. |
| `album-subtracks-nest-by-choice-parent` + `album-tracks-are-stored-projections` | Choice parents are the one album outline; `bob albums sync` is the only track writer; align must not invent a second one. |
| `album-editor-reorders-stay-among-siblings-structure-changes-are-explicit` | Reparenting moves track pages and breaks links; it must be its own explicit, previewed gesture, never a side effect. |
| `album-choices-carry-descriptions` | Every `choice.add` carries a description or an explicit `null`. |
| `cabinets-absorb-catalogs-at-render-time` | The merged cabinet stays a derived render-time view; nothing hides without a working cabinet. |
| `bob-cli-releases-ride-a-daily-train` (core gotcha) | Contract changes must be additive and capability-gated; the plugin cannot assume the new CLI until the train ships it; never edit versions/changelog. |

### Prior art

Prior art the lead re-verified: the zettel-albums consolidation endorsed a one-shot
`bob prose scaffold` **"only for a prose note with *no* headings … then stops forever.
Must not run on `sase_blog_contents` (it has headings)"**
(`202612/zettel_albums/zettel_albums__final.md`). So even the friendliest precedent for
writing headings does not cover inserting stubs into a post that already has headings.
The same-day sibling task `^ref-prose-album-headings` ("Do I have to type the section
headings?" → "Yes; bob never adds a heading") confirms the real friction is the manual
heading/choice bookkeeping — Align removes the *album-side* half of that chore.

## Requirement adjustments

All adjustments are called out here, with who proposed them.

1. **Match headings to section choices, then show their records** (all five). "Which
   sections have a corresponding record note" reads as "which headings have an album
   section (with N beats)". A 1:1 heading↔record sync would mint ~14 empty zettels
   against a 71-beat album and still miss folds. Never auto-create records, never mark
   placed from heading existence.
2. **Rename "sync" to "Align", previewed, apply-on-Enter** (all five). In this vault
   "sync" already means "regenerate a bob-owned projection with no choices"
   (`bob albums sync`); alignment involves choices. Preview by default; zero-diff runs
   report "already aligned" and write nothing.
3. **v1 writes the album only; the post's bytes never change** (cdx, grk, mus; the
   lead's verification of the decision text and scaffold precedent settles this against
   cld's and gem's opt-in insertion — see
   [May Align write the post](#may-align-write-the-post)). Align proposes `choice.add`
   for post-only headings and `prose.set` mapping updates; it composes onto the existing
   guarded `albums update` envelope with `inverse_ops` undo.
4. **Make post-only headings data** (all five). Additive `unmatched_headings[]`
   (`{line, text, level, depth}`) on the `albums[].prose` object, under a new
   capability (`prose_align_v1`); without it the three-way mark is impossible.
5. **Three-way mark plus the states the task note missed** (gem's four-state model +
   cdx's ambiguity states): *matched*, *preamble/opening*, *post-only*, *album-only*,
   plus *matched-with-0-direct-beats* (umbrella rollup, e.g. `(0/40)` dimmed) and
   *duplicate/ambiguous* (flagged, never rendered twice). Text labels, not color alone.
6. **Retire only the Beats cabinet; keep the sheet and the pill** (all five). `gb`,
   the `📇 N/M placed` pill, record-row actions, Undo, and the stranded-folds flow
   survive. Accept `cabinets.beats`/`cabinets.prose.beats` config quietly as an alias.
7. **Mismatches are quiet info, not warnings** (cld A7, cdx). Planning a section before
   writing it, and writing prose with no beats, are both legitimate. No new
   `bob albums check` finding in v1 (grk's info-severity `album_prose_heading_extra` is
   the alternative if Bryan wants check parity with `_missing`).
8. **No reorder/reparent of existing choices in v1** (cdx, grk, mus; majority over
   cld's default-move). Align discloses order/nesting drift; structural repair stays in
   the Schema Card's explicit gestures. (gem's single explicit `align_structure` item
   is the v2 shape if demand appears.)
9. **Show the opening** (all five): a `¶ Intro` row (jump to `outline.preamble.line`,
   word count + beat count) so the merged view stops disagreeing with Beats about it.
10. **Rust owns matching and the merged order; the plugin paints** (cdx, cld, grk,
    gem; mus's plugin-side join is the rejected stopgap). The
    [verified](#verified-current-state) `beatsHeadingWords` ≠ `heading_words`
    divergence is exactly the bug class this rule prevents — fix the JS normalizer to
    byte-parity with shared fixtures regardless, since the plugin still locates headings
    in the *live buffer*.

## May Align write the post

**The one real disagreement, resolved.** Two reports (cld, gem) recommend per-item,
previewed, insert-only heading stubs for album-only sections, behind a new decision
record. Three (cdx, grk, mus) recommend zero prose writes in v1. The lead sides with
**zero prose writes in v1**:

- The decision text is categorical ("zero bytes … no headings"), and generated headings
  are a *named rejected alternative* — this is a reopen, not an interpretation.
- The only endorsed precedent (`bob prose scaffold`) is explicitly blank-note-only and
  was deferred even then.
- The cost of omitting it is small: an album-only section shows "no heading yet" with a
  jump to the computed insertion point and a **"Copy heading skeleton"** action (gem's
  fallback); typing the heading is seconds, and today's pilot has zero such sections.
- Every other part of the design is unaffected if Bryan later accepts a narrow
  superseding decision ("only an explicit, previewed Align row may insert an empty
  heading stub; never rename/move/delete authored headings" — cld §6.6 drafts it).
  The alignment model already computes insertion points, so the follow-up is cheap.

Recommended default: ship v1 album-side-only; file the heading-insertion follow-up as
its own task gated on a new decision record that Bryan must explicitly accept.

## Recommended solution

### One merged Outline cabinet on bound prose notes

**Repo:** bob-plugins.

- When the cached report advertises `prose_align_v1` and the binding is ready: do not
  mount the Beats cabinet; Outline (rung `1`, fixed position above Properties) paints
  the union. Unbound notes and older hosts render exactly today's two-cabinet layout
  (capability-gated fallback, never a half-merge).
- **Closed header**: `Outline · 14 sections · 5 of 71 placed`, the album link (visible
  while collapsed), and a quiet `⇄ Align N` chip only when N > 0.
- **Rows** in post/document order, preamble first; album-only choices spliced after
  their nearest matched pre-order sibling at album depth:

| Row state | Display | Actions |
| --- | --- | --- |
| Matched, beats | `1. What is SASE? · to write · 0/10 ▸` | title jumps to heading; chevron/count expands beat rows (existing `241tm` rows, guarded writes, Undo) |
| Matched umbrella, 0 direct beats | dimmed descendant rollup `(0/40)` | keep children; not an error, no "create record" nudge |
| Preamble | `¶ Intro · ≈ 210 words · 0/2` | jumps to opening |
| Post-only | `not in album` badge, `—` beat column | Align will offer `Add section`; legitimate state, no warning hue |
| Album-only | muted `no heading yet`, `◌` gutter, beat count + chevron | beats stay workable inline; jump goes to computed insertion point; Copy heading skeleton |
| Duplicate normalized words / competing mappings | `⚠ needs matching` on the later occurrence | never duplicate beat rows under both candidates; resolve in Align sheet |
| Held binding / stale or cold album data | plain outline + `⚠ held`/updating note | never render missing data as zero beats |

- Open behavior: compact one-line-per-section TOC with a "you're here" accent on the
  caret's section; beats expand per-row on demand (gem's adjustment over today's Beats
  auto-expand — a 10-beat auto-expansion would destroy the TOC scan). Parked counts
  stay a footer line routing to the sheet; `Needs a fix` strip on `attention`;
  prose Findings stay last.
- Painting stays synchronous from the two existing caches (live-buffer prose snapshot +
  saved-file album report), joined by bob-computed alignment plus the parity-fixed word
  rule for unsaved-edit heading location (exactly how `beatsSectionLine` works today).
  Coalesce refreshes; keep last usable rows with an "updating" state.

### Album link and reciprocal visibility

- Header trail (not inside the toggle button):
  `<a class="internal-link bob-cabinet-album-link" href="sase_blog_zettel.md" data-href="…">📇 SASE Blog Zettel</a>`
  — hintable by `<ctrl+l>` even when collapsed; click must `preventDefault`/
  `stopPropagation` (no cabinet toggle), support hover preview and mod-click new tab;
  keep `overflow: visible` on the head so the jump-hint badge isn't clipped (gem's
  DOM/CSS findings, lead-verified against `mrj-jump-to-link` source). Verify in Live
  Preview *and* Reading view in the e2e.
- Reciprocal, all render-time, no stored back-pointer (decision-compliant):
  Album Card gets a compact **Prose strip** above Schema (`📝 Feeds Why I built SASE ·
  5/71 placed · ⇄ Align`); Beats-sheet header album title becomes a link; later
  (optional phase): Record Card `§ 3.2` chip and section Track Card `in 📝 …` link.

### The prose align command

**Command:** `bob prose align NOTE` (bob-cli).

- Placement: `bob prose align`, alphabetically after `adopt`; Command-Mode visible
  (unlike the excluded `albums update`, which remains the writer underneath). Accept
  either the prose note or the album stem as target (gem).
- Contract (`cli_rules.md`: short aliases, sorted options, examples in help):
  preview by default; `-w/--write` applies one guarded envelope; `-f human|json`;
  `-s SECTION` narrows; `-e/--expect` fingerprint guard; `--stdin` live-buffer preview
  for the plugin. Exit codes mirror `cues` (0 plan/aligned, 2 held binding/no match/
  refusal).

[The Align write-boundary diagram](#figure-align-write-boundary) traces how a proposed
Align run previews album-side operations, lets you back out, refuses a stale preview at
the guard, and undoes through inverse operations.

<div id="figure-align-write-boundary">

```mermaid
---
title: "Proposed Align: when does album data change?"
accTitle: "Proposed Align preview, guarded apply, and undo"
accDescr: "With a resolved binding, no items or cancellation writes nothing. Enter applies selected operations only when the fingerprint guard passes. Undo restores album changes; prose remains untouched."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 180
---
flowchart TD
  ITEMS{{"`**Any align items?**`"}}
  ALIGNED["`**Already aligned**<br/>Write nothing`"]
  PREVIEW["`**Review preview**<br/>Choose row actions`"]
  CANCEL["`**Cancel**<br/>Write nothing`"]
  GUARD{{"`**Fingerprint unchanged?**`"}}
  REFUSE["`**Refuse stale preview**<br/>Write nothing`"]
  APPLY["`**Apply chosen operations**<br/>One album-only envelope`"]
  UNDO["`**Undo**<br/>Restore via inverse operations`"]
  ITEMS -.->|No| ALIGNED
  ITEMS -.->|Yes| PREVIEW
  PREVIEW -.->|"Esc / q / Ctrl+["| CANCEL
  PREVIEW -.->|Enter| GUARD
  GUARD -.->|No| REFUSE
  GUARD -.->|Yes| APPLY
  APPLY -.->|"u: undo"| UNDO
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ITEMS,GUARD decision
  class PREVIEW focus
  class ALIGNED,CANCEL,REFUSE,APPLY,UNDO outcome
  class ITEMS,GUARD,PREVIEW,ALIGNED,CANCEL,REFUSE,APPLY,UNDO proposed
```

_Proposed Align writes only confirmed, guard-accepted album operations; no-op and cancellation paths write nothing, and Undo restores changes without touching prose._

</div>

The planner reuses `post_outline`, `heading_words`, and `match_sections` — one
implementation shared by CLI, report, and plugin. v1 items and defaults:

| Item | Default action | Alternatives |
| --- | --- | --- |
| Post-only heading | `choice.add` — label = de-numbered heading (via `normalize_stem`, collision-checked), parent inferred from nearest enclosing matched heading, position from document order, description from the section's `> [!summary]` callout else explicit `null` | match to an album-only choice (relabel); leave |
| Album-only choice | leave visible (`no heading yet`) + report computed insertion point | map to `preamble`; map to a unique heading via `prose.set`; `choice.remove` only at 0 records/no children |
| Lone post-only + lone album-only in the same slot | suggest **rename pair** → `choice.set label` (key and emoji preserved, 0 record files touched) — conservative heuristic only (cld), no fuzzy scoring in v1 (gem's Jaccard/Levenshtein is v2 if needed) | treat as two; leave |
| Order/nesting drift of matched choices | **disclose only**; point to Schema Card | — |
| Stale/redundant `prose.sections` exceptions | propose cleanup | leave |
| Deep post-only subheadings (below album depth, e.g. `####`) | default **skip** so local prose structure isn't promoted (gem) | add |

- Report: additive `unmatched_headings[]` (+ optional `order_drift: bool`) on
  `albums[].prose`; advertise `prose_align_v1`; `prose_albums_v1` keeps its meaning;
  no schema_version bump, no `!` commit marker (additive). Idempotence is a test:
  align → align yields zero items and an unchanged album; the post hash never changes.

### Align keymap and sheet

- `gB` (verified free; natural Shift-sibling of `gb`) from the post, its album, or any
  of its records (same resolution as `gb`); plus the header `⇄ Align N` button, palette,
  and Command Mode ("Align outline").
- Nothing to align → immediate "Outline and album agree ✓", no sheet, key never dead.
- Otherwise a keyboard-first sheet in the existing modal family: rows pre-set to their
  defaults; `j/k` move, `Space`/`Tab` cycle a row's action, `m` match-picker, `x` skip,
  `d` edit description, `Enter` applies everything in one guarded envelope, `u` undoes
  via `inverse_ops`, `Esc`/`q`/`Ctrl+[` back out (per `q-and-ctrl-bracket-mirror-esc`).
  **Common case: `g B Enter` — three keypresses, post bytes untouched.**

### Delivery phases

Release-train-aware phasing, tests, and docs:

| Phase | Repo | Delivers |
| --- | --- | --- |
| 1 | bob-cli (M) | `unmatched_headings[]` + `prose_align_v1`; pure align planner; `bob prose align` preview/`-w`; tests: extra headings, parent/position inference, duplicate ambiguity, rename-pair heuristic, idempotence, post-hash-unchanged; docs `records.md`/`prose.md` via `just docs-gen` |
| 2 | bob-plugins (M–L) | `beatsHeadingWords` byte-parity fix + shared fixtures; merged Outline (capability-gated, fallback intact); header album link with Ctrl+L e2e in LP + Reading view; retire Beats cabinet; config alias |
| 3 | bob-plugins (M) | Align sheet, `gB` + vimrc + palette + Command Mode; extend `obsidian-beats-e2e.cjs` (post bytes unchanged, choice added, undo restores) |
| 4 (S, optional) | both | Album Card Prose strip, Beats-sheet header link, Record/Track card chips; `bob prose outline` gains a beats column |
| — | memory | Glossary updates (Prose Card, Cabinet); new decision record **only if** heading insertion is later approved — via `/sase_memory_write`, Bryan's yes required |

Phase 1 must ride the daily train and reach every host before Phase 2 relies on the
capability. Plugin work edits source fragments, rebuilds entrypoints, deploys via
`bob plugins sync` — never the deployed vault files. Reuse existing suites
(`tests/cli/albums_prose.rs`, `albums_update.rs`; `test-ledger-tools-cabinets-beats.cjs`,
`test-ledger-tools-beats-sheet.cjs`, `obsidian-beats-e2e.cjs`) and keep the existing
e2e standard: unchanged post bytes, exact record restoration after undo.

## Risks

- **Two caches, one view** (cdx's deepest concern): the prose snapshot reads the live
  buffer; the album report reads the saved file. Bob owns the join; the plugin pairs by
  parity-correct words (never line numbers as identity); stale previews revalidate at
  commit (`--expect`), and a mixed-revision join is shown as updating, not as fact.
- **Ctrl+L in Live Preview**: Outline rows are the proven canary; verify header-link
  hints in both views before shipping; avoid `overflow: hidden` clipping.
- **Choice-key collisions**: labels like "What's left for Software Engineers?" already
  map through `normalize_stem`; `choice.add` must pre-check the path-safe key.
- **Cabinet rung churn**: removing Beats changes `--` ladders; Outline keeps rung `1`.
- **Hint clutter**: only section titles, the album link, and record links are anchors;
  toggles/counts stay buttons so Ctrl+L hints stay one letter where possible.

## Open questions

Each open question has a recommended default.

1. **May Align ever insert heading stubs into the post?** Default **no** (v1
   album-side only; "Copy heading skeleton" instead). Revisit only via a new decision
   record Bryan explicitly accepts; the planner already computes insertion points
   (see [May Align write the post](#may-align-write-the-post)).
2. **Is "corresponding record note" satisfied by section choices + beat counts?**
   Default **yes** — unanimous across all five reports; one heading never equals one
   record.
3. **Auto-expand the caret's section's beats on open?** Default **no** (compact TOC
   with caret accent; today's Beats behavior is the alternative).
4. **New `bob albums check` finding for post-only headings?** Default **no** (JSON +
   cabinet badge + align preview surface it; grk's info-level finding is the
   alternative for symmetry with `_missing`).
5. **May v1 Align reorder/reparent existing choices?** Default **no** — disclose and
   route to the Schema Card.
6. **Description for a choice added from a heading?** Default: section `> [!summary]`
   callout if present, else explicit `null` (+ `d` to type one in the sheet). Rejected:
   cld's boilerplate sentence — it adds no information.
7. **Retire the Beats cabinet outright on capable hosts?** Default **yes**; keep the
   config key as a silent alias; `gb` and the pill remain the sheet entries.
8. **CLI verb and keymap**: `bob prose align` and `gB` — default **yes** (verified
   free; "sync" is taken; `align` matches the docs' "Heading alignment").
9. **`Ctrl+,` bound-pair hop** (gem's optional extra): default **skip** for now; the
   two header links already give a one-gesture round trip.

## How the five reports differed

Each difference, and how it was resolved:

| Question | cdx | cld | grk | mus | gem | Resolution |
| --- | --- | --- | --- | --- | --- | --- |
| Post writes | no (v1) | yes, insert-only, post-led | never | sheet-gated insert later | opt-in `--mode album/both` | **No in v1** ([see above](#may-align-write-the-post)) |
| Who computes the join | Rust | Rust | Rust | plugin first, Rust later | Rust + plugin merge helper | **Rust**; plugin paints + parity fix |
| Reorder existing choices | disclose only | default move | no in v1 | no | one explicit structure item | **Disclose only** |
| Rename detection | none (leave ambiguous) | lone-pair heuristic | none | none | fuzzy scoring | **Lone-pair heuristic only** |
| check finding for extras | — | no | yes (info) | no | — | **No in v1** |
| Beats expand on open | per-row disclosure | caret section | — | — | collapsed TOC | **Collapsed TOC** |
| Counts (placed/beats) | 5/71 | 5/71 | 5/71 | — | 5/73 | **5/71** (screenshot-verified; treat as dated sample) |

Everything else — build verdict, choices-not-records, cabinet merge with sheet kept,
`bob prose align` preview/`-w`, `gB`, header-trail `internal-link`, additive
`prose_align_v1` contract, no beat auto-creation, preamble row, capability-gated
fallback — was unanimous or uncontested.

## Inputs and sources

Task: `bob.md#^merge-beats-outline` · Date: 2026-12-14 · Lead consolidation over five
independent reports (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`, in this directory)
plus the lead's own verification against bob-cli `2f5437d2f`, bob-plugins `22e43ec8`,
the live vault, and SASE memory.

- Member reports in this directory (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`);
  grk's rendered figures remain in `merge_beats_into_outline__grk_assets/`.
- Lead verification: `~/bob/bob.md:48`; `~/bob/img/20261214_184110.png`;
  `~/bob/obsidian_vimrc.md:94–102`; bob-cli `2f5437d2f`
  (`src/native/albums/prose_plan.rs:953`, `src/native/albums/prose_report.rs`,
  `src/native/prose/sections.rs:44`, `src/native/prose/cli.rs`,
  `src/native/catalog/table.rs:1899`, `docs/records.md:1206`); bob-plugins `22e43ec8`
  (`plugins/bob-ledger-tools/src/241tl-plugin-beats-model.js:40`).
- Memory (audited reads): `roster:decisions`;
  `decisions:prose-albums-bind-one-authored-note`,
  `decisions:prose-notes-are-owned-prose`,
  `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`;
  researchers' reads of the remaining governing decisions and glossary terms listed in
  their reports.
- Prior research: `research:202612/zettel_albums/zettel_albums__final.md` (scaffold
  scope, lead-verified quote); `research:202612/prose_album_headings/…` (headings are
  typed, not generated).
