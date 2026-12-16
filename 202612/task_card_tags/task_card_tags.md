# Tags on the Task Card: the `%o` catalog gets its existing-task surface

> **Research query:** How should the `^tag-task-card-opt` task in `~/bob/bob.md` be designed and implemented so the feature is intuitive, reliable, and beautiful? Critique the plan: is it a good idea, would a different approach be better, and which requirement adjustments are justified (clearly called out)? End with a recommended solution.

![Infographic of the proposed Tags stage on the Task Card: g opens it, accelerator keys toggle #agent_research and #hide, a line preview shows the result, and one Enter applies both changes; group swaps, project-sync locks, and a pre-save line check keep edits safe](task_card_tags_infographic.png)

## Bottom line

**Verdict: BUILD.** All four researchers independently reached the same verdict, and the lead confirms
it. Two accepted decisions anticipate exactly this feature in their "Reopens when"
clauses: `decisions:capture-percent-o-tags-tasks` reopens when "a second consumer of
the tag vocabulary appears", and `decisions:task-tags-expand-unique-matches` reopens
when Bryan wants "tags on existing tasks". The Task Card is that second consumer. The
`%o` family's own final report listed this as follow-up #4.

The product gap is real: the closed catalog guarantees correct spelling, placement,
and group exclusivity exactly once — at capture time. Every later tag is a hand edit,
and the vault shows the drift that produces (`#offclock` survivors, an `#agent`
hand-typed between fields). The headline forward-looking use is delegating an
*existing* task to a SASE agent from the morning walk (`]s`, card, tag, done), plus
"stop showing me this" (`#hide`) as a first-class walk answer.

**Ship:** a **Tags** row on the Task Card opening a staged toggle picker of the `%o`
catalog; the catalog read from a new read-only `bob tags` command; the write made as
one guarded editor transaction through a JS twin of a new bob-cli line contract,
pinned byte-for-byte by shared vectors. [Details](#the-consolidated-design),
[conflicts resolved](#resolving-the-conflicts-between-reports), and [adjustments](#requirement-adjustments) below.

## Requirement adjustments

Called out: changes to the raw two-sentence task, each argued below or in the cited
reports (see [the consolidated design](#the-consolidated-design) and
[the conflict resolutions](#resolving-the-conflicts-between-reports)):

| # | Adjustment | Kind |
| --- | --- | --- |
| R1 | Key is **`g`** (alternative: `o`; rejected: `T`). Row label `Tags`, placed directly after Type (`… lane, theme, tags, cancel`), shortcut badge shown like Type's. | CHANGED (task offered `g` or `T`) |
| R2 | "Add/remove one or more" = **staged draft, one Enter commit**, one undo, one notice. | CLARIFIED |
| R3 | Catalog from a new read-only **`bob tags`** (bare = flag-only `list`; `-f json\|text`), cached and persisted as `api.taskTags` in bob-ledger-tools. The plugin never parses `capture.tags`. | ADDED |
| R4 | **Writer-owned refusals**: `#hide` disabled on `^prj` ("bob projects sync owns #hide on ^prj") and disabled-for-add on ordinary tasks in dated projects (removal allowed — it is what sync would do). Closed tasks skipped like Snooze. Agent-group adds refused for signed agent callers (existing guard). | ADDED |
| R5 | **Groups are radio-like**; replace, never refuse, never write both; deprecated clock spellings (`#offclock`, `#off-clock`, `#untracked`) count as Off members — removing/swapping Off takes them too, adding Off writes canonical `#off`, and a read never rewrites them. | ADDED |
| R6 | **Closed vocabulary on the card too**: only catalog tags editable; bob-owned invisible; foreign tags read-only strip; no tag creation. A catalog tag already on the line always gets a removable row even when unlisted (you must be able to remove what you can see). Omitted reserved names get no typed-name backdoor in v1 — if Bryan delisted a tag, the card does not offer it (overrules cdx's "Reserved · outside menu" affordance; call it back if real need appears). | CLARIFIED + ADDED |
| R7 | **Line contract in bob-cli** (`task_line_tags.rs`: read/place/remove with spans, protected ranges, group readers) with vectors at `tests/fixtures/task_line_tags/vectors.json`, including a capture-parity class; **JS twin** in nav with byte-copied vectors and a parity script. | ADDED |
| R8 | **Walk/freshness**: resolving-commit rule only; never stamp freshness; no lane/status/log changes. | ADDED |
| R9 | **Batches** per the card's counted idiom with tri-state rows, skip lists, and the agent second-`↵`. | ADDED |
| R10 | Keep **`capture.tags`**; update its comment; point capture's `existing_task_error` copy at the card ("— on the Task Card, `g` edits tags"), coordinating with the Mac repo since it renders refusal copy verbatim. | CLARIFIED |
| R11 | **Decision record** (*Task Card tags toggle the `%o` catalog on existing tasks*) written at plan time via `/sase_memory_write`, linked from the two decisions whose reopen clauses fire. cld §6.4 has a ready draft. | ADDED |

## The consolidated design

### Card surface

- New **Tags** row after Type: label `Tags`, badge `g`, detail = current catalog tags
  as hue pills (violet agent family, green `#on`, muted otherwise), or `none · g to
  add`, or `mixed · N tasks`. Header gains a Tags line under the Type line using the
  existing `.bob-task-card-theme-pill` treatment; color is never the only signal.
- `g` or Enter-on-the-row opens the stage. `Ctrl+D` on the row clears every editable
  catalog tag in one undoable write (card idiom: Ctrl+D deletes the selected
  property); disabled rows' tags and non-catalog tags stay.
- No dedicated Obsidian command in v1 (matching Type); add later if asked.

### Stage

Reuses the Type stage's filtered-picker frame, row rhythm, hue pills, and focus
treatment. Catalog order, stable; never sorts checked rows to the top.

Row anatomy: accelerator badge (from `bob tags`, computed by the same function as
`capture-complete`) · state well (`☐`/`☑` ungrouped, `○`/`◉` grouped, `◐` mixed, `⊘`
disabled with reason; `#hide`'s well reuses the existing eye-off glyph) · hue-tinted
`#tag` pill · muted one-line description · right-hand annotation only when something
changes (`+ add`, `− remove`, `↔ replaces #agent`, `+ on 3 of 5`).

Clock rows show the **ghost state** when no explicit tag exists but the effective
clock is inherited (`◌ inherited · love`), so Bryan never adds a redundant `#off` and
can see why a task is already off-clock (resolver already exists in ledger-tools JS).

Footer, three quiet lines: **diff chips** (the full pending change, including rows
outside the current filter), a **consequence strip** (at most three clauses, Bob
vocabulary), and a **line preview** of the post-write bytes with inserted tokens
underlined and removed tokens struck — the single strongest reliability affordance in
any report (cld), because Bryan sees the exact line before Enter. Key hints adapt
(`↵ apply 2 changes` / `nothing to apply`).

Keys (merging cld's capture-mirroring with cdx's safety rules):

| Key | Effect |
| --- | --- |
| letters/digits/`_`/`-`/`/` | Type into the filter. A query equal to a row's accelerator **toggles that row**, clears the query, flashes the row; continuation keys of the just-toggled name are absorbed (capture's overtype), so typing `hide` in full toggles once. Otherwise filter with capture's ranking (accelerator → exact → prefix → segment → substring). A filter match **never** auto-toggles. |
| `Space` / click | Toggle the highlighted/clicked row in the draft (group swap when needed). Stay in the stage. |
| `↑`/`↓`, `Ctrl+P`/`N` | Move the highlight. Nothing is highlighted on open (capture's `initial_selection: none`), so a bare Enter on an untouched stage is harmless. |
| `↵` | Apply the staged draft and close. With nothing staged and an arrow-highlighted row: toggle it and apply (single-pick fast path). With nothing staged and no highlight: `nothing to apply`, no write. |
| `Ctrl+D` | Stage removal of every present editable catalog tag (commit on Enter). |
| disabled row's accelerator | Flash the row and its reason; a claimed letter never reaches another tag. |
| `Backspace` on empty query / Back | Return to the card, draft discarded. |
| `Esc` / `Ctrl+[` | Clear a non-empty query first, then close per the card's layering (`decisions:q-and-ctrl-bracket-mirror-esc`); `q` types in the filter. |

Fast paths on the seed catalog (after `Ctrl+Shift+P`): hide = `g h ↵`; research
agent = `g r ↵`; off-clock = `g o f ↵`; research agent **and** hide = `g r h ↵`.
Accelerators never commit by themselves: one explicit `↵` is the price that keeps
"one or more" possible and keeps an agent request from being two keystrokes.

Accessibility: `role=menuitemcheckbox`/`menuitemradio` with tri-state `aria-checked`
(or cdx's listbox pattern — let the implementing plan match whichever the Type stage
already uses), visible focus ring in both themes, no `::` in tooltips, reduced-motion
respected, net delta announced politely.

### Consequence copy

This is the "show effects before consent" layer. One short clause each, truthful tense,
never promising dispatch:

- `+ #hide` → `leaves walks, plan counts, and pull-in offers`; on a `]s` landing
  append `· walk moves on`; on Next/WIP `stays Next · skips its daily lane review`.
- `− #hide` → `back in walks and plan counts` (and note: existing readers can match
  `#hide/sub` case-insensitively — removal cannot promise a return to review; copy
  stays modest).
- `+ #agent*` (Ready/Next/WIP) → `🤖 shows in bob agents requests`; Blocked →
  `🤖 request waits · Blocked tasks are not dispatched`. Removal → `withdraws the
  agent request` (+ `· 🤖 keeps running` when a bound agent link exists — the link is
  never touched).
- Clock → `clock on → off for future sessions · closed rows keep theirs`; inherited
  cases name the source (`already off via love · the tag pins it`); Event Tasks →
  `your clock tag now wins over Google's`.
- Recurring → `carries to each next occurrence`.
- A configured description may supplement but never replace a safety message.

### Commit

One guarded editor transaction per gesture through the twin: preimage check on each
target's exact line (an identical-twin line is disambiguated by checking the whole
snapshot), stale lines refuse with the card's usual notice, open notes use the
editor, closed destinations use `Vault.process` with a synchronous preimage check and
exact line endings. One `Ctrl+Z` for single-note edits; cross-note batches undo per
editor (existing rule). Inbox targets pass through the existing route gate
(`runInboxRoutedCommit`); a saved edit is disclosed if a subsequent route fails.
Notice: `🏷 #agent_research added · #hide removed` with pills; batches name skips.
Commit-generation lock before any await; late replies after Back are dropped.
[The inbox-edit diagram](#figure-inbox-edit-outcomes) separates three interruptions — a
canceled route, a stale line, and a route failing after the save — and what each leaves
behind.

<div id="figure-inbox-edit-outcomes">

```mermaid
---
title: "What survives an interrupted inbox tag edit?"
accTitle: "What survives an interrupted inbox tag edit?"
accDescr: "In the proposal, canceling routing restores the draft, a stale line blocks the write, and a later routing failure leaves the saved edit in place."
config:
  flowchart:
    rankSpacing: 23
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  SAVED{{"`**Tag edit already saved?**`"}}
  WHY{{"`**What stopped the save?**`"}}
  CANCEL["`**Restore the draft**<br/>Leave the task unchanged`"]
  STALE["`**Refuse the write**<br/>Show stale line notice`"]
  KEPT["`**Keep the edit**<br/>Report that tags were saved`"]
  SAVED -.->|"No"| WHY
  SAVED -.->|"Yes, routing then failed"| KEPT
  WHY -.->|"Routing canceled"| CANCEL
  WHY -.->|"Task line changed"| STALE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class SAVED,WHY decision
  class STALE risk
  class CANCEL,KEPT focus
  class SAVED,WHY,STALE,CANCEL,KEPT proposed
```

_The proposed card restores the draft on cancellation and reports any saved tag edit if routing later fails._

</div>

### Mobile and no-bob

`api.taskTags` fetch is desktop-only (like `api.themes`); the last good catalog is
persisted in plugin data; with no snapshot at all the stage falls back to the five
reserved built-ins with a quiet `bob unavailable · showing built-in tags` footer. The
twin is pure JS, so writes work everywhere. (This is the concrete payoff of the
[architecture choice](#architecture) — cdx's desktop-first cost disappears.)
[The catalog-fallback diagram](#figure-catalog-fallback) traces the live-then-saved catalog
order, showing that an empty list is honored and the five built-ins appear only when
neither catalog is available.

<div id="figure-catalog-fallback">

```mermaid
---
title: "Which tags would the card offer to add?"
accTitle: "Which tags would the card offer to add?"
accDescr: "The proposed picker honors a valid empty catalog, including a saved one. Only a missing catalog with no saved snapshot triggers the five built-in tags."
config:
  flowchart:
    rankSpacing: 23
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  LIVE{{"`**Desktop catalog available?**`"}}
  CACHE{{"`**Saved catalog available?**`"}}
  LIST{{"`**Any listed tags?**`"}}
  BUILT["`**Five built-ins**<br/>Show fallback notice`"]
  EMPTY["`**No additions**<br/>Honor the empty list`"]
  OFFER["`**Offer listed tags**<br/>Keep catalog order`"]
  LIVE -.->|"Yes, use Bob’s result"| LIST
  LIVE -.->|"No, including mobile"| CACHE
  CACHE -.->|"Yes, use saved result"| LIST
  CACHE -.->|"No"| BUILT
  LIST -.->|"Yes"| OFFER
  LIST -.->|"No"| EMPTY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class LIVE,CACHE,LIST decision
  class BUILT focus
  class OFFER,EMPTY outcome
  class LIVE,CACHE,LIST,BUILT,OFFER,EMPTY proposed
```

_The proposed picker honors empty catalogs and offers five built-ins only when both live and saved catalogs are unavailable._

</div>

## What the swarm agrees on

Uncontested — every report, independently:

1. **Build it now**; the reopen clauses fire and the infrastructure (Type stage, hue
   pills, guarded editor transactions, cached bob JSON, twin-with-vectors) exists.
2. **Reject `T`.** On this card Shift+letter means the reverse relation (`b`/`⇧B`,
   `l`/`⇧L`), and `T` reads as "capital Type" since `t` is Type. Unanimous.
3. **Staged multi-toggle, one commit.** Toggles collect in a draft; Enter writes once.
   One write, one `Ctrl+Z`, one notice, at most one walk decision — matching every
   other card write. Live per-toggle writes (Linear-style) and one-shot per-tag keys
   were rejected by all four.
4. **The vocabulary comes from Bob, closed.** No free-form tags, no vault-scraped
   suggestions, no plugin-local re-parse of `capture.tags`. Only Bob's loader
   reproduces reserved/unlisted rules, type-name collisions, warnings, and exclusions
   (verified by cdx with disposable `BOB_CONFIG_FILE` fixtures: an empty `tags: []`
   list legitimately yields zero menu rows, so a client-side "empty means defaults"
   fallback would be wrong).
5. **Group tags behave like radio buttons.** Picking `#on` over `#off`, or
   `#agent_research` over `#agent`, stages a visible swap (`↔ replaces #agent`).
   Capture refuses conflicts because it cannot ask; an editor resolves them in place.
   Neither intermediate state ever reaches the note.
6. **Writer-owned `#hide` contexts must refuse.** `bob projects sync` owns `#hide` on
   `^prj` lines and strips it from ordinary tasks in dated projects; a naive toggle
   would silently undo itself on the next `bob tick`. This is the single most
   important reliability rule in the design.
7. **Only catalog tags are editable.** Bob-owned tags (`#task`, `#prj`,
   `#awaiting_reply`, …) are never rows; foreign/checklist tags (`#gtd`, `#browser`,
   `#person/…`) appear in a read-only "also on this line" strip so the card never
   looks like it deleted them.
8. **Keep `capture.tags` as the config key** (reword its comment to name both
   consumers); no chezmoi rename in this epic.
9. **No freshness stamp, no lane/status/ID changes, no log row** from a tag commit —
   same as Type.
10. **Capture existing-task tagging (`@route:id %o:`) stays out of this epic**; it is
    the Mac counterpart with its own decision record.

[The tag-text diagram](#figure-tag-text) sorts tag-like text into protected spans,
Bob-owned tags, foreign tags, and listed or unlisted catalog tags, showing which kinds get
a row.

<div id="figure-tag-text">

```mermaid
---
title: "How would the card treat text that looks like a tag?"
accTitle: "How would the card treat text that looks like a tag?"
accDescr: "In the proposal, link labels, code and fields protect tag lookalikes. Bob-owned tags have no row, foreign tags are read-only, and a catalog tag on the line can still be removed when unlisted, subject to writer rules."
config:
  flowchart:
    rankSpacing: 15
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  SPAN{{"`**Inside a link,**<br/>**code or field?**`"}}
  KEEP["`**Protected text**<br/>Leave intact`"]
  KIND{{"`**Which kind of tag?**`"}}
  OWN["`**No row**<br/>#task`"]
  FOREIGN["`**Read-only strip**<br/>#gtd`"]
  LIST{{"`**Listed by Bob?**`"}}
  TOGGLE["`**Toggle row**<br/>If allowed`"]
  REMOVE["`**Removal row**<br/>If allowed`"]
  SPAN -.->|"Yes"| KEEP
  SPAN -.->|"No"| KIND
  KIND -.->|"Bob-owned"| OWN
  KIND -.->|"Catalog tag"| LIST
  KIND -.->|"Foreign"| FOREIGN
  LIST -.->|"Yes"| TOGGLE
  LIST -.->|"No, but present"| REMOVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class SPAN,KIND,LIST decision
  class KEEP,OWN,FOREIGN muted
  class TOGGLE,REMOVE focus
  class SPAN,KIND,LIST,KEEP,OWN,FOREIGN,TOGGLE,REMOVE proposed
```

_The proposed card leaves protected text intact and lets users remove even unlisted catalog tags when writer rules allow._

</div>

## Lead verification

The lead re-checked every load-bearing disputed fact rather than averaging opinions; these are
the facts settled this turn:

| Fact | Result |
| --- | --- |
| Free card keys | `resolveTaskCardKey` action regex is `/^[0-9bflxtz]$/i`; `o`, `g`, and `#` are all unbound. `t` is Type. (`314-task-card-key-model.js:65`) |
| Tag placement bytes | `bob capture --dry-run -f json 'Probe tag placement %f %o:off'` returns `… [fresh:: 2026-12-16] [created_at:: …] #off [created::2026-12-16]`. Tags land **after** the leading `[fresh::]`/`[created_at::]` stamps and **before** `[created::]` and the block ID. cdx's probe was right; cld's worked example and mus's prose had `created_at` on the wrong side, and `docs/capture.md`'s "before the fresh stamp" sentence is a **doc bug** to fix in this epic. Contract vectors must be generated from capture's real output, never from the docs prose. |
| `#hide` sync ownership | Verified in `src/native/projects/model.rs`: `prj_hide_needs_change` forces exactly one `#hide` on `^prj` while the project date is future; `ordinary_hide_needs_removal` strips `#hide` from ordinary tasks when `scheduled_field_count < 2` in a scheduled project (used in `sync.rs:222,309`). Both cld refusal rows are real. |
| Card write precedent | Both candidate architectures have precedent: single-line property writes go through JS with Ledger Tools setters and guarded identity (`api.setTaskTheme`/`clearTaskTheme` in `352-picker-task-card-theme-stage.js`, with a commit-generation lock), while **cross-note multi-line** ops delegate to a bob writer (`bob task relate` via `api.taskRelate`/`bobSpawnJson` in `429b-relation-move-commit.js`). The dividing line is single-line vs cross-note, not "plugin vs bob". |
| Twin convention | 20 `*-twin.js` files in bob-navigation-hotkeys and many `scripts/fixtures/*/vectors.json` sets (snooze, req instants, task close fields, note stamp, …). cld's architecture is the established idiom, not an invention. |
| Vault census | 67 open `#task` lines outside `done/` carry `#hide`; 63 of them are on `^prj`/`#prj` lines; 4 ordinary. Zero open tasks carry `#agent*`, `#off`, or `#on`. (Reports' 52/66 counts differ by method; the shape is identical: ~95% of live `#hide` is sync-owned, and agent/clock usage is entirely forward-looking.) |
| Batch support is a card contract | `docs/task-card.md`: the card is "the property hub for a task, a dedicated Task Link's target, **or a counted batch**"; stages "support counted targets"; ineligible targets are "skipped and listed"; "a counted or Task Link batch is one gesture, so it advances the review walk at most once." |
| Walk advance | `decisions:answering-advances-the-walk` names "a resolving Task Card commit" explicitly: a gesture from the `]s` landing whose committed write takes the row out of today's walk advances once. mus's "no walk advancement on tag edits" contradicts the record and is dropped. cdx's isolated probe shows generic settlement (`reviewOutcomeResolves`) returns false for `+#hide` without a fresh stamp, so the stage must pass an **explicit tags outcome** through `350`/`536-plugin-review-advance.js`. |
| CLI naming rules | `cli_rules.md`: read-only reports stay top-level; `bob task <verb>` is reserved for vault-wide task-line rewriters; a bare group may default only to a flag-only read-only member. So the catalog read is top-level **`bob tags`** (bare = `list`), and a future writer would be `bob task tag` — but no writer ships in v1 (below). |

## Resolving the conflicts between reports

### Architecture

**Who computes and who writes (the big fork).** Three positions:

| | cdx: bob plans the line, editor applies (`bob task-tags -i -` stdin protocol) | cld: bob catalog + **JS twin** writes locally (shared vectors) | grk/mus: `bob task tag` writer (dry-run plan, then apply) |
| --- | --- | --- | --- |
| Catalog/byte parity | exact (Rust computes the line) | exact-by-vectors (parity class pins capture bytes) | exact |
| Latency per edit | 1–2 subprocess round-trips (~10 ms warm on athena; Mac cold start unmeasured) | instant | 100–300 ms spawn + external file write |
| Undo | editor `Ctrl+Z` | editor `Ctrl+Z` | notice-only; external modify of an open note breaks editor undo |
| Open-buffer safety | editor transaction | editor transaction | needs flush + reload dance |
| Mobile | no (needs bob at interaction time) | yes (persisted snapshot + pure-JS twin) | no |
| Precedent in this codebase | none (new third pattern) | Type/snooze/priority + 20 existing twins | `bob task relate` (but that one is cross-note/multi-line) |

**Resolution: cld's architecture, hardened with cdx's reliability work.** A tag
toggle is a single-line edit on the card's own target line — exactly the class of
write the card already does in JS through vector-pinned twins with guarded identity.
The repo's own dividing line (single-line JS; cross-note bob op) puts tags on the JS
side. The bob-writer option pays latency, breaks editor undo, and fights open
buffers, for parity the twin convention already delivers; cdx's hybrid is elegant but
introduces a third pattern and makes the feature desktop-only for nothing. Rust still
owns everything semantic: the **vocabulary** (`bob tags`) and the **line contract**
(a new `task_line_tags.rs` module whose vectors the JS twin copies byte-for-byte,
including a capture-parity class). The future Mac/CLI follow-up then gets a real
`bob task tag` writer built on the same Rust module — nothing in v1 blocks it.

Carried over from cdx regardless of architecture: protected ranges (a `#hide` inside
a wikilink label, inline field, or code span is neither "present" nor deletable —
refuse that occurrence with "inside a link or field · edit the source"); stale-draft
invalidation on buffer changes; a commit-generation lock so held keys, repeats, and
duplicate dispatch can never stage or write twice; no-op byte-equality tests; and
"never split and rejoin the line" (splice the original string, preserving mixed line
endings).

**Reader question:** Who owns what when the card toggles a tag?

**Caption:** bob-cli owns the tag vocabulary (`bob tags`) and the line-edit contract
(`task_line_tags.rs` plus vectors); bob-ledger-tools caches and persists the catalog;
the navigation plugin drafts toggles and commits one guarded editor transaction
through a JS twin whose bytes the shared vectors pin to capture's.

![Who owns what when the card toggles a tag?](ownership-final.png)

Rendered size: 591.8 × 1156.1 px; fit scale: 77.2%. Mermaid CLI 12.0.0.

### The opening key

**`g` vs `o` (swarm split 2–2).** cdx and mus choose `g` (Bryan's own first candidate; "ta**g**"; card letters are
card-local property mnemonics). cld and grk choose `o` (the `%o:` family letter;
capture muscle memory; grk: "`%o:` has just spent a grammar break teaching that `o`
is the tag family — spend that teaching on the card").

**Resolution: default `g`, with `o` as the named alternative.** Reasons: it is the
option Bryan himself proposed; the card's key space has never borrowed a capture
sigil letter (schedule is not `@`, priority is digits), so `o` would import a
convention across surfaces that each have their own; and `o`'s "tags" meaning is
itself one grammar-break old (`%o` meant *off-clock* until grammar 50). Decisively:
the capture muscle memory that matters — the per-tag accelerators `a`, `p`, `r`,
`of`, `on`, `h` — carries into the stage *regardless* of the opening key, so `g h ↵`
and `o h ↵` teach identically from the second keystroke on. The choice is one
constant plus docs; flag it to Bryan at plan time if a one-line question is cheap.
Reject `T` (unanimous). Skip cld's `#` alias in v1 (a shifted key that adds key-model
surface for no gesture savings).

### Batch scope

**Single-task v1 (cdx) vs batch-native (cld/grk/mus).**

**Resolution: support counted and Task Link batches in v1, using the card's existing
idiom** — the card contract itself says stages support counted targets, apply to
every eligible target, skip ineligible ones with listed reasons, and advance the walk
at most once per gesture (the Snooze row already behaves exactly this way). Shipping
Tags as the one stage that refuses batches would break the card's own uniformity.
Mixed rows use the WAI-ARIA tri-state cycle (some → all → none → leave-as-is) with
`aria-checked="mixed"`, counts in the annotation (`+ on 3 of 5`), and grk's
unify-on-first-toggle rejected because it can never return to "leave as is". A batch
that adds any agent tag to two or more targets arms a second `↵` (the counted-close
confirm pattern). If the plan needs to cut scope, cdx's single-task v1 (Tags row
disabled on batches with "one task at a time") is the sanctioned fallback — but it is
a cut, not the default.

### Walk advance

**Resolution: no new rule — follow `answering-advances-the-walk` exactly.** A commit
from the `]s` landing advances once **only** when the committed write demonstrably
takes the landed row out of today's walk (in practice: a newly effective `#hide`).
Clock edits, agent edits, unhide, no-ops, refusals, and off-landing edits stay.
Implementation note (cdx's probe): generic settlement will not detect this; pass an
explicit tags outcome through the stage dispatch to the review-advance plumbing. The
consequence strip must say `· walk moves on` before Enter, because the row vanishing
will otherwise feel like an accidental Cancel (grk's "walk surprise" risk).
[The walk-advance diagram](#figure-hide-and-review) follows an added `#hide` from the
sync-ownership check, through the pre-Enter `· walk moves on` warning, to the one case
where the walk advances.

<div id="figure-hide-and-review">

```mermaid
---
title: "When would adding #hide advance the review walk?"
accTitle: "When would adding #hide advance the review walk?"
accDescr: "The proposal blocks additions controlled by project sync. Only a saved change that removes the current review task moves the walk forward. Either a failed change or editing elsewhere leaves the walk in place."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  TASK{{"`**Which open task?**`"}}
  LOCK["`**Locked**<br/>Sync controls #hide`"]
  STRIP["`**Removal only**<br/>Sync strips #hide`"]
  HERE{{"`**Current review row?**`"}}
  SHOW["`**Before Enter**<br/>Show ‘walk moves on’`"]
  GONE{{"`**Did saving remove**<br/>**it from review?**`"}}
  STAY["`**Stay put**<br/>Either “No”`"]
  MOVE["`**Advance once**<br/>Continue the walk`"]
  TASK -.->|"Project row (^prj)"| LOCK
  TASK -.->|"Other eligible task"| HERE
  TASK -.->|"Ordinary task in<br/>a dated project"| STRIP
  HERE -.->|"Yes"| SHOW
  HERE -.->|"No"| STAY
  SHOW -.->|"Apply"| GONE
  GONE -.->|"Yes"| MOVE
  GONE -.->|"No"| STAY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TASK,HERE,GONE decision
  class LOCK,STRIP,STAY muted
  class SHOW,MOVE outcome
  class TASK,HERE,GONE,LOCK,STRIP,STAY,SHOW,MOVE proposed
```

_In the proposal, the walk advances once only when adding `#hide` removes the current task from today’s review._

</div>

### Placement prose vs bytes

Resolved by live probe ([the verification table](#lead-verification) above): insert after the leading stamp run
(`[fresh::]`, `[created_at::]`) and any existing leading catalog tags — keeping tags
clustered in marking order — and before `[created::]`, trailing Tasks fields, and
`^id`. Removal deletes the whole token plus at most one adjacent separator,
preserving punctuation and double-spaced field runs byte-identically. Swap in place
when safe. Refuse unfamiliar layouts when equivalence cannot be proved (reparse and
assert unchanged status, fields, IDs, and non-target spans). Fix the `docs/capture.md`
sentence in this epic.

## Implementation seams

**bob-cli** (land first; additive):

1. `bob tags` — top-level read-only group, bare = flag-only `list`, under *Tasks and
   projects*; colored text table + `schema_version: 1` JSON with entries (`name`,
   `tag`, `description`, `accelerator`, `origin`, `group`, `hue`, `listed`,
   `reserved`), the deprecated-spelling map, bob-owned names with owners, and config
   warnings. Accelerators from the same function `capture-complete` uses. Unlisted
   reserved built-ins emitted with `listed: false`. Short aliases for every long
   option; help-snapshot fixtures.
2. `src/native/task_line_tags.rs` — `read` (present catalog tags with spans, via the
   existing group readers `clock_tags::line_clock_tag`, `agent_tags::line_tag_spans`,
   boundary-aware spelling checks), `place`, `remove`; protected ranges for code
   spans, wikilinks/embeds, and inline fields; vectors with a capture-parity class
   generated against the real capture splice. Capture's own writer is not refactored
   in v1; parity vectors pin agreement.
3. Teaching copy: `existing_task_error` points at the card (coordinate Mac).
4. Doc fix: `docs/capture.md` tag-placement sentence (bytes above); cross-reference
   the card; command-catalog entry.

**bob-plugins** (fragments stay ≤ 1000 lines; build from fragments; `bob plugins
sync` to deploy):

- bob-ledger-tools: `api.taskTags` v1 (`available`/`fetch`
  stale-while-revalidate/`snapshot`/`onChange`), modeled on `apiThemesFetch`,
  spawning through the existing `bobSpawnJson`; persist last good report; expose the
  effective-clock resolver to nav if unreachable today.
- bob-navigation-hotkeys: `0xx-task-line-tags-twin.js` (vectors byte-copied, parity
  script); `31x-task-card-tags-stage.js` pure model (rows, tri-state, group swap,
  disables, consequences, per-target edit plan); `35x-picker-task-card-tags-stage.js`
  UI on the Type stage frame (borrow `352`'s generation guard, leave its ledger
  relocation out); `314` key model (`g`, row order, Ctrl+D); `310`/`320`/`330` row +
  header; explicit tags outcome through `350`/`536`; route gate wiring.
- Docs: `docs/task-card.md` gestures row + Tags section + walk-advance sentence.

**Not in this epic:** capture `@route:id %o:` (Mac existing-task tagging, own
decision record), a `bob task tag` CLI writer (ships with that follow-up on the same
Rust module), `slot: lead` checklist tags, per-tag `color:`/an `#agent` editor mark,
click-to-toggle on live tag glyphs, converging Bob's ad-hoc tag splices
(`gcal::add_unacked_tag`, `projects::remove_all_task_tags`, …) onto `task_line_tags`
— file that last one as a follow-up bead, plus cld's `#hide` reader-drift check
(whole-token vs substring across `docs/plan.md` readers).

## Tests that earn their keep

- **Vectors, both languages:** placement after stamp runs, clustering, removal
  spacing, block IDs, `^prj`, lead slots, Event Task rows (suffix slot, never inside
  the bold Google span), code spans/links/fields containing tag lookalikes
  (`#office`, `#hide/sub`, `#Hide`), deprecated spellings, `#on`+`#off` conflict
  lines, CRLF/mixed endings, ID-less twins, no-op byte equality, capture parity.
- **Stage model:** accelerator-equality toggles; overtype absorption; group swaps
  (including: re-pressing a swapped-in row clears the group, it does not resurrect
  the old member — cdx's 24-state model showed this is the surprising case, so the
  diff chips must make it visible); tri-state batch cycle; unlisted-present row;
  writer-owned disables; closed-target skips; agent batch double-`↵`; disabled
  accelerator flash.
- **Commit integration:** one transaction/one undo; stale preimage refusal; `]s` +
  `+#hide` advances exactly once, `+#agent` stays; no freshness stamp; route-gate
  cancel restores the draft; double-submit lock; late reply after Back; mobile
  fallback renders the reserved five.
- **bob-cli:** `bob tags` JSON snapshot + accelerator parity with `capture-complete`
  on seed and personal-tag catalogs; config-fixture matrix (missing/null/empty/
  malformed, case, slashes, type collisions, omitted `hide` → `tag_not_configured`).
- **Manual pass in a disposable vault** (cdx's protocol): light/dark, narrow
  viewport, keyboard-only; before saving, ask the tester which tags will remain — a
  wrong prediction is a design failure.

[The clock-swap diagram](#figure-clock-swap) traces each draft state when a swapped-in
`#on` is re-pressed over an explicit `#off`, and what Enter or Back leaves on the line
from each.

<div id="figure-clock-swap">

```mermaid
---
title: "What if you select #on twice while replacing #off?"
accTitle: "What if you select #on twice while replacing #off?"
accDescr: "In the proposal the first selection stages #on, the second clears the clock group. Enter saves the draft at either point. Back discards either draft and preserves the original #off."
config:
  flowchart:
    rankSpacing: 23
    nodeSpacing: 22
    wrappingWidth: 260
---
flowchart TD
  ORIGINAL["`**Original task**<br/>Explicit #off`"]
  SWAP["`**First draft**<br/>#on replaces #off`"]
  CLEAR["`**Second draft**<br/>No explicit clock tag`"]
  ON["`**Save #on**<br/>Replace #off`"]
  NONE["`**Remove #off**<br/>Save no clock tag`"]
  BACK["`**Keep #off**<br/>Discard either draft`"]
  ORIGINAL -.->|"Select #on"| SWAP
  SWAP -.->|"Enter"| ON
  SWAP -.->|"Select #on again"| CLEAR
  SWAP -.->|"Back"| BACK
  CLEAR -.->|"Enter"| NONE
  CLEAR -.->|"Back"| BACK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SWAP,CLEAR focus
  class ORIGINAL,BACK muted
  class ON,NONE outcome
  class SWAP,CLEAR,ORIGINAL,BACK,ON,NONE proposed
```

_In the proposed picker, selecting `#on` twice and pressing Enter clears the clock tag, while Back keeps `#off`._

</div>

## Open questions

Each open question below comes with a recommended default.

1. **[`g` or `o`?](#the-opening-key)** Default **`g`** (author's candidate; card-local letter space; the
   per-tag accelerators carry capture muscle memory either way). Two of four
   researchers prefer `o` for `%o` family coherence — a fair position; the cost of
   switching later is one constant plus docs. Worth one line in the plan's questions
   to Bryan if convenient; do not block on it.
2. **Mixed-row cycle on batches?** Default: WAI-ARIA tri-state some → all → none →
   leave-as-is.
3. **`+#hide` on a Next/WIP task?** Default: allow, with the `stays Next · skips its
   daily lane review` warning clause (refusing would make the card lecture; the copy
   informs).
4. **Agent consequence copy while `agents.writer` is unset** (dispatch currently
   fails closed on this vault)? Default: tense-safe copy only (`shows in bob agents
   requests`), no live config probe from the card; the request is still truthfully
   recorded.
5. **Reset control in the stage?** Default: omit in v1; Esc discards and reopening is
   cheap; the model still tracks original state so an untouched-net row leaves the
   original bytes alone.
6. **[Batch scope cut?](#batch-scope)** Default: ship batches (card contract); fall back to
   single-task-with-disabled-reason only if the plan must cut.
7. **ARIA pattern (listbox vs menuitemcheckbox)?** Default: match whatever the Type
   stage frame already implements; do not invent a second a11y pattern in one modal
   family.

## Request and inputs

**Research query, as the lead restated it.** Work `^tag-task-card-opt` in `~/bob/bob.md`: *"Add new (`g` or
`T`?) option to Obsidian task card that allows you to add/remove one or more
configured tags!"*, with the child note that it must be *the same set of tags
supported by the `%o` capture directive*. Lead the design (intuitive, reliable,
beautiful), critique the plan, call out justified requirement changes, and end with
a recommended solution.

**Consolidated report**, 2026-12-16. Lead researcher merging four independent swarm
reports (`__cdx`, `__cld`, `__grk`, `__mus`, siblings in this directory) plus the
lead's own verification probes against bob-cli `1c069079`, the bob-plugins linked
checkout, the live vault, live `bob capture --dry-run` output, and audited SASE
decision records.

## Provenance

- `task_card_tags__cdx.md` — deepest reliability work: config-fixture probes,
  protected spans, the placement-bytes probe and doc bug, the 24-state group model,
  review-advance probes, validation protocol. Its architecture (bob plans the line)
  was not adopted; its hardening was.
- `task_card_tags__cld.md` — the adopted architecture (catalog JSON + vector-pinned
  JS twin), the stage anatomy (ghost clock state, diff chips, line preview), the
  `ordinary_hide_needs_removal` refusal row, the decision-record draft, mobile
  fallback.
- `task_card_tags__grk.md` — the clearest critique structure, replace-not-refuse
  framing, walk-surprise and agent-theatre risks, CLI naming via `cli_rules`, the two
  original Mermaid figures (its `ownership.png` names a `bob task tag` writer, which
  the consolidated architecture defers — superseded by `ownership-final.png` here).
- `task_card_tags__mus.md` — key-audit by exclusion, the `bob task` naming analysis,
  edge-case catalog (type-name collisions, near-name rewrites, case folding). Its
  no-walk-advance position is overruled by `decisions:answering-advances-the-walk`.

Lead verification this turn: live `bob capture --dry-run` placement probes; vault
census greps; `314-task-card-key-model.js`, `352-picker-task-card-theme-stage.js`,
`429b-relation-move-commit.js`, twin/vector inventory in bob-plugins;
`src/native/projects/{model,sync}.rs`, `src/native/task_tags.rs` in bob-cli; audited
reads of `roster:decisions`, `decisions:capture-percent-o-tags-tasks`,
`decisions:task-tags-expand-unique-matches`, `decisions:answering-advances-the-walk`,
`decisions:card-editors-cover-authored-type-fields`,
`decisions:mac-capture-is-a-thin-client`, and `cli_rules.md`; `docs/task-card.md`
batch contract in bob-plugins.
