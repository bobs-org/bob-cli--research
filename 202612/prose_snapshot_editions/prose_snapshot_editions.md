# Prose note snapshots: archive the writing first, then file the reading edition

> **Research query:** What is the best way to implement prose note snapshots (the
> `^prose-note-snapshots` task in `~/bob/bob.md`) so that the feature is intuitive,
> reliable, and beautiful? Is the plan a good idea in general, and would you take a
> different approach? Clearly call out any justified adjustments to the requirements, and
> end with a recommended solution.

![Infographic of the proposed prose note snapshots design. Archive first: save and freeze once, keep verbatim Markdown plus a manifest in .bob/prose-snapshots/, then optionally render a PDF reading edition from the same frozen bytes. Two outcomes: the default snapshot plus reading task (archive, PDF, reference, and task) or a Markdown-only checkpoint (archive only). A proposed Snapshots cabinet shows v3, 4h ago, +4 words, joining new archives with existing editions.](prose_snapshot_editions_infographic.png)

## Bottom line

**Verdict: BUILD.** [All five researchers](#the-five-reports) (`cdx`, `cld`, `grk`,
`mus`, `gem`) independently said build, and the vault proves the demand: Bryan ran this
exact loop by hand three times in 36 hours (`ref/notes/sase_blog_contents_261212.md`,
`_261213.md`, `_261213__v2.md` — 16, 9, and 2 Highlights comments), and the live draft
sits exactly four words past the last reading. The feature is not "never lose text"
(vault git already does that); it is a **chosen version**: a named, immutable copy of the
prose with an optional reading edition attached, discoverable from the Prose Card.

**[Recommended solution](#recommended-design).** Add `bob prose snapshot NOTE`, a single
atomic writer that:

1. saves the editor buffer and freezes the note bytes once;
2. writes a write-once archive — verbatim `original.md` plus a small manifest — under
   [`.bob/prose-snapshots/`](#storage-layout); and
3. by default renders the Highlights PDF *from those frozen bytes* and files the
   reference note and reading task through the existing `ref create` intake, auto-handling
   the same-day `__vN` reread so `-f reread` is never user-facing.

A visible, non-default ["Markdown only"](#the-opt-out) choice stops after step 2 (~50 ms,
no PDF, no ref, no task). A derived [**Snapshots** cabinet](#the-sheet-and-the-cabinet)
on the Prose Card joins the archive with `ref/notes/` editions by `source_note`, so the
three existing December editions appear on day one. `=` opens a real Prose species editor
(Title, Summary, Lives under, Section numbers, plus a Snapshot action row), with `gs` and
a cabinet `＋ Snapshot` button as direct doors. Ship `NoteKind::Prose` PDF treatment and
the footnote fix [in the same epic](#pdf-quality-rides-along) so the next proofread of
the blog post prints properly.

## Is this a good idea

Yes — with the mechanism corrected. The idea is right and already proven by hand use. But
the task's literal mechanics ("runs `bob ref create` … and stores a copy") would,
implemented naively, hit five traps the swarm independently converged on:

1. **Copy-after-create races the author.** Running `ref create` against the live note
   and then copying the file can capture two different versions (cdx, cld, gem).
2. **The existing source store is not the archive.** `source.md` is projected pandoc
   input, write-once but unreadable and unrestorable
   ([verified](#facts-verified-directly); cdx, grk, gem).
3. **A taskless open reference is a standing defect.** It trips
   `open_ref_without_task` on every scan and misclassifies to V1 — "skip the ref task"
   must not mean "mint a ref with no task" (grk, gem;
   `decisions:reference-parent-is-projected-eagerly`).
4. **`=` is not free real estate.** It is the species-editor key, and the Prose editor
   doesn't exist yet; a bare `=`-chord on a title-less prose note would type into the
   title field (cld, gem; `decisions:card-editors-cover-authored-type-fields`).
5. **A stored `## Snapshots` section is forbidden.** Prose notes are author-owned;
   bob adds no structure. The cabinet must be derived, like Outline and Prose
   (`decisions:prose-notes-are-owned-prose`,
   `decisions:cabinets-absorb-catalogs-at-render-time`). This rules out mus's
   stored-catalog variant.

## Adjusted requirements

Every departure from the task is called out here.

| Task requirement | Disposition |
| --- | --- |
| Runs `bob ref create` … and stores a copy | **Reversed and wrapped.** Archive first; render from frozen bytes; one atomic CLI owner (`bob prose snapshot`), not plugin orchestration of two writes. |
| `-f reread` if necessary | **Automated.** The wrapper detects the same-day hit and passes `-f reread` itself; force grammar never appears in the UI. |
| "a snapshot directory" | **Made specific:** hidden write-once `.bob/prose-snapshots/`, excluded, synced, digest-verified. Not a visible folder, not the projected source store. |
| Option to NOT create a ref task (non-default) | **Clarified:** "Markdown only" — no PDF, no ref note, no task, no intake. Not a taskless reference. |
| New ability on prose card editors via `=` | **Kept, but requires building the Prose `=` editor first** (`props_prose_contract_v1`: Title, Summary, Lives under, Section numbers + Snapshot action row), closing the prose half of the `prose-notebook-contracts` deferral. Direct doors added: `gs`, cabinet `＋ Snapshot`, Command Palette/Mode. The existing "Snapshot note to Highlights" command reroutes to the same sheet (two different "snapshot" commands would be a trap — cld). |
| "Snapshots" cabinet on prose cards | **Kept, derived** (no stored callout), and **unified**: joins the archive with `ref/notes/` editions by `source_note`/stem so the Dec 12–13 history appears on day 1 (gem). Placed above Outline so `--` keeps opening Outline (gem rank 58; cld concurs; overrides grk's placement). |
| Parallel with `bob-cli-x5` | **Corrected to `bob-cli-xs`** (verified). Concrete serialization points in [Working alongside Prose Albums](#working-alongside-prose-albums). |
| — (added) | Optional one-line label; word count + delta per row (cld); derived display ordinal; sticky reading-task parent (latest edition's parent, else the existing resolver); `NoteKind::Prose` PDF masthead + footnote fix; one-time backfill of v1–v3 original bytes from git (cld verified all three hashes match vault commits); terminal `bob ref create` on a prose note also archives original bytes so one history exists regardless of entry point. |
| — (dropped from v1) | In-place restore (later: preview diff + safety snapshot first), autosnapshot-on-save (git is the autosave), pruning/retention, taskless open refs, snapshot deletion, agent proofreading (Highlights comments + follow-up tasks already do this). |

## Recommended design

### One gesture, one order, two outcomes

```mermaid
---
title: "What does one snapshot gesture write, and in what order?"
accTitle: "Prose snapshot archive-first flow"
accDescr: "A snapshot gesture freezes the note bytes once, writes the write-once archive first, then optionally renders the PDF and files the reference and reading task through the existing intake; a render failure still leaves the archived version."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 250
---
flowchart TD
  TRIG["`**Snapshot gesture**<br/>= editor action, gs, cabinet, or CLI`"]
  FREEZE["`**Freeze the bytes once**<br/>save buffer, read note, record digest`"]
  ARCH["`**Write-once archive**<br/>original.md + manifest under .bob/`"]
  MODE{{"`**Create a reading task?**`"}}
  RENDER["`**Render PDF from frozen bytes**<br/>auto same-day __vN reread`"]
  FILE["`**Existing reference intake**<br/>ref note + reading task filed`"]
  FAIL["`**Render or intake failure**<br/>version already safe · Retry offered`"]
  CAB["`**Snapshots cabinet row**<br/>archive joined with reading state`"]
  TRIG ==> FREEZE
  FREEZE ==> ARCH
  ARCH --> MODE
  MODE -->|"Yes (default · Enter)"| RENDER
  RENDER -->|"PDF verified"| FILE
  FILE --> CAB
  MODE -.->|"No (Shift+Enter / -m)"| CAB
  RENDER -.->|"failure"| FAIL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class TRIG,FREEZE,RENDER,FILE focus
  class MODE decision
  class ARCH,CAB outcome
  class FAIL risk
```

*Every snapshot writes the archive before anything else, so a reading-edition failure
can never lose the version; solid arrows are the default path, dashed arrows are the
opt-out and failure paths, and both branches converge on one cabinet row.* (Rendered
with `@mermaid-js/mermaid-cli@12.0.0` under the PDF config: 731.7 × 1108 px, fit
80.6%.)

### Storage layout

```text
.bob/prose-snapshots/<note-stem>/<snapshot-stem>/
    original.md      exact authored bytes, written once, verified by digest
    snapshot.json    schema version, stem, captured (with offset), label, words,
                     sha256, host, mode, ref stem when a reading edition exists
```

`<snapshot-stem>` reuses `ref create`'s `<stem>_<YYMMDD>[__vN]` [convention](#naming) and is
allocated across *both* the archive and `ref/`/`lib/`/`xlib/` (gem), so a full
snapshot's archive, ref note, and PDF share one name. No new identity key is written
into the live note (rejecting cdx's lazy `prose_id`): renames are followed by the
existing rename hooks moving the folder, with cld's fallback — re-join by `created`
stamp only when the old path is gone and exactly one note matches. Cross-host
same-stem collisions are disambiguated by content digest and reported by a doctor
check, never silently merged.

### CLI surface

Exact spellings settle at plan time under `cli_rules.md`.

- **`bob prose snapshot NOTE`** — the single atomic writer. Options: `-l/--label TEXT`
  (optional, one line); `-m/--markdown-only`; `-P/--parent NOTE` (full mode; default
  sticky: the latest edition's parent — today that keeps `sase_blog_v1_draft` even on
  a new day, where bare `ref create` would silently fall back to `sase_blog`);
  `-f/--format human|json`. Follow the prose-verb convention of preview-by-default
  with `-w/--write` (matching `extract`/`inline`), and give the write path a versioned
  JSON result (snapshot identity, digest, mode, ref/task identity, queue/sync state) —
  today's `ref create -j` is dry-run-only, so the editor has no mutation contract
  without this.
- **`bob prose snapshots [NOTE]`** — read-only unified inventory (archive +
  `ref/notes/` joined by `source_note`), rows typed `full` / `markdown_only` /
  `ref_only` (legacy).
- **`bob prose snapshots diff NOTE [A] [B]`** — compare archived versions or a version
  against the live note, from `original.md` bytes, never PDF text or projections
  ([phase 4](#phasing); the `similar` crate is already a dependency — cld).
- **Additive `editions[]`/`snapshots[]` in `bob prose outline -f json`** so the Prose
  Card paints from the cache it already warms on open/save (~8 ms measured by cld) and
  never spawns bob from a paint callback. The richer `bob prose snapshots` JSON serves
  terminals and agents.
- Guards: refuse non-prose targets and failed buffer saves; an unchanged digest never
  mints an empty version (offer the existing one; "Create another reading edition"
  stays an explicit path); duplicate requests (double-click, lost response, retry)
  resolve to the one existing snapshot and at most one reading task.

### The sheet and the cabinet

This is the beauty budget.

The sheet opens from any door with the label field focused, shows the dry-run truth
before commit — next version, word delta since the last version, the resolved parent,
same-day `__vN` when applicable — and makes the two outcomes two buttons, not a
hidden flag: **Enter · Snapshot + reading task** / **Shift+Enter · Markdown only**,
each with one line of plain-language consequence text. Toast sequence for the default
mode: `v4 kept` almost immediately, then `v4 ready to read` when the PDF lands (a
render of the post took 5–7 s on athena — cld); on failure, `v4 kept · reading copy
failed`, with Retry. `Esc`/`q`/`Ctrl+[` back out per
`decisions:q-and-ctrl-bracket-mirror-esc`.

The cabinet is a quiet folio, not a dashboard: closed header carries the count, the
latest version's age, and the drift since it (`v3 · 4h ago · +4 words`); open rows
show ordinal + date (label when present), word count and delta, and a reading chip
(`✓ 9 notes`, `○ to read`, `md only`) that opens the reference where the Highlights
comments live; the primary row opens the read-only version sheet (Full text /
Changes-since / Changes-in, copy/export). Newest first, small recent set with "Show
older", no inner scroller, mounts only when at least one snapshot exists, rank above
Outline so every existing rung and `--` keep their meaning. Diff display ignores
bob-owned section renumbering and labels changes by section (cld's two rules that make
a prose diff readable).

### PDF quality rides along

`NoteKind::Prose` in `note_snapshot`: `PROSE` kicker, `summary:` as the dek, no
synthetic `# Content` heading, and the footnote fix (today the post's footnotes print
as a run-on `\[1\]: TODO…` paragraph — reproduced and filed as `bob-cli-87` by cld).
This lands even if every UI phase slips and makes the next real proofread better. Cue
`→ [[…]]` arrow-line omission is **not** worth building here: `bob-cli-xs.13` retires
those lines from the post anyway; revisit only if xs.13 slips past the next proofread.

### Reliability contract

Condensed; the plan should turn these into tests.

| Situation | Required outcome |
| --- | --- |
| Buffer save fails | Nothing written; never archive stale disk bytes as success |
| Note edited after freeze | Archive keeps frozen bytes; live note untouched; PDF matches archive |
| Render/intake fails | Version kept; typed failure + Retry from the same frozen input |
| Double-click / retry after lost response | One version, at most one reading task |
| Archive write unverifiable | No success claimed, no reading task created |
| Intake must queue (locks/offline) | Honest `waiting to file` state; no invented ref/task link |
| Unchanged content | No new version; existing one offered |
| Note renamed/moved | History follows (rename hooks; `created`-stamp re-join fallback) |
| Archive file missing/corrupt on this host | `unavailable on this device` / `damaged`; never silently repaired from the live note |
| Ref later renamed/deleted | Archive intact; association followed or shown missing |

## How the lead resolved the four real disagreements

### Order of operations

**R1 — archive first (cdx, cld) over render first (gem) or no archive mode (grk v1).**

The snapshot's promise is "the version is kept." So: freeze bytes → publish the
write-once archive → *then* render the PDF **from the frozen bytes** → file through
existing intake. A failed XeLaTeX run leaves a valid version with a Retry that reuses
the same frozen input; typing during the render changes neither the version nor the
PDF. gem's "render before any vault write" ordering loses the checkpoint exactly when
the pipeline is flakiest; grk's v1 (no raw archive for a standalone checkpoint, PDF
always) pays 5–15 s of XeLaTeX for every save point, which mus's cost argument
correctly kills. This requires one new seam: the create/render path must accept frozen
source bytes plus note identity instead of re-reading the live note (the
`source_markdown`/`SourceStore` planning seam in `note_snapshot/plan.rs` is the right
starting point — cdx).

### Storage location

**R2 — where the bytes live: hidden `.bob/prose-snapshots/` (cdx, cld) over a visible
`prose_snapshots/` folder (gem) or a sibling dir with stored catalog (mus).**

This was the sharpest conflict. The visible folder buys Obsidian tabs, split-pane
yank, and mobile; the [hidden store](#storage-layout) buys immutability. Immutability wins, because it is
the product:

- `alwaysUpdateLinks: true` is on, and gem itself concedes Obsidian may rewrite
  wikilinks inside `userIgnoreFilters` folders on a rename. bob's own cross-note link
  rewriters (`ref rename`, prose format) add a second writer class. "Detected as
  edited" (gem's `body_sha256` mitigation) is not "preserved."
- `.bob` is already excluded from every bob walker **on every installed version** —
  no release-train skew window. A new visible folder leaks into older hosts' walkers,
  Quick Switcher, backlinks (~80 links in the post today), and search until every
  host upgrades.
- Git sync already covers `.bob/**/*.md` ([verified](#facts-verified-directly)); one
  `.gitignore` line covers the manifests. The write-once contract mirrors
  `decisions:reference-sources-are-preserved-write-once`.

The ergonomic cost is real and must be paid back in v1: a read-only **version sheet**
(cld's design) with Full text rendered in the reading font, select/copy, and
Copy/Export Markdown. "Materialize as a scratch note in a split pane" can come later
if the sheet proves insufficient.

### The opt-out

**R3 — "Markdown only" (cdx, cld, gem, mus) over "reading task born done" (grk); default
stays "create a reading task" (rejecting mus's inversion).**

The task is explicit that the ref task is the default, and the observed behavior
(three editions, all read same-day) confirms it — mus's inverted default is rejected.
For the non-default path, "Markdown only" is the honest object: instant, no PDF, no
reference, no task, no intake, nothing for `ref scan` to trip on. grk's
task-born-done variant still pays the render and files a reference Bryan said he
didn't want to be nagged to read; keep it in the back pocket only if Bryan later asks
for "a PDF with no reading commitment" (cdx reached the same conclusion). The control
stays visible in the sheet, re-defaults to checked on every open, and the button
renames itself so the outcome is never ambiguous.

### Naming

**R4 — dated stems stay canonical (grk, gem); the ordinal is display-only (cld's insight,
demoted from file identity).**

cld is right that `_261213__v2` ("second reading of Dec 13") will be misread as "v2 of
the post" (it is actually the third version). But minting a parallel `v1/v2/v3` file
scheme would fight the reference engine, the three already-filed editions, and
`decisions:reference-ids-follow-file-stems`. Resolution: file identity keeps the dated
stems; the cabinet and sheet display a **derived** global ordinal (v1…vN, computed by
capture order) next to the date. Nothing stores the ordinal, so cross-host sync can
never corrupt it.

## What not to build

Unanimous or lead-resolved:

- A second general-purpose VCS, branch graphs, or git tags as the UX (git stays the
  invisible autosave layer; Scrivener/Google Docs named-versions is the right analogy
  — three reports cite it).
- A stored `## Snapshots` catalog or any byte written into the live prose note
  (rejects part of mus; `decisions:prose-notes-are-owned-prose`).
- A taskless open v2 reference, or `--no-task` on `bob ref create` (permanent scan
  defect; Mac Bob Refs breakage).
- A new live-note identity key (`prose_id`) — rejects part of cdx; rename handling
  covers the need without touching authored frontmatter.
- Autosnapshots, retention/pruning, deletion, in-place restore in v1.
- Snapshot copies filed as rereads of each other (`earlier:` lineage answers "which
  reading is next", not "what did v2 say" — mus).

## Working alongside Prose Albums

The Prose Albums epic, `bob-cli-xs`, is live now — verified IN_PROGRESS.

All bob-cli work (archive store, `prose snapshot`/`snapshots`, outline `editions[]`,
`NoteKind::Prose`, props contract) and all *new* plugin fragments develop and test in
parallel.

Three serialization points (gem's overlap map, spot-checked against the
epic's phases): wire the cabinet registry entries **after xs.7** (Beats cabinet edits
the same registry/defaults files); add `gs` to `obsidian_vimrc.md` and deploy via
`bob plugins sync` **after xs.10** (which claims `gb`); settle glossary/memory
**after xs.13**. And the ideal first live use, flagged independently by cld and gem:
take a **Markdown-only checkpoint immediately before xs.13 retires the 71 arrow lines
from `sase_blog_contents.md`** — a large automated edit, a version worth keeping,
nothing new to read. [The integration-gates diagram](#figure-albums-integration-gates)
separates work that can proceed in parallel from the steps that wait on xs.7, xs.10, and
xs.13, and places the checkpoint just before xs.13.

<div id="figure-albums-integration-gates">

```mermaid
---
title: "Proposed snapshots: what must wait?"
accTitle: "Snapshot integration gates alongside the Prose Albums epic"
accDescr: "Core and new plugin fragments develop in parallel. Cabinet wiring waits for xs.7; shortcut and deployment wait for xs.10. A Markdown-only checkpoint precedes xs.13 arrow-line retirement, and memory settles afterward."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 150
    padding: 10
---
flowchart LR
  subgraph GATE13["Prose Albums epic · xs.13 gate"]
    direction LR
    KEEP["`**Markdown-only checkpoint**<br/>Blog draft`"]
    XS13["`**xs.13**<br/>Retire 71 arrow lines`"]
    MEMORY["`**Settle memory**<br/>Glossary + decisions`"]
    KEEP -.->|"just before"| XS13
    XS13 -.->|"before"| MEMORY
  end
  subgraph GATE10["Prose Albums epic · xs.10 gate"]
    direction LR
    XS10["`**xs.10**<br/>gb shortcut`"]
    DEPLOY["`**Add gs + deploy**<br/>bob plugins sync`"]
    XS10 -.->|"before"| DEPLOY
  end
  subgraph GATE7["Prose Albums epic · xs.7 gate"]
    direction LR
    XS7["`**xs.7**<br/>Beats cabinet`"]
    WIRE["`**Cabinet wiring**<br/>Shared registry entries`"]
    XS7 -.->|"before"| WIRE
  end
  WORK["`**Core + new plugins**<br/>Develop in parallel`"]
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class XS7,XS10,XS13 focus
  class WORK,WIRE,DEPLOY,KEEP,MEMORY outcome
  class WORK,WIRE,DEPLOY,KEEP,MEMORY proposed
  style GATE7 fill:none,stroke:#3B78C2
  style GATE10 fill:none,stroke:#3B78C2
  style GATE13 fill:none,stroke:#3B78C2
```

_Develop in parallel; arrows mark integration prerequisites, including a Markdown-only checkpoint immediately before xs.13 retires arrow lines._

</div>

## Phasing

1. **bob-cli core (parallel with xs):** `.bob/prose-snapshots` store + the one
   `.gitignore` manifest line; freeze/archive engine; render-from-frozen-bytes seam
   into `ref create`; `bob prose snapshot` (both modes, sticky parent, auto reread,
   versioned write JSON); `bob prose snapshots`; additive outline `editions[]`;
   archive-bytes write inside `ref create`'s prose-note route; doctor checks;
   `NoteKind::Prose` + footnote fix. All additive — no `!`, no version/changelog edits
   (`decisions:bob-cli-releases-ride-a-daily-train`).
2. **bob-plugins (parallel except deploy):** Prose `=` editor
   (`props_prose_contract_v1`), Prose Snapshot Sheet, toasts, `gs` handler, cached
   snapshots service.
3. **Cabinet + version sheet (wire after xs.7/xs.10):** derived Snapshots cabinet
   above Outline; read-only version sheet with Full text + copy/export.
4. **Compare + backfill:** `snapshots diff` + sheet Changes-since/Changes-in views;
   one-time import of v1–v3 original bytes from vault git (hash-verified).
5. **Acceptance + memory (after xs.13):** live-vault acceptance on the real post
   (history shows all editions; forced render failure keeps the version; typing during
   render changes nothing; `--` still opens Outline; works from the Mac — only 1 of
   the 16 existing note PDFs was made there, so test that path); then the
   [memory writes](#governing-decisions-and-memory-work).

Acceptance has a hard deadline flavor: the blog post targets a January launch, so
phase 1's PDF fixes and the checkpoint-before-xs.13 moment are the two
schedule-sensitive pieces; everything else must never block the writing.

## Open questions

Each comes with a recommended default.

1. **[Opt-out semantics](#the-opt-out)** — Markdown-only checkpoint, or grk's
   PDF-with-task-born-done? **Default: Markdown-only.** Add the third mode later only if
   Bryan asks for taskless PDFs.
2. **[Storage](#storage-location)** — hidden `.bob/prose-snapshots/` vs visible excluded
   folder? **Default: hidden**, with the read-only version sheet; revisit only if
   split-pane / mobile reading of old drafts is genuinely missed in practice.
3. **Cabinet noun** — **Default: "Snapshots"** (task language, Scrivener word);
   "edition" stays the glossary gloss.
4. **[Display ordinal](#naming)** — show derived `vN` beside dates? **Default: yes**,
   display-only, never stored or in filenames.
5. **Prose `=` editor scope** — ship full `props_prose_contract_v1` here?
   **Default: yes** (small: all four setting stages exist; closes a tracked deferral
   and fixes the missing-title `=` trap).
6. **Direct key** — **Default: `gs`** (verified free; sits beside `gy`, future `gb`).
7. **CLI write semantics** — **Default: preview-by-default + `-w`**, matching the
   prose verb family; the plugin always runs dry-run → write.
8. **Backfill v1–v3 from git** — **Default: yes** (cheap, proven recoverable,
   completes the history and the digest story).
9. **Terminal `ref create` on prose notes archives bytes too** — **Default: yes.**
10. **Offer to cancel a superseded unread reading task when re-snapshotting**
    (cld) — **Default: defer post-v1**, then offer off-by-default.

## Inputs and verification

### The five reports

Peer reports, read via `sase artifact read` and consolidated here:

| Suffix | Thesis | Standout contribution |
| --- | --- | --- |
| `__cdx` | Immutable Markdown snapshot first; reading copy is a linked output | Failure/idempotency contract; found `ref create -j` requires `-d` |
| `__cld` | Version first, reading copy from saved bytes; "what changed since" | Live-vault forensics: recovered v1–v3 bytes from git by hash; found the footnote print bug (filed `bob-cli-87`); found the `=` missing-title trap |
| `__grk` | A snapshot *is* a reference edition; don't build a second system | `original.md` beside projected `source.md`; `NoteKind::Prose`; no-task = task born done |
| `__mus` | Cheap local freezes; reading is opt-in | The cost argument: a checkpoint must not pay the XeLaTeX pipeline |
| `__gem` | Two modes, one atomic CLI writer; unified cabinet | Deepest code citations; legacy-edition unification; `bob-cli-xs` file-level overlap map |

### Facts verified directly

Facts the lead re-verified directly during consolidation (not taken on trust):

- The three `ref/notes/sase_blog_contents_*` editions carry `source_note:`, sticky
  `parent: "[[sase_blog_v1_draft]]"` (the live note's `parent:` is `sase_blog`),
  `status: read`, highlight counts, and `earlier:` lineage on the `__v2` reread.
- `.bob/ref-sources/notes/..._261213__v2--*/source.md` is **projected pandoc input**
  (`bob-snapshot: true`, `# Content {#snapshot-content}`, `I\'ve`, escaped
  punctuation) — it cannot restore or diff the authored note.
- `src/native.rs`: `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` is
  `[".bob", ".git", ".obsidian", "_conflicts", "_generated", "_templates"]` — `.bob`
  is already excluded from every walker on every host; a new visible folder would not
  be until a release-train upgrade lands everywhere.
- `note_snapshot/classify.rs`: `NoteKind` has no `Prose` variant; prose notes render
  as `Ordinary` with a `NOTE` kicker.
- `create.rs`: `-j/--json` on `bob ref create` `requires("dry-run")` — the editor
  needs a real write-result contract.
- `props/editor_coverage.rs`: every `props.prose` key is
  `Coverage::Deferred("prose-notebook-contracts")` — the Prose Card has no species
  `=` editor today; `=` opens the generic YAML Property Editor focused on `title`.
- Vault `.gitignore` ignores everything, then `!*/` + `!*.md`: archived `.md` under
  `.bob/prose-snapshots/` would sync via git **today**; only one new line
  (`!/.bob/prose-snapshots/**/*.json`) is needed for manifests. `.bob/themes/` and
  `.bob/relations/` already set the vault-synced-`.bob`-data precedent.
- `~/bob/.obsidian/app.json`: `alwaysUpdateLinks: true`, and `userIgnoreFilters`
  covers `done/`, `ref_history/`, etc. `gs` is unbound in `obsidian_vimrc.md`.
- **The task's `bob-cli-x5` is a typo for `bob-cli-xs`.** Verified via beads:
  `bob-cli-x5` is a Bob Refs ⌘P picker task; `bob-cli-xs` is the live Prose Albums
  epic (from `^zettel-albums`), currently IN_PROGRESS with phases xs.3–xs.13 running.

## Governing decisions and memory work

Binding records for the plan (roster read; strands read where load-bearing):

- `decisions:prose-notes-are-owned-prose`
- `decisions:cabinets-absorb-catalogs-at-render-time`
- `decisions:card-editors-cover-authored-type-fields`
- `decisions:reference-parent-is-projected-eagerly`
- `decisions:reference-sources-are-preserved-write-once` (extended, not replaced)
- `decisions:references-are-ingested-at-birth`
- `decisions:reference-ids-follow-file-stems`
- `decisions:reference-renames-keep-identity`
- `decisions:open-pdf-writes-are-coordinated`
- `decisions:code-copy-reads-render-time-catalog` (same lesson: never re-parse
  projections)
- `decisions:q-and-ctrl-bracket-mirror-esc`
- `decisions:tree-notes-walk-sibling-rings` (archive must stay out of sibling rings)
- `decisions:mac-capture-is-a-thin-client`
- `decisions:bob-cli-releases-ride-a-daily-train`
- `decisions:decision-rules-are-read-at-planning-time`

The plan should request (via the memory-write authorization flow): one new decision
record ("prose snapshots are archive-first editions: verbatim bytes write-once under
`.bob/`, reading editions optional and derived, zero bytes written into the prose
note"), a `glossary:prose-snapshot` entry (alias: prose edition), and updates to the
Prose Card and Cabinet glossary entries — settled after xs.13 per
[Working alongside Prose Albums](#working-alongside-prose-albums).

## Provenance and limits

**Task:** `~/bob/bob.md#^prose-note-snapshots` · Lead consolidation of five independent
reports (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`) plus the lead's own verification
pass · 2026-12-13.

Consolidated from [the five swarm reports](#the-five-reports) (moved beside this file as
`prose_snapshot_editions__{cdx,cld,grk,mus,gem}.md`; grk's rendered figures remain in
`prose_note_snapshots__grk_assets/`). No researcher read another's report. Conflicts
were [resolved by the lead](#how-the-lead-resolved-the-four-real-disagreements); notable
rejected minority positions: mus's inverted default and stored catalog, gem's visible
storage folder and render-first ordering, grk's below-Outline cabinet rank and
no-checkpoint v1, cdx's live-note `prose_id`. cld's word counts, git-hash recovery,
render timings, and the footnote repro were accepted as that report's direct
measurements; nothing here was prototyped in Obsidian, and no performance number in this
report is a new measurement. The archive-first flow figure under
[Recommended design](#recommended-design) was rendered and visually reviewed under the
Highlights PDF config during the lead's consolidation turn.
