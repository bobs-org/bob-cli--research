# Merging Beats into the Outline Cabinet (`^merge-beats-outline`)

## Executive Summary & Verdict

**Verdict: BUILD — with five targeted architectural adjustments.**

Merging the Prose Card's **Beats** cabinet into its **Outline** cabinet is a high-value simplification. Today, on a bound prose note like `sase_blog_contents.md` (shown in `img/20261214_184110.png`), the Prose Card renders **two separate cabinets** separated by `Snapshots` that repeat 14 of 15 section headings verbatim (29 rows total when both are open). Worse, each cabinet is blind to the other half of the truth: `Beats` silently hides prose-only headings, `Outline` hides the preamble (`Intro`) and album-only sections, and **neither surface** shows a clickable link to the bound album (`sase_blog_zettel.md`) — nor does the Album Card surface its bound prose note above the collapsed `Schema` cabinet.

### Recommended Solution in One Paragraph

1. **Retire the standalone Beats cabinet and unify it into the Prose Card's `Outline` cabinet**, keeping the keyboard-first **Beats sheet (`gb`)** and the measure-row `📇 5/73 placed` pill intact. Every section row in a bound `Outline` pairs live prose metrics (`≈ N words` / `to write`, section summaries, jump-to-heading) with album beat progress (`placed/active`, expandable inline beat rows, inline status actions + Undo), while making all four alignment states unmistakable at a glance (**matched**, **preamble**, **post only**, **album only**) — including matched zero-direct-beat umbrella sections like `3. SASE's Abstractions`.
2. **Add an `<a class="internal-link">` album link directly beside the `"Outline"` cabinet title** (outside `<button class="bob-cabinet-toggle">` so it is valid HTML, does not toggle the cabinet, and works reliably with `mrj-jump-to-link` on `<ctrl+l>` in both Live Preview and Reading view — even while `Outline` is collapsed), plus a reciprocal **Prose strip** at the top of the Album Card and quiet prose links on Record Cards, Track Cards, the Beats sheet header, and held-binding states.
3. **Add `bob prose align` (preview-first, guarded, capability-gated `prose_align_v1`) and a 2-keypress (`gB` → `Enter`) Obsidian Alignment sheet.** Album-side reconciliation (fuzzy rename detection that preserves emojis/keys, adding choices for prose-only headings, mapping `intro` → `preamble`, reordering/reparenting choices, pruning unused choices) composes directly onto `bob albums update`'s existing guarded envelope and inverse-undo engine with zero writes to the prose note. Explicit, per-item opt-in **heading insertion into the prose note** (absorbing the deferred `bob prose scaffold` idea) is cleanly supported as a previewed, `--write`-gated action — or easily omitted if you want to hold the literal zero-prose-writes rule in `decisions:prose-albums-bind-one-authored-note`.

---

## 1. Current State & Codebase Evidence

An audit of `bob-cli`, `bob-plugins`, and the live vault (`~/bob`) reveals why the current UX feels fragmented and exposes several concrete technical constraints any implementation must handle.

### 1.1 Why Today's Two Cabinets Split Brain

| Aspect | Today's `Beats` Cabinet (`241tn`, `241tl`, `241tm`) | Today's `Outline` Cabinet (`249m`, `249n`, `249p`) |
| --- | --- | --- |
| **Data source** | Cached `bob albums list -f json` (`albums[].prose`, saved disk state, 300 ms debounce on save) | `bob-articles` `api.prose` v1 (`bob prose format --stdin -f json`, live unsaved buffer) |
| **Stack position** | Provider cabinet (`rank: 47`), above `Snapshots` (`58`) | Delegated fold row (`rank: 60`), rung `1` (`-1` / `--`) directly above `Properties` (`-0`) |
| **What it shows** | Album section outline, `placed/active` counts, expandable beat rows + inline status writes, `Needs a fix`, `Parked`, `Open sheet` | Prose heading tree, `to write` / `≈ N words`, section summaries (`> [!summary]`), Prose `Findings` |
| **What it hides** | **Prose-only headings** (completely silent in `prose_plan.rs`); word counts; `to write` stubs; section summaries; prose findings | **Preamble** (`outline.preamble` is computed in `src/native/prose/outline.rs:68` — 210 words in `sase_blog_contents` — but never painted!); **album-only sections**; all beat counts & rows |
| **Drift visibility** | `SectionMatch::Missing` renders as a plain `<span>` visually identical to a matched heading unless hovered | Zero awareness of any bound album |
| **Album link** | None anywhere on the Prose Card (not even in the `Beats` sheet header, where `242se-plugin-beats-sheet-dom.js:57` paints `plan.album.title` as a plain `<p>`) | None |

### 1.2 Live Vault Evidence (`sase_blog_contents.md` ↔ `sase_blog_zettel.md`)

Running `bob prose outline sase_blog_contents -f json` and `bob prose cues sase_blog_contents -f json` against the live vault highlights four non-obvious facts that shape the design:

1. **Preamble is real prose + real beats**: `sase_blog_contents.md` has 210 words of opening text starting at line 10 (`outline.preamble: { line: 10, words: 210 }`), and `sase_blog_zettel.md` binds `prose.sections.intro: preamble` with 3 active beats (`0/3`). Today, `Intro` appears in `Beats` (with its emoji `🪝 Intro` and no word count) and vanishes from `Outline`.
2. **Umbrella sections have 0 direct beats**: `## 3. SASE's Abstractions` exists in **both** the post (`to write`) and the album schema (`abstractions`, parent of `3.1`–`3.8`), yet has **0 direct beats** (40 descendant beats live in its 8 subtracks). Any visual indicator of "in both vs prose-only" **cannot** rely solely on `active > 0`, or `3. SASE's Abstractions` would look indistinguishable from a brand-new prose-only heading.
3. **Intentional emoji, casing, and punctuation differences**: `sase_blog_zettel.md` uses emojis and title case (`🔁 Turn, Session, Clan, Tribe, Tab`, `🧰 Agent Workbench`, `⚙️ Config, Plugins, and Services`), while `sase_blog_contents.md` uses plain prose (`### 3.3 Turn < Session < Clan < Tribe < Tab`, `### 3.6 Agent workbench`, `### 3.7 Config, plugins, and services`). Because `heading_words` (`src/native/prose/sections.rs:44-67`) strips numbers, markup, emoji, punctuation, and case, all three already match cleanly. Sync MUST treat `heading_words` equality as aligned and preserve choice emojis when updating labels.
4. **Latent JS vs Rust `heading_words` bug already in `bob-plugins`**:
   - Rust (`src/native/prose/sections.rs:44-67`) strips apostrophes (`what's` → `whats`), Markdown links, footnotes, trailing `^block-id`, wikilinks, inline code/emphasis, and emoji variation selectors (`\u{fe0f}`, `\u{20e3}`), using NFC.
   - JS (`241tl-plugin-beats-model.js:40-47`) splits apostrophes (`what's` → `what s`) and does not strip links, footnotes, or block IDs.
   - Unifying Outline live-joining in the plugin requires fixing `beatsHeadingWords` to match Rust `heading_words` byte-for-byte (with shared parity fixtures).

### 1.3 How `<ctrl+l>` (`mrj-jump-to-link`) Actually Works

Inspecting `~/bob/.obsidian/hotkeys.json:201-208` and `~/bob/.obsidian/plugins/mrj-jump-to-link/main.js` reveals exact DOM requirements for the album link:

- `<ctrl+l>` is bound to `mrj-jump-to-link:activate-jump-to-link`.
- In both Live Preview (`currentView.currentMode.editor.containerEl`) and Reading view (`div.markdown-preview-view`), `getPreviewLinkHints()` (`main.js:304-340`) queries:
  ```js
  previewViewEl.querySelectorAll('a, .metadata-link-inner')
  ```
- It classifies links with `anchorEl.classList.contains('internal-link')` (`jl-internal`) and reads `anchorEl.dataset['href']`.
- To paint the hint badge, `displayPreviewPopovers()` (`main.js:400-411`) adds `.jl-anchor` and appends `<span class="jl jl-internal jl-preview popover">` **inside** the `<a>` element.
- When the user types the hint key(s), `handleHotkey()` (`main.js:667-676`) dispatches a synthetic click:
  ```js
  link.linkElement.dispatchEvent(new MouseEvent("click", {
    bubbles: true, cancelable: true, view: window, metaKey: heldShiftKey,
  }));
  ```
- **Three concrete implications for our DOM & CSS**:
  1. The album link **must be an `<a class="internal-link" data-href="..." href="...">`**, NOT a `<button>` and NOT nested inside `<button class="bob-cabinet-toggle">` (nesting `<a>` inside `<button>` is invalid HTML and breaks click bubbling/keyboard semantics).
  2. Its `click` listener must call `event.preventDefault()`, `event.stopPropagation()`, and `plugin.homeCardOpenPath(albumPath, sourcePath, event)` so normal hints open in place and **Shift+hint** (`metaKey: true`) opens in a new tab — without toggling the Outline cabinet.
  3. Neither `.bob-cabinet-head` nor the `<a>` itself may have `overflow: hidden`, or the appended `.jl.popover` hint badge gets clipped. Put truncation (`overflow: hidden; text-overflow: ellipsis`) on an inner `<span>` if needed.

### 1.4 Bidirectional Visibility Gaps Today

- **Album Card (`241v-plugin-album-header.js`, `241x-plugin-album-schema-dom.js`)**: Today the bound prose note is **completely invisible** at the top of the Album Card — its only link (`schemaProsePaintFoldRow`) is buried inside the `Schema` cabinet body. There is also no button on the Album Card to open the Beats sheet (`gb`) or sync sections (`gB`). Bryan even had to hand-write `- Blog post prose (e.g. the v1 draft) belongs in [[sase_blog_contents]].` in `sase_blog_zettel.md:128`.
- **Held bindings (`241tl-plugin-beats-model.js:171`)**: `beatsNoteIndex` only indexes `prose.state === "ready"`. If a binding is temporarily `held` (e.g., broken link or incomplete contract), the Prose Card silently drops all sign of the album instead of showing a quiet `⚠ held` link back to the album to fix it.
- **Record Cards (`242ib-plugin-record-sheet-beats.js`)**: Show `Carries` / `in ⚓ Host` chips, but **no link** to the bound prose note or its section.
- **Track Cards (`249ze` / `249zf1`)**: Have **zero awareness** of prose bindings, even though every `section` track (`sase_blog_zettel/tracks/section/abstractions/memory.md`) corresponds 1:1 to a heading in `sase_blog_contents.md`.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

The core idea is right. Five places benefit from sharper design or explicit adjustments relative to the raw task notes in `~/bob/bob.md`:

### Adjustment 1: Distinguish "album section" from "record notes" on every row

- **Task note**: *"It should be clear which sections have a corresponding record note, which have a corresponding section in the prose note, and which have both."*
- **Critique**: In Bob's Prose Album model, a section heading maps to a **section choice** on the album's `section` field (`record.fields.section.values`), whereas **record notes** (beats) are records assigned to that section choice. A matched umbrella section like `3. SASE's Abstractions` exists in **both** the prose note and the album schema while having 0 direct record notes (40 descendant records). Conversely, a section choice can exist in the album schema with 0 records (empty draft bucket) or ≥1 records.
- **Adjustment**: Represent **structural alignment** and **beat population** orthogonally on every Outline row:
  - **Structural alignment (4 states)**:
    - **Matched (both)** — calm default (clean text, jumpable `<a role="link">`, both prose measure and beat measure/rollup).
    - **Preamble (special both)** — e.g. `¶ Intro`, jumpable to `outline.preamble.line`, shows **both** preamble word count (`≈ 210 words`) and beat count (`0/3`).
    - **Post only** — prose heading with no matching album choice: explicit quiet badge `post only` + `—` in the beat column + no expand chevron.
    - **Album only** — album section choice with no matching prose heading: muted/italic non-jumpable title + explicit badge `album only` + `no heading` in the prose column + beat count & `▸` expand chevron so its beats remain workable inline.
  - **Beat population**: Direct active beat count (`0/10`, `✓ 3/3`), or for a matched umbrella with 0 direct beats and >0 descendant beats, a dimmed descendant rollup `(0/40)` (and `0 beats` for a matched leaf with 0 beats) so every matched row is unmistakably distinct from `post only` even in grayscale or forced-colors mode.

### Adjustment 2: Keep the Beats sheet (`gb`) and measure-row pill (`📇 5/73 placed`)

- **Critique**: Merging the *Beats cabinet* into *Outline* solves card duplication, but must **not** remove the `gb` Beats sheet modal or the top pill. As `plan:202612/prose_albums.md` ("Where the code or the live vault corrects the report" #8) established, Vim normal mode owns `p`, `x`, `J`, `K`, `a`, `h`, `m`, `c`, and `u` in Live Preview, and `gb` lets you triage beats mid-document without scrolling back to the top card.
- **Adjustment**: Retire only the standalone inline `Beats` cabinet; keep `gb` (Beats sheet), keep the `📇 5/73 placed` pill, and move the `Open sheet` button into the merged `Outline` header beside `Sync`.

### Adjustment 3: Reconcile "sync/match" with `decisions:prose-albums-bind-one-authored-note`

- **Governing decisions**: `decisions:prose-albums-bind-one-authored-note` ("Bob reads the note only to match section choices with its headings, and writes zero bytes into it: no headings, cues, managed regions, or section files"), `decisions:prose-notes-are-owned-prose`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`, `decisions:album-choices-carry-descriptions`, `decisions:album-tracks-are-stored-projections`.
- **Critique**: "Sync/match" is **inherently asymmetric** across a piece's lifecycle:
  - **Drafting phase (90% of edits)**: You rename, add, split, or reorder headings in the prose note and want the **album's section choices** (or `prose.sections` exceptions) to catch up — touching **zero bytes** of the prose note. Also, you will inevitably write minor local subheadings (`#### A quick caveat`) that should stay prose-only rather than polluting album choices.
  - **Scaffolding phase (new post or new album section with beats)**: You have album choices with beats (`epilogue`, or a whole 10-section outline for a brand-new post) and want missing heading stubs inserted into the prose note.
  - A blind one-way sync in either direction fails: album-overwrites-post destroys evolved prose headings; post-overwrites-album can never scaffold a new post and would try to delete album choices that hold beats (which Bob rightly refuses).
- **Adjustment**:
  1. Make **album-side reconciliation the default** (zero bytes written to the prose note; 100% compliant with `decisions:prose-albums-bind-one-authored-note` today).
  2. Support **explicit, per-item opt-in prose heading insertion** (clearly labeled `✎ edits post`, previewed with exact unified diff, formatted through `bob prose format` for section numbers, absorbing the deferred `bob prose scaffold` follow-up).
  3. **Decision-record callout**: If you want explicit opt-in heading insertion in `bob prose align` / `gB`, record a narrow amendment/superseding decision to `decisions:prose-albums-bind-one-authored-note` (explicitly preserving *"cards, background sync, and beat actions write zero bytes into the prose note; only an explicit, previewed alignment command may insert missing heading stubs when chosen"* — the same precedent `bob prose extract` and `bob prose inline` already follow). If you prefer zero prose writes forever, drop only the `insert_heading` action and offer "Copy heading skeleton" instead — the rest of the design is unaffected.

### Adjustment 4: Keep merged Outline collapsed per-section on open (unlike today's Beats cabinet)

- **Critique**: Today, opening the `Beats` cabinet auto-expands the caret's section (`cabinetBeatsResetExpanded`). Inside a unified `Outline` cabinet, auto-expanding a 10-beat section (25–30 lines of claims and cues) would blow out the compact table-of-contents scan that makes `Outline` useful.
- **Adjustment**: Opening `Outline` shows all sections as a crisp 1-line-per-section tree (with a subtle `you're here` accent on the caret's section). Clicking a section's `▸` chevron or its `0/10` count expands its inline beats on demand (preserving hover/focus `📌`/`⏭️`/`✂️`/`↗` + `Undo` + stranded-folds sheet); clicking the section title (or `Ctrl+L`) jumps straight to the heading.

### Adjustment 5: Confirm `gB` keymap and keep `cabinets.prose.beats` config-safe

- **`gB` critique**: Checked `~/bob/obsidian_vimrc.md`, `hotkeys.json`, and all plugin docs. Existing `g`-maps are `gb` (Beats sheet), `gs` (Snapshot sheet), `gy` (yank copy chip), `g:` (Vim ex line), `g+`/`g-` (image zoom). **`gB` is completely free**, pairs mnemonically with `gb` (just like `]s`/`]S`, `]w`/`]W`, `]n`/`]N` pair item work with structural actions), and should work from **both** the prose note and the album note (and record notes, via `beatsSheetResolve`). `go` is a built-in Vim command (`[count]go` = byte offset), so `gB` beats `go`/`gO`.
- **`config.yml` compatibility**: `240wn-plugin-cabinet-defaults.js` should keep accepting `cabinets.prose.beats` without warning (treating it as an alias/fallback to `outline` on bound prose notes or silently ignoring it), and expose a real section count on Prose Card `Outline` so `cabinets.prose.outline: { open_up_to: N }` works if ever configured.

---

## 3. Detailed Design

### 3.1 Merged Outline Cabinet on the Prose Card

#### Visual Layout (Bound Prose Note)

```text
Why I built SASE
Why I built SASE, my open-source meta-harness for coding agents...
≈ 1,100 words  5 min read  14 sections  [11 to write]  [📇 5/73 placed]

▸ Snapshots · v5 · 7h ago · +2 words

▾ Outline · 📇 SASE Blog Zettel · 5/73 placed   [⚠ 2 unsynced]  [⇄ Sync]  [Sheet]  -1
  (optional: ⚠ Needs a fix strip when plan.attention is non-empty)
  ▸ ¶ Intro                                                 ≈ 210 words     0/3
  ▸ 1. What is SASE?                                           to write    0/10
  ▸ 2. How I use SASE                                          to write     0/9
    3. SASE's Abstractions                                     to write  (0/40)
      ▸ 3.1 Prompt language (macros)                           to write     0/5
      ▸ 3.2 Memory                                             to write     0/5
      ▸ 3.3 Turn < Session < Clan < Tribe < Tab                to write     0/7
      ▸ 3.4 Gates                                              to write     0/8
      ▸ 3.5 Artifacts                                          to write     0/2
      ▸ 3.6 Agent workbench                                    to write     0/7
      ▸ 3.7 Config, plugins, and services                      to write     0/2
      ▸ 3.8 TUI and Telegram                                   to write     0/3
        3.9 Cost and Latency  [post only]                      to write       —
  ▸ 4. Why SASE falls short of the master factory              to write     0/6
  ✓ 5. What's left for Software Engineers?                  ≈ 600 words     3/3
  ✓ 6. Conclusion                                           ≈ 230 words     2/2
  ▸ 7. Epilogue  [album only]                                no heading     0/2
  Parked · ✂ 3 cut
  (optional: Prose Findings when snapshot.findings is non-empty)
  (optional: last inline beat gesture notice + Undo)

▸ Properties · 6                                                 created Oct 15
```

On an **unbound prose note**, `Outline` renders identically to today (no album link, no `Sync`/`Sheet` actions, no beat column, no `Parked` line).

#### Header DOM Structure (`Ctrl+L`-Safe)

Extend `propertyCardCabinetBuildHead` (`240wk-plugin-cabinet-chrome.js`) and `propertyCardBuildFoldRow` (`240s-plugin-property-card-fold.js`) with optional `frontExtras` and `actions`:

```html
<div class="bob-cabinet-head" data-cabinet-head-kind="outline">
  <button class="bob-property-card-fold bob-cabinet-toggle" type="button"
          aria-expanded="false" aria-controls="...">
    <span class="bob-cabinet-chevron" aria-hidden="true">▸</span>
    <span class="bob-cabinet-noun">Outline</span>
  </button>
  <span class="bob-cabinet-front-sep" aria-hidden="true">·</span>
  <a class="internal-link bob-cabinet-album-link"
     href="sase_blog_zettel.md"
     data-href="sase_blog_zettel.md"
     title="Open bound album: SASE Blog Zettel">
    <span class="bob-cabinet-album-link-text">📇 SASE Blog Zettel</span>
  </a>
  <span class="bob-cabinet-front-summary">· 5/73 placed</span>
  <div class="bob-cabinet-trail">
    <!-- attention chips, Sync button, Sheet button, keycap (-1) -->
  </div>
</div>
```

- `propertyCardCabinetBindFrontClick` (`240wk:77-118`) already skips `<a>` and `<button>` targets, so clicking `📇 SASE Blog Zettel` opens the album (with hover-preview and Shift/Mod new-tab support) without toggling `Outline`, while clicking `▸ Outline`, `· 5/73 placed`, or blank bar space toggles `Outline`.
- Because `a.internal-link.bob-cabinet-album-link` sits in `.bob-cabinet-head` (outside the collapsible drawer), `<ctrl+l>` discovers and jumps to it **even when `Outline` is collapsed**.
- Keeping `overflow: visible` on `.bob-cabinet-head` and `.bob-cabinet-album-link` prevents clipping `mrj-jump-to-link`'s `.jl.popover` span.

#### Merging the Two Async Data Sources & Row Ordering

Introduce one pure join helper `proseOutlineMergeModel(proseSnapshot, beatsPlan, heldAlbum)` in `bob-ledger-tools`:

1. **Both ready**:
   - **Document order wins** for every section present in the prose note (preamble first when mapped via `preamble` or when bound with non-empty opening, then every `snapshot.outline.sections` entry at its prose `depth`). This guarantees clicking down the Outline moves monotonically forward through the note and section numbers (`1.`, `2.`, `3.`) never scramble when the album's choice order drifts.
   - **Matching**: Pair each prose heading to its `plan.sections` entry by `heading.line` (when unchanged) or normalized `heading_words` (matching Rust `src/native/prose/sections.rs:44-67`) plus `prose.sections` exceptions. If two prose headings share identical words, only the first matched line binds the album section; the duplicate line carries a `⚠ duplicate` badge instead of duplicating beat rows.
   - **Splicing album-only sections** (`heading.state === "missing"`): Place each album-only choice directly after its nearest preceding matched choice (or its matched parent choice if it is a child subtrack) in album outline pre-order, at its album outline `depth`. It stays in logical reading context instead of sinking to an unrelated tail bucket.
   - **Order/nesting drift detection**: If the sequence of matched album choices in prose document order differs from their album outline pre-order — or a matched choice's parent disagrees with the enclosing matched prose heading — flag an `order/nesting drift` count in the header's `⚠ N unsynced` chip.
   - **Descendant rollup**: Compute recursive `(descendantPlaced, descendantActive)` for every matched section that has deeper subtracks and `active === 0` so umbrella rows like `3. SASE's Abstractions` render `(0/40)` cleanly.
2. **Graceful degradation**:
   - **Prose snapshot ready, album report cold/pending**: Paint the prose outline immediately (never blank), then patch in the album link, beat counts, and alignment badges when `albumReport` arrives.
   - **Album report ready, Bob Prose unavailable / pending / refused**: Paint the album's section tree and beats inside `Outline` with a quiet banner (`Word counts need Bob Prose` or Bob Prose's refusal + findings), so beat work never breaks if Bob Prose is off.
   - **Held binding (`prose.state === "held"`)**: Paint the normal prose outline plus the album link in the header with a `⚠ held` badge (`title` names Bob's finding; click opens the album to fix it).
3. **In-place beat repaints**: Retain `cabinetBeatsStates` / `cabinetBeatsRepaint` scoped to the Outline drawer body so expanding a section's inline beats or clicking `📌`/`⏭️`/`✂️`/`Undo` updates only the Outline body in place (preserving focus via `data-beats-key`) without rebuilding the Prose Card.

---

### 3.2 Making the Connection Clear From Both Ends

| Surface | Addition | `<ctrl+l>`? | Effort |
| --- | --- | --- | --- |
| **Prose Card — Outline header** *(required)* | `Outline · 📇 SASE Blog Zettel · 5/73 placed` right next to `"Outline"`, plus `⚠ N unsynced` + `⇄ Sync` + `Sheet` (`⚠ held` when held) | **Yes** (always visible, even collapsed) | Core |
| **Album Card — Top Prose Strip** *(high-impact reciprocal!)* | Compact strip directly under the Album Card title block (always visible even when `Schema` is collapsed): `📝 Feeds ` `<a class="internal-link">Why I built SASE</a>` `· 5/73 placed` (opens `gb`) + `[⚠ N unsynced]` / `[⇄ Sync]` (opens `gB`). Mirrors the Prose Card's measure row! | **Yes** | Core |
| **Beats Sheet (`gb`) header** | Turn `plan.album.title` (`242se:57`) from a plain `<p>` into a clickable album link, plus `A` (open album) and `S` (open `gB` Sync sheet) shortcuts | Modal | Tiny |
| **Prose Card `=` editor** | Read-only derived **Album** row (`Feeds from 📇 SASE Blog Zettel · edit binding on album`), following `decisions:card-editors-cover-authored-type-fields` | Modal | Small |
| **Album `[!records]` index & Schema section chips** | Quiet `no heading` chip on album-only section headings in the album's Records index (and alignment summary `14/15 matched · 1 preamble` on the `section` row in `Schema`) | N/A | Small |
| **Record Card (`242ib`)** | Quiet link in the beat-context line: `for 📝 Why I built SASE` (or `§3.2 in Why I built SASE`, jumping to the post/section) | **Yes** | Small |
| **Track Card (`249zf1`)** | On `section_field` tracks of a bound album, quiet link in the header/provenance strip: `in 📝 Why I built SASE · §3.2` (or `not yet in Why I built SASE`) | **Yes** | Small |
| **Owner Note (`sase_blog.md`)** | Reciprocal muted badges on bound sibling rows in `Albums` (`feeds Why I built SASE`) and `Prose` (`📇 5/73 placed`) cabinets | Existing links | Nice-to-have |
| **Optional: `Ctrl+,` (`open-alt-file-note`)** | In `630-plugin-vim-link-and-leaves.js:925`, check `alt_file:` → **bound prose/album counterpart** → `type:`. Gives a 1-chord round-trip toggle between post ↔ album with zero frontmatter back-pointer. *(Opt-in / ask Bryan — overrides `Ctrl+,` jumping to `prose.md`/`album.md` on bound notes.)* | Hotkey | Optional |

---

### 3.3 CLI Command: `bob prose align`

#### Command Placement & Contract (`cli_rules.md` Compliant)

Place under `bob prose` alongside `bob prose cues` (alphabetical: `adopt`, **`align`**, `cues`, `diff`, `extract`, `format`, `inline`, `list`, `outline`, `snapshot`, `snapshots`):

```text
bob prose align [OPTIONS] <TARGET>
```

- **`TARGET`**: Vault-relative path or unique stem of **either** the bound prose note (`sase_blog_contents`) **or** its bound album (`sase_blog_zettel`) — resolves the bound pair automatically.
- **Options (alphabetical, every public long option gets a short alias)**:
  - `-b, --bob-dir <DIR>` — Vault root (default `BOB_DIR` or `~/bob`).
  - `-e, --expect <FINGERPRINT>` — Guarded apply: album schema fingerprint (and/or prose SHA-256 via envelope) must match before writing.
  - `-f, --format <FORMAT>` — `human` (colored alignment table + unified diffs) or `json`.
  - `-i, --input <FILE>` — Optional JSON decision envelope (`-` for stdin) specifying per-item resolutions (used by Obsidian's `gB` modal).
  - `-m, --mode <MODE>` — Automatic resolution strategy when `-i` is not passed:
    - `auto` *(default)*: Album follows prose for high-confidence renames (preserving emojis & keys), adds prose-only headings as choices, maps eligible `intro` → `preamble`, aligns choice order/parents, cleans stale/redundant `prose.sections` exceptions, and **reports** album-only choices with beats without editing the prose note.
    - `post`: Strict post → album (same as `auto`, plus removes unused 0-record childless album-only choices; zero prose writes).
    - `album`: Album → post (inserts missing heading stubs into the prose note for album-only choices, runs `bob prose format` for section numbers; zero album edits).
    - `both`: Bidirectional (`auto` + inserts missing heading stubs for album-only choices that hold beats).
  - `-o, --offline` — Commit locally without vault-sync (matches `extract` / `inline`).
  - `-s, --stdin` — Read live prose note text from stdin for read-only preview (conflicts with `--write`; lets Obsidian preview unsaved live edits).
  - `-w, --write` — Apply the planned alignment (preview-only by default, matching `adopt`, `extract`, `inline`, `snapshot`).

#### Pure Alignment & Fuzzy-Matching Algorithm (`src/native/albums/prose_align.rs`)

1. **Normalize both outlines**:
   - Prose side: `prose::format()` / `outline::build()` gives `preamble { line, words }` and `sections[] { line, level, depth, number, title, words, stub }`, plus `heading_words(title)`.
   - Album side: `prose_plan::plan_album()` gives `sections[] { value, label, emoji, parent, depth, heading, counts, active, parked, total_records, has_children }` plus `prose.sections` exceptions.
2. **Pass 1 — Exact matches**:
   - Match via `prose.sections` exceptions (`preamble` or explicit heading words) and exact `heading_words` equality (handling duplicate prose headings by binding only the first occurrence and flagging duplicates).
   - Flag stale exceptions (pointing to words absent from the post) and redundant exceptions (identical to the choice's own `heading_words`).
3. **Pass 2 — Fuzzy rename pairing (unmatched prose headings × unmatched album choices)**:
   - Compute a bounded similarity score combining:
     - Token Jaccard + normalized Levenshtein distance on `heading_words(heading.title)` vs `heading_words(choice.label)` and `choice.value.replace('_', ' ')`.
     - Structural affinity bonus: same relative depth (or same matched parent heading/choice) AND same position between matched neighbors.
   - Greedily pair highest-scoring pairs above a conservative threshold (e.g., `score >= 0.55` OR exact unique 1-to-1 unmatched pair occupying the same slot between identical matched neighbors!).
   - Each pair defaults to `rename_choice` (updating `choice.label` via `choice.set` while **preserving the existing `emoji` and choice key**, touching 0 record files!) and also offers `map_exception` (`prose.sections.<key>: "<heading words>"`), `rename_heading` (if prose writes enabled), `split`, or `skip`.
4. **Pass 3 — Remaining prose-only headings**:
   - Infer `parent` from the nearest enclosing heading whose choice is matched or being added in the same batch; infer `position` from document order relative to sibling choices; derive key via `normalize_stem` (checking collisions).
   - Smart default: `add_choice` (with `description: null`) when heading depth is within the album's existing choice hierarchy (`depth <= max_album_depth + 1` and `level <= 3`), else `skip` (so deep `####` local prose subheadings aren't accidentally promoted into album sections, while remaining 1 keypress away to add if wanted).
5. **Pass 4 — Remaining album-only choices**:
   - If choice is first/top-level, named `intro` / `opening` / `preamble` (or words match), and post has preamble words with no existing `preamble` mapping → default `map_preamble`.
   - Else if `--mode album` or `--mode both` (and `total_records > 0` or post has 0 headings) → default `insert_heading` (computes exact insertion line after preceding matched section's `end_line`, heading level `depth + 2`, stub body `TODO`, then passes through `bob prose format`!).
   - Else if `--mode post` and `total_records == 0 && !has_children` → default `remove_choice`.
   - Else → default `skip` (reported clearly as album-only with record count so nothing is silently lost or unexpectedly written).
6. **Pass 5 — Order & nesting alignment**:
   - Compare the final matched album choices' pre-order and `parent` links against the prose heading tree. If they differ, emit a single structured `align_structure` item listing every move/reparent and its `tracks` page-move consequence (honoring `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`).
7. **Execution & Transactions**:
   - **Compile album ops directly into `bob albums update`'s existing `Op` sequence** (`choice.add`, `choice.set`, `choice.move`, `choice.remove`, `prose.set`) — zero duplicated YAML rewriting! Automatically rebuilds `[!records]`, replans `walk_by` walk lines, reports `tracks` consequences, and produces exact `inverse_ops` for 1-key **Undo**!
   - **If prose changes are included**: Takes the shared maintenance lock, pre-syncs, verifies BOTH preimages (`expect` album fingerprint + prose `sha256`), writes both files atomically, verifies post-state, makes one scoped commit (`prose: align <note> and <album>`), and post-syncs.
   - **Extend `albums[].prose` in `bob albums list -f json`** (additive under `prose_align_v1`): add lightweight `unmatched_headings[]` (`{ line, text, level, depth }`) and `order_drift: bool` so `bob albums check`, `bob prose cues`, the Prose Card's Outline header (`⚠ N unsynced`), and the Album Card's Prose strip ALL know the exact drift count from the cached report without spawning an extra process!

---

### 3.4 Keyboard-First Obsidian Alignment Sheet (`gB`)

Built in the exact modal family of `BeatsSheetModal` (`242sg`), `ProseSnapshotSheetModal` (`241ts`), and `AlbumSchemaCardModal` (`241y`), obeying `decisions:q-and-ctrl-bracket-mirror-esc`.

#### Entry Points (All Open the Same Sheet)
1. **`gB`** in Vim normal mode (works from the bound prose note, the bound album note, OR any of its record notes).
2. **`⇄ Sync`** button (or `⚠ N unsynced` chip) in the **Outline cabinet header** on the Prose Card.
3. **`⇄ Sync`** button (or `⚠ N unsynced` chip) in the **Prose strip** on the Album Card.
4. **`S`** hotkey inside the **Beats sheet (`gb`)**.
5. Command Palette / Command Mode: **`Bob: Sync outline & beats`**.

#### The 2-Keypress Common Flow (`gB` → `Enter`)

```text
⇄ Align Outline & Beats · Why I built SASE ↔ SASE Blog Zettel
13 aligned · 2 to sync · Post untouched
───────────────────────────────────────────────────────────────────────────
 ❯  ~ Rename choice    🛑 Why SASE falls short of the master factory
                       → 🛑 Why SASE isn't ready yet             [Rename ▾]
      choice `not_ready` · 6 beats kept · key & emoji preserved

    + Add to album     3.9 Cost and Latency                      [Add ▾]
                       → under 🧩 SASE's Abstractions (after TUI)
      new choice `cost_and_latency` · undescribed (press d to describe)
───────────────────────────────────────────────────────────────────────────
Will update: sase_blog_zettel.md (+1 choice, 1 label) · Post untouched
───────────────────────────────────────────────────────────────────────────
⏎ Apply (2) · Space cycle · m match · e map · i post · x skip · d desc · ? keys
```

#### Complete Keyboard Map (Zero Mouse Required)

| Key | Action |
| --- | --- |
| `j` / `k`, `↑` / `↓`, `Ctrl+N` / `Ctrl+P` | Move between drift items |
| `Enter` | **Apply** all active actions in one guarded transaction (latches if preview is in flight, just like Schema Card!). Button explicitly shows `(N album)` vs `(N album, M post)` so prose edits are never a surprise. |
| `Space` / `Tab` | Cycle the focused item's action through its valid options (`Rename` → `Map exception` → `Split` → `Skip`, etc.) |
| `a` | Set focused item to album-side sync (`Add to album` / `Rename choice` / `Reorder album`) |
| `m` | **Match to…** — opens an inline 1-key picker of unmatched counterparts on the other side (fuzzy best match highlighted first; `Enter` pairs them!) |
| `e` | **Map exception** — links via `prose.sections.<key>` without altering either choice label or prose heading (or maps to `preamble`!) |
| `i` | **Insert heading in post** (on an album-only choice; marks row with `✎ edits post` badge) |
| `x` | **Skip** / unskip this item |
| `d` | Edit optional one-line description for an `Add to album` choice (default `null`, so `gB` → `Enter` never blocks on typing!) |
| `P` / `L` | Bulk presets: `P` = pull all from **P**ost (album follows post), `L` = push missing from a**L**bum (scaffold headings into post) |
| `u` | **Undo** the last applied alignment (replays `inverse_ops`) |
| `?` | Toggle key help overlay |
| `Esc` / `q` / `Ctrl+[` | Back out one layer (picker / desc input / help), then close (`q` types in text inputs only) |

#### After Apply
- Immediately adopts the returned fresh `prose` plan via `apiAlbumAdoptProse`, invalidates `albumReport`, triggers the Schema Card's existing `schemaFollowTrackConsequences` / `apiAlbumSync({ automatic: true })` follow-through so stored Track pages stay current (moving/updating track files cleanly), and shows a toast with **Undo** (`✓ Aligned 2 sections · u undo`).
- If any action edited the prose note, reloads/updates the open Obsidian editor buffer cleanly (matching Bob Prose's save-before-write + buffer refresh lifecycle).
- Reuses the existing vault-lock wait UI (`Waiting for another Bob vault maintenance run… Ns · Esc to stop`).

---

## 4. Alternatives Considered

| Approach | Summary | Pros | Cons / Why Chosen or Rejected |
| --- | --- | --- | --- |
| **A. Unified Outline + `bob prose align` + `gB` Sheet (Recommended)** | Merge Beats into Outline; add `Ctrl+L` album link + Album/Record/Track links; build `bob prose align` in Rust (composing over `bob albums update` + opt-in prose heading insertion) and 2-keypress `gB` modal. | Eliminates 100% of duplicate cabinet rows; single alignment authority in Rust for CLI, agents, and Obsidian; handles all 5 drift scenarios in 2–4 keypresses; crisp bidirectional visibility. | Touches both `bob-cli` and `bob-plugins`; opt-in heading insertion warrants a narrow amendment to `decisions:prose-albums-bind-one-authored-note`. |
| **B. Same as A, Strictly Album-Only Sync (Zero Prose Writes)** | Identical merged Outline, bidirectional links, `bob prose align`, and `gB` modal, **except** `insert_heading` is replaced by "Copy heading skeleton" — zero prose writes ever. | Zero revision to `decisions:prose-albums-bind-one-authored-note`; single-file album transaction only (simpler save/lock/undo path). | Cannot scaffold missing headings directly into a new or updated post in 2 keypresses. **Strong runner-up** and natural Phase 1 milestone inside Approach A! |
| **C. Plugin-Only Sync (No New CLI Command)** | Merge cabinets in `bob-plugins`; have the JS modal compute heading diffs and emit raw `bob albums update` envelopes directly. | Smaller `bob-cli` footprint. | **Rejected**: Violates Bryan's explicit request for a CLI command; duplicates matching/fuzzy logic in JS (where `beatsHeadingWords` already diverged from Rust); unusable from terminal or SASE agents. |
| **D. Keep Separate Beats & Outline Cabinets, Add Links + Sync Only** | Leave both cabinets mounted; add album link to Outline and a `gB` sync modal. | Smallest UI diff. | **Rejected**: Fails the primary goal shown in `img/20261214_184110.png` — leaves 29 duplicated section rows, split prose/beat visibility, and invisible drift in both cabinets. |

---

## 5. Phased Implementation Roadmap

Because `decisions:bob-cli-releases-ride-a-daily-train` requires additive CLI/JSON contracts and host-currency gating before new capabilities are assumed, this work splits cleanly into four independently shippable phases:

### Phase 1: `bob-cli` Alignment Engine & Additive Report Fields (`prose_align_v1`)
- Extract/enrich `src/native/prose/post_outline.rs` so `PostHeading` includes `level` and `depth`.
- Extend `src/native/albums/prose_plan.rs` & `prose_report.rs` to compute and emit additive `unmatched_headings[]` and `order_drift` on `albums[].prose` (keeping `prose_albums_v1` backwards-compatible, advertising `prose_align_v1`).
- Implement pure `src/native/albums/prose_align.rs` (exact + fuzzy rename pairing + structure drift + album-op compilation onto `bob albums update` + optional prose heading insertion via `bob prose format`).
- Wire `bob prose align` in `src/native/prose/cli.rs` (and `src/native/catalog/table.rs`) with full unit, property, and CLI integration tests.

### Phase 2: `bob-plugins` Merged Outline Cabinet + `<ctrl+l>` Album Link
- Fix `beatsHeadingWords` (`241tl`) to match Rust `heading_words` (add shared parity test vectors).
- Extend `propertyCardCabinetBuildHead` (`240wk`) & `propertyCardBuildFoldRow` (`240s`) with `frontExtras` and `actions`, keeping `overflow: visible` for `mrj-jump-to-link`.
- Build pure `proseOutlineMergeModel` joining `api.prose` + `beatsPlanForNote` (including `preamble`, matched umbrella rollups, `post only`, `album only`, duplicate warnings, and held-binding fallback).
- Merge `241tn-plugin-cabinet-beats.js` inline beat expansion, status writes, `Undo`, `Needs a fix`, and `Parked` into the Prose Card's `Outline` cabinet; retire the standalone `beats` cabinet (keeping `cabinets.prose.beats` config-safe in `240wn`).
- Verify `<ctrl+l>` (`mrj-jump-to-link`) on the Outline header album link (both collapsed and expanded, Live Preview and Reading view), outline jump rows, and expanded beat record links.

### Phase 3: Bidirectional Visibility Across Album, Record, Track, and Beats Surfaces
- Add the compact **Prose strip** (`📝 Feeds Why I built SASE · 5/73 placed · ⇄ Sync`) above `Schema` on the Album Card (`241v`).
- Make the Beats sheet (`gb`) header album title clickable + add `A` (open album) and `S` (sync) shortcuts (`242se`/`242sg`).
- Add read-only `Album` row to the Prose `=` editor.
- Add quiet `Ctrl+L`-jumpable prose links to Record Cards (`242ib`), section Track Cards (`249zf1`), and quiet `no heading` drift marks on Album `[!records]` section headings.

### Phase 4: Obsidian `gB` Alignment Sheet, Vimrc Binding, Docs & Memory
- Implement `ProseAlignModal` (`bob-ledger-tools:sync-prose-sections`) gated on `prose_align_v1`, with `gB` mapped in `~/bob/obsidian_vimrc.md`.
- Wire live `--stdin` preview, guarded apply, track-sync follow-through (`schemaFollowTrackConsequences`), and `u` Undo.
- Add Playwright/Obsidian E2E screenshot verification (light & dark, collapsed & expanded, matched/preamble/post-only/album-only states, and `gB` → `Enter` flow).
- Update `docs/prose-card.md`, `docs/cabinets.md`, `docs/albums.md`, `docs/beats-sheet.md`, `docs/records.md`, `docs/prose.md`, plus `glossary:prose-card`, `glossary:cabinet`, `glossary:prose-album` (and `decisions:prose-albums-bind-one-authored-note` if opt-in prose heading insertion is approved) via `/sase_memory_write`.

---

## 6. Open Decisions for Bryan

Before writing the implementation plan, four crisp calls will lock the exact behavior:

1. **May `gB` / `bob prose align` insert missing heading stubs into the prose note when explicitly chosen?**
   - **Recommended: Yes (explicit opt-in per item or `--mode album|both`, previewed before apply)** — unifies section alignment and the deferred `bob prose scaffold` flow, with a narrow amendment to `decisions:prose-albums-bind-one-authored-note`.
   - **Alternative**: Strictly album-only writes forever (Offer "Copy heading Markdown" for album-only choices instead).
2. **Default behavior when opening the merged `Outline` cabinet**:
   - **Recommended**: All sections start collapsed as a clean 1-line-per-section TOC (with `you're here` accent on the caret's section); click `▸` or `0/10` to expand inline beats.
   - **Alternative**: Auto-expand the caret's current section's beats on open (today's `Beats` cabinet behavior).
3. **Should `Ctrl+,` (`open-alt-file-note`) hop directly between a bound prose note and its bound album when `alt_file:` is unset?**
   - **Recommended**: Worth enabling if you don't use `Ctrl+,` on bound posts/albums to open `prose.md`/`album.md`; otherwise skip and rely on the `Ctrl+L` links on both cards.
4. **CLI verb name**:
   - **Recommended**: `bob prose align TARGET` (avoids colliding mentally with vault-wide `bob albums sync` and `bob vault-sync`, sits cleanly next to `bob prose cues`, and accepts either the prose note or the album stem).
