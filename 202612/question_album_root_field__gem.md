# Question Album: Dropping `topic` and Replacing `area` with `root`

**Date:** 2026-12-24  
**Task:** `~/bob/bob.md#^q-area-to-root` (`bead:bob-cli-15o`, depends on `bead:bob-cli-13r` [done])  
**Scope:** `bob-cli`, `bob-plugins` (`bob-ledger-tools`, `task-status-cycler`), `bob-mac-capture`, and the Bob vault (`~/bob/`)  
**Verdict:** **BUILD** — generalize root albums to accept **either** `values: area` (`area`) **or** `values: root` (`root`), switch question filing to derive `root` automatically from `HomeResolver::home_for_task`, and migrate `~/bob/question.md` after a host-currency gate, adopting the eight justified requirement adjustments below.

**Governing Decisions Cited:** `decisions:root-albums-hang-from-vault-root`, `decisions:questions-file-before-done`, `decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`, `decisions:route-scopes-cover-task-homes`, `decisions:card-editors-cover-authored-type-fields`, `decisions:album-choice-field-rules`, `decisions:album-fields-carry-descriptions`, `decisions:album-tracks-are-stored-projections`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`, `decisions:mac-bob-comes-from-ci-builds`.

---

## 1. Executive Summary & Critique

### 1.1 Is This Plan a Good Idea?

**Yes — strongly so.** Live vault evidence from the very first day of `#QUESTION` tasks (2026-12-23) proves that the `topic` field creates dual-taxonomy friction without earning its keep, and `decisions:questions-file-before-done` explicitly flagged dropping the required `topic` as the first relief valve if filing friction bit.

Looking at all six real question items currently in `~/bob/` (four filed records in `question/` plus two live open, agent-answered tasks from `bob questions list`):

| Item | Task residence | Task `root_parent` | Current `area` | Current `topic` | Friction observed |
| --- | --- | --- | --- | --- | --- |
| `how_much_longer_do_you_predict_i_have_until_my_root_disk_on_athena_fails` | `dev.md#^disk-athena-failure-predict` | `dev` (area) | `[[dev]]` | `fleet` | Had to mint a new `fleet` topic + description sentence to close one `dev` question (12:45) |
| `does_canceling_a_gmail_task_currently_result_in_the_gmail_email_being_archived` | `bob.md#^q-gmail-task-cancel-archive` | `bob` (root project) | `[[dev]]` | `bob` | Exact duplicate of task's `root_parent` (13:26 — 5 min before this task was created) |
| `do_i_need_the_sase_gateway_running_on_my_macbook_to_use_the_agent_card` | `sase_bob.md#^q-sase-gateway-on-mac` | `sase_bob` (root project) | `[[dev]]` | `bob` | Misfiled under `bob` because creating yet another `sase_bob` topic was friction (16:16) |
| `legends` | _(none — manual record, Dec 18)_ | N/A | `[[dev]]` | `paperclip` | Pre-dates question tasks; asks how Paperclip would implement SASE Legends |
| _(open, answered)_ `critique-sase-recipes` | `sase_bob.md#^critique-sase-recipes` | `sase_bob` (root project) | _(pending)_ | _(none)_ | Ready to close with zero typing once `root` auto-derives `sase_bob` |
| _(open, answered)_ `q-question-task-edits` | `sase_bob.md#^q-question-task-edits` | `sase_bob` (root project) | _(pending)_ | _(none)_ | Ready to close with zero typing once `root` auto-derives `sase_bob` |

Three structural findings validate the move:

1. **Bob already maintains the exact taxonomy `topic` was trying to duplicate.** Excluding `_templates/`, the live vault holds **14 non-inbox Area notes**, **9 open Root Projects** (`abby_connect_four`, `bob`, `book_four_thousand_weeks`, `dev_plex_hack_patch`, `gkeep_gdocs_inbox_dump`, `job_2026`, `sase`, `sase_blog` [`root: true`], `sase_bob`), and **5 closed/canceled Root Projects** (`needs_attn_tasks`, `job_apply_to_databricks`, `job_update_cv`, `vacation_sc_26`, `book_algorithms_to_live_by`) — **23 open Root Notes** total (`glossary:root-note`). That is the exact granularity Bryan works in (`@5` root route scope, Stats `root_parent`, Pomodoro labels/chips), and it already carries hues, summaries, breadcrumbs, and Home Cards.
2. **`area`-only is too coarse for questions, especially under `dev`.** In `bob areas list`, `dev` has **44 active projects** while `body`, `cash`, and `mind` have 0. All six live questions currently collapse into `area: [[dev]]`. Storing `root: [[bob]]`, `root: [[sase_bob]]`, `root: [[sase]]`, `root: [[dev]]`, or `root: [[job_2026]]` gives project-level organization for free while preserving the parent area automatically through the note graph.
3. **One genuine loss to accept with eyes open.** Removing `topic` removes `question.md`'s only `Choices` field. Under current code, that means:
   - The four stored track pages `question/tracks/topic/{bob,fleet,paperclip,sase}.md` disappear on `bob albums sync` (because `tracks:` is Choices-only per `decisions:root-albums-hang-from-vault-root`).
   - Worse, `src/native/albums/grouping.rs` (`group_field`) currently returns `None` when an album has no `Choices` field — which would degrade `question.md`'s `[!records]` callout into a single flat alphabetical list unless we adjust `grouping.rs` (Adjustment 5 below).
   - Sub-area topics with no matching root note (like `fleet` under `dev`, or `paperclip` as a leaf project under `job_2026`) roll up to their root parent (`dev`, `job_2026` or `sase`). That is an acceptable trade-off: if a sub-topic becomes big enough to deserve its own question bucket, promoting it to a `root: true` project or sub-area immediately makes it a first-class `root` across Stats, Pomodoros, `@5`, and Questions alike.

---

### 1.2 Critique of Alternative Approaches

| Alternative | What it does | Why the recommended design beats it |
| --- | --- | --- |
| **A. Replace `values: area` with `values: root` globally across all root albums** | Rename `area` → `root` everywhere, migrating `podcasts.md` (15 records) and `quotes.md` (37 records) too. | **Unmotivated churn & worse UX for non-question root albums.** All 15 live `podcasts` records (`dev`, `gtd`, `fun`) and all 37 `quotes` records (`mind`, `gtd`, `fun`, `dev`, `love`, `family`) belong strictly to life areas, never finite projects like `bob` or `job_2026`. Flooding the `podcasts` / `quotes` pickers with project notes adds pure noise and forces unnecessary vault migrations. |
| **B. Keep `question.md` as `values: area`, just drop `topic`** | `question.md` keeps `area`, `ask`, `answer`; no changes to root albums. | **Too coarse.** Every Bob, SASE, `sase_bob`, `sase_blog`, and Athena/fleet question piles into one `[[dev]]` bucket, and opening `bob.md` or `sase_bob.md` shows zero question slices. |
| **C. Keep `values: area` on `question.md` and add a `values: link` `root` field beside it** | Avoids touching root-album identity rules; stores both `area: [[dev]]` and `root: [[bob]]`. | **Dual-source-of-truth drift and weak validation.** `values: link` accepts missing notes, leaf projects, inboxes, and non-homes; cannot drive `walk_by`, `slices[]`, or Project Card `🌳 ROOT` rows; and leaves stale `area` values whenever a record's `root` changes or a project reparents. |
| **D. Make `topic` optional instead of deleting it** | Keeps `topic` for ad-hoc sub-topics (`fleet`, `paperclip`) while adding `root` as required. | **Re-introduces cognitive overhead on every close** ("should I also tag a topic here?") and splits retrieval across two overlapping dimensions (`root` vs `topic`). Better to keep the schema minimal (`root`, `ask`, `answer`) and add a free-text `suggest: true` tag/category field later only if real retrieval pain appears. |
| **E. Recommended: Generalize root albums to accept EITHER `values: area` OR `values: root`, and migrate only `question.md`** | Preserves `values: area` for `podcasts` and `quotes`; adds `values: root` (`FieldKind::Root`) as a peer root-album identity field; drops `topic` and `area` on `question.md`. | **Cleanest model, minimal blast radius.** Reuses Bob's single `HomeResolver` definition of `glossary:root-note`, unlocks `🌳 ROOT` slices on Project Cards via existing cabinet plumbing, and achieves zero-topic closing across CLI, Obsidian, and Bob Mac Capture. |

---

## 2. Justified Adjustments to Requirements

The task brief states one requirement (*"Question tasks should automatically use the root area/project note associated with that task for the value of the `root` field for the question record note that gets created when the question task is closed"*) plus the title (*"Get rid of question album `topic` field and replace the `area` field with `root`!"*). Inspection of `bob-cli`, `bob-plugins`, `bob-mac-capture`, and the live vault justifies **eight concrete adjustments**:

| # | Original / implicit assumption | Adjusted requirement | Why (evidence) |
| --- | --- | --- | --- |
| **A1** | "Changes to how root albums work" could mean replacing `area` with `root` on all root albums | **Generalize root albums to allow EITHER `area` (`values: area`) OR `root` (`values: root`)** as the required scalar identity field (mutually exclusive: not neither, not both). Leave `podcasts.md` and `quotes.md` on `values: area`. | All 52 live records in `podcasts` (15) and `quotes` (37) are area-scoped. Keeping `values: area` avoids polluting their pickers with projects and avoids breaking existing vault schemas. |
| **A2** | Derive `root` from the task's note (like `lookup.rs::nearest_area` does today) | **Derive `root` via `HomeResolver::home_for_task(residence, line_number, line)`**, honoring an explicit `[root:: NOTE]` override on the task line before falling back to the residence parent chain. | `lookup.rs:117` currently calls `resolve_note(residence)`, ignoring `[root::]`. Using `home_for_task` (`pomodoro_homes/resolve.rs:408`) means an inbox or daily-note question carrying `[root:: bob]` auto-resolves to `[[bob]]`, matching Stats and Pomodoros (`docs/pomodoro-homes.md` R1–R2). |
| **A3** | Every question task has a usable root parent | **Forbid inbox notes on `values: root` (`record_root_inbox_forbidden`) and mark `Missing::Root` when a task's derived root is an inbox or `@unfiled`** (rather than filing under `[[mac_inbox]]` or refusing with "move first"). Allow `-r`/`--root` and `- root::` overrides on any filing. | `values: area` forbids inboxes (`decisions:root-albums-hang-from-vault-root`) so records never pile into `mac_inbox`. Prompting for a root pick lets Bryan close a quick `mac_inbox` question directly without a separate move step, and lets him override `root` whenever a question lives in one note (`dev.md`) but belongs to another (`sase`). |
| **A4** | Only open root notes (matching `@5`) are valid `values: root` values | **Accept closed and canceled root projects as valid stored values** (`docs/pomodoro-homes.md` R1), while **showing only open non-inbox root notes by default in empty-query pickers** (surfacing closed root projects when typed or already holding records). | Live vault has 5 closed/canceled root projects (`job_update_cv`, `vacation_sc_26`, etc.). Rejecting closed projects would turn valid historical `question/` records into `bob records check` errors the day `job_2026` or `book_four_thousand_weeks` finishes. |
| **A5** | Removing `topic` leaves `question.md`'s index and tracks alone | **Fall back `group_field` (and `index_group_by`) to the root-album identity field (`root` / `area`) when no `Choices` field exists**, rendering `question.md`'s `[!records]` index grouped by `root` in root-tree order. Keep `tracks:` Choices-only (pruning `question/tracks/topic/*.md` on sync). | Without this, `grouping.rs:393` returns `group_field: None` once `topic` is gone, collapsing `question.md` into an ungrouped flat alphabetical list. Keeping `tracks:` Choices-only honors `decisions:root-albums-hang-from-vault-root`; per-root track pages remain an additive follow-up if ever desired. |
| **A6** | "Allows us to close agent-answered question tasks without selecting a topic" | **In `bob capture` / Mac Capture, auto-file bare `!note:block-id` (with no bullets) when the question is already answered, has a valid derived root, and has no title conflict**, rendering the full `question_filed` record preview before Return. **In Obsidian, keep the streamlined Answer Card** (Answer + pre-filled editable `Root`, zero `Topic`/`Covers`, focus on `↵ file and close` — 1 Enter). | Currently `capture/question_answer.rs:49` skips filing whenever `answer` bullets are absent, so bare `!sase_bob:id` would still refuse! Auto-filing single bare `!note:id` makes Mac Capture a true 1-Return close with live visual preview. Keeping Obsidian's 1-Enter Answer Card protects blind closes from daily-note Task Links and `Accept & close` (where the answer bullet isn't on screen) while offering a clean override escape hatch. *(Note: skipping the Answer Card in Obsidian too is listed as Open Question 1 if Bryan prefers 0-Enter.)* |
| **A7** | Root-album `slices[]` appear only on Area Cards | **Emit direct-host `slices[]` for BOTH Area and Project root notes** (no ancestor roll-up; `sum(slice.count) + needs_root == records`), paint `🌳 ROOT` slice rows on **Project Cards** (`bob.md`, `sase_bob.md`, `sase.md`, `sase_blog.md`), extend `bob albums list -r <root>` to include matching root slices, and emit an authoritative `root_notes[]` catalog on `bob albums list -f json`. | `241al-plugin-cabinet-host-catalogs.js:239` **already** mounts the `albums` cabinet for both `species === "area"` and `species === "project"`, so Project Cards gain `🌳 ROOT` slices with minimal plugin work. Emitting `root_notes[]` from Rust prevents JS from re-implementing `HomeResolver` (`bob projects list -f json` does not currently expose `root: true` or hues). |
| **A8** | Edit `question.md` and code in one step | **Roll out in two gated phases:** (1) ship additive `values: root` + dual-mode `questions` support (`Root` mode + `LegacyTopic` mode) + `bob-host-currency --probe root-album-roots` across `bob-cli`, `bob-plugins`, and `bob-mac-capture`; (2) once all 3 hosts pass the probe, atomically migrate `~/bob/question.md`, its 4 records, and `~/bob/question.base`; (3) optional cleanup removing legacy `topic` branches. | Older `bob` binaries reject unknown `values: root` with `album_schema_invalid`, and deployed `bob-ledger-tools` (`249zi:59`) rejects a filing form lacking `topics[]`/`new_topic`. Dual-mode during rollout avoids any broken-close window across `athena`, `apollo`, and Mac (`decisions:bob-cli-releases-ride-a-daily-train`). |

---

## 3. Architecture Overview

### 3.1 Today vs. Proposed Model

```mermaid
---
title: "How does generalizing root albums simplify question filing?"
accTitle: "Today versus proposed root-album and question-filing structure"
accDescr: "Today requires a manual topic choice that sets area via choice rules and slices only Area Cards. The proposal adds values: root so questions derive root from HomeResolver and slice both Area and Project Cards."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart TD
  subgraph PROP["Proposed: area or root"]
    direction TB
    P_TASK["`**Question task**<br/>in sase_bob.md`"]
    P_HOME["`**HomeResolver root**<br/>derives sase_bob`"]
    P_REC["`**Question record**<br/>root: sase_bob, no topic`"]
    P_SLICE["`**Area & Project slices**<br/>sase_bob.md shows slice`"]
    P_TASK ==>|"auto-derives"| P_HOME
    P_HOME -.->|"writes field"| P_REC
    P_REC -.->|"slices"| P_SLICE
  end
  subgraph TODAY["Today: area-only"]
    direction TB
    T_TASK["`**Question task**<br/>in sase_bob.md`"]
    T_TOPIC["`**Pick or create topic**<br/>manual choice + sentence`"]
    T_RULE["`**Choice rule sets area**<br/>always_sets: dev`"]
    T_SLICE["`**Area Card slice only**<br/>dev.md shows 4 in dev`"]
    T_TASK -->|"close requires"| T_TOPIC
    T_TOPIC -->|"fires rule"| T_RULE
    T_RULE -->|"slices"| T_SLICE
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class T_TASK,P_TASK,P_HOME focus
  class T_TOPIC,T_RULE,T_SLICE risk
  class P_REC,P_SLICE outcome
  class P_REC proposed
  class P_SLICE proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F
```

*Replacing `topic` and `area` with a `values: root` identity field collapses dual-taxonomy topic creation into one `HomeResolver` lookup while keeping `values: area` intact for `podcasts` and `quotes` and extending `🌳 ROOT` slices to Project Cards. Verified with `@mermaid-js/mermaid-cli` 12.0.0 PDF config: 606.6 × 590 px, fit 100.0%.*

### 3.2 Question `root` Resolution Flow

```mermaid
---
title: "How does filing resolve a question's root?"
accTitle: "Question root resolution and readiness flow"
accDescr: "Explicit root input wins, else an existing record's root, else HomeResolver::home_for_task; valid non-inbox root notes mark the form ready, while inbox or unfiled tasks prompt for a root."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart TD
  START["`**Plan filing**<br/>bob questions file`"]
  Q_EXPLICIT{{"`**Explicit --root?**`"}}
  Q_VALID_EX{{"`**Valid root note?**`"}}
  REFUSE_EX["`**Refuse invalid_root**<br/>name leaf root or inbox`"]
  Q_EXIST{{"`**Record already rooted?**`"}}
  KEEP["`**Keep record root**<br/>living copy stays put`"]
  DERIVE["`**Resolve task root**<br/>HomeResolver::home_for_task`"]
  Q_DERIVED{{"`**Valid root note?**`"}}
  READY["`**Root resolved**<br/>ready if answered & free`"]
  PROMPT["`**Missing root**<br/>prompt root picker / -r`"]

  START ==> Q_EXPLICIT
  Q_EXPLICIT -->|Yes| Q_VALID_EX
  Q_VALID_EX -->|Yes| READY
  Q_VALID_EX -->|No| REFUSE_EX
  Q_EXPLICIT -->|No| Q_EXIST
  Q_EXIST -->|Yes| KEEP
  KEEP --> READY
  Q_EXIST -->|No| DERIVE
  DERIVE --> Q_DERIVED
  Q_DERIVED -->|Yes| READY
  Q_DERIVED -.->|"Inbox / unfiled"| PROMPT

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class Q_EXPLICIT,Q_VALID_EX,Q_EXIST,Q_DERIVED decision
  class START,KEEP,DERIVE,READY outcome
  class REFUSE_EX,PROMPT risk
  class DERIVE proposed
  class PROMPT proposed
```

*Explicit `--root` wins first, then an existing record's `root`, then `HomeResolver::home_for_task`; converging arrows into **Root resolved** mean **any** branch satisfies the root requirement, while inbox or unfiled tasks surface **Missing root** for interactive selection. Verified with `@mermaid-js/mermaid-cli` 12.0.0 PDF config: 744.5 × 960 px, fit 87.7%.*

---

## 4. Detailed Technical Specification

### 4.1 Generalized Root Albums & `values: root` (`bob-cli`)

#### 4.1.1 Schema Kind (`src/native/records/schema.rs`)
- Add `FieldKind::Root` parsed from `values: root` (`kind_name() -> "root"`, `storage_kind() -> Link`, `normalize_link`).
- Reject `default:` on `FieldKind::Root` (`"root fields cannot have a default"`), mirroring `FieldKind::Area`.
- Add `RecordDiagnosticCode` variants:
  - `RootInboxForbidden` → `"record_root_inbox_forbidden"` (`"<stem> is an inbox note — pick an area or root project"`)
  - `RootNotRoot` → `"record_root_not_root"` (`"<stem> is a leaf project under <root> — pick a root note"`)
  - `RootInvalid` → `"record_root_invalid"` (`"<stem> is a <kind> — pick an area or root project"`, including `root.md` as `"vault root"`)
  - `RootMissing` → `"record_root_missing"` (`"<stem> is not a live root note"`)

#### 4.1.2 Single-Source Root Validation & Ordering (`src/native/records/root.rs`)
Mirror `src/native/records/area.rs`, delegating all root classification to `HomeResolver<IndexedHomeSource>` (exact same rule as `src/native/capture_targets/home_roles.rs` and `decisions:route-scopes-cover-task-homes` D6):

- **Valid `values: root` target (`resolve_live_root_in`):**
  1. Target resolves uniquely via `NoteIndex::resolve_detailed(None, target)` to a file in `VaultSnapshot` (which already excludes `_templates/`).
  2. Not an inbox (`!is_inbox_note(path, contents, index)`).
  3. Not `root.md` (`!vault_root::is_vault_root_path(path)`).
  4. Either `LiteKind::Area`, **or** `LiteKind::Project { .. }` (any status: open, `done`, or `canceled`) whose `HomeResolver::resolve_note(&path)` satisfies `home.kind == HomeKind::Project && home.key == path_string(&path) && home.root_parent == home.key`.
  5. A leaf project fails with `RootNotRoot { stem, actual_root: home.root_parent }` so error messages tell the user the exact root note (`did you mean [[sase]]?`).
- **Canonical ordering (`root_outline_preorder`):**
  - Walk `area_outline_preorder(snapshot, graph)` (non-inbox areas in DFS pre-order).
  - Directly after each area node `A`, emit every Root Project whose nearest non-inbox area on its `residence_chain` is `A` (sorted A–Z by stem/path), recursively emitting any `root: true` descendant project directly after its parent root project (e.g., `dev` → `bob`, `dev_plex_hack_patch`, `sase`, `sase_blog`, `sase_bob`).
  - Append any remaining root projects whose parent walk reaches no non-inbox area — notably **inbox-parented root projects** like `gkeep_gdocs_inbox_dump` (parent `[[mac_inbox]]` in Bryan's live vault!) or orphan projects — sorted A–Z by stem/path. Every valid root note therefore has a guaranteed, deterministic slot.
- **Completion candidates (`root_completion_candidates`):**
  - Include open non-inbox root notes in `root_outline_preorder` (each carrying `insert: "[[<link>]]"`, `display`, `kind: "area" | "project"`, `detail` breadcrumb e.g. `dev › sase` for `sase_blog`, `description` summary, `hue` from `HomeResolver::resolve_note`, and `count` from folder records).
  - Omit closed/canceled root projects on an empty query so pickers stay crisp (~23 rows), but include them when the query matches or when they already have `count > 0` in the album (badged with their closed status).

#### 4.1.3 Root-Album Identity Biconditional (`src/native/albums/`)
Introduce `enum RootIdentityKind { Area, Root }` (`field_key()` → `"area"` | `"root"`, `field_kind()` → `FieldKind::Area` | `FieldKind::Root`):

- **Registry validation (`albums/registry.rs`):**
  - `parent: "[[root]]"` requires **exactly one** required, scalar (`list: false`), no-`default:` identity field: either `area` (`values: area`) or `root` (`values: root`).
  - Missing both → `album_root_needs_area` (keep code name for backwards test compatibility; update message to `"root albums need a required scalar area (values: area) or root (values: root) field"`).
  - Declaring both `values: area` and `values: root` on one album → `album_root_identity_conflict`.
  - Declaring `values: root` on a non-root album → `album_root_field_needs_root` (mirroring `album_area_needs_root`).
  - Extend `add_area_rule_findings` to validate `FieldKind::Root` choice-rule `set` targets too (`album_rule_root_missing`).
- **Schema locks (`albums/update/ops.rs`):**
  - Lock the active identity field while `parent` is `root.md`: `field.remove`, `required: false`, or `list: true` on `root` refuses `root_album_root_locked` (mirroring `root_album_area_locked`).
  - `walk_by.set` accepts single-value `choices`, `area` (on an area-identity root album), or `root` (on a root-identity root album), plus `false` and `null`.
  - `field.add` allows `kind: "root"` only on a root album without an existing identity field (`album_root_field_needs_root` on non-root; `album_root_identity_conflict` if `area` exists).
  - Changing an album's identity from `area` to `root` remains a **migration** (`Coverage::Migration` in `src/native/props/editor_coverage.rs`), not an in-place `albums update` op, consistent with `decisions:card-editors-cover-authored-type-fields`.
- **Album creation (`albums/create.rs`, `albums/cli.rs`):**
  - Add `-r`/`--by-root` boolean flag to `bob albums create` (valid only when `PARENT` is `root`; refused otherwise). Without `-r`, `bob albums create root <stem>` keeps scaffolding `area: { values: area }`; with `-r`, it scaffolds `root: { values: root, required: true, description: "The area or root project this record belongs to." }`.
- **Effective `walk_by` (`albums/mod.rs`, `albums/walk.rs`):**
  - `WalkByAuthored::Absent` on a root album resolves to `(Some(identity.field_key()), "root_default")` (`"area"` or `"root"`).
  - `walk.rs` buckets `FieldKind::Root` via `bucket_root_members` in `root_outline_preorder`.
- **Index grouping (`albums/grouping.rs`, `albums/index.rs`):**
  - Extend `group_field` with a third fallback:
    1. `status` (`FieldKind::Choices`)
    2. First `FieldKind::Choices` field
    3. Root-album identity field (`FieldKind::Root` or `FieldKind::Area`, scalar) when no `Choices` field exists.
  - Extend `index_group_by` to also accept the root-album identity field.
  - Note: `podcasts` (`status`) and `quotes` (`theme`) keep their exact existing `group_field` and bytes; `question` (after dropping `topic`) automatically gets `group_field: "root"`, grouping `question.md`'s `[!records]` index cleanly in `root_outline_preorder` with `⚠️ Needs root` for any unresolved records.
- **Slices, report JSON, and CLI filtering (`albums/report.rs`, `albums/output.rs`, `albums/cli.rs`, `albums/mod.rs`):**
  - Add capability `"album_root_field_v1"` to the shared album capabilities array (`albums/mod.rs`).
  - Add additive fields on each album entry: `root_identity: "area" | "root" | null` and `needs_root: usize` (keeping `needs_area: usize` for `area`-identity albums; invariant `sum(slice.count) + needs_identity == records`).
  - Generalize `compute_area_slices` → `compute_root_slices` so `values: root` emits direct-host slices for both Areas and Root Projects in `root_outline_preorder`.
  - When `group_field` equals the album's identity field (`root` or `area`), set `slice.lead: null` so slice rows do not print a redundant `bob 2` chip beside `2 in bob / 6`.
  - On each slice object in `slices[]`, keep `area_path`, `area_stem`, `area_title` populated (preserving backwards decoding in older plugin caches) and add additive `host_path`, `host_stem`, `host_title`, and `host_kind: "area" | "project"`.
  - Emit a top-level additive `root_notes[]` array on `bob albums list -f json` (populated whenever any album has `FieldKind::Root`, ~28 items) containing `{ path, stem, link, title, kind, open, status, hue, breadcrumb, summary }` in `root_outline_preorder`. Record Card and Schema Card read this directly from the cached album report with zero extra subprocesses and zero JS root re-implementation.
  - Update `AlbumReport::filter_root` (`bob albums list -r <root>`) to retain root albums carrying a slice whose stem matches `<root>` and render their `🌳 ROOT  N in <Title> / M` slice row in `albums/output.rs`.
- **Shell & capture completion (`src/native/capture_complete/records.rs`, `src/native/completion/providers.rs`):**
  - Add `FieldKind::Root` arms alongside `FieldKind::Area` in `records.rs` (`root_suggestions`) and `completion/providers.rs` (`record_sets`).
- **Host-currency probe (`scripts/dev/bob-host-currency`):**
  - Add `--probe root-album-roots` verifying `"album_root_field_v1"` plus a scratch vault root album with `values: root`, `root_album: true`, `walk_by_effective: "root"`, `group_field: "root"`, and a project-host slice in `slices[]`.

---

### 4.2 Question Filing & Closing (`bob-cli`)

#### 4.2.1 Dual-Mode Album Detection (`src/native/questions/album.rs`)
To allow zero-downtime rollout across hosts before `~/bob/question.md` is migrated:
- Detect `QuestionAlbumMode`:
  - **`Root` mode:** album declares scalar `root` (`FieldKind::Root`), `ask` (`FieldKind::Text`), and `answer` (`FieldKind::Text`). No `topic` or `area` required.
  - **`LegacyTopic` mode:** album declares scalar `topic` (`FieldKind::Choices`), `area` (`FieldKind::Area`), `ask`, and `answer` (today's schema).
- Any other shape refuses with `question_album_invalid`, recommending `(root, ask, answer)`.

#### 4.2.2 Root Derivation & Filing Form (`src/native/questions/lookup.rs`, `file.rs`, `file/record.rs`, `cli/filing.rs`)
- Add `QuestionLookup::root_parent_for_task(&mut self, residence: &Path, line_number: usize, line: &str) -> Option<PathBuf>` calling `self.homes.home_for_task(residence, line_number, line)`.
- Add `-r`/`--root <ROOT>` option to `bob questions file` (alphabetically placed between `-n` and `-T`). In `Root` mode, passing `-t`/`--topic` or `-D`/`--topic-description` refuses cleanly (`invalid_topic` / clear message: `"this question album uses root, not topic; pass --root to override"`).
- Extend `Form` JSON additively for `Root` mode:
  - `mode`: `"root"` (or `"topic"` in legacy mode)
  - `root`: `{ link, note, stem, title, kind, breadcrumb, hue, derived }` or `null`
  - `roots`: ordered list of valid root notes `{ link, note, stem, title, kind, breadcrumb, hue, open, records, default }`
  - `root_reason`: `null`, or why the task had no usable auto-derived root (e.g., `"mac_inbox.md is an inbox — pick a root note or move the question first"`, or `"this task has no area or project root — pick a root note"`)
  - `missing[]`: subset of `["answer", "root", "title"]`
  - *(In `Root` mode, `topic: null`, `topics: []`, `new_topic: null` or omitted once clients check `mode === "root"` / `Array.isArray(form.roots)`.)*
- **Filing record fields (`file/record.rs`):**
  - On create: writes `root: "[[<link>]]"`, `ask: "<question>"`, `answer: "<answer>"`.
  - On update (reopened question): preserves existing `root` unless caller explicitly passed `--root <other>` (or existing record lacked a valid `root`, in which case it fills from derived root).
- **`bob questions check` (`questions/check.rs`):**
  - Inspect album mode (read-only); in `Root` mode, `repair_command` emits `bob questions file '<locator>'` (adding `-a ANSWER` only if unanswered, and `-r ROOT` only if the task has no valid non-inbox derived root!).

#### 4.2.3 Capture Drafts & Bare `!note:block-id` Auto-Filing (`capture_language/question_answer.rs`, `capture/question_answer.rs`, `questions/draft.rs`, `capture_complete/question_answer.rs`)
- Accept `- root:: <note>` bullet under `!note:block-id` alongside `answer::` and `title::`.
- In `capture_complete/question_answer.rs`:
  - In `Root` mode, `field_menu` offers `answer`, `root` (`required: !filed && derived_root.is_none()`), and `title` — omitting `topic`.
  - Add `root_menu` when caret is inside `- root:: ...` (`CompletionContext::RecordValue`, `kind: "root"`, reusing `root_completion_candidates` with hues and breadcrumbs).
- **Bare `!note:block-id` auto-filing (`capture/question_answer.rs`):**
  - When a draft has a single `!note:block-id` item targeting an open, **unfiled** question in `Root` mode — even with **zero bullets beneath it** — run `DraftFiling::plan` with an empty `QuestionAnswer`:
    - If `form.ready == true` (already answered on task + valid non-inbox derived root + free filename + no task/record answer difference): stage the filing atomically with the close! Dry-run returns `question_filed` (so Mac Capture shows the full record preview), and real run files + closes in one Return.
    - If `form.ready == false`: leave `unfiled` for `gate_question_closes`, which emits `question_close` + `draft_edit` inserting **only** the missing bullet(s) (`- answer:: `, `- root:: `, or `- title:: `).
  - Multi-task drafts, Pomodoro closes (`x!`), and relation closes remain strictly gated by `unfiled_closes` (never silently auto-filing multiple questions).
- **Agent commands unchanged:** `bob questions answer` and `sase bob answer` never touch `question.md` or `topic`/`area`/`root`; zero changes needed in `sase-bob`!

---

### 4.3 Obsidian Plugins (`bob-plugins`: `bob-ledger-tools`, `task-status-cycler`)

1. **Root-Album Slices on Area AND Project Cards (`241l`, `241oa`, `241p`, `241al`):**
   - `241l-plugin-album-data.js`: decode `host_path ?? area_path`, `host_stem ?? area_stem`, `host_title ?? area_title`, `host_kind` in `albumSliceShape` / `albumIndexSlices` (indexing into the same path map).
   - `241oa-plugin-album-slice-model.js`: read `host_title ?? area_title` and use `"this project"` / `"this area"` fallback copy.
   - Because `241al-plugin-cabinet-host-catalogs.js:239` already enables the `albums` cabinet for both `species === "area"` and `species === "project"`, Project Cards (`bob.md`, `sase_bob.md`, `sase.md`, `sase_blog.md`) immediately paint `🌳 ROOT · Questions · N in <project> / M` slices even when they own zero albums!
2. **Record Card `=` Editor & Record Walk (`242x`, `242t`):**
   - `242x-plugin-record-card-area-rules.js`: extend `field.kind === "area"` hooks to also handle `field.kind === "root"`, populating picker choices directly from `albumReport.root_notes` (falling back gracefully if absent) with `choiceListLabel: "Root notes"`, `choiceFilterLabel: "Filter roots"`, breadcrumbs, hues, and per-slice record counts. Satisfies `decisions:card-editors-cover-authored-type-fields`.
   - `242t-plugin-record-walk-model.js`: widen `field?.kind === "area"` checks to `field?.kind === "area" || field?.kind === "root"`. Hue resolution (`notebookHostHueName`) already works for both areas and projects.
3. **Album Schema Card (`241u`, `241w`, `241yc`, `241yg`, `241yz`):**
   - Decode `album_root_field_v1` capability (`rootFieldCapable`).
   - Treat `kind === "root"` identically to `kind === "area"` for `rootLocked`, `walkModeText`, `schemaWalkEligible` (`w` toggle cycling `root_default → authored → disabled → root_default`), and choice-rule targets (`241yz`).
4. **Answer Card (`249zi`, `249zj`, `249zk`, `249zl`):**
   - Update `answerCardReportIsWhole` (`249zi`) to accept `Root` mode (`form.mode === "root"` with `Array.isArray(form.roots)`) alongside `LegacyTopic` mode.
   - Update `answerCardArgs` (`249zi`) to send `--root=<value>` only when overridden or required (never sending `--topic` in `Root` mode).
   - In `Root` mode (`249zj`, `249zk`):
     - Hide **Topic** and **Covers** rows completely.
     - Render a compact **Root** combobox row showing the auto-derived root (with hue dot and breadcrumb) when resolved, or prompting with `form.root_reason` when `Missing::Root` (inbox / `@unfiled`).
     - When already answered and `root` is auto-derived, `need()` returns `null`, focus lands on `↵ file and close` (pre-checked in the background), and **one Enter** files and closes with zero typing!
   - Remember `bob-plugins/AGENTS.md`: edit `src/` fragments (<= 1000 lines each), run `npm run build`, `npm run validate`, `npm run docs:check`, and `bob plugins sync`.

---

### 4.4 Bob Mac Capture (`bob-mac-capture`)

1. **`RecordCardView.swift` (lines 315, 567, 889, 1190, 1256):**
   - Extend the five `kind == "area"` checks to `kind == "area" || kind == "root"` so `@question/` capture and `- root::` menus render hue dots, breadcrumbs, and choice-style selection identically to `values: area`.
2. **`CaptureQuestionClose.swift` & `CaptureQuestionPresentation.swift`:**
   - Add `.root` to `CaptureQuestionForm.Missing` (`"a root note"`, nextStep `"Choose a root note, then press Return"`).
   - Add `CaptureQuestionForm.Root` (`link`, `note`, `stem`, `title`, `kind`, `isDefault`) and optional `root: Root?` + `roots: [Root]` on `CaptureQuestionForm`.
   - Generalize `opensTopicMenu` → `opensPickerMenu` so landing on an empty `- root:: ` opens the root completion menu immediately.
   - In `CaptureQuestionRecordPresentation`, show `("root", "Root", form.root?.title)` when `form.root != nil` (falling back to `topic` + `area` for legacy mode).
   - With `bob-cli` auto-filing bare `!note:block-id`, typing `!sase_bob:critique-sase-recipes` immediately displays **"New question record · Root: sase_bob · Answer: …"** in the preview panel and files + closes on one Return!
3. Follow `bob-mac-capture/AGENTS.md`: `just portable-check`, Mac scratch compile + `just typecheck-tests`, and `Scripts/macos-ci-check` / `--landed` via `/sase_monitor`.

---

## 5. Rollout Sequence & Live Vault Migration Plan

Because `bob-cli` ships on the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) and older `bob` binaries reject `values: root` with `album_schema_invalid`:

### Phase 1 — Software Rollout (Zero Vault Writes)
1. **`bob-cli`:** Land `FieldKind::Root`, generalized root albums (`area | root`), `root_outline_preorder`, `group_field` fallback, `slices[]` + `root_notes[]`, `album_root_field_v1`, `bob-host-currency --probe root-album-roots`, dual-mode `bob questions file` / `check` / `capture` (including bare `!note:id` auto-filing), and doc updates (`docs/records.md`, `docs/questions.md`, `docs/reference/json-capture.md`, `docs/reference/cli/questions.md`).
2. **`bob-plugins`:** Land slice decoding (`host_*`), Project Card slice tests, Record Card + Schema Card `values: root` support, `Root`-mode Answer Card, `bob-plugins/docs/question-tasks.md` update, and `bob plugins sync`.
3. **`bob-mac-capture`:** Land `RecordCardView` + `CaptureQuestionClose` / `CaptureQuestionPresentation` `root` support and verify via `Scripts/macos-ci-check` & `--landed`.
4. **Host-currency gate:** Run `bob-host-currency --probe root-album-roots` across `athena`, `apollo`, and Mac until all three hosts pass, and confirm deployed `bob-ledger-tools` carries the `Root`-mode Answer Card.

### Phase 2 — Atomic Live Vault Migration (`~/bob/`)
Once all hosts pass the gate, execute one atomic migration on `~/bob/`:
1. **Update `~/bob/question.md`:**
   - Remove `topic` and `area` fields from `record.fields`.
   - Add:
     ```yaml
     root:
       label: Root
       description: The area or root project this question belongs to.
       values: root
       required: true
     ```
   - Update `summary:` to `"Questions worth asking and the best answers so far, organized by root."`
   - Leave `walk_by` omitted (so `walk_by_effective: "root"`, `walk_by_origin: "root_default"`) and `index_facets: [ask, answer]`.
2. **Migrate all 4 live records in `~/bob/question/*.md`** (removing `topic:` and `area:`, adding `root:`):
   - `do_i_need_the_sase_gateway_running_on_my_macbook_to_use_the_agent_card.md` → `root: "[[sase_bob]]"` (answers `sase_bob.md#^q-sase-gateway-on-mac`)
   - `does_canceling_a_gmail_task_currently_result_in_the_gmail_email_being_archived.md` → `root: "[[bob]]"` (answers `bob.md#^q-gmail-task-cancel-archive`)
   - `how_much_longer_do_you_predict_i_have_until_my_root_disk_on_athena_fails.md` → `root: "[[dev]]"` (answers `dev.md#^disk-athena-failure-predict`)
   - `legends.md` → `root: "[[sase]]"` *(recommended default; see Open Question 2 — alternatives `"[[job_2026]]"` or `"[[dev]]"`)*
3. **Update `~/bob/question.base`:** Replace `topic` and `area` columns/views with `root`.
4. **Sync & verify:** Run `bob albums sync` (rebuilds `question.md`'s `[!records]` index grouped by `root`, updates record walk lines in root-tree order, and prunes the 4 orphaned `question/tracks/topic/*.md` pages), then run `bob albums check`, `bob records check`, and `bob questions check` — all must exit 0.

### Phase 3 — Memory & Optional Legacy Cleanup
1. **Memory updates (through `/sase_memory_write`):**
   - Write a new accepted decision record superseding in part `decisions:root-albums-hang-from-vault-root` (generalizing root albums to `area | root` identity, Project Card slices, and `group_field` fallback) and `decisions:questions-file-before-done` (replacing required `topic` with auto-derived `root` and bare `!note:id` auto-filing).
   - Update `glossary:root-album` and `glossary:question-task` to reflect `values: root` and zero-topic filing.
2. **Optional post-migration cleanup:** Once `~/bob/question.md` is migrated and verified across all hosts, remove `LegacyTopic` mode from `src/native/questions/`, `AnswerCardModal`, and `CaptureQuestionClose` in a follow-up cleanup commit (marked `!` for the retired `topic` form fields).

---

## 6. Open Questions for Planning

1. **Obsidian `Ctrl+Enter` on an already-answered question — 1-Enter Answer Card vs. 0-Enter silent auto-file?**
   - **Recommended default:** Keep the streamlined **Answer Card** (Answer + pre-filled editable `Root`, zero `Topic`/`Covers`, focus on `↵ file and close` → 1 Enter). It prevents filing an unread answer when closing from a daily-note Task Link or `Accept & close`, and gives a 1-second chance to tweak the answer or override `root`.
   - **Alternative:** Skip the Answer Card completely whenever `bob questions file -d` reports `form.ready == true` (filing immediately with a Notice, opening the card only when unanswered / inbox / taken title / answer diff). Worth confirming Bryan's preference during plan approval.
2. **Migration target `root` for `~/bob/question/legends.md`:**
   - The other 3 live records link directly to tasks (`sase_bob`, `bob`, `dev`), so their `root` is unambiguous. `legends.md` predates question tasks, has no task link, was filed under `topic: paperclip` / `area: [[dev]]`, and asks *"how would Paperclip implement something like sase's recently implemented Legends?"*.
   - **Recommended default:** `"[[sase]]"` (alternatives: `"[[job_2026]]"`, since `job_2026_paperclip` is a leaf under `job_2026`, or `"[[dev]]"`).
3. **Should `bob-cli` keep or retire legacy `topic`-mode question filing after migration?**
   - **Recommended default:** Keep dual-mode during rollout so no host breaks while `athena`, `apollo`, and Mac upgrade, then delete `LegacyTopic` in a small post-migration cleanup phase so the codebase doesn't carry dead `topic` / `new_topic` / `topic_description` code forever.

---

## 7. Recommended Solution

**Build the generalized root-album (`area | root`) design and migrate `question.md` to `root` (`values: root`), removing `topic` and `area`:**

1. **Generalize root albums (`parent: "[[root]]"`)** to require exactly one scalar, defaultless identity field — either `area` (`values: area`, preserved untouched for `podcasts` and `quotes`) or `root` (`values: root`, validated through `HomeResolver` for non-inbox areas and root projects of any status, ordered in `root_outline_preorder`).
2. **Extend root-album projections cleanly:** automatic `walk_by: root`, `group_field` fallback to the identity field when no `Choices` field exists (keeping `question.md`'s `[!records]` grouped by root), direct-host `🌳 ROOT` slices on **both** Area Cards and Project Cards (no ancestor roll-up), `bob albums list -r` slice filtering, and a Rust-authored `root_notes[]` catalog on `bob albums list -f json` feeding the Record Card and Schema Card editors.
3. **Switch question filing to auto-derive `root` from `HomeResolver::home_for_task`** (honoring `[root::]` overrides, prompting `Missing::Root` only for inbox/`@unfiled` tasks, allowing `-r`/`--root` and `- root::` overrides), enabling **1-Return** live-previewed closing on bare `!note:block-id` in Capture/Mac Capture and **zero-topic, 1-Enter** closing in Obsidian's streamlined Answer Card.
4. **Ship safely in two gated phases:** additive dual-mode software rollout across `bob-cli`, `bob-plugins`, and `bob-mac-capture` behind `bob-host-currency --probe root-album-roots`, followed by one atomic vault migration of `~/bob/question.md`, its 4 records, and `~/bob/question.base` + `bob albums sync`, and a final memory/cleanup pass.
