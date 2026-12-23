# Supporting Non-Task Note Types in `>` Capture Transfers

**Bead:** `bob-cli-152` (`bob.md#^move-to-all-types`)  
**Scope:** `bob-cli` (capture grammar, completion, rewrite, `task_merge`, `bob task merge`, JSON/human outputs) and `bob-mac-capture` (thin-client styling, pickers, pending/preview cards), with forward alignment to Obsidian `<ctrl+shift+m>` (`bob.md#^better-ctrl-shift-m`).  
**Date:** 2026-12-23  
**Researcher:** `gem`

---

## 1. Executive Summary & Verdict

**Verdict: Strongly YES — build this, with five deliberate scope and safety refinements.**

Extending `>` capture syntax beyond area and project notes is not just a quality-of-life feature; it fixes a live **silent data-corruption bug** captured in Bryan's screenshot (`image-1.png`), closes a jarring trap where `bob capture-complete` already offers notebooks, albums, records, and prose headings after `>` that later fail or corrupt on submit, and unifies `>` under Bob's existing architectural rule: **the destination decides.**

Today's `>` transfer implementation carries an outdated assumption from before notebooks, album records, and prose notes existed: *"a bare `@route` always holds tasks (so `>` moves), while `+id`, `+id#drawer`, and `#section` merge."* Because non-task note species were layered onto capture *ahead* of `>` in the claim pipeline, attempting `@dev+task > @question/stem` silently hijacks the line as a record update and appends literal `@dev+task >` text into the record, while `@dev+task > @notebook` fails with `notebook_holds_no_tasks`.

### Recommended Solution in One Paragraph

1. **Reorder the capture claim pipeline (Grammar 59)** so `>` transfer claims *before* notebook and record claims whenever a parent line begins with `@source+id` token(s) followed by `>` (keeping escaped `\>` and all non-transfer lines unchanged).
2. **Unify `>` around an explicit species allowlist** in `src/native/task_merge/`:
   - **Area / open Project**: bare `@route` moves (`↪`); `+id`, `+id#drawer`, `#section` merge (`⤵`) — unchanged.
   - **Notebook** (`type: [[notebook]]`): bare `@nb` merges as a top-level note (`[created::YYYY-MM-DD]`); `@nb#section` merges into a notebook H2 (`[created::YYYY-MM-DD]`); `@nb+id` merges as an unstamped sub-note under bullet `^id`.
   - **Existing Record Note** (`type: [[record]]`, `@album/stem`): bare `@album/stem` merges into `## Notes` (creating `## Notes` if absent, applying `dated_notes` timestamping when the album enables it); `@album/stem#section` merges into that record H2 (`#notes` follows `dated_notes`; custom H2s stay unstamped). `@album/` stays an incomplete picker state (`record_target`), never silent record creation.
   - **Prose Note** (`type: [[prose]]` / `[[article]]`): bare `@prose` refuses with teaching rewrite `@prose#`; `@prose#section` merges into the matched heading (honoring prose's numbered `heading_identity` across heading levels).
   - **Reference Note** (`type: [[ref]]`): `@ref/...#section` merges into a non-managed H2 section (reserving `## Highlights` and `## Chapters`); bare `@ref/...` refuses with teaching hint `@ref/...#notes`.
   - **All other species** (albums, tracks, daily/period notes, `root.md`, `bank.md`, archives, mail, agents, generated/untyped notes) refuse with specific teaching errors.
3. **Protect destination invariants automatically:** flatten non-fenced checkboxes in copied source payloads when landing in checkbox-free species (notebooks, records) and strip `#task` from closed nested subtasks on prose/ref destinations, surfacing an explicit consequence line (`N checkboxes converted to plain bullets`) while preserving S's original bytes untouched on its cancelled tombstone.
4. **Enable `@1`–`@7` route scopes, `record_target` continuation, and `.` → `@` alias inside `>` destinations**, and upgrade Bob Mac Capture's live editor styling, context-aware `transfer_pending` card, species-aware `CaptureTransferCardView`, and `SectionBlockView` diff card so every merge previews byte-for-byte before commit.
5. **Expose the exact same species support through `bob task merge` with zero new CLI flags**, so Obsidian's blocked follow-up (`^better-ctrl-shift-m`) can delegate all multi-type merges directly to `bob task merge` without building a second JavaScript merge engine.

---

## 2. Evidence & Root-Cause Analysis

### 2.1 What Happened in `image-1.png`

In `image-1.png`, Bryan typed an exact real-world transfer in Bob Mac Capture:

```text
@dev+ref-athena-root-disk-failure-forecast > @question/how_much_longer_do_you_predict_i_have_until_my_root_disk_on_athena_fails
```

- **Source** (`dev.md`, originally line 56): a reading task `#task #ref [[ref/chat/athena_root_disk_failure_forecast|How long until athena's root disk fails?]] ^ref-athena-root-disk-failure-forecast`.
- **Destination** (`question/how_much_longer_do_you_predict_i_have_until_my_root_disk_on_athena_fails.md`): an existing `type: "[[record]]"` note in the `question` album (`dated_notes: true`) with an existing `## Notes` section.
- **Actual behavior (observed live with `bob capture-parse -f json`):**
  - `mode: "record_update"`, `spans: [("record_route", 45, 127)]`, `diagnostics: []`.
  - Bob Mac Capture displayed the `? Question` Record Card previewing `+ 2026-12-23 13:10 — @dev+ref-athena-root-disk-failure-forecast >` (circled in red by Bryan) — ready to write raw transfer syntax as literal prose into the record and leave the source task open!

### 2.2 Live Read-Only Audit Across All Note Types

Testing `bob capture-parse`, `bob capture --dry-run`, and `bob capture-complete` against the live vault reveals a stark mismatch: **completion already exposes non-home targets after `>`, while parsing and execution reject or corrupt every single one of them.**

| Draft after `@dev+<open-task> > ...` | `capture-complete` today | `capture-parse` today | `capture --dry-run` today |
| --- | --- | --- | --- |
| `@` (bare route) | Lists 117 routes **including notebooks and albums (`question/`)** | `incomplete` (`transfer_destination`) | `incomplete_transfer` |
| `@question/` | Opens `record_target` listing all 3 Question records | **`record_note`** (hijacked!) | Attempts new record titled `@dev+… >` |
| `@question/<stem>` | Accepts cleanly from picker | **`record_update`** (hijacked!) | **Appends literal `@dev+… >` as a note!** |
| `@question/<stem>#notes` | No completion | `incomplete` (`transfer_destination_marker`) | Refused: `/` rejected by `is_route_token` |
| `@about_abby` (notebook) | Offered in `@` menu | `notebook_note` + **`notebook_holds_no_tasks`** | Refused (`notebook_holds_no_tasks`) |
| `@about_abby#ideas` | Lists notebook H2 sections (`Interests`, `Health`, …) | `notebook_note` + **`notebook_holds_no_tasks`** | Refused (`notebook_holds_no_tasks`) |
| `@about_abby+` | Lists notebook note bullets (`item_kind: "note"`) | `notebook_note` + **`notebook_holds_no_tasks`** | Refused (`notebook_holds_no_tasks`) |
| `@sase_blog_contents` (prose) | Not in bare `@`; in `@3` | `task_move` | Refused (`move_dest_kind`) |
| `@sase_blog_contents#what-is-sase` | Lists all 14 prose headings (`1. What is SASE?`, …) | `task_merge` | Refused (`merge_section_reserved`: *"sections can only be merged into area or project notes"*) |
| `@ref/chat/<stem>` | No completion | `record_note` + **`album_schema_invalid`** (mistakes `ref/` for a broken album!) | Refused (`album_schema_invalid`) |
| `@ref/chat/<stem>#notes` | No completion | `incomplete` (`transfer_destination_marker`) | Refused: `/` rejected by `is_route_token` |
| `@1` / `@2` / `@3` (route scopes) | **Scope does NOT activate** (`route_scope: null`); filters routes containing `"1"`/`"2"`/`"3"`! | `task_move` with route `"1"`/`"2"`/`"3"` | Refused (`missing_note`) |

### 2.3 Six Concrete Failure Layers in the Codebase

1. **Claim ordering (`src/native/capture_language/draft.rs:1427–1458`, `2208–2235`; `src/native/capture_language/editor_parse.rs:3331–3355`):**
   `notebook::claim_notebook_members` and `record::claim_strict_record` / `claim_editor_record` run *before* `scan_transfer_line`. Any transfer targeting a notebook or record is intercepted before the transfer scanner ever sees it.
2. **Notebook task-route guard (`src/native/capture_language/editor_parse.rs:3399–3422`):**
   Even if transfer runs, `first_notebook_task_route` rejects any notebook appearing in *either* `sources` or `destination` with `notebook_holds_no_tasks`.
3. **Single-segment destination lexer (`src/native/capture_language/transfer.rs:425–627`; `markers.rs:387`):**
   `parse_destination_token` enforces `is_route_token(route)` (`[A-Za-z0-9_-]+`), rejecting `/` outright — blocking `@album/`, `@album/stem`, `@album/stem#section`, and `@ref/...#section`.
4. **Route-scope mode gate (`src/native/capture_language/draft.rs:242–254`):**
   `route_scope_tokens_for_item_with_sase` explicitly restricts `@<digit>` scopes to `EditorMode::{Task, Bullet, Incomplete, NotePull}`, excluding `TaskMove` / `TaskMerge` / partial transfer destinations.
5. **Hard-coded bare-note = Move split (`src/native/capture/transfer.rs:95`):**
   `let is_move = destination.kind == TransferDestinationKind::Note;` dispatches every bare `@route` to `task_move` instead of checking whether the resolved note species holds tasks or notes.
6. **Area/project-only section container (`src/native/task_merge/containers.rs:208–224`):**
   `section_container` rejects every note whose frontmatter is neither `[[area]]` nor `[[project]]`, uses `project_h2_drawers` (which ignores prose numbered heading identities and H3+ headings), and `MergeContainer` has no representation for notebook top-level notes, notebook sub-notes, or record `## Notes`.

```mermaid
---
title: "Claim order: today vs. proposed"
accTitle: "Capture item claim order before and after"
accDescr: "Today notebook and record claims run before transfer, hijacking transfer lines. Putting transfer first lets source-arrow-destination lines claim cleanly while unclaimed or escaped lines fall through."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart LR
  subgraph TODAY["Today (grammar 58)"]
    direction TB
    T_IN["`**Draft line**<br/>@src+id > @dest`"]
    T_NB["`**1. Notebook**<br/>Refuses @nb`"]
    T_REC["`**2. Record**<br/>Hijacks @a/s`"]
    T_TR["`**3. Transfer**<br/>Unreached`"]
    T_IN --> T_NB --> T_REC --> T_TR
  end
  subgraph NEXT["Proposed (grammar 59)"]
    direction TB
    P_IN["`**Draft line**<br/>@src+id > @dest`"]
    P_TR["`**1. Transfer**<br/>Claims @src+id >`"]
    P_NB["`**2. Notebook**<br/>Ordinary @nb`"]
    P_REC["`**3. Record**<br/>Ordinary @a/`"]
    P_IN ==> P_TR
    P_TR -.->|"unclaimed / \>"| P_NB
    P_NB -.->|"unclaimed"| P_REC
  end
  TODAY ~~~ NEXT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class T_IN,P_IN focus
  class T_NB,T_REC,T_TR risk
  class P_TR,P_NB,P_REC outcome
  class P_TR proposed
  style TODAY fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
```

*Figure 1 (rendered with `mmdc` 12.0.0: 452.3 × 558 px, 100.0% PDF fit): Moving the `>` transfer claim ahead of notebook and record claims lets `@src+id > @dest` lines resolve cleanly across all note species, while escaped `\>` and ordinary notebook/record drafts continue falling through untouched.*

---

## 3. Critique & Justified Requirement Adjustments

The task brief asks to *"Add support to `>` capture syntax for specifying other note types besides just area/project notes!"* Taken at face value, that could be misread as "allow `>` to move or merge into any `.md` file in the vault, or create records on the fly." A rigorous look at the vault census and Bob's architecture shows why **five concrete adjustments** make the feature dramatically safer, cleaner, and more intuitive.

### Live Vault Note-Type Census (`bob query`)

| Frontmatter `type:` | Live Count | Role in Bob |
| --- | ---: | --- |
| *(untyped)* | 4,054 | Mostly daily/year legacy notes (`2023–2026`), `_generated/` tag/query pages (~900+), `lib/` legacy notes, `agents/2026/` (94), vault-root system/type/legacy files (`root.md`, `bank.md`, `dash.md`, `area.md`, `AGENTS.md`, `Untitled*.md`, etc.) |
| `[[ref]]` | 1,687 | External references under `ref/{articles,books,chat,meetings,papers,podcasts,videos,zorg}/` |
| `[[day]]` | 1,325 | Daily ledger notes (`YYYY/YYYYMMDD.md`) |
| `[[record]]` | 358 | Schema-backed album items across 10 albums (`adventures`, `eat`, `movies`, `podcasts`, `question`, `quotes`, `sase_blog_zettel`, `subscriptions`, `tv`, `word_of_the_day`) |
| `[[project]]` | 112 | Project notes (open and terminal) |
| `[[done]]` | 60 | Closed task archives (`done/`) |
| `[[mail]]` | 53 | Saved Gmail thread snapshots (`mail/`) |
| `[[notebook]]` | 40 | Vault-root task-free note collections (`@2` route scope) |
| `[[area]]` | 19 | Ongoing responsibility areas & inboxes (`@7` route scope) |
| `[[album]]` | 10 | Record-schema owners & generated `[!records]` indexes |
| `[[prose]]` | 3 | Author-owned prose notes (`sase_blog_contents.md`, `word_of_day.md`, etc.; `@3` route scope) |
| `[[bank_month]]` | 2 | Bank transaction ledgers (`bank/YYYY-MM.md`) |

### Adjustment 1: Use an Explicit Species Allowlist — Do Not Accept Arbitrary/Untyped/Generated Notes

**Adjustment:** Instead of allowing `>` to write into "all note types" indiscriminately, classify every destination through an explicit `MergeDestinationSpecies` allowlist:
- **Allowed:** `Area`, `Project`, `Notebook`, `Record`, `Prose` (`#section` only), and `Ref` (`#section` only, reserving `## Highlights` and `## Chapters`).
- **Explicitly refused with tailored teaching messages:** `Album` (teach `@album/`), `Track` (read-only generated projection per `decisions:album-tracks-are-stored-projections`), `Daily` (Pomodoro/Events ledger), `Period` (generated stats/review), `Root` (`decisions:vault-root-is-path-canonical`), `Bank` / `BankMonth` (`decisions:bank-hub-is-path-canonical-never-area`), `Done` (archive), `Mail` (Gmail snapshot), `Agent` (SASE note), `_generated`/`_templates`/`_conflicts`, and **untyped notes**.

**Why justified:** Allowing writes into untyped notes would silently permit writes into `root.md`, `bank.md`, `dash.md`, `area.md` (the type definition note!), `AGENTS.md`, and `_generated/` pages. An explicit allowlist makes accidental corruption structurally impossible. *(Note: if Bryan occasionally wants to migrate a task into a legacy untyped vault-root note from Obsidian `<ctrl+shift+m>`, we call that out as an explicit opt-in question rather than opening the floodgates by default.)*

### Adjustment 2: `@a+x > @album/` Must Open the Existing-Record Picker — Never Create a New Record

**Adjustment:** Do **not** treat `@a+x > @question/` (or `@a+x > @question/^stem`) as "create a brand-new record from task `S`." Treat `@a+x > @album/` as an **incomplete transfer** (`TransferNeed::RecordTarget`) that opens the `record_target` picker to select an *existing* record in `album/`. Refuse `@a+x > @album/^stem` with a teaching error explaining that `>` folds into an existing record.

**Why justified:**
1. **Typing ergonomics:** To reach `@question/how_much_longer_...` in Bob Mac Capture, the user *must* pass through `@question/` (via `@1q` auto-expansion or picking `question/` from `@`). If `@question/` were a valid "create new record" command, the live preview would flash "Create new record" on every keystroke instead of calmly showing "1 task ready — pick a record in Questions."
2. **Schema integrity:** Every album in the live vault carries schema fields (`question` requires `topic`, `area`, `ask`, `answer`; `podcasts`/`quotes` require `area`; `sase_blog_zettel` carries `status`, `claim`, `section`, `role`). Because `>` lines are strictly childless (`transfer_children`), a transfer cannot supply `key:: value` fields; creating a record without them would fail validation or leave broken frontmatter.
3. **Clean composition:** Chaining record creation + merge already works cleanly in a two-item bulk capture (`Ramen Nagi @eat/\n- status:: to_try\n\n@inbox+try-ramen > @eat/ramen_nagi`), where item 2 resolves the staged record from item 1 in one atomic transaction!

### Adjustment 3: Flatten Checkboxes Deterministically on Checkbox-Free Destinations

**Adjustment:** Both `bob notebooks check` (`src/native/notebooks/rules.rs:149`, code `notebook_checkbox`) and `bob records check` (`src/native/records/check.rs:487`, code `record_checkbox`) treat **any checkbox at any depth outside fenced code as a hard error**. Prose notes similarly forbid any `#task` checkbox (`holds-tasks`). Yet source tasks routinely own task requirements (`- [ ] ...`), dropped/carried reqs (`- [-]` / `- [>]`), or closed nested subtasks (`- [x] #task ...`).

Copying `S`'s children verbatim into a notebook or record would immediately corrupt the destination! Rather than refusing every task that has even one requirement (which would cripple real-world triage), we recommend **deterministic checkbox flattening** outside fenced code on non-task destinations:
- Pending requirement `- [ ] <text>` (stripping Bob-owned `[created_at:: ...]`) → `- <text>`
- Dropped requirement `- [-] <text>` → `- ~~<text>~~` (if not already struck)
- Carried requirement `- [>] <text>` → `- <text>`
- Closed nested `#task` subtask → clean title via `clean_title` (`- <title>` for done `[x]`, `- ~~<title>~~` for cancelled `[-]`)
- Plain checklist inside a note/drawer on Notebook/Record → `- <text>` (for `[ ]`) or `- ~~<text>~~` (for `[x]`/`[-]`)
- Fenced code blocks (` ``` `) → **preserved byte-for-byte** (matching `MG4`).

**Safety guarantees:**
1. Source task `S`'s cancelled tombstone keeps its **exact original bytes** (all requirements, logs, checkboxes, SASE block) untouched — zero data loss.
2. `merges[].consequences[]` emits an explicit `info` consequence row whenever ≥ 1 checkbox is flattened (`N checkboxes converted to plain bullets`), and `SectionBlockView` previews the exact flattened output *before* Return.
3. Post-merge `bob notebooks check`, `bob records check`, `bob prose check`, and `bob task reconcile` all remain **100% clean (zero new errors)**.

*(Alternative noted: if Bryan strictly prefers "refuse when source has checkboxes; user must clean up first," swapping flattening for a `merge_dest_forbids_checkboxes` refusal is a 10-line policy toggle inside the same sanitizer boundary.)*

### Adjustment 4: Respect Each Species' Native Stamping, Placement, and Heading Identity Rules

**Adjustment:** Do **not** force one generic area-section writer onto notebooks, records, and prose notes. Every species keeps its own native contract:
- **Notebook top-level (`@nb`) & H2 (`@nb#sec`)**: appends `- <title> [created::YYYY-MM-DD]` in the pre-H2 bullet region or H2 section (keeping `bob notebooks list`'s `last_note` date truthful!). Missing H2 uses notebook create-title casing (`format_notebook_section_create_title`).
- **Notebook sub-note (`@nb+id`)**: appends indented `- <title>` **unstamped** under bullet `^id` at any depth (matching `docs/notebooks.md`).
- **Record `## Notes` (`@album/stem` or `@album/stem#notes`)**: creates `## Notes` after frontmatter/walk line if absent; stamps `- *YYYY-MM-DD HH:MM* — <title>` (and signs when `agent.name_env` is active) if and only if the album declares `dated_notes: true` (9 of 10 live vault albums; `podcasts` has `dated_notes: false` and stays unstamped).
- **Record custom H2 (`@album/stem#sec`)**: matches existing H2 (refusing strict-prefix / edit-distance-1 near-duplicates and duplicate normalized H2s) or appends `## Title Case` / exact `#"Title"`, writing **unstamped** bullets (matching `src/native/records/render.rs:247`).
- **Prose section (`@prose#sec`)**: matches any eligible heading level (H2–H6) using prose's `heading_identity` / `heading_plain_identity` (so `#what-is-sase` matches `## 1. What is SASE?` and `#prompt-language-(macros)` matches `### 3.1 Prompt language (macros)`), inserts at the end of that heading's own body (before any child subheading) with F5/F6 blank-line spacing so `bob prose check` reports zero layout findings, and appends `## Title Case` / exact `#"Title"` at EOF if missing.
- **Reference H2 (`@ref/...#sec`)**: explicitly reserves `## Highlights` and `## Chapters` so Highlights sync and book chapter projections are never touched; matches or appends any other H2 (e.g., `## Notes`, `## Takeaways`) cleanly outside `<!-- highlights:begin --> ... <!-- highlights:end -->`.

### Adjustment 5: Keep Bare `@` Route Menu Lean (Do Not Dump 1,687 `ref/` Notes Into `@`)

**Adjustment:** Supporting `@ref/...#section` in the parser and `task_merge` engine does **not** mean adding 1,687 `ref/` notes to bare `> @` completion. Bare `> @` already lists 117 curated destinations (inboxes, areas, projects, notebooks, albums); dumping 1,687 references into it would ruin ranking signal and threaten the ≤ 50 ms keystroke budget (`decisions:capture-keystrokes-have-latency-budgets`). Instead:
- Keep bare `> @` identical to today's warm `capture-targets` inventory (inboxes, areas, projects, notebooks, albums).
- Enable `@1`–`@7` route scopes after `>` (covering `album`, `notebook`, `prose`, `leaf`, `root`, `project`, `area`).
- Support explicit `@ref/...#section` in the grammar and `bob task merge -i ref/... -s Section` (which also unlocks Obsidian `<ctrl+shift+m>` immediately!).
- Treat a dedicated opt-in `ref` route scope kind (e.g., `8: ref` backed by the warm ref index) as a clean, optional follow-up if Bryan frequently types `> @ref/...` from Mac Capture.

---

## 4. Target Semantics & Complete Destination Matrix

### 4.1 Decision Flow

```mermaid
---
title: "How does a > destination route?"
accTitle: "Transfer destination routing by note species and suffix"
accDescr: "A route scope or trailing album slash opens a picker. Otherwise three checks route task homes, notebooks and records, prose and reference sections, or refused species."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Picker token?**`"}}
  PICK["`**Open picker**<br/>@1..@7 or @album/`"]
  Q2{{"`**Task home?**`"}}
  HOME["`**Area or Project**<br/>@r moves; +id/#d/#s merges`"]
  Q3{{"`**Notebook or Record?**`"}}
  NBREC["`**Note-holding note**<br/>@nb top/#s/+id; @a/s Notes/#s`"]
  Q4{{"`**Prose/Ref with #s?**`"}}
  SEC["`**Section merge**<br/>Matched heading`"]
  REF["`**Refuse**<br/>Teaching error`"]
  Q1 -->|Yes| PICK
  Q1 -->|No| Q2
  Q2 -->|Yes| HOME
  Q2 -->|No| Q3
  Q3 -->|Yes| NBREC
  Q3 -->|No| Q4
  Q4 -->|Yes| SEC
  Q4 -->|No| REF
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3,Q4 decision
  class PICK,HOME,NBREC,SEC outcome
  class REF risk
```

*Figure 2 (rendered with `mmdc` 12.0.0: 836.7 × 938 px, 78.0% PDF fit): Destination routing starts with picker tokens (`@1..@7`, `@album/`, `+`), then resolves the note species and suffix to pick Move, species-native Merge, or a specific teaching refusal.*

### 4.2 Complete Destination Matrix

| Destination Syntax | Resolved Species | Verb / Mode | Placement & Bullet Format | Source Cancel Log Provenance | Bare/Invalid Refusal |
| --- | --- | --- | --- | --- | --- |
| `@area` / `@proj` | Area / Open Project | **Move** (`task_move`, `↪`) | End of `## Tasks` intake; identity & links repaired, ref `parent:` projected eagerly | *(none — task moved, not retired)* | Closed project → `move_dest_closed`; same note → `move_same_note` |
| `@home+id` | Area / Open Project | **Merge** (`task_merge`, `⤵`) | Depth-1 req in `^id`'s reqs zone (`[created_at::]` gated) | `🪢 LINKS: merged into [[T]]` | Closed/recurring target refused |
| `@home+id#drawer` | Area / Open Project | **Merge** (`task_merge`, `⤵`) | Plain bullet in task drawer (or `^prj` H2) | `🪢 LINKS: merged into [[T]]` | Reserved/ambiguous/near-duplicate drawer |
| `@home#section` | Area / Project | **Merge** (`task_merge`, `⤵`) | Plain bullet in H2 (Title Case if created) | `📥 merged into [[home#Section]]` | Structural/reserved/near-duplicate H2; open dependents refused |
| `@nb` | **Notebook** | **Merge** (`task_merge`, `⤵`) | Pre-H2 bullet region; `- <title> [created::YYYY-MM-DD]`; checkboxes flattened | `📥 merged into [[nb]]` | Open dependents refused |
| `@nb#section` | **Notebook** | **Merge** (`task_merge`, `⤵`) | Notebook H2 (created with notebook casing if missing); `- <title> [created::YYYY-MM-DD]`; checkboxes flattened | `📥 merged into [[nb#Section]]` | Reserved/near-miss/ambiguous H2; open dependents refused |
| `@nb+note-id` | **Notebook** | **Merge** (`task_merge`, `⤵`) | Indented under bullet `^note-id` at any depth; **unstamped** `- <title>`; checkboxes flattened | `📥 merged into [[nb#^note-id]]` | Missing/fenced/heading ID (`notebook_parent_not_found`); open dependents refused |
| `@nb+note-id#x` | **Notebook** | **Refuse** | — | — | `transfer_notebook_drawer`: *"notebooks hold notes, not task drawers — use `@nb+note-id` or `@nb#section`"* |
| `@album/` | **Album** (picker) | **Incomplete** (`record_target`) | Opens `record_target` picker listing existing records in `album/` | — | `incomplete_transfer_record` at submit |
| `@album/<stem>` | **Record** | **Merge** (`task_merge`, `⤵`) | `## Notes` (created if absent, preserving walk line); `- *YYYY-MM-DD HH:MM* — <title>` when `dated_notes: true`, else `- <title>`; checkboxes flattened | `📥 merged into [[album/stem#Notes]]` | Missing record → `record_not_found`; broken album → `album_schema_invalid`; open dependents refused |
| `@album/<stem>#section` | **Record** | **Merge** (`task_merge`, `⤵`) | `#notes` → same as above; other H2 resolved/created at EOF, **unstamped** `- <title>`; checkboxes flattened | `📥 merged into [[album/stem#Section]]` | `#hide` unquoted → teach `#"hide"`; near-duplicate/ambiguous H2 refused; open dependents refused |
| `@album/^stem` | **Album** (create) | **Refuse** | — | — | `transfer_destination_create_unsupported`: *"transfers fold into an existing record (`@album/<stem>`); create a new record with `@album/` first"* |
| `@prose` | **Prose** | **Refuse** | — | — | `prose_holds_no_tasks` (with rewrite to `@prose#`): *"pick a section with `@prose#<section>`"* |
| `@prose#section` | **Prose** | **Merge** (`task_merge`, `⤵`) | Matched heading (H2–H6 via `heading_identity`, or appended `## Title` at EOF); plain bullet with F5/F6 spacing; `#task` & reqs flattened | `📥 merged into [[prose#<Raw Heading>]]` | Ambiguous/near-duplicate heading; open dependents refused |
| `@ref/...` | **Reference** | **Refuse** | — | — | `ref_needs_section`: *"reference notes need a section: `@ref/...#notes`"* |
| `@ref/...#section` | **Reference** | **Merge** (`task_merge`, `⤵`) | Non-managed H2 (created at EOF if missing, outside Highlights markers); plain bullet; `#task` & reqs flattened | `📥 merged into [[ref/...#Section]]` | `## Highlights` / `## Chapters` → `merge_section_reserved`; open dependents refused |
| `@album` (bare) | **Album note** | **Refuse** | — | — | `album_holds_no_tasks` (rewrite to `@album/`): *"pick an existing record with `@album/`"* |
| `@album/tracks/…` | **Track** | **Refuse** | — | — | `record_tracks_route`: *"tracks are generated by `bob albums sync`"* |
| `@root`, `@bank`, `@day`, `@period`, `@done`, `@mail`, untyped | **Non-eligible** | **Refuse** | — | — | Species-specific refusal (`root_holds_no_tasks`, `bank_holds_no_tasks`, `transfer_dest_unsupported`, etc.) |

### 4.3 Special Source Interactions Verified

- **Reading task (`#ref`) source (the exact `image-1.png` scenario):**
  - `note_tasks::clean_title` (`src/native/note_tasks.rs:464`) already strips `#task #ref`, inline fields, and agent links, turning `- [ ] #task #ref [[ref/chat/athena_root_disk_failure_forecast|How long until athena's root disk fails?]] ... ^ref-athena-root-disk-failure-forecast` into the clean wikilink `[[ref/chat/athena_root_disk_failure_forecast|How long until athena's root disk fails?]]`.
  - Source retirement cancels the reading task in place (`[-]`) while keeping its `^ref-...` anchor intact, so `ref/chat/...`'s managed embed `![[dev#^ref-...]]` and `parent: "[[dev]]"` remain valid, and nightly `bob task archive` repairs them on archive.
- **Question task (`QUESTION`) source:**
  - `decisions:questions-file-before-done` explicitly exempts cancel and merge from requiring a filed question record. If the question already carries an `🅰️ **ANSWER:**` bullet, `task_merge` copies it as an ordinary note beneath the title bullet with `🅰️ **ANSWER:**` stripped (existing `MG32`).
- **Direct SASE block on source:**
  - Stays on the cancelled tombstone and is never copied into destination prose (existing `MG29`).
- **Open dependents on source:**
  - Every non-task destination (`NotebookTop`, `NotebookSubNote`, `RecordNotes`, and `Section` on any species) refuses when `S` has open dependents (`merge_section_has_dependents`), because a note bullet cannot satisfy a task dependency.
- **Idempotency (`MG16`):**
  - Every new container writes a canonical `📥 merged into [[...]]` entry in S's direct Cancel Log (matching `src/native/log_history/classify.rs:129` automatically). Re-running the same `>` line detects that exact entry and returns `unchanged` with zero writes.
- **Same-draft create-then-merge chaining:**
  - Because `plan_transfer_item` resolves destinations against `load_staged_snapshot(planner, &request.bob_dir)`, a multi-item capture that creates a notebook (`@dev^k8s@ ... %n`) or record (`Ramen Nagi @eat/`) in item 1 and merges a task into it (`@inbox+tip > @dev_k8s` or `@inbox+try > @eat/ramen_nagi`) in item 2 succeeds atomically in one transaction.
- **Prose-bound albums (e.g., `sase_blog_zettel` → `sase_blog_contents.md`):**
  - Merging into a zettel beat (`@dev+x > @sase_blog_zettel/interfaces`) only appends to `## Notes` or a custom H2, leaving YAML story-order fields (`status`, `section`, `role`, `host`, `order`, `placement`) untouched. Merging into the prose note (`@dev+x > @sase_blog_contents#what-is-sase`) never alters headings or `align` state.

---

## 5. Grammar, Completion, Route Scopes & Sigil Aliases (`bob-cli`)

### 5.1 Grammar Revision 59 & Claim-Order Safety Proof

Bump `GRAMMAR_REVISION` from `58` to `59` (`src/native/capture_language/mod.rs`) and place `transfer` **before** `notebook` and `record` in both `draft.rs` and `editor_parse.rs` (after whole-draft Go To `/` / `//` / `@route^id`).

**Why this cannot regress ordinary record or notebook captures:**
`scan_transfer_line` claims a line **only** when every token before standalone/glued `>` satisfies `is_source_like` (starts with `@` and carries a task block-ID marker `+`/`:`/`^`) and is not inside protected markup or escaped via `\>` (`src/native/capture_language/transfer.rs:285`). Therefore:
- `@eat/ Best > worst ramen` — starts with `@eat/` (not `is_source_like`) → **Unclaimed**, falls through to Record.
- `Rating > 5 @eat/` — starts with `Rating` (not `is_source_like`) → **Unclaimed**, falls through to Record.
- `@eat/ramen_nagi` + child `- notes:: a > b` — parent line has no `>` → **Unclaimed**, falls through to Record.
- `@dev_tools Note a > b` — starts with `@dev_tools` (no `+id`) → **Unclaimed**, falls through to Notebook.
- `@dev+id \> @question/stem` — escaped `\>` strips the backslash and falls through to Record/Notebook/ordinary capture, preserving literal `>`.
- **Source validation stays strict:** keep `first_notebook_task_route` on `sources` only (never on `destination`), so `@about_abby+id > @dev` still refuses with a clear source error (`notebook_holds_no_tasks`).

### 5.2 Extended Destination Token Grammar (`transfer.rs`)

Extend `parse_destination_token` with zero new sigils:

1. **Configured route scope (`@<digit>[query]`):**
   - Pass `options.route_scopes` into transfer destination scanning (or inspect the transfer destination token in `route_scope_tokens_for_item_with_sase` by allowing `EditorMode::TaskMove | EditorMode::TaskMerge` when the scope token is the destination token after `>`).
   - Emit `SpanKind::RouteScope` + `TransferNeed::Destination`; refuse unresolved scopes with `route_scope_unresolved` at execution.
2. **Album / record / path-qualified route (`@<seg1>/<seg2>[/<seg3>...]`):**
   - Trailing slash (`@<dir>/`):
     - If `<dir>` is a configured album (checked via `RecordRoutePolicy` in editor/strict parse): `TransferScan::Incomplete { need: TransferNeed::RecordTarget }` (code `incomplete_transfer_record`).
     - If `<dir>` is a broken album or album noun alias (`@restaurant/`): reuse `album_schema_invalid` / `record_type_as_folder` teaching refusal.
     - Otherwise: `record_folder_not_record` / `transfer_destination_marker`.
   - `@<dir>/^stem`: refuse `transfer_destination_create_unsupported`.
   - `@<dir>/tracks/...`: refuse `record_tracks_route`.
   - `@<dir>/<stem>` (no `#`, no `+`): `TransferDestinationKind::Record` (resolved dynamically against `RecordRoutePolicy` / `VaultSnapshot`; if non-album like `@ref/chat/foo`, refuses bare with `ref_needs_section` or `transfer_dest_unsupported`).
   - `@<path>#` (trailing `#` after `@<dir>/<stem>` or `@ref/sub/stem`): `TransferScan::Incomplete { need: TransferNeed::Section }`.
   - `@<path>#<section>` or `@<path>#"Exact Title"`: `TransferDestinationKind::Section` with multi-segment `route` (e.g., `question/how_much_longer_...` or `ref/chat/athena_...`).
3. **Existing vault-root forms (`@route`, `@route+id`, `@route+id#drawer`, `@route#section`):**
   - Lexically unchanged! Semantic species resolution (using `NotebookRoutePolicy` / frontmatter in `editor_parse` and `VaultSnapshot` in `capture`/`task_merge`) decides whether bare `@route` is `task_move` (area/project) or `task_merge` (notebook), and whether `@route+id` is a task merge (area/project) or notebook sub-note merge (notebook).

### 5.3 Completion, Route Scopes, and Sigil Aliases

1. **Fix `RouteCandidate` for albums in `TransferCompletionRole::DestinationRoute`:**
   - Currently `record_aware_route_candidate` (`src/native/capture_complete/candidates.rs:68`) formats album rows with a trailing space (`"question/ "`) when not item-leading and labels them `"❓ New question · 3"`.
   - Inside `DestinationRoute`: strip the trailing space (`replacement: "question/"`), set `continuation: { cursor: replacement_start + route.len(), next_missing_field: false, rewrite: false }`, and use the neutral collection label `"❓ Questions · 3"` (never `"New question"`).
2. **Wire `record_target` completion into `> @album/[query]`:**
   - In `src/native/capture_complete/records.rs` and `engine.rs`, when `transfer_role` is `TransferCompletionRole::RecordTarget { album }`, invoke the existing `record_target` candidate builder for `album` with `replacement` covering `@album/[query]` and `replacement` string `@album/<stem>` (no trailing space!).
   - In Bob Mac Capture (`CaptureRecordPresentation.swift:1361`), ensure `record_target` inside a transfer item accepts with Tab/Return directly and does not trigger record-creation `next_missing_field`.
3. **Wire record H2 section completion into `> @album/<stem>#`:**
   - Add `TransferCompletionRole::RecordSection { album, stem }` (or generalize `TransferCompletionRole::Section { route }` to accept `album/stem` and `ref/sub/stem`!).
   - List the record's existing H2 headings (always offering `Notes` if absent) + `New section` create row + near-duplicate warning — reading **only that single record file** (matching `decisions:record-section-bullets-select-record-h2s`).
4. **Preserve notebook section & note-bullet menus in `transfer_assist.rs`:**
   - `> @nb#` already returns `notebook_section` rows + `NotebookCreate`; teach `scope_transfer_sections` to skip `project_h2_drawers` override when the target is a notebook or prose note (avoiding duplicate create rows and preserving prose numbered-heading replacements!).
   - `> @nb+` already returns notebook note bullets (`item_kind: "note"`); teach `scope_merge_targets` to allow `item_kind == "note"` rows (and keep ID-less rows eligible for `Add block ID`!), giving them a notebook-accurate consequence: `"⤵ merge as sub-note under [[nb#^id]] — copies source notes here and retires the source"`.
5. **Species-aware bare destination hints in `transfer_assist.rs`:**
   - Area / open Project (`DestinationNote`): *"type `+` to merge into a task in `dev` — `@…+id` merges, `@…#section` merges into a section"* (unchanged).
   - Notebook: *"merges as a top-level note in `dev_tools` — type `#` for a section or `+` for a sub-note"*.
   - Existing Record: *"merges into `## Notes` — type `#` for another section"*.
6. **Enable `@1`–`@7` route scopes + `route_scope_expand: unique` after `>`:**
   - Update `route_scope_tokens_for_item_with_sase` (`draft.rs:242`) and `scope_destination_is_proved` (`auto_apply.rs:730`) to prove scoped replacements in transfer destination slots (`@1q` → `@question/` + opens `record_target`; `@2lin` → `@linux` + overtype; `@3s` → `@sase_blog_contents#` + opens prose sections; `@4–@7` → `@home` + overtype).
   - Look at the resulting 2-keystroke workflows with Bryan's live `config.yml`:
     - `@dev+id > @1q` → auto-expands `@question/` → opens Question records → filter + Return!
     - `@dev+id > @2tool` → auto-expands `@dev_tools` → Return (top-level) or `/git` (section) or `,work` (sub-note)!
     - `@dev+id > @3s` → auto-expands `@sase_blog_contents#` → opens prose headings → filter + Return!
7. **Sigil aliases (`capture_rewrite.rs`):**
   - Allow `.` → `@` right after `> ` (when the destination slot is empty, matching `Buy milk .` → `Buy milk @`), so `@dev+id > .1q` and `@dev+id > .2dev` work without Shift!
   - Keep `/` → `#` and `,` → `+` working after bare `@nb` and `@area`/`@proj` destinations; keep `/` literal on `@album` and `@album/stem` paths so record path typing is never disrupted.

### 5.4 Latency Budget Audit (`decisions:capture-keystrokes-have-latency-budgets`)

| Keystroke Lane | Budget (Mac p95) | Added Work | Scaling |
| --- | --- | --- | --- |
| `capture-parse` | ≤ 25 ms post-commit | Pure lexical `scan_transfer_line` (O(line)); 1-file head check only when destination is prose/ref; existing bounded `notebook_policy` / `record_policy` | **O(1)** (zero vault scans) |
| `capture-complete` (`> @`, `> @1..@7`) | ≤ 50 ms | Reuses warm `scan_completion_route_inventory` already budgeted in `decisions:route-scopes-cover-task-homes` | **O(1)** warm cache |
| `capture-complete` (`> @album/`) | ≤ 100 ms picker open | Existing per-album `RecordCatalog` folder index (one folder, never vault-wide) | **O(records in 1 album)** |
| `capture-complete` (`> @nb#`, `@nb+`, `@a/s#`, `@prose#`) | ≤ 50 ms | Single destination file read only (never sibling bodies) | **O(1 file)** |
| `capture --dry-run` | ≤ 150 ms settled | Settled lane only; pure `task_merge` over staged snapshot | Unchanged from existing section merge |

---

## 6. Engine Architecture, CLI (`bob task merge`), and JSON Contracts

### 6.1 Pure `task_merge` Container Model (`src/native/task_merge/`)

Extend `MergeContainer` (`src/native/task_merge/types.rs`) and `containers.rs` cleanly:

```rust
pub(crate) enum MergeContainer {
    Task(TaskLocator),
    Drawer(TaskLocator, DrawerSelector),
    /// H2 (or prose heading) on an Area, Project, Notebook, Record, Prose, or Ref note.
    Section { note: String, selector: DrawerSelector },
    /// Bare notebook top-level note region (`@nb`).
    NotebookTop { note: String },
    /// Sub-note under an existing notebook note bullet (`@nb+id`).
    NotebookSubNote { note: String, block_id: String },
    /// Bare existing record note (`@album/stem`) targeting `## Notes`.
    RecordNotes { album: String, stem: String },
}
```

Key engine design details:
- **Pure snapshot resolution:** Classify the resolved destination file directly from `snapshot.notes` (frontmatter `type:` + path checks for `root.md`, `bank.md`, `done/`, `ref/`, `tracks/`, `_generated/`). For a `Record` destination, parse `<album>.md`'s `record.dated_notes` directly from `snapshot.notes` — zero filesystem I/O inside `plan_task_merge`.
- **Single note-stamp clock:** Pass `MergeContext::close_minute` (already present!) and optional `agent_signer: Option<AgentSignature>` into `plan_task_merge` so record `## Notes` bullets share the exact merge minute (`- *YYYY-MM-DD HH:MM* — <title>`) and agent signature (`· 🤖 HOST.NAME`) with source retirement `[closed_at::]` and Cancel Log entries.
- **Unify `RecordNotes` and `Section` for `#notes`:** On a `Record` note, both `RecordNotes` and `Section { selector: "notes" }` route through one shared helper that respects `dated_notes: true|false`, preserves the first-body walk line when creating `## Notes`, and refuses duplicate `## Notes` headings (`ambiguous_section`).
- **Payload sanitizer:** Extend `sanitize_copied_payload` with a `CheckboxPolicy` parameter:
  - `Keep` for `Task`, `Drawer`, and Area/Project `Section` (byte-identical to existing `MG1–MG34`!).
  - `FlattenToBullets` for `Notebook`, `Record`, `Prose`, and `Ref` (returns `(sanitized_text, flattened_count)` so `MergeRecord::consequences` emits `{ kind: "checkboxes_flattened", tone: "info", text: "N checkboxes converted to plain bullets" }` when `flattened_count > 0`).
- **Write order:** Unchanged copy-then-retire order (destination note → daily note if Pomodoro links pruned → source notes last), with digest carry and guarded staged writes.

### 6.2 `bob task merge` CLI (Zero New Flags, Ready for Obsidian `<ctrl+shift+m>`)

Extend `merge_container` in `src/native/task_merge/command.rs` using the existing `-i` and `-s` options (fully compliant with `cli_rules.md` — no new flags, alphabetical help preserved):

```bash
bob task merge -i dev_tools inbox:tip                     # Notebook top-level note
bob task merge -i dev_tools -s Git inbox:tip              # Notebook ## Git section
bob task merge -i dev_tools:worktrees inbox:tip           # Notebook sub-note under ^worktrees
bob task merge -i question/athena_disk dev:ref-forecast   # Record ## Notes
bob task merge -i question/athena_disk -s Sources dev:x   # Record ## Sources
bob task merge -i sase_blog_contents -s "What is SASE?" x # Prose heading section
bob task merge -i ref/papers/foo -s Notes dev:x           # Reference ## Notes
```

When `-i <NOTE>` (no `-s`, no `:id`) resolves to an Area or Project, `bob task merge` keeps its exact existing teaching refusal (`merge_into_note_without_section`: *"a note holds tasks; use `bob task move -t dev`, or name a section with -s"*). When it resolves to a Prose or Ref note without `-s`, it refuses with a teaching error naming `-s`.

**Strategic payoff for `bob.md#^better-ctrl-shift-m`:** When Obsidian's `<ctrl+shift+m>` adds merge-to-task/drawer/section/notebook/record/prose/ref support, `bob-navigation-hotkeys` can preview with `bob task merge -d -f json` and commit with `bob task merge -f json` (just as the Obsidian Links stage already does per `docs/task-merge.md`), avoiding a second JavaScript implementation of checkbox flattening, record dating, prose heading matching, or Cancel Log provenance.

### 6.3 Strictly Additive Schema-1 JSON Extensions

All changes keep `schema_version: 1` and omit new fields when absent so older Mac Capture or CLI consumers degrade gracefully (`decisions:mac-capture-is-a-thin-client`):

- **`capture-parse` (`transfer.destination`):**
  - `kind`: existing `"note" | "task" | "drawer" | "section"` plus `"notebook_top" | "notebook_sub_note" | "record_notes"`.
  - Additive fields: `note_kind?: "area"|"project"|"notebook"|"record"|"prose"|"ref"`, `emoji?: string`, `album?: string`, `stem?: string`.
  - `mode`: `"task_merge"` whenever `destination` is a notebook, record, prose section, ref section, task, drawer, or section; `"task_move"` *only* for bare area/project task homes.
- **`capture --dry-run` / `capture` / `bob task merge` (`merges[].target`):**
  - `kind`: existing `"task" | "drawer" | "section"` plus `"notebook_top" | "notebook_sub_note" | "record_notes"`.
  - Additive fields: `note_kind?: string`, `emoji?: string`, `note_title?: string`, `breadcrumb?: string[]`.
- **`transfer_pending` (dry-run failure envelope):**
  - `need`: adds `"record_target"`.
  - Additive `album?: { stem, title, emoji }` when completing `@album/`.
  - `forms[]`: context-narrowed to the active species (generic 4-row guide at `> `, record-focused 2-row guide at `> @album/`, section-focused at `> @note#`).
- **`section_blocks[]`:**
  - Emitted for **all** note-container merges (area/project H2, notebook top/H2/sub-note, record `## Notes`/H2, prose heading, ref H2).
  - Additive `container_kind?: "section" | "top_notes" | "sub_note"` and `note_kind?: string`, `emoji?: string` (keeping `heading` populated — e.g. `"Notes"`, `"Top notes"`, or `"^worktrees"` — so older Swift builds render cleanly without modification!).

---

## 7. Beautiful UX & Visual Design (Bob Mac Capture & CLI)

### 7.1 Live Editor Line: Instant Peripheral Clarity

In Bob Mac Capture's editor, the `>` arrow already switches color from **blue** (`task_move`) to **purple** (`task_merge`) based on `capture-parse`'s `mode` (`Sources/CaptureCore/CompletionRowContent.swift:298`). With `capture-parse` reporting `mode: "task_merge"` for notebooks and records:
- Typing `@dev+task > @bob` paints `>` **blue** (Move `↪`).
- Typing `@dev+task > @dev_tools` immediately paints `>` **purple** (Merge `⤵`), signaling visually that the task will fold into a note rather than move as a task!
- Typing `@dev+task > @question/how_much_longer_...` paints:
  - `@dev+task` in source styling (`transfer_source`),
  - `>` in **purple** (`transfer_arrow`),
  - `@question/how_much_longer_...` in destination styling **with the `?` album emoji overlay** (`RecordRouteEmojiOverlay` extended to read `transfer.destination.emoji` on record transfer destinations!).
- Typing `@dev+task > @1`, `@2`, `@3` opens the exact `CaptureRouteScopeMenuHeader` (`Albums`, `Notebooks`, `Prose` + digit legend `1 2 3 4 5 6 7`).

### 7.2 Before & After: Bryan's `image-1.png` Scenario

Compare what Bryan saw in `image-1.png` with the proposed live preview card:

```text
Draft:  @dev+ref-athena-root-disk-failure-forecast > ?question/how_much_longer_...
        ├──────────── transfer_source ────────────┤ ↑ ├──── transfer_destination ────┤
                                                 purple (merge)

┌─▌ ⤵  Merge 1 task                                                                 ┐
│ ▌ ○  How long until athena's root disk fails?   [Todo → Cancelled]      dev.md:56 │
│ ▌    title only                                                                   │
│ ▌ │  ↓ into                                                                       │
│ ▌ ❓ How much longer do you predict I have until my root disk on athena fails?    │
│ ▌    [§ Notes]                               question/how_much_longer_….md:14     │
└───────────────────────────────────────────────────────────────────────────────────┘

  ≡  § Notes · question/how_much_longer_….md · line 14
┌─▌ ## Notes                                                                        ┐
│ ▌ - *2026-12-23 12:45* — Answers [[dev#^disk-athena-failure-predict]].            │
│ ▌   … 2 unchanged lines                                                           │
│ ▌ + - *2026-12-23 13:10* — [[ref/chat/athena_root_disk_failure_forecast|How long  │
│ ▌     until athena's root disk fails?]]                                           │
└───────────────────────────────────────────────────────────────────────────────────┘
                                                  [Discard] [Preview] [⌃↩ Open] [Merge]
```

And for a **Notebook section** with a flattened requirement:

```text
Draft:  @inbox+git-worktree-setup > @dev_tools#git

┌─▌ ⤵  Merge 1 task                                                                 ┐
│ ▌ ○  Use git worktrees for parallel agents      [Todo → Cancelled]     inbox.md:8 │
│ ▌    2 notes copied                                                               │
│ ▌ │  ↓ into                                                                       │
│ ▌ 📓 Developer tools  [§ Git]  [new]                               dev_tools.md:24│
│ ▌    ℹ 1 checkbox converted to a plain bullet                                     │
└───────────────────────────────────────────────────────────────────────────────────┘

  ≡  § Git · dev_tools.md · line 24   [New]
┌─▌ + ## Git                                                                        ┐
│ ▌ +                                                                               │
│ ▌ + - Use git worktrees for parallel agents [created::2026-12-23]                 │
│ ▌ +   - Keep bare repo alongside worktree dirs                                    │
│ ▌ +   - Test `git worktree prune` on cleanup                                      │
└───────────────────────────────────────────────────────────────────────────────────┘
```

Visual polish upgrades in `CaptureTransferCardView.swift` & `CaptureTransferPresentation.swift`:
1. **Replace the fallback `circle.dashed` icon** on non-task destination rows with species-authentic marks:
   - Record: album `emoji` badge (`❓`, `🍽️`, `📇`, `🎬`, …)
   - Notebook: `book.closed` (or `📓`) + note display title + optional muted breadcrumb (`dev`)
   - Prose: `doc.richtext` + prose display title
   - Reference: `bookmark` + reference title
   - Area / Project section: `doc.text` (replacing `circle.dashed`)
2. **Container capsules:** `[§ Notes]`, `[§ Git]`, `[top notes]`, `[› ^worktrees]`, plus dashed `[new]` capsule whenever `target.created == true` (including when `## Notes` is created on a note-less record!).
3. **Calm context-narrowed `transfer_pending` card:** At `> @question/`, shows `⇢ 1 task ready — pick a record in ❓ Questions` directly above the `record_target` list so Bryan never sees irrelevant `@note+task#drawer` rows while picking a Question record.
4. **Actionable `⌃↩ Open`:** `open_notes[]` targets the exact destination file and landing line (`question/...md:18`, `dev_tools.md:26`, `sase_blog_contents.md:21`).
5. **Footer button verb:** Already switches dynamically to **Merge** (from `CaptureTransferPresentation.primaryActionTitle`) for every non-home merge!

### 7.3 Terminal Human Output (`bob capture` & `bob task merge`)

```text
⤵ Merged 1 task into ❓ “How much longer do you predict I have until my root disk on athena fails?” · question/how_much_longer_….md › Notes
  ⊘ How long until athena's root disk fails?   dev.md:56 · Todo → Cancelled · title only
```

```text
⤵ Merged 1 task into 📓 “Developer tools” · dev_tools.md › Git (new)
  ⊘ Use git worktrees for parallel agents      inbox.md:8 · Todo → Cancelled · 2 notes copied
  ℹ 1 checkbox converted to a plain bullet
```

---

## 8. Alternatives Considered & Trade-Offs

| Approach | How It Works | Pros | Cons / Why Rejected or Chosen |
| --- | --- | --- | --- |
| **A. Introduce a separate operator (`>>`) for non-task note merges** | Keep `>` for area/project only; add `>>` for notebooks, records, prose | Avoids changing `>` claim order | Breaks *"the destination decides"* (`decisions:notebook-routes-write-notes`, `docs/task-merge.md`), adds a new sigil to memorize, and **still** leaves `@dev+id > @question/stem` silently corrupting records! **Rejected.** |
| **B. Keep `>` area/project-only and refuse notebooks/records explicitly** | Put `>` ahead of record/notebook only to emit a refusal | Fixes `image-1.png` silent corruption cheaply | Directly contradicts Bryan's workflow need (folding tasks into records/notebooks/prose) and leaves `<ctrl+shift+m>` unable to migrate tasks into non-home notes. **Rejected.** |
| **C. Allow `>` into *any* `.md` file via arbitrary path + `#section`** | Drop frontmatter type check in `containers.rs`; write raw bullets anywhere | Smallest engine diff | Corrupts `root.md`, `bank.md`, `AGENTS.md`, `area.md`, `tracks/`, `## Highlights`; breaks `notebook_checkbox` and `record_checkbox` on tasks with reqs; misses notebook `[created::]` and record `dated_notes` conventions. **Rejected.** |
| **D. Species-allowlisted `>` + unified `task_merge` engine (Recommended)** | Grammar 59 claim reorder + explicit allowlist (`Area`, `Project`, `Notebook`, `Record`, `Prose#s`, `Ref#s`) + species-native writers & checkbox flattening + `@1..@7` route scopes + Bob Mac Capture species UI | Fixes `image-1.png`; zero new sigils; 100% check-clean (`reconcile`, `notebooks check`, `records check`, `prose check`); unlocks `bob task merge` for Obsidian `<ctrl+shift+m>`; preserves latency budgets | Largest upfront surface (touches grammar, completion, `task_merge`, `capture`, and Mac Capture); requires Grammar 59 bump and a new decision record. **Recommended.** |

---

## 9. Governing Decisions & Proposed New Decision Record

### Governing Decisions Consulted (`sase memory read roster:decisions`)

- `decisions:notebook-routes-write-notes` — *"the destination decides"*; `@nb`, `@nb#section`, `@nb+id` write notes and never checkboxes.
- `decisions:record-section-bullets-select-record-h2s` — record H2 resolution rules, near-match/ambiguous refusals, `#hide` distinction, single-record menu reads.
- `decisions:prose-notes-are-owned-prose` — prose notes hold no `#task`, require `#section` in capture, match via `heading_identity`, and never reorder/reflow authored text.
- `decisions:mac-capture-is-a-thin-client` — `bob-cli` owns grammar, completion, previews, and writes; Bob Mac Capture decodes additive JSON with `decodeIfPresent`.
- `decisions:capture-keystrokes-have-latency-budgets` — frozen Mac p95 budgets; zero vault-scale or tasks×lines work per keystroke; state lane cost + bench before/after.
- `decisions:route-scopes-cover-task-homes` & `decisions:route-scopes-expand-unique-word-boundary-matches` — `@1`–`@7` route scopes and rule-B unique auto-apply.
- `decisions:capture-sigils-say-where-what-how` — zero new sigils; `@` where, glued `#` place, `+` existing parent.
- `decisions:task-block-anatomy`, `decisions:task-owned-sase-blocks`, `decisions:questions-file-before-done` — source task child classification, Zone-4 SASE exclusion on non-task merges, answer-as-note copy.
- `decisions:reference-parent-is-projected-eagerly` — reading-task move vs. cancel/tombstone residence behavior.
- `decisions:vault-root-is-path-canonical`, `decisions:bank-hub-is-path-canonical-never-area`, `decisions:album-tracks-are-stored-projections` — explicit refusal boundaries for hubs and generated tracks.
- `decisions:bob-cli-releases-ride-a-daily-train` — additive wire fields; daily release train compatibility.

### Proposed New Decision Record

Record the core policy in a new decision strand (e.g., `decisions:transfer-destination-species-decides`) once approved:
- **Claim:** In `>` capture transfers and `bob task merge`, the destination's note species decides whether bare `@dest` moves a task (area/open project) or merges as a species-native note (notebook top-level, record `## Notes`), with an explicit species allowlist (`Area`, `Project`, `Notebook`, `Record`, `Prose#s`, `Ref#s`), deterministic checkbox flattening on checkbox-free/task-free destinations, and picker-only `@album/` handling.

---

## 10. Recommended Phased Implementation Plan

### Phase 1 — Pure `task_merge` Engine & `bob task merge` CLI (`bob-cli`)
- Add `MergeDestinationSpecies` allowlist and extend `MergeContainer` (`NotebookTop`, `NotebookSubNote`, `RecordNotes`, plus multi-species `Section`).
- Implement species-native container resolution & placement (notebook top/H2/sub-note with `[created::]` rules; record `## Notes`/H2 with snapshot-parsed `dated_notes` + walk-line preservation + agent signer; prose `heading_identity` H2–H6 + F5/F6 spacing; ref H2 reserving `## Highlights`/`## Chapters`).
- Implement deterministic `CheckboxPolicy::FlattenToBullets` sanitizer + `checkboxes_flattened` consequence row; preserve byte-identical behavior for existing `MG1–MG34`.
- Extend Cancel Log provenance & idempotency matching (`[[nb]]`, `[[nb#^id]]`, `[[album/stem#Notes]]`, `[[prose#Heading]]`, `[[ref/...#Section]]`).
- Extend `bob task merge` CLI (`command.rs`) with zero new flags and additive `MergeTargetDescriptor` fields (`note_kind`, `emoji`, `note_title`, `breadcrumb`).
- **Verification vectors (`MG35–MG46`):** notebook top/section/sub-note, record `## Notes` (dated & undated + created `## Notes` preserving walk line) & custom H2, prose numbered H2/H3, ref H2 + `## Highlights`/`## Chapters` refusal, checkbox flattening (`bob notebooks check` / `bob records check` / `bob prose check` / `bob task reconcile` all clean), idempotency re-runs, open-dependent refusals, and `#ref` reading-task source merge.

### Phase 2 — Capture Grammar 59, Execution, and Dry-Run Preview (`bob-cli`)
- Bump `GRAMMAR_REVISION` to `59`; reorder `transfer` claim ahead of `notebook` and `record` in `draft.rs` and `editor_parse.rs` (preserving `\>` escape and source-only `first_notebook_task_route`).
- Extend `transfer.rs` destination lexer (`@<digit>` scopes, `@album/`, `@album/stem`, `@album/stem#sec`, `@ref/...#sec`, `@album/^stem` refusal, `tracks/` refusal).
- Update `capture/transfer.rs` to route bare non-task species to `plan_explicit_merge` (not `task_move`), pass agent signer for `dated_notes`, emit `section_blocks[]` (with additive `container_kind`, `note_kind`, `emoji`) for all note-container merges, and set `open_notes[]` to the exact landing line.
- Update `transfer_pending.rs` with `record_target` need, optional `album` metadata, and context-narrowed `forms[]`.
- Verify same-batch create-then-merge chaining and zero regression across all existing record/notebook/transfer/merge-in test suites.

### Phase 3 — Capture Completion, Route Scopes & Sigil Aliases (`bob-cli`)
- Enable `@1`–`@7` route scopes + `route_scope_expand: unique` inside `>` destination slots (`draft.rs`, `auto_apply.rs`).
- Fix album rows in `DestinationRoute` (no trailing space, collection label instead of `"New <noun>"`, continuation into `record_target`).
- Wire `> @album/` → `record_target`, `> @album/stem#` → single-file record H2 menu, `> @nb#` / `> @nb+` → preserved notebook menus with notebook-accurate consequences, `> @prose#` → prose heading menu, and species-aware bare destination hints.
- Enable `.` → `@` sigil alias right after `> ` in `capture_rewrite.rs`.
- Run `scripts/dev/bench_capture` before/after to verify zero lane-budget regression (`decisions:capture-keystrokes-have-latency-budgets`).

### Phase 4 — Bob Mac Capture Presentation (`bob-mac-capture`)
- Decode additive `note_kind`, `emoji`, `note_title`, `breadcrumb`, `container_kind`, and `transfer_pending.album` with `decodeIfPresent`.
- Extend `RecordRouteEmojiOverlay` to paint album emoji badges on record `transfer_destination` spans.
- Guard `record_target` acceptance inside transfer items so Tab/Return selects the record instead of invoking `next_missing_field`.
- Upgrade `CaptureTransferCardView` destination icons (album emoji, notebook, prose, ref, area/project — replacing `circle.dashed`), container capsules (`[top notes]`, `[› ^id]`, `[§ Notes]`), `SectionBlockView` captions for `top_notes`/`sub_note`, and context-narrowed `transfer_pending` header (`pick a record in ❓ Questions`).
- Verify with `just portable-check`, scratch Mac compile/typecheck, and `Scripts/macos-ci-check` (and `--landed` after push).

### Phase 5 — Docs & Decision Record (`bob-cli`, `bob-mac-capture`)
- Update `docs/capture.md` (Grammar 59 entry + `>` transfer section), `docs/reference/capture-syntax.md`, `docs/task-merge.md` (new containers + `MG35–MG46`), `docs/notebooks.md`, `docs/records.md`, `docs/prose.md`, and Mac Capture docs; run `just docs-check`.
- Add `decisions:transfer-destination-species-decides` via `/sase_memory_write`.

---

## 11. Open Design Questions for Bryan (Optional Confirmations)

Everything above works out of the box with strong defaults; only two small preferences warrant an explicit confirmation during planning:
1. **Checkboxes on Notebook / Record / Prose merges:** Confirm whether **automatic flattening to plain bullets** (recommended, with preview diff + `N checkboxes converted` consequence and untouched tombstone) is preferred over **hard refusal** when a source task owns requirements or closed subtasks.
2. **Untyped legacy notes:** Confirm whether refusing untyped notes in `>` (recommended — explicit allowlist protects `root.md`, `bank.md`, `area.md`, `AGENTS.md`, `_generated/`) is desired, or if `bob task merge -i <untyped> -s <Section>` should include an explicit escape hatch for legacy vault-root notes when Obsidian `<ctrl+shift+m>` lands.
