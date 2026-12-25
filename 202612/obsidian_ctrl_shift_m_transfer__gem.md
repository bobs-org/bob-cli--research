# Unified Transfer Picker for Obsidian `Ctrl+Shift+M`

**Design research for `bob-cli-16l` (`bob.md#^better-ctrl-shift-m`), 25 December 2026.**

## 1. Executive Verdict

**Build it — as a unified, breadcrumb-and-sigil drill-down picker that upgrades `Ctrl+Shift+M` in place, keeping plain area/project moves on the fast local JS engine and delegating every merge/link destination to `bob task merge` through `bob-ledger-tools` (`api.taskMerge` v2).**

Three findings from the live vault and codebase govern the whole design:

1. **One mental model, zero penalty on the fast path.** Every destination decides its own verb — matching `bob-cli-152`'s core rule for `>`. Plain `Ctrl+Shift+M` → `dev` → `Enter` stays identical to today (instant, mobile-safe, no block ID needed). Same-file H2 migration — the workflow Bryan called out by name — drops to **one extra keystroke**: `Ctrl+Shift+M` → `#Ideas` → `Enter`.
2. **Obsidian's `metadataCache` replaces subprocess completion; `bob task merge` owns every merge write.** On the live vault, `bob capture-complete` on `> @` takes **568 ms** and `bob task merge --dry-run` takes **843–1094 ms**, whereas Obsidian already holds all 120 top-level destinations, 360 album records, frontmatter, emojis, and headings in memory (< 2 ms to filter). Browse in JS, preview/commit merges in `bob`.
3. **We caught a live bug in `bob task merge -s` and a 36.6% ID-less task reality.** First, `src/native/task_merge/command.rs:322` checks `is_quoted_literal(into_raw)` instead of `section`, so `-i bob -s "sase API"` mangles casing into `## Sase Api`, `-i bob -s "Future"` refuses near-duplicate, and `-i bob -s '"Future"'` writes literal quote characters (`## "Future"`). That must be fixed in `bob-cli` before Obsidian calls `-s`. Second, **262 of 716 open tasks (36.6%)** have no `^block-id`, while `bob task merge` requires one — so merges must seamlessly route ID-less tasks through the pre-filled **Mint-Confirm** stage with rollback on cancel or refusal.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

### Is this a good idea?

**Yes — strongly yes.** Right now Obsidian has an awkward split across gestures:

- `Ctrl+Shift+M` moves `#task` lines only to *another* area or open project's `## Tasks` — it explicitly excludes `sourcePath` (`240-cancel-and-lanes.js:660`) and hides notebooks, albums, records, prose notes, H2 sections, tasks, and drawers.
- Merging a task into another task from Obsidian requires `Ctrl+Shift+L` → pick task → `Ctrl+Enter` → type a merge label — and still cannot target a drawer, H2 section, notebook, record, or prose note.
- Migrating a task into an H2 section in the **same file** or another file forces Bryan out of Obsidian into Mac Capture, where 36.6% of open tasks first need a `^block-id` before `@note+id > @note#Section` can even name them.

Now that `bob-cli-152` has landed (`bob task merge` supports all 9 merge/link containers with 56 MG golden vectors, reading-task linking, checkbox-to-plain-bullet conversion, and schema-1 JSON), Obsidian can deliver full `>` parity **without** reimplementing a single line of merge semantics in JavaScript.

### Six traps a naive implementation would hit

| # | Trap | Measured / verified evidence | How this design prevents it |
| --- | --- | --- | --- |
| 1 | **Turning `Ctrl+Shift+M` into a raw capture text box** | `bob capture-complete` on `> @` takes **568 ms** cold; prose notes are absent from bare `> @` (only in `@3`); requires memorizing `@`/`+`/`/` syntax and breaks on mobile. | Browse natively over Obsidian's in-memory `metadataCache` (< 2 ms) while accepting Mac Capture sigils (`#`, `+`, `/`, optional `@`, `@1`–`@7`) as accelerator transitions. |
| 2 | **Calling `bob task merge -s` as-is for area/project H2 creation** | Verified live: `bob task merge -d -i bob -s "sase API" bob:better-ctrl-shift-m` produced `## Sase Api`; `-s '"Future"'` produced `## "Future"` (literal quotes!) because `command.rs:322` tests `is_quoted_literal(into_raw)`. | Ship a targeted `bob-cli` fix first so `-s` honors exact/quoted titles consistently across areas, projects, records, notebooks, and prose. |
| 3 | **Assuming tasks already have `^block-id`** | Live vault (`bob capture-complete "+"`): **454 with ID (63.4%), 262 without ID (36.6%)**. | Moves keep working with zero IDs; merges pre-check obvious refusals first, then run the pre-filled **Mint-Confirm** stage and roll back any minted ID if preview refuses or user cancels. |
| 4 | **Running `bob task merge --dry-run` on every keystroke** | Live vault: **843–1094 ms** per dry run (full vault scan for dependency graphs). | Never block typing/navigation; debounce dry-run preview (~180 ms) only on a complete highlighted merge destination, with generation tokens dropping stale responses (same pattern as `RefReparentPickerModal`). |
| 5 | **Treating "another file" as any Markdown file in the vault** | Live vault root contains **480 untyped `.md` files** (retired Zorg files, `tick_01..31`, `dash*.md`, `root.md`, `bank.md`, type definitions) vs **120 live typed Bob destinations** (`1` inbox, `18` areas, `50` open projects, `39` notebooks, `10` albums with `360` records, `2` prose notes). | Scope strictly to `>`'s supported note types (areas, open projects, notebooks, existing album records, prose). Refuse unsupported types with Bob's teaching message. |
| 6 | **Open-editor desync & incomplete Undo preimages** | `bob task merge` reads/writes disk. Existing `429a-relation-merge-commit.js:488` only snapshots `sources` + `into`, missing repointed dependents, daily note, and album index. | Reuse `refReparentPickerFindViewConflict` / `SaveViews` / `RefreshOpenViews` (saving open editors before spawn, reloading safely without polluting editor undo), and capture preimages for every path preview reports (`sources`, `into`, `repaired_files`, daily note, album index). |

### Explicit Adjustments to the Original Requirements

| # | Adjustment | Rationale |
| --- | --- | --- |
| **A1** | **Give same-file H2 migration a 1-keystroke fast path (`#`) AND a pinned `This note` row.** | Directly serves Bryan's highlighted use case ("in another (or the same) file"). Today `sourcePath` is excluded; pinning `This note` + making leading `#` lock onto `sourcePath` turns same-file H2 migration into `Ctrl+Shift+M` → `#Section` → `Enter`. |
| **A2** | **Scope "another file" to `>`'s exact supported note types** (areas, open projects, notebooks, existing records, prose notes) — **not** untyped notes, references, daily notes, or creating new records. | Resolves the open question deferred from `bob-cli-152`. Keeps the picker free of 480 legacy Zorg/system files and keeps 100% parity with `bob task merge` (`merge_note_unsupported`) and `decisions:vault-root-is-path-canonical` / `decisions:bank-hub-is-path-canonical-never-area`. |
| **A3** | **Add `Shift+Enter` ("apply and stay in place")** alongside `Enter` ("apply and jump to destination"). | Mirrors `Alt+N`'s established `↵` / `⇧↵` convention (`docs/bob-navigation-hotkeys.md`). Essential when triaging a backlog and tossing several tasks into different sections or notebooks without jumping tabs each time. |
| **A4** | **Allow `Ctrl+Shift+M` on open `^prj` tasks (including book project reading tasks) and closed reading tasks in merge/link-only mode.** | Today `discoverMovableObsidianTaskTargets` blocks `^prj`, and bare moves cannot move `^prj` or closed tasks. Allowing merge/link destinations on `^prj` lets Bryan link a book project's reading task into a record/notebook/section (and merge an empty `^prj`), while `bob task merge` enforces `merge_project_open_work`. |
| **A5** | **Keep `Ctrl+Shift+M`'s Pomodoro bullet/entry move and reference managed-embed reparent dispatchers untouched, and keep `InboxRoutePickerModal` area/project-only.** | Pomodoro moves operate on ledger sessions, managed embeds reparent references (`decisions:reference-parent-is-projected-eagerly`), and inbox routing (`Space`/`Alt+N`/`Ctrl+Shift+Enter`) routes an *active* task to a task home before applying a task action — merging it into a note would contradict the pending action. |
| **A6** | **Include direct record matches at Stage 0 once the query has ≥ 2 characters** (below top-level notes under a `RECORDS` divider), in addition to album drill-down (`question/` or `Enter` on `❓ Questions`). | Empty Stage 0 stays clean (120 rows, zero 360-record flood), album drill-down matches `> @album/`, and typing a known record name (`disk_life`, `hanoi`) reaches it in one step. |
| **A7** | **Keep plain area/project moves on the local JS move engine; route only merges/links through `bob task merge`.** | Preserves Obsidian Mobile support for moves, instant latency, ID-less task moves, and blocked-project lane promotion + Today link pruning (which `bob task move` explicitly defers to `Ctrl+Shift+M` in `docs/task-move.md`). |
| **A8** | **Fix `bob task merge -s` exact-title handling in `bob-cli` (and add additive `inserted_line` to JSON output) as Phase 0.** | Fixes the live quoting/casing bug we caught on `bob.md` and lets Obsidian land the cursor on the exact newly written bullet (including top-level notebook notes where `target.line` is currently `null`). |

---

## 3. Options Considered

| Criterion | **Option A (Recommended): Unified Breadcrumb + Sigil Drill-Down Picker** | **Option B: Mini-Capture Text Bar (`bob capture-complete` + `bob capture`)** | **Option C: Action-First Menu or Separate Merge Hotkey** |
| --- | --- | --- | --- |
| **Fast path (`Move` to area/project)** | **Zero change**: `Ctrl+Shift+M` → `dev` → `↵` (< 2 ms filter, JS move) | Degraded: 568 ms cold completion lag; breaks plain note filtering | Degraded: extra upfront choice ("Move vs Merge into H2 vs …") or a second hotkey to remember |
| **Same-file H2 migration** | **3 keystrokes**: `Ctrl+Shift+M` → `#Ideas` → `↵` (or `↵` on pinned `This note`) | Requires typing `@bob#Ideas` (must remember current note's route stem) | Extra menu step before picking H2 |
| **Full `>` destination parity** | **100%** (all 10 destination shapes, reading links, checkbox conversion, offers) | **95%** (bare `> @` omits prose notes unless `@3` is used; `> +` drops 262 ID-less tasks) | Partial or fragmented across 2+ modals |
| **Discoverability & beauty** | Native Obsidian `bob-cnp-*` modal, kind badges, consequence pills, breadcrumbs, live preview strip | Raw DSL syntax bar; poor discoverability in Obsidian | Cluttered action menu; violates "destination decides the verb" |
| **Mobile & offline resilience** | Plain moves work on mobile; merges fail cleanly with `⤵ merging needs the desktop app` | Completely dead on mobile (no `bob` binary) | Splits mobile/desktop affordances awkwardly |
| **Implementation complexity** | Moderate, clean modular split across `bob-cli` (tiny fix), `bob-ledger-tools` (`api.taskMerge` v2), `bob-navigation-hotkeys` | High: duplicates Mac Capture's tokenizer/completion state machine inside Obsidian | Low upfront, high long-term UX debt |

**Why Option A wins decisively:** It honors Bob's foundational principle from `bob-cli-152` — *"the destination decides the verb"* — while meeting Obsidian users where they live (fast in-memory fuzzy filtering, rich badges, zero modal churn) AND rewarding Mac Capture muscle memory (`#`, `+`, `/`, optional `@`, `@1`–`@7`).

---

## 4. Complete Feature Parity Matrix (`>` Capture → `Ctrl+Shift+M`)

Every valid `>` transfer destination in `docs/capture.md` and `docs/task-merge.md` maps cleanly into the upgraded picker:

| # | `>` Capture syntax | `Ctrl+Shift+M` path (fast / visual) | Verb & engine | Creates missing? | Same note? |
| --- | --- | --- | --- | --- | --- |
| 1 | `> @area` / `> @project` | Type `dev` → `↵` | `↪ Move` (JS engine) | `## Tasks` on area | Refused (`already here`) |
| 2 | `> @area#section` / `> @project#section` | Same file: `#Ideas` → `↵` (or `↵` on `This note`). Other file: `dev#Ideas` → `↵` (or `dev` → `⇥` → `Ideas` → `↵`) | `⤵ Merge` / `🔗 Link` (`bob task merge -i note -s …`) | Yes (`## Ideas`) | **Yes (1-key `#` fast path)** |
| 3 | `> @area+id` / `> +query` | Vault-wide: `+upgrade` → `↵` (same-note tasks ranked first). Scoped: `dev+upgrade` → `↵` | `⤵ Merge` as req (`bob task merge -i note:id`) | N/A | **Yes** |
| 4 | `> @area+id#drawer` | In Task stage: highlight task → `⇥` → type drawer → `↵` | `⤵ Merge` into drawer (`bob task merge -i note:id -D …`) | Yes (`- **Drawer**`, or H2 on `^prj`) | **Yes** |
| 5 | `> @album/record` | Type `question/` → pick record → `↵` (or type `disk_life` directly at Stage 0 → `↵`) | `⤵ Merge` / `🔗 Link` into `## Notes` (`bob task merge -i album/rec`) | Yes (`## Notes`) | N/A |
| 6 | `> @album/record#section` | Highlight record (inside album or direct match) → `#` or `⇥` → pick/type H2 → `↵` | `⤵ Merge` / `🔗 Link` into H2 (`bob task merge -i album/rec -s …`) | Yes (`## Section`) | N/A |
| 7 | `> @notebook` | Type `about_abby` → `↵` | `⤵ Merge` / `🔗 Link` at top level (`bob task merge -i nb`) | N/A | N/A |
| 8 | `> @notebook#section` | `about_abby#Health` → `↵` (or `about_abby` → `⇥` → pick/type H2 → `↵`) | `⤵ Merge` / `🔗 Link` in H2 (`bob task merge -i nb -s …`) | Yes (`## Section`) | N/A |
| 9 | `> @notebook+note` | `about_abby+` → pick `^id` note bullet → `↵` | `⤵ Merge` / `🔗 Link` beneath note (`bob task merge -i nb:id`) | N/A | N/A |
| 10 | `> @prose#section` | `sase_blog_contents` → `↵` (or `#`/`⇥`) → pick/type heading → `↵` | `⤵ Merge` / `🔗 Link` in section (`bob task merge -i prose -s …`) | Yes (`## Section`) | N/A |

**What stays intentionally out of scope:**
- **`<` (merge into a brand-new task):** `<` is a capture-creation gesture, not a transfer of an existing Obsidian task into an existing place.
- **Creating a brand-new record (`@album/^new`):** Explicitly refused by `>` (`merge_creates_no_record`) because a task has no album schema fields.
- **Closed task targets:** Merge targets stay Open-only (consistent with `decisions:task-pickers-toggle-closed-with-cmd-x` and `>`'s `merge_target_closed`).

---

## 5. Interaction Design (Intuitive & Keyboard-First)

### Stage & Keystroke Rules

| Stage | Breadcrumb | `↵` (Enter) | `⇧↵` (Shift+Enter) | `#` | `+` | `/` | `⇥` (Tab) | `⌫` (empty) / `Esc` / `⌃[` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **0 · Notes & Places** | *(none)* | Primary action (Move for other area/proj; Merge for notebook / direct record; **drill in** for `This note`, album, prose) | Same primary action, **stay in place** (drills in if no direct action) | Empty query → **`This note › ##`**. Non-empty → lock highlighted note → **`Note › ##`** | Empty query → **Vault tasks** (same-note first). Non-empty → lock highlighted area/proj/notebook → **Tasks / Notes** | On album (or `album/` typed) → **`Album › Records`**; else literal path filter | Drill into highlighted row (`This note`/area/proj/nb/prose/record → **`## Sections`**; album → **`Records`**) | Close picker (`q` also closes when focus is outside text input per `decisions:q-and-ctrl-bracket-mirror-esc`) |
| **1a · Album Records** | `❓ Questions ›` | Merge/Link into record's `## Notes` | Same, **stay in place** | Lock highlighted record → **`Record › ##`** | Literal | Literal | Lock highlighted record → **`Record › ##`** | Pop to Stage 0 |
| **1b · Sections (`##`)** | `bob › ##` (or `❓ disk_life › ##`) | Merge/Link into highlighted section or **`＋ Create ## …`** | Same, **stay in place** | Literal (allows `Sprint #3`) | Literal (allows `C++`) | Literal (allows `Q&A / Notes`) | No-op (leaf stage) | Pop to parent stage |
| **1c · Tasks / NB Notes** | `All tasks ›` or `dev › +` or `📓 lab › +` | Merge into highlighted task (as req) or beneath notebook note | Same, **stay in place** | Literal (allows filtering `#ref`, `#agent` tags!) | Literal (allows `C++`) | Literal | On task → **`Task › Drawers`** (or `H2 sections` on `^prj`); no-op on notebook note | Pop to Stage 0 |
| **2 · Task Drawers** | `dev › ^upgrade ›` | Merge into highlighted drawer or **`＋ Create drawer …`** | Same, **stay in place** | Literal | Literal | Literal | No-op (leaf stage) | Pop to Task stage |

### Subtleties That Make It Feel Effortless

1. **Optional `@` and `@1`–`@7` Route Scope Filters at Stage 0:**
   - Leading `@` is silently accepted so Mac Capture habits (`@dev#ideas`, `@question/disk`, `@lab+note`) work verbatim without zeroing results.
   - Typing `@1`–`@7` reads Bryan's `capture.route_scopes` from `sharedConfigSnapshot` (`011-shared-config-snapshot-twin.js`) and narrows Stage 0 to that exact configured scope (`@1` Albums, `@2` Notebooks, `@3` Prose, `@4` Leaf projects, `@5` Root notes, `@6` Projects, `@7` Areas), rendering a quiet scope chip (`2 · Notebooks`) beside the input.
2. **Smart Ranking at Stage 0:**
   - **Empty query:** (1) **`This note`** pinned first (when source is an area/project/inbox), with badge `this note` and hint `# section · + task ›`; (2) Recent transfer destinations (session-local MRU, up to 3); (3) Areas & open projects (alphabetical, keeping existing move muscle memory near the top); (4) Notebooks; (5) Albums; (6) Prose notes.
   - **Non-empty query:** Tiered ranking identical to `parentQueryMatchTier` (`208-parent-note-picker-model.js`: exact stem → prefix → word-start → substring → title/alias match → path → fuzzy). Once query length ≥ 2, matching **album records** (up to 10, ranked by title/stem) appear under a compact `RECORDS` section header so you can jump straight to a record without picking its album first.
3. **Section Creation & Near-Duplicate Guard in Stage 1b (`Sections ##`):**
   - Lists every eligible non-structural heading of the target note in document order (mirroring `NoteSections` in `bob-cli`: excludes `## Tasks`, status headings, and Bob-owned catalog/structural headings on areas/projects; excludes H1 title on prose; pins `## Notes` first on records).
   - While typing a query that does **not** exact-match an existing heading:
     - If the typed name is a **reserved/structural heading** (e.g., `Tasks`, `Areas`, `Pomodoros`), show a muted disabled warning row (`Tasks is a reserved heading`).
     - If the typed name is a **near-duplicate** of an existing heading (strict prefix or edit distance 1, e.g., `Future` when `## Future Work` exists), keep `## Future Work` highlighted at rank 1 AND place **`＋ Create ## "Future"`** *below* it with a quiet amber cue (`similar to ## Future Work — exact title`) so accidental typos pick the existing section while deliberate short titles remain creatable with exact spelling (using the fixed `-s` exact path!).
     - Otherwise, show **`＋ Create ## <Typed>`** with a `New` capsule, preselected when zero existing sections match! Typing `Future Work` preserves exact casing; typing lowercase `future work` displays the Title Case preview (`## Future Work`, or exact if quoted `"future work"`), matching `bob task merge` so the preview never lies!
4. **Drawer Creation in Stage 2 (`Task Drawers`):**
   - Lists the target task's existing bold drawers (`- **Name**`) in document order (using `693a-task-drawers-twin.js`), followed by **`Notes`** (if not present yet), and **`＋ Create drawer “<Typed>”`** when typing a new name (refusing reserved names like `Work Log`, `Depends On`, `Tasks`). On a `^prj` target task, Stage 2 lists the project's eligible H2 sections (matching `bob task merge -i proj:prj -D …`).
5. **Reading-Task Adaptation Everywhere:**
   - When **every** selected source is a reading task (`parseTaskMoveReadingTaskLine` or legacy `^ref` tracker):
     - Area/project bare rows keep `↪ move` (with `📖 ref follows` in subtitle, as today).
     - Every section, record, notebook, and prose row changes its consequence pill from `⤵ becomes a note` to **`🔗 link`** (teal/accent) and the footer Enter hint reads **`↵ link`** instead of `↵ merge`!
     - Task and task-drawer rows stay **`⤵ merge`** (purple), accurately reflecting `docs/task-merge.md` §1 ("every reading sent to a task or drawer merges and cancels it").
6. **Counted `N<Ctrl+Shift+M>` Batch Support:**
   - Works across **all** destinations (`bob task merge` accepts multiple source locators in typed order!).
   - For merges of ≥ 2 tasks (or a merge with warnings), matches `429a-relation-merge-commit.js`: displays a two-step confirm banner in the preview strip (`⤵ Merges 3 tasks into bob.md › Future Work — ↵ again to confirm`) once dry-run resolves, preventing accidental mass cancellation.

---

## 6. Visual Design (Beautiful & Native to `bob-cnp-*`)

Built directly on `bob-navigation-hotkeys`'s existing `.bob-cnp-modal` CSS token system (light/dark + community-theme native), sharing color semantics with Mac Capture's `CaptureTransferCardView` (`bob-mac-capture/docs/capture-transfers.md`):

- **Semantic verb accents:**
  - **Move (`↪`):** `--interactive-accent` (blue/theme accent) — matches existing `Ctrl+Shift+M` and Mac Capture move cards.
  - **Merge (`⤵`):** `--color-purple` (`color-mix(in srgb, var(--color-purple) 14%, transparent)`) — matches `Ctrl+Shift+L` merge strip and Mac Capture purple merge cards.
  - **Link reading (`🔗`):** `--color-cyan` / `--color-teal` — visually distinct so Bryan sees at a glance that a reading task will stay open!
  - **New section / drawer (`New`):** compact `--color-pink` or `--color-green` capsule (`New`), mirroring Mac Capture's `New` section capsule.
- **New `PROSE_PRESENTATION` badge** added alongside `AREA_PRESENTATION`, `NOTEBOOK_PRESENTATION`, `ALBUM_PRESENTATION`, `RECORD_PRESENTATION` in `010-requires-and-config.js` / `190-summary-modals.js` (`icon: "scroll-text"`, `emoji: "✍️"` or `"📝"`, `label: "Prose"`, `variant: "prose"`). Album rows render their own frontmatter `emoji` (`❓`, `🍽️`, `🧭`, `📇`, etc.) instead of a generic icon!

### Visual Mockups

#### Stage 0 — Notes & Places (opened from `bob.md` on task `^better-ctrl-shift-m`)

```text
╭──────────────────────────────────────────────────────────────────────────────╮
│  [↪]  Move or merge task                                                     │
│       Add support to <ctrl+shift+m>… · bob.md · 1 task · 2 notes             │
│                                                                              │
│  [🔍] Filter notes, or type # section · + task · @1-7 scope…                 │
├──────────────────────────────────────────────────────────────────────────────┤
│ ▸ [📄] bob                           [this note]          # section · + task ›│
│   [🧭] dev                           [🧭 Area]                      ↪ move   │
│   [📋] sase                          [🚧 WIP]                       ↪ move   │
│   [📓] about_abby                    [📓 Notebook]         ⤵ becomes a note  │
│   [❓] Questions                     [Album · 5]             pick a record › │
│   [✍️] Why I built SASE              [Prose]                pick a section › │
├──────────────────────────────────────────────────────────────────────────────┤
│  Press # or ↵ to pick or create an H2 section in bob.md, or + for a task     │
├──────────────────────────────────────────────────────────────────────────────┤
│  ↑↓ navigate · ↵ move/open · ⇧↵ stay · # section · + task · ⇥ inside · esc  │
╰──────────────────────────────────────────────────────────────────────────────╯
```

#### Stage 1b — Same-File H2 Section Drill-Down (after typing `#Ideas`)

```text
╭──────────────────────────────────────────────────────────────────────────────╮
│  [⤵]  Merge into section                                                     │
│       Add support to <ctrl+shift+m>… · bob.md · 1 task · 2 notes             │
│                                                                              │
│  [🔍] [ bob › ## ] Ideas                                                     │
├──────────────────────────────────────────────────────────────────────────────┤
│ ▸ [＋] Create ## Ideas               [New]                 ⤵ becomes a note  │
│   [§]  Future Work                   bob.md · line 1013    ⤵ becomes a note  │
├──────────────────────────────────────────────────────────────────────────────┤
│  ⤵ Merges “Add support to <ctrl+shift+m>…” into bob.md › ## Ideas (New)      │
│    copies 2 notes · cancels source                                           │
├──────────────────────────────────────────────────────────────────────────────┤
│  ↵ merge & jump · ⇧↵ merge & stay · ⌫ back to notes · esc cancel            │
╰──────────────────────────────────────────────────────────────────────────────╯
```

#### Stage 1a — Album Record Drill-Down for a Reading Task (`#ref`)

```text
╭──────────────────────────────────────────────────────────────────────────────╮
│  [🔗]  Link reading in record                                                │
│       How long until athena's root disk fails? · stays Ready                 │
│                                                                              │
│  [🔍] [ ❓ Questions › / ] root disk                                         │
├──────────────────────────────────────────────────────────────────────────────┤
│ ▸ [❓] How much longer until athena's root disk fails?     🔗 link · ## Notes│
│        question/how_much_longer_…                                            │
├──────────────────────────────────────────────────────────────────────────────┤
│  🔗 Links reading in ❓ How much longer… › ## Notes · task stays Ready       │
│     2 notes stay with reading task                                           │
├──────────────────────────────────────────────────────────────────────────────┤
│  ↵ link & jump · ⇧↵ link & stay · # section · ⌫ back · esc cancel           │
╰──────────────────────────────────────────────────────────────────────────────╯
```

Notice how the **header icon and accent shift live** with the highlighted row's verb (`↪` accent for move, `⤵` purple for merge, `🔗` teal for link), and the **bottom consequence strip** sits directly above the footer hints (same slot as `bob-pnp-preview` / `relationConsequenceStrip`), smoothly transitioning from `⤵ checking with bob…` to Bob's exact preview sentences (or a clear red refusal callout if the source has open dependents, open subtasks, or a SASE recipe conflict!).

---

## 7. Reliability & Technical Architecture

### Execution Split & Guarded Commit Pipeline

**Reader question:** *How does `Ctrl+Shift+M` split Move and Merge execution safely across desktop, mobile, ID-less tasks, and open editors?*

```mermaid
---
title: "How does Ctrl+Shift+M split Move and Merge execution?"
accTitle: "Ctrl+Shift+M move and merge execution pipeline"
accDescr: "Bare area and open project moves run on the local JavaScript move engine on desktop and mobile; all other destinations run on desktop through bob task merge with optional block-ID confirmation, saved open views, dry-run preview, guarded apply, and editor refresh."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  PICK["`**Destination Chosen**<br/>Enter jumps; Shift+Enter stays`"]
  Q_KIND{{"`**Bare area or<br/>open project?**`"}}
  JS_MOVE["`**Local JS Move**<br/>Desktop & mobile;<br/>no block ID needed`"]
  Q_DESK{{"`**Desktop app?**`"}}
  MOB_REF["`**Stop: Mobile Notice**<br/>Needs desktop app`"]
  Q_ID{{"`**Missing block ID?**`"}}
  MINT["`**Mint-Confirm Stage**<br/>Pre-filled ID; rollback`"]
  SAVE["`**Save Open Views**<br/>Check conflicts & snapshot`"]
  DRY["`**Dry-Run Preview**<br/>bob task merge --dry-run`"]
  APPLY["`**Guarded Apply**<br/>bob task merge -o`"]
  FINISH["`**Refresh & Settle**<br/>Reload views, Undo,<br/>jump or stay, park walk`"]

  PICK --> Q_KIND
  Q_KIND ==>|"Yes (move)"| JS_MOVE
  Q_KIND -->|"No (merge/link)"| Q_DESK
  Q_DESK -.->|"No (stop)"| MOB_REF
  Q_DESK -->|"Yes"| Q_ID
  Q_ID -.->|"Yes (37%)"| MINT
  MINT --> SAVE
  Q_ID -->|"No"| SAVE
  SAVE --> DRY
  DRY -->|"Confirm / offers"| APPLY
  APPLY --> FINISH
  JS_MOVE --> FINISH

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class PICK,JS_MOVE,MINT,SAVE,DRY,APPLY,MOB_REF focus
  class Q_KIND,Q_DESK,Q_ID decision
  class FINISH outcome
```

*Caption: Bare area and open project moves take the local JavaScript move engine (offline and mobile-safe), while all merge and link destinations route on desktop through `bob task merge` with Mint-Confirm, open-view protection, and dry-run verification; either path converges on Refresh & Settle. (Rendered with `@mermaid-js/mermaid-cli@12.0.0`, 658.7 × 1084 px, 82.4% PDF fit.)*

### Component-by-Component Engineering Contract

#### 1. `bob-cli` Prerequisite Fixes (Small, High-Leverage)

- **Fix `-s` exact-title bug (`src/native/task_merge/command.rs:322` & `containers.rs`):**
  - Bug verified live: `command.rs:322` evaluates `let exact = is_quoted_literal(into_raw);` (checking the note name instead of `section`), and `section_container` never strips outer quotes via `literal_selector`.
  - Fix: Call `literal_selector` on `section` for **all** note kinds (matching `note_place.rs:126` and `docs/task-merge.md`), or add `--exact-section` / quote-stripping consistently so `-i bob -s '"sase API"'` creates `## sase API` (exact casing, no literal quotes, skips near-duplicate) while `-i bob -s "sase API"` uses strict slug/near-duplicate resolution and Title Case. Add regression tests for area/project `-s '"Exact"'` and near-duplicate override in `tests/cli/task_merge.rs`.
- **Optional additive `inserted_line` on `MergeTargetDescriptor` (`src/native/task_merge/types.rs` + `plan.rs`):**
  - `target.line` currently points to the `## Heading` line for sections, the target task line for tasks/drawers, and is `null` for top-level notebook merges (`note_kind: "notebook"`, `kind: "notebook"`).
  - Adding `#[serde(skip_serializing_if = "Option::is_none")] pub(crate) inserted_line: Option<usize>` (1-based post-merge line of the first inserted bullet/requirement, already computed in `merge_line_origins`!) lets Obsidian jump straight to the newly written bullet in every container — including top-level notebooks — without a brittle text heuristic.

#### 2. `bob-ledger-tools` — Upgrade `api.taskMerge` to v2 (Additive & Backwards-Compatible)

Extend `plugins/bob-ledger-tools/src/174-plugin-task-merge-api.js`:

- Bump `TASK_MERGE_API_VERSION` to `2` while keeping v1 calls (`into = { path, blockId }`) 100% compatible for `Ctrl+Shift+L`.
- Accept typed destination descriptors in `into`:
  - `{ kind: "task", path, blockId }` → `-i <note>:<blockId>`
  - `{ kind: "drawer", path, blockId, drawer }` → `-i <note>:<blockId> -D <drawer>`
  - `{ kind: "section", path, section, exact }` → `-i <note> -s <exact ? '"section"' : section>`
  - `{ kind: "record", path }` → `-i <album>/<stem>`
  - `{ kind: "notebook", path }` → `-i <notebook>`
  - `{ kind: "note_bullet", path, blockId }` → `-i <notebook>:<blockId>`
- Always place `--` before positional source locators so a note starting with `-` can never parse as a flag.
- Guard `-D` / `-s` values starting with `-` using `--drawer=<title>` / `--section=<title>` (same safe pattern as `notebooksCreateArgs` in `175-plugin-notebooks-api.js:76`).

#### 3. `bob-navigation-hotkeys` — Picker, Preview, Mint-Confirm, Commit & Settle

- **Pure destination & stage model** (new fragment, e.g. `252-task-transfer-model.js`):
  - Classifies every vault note via `metadataCache` frontmatter (`area`, open `project`, `notebook`, `album`, `record`, `prose`), extracting album emojis, notebook/record/prose titles, headings (reusing `693a-task-drawers-twin.js` reserved/structural heading guards), and task/notebook-note bullets.
  - Pure stage stack (`root` → `records` | `sections` | `tasks` | `note_bullets` → `drawers`), sigil transitions (`#`, `+`, `/`, `@1`–`@7`), ranking, and consequence badge resolution (`↪ move`, `⤵ becomes a note`, `⤵ merge`, `🔗 link`, `pick a record ›`, `pick a section ›`, `already here`).
- **Debounced dry-run preview (non-blocking):**
  - When a complete merge/link destination is highlighted AND all required block IDs already exist AND desktop `api.taskMerge` v2 is available:
    - Wait ~180 ms (debounced, cancellable via generation token, never blocking `↑`/`↓`/typing/Enter).
    - If open source/target buffers are unmodified vs disk (or after saving cleanly), call `api.taskMerge.preview(sources, dest)`. Note: **do NOT auto-save open buffers during passive hover/navigation** — save only on explicit `Enter`/`Shift+Enter`! If a buffer has unsaved edits, show a crisp local summary (`⤵ Merge 1 task into bob.md › ## Ideas (New) · ↵ saves & previews`) and run save → dry-run → apply on `Enter`. That guarantees zero surprise disk writes from merely arrowing over rows!
- **Safe Mint-Confirm with Rollback (for the 36.6% ID-less tasks):**
  1. Before minting, run lightweight local pre-checks (e.g., ordinary closed task, recurring task, open subtasks, target-is-source, desktop-only check) so we never ask for a block ID on an obviously invalid merge.
  2. If any source task, target task, or target notebook note lacks a `^block-id`, open the shared pre-filled **New block ID** confirm stage (`402-picker-mint-confirm.js`) — one `Enter` accepts the smart mint.
  3. Snapshot pre-mint contents of every note that receives a minted ID. Write minted IDs, save open editors, and run `bob task merge --dry-run`.
  4. **If dry-run refuses** (e.g., `merge_section_has_dependents`, `merge_dependency_cycle`, `merge_sase_block_conflict`) or **the user cancels** the confirm banner / offer picker: **automatically restore the pre-mint snapshots** (guarded by exact postimage match) so a refused merge leaves the vault 100% untouched!
- **Today Offer Picker & Complete Guarded Undo:**
  - If dry-run returns `offers[]` (when a merged source lost a live Today Pomodoro link and target T can take its slot), present the existing `SuccessorOfferPickerModal` (`taskMergeOfferPickerModel` in `429a-relation-merge-commit.js`) and pass selected picks as `-p`.
  - Before live `bob task merge -o`, check view conflicts (`refReparentPickerFindViewConflict`), save all affected views (`sources`, `into`, plus every path in preview's `repaired_files`, daily note, and album note), snapshot open views, and read preimages for every affected path.
  - After live apply succeeds: refresh open views guarded by snapshots (`refReparentPickerRefreshOpenViews`, keeping `182-reload-history.js` clean), trigger `bob-ledger-tools` refresh events (`TODAY_RELOAD_EVENT`, plan blocks, property cards), and show **`showGuardedUndoNotice`** with `"Undo merge"` (or `"Undo link"` for readings) backed by ALL `report.applied_paths`!
- **Cursor Landing, `Ctrl+O` Jump History, & `]s` Review Walk:**
  - **`Enter` (default):** Focus `target.path` at `target.inserted_line ?? target.line` via `focusTaskAnchor`, recording a `Ctrl+O` jump back to the source task (so `Ctrl+O` returns to the source tombstone / reading task, and `Ctrl+I` jumps forward again).
  - **`Shift+Enter`:** Stay on the current note and cursor position (refreshed cleanly in place).
  - **Review walk (`decisions:task-move-never-advances-the-walk`):**
    - On a Move or Merge from a `]s` landing: **never advance**; park the walk on the source task's neighbour via `parkReviewWalkAfterMove` before focusing the destination.
    - On a **Linked Reading** from a `]s` landing: the reading task stayed **open** and unanswered, so do **not** mark it answered or exclude it from the walk queue — simply clear the active landing if jumping away, so the next `]s` returns cleanly to the still-open reading task.

---

## 8. Governing Decisions Checked

| Decision | How this design obeys it |
| --- | --- |
| `decisions:task-move-never-advances-the-walk` | `Ctrl+Shift+M` never advances `]s` — moves and merges park the walk; linked readings remain open/unanswered. |
| `decisions:reference-parent-is-projected-eagerly` | Bare moves of reading tasks stay on the JS move twin with eager `parent:` + embed projection; managed embeds keep `openRefReparentFromManagedEmbed`. |
| `decisions:notebook-routes-write-notes` | Notebooks receive plain stamped notes (top-level, section, or beneath `^id`), never checkboxes. |
| `decisions:record-section-bullets-select-record-h2s` | Record section drill-down and creation follow the exact record H2 resolver in `bob task merge`. |
| `decisions:prose-notes-are-owned-prose` | Prose notes require a section (`pick a section ›`), never bare tasks, and `bob task merge` writes plain bullets. |
| `decisions:drawers-keep-their-names` | Task drawer stage recognizes only bold headers (`693a-task-drawers-twin.js`) and preserves verbatim spelling. |
| `decisions:q-and-ctrl-bracket-mirror-esc` | `Esc`, `Ctrl+[`, and non-text-focus `q` back out one breadcrumb stage at a time and close from Stage 0. |
| `decisions:route-scopes-cover-task-homes` | Optional `@1`–`@7` filter prefix in Stage 0 reads the same `capture.route_scopes` config without altering bare typing. |
| `decisions:task-pickers-toggle-closed-with-cmd-x` | Merge task targets remain Open-only (closed tasks refuse `merge_target_closed`), matching Mac Capture `+` / `>`. |
| `decisions:vault-root-is-path-canonical` & `decisions:bank-hub-is-path-canonical-never-area` | `root.md` and `bank.md` never appear as move or merge destinations. |
| `decisions:questions-file-before-done` | Question-answer adoption and question-task typing remain owned by `bob task merge` and the existing move question-pin helper. |
| `decisions:bob-cli-releases-ride-a-daily-train` | Phase 0 `bob-cli` fix lands cleanly without touching `Cargo.toml` / `CHANGELOG.md` (additive `inserted_line` is non-breaking). |

---

## 9. Recommended Implementation Roadmap

1. **Phase 0 — `bob-cli` (small, ship first):**
   - Fix `src/native/task_merge/command.rs:322` so `-s` exact quoting works consistently for area/project sections (matching records, notebooks, and prose) and add CLI tests in `tests/cli/task_merge.rs`.
   - Add optional `inserted_line` (1-based) to `MergeTargetDescriptor` in `bob task merge -f json` so Obsidian lands precisely on the inserted bullet in every container (including bare notebooks).
2. **Phase 1 — `bob-ledger-tools` (`api.taskMerge` v2):**
   - Extend `174-plugin-task-merge-api.js` to accept typed `into` descriptors (`task`, `drawer`, `section`, `record`, `notebook`, `note_bullet`), guard `--section=` / `--drawer=` / `--`, and preserve full v1 compatibility for `Ctrl+Shift+L`.
   - Add unit tests covering argv construction and JSON decode for `linked`, `note_kind`, `created`, `inserted_line`, and refusals.
3. **Phase 2 — `bob-navigation-hotkeys` (Transfer Picker Model & UI):**
   - Add `PROSE_PRESENTATION` and album emoji rendering to typed note rows.
   - Build the pure Transfer Picker stage/filter/ranking/sigil model (`#`, `+`, `/`, `⇥`, `@1`–`@7`, pinned `This note`, direct record search at ≥ 2 chars, section/drawer creation & near-duplicate guard).
   - Upgrade `TaskMoveDestinationPickerModal` with breadcrumb chip, verb-colored header/pills (`↪` / `⤵` / `🔗` / `New`), debounced read-only preview strip (never auto-saving on hover), `Esc`/`Ctrl+[`/`q` layered back-out, and `Enter` / `Shift+Enter` footer hints.
   - Allow `^prj` and closed reading-task sources in merge/link-only mode.
4. **Phase 3 — `bob-navigation-hotkeys` (Guarded Commit, Mint-Confirm, Undo, Docs & Sync):**
   - Wire bare area/project moves to existing `planAndWriteTaskMoveFiles` and all merge/link destinations to `api.taskMerge` v2 with pre-check → Mint-Confirm (with rollback on cancel/refusal) → conflict check & view save → dry-run preview & batch confirm → `SuccessorOfferPickerModal` → `bob task merge -o` → guarded open-view refresh → complete-preimage `showGuardedUndoNotice` → jump-or-stay + walk park.
   - Update `docs/bob-navigation-hotkeys.md` and `docs/notebook-gestures.md`, verify `npm run validate` + `npm run docs:check`, and deploy via `bob plugins sync`.

---

## 10. Open Questions for Bryan

| # | Question | Recommended default |
| --- | --- | --- |
| 1 | **Same-file H2 migration via `Enter` on `This note`:** Pressing `#` at Stage 0 immediately opens `This note › ## Sections`. Should pressing `Enter` on the pinned `This note` row also open `## Sections` (with `+` for same-note tasks)? | **Yes** — makes same-file H2 migration effortless for both keyboard (`#`) and visual (`↵`) habits. |
| 2 | **Untyped notes:** Should "another file" stay scoped to `>`'s supported note types (areas, open projects, notebooks, records, prose), excluding the 480 untyped root files? | **Yes** — matches `>` and keeps retired Zorg/system notes out of the picker. |
| 3 | **Auto-minting block IDs for section merges:** When migrating an ID-less task (36.6% of open tasks) into an H2 section (where nothing links back to the retired tombstone), should we still show the 1-Enter pre-filled **Mint-Confirm** stage, or auto-mint silently? | **Show pre-filled Mint-Confirm** — stays consistent with `bob-cli-vu` ("never silently append a `^block-id`") and costs one `Enter`. |
| 4 | **`Shift+Enter` ("stay in place"):** Should `Enter` jump to the destination (with `Ctrl+O` back) and `Shift+Enter` apply in place across both Moves and Merges? | **Yes** — matches `Alt+N` and makes rapid inbox/backlog triage smooth. |
