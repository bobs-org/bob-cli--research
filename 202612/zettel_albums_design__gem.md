# Prose Albums: Designing Album-Driven Writing Workbenches for Bob (`^zettel-albums`)

> **Verdict:** **Build — with two major architectural pivots.** The core goal of `^zettel-albums` (binding a writing album like `[[sase_blog_zettel]]` to its target prose note `[[sase_blog_contents]]` with first-class anchor/fold support and in-prose placement triage) is genuinely high-leverage and solves real, measurable friction in Bryan's vault. However, the draft task's **generated `<prose>/<section>.md` file tree** and **overloaded single `status` field** would break `[[sase_blog_contents]]` immediately and violate Bob's strongest architectural guarantees (`decisions:prose-notes-are-owned-prose`, `decisions:cabinets-absorb-catalogs-at-render-time`). Keep the prose note **100% author-owned**, separate **writing lifecycle (`status`)** from **persistent beat structure (`role`, `host`, `placement`, `order`)**, bind them via a top-level **`prose:`** key ("**Prose Album**"), and surface ordered anchor→fold cues through a **passive Obsidian workbench** (Prose Card cabinet, collapsible Live Preview section strip, and `Ctrl+Shift+P` keyboard Cues modal) plus **narrative-ordered Album Tracks and Highlights PDF editions** — reusing existing `bob prose extract`/`inline` (`Ctrl+Shift+E`) whenever isolated per-section file drafting is wanted.

---

## 1. Evidence from the Live Vault (`sase_blog_zettel` & `sase_blog_contents`)

Before critiquing or designing anything, we audited all **75 records** in `~/bob/sase_blog_zettel/`, the album schema in `~/bob/sase_blog_zettel.md`, the manuscript in `~/bob/sase_blog_contents.md`, its generated tracks under `~/bob/sase_blog_zettel/tracks/`, and the active drafting project `~/bob/sase_blog_v1_draft.md`. Six empirical facts directly shape this design:

1. **Zero records are marked `placed` even though two sections are already drafted.**
   - Current record distribution across the 75 files: **20 `anchor`**, **51 `fold`**, **3 `cut`**, **1 `seed`**, and **0 `placed`** (`0 later`).
   - Sections `## 6. What's left for Software Engineers?` and `## 7. Conclusion` in `sase_blog_contents.md` are already drafted and proofread through Highlights (`ref/notes/sase_blog_contents_261213__v2`), yet their 5 underlying records (`swes_only_build_factories_now`, `monorepo_tools_are_trending`, `recursive_sase_improvement`, `tree_shaker_not_a_jelly_maker`, `out_of_tokens`) still read `status: anchor` / `status: fold`. Marking them `placed` today requires leaving the prose note 5 times *and* permanently destroys their anchor/fold identity.

2. **The anchor→fold graph is real, clean, and currently trapped in unstructured `## Notes` prose.**
   - **49 of 51 folds** link to a single same-album `anchor` inside dated `## Notes` bullets (`📎 Fold → [[sase_blog_zettel/sase_is_a_meta_harness|SASE Is a Meta-Harness]]`).
   - **0 folds** point to another fold (the hierarchy is strictly 2-level: anchor → folds, no fold chains).
   - **2 of 51 folds** (`inspired_by_the_sase_paper`, `swes_build_the_software_factory` in `intro`) have **no host anchor** because `intro` has **zero anchors** — they fold directly into the opening preamble frame. This proves `role: fold` **cannot** be inferred solely from `host != null`.
   - Every anchor manually mirrors a `Carries: [[...]]` bullet in `## Notes` that repeatedly drifted out of sync (e.g., `out_of_tokens.md` and `sase_is_a_meta_harness.md` both carry explicit *"Stale carry / Reconciled from the folds' own Fold verdict notes"* repair entries).

3. **The prose manuscript currently holds 71 hand-maintained cue lines inside its body.**
   - `sase_blog_contents.md` contains **71** hand-typed `→ [[sase_blog_zettel/...]]` lines (every non-cut, non-seed record) arranged in manual anchor→fold indentation trees.
   - These lines pollute the manuscript during whole-post Highlights PDF proofreading (`bob ref create sase_blog_contents`) and drift whenever records move, get cut, or change hosts.

4. **Album section choices and real prose headings diverge in three completely natural ways.**

| Album `section` key | Album choice label | Actual heading in `sase_blog_contents.md` | Alignment |
| --- | --- | --- | --- |
| `intro` | `🪝 Intro` | *(unnumbered preamble — no heading)* | **Preamble (no H2)** |
| `what` | `🧱 What is SASE?` | `## 1. What is SASE?` | Exact (after stripping emoji + number) |
| `how_i_use_sase` | `🔍 How I use SASE` | `## 2. How I use SASE` | Exact |
| `abstractions` | `🧩 SASE's Abstractions` | `## 3. SASE's Abstractions` *(has `TODO` intro body!)* | Exact, **umbrella intro** |
| `macros`, `memory`, `gate`, `plan`, `project`, `automation`, `tui` | *(7 child choices)* | `### 3.1`, `3.2`, `3.4`, `3.5`, `3.6`, `3.7`, `3.8` | Exact (case-insensitive) |
| `turn` | `🔁 Turn, Session, Clan, Tribe` | `### 3.3 Turn < Session < Clan < Tribe` | **Wording evolved** |
| `not_ready` | `🛑 Why SASE is still NOT ready?` | `## 4. Why SASE is still NOT ready?` | Exact |
| `future` | `🔮 Future Work` | `## 5. Future work` | Exact (case-insensitive) |
| `close` | `🏁 Conclusion` | `## 6. What's left for Software Engineers?` **and** `## 7. Conclusion` | **Split into 2 H2s** |

   Twelve of fifteen sections match automatically by normalized title (`strip emoji → strip bob prose N6 number → fold whitespace & case`), while three (`intro`, `turn`, `close`) prove that real writing cannot be forced into a rigid 1:1 album-choice-to-heading straitjacket.

5. **Narrative beat order diverges from alphabetical order in 4 of 5 multi-anchor sections.**
   - `what`: `SASE Is a Meta-Harness` → `Mayor vs Cockpit` *(alphabetical reverses them)*
   - `how_i_use_sase`: `Research Swarms` → `Example: Bob Project Cancellation Fix` *(alphabetical reverses them)*
   - `not_ready`: `SASE is Too Complex` → `AI Slop` *(alphabetical reverses them)*
   - `tui`: `Why a TUI?` → `The Prompt Composer` *(alphabetical reverses them)*
   - `close`: `SWEs Only Build Factories Now` → `Tree Shaker Not a Jelly Maker` → `Out of Tokens` *(alphabetical puts the closing ask first!)*
   - Today's generated section track (`sase_blog_zettel/tracks/section/what.md`) prints `SASE Is a Meta-Harness` as item **#9** while scattering its 5 folds across items #1, #2, #6, #7, and #11 — with cut `Interfaces` sitting at #3.

6. **Bryan's own vault highlights already articulated the core design principle.**
   - In `~/bob/ref/chat/sase_blog_drafting_in_records.md`, Bryan highlighted:
     > *"One record per topic/claim, never one per outline section. The outline is explicitly unstable; claims are not. A section can draw on several records, and a record can feed one paragraph or nothing."*
     > *"sase_blog_contents.md (the article) stays the manuscript, the spine, and the only authority for order and transitions."*

---

## 2. Critique of the Draft Plan (`^zettel-albums`)

Is the overall idea good? **Yes — the workflow integration is a huge win.** Turning an album of structured claims into an active writing workbench for a linked prose note eliminates the single worst friction point in Bryan's essay pipeline.

However, five specific parts of the initial draft spec have deep structural flaws and should be redesigned before implementation.

### Critique 1: Generating `<zettel_prose_note>/<section>.md` and compiling `<zettel_prose_note>.md` breaks real manuscripts and violates `decisions:prose-notes-are-owned-prose`

The draft spec mirrors the `Album Subtracks` pattern (`<album>/tracks/<field>/<parent>/<key>.md`) for authored prose: auto-create editable `<prose>/<section>.md` files for leaf choices, and generate parent sections and the root prose note from them.

That symmetry breaks down because **Album Tracks are read-only projections of flat records**, whereas **Prose Notes are author-owned writing**. Applying track compilation to prose fails in five concrete ways on `sase_blog_contents.md` on Day 1:

1. **Violates `decisions:prose-notes-are-owned-prose` and breaks whole-post proofreading.** Look at `sase_blog_v1_draft.md`: Bryan prints `sase_blog_contents.md` to Highlights PDF (`sase_blog_contents_261212`, `261213`, `261213__v2`), annotates phrasing fixes, and edits `sase_blog_contents.md` directly. If `sase_blog_contents.md` becomes a generated read-only projection:
   - Editing a typo during proofreading triggers an `edited` conflict (locking future syncs) or forces Bryan to hunt down which of 15 leaf files owns that sentence and then re-sync.
   - `bob prose format` and `bob-articles` format-on-save own `type: "[[prose]]"` formatting and enforce the `words-changed` word invariant (`docs/prose.md`). Turning some `type: "[[prose]]"` notes into generated read-only files splits the species contract in half.
2. **No home for preambles or umbrella-section intros.**
   - `intro` in `sase_blog_contents.md` is an unnumbered preamble before `## 1. What is SASE?`. Mechanical heading generation either injects an unwanted `## 1. Intro` heading or demands a special-case choice flag.
   - `abstractions` (`## 3. SASE's Abstractions`) has 8 child sections *and* needs its own bridge prose before `### 3.1`. If `sase_blog_contents/abstractions.md` is compiled from `abstractions/*.md`, there is nowhere to author that bridge prose without inventing `_intro.md` files or half-generated/half-authored hybrid files (which Bob explicitly rejects).
3. **Forbids heading splits, merges, and wording evolution.** In `sase_blog_contents.md`, `close` already split into two top-level headings (`## 6. What's left for Software Engineers?` and `## 7. Conclusion`), and `turn` evolved to `Turn < Session < Clan < Tribe`. Generating prose headings from album choice labels forces every stylistic heading edit to mutate the album schema (and potentially rename/move files on disk).
4. **Cross-file footnote and link collisions.** `sase_blog_contents.md` uses 8 Markdown footnotes (`[^1]`, `[^2]`, `[^a]`, `[^b]`, `[^gill]`, `[^scale]`, `[^self]`, `[^jackson]`) plus cross-section references. Authoring across 15 leaf files causes `[^1]` collisions on compilation and breaks in-note `[[#...]]` heading links (`bob prose extract` explicitly guards this with `definition-boundary` refusals).
5. **Reparenting moves *authored* prose files and duplicates `bob prose extract`/`inline`.** When `Album Subtracks` moves a generated track page (`decisions:album-subtracks-nest-by-choice-parent`), losing hand-written links to a read-only projection is tolerable. Moving *authored* prose files (`sase_blog_contents/macros.md` → `sase_blog_contents/abstractions/macros.md`) breaks external links, Highlights `source_note` links, and risks orphaned writing on choice deletion. Worse, Bob **already built** lossless, link-rewriting `bob prose extract` / `bob prose inline` (`Ctrl+Shift+E`) with a derived `Prose` cabinet and `]n`/`[n` tree sibling rings (`decisions:tree-notes-walk-sibling-rings`)!

### Critique 2: "Zettel Album" / "Zettel Record" is the wrong system name

Bryan explicitly questioned this name, and his doubt is right on target:

- **It is not a Zettelkasten.** A Zettelkasten is a permanent, cross-project slip-box whose notes outlive any essay. This feature binds an album to a **specific prose manuscript** (`prose: "[[sase_blog_contents]]"`) with writing-pipeline triage (`seed` → `to_write` → `placed`/`later`/`cut`) and section beats.
- **"Zettel" is a user-chosen `record.noun`, not a Bob species.** Every album already picks its own `record.noun` (`zettel`, `beat`, `claim`, `card`, `scene`, `point`). Baking "Zettel" into frontmatter keys (`zettel_prose_note`, `zettel_section_field`) and glossary species makes future albums for a technical guide, conference talk, or book chapter read awkwardly (`zettel_prose_note` on a `talk_beats` album).
- **Bob doesn't subclass albums — it composes capabilities on `Album Note`.** Just as `walk_by:`, `tracks:`, and `dated_notes:` activate capabilities on ordinary `type: "[[album]]"` notes (and even `subscriptions` stays `type: "[[album]]"`), binding an album to a prose note via `prose: "[[<target>]]"` makes it a **Prose Album** — reusing Bob's exact canonical nouns (`Prose Note` + `Album Note`), while its records remain canonical `type: "[[record]]"` notes wearing whatever `record.noun` the author chose (`zettel` for `sase_blog_zettel`).

### Critique 3: Bryan's 17:05 & 17:16 notes are right — `status` must not hold `anchor`/`fold`

Putting `seed | anchor | fold | placed | later | cut` in one `status` choice field conflates two orthogonal axes:
- **Writing lifecycle** (*has this been triaged / written / deferred / dropped?*)
- **Editorial structure** (*is this a dedicated Anchor beat or a Fold carried by a host Anchor?*)

The moment you mark an anchor or fold `placed`, a single `status` field erases whether it was an anchor or fold, breaks any derived "Carries" view on the anchor, and removes the card from `tracks/status/anchor.md` (destroying the essay's 20-anchor spine view as you write!). Separating **`status`** from **`role` + `host` + `placement` + `order`** fixes all of those at once and turns `placement_description` from an awkward workaround into a clean, concise **`placement`** cue paired with a first-class **`host`** link.

### Critique 4: Auto-injecting a hidden, read-only `status` field breaks Bob's explicit-schema model and multi-host compatibility

Synthesizing an implicit `status` field in Rust memory rather than storing it in `record.fields:` has three downsides:
1. **Breaks un-upgraded hosts:** Older `bob` binaries (e.g., before the daily release train reaches all machines) will see `status: placed` on records without a declared `status` field in the album schema and report `record_unknown_field` errors, breaking capture completion.
2. **Breaks self-describing vault bytes:** Human readers in Source mode, agents reading the album note, and Obsidian Bases rely on `record.fields:` declaring the album's fields and choice descriptions (`decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`).
3. **Unnecessarily rigid:** Authors often want to tweak a choice's emoji, label, or one-sentence description — or add a domain-specific extra choice — without changing the required contract keys.

Instead, **write the contract fields explicitly into `record.fields:`** (seeded automatically on album creation or `prose.set` conversion), using **only existing `FieldKind`s** (`Choices`, `Link`, `Text`, `Number`) and **only existing `FIELD_KEYS`**. Because `src/native/albums/mod.rs` ignores unknown top-level album keys (strict `reject_unknown_keys` runs only inside `record:` in `src/native/records/schema.rs`), placing `prose:` at the album top level and keeping every field inside `record.fields:` standard makes the entire schema **100% forward- and backward-compatible across hosts with zero held albums!** Meanwhile, the Schema Card simply shows a `prose` lock badge preventing accidental deletion of the required contract keys (`status` values `seed`/`to_write`/`placed`/`later`/`cut`, `role` values `anchor`/`fold`, `host`, `placement`, `order`).

### Critique 5: Narrative beat order is missing from the draft schema

Requirement 5d asks for *"its anchors/folds linked in the appropriate order somehow"*, yet neither `sase_blog_zettel.md` nor the draft spec specifies where narrative order lives. Our vault audit proved alphabetical order is wrong for **4 of 5 multi-anchor sections** (`what`, `how_i_use_sase`, `not_ready`, `tui`, and `close`). Adding an optional integer **`order`** field (`values: number, min: 1`, managed with `Alt+J`/`Alt+K` inside the Section Cues workbench and falling back to title order when unset) gives one deterministic narrative order across the Prose Card, Section Cue Strips, generated section Tracks, and Highlights PDF editions.

---

## 3. Summary of Proposed Requirement Adjustments

Every adjustment to the original `^zettel-albums` bullets is called out explicitly below:

| Draft requirement in `^zettel-albums` | Disposition | Recommended design & justification |
| --- | --- | --- |
| Migrate `[[sase_blog_zettel]]` as first use case | **Keep** | Full, lossless, single-commit migration playbook for all 75 records + `sase_blog_contents.md` (§7). |
| `zettel_prose_note: <target>` frontmatter key | **Adjust (rename)** | Use top-level **`prose: "[[sase_blog_contents]]"`** (scalar wikilink so Obsidian's `alwaysUpdateLinks` and backlinks track renames automatically, and older `bob` hosts safely ignore it). |
| Auto-added read-only `status` choice field | **Adjust (explicit + split)** | Write **`status`** (`seed`, `to_write`, `placed`, `later`, `cut`) explicitly in `record.fields:` via create/init ops; contract-lock its required keys in the Schema Card while keeping labels/descriptions editable and older hosts 100% compatible. |
| `placement_description` required when `anchor` or `fold` *(+ 17:05 / 17:16 notes)* | **Replace (split axes)** | Follow Bryan's 17:05/17:16 instinct: split editorial structure into **`role`** (`anchor` \| `fold`), **`host`** (same-album `link` to anchor), **`placement`** (concise 1-line cue text), and optional **`order`** (`number`, `min: 1`). Prompt for `host` + `placement` inline at triage; warn on missing `placement` in `check` without damaging the record (`decisions:album-choices-carry-descriptions` pattern). |
| `zettel_section_field` defaulting to `"section"` | **Adjust (rename)** | Top-level **`prose_section_field`** (optional; defaults to `"section"`), plus optional top-level **`prose_sections:`** map for rare heading/preamble overrides (e.g. `intro: preamble`). |
| Generate `zettel_prose_note` headings & contents from auto-created `<prose>/<section>.md` and `<prose>/<parent>/<section>.md` | **Replace (major pivot)** | Keep `sase_blog_contents.md` **author-owned** (`decisions:prose-notes-are-owned-prose`). Provide one-shot **`bob prose scaffold`** for blank prose notes, passive outline-drift diagnostics, and reuse **`bob prose extract`/`inline` (`Ctrl+Shift+E`)** — auto-scoped to the extracted section's cards — whenever isolated per-section file editing is wanted. Add read-only **`bob ref create --expand`** later if permanent multi-file publishing is desired. |
| Link anchors/folds in order on non-generated section file with `placed`/`cut`/`later` actions | **Keep & elevate** | Surface ordered anchor→fold trees **without polluting Markdown bytes** via (1) Prose Card `<Plural>` cabinet, (2) collapsible Live Preview **Section Cue Strip** under each heading, and (3) Vim-first **`Ctrl+Shift+P` Section Cues modal** (`p`/`w`/`l`/`x`/`a`/`f`/`Alt+J`/`K`/`u`) backed by `bob records update`. |
| Add "zettel album" and "zettel record" glossary entries | **Adjust** | Add one crisp **`Prose Album`** glossary entry (with `zettel album` as a discoverable alias if helpful) defining the binding, contract fields, Anchor/Fold structure, and passive workbench; keep records as canonical **`Record Note`**s rather than inventing a redundant record species. |

---

## 4. Architecture Comparison

| Dimension | Option A: Compiled Multi-File Prose Tree *(draft sketch)* | Option B: Authored Prose + Passive Cue Workbench + Extract Scope *(Recommended)* | Option C: Permanent Multi-File Stub Spine + On-Demand Compile |
| --- | --- | --- | --- |
| **Root prose note ownership** | Read-only generated file (**violates** `decisions:prose-notes-are-owned-prose`) | **100% author-owned** Markdown | Author-owned master spine holding `- [[child]]` stubs |
| **Editing during Highlights PDF proofreading** | Hard: edit in leaf file, re-sync root; editing root locks sync | **Direct:** edit `sase_blog_contents.md` immediately | Medium: jump through stub to child note |
| **Preamble, umbrella intros, heading splits (`close` → `## 6` + `## 7`)** | Broken without `_intro.md` hacks and rigid 1:1 choice locks | **Native:** author owns headings; 12/15 auto-match + `prose_sections:` overrides | Native on master spine |
| **Per-section distraction-free focus** | Automatic (15 files under `<prose>/`) | **Two choices:** inline cue strip + `Ctrl+Shift+P` modal in place, OR `Ctrl+Shift+E` extract for isolated file | Always isolated files |
| **Reparenting an album choice** | Moves authored prose files, breaks links & `source_note` | **Zero prose files moved** (only disposable tracks move) | Requires manual stub/parent upkeep |
| **Cross-section footnotes & `[[#...]]` links** | Collisions on compilation | **Native** (single document) | Collisions on compilation unless namespaced |
| **Duplication with existing Bob features** | Duplicates `bob prose extract`/`inline` and `Album Tracks` | **Composes** `bob prose`, `Cabinets`, `Record Card`, `Album Tracks` cleanly | Extends `bob prose extract`/`inline` |
| **Whole-post reading / printing (`bob ref create`)** | Reads generated file | **Works today** on clean prose bytes (zero `→ [[...]]` clutter) | Needs new `--expand` compiler in `bob ref create` |
| **Multi-host version skew** | High risk (new generated prose species) | **Zero risk** (top-level album keys + existing record field kinds) | Low–medium risk |

**Why Option B wins — and cleanly leaves the door open for Option C:** Option B gives Bryan **everything he needs today** for `sase_blog_contents.md` and future blog posts (clean manuscript, structured anchor→fold workbench, one-key placement triage, narrative-ordered tracks/PDFs, optional `Ctrl+Shift+E` section focus) with zero prose-ownership conflicts. If Bryan later writes a 50,000-word book and keeps chapters permanently extracted via `Ctrl+Shift+E`, adding `--expand` to `bob ref create` / `bob prose compile` unlocks Option C purely additively on top of Option B.

---

## 5. Recommended Solution: Prose Albums

### 5.1 Core Concept & Governing Decisions

A **Prose Album** is an ordinary `Album Note` (`type: "[[album]]"`) that declares a top-level **`prose: "[[<target>]]"`** binding to one `Prose Note` (`type: "[[prose]]"` or legacy `[[article]]`).

- **One-way stored link:** Only the album stores `prose: "[[sase_blog_contents]]"`. The prose note adds zero extra boilerplate keys (preventing bidirectional desync). Bob resolves the reverse binding in `bob albums list -f json`, and extracted child prose notes inherit their root prose note's binding through `extracted_from` / `parent`.
- **Governing decisions honored:**
  - `decisions:prose-notes-are-owned-prose` — Prose notes remain 100% author-owned; album sync never writes prose bytes.
  - `decisions:album-tracks-are-stored-projections` — Section tracks remain Bob-owned projections (`bob albums sync` is their single writer), upgraded to narrative anchor→fold order on Prose Albums.
  - `decisions:album-subtracks-nest-by-choice-parent` — Nested `section` choice outlines work seamlessly for section-to-heading matching and nested cue grouping.
  - `decisions:album-choices-carry-descriptions` & `decisions:album-fields-carry-descriptions` — All seeded fields and choices ship with one-sentence descriptions; missing cues warn without damaging the album.
  - `decisions:cabinets-absorb-catalogs-at-render-time` — The Prose Card's `<Plural>` cabinet and Live Preview section cue strip are passive render-time views; zero cues are written into prose Markdown.
  - `decisions:card-editors-cover-authored-type-fields` — `prose`, `prose_section_field`, and `prose_sections` register in `src/native/albums/mod.rs` and `src/native/props/editor_coverage.rs` with typed `=` editor ops.
  - `decisions:tree-notes-walk-sibling-rings` — Extracted child prose notes keep native `[n`/`]n` sibling navigation automatically.
  - `decisions:record-plus-names-a-sibling` — Same-album record references in notes and `host` links share Bob's album-local record identity.

### 5.2 Data Model & Vault Schema

#### Album Frontmatter (`sase_blog_zettel.md`)

```yaml
---
parent: "[[sase_blog]]"
type: "[[album]]"
title: SASE Blog Zettel
summary: Topic-sized pieces of my SASE posts, one claim per record, in my own voice.
emoji: 📇
created: 2026-11-12T13:54:08-0500
prose: "[[sase_blog_contents]]"
# prose_section_field: section        # optional; defaults to "section"
prose_sections:                       # optional; only for heading/preamble exceptions
  intro: preamble
walk_by: section
index_group_by: section
index_facets:
  - status
  - role
  - claim
record:
  noun: zettel
  label: Zettel
  dated_notes: true
  fields:
    status:
      required: true
      description: Writing lifecycle for this piece; triaged cards become To write, then Placed once covered in prose.
      values:
        seed:
          label: 🌱 Seed
          description: A raw title and claim; not yet triaged for this piece.
        to_write:
          label: ✍️ To write
          description: Committed to this piece as an anchor or fold; awaiting prose.
        placed:
          label: 📌 Placed
          description: Covered by prose in the target note; edit the prose from now on, not this card.
        later:
          label: ⏭️ Later
          description: Kept for a future piece, not this one.
        cut:
          label: ✂️ Cut
          description: Dropped from this piece, but kept on record.
    role:
      description: Editorial weight in the prose; set when triaging out of Seed and kept after Placed.
      values:
        anchor:
          label: ⚓ Anchor
          description: Earns its own 100–300 word beat because the piece or its folds lean on it.
        fold:
          label: 📎 Fold
          description: Earns 1–3 sentences inside a host anchor's beat, or in an anchorless section frame.
    host:
      values: link
      description: Same-album anchor record carrying this fold; empty for anchors and anchorless-section folds.
    placement:
      description: One-line editorial cue stating what job this beat does in the prose and how it fits.
    order:
      values: number
      min: 1
      description: Narrative position among sibling anchors in a section, or sibling folds under one host; unset sorts by title.
    claim:
      required: true
      description: The one sentence this zettel argues, stated as an assertion a reader could dispute.
    section:
      required: true
      numbered: true
      description: Pick the section whose argument the zettel serves, not every topic it mentions; a fold shares its host's section.
      values:
        ...
---
```

**Key schema properties verified against `bob-cli` and all 8 vault albums:**
- **Zero field-name collisions:** Audited all 8 existing albums (`adventures`, `eat`, `movies`, `podcasts`, `sase_blog_zettel`, `subscriptions`, `tv`, `word_of_the_day`); none declare `role`, `host`, `placement`, or `order`, so Bob's cross-album storage-shape rule (`docs/records.md`) passes cleanly.
- **Unique single-letter status prefixes (`s` / `t` / `p` / `l` / `c`):** `seed`, `to_write`, `placed`, `later`, `cut` give instant 1-letter filtering in capture and Record Card pickers (unlike `planned` + `placed`, which collide on `pl`) and match Bob's existing `to_*` convention (`eat`: `to_try`, `subscriptions`: `to_decide`/`to_cancel`, Prose Card: `N to write`).
- **`status` keeps no default:** Respects `src/native/records/schema.rs` (`status fields cannot have a default`), keeping explicit intent at capture time.
- **100% backward-compatible with older hosts:** Every new album key (`prose`, `prose_section_field`, `prose_sections`) is top-level (ignored by older `bob`), and every field under `record.fields:` uses existing `FieldKind`s (`Choices`, `Link`, `Text`, `Number`) and existing `FIELD_KEYS`. Older hosts parse, capture, and sync with zero errors.
- **Native Obsidian link integrity:** Because `prose:` and `host:` are standard quoted wikilinks (`"[[sase_blog_contents]]"`, `"[[sase_blog_zettel/sase_is_a_meta_harness|SASE Is a Meta-Harness]]"`), Obsidian's `"alwaysUpdateLinks": true`, backlinks, hover previews, and Record Card's `Links` cabinet work automatically.

#### Record Workflow & Persistent Structure

```mermaid
---
title: "How a Prose Album record flows from capture to prose"
accTitle: "Prose Album record workflow"
accDescr: "Shows how a captured seed record is triaged into an anchor or fold, drives passive prose cues and narrative tracks, and marks placed while keeping its role, host, placement cue, and order."
config:
  layout: dagre
  flowchart:
    rankSpacing: 36
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  CAP["`**Capture**<br/>status: seed`"]
  TRI{{"`**Include in piece?**`"}}
  DROP["`**later or cut**<br/>Kept on record`"]
  ROLE{{"`**Beat weight?**`"}}
  ANC["`**role: anchor**<br/>status: to_write`"]
  FLD["`**role: fold**<br/>host link · status: to_write`"]
  WORK["`**Prose workbench & tracks**<br/>Passive cues + ordered sheets`"]
  PLC["`**status: placed**<br/>role, host, cue & order kept`"]

  CAP --> TRI
  TRI -->|"Skip"| DROP
  TRI -->|"Yes"| ROLE
  ROLE -->|"100-300 words"| ANC
  ROLE -->|"1-3 sentences"| FLD
  ANC --> WORK
  FLD --> WORK
  WORK ==>|"Mark placed (p)"| PLC
  PLC -.->|"Reopen (w)"| WORK

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24

  class CAP,ANC,FLD,WORK focus
  class TRI,ROLE decision
  class PLC,DROP outcome
```

*Caption: Capturing a record creates a `seed` with zero triage friction; either an `anchor` or a `fold` (converging as "any") feeds the passive prose workbench and narrative-ordered tracks, and marking it `placed` updates only `status` so its role, host link, placement cue, and narrative order survive for review and rewrites.*

#### Example Migrated Record (`sase_blog_zettel/auto_retry_agent_failure.md`)

```yaml
---
parent: "[[sase_blog_zettel]]"
type: "[[record]]"
title: "Auto-Retry Agent Failure"
status: to_write
role: fold
host: "[[sase_blog_zettel/sase_is_a_meta_harness|SASE Is a Meta-Harness]]"
placement: "One outage-tested clause: predictable failures (usage limits, provider errors) retry by configuration, not by luck."
order: 1
claim: "Some failures can be predicted ahead of time (e.g. usage limit errors, known provider errors). SASE makes these retries configurable and deterministic."
section: what
created: 2026-12-03T17:38:35-0500
---
```

### 5.3 Validation Rules, Relational Invariants & Failure Modes

Following Bob's fail-open, never-brick-an-album philosophy, prose-binding and relational rules separate **hard update refusals** (on typed writes) from **non-blocking `check` warnings** (on hand-edited vault YAML):

| Code | Scope | Severity | Condition & Recovery |
| --- | --- | --- | --- |
| `album_prose_missing` | Album | Warning | `prose:` target does not resolve to an existing note; prose features hold while ordinary album features keep working. |
| `album_prose_not_prose` | Album | Error | `prose:` target is not `type: "[[prose]]"` (or `[[article]]`). Hint: `bob prose adopt`. |
| `album_prose_duplicate` | Album | Error | Two albums point `prose:` at the same prose note; both prose bindings hold. |
| `album_prose_section_field_invalid` | Album | Warning | `prose_section_field` is unknown, non-Choices, or `list: true`; falls back to album-only mode. |
| `album_prose_contract_missing` | Album | Warning | A Prose Album lacks a required contract field (`status`, `role`, `host`, `placement`, `order`) or required choice key (`seed`/`to_write`/`placed`/`later`/`cut`, `anchor`/`fold`). Hint: apply via Schema Card or `bob albums update`. |
| `album_prose_outline_drift` | Album / Prose | Info / Warning | A section choice has no matching heading in the target prose note (and no `prose_sections:` mapping), or heading order differs from album choice order. Never auto-rewrites prose. |
| `record_prose_role_missing` | Record | Warning / Refused on typed `to_write` | Record has `status: to_write` (or `placed`) without `role: anchor \| fold`. |
| `record_prose_seed_has_role` | Record | Warning | Record is still `status: seed` but already sets `role`. |
| `record_prose_host_on_non_fold` | Record | Refused on typed write / Warning in check | `host` is set when `role != fold`. |
| `record_prose_host_invalid` | Record | Refused on typed write / Warning in check | `host` resolves outside the same album, points to self, or targets a record whose `role != anchor` (prevents fold→fold chains and cycles). |
| `record_prose_host_section_mismatch` | Record | Warning | Fold's `section` differs from its `host` anchor's `section`. |
| `record_prose_host_inactive` | Record | Warning | A `to_write` fold points to a `host` anchor whose `status` is `cut` or `later` (catches orphaned folds immediately!). |
| `record_prose_fold_missing_host` | Record | Warning | A `to_write` fold has empty `host` inside a section that has ≥1 active anchor. *(Silent and valid in anchorless sections like `intro`!)* |
| `record_prose_placement_missing` | Record | Warning | A `to_write` anchor or fold lacks a `placement` cue. Prompted in UI triage (with explicit skip); never damages the record. |

**Anchor mutation safety (UX guard):** When an author marks an `anchor` as `cut` or `later`, or moves it to another `section`, while it carries ≥1 `to_write` folds, both the CLI dry-run and Obsidian preview surface the exact carried folds (*"Carries 5 planned folds: Auto-Retry, Installs, ..."*) and offer a one-click follow-up (re-host or move folds together) instead of silently stranding them.

### 5.4 Intuitive, Keyboard-First, Beautiful Obsidian UX

All Obsidian UI additions follow Bob's strict passive-paint guarantee: **rendering never spawns `bob` and never writes the vault**; every mutation runs through a single guarded `bob records update` / `bob albums update` / `bob records reorder` commit with exact Undo (`u`). Source mode, mobile, embeds, hover popovers, and print/PDF fail open to spotless authored Markdown.

#### Surface 1: Prose Card Upgrade (`sase_blog_contents.md` & Extracted Section Notes)

1. **Identity & Measures:**
   - Quiet album pill beside the kicker: `📇 SASE Blog Zettel` (clicks open the album; hover shows `5/71 placed · 1 seed`).
   - Measure row appends `· 5/71 placed` (plus quiet amber `· 1 seed` only when >0, and `· ⚠ N drift` only when findings exist).
2. **New `<Plural>` Content Cabinet (e.g. `Zettels` — rung `-2`, above `Outline` `-1` and `Properties` `-0`, below `Prose` if child prose notes exist):**
   - Uses Bob's existing cabinet drawer-front + tray look, `-` pick, `--` ladder, and `cabinets.prose.cards` threshold config.
   - **Closed header:** `▸ Zettels · 5/71 placed · 66 to write · 1 seed                     -2`
   - **Open tray:**
     - Session-only filter chips: `To write (66)` *(default)* · `All (75)` · `Placed (5)` · `Seeds (1)` · `Later/Cut (3)`.
     - Grouped by `section` choice outline; inside each section, **anchors with 1 px hairline rails descending to carried folds** (reusing the Album Schema Card outline rail CSS — crisp, monochrome, zero nested boxes).
     - Each row displays: role/status glyph (`⚓`, `📎`, sage-green `📌` with muted strikethrough when placed, amber `🌱`), internal link with Obsidian hover preview, muted 1-line `placement` cue (clamped `claim` fallback), and quiet hover/focus actions (`📌`, `⏭️`, `✂️`, `✎`), plus a section-level `↓` jump to that heading in the editor.
   - **Extracted section auto-scoping:** On a note created via `Ctrl+Shift+E` (`bob prose extract`) whose `extracted_from` resolves to `sase_blog_contents` and whose `extracted_heading` matches `not_ready`, the cabinet automatically scopes to **only `not_ready`'s 6 cards** (`Zettels · 🛑 Why SASE is still NOT ready? · 0/6 placed`), with no redundant section wrapper!

#### Surface 2: Collapsible Live Preview Section Cue Strip (Zero Prose Bytes!)

Directly below each matched heading (and at the top of the preamble when `intro` is mapped), Bob Ledger Tools mounts a passive CM6 block decoration:

```text
## 4. Why SASE is still NOT ready?

┌─ 📇 6 zettels · 0/6 placed · 2 anchors · 4 folds ────────────── [⌃⇧P] [▾] ─┐
│ ⚓ SASE is Too Complex                         [📌] [⏭️] [✂️] [↗]          │
│    The complexity confession: no up-front policy, toobig_split not enough   │
│  ├─ 📎 Breadth and Depth                       [📌] [⏭️] [✂️] [↗]          │
│  └─ 📎 Delete Stuff                            [📌] [⏭️] [✂️] [↗]          │
│ ⚓ AI Slop                                     [📌] [⏭️] [✂️] [↗]          │
│  ├─ 📎 Fighting Slop                           [📌] [⏭️] [✂️] [↗]          │
│  └─ 📎 Mentors                                 [📌] [⏭️] [✂️] [↗]          │
└─────────────────────────────────────────────────────────────────────────────┘

TODO
```

- **Calm defaults:**
  - **Finished sections** (`3/3 placed`, like `## 6` and `## 7`): whisper-quiet 1-line collapsed chip (`✓ 3/3 zettels placed ▸`) — zero visual drag on finished prose.
  - **Active / stub sections** (unplaced cards remain): compact 1-line bar (auto-expandable on stub sections or clicked/toggled in session state).
- **Cursor-safe & print-clean:** Vim `j`/`k` step cleanly across the widget; Source mode, print, and `bob ref create` see **zero cue text** because nothing was ever written to the Markdown file.

#### Surface 3: Keyboard-First Section Cues Modal (`Ctrl+Shift+P` inside Prose Notes)

Because prose notes never contain `#task` lines, `Ctrl+Shift+P` (Task Card) currently has no target in prose notes — making it the natural, muscle-memory entry point (matching how `Ctrl+Shift+P` already opens Schema Card on albums and Record Card on records).

- Opens scoped to the **heading enclosing the cursor** (or the whole note if no heading matches); `[` / `]` step to previous/next section without closing the modal.
- Bottom preview band shows the selected card's full `claim` and latest visible `## Notes` bullets so you can dictate or draft without ever leaving the prose note!
- **Vim-first keymap** (every key also has a visible button under `⋯` / hint strip):
  - `j`/`k`, `↑`/`↓`, `Ctrl+N`/`Ctrl+P` — step through anchors and folds in narrative order
  - `p` — mark **`📌 Placed`** (retains `role`, `host`, `placement`, `order`)
  - `w` — return to **`✍️ To write`**
  - `l` — mark **`⏭️ Later`**
  - `x` — mark **`✂️ Cut`** (with carried-fold warning if the card is an anchor)
  - `a` — triage as **`⚓ Anchor`** → inline 1-line `placement` prompt → saves `status: to_write, role: anchor`
  - `f` — triage as **`📎 Fold`** → inline **Host Anchor combobox** (same-section anchors first!) + 1-line `placement` prompt → saves `status: to_write, role: fold, host, placement`
  - `Alt+J` / `Alt+K` — reorder selected anchor among sibling anchors, or selected fold under its host (140 ms FLIP animation, batched single-commit save on `Enter`)
  - `e` — hand off to Record Card editor (`=`) for full field editing
  - `Enter` / `o` — open the record note (`Mod+Enter` in split/new tab)
  - `u` — Undo last mutation via exact `inverse_ops`
  - `Esc` / `q` / `Ctrl+[` — close directly back to your prose cursor (`decisions:q-and-ctrl-bracket-mirror-esc`)

#### Surface 4: Upgraded Album Card, Record Card & Narrative Section Tracks / PDFs

- **Album Card (`sase_blog_zettel.md`):** Displays clickable `¶ Why I built SASE ↗ · 5/71 placed` pill in the card header. Schema Card (`=`) exposes the **Prose target** row (`prose:` + `prose_section_field:`) and marks contract-locked fields/choices with a quiet `prose` lock badge.
- **Record Card (`sase_blog_zettel/*.md`):**
  - **On an Anchor:** Renders a derived **Carries (N folds)** list in narrative `order` (with status glyphs and placement cues) — completely obsoleting manually-reconciled `Carries:` notes!
  - **On a Fold:** `host` renders as a clickable `↳ ⚓ SASE Is a Meta-Harness` chip; editing `host` in `=` opens a **same-album anchor picker** (same-section anchors first, never a whole-vault note list!).
  - **Guided Triage in `=`:** Selecting `role: fold` advances straight to `host` (when empty and the section has anchors) and then `placement`; selecting `role: anchor` offers to clear any stale `host` and advances to `placement`.
- **Section Tracks (`sase_blog_zettel/tracks/section/*.md`) & Highlights PDF Editions (`bob ref create`):**
  - On a Prose Album, section tracks and album/track PDF editions render in **narrative anchor→fold hierarchy** instead of alphabetical order:
    1. Active anchors in `(order, title)` order (`## 1. ⚓ SASE Is a Meta-Harness`), each showing its `placement` cue below the `Claim` quote, followed immediately by its carried folds one heading level deeper (`### 1.1 📎 Auto-Retry Agent Failure`, …) in `(order, title)` order.
    2. Anchorless folds (e.g. `intro`) in `(order, title)` order.
    3. `🌱 Seeds`, `⏭️ Later`, and `✂️ Cut` grouped quietly at the bottom (never interrupting the writing flow of active beats).
  - Printing `bob ref create sase_blog_zettel -S not_ready` now produces a **ready-to-dictate cue booklet** in exact narrative order!

### 5.5 CLI & Protocol Contracts

Following `sase/memory/cli_rules.md` (alphabetical options, every public long option gets a short alias, no new top-level clutter, additive JSON contracts):

1. **`bob albums list -f json` (additive capability `"album_prose_v1"`):**
   - Adds a nullable `prose` object per album: `{ path, stem, title, section_field, sections: [{ key, heading_line, heading_title, match_kind, anchors: [...], orphan_folds: [...], seeds: [...], later: [...], cut: [...], counts }], drift: [...] }`.
   - Because `bob-ledger-tools` **already caches `bob albums list -f json`**, every Prose Card, Section Cue Strip, Record Card Carries band, and Cues Modal paints with **zero extra subprocess spawns** and `0 ms` cache-hit latency!
2. **`bob albums create PARENT STEM -n NOUN -s SUMMARY -p/--prose NOTE`:**
   - Optional `-p/--prose` binds the new album to an existing prose note (validating it is `type: "[[prose]]"`) and seeds the complete Prose Album schema (`status`, `role`, `host`, `placement`, `order`, `claim`, `section`, `walk_by: section`, `index_group_by: section`).
3. **`bob albums update STEM` (new `prose.set` op):**
   - `{ "op": "prose.set", "prose": "[[sase_blog_contents]]" | null, "section_field": "section" | null, "seed_fields": true }`
   - Validates target, seeds missing contract fields when requested, returns exact `inverse_ops`, and satisfies `src/native/props/editor_coverage.rs`.
4. **`bob records reorder TYPE -s SECTION [--host STEM] [-i FILE] [-d] [-f human|json]`:**
   - Rewrites `order:` integers (`1, 2, 3, …`) across a sibling group (anchors in one section, or folds under one host) in one guarded transaction, one scoped commit, with per-record preimage checks and exact `inverse_ops` for `u` undo.
5. **`bob prose scaffold NOTE [-d] [-f human|json] [-w]`:**
   - Preview by default; `-w` writes missing headings from the bound album's `section` outline into the prose note (skipping preamble/already-matched headings; **never** deleting, reordering, or overwriting authored prose).
6. **`bob prose cues NOTE [-s SECTION] [-f human|json]`:**
   - Read-only terminal/agent report printing the ordered anchor→fold hierarchy, placement cues, counts (`5/71 placed`), and any host/outline drift findings — colored for terminal readability.
7. **Capture (`bob capture` & `capture-complete`):**
   - Zero capture-grammar break needed! Existing `key:: value` bullets handle `status:: seed`, `role:: fold`, `host:: ...`, `placement:: ...`, `order:: 1`.
   - One high-value additive enhancement in `capture_complete/records.rs`: when completing `-F host` on a Prose Album, rank same-section anchors first, then other same-album anchors (and accept `+stem` shorthand for same-album `host:: +sase_is_a_meta_harness` via `decisions:record-plus-names-a-sibling`!).
8. **Optional future multi-file extension (`bob ref create <prose> -E/--expand`):**
   - When a prose note uses `bob prose extract` (`Ctrl+Shift+E`) to hold sections in child prose notes, `-E/--expand` recursively splices those stub links at PDF/export render time — enabling book-scale multi-file writing without ever turning `type: "[[prose]]"` into generated files.

---

## 6. Phased Implementation Plan

| Phase | Scope | Deliverables & Verification |
| --- | --- | --- |
| **Phase 1: Core Schema, Validation & CLI (`bob-cli`)** | Top-level `prose`, `prose_section_field`, `prose_sections` parsing; relational validators (`status`×`role`×`host`×`section`×`placement`); `album_prose_v1` JSON report; `prose.set` update op + `editor_coverage.rs` parity; `bob albums create -p`; `bob records reorder`; `bob prose cues` & `bob prose scaffold`. | Rust unit & integration tests; coverage parity test passes; backward-compat verified on older schema fixture; `bob albums check` / `bob prose cues` green. |
| **Phase 2: `sase_blog_zettel` Migration & Narrative Tracks (`bob-cli` + vault)** | Upgrade `bob albums sync` track renderer and `bob ref create` album/track editions to emit narrative anchor→fold hierarchy + `placement` cues on Prose Albums. Migrate `sase_blog_zettel.md`, all 75 records, and strip the 71 `→ [[...]]` lines from `sase_blog_contents.md` in one previewed commit. Update `glossary` web (`Prose Album`) and add a `decisions:` record. | `bob albums check` + `bob records check` + `bob prose format -c` zero errors; `sase_blog_zettel/tracks/section/what.md` renders anchors carrying their folds in narrative order; Highlights PDF smoke check. |
| **Phase 3: Obsidian Passive Workbench (`bob-plugins`)** | Prose Card album pill + `N/M placed` measure + `<Plural>` cabinet (with `extracted_from` section auto-scoping); collapsible Live Preview **Section Cue Strip**; Record Card derived **Carries** list & anchor-filtered `host` picker; Schema Card **Prose target** row & contract lock badges. | Unit tests + real-Obsidian CDP E2E walkthrough (`light`/`dark`, narrow pane, Source/print fail-open, zero vault writes on paint). |
| **Phase 4: Keyboard-First Section Cues Modal & Reorder (`bob-plugins` + capture polish)** | `Ctrl+Shift+P` **Section Cues Card** in prose notes (`p`/`w`/`l`/`x`/`a`/`f`/`Alt+J`/`K`/`u`, claim + Notes preview, anchor-cut fold-cascade warning); `capture-complete` anchor-filtered `host` suggestions; optional `bob ref create -E/--expand` for extracted child prose notes. | Full keyboard-only CDP E2E (triage seed → fold → reorder → mark placed → undo); capture latency bench confirms zero regression on task drafts. |

---

## 7. Concrete Migration Playbook for `[[sase_blog_zettel]]` → `[[sase_blog_contents]]`

Because our schema uses only top-level album keys and existing `FieldKind`s, migrating Bryan's live vault is **safe, lossless, and reversible in one git commit**:

1. **Upgrade `sase_blog_zettel.md`:**
   - Add `prose: "[[sase_blog_contents]]"` and `prose_sections: { intro: preamble }`.
   - Replace `status` values with `seed | to_write | placed | later | cut`; add explicit `role`, `host`, `placement`, `order` fields; set `index_facets: [status, role, claim]`.
   - Recommend also aligning two small outline divergences while migrating:
     - Update `turn` label to `🔁 Turn < Session < Clan < Tribe` (matching `### 3.3`).
     - Split `close` into `swe_factory` (`🏭 What's left for Software Engineers?`, carrying `swes_only_build_factories_now` + its 2 folds) and `close` (`🏁 Conclusion`, carrying `tree_shaker_not_a_jelly_maker` + `out_of_tokens`) so album sections match the manuscript's actual `## 6` and `## 7` 1:1. *(If Bryan prefers keeping one `close` choice, `prose_sections: { close: ["What's left for Software Engineers?", "Conclusion"] }` handles it without splitting.)*
2. **Migrate all 75 records mechanically (previewed diff before write):**
   - **5 already-written Conclusion records** (`swes_only_build_factories_now`, `monorepo_tools_are_trending`, `recursive_sase_improvement`, `tree_shaker_not_a_jelly_maker`, `out_of_tokens`) → `status: placed` with their exact `role`, `host`, `placement`, and `order` populated!
   - **66 remaining triaged records** (17 anchors + 49 folds) → `status: to_write`, `role: anchor|fold`, `host` (for all 47 anchored folds; omitted for the 2 `intro` folds), `order` (seeded directly from the existing top-to-bottom sequence in `sase_blog_contents.md`!), and `placement` (extracted from each record's accepted `⚓ Anchor —` / `📎 Fold → … —` verdict note).
   - **1 `seed`** (`teach_to_learn_quote`) and **3 `cut`** (`interfaces`, `types_of_tokens`, `implemented_before_the_codex_app`) → keep `status` untouched.
   - Preserve every `## Notes` bullet intact (optionally adding `#hide` to superseded `Carries:` notes now that Carries is derived).
3. **Clean `sase_blog_contents.md`:**
   - Delete all 71 hand-typed `→ [[sase_blog_zettel/...]]` lines. The manuscript is immediately clean prose, and every single cue reappears live in the Prose Card `Zettels` cabinet, Section Cue Strips, and `Ctrl+Shift+P` Cues modal.
4. **Run `bob albums sync`:**
   - Rebuilds `[!records]` in `sase_blog_zettel.md` and regenerates all section tracks under `sase_blog_zettel/tracks/section/` in narrative anchor→fold order.

---

## 8. Open Decisions for Bryan & Reopen Criteria

Four small design choices worth confirming before creating the implementation plan:

1. **System name:** Confirm **`Prose Album`** (with top-level `prose: "[[target]]"`) over **`Draft Album`** (`manuscript:`) or keeping `Zettel Album`.
2. **Active status spelling:** Confirm **`to_write`** (`✍️ To write`, matching `eat`'s `to_try` and Prose Card's `N to write`, with 5 unique first letters `s/t/p/l/c`) over `planned` or `ready`.
3. **`placement` strictness:** Confirm **prompted in triage UI + non-blocking warning in `bob albums check`** (following `decisions:album-choices-carry-descriptions`) rather than a hard refusal on blank `placement`.
4. **Split `close` during `sase_blog_zettel` migration?** Split `close` into `swe_factory` (`## 6`) + `close` (`## 7`) in `sase_blog_zettel.md`, or keep one `close` choice mapped via `prose_sections:`?

**Reopen criteria (when to reconsider compiled multi-file prose):** Revisit Option A/C only if Bryan starts writing book-scale (>20,000-word) manuscripts where permanently extracted child prose notes outgrow single-file editing *and* on-demand `bob ref create --expand` proves insufficient — in which case compiled outputs should live as a distinct read-only projection species (never masquerading as editable `type: "[[prose]]"`).
