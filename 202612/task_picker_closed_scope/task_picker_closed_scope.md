# Open by Default, Closed on `⌘X`: One Scope Contract for Every Bob Task Picker

> **Research query:** What is the best way to implement the `^links-closed-tasks` task in `~/bob/bob.md` so the feature is intuitive, reliable, and beautiful? Critique the plan — is it a good idea, or would a different approach be better? — clearly call out any justified requirement adjustments, and end with a recommended solution.

![Infographic: Bob task pickers open by default with history on demand — 90.1% of task rows (6,063 closed or archived versus 668 open) are history and at least 24 links point to tasks that had already closed; ⌘X or the footer hint switches a "widget" search between an Open list and a Closed list with Done Dec 14 and Cancelled Nov 30 badges, keeping the query, current links, and marked tasks, never switching silently on a miss, and keeping dependency pickers open-only while selected text still cuts.](task_picker_closed_scope_infographic.png)

## Bottom line

**Verdict: BUILD.**

### Recommended solution in one paragraph

Establish one **binary, session-local Open ⇄ Closed scope contract** across every closed-capable task picker in Obsidian and Bob Mac Capture (and [record it as a durable `decisions:` strand](#phase-0-decision-record) so future pickers inherit it). Every eligible picker opens strictly in **Open** scope (open tasks outside `done/`), deletes Mac Capture's silent `loadClosedTaskHistoryIfNeeded` auto-merge, and toggles strictly to **Closed** scope (Done `[x]`, Cancelled `[-]`, and `done/` archives, ordered newest close date/minute first via `order_closed_for_picker`) on **`⌘X`** (`Mod+X` in Obsidian: `⌘X` on macOS, `Ctrl+X` on non-macOS, claimed only when the text selection is collapsed so highlighted filter text still Cuts, and paired with a clickable UI toggle). Across toggles, filter text, caret, `~`/`=` direction flips, sub-stages (Add Block ID, Relation Label), Mac reopen chips, Obsidian `CURRENT` links, and Tab multi-select marks (`markedLines`) are preserved; every fresh picker trigger resets to Open. [Unify task-scope labels](#a1-standardize-task-scope-copy-on-closed-and-open) on **Closed** / **Open** (retiring `"Completed"` for mixed Done + Cancelled pools while keeping `Done Dec 14` / `Cancelled Nov 30` row capsules), [align Mac Capture `&` (`Depends On`)](#a4-align-depends-on-with-obsidian-depends-on-as-open-only) with Obsidian `Depends on` (`b`) as strictly open-only, and fix [six latent bugs](#six-latent-bugs-verified-in-source-code) verified in `bob-cli` and `bob-mac-capture` before enabling `⌘X` on `Linked From` (`~~`).

### Why build it

In [Bryan's live vault](#live-vault-measurements) (`~/bob`, audited 2026-12-21), **90.1% of `#task` lines belong to history**: **668** open tasks versus **6,063** closed or archived tasks (**1,060** closed in living notes and **5,003** in `done/` archives; **15%** of closed rows are Cancelled `[-]`). Because Obsidian's score-first picker rule (`bob-plugins` `39563684`) ranks across the entire pool by fuzzy match score, historical twins routinely outrank live work — occupying 5 of the top 10 slots for `picker`, 6 of 10 for `capture`, and all 10 for `archive`. At the same time, linking to closed tasks is a real, recurring workflow: at least **24** authored `🪢 **LINKS:**` edges (18 `inspired by`, 3 plain, 2 `notes from`, 1 other) target tasks that closed *before* the linking task was born. Closed tasks cannot simply be deleted from pickers; they belong one deliberate keystroke away.

### Four contradictory models today

Meanwhile, the assumption in the task note (*"This is similar to how it already works in the capture panel, I believe"*) is only partly true today. Across `bob-cli`, `bob-mac-capture`, and `bob-plugins`, closed tasks are currently governed by **[four contradictory models](#cross-repository-surface-matrix-and-disposition)**:

1. **Strict `⌘X` Open ⇄ Closed toggle** — Mac Capture `/` (`Go To · Tasks`), plus `//` (`Go To · Notes`, Living ⇄ Archive).
2. **Hybrid `⌘X` toggle *plus* a silent zero-match backdoor** — Mac Capture `((` (`Draft Task Wikilink`) exposes `⌘X`, yet still fires `loadClosedTaskHistoryIfNeeded()` whenever a filter matches zero open tasks, silently merging closed rows into the Open list and keeping them merged as you backspace.
3. **Silent zero-match auto-merge without `⌘X`** — Mac Capture `~` / `~~` (`Relations`) and `&` (`Depends On`) pass `--open-first`, omit `⌘X`, and silently append history only when zero open tasks match (making history unreachable whenever any open task fuzzy-matches).
4. **Always mixed by score (no `⌘X`, no close-date sort)** — Obsidian Task Card `Links to` (`l`) and `Linked from` (`⇧L`), Obsidian `((` Task Wikilink Modal, Obsidian `((` Prose Task LINK Band (shared across 10 modal `proseField` hosts), and Mac Capture's Pull-In Cancel Reason `((` band (which omits `--open-first` altogether, serializing ~3.3 MB of JSON per debounced edit).

## Vault measurements and complete cross-surface audit

### Live vault measurements

_Measured in `~/bob` with `bob 0.10.0+116.g12682e3`._

| Measurement | Observed Value | Design Implication |
|---|---|---|
| Total `#task` rows: open / closed in living notes / `done/` archive | **668 / 1,060 / 5,003** (90.1% history) | Unpartitioned fuzzy search scores ~10× more historical rows than live tasks on every keystroke. |
| Closed breakdown (`bob capture-complete -C -- '/'`): Done vs. Cancelled | **5,161 Done / 903 Cancelled (14.9%)** | Labelling the toggle `"Completed"` mislabels ~1 in 7 rows; **`Closed`** covers Done, Cancelled, and Archived accurately. |
| Top 100 newest-closed rows (empty query) | **24** `gtd_daily.md` chores, **24** daily/period rows, **52** project/area tasks | Preserving `LG28` (omitting foreign daily-note Event Tasks on empty query) keeps Closed mode from opening on a wall of yesterday's meetings. |
| Existing `🪢 **LINKS:**` entries targeting tasks closed *before* source birth | **≥ 24** of 584 (`inspired by`: 18, plain: 3, `notes from`: 2) | Historical relation targets are essential and must stay reachable in one gesture. |
| `bob capture-complete` JSON payload (`((`): unflagged / `-O` / `-C` | **3,363 KB / 311 KB / 3,191 KB** | Default `-O` cuts payload >10× (note: 311 KB slightly exceeds the 300 KB target and warrants a benchmark check; Pull-In `((` currently pays the full 3.36 MB!). |
| `bob capture-complete -C` on `~~` (`relation_from`) | **5,308 rows returned; all 5,308 disabled** (`0` selectable) | Bug in `candidates.rs:3316` drops editable closed tasks in living notes; must be fixed before exposing `⌘X` on `~~`. |

### Cross-repository surface matrix and disposition

| # | Surface | Repo & Primary Files | Current Closed Behavior | Target Contract |
|---|---|---|---|---|
| 1 | **Obsidian Task Card `Links to`** (`l`, `Ctrl+Shift+L`, Space on `LINKS`, `+` chip, counted `N<Ctrl+Shift+L>`) | `bob-plugins` (`bob-navigation-hotkeys`: `304`, `305`, `410`, `426`, `426b`, `450`) | Mixed by score (`LG24`); trailing `CLOSED` header on empty query; path/line tie-break | **Open default ⇄ `Mod+X` Closed** (`CURRENT` invariant; `TIED BY A DEPENDENCY` scoped; recency sort; `LG28` empty-query meeting filter kept) |
| 2 | **Obsidian Task Card `Linked from`** (`⇧L`, `Ctrl+Shift+Alt+L`, Space on `LINKED FROM`) | `bob-plugins` (`bob-navigation-hotkeys`: `304`, `426`, `426b`, `450`) | Active-note closed tasks mixed in; `done/` and daily notes excluded (`304:771`, `LG29`) | **Open default ⇄ `Mod+X` Closed** (`CURRENT` + `💬 mentions` invariant; editable closed tasks in living notes only; recency sort) |
| 3 | **Obsidian `((` Task Wikilink Modal** (editor `((` and `Link a task here`, non-Pomodoro) | `bob-plugins` (`block-id-prompt`: `031`, `032`, `087`, `088`) | Mixed by score; trailing `Completed history` on empty query | **Open default ⇄ `Mod+X` Closed** (recency sort + `Done Dec 14` / `Cancelled Nov 30` capsules; **Pomodoro `((` mode stays open-only without `Mod+X`**) |
| 4 | **Obsidian `((` Prose Task LINK Band** (all 10 `proseField` modal hosts across 4 plugins) | `bob-plugins` (`block-id-prompt`: `132` `api.taskLinks`; `bob-navigation-hotkeys`: `189c`, `189d`, `189e`) | Mixed by score inside 3–5 visible slots (`api.taskLinks` v1) | **Open default ⇄ `Mod+X` Closed** via `api.taskLinks` v2 (`scope: "open" \| "closed"`), upgrading Work/Schedule/Rotten/Cancel/Bank/Record/Property/Intention/Mail/Article prompts at once |
| 5 | **Mac Capture `/` (`Go To · Tasks`)** | `bob-mac-capture` (`CapturePickerPresentation.swift`, `TaskLinkPickerPresentation.swift`) + `bob-cli` | Strict `⌘X` toggle (`Go To · Completed`, `Closed Oct 3`) | **Keep `⌘X` toggle**; unify copy to `Go To · Closed`, `⌘X Show Closed` / `Show Open`, and `Done Oct 3` / `Cancelled Oct 3`; add session snapshot cache |
| 6 | **Mac Capture `((` (`Draft Task Wikilink`)** | `bob-mac-capture` (`CapturePanelModel.swift`, `WikilinkTaskPickerPresentation.swift`) + `bob-cli` | `⌘X` toggle **plus** silent `loadClosedTaskHistoryIfNeeded` merge on 0 open matches | **Strict `⌘X` toggle**; delete `loadClosedTaskHistoryIfNeeded`; unify `Closed` copy; add session snapshot cache |
| 7 | **Mac Capture `~` / `~~` / `=` (`Links To` / `Linked From`)** | `bob-mac-capture` (`CapturePanelModel.swift`, `DependencyPickerPresentation.swift`) + `bob-cli` (`candidates.rs`) | `-O` + silent zero-match auto-merge; no `⌘X`; `~~ -C` broken; `.relation` ID prompt blocks closed | **Add `⌘X` toggle**; delete auto-merge; fix `bob-cli` `relation_candidates` `-C` sort, `closed`/`closed_at` fields, and `~~` editable closed filter; fix Mac index, flip, chip reopen, and ID assignment |
| 8 | **Mac Capture Pull-In Reason `((` LINK Band** | `bob-mac-capture` (`CapturePanelModel.swift:9808`, `CapturePullInLinkBand.swift`, `PullInLinkState.swift`) | Unfiltered `-L -T` (3.36 MB mixed catalog per edit); no `⌘X` | **Open default (`-O`) ⇄ `⌘X` Closed (`-C`)** scoped to active `((` task token; resets to Open on leaving token |
| — | **Mac Capture `&` (`Depends On`) & Obsidian `Depends on` (`b`)** | `bob-mac-capture` + `bob-plugins` (`290`, `300`) | Asymmetric: Obsidian `b` is open-only (`CURRENT` keeps closed); Mac `&` has silent zero-match merge | **Both strictly Open-only** (no `⌘X`; delete auto-merge on Mac `&` and pass `-O` on `&` chip reopen; CLI `bob capture` still accepts hand-typed `&note:closed-id`) |
| — | **Out-of-scope / Open-only action pickers & heads-ups** | Mac `//`, `*`, `:`, `^`, `!`, `+`, `@route+`, `Similar tasks`; Obsidian `⇧B` (`Blocks`), Pomodoro `((`, `[[note^^`, successor card | `//` toggles Notes ⇄ Archive; `Similar tasks` checks closed duplicates; all others open-only | **Unchanged** (`//` keeps `⌘X Show Archive` / `Show Notes`; successor card keeps `Ctrl+X` = Done; `Similar tasks` governed by `decisions:similar-tasks-are-a-settled-heads-up`) |

### Six latent bugs verified in source code

1. **`bob-cli` `~~` (`relation_from`) discards all editable closed sources (`src/native/capture_complete/candidates.rs:3311-3319`):** `relation_picker_order` filters `RelationDirection::From` with `is_editable_open_task(task) || is_relation_source_read_only(bob_dir, task)`. When `--closed-tasks` subsequently retains `is_closed_or_archived`, every editable Done/Cancelled task in a living note has already been dropped — even though `src/native/capture/relations.rs:372-448` (`resolve_relation_target`) accepts `~~note:closed-id` on living notes in dry-run and live capture.
2. **`bob-cli` `relation_candidates` lacks `order_closed_for_picker` and close-date wire fields (`src/native/capture_complete/candidates.rs:3060-3185`):** Unlike `/` and `((`, `relation_candidates` with `--closed-tasks` sorts by note path/line and `RelationCandidate` omits optional `closed` / `closed_at` fields, preventing Mac Capture from rendering `Done Dec 14` / `Cancelled Nov 30` capsules or showing recent work first.
3. **Mac Capture silent zero-match leak (`Sources/BobMacCapture/CapturePanelModel.swift:15095-15195`):** `loadClosedTaskHistoryIfNeeded` runs for `openPicker.source.dependencyDirection != nil || openPicker.source.isWikilinkTask` (covering `((`, `~`, `~~`, and `&`), merging closed rows into the Open snapshot on any filter miss (including typos) and retaining them when backspacing.
4. **Mac Capture unfiltered Pull-In `((` (`CapturePanelModel.swift:9808`):** `schedulePullInLinkFetch` calls `captureComplete(..., linksOnly: true, taskLinks: wantsTasks)` with neither `openFirst` nor `includeClosedTasks`, shipping ~3.36 MB of mixed tasks on every debounced edit.
5. **Mac Capture scope fetch, index, and chip-reopen gaps (`CapturePanelModel.swift:13816, 15328, 17848`):**
   - `startClosedTaskScopeFetch` (`15328`) passes `openFirst: source.isWikilinkTask && !request.includesClosedTasks`, omitting `openFirst` when toggling `~`/`~~` back to Open.
   - `taskCatalogIndex` (`13816`) only branches on `.taskGoto` and `.isWikilinkTask`, falling through to `.taskLink` instead of `dependencyPickerIndex(..., direction:)` and losing `dependencyOwner`.
   - Generic chip reopen (`17848`) calls `captureComplete(draft, cursor: r.start)` with no scope flags, returning a mixed catalog for `.linksTo`, `.linkedFrom`, and `.dependency`.
6. **Mac Capture `.relation` Add Block ID refuses closed tasks (`CapturePanelModel.swift:22386-22390`):** When a user picks an ID-less task in `~` or `~~`, the `.relation` arm of the Add Block ID prompt hardcodes `dependencyAllowClosed = false` (unlike `.wikilinkTask` and `.dependency`), causing `bob capture-task-id` to reject Done/Cancelled tasks picked from Closed scope.

[The draft-link miss diagram](#figure-draft-link-miss) contrasts Mac Capture today, where a miss leaves history mixed into Open after backspacing, with the proposal, which stays open-only until Show Closed.

<div id="figure-draft-link-miss">

```mermaid
---
title: "What if a draft task link has no open matches?"
accTitle: "A missed Open search in Mac Capture's draft task picker"
accDescr: "Today a miss mixes in history even after backspacing. The proposal keeps the search open-only unless the user chooses Show Closed."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  subgraph NEXT["Proposed · Mac Capture"]
    direction TB
    D["`**Open search**<br/>No matches`"]
    E["`**Empty results**<br/>No history fetch`"]
    F["`**Open only**<br/>Recheck query`"]
    G["`**Closed only**<br/>Same query`"]
    D -.->|"on a miss"| E
    E -.->|"backspace"| F
    E -.->|"Show Closed"| G
  end
  subgraph NOW["Today · Mac Capture"]
    direction TB
    A["`**Open search**<br/>No matches`"]
    B["`**Automatic fetch**<br/>History joins Open`"]
    C["`**Mixed results**<br/>Open and closed tasks`"]
    A -->|"on a miss"| B
    B -->|"backspace"| C
  end
  style NOW fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,D focus
  class B,C risk
  class E,F,G outcome
  class D,E,F,G proposed
```

_With history available, backspacing after a miss would search only open tasks, while Show Closed would reuse the query for history._

</div>

[The Linked From filter diagram](#figure-linked-from-filter) shows the first filter discarding editable closed sources before the Closed filter runs, and how the proposed fix would offer them and allow missing block IDs.

<div id="figure-linked-from-filter">

```mermaid
---
title: "Why does Linked From lose editable closed tasks?"
accTitle: "Current and proposed Linked From filters for closed tasks"
accDescr: "The current first filter drops editable closed tasks. The proposed filter keeps them in living notes and allows Mac Capture to add a missing block ID."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  subgraph PLAN["Proposed · bob-cli and Mac Capture"]
    direction TB
    D["`**Closed sources**<br/>Done or Cancelled`"]
    Q{{"`**Editable living note?**`"}}
    N["`**Omit**<br/>Archives and<br/>daily notes`"]
    Y["`**Offer task**<br/>Selectable source`"]
    I["`**Add block ID**<br/>Allow closed tasks`"]
    D -.-> Q
    Q -.->|"No"| N
    Q -.->|"Yes"| Y
    Y -.->|"accepted without ID"| I
  end
  subgraph TODAY["Today · bob-cli"]
    direction TB
    A["`**First filter**<br/>Keep open editable tasks<br/>or read-only sources`"]
    B["`**Closed filter**<br/>Keep closed or archived`"]
    C["`**Vault audit**<br/>5,308 disabled<br/>0 selectable`"]
    A -->|"editable closed<br/>tasks lost"| B
    B -->|"only read-only rows"| C
  end
  style TODAY fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Q decision
  class A,B,C risk
  class D,N,Y,I outcome
  class D,Q,N,Y,I proposed
```

_Linked From would offer closed tasks in editable living notes, omit archives and daily notes, and allow Mac Capture to add missing block IDs._

</div>

## Critique and justified requirement adjustments

The core request — open-only by default, closed-only on `⌘X`, no mixed third state, and one consistent gesture and hint across Obsidian and Mac Capture — is the right product architecture. Alternatives such as keeping mixed lists sorted open-first (fails whenever a closed task fuzzy-scores higher), cycling three states `Open → Closed → All` (forces counting presses and reading state before trusting `↵`), inline query syntax like `is:closed` (collides with `bob`-owned capture grammar under `decisions:mac-capture-is-a-thin-client`), or persisting Closed mode across sessions (makes open tasks appear missing 20 minutes later) all lose.

To make the feature intuitive, reliable, and bug-free across every surface, we recommend **eight explicit adjustments (A1–A8)** to the raw task brief, resolving every point where the [four independent reports](#sources-and-provenance) diverged:

### A1 Standardize task scope copy on Closed and Open

_Use `Closed` / `Open` and retire `"Completed"`._

- **Conflict resolved:** One report (`grk`) suggested keeping Mac Capture's `"Show Completed"` wording everywhere; three (`cdx`, `cld`, `gem`) recommended unifying on **`Closed`**.
- **Decision:** Use **`Closed`** / **`Open`** on every task-scope surface (`Go To · Closed`, `Link to Task · Closed`, `Links To · Closed`, `Linked From · Closed`, `🪢 Links · Closed`, `🔗 LINK · closed tasks`, and footer `⌘X Show Closed` / `⌘X Show Open` on Mac, `⌘X show closed` / `⌘X show open` in Obsidian). **14.9%** of closed tasks are Cancelled `[-]`; calling them `"Completed"` misleads searches for cancelled spikes, whereas `--closed-tasks`, Obsidian's `CLOSED` header, and Bryan's prompt already say *closed*. Per-row badges still name the exact outcome (`Done Dec 14`, `Cancelled Nov 30`), `//` Go To Notes keeps `Show Archive` / `Show Notes`, and `bob-cli`'s JSON wire `group: "completed"` stays untouched.

### A2 Delete silent zero-match auto-loading — without spawning background Mac subprocesses

- **Conflict resolved:** All four reports delete Mac Capture's silent row merge, and all four replace dead-end empty states with a `⌘X` discovery prompt. However, `cld` proposed retaining a background `--closed-tasks` subprocess on Mac Capture misses solely to display `"⌘X shows N closed"`, whereas `cdx`, `grk`, and `gem` rejected background closed fetches on Mac Capture.
- **Decision:** Delete `loadClosedTaskHistoryIfNeeded` completely in Mac Capture; **an open-filter miss or typo on Mac Capture spawns zero subprocesses** (honoring `decisions:capture-keystrokes-have-latency-budgets` and avoiding ~3.2 MB / ~220–390 ms background JSON transfers).
  - **In Obsidian**, all candidate rows are already in JS memory, so counting matches in the inactive partition *only when the active partition yields 0 matches* costs <1 ms and zero I/O: render `No open tasks match “cash” · ⌘X shows 3 closed` (or `No tasks match “cash”` when both partitions have 0 matches).
  - **In Mac Capture**, render `No open tasks match “cash”` with the clickable `⌘X Show Closed` action (showing an exact count only if `closedSnapshot` is already cached in the current session, and omitting the `⌘X` prompt only when `omittedClosedTasks == 0`).

### A3 Keep `CURRENT` invariant, scope `TIED BY A DEPENDENCY`, and preserve Tab marks across `⌘X`

- **Conflict resolved:** `cdx` proposed filtering `CURRENT` rows by scope and refusing `⌘X` while Tab marks exist; `cld`, `grk`, and `gem` kept `CURRENT` invariant, and `cld` + `gem` preserved Tab marks across `⌘X` (`grk` dropped marks on hidden rows).
- **Decision:**
  1. **`CURRENT` is always visible in both scopes** (matching `304-relation-stage-view.js:183` and `docs/task-dependencies.md:340`). Existing `LINKS`, incoming `LINKED FROM`, and `💬 mentions` belong to the task already; hiding closed targets from `CURRENT` in Open scope would disguise existing historical links and force a mode switch just to unlink. Build dedupe `linkedKeys` from the full `CURRENT` set before filtering `RESULTS`.
  2. **Empty-filter `TIED BY A DEPENDENCY` rows obey the active scope**, because they are *unlinked candidate suggestions* from the pool (`306-tie-stage-visibility.js`), not stored `LINKS`.
  3. **Tab multi-select marks (`markedLines`) survive `⌘X`** (with the subtitle noting e.g. `1 marked in open` / `1 marked in closed` and footer `↵ apply N`), enabling mixed open + closed batch linking in one commit. Conversely, **single-row `LG31` `⇄` dependency-conversion arming disarms on `⌘X`**, and **toggling scope always focuses the first selectable candidate row** (never auto-landing selection on a `CURRENT` row where `↵` would unexpectedly unlink).

### A4 Align Depends On with Obsidian Depends on as open-only

_Applies to Mac Capture `&` (`Depends On`) and Obsidian `Depends on` (`b`)._

- **Conflict resolved:** `cdx` added `⌘X` to Mac `&` only; `cld` added `⌘X` to both Mac `&` and Obsidian `b`; `grk` and `gem` made Mac `&` strictly open-only to match Obsidian `b`.
- **Decision:** **Keep both Obsidian `Depends on` (`b`) and Mac Capture `&` strictly open-only** (remove `loadClosedTaskHistoryIfNeeded` from `&`, keep `-O` on `&` initial open and chip reopen, and omit `⌘X` from `&` and `b`). `⛓️ **DEPENDS ON:**` models live blocking prerequisites (`docs/task-dependencies.md` §6.2), whereas `🪢 **LINKS:**` (`~` / `l`) was purpose-built for historical lineage to closed tasks. Offering closed tasks in `&` creates inert prerequisites ("never blocks") when the user almost always wants `~`. Hand-typed `&note:closed-id` in `bob capture` CLI remains valid so no script or test breaks. *(See [Open Question 1](#open-questions-and-recommended-defaults) if Bryan prefers enabling `⌘X` symmetrically on both `&` and `b`.)*

### A5 Platform `Mod+X`, collapsed-selection native Cut preservation, and clickable toggle parity

- **Conflict resolved:** `cdx` and `grk` preserved native Cut whenever the input has a non-collapsed text selection; `cld` and `gem` had `⌘X` always toggle in standalone pickers while relying on collapsed carets in inline prose bands.
- **Decision:** Combine both strengths — **preserve native Cut on any non-collapsed text selection (`selectionStart !== selectionEnd`), and provide a clickable UI control alongside the keyboard shortcut**:
  - **Key chord:** `⌘X` (`modifiers == .command`) on macOS (Mac Capture and macOS Obsidian); `Ctrl+X` (`Mod+X`, rendered `⌃X` or `Ctrl+X` per surface convention) on non-macOS desktop Obsidian. Ignore `event.isComposing` / `editorHasMarkedText`, extra modifiers, and auto-repeat (`event.repeat`). If the initial keydown had selected text and routed to native Cut, do not reinterpret held auto-repeats as a toggle.
  - **Why collapsed-selection gating wins cleanly:** While typing a query (`widget|`), the caret is collapsed 100% of the time, so `⌘X` toggles immediately. Only after an explicit `⌘A` or `⇧←` highlight does `⌘X` cut the selected text.
  - **Sub-stage & host boundaries:** Never claim `⌘X` / `Mod+X` inside the Relation Label card (`stage === "relation-label"`), the Add Block ID prompt (`stage === "blockid"` or `stage === "name"`), or non-toggle stages (such as the successor offer card, where `Ctrl+X` stages Done on all platforms).
  - **Pointer / touch / accessibility parity:** Both the Closed scope pill/capsule and the footer `⌘X` hint act as focus-safe buttons (invoking the toggle without stealing text-input focus), announcing `"Showing closed tasks, N matches"` / `"Showing open tasks, N matches"` via `AccessibilityNotification.Announcement` / `aria-live="polite"`.

### A6 Canonical partition and recency-first Closed ordering with the LG28 empty-query signal

- **Conflict resolved:** `grk` proposed listing all foreign daily-note Event Tasks on an empty Closed filter; `cld` and `gem` preserved `LG28` on empty queries (`cld` also proposed collapsing recurring chains into one `×N` row, marking `×N` capsules Phase 4 optional).
- **Decision:**
  - **Exact partition:** `isClosedOrArchived(task) = !task.open || isDoneArchivePath(task.notePath)`. Open scope shows `!isClosedOrArchived`; Closed scope shows `isClosedOrArchived` (`Open ∩ Closed = ∅`, including rare unchecked tasks residing inside `done/` archive files, which carry an `Archived` badge).
  - **Closed ordering (`order_closed_for_picker` everywhere):**
    - Typed query: fuzzy `match_score` desc → `#hide` last → dated before undated → `closed_on` (`YYYY-MM-DD`, `[completion::]` for Done else `[cancelled::]`) desc → same-day `closed_at` (`YYYY-MM-DDTHH:MM` matching `closed_on`) desc → `note_path` asc → `line` asc.
    - Empty query: same recency order (`#hide` last → newest close date/minute first), **preserving `LG28` in Obsidian `Links to`** (foreign daily-note Event Tasks omitted on empty query so meetings do not bury recently finished project tasks, and searched normally as soon as any query character is typed). Defer recurring-chain collapsing (`×N`) out of v1 so Closed mode never hides individual occurrence records unexpectedly.

### A7 Fix Linked From Closed eligibility and relation ID assignment

_Applies to `Linked From` (`~~` / `⇧L`) Closed eligibility and `.relation` ID assignment._

- **Conflict resolved:** `cdx` proposed admitting editable closed tasks in `bob-cli` `relation_from -C` while keeping disabled read-only `done/` rows at the bottom (or summarized on empty query); `cld`, `grk`, and `gem` recommended omitting read-only `done/` archives and daily notes from `Linked From` Closed mode to match Obsidian `⇧L`.
- **Decision:**
  1. Fix `bob-cli` `relation_candidates` (`RelationDirection::From` with `--closed-tasks`) to admit **editable closed tasks in living notes** (`!task.open && !is_relation_source_read_only(bob_dir, task)`) and **omit read-only `done/` archives and daily notes** under `--closed-tasks` (matching Obsidian `⇧L` `304-relation-stage-view.js:771-772` and `LG29`, while leaving flagless and `-O` responses byte-identical). Omitting 5,003 permanently unselectable `done/` rows avoids shipping ~2.4 MB of dead rows that can never author a `LINKS:` line (`LX7`). When `Linked From` Closed mode yields 0 matches, display: `No editable closed tasks match · archived tasks are read-only (~ flips to Links To)`.
  2. Wire `allowClosed` through Mac Capture's `.relation` Add Block ID prompt (`CapturePanelModel.swift:22390`) for editable Done/Cancelled tasks so ID-less closed tasks in `~` and `~~` can be named and linked cleanly.

### A8 Session-scoped snapshot caching in Mac Capture (`0 ms` return toggle)

- **Decision:** Retain `cachedOpenSnapshot` (already fetched when the picker opens) and `cachedClosedSnapshot` (once fetched via `-C`) inside `CaptureClosedTaskScopeState` for the current `(draftSnapshot, replacementRange, source, direction, bobIdentity)` session. The first `Open → Closed` press runs one latest-wins `-C` subprocess while holding current rows on screen (`decisions:capture-keystrokes-have-latency-budgets` *"Hold, never blank"*); pressing `⌘X` while in flight cancels/supersedes immediately; toggling `Closed → Open` (or back again on the unchanged token) swaps in **0 ms** with zero subprocesses.

[The closed-request diagram](#figure-closed-request) traces how Mac Capture would reuse a session snapshot or hold Open rows during a fetch, with separate outcomes for superseding, success, failure, and an older `bob`.

<div id="figure-closed-request">

```mermaid
---
title: "How would Mac Capture load closed tasks?"
accTitle: "Proposed session cache and recovery paths in Mac Capture"
accDescr: "A cached list needs no process. During a first load, existing rows stay visible but cannot be activated. A second toggle supersedes the request. Failure offers retry or an update."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 12
    wrappingWidth: 230
---
flowchart TD
  Q{{"`**Closed list cached<br/>this session?**`"}}
  A["`**Show Closed**<br/>No new process`"]
  B["`**Fetch closed tasks**<br/>Show existing rows<br/>Pause activation`"]
  C["`**Keep Open**<br/>Cancel or<br/>supersede fetch`"]
  D["`**Show Closed**<br/>Cache list`"]
  E["`**Keep Open**<br/>Offer Retry`"]
  F["`**Keep Open**<br/>Prompt update`"]
  Q -.->|"Yes"| A
  Q -.->|"No"| B
  B -.->|"toggle again"| C
  B -.->|"latest request<br/>succeeds"| D
  B -.->|"load fails"| E
  B -.->|"older Bob"| F
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class Q decision
  class A,B,C,D focus
  class E,F risk
  class Q,A,B,C,D,E,F proposed
```

_A cached switch would be immediate, while an interrupted or failed first load would leave Open results in place._

</div>

## Interaction and visual design

### Session lifecycle and state transitions

```mermaid
---
title: "What moves a task picker between Open and Closed?"
accTitle: "Task picker Open and Closed scope lifecycle"
accDescr: "Every new picker session starts in Open scope. Command-X or Mod+X is the only transition between Open and Closed. Typing, zero-match filters, direction flips, sub-stages, and reopen chips preserve the active scope until the session closes."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 230
---
flowchart TD
  START["`**New picker trigger**<br/>Always starts Open`"]

  subgraph SESS["Active picker session (query, CURRENT, and marks kept)"]
    direction LR
    OPEN["`**Open scope**<br/>Open tasks outside done/`"]
    CLOSED["`**Closed scope**<br/>Done, cancelled, and done/<br/>newest close first`"]
    OPEN -->|"Cmd+X / Mod+X<br/>(collapsed caret)"| CLOSED
    CLOSED -->|"Cmd+X / Mod+X<br/>(cached return)"| OPEN
  end

  HOLD["`**In-session edits**<br/>Type, ~ flip, Add ID,<br/>label card, reopen chip`"]
  EXIT["`**Commit or dismiss**<br/>Next trigger resets Open`"]

  START ==>|"open"| SESS
  SESS -->|"enter or return (scope kept)"| HOLD
  SESS -->|"accept or final Esc"| EXIT

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class OPEN focus
  class CLOSED decision
  class START,HOLD,EXIT muted
  style SESS fill:none,stroke:#3B78C2
```

*Figure 1. Every new picker trigger opens in Open scope; `⌘X` (`Mod+X`) is the sole transition between Open and Closed inside a session, while typing, direction flips, sub-stages, and Mac reopen chips preserve the active scope.*

| Event | Scope | Query & Caret | Selection, `CURRENT`, & Marks |
|---|---|---|---|
| Fresh trigger (`/`, `((`, `~`, `~~`, `l`, `⇧L`) | **Open** | Seeded normally | First selectable row; `CURRENT` unfiltered; no marks |
| `⌘X` / `Mod+X` (collapsed selection) or click pill/hint | **Flips Open ⇄ Closed** | **Preserved** | Focuses first selectable **candidate** row in target scope (never auto-selects `CURRENT`); `markedLines` kept; `LG31` `⇄` arming cleared |
| `⌘X` / `Mod+X` with highlighted text selection | **Unchanged** | Native **Cut** edits text | Re-filters active scope normally |
| Type / backspace / zero matches | **Preserved** | Edited normally | Never auto-loads or switches scope; empty state points to `⌘X` |
| `~` or `=` direction flip (`Links to` ⇄ `Linked from`, `~` ⇄ `~~`) | **Preserved** | **Preserved** | Recomputes candidates in flipped direction for active scope (existing flip rules for marks and `==` preserved) |
| Enter & back out of Add Block ID or Relation Label (`⌃↵`) | **Preserved** | **Preserved** | Restores prior row if still valid |
| `Esc` with non-empty filter | **Preserved** | Cleared to `""` | Resets to top of active scope (`decisions:q-and-ctrl-bracket-mirror-esc`) |
| `Esc` with empty filter → Mac reopen chip (`Tab`) | **Preserved on chip** | Restored | Reopens same token in its retained scope; a new token starts Open |
| Cold Mac `-C` fetch in flight / failure / older `bob` | Holds applied scope until reply | **Preserved** | Rows stay visible (`Loading closed tasks…`), activation gated against stale swap; failure reverts desired scope with `Couldn't load closed tasks · ⌘X Retry` (or `Update bob to show closed tasks`) |

### Visual contract: quiet in Open, unmistakable in Closed

Default **Open** mode keeps today's serene chrome, adding only the clickable footer hint before `esc`. **Closed** mode adds an unmistakable warm-archival cue so you can tell peripherally within 100 ms why open tasks are absent:

**Obsidian `Links` stage — Open scope (default):**

```text
🪢 Links · Plan the release
Links to 1 · searching 668 open tasks · ⇥ to mark several
┌──────────────────────────────────────────────────────────────────────┐
│ widget▏                                                              │
└──────────────────────────────────────────────────────────────────────┘
 CURRENT
   ✓ Widget v1 retro                       done/bob_done   inspired by
 RESULTS
 › ○ Polish the widget                     launch  ^polish          🍅
 ↑↓ navigate · ⇥ mark · ↵ link · ⌃↵ with a relation · ~ flip · ⌘X show closed · esc dismiss
```

**After `⌘X` — Closed scope:**

```text
🪢 Links · Plan the release
Links to 1 · searching 6,063 closed tasks · newest first
┌───────────────────────────────────────────────────────────┬──────────┐
│ widget▏                                                   │ ✓ Closed │
└───────────────────────────────────────────────────────────┴──────────┘
 CURRENT
   ✓ Widget v1 retro                       done/bob_done   inspired by
 CLOSED
 › ✓ Widget launch                         launch  ^launch   Done Dec 14
   ⊘ Widget experiment               Archived · labs ^trial  Cancelled Nov 30
 ↑↓ navigate · ⇥ mark · ↵ link · ⌃↵ with a relation · ~ flip · ⌘X show open · esc dismiss
```

**Zero-match discovery states (non-selectable row; clicking `[⌘X …]` toggles scope):**

- **Obsidian (exact count from in-memory inactive pool):**
  - Open miss with closed hits: `No open tasks match “zanzibar” · ⌘X shows 2 closed`
  - Closed miss with open hits: `No closed tasks match “zanzibar” · ⌘X shows 1 open`
  - Neither matches: `No tasks match “zanzibar”`
- **Mac Capture (zero background subprocesses):**
  - Open miss (`omittedClosedTasks > 0`): `No open tasks match “zanzibar” · ⌘X Show Closed` *(if `cachedClosedSnapshot` is already loaded in-session, optionally `⌘X shows N closed`)*
  - Closed miss: `No closed tasks match “zanzibar” · ⌘X Show Open`
  - `Linked From` (`~~` / `⇧L`) Closed miss: `No editable closed tasks match “zanzibar” · archived tasks are read-only (~ flips to Links To)`
- **Compact `((` prose bands (Obsidian 10 `proseField` hosts + Mac Pull-In):**
  - Header: `🔗 LINK · tasks` (Open) ↔ `🔗 LINK · closed tasks` with compact amber `Closed` pill + trailing clickable `⌘X show closed` / `⌘X show open` keycap.
  - Empty band: `No open tasks match — ⌘X for closed, or esc` / `No closed tasks match — ⌘X for open, or esc`.

**Typography, Contrast, and Accessibility Rules:**

1. **Full-contrast selectable history:** In Closed scope, selectable rows render at normal readable contrast (~0.90–1.0 opacity) and **never** use strikethrough (`LC3`). Reserve dimmed (~0.55) disabled styling exclusively for genuinely unselectable rows (e.g., ID-less `done/` archives: `archived tasks can't get an id`).
2. **Scope pill palette:** Subtle warm-amber archival tint (`color-mix(in srgb, var(--color-orange) 14%, transparent)` with 38% border in Obsidian; `Color.orange.opacity(0.14)` / `0.30` under Increase Contrast + `archivebox` SF Symbol in Mac Capture `{Surface} · Closed` capsule) — avoiding success green because Closed includes Cancelled `[-]` tasks.
3. **Outcome + recency capsules:** `Done Dec 14` or `Cancelled Oct 3, 2025` (omitting current year, including prior year; bare `Done` / `Cancelled` when undated; quiet `Archived` indicator on `done/` rows).

## Three-repository architecture and implementation blueprint

```mermaid
---
title: "How do the three repositories share one closed-task contract?"
accTitle: "Three-repository closed-task architecture"
accDescr: "bob-cli defines the closed-task partition, close-date sort, and capture-complete JSON flags. bob-mac-capture consumes that JSON across four surfaces. bob-plugins mirrors the partition and sort across four Obsidian surfaces under shared parity vectors."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TB
  subgraph CLI["bob-cli (canonical authority)"]
    direction TB
    PART["`**Partition and recency sort**<br/>is_closed_or_archived +<br/>order_closed_for_picker`"]
    WIRE["`**capture-complete JSON**<br/>-O open-first / -C closed-tasks<br/>additive closed + closed_at`"]
    PART -->|"feeds"| WIRE
  end

  subgraph MAC["bob-mac-capture (thin client)"]
    direction TB
    STATE["`**CaptureClosedTaskScopeState**<br/>Session cache + latest-wins<br/>zero auto-history leak`"]
    MACUI["`**Four Mac surfaces**<br/>/, ((, ~/~~, Pull-In ((`"]
    STATE -->|"drives"| MACUI
  end

  subgraph OBS["bob-plugins (Obsidian JS)"]
    direction TB
    BIP["`**block-id-prompt**<br/>(( modal + api.taskLinks v2`"]
    NAV["`**bob-navigation-hotkeys**<br/>Links l / L + 10 prose bands`"]
    BIP -->|"scoped rank"| NAV
  end

  WIRE ==>|"subprocess JSON"| STATE
  PART -.->|"shared parity vectors"| OBS

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class PART,WIRE focus
  class STATE,MACUI,BIP,NAV outcome
  style CLI fill:none,stroke:#3B78C2
  style MAC fill:none,stroke:#2E7D4F
  style OBS fill:none,stroke:#2E7D4F
```

*Figure 2. `bob-cli` owns the canonical partition, recency ordering, and additive JSON fields (`decisions:mac-capture-is-a-thin-client`); `bob-mac-capture` consumes that JSON thinly across four surfaces, while `bob-plugins` mirrors the same rules across four Obsidian surfaces pinned by shared vectors.*

### Phase 0 decision record

_Recorded with `/sase_memory_write`._

Record **`decisions:task-pickers-toggle-closed-with-cmd-x`** (*"Task Pickers Show Open Tasks By Default And Toggle Closed With Cmd+X"*), citing the binary Open ⇄ Closed contract, eligible vs. open-only pickers, collapsed-selection Cut preservation, invariant `CURRENT` rows, zero silent fallback, and the rejected alternatives.

### Phase 1 bob-cli

_Additive JSON, [`~~ -C` fix](#a7-fix-linked-from-closed-eligibility-and-relation-id-assignment), shared vectors, and docs._

1. **`relation_candidates` (`src/native/capture_complete/candidates.rs` & `model.rs`):**
   - Add `#[serde(skip_serializing_if = "Option::is_none")] pub(crate) closed: Option<String>` and `closed_at: Option<String>` to `RelationCandidate`, populated when `closed_tasks == true` (keeping flagless and `-O` responses byte-identical; `schema_version` stays `1`, no `!` break under `decisions:bob-cli-releases-ride-a-daily-train`).
   - When `closed_tasks == true`, order candidates via `capture_dependency_tasks::order_closed_for_picker(&discovered.tasks, query)` instead of `relation_picker_order`.
   - For `RelationDirection::From` (`~~`) with `closed_tasks == true`, admit editable closed tasks in living notes (`!task.open && !is_relation_source_read_only(bob_dir, task)`), excluding read-only `done/` and daily-note rows; add an optional capability marker (e.g., `supports_closed_sources: true` on `relation_from` responses, or decode via `closed` presence) so Mac Capture can detect older `bob` binaries whose `~~ -C` returned only disabled rows.
2. **Shared parity vectors & latency bench:**
   - Add close-date extraction (`[completion::]` vs `[cancelled::]`, valid same-day `[closed_at::]`), `is_closed_or_archived` (including unchecked `done/` tasks), and `order_closed_for_picker` vectors to `tests/fixtures/task_wikilinks/vectors.json` (mirrored into `bob-plugins`), plus 8-row integration tests in `src/native/capture_complete/tests/relations.rs` covering `~`/`~~` `-O` and `-C`, `-L -T -O` / `-C`, and `bob capture -d` alignment.
   - Run `scripts/dev/bench_capture` before and after (`decisions:capture-keystrokes-have-latency-budgets`), verifying Pull-In `-L -T -O` payload drop (~3.36 MB → ~311 KB) and checking the pre-existing ~311 KB `-O` `((` payload against the 300 KB target.
3. **Canonical docs (`docs/`):** Update `docs/capture.md`, `docs/task-relations.md` (revise `LG24` to Open/Closed scope behavior), `docs/reference/plugins/{task-relations,block-id-prompt}.md`, and `docs/reference/mac-capture/{task-pickers,wikilink-completion,relationship-pickers,keyboard,protocol}.md`.

### Phase 2 bob-plugins

_`block-id-prompt` and `bob-navigation-hotkeys`._

1. **Shared pure scope/date helpers (tested against `vectors.json`, keeping fragments <1,000 lines):**
   - `extractTaskCloseDates(rawLine, status)`, `isClosedOrArchivedTask(row)`, `compareClosedTasksNewestFirst(a, b)`, `formatShortCloseDate(isoDate, now)`, and `isClosedScopeToggleKeydown(event, inputEl)` (`Mod+X`, collapsed selection in `inputEl`, `!event.repeat`, `!event.isComposing`, no extra modifiers).
2. **`block-id-prompt`:**
   - `031-task-wikilink-rules.js` & `032-task-wikilink-rank.js`: parse `closedOn` / `closedAt` and add `orderClosedWikilinkTasks`.
   - `087-task-wikilink-picker-modal.js` & `088-task-wikilink-picker-view.js`: add `showClosed` state (locked `false` when `pomodoroContext != null`), persist across Add ID sub-stage (`pickerState()`), filter **before** scoring/slicing, bind `Mod+X` + clickable `✓ Closed` pill + footer `⌘X show closed` / `⌘X show open`, render `Done Dec 14` / `Cancelled Nov 30` capsules and counted zero-match hint row.
   - `132-plugin-task-links-api.js`: bump `api.taskLinks.version` to `2`; `session.rank(query, { scope: "open" | "closed" })` (default `"open"`) caches per `(scope, query, revision)` and returns `{ rows, total, openCount, closedCount, scope, indexing }` with `closedLabel` metadata while preserving v1 fallback compatibility.
3. **`bob-navigation-hotkeys`:**
   - `304-relation-stage-view.js`, `305`, `306`, `410`, `426`, `426b`, `427`, `450`: thread `scope: "open" | "closed"` through `planRelationStageView` and `planLinkedFromStageView`; keep `CURRENT` invariant (deduping `RESULTS` against all `CURRENT` keys); scope `RESULTS` and empty-filter `TIED BY A DEPENDENCY`; sort Closed via `compareClosedTasksNewestFirst` while keeping `LG28` on empty query; preserve `relationStageShowClosed` across `~` flips, Relation Label, Add Block ID, and background cache/badge refreshes; preserve `markedLines` across toggles while disarming `LG31` `⇄` and selecting the first candidate row.
   - `189c`, `189d`, `189e` (`proseField` `((` LINK band): add per-token `scope = "open"`, handle `Mod+X` in `stage === "list"` before the Meta early-return, render `🔗 LINK · closed tasks` + clickable `Closed` pill + `⌘X` keycap across all 10 modal hosts.
   - Run `npm run build`, `npm run validate`, unit tests (updating `test-navigation-relation-stage-render.cjs` `LG24` vector), and `bob plugins sync`.

### Phase 3 bob-mac-capture

1. **`CapturePickerPresentation.swift` & `CaptureClosedTaskScopeState.swift`:**
   - Extend `supportsClosedTaskScope` to `.taskGoto`, `.wikilinkTask`, `.linksTo`, and `.linkedFrom` (keeping `.dependency` open-only).
   - Standardize capsules (`{Surface} · Closed` with warm-amber tint + `archivebox` icon + click-to-toggle button), footer hints (`⌘X Show Closed` / `⌘X Show Open`), row outcome+date badges (`Done Dec 14` / `Cancelled Nov 30` across `/`, `((`, `~`, `~~`), and zero-dead-end empty states.
   - Add session-scoped `cachedOpenSnapshot` / `cachedClosedSnapshot` to `CaptureClosedTaskScopeState` for `0 ms` instant return toggles, invalidated on draft/range/owner/direction/identity change.
2. **`CaptureKeyCommandRouter.swift` & `CapturePanelModel.swift`:**
   - Route `⌘X` via `context.pickerSourceSupportsClosedTaskScope` (and `pullInLink.isTasks && !pullInLink.isNaming`) only when the active field editor selection is collapsed and has no marked IME text.
   - **Delete `loadClosedTaskHistoryIfNeeded` and `cancelClosedTaskHistoryLoad`** (updating `CaptureCompletionSnapshotPanelTests.swift` and `CaptureWikilinkTaskPanelTests.swift`).
   - Fix `startClosedTaskScopeFetch` (`openFirst: !request.includesClosedTasks` for `((`, `~`, `~~`), `applyClosedTaskScopeSnapshot` / `taskCatalogIndex` (use `dependencyPickerIndex` and preserve `dependencyOwner`), `handleRelationLiveFlip` (carry `includesClosedTasks` across `~`/`=`), chip reopen at `17848` (use scoped reopen for `~`/`~~` and `openFirst: true` for `&`), and `.relation` Add Block ID at `22390` (pass `allowClosed` for Done/Cancelled editable rows).
   - Update `schedulePullInLinkFetch` (`9808`) to pass `openFirst: !pullInLink.includesClosedTasks` and `includeClosedTasks: pullInLink.includesClosedTasks` for the active `((` token, resetting to Open when the caret leaves that token and falling back cleanly on older `bob`.
   - Gate on `just portable-check`, `Scripts/capture-perf-report`, `Scripts/macos-ci-check`, and exact-SHA macOS GitHub Actions CI (`/sase_monitor`).

## Key acceptance vectors for planning

| ID | Scenario | Expected Behavior |
|---|---|---|
| `CS1` | Open `Links to` (`l`), `((`, or Mac `~` / `((` / `/` | Starts in **Open** scope; zero closed or `done/` rows in candidate results; footer shows `⌘X show closed` / `⌘X Show Closed`. |
| `CS2` | Type query whose highest fuzzy score is a closed task (`LG24` replacement) | Open scope shows only open matches (or zero-match empty state — never auto-loads history). Pressing `⌘X` shows the matching closed task first with `Done <date>` / `Cancelled <date>`. Pressing `⌘X` again restores Open in 0 ms. |
| `CS3` | Owner task already links to a closed/archived task (`CURRENT`) | Closed link remains visible in `CURRENT` in Open scope; `↵` on it unlinks; toggling `⌘X` focuses the first candidate row, never auto-landing on `CURRENT`. |
| `CS4` | Highlight query text (`⌘A` or `⇧←`) and press `⌘X` | Performs native **Cut** on the selected text; scope does not toggle. With collapsed caret, `⌘X` toggles scope and preserves query + caret. |
| `CS5` | Obsidian `Links to`: Tab-mark 1 open row, press `⌘X`, Tab-mark 1 closed row, press `↵` | Both links commit in one batch; `LG31` single-row `⇄` arming disarms on `⌘X`. |
| `CS6` | Press `~` or `=` while in Closed scope (`Links to` ⇄ `Linked from`, `~` ⇄ `~~`) | Flips direction, keeps filter text, and stays in **Closed** scope. |
| `CS7` | `Linked from` (`⇧L` / `~~`) in Closed scope + ID-less editable closed task | Lists editable Done/Cancelled tasks in living notes (newest close first), omits read-only `done/` & daily notes, and mints `^block-id` cleanly (`allowClosed = true`) when an ID-less row is accepted. |
| `CS8` | Mac `&` (`Depends On`) and Obsidian `Depends on` (`b`) on zero open matches | Stays strictly open-only (no silent closed merge, no `⌘X` toggle; chip reopen on `&` stays `-O`). |
| `CS9` | Pull-In Cancel Reason `((` (Mac) & all 10 `proseField` `((` hosts (Obsidian) | Default requests/ranks Open only (`-O` / `api.taskLinks` v2 `scope: "open"`); `⌘X` / `Mod+X` toggles `LINK · closed tasks` for the active `((` token. |
| `CS10` | Empty query in Closed scope on a vault with past daily Event Tasks | Sorted newest close date/minute first; Obsidian `Links to` keeps `LG28` (foreign daily Event Tasks omitted until a query is typed). |

## Open questions and recommended defaults

Every open question below carries an explicit recommended default so `research.9y.plan` can proceed without blocking if Bryan approves the defaults:

1. **Should `Depends On` (`&` in Mac Capture, `b` in Obsidian) stay open-only or gain `⌘X`?**
   - **Recommended default:** **Open-only on both `&` and `b`** ([Adjustment A4](#a4-align-depends-on-with-obsidian-depends-on-as-open-only)). Blocking prerequisites (`⛓️ DEPENDS ON`) only make operational sense for open work, whereas `🪢 LINKS` (`~` / `l`) owns historical lineage; CLI `bob capture` continues accepting hand-typed `&note:closed-id`. *(Alternative: add `⌘X` Closed scope to **both** Mac `&` and Obsidian `b` for symmetric historical prerequisite picking.)*
2. **Should task-scope UI copy unify on `Closed` / `Open` across Mac Capture and Obsidian?**
   - **Recommended default:** **Yes — unify on `Closed` / `Open`** (`Show Closed` / `Show Open`, `{Surface} · Closed`, [Adjustment A1](#a1-standardize-task-scope-copy-on-closed-and-open)), because 15% of closed tasks are Cancelled `[-]`, while per-row capsules name `Done <date>` or `Cancelled <date>`. *(Alternative: keep `"Completed"` on Mac `/` and `((` and use `"Completed"` in Obsidian.)*
3. **Should `Linked From` (`~~` / `⇧L`) Closed scope omit read-only `done/` archives or show them disabled at the bottom?**
   - **Recommended default:** **Omit read-only `done/` archives and daily notes from `Linked From` Closed scope** ([Adjustment A7](#a7-fix-linked-from-closed-eligibility-and-relation-id-assignment)), matching Obsidian `⇧L` today (`LG29`), avoiding ~2.4 MB of 5,003 permanently unselectable rows, and explaining `archived tasks are read-only (~ flips to Links To)` on zero matches. *(Alternative: include `done/` rows in `~~ -C` sorted strictly below all editable closed rows with `disabled_reason: "read-only note"`.)*
4. **Should `⌘X` / `Mod+X` preserve native Cut when filter text is highlighted (`selectionStart !== selectionEnd`)?**
   - **Recommended default:** **Yes** (Adjustment A5). Carets are collapsed during normal typing so `⌘X` toggles with zero friction, highlighted selections keep standard OS Cut, and the clickable pill/footer button works regardless of selection.
5. **Should recurring chore occurrence chains collapse into a single `×N` row on an empty Closed filter?**
   - **Recommended default:** **No for v1** ([Adjustment A6](#a6-canonical-partition-and-recency-first-closed-ordering-with-the-lg28-empty-query-signal)). Show all closed tasks in `order_closed_for_picker` recency order (with `LG28` keeping foreign daily-note meetings out of empty-query `Links to`), avoiding hidden occurrence records or cross-repo chain-identity complexity; revisit `×N` collapsing only if recurring chores feel noisy in daily use.

## Sources and provenance

### Report details

**Consolidated Lead Research Report for `bob.md#^links-closed-tasks`**

- **Verdict:** **BUILD** (see [the bottom line](#bottom-line))
- **Repositories:** `bob-cli`, `bob-plugins` (`bob-navigation-hotkeys`, `block-id-prompt`), `bob-mac-capture`
- **Governing Decisions:** `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:relation-equals-alias-and-flips`, `decisions:relation-card-tab-accepts-ctrl-d-hides`, `decisions:relation-label-hide-is-suggestions-only`, `decisions:task-deps-are-depends-on-links`, `decisions:task-lines-carry-birth-and-close-minutes`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:bob-cli-releases-ride-a-daily-train`
- **Date:** 2026-12-21

### Inputs and verification

- **Swarm research reports consolidated:**
  - `cdx`: `202612/task_picker_closed_scope/task_picker_closed_scope__cdx.md` (`file:explicit:f3a57db54bf37272fd6ce672`)
  - `cld`: `202612/task_picker_closed_scope/task_picker_closed_scope__cld.md` (`file:explicit:9e24e29276ba3c26b6414160`)
  - `grk`: `202612/task_picker_closed_scope/task_picker_closed_scope__grk.md` (`file:explicit:7dd5163bd665983761254589`)
  - `gem`: `202612/task_picker_closed_scope/task_picker_closed_scope__gem.md` (`file:explicit:141a7bbc26b154a698fd3acd`)
- **Vault & Codebase Verification:**
  - `~/bob/bob.md` line 50 (`^links-closed-tasks`, queried via `bob query`).
  - `bob-cli` (`caaddf0b7`): `src/native/capture_complete/{candidates,model}.rs`, `src/native/capture_dependency_tasks.rs`, `src/native/capture/relations.rs`, `docs/{capture,task-relations,task-dependencies}.md`, `docs/reference/plugins/{task-relations,block-id-prompt}.md`, `docs/reference/mac-capture/{task-pickers,wikilink-completion,relationship-pickers}.md`.
  - `bob-plugins` (`b524bc36d`): `plugins/bob-navigation-hotkeys/src/{189c,189d,189e,290,300,304,304a,305,306,410,426,426b,450}*.js`, `plugins/block-id-prompt/src/{030,031,032,087,088,132}*.js`.
  - `bob-mac-capture` (`e706c6413`): `Sources/CaptureCore/{CaptureClosedTaskScopeState,CapturePickerPresentation,PullInLinkState}.swift`, `Sources/BobMacCapture/{CaptureKeyCommandRouter,CapturePanelModel,CapturePullInLinkBand}.swift`.
  - Mermaid diagrams rendered and measured with `@mermaid-js/mermaid-cli` `12.0.0` under the Highlights PDF strict neutral config (Figure 1: `806.5 × 663 px`, fit `80.9%`; Figure 2: `712.6 × 884 px`, fit `91.6%`).
