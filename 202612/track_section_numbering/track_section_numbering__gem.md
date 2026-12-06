# Numbered Sections in Generated Album Track and Subtrack Notes

**Executive Recommendation:** Number generated track and subtrack headings by having **`bob albums sync` write Prose-style decimal numbers (`1.`, `3.4`, `3.4.1`) directly into the stored Markdown** of structural headings only (**subtrack chapters and member records within `H2`–`H6`**, never record-body headings like `### Notes`), gated by an **opt-in album frontmatter setting (`track_section_numbers: true | false | [field, ...]`, default `false`)** and an emitted **`section_numbers: true` frontmatter flag** on numbered track pages. In Obsidian, **`bob-ledger-tools`** enhances those stored numbers locally (zero subprocesses, zero report wait) with Bob Prose's quiet `.bob-secno` typography — muted `tabular-nums`, hanging in the left margin on wide readable-width Reading views, inline muted marks in Live Preview, and an aligned number column in the Track Card's **Records** cabinet — while cleanly stripping the generated token on source-record jumps and Edit Guard notices.

---

## 1. Ground Truth: What Exists Today

### 1.1 How Prose Notes Number and Style Sections

Prose notes (`type: "[[prose]]"` / legacy `[[article]]`) split numbering cleanly between a single CLI writer and a purely visual Obsidian layer:

- **Single writer (`bob-cli`):** `src/native/prose/sections.rs` (`plan_headings`, `format_number`, `strip_section_number`) writes house-style decimal tokens directly into Markdown headings — trailing dot at depth 1 (`1.`, `2.`), dot-separated with no trailing dot at depth 2+ (`1.1`, `3.4`, `3.4.1`), separated by one space (`#…# NUMBER TITLE`). Controlled by per-note frontmatter `section_numbers: true|false` (default `true`; `false` on extracted prose notes).
- **Visual craft (`bob-plugins/plugins/bob-articles`):**
  - `styles.css` (`.bob-article .bob-secno`) renders numbers in `color: var(--text-muted)`, `font-weight: var(--font-normal)`, `font-variant-numeric: tabular-nums`.
  - In **Reading view** (`025-article-look.js:articleWrapHeadingElement`, `035-plugin-look.js:articleRenderReadingSecnos`), the leading token is wrapped in `<span class="bob-secno">`. At `@container bob-article (min-width: 46rem)`, it hangs cleanly into the left margin (`position: absolute; right: 100%; width: max-content; margin-right: 0.85rem; text-align: right; white-space: nowrap`). Below that width and in `@media print`, it falls back inline.
  - In **Live Preview** (`035-plugin-look.js:articleBuildSecnoDecorations`), CodeMirror applies a lightweight `Decoration.mark({ class: "bob-secno" })` inline — no widgets, no cursor displacement.
  - In **Prose Card's Outline cabinet** (`bob-ledger-tools/src/249p-plugin-prose-note-card-outline.js`), the number renders in its own `tabular-nums` grid column (`.bob-prose-note-card-outline-number`) ahead of the de-numbered title.
- **Note:** `decisions:prose-notes-are-owned-prose` confines `bob prose` formatting strictly to prose notes; `bob-articles` does not and must not touch `type: "[[track]]"`.

### 1.2 How Album Tracks and Subtracks Are Generated Today

Under `decisions:album-tracks-are-stored-projections` and `decisions:album-subtracks-nest-by-choice-parent`:

- **Single writer:** `bob albums sync` (`src/native/albums/track_render.rs`) renders deterministic LF Markdown pages at `<album>/tracks/<field>/<ancestors…>/<key>.md` with a link-blind SHA-256 trailer (`<!-- bob:track v1 sha256:… -->`). Keeping `TRACK_VERSION = 1` lets untouched pages classify `Stale` (auto-refreshable) while hand-edited pages classify `Edited` (protected).
- **Heading structure (`track_render.rs:487-635`, `900-902`):** A track page has no body H1 (the Track Card owns the inline title). At nesting depth `k` below the page (`k = 0` at page root):
  - **Direct member records** render at `H(2 + k)` (`##` at root, `###` inside a depth-1 subtrack, etc.), followed by a `[[<album>/<stem>|↗ <Noun>]] · …` meta line.
  - **Child subtrack sections** at depth `k ≥ 1` render at `H(1 + k)` (`##` for depth-1 children of the page, `###` for depth-2 grandchildren), followed by `[[<path>|↓ <Field>]] · <tally>` and an optional italic `*lede*`. Empty subtracks still emit a two-line stub heading + meta line.
  - **Record-body headings** of original level `L` demote to `H(max(L, 2) + 1 + k)` (`###` for a root record's `## Notes`, `####` inside a depth-1 subtrack). Past `H6`, any heading becomes a bold paragraph `**title**`.
- **Obsidian framing (`bob-ledger-tools`):** Track Card (`249ze`, `249zf0`–`249zf4`, `249zg`, `241te`) is **local-first**: it mounts from the page's own bytes and frontmatter without spawning `bob` or waiting on the album report.
- **PDF rendering (`bob ref create`):**
  - `-M/--plain` prints the stored track Markdown directly; `docs/highlights-create.md` already suppresses pandoc auto-numbering whenever headings carry written numbers (`1.`, `2.3`), preventing double-numbering.
  - Structured **Track Editions** (`src/native/highlights_ref/note_snapshot/album_projection.rs`, `serialize.rs`, `note.lua`) project directly from the album schema and source records — ignoring stored track bytes — and render record-body headings as unnumbered uppercase `.bob-micro` labels (`NOTES`, `DRAFT`), never TOC entries.

### 1.3 Live Vault Audit (8 Albums, 306 Records, 71 Track Files)

Auditing the real vault via `bob albums list -f json`, `bob prose list -f json`, and direct inspection of all album record files reveals crucial empirical facts that shape every design choice:

| Album | Records | Tracks (Selection) | Subtracks | Nature of Tracks | Real Edge Cases Found in Vault |
| --- | ---: | --- | ---: | --- | --- |
| `sase_blog_zettel` (`section`) | 72 | 15 (`default`) | **9** | **Narrative book outline** (`what.md`: 49 zettels, 76 headings, 491 lines) | Mixed parent chapter (`what.md`: 6 own records + 9 subtracks, all H2); leading emojis on all 15 choice labels; 27 `## Notes`, 1 `## Draft` |
| `sase_blog_zettel` (`status`) | 72 | 6 (`default`) | 0 | Triage bucket (`status/seed.md`: 72 records, alphabetical) | 72-record churn on alphabetical insert |
| `eat` | 107 | 12 (`default`) | 0 | Alphabetical restaurant directory (`status/liked.md`: 88 records) | **Digit-leading titles:** `1950s originals`, `1 Walnut`, `30 Burger`, `787 Coffee`; 49 `## Notes`; 88-record churn |
| `adventures` | 28 | 21 (`default`) | 0 | Outing directory / checklist | **100% of records (28/28)** have `## Notes` |
| `movies` | 13 | 6 (`default`) | 0 | Watchlist | **Pure-digit title:** movie literally titled `9` (`## 1. 9`) |
| `podcasts` | 15 | 3 (`default`) | 0 | Subscription list | 4 `## Notes` |
| `subscriptions` | 28 | 8 (`listed`) | 0 | Billing ledger | **100% of records (28/28)** have `## Notes` |
| `tv` / `word_of_the_day` | 43 | 0 (`off`) | 0 | Tracks disabled | — |

Three headline numbers jump out from this audit:

1. **78.9% of live track files (56 of 71) are alphabetical directories or triage buckets**, not ordered outlines. Only **15 of 71 (21.1%)** — `sase_blog_zettel`'s `section` field — behave like structured book chapters.
2. **143 of 306 records carry `## Notes`**, while only **1 record across the entire vault** (`skills_should_be_procedural_memories.md`) carries any non-`Notes`, non-legacy-`Source` body heading (`## Draft`).
3. **4 real records in `eat` and 1 in `movies` start with digits** (`9`, `1 Walnut`, `30 Burger`, `787 Coffee`, `1950s originals`), proving digit-on-digit adjacency is not a theoretical corner case.

---

## 2. Critique: Is This a Good Idea?

**Verdict: Yes — it is a genuinely high-value feature for structured, chapter-like tracks, *provided* we avoid three traps that would make a naive "apply Prose numbering to every track" implementation noisy, fragile, and high-churn.**

### Why It Is a Good Idea

1. **Real wayfinding value on long chapters.** Opening `sase_blog_zettel/tracks/section/what.md` (491 lines, 49 zettels across 9 subtracks, 76 headings) without section numbers makes depth easy to lose mid-scroll. Hierarchical decimal markers (`1.`, `7.`, `7.4`, `10.8`) give instant spatial orientation, progress feedback, and human-addressable references ("look at 7.4" or "item 3 in `macros`").
2. **Visual unity with Prose notes.** `sase_blog_contents.md` sits directly alongside `sase_blog_zettel/tracks/section/*`. Giving numbered tracks the same calm, muted `tabular-nums` hanging gutter makes moving between the zettel chapters and the prose draft feel cohesive rather than jarring.
3. **Zero authoring burden.** Unlike prose notes — which need a formatter, stale-number hints, undo guards, and inbound link repair because humans edit them — tracks are generated projections. `bob albums sync` already owns every byte, so track numbers can **never drift or go stale** relative to the page's own headings.

### Three Traps in the Naive Plan (and Why They Matter)

1. **Trap 1 — Numbering alphabetical directories by default.**
   Applying Prose-style numbering blindly to every album produces `## 1. 9` in Movies and `## 1. 1950s originals`, `## 2. 1 Walnut`, `## 3. 30 Burger`, `## 4. 787 Coffee` in Restaurants. Worse, alphabetical directories imply false ranking ("why is `787 Coffee` #1?") and create heavy Git churn: liking one restaurant starting with `B` rewrites **~80 heading lines** in `eat/tracks/status/liked.md`, and capturing one zettel starting with `A` rewrites **~70 heading lines** in `sase_blog_zettel/tracks/status/seed.md`. Furthermore, changing the default output for all existing albums immediately causes **cross-host nightly ping-pong** if one host upgrades `bob-cli` before another (`decisions:bob-cli-releases-ride-a-daily-train`).
2. **Trap 2 — Numbering record-body headings (`### Notes`).**
   Applying Prose Rule N1 verbatim turns every record's `## Notes` into `### 1.1 Notes`, `### 2.1 Notes`, `#### 7.3.1 Notes`. On `adventures` and `subscriptions` (where 100% of records have `## Notes`), every single entry grows an identical `.1 Notes` child. Worse, it breaks semantic consistency: on a leaf track, `3.1` means *"Notes of record 3"*, whereas on a parent chapter, `7.1` means *"Record 1 of subtrack 7"* while `3.1` right above it means *"Notes of own record 3"*.
3. **Trap 3 — Breaking existing `bob-ledger-tools` heading consumers.**
   Inspecting `bob-plugins` uncovered concrete code that breaks immediately if numbers are blindly prepended to headings:
   - `249zg-track-card-ux.js:128-145` (`trackCardOpenRecordTarget`): builds `targetPath + "#" + headingText` verbatim from `metadataCache.headings`. Numbered headings produce broken anchors (`eat/brown_fox_coffee_box#5.1 Notes`) and noisy Edit Guard buttons (`Open 5. Brown Fox Coffee Box`).
   - `249ze-track-card-model.js:932-988` (`trackCardMemberRows`) & `249zf0-track-card-header-region.js:106-120` (`trackHeaderBodyStyleLines`): currently classify any heading without a `/tracks/` link as `"record"` — meaning `### Notes` with a real metadata-cache `position` can leak into the **Records** cabinet or receive record-heading classes, and raw numbered titles would display unaligned in the Records cabinet without a dedicated `tabular-nums` number column.

---

## 3. Evaluating the Architectural Alternatives

### 3.1 Stored in Generated Markdown vs. Render-Time Only (Obsidian CSS/JS)

| Dimension | Option A: **Stored in Track Markdown + Plugin Styling** *(Recommended)* | Option B: Render-Time Only (Obsidian Plugin / CSS) |
| --- | --- | --- |
| Governing decision fit | **Aligned** with `decisions:album-tracks-are-stored-projections` ("clean document in Source mode, GitHub, and PDF"; explicitly rejects render-time hydration). Matches Bob Prose's own architecture. | **Conflicts** with `decisions:album-tracks-are-stored-projections`; creates a two-plane split where Source mode and desktop Reading disagree. |
| Source mode, Mobile, GitHub, `-M` PDF | **Works everywhere** on day one; `-M` PDF auto-suppresses pandoc renumbering. | **No numbers** in Source mode, Mobile, GitHub, or `-M` PDF. |
| Obsidian native Outline sidebar & `#` autocomplete | **Shows numbers** natively. | **No numbers** in native Outline sidebar. |
| Live Preview cursor & Vim motions | Real text styled with `Decoration.mark` — Vim `^`/`0`/yank/copy work naturally. | Requires `Decoration.widget` before headings; copy/paste omits numbers and Vim line-start feels synthetic. |
| Git diff churn | Non-zero on insertion near start of a numbered track — **mitigated cleanly by per-album/field opt-in** (and small on focused chapters of 4–15 items). | Zero Git diff churn. |
| Existing plugin coupling | Requires updating `trackCardOpenRecordTarget`, `trackCardMemberRows`, and `trackHeaderBodyStyleLines` (a clean, bounded change). | Zero link-stripping needed. |

**Conclusion:** Stored Markdown written by `bob albums sync` — enhanced visually by `bob-ledger-tools` — is clearly superior and stays faithful to both `decisions:album-tracks-are-stored-projections` and Bob Prose.

### 3.2 What Gets Numbered: Comparing Four Heading-Numbering Models

Tested directly against `sase_blog_zettel/tracks/section/what.md` (6 own records + 9 subtracks, 49 total zettels) and `what/macros.md` (leaf subtrack, 6 zettels):

| Model | `what.md` (parent chapter) | `what/macros.md` (leaf subtrack) | Verdict |
| --- | --- | --- | --- |
| **M1: Page-local structural headings (subtracks + records in `H2`–`H6`; skip record body)** *(Recommended)* | `1.`–`6.` own records (`### Notes` unnumbered); `7.`–`15.` subtracks (`7.1`–`7.6` records; `#### Notes` unnumbered) | `1.`–`6.` records (`### Notes` unnumbered) | **Winner.** 1-to-1 with Markdown hierarchy, Records cabinet, and PDF Contents. Zero `.1 Notes` noise. Scales cleanly to arbitrary depth and leaf→parent promotion. |
| **M2: All headings (Prose N1–N5 verbatim)** | Same as M1 **plus** `3.1 Notes`, `4.1 Notes`, `7.3.1 Notes`, `7.5.1 Notes`… (27+ `.1 Notes` headings) | `3.1 Notes`, `5.1 Notes` | **Rejected.** Clutters every record with `.1 Notes`; conflates "record inside subtrack" with "Notes inside record." |
| **M3: Subtracks only (records unnumbered)** | Own records unnumbered; `1.`–`9.` subtracks; subtrack records unnumbered | **0 numbers** (70 of 71 live vault tracks get zero numbers!) | **Rejected.** Leaves every leaf subtrack unnumbered and never produces `3.4` anywhere in the current vault. |
| **M4: Field-global choice numbers (`2.` = `what`, `2.1` = `macros`, `2.1.1` = record)** | **Breaks on own records:** `what` is `2.` and `macros` is `2.1` — own records have no valid slot (`2.0.1` is ugly; shifting `macros` to `2.7` destroys the global number). | Records start at `2.1.1` (and `future.md` starts at `5.1`, `breakfast.md` at `2.1`). Reordering one choice rewrites every track in the field. | **Rejected.** Mixed parent chapters break global numbering; even `sase_blog_contents.md` disagrees with choice ordinals because `intro` is unnumbered preamble there. |
| **M5: Unnumbered own records on parent chapters, `1.`–`9.` on subtracks + `1.1` on subtrack records** | Own records unnumbered; `1.` `📜 Prompt language` → `1.1` `Agent Control Flow` | `1.` `Agent Control Flow` | **Rejected.** Adding 1 empty stub subtrack under a 10-record leaf track makes all 10 real records suddenly lose their numbers; at depth 2+, direct records become unnumbered orphans sandwiched inside a numbered tree. |

**Why M1 wins despite mixed H2s on `what.md`:** On `what.md`, `1.`–`6.` are own records and `7.`–`15.` are subtracks. While subtrack #1 starting at `7.` is a minor trade-off (inherited from `decisions:album-subtracks-nest-by-choice-parent`, which deliberately puts own records at H2 before subtracks at H2 without inventing a synthetic `## Overview` wrapper), M1 is the **only** model that is completely consistent across leaf tracks, leaf subtracks, parent chapters, empty stubs, and depth-2+ sub-subtracks, while mapping **1-to-1** to Obsidian's Outline sidebar, the Track Card's Records cabinet, and Track PDF Edition Contents.

```mermaid
---
title: "Which headings in a track page get numbered?"
accTitle: "Track heading numbering decision flow"
accDescr: "Routes each heading in a generated track page by opt-in setting, heading role, and Markdown depth."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  OPT{{"`**Numbering enabled?**`"}}
  ROLE{{"`**Heading role?**`"}}
  LVL{{"`**Level H2 to H6?**`"}}
  UNNUM_OFF["`**Unnumbered**<br/>Keep current bytes`"]
  UNNUM_BODY["`**Unnumbered**<br/>Preserves record body`"]
  BOLD["`**Bold fallback**<br/>Unnumbered past H6`"]
  NUM["`**Numbered heading**<br/>1. or 3.4 prefix`"]
  OPT -->|No| UNNUM_OFF
  OPT -->|Yes| ROLE
  ROLE -->|"Record body<br/>Notes or Draft"| UNNUM_BODY
  ROLE -->|"Subtrack or<br/>member record"| LVL
  LVL -->|No| BOLD
  LVL -->|Yes| NUM
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class OPT,ROLE,LVL decision
  class NUM outcome
  class UNNUM_OFF,UNNUM_BODY,BOLD muted
```

*Caption: Only Bob-generated structural headings (subtracks and member records within `H2`–`H6`) receive section numbers; record-body headings stay unnumbered so every numbered heading maps 1-to-1 to the Records cabinet and never adds `.1 Notes` clutter.*

### 3.3 Configuration Default: Opt-In (`false`) vs. Opt-Out (`true`)

| Default when `track_section_numbers` is absent | Immediate vault impact | Pros | Cons |
| --- | --- | --- | --- |
| **`false` (opt-in via `true` or `[field, ...]`)** *(Recommended)* | **0 files change** until Bryan adds `track_section_numbers: [section]` to `sase_blog_zettel.md`. | Spares 56/71 alphabetical directory & triage tracks from noise (`1. 9`, `2. 1 Walnut`) and 80-line Git churn; zero cross-host ping-pong during release-train rollout; all existing track goldens remain byte-identical. | Requires adding one YAML line to opt an album/field in. |
| **`true` (opt-out via `false` or `[field, ...]`)** | All 71 tracks across 6 albums rewrite on first sync. | Matches Prose (`section_numbers` default `true`) and `tracks:` (default `true`); zero YAML needed for new albums. | Numbers `movies`, `eat`, `adventures`, `subscriptions`, `status/seed` by default; forces opting out 5+ albums; causes nightly ping-pong until every host upgrades `bob`. |
| **`outlined` (auto-on only for fields with subtracks)** | Only `sase_blog_zettel/tracks/section/*` turns on automatically. | Hits the exact right field in today's vault with zero YAML. | Non-obvious magic: a flat blog outline gets no numbers, while adding one subtrack to `eat` suddenly numbers every restaurant; still causes rollout ping-pong. |

---

## 4. Justified Adjustments to the Requirements

Every deviation or refinement from the raw request is called out explicitly here for Bryan's approval:

1. **Make numbering opt-in per album or field (`track_section_numbers: true | false | [field, ...]`, default `false`).**
   Because 79% of live tracks are alphabetical directories or triage buckets with real digit-leading titles (`9`, `1 Walnut`, `30 Burger`, `787 Coffee`) and up to 88-line alphabetical insert churn — and because opt-in prevents cross-host nightly ping-pong under `decisions:bob-cli-releases-ride-a-daily-train` — defaulting to `false` and enabling `track_section_numbers: [section]` on `sase_blog_zettel.md` is strictly safer and cleaner. *(Easy reversal: if Bryan wants numbers on directories like `eat` and `adventures` too, flipping the default to `true` is a one-line constant change once every host is upgraded.)*
2. **Number structural headings only (subtracks + member records within `H2`–`H6`); keep record-body headings (`### Notes`, `### Draft`) unnumbered.**
   Eliminates 143+ `.1 Notes` headings, preserves 1-to-1 parity across stored headings, the Track Card Records cabinet, and Track PDF Edition Contents (where body headings are already unnumbered `.bob-micro` labels), and keeps `Open track record at this section` jumps to `#Notes` working natively. Structural headings demoted past `H6` to bold paragraphs (`**title**`) also stay unnumbered, matching Prose Rule N1.
3. **Keep numbering page-local (`1.`, `7.1`), never field-global, and number leading emoji headings with the number first (`## 7. 📜 Prompt language (macros)`).**
   Page-local matches extracted prose notes and avoids colliding with parent-chapter direct records. Placing the number first preserves the exact Bob Prose token grammar and lets `.bob-track-secno` hang cleanly in the left margin while the emoji anchors the title edge.
4. **Emit `section_numbers: true` in generated track frontmatter only when numbered (omit when unnumbered).**
   Gives `bob-ledger-tools` a deterministic, local-first gate (no subprocess, no report wait) so digit-leading record titles (`2.0 Architecture`, `1.5 Million`) on unnumbered tracks are never mis-stripped or mis-styled, while unnumbered track pages stay byte-identical to today.
5. **Bring Prose's hanging-number typography to Track Card without adopting `.bob-article` serif/narrow styling or adding a Track Card `§` toggle button.**
   Tracks are read-only projections configured on the Album note, not per-page mutable prose notes; a Track Card toggle button would either silently rewrite an entire album's tracks or add dead chrome. Hanging margin numbers should also gate on `.is-readable-line-width` and `@container bob-track (min-width: 54rem)` (wider than Prose's `46rem` because tracks don't narrow `--file-line-width` to `40rem`), ensuring multi-digit labels like `15.10` never clip.
6. **Upgrade `bob-ledger-tools` to strict 3-way heading classification (`section` vs `record` vs `body`) and strip numbers on source-record jumps.**
   Fixes a pre-existing edge case in `249ze`/`249zf0` where body headings (`### Notes`) can leak into Records cabinet / record-heading classes, and prevents `trackCardOpenRecordTarget` (`249zg`) from constructing broken `record#<number> <title>` anchors.
7. **Phase delivery: Stored tracks + Obsidian Track Card in Phase 1; Track PDF Edition parity in Phase 2.**
   Plain `-M` PDF prints already render stored numbers cleanly on day 1. Structured `bob ref create <track>` Track Editions synthesize directly from source records and have existing `Section i of n` group kickers that should be harmonized with section numbers cleanly in Phase 2 rather than bloating Phase 1.

---

## 5. Recommended Solution

### 5.1 Architecture & Ownership

```mermaid
---
title: "Who owns track section numbers across Bob?"
accTitle: "Track section numbering ownership across bob-cli and bob-plugins"
accDescr: "Shows album config feeding bob albums sync to write numbered track Markdown, consumed locally by bob-ledger-tools and separately by Track PDF editions."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TB
  subgraph CONFIG["Album Note YAML"]
    CFG["`**track_section_numbers**<br/>false, true, or field list`"]
  end
  subgraph CLI["bob-cli — Single Writer"]
    SYNC["`**bob albums sync**<br/>Writes numbers and gate`"]
    PDF["`**bob ref create**<br/>Track PDF edition (Phase 2)`"]
  end
  subgraph VAULT["Stored Track Page"]
    MD["`**Track Markdown**<br/>section_numbers: true + H2–H6`"]
  end
  subgraph PLUGIN["bob-ledger-tools — Local-First Reader"]
    LOOK["`**Reading + Live Preview**<br/>Muted hanging .bob-track-secno`"]
    CAB["`**Records Cabinet + Jumps**<br/>Aligned column, stripped link`"]
  end
  CFG -->|"configures"| SYNC
  CFG -.->|"same rule (Phase 2)"| PDF
  SYNC ==>|"writes bytes"| MD
  MD -->|"reads locally"| LOOK
  MD -->|"reads locally"| CAB
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class CFG muted
  class SYNC,MD focus
  class LOOK,CAB outcome
  class PDF muted
  class PDF proposed
  style CONFIG fill:none,stroke:#6B7280
  style CLI fill:none,stroke:#3B78C2
  style VAULT fill:none,stroke:#3B78C2
  style PLUGIN fill:none,stroke:#2E7D4F
```

*Caption: `bob albums sync` is the single writer of stored numbers and the `section_numbers: true` gate, letting `bob-ledger-tools` style hanging margins and strip jump targets locally with zero subprocesses while Track PDF editions share the same rule in Phase 2.*

### 5.2 Album Configuration Contract (`bob-cli`)

Add top-level optional YAML key `track_section_numbers` on `<album>.md`, mirroring `tracks:` (`src/native/albums/mod.rs`):

```yaml
# Example: sase_blog_zettel.md
walk_by: section
index_group_by: section
track_section_numbers: [section]   # or `true` (all tracked fields) / `false` (none; default when absent)
```

- **Validation & fail-closed safety:**
  - Accepted shapes: absent (default `false`), boolean `true`/`false`, or YAML sequence of string field keys.
  - Invalid shape (e.g., `track_section_numbers: yes`, integer, mapping, empty value, non-string element) → warning `album_track_section_numbers_invalid` (`key_path: "track_section_numbers"`), **holds track sync for the album** so a YAML typo never rewrites or churns pages.
  - Unknown field, non-Choices field, or a field excluded by `tracks:` in a list → warning `album_track_section_numbers_invalid` (`key_path: "track_section_numbers.<key>"`); skipped while valid listed fields still apply.
  - Does **not** alter `schema_fingerprint` (matching `tracks:` and `index_group_by:`), so `bob albums update` stays unaffected.
- **Additive JSON & capability (`src/native/albums/report.rs`, `tracks_sync.rs`):**
  - Append `"album_track_section_numbers_v1"` to top-level `capabilities` (additive, no `!` contract break).
  - Add `"section_numbers": true | false` to each object in `tracks.fields[]` and `"section_numbers": "default" | "all" | "listed" | "off" | "invalid"` on `tracks`.

### 5.3 Track Markdown Rendering Contract (`src/native/albums/track_render.rs`)

- **Frontmatter:** When `declaration.track_numbering_enabled(&membership.field)` is `true`, emit `section_numbers: true` directly before `aliases:`. When `false`, omit it (zero byte change for unnumbered tracks).
- **Numbering grammar (shared with `src/native/prose/sections.rs`):**
  - Path of 1-based ordinals `path: &[usize]`:
    - `path.len() == 1` → `format!("{}.", path[0])` (`1.`, `2.`, …, `15.`)
    - `path.len() >= 2` → dot-joined with no trailing dot (`7.1`, `9.2.1`, `3.4`)
- **Tree traversal (`TrackRenderCtx`):**
  - At every container (`depth = 0` at page root; `depth = d` inside a subtrack), maintain a single 1-based `ordinal` across direct records (`render_own_records`) followed by child subtracks (`render_section`).
  - For each direct record at `level = 2 + depth`: if `section_numbers && level <= 6`, emit `#…# {num} {title}`; otherwise emit unnumbered `heading_at(level, title)`. Record-body headings (`demote_and_neutralize`) are **never numbered**.
  - For each child subtrack at `level = 1 + (depth + 1) = 2 + depth`: increment `ordinal`, build `child_path`, emit `#…# {num} {label}` when `section_numbers && level <= 6`, and recurse with `(child_path, depth + 1)`. Empty subtrack stubs **still consume an ordinal and get numbered**, matching Prose Rule N1 and preventing renumbering when the first record arrives.
- **Trailer compatibility:** Keep `TRACK_VERSION = 1`. Existing Bob-signed pages automatically classify `Stale` (never `Edited`) on toggle and refresh cleanly in one guarded `bob albums sync` commit.

### 5.4 Worked Examples (Real Vault Notes)

#### A. Parent Chapter (`sase_blog_zettel/tracks/section/what.md`)

Stored Markdown (excerpt):

```markdown
---
parent: "[[sase_blog_zettel]]"
type: "[[track]]"
album: "[[sase_blog_zettel]]"
track_field: section
track_value: what
title: 🧱 What is SASE?
summary: "SASE as a whole: a meta-harness of many abstractions, and the bets behind its shape."
section_numbers: true
aliases:
  - SASE Blog Zettel · Section · 🧱 What is SASE?
---
...
## 1. Breadth and Depth
[[sase_blog_zettel/breadth_and_depth|↗ Zettel]] · 🌱 Seed · Added 2026-12-03
...
## 3. Recursive SASE Improvement
[[sase_blog_zettel/recursive_sase_improvement|↗ Zettel]] · 🌱 Seed · Added 2026-11-22
...
### Notes
- *2026-11-22 00:00* — With a different name than SASE?
...
## 7. 📜 Prompt language (macros)
[[sase_blog_zettel/tracks/section/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed

*Prompts as a language: macros, alternations, waits, and deterministic control flow.*

### 7.1 Agent Control Flow
[[sase_blog_zettel/agent_control_flow|↗ Zettel]] · 🌱 Seed · Added 2026-11-21
...
### 7.3 Layers of Prompt Management
[[sase_blog_zettel/layers_of_prompt_management|↗ Zettel]] · 🌱 Seed · Added 2026-11-21
...
#### Notes
- *2026-11-21 00:00* — This section should mention that the prompt stash...
...
## 8. 🤖 Agent CLIs
[[sase_blog_zettel/tracks/section/what/the_agent_cli|↓ Section]] · 4 zettels · 🌱 4 seed
```

Rendered in wide desktop Reading view (with hanging `.bob-track-secno` in the left gutter):

```text
    1.  │ Breadth and Depth
        │ ↗ Zettel · 🌱 Seed · Added 2026-12-03
        │
    3.  │ Recursive SASE Improvement
        │ ↗ Zettel · 🌱 Seed · Added 2026-11-22
        │ Notes                                  ← unnumbered, quiet
        │ • 2026-11-22 00:00 — With a different name than SASE?
        │ ────────────────────────────────────────────────────────
    7.  │ 📜 Prompt language (macros)            ← number in left gutter;
        │ ↓ Section · 6 zettels · 🌱 6 seed         emoji flush at text edge
        │ Prompts as a language: macros, alternations, waits...
        │
   7.1  │ Agent Control Flow
   7.2  │ Alternations
   7.3  │ Layers of Prompt Management
        │ Notes                                  ← unnumbered
```

#### B. Leaf Subtrack (`sase_blog_zettel/tracks/section/what/macros.md`)

```markdown
## 1. Agent Control Flow
## 2. Alternations
## 3. Layers of Prompt Management
### Notes
## 4. Model Alias Pools
## 5. The Prompt Composer
### Notes
## 6. The Wait Directive
```

#### C. Unnumbered Directory (`eat/tracks/category/coffee.md` — default `false`)

Remains **100% byte-identical** to today (`## 787 Coffee`, `## Ahrres`, …), with no `section_numbers` key and zero Git churn.

### 5.5 Obsidian Presentation & Plugin Changes (`bob-plugins/plugins/bob-ledger-tools`)

All plugin logic stays strictly local-first (zero `bob` spawns, zero vault writes, zero reliance on the album report):

1. **Managed frontmatter & shared parser (`249ze-track-card-model.js`):**
   - Add `section_numbers: true` to `TRACK_CARD_MANAGED_KEYS` (read-only lock in Property Editor & Properties cabinet).
   - Expose `sectionNumbers: frontmatter.section_numbers === true` on `trackCardModel(...)`.
   - Add `trackCardStripSectionNumber(title)` using the exact Prose token pattern `^(\d{1,3}\.|\d{1,3}(?:\.\d{1,3})+\.?)(?:[ \t]+|$)`, stripping **at most one** leading token — **only** when `sectionNumbers === true` AND `kind` is `"section"` or `"record"`. (So `## 4. 2.0 Architecture` strips `"4."` and keeps `"2.0 Architecture"`, while unnumbered `## 2.0 Architecture` strips nothing!)
2. **Strict 3-way heading classifier (`249zf0-track-card-header-region.js` & `249ze-track-card-model.js`):**
   - Classify each `H2`–`H6` outside fences by its immediately following non-blank line:
     - `^\[\[[^\]|]+\|↓\s` → `"section"`
     - `^\[\[[^\]|]+\|↗\s` → `"record"`
     - Anything else (`### Notes`, `#### Notes`, `### Draft`) → `"body"` (excluded from `.bob-track-secno`, section/record styling, and the Records cabinet).
   - In `trackHeaderBodyStyleLines(text, { sectionNumbers })`, attach `{ token, from, to }` offsets for each numbered structural heading.
3. **Reading view hanging numbers & clean release (`249zf0-track-card-header-region.js` & `249zf-track-card-host.js`):**
   - In `trackHeaderTagBodyReading`: on each `"section"` / `"record"` heading when `section_numbers: true`, wrap the exact leading number token in `<span class="bob-track-secno">…</span>` (mirroring `bob-articles`'s safe first-text-node splitter; idempotent if already wrapped).
   - Track wrapped spans in `entry.secnoWrapped` and unwrap them cleanly in `trackCardReleaseHeaderEntry` (also adding missing cleanup for `bob-track-card-section-heading`, `bob-track-card-section-meta`, `bob-track-section-lede`).
4. **Live Preview decorations (`249zf3-track-card-editor.js`):**
   - Inside `trackCardBodyLineDecorations`, emit `Decoration.mark({ class: "bob-track-secno" })` over each numbered structural heading's token range. Because line decorations sit at `(line.from, line.from)` and token marks sit after `#…# `, both merge cleanly in `RangeSetBuilder` with O(headings) cost.
5. **Records cabinet (`241te-plugin-cabinet-track-records.js`):**
   - When `model.sectionNumbers` is true, render each row with a dedicated `<span class="bob-track-records-number">7.1</span>` column (muted, `tabular-nums`, right-aligned or fixed min-width) beside `<span class="bob-track-records-title">Agent Control Flow</span>` — visually matching Prose Card's Outline cabinet (`249p`).
   - Use clean de-numbered `title` for `aria-label` / tooltips / `↗` record links, and `rawTitle` (plus `headingIndex` / `occurrence`) for Reading-view `scrollIntoView`.
6. **Source-record navigation & Edit Guard (`249zg-track-card-ux.js`):**
   - Pass `{ sectionNumbers }` into `trackCardOpenRecordTarget`. Strip at most one leading token from `headingText` and `label` **only** when `sectionNumbers === true` and the heading is a structural `"record"` heading — leaving body headings (`### Notes`, `### 1.5 Caveat`) intact so `record#Notes` and `Open Agent Control Flow` always resolve cleanly.
7. **Typography & CSS (`plugins/bob-ledger-tools/styles.css`):**
   - `.bob-track-card-surface .bob-track-secno`: `color: var(--text-muted); font-weight: var(--font-normal); font-variant-numeric: tabular-nums;` (and `color: var(--text-faint)` inside `.bob-track-card-section-heading` so numbers stay quieter than muted subtrack titles).
   - Responsive hanging margin in Reading view, gated on **both** `.is-readable-line-width` and `@container bob-track (min-width: 54rem)` (with `overflow: visible; position: relative` on headings and `@media print` / `@media (forced-colors: active)` rules), so full-width panes and narrow split panes fall back cleanly inline with zero clipping.
   - Add subtle top breathing room (`margin-block-start`) on `.bob-track-card-section-heading` so the shift from direct records (`1.`–`6.`) to subtracks (`7.`–`15.`) reads effortlessly.
   - *(Optional polish, low cost):* Mirror Bob Prose's bottom status-bar indicator (`§ 7.3`, hover: `Layers of Prompt Management`) for active numbered track views, derived purely from local source/metadata cache.

### 5.6 Verification, Rollout, and Phase 2

- **`bob-cli` tests:** Unit tests for `track_section_numbers` parsing/validation/holds, recursive numbering across flat tracks / leaf subtracks / mixed parent chapters / depth-2+ / empty stubs / past-`H6` bold fallback, record-body headings staying unnumbered, digit-leading record titles (`787 Coffee`, `2.0 Architecture`), `TRACK_VERSION = 1` stale-vs-edited classification, and byte-identical goldens when numbering is off.
- **`bob-plugins` tests:** Unit tests in `scripts/test-ledger-tools-track-card.cjs` covering 3-way heading classification, `section_numbers: true` vs absent gating, `2.0 Architecture` non-stripping when off and single-token stripping when on, `trackCardOpenRecordTarget` on numbered records and unnumbered `### Notes`, Records cabinet number column, and clean unwrap on release. Extend `scripts/obsidian-track-ui-e2e.cjs` (`acceptance` suite) with a numbered nested chapter verifying hanging-number geometry at wide pane, inline fallback at narrow pane and 200% zoom, zero horizontal overflow, light & dark themes, and working `↗` / `Open track record at this section` jumps.
- **Rollout order:**
  1. Ship `bob-cli` (additive capability `album_track_section_numbers_v1`, default `false`) through the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) and confirm every host running `bob nightly` has upgraded.
  2. Ship `bob-plugins` (`bob-ledger-tools`) and deploy via `bob plugins sync`.
  3. Pilot by adding `track_section_numbers: [section]` to `sase_blog_zettel.md`, running `bob albums sync -d` to inspect the diff, then `bob albums sync`. Verify `what.md` and `what/macros.md` in Obsidian Reading view, Live Preview, and Source mode.
  4. **Phase 2 (Track PDF Editions):** Propagate `track_section_numbers` into `album_projection.rs` / `serialize.rs` / `note.lua` so `bob ref create <track>` carries matching numbers in Contents, PDF bookmarks, and headings, harmonizing or suppressing redundant `Section i of n` kickers on numbered track editions.

### 5.7 Open Decisions for Bryan

Before writing the implementation plan, only two quick preference calls remain:

1. **Default behavior:** Keep our recommended **opt-in (`default: false`)** — enabling `track_section_numbers: [section]` on `sase_blog_zettel.md` first — OR flip to **opt-out (`default: true`)** if you want numbered entries across directories like `eat` and `adventures` as well?
2. **Track PDF Editions timing:** Keep structured `bob ref create <track>` numbering as **Phase 2** (relying on `-M` for numbered prints initially), or include it in the same epic?
