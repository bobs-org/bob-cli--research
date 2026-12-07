# Reparenting references: one shared residence rule, every surface

> **Research query:** How can Bob make reparenting ref tasks much easier? Critique the proposed plan — a `bob ref reparent` command for the core operations, reused to re-parent ref notes automatically when their ref task moves (for example with `<ctrl+shift+m>` in Obsidian) — say what other interfaces to add or update, call out any justified requirement changes, and recommend an intuitive, reliable, and beautiful solution.

![Infographic summarizing how reparenting a reference works through one shared residence rule across every surface](ref_reparent_shared_residence_rule_infographic.png)

## Bottom line

**Verdict: build.** All five researchers independently reached the same conclusion: the
feature is real, the pain is real ([it bit Bryan](#what-every-gesture-does-today) the
night before this research was dispatched), and the name `bob ref reparent` is right.
All five also independently reached the same
[architectural correction](#critique-of-the-proposed-plan) to the request: the "core
logic" must NOT live in the `bob ref reparent` command. It must live as one
**[residence rule](#the-shared-residence-rule-in-both-engines)** inside the two engines
that already move tasks — the Rust task-move planner and the JavaScript engine behind
Ctrl+Shift+M — with `bob ref reparent` as a thin, reference-addressed
[front door](#the-bob-ref-reparent-library-verb) over the Rust engine. Five-for-five
agreement from independent researchers on an inversion of the stated plan is the
strongest signal in this swarm; treat it as settled.

## Critique of the proposed plan

### What the plan gets right

The command, the name (`reparent` says no files move — `rename` is the sibling that
*does* move files; "move" would mislead), the instinct that Ctrl+Shift+M should carry
the reference along, and treating this as a multi-surface design problem.

### What must change

Unanimous across all five reports:

1. **The layering is inverted.** "Add the command, then reuse its logic from
   Ctrl+Shift+M" cannot work as stated: the keymap is pure in-editor JavaScript (~5 ms,
   unsaved buffers, one Ctrl+Z undo, mobile-capable, walk parking per
   `decisions:task-move-never-advances-the-walk`). Spawning `bob` from it would
   double-move or read stale disk bytes, add lock/sync latency to an instant gesture,
   and break undo and counted mixed moves (`3<Ctrl+Shift+M>`). And a command-private
   implementation would leave the other movers — `bob task move`, `-t`, capture move
   bullets and `> @dest` transfers, inbox routing, `bob task restore -d` — still
   producing stale parents. The rule belongs in the engines; the command composes the
   Rust engine.
2. **The plan covers only half the problem.** The task→note direction (move leaves
   `parent:` stale) is the stated ask; the
   [actual incident](#what-every-gesture-does-today) was note→task (a `parent:` edit
   silently reverted). Reference-side gestures — Ctrl+Shift+-, the Ref Card's Lives
   under row, a raw YAML edit — must become (or offer) real reparents.
3. **"Ref tasks" is the wrong unit.** Bryan reparents *references*; the task is how
   Bob stores where a v2 reference lives, and 63% of references have no live task. The
   command should work per reference across ownership states, not refuse everything
   that isn't an open v2 task
   ([scope resolution](#where-the-researchers-disagreed-and-the-resolutions)).

## Verified ground truth

The lead re-verified every load-bearing claim below directly; file references are to
bob-cli master `9645fe88` and the current bob-plugins checkout.

### The model

A modern (v2) reference is two coupled objects: a reading task
(`- [ ] #task #ref [[ref/<type>/<stem>|Title]] … ^ref-<slug>`) living in an area,
project, or inbox note, and a reference note `ref/<type>/<stem>.md` carrying
`parent: "[[<residence>]]"` in frontmatter plus a managed embed
`![[<residence>#^ref-<slug>]]` one blank line below the H1. **The task's residence is
the authority; frontmatter `parent:` is a projection.** `bob ref list`/`show` report
parent from residence (`src/native/ref_library/mod.rs:437-448`), and the sync engine
renders `parent` from residence while excluding it from the stored sync base and hash
(`src/native/highlights_ref/projection.rs` — `without_parent`,
`residence_parent_value`), so **a parent-only change never requires a PDF write**.

### What every gesture does today

Verified by two independent scratch-vault experiments, cdx §"Small executable check"
and cld §1.4, both on bob 0.7.0:

| Gesture | Moves task | Repoints embed | Updates `parent:` |
| --- | --- | --- | --- |
| Ctrl+Shift+M / inbox routing (pure JS, no subprocess — verified: no spawn in `250-task-move.js` / `655-plugin-inbox-route.js`) | yes | yes | **no** |
| `bob task move`, `-t`, capture move bullets, inbox-route (Rust) | yes | yes | **no** |
| Ctrl+Shift+- "Change parent" on a ref note (`682-plugin-parent-change.js`) | **no** | no | yes — then the next scan **silently reverts it** |
| Ref Card `=` "Lives under" row | read-only; Enter jumps to the task (`route: "reading_task"`, `src/native/props/contract/settings.rs:66`) | | |
| Bob Mac Capture Refs panel | no parent action at all | | |
| `bob ref scan` (Mac, scheduled; up to ~6 h later) | no | heals | yes, from residence |

So both directions are broken: moving the task leaves `parent:` stale until a scan
(`parent_mismatch` — "the next scan sets it", `ref_library/mod.rs:448`), and editing
`parent:` is silently undone. The second failure is not hypothetical: on 2026-12-06
Bryan changed `ref/chat/sase_blog_zettel_anchor_fold_triage.md` from `[[bob]]` to
`[[sase_blog]]` through the YAML excursion (vault commit `f4c1096f9`, 20:22) and the
next Mac scan reverted it five minutes later (`67dbc0015`, 20:27) with no notice —
filed as `^fix-weird-state` in bob.md alongside this feature's `^better-ref-reparent`
(cld §1.3).

### Library composition

The lead re-ran `bob ref list -A -R all -f json` on 2026-12-07 (1,466 references;
matches cld's table exactly):

| Ownership state | Refs | Share |
| --- | ---: | ---: |
| v2 reading task, open, in a live note | 35 | 2% |
| v2 task closed but still in a live note, plus v1 closed in-note trackers | 365 | 25% |
| v2 task archived under `done/` | 464 | 32% |
| No task at all (legacy/zorg — frontmatter is the truth) | 602 | 41% |

Only ~2–6% of the library has a live v2 reading task. A command that only moves open
tasks refuses nearly everything — this drives the
[scope recommendation](#where-the-researchers-disagreed-and-the-resolutions).

### Demand shape

From cld's analysis of vault git history since 2026-06-01: 94 `parent:` changes across
71 ref notes; 77 were agent reports under `ref/chat/`; 43 moved within one name family,
usually narrowing to a more specific sub-project (`sase` → `sase_blog`). The dominant
gesture is "file this recently created reference under the right sub-project," which
shapes picker ranking and argues for a batch form (33 task-move commits on 2026-10-19
alone were bulk reorganization).

### Existing precedents the design leans on

Verified: `bob ref rename <REF> <NAME>` (live by default, `-d` previews, Library help
group — `reparent` slots alphabetically between `rename` and `show`);
`bob task move -t <NOTE> <TASK>...` stamps freshness while the two-note form does not
(`docs/task-move.md:54-60,124-126`); only `[?]` tasks may enter a blocked `^prj`
(`docs/task-move.md:104`); the overwrite refusal already hints "move the reading task
with bob task move" (`src/native/highlights_ref/overwrite.rs:391`) — awkward advice
that becomes `bob ref reparent`; and the cross-language golden-vector pattern
(`tests/fixtures/dependent_moves/vectors.json`, checked byte-for-byte by
`bob-plugins/scripts/test-dependent-moves-vectors.cjs`) already keeps the Rust and JS
movers equal, with `planParentFrontmatterEdit`
(`bob-navigation-hotkeys/src/211-parent-frontmatter-plan.js:275`) providing
byte-preserving `parent:` edits on the JS side.

## The consolidated architecture

**Invariant** (candidate decision record): *A reference lives where its reading task
lives. For every v2 reference, the reading task's residence, the managed embed's
target, and frontmatter `parent:` agree after every Bob write; every writer that moves
a reading task updates all three in one write batch. Frontmatter-owned references (v1
closed trackers and legacy notes) keep `parent:` as their truth. The scan remains a
backstop that now reports what it repairs.*

**Reader question:** which gesture routes through which engine, and where does the new
logic live?

**Caption:** Task-side gestures keep their engines; reference-side gestures converge on
`bob ref reparent`; both engines apply one shared residence rule so the task, embed,
and `parent:` change in one write batch, and the scan is left repairing hand edits —
loudly. (Figure carried over from the cld report; re-rendered and re-verified by the
lead with `@mermaid-js/mermaid-cli` 12.0.0 under the research-PDF configuration:
704.7 × 746 px, fit 92.6%.)

![Reference reparent routing](ref_reparent_shared_residence_rule__final/fig-residence-routing.svg)

```mermaid
---
title: "Which path changes where a reference lives?"
accTitle: "Reference reparent routing"
accDescr: "Ctrl+Shift+M uses the JavaScript move engine; bob task move, capture, and the proposed bob ref reparent use the Rust task-move engine; both engines apply one shared residence rule so the reading task, managed embed, and frontmatter parent change in one write batch; the scan only repairs hand edits."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TB
  T1["`**Ctrl+Shift+M**<br/>on the reading task`"]
  T2["`**bob task move**<br/>capture, inbox route`"]
  R1["`**Reference-side gestures**<br/>Ctrl+Shift+-, Ref Card, Bob Refs`"]
  JS["`**Nav plugin engine**<br/>JavaScript, no commit`"]
  REP["`**bob ref reparent**<br/>resolves reference and era`"]
  RS["`**Rust task-move engine**<br/>guarded writes, one commit`"]
  RULE["`**Shared residence rule**<br/>golden vectors keep twins equal`"]
  OUT["`**One write batch**<br/>task, embed, and parent: agree`"]
  SCAN["`**bob ref scan**<br/>backstop for hand edits`"]
  T1 --> JS
  T2 --> RS
  R1 -.->|"proposed"| REP
  REP -.->|"proposed"| RS
  JS -.->|"proposed twin"| RULE
  RS -.->|"proposed"| RULE
  RULE ==> OUT
  SCAN -->|"repairs, now loudly"| OUT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class T1,T2,R1,SCAN muted
  class JS,RS focus
  class REP focus
  class REP proposed
  class RULE outcome
  class RULE proposed
  class OUT outcome
```

### The shared residence rule in both engines

A pure function — conceptually
`ref_residence::follow(ref_note_text, moved_block, new_residence)` — implemented once
in Rust and once as a small JS twin, held byte-equal by shared golden vectors
(`tests/fixtures/ref_residence/vectors.json`, consumed by bob-cli tests and checked in
bob-plugins exactly like the dependent-moves fixtures).

- **Trigger:** a moved block is a v2 reading task — its line carries the exact `#ref`
  token and a `^ref-…` block ID and links a `ref/` note — and that note's managed
  embed confirms the relationship. On disagreement or multiple open claimants, make
  **no** frontmatter edit, emit a warning, and leave the scan's healing to cover it.
  A loose `[[ref/…]]` link in an ordinary task, or a `^h-…` follow-up link, is not a
  reading task (cdx).
- **Effect**, merged into the same write batch the engines already produce for the
  embed repair: set `parent:` to the new residence route as a scalar wikilink via the
  byte-preserving span edit (`residence_parent_value` on the Rust side,
  `planParentFrontmatterEdit` on the JS side; never re-serialize the YAML, never touch
  `highlights_marker_base`/`hash`, status, or any other key), and heal the managed
  embed slot if link repair left it missing or stale.
- **Where:** Rust — after link repair in `src/native/task_move/plan.rs`, which covers
  `bob task move`, `-t`, capture move bullets and transfers, inbox routing,
  `bob task restore -d`, and the new command. JS — inside `planTaskMoveAcrossFiles`
  (`250-task-move.js`), which covers Ctrl+Shift+M, counted moves, and plugin inbox
  routing, in the same undoable editor transaction (one Ctrl+Z restores task, embed,
  and parent).
- **Reporting:** `bob task move` JSON gains an additive `ref_parents[]`
  (`{note, from, to}`); the Ctrl+Shift+M toast gains
  "📖 *Title* now lives under **sase_blog**".
- **Never:** PDF bytes, `scan.lock`, file moves, annotation identities, sync hashes,
  other frontmatter keys, or body text outside the managed slot. The PDF marker's
  `parent` stays a birth hint refreshed by the Mac's scheduled `scan -w`
  (`decisions:open-pdf-writes-are-coordinated`, and v2 already excludes parent from
  the sync snapshot).

[The parent-projection flowchart](#figure-safe-parent-projection) shows the checks the
residence rule makes before a task move touches `parent:` — reading-task markers, a
confirming embed, an index-recognized residence — and where it skips or warns instead.

<div id="figure-safe-parent-projection">

```mermaid
---
title: "Proposed: when may a task move update parent?"
accTitle: "Reference-parent projection safety checks"
accDescr: "Only reading-task markers, a confirming managed embed without competing open claimants, and an indexed residence permit parent projection. Either evidence disagreement or an unrecognized residence warns without editing parent."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  MARKERS{{"`**Reading-task markers present?**<br/>#ref · ^ref-… · ref/ link`"}}
  CONFIRM{{"`**Embed confirms; no open rivals?**`"}}
  INDEX{{"`**Residence recognized by index?**`"}}
  SKIP["`**No reference-parent update**<br/>Ordinary or follow-up task`"]
  WARN["`**Warn; leave parent unchanged**<br/>Scan remains backstop`"]
  APPLY["`**Project parent**<br/>Heal managed embed if needed`"]
  MARKERS -.->|"No"| SKIP
  MARKERS -.->|"Yes"| CONFIRM
  CONFIRM -.->|"No"| WARN
  CONFIRM -.->|"Yes"| INDEX
  INDEX -.->|"No"| WARN
  INDEX -.->|"Yes"| APPLY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class MARKERS,CONFIRM,INDEX,WARN decision
  class SKIP muted
  class APPLY outcome
  class MARKERS,CONFIRM,INDEX,WARN,SKIP,APPLY proposed
```

_Only confirmed reading tasks at indexed residences project parent; either conflicting evidence or an unrecognized residence warns without a frontmatter edit._

</div>

Rejected on strong grounds: cdx's alternative of a read-only bob planning subprocess
that hands reference patches to the editor writer. It is the only point where one
report diverged; it buys single-implementation purity at the cost of a versioned
planning protocol, snapshot/overlay plumbing for every open buffer, and a new
latency/failure surface on an instant gesture — cdx itself names it "the principal
technical risk." The twin is ~a dozen lines against an existing helper, and the vector
fixture plus the scan backstop bound the drift risk.

### The bob ref reparent library verb

`bob ref reparent` is a thin facade: resolve the reference (same locator as
`show`/`rename`: path, stem, id, URL, arXiv ID, DOI, exact title — ambiguity refuses
with candidates, never a fuzzy mutation), resolve the parent through
`parent_notes::resolve_parent` (the one resolver behind `bob ref create -P` /
`ref list -P`: root areas, open non-terminal projects, inboxes, `project_name_aliases`;
never fuzzy when mutating), classify the reference's ownership state, and dispatch:

| State (share from [library composition](#library-composition)) | Action |
| --- | --- |
| v2 task in a live note, open **or closed** (6%) | Move the block through the Rust task-move engine (closed allowed for this caller, as `restore` already does); the residence rule updates embed + `parent:`. Task-move destination rules apply unchanged, including the blocked-`^prj` refusal. |
| No v2 task — v1 closed tracker, legacy, zorg (63%) | Single-file guarded byte-preserving `parent:` write via the props writer. For v1, `parent` is still a synced marker field: report `marker: follows_on_scan` (next Mac `scan -w` refreshes the PDF hint). |
| v2 task archived under `done/` (32%) | **Phase 3 archive transplant** (see [Phasing](#phasing)): move the closed block into `done/<dest>_done.md` under its close month via `collect_done` pairing, heal links, project parent. Until then: refuse with a clear "archived; restore first or wait for the archive-transplant release" error. |
| Open v1 in-note tracker (0 today) | Refuse `open_v1_tracker`, hint `bob ref migrate-tasks`. |
| Multiple open claimants | Refuse `multiple_open_ref_tasks`, list claimants. |
| Already under `<PARENT>` | Outcome `unchanged`; if `parent:` or embed is stale, repair only and report `repaired` (idempotent, exit 0 — this is the named replacement for "the next scan sets it"). |

**Shape** (follows `rename` and `cli_rules.md`: live by default, alphabetical options,
every public long option has a short alias, colored human output, `NO_COLOR` honored,
Library help group between `rename` and `show`):

```text
bob ref reparent <REF> <PARENT>              # single
bob ref reparent -P <PARENT> <REF>...        # batch: one plan, one commit
  -b/--bob-dir, -d/--dry-run, -f/--format human|json, -F/--follow-ups,
  -o/--offline, -P/--parent, -r/--ref-dir
```

Two positionals for the common case (mirrors `rename <REF> <NAME>`); `-P` batches many
refs into one plan and one scoped commit for triage days. Rereads: `<REF>` selects one
note; family members elsewhere are mentioned in the report, never moved implicitly.

**Behavior details** (resolved from the swarm's disagreements — see
[the resolutions](#where-the-researchers-disagreed-and-the-resolutions)): stamps
`[fresh::]` like `-t`/Ctrl+Shift+M; leaves co-resident open annotation follow-ups
behind by default and lists them (`-F` escorts unqualified co-resident ones in the
same plan; follow-ups elsewhere are never touched); preserves the `^ref-…` block ID
and the reference `id`, title, `source_url`, paths, annotations, and reread lineage
(`decisions:reference-renames-keep-identity` as amended by
`decisions:reference-ids-follow-file-stems`); destination block-ID collisions refuse
rather than suffix (capture's rule — a renamed `^ref-…` would be a new identity rule
for references; if the Rust mover ever does suffix, the final ID must propagate to the
embed and every repaired identity).

**Transaction:** the `task_command_shell` pattern `task move`/`rename` already use —
bounded `bob_sync.lock` (never `scan.lock`; `bob_sync.lock → scan.lock` ordering per
`decisions:references-are-ingested-at-birth` already serializes against live scans),
pre-sync, plan from the synced snapshot, destination-first/source-last guarded writes
with recovery directory, one scoped commit `bob ref reparent <stem> -> <parent>`,
post-sync; `-o` skips both syncs (~150 ms local commit — what the Mac card uses);
`-d` plans without locking, writing, or syncing.

**JSON** (`schema_version: 1`, `command: "ref reparent"`, additive — no `!`): per
reference `outcome` (`moved` | `repaired` | `unchanged` | `frontmatter_updated`),
`ownership`, `from`/`to` `{route, kind, label, matched}`, `task {from, to, block_id}`,
`note {path, parent_before/after, embed_before/after}`, `follow_ups {moved, stayed}`,
`marker`, `repaired_files[]`, `relocated[]`, `needs_reconcile`, and an `undo` argv
(the reverse invocation, so clients can offer one-key "Move back" — labeled as move
back, not exact undo). Top level: `commit`, `sync`, `warnings`, `error`. Error codes:
`unknown_reference`, `ambiguous_reference`, `unknown_parent` (near misses),
`ambiguous_parent`, `terminal_project`, `not_a_parent`, `open_v1_tracker`,
`multiple_open_ref_tasks`, `archived_task` (until Phase 3), `block_id_collision`,
`blocked_destination`, `archive_binding_conflict` (Phase 3), `vault_mismatch`. Usage
errors exit 2; operational errors exit 1.

**Human output** (cld's shape, one screen, verifiable):

```text
↪ SASE blog zettel: consolidated anchor/fold triage critique
  lives under   bob  →  sase_blog   (project · sase_blog.md)
  📖 task       bob.md:111  →  sase_blog.md:57   ^ref-sase-blog-zettel-anchor-fold-triage
  note          ref/chat/sase_blog_zettel_anchor_fold_triage.md   parent · embed
  links         3 repaired in sase.md, sase_blog.md, 2026/20261206.md
  follow-ups    none
✓ Committed 1a2b3c4  bob ref reparent sase_blog_zettel_anchor_fold_triage -> sase_blog
```

### Surfaces

| Surface | Change |
| --- | --- |
| **Ctrl+Shift+M on a reading task** | JS twin of the residence rule in the same guarded write; toast names the reference; walk parking unchanged. Picker rows may carry a quiet "📖 reference follows" subtitle when the cursor task is a reading task. |
| **Ctrl+Shift+- on a ref note** | Today's footgun becomes the real gesture: open the parent picker filtered to valid residences, commit through a new ledger-tools `refReparent(notePath, route)` running `bob ref reparent -f json` via the existing `bobSpawnJson` helper (precedent: `taskMerge`). Frontmatter-owned notes take the same one path. |
| **Ctrl+Shift+M on the managed embed line** | Currently refused ("must start on a real #task checkbox"); resolve the embedded reading task and open the same picker, keeping the cursor in the ref note afterwards. |
| **Ref Card `=` "Lives under"** | Becomes actionable behind a `props` capability (`props_ref_reparent_v1`): Enter opens the home picker (reusing the Area/Project Lives-under stage with hue pips, current-parent badge, and a live dry-run consequence line); old plugins keep today's jump-to-task route — no breaking stage change on the wire. Also fix the row's value to show the **residence**, not the frontmatter echo (cld §1.4 found `bob props show` displaying a parent the reference does not have). |
| **YAML excursion / raw `parent:` edit** | Offered, never silently reverted: when an excursion closes with a changed `parent:` on a task-owned ref note, offer "Move the reading task to **X**? ⏎ move · Esc put back" — the offer pattern of `decisions:unblocked-tasks-are-offered`. The scan stays the backstop for anything that slips through and now **reports each revert** with the exact `bob ref reparent` command that would have honored the edit (plus Mac notification on scheduled runs). |
| **Command Mode (`:`)** | Catalog row `ref-reparent` beside `ref-rename`: `Policy::PreviewFirst` (preview `--dry-run`), `effect: syncs`, invalidates `references` + `tasks`, ~120 s budget; add it to `FOR THIS NOTE` on ref notes. `task move` stays excluded from the catalog. |
| **Bob Mac Capture, Refs panel** | ⌘K action **Change Parent…** between Rename and Link to Today, opening a card modeled on the Rename card: current parent as kicker, filterable destinations from cached `bob capture-targets` ranked by `CaptureRefFileUnder` (sub-projects of the current parent first, then siblings, then last-used — the shape of the real demand), debounced dry-run consequence strip, Return runs `bob ref reparent … -o -f json` in its own mutation lane, snapshot refresh + re-select, banner "Now lives under sase_blog · ⌘Z undo" from the JSON `undo` argv. Thin client throughout (`decisions:mac-capture-is-a-thin-client`); the command is listed as optional in `docs/protocol.md` with an older-bob fallback that hides the card. No per-keystroke subprocess. |
| **Diagnostics and hints** | `parent_mismatch` detail teaches both directions (`bob ref reparent <stem> <residence>` repairs; `… <frontmatter parent>` moves the task); the `overwrite.rs:391` hint and `bob ref doctor` point at the new verb; the props "Lives under" role string names it. |
| **Picker ranking everywhere** | Current parent pinned/disabled with a "current" badge; sub-projects of the current parent ranked first (43 of 94 historical changes were within-family narrowing). `bob capture-targets` gains an additive per-target `parent` field to support this. |
| **Vocabulary** (one voice everywhere) | Rows/fields: **Lives under**. Action labels: **Change parent…**. CLI: `reparent`. Reports: "now lives under X." |
| **No new capture grammar** | Existing `> @dest` transfers and move bullets inherit the rule through the Rust engine. |
| **Reading Board** | Stays read-only in V1; it already renders residence. Context-menu reparent is later polish. |

### Docs, memory, agents

- Docs (`just docs-gen` + `just docs-check`): `docs/ref.md` (choose-a-command row + a
  `reparent` section), `docs/highlights-ref-sync.md` (projection now written by every
  mover; scan is the backstop), `docs/task-move.md` (residence rule, `ref_parents[]`),
  `docs/props.md` (capability route), plugin Ref Card/hotkey docs, Mac `docs/refs.md`
  + `docs/protocol.md`.
- Memory (via `/sase_memory_write` at implementation time, not during research): a new
  decision record for the [invariant](#the-consolidated-architecture) (grk's framing:
  "reference parent is projected eagerly from reading-task residence"), and a glossary
  touch-up on *Reference Note* naming the write-time rule.
- Agents: 77 of 94 historical parent changes were agent-filed reports; the `bob_ref`
  skill and `docs/ref.md` should name `bob ref reparent` as the fix and teach "pick
  the most specific open project at `bob ref create -P`" (better birth parents are a
  separate follow-up).
- Close `^fix-weird-state` against the scan-reporting + excursion-offer work;
  `^better-ref-reparent` is this feature.

## Where the researchers disagreed and the resolutions

| Question | Positions | Resolution (recommended default) |
| --- | --- | --- |
| **V1 ownership scope** | Open-v2-only (cdx, grk, mus) vs every state (cld, gem) | **Middle:** V1 = open + closed-live v2 (6%) **and** frontmatter-owned (63%; a trivial guarded single-file write that also unifies the gesture for legacy notes). Archive transplant (32%) is its own later phase. Open-only would refuse ~94% of the library; full-everything front-loads the hardest 32%. |
| **Ctrl+Shift+M mechanism** | JS twin + golden vectors (cld, grk, mus, gem) vs a bob planning-subprocess protocol (cdx) | **Twin.** Four-to-one, existing `planParentFrontmatterEdit` helper, existing vector-fixture pattern, no new protocol or latency on a 5 ms gesture; cdx itself rates its alternative the principal risk. |
| **Freshness on reparent** | Stamp like `-t`/Ctrl+Shift+M (grk, gem) vs preserve like the two-note CLI move (cdx, mus) | **Stamp.** `bob ref reparent` is the interactive library refile — the analogue of `-t` and the keymap, both of which stamp; the dominant use (triaging a fresh agent report) treats the refile as a deliberate touch. The two-note `bob task move` keeps its no-stamp behavior. |
| **Follow-up escort** | Stay by default + opt-in `-F` (cdx, cld, mus, gem) vs escort by default (grk) | **Stay + `-F`**, always reported. Fewer than ten open follow-ups exist today; silent relocation of independent work violates least surprise. |
| **Blocked destination** | Task-move parity — only `[?]` enters (cdx, cld, grk, mus) vs auto-demote Ready `[ ]` to `[?] #prj_is_blocked` with a warning (gem) | **Parity in V1.** Changing blocking semantics inside this feature touches `decisions:projects-block-from-prj-line`; gem's demote is a reasonable follow-up if Mac-side triage into future projects proves common (open question 4). |
| **Argument shape** | `<REF> <PARENT>` (cdx); `<REF>... <PARENT>` (cld); `-P` flag, heal when omitted (grk); `-t` batch (mus); dual positional/`-P` (gem) | **gem's dual shape:** `<REF> <PARENT>` single, `-P <PARENT> <REF>...` batch. Trailing-variadic is fragile; `-P` matches `ref create -P`/`list -P`. The heal verb is same-parent repair (not an omitted argument), and diagnostics print the exact repair command with the residence filled in. |
| **Collision policy** | Refuse (cld, grk-Obsidian, gem) vs allow CLI suffix with propagation (cdx) | **Refuse on every surface in V1** — `^ref-…` stability is an identity rule; a deliberate harmonization with task-move's suffixing can come later and must be explicit. |
| **Mac affordance** | ⌘K menu only (grk) vs ⌘P card (cld) vs ⌘⇧M card (gem) | **⌘K "Change Parent…" + card in V1**; add a chord only if the Refs key router has a free, conflict-checked slot (⌘⇧M, mirroring Rename's ⌘⇧R, is the candidate; plain ⌘M is taken by meeting notes). |

## Phasing

Each slice is independently useful.

1. **bob-cli: residence rule + reporting.** `ref_residence::follow` composed into the
   Rust task-move planner; `ref_parents[]`; golden-vector fixture; loud scan reverts;
   updated `parent_mismatch`/overwrite/doctor hints. *Acceptance:* after
   `bob task move` of a reading task, `bob ref list` shows no `parent_mismatch` and
   `bob ref scan --dry-run` plans no change for that PDF.
2. **bob-cli: `bob ref reparent`** for live v2 (open or closed) and frontmatter-owned
   references: single + `-P` batch, `-d`/`-f`/`-o`/`-F`, same-parent repair, `undo`
   argv, catalog row + capability, completion, docs. *Acceptance:* the
   [incident](#what-every-gesture-does-today) reference moves to `sase_blog` in one
   commit; a second run reports `unchanged`; the reverse invocation restores it.
3. **bob-cli: archive transplant** (`done/<src>_done.md` → `done/<dest>_done.md` via
   `collect_done` pairing, month headings, binding-conflict refusal) — unlocks the
   32%.
4. **bob-plugins:** JS twin under the vectors test; Ctrl+Shift+- and embed-line routes
   through `refReparent`; actionable capability-gated Lives under (showing residence);
   YAML-excursion offer; picker ranking; `bob plugins sync`.
5. **bob-mac-capture:** the Change Parent card, mutation lane, undo banner, protocol
   doc entry; watch the exact-SHA macOS CI run (`/sase_monitor` or
   `scripts/dev/macos-ci-check`).

All changes are additive (`feat`, no `!`) unless a client hard-codes the props
`reading_task` route — the capability gate avoids that. No `Cargo.toml`/`CHANGELOG.md`
edits; the daily train ships it (`decisions:bob-cli-releases-ride-a-daily-train`).
Companion repos trail master, so land bob-cli slices first.

**Until it ships**, the safe manual reparent is: cursor on the 📖 reading task,
Ctrl+Shift+M to the new parent, then wait for (or trigger) a scan to refresh
`parent:`. Never edit a ref note's `parent:` by hand — the next scan reverts it
silently.

## Risks

- **Twin drift (Rust vs JS).** Bounded by the shared vector fixture tested in both
  repos, plus the scan backstop; an old plugin build degrades to today's behavior
  (stale `parent:`, healed later) — never to a wrong move. This is also the decisive
  argument against ever making the scan *move tasks* to match an edited `parent:`: a
  move from a device running an older plugin would be indistinguishable from a hand
  edit and would get reverted (cld's alternative B).
- **Residence recognition for odd destinations.** The library `-P` set
  (`resolve_parent`) and task-move's destination set differ; the ref-task index gives
  a live residence only to root notes (cdx). `ref reparent` offers only the
  `resolve_parent` set; the task-move hook writes `parent:` only when the index
  recognizes the new residence, else warns and leaves it to the scan. Refuse nested
  destinations clearly rather than producing a residence the library cannot see.
- **Partial apply.** Destination-first ordering, preimage-checked guarded writes,
  recovery directory, and honest `applied`/`committed`-vs-sync-failure reporting so a
  client refreshes instead of inviting a duplicate move (cdx §"Treat persistence
  honestly").
- **Read-time attribution moves with the reference.** Root-parent stats and
  `ref list -P` re-attribute past reading to the new parent — usually the point of a
  reorganization, same as any task move; document it. Type-inheritance changes may
  relocate a live Task Link (task-move D8); the composed engine already handles it
  and the report surfaces `relocated[]`.
- **v1 marker lag.** A frontmatter-owned v1 reparent leaves the PDF marker's parent
  hint stale until the next Mac `scan -w`; report `marker: follows_on_scan`.

[The commit-then-sync sequence](#figure-committed-before-sync) traces how an online
reparent commits before post-sync runs, which is why a sync failure is reported beside
the commit and the client refreshes.

<div id="figure-committed-before-sync">

```mermaid
---
title: "Proposed: a reparent can commit before sync fails"
accTitle: "Committed reparent with failed post-sync"
accDescr: "The online command pre-syncs, plans guarded writes, applies and commits the move, then post-syncs. A post-sync failure is reported separately from the successful commit so the client refreshes instead of duplicating the move."
config:
  sequence:
    actorMargin: 20
    width: 110
    diagramMarginX: 8
    messageMargin: 24
---
sequenceDiagram
  autonumber
  participant C as Client
  participant B as bob ref reparent
  participant V as Local vault
  participant S as Vault sync
  C->>B: Reparent reference
  B->>S: Pre-sync
  S-->>B: Synced snapshot
  B->>B: Plan from synced snapshot
  B->>V: Guarded writes:<br/>destination first, source last
  B->>V: One scoped commit
  B->>S: Post-sync
  S-->>B: Sync fails
  B-->>C: Report committed move<br/>and sync failure
  Note over C,B: Refresh client snapshot<br/>rather than repeating the move
```

_Online post-sync can fail after reparent commits; report both states so the client refreshes instead of duplicating the move._

</div>

## Open questions and recommended defaults

1. **Include the batch form (`-P <PARENT> <REF>...`) in V1?** Default: **yes** — bulk
   triage is the documented real-world pattern; it is one clap shape plus a loop over
   the same plan.
2. **Stamp freshness on `bob ref reparent`?** Default: **yes** (see
   [the resolutions](#where-the-researchers-disagreed-and-the-resolutions)); the
   two-note `bob task move` keeps not stamping.
3. **Archive transplant in this epic or a follow-up?** Default: **in this epic as
   phase 3**, droppable to a follow-up task bead if effort balloons — phases 1–2 are
   already a complete, shippable feature.
4. **Allow Ready `[ ]` into a blocked project by auto-demoting to `[?]` (gem)?**
   Default: **no** — keep task-move parity; file as a follow-up if the refusal
   actually bites during Mac triage.
5. **Mac chord?** Default: **menu-only V1**; add ⌘⇧M only if the Refs key router
   confirms it free.
6. **Mac commit mode?** Default: **`-o` offline commit** (~150 ms) with background
   sync pushing, matching the thin-client latency culture; full sync stays available.
7. **Should the task-move hook be flag-gated (`--no-reparent`)?** Default: **always
   on, reported** — the scan would make the same change later anyway; a flag adds a
   knob with no story.
8. **Ctrl+Shift+M picker subtitle ("📖 reference follows")?** Default: **yes** —
   one-line, teaches the new coupling at the moment it fires.
9. **Rename the existing `change-parent-note` command label?** Default: **no** — keep
   "Change parent…" as the action label everywhere ([vocabulary table](#surfaces)).

## Sources

Consolidated report, 2026-12-07. Lead researcher merging five independent reports —
`__cdx`, `__cld`, `__grk`, `__mus`, `__gem` in this directory — plus the lead's own
verification pass against bob-cli master (`9645fe88`), bob-plugins, the live vault, and
the governing decision records. Written for the planning agent.

- Sibling reports in this directory: `__cdx` (operation invariants, persistence
  honesty, nested-destination gap), `__cld` (incident forensics, library/demand data,
  archive transplant, scan reporting, vocabulary), `__grk` (eager-projection framing,
  capability gating, catalog row, heal verb), `__mus` (CLI-rules fit, single-commit
  argument, reread/type-inheritance edges), `__gem` (state matrix, byte-preservation
  spec, Ctrl+Shift+- P0, Mac card detail).
- Lead verification: bob-cli `9645fe88` (`ref_library/mod.rs:437-448`,
  `highlights_ref/projection.rs`, `highlights_ref/overwrite.rs:391`,
  `props/contract/settings.rs:66`, `props/contract/read.rs:354-368`,
  `docs/task-move.md:54-126`, `bob ref --help`); bob-plugins
  (`250-task-move.js`/`655-plugin-inbox-route.js` spawn-free,
  `211-parent-frontmatter-plan.js:275`, `208-parent-note-picker-model.js`,
  `682-plugin-parent-change.js` present); live vault `bob ref list -A -R all -f json`
  (1,466 refs; distribution in [Library composition](#library-composition)).
- Memory read (audited): `roster:decisions`; `cli_rules.md`;
  `decisions:reference-renames-keep-identity`,
  `decisions:reference-ids-follow-file-stems`,
  `decisions:task-move-never-advances-the-walk`,
  `decisions:references-are-ingested-at-birth`,
  `decisions:unblocked-tasks-are-offered`. Also governing (read by researchers, roster
  by lead): `decisions:mac-capture-is-a-thin-client`,
  `decisions:projects-block-from-prj-line`, `decisions:task-lanes-are-sticky`,
  `decisions:open-pdf-writes-are-coordinated`,
  `decisions:bob-cli-releases-ride-a-daily-train`,
  `decisions:recurring-occurrences-walk-when-due`.
