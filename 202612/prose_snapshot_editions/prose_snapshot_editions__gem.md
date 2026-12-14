# Prose Note Snapshots: Research, Critique, and Recommended Design

**Task:** `~/bob/bob.md#^prose-note-snapshots` (with precursor context from `^better-prose-notes` and parallel coordination with epic `bob-cli-xs` / `plan:202612/prose_albums.md`)  
**Verdict:** **Build, redesigned.** The workflow is real and already happening by hand on the live vault, but five concrete mechanics in the task sketch conflict with Bob's Highlights v2 invariants, vault-walker safety, or Prose Card architecture. Addressing them up front yields a faster, cleaner, more cohesive feature that runs almost entirely in parallel with `bob-cli-xs`.

---

## 1. Executive Summary

Bryan is actively snapshotting `sase_blog_contents.md` during drafting — three times across Dec 12–13 alone (`sase_blog_contents_261212`, `sase_blog_contents_261213`, `sase_blog_contents_261213__v2`) — producing 27 proofreading highlights in Highlights.app. Two distinct jobs sit behind `^prose-note-snapshots`:

1. **Proofreading snapshot (default):** Freeze the prose note as a Highlights-ready PDF, reference note, reading task, *and* readable Markdown copy so Highlights annotations can be reviewed and handed to agents or applied by hand.
2. **Milestone checkpoint (opt-in, no ref task):** Freeze an immutable Markdown copy before a risky rewrite, structural refactor, or agent proofreading pass — instantaneously and without polluting `## Tasks` or the `]s` morning GTD review walk with a `#task #ref` row.

A naive literal implementation (an Obsidian plugin copying the raw `.md` file into a folder and shelling out to `bob ref create`, plus a `--no-task` flag on `bob ref create`) runs straight into five serious traps discovered in the live codebase:

1. **A `--no-task` flag on `bob ref create` fights Highlights v2's core ownership invariant** (`decisions:reference-parent-is-projected-eagerly`), misclassifying the new note as legacy V1 on the next `bob ref scan` and forcing changes across `bob-cli`, `bob-plugins`, and `bob-mac-capture`.
2. **`.bob/ref-sources/` does *not* store authored prose Markdown** — for vault-note snapshots it stores backslash-escaped Pandoc input (`I\'ve`, `SASE\[1\]`), and Obsidian cannot open `.bob/` dot-directories in a tab. Conversely, a verbatim copy of a `type: "[[prose]]"` note in a visible folder pollutes `bob prose list`, `bob capture @3`, `navGroupsTree`, `bob-articles` auto-formatting, and Obsidian Quick Switcher/Backlinks.
3. **Splitting Markdown copy (plugin) from PDF/ref creation (`bob ref create`) creates non-atomic split-brain writes** and stem collisions whenever Markdown-only and PDF-backed snapshots mix on the same day.
4. **Prose Cards do not actually have a species `=` editor yet** — pressing `=` currently opens the generic YAML Property Editor focused on `title` (`props.prose` is deferred in `editor_coverage.rs`).
5. **The generic note-snapshot PDF renderer treats prose notes as `NoteKind::Ordinary`** — stamping a `NOTE` kicker, dropping the `summary:` dek, injecting a synthetic `# Content` heading, and mangling Markdown footnotes (`[^1]` → `\[1\]`).

**Recommended solution:** Build a single atomic CLI engine (`bob prose snapshot`, `bob prose snapshots`, `bob prose snapshots diff`) backed by an excluded, Obsidian-readable archive directory (`prose_snapshots/<note-route>/<stem>_<YYMMDD>[__vN].md`) with clean snapshot provenance frontmatter and byte-exact prose body; frame the non-default no-task option as an instant **`-m/--markdown-only`** mode that skips `bob ref create` altogether; surface both new and pre-existing `ref/notes/` snapshots in a derived **`Snapshots`** cabinet on Prose Cards (rank `58`, directly above `Outline` so `--` keeps opening `Outline` first); give Prose Cards a real **`props_prose_contract_v1`** `=` editor with a `Snapshots` action row *plus* direct 1-gesture access (`gs`, cabinet `＋ Snapshot` button, Command Palette) opening a dedicated **Prose Snapshot Sheet**; and add a quiet **Frozen Snapshot Card** + built-in **Diff modal** so previous versions are unmistakable, inspectable, and diffable inside Obsidian.

---

## 2. Ground-Truth Evidence from the Live Vault & Codebase

Before critiquing or designing, every assumption was verified against `~/bob/`, `bob-cli`, `bob-plugins`, and `bob-mac-capture`:

### 2.1 Live vault reality (`~/bob/`)

- **Active prose notes (`bob prose list -f json`):** 2 notes today — `sase_blog_contents.md` (*Why I built SASE*, 1,440 words, 15 sections, `parent: "[[sase_blog]]"`) and `word_of_day.md` (6 words).
- **Existing prose snapshots already in `ref/notes/`:**
  - `ref/notes/sase_blog_contents_261212.md` — `status: read`, `parent: "[[sase_blog_v1_draft]]"`, 16 highlights.
  - `ref/notes/sase_blog_contents_261213.md` — `status: read`, `parent: "[[sase_blog_v1_draft]]"`, 9 highlights (proofreading comments: *"Emphasize?"*, *"Can you fact-check this?"*, *"Move this to the end of the previous section?"*).
  - `ref/notes/sase_blog_contents_261213__v2.md` — `status: read`, `parent: "[[sase_blog_v1_draft]]"`, 2 highlights, `earlier: ["[[ref/notes/sase_blog_contents_261213|v1 · 2026-12-13]]"]`.
- **Parent-shift observation:** `sase_blog_contents.md` has `parent: "[[sase_blog]]"`, yet all three snapshots live under `parent: "[[sase_blog_v1_draft]]"` (the active sub-project for the v1 draft). Same-day rereads (`-f reread`) inherit the newest reading's parent (`recapture.rs:257`), whereas a next-day `bob ref create sase_blog_contents` silently falls back to `sase_blog` unless `-P` is passed.
- **Projected source store is *not* authored Markdown:** Inspecting `~/bob/.bob/ref-sources/notes/sase_blog_contents_261213__v2--5d7fba30a195/source.md` confirms it contains the Pandoc projection (`bob-snapshot: true`, `bob-kicker: NOTE`, `# Content {#snapshot-content}`, `obsidian://open?...` links, backslash-escaped punctuation `I\'ve always been proud\.`, and mangled footnotes `SASE\[1\]` / collapsed `\[1\]\: TODO\: ... \[2\]\: TODO\: ...`). It cannot be read comfortably in Obsidian, diffed cleanly against `sase_blog_contents.md`, or restored verbatim.
- **Obsidian ignore precedent (`~/bob/.obsidian/app.json`):** Bryan already sets `"alwaysUpdateLinks": true` and excludes archive/machine folders via `"userIgnoreFilters": ["old_lib/", "_generated/", "_meta/migration/", "done/", "ref_history/", "_conflicts/"]`. Vault `.gitignore` tracks all `*.md` files (`!*/`, `!*.md`), including both visible archive folders (`done/`, `ref_history/`) and `.bob/ref-sources/**/*.md`.

### 2.2 `bob-cli` internals

- **Highlights v2 birth & scan coupling (`src/native/highlights_ref/reading_plan.rs:36-55`, `sync.rs:488-508`, `sync.rs:939-1010`):**
  - `classify_note_branch(!note_exists, ...)` *always* returns `NoteBranch::V2`, and `plan_birth_task` *always* produces `BirthTask::Insert` (creating a `#task #ref` line in the parent note and embedding `![[parent#^ref-...]]` in the ref note).
  - If a ref note exists with *no* managed embed and *no* external reading task, `classify_note_branch` classifies it as `NoteBranch::V1` (legacy trackerless note), losing v2 semantics.
  - Annotation task intake (`sync.rs:1009`) only runs when the resolved status is open (`ready`, `next`, `wip`), and `missing_task_diagnostic` (`reading_plan.rs:135`) flags open v2 notes that lack a reading task (`open_ref_without_task`).
- **Missing `source_note` in `bob ref list -f json` (`src/native/ref_library/row.rs`, `facts.rs`):** `RefNoteFact.front` already parses frontmatter for every `ref/` note, and `birth.rs:291` even notes *"the library row carries no `source_note` field"* as a workaround. Adding `source_note: Option<String>` to `RefRow` is additive and costs zero extra disk reads.
- **Vault walker exclusions (`src/native.rs:3-16`):** `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` (`[".bob", ".git", ".obsidian", "_conflicts", "_generated", "_templates"]`) is shared across `prose/vault.rs`, `records/check.rs`, `projects/scan.rs`, `task_status_hooks`, `capture_links`, `note_snapshot/classify.rs`, and `prose/convert/inline.rs`.
- **Prose PDF classification (`src/native/highlights_ref/note_snapshot/classify.rs:41-60`, `plan.rs:455-478`):** `NoteKind` has `Ordinary`, `Area`, `Project`, `TerminalProject`, `Album`, `Track`, `Record` — no `Prose` variant yet.
- **Property-card `=` editor parity (`src/native/props/editor_coverage.rs:150-168`, `contract/settings.rs:137-158`):** `settings::for_kind` currently covers `Area`, `Project`, and `Reference`. `props.prose` (`title`, `summary`, `parent`, `section_numbers`) is explicitly `Coverage::Deferred("prose-notebook-contracts")`. `Reference` already sets the exact precedent for mixing editable settings with read-only action rows (`READING`, `REF_PARENT`, `FILE_NAME` with `keys: &[]` and `stage: "read_only"`).

### 2.3 `bob-plugins` & `bob-mac-capture` internals

- **Prose Card `=` behavior (`plugins/bob-ledger-tools/src/249n-plugin-prose-note-card-host.js:106-114`):** `=` simply calls `this.openPropertyEditor({ filePath: path, key: "title" })`. There is no dedicated Prose editor modal today.
- **Existing snapshot command (`plugins/bob-project-tasks/main.js:24-162`):** Already ships `Snapshot note to Highlights` (`bob ref create <file.path>`) and `(with closed tasks)` (`-C`), routing through `bob-command-mode`'s `api.commandMode.run` (`entryId: "ref-create"`, outcome adapter `cmAdapterRefCreate` in `bob-command-mode/src/130-adapters.js:22-43`) with a direct `execFile` fallback. It does *not* handle same-day `-f reread`, does *not* show a preview/label/mode sheet, and does *not* save a readable Markdown copy.
- **Cabinets (`plugins/bob-ledger-tools/src/240wa-plugin-cabinet-model.js`, `240wn-plugin-cabinet-defaults.js`, `241tc-plugin-cabinet-prose.js`):** Frozen top-to-bottom ranks (`prose: 45`, `chapters: 50`, `tracks: 55`, `outline: 60`, `branches: 65`, `links: 68`, `schema: 70`, `setup: 80`, `properties: 100`). `bob-cli-xs.7` is adding `beats` between `prose` and `chapters` (~rank `47`). Numbers count **bottom-up** above `Properties` (`0`), and `--` steps rung `1` first. Derived cabinets (`Prose`, `Links`, and `bob-cli-xs`'s `Beats`) hide no callout, mount nothing when empty, and paint synchronously from cached data without spawning `bob`.
- **Keymaps (`~/bob/obsidian_vimrc.md`):** `gy` yanks copy chips; `bob-cli-xs.10` reserves `gb` for the Beats sheet. `gs` is completely free across `obsidian_vimrc.md` and every plugin in `bob-plugins`.
- **Bob Refs (`bob-mac-capture/Sources/RefsCore/`):** Expects every modern reference row in `bob ref list` to map cleanly to `RefState` (`ready`, `next`, `wip`, `read`, `abandoned`) and uses `item.task` for Today joins and Copy card links.

---

## 3. Critique of the Task Plan & Justified Requirement Adjustments

### 3.1 Is this feature a good idea?

**Yes — emphatically.** One natural skeptical question is: *"Doesn't vault Git already version every prose note?"* Technically yes, practically no:

- Vault Git commits are high-frequency automated `bob vault-sync` batches mixing daily notes, tasks, bank rows, and ref scans — finding *"the draft right before I rewrote §3"* requires git archaeology outside Obsidian.
- Git history has zero link to the Highlights proofreading PDFs and synced annotations (`ref/notes/sase_blog_contents_261213*.md`).
- Coding and proofreading agents working on a prose note benefit enormously from being able to inspect or diff named draft milestones (`bob prose snapshots diff sase_blog_contents v1 v2`) without guessing commit SHAs.
- Bryan's own behavior proves demand: three manual snapshots of `sase_blog_contents.md` in 36 hours.

### 3.2 Five Critique Findings & Explicit Requirement Adjustments

Every departure from the literal task wording is called out explicitly below:

| # | What `^prose-note-snapshots` asked for | Critique of the literal wording | Justified adjustment |
| --- | --- | --- | --- |
| **A1** | *"An option to snapshot and NOT create a new ref task with `bob ref create`"* | Creating a `lib/notes/*.pdf` + `ref/notes/*.md` with no reading task breaks `decisions:reference-parent-is-projected-eagerly`, trips `classify_note_branch` (V2→V1 drift on the next `bob ref scan`), leaves uncompletable zombie rows in Bob Refs (`bob-mac-capture`), and disables Highlights `#task` intake if born `read`. Meanwhile, when you *don't* want a reading task, you usually want an instant checkpoint without waiting 10 s for XeLaTeX. | **Reframe into two clean modes:** **(1) Full / Proofread (default):** saves authored Markdown copy **and** runs `bob ref create` (PDF + ref note + reading task). **(2) Markdown only (opt-in, one toggle / `Shift+Enter` / `-m`):** saves only the Markdown copy in ~50 ms and skips `bob ref create` completely. *(See §6 Open Decision #1 if Bryan truly wants taskless Highlights PDFs too.)* |
| **A2** | *"Stores a copy of the current markdown to a snapshot directory"* | A raw verbatim copy of a `type: "[[prose]]"` note in a visible folder breaks `bob prose list`/`format -a`, `bob capture @3`, `sase_blog`'s Prose cabinet, `[n`/`]n` sibling walks, `bob-articles` auto-format, and risks Bryan accidentally editing a frozen snapshot thinking it is the live post. Conversely, storing under `.bob/` makes snapshots unopenable in Obsidian tabs/split panes and invisible on mobile. | **Store in `prose_snapshots/<note-route>/<snap-stem>.md`** (matching `done/` and `ref_history/`), add `prose_snapshots` to `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` and `.obsidian/app.json` `userIgnoreFilters`, and write **clean snapshot provenance frontmatter** (`snapshot_of:`, `captured:`, `label:`, `words:`, `body_sha256:`, `ref_note:` — **no** `type: "[[prose]]"` or `parent:`) above the **byte-exact prose body**. Render a quiet **Frozen Snapshot Card** when opened in Obsidian. |
| **A3** | *"Runs `bob ref create` (with `-f reread`, if necessary) and stores a copy..."* | Orchestrating two separate writes from JS risks split-brain failure (orphan Markdown copy when XeLaTeX fails, or stale disk bytes when the editor has unsaved edits) and causes stem collisions when a Markdown-only snapshot precedes a same-day Full snapshot. | **Introduce one atomic CLI owner: `bob prose snapshot <NOTE>`.** It flushes/reads once, allocates one shared `<stem>_<YYMMDD>[__vN]` across both `prose_snapshots/` and `ref/`/`lib/`/`xlib/`, auto-handles same-day rereads, renders the PDF *before* writing the Markdown copy, and lands everything in one scoped commit (or rolls back cleanly on failure). |
| **A4** | *"New ability that we add to prose card editors (triggered with the `=` keymap)"* | Prose Cards have no dedicated `=` editor today (`=` jumps to `title` in the generic YAML Property Editor; `props.prose` is deferred in `editor_coverage.rs`). Moreover, requiring `=` → scroll down → Enter → Enter on every snapshot adds friction compared to `gb` (Beats) or `gy` (Copy chip). | **Ship BOTH:** (1) promote Prose to a real **`props_prose_contract_v1`** `=` editor (`Title`, `Summary`, `Lives under`, `Section numbers`, plus a **`Snapshots`** action row mirroring Ref Card's `File name`/`Lives under` rows — closing the Prose half of `prose-notebook-contracts`), **and** (2) add direct 1-gesture entry points: **`gs`** in Vim normal mode, a **`＋ Snapshot`** button in the Snapshots cabinet header (and subtle icon on the Prose Card when 0 snapshots exist), and Command Palette/Command Mode. |
| **A5** | *"Accessible via a new 'Snapshots' cabinet rendered in prose cards"* (implicit: only new copies; unspecified stack rank; unchanged PDF renderer) | (1) Reading only `prose_snapshots/` would hide Bryan's 3 real Dec 12–13 snapshots (27 highlights!). (2) Ranking `Snapshots` below `Outline` would steal rung `1` (`--`) from `Outline`. (3) Current prose PDFs print with a generic `NOTE` kicker, no `summary:` dek, a synthetic `# Content` heading, and mangled footnotes (`SASE\[1\]`). | **(1) Unify `prose_snapshots/` + `ref/notes/` (by `source_note` and stem)** in `bob prose snapshots -f json` so legacy snapshots show up on Day 1. **(2) Place `Snapshots` at rank `58` (above `Outline` `60`)** so `--` keeps opening `Outline` first and empty prose notes mount no cabinet. **(3) Add `NoteKind::Prose`** to `note_snapshot` (`PROSE` kicker, `summary:` dek, no `# Content`, and intact Markdown footnotes). |

---

## 4. Alternatives Considered

Four architectural approaches were evaluated against Bob's invariants and everyday writing ergonomics:

| Criterion | **1. Literal sketch** (plugin copy + `bob ref create --no-task`) | **2. Git-native** (git tags/notes only, no files) | **3. Hidden `.bob/` store** + modal-only viewer | **4. Recommended** (`bob prose snapshot` + `prose_snapshots/` + derived cabinet) |
| --- | --- | --- | --- | --- |
| **Open in Obsidian tab / split pane / Vim yank** | Yes, but confuses live vs. snapshot tabs | No | No (Obsidian ignores dot-dirs) | **Yes**, with unmistakable Frozen Snapshot Card |
| **Mobile Obsidian access** | Yes | No (no Git on mobile) | No | **Yes** (plain `.md` under `prose_snapshots/`) |
| **Preserves Highlights v2 invariants (`decisions:reference-parent-is-projected-eagerly`)** | **Broken** (`--no-task` trips V2→V1 scan & Bob Refs) | Preserved | Preserved | **Preserved** (`-m` skips `bob ref create`) |
| **Zero pollution of `bob prose`, `@3`, `Prose` cabinet, Quick Switcher** | **Broken** (verbatim `type: "[[prose]]"` leaks) | Clean | Clean | **Clean** (excluded dir + snapshot frontmatter + `userIgnoreFilters`) |
| **Speed for non-PDF checkpoints** | Slow (5–15 s XeLaTeX every time) | Instant (~20 ms) | Instant (~50 ms) | **Instant (~50 ms)** with `-m` / `Shift+Enter` |
| **Shows Dec 12–13 legacy snapshots on Day 1** | No (unless unified) | No | Only if unified | **Yes** (unified `prose_snapshots/` + `ref/notes/` index) |
| **Atomicity & stem consistency** | Split-brain (2 writers) | Tag sync gaps in `vault-sync` | Single atomic writer | **Single atomic writer** (`bob prose snapshot`) |
| **Blast radius across repos** | 3 repos (`bob-cli`, `bob-plugins`, `bob-mac-capture`) | 2 repos + `vault-sync` rewrite | 2 repos | **2 repos** (`bob-cli`, `bob-plugins`; zero Mac Capture changes) |
| **Parallelism with `bob-cli-xs`** | Collides on Prose Card & deploy | Independent | High | **High** (clean, bounded merge seams; see §5.5) |

**Why Approach 4 wins decisively:**
- **Over Approach 1:** Eliminates split-brain writes, keeps `bob-mac-capture` and `bob ref scan` completely untouched, and prevents snapshot copies from masquerading as live prose notes.
- **Over Approach 2:** Vault notes in Bob are plain Markdown files that work on mobile and without Git tooling (`done/`, `ref_history/`). Adding git-tag sync to `bob vault-sync` adds operational risk across athena, apollo, and mac for worse UX.
- **Over Approach 3:** When revising an essay, opening a previous draft in a split pane beside the live post to read or yank a paragraph (`yy`) is a core Obsidian workflow that a modal-only viewer cannot match. Adding `prose_snapshots` to `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` + `userIgnoreFilters` + snapshot frontmatter gives Approach 3's cleanliness *without* giving up native Obsidian tabs.

---

## 5. Recommended Solution

### 5.1 Governing Decisions

This design adheres to every accepted architecture decision in the `decisions` memory web:

- `decisions:prose-notes-are-owned-prose`: Snapshotting never writes a single byte into the live prose note (no managed `## Snapshots` callout, no frontmatter `snapshots:` array).
- `decisions:cabinets-absorb-catalogs-at-render-time`: The `Snapshots` cabinet is a derived cabinet (like `Prose`, `Links`, and `bob-cli-xs`'s `Beats`) — no stored section, hides nothing, no inner scroller, empty notes mount nothing, session-only fold state, passive paint with zero spawns.
- `decisions:card-editors-cover-authored-type-fields`: Elevating `props.prose` to `props_prose_contract_v1` gives Prose Cards their real `=` editor (`title`, `summary`, `parent`, `section_numbers`) alongside the `Snapshots` action row, enforced by `props/editor_coverage.rs`.
- `decisions:reference-parent-is-projected-eagerly` & `decisions:references-are-ingested-at-birth`: Full snapshots flow through the exact existing `bob ref create` locked create-time intake (`bob_sync.lock → scan.lock`), keeping every v2 reference task-owned. Markdown-only snapshots stay completely outside `ref/` and `lib/`.
- `decisions:reference-sources-are-preserved-write-once`: `.bob/ref-sources/` stays untouched as the write-once Pandoc render-input + code-catalog store for `bob ref code`/`links`; `prose_snapshots/` holds the human-readable, diffable authored prose snapshots.
- `decisions:q-and-ctrl-bracket-mirror-esc`: The Prose Snapshot Sheet, Snapshot Diff modal, and parent picker all dismiss via `Esc`, `q` (outside text inputs), and `Ctrl+[`.
- `decisions:tree-notes-walk-sibling-rings`: Snapshot files carry no `type: "[[prose]]"` and no `parent:`, so `[n`/`]n` prose sibling rings remain completely unaffected.
- `decisions:bob-cli-releases-ride-a-daily-train`: Every CLI and JSON addition is strictly additive (no `!`, no edits to `Cargo.toml` version or `CHANGELOG.md`).

---

### 5.2 Storage Layout, Naming & File Format

**Path:** `prose_snapshots/<note-route>/<snapshot-stem>.md`
- For root prose note `sase_blog_contents.md`, `<note-route>` is `sase_blog_contents` → `prose_snapshots/sase_blog_contents/sase_blog_contents_261213__v3.md`.
- For nested prose note `writing/essay.md`, `<note-route>` is `writing/essay` → `prose_snapshots/writing/essay/essay_261213.md`.
- **1-to-1 stem alignment:** `<snapshot-stem>` always uses `bob ref create`'s exact `<note-stem>_<YYMMDD>[__vN]` convention (`v2`, `v3`, … for same-day repeats). Every filename stem is globally unique across the vault and lines up 1-to-1 with `ref/notes/<snapshot-stem>.md` and `lib/notes/<snapshot-stem>.pdf`.

**File contents:** Clean snapshot provenance frontmatter followed by the **byte-exact prose body** (everything after the source note's closing `---` frontmatter delimiter):

```yaml
---
snapshot_of: "[[sase_blog_contents]]"
snapshot_stem: sase_blog_contents_261213__v3
captured: "2026-12-13T19:45-0500"
title: "Why I built SASE"
summary: "Why I built SASE, my open-source meta-harness for coding agents, what it can do, and why it still isn't ready."
label: "Before rewriting §3"
words: 1440
sections: 15
source_sha256: a5be8a50441f434b68954af8a02670fcdf460b7f3a8278d0a3242799d27b4d06
body_sha256: 7f3c91a0d2e84b11c0e4a92c1b07d65e39f24a18c4412e8b90112a6c3e7d50f1
ref_note: "[[ref/notes/sase_blog_contents_261213__v3]]"
---

I've always been proud to call myself a Software Engineer...
```

Key properties of this format:
- **Zero live-note identity keys:** Deliberately omits `type: "[[prose]]"` and `parent:` so *even an older `bob` binary or plugin on another host* never mistakes a snapshot for a live prose note, child note, or task home.
- **Excluded cleanly everywhere:** Add `"prose_snapshots"` to `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` (`src/native.rs`) and `"prose_snapshots/"` to `~/bob/.obsidian/app.json`'s `userIgnoreFilters` (right beside `"done/"` and `"ref_history/"`).
- **Rename-resilient discovery:** `bob prose snapshots` writes into `prose_snapshots/<note-route>/` but discovers snapshots by matching `snapshot_of:` frontmatter across `prose_snapshots/**/*.md` (and `source_note:` across `ref/**/*.md`). If a prose note is renamed in Obsidian, its history stays linked.
- **Tamper detection:** Comparing the file's current body SHA-256 against `body_sha256` lets `bob prose snapshots` quietly flag a hand-edited snapshot (`edited: true`) without ever overwriting Bryan's edits.
- **`bob prose inline` safety:** Inlining a prose note never deletes its snapshots and emits a quiet info finding naming how many historical snapshots remain in `prose_snapshots/`.

---

### 5.3 CLI & JSON Surface (`bob-cli`)

Following `cli_rules.md` (short aliases for every public long option, alphabetical options, colored human output, versioned additive JSON):

#### 1. `bob prose snapshot <NOTE>` (the single atomic writer)
```bash
bob prose snapshot sase_blog_contents                         # Full: Markdown + PDF + ref note + task
bob prose snapshot sase_blog_contents -m                      # Markdown-only checkpoint (~50 ms, no ref task)
bob prose snapshot sase_blog_contents -m -l "Pre-§3 rewrite"  # Labeled Markdown checkpoint
bob prose snapshot sase_blog_contents -P sase_blog_v1_draft   # Explicit reading-task parent
bob prose snapshot sase_blog_contents -d -f json              # Dry-run JSON plan for the Obsidian Snapshot Sheet
```

Options (all with short aliases):
- `-b, --bob-dir PATH` — vault root
- `-d, --dry-run` — plan stem, paths, auto-reread version, parent, word delta, and unchanged warning; write nothing
- `-F, --allow-unchanged` — permit taking a new full snapshot even when `source_sha256` matches the latest full snapshot
- `-f, --format human|json` — human colored report or `ProseSnapshotPlan` / `ProseSnapshotResult` JSON (`schema_version: 1`)
- `-k, --keep-intake` — pass through to `bob ref create` (full mode only; conflicts with `-m`)
- `-l, --label TEXT` — optional one-line milestone label (≤140 chars, single-line validated)
- `-m, --markdown-only` — save authored Markdown copy only; skip PDF, `ref/notes/`, and reading task
- `-o, --offline` — commit locally without vault push/pull (`-m` mode; in full mode, falls back to queued intake)
- `-P, --parent NOTE` — reading-task parent override (full mode only; conflicts with `-m`)
- `-S, --section HEADING` — repeatable section filter passed to `bob ref create` (full mode only; conflicts with `-m`)

**Smart defaults & routing:**
- **Unified stem allocation:** Checks existing stems across *both* `prose_snapshots/` and `ref/`/`lib/`/`xlib/`. On the first snapshot of the day → `<stem>_<YYMMDD>`; on subsequent same-day snapshots → automatically allocates `<stem>_<YYMMDD>__v2`, `__v3`, … and invokes the internal reread path seamlessly (Bryan never manually types `-f reread`).
- **Parent memory across days:** In full mode without `-P`, defaults to the **most recent snapshot's reading-task parent** if it is still an open area/project (so `sase_blog_contents` stays in `sase_blog_v1_draft` even on Dec 14!), falling back to `note_snapshot::default_parent` (`sase_blog`).
- **Atomicity:** In full mode, pandoc + XeLaTeX render and PDF verification run in private scratch *first*. Only after the PDF succeeds does `bob` enter the locked ingest commit (`bob_sync.lock → scan.lock`) to install the PDF, write `ref/notes/<stem>.md`, insert the reading task, and write `prose_snapshots/<route>/<stem>.md` in **one scoped commit**. If rendering fails, zero vault files are touched.

```mermaid
---
title: "How does bob prose snapshot route Full vs Markdown-only modes?"
accTitle: "Prose snapshot mode routing"
accDescr: "A prose snapshot starts from Obsidian or CLI, flushes and plans one shared stem, then branches into Full mode (PDF, ref note, reading task, and Markdown archive in one ingest commit) or Markdown-only mode (fast archive-only commit)."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  ENTRY["`**Trigger**<br/>gs, = editor, cabinet, or CLI`"]
  PLAN["`**bob prose snapshot**<br/>Shared stem and SHA-256 plan`"]
  MODE{{"`**Markdown only?**`"}}
  MDONLY["`**vault_rewrite commit**<br/>Write prose_snapshots copy (~50 ms)`"]
  RENDER["`**Render Highlights PDF**<br/>NoteKind::Prose via pandoc + XeLaTeX`"]
  INGEST["`**Locked ingest commit**<br/>PDF, ref note, task, and Markdown copy`"]
  CAB["`**Snapshots cabinet**<br/>Unified view over archive and ref/notes`"]
  ENTRY ==> PLAN
  PLAN --> MODE
  MODE -->|"No (default)"| RENDER
  RENDER -->|"PDF verified"| INGEST
  MODE -.->|"Yes (-m / Shift+Enter)"| MDONLY
  INGEST --> CAB
  MDONLY -.-> CAB
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ENTRY,PLAN,RENDER focus
  class MODE decision
  class INGEST,MDONLY,CAB outcome
  class PLAN proposed
  class MDONLY proposed
  class CAB proposed
```

*Figure 1 (rendered with `@mermaid-js/mermaid-cli@12.0.0`, 621.7 × 1020 px, fit 87.5%): Full snapshots write the Markdown archive inside the locked Highlights ingest commit only after PDF verification succeeds, while Markdown-only snapshots write only the archive via `vault_rewrite` and keep Highlights v2 task ownership untouched. Converging arrows into Snapshots cabinet mean either branch produces a unified row.*

#### 2. `bob prose snapshots [NOTE]` and `bob prose snapshots diff <NOTE> <A> [B]`
- **`bob prose snapshots [NOTE] [-f json]`:** Read-only unified inventory joining `prose_snapshots/**/*.md` and `ref/**/*.md` (matching `source_note`) by stem, sorted newest-first. Scans only `prose_snapshots/` and `ref/notes/` (sub-5 ms on the live vault).
- **JSON contract (`ProseSnapshots v1`, capability `prose_snapshots_v1`):**
  ```json
  {
    "schema_version": 1,
    "capabilities": ["prose_snapshots_v1"],
    "notes": {
      "sase_blog_contents.md": {
        "live_words": 1440,
        "live_sha256": "a5be8a50...",
        "default_parent": "sase_blog_v1_draft",
        "snapshots": [
          {
            "stem": "sase_blog_contents_261213__v2",
            "captured": "2026-12-13T14:55-0500",
            "day": "2026-12-13",
            "day_version": 2,
            "same_day_count": 2,
            "label": null,
            "kind": "ref_only",
            "markdown_path": null,
            "ref_path": "ref/notes/sase_blog_contents_261213__v2.md",
            "source_pdf": "lib/notes/sase_blog_contents_261213__v2.pdf",
            "parent": "sase_blog_v1_draft",
            "status": "read",
            "reading_state": "finished",
            "highlights_count": 2,
            "comment_count": 2,
            "words": null,
            "word_delta": null,
            "edited": false
          }
        ]
      }
    }
  }
  ```
  `kind` is `"full"` (Markdown + ref), `"markdown_only"` (Markdown only), or `"ref_only"` (pre-feature or CLI `bob ref create` snapshot without a `prose_snapshots/` copy).
- **`bob prose snapshots diff <NOTE> <A> [B]`:** Prints a clean colored unified diff comparing snapshot `A`'s body against `B`'s body (defaulting `B` to the live prose note when omitted). Accepts snapshot stems or convenient shorthands (`latest`, `v1`, `261213__v2`). Instantly useful for proofreading agents and terminal review.

#### 3. Additive upgrades to existing `bob-cli` modules
- **`RefRow.source_note` (`src/native/ref_library/row.rs`):** Expose already-parsed frontmatter `source_note: Option<String>` in `bob ref list -f json`.
- **`NoteKind::Prose` in `note_snapshot` (`classify.rs`, `plan.rs`, `obsidian.rs`):**
  - Recognize `type: "[[prose]]"` / `[[article]]` as `NoteKind::Prose`.
  - Render PDF masthead with `PROSE` kicker, the note's `summary:` as the italic dek, and no synthetic `# Content {#snapshot-content}` wrapper heading.
  - Fix Markdown footnote preservation (`[^id]` inline refs and `[^id]: ...` definitions) in `obsidian.rs` so prose drafts with footnotes (like `sase_blog_contents.md`) print real footnotes instead of escaped `\[1\]` text.
- **`props_prose_contract_v1` (`src/native/props/contract/settings.rs`, `editor_coverage.rs`):**
  - Add `NoteKind::Prose` settings contract: `Title` (`title`), `Summary` (`summary`), `Lives under` (`parent`), `Section numbers` (`section_numbers` toggle), plus virtual action row **`Snapshots`** (`keys: &[]`, `stage: "read_only"`, `route: "prose_snapshot"`).
  - Replaces the 4 `Coverage::Deferred("prose-notebook-contracts")` rows for `props.prose` in `editor_coverage.rs` with live `Op("setting.set")` classifications!

---

### 5.4 The Obsidian Experience (`bob-plugins`)

Designed to feel native to Bob's quiet, editorial aesthetic: zero visual clutter when unused, one note hue, passive painting, keyboard-first with visible pointer equivalents, and unmistakable separation between live prose and frozen history.

#### 1. The `Snapshots` Cabinet on Prose Cards
- **Stack position:** Kind `snapshots`, noun **Snapshots**, role `content`, **rank `58`** — directly above `Outline` (`60`) and below `Beats` (`47`, from `bob-cli-xs`) and `Prose` (`45`).
  - **Why rank `58`:** Numbers count bottom-up above `Properties` (`0`), so `Outline` stays **rung `1`** (`--` always opens `Outline` first, preserving muscle memory on every prose note!). On a prose note with snapshots, `-2` toggles `Snapshots`; `-1` toggles `Outline`; `-0` toggles `Properties`.
- **Visibility & defaults:** Derived cabinet (hides nothing, stores nothing). Mounts **only when ≥1 snapshot exists** (so fresh prose notes like `word_of_day.md` stay completely clean). Starts closed by default; supports `cabinets.prose.snapshots: open | closed | { open_up_to: N }` in `~/.config/bob/config.yml`.
- **Passive caching:** Backed by a lightweight `proseSnapshotsReportService` (mirroring `albumDataService` and `refLibraryReportService`) that lazily runs `bob prose snapshots -f json` when a Prose Card mounts, retains warm rows during reloads (no flicker), and invalidates only on `prose_snapshots/` or `ref/notes/` file events or after a snapshot completes — **never while typing in the prose note**.
- **Look (closed header + open tray):**
  ```text
  ▾ Snapshots  · 4 snapshots · latest Dec 13 (v2)                     [＋ Snapshot]  2
    ┌───────────────────────────────────────────────────────────────────────────────┐
    │  Dec 13 · 14:55   v2 · "After friend review polish"                           │
    │    ≈ 1,400 words (+120) · ✓ Read · 2 highlights         [MD] [Diff] [Ref] [▤] │
    │                                                                               │
    │  Dec 13 · 08:37   v1                                                          │
    │    ≈ 1,300 words (+210) · ✓ Read · 9 highlights         [MD] [Diff] [Ref] [▤] │
    │                                                                               │
    │  Dec 12 · 08:30   "Initial full draft"                                        │
    │    ≈ 1,100 words · ✓ Read · 16 highlights               [MD] [Diff] [Ref] [▤] │
    │                                                                               │
    │  Dec 11 · 21:10   "Pre-rewrite checkpoint"  · md only                         │
    │    ≈ 980 words                                          [MD] [Diff]           │
    └───────────────────────────────────────────────────────────────────────────────┘
  ```
  - **Attention chip on closed header (only when non-zero, never auto-opens):** e.g. `1 unread` when an earlier snapshot is still `ready` with `0 highlights`.
  - **Row actions:**
    - `MD` — opens `prose_snapshots/<route>/<stem>.md` in Obsidian (Cmd-click opens side-by-side split pane). Omitted on legacy `ref_only` rows.
    - `Diff` — opens the built-in **Snapshot Diff modal** comparing that snapshot against the live note (with a toggle to compare against the previous snapshot). Omitted on legacy `ref_only` rows.
    - `Ref` — opens `ref/notes/<stem>.md` (with synced Highlights annotations). Omitted on `markdown_only` rows.
    - `▤` — opens `lib/notes/<stem>.pdf` directly in Highlights on macOS (`nav.api.openReferencePdf`, reusing Ref Card's exact helper) or in Obsidian otherwise. Omitted on `markdown_only` rows.
  - **Keyboard & hint compatibility:** Row links are standard `<a>` anchors so `Ctrl+L` Jump-to-link labels them automatically.

#### 2. Entry Points & the Prose Snapshot Sheet (Modal)
Four cohesive ways to trigger a snapshot — honoring Bryan's `=` muscle memory *and* adding instant 1-chord speed:
1. **`=` on a Prose Card:** Opens the upgraded **`PROSE SETTINGS`** Property Editor (`Title`, `Summary`, `Lives under`, `Section numbers`, **`Snapshots`**). Pressing `Enter` on `Snapshots` closes the Property Editor and opens the Prose Snapshot Sheet.
2. **`gs` in Vim normal mode** (on any prose note, mapped in `obsidian_vimrc.md` alongside `gy` and `bob-cli-xs`'s `gb`): Opens the Prose Snapshot Sheet directly from anywhere in the note and restores caret/scroll on close.
3. **Pointer controls on the Prose Card:** `＋ Snapshot` button in the Snapshots cabinet header (and a subtle camera icon beside `§ numbered` on the Prose Card title bar when the note has 0 snapshots so first-time discovery is effortless).
4. **Command Palette / Command Mode:** `Bob: Snapshot prose note…`.

**Prose Snapshot Sheet mockup:**
```text
📸 Snapshot prose note · Why I built SASE
───────────────────────────────────────────────────────────────────────────
Mode
  (●) Proofread in Highlights  [Enter]
      Saves Markdown + creates PDF, ref note, and reading task
  ( ) Markdown only            [m]
      Saves Markdown copy only — instant, no PDF or reading task

Label (optional)
  [                                                                       ]

Preview (from bob prose snapshot -d -f json)
  Markdown   prose_snapshots/sase_blog_contents/sase_blog_contents_261213__v3.md
  Reference  ref/notes/sase_blog_contents_261213__v3.md  (same-day reread · v3)
  Task in    sase_blog_v1_draft  [Change: p]
  Content    ≈ 1,440 words · 15 sections · +184 words since v2 (14:55)
───────────────────────────────────────────────────────────────────────────
Enter snapshot · Shift+Enter markdown only · Tab/m toggle · p parent · Esc cancel
```

- **Buffer flush:** Automatically saves the active prose note before running the dry-run preview or snapshot write, so unsaved edits are never silently missed.
- **Unchanged guard:** When `source_sha256` equals the latest snapshot, shows a clear amber note (*"Unchanged since Dec 13 14:55 (v2)"*). If the latest snapshot was `markdown_only` and current mode is Full, clarifies that this will create a PDF-backed snapshot.
- **Execution feedback:**
  - `Markdown only` runs directly (~50 ms), closes the modal, refreshes the Snapshots cabinet immediately, and shows `✓ Snapshot saved · v3 (md only)`.
  - `Proofread in Highlights` delegates through `bob-command-mode`'s `api.commandMode.run` (non-blocking progress notice, full output pager on failure, automatic vault/cache invalidation on completion, toast with **Open PDF** and **Open Ref** action buttons!).
- **Close-key parity:** `Esc`, `q` (when not focused in the Label input), and `Ctrl+[` cancel cleanly (`decisions:q-and-ctrl-bracket-mirror-esc`).

#### 3. Frozen Snapshot Card & Built-in Diff Modal
- **Frozen Snapshot Card:** Opening any `prose_snapshots/**/*.md` file in desktop Live Preview or Reading view paints a quiet, muted top banner (using frontmatter `snapshot_of`, `captured`, `label`, `words`, `ref_note` — no `bob` spawn):
  ```text
  SNAPSHOT · Dec 13, 2026 · 14:55 · v2 · Frozen copy
  Why I built SASE                                  [↗ Live note] [Diff vs live] [Ref] [▤ PDF]
  "After friend review polish" · ≈ 1,400 words
  ```
  This makes it visually impossible to confuse an open snapshot tab with the live prose draft while keeping Obsidian's full reading, search, and Vim yank ergonomics intact.
- **Snapshot Diff Modal:** Pure JS line/word diff (LCS over paragraphs/lines) comparing the snapshot body against the live note body (or against the adjacent snapshot), with `j`/`k` hunk navigation, word-level highlight spans, `Esc`/`q`/`Ctrl+[` close, and a one-click **Open snapshot tab** button if Bryan wants to yank a full section.

---

### 5.5 Parallelism with `bob-cli-xs` (Prose Albums)

Bryan's note says: *"This work can run in parallel with the `bob-cli-x5` [`bob-cli-xs`] epic bead, as much as possible (but not more so)."*

Because `bob-cli-xs` keeps the prose note as one single author-owned Markdown file (`decisions:prose-albums-bind-one-authored-note`), there is **zero conceptual conflict** between Prose Albums and Prose Note Snapshots — in fact, taking a Markdown-only checkpoint right before `bob-cli-xs.13` retires the 71 arrow lines from `sase_blog_contents.md` is an immediate real-world win.

The exact concurrency boundary falls cleanly into two stages:

```mermaid
---
title: "Which snapshot phases run in parallel with bob-cli-xs?"
accTitle: "Parallelism and serialization boundary with bob-cli-xs"
accDescr: "bob-cli phases and new bob-plugins fragments run in parallel with bob-cli-xs; shared cabinet registry, vimrc, plugin deploy, and glossary updates wait for bob-cli-xs to land."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 185
---
flowchart TD
  subgraph PAR["Parallel with bob-cli-xs"]
    direction TB
    CLI["`**bob-cli phases**<br/>snapshot CLI, Prose PDF, RefRow, props contract`"]
    PLUG["`**New bob-plugins fragments**<br/>Cabinet, Snapshot Sheet, Diff, Frozen banner`"]
    CLI --> PLUG
  end
  XS["`**bob-cli-xs (Prose Albums)**<br/>Beats cabinet, gb key, glossary`"]
  subgraph SER["After bob-cli-xs lands"]
    direction TB
    WIRE["`**Shared wiring**<br/>Cabinet rank 58 and vimrc gs`"]
    DEPLOY["`**Build and deploy**<br/>npm run build + bob plugins sync`"]
    MEM["`**Memory and acceptance**<br/>Prose Card and Cabinet glossary`"]
    WIRE --> DEPLOY --> MEM
  end
  PLUG -->|"ready"| WIRE
  XS -.->|"landed"| WIRE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class CLI,PLUG focus
  class WIRE,DEPLOY,MEM outcome
  class XS muted
  style PAR fill:none,stroke:#3B78C2
  style SER fill:none,stroke:#2E7D4F
```

*Figure 2 (rendered with `@mermaid-js/mermaid-cli@12.0.0`, 538 × 992 px, fit 90.0%): Every `bob-cli` phase and every new `bob-plugins` fragment can develop and unit-test in parallel with `bob-cli-xs`. Converging arrows into Shared wiring mean both tracks must finish before editing shared registry/vimrc files, deploying `bob-ledger-tools`, and updating glossary memory.*

#### Exact file-level overlap map

| File / resource | `bob-cli-xs` phase | Prose Snapshots phase | Strategy |
| --- | --- | --- | --- |
| `src/native/prose/cli.rs` | `prose_cues` adds `cues` | Adds `snapshot`, `snapshots` | Trivial 6-line subcommand registration; all logic in new `src/native/prose/snapshots/` module. **Run in parallel.** |
| `src/native/props/editor_coverage.rs` | `prose_binding` adds `album.prose` | Upgrades `props.prose.*` | Disjoint rows in `CLASSIFICATIONS`. **Run in parallel.** |
| `src/native/highlights_ref/note_snapshot/` & `ref_library/row.rs` | Untouched | Adds `NoteKind::Prose`, footnote fix, `RefRow.source_note` | Zero overlap. **Run in parallel.** |
| New `bob-ledger-tools/src/` fragments | `241tl+` / Beats sheet fragments | Snapshot service, cabinet, modal, diff, frozen banner | Pick distinct fragment filenames and unit-test independently. **Run in parallel.** |
| `240wa-plugin-cabinet-model.js`, `240wn-plugin-cabinet-defaults.js`, `249n-plugin-prose-note-card-host.js`, `fragments.json` | `bob-cli-xs.7` (`beats_cabinet`) | Adds `snapshots` rank `58` + `=` routing | **Serialize after `bob-cli-xs.7` merges** to avoid fragment-manifest and `main.js` merge conflicts. |
| `~/bob/obsidian_vimrc.md` & `bob plugins sync` | `bob-cli-xs.10` (`gb`), `bob-cli-xs.7/.8/.9/.10/.11` deploys | Adds `gs`, deploys `bob-ledger-tools` | **Serialize deploy** (`bob plugins sync` protects against overwriting another checkout's deploy per `bob-plugins/AGENTS.md`). |
| `glossary:prose-card`, `glossary:cabinet` | `bob-cli-xs.13` (`finish`) | Adds `Snapshots` cabinet, `gs`, Prose `=` editor, `glossary:prose-snapshot` | **Serialize after `bob-cli-xs.13`** so memory updates compose cleanly. |

---

## 6. Risks, Guardrails & Open Decisions for Bryan

### Key risks & mitigations
1. **Obsidian `alwaysUpdateLinks: true` mutating links inside `prose_snapshots/`:** When a referenced note is renamed in Obsidian, Obsidian may still rewrite wikilinks inside `userIgnoreFilters` folders. *Mitigation:* `body_sha256` makes any post-freeze change visible (`edited: true`), and once `bob-cli-xs.13` removes the 71 arrow lines from `sase_blog_contents.md`, prose notes carry minimal internal wikilinks.
2. **Host-version skew on the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`):** An older `bob` on apollo or mac won't know `"prose_snapshots"` is in `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` until the train ships. *Mitigation:* Omitting `type: "[[prose]]"` and `parent:` from snapshot frontmatter guarantees older `bob` binaries and older plugins ignore snapshot files completely even before upgrade!
3. **Long XeLaTeX compile times (5–15 s) blocking Obsidian UI:** *Mitigation:* Full snapshots execute asynchronously via `bob-command-mode` (`api.commandMode.run`), closing the modal immediately and reporting completion via toast + targeted cabinet refresh; Markdown-only checkpoints finish synchronously in ~50 ms.
4. **Live-buffer staleness:** Taking a snapshot while edits sit unsaved in Obsidian would freeze stale bytes. *Mitigation:* Flush the active editor buffer before both the dry-run preview and the write.

### Three explicit decisions to confirm before planning
1. **Confirm "no ref task" semantics (Adjustment A1):** Is **`Markdown only` (`-m` / `Shift+Enter`, skipping `bob ref create` completely)** what you want for the non-default option? *(Alternative: if you also want a PDF filed into `lib/notes/` + `ref/notes/` with Highlights sync enabled but **no** `#task #ref` reading task, that is feasible via a `taskless: true` marker/branch, but touches `bob-cli`, `bob-plugins`, and `bob-mac-capture` and introduces a third reference-ownership model.)*
2. **Confirm `props_prose_contract_v1` scope (Adjustment A4):** Should this epic upgrade `=` on Prose Cards to the full typed `PROSE SETTINGS` contract (`Title`, `Summary`, `Lives under`, `Section numbers`, `Snapshots` action row — closing half of `prose-notebook-contracts`), or keep `=` lightweight and rely primarily on `gs` + the cabinet `＋ Snapshot` button + a small `Snapshot…` row? *(Recommendation: include `props_prose_contract_v1` — all four setting stages already exist in the Property Editor, so it is small and makes `=` deeply consistent with Ref Cards.)*
3. **Confirm naming & shortcut:** Directory name `prose_snapshots/` (matching `ref_history/`), cabinet rank `58` (above `Outline`), and Vim normal-mode shortcut `gs` (beside `gb` for Beats and `gy` for Copy chips).

---

## 7. Recommended Implementation Roadmap

1. **Phase 1 (`bob-cli`, parallel with `bob-cli-xs`):** Add `"prose_snapshots"` to `ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES`; add `RefRow.source_note`; add `NoteKind::Prose` PDF masthead (`PROSE` kicker + `summary:` dek + footnote preservation); implement `bob prose snapshot`, `bob prose snapshots`, and `bob prose snapshots diff` with unified stem allocation, auto-reread, `-m/--markdown-only`, and versioned JSON contracts.
2. **Phase 2 (`bob-cli`, parallel with `bob-cli-xs`):** Add `props_prose_contract_v1` (`NoteKind::Prose` settings contract + `Snapshots` virtual action row) and update `props/editor_coverage.rs`.
3. **Phase 3 (`bob-plugins`, parallel with `bob-cli-xs`):** Author new `bob-ledger-tools` fragments and unit tests for `proseSnapshotsReportService`, `Snapshots` derived cabinet provider, Prose Snapshot Sheet modal, Snapshot Diff modal, Frozen Snapshot Card banner, and `props_prose_contract_v1` `=` routing.
4. **Phase 4 (after `bob-cli-xs.7`/`.10` land):** Wire `snapshots` (rank `58`) into `240wa`/`240wn`, `=` routing in `249n`, `gs` in `~/bob/obsidian_vimrc.md`, `"prose_snapshots/"` in `~/bob/.obsidian/app.json`, build and deploy via `bob plugins sync`.
5. **Phase 5 (acceptance & memory, after `bob-cli-xs.13`):** Verify on the live vault (`sase_blog_contents.md` shows its 3 existing Dec 12–13 snapshots immediately; take one Markdown-only snapshot and one full snapshot; verify zero regressions on `bob prose list`, `@3` capture, `bob ref scan`, and `bob-cli-xs` Beats); update `glossary:prose-card`, `glossary:cabinet`, and add `glossary:prose-snapshot` + decision record if approved.
