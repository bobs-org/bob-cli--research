# Zettel Albums: bind the album to the prose, never generate the prose

> **Research query:** What is the best way to implement the `^zettel-albums` task in
> `~/bob/bob.md` so that the feature is intuitive, reliable, and beautiful? Is the plan a
> good idea in general, or would a different approach be better? Call out any justified
> adjustments to the requirements, and end with a recommended solution.

![Prose Albums infographic, recommended: build. Four panels show one binding with clear ownership, a role that survives lifecycle progress, beats in narrative order, and migration without stranding work, above four shipping slices: binding and fields, narrative order, workbench, and optional polish](zettel_albums_infographic.png)

## Bottom line

**BUILD — with [the redesign below](#recommended-design), not the task as written.**

All five [researchers](#inputs-and-sources) independently reached the same verdict, and
I agree: the goal is right and worth building, but [roughly half of the task's concrete
mechanism should change](#adjustments-to-the-task-requirements). The valuable feature is
a first-class binding between `sase_blog_zettel` and `sase_blog_contents` that makes
planning, ordering, and coverage-tracking cheap while Bryan writes. The dangerous half
of the task — generating the prose note's headings and section bodies from auto-created
`<prose>/<section>.md` files — was rejected by every researcher, for overlapping and
verified reasons.

The redesign in brief:

- Add an opt-in **`prose:`** [binding](#album-binding) to the ordinary album (no new
  album species).
- Split the overloaded `status` into a **lifecycle**
  (`seed / to_write / placed / later / cut`) plus a persistent **`role`**
  (`anchor / fold`) with a **`host`** link and a managed **`order`** number
  ([record fields](#record-fields)).
- Keep `sase_blog_contents.md` **100% author-owned** with bob writing zero bytes into it
  ([ownership map](#ownership-map)).
- Surface the plan through a render-time **Prose Card cabinet** whose actions call
  `bob records update` ([surfaces](#surfaces)).
- Call the capability a **Prose Album**; keep "zettel" as this album's record noun and
  "zettel album" as a glossary alias ([naming](#naming-the-capability)).

## Adjustments to the task requirements

| Task requirement | Disposition | Replacement |
| --- | --- | --- |
| Migrate `sase_blog_zettel` first | **Keep** | Previewed, lossless, single-commit migration ([playbook below](#migration-playbook)). |
| New "zettel album" species + glossary entries | **Adjust** | Capability on ordinary albums named **Prose Album**; glossary entry for Prose Album (+ Beat/host vocabulary as needed) with "zettel album"/"zettel record" as aliases; records stay canonical Record Notes. |
| `zettel_prose_note:` frontmatter | **Adjust (rename/shape)** | Top-level `prose:` block with `note`, optional `section_field`, optional `sections:` overrides. |
| Auto-added, read-only `status` field | **Replace** | Explicit fields in `record.fields:`; schema-card lock badge on contract *keys*; values always editable through validated actions. |
| `placement_description` required for anchor/fold | **Replace** | `role` + `host` carry the structure; optional one-line `placement` cue, prompted-not-required. (Bryan's 17:05/17:16 notes anticipated exactly this.) |
| `zettel_section_field` defaulting to `section` | **Keep (rename)** | `prose.section_field`, default `section`, strict single-value-Choices validation, graceful fallback warning. |
| Section headings generated from choice order | **Replace** | Read-only alignment check + overrides; one-shot scaffold for blank notes only. Heading *text* is always the author's. |
| Section contents generated from auto-created `<prose>/<section>.md` files, nested by parent | **Reject** | Prose note stays single and author-owned; `bob prose extract`/`inline` is the per-section focus tool; compiled multi-file manuscripts deferred behind [reopen criteria](#splitting-the-manuscript). |
| Anchors/folds "linked in appropriate order" with placed/cut/later from section prose | **Keep & concretize** | `order` field + narrative tracks + Prose Card cabinet actions calling `bob records update`. |

## What every researcher agreed on

Five independent designs converged on six points, which I treat as settled:

1. **Build it.** The problem is real: the album is triaged (75 records), the spine is
   live, and the bridge between them is hand-maintained in three places that drift.
2. **Bryan's 17:05 note wins.** Anchor/fold is a *role*, [not a status](#how-placed-is-stored). Marking a
   record placed today would erase whether it was an anchor or a fold and destroy the
   anchor→fold structure exactly when it becomes most valuable (during rewrites).
   Every report split the axes.
3. **Promote the fold→host relationship to a real `host` link field.** 49 of 51 folds
   already name their host anchor in dated notes; anchors mirror hand-maintained
   `Carries:` lists that have demonstrably drifted and been repaired. Store the fact
   once, on the fold; derive Carries.
4. **Never generate the prose note.** Continuous generation of headings/bodies from
   choice labels breaks `decisions:prose-notes-are-owned-prose`, has no home for the
   unheaded intro or parent-section bridge prose, and fights the manuscript that
   already exists (heading wording has evolved; one album choice split into two real
   H2s). All five rejected requirement 5 as written.
5. **Drop required `placement_description`.** The load-bearing data is `role` + `host`
   (+ order). A short free-text cue is useful but must never be a required prompt in
   the write path.
6. **Don't auto-inject a hidden read-only `status` field.** Fields live explicitly in
   `record.fields:` where every reader (Source mode, git, Dataview, Bases, older bob
   hosts, agents) can see them. "Read-only" applies to schema *key deletion* (a lock
   badge), never to record values — a read-only status would defeat placed/cut/later.

## Verified evidence

These facts are re-checked, not just trusted. I re-ran the load-bearing measurements
myself on 2026-12-13:

| Fact | Value | Design consequence |
| --- | --- | --- |
| Record statuses | 20 anchor · 51 fold · 3 cut · 1 seed · **0 placed** · 0 later (75 total) | The feature's first job is a placement gesture; §6–§7 are drafted yet 5 records still read anchor/fold. |
| Hand-typed `→ [[sase_blog_zettel/…]]` lines in the spine | **71** | Order and membership already live in the spine, by hand; cld verified these lines leak into proof PDFs as run-on text. |
| Folds naming a host in dated notes | 49 of 51; the other 2 fold into the unheaded intro preamble | `host` is backfillable in one reviewed pass; folds without hosts are *valid* in anchorless sections. |
| Spine headings vs album choices | `close` choice split into real `## 6` + `## 7`; `turn` label wording evolved (`Turn, …` → `Turn < …`); intro has no heading; ~12/15 match after stripping number/emoji/case | Headings are live prose. Generate nothing; check alignment with normalized matching plus explicit overrides. |
| `src/native/records/schema.rs:1488` | `status fields cannot have a default` | Writing capture must stamp `seed` explicitly; do not propose a schema default. |
| `src/native/albums/mod.rs` `define_album_frontmatter_keys!` | Top-level album keys are an enumerated consumed set; unknown top-level keys are not rejected (cld also confirmed empirically on bob 0.8.0 with a `manuscript:` key) | A new top-level binding key is additive and safe across the release train; old hosts ignore it. |
| November report `research:202611/sase_blog_drafting_in_records/…__final.md` | Explicitly ruled: "the article is the only authority for order… There is no `order` field" | Recommending `order` now is a deliberate, documented reversal (see [below](#open-questions)), not an oversight. |
| Governing decisions (read in full) | `prose-notes-are-owned-prose`, `album-tracks-are-stored-projections` (write-back is a listed *reopen* trigger), `album-subtracks-nest-by-choice-parent` (choice parents are the one outline; a top-level outline key was rejected for skew churn), `cabinets-absorb-catalogs-at-render-time` | The [ownership map](#ownership-map) below is forced, not stylistic. |

Researcher-specific evidence I accepted without re-running: cld's lossless split/rejoin
prototype and per-section commit analysis (221 of 280 commits touch ≤1 section); gem's
narrative-order audit (alphabetical order is wrong in 4 of 5 multi-anchor sections, and
today's section tracks scatter folds away from their hosts); cld's observation that the
draft project targets a 2027-01-12 launch with 13 of 16 sections still stubs.

## Resolved disagreements

The five reports disagreed on four things. My resolutions, with reasoning:

### Splitting the manuscript

**Split the manuscript into section files? No, not in v1.**

cld recommended authored per-section notes plus a generated assembled manuscript (with
a "pull edits back" action); cdx recommended the same destination with a separate
generated reading edition; grk, mus, and gem kept one authored file. I side with the
majority, for three reasons:

- The post is ~1,500 words with 13 of 16 sections stubs; a single buffer is not the
  bottleneck, and `bob prose extract` / `inline` (Ctrl+Shift+E) already exists for
  per-section focus when a section outgrows the file.
- The compiled-whole machinery is the expensive, dangerous half: cross-file footnote
  namespacing, link rebasing, source maps, edited-output conflicts, and the "pull
  edits back" action that `decisions:album-tracks-are-stored-projections` explicitly
  lists as a reopen trigger requiring a new decision. Scrivener-ecosystem evidence
  (both cld and cdx cite it) shows one-way compilation is precisely where such tools
  hurt their users.
- cld's own biggest-risk entry is timing: the tool must not delay the post. With no
  split, that risk mostly dissolves — the post continues in the single file throughout.

**Reopen criteria** (gem's, adopted): revisit a compiled multi-file manuscript only at
book scale (>20k words) where permanently extracted child prose notes outgrow
single-file editing — and then as a distinct read-only projection species, never as a
generated file still typed `[[prose]]`.

### How placed is stored

**A status value, with role kept beside it.**

grk alone kept anchor/fold *in* `status` and added a `placed:` date overlay. Four
reports split status from role. The split wins: it matches Bryan's own 17:05 note, it
keeps `status` meaning one thing (pipeline position), and it gives Later/Cut the same
role-preserving behavior for free (grk's date overlay only solves Placed). The good part
of grk's idea — knowing *when* a beat was placed — comes free from the record's dated
notes and git history; a dedicated date field is not needed in v1. [The
role-preservation diagram](#figure-role-preservation) contrasts marking a record placed
today, which loses its role, with the proposed split, which keeps anchor/fold intact.

<div id="figure-role-preservation">

```mermaid
---
title: "Why separate role from status?"
accTitle: "Current role loss and proposed role preservation"
accDescr: "Today marking anchor or fold status placed erases the role. The proposed separate role field preserves it across that status change."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 18
    wrappingWidth: 190
---
flowchart LR
  subgraph TODAY["Today: role stored in status"]
    direction TB
    OLD["`**Before placing**<br/>status: anchor or fold`"]
    LOST["`**After placing**<br/>status: placed<br/>role lost`"]
    OLD -->|"mark placed"| LOST
  end
  subgraph PROP["Proposed: separate role field"]
    direction TB
    NEW["`**Before placing**<br/>status: to_write<br/>role: anchor or fold`"]
    KEPT["`**After placing**<br/>status: placed<br/>role: anchor or fold`"]
    NEW -.->|"mark placed"| KEPT
  end
  TODAY ~~~ PROP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class OLD,NEW focus
  class LOST risk
  class KEPT outcome
  class NEW,KEPT proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Separating role from lifecycle lets marking a record placed preserve its anchor/fold role._

</div>

### What happens to the arrow lines

**The 71 arrow lines in the spine: seed `order` from them, then retire them, but only when
the cabinet ships.**

gem deletes them at migration; grk keeps them and paints pins on them. Both halves are
right in sequence: the lines are today's only order store and the only in-prose cue
surface, so they must not disappear before their replacement exists — but they
demonstrably pollute proof PDFs and drift. So: migration seeds `order` from the lines'
current top-to-bottom sequence (gem's insight — the order data is already there); the
lines stay until the [Prose Card cabinet](#surfaces) lands; their removal is then one
previewed, Bryan-approved edit of an authored note (bob proposes, never silently
rewrites).

### Whether bob may write into the prose note

**May bob write *any* bytes into the prose note? No.**

mus proposed one managed coverage block (like `[!records]`) inside the prose note.
gem and grk keep the prose byte-free and paint everything at render time. The
decisions settle this: bob-owned stored catalogs exist in bob-owned or album surfaces,
but prose notes are author-owned writing — the only in-prose structure today is what
the author typed. A managed block also re-creates the stale/damaged-region states in
the one note species whose trust model is "this is all mine." Render-time painting
(`decisions:cabinets-absorb-catalogs-at-render-time` pattern) gives the same view with
zero bytes. Source mode, mobile, and print see clean authored Markdown.

### Naming the capability

**Prose Album** (`prose:` binding).

Candidates: Writing album (cdx), Manuscript album (cld), Compose album (grk), Prose
Album (gem/mus-adjacent). I recommend **Prose Album** because it composes two existing
canonical glossary nouns (Prose Note + Album Note) rather than minting a new one, and
the binding key reads naturally in YAML. "Zettel album" / "zettel record" become
glossary aliases pointing at this capability plus this album's `record.noun: zettel`
— Bryan keeps saying "zettel" day to day; the system vocabulary stays general. Every
researcher independently rejected baking "zettel" into keys or a new note type: it is
not a Zettelkasten (records are claim-sized beats for one piece, not a lifetime
slip-box), and albums compose capabilities (`tracks:`, `walk_by:`) rather than
subclassing.

## Recommended design

### Ownership map

```mermaid
---
title: "Who writes each surface in the recommended design?"
accTitle: "Ownership map for prose albums"
accDescr: "Author-owned surfaces, bob-owned stored projections, and render-time plugin surfaces, with the single write path from cabinet actions back through typed record updates."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 16
    wrappingWidth: 170
---
flowchart TB
  subgraph AUTHOR["Author-owned (Bryan writes)"]
    direction TB
    SPINE["`**Prose note**<br/>headings and words`"]
    REC["`**Record facts**<br/>status, role, host, placement, order`"]
    SPINE ~~~ REC
  end
  subgraph BOB["Bob-owned (one writer: bob albums sync)"]
    TRACKS["`**Section tracks and album index**<br/>narrative beat order`"]
  end
  subgraph PAINT["Render-time (no vault writes on paint)"]
    CAB["`**Prose Card cabinet**<br/>beats, counts, actions`"]
  end
  REC -->|"sync"| TRACKS
  REC -->|"paints rows"| CAB
  SPINE -->|"read-only alignment check"| CAB
  CAB ==>|"bob records update"| REC
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class SPINE,REC focus
  class TRACKS muted
  class CAB outcome
  style AUTHOR fill:none,stroke:#3B78C2
  style BOB fill:none,stroke:#6B7280
  style PAINT fill:none,stroke:#2E7D4F
```

*Every fact has exactly one home and one writer: Bryan writes the prose note and (via
typed bob operations) the record facts; `bob albums sync` alone writes the stored
projections; the plugin cabinet paints at render time and routes every action back
through `bob records update`.* (Rendered with mermaid-cli 12.0.0 under the Highlights
PDF config; 763.6 × 756 px, fit 85.5%.)

### Album binding

One new top-level nested mapping on an ordinary `type: "[[album]]"` note (precedent:
`record:`; old hosts ignore unknown top-level keys):

```yaml
prose:
  note: "[[sase_blog_contents]]"
  section_field: section        # optional; this is the default
  sections:                     # optional; only for alignment exceptions
    intro: preamble             # intro maps to the unheaded opening
```

Rules: `note` must resolve to one `type: "[[prose]]"` (or legacy `[[article]]`) note;
exactly zero-or-one prose note per album; two albums naming the same note refuse with
both owners identified; the binding is one-way (no back-pointer key on the prose note —
the reverse link is derived in reports). `section_field` must name a single-value
Choices field; its choice keys, order, and `parent` nesting
(`decisions:album-subtracks-nest-by-choice-parent`) are the one outline — no second
section tree anywhere.

### Record fields

These are written explicitly into `record.fields:`, using existing FieldKinds only.

| Field | Kind | Meaning | Validation |
| --- | --- | --- | --- |
| `status` | Choices, required | `seed → to_write → placed`, or `later` / `cut` | Lifecycle only. `to_write`/`placed` require a `role`. No schema default (refused by `schema.rs`); capture stamps `seed` explicitly. |
| `role` | Choices, optional | `anchor` (earns its own 100–300-word beat) or `fold` (1–3 sentences inside a host's beat) | Survives every status change. Set at triage, kept after placed/later/cut. |
| `host` | Link | The same-album anchor this fold folds into | Required for a `to_write`/`placed` fold **when its section has ≥1 active anchor**; empty is valid in anchorless sections (the two intro folds are real). Must be same-album, `role: anchor`, not self, no fold→fold chains. A fold shares its host's section. |
| `placement` | Text, optional | One-line editorial cue ("the job this beat does") | Prompted in triage UI with explicit skip; warning in `check`; **never** a hard refusal or a capture-path prompt (`decisions:capture-keystrokes-have-latency-budgets`). |
| `order` | Number, optional | Narrative position among sibling anchors in a section, or sibling folds under one host | Bob-managed gapped integers (10, 20, 30…) via reorder actions; unset falls back to deterministic title order; shown under Managed, never typed by hand. |

Status spelling: **`to_write`** (gem's case is concrete: unique one-letter prefixes
s/t/p/l/c for filtering, and it matches the vault's `to_try` / `to_decide` convention
and the Prose Card's "N to write" measure).

### Structural safety rules

Consensus across cdx/cld/gem: cutting, deferring, or re-sectioning an anchor that
carries active folds previews the exact affected folds and offers move-together /
re-host / cut-too — never silently strands them. Reorders move only among siblings
(`decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`);
structure changes (host, section) are explicit and previewed. Marking an anchor placed
does not cascade to its folds. Every mutation returns exact inverse ops for undo. [The
anchor-fold safety diagram](#figure-anchor-fold-safety) shows where the proposed anchor
actions part ways: one path leaves the folds alone, while the other stops at a preview
and an explicit choice.

<div id="figure-anchor-fold-safety">

```mermaid
---
title: "Proposed: how do anchor actions affect active folds?"
accTitle: "Placing versus structural changes to an anchor carrying active folds"
accDescr: "Marking the anchor placed leaves folds unchanged. Cutting, deferring, or re-sectioning previews affected folds and offers move together, re-host, or cut too."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 12
    wrappingWidth: 155
---
flowchart TD
  ACTION{{"`**Which anchor action?**`"}}
  KEEP["`**Mark anchor placed**<br/>Fold statuses unchanged`"]
  PREVIEW["`**Preview affected folds**<br/>Choose a resolution`"]
  MOVE["`**Move together**`"]
  HOST["`**Re-host folds**`"]
  CUT["`**Cut folds too**`"]
  ACTION -.->|"Place"| KEEP
  ACTION -.->|"Cut, defer,<br/>or re-section"| PREVIEW
  PREVIEW -.->|"Option"| MOVE
  PREVIEW -.->|"Option"| HOST
  PREVIEW -.->|"Option"| CUT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ACTION decision
  class PREVIEW focus
  class KEEP,MOVE,HOST,CUT outcome
  class ACTION,PREVIEW,KEEP,MOVE,HOST,CUT proposed
```

_Placing an anchor leaves fold statuses unchanged; cutting, deferring, or re-sectioning previews active folds and offers explicit resolution choices._

</div>

### Validation severity

Validation severity follows gem's table (the most complete of the five): hard refusals
on *typed writes* (invalid host, host on a non-fold), non-blocking warnings on
hand-edited YAML found in `check` (missing role on to_write, host/section mismatch,
fold pointing at a cut host, missing placement), info-level outline-drift findings.
Nothing bricks the album; every finding names its fix.

### Prose-side behavior

All of this behavior is read-only.

- **Heading alignment check:** match section choices to spine headings after stripping
  owned numbers, leading emoji, and case (12/15 match today); `prose.sections:`
  overrides handle the exceptions; wording drift warns and is never auto-fixed; extra
  authored headings are silent.
- **One-shot scaffold** (`bob prose scaffold`, preview by default): only for a prose
  note with *no* headings, inserts one heading per choice in outline order, then
  stops forever. Must not run on `sase_blog_contents` (it has headings).
- **No managed blocks, no cue bytes, no generated section files.** Proof PDFs and
  published output see only authored words.

### Surfaces

These live in bob-plugins and are [phased](#phasing).

- **Prose Card** gains an album pill (`📇 SASE Blog Zettel · 5/71 placed`) and one
  cabinet in the existing cabinet stack: sections in outline order; anchors showing
  their claim with folds nested beneath showing their placement cue; quiet actions
  (place 📌 / later ⏭️ / cut ✂️ / open / re-host) on the focused row; placed rows
  collapse to one dim line so the list gets quieter as the post gets written; later/cut
  behind a folded count; seeds and structurally invalid rows visible in a labelled
  strip, never hidden. Keyboard-first (`p`/`l`/`x`/`h`/`J`/`K`/`u` in cabinet focus),
  with visible single-pointer equivalents. Caret and scroll position survive every
  action.
- **Record Card:** derived **Carries** list on anchors (from folds' `host`, in order —
  obsoleting the drift-prone manual `Carries:` notes), host rendered as a chip on
  folds, and a same-album anchor picker (same-section first) in the `=` editor
  (`decisions:card-editors-cover-authored-type-fields` applies to every new authored
  key, including the `prose:` block on the Schema Card).
- **Section tracks** (existing, bob-owned) upgrade to narrative order on prose albums:
  anchors by `(order, title)` with their folds nested a level deeper, seeds/later/cut
  grouped quietly at the bottom. This fixes the verified wrongness of today's
  alphabetical tracks (folds scattered away from hosts; the post's closing beat listed
  second) and makes `bob ref create <album> -S <section>` print a ready-to-dictate cue
  booklet. This is cld's slice-1 insight: narrative tracks help the post even if every
  later phase slips.

### CLI and contracts

Everything lives under existing domains (`bob albums`, `bob records`, `bob prose`) —
no new top-level command family. Additive JSON (`prose` object in `bob albums list -f
json`); no `!` unless a client rejects unknown keys. Minimal new surface: a `prose.set`
album update op (with editor-coverage parity), `bob records reorder` (sibling-group
renumber, one transaction, inverse ops), and a read-only `bob prose cues NOTE` report
for terminals and agents. Capture needs **zero grammar changes** (`key:: value` bullets
already carry `role::`, `host::`, `placement::`); ranking same-section anchors first in
`host` completion is additive polish, and `host:: +stem` would need a small decision
extension to `decisions:record-plus-names-a-sibling` (defer unless wanted). All checks
run at commit/check time, never per keystroke; Mac Capture stays a thin client.

## Migration playbook

This is one previewed commit, after [Phase 1](#phasing).

1. Add the `prose:` binding and the new/changed fields to `sase_blog_zettel.md`;
   add `sections: {intro: preamble}`; update the `turn` choice label wording to match
   the real heading; add a new section choice for `## 6. What's left for Software
   Engineers?` and move its 3 records there (default; the alternative is an override
   mapping one choice to two headings — worse, because it breaks the one-choice-one-
   section invariant everywhere else).
2. Mechanical record migration, previewed as a diff before writing: 20 anchors →
   `status: to_write, role: anchor`; 51 folds → `status: to_write, role: fold` with
   `host` backfilled from the 49 dated `Fold → [[…]]` verdict notes (the 2 intro folds
   stay hostless; any contradictory evidence lands on a review list, never guessed);
   `placement` extracted from the existing verdict-note job phrases; `order` seeded
   from each record's position in the spine's current arrow-line sequence; 3 cut and
   1 seed unchanged; the 5 records covered by the drafted §6–§7 → `status: placed`
   (in the previewed diff for Bryan's approval). Every existing `## Notes` bullet is
   preserved.
3. Run `bob albums sync`: index and section tracks regenerate in narrative order.
4. **Later, when the cabinet ships:** propose the previewed deletion of the 71 arrow
   lines from `sase_blog_contents.md` (an authored-note edit Bryan approves; the
   cabinet has replaced their function by then).

Counts above are read-time observations from 2026-12-13; the implementing migration
must re-inventory against the live vault and refuse on a stale preview.

## Phasing

Each phase is independently useful, and the work rides the daily release train.

| Phase | Repo | Contents | Standalone value |
| --- | --- | --- | --- |
| **1. Binding, fields, checks, migration** | bob-cli | `prose:` parse + findings; field validation; additive JSON; migration preview/commit for `sase_blog_zettel` | Bryan can mark the five drafted beats placed this week without losing their roles; host data stops drifting. |
| **2. Narrative order** | bob-cli | Narrative anchor→fold track rendering; `bob records reorder`; `bob prose cues`; heading-alignment findings | The Conclusion track finally ends with "Out of Tokens"; `bob ref create -S` prints dictation-ready cue booklets. |
| **3. Workbench** | bob-plugins | Prose Card cabinet + measures; Record Card Carries/host picker; Schema Card prose row + lock badges; arrow-line retirement proposal | The write-a-section loop: see beats in order, write, mark placed, never leave the note. |
| **4. Polish (optional)** | both | Per-heading cue strip and/or a keyboard cues modal; capture `host` completion ranking; `bob prose scaffold` for blank notes; glossary + decision records settle | Only if Phase 3 usage shows the cabinet alone is not enough. |

Do not let any phase block the blog post: the post continues in the single authored
file throughout, so there is no cutover moment that can strand it (this dissolves
cld's cutoff-date concern, which was driven by the split-the-file design).

## Open questions

Each question has a recommended default.

1. **[Name and key](#naming-the-capability):** Prose Album with a nested `prose:` block — **default: yes.**
   (Alternatives "manuscript"/"compose" are fine words; "prose" reuses canonical
   vocabulary. The rest of the design is name-independent.)
2. **Status spelling:** `to_write` — **default: yes** (unique prefixes, vault
   convention).
3. **`placement` strictness:** prompted in triage UI, warning in check, never refused —
   **default: yes.**
4. **Split the `close` choice** into a new `## 6` section choice + `close` — **default:
   yes** (1:1 choice-to-section keeps every invariant simple; the records are already
   split by hand in the spine).
5. **Mark the 5 drafted §6–§7 records placed during migration** — **default: yes**,
   inside the previewed diff Bryan approves.
6. **Delete [the 71 arrow lines](#what-happens-to-the-arrow-lines)** — **default: yes, but only in Phase 3**, as a
   previewed authored-note edit, after `order` is seeded from them in Phase 1.
7. **Add the `order` field, reversing the November "no order field" ruling** —
   **default: yes**, and write a superseding decision record citing what changed: the
   album is now triaged with a section outline mirroring the post, and the spine's
   arrow lines (the old order authority) pollute proofs and will be retired. The
   November report's companion warning stands unchanged: arranging zettels does not
   replace writing transitions — the spine remains the only authority for transitions
   and final prose.
8. **`placed:` date field** ([grk's overlay](#how-placed-is-stored)) — **default: no** in v1; dated notes and
   git history already record when; revisit if "when was this placed" becomes a real
   query.
9. **Hostless folds** — **default:** valid only in sections with zero active anchors
   (today's two intro folds); elsewhere a warning on existing records and a refusal on
   new typed writes.
10. **`host:: +stem` capture shorthand** — **default: not in v1**; plain stem/wikilink
    values work today; extending `decisions:record-plus-names-a-sibling` to field
    values is a separate small decision if wanted.
11. **Ordinary record walks adopt narrative order?** — **default: no** (cdx): walk
    behavior stays as-is; narrative order lives in tracks, cues, and the cabinet.

## Out of scope

These are explicitly deferred.

Compiled multi-file manuscripts and reading editions (reopen: book scale); prose
snapshots/versioning and agent proofreading proposals (they came from the superseded
`^better-prose-notes` — file separately if still wanted); AI prose generation;
automatic coverage inference (software cannot reliably infer that an idea was
*expressed*, only that Bryan said so); multi-spine albums or one record feeding many
drafts; publication/export automation; write-back from any generated page.

## Records to write at planning time

- **Decision:** prose albums bind an album to one author-owned prose note; bob writes
  zero bytes into prose notes (supersedes nothing; complements
  `prose-notes-are-owned-prose`).
- **Decision:** placement facts (`role`, `host`, `placement`, `order`) live on the
  record; narrative order supersedes the November "no order field" ruling with the
  [rationale above](#open-questions).
- **Glossary:** Prose Album (alias: zettel album, zettel record); possibly Beat/Host
  if the planner keeps that vocabulary.

## Inputs and sources

Lead researcher consolidation · 2026-12-13 · covers `bob.md#^zettel-albums`.

Inputs: five independent swarm reports in this directory (`zettel_albums__cdx.md`,
`zettel_albums__cld.md`, `zettel_albums__grk.md`, `zettel_albums__mus.md`,
`zettel_albums__gem.md`), plus my own verification pass over the live vault, the
bob-cli source, the decisions roster, and the November prior research this design
partly reverses.

- The five swarm reports in this directory (each lists its own primary evidence; cld
  and gem additionally ran sandboxed prototypes — schema application on a copied album,
  and a lossless split/rejoin test).
- My verification: read-only greps over `~/bob/sase_blog_zettel/` and
  `sase_blog_contents.md` (status distribution, arrow-line count, fold-host notes,
  headings); bob-cli source at `6ba4b8b79` (`src/native/albums/mod.rs` frontmatter key
  macro, `src/native/records/schema.rs:1488` status-default refusal).
- Decisions read in full: `prose-notes-are-owned-prose`,
  `album-tracks-are-stored-projections`, `cabinets-absorb-catalogs-at-render-time`,
  `album-subtracks-nest-by-choice-parent`; roster scanned for the rest cited above.
- Prior research: `research:202611/sase_blog_drafting_in_records/…__final.md` (order
  authority, placed-on-paste workflow, "no order field" ruling this design reverses).
