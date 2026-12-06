# Specifying subtracks in the property card editor: consolidated research

> **Research query:** Subtracks apparently can't be specified in the property card
> editor today. What is the best way to add support for them so the feature is
> intuitive, reliable, and beautiful? Is this a good idea at all, would a different
> approach be better, and which requirement adjustments are justified — ending with a
> recommended solution?

![Infographic "Subtracks, made clear": the gap today, proposed one-step subtrack creation in the Schema Card, explicit structure changes, trustworthy saves, a quiet outline, and the Phase 0 to Phase 2 delivery plan](subtrack_outline_editing_infographic.png)

## Bottom line

**Yes — build it, but build it as a finish-and-fix of the album Schema Card, not as a
new feature.** All five researchers converge on the same product diagnosis, and the
lead's source verification settles every disputed claim:

1. **The premise is half right.** The CLI contract is complete (`choice.add {parent}`,
   `choice.set {parent}`, validation, dry-run consequence, exact inverses, capability
   `album_subtracks_v1`), and a Parent picker (`p`) shipped in the Schema Card on
   2026-12-05 (bob-plugins `30e550e5`, deployed in 1.187.8). What genuinely does not
   exist is **creating a choice as a subtrack** — `c` always adds a top-level choice,
   so every subtrack takes two commits — and the structure is barely discoverable.
2. **The shipped picker is substantially broken as an interaction** (verified this
   turn, [details below](#bob-plugins-defects)): its filter is dead, it has no
   arrow-key selection, Enter in the stage is a silent cancel, digits are hijacked
   while filtering, and picking a row drops you to browse mode needing a second Enter.
   It works only by clicking a row or typing its digit code with an empty filter.
3. **Ordering gestures on nested fields are silently wrong** (verified): the editor
   compiles `choice.move` / `choice.add` positions against the painted pre-order list
   while bob indexes the declared YAML list, so nudges, drags, and adds on a nested
   field land somewhere other than where they previewed.
4. **Previews over-report** (verified): any edit to a nested field lists roughly every
   track page as rewritten, and reparenting a `walk_by` field never replans record
   walks.

So the recommendation is a [three-phase epic](#phasing): **Phase 0 makes nested fields
truthful** (compile in the right order space, sibling-scoped reorders, truthful CLI
consequences — ship this regardless of anything else), **Phase 1 adds the authoring
feature** (`C` Add subtrack, a Parent row in the add/edit stages backed by one rebuilt,
actually usable picker widget, Track Card `=` landing on the choice, loud previewed
reparents, explicit post-apply track sync), and **Phase 2 polishes** (nest/lift
accelerators, depth-aware drag, the Tracks-cabinet ghost, remove-and-lift). No `!`
contract break is needed; everything maps onto ops bob 0.7.0 already accepts.

## Is this a good idea

**Yes, and more strongly than the request assumes.** The choice outline is already the
product: it orders tracks, chapters, indexes, record walks, and PDF editions. Today the
only honest authoring paths are raw YAML (which can hold a field's tracks on a typo,
with feedback only after sync) or a reparent picker that works solely by mouse-click
or digit code. Structural edits move pages and can break hand-written links — the
dangerous operation is precisely the one that should get the editor's dry-run
consequence, guarded single commit, and exact undo. The alternatives every researcher
examined and rejected (YAML-only; a Parent dropdown treated like emoji; a `+`-editor
row for a deep mapping key; a second dedicated outline modal; drag-as-the-only-nest)
all fail at least one of intuitive, reliable, or beautiful.

Three reframings of the request, all adopted:

1. **This is mostly a finish-and-fix job** (cld, cdx, grk, gem). The highest-value
   change isn't a new gesture: it's making the editor's existing promise — previewed,
   verified, one-commit edits — true on nested fields. If only one thing ships, ship
   [Phase 0](#phasing).
2. **Authoring is rare, so discoverability beats speed** (cld). Subtracks get created
   a few times per album. The design must be obvious when needed: a Parent row in the
   stages you already open, a visible **Add subtrack** action, All-actions rows, and
   the album's own vocabulary ("subtrack", "parent") — with expert keys as a bonus.
3. **Keep the mental model to one sentence** (cld, gem, cdx): *reorders move among
   siblings; structure changes only through gestures that say so.* This mirrors
   `decisions:tree-notes-walk-sibling-rings` (reorder never leaves the sibling ring)
   and should be minted as a new decision record by the planner via
   `/sase_memory_write`: **"Album editor reorders stay among siblings; structure
   changes are explicit."**

## What the property card editor means here

The glossary is exact: the card is the panel; the card editor is what `=` opens. On an
album (or from a Track or Record Card), `=` opens the **album Schema Card**, which owns
the `record:` schema — fields, choices, labels, emoji, descriptions, order, and the
choice `parent:` that defines subtracks. The generic `+` Property Editor deliberately
routes the album-owned `record` map to that same Schema Card, and the Record Card only
*picks* choice values (records keep exact flat values like `section: macros`, never
paths). All five reports agree, and this consolidation adopts it as requirement one:
**the Schema Card is the only authoring surface for subtracks.** `+` and the Record
Card are correct as they are.

An Album Subtrack is a choice of a single-value Choices field naming another choice of
the same field as `parent` (`decisions:album-subtracks-nest-by-choice-parent`). The
track page at `<album>/tracks/<field>/<ancestors…>/<key>.md` is a stored projection
with one writer, `bob albums sync`
(`decisions:album-tracks-are-stored-projections`). Reparenting moves pages and can
break hand-written links — an accepted cost — which is exactly why the editor, with
bob's dry-run `tracks` consequence and one guarded commit, is the right authoring
surface and raw YAML (`y`) is the wrong one.

## Verified defect ledger

This is the consolidation's main value-add: the five reports disagreed sharply about
the state of the shipped code, so the lead re-verified every contested claim in source
this turn. "Verified" below means the lead traced the mechanism in the current
checkouts; cld additionally reproduced the ordering and over-reporting defects with
real `bob albums update -d` dry runs against the live `sase_blog_zettel` schema.

### bob-plugins defects

These defects are in `plugins/bob-ledger-tools`.

| # | Defect | Found by | Status |
| --- | --- | --- | --- |
| B1 | **Arrange compiles positions in the wrong order space.** `albumHeaderPresentField` replaces `field.choices` with the outline's pre-order node list (`241w:87–111`); `schemaArrangeScopesFromAlbumModel` seeds `choices:<field>` from that list (`241xb:5–17`); bob's `apply_choice_move` indexes the **declared** YAML list. The plugin's own simulator replays in pre-order space, so its `compile-mismatch` guard can't catch it. Nudges paint impossible outlines, save as no-ops or wrong slots, then "bob saved a different order; showing bob's." | cld (live repro), gem, grk | **Verified** |
| B2 | **`c` adds in the wrong space and only at top level.** `choice-add` sends `position = presented index + 1` with no `parent` key (`241y:435–452`). The dashed ghost promises a slot the save doesn't honor on nested fields. | all five (gap); cld (position repro) | **Verified** |
| B3 | **`p` lands at an arbitrary sibling position.** `choice.set {parent}` doesn't move the YAML entry, so the new child's place among siblings is an accident of its old declared index (cld's repro: 4th of 10). | cld | **Verified** (mechanism) |
| B4 | **The Parent picker's stage interaction is broken four ways.** (a) Typing in the filter updates the draft but never repaints the list: `schemaBuildStageOp` has no `choice-parent` branch, so `schemaQueueStagePreview` sees no change and the `"session"` repaint skips the stage body (`241y:298–333`, `241yd:188–198`). (b) No arrow-key selection exists and nothing ever mutates `stageDraft.selectedParent`, so Enter — and the `Save ⏎` button — re-pick the current parent and silently cancel (`241yh:214–223`, `123–143`). (c) Digits are `preventDefault`-ed unconditionally in the stage, so filtering for text containing digits is impossible (`241yh:267–272`). (d) Picking a row calls `schemaQueueOp`, which nulls the stage and drops a bare draft into browse mode needing a second Enter (`241y:456–473`). The picker works only via click or digit code with an empty filter. | gem (contradicted by mus) | **Verified — gem is right, mus's "genuinely well built" is wrong on interaction** |
| B5 | **"Nearby" description context uses pre-order neighbors across branch boundaries** instead of siblings plus the parent (`241yi:150–186`). | cld, gem (independently) | Consistent, not re-verified |
| B6 | **No `album_subtracks_v1` capability gate** on any parent gesture (descriptions do gate on their capability). | cld, gem, grk | **Verified** (no check in `241yh`) |
| B7 | **Candidate list doesn't pre-filter depth-cap violations; nested rows can overflow horizontally** (`width: 100%` + `margin-left` indent). | gem | Plausible, validate during implementation |
| B8 | **An outline-changing apply never refreshes tracks on its own album.** The update service deliberately suppresses the writer's own-path echo so it never schedules a sync (`242a:96–183` — intentional, commented). The preview honestly says "1 page moves", the user saves, and nothing moves on disk until some other trigger syncs. Not a bug in the suppression; a real UX gap for track-moving edits. | gem (as bug); cdx (as "saved vs refreshed" design need) | **Verified mechanism; reframed as design gap** |

### bob-cli defects

| # | Defect | Found by | Status |
| --- | --- | --- | --- |
| C1 | **Reparenting never replans grouped record walks.** `walk_needs_replan` compares only declared choice-key order (`plan.rs:409–454`); `choice.set {parent}` doesn't change it, yet grouped walks follow outline pre-order. | gem | **Verified** |
| C2 | **Tracks consequence ignores `TrackSelection`.** `build_tracks_consequence` iterates every Choices field with no `tracks:` check (no reference to the selection anywhere in `ops.rs`), so `tracks: false` / selective albums get false move warnings. | gem | **Verified** |
| C3 | **`tracks.rewrites` over-reports.** The key loop inserts `ring_and_ancestors` for **every** key unconditionally, outside the changed-crumb/path check (`ops.rs:3046–3059`). cld's live dry run: a one-word description edit on a nested leaf previews "15 pages rewritten". A loud confirmation with an inflated number teaches you to ignore it. | cld (live repro), gem | **Verified** |
| C4 | **New-subtrack previews render as a broken move** (`Section › → Section › Parent › New`) because the formatter joins an empty `before` crumb with `→` (`241we:298–327`). | gem | **Verified mechanism** |

C1–C3 are JSON-value/behavior fixes, not contract changes — no `!`, and per
`decisions:bob-cli-releases-ride-a-daily-train` they ride the normal train with no
version or changelog edits. C4 can be fixed plugin-side (an empty `before` already
identifies a creation: render "Creates `<path>`"); gem's additive `creates` list on
`TracksConsequence` is optional on top.

### Adjudications between reports

- **mus vs gem on the picker.** mus concluded "close as already shipped with a demo,
  not a build"; gem claimed four interactive bugs. The source supports gem on every
  count (B4). mus's structural analysis (surface boundaries, what the CLI owns) and
  its insistence on a live-vault walkthrough as acceptance both survive and are
  adopted; its bottom-line recommendation does not.
- **cld vs grk on which space the arrange scope lives in.** cld is precise: the
  presented model is pre-order and bob indexes declared order. grk described the same
  bug class with the direction inverted. Same fix either way (B1).
- **cdx's caution about deployment mismatch** (maybe Bryan's build lacks the picker)
  is resolved by cld's deployment check: 1.187.8 with the picker is live. The feature
  feels absent because creation is missing, `p` is buried in a hint strip that never
  says "subtrack", and the picker's keyboard path is broken — not because it isn't
  deployed.

## Explicit requirement adjustments

| # | As asked / implied | Adjusted to | Why |
| --- | --- | --- | --- |
| A1 | "Add subtrack support to the property card editor" | **Finish and harden** the album Schema Card: fix ordering and the picker, then add creation. "Property card editor" = the `=` Schema Card only; `+` keeps routing, Record Card keeps picking. | The contract and half the UI exist; the broken half is the bigger risk. |
| A2 | *(new)* | **Phase 0 correctness (B1–B6, C1–C4) lands before — and even without — any new gesture.** | New gestures built on the broken compile inherit the bugs. |
| A3 | Reorder keeps today's semantics | **`Alt+J/K`, `Alt+Shift+J/K`, `m`, and drag move a choice among its siblings only**, subtree as one block, clamped at the ends. Only explicit gestures (`C`, the Parent row, `p`, later `>`/`<`/drag-to-nest) change a parent. | A reorder must never move pages. Sibling-ring precedent. |
| A4 | — | **Every structural write keeps the field's declared YAML in outline pre-order** (children under their parents), and a reparent lands as the **last child** of the new parent (one atomic envelope: `choice.set {parent}` + the tidy `choice.move`s; one undo). | `docs/records.md` already says "declare each child under its parent"; deterministic landing matches outliners; today's 4th-of-10 is accidental. Cost: the first structural save on an out-of-convention field (the zettel's `tui`) also tidies the YAML — previewed, no page effect. Flagged as open question 1. |
| A5 | A Parent field on the form | **Parent in both the add and edit stages** as a breadcrumb row with a picker behind it, *plus* an explicit **Add subtrack** action — not a dropdown treated like emoji alone. | grk is right that a buried form field is how `p` already failed to feel like "specifying subtracks"; cdx/cld/gem are right that the form row must exist too. |
| A6 | — | **Creation is one step**: `C` (and a quiet `+ sub` affordance on hover/focus) opens the add stage with Parent preset to the selected choice; `c` adds a **sibling after the selection** (same parent); field-row `c` / `+ choice` adds a root. One `choice.add {parent, position}`, one preview, one undo. | Two commits risk a sync writing a top-level page between them. Sibling-`c` follows outliner convention and fixes B2's wrong slot in the same stroke (cld, gem, cdx over grk's child-default). |
| A7 | — | **Loudness is tiered by consequence**: sibling reorders and new empty children stay quiet; any parent change keeps the two-Enter loud confirm painting bob's own `tracks` consequence — truthful after C2/C3 — leading with the move (`Foundations › Macros → Practice › Macros · includes 2 subtracks · 3 pages move`), and noting that links to moved paths may need updating. | Moves break links; the number shown must be true (C3) and real (C2). |
| A8 | — | **Gate all parent gestures on `album_subtracks_v1`**, as descriptions gate on theirs; absent capability hides them cleanly. | B6; mixed plugin/CLI versions must degrade, not fail at apply. |
| A9 | Track Card `=` opens at the field | **`=` from a Track Card lands on that track's choice** (field in view), so Add subtrack under the page you're reading is `=` `C` label, sentence, Enter. | The track page is where a missing subsection is noticed (cld, grk). |
| A10 | Saving is enough | **After an outline-changing apply (or undo), explicitly request the shared album sync** (`automatic`), paint `Saved · refreshing tracks…` then the honest outcome (done / held edited page / failed with retry), and follow an open Track Card whose file moved. A sync retry never replays the schema mutation. | B8: the preview promises moves; the disk must follow or say why not. Precedent: the `Lives under` parent stage already syncs after apply. |
| A11 | — | **Defer**: nesting inside Add field, list-field outlines, drag-to-nest as primary, bulk outline modal, capture-grammar parents, Mac Capture authoring, auto-repair of hand-written links. Keep: depth cap 16, parent-delete refusal (`choice_has_children`) — but teach ("has 9 subtracks — move them (`p`) first") instead of only echoing the refusal. Held outlines (`album_choice_parent_invalid`) show a calm badge with a path to repair rather than silently painting flat. | Scope discipline; every deferral has a cheap later path. |

## Recommended design

### Gestures

These gestures apply to a single-value Choices field with a choice selected.

| Key | Visible as | Effect | Tier |
| --- | --- | --- | --- |
| `c` | **Add choice** | New sibling right after the selection (same parent); field row / `+ choice` adds a root | Quiet |
| `C` | **Add subtrack** (+ `+ sub` on hover/focus; All actions) | New last child of the selection; same stage, Parent preset | Quiet (new page named in preview) |
| `Enter` | **Edit choice** | Label, emoji, description — now with a Parent breadcrumb row (`Change… p`) | Loud only if Parent changes |
| `p` | **Parent…** | The rebuilt picker; lands as last child | Loud |
| `Alt+J/K`, `Alt+Shift+J/K`, `m`, drag | Move | Siblings only, subtree as a block | Quiet |
| `>` / `<` *(Phase 1 stretch / Phase 2)* | **Nest / Lift** | Child of previous sibling / out to after the parent; `Alt+.`/`Alt+,` inside text inputs | Loud |
| `Ctrl+D` on a parent | Remove | Teaches: move or lift children first | Refusal + recovery |

Key-choice adjudication: **Tab/Shift-Tab rejected** (Emoji Slot already owns Tab and
the modal needs focus traversal — cld's audit; grk conceded the collision);
**Alt+H/L rejected** (`Alt+←/→` are documented nudge aliases); `>`/`<` match the Vim
shift idiom and are unclaimed. Esc/`q`/Ctrl+`[` keep the existing retreat ladder
(`decisions:q-and-ctrl-bracket-mirror-esc`): close picker → cancel stage → exit
pending arrange → close card.

### The stage

This stage merges cld's and gem's drafts.

```text
┌ New subtrack ──────────────────────────────────────────────────────┐
│ Parent   🧱 What is SASE? › · last of 10                Change… p │
│ ☻  Label        [ Tools + Compute                              ]  │
│    Description  [ What SASE runs on: models, machines, and CI. ]  │
│    Siblings · ⚙️ Config, Plugins, and Services — How SASE is co…  │
│    Under    · 🧱 What is SASE? — SASE as a whole: a meta-harne…   │
│                                             Save ⏎   Cancel esc   │
└────────────────────────────────────────────────────────────────────┘
  New page · section/what/tools.md                        (truthful)
```

The Parent row shows the destination breadcrumb and landing slot; `p`/Change… opens
the picker *inside* the stage. "Nearby" becomes **Siblings** (true siblings) plus
**Under** (the parent's own sentence), fixing B5, so a subtrack's required description
(`decisions:album-choices-carry-descriptions`) is written as a boundary inside its
parent. The status rule is bob's consequence, truthful after C2–C4.

**The rebuilt picker** (one shared widget, used by `p` and both stages): live filter
re-rendering only the list region and preserving caret; matches labels, keys, and
ancestor crumbs (crumbs shown while filtering); `↑`/`↓`/`Ctrl+N/P` move a highlight;
digits fire only while the filter is empty; Enter picks the highlight and keeps you in
the stage with the preview painted; one save, no browse-mode detour. Candidates
exclude self and descendants (as today), plus destinations that would exceed depth 16,
with a muted note when any are hidden. This retires the six-fragment monkey-patch
layering that produced B4 (gem's A8): explicit stage/paint hooks, each fragment ≤ 1000
lines. [The Parent-picker diagram](#figure-proposed-parent-picker) traces the proposed
round trip from the stage's Parent row through the live filter and highlight back to
the draft with its preview painted.

<div id="figure-proposed-parent-picker">

```mermaid
---
title: "Proposed Parent picker: keep the draft alive"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 190
---
flowchart TD
  subgraph STAGE["Choice stage · proposed"]
    DRAFT["`**Parent row**<br/>Destination and landing slot`"]
    PREVIEW["`**Updated draft**<br/>Parent and preview painted`"]
  end
  subgraph PICKER["Parent picker · proposed"]
    FILTER["`**Live filter**<br/>Caret stays put`"]
    LIST["`**Candidate highlight**<br/>↑ / ↓ or Ctrl+N/P`"]
    FILTER -.->|"filter labels, keys,<br/>ancestor crumbs"| LIST
  end
  DRAFT -.->|"p / Change… opens"| FILTER
  LIST -.->|"Enter picks; digit picks<br/>only with empty filter"| PREVIEW
  FILTER -.->|"Esc closes picker"| DRAFT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class DRAFT,FILTER,LIST focus
  class PREVIEW outcome
  class DRAFT,FILTER,LIST,PREVIEW proposed
  style STAGE fill:none,stroke:#3B78C2
  style PICKER fill:none,stroke:#3B78C2
```

_The proposed picker returns selections to the draft with a preview; digit codes work only with an empty filter._

</div>

### Visual direction

This direction is the consensus across cdx, cld, gem, and grk.

- **Flat fields keep the compact wrapping chip cloud** — zero new chrome until a field
  actually nests (gem's "progressive disclosure", cdx's "flat fields retain chips").
  The first nest animates cloud → column with the existing 140 ms FLIP;
  `prefers-reduced-motion` disables it.
- **Nested fields are a quiet outline**: 1 px hairline rails in
  `--background-modifier-border` hanging from the parent's emoji center, indent ~1.1em
  aligned to the label axis (today's 0.85em is cramped), no per-depth colors, no
  nested boxes. The selected choice's subtree tints its rail with the album accent
  (~35–40%): "these move together". Parents wear a muted child tally (`·9`).
- **Pending structure changes get delta badges** (`↳ What`, `↰ top`) instead of bare
  `↑4`, and the pending bar names nests and moves separately.
- **Fix the overflow** (B7): box-sizing/padding rails instead of `width:100%` +
  margin; cap visual indent (≈5 steps desktop, fewer at 375 px) with an ancestor pill
  for deeper rows; full ancestry stays in accessible text and the breadcrumb.
- **Accessibility**: `role=tree`/`treeitem` with `aria-level`/`aria-setsize`/
  `aria-posinset` on nested clouds *only if implemented fully* (cdx's caveat —
  otherwise semantic nested lists + disclosure pattern); polite live-region
  announcements ("Tools + Compute, under What is SASE?, 10 of 10"); visible focus
  ring; forced-colors keeps rails as CanvasText; theme tokens only.

### Reliability core

This adopts cld's compile pipeline.

The arrangement for a Choices field becomes a **tree projection** (parent map +
sibling order), painted in pre-order. Every gesture edits the projection; on save the
compile (in a new DOM-free fragment): (1) derives the target declared order as the
projection's pre-order ([A4](#explicit-requirement-adjustments)); (2) emits
`choice.set {parent}` top-down so no intermediate state forms a cycle; (3) emits
`choice.move`s against the **declared** order (the B1/B2 fix); (4) **proves the result
locally** by replaying bob's documented semantics and requiring the replayed outline to
equal the projection — else `compile-mismatch` and nothing is sent; (5) validates
depth/eligibility/holds locally with teaching copy; (6) dry-runs through bob for the
consequence; (7) applies one envelope, one commit, one undo. A new bob-side
`choice.place` op was considered and **deferred** (cld): every gesture maps onto
existing ops, the local replay makes the plugin self-verifying, and a new op would
couple Phase 0 to the release train. Reopen if agents start editing outlines through
`bob albums update` directly; meanwhile `docs/records.md` should state explicitly that
`position` indexes the declared list.

Fail-closed table (consensus): list fields show no structural gestures ("Subtracks
need a single-value field"); held outlines disable them with a jump to the lint line
and a repair path; missing capability hides them (B6); depth-16 bumps and announces;
stale fingerprints refuse and repaint, never rebase; close-during-save finishes and
notifies; mobile stays read-only.

## Phasing

**Phase 0 — make nested fields truthful (ship regardless).**
bob-plugins: tree projection + declared-order compile (B1/B2), sibling-scoped
reorders (A3), `p` lands last-child (B3), Siblings/Under context (B5), capability gate
(B6), creation-preview formatting (C4, plugin side). bob-cli: C1 (outline-aware
`walk_needs_replan`), C2 (respect `TrackSelection`), C3 (rewrites = pages whose bytes
change; test that a description-only edit on a nested leaf reports ≤ its own page, and
an outline-neutral move reports none). Tests: fixtures with out-of-convention YAML
(the zettel shape), a property test replaying bob semantics over random trees ×
gestures, and the schema-writer e2e extended with nudge/add-after-child/reparent
cases round-tripping undo to original bytes.

**Phase 1 — the feature.**
`C` Add subtrack + `+ sub` + All-actions rows; Parent row in add and edit stages; the
rebuilt shared picker widget (B4, gem A8); Track Card `=` lands on the choice (A9);
tiered loud confirmation with truthful counts (A7); post-apply sync with honest
`Saved · refreshing tracks…` states and Track-Card following (A10, B8); held-outline
badge + repair; parent-delete teaching copy; docs (`docs/albums.md` and the bob-cli
mirror). Stretch: `>`/`<` nest/lift. Acceptance: a real-Obsidian CDP walkthrough
(create a subtrack under a chapter, nest, lift, undo; one commit per save; light/dark
at ~375 px) **plus mus's usability check** — ask Bryan to add "Macros" under
"Foundations", move the branch, and undo it, without teaching him `p` first.

**Phase 2 — polish.** Depth-aware pointer drag (with single-pointer and keyboard
equivalents); the Tracks-cabinet `＋ subtrack` ghost (render-time only, per
`decisions:cabinets-absorb-catalogs-at-render-time`); remove-and-lift (lift children
to the grandparent + `choice.remove`, one envelope, one undo).

Each phase ends with `npm run build`, `npm test`, `npm run docs:check`,
`bob plugins sync` (bob-plugins) and `just check` (bob-cli). No `Cargo.toml` or
`CHANGELOG.md` edits; the release train owns versions.

## Open questions for Bryan

1. **Tidy-on-write ([A4](#explicit-requirement-adjustments)).** The first structural
   save on an out-of-convention field (e.g. the zettel's `tui`) also reorders that
   YAML into outline pre-order — previewed, no page effect. OK? (Recommended yes; the
   alternative keeps declared and painted order permanently divergent.)
2. **`c` semantics.** Recommended: `c` = sibling after selection, `C` = subtrack under
   selection, field-row `c` = root. The alternative keeps `c` always-top-level with
   only `C` new.
3. **Nest/lift keys.** `>`/`<` in Phase 1, or buttons/All-actions only until the
   primary paths prove out?
4. **Vocabulary.** "Subtrack" on the buttons even when the field has `tracks: false`?
   (Recommended yes — the glossary defines the choice itself as the subtrack; when
   tracks are off, keep the word but never flip `tracks:` on as a side effect.)
5. **Post-apply sync.** Auto-request (recommended, with honest states) vs a manual
   "Sync tracks now" banner.

## Governing decisions

`decisions:album-subtracks-nest-by-choice-parent` (the model; reparenting moves
pages); `decisions:album-tracks-are-stored-projections` (sync is the only track
writer); `decisions:album-choices-carry-descriptions` /
`album-fields-carry-descriptions` (new subtracks still need their sentence);
`decisions:tree-notes-walk-sibling-rings` (sibling-scope precedent);
`decisions:q-and-ctrl-bracket-mirror-esc` (retreat ladder);
`decisions:cabinets-absorb-catalogs-at-render-time` (Phase 2 ghost);
`decisions:mac-capture-is-a-thin-client` (no capture-lane change);
`decisions:bob-cli-releases-ride-a-daily-train` (additive CLI fixes, no `!`).
Proposed new record for the planner to mint via `/sase_memory_write`: **"Album editor
reorders stay among siblings; structure changes are explicit"** (see
[the critique](#is-this-a-good-idea)).

## Provenance and verification limits

*Lead researcher consolidation · 2026-12-06 · swarm 85.*
*Inputs: five independent reports (`subtrack_outline_editing__cdx.md`, `__cld.md`,
`__grk.md`, `__mus.md`, `__gem.md`, in this directory) plus the lead's own source
verification against bob-cli `2e94f00f` (workspace master) and bob-plugins `8ec424f1`
(fresh linked checkout). Researchers pinned bob-cli `b0cf3efb`/`2e94f00f` and
bob-plugins `2c386ec2`; bob 0.7.0 and Bob Ledger Tools 1.187.8 are deployed.*

The five input reports live beside this file as `subtrack_outline_editing__{cdx,cld,
grk,mus,gem}.md` (grk's rendered figures in `schema_card_subtrack_authoring__grk_assets/`).
The lead verified B1–B4, B6, B8, and C1–C4 by reading current source in the bob-cli
workspace and the freshly fast-forwarded bob-plugins linked checkout this turn; no
code was changed and no builds were run by the lead. cld's live dry runs (nothing
written) and cdx's build/test runs (36 tests passing on doubles) stand as their
reports describe. No one has yet performed the live interactive walkthrough of the
picker in real Obsidian — gem's and the lead's B4 findings are source-level — which
is exactly why [Phase 1's acceptance](#phasing) includes one.
