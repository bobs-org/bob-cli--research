# Hiding `#hide` Note Bullets in Album Tracks, Ref PDFs, and Ref Notes

**Date:** 2026-12-08  
**Author:** Researcher `gem`  
**Scope:** `bob-cli` (stored Album Tracks, `bob ref create` snapshot PDFs/audio, Ref Note metadata/CLI) and `bob-plugins` (Track Card, Ref Card, optional source-note styling)  
**Governing Decisions:** `decisions:album-tracks-are-stored-projections`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:reference-sources-are-preserved-write-once`, `decisions:code-copy-reads-render-time-catalog`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:recurring-occurrences-walk-when-due`, `decisions:task-block-anatomy`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:notebook-routes-write-notes`

---

## 1. Executive Summary & Recommended Verdict

**Verdict: Yes — this is a strong, architecturally sound feature, provided five concrete adjustments are adopted before implementation.**

Co-locating working/editorial annotations (such as AI triage recommendations, merge/fold notes, and scratch cross-references) directly inside source Record Notes is ergonomically superior to moving them into sidecar files or wrapping them in Obsidian `%%...%%` comments, because they stay editable in place and keep Obsidian wikilinks and backlinks alive. Filtering those `#hide`-tagged note bullets out of **reader-facing projections** (stored Album Tracks, `bob ref create` PDFs, and `-L/--listen` audio) while surfacing a quiet, truthful count of hidden bullets across Tracks, Ref PDFs, and Ref Notes solves the clutter problem cleanly without losing provenance.

### Five Justified Adjustments to the Original Requirements

| # | Original Requirement | Recommended Adjustment | Why It Is Justified |
|---|---|---|---|
| 1 | Add `-H\|--show-hidden` to `bob ref create` | Use **`-U, --show-hidden`** (keep `--show-hidden`, change short flag from `-H` to `-U`; mark `.conflicts_with("plain")`) | **Hard CLI collision:** `-H, --html <FILE>` already exists on `bob ref create` (`src/native/highlights_ref/create.rs:514-520`). Per `cli_rules.md` and `decisions:bob-cli-releases-ride-a-daily-train`, existing short flags cannot be hijacked. Uppercase `-U` (**U**nhide) matches the existing Vault-notes option convention (`-C`, `-M`, `-S`). |
| 2 | Hide any note bullets containing `#hide` | Scope strictly to **non-task list items (note bullets) and their entire indented subtrees**; **never** hide `#task` lines or managed task logs | `#task ... #hide` already has a governed meaning (`decisions:recurring-occurrences-walk-when-due`): omit from review walks, but *keep* in project/area snapshots (`note_snapshot/obsidian.rs:130`). Subtree inheritance is mandatory because child bullets (`Why:`, `Where:`, `Fix:`) do not repeat `#hide`. |
| 3 | Indicate hidden counts in "track notes and ref notes (and ref PDFs)" | Distinguish **Ref PDFs** (which render vault note bullets) from **Ref Notes** (`ref/notes/*.md`, Highlights wrapper notes). Show counts on **all three surfaces**, using a **Two-Tier Quiet Provenance** pattern | A Ref Note does not contain vault note bullets; it carries synced frontmatter metadata and a Ref Card. Passing `hidden_notes: N` (zero-omitted) through the PDF page-1 marker into Ref Note frontmatter exposes the count on Ref Cards and `bob ref show` without changing Highlights annotation semantics. |
| 4 | Render hidden-bullet indicators in Ref PDFs | **Fix a confirmed live bug in `note.lua:1080-1113`** and extend `masthead.omitted` to `Track`, `Record`, and `Ordinary`/`Notebook` snapshots | Empirically verified with `pandoc 3.1.11.1`: `note.lua` guards `bob-omitted` inside `if is_meta_list(stats)`, silently dropping `bob-omitted` whenever `bob-stats: []` (which is *always* true for Album, Track, Record, Ordinary, and Notebook PDFs!). |
| 5 | Restore "today's behavior" when `--show-hidden` is passed | Restore hidden bullets inline **and render `#hide` as a subtle muted `hidden` pill** rather than silently dropping the tag | Today `STRUCTURAL_TAGS` (`obsidian.rs:130`) strips `#hide`, making hidden bullets visually indistinguishable from normal notes. When a reader explicitly asks for `-U/--show-hidden`, they need to tell *which* bullets are the hidden ones. |

### Recommended Design in One Sentence

Build **one pure Rust hidden-note filter** shared by `track_render.rs` and `note_snapshot/`, and present hidden counts via **Two-Tier Quiet Provenance**: a document-level summary (Track frontmatter + `[!track]` tally + Track Card muted eye-off chip; Ref PDF `bob-omitted` masthead + CLI `omitted:` line; Ref Note frontmatter `hidden_notes` + Ref Card muted eye-off readout) paired with a zero-extra-line per-record cue (`· 1 hidden note`) on Album Track and Album/Track PDF record meta lines — stripping empty `## Notes` headings cleanly and allowing all-hidden records to compact cleanly into `Row` cards.

---

## 2. Ground Truth & Current-State Architecture

### 2.1 What the Reference Screenshot Shows

The example screenshot (`~/tmp/screenshots/20261208_105531.png`) displays two Album Record Notes side by side in Obsidian (`sase_blog_zettel/research_swarms` and `sase_blog_zettel/types_of_tokens`, both carrying `RECORD · SASE BLOG ZETTEL · ZETTEL` cards):

1. **Left pane — `sase_blog_zettel/research_swarms.md` (partial-hide case):**
   Under `## Notes`, there are two top-level note bullets:
   - Bullet 1 (visible, substantive): `*2026-12-03 00:00* — Maps to the following SWE journey: ...`
   - Bullet 2 (hidden, AI triage annotation):
     ```markdown
     - 2026-12-07 12:57 — 🤖 Rec: ⚓ Anchor · ★ 5A · triage p.9 #hide
       - Why: Strong, distinct standalone thesis (independent agents + single-pass synthesis); core of the post.
       - Where: §2.3 Multi-Agent Orchestration & Patterns (dedicated subsection / standalone zettel; anchor for merged notes).
       - Fix: Rewrite as a crisp 5-line claim; absorb token-type note.
     ```
2. **Right pane — `sase_blog_zettel/types_of_tokens.md` (all-hidden case):**
   Under `## Notes`, the **only** top-level bullet is a hidden triage note:
   ```markdown
   - *2026-12-07 12:57* — 🤖 **Rec: 📎 Fold → Research Swarms** · split · triage p.12 #hide
     - Why: Strong thesis ("context tokens vs. compute tokens") ...
     - Where: Fold into [[sase_blog_zettel/research_swarms|Research Swarms]] (context isolation as its primary mechanism) ...
     - Alt: Split into two crisp paragraphs ...
   ```
3. **Obsidian Linked Mentions (bottom left):**
   Other zettels (`areas_of_responsibility`, `bob_task_events`) have `#hide` triage notes linking to `[[sase_blog_zettel/research_swarms|Research Swarms]]`, and Obsidian's backlink pane surfaces them precisely because `#hide` notes are live Markdown rather than `%%...%%` comments.

**Four design constraints emerge immediately from this screenshot:**
- **Subtree inheritance:** `#hide` appears only on the parent bullet; its three indented children (`Why:`, `Where:`, `Fix:` / `Alt:`) do not repeat `#hide`. Hiding the parent must remove the entire subtree and count it as **1 hidden note**, not 4.
- **All-hidden `## Notes` section:** Hiding `types_of_tokens`'s single bullet leaves `## Notes` with **0 visible bullets and 1 hidden bullet**. An orphan `### Notes` heading with empty space below it would look broken; silently dropping the section with no indicator would hide the fact that notes exist on the source record.
- **No timestamp assumption:** The left bullet uses plain `2026-12-07 12:57 — ...` while the right uses italicized `*2026-12-07 12:57* — ...`, and note bullets in Bob also appear without timestamps under custom headings, notebooks, tasks, and drawers. Matching must depend solely on the `#hide` tag on a non-task list item.
- **Source notes stay live:** Bryan intentionally keeps `#hide` bullets visible and editable in source Record Notes (and indexed by Obsidian backlinks); hiding belongs in **read/publish projections**.

---

### 2.2 Three Rendering Surfaces & How They Work Today

```mermaid
flowchart TD
    Source["Source Vault Notes<br/>(Records, Notebooks, Projects, Areas)"]
    Shared["Proposed Shared Pure Filter<br/>filter_hidden_note_bullets()"]

    Source --> Shared

    Shared -->|"always hide"| TrackRender["Stored Album Tracks<br/>bob albums sync<br/>(track_render.rs)"]
    TrackRender --> TrackFile["&lt;album&gt;/tracks/.../&lt;key&gt;.md<br/>frontmatter + [!track] + record meta"]
    TrackFile --> TrackCard["Obsidian Track Card<br/>(bob-plugins: 249ze / 249zf0)"]

    Shared -->|"hide unless -U/--show-hidden"| EditionProj["Edition Snapshots<br/>Album / Track / Record<br/>(album.rs + album_projection.rs)"]
    Shared -->|"hide unless -U/--show-hidden"| NoteProj["Ordinary &amp; Bob Snapshots<br/>Area / Project / Notebook / Note<br/>(plan.rs + obsidian.rs + visibility.rs)"]

    EditionProj --> Serialize["projected.md Serializer<br/>(serialize.rs)"]
    NoteProj --> Serialize

    Serialize --> RefStore[".bob/ref-sources/<br/>projected.md, code.json, links"]
    Serialize --> Listen["Audio Narration<br/>-L / --listen"]
    Serialize --> Pandoc["Pandoc + note.lua + note.tex<br/>→ Highlights Ref PDF"]

    Pandoc --> Marker["Page-1 PDF Marker<br/>hidden_notes: N (when &gt; 0)"]
    Marker --> RefSync["bob ref sync / scan<br/>(COMMON_USER_FIELDS)"]
    RefSync --> RefNote["Ref Note: ref/notes/&lt;stem&gt;.md<br/>frontmatter: hidden_notes: N"]
    RefNote --> RefCard["Obsidian Ref Card &amp; bob ref show<br/>(249u-plugin-ref-note-card-readouts.js)"]
```

#### Surface A — Stored Album Tracks & Track Card (`bob albums sync` + `bob-plugins`)
- **Producer:** `src/native/albums/track_render.rs` (`projected_member_body()` -> `record_chrome()` -> `strip_empty_notes_sections()` -> `strip_redundant_h1_for_album()` -> `demote_and_neutralize()`).
- **Ownership:** Track pages are stored, Bob-owned, read-only projections signed with `<!-- bob:track v1 sha256:<digest> -->` (`decisions:album-tracks-are-stored-projections`). Keeping `TRACK_VERSION = 1` (`track_render.rs:38`) ensures existing signed tracks classify as `Stale` and auto-refresh on the next `bob albums sync` without manual intervention.
- **Plugin coupling (`bob-plugins`):**
  - `plugins/bob-ledger-tools/src/249zf0-track-card-header-region.js` strictly validates the generated `[!track]` header via `trackHeaderParseTally()` (lines 251–275). Good news: its fragment regex `/^(?:[^\s\d]\S* )?\d+(?: \S.*)?$/` (line 272) *already* accepts `1 hidden note` or `7 hidden notes` without rejecting the header as damaged — though Track Card still needs explicit recognition so the absorbed card displays a dedicated muted chip rather than treating it as a status group.
  - `249zf0-track-card-header-region.js:115` styles the first non-quote line containing `[[...]]` under every record heading as `bob-track-card-record-meta`. Appending ` · 1 hidden note` to a record's meta line automatically inherits that muted styling!
  - `249ze-track-card-model.js:6-17` defines `TRACK_CARD_MANAGED_KEYS` for read-only Bob-owned frontmatter keys (`parent`, `type`, `album`, `track_field`, `track_value`, `track_parent`, `title`, `aliases`, `summary`, `section_numbers`). Adding `hidden_notes` here gives Track Card instant local-first access with zero `bob` subprocess calls.

#### Surface B — `bob ref create` Vault-Note Snapshots (Ref PDFs, Audio, `.bob/ref-sources/`)
There are **two distinct projection pipelines** inside `src/native/highlights_ref/note_snapshot/`:
1. **Album / Track / Record Editions** (`album.rs` + `album_projection.rs`):
   - **Important detail:** Snapshotting a stored track page does **not** render the stored track `.md` bytes (unless `-M/--plain` is passed). It reads the track's frontmatter as a route marker (`read_track_target`), loads the album and live source Record Notes directly through `record_chrome` (`album.rs:760-780`), and projects each record body with `project_edition_body` (`album_projection.rs`).
   - **Density coupling:** `member_density_for_edition()` (`album_projection.rs:1358-1378`) decides `AlbumDensity::Full` vs `Row` vs `Bare` by checking `!member.body_text.trim().is_empty()`. Filtering hidden notes **before** `body_text` is finalized allows a record whose *only* body was a `#hide` note (like `types_of_tokens`) to cleanly become a sleek `Row` card instead of an empty-looking `Full` card — and `render_edition_record()` (`serialize.rs:579-586`) **always** emits `bob-record-meta` on both `Full` and `Row` cards!
2. **Ordinary / Notebook / Area / Project Snapshots** (`plan.rs` -> `obsidian.rs` -> `transclusion.rs` -> `bob.rs` -> `visibility.rs`):
   - Parses Markdown into `Block::List { kind, items: Vec<ListItem> }` and `Block::Task(SnapshotTask)`.
   - Crucially, `obsidian.rs:130-135` currently lists `#hide` in `STRUCTURAL_TAGS` with the comment: *"Structural tags dropped from visible text. `#hide` never suppresses a row."* So today, `#hide` on a note bullet is silently deleted and the bullet renders in full.
   - Each `ListItem` in the snapshot AST already retains raw source info (`source: Option<TaskSource>`), and `visibility.rs` already tracks document omissions (`omitted_closed_tasks`, `omitted_self_snapshot_tasks`) and populates `SnapshotMasthead.omitted`.
3. **Downstream beneficiaries of snapshot-layer hiding:**
   - **`-L / --listen` (Audio narration):** Feeds `projected.md` to `sase listen render`, so hiding `#hide` bullets keeps AI triage metadata out of spoken audio automatically.
   - **`.bob/ref-sources/` (`decisions:reference-sources-are-preserved-write-once`, `decisions:code-copy-reads-render-time-catalog`):** Captures `projected.md`, `code.json`, and `links` after projection. Hiding `#hide` bullets before serialization keeps code blocks and links inside hidden notes from leaking into copy chips or link catalogs.
   - **`-M / --plain`:** Bypasses snapshot projection and formats raw Markdown directly (for a stored track page, prints the stored track `.md` verbatim). Just like `-C/--closed` and `-S/--section` (`create.rs:496,592`), `--show-hidden` must conflict with `--plain`.

#### Surface C — Ref Notes (`ref/notes/<stem>.md`) & Ref Card (`bob-plugins`)
- A **Reference Note** (`ref/notes/<stem>.md`) is the Obsidian wrapper around a PDF: YAML frontmatter, H1 title, reading-task embed, and a `## Highlights` managed region populated from Highlights.app annotations.
- Create-time metadata flows from `bob ref create` -> page-1 PDF marker (`compose_markdown_marker()` in `create.rs:5998-6043`, mirroring `return_links: true` which is stamped *only when active*) -> `bob ref sync`/`scan` (`COMMON_USER_FIELDS` in `src/native/highlights_ref/mod.rs:273-287`) -> Ref Note frontmatter -> `RefNoteFact` / `RefRow` (`src/native/ref_library/facts.rs`, `row.rs`) -> `bob ref show` and Obsidian's **Ref Card** (`plugins/bob-ledger-tools/src/249u-plugin-ref-note-card-readouts.js`).

---

### 2.3 Two Concrete Live Blockers Discovered in Codebase Verification

#### Blocker 1: `-H` Short-Flag Collision on `bob ref create`
In `src/native/highlights_ref/create.rs:514-520`, `-H` is already bound:
```rust
Arg::new("html")
    .short('H')
    .long("html")
    .value_name("FILE")
    .help("Replay a page saved from a real browser (use with a single web URL)")
```
Free uppercase short flags on `bob ref create` are `B, D, E, F, G, I, J, K, O, Q, R, U, V, W, X, Y, Z`. Because Vault-notes flags consistently use uppercase single letters (`-C/--closed`, `-M/--plain`, `-S/--section`), **`-U, --show-hidden`** (**U**nhide) is the cleanest non-breaking choice (with `-I, --include-hidden` or `-V, --show-hidden` as second-choice alternatives).

#### Blocker 2: Confirmed Live Bug in `note.lua` Silently Dropping `bob-omitted`
Inspecting `src/native/highlights_ref/note_snapshot/note.lua:1080-1113` and verifying directly against `pandoc 3.1.11.1`:
```bash
pandoc tests/fixtures/note_snapshot/album-contract.projected.md \
  -f commonmark_x -t latex \
  --lua-filter=src/native/highlights_ref/note_snapshot/note.lua
```
Even though `album-contract.projected.md` contains:
```yaml
bob-stats: []
bob-omitted: '12 legacy Source sections (-C restores) · 3 hidden keys'
```
the emitted LaTeX contains **zero** `\BobStatsBegin` and **no mention** of `legacy Source` or `hidden keys`.

**Root cause:** `note.lua:1080` wraps the entire stats + omitted masthead block inside `if is_meta_list(stats) then ... end`, and `is_meta_list(value)` (`note.lua:265-269`) returns `value.t == nil and #value > 0`. Whenever `bob-stats` is empty — which is **always** true for Album, Track, Record, Ordinary, and Notebook snapshots — `bob-omitted` is silently discarded!

Additionally, `album_projection.rs:635` and `create.rs:3674-3698` only assemble `masthead.omitted` and CLI `omitted:` output for `EditionKind::Album`, omitting `EditionKind::Track` and `EditionKind::Record`. **Fixing `note.lua` and extending `omitted` across all snapshot kinds is a mandatory prerequisite** so hidden-note counts actually render on Ref PDFs.

---

## 3. Critique of the Plan & Alternatives Considered

### 3.1 Is This Feature a Good Idea?
**Yes.** The screenshot exposes a classic knowledge-management tension: *author-facing editorial metadata* (AI triage recommendations, fold/split instructions, review rubrics) needs to live right next to the note it annotates, yet *reader-facing compilations* (Album Tracks, printed/tablet reading PDFs, spoken audio) are actively harmed by it. Tag-based hiding on note bullets solves this with minimal authoring friction and zero file duplication.

### 3.2 Evaluation of Alternative Approaches

| Alternative | Strengths | Weaknesses / Why Rejected |
|---|---|---|
| **A. Obsidian comments (`%%...%%`)** | Native Obsidian hiding in Reading View; zero CLI changes for simple lines. | Terrible ergonomics for multi-line nested bullets in Live Preview; disables Obsidian wikilink resolution and backlinks (breaking the `Linked mentions` workflow visible in the screenshot); provides no hidden-bullet counter or `-U/--show-hidden` toggle. |
| **B. New dedicated tag (`#meta`, `#triage`, `#omit`, `#private`)** | Zero semantic overlap with `#task #hide`. | Adds tag vocabulary to memorize; Bryan is *already* stamping `#hide` on real zettels in the vault (per screenshot). Because `#task` lines and plain note bullets are already syntactically distinct in Bob's parser, scoping `#hide` cleanly to non-task bullets eliminates the ambiguity without inventing a second "hide" tag. |
| **C. Dedicated section (`## Triage` / `## Meta`) or collapsible callout** | Clean visual grouping in source notes. | Too rigid: forces every hidden note into a special heading even when a hidden bullet belongs inline under `## Notes`, under a custom `##` section, or inside a task/drawer. Tag-based hiding works anywhere a note bullet appears. |
| **D. Obsidian-plugin-only hiding (CSS/DOM in `bob-plugins`)** | Instant toggle in Obsidian Reading/Live Preview. | Violates `decisions:album-tracks-are-stored-projections` ("the stored file is the truth"); leaves `#hide` bullets exposed in raw Track Markdown, Source Mode, GitHub, Ref PDFs, Ref Audio (`-L`), and `.bob/ref-sources/`. Good as an *optional Phase 2* source-note polish, not as the core mechanism. |
| **E. Collapsed "Hidden notes" appendix (like `-C` closed tasks)** | Lets a reader flip to the back of a PDF to see hidden notes without re-running `bob ref create`. | Defeats the purpose of hiding triage clutter in printed/audio editions (and bloats audio narration and page count!). Hidden notes are editorial scaffolding, not task history; keeping them omitted by default and restoring them inline via `-U/--show-hidden` is far cleaner. |

### 3.3 Why `-U/--show-hidden` Should Stay Orthogonal to `-C/--closed`
It is tempting to ask: *"Should `-C/--closed` also show `#hide` bullets?"* **No.**
- `-C/--closed` restores *completed/canceled task history, full task logs, and legacy album `## Source` sections*, routing closed tasks into a separate appendix.
- `-U/--show-hidden` restores *`#hide` note bullets inline* in their original positions.
- A reader reviewing an active project or blog track frequently wants closed tasks without AI triage chatter, or wants to audit AI triage notes without 60 completed tasks appended. Keeping `-C` and `-U` independent preserves composability (`bob ref create ... -C -U` restores both).

### 3.4 Clarifying "Ref Notes" vs. Highlights Annotations
A subtle ambiguity in the prompt is *"rendering note bullets in tracks and/or ref notes."*
- **Covered (Primary):** Ref PDFs generated by `bob ref create` from vault notes (Album, Track, Record, Area, Project, Ordinary, Notebook) hide `#hide` note bullets, and their paired **Ref Notes** (`ref/notes/<stem>.md`) + **Ref Cards** display the hidden-bullet count (`hidden_notes: N`).
- **Explicitly Out of Scope (Call-out):** PDF highlights and comments imported from Highlights.app into a Ref Note's `## Highlights` managed region (`bob ref scan`) are *reading annotations*, not vault note bullets. Unless Bryan explicitly wants `#hide` to suppress Highlights.app comments during `bob ref scan`, that pipeline should remain untouched. (If a user runs `bob ref create` targeting a Ref Note itself, ordinary note-bullet hiding applies naturally.)

---

## 4. Semantic Specification (Making It Reliable)

To prevent drift between stored Album Tracks and `bob ref create` snapshots, both pipelines must share **one pure Rust module** (e.g., `src/native/markdown/hidden_notes.rs`) implementing the following exact contract:

### 4.1 What Qualifies as a Hidden Note Bullet
A list item is hidden if and only if **all** of the following hold:
1. **It is a non-task list item (a note bullet):** starts with `- `, `* `, `+ `, or an ordered list marker (`1. `, `1) `) at any indentation depth — **never** a checkbox/task line (`- [ ]`, `- [x]`, etc. or carrying `#task` per `decisions:task-block-anatomy`), and **never** a managed task log marker (`SCHEDULE LOG`, `WORK LOG`, `CANCEL LOG`, `ROTTEN LOG`).
2. **Its own item content contains the exact `#hide` tag** (on its opening line or any continuation paragraph line belonging to that item before its nested child blocks).
3. **Outside inert syntax:** `#hide` is ignored when inside:
   - fenced code blocks (`` ``` `` / `~~~`) or indented code blocks,
   - inline code spans (`` `#hide` ``),
   - HTML comments (`<!-- ... -->`) or Obsidian comments (`%% ... %%`),
   - URLs (`https://example.com/page#hide`),
   - wikilinks or Markdown link targets (`[[note#hide]]`, `[[note#hide|alias]]`, `[label](note.md#hide)`).
4. **Exact token boundary & case:** Matches exact lowercase `#hide` preceded by start-of-line or a non-word/non-`/` boundary (using the same boundary semantics as `note_snapshot/obsidian.rs:match_tag` at line 1731, excluding `#` inside URLs/wikilinks), and followed by end-of-line or non-tag character (so `#hidden`, `#hide/sub`, `#hide_me`, and `#Hide` do **not** match).

> **Critical Invariant — `#task #hide` Is Never Hidden:** A `#task` carrying `#hide` (such as hidden `^prj` or reading tasks) keeps its existing Bob behavior (`decisions:recurring-occurrences-walk-when-due`): hidden from walks, visible in snapshots. However, a **child note bullet** carrying `#hide` nested *under* a visible `#task` or `- **Drawer**` **is** a note bullet (matching Bob's Glossary definition of `Note Bullet`: *"task note, loose note, drawer note"*) and **is** hidden!

### 4.2 Subtree Inheritance & Counting Rules
- **Subtree removal:** When a note bullet matches `#hide`, its **entire indented subtree** (nested child bullets, continuation paragraphs, indented blockquotes, nested fenced code blocks, embedded images) is omitted together.
- **Outermost-root counting:** One hidden bullet plus its 3 nested children (`Why:`, `Where:`, `Fix:`) counts as **`1` hidden note**, not `4`. If a child inside an already-hidden bullet also carries `#hide`, it is not double-counted.
- **Nested child hiding:** If a *visible* parent bullet has a *child* bullet carrying `#hide`, only that child's subtree is removed, counting as `1` hidden note; the parent and visible siblings remain intact.

### 4.3 Empty Sections, Record Density, and Edge Cases
- **All-hidden `## Notes` (the `types_of_tokens` case):**
  - Run hidden-note filtering **before** `strip_empty_notes_sections()` (in `track_render.rs` and `album.rs`).
  - Once all bullets under `## Notes` are hidden, `## Notes` is cleanly stripped — **never** leaving an orphan `### Notes` heading!
  - In `album_projection.rs`, filtering runs **before** `member_density_for_edition()` (`album_projection.rs:1358`), so a record whose only body content was `#hide` notes cleanly downgrades from `Full` to `Row` density (compact, scannable) while **retaining** its `bob-record-meta` hidden count (`· 1 hidden note`)!
- **All-hidden arbitrary section in Ordinary/Project/Area/Notebook snapshots:**
  - If a list loses all its items, drop the empty `Block::List`.
  - If a `## Notes` section becomes completely empty after hiding, drop the empty section (consistent with `strip_empty_notes_sections`). For other authored headings (`## Research`, etc.) that become empty solely due to hiding, either drop if empty (matching closed-task lane pruning in `visibility.rs`) or keep heading with a muted empty state; dropping empty list-only sections avoids blank headings while the masthead reports the exact count.
  - If an **entire** non-edition note's body becomes empty after hiding, emit one graceful `Block::EmptyState` line: `All N notes hidden (-U restores).` so the PDF is never mysteriously blank.
- **Block anchors & internal links (`^block-id`):**
  - If a hidden bullet carried a `^block-id` targeted by a visible `[[note#^id]]` link in the same snapshot, `SnapshotView::anchors` is rebuilt after filtering — Bob's existing anchor fallback automatically degrades the dead internal jump to a readable label or Obsidian URI without producing a broken PDF link!
  - **Transclusions (`![[other_note]]` / `![[other_note#Notes]]`):** Apply the hidden-note filter *after* transclusion expansion (or during both source and expanded-block processing) so `#hide` bullets embedded from another note are also hidden and counted in the document total! (If a user explicitly transcludes a specific hidden bullet by block ID `![[note#^hidden-id]]`, keeping explicit single-block embeds visible or counting them as omitted is a minor edge case; default-hiding with count incremented is simplest and avoids accidental leaks.)
- **When `-U / --show-hidden` is active:**
  - Do **not** filter `#hide` bullets.
  - Do **not** count them as hidden (`hidden_notes = 0`; no `bob-omitted` entry for hidden notes; no `hidden_notes` stamped in the PDF marker).
  - Instead of letting `STRUCTURAL_TAGS` silently erase `#hide` on note bullets, render `#hide` on shown note bullets as a subtle muted inline cue (`[hidden]{.muted}` or an eye-off chip) so Bryan can immediately spot which bullets are tagged `#hide` in the `-U` inspection PDF! (Keep `#hide` silently stripped on `#task` lines as today.)

---

## 5. Visual & UX Design ("Intuitive, Reliable, Beautiful")

Bob's aesthetic across Track Cards, Ref Cards, and LaTeX Ref PDFs follows four principles:
1. **Zero noise when zero:** Never display `0 hidden notes`. When nothing is hidden, output is byte-identical to today.
2. **Quiet provenance, never screaming banners:** Hidden-note indicators belong in Bob's existing muted metadata tier (`BobMuted` 8.5pt sans in LaTeX, `bob-track-card-record-meta` / card readouts in Obsidian) — never heavy yellow callout boxes or inline `[REDACTED]` tombstones scattered through prose.
3. **Two-tier clarity (Aggregate + Local):** Tell the reader *how many* notes are hidden on the whole page/PDF/ref, and — on multi-record compilations (Album Tracks and Album/Track PDFs) — tell them *which specific records* have hidden notes right next to the link back to the source record.
4. **Actionable affordance:** On Ref PDFs, tell the reader how to reveal them (`-U restores`, mirroring `-C restores`). On Album Tracks, place the count right beside `[[...|Source]]` so one click opens the source Record Note where the hidden bullet lives.

---

### 5.1 Stored Album Tracks + Obsidian Track Card

#### Stored Markdown (`<album>/tracks/<field>/<key>.md`)
Using `Research Swarms` and `Types of Tokens` from Bryan's screenshot as concrete examples:

```markdown
---
parent: "[[sase_blog_zettel]]"
type: "[[track]]"
album: "[[sase_blog_zettel]]"
track_field: "section"
track_value: "orchestration"
title: "Multi-Agent Orchestration"
hidden_notes: 2
aliases:
  - "SASE Blog Zettel · Section · Multi-Agent Orchestration"
---

[[sase_blog_zettel/tracks/section/intro|‹ Intro]] · [[sase_blog_zettel|↑ SASE Blog Zettel]] · [[sase_blog_zettel/tracks/section/evals|Evals ›]]

> [!track] 2 zettels · ⚓ 1 anchor · 📎 1 fold · 2 hidden notes
> Every zettel in [[sase_blog_zettel|SASE Blog Zettel]] whose Section is Multi-Agent Orchestration.
> Generated by `bob albums sync` — edit the zettels, not this page.

## Research Swarms

[[sase_blog_zettel/research_swarms|Source]] · ⚓ Anchor · 1 hidden note

### Notes

- *2026-12-03 00:00* — Maps to the following SWE journey: ...

## Types of Tokens

[[sase_blog_zettel/types_of_tokens|Source]] · 📎 Fold · 1 hidden note

<!-- bob:track v1 sha256:... -->
```

Look how clean `Types of Tokens` becomes:
- **No** orphan `### Notes` heading!
- **No** extra vertical paragraph cluttering a 30-zettel track!
- Clicking `Source` right next to `· 1 hidden note` jumps directly to `sase_blog_zettel/types_of_tokens.md` where the AI triage note lives.
- For **parent chapter tracks** (`decisions:album-subtracks-nest-by-choice-parent`), nested subtrack section headers (`track_render.rs:584-586`) naturally carry the same tally format:
  `[[sase_blog_zettel/tracks/section/orchestration/swarms|↓ Section]] · 2 zettels · 2 hidden notes`
  and the parent chapter's top-level `hidden_notes` sums its own direct records plus all descendant subtrack records.

#### Obsidian Track Card (`bob-plugins`)
- **Frontmatter (`249ze-track-card-model.js`):** Add `hidden_notes: true` to `TRACK_CARD_MANAGED_KEYS` so it stays hidden from user properties and readable local-first without spawning `bob`.
- **Header absorption (`249zf0-track-card-header-region.js`):** Update `trackHeaderParseTally()` to explicitly extract a trailing `(\d+) hidden notes?` fragment into `{ hiddenNotes: N }` (in addition to matching the existing regex, ensuring backwards/forwards compatibility across versions!).
- **Track Card Dek (`249zf1-track-card-build.js` + `styles.css`):** Render a quiet, subtly muted readout chip at the trailing edge of the Track Card tally row using the same muted eye-off icon (`eye-off` Lucide glyph already used in `138-prj-hide-marks.js`):
  ```
  TRACK · SASE BLOG ZETTEL · SECTION
  Multi-Agent Orchestration
  2 zettels  ·  ⚓ 1 anchor  ·  📎 1 fold    [⊘ 2 hidden notes]
  ```
  *(where `⊘` represents the crisp 13px muted Lucide `eye-off` SVG, styled at ~65% foreground opacity with a hairline border or bare muted text — visually distinct from colorful status/choice chips, and completely absent when `hidden_notes == 0`.)*
- **Record meta lines in Track body (`249zf0` / `249zf2` / `249zf3`):** Already styled as `bob-track-card-record-meta`! Optionally, in Reading/Live Preview, render the trailing `· 1 hidden note` segment with a subtle muted class (`.bob-track-hidden-cue`) and eye-off glyph so the eye can scan for hidden notes effortlessly without pulling focus from the prose.
- **JSON report (`bob albums list --format json`):** Include `hidden_notes: usize` (omitted via `skip_serializing_if = "is_zero"` or always numeric `0` matching sibling counts — prefer omitting or matching existing `needs_status` style in `report.rs`) on track entries so both CLI and plugin stay aligned.

---

### 5.2 Ref PDFs (`bob ref create` + `note.lua` + `note.tex`)

#### Album / Track Editions (Multi-Record PDF)
- **Masthead (`bob-omitted` via `\BobStatsBegin` after fixing `note.lua`):**
  ```
  TRACK · SASE BLOG ZETTEL · SECTION
  Multi-Agent Orchestration
  2 zettels · ⚓ 1 anchor · 📎 1 fold
  2 hidden notes (-U restores)
  ```
  (If legacy Source sections or closed items are also omitted, they join cleanly with ` · `:
  `12 legacy Source sections (-C restores) · 2 hidden notes (-U restores)`.)
- **Per-record card (`bob-record-meta` via `\BobRecordMetaBegin`):**
  - **Research Swarms** (`Full` card — has 1 visible note + 1 hidden note):
    ```
    Research Swarms
    ⚓ Anchor · 1 hidden note
    Notes
    • 2026-12-03 00:00 — Maps to the following SWE journey: ...
    ```
  - **Types of Tokens** (auto-compacts to sleek `Row` card — 0 visible notes, 1 hidden note):
    ```
    Types of Tokens
    📎 Fold · 1 hidden note
    ```
  Notice `serialize.rs:579-586` already emits `bob-record-meta` on `.bob-row` cards, so **no new LaTeX macro is even needed** for the per-record indicator — it reuses `\BobRecordMetaBegin` (`note.tex:244`) verbatim!

#### Single-Record, Area, Project, Ordinary, and Notebook Editions
- **Masthead (`bob-omitted`):**
  - Record / Ordinary / Notebook (where `bob-stats` is empty — now works thanks to the `note.lua` fix!):
    `1 hidden note (-U restores)`
  - Area / Project (where `bob-stats` has task counts + possibly closed-task omissions):
    `4 next · 2 wip · 9 open · 12 closed tasks (-C restores) · 3 hidden notes (-U restores)`
- **Body:** Completely clean prose/tasks with **no** ugly inline `[hidden]` tombstones, matching how Bob omits closed tasks. If the entire note body had only `#hide` bullets, render a single centered/muted `Block::EmptyState`: `All 2 notes hidden (-U restores).`
- **When `-U / --show-hidden` is passed:**
  - The hidden bullets render inline in their original positions.
  - On those bullets, instead of erasing `#hide`, serialize a quiet trailing muted tag `[hidden]{.muted}` (rendered in LaTeX via existing `\BobMuted` styling) so Bryan can immediately distinguish restored hidden notes from normal notes!
  - `bob-omitted` has no hidden-notes entry, and the PDF marker omits `hidden_notes`.

#### CLI Output (`bob ref create` dry-run and real run)
In `print_snapshot_projection_summary()` (`create.rs:3674-3730`), report hidden notes on the existing `omitted:` line for **all** snapshot kinds (not just `EditionKind::Album`):
```text
omitted: 2 hidden notes (-U restores)
```
And when `-U/--show-hidden` restored hidden bullets, print a helpful confirmation on `summary:` (e.g., `shown_hidden_notes: 2`) or in dry-run output so Bryan can verify `-U` actually found and restored hidden notes!

---

### 5.3 Ref Notes (`ref/notes/<stem>.md`) & Obsidian Ref Card

Because a Ref Note is the library wrapper around a Ref PDF, it should know and display how many note bullets were hidden when the snapshot PDF was generated:

1. **Page-1 PDF Marker (`create.rs:5998` `compose_markdown_marker`):**
   - Add `hidden_notes: Option<u64>` (stamped **only when `> 0`** — i.e., zero-omitted, exact same pattern as `return_links: true` at `create.rs:6030-6032`!).
   - When `bob ref create -f overwrite -U` replaces a snapshot with hidden notes revealed, `hidden_notes` drops out of the new marker and sync removes it from the Ref Note frontmatter cleanly!
2. **Frontmatter Sync (`src/native/highlights_ref/mod.rs:273`):**
   - Add `const FIELD_HIDDEN_NOTES: &str = "hidden_notes";` to `COMMON_USER_FIELDS`.
   - This ensures `bob ref sync` / `bob ref scan` projects `hidden_notes: 2` cleanly into `ref/notes/<stem>.md` without triggering `unknown_synced_fields` warnings (`frontmatter.rs:129`), and honors the existing marker-projection conflict rules.
   - *(Alternative considered: adding `hidden_notes` to `PIPELINE_FIELDS`. Putting it in `COMMON_USER_FIELDS` alongside `source_note`, `captured`, and `return_links` is much cleaner because it originates in the PDF page-1 marker at create time rather than being derived from the Highlights sidecar during scan.)*
3. **Library Index & CLI (`src/native/ref_library/`):**
   - Parse `hidden_notes: Option<u64>` from `ParsedFrontmatter` (note: `ParsedFrontmatter` already stores every YAML key generically as `FrontValue::Str`, so `REF_NOTE_SCHEMA` in `facts.rs` doesn't even need a breaking cache bump!).
   - Expose `hidden_notes` in `RefRow` (`row.rs`, `skip_serializing_if = "Option::is_none"` in JSON) and display `hidden_notes: 2` in `bob ref show` (`show.rs`) only when present and `> 0`.
4. **Obsidian Ref Card (`bob-plugins: 249q / 249r / 249u`):**
   - Read `hidden_notes` from Ref Note frontmatter (`249q-plugin-ref-note-card-model.js`).
   - In `249u-plugin-ref-note-card-readouts.js`, add a quiet muted readout item when `hidden_notes > 0`:
     `[⊘ 2 hidden notes]` (using the eye-off glyph and muted readout styling, obeying Ref Card's "nothing is zeroed" rule — completely omitted when absent or `0`).

---

### 5.4 Optional Phase 2 — Obsidian Source-Note Ergonomics (`bob-plugins`)

Although not strictly required for Phase 1, the screenshot highlights one immediate ergonomic win worth considering as a clean follow-up:
- Today, `plugins/bob-ledger-tools/src/138-prj-hide-marks.js` replaces `#hide` with a sleek muted eye-off glyph **only inside `.task-list-item`**. On plain note bullets (as seen in the screenshot), `#hide` still renders as a bright, loud Obsidian tag pill.
- Extending `138-prj-hide-marks.js` (Reading View + Live Preview) to:
  1. Style `#hide` on non-task note bullets with the same subtle eye-off mark, and
  2. Gently soften the visual contrast (e.g., ~72% opacity or a thin muted left accent bar) of `#hide` note bullet subtrees inside source Record/Notebook/Project notes
  would make it *visually obvious while authoring* which bullets will be excluded from Tracks and Ref PDFs — without hiding them from the author or breaking editing!

---

## 6. Recommended Architecture & Phased Implementation Blueprint

### 6.1 Core Shared Primitive (Zero Drift Between Tracks & Snapshots)

Create one small, well-tested pure module in `bob-cli`: **`src/native/markdown/hidden_notes.rs`**.

```rust
/// Result of stripping `#hide` note bullets from raw Markdown.
#[derive(Debug, Clone, PartialEq, Eq)]
pub(crate) struct HiddenNotesFilterResult {
    pub(crate) text: String,
    pub(crate) hidden_count: usize,
}

/// True when `line` contains the exact lowercase `#hide` tag outside
/// inline code spans, HTML/Obsidian comments, URLs, and wikilinks.
pub(crate) fn has_hide_tag(line: &str) -> bool { ... }

/// Strip non-task list items (and their entire indented subtrees) that
/// carry `#hide`, respecting fenced code blocks and comments.
/// Never strips checkbox/task items (`- [ ]` / `#task`) or managed task logs.
pub(crate) fn strip_hidden_note_bullets(markdown: &str) -> HiddenNotesFilterResult { ... }
```

**Why raw-Markdown filtering works cleanly for BOTH pipelines (with one AST refinement):**
1. **Stored Album Tracks (`track_render.rs`):** Operates on raw Markdown strings (`projected_member_body`). `TrackBodyCache` simply changes from `HashMap<String, String>` to `HashMap<String, ProjectedMemberBody { body: String, hidden_notes: usize }>`. Runs `strip_hidden_note_bullets` right before `strip_empty_notes_sections`. Done!
2. **Album / Track / Record Ref PDFs (`album.rs` + `album_projection.rs`):** Also reads raw `chrome.body_text` from `record_chrome` before handing it to `project_edition_body`. When `!options.show_hidden`, run the exact same `strip_hidden_note_bullets(&chrome.body_text)` (followed by `strip_empty_notes_sections`) BEFORE `member_density_for_edition`, recording `member.hidden_notes` on `AlbumMember`! That guarantees **100% identical hiding and counting** between an Album Track page and a Track/Album/Record Ref PDF!
3. **Ordinary / Notebook / Area / Project Ref PDFs (`obsidian.rs` + `transclusion.rs` + `visibility.rs`):**
   - For the parsed AST (`Block::List`, `Block::Task` children, and expanded `Block::Embed` subtrees), apply an AST pass using the **same `has_hide_tag()` predicate** on each `ListItem`'s raw source lines (`item.source` / raw block lines).
   - Why AST pass here instead of pre-parse string stripping? Because `obsidian.rs` builds line-number `SourceExtent` ranges for diagnostics and transcludes external embeds (`![[other]]`), AND when `options.show_hidden` is true, the AST pass can transform `#hide` on note bullets into `Inline::Muted(vec![Inline::Text("hidden".into())])` instead of letting `STRUCTURAL_TAGS` delete it!
   - Also update `obsidian.rs:130`: stop blindly stripping `#hide` for non-task list items when `show_hidden` is enabled (replace `#hide` with the muted `hidden` pill instead), while keeping `#hide` stripped on `#task` lines as today.

### 6.2 Module-by-Module Touch List

#### Phase 1A — `bob-cli` Core Filter & Stored Album Tracks
1. `src/native/markdown/hidden_notes.rs` *(new)* + `src/native/markdown/mod.rs`: `has_hide_tag()`, `strip_hidden_note_bullets()`, unit tests for every edge case.
2. `src/native/albums/track_render.rs`:
   - `TrackBodyCache` stores `ProjectedMemberBody { body, hidden_notes }`.
   - Compute per-record `hidden_notes`, subtrack total `hidden_notes`, and track total `hidden_notes`.
   - Emit `hidden_notes: N` in track frontmatter when `N > 0`.
   - Append ` · N hidden note(s)` to `[!track]` tally and subtrack section tallies when `N > 0`.
   - Append ` · N hidden note(s)` to each record's meta line when that record has `N > 0`.
   - Keep `TRACK_VERSION = 1` so existing signed tracks cleanly auto-refresh on `bob albums sync`.
3. `src/native/albums/report.rs` & `tracks_sync.rs`:
   - Expose `hidden_notes` in `bob albums list --format json` track items (when non-zero or as integer matching existing schema).

#### Phase 1B — `bob-cli` Ref PDFs (`bob ref create`), `note.lua` Fix, and Ref Notes
4. `src/native/highlights_ref/note_snapshot/note.lua`:
   - **Fix lines 1080–1113**: Render `bob-omitted` in `\BobStatsBegin...\BobStatsEnd` even when `bob-stats` is empty!
5. `src/native/highlights_ref/create.rs`:
   - Add `-U, --show-hidden` (`conflicts_with("plain")`, requires single vault-note `TARGET`, sorted alphabetically per `cli_rules.md`; update help text and `docs/highlights-create.md` per `docs.md`).
   - Thread `show_hidden: bool` into `CreateOptions` -> `SnapshotOptions`.
   - Extend `compose_markdown_marker()` and `stamp_marker_for_outcome()` to include `hidden_notes: N` when `N > 0` and `!options.show_hidden`.
   - Update `print_snapshot_projection_summary()` so `omitted:` prints `N hidden notes (-U restores)` across **all** snapshot kinds (Album, Track, Record, Area, Project, Ordinary, Notebook).
6. `src/native/highlights_ref/note_snapshot/{mod.rs,view.rs,album.rs,album_projection.rs,plan.rs,obsidian.rs,visibility.rs,serialize.rs}`:
   - Add `show_hidden: bool` to `SnapshotOptions` and `omitted_hidden_notes: u64` to `SnapshotSummary`.
   - In `album.rs` / `album_projection.rs`: filter `#hide` bullets before `strip_empty_notes_sections` and `member_density_for_edition`; append `· N hidden note(s)` to `EditionRecord.meta` when `N > 0`; populate `masthead.omitted` for `Album`, `Track`, AND `Record` editions when `omitted_hidden_notes > 0`.
   - In `plan.rs` / `obsidian.rs` / `visibility.rs`: filter non-task `ListItem` subtrees matching `has_hide_tag` across preamble, sections, tasks, and expanded embeds; drop empty lists/empty `## Notes` sections; emit `Block::EmptyState` if the entire note becomes empty; append `N hidden notes (-U restores)` to `masthead.omitted`; render `#hide` as quiet muted `hidden` cue when `show_hidden` is true.
7. `src/native/highlights_ref/mod.rs` & `src/native/ref_library/{row.rs,show.rs}`:
   - Add `FIELD_HIDDEN_NOTES = "hidden_notes"` to `COMMON_USER_FIELDS`.
   - Parse `hidden_notes: Option<u64>` into `RefRow` and print in `bob ref show` when `> 0`.

#### Phase 1C — `bob-plugins` Track Card & Ref Card
8. `plugins/bob-ledger-tools/src/249ze-track-card-model.js` & `249zf0-track-card-header-region.js` & `249zf1-track-card-build.js` & `styles.css`:
   - Add `hidden_notes: true` to `TRACK_CARD_MANAGED_KEYS`.
   - Parse optional trailing `(\d+) hidden notes?` in `trackHeaderParseTally()` and extract into the Track Card model.
   - Render the quiet muted eye-off chip in Track Card dek (omitted when `0`) and subtle muted cue on trailing `· N hidden note(s)` in record meta lines.
9. `plugins/bob-ledger-tools/src/249q-plugin-ref-note-card-model.js` & `249u-plugin-ref-note-card-readouts.js` & `styles.css`:
   - Read `hidden_notes` from Ref Note frontmatter and render quiet muted eye-off readout on Ref Card when `> 0`.

#### Phase 2 — Optional Polish (Separate Follow-Up)
10. `plugins/bob-ledger-tools/src/138-prj-hide-marks.js` & `styles.css`:
    - Extend eye-off mark & subtle subtree dimming to `#hide` note bullets in Obsidian source notes (Reading View + Live Preview).

---

### 6.3 Critical Test & Edge-Case Matrix

| # | Scenario | Expected Outcome |
|---|---|---|
| 1 | Parent bullet with `#hide` + 3 nested children (`Why:`, `Where:`, `Fix:`) without `#hide` (`research_swarms` case) | Entire 4-line subtree omitted; counted as `1 hidden note`; sibling visible bullet and `### Notes` remain. |
| 2 | Only bullet under `## Notes` has `#hide` (`types_of_tokens` case) | Entire `## Notes` section omitted (no orphan `### Notes` heading!); Track shows `· 1 hidden note` on record meta; Album/Track PDF compacts record to `Row` card with `· 1 hidden note` in `bob-record-meta`. |
| 3 | Visible parent bullet with a `#hide` child bullet | Parent remains; child subtree removed; counted as `1 hidden note`. |
| 4 | `#hide` bullet containing a nested `#hide` child bullet | Entire parent subtree removed; counted once (`1 hidden note`), not `2`. |
| 5 | `#task` line carrying `#hide` (e.g. `- [ ] Review draft #task #hide`) | **NOT hidden** in snapshots (preserves existing `#task #hide` semantics). |
| 6 | `#hide` note bullet nested *inside* a visible `#task` or `- **Drawer**` | Child note bullet omitted; task/drawer stays visible; counted as `1 hidden note`. |
| 7 | False positives: `` `#hide` `` in inline code, `#hide` in fenced code block, `[[note#hide]]`, `https://x.com#hide`, `%%#hide%%`, `#hidden`, `#hide/x`, `#Hide` | **NOT hidden**; `hidden_notes = 0`. |
| 8 | Transcluded note (`![[other]]`) containing a `#hide` note bullet | Omitted in expanded embed; counted in snapshot's `omitted_hidden_notes`. |
| 9 | Visible link `[[note#^id]]` pointing to a `^id` block on a hidden bullet | Hidden bullet omitted; `SnapshotView::anchors` drops `^id`; link degrades gracefully without broken PDF anchor. |
| 10 | Code block or URL inside a `#hide` bullet | Excluded from `.bob/ref-sources/` `code.json`, `links`, and `-L/--listen` audio narration. |
| 11 | `bob ref create <target> -U` / `--show-hidden` | Bullets restored inline with subtle muted `hidden` pill; `omitted_hidden_notes = 0`; PDF marker omits `hidden_notes`. |
| 12 | `bob ref create <target> -M -U` | Rejected by clap (`--show-hidden` conflicts with `--plain`). |
| 13 | `bob ref create <url> -H saved.html` | Completely unaffected (`-H` remains `--html`). |
| 14 | `bob ref create <track-or-record-or-notebook>` with `bob-stats: []` and `hidden_notes > 0` | `note.lua` renders `\BobStatsBegin 1 hidden note (-U restores) \BobStatsEnd` in PDF masthead (verifying the `note.lua` bug fix!). |
| 15 | `bob ref create <target> -f overwrite -U` over an earlier snapshot that had `hidden_notes: 2` | New PDF marker omits `hidden_notes`; `bob ref sync` removes `hidden_notes` from Ref Note frontmatter; Ref Card hides the readout. |
| 16 | Track Card header absorption with `> [!track] 2 zettels · ⚓ 1 anchor · 2 hidden notes` | Absorbs cleanly (never fails open to raw callout); displays muted `2 hidden notes` chip in Track Card dek. |
| 17 | Note with zero `#hide` bullets | Output is **byte-identical** to today across Tracks, Ref PDFs, Ref Notes, Track Card, and Ref Card. |

---

## 7. Final Recommendation

Proceed with **Phase 1A -> 1B -> 1C** as a coordinated two-repo rollout (`bob-cli` first, followed immediately by `bob-plugins` for Track Card / Ref Card polish — noting that `trackHeaderParseTally` already accepts the new tally fragment safely even before the plugin update deploys):

1. Adopt **`-U, --show-hidden`** on `bob ref create` (resolving the `-H` `--html` collision cleanly).
2. Implement one shared pure Rust note-bullet filter (`src/native/markdown/hidden_notes.rs`) scoped strictly to non-task note bullets and their subtrees, preserving `#task #hide` semantics.
3. Fix the live **`note.lua` `bob-omitted` bug** so `bob-omitted` renders even when `bob-stats: []`, and extend `omitted` to all snapshot kinds (`Album`, `Track`, `Record`, `Area`, `Project`, `Ordinary`, `Notebook`).
4. Ship **Two-Tier Quiet Provenance**:
   - **Stored Album Tracks + Track Card:** `hidden_notes: N` in frontmatter, ` · N hidden note(s)` in `[!track]` tally & Track Card muted eye-off chip, and ` · N hidden note(s)` on each affected record's meta line (right beside `[[...|Source]]`), stripping empty `## Notes` headings cleanly.
   - **Ref PDFs:** `N hidden note(s) (-U restores)` in masthead `bob-omitted` + CLI `omitted:` summary, per-record `· N hidden note(s)` in `\BobRecordMetaBegin` on Album/Track editions (letting all-hidden records compact cleanly to `Row` cards), and a muted inline `hidden` pill when `-U` reveals them.
   - **Ref Notes + Ref Card:** Zero-omitted `hidden_notes: N` via page-1 PDF marker -> `COMMON_USER_FIELDS` -> `RefRow` / `bob ref show` / Ref Card muted eye-off readout.
5. Keep **Phase 2** (muted styling + eye-off mark for `#hide` note bullets inside source notes in Obsidian) as a quick, independent `bob-plugins` follow-up once Phase 1 lands.
