# Better Task Templates & Task Chips: Design, Critique, and Implementation Strategy

- **Bead:** `bob-cli-18s` (`bob.md#^better-task-templates`)
- **Author:** researcher `gem`
- **Date:** 2026-12-27
- **Scope:** `bob-cli`, `bob-plugins` (`bob-chips`, `bob-command-mode`, `bob-navigation-hotkeys`), `bob-mac-capture`, `sase-bob` integration, and the `gtd_daily.md` migration.
- **Governing decisions consulted:** `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:capture-sigils-say-where-what-how`, `decisions:same-capture-dependencies`, `decisions:agent-tasks-land-in-today`, `decisions:agents-wait-on-their-tag`, `decisions:task-owned-sase-blocks`, `decisions:task-card-agent-stage`, `decisions:task-todos-ask-but-never-block`, `decisions:obsidian-snippets-use-warm-snipstop-snapshots`, `decisions:answering-advances-the-walk`, `decisions:ctrl-enter-leaves-pre`, `decisions:fresh-confirms-at-birth`, `decisions:capture-edits-sase-blocks`, `decisions:vault-root-is-path-canonical`, `decisions:bank-hub-is-path-canonical-never-area`.

---

## 1. Executive Summary & Verdict

**Is this a good idea? Yes — enthusiastically.** Grounding this design against Bryan's live vault (`~/bob/gtd_daily.md`, `~/bob/gtd.md`), config (`~/.config/bob/config.yml`, `~/.config/sase/sase.yml`), and all four codebases (`bob-cli`, `bob-plugins`, `bob-mac-capture`, `sase-bob`) confirms two real, recurring friction points that one unified mechanism solves cleanly:

1. **Repeatable on-demand tasks ("forever tasks"):** `~/bob/gtd.md` already contains four manually recreated instances of `#task Red badges!` (`^red-badges` through `^red-badges-4`) in five days. Meanwhile, the existing `%t` saved-template shelf (`~/.local/state/bob-cli/capture/templates.json`) currently holds **0 entries** because `%t` solves a different job (ephemeral, multi-row mail-merge requiring `{0}` placeholders and data rows).
2. **One-gesture period-review agent spawning:** `~/bob/gtd_daily.md` currently holds **7** `copy[...]:` prompt chips across 6 recurring PRE/POST chores (`Summarize yesterday`, `Start last week's/quarter's/year's review draft`, and their POST fallbacks). Bryan copies each prompt by hand, launches an agent in SASE manually, and on Mondays has to wait for `Summarize yesterday` before copying and launching `last-week prompt`. Even worse, duplicated copy-chip payloads between PRE and POST lines have already drifted (PRE lines include `. %m:@xlarge`; POST fallback lines omit it).

**Recommended approach in five decisions:**

1. **Single-source configured Task Templates (`templates:` in `~/.config/bob/config.yml`) compiled directly onto `bob capture`.** Do not invent a second task-writing engine or parallel YAML task dialect. Each template's `draft:` uses standard Bob Capture syntax (supporting single tasks, multi-task bundles, `~-|"starts after"` relations, `#agent`, `sase` blocks, requirements, drawers, priorities, freshness, and Today links), wrapped with lightweight config metadata (`id`, `name`, `key`, `home`, `fallback_home`, `link_today`, `on_existing`, `args`).
2. **Keep `%t` as ephemeral Bulk Templates and unify discovery under `Control-T` + `%t:<slug>`.** In Mac Capture, `Control-T` pins Configured Task Templates (with 1-key accelerators) above Recent `%t` Bulk Templates, while inline `\t:` → `%t:<slug>` splices a template into the editor via `bob capture-complete` with zero new capture sigils. In Obsidian, matching **`Ctrl+T`** opens a fast **Task Templates Card** with `Tab` destination switching.
3. **Add a first-class third chip kind in `bob-chips`: the Task chip (`add:` / `add[Label]:` / `bob-add`).** It completes a clean imperative verb triad alongside `copy:` (blue, `⧉`, Copy chip) and `run:` (accent, `▶`, Command chip) with an emerald/green `+` (`list-plus`) well, automatic template title display, `· N` multi-task badge, warm zero-subprocess hover preview tooltips, `Shift+Click` dry-run preview, `Alt+Click` / `Mod+Shift+Y` authoring, and execution through `bob-command-mode`'s serialized writer queue.
4. **Activate Task chips with `⌘↵` (`Meta+Enter`), NOT `<ctrl+enter>`.** `Ctrl+Enter` is already task completion across Obsidian (`task-status-cycler`) and advances the `]s` walk; hijacking it breaks completing `Weekly review` and `Summarize yesterday` whenever the chip should not be fired. `⌘↵` already activates `run:` chips in `bob-chips` with an armed halo and end-of-line keycap (`⌘↵ Add`).
5. **Resolve the `gtd_daily` SASE privacy/routing gap before migrating `gtd_daily.md`.** Today `gtd_daily` (`parent: [[gtd]]` → `[[root]]`) matches **zero** enabled SASE projects, and `bob-cli` / `dev` have **public** (`🌐`) bead stores. Period summaries contain private daily/family details and print verbatim in bead returns — they **must** route to a **private (`🔒`)** SASE project (with `gtd` added to `bob_sase.private_sources`), and they need **no `sase` block at all** once routed because Bob omits empty blocks and `bob_sase.dispatch.default_model` is already `"@xlarge"`.

---

## 2. Critique of the Brief & Justified Requirement Adjustments

The brief's direction is strong, but five concrete assumptions collide with existing Bob invariants or hide operational traps. Each adjustment below is justified by live code, config, or vault evidence.

| # | Brief Assumption | Evidence Found | Justified Adjustment |
|---|---|---|---|
| **1** | Embed a chip activated via **`<ctrl+enter>`** (Req. 2) | In `bob-plugins`, `Ctrl+Enter` owns task completion and `]s` walk advancement (`task-status-cycler`, `decisions:answering-advances-the-walk`, `decisions:ctrl-enter-leaves-pre`). In `gtd_daily.md`, `Weekly review` (line 26) embeds its prompt chip as an optional fallback (*"still empty? launch ... now"*), and `Summarize yesterday` (line 20) says *"done once the agent runs, or when yesterday's summary is already drafted"*. Meanwhile, `⌘↵` (`Meta+Enter`, `bob-navigation-hotkeys:open-reference-pdf-in-highlights`) already runs `run:` chips in lines 14–15 of the same note via `bob-chips`. | **Use `⌘↵` (`Meta+Enter`)** for Task chips — identical to `run:` chips — with the armed-chip halo and `⌘↵ Add` line-end keycap. Keep `Ctrl+Enter` strictly for task completion so checking off a chore never misfires a task spawn and never traps the user on a fallback chip. |
| **2** | Spawned `gtd_daily` tasks carry **"an appropriate sase block (which can probably be empty?)"** (Req. 3) | (a) `decisions:task-owned-sase-blocks` explicitly mandates *"Empty blocks are omitted."* (b) `sase-bob/src/bob_sase/sase_block.py` runs an absent block in `direct` mode using `bob_sase.dispatch.default_model`, which is already `"@xlarge"` in `~/.config/sase/sase.yml`. (c) `sase project list` and `~/.sase/bob_sase/store_visibility.json` show **no SASE project matches `gtd`/`gtd_daily`**, while `bob-cli` and `dev` have **public (`🌐`)** bead/agent stores. | **Do not emit empty `sase` blocks.** Omit the `sase` block for standard direct-mode `@xlarge` tasks (only emit one when overriding `+project`, model, macro, or `%sase:<machine>`). **Prerequisite Phase 0:** route `gtd` to a **private (`🔒`)** SASE project and add `gtd` to `bob_sase.private_sources` before turning on `#agent` in `gtd_daily.md`. |
| **3** | Likely obsoletes **`^forever-tasks`** (`linked-forever-tasks.md`) wholesale (Note 1) | `linked-forever-tasks.md` has two distinct requirements: (1) on-demand spawning via `::` in capture, and (2) daily/period note count tracking with **red badges / alerts** for daily routine quotas (e.g., water, pushups). | **Scope honestly:** Task Templates fully obsolete Req. 1 (instant on-demand spawning of repeatable tasks like `Red badges!`, water, pushups). Req. 2 (habit quota counters + red badges on daily/period notes) is a separate stats/dashboard feature; split or explicitly decline it when closing `^forever-tasks` rather than dropping it silently. |
| **4** | Inline capture trigger **`::`** at start of capture (from `linked-forever-tasks.md`) | In Bob Mac Capture (`docs/keyboard.md`), a single leading `:` (or `;` alias) opens the **Task Link picker immediately on keystroke 1**, so typing `::` causes a visible picker flash on the first colon. Moreover, `::` requires two Shifted keystrokes, collides visually with Dataview `[field::]` / record `key::` syntax, and violates `decisions:capture-sigils-say-where-what-how` (`@` where, `#` what, `%` how). | **Use `Control-T` (unified shelf) + `%t:<slug>` (typed via unshifted `\t:`).** Zero picker flash, zero new sigil, mirrors `%o:<tag>` and `%c:<name>`, and works identically on the CLI (`bob capture '%t:water'`). |
| **5** | Repeat activations & Monday overlap in `gtd_daily.md` (Req. 2–3) | (a) `#agent` tasks require a non-inbox home and a unique `^block-id` (`decisions:agent-tasks-land-in-today`); hardcoding `^summarize-yesterday` fails with `duplicate_block_id` on day 2. (b) Unqualified `"Summarize yesterday"` is ambiguous after midnight (`bob periods brief` rule 1 says *"Use the id above; never infer the day from today's date"*). (c) On Mondays, PRE walks `Summarize yesterday` (line 20) *before* `Start last week's review draft` (line 28); a naive 2-task bundle chip would collide if step 1 was just spawned. | **Add built-in deterministic date/period tokens (`{yesterday}`, `{last_week}`, …) and `on_existing: suffix \| refuse \| reuse` ID policies.** Repeatables (`red-badges`, `water`) auto-suffix (`^red-badges-5`); period agents pin date IDs (`^summarize-{yesterday}`) with `on_existing: refuse` (single) or `on_existing: reuse` (multi-task chains) for airtight idempotency and duplicate-launch protection. |

### Detailed Justification for Adjustment 2 (The `gtd_daily` Privacy Hazard)

This finding warrants highlighting before any code is written. Inspecting `~/.sase/bob_sase/store_visibility.json` and `sase project list` shows:

- **Public (`🌐`) SASE projects:** `bob-cli` (`bobs-org/bob-cli--beads`), `dev` (`bbugyi200/dev--beads`), `sase` (`sase-org/sase--beads`).
- **Private (`🔒`) SASE projects:** `body`, `cash`, `job`, `love`, `fleet` (`bbugyi200/tailnet`).
- **Unrouted:** `gtd.md` (`parent: "[[root]]"`) and `gtd_daily.md` (`parent: "[[gtd]]"`) have no `sase_project:` frontmatter, no `project_name_aliases`, and no `bob_sase.routes` override.

Running `bob periods brief yesterday` on Bryan's vault confirms the brief contains personal daily intentions, family gap notes, mood reflections, and cross-area time breakdowns, and instruction #6 directs the worker: *"Reply with the summary and the word count."* Under `sase-bob`, that reply becomes the `sase bead return` summary and agent transcript stored in the routed project's `--beads` and `--agents` repositories. Routing `gtd_daily` to `+bob-cli` or `+dev` would publish personal daily and weekly summaries to a public GitHub repo. Creating (or mapping to) a **private (`🔒`)** SASE project (e.g., a private `gtd` or `bob-vault` project via `sase_project:` on `gtd.md` or `bob_sase.routes`, plus adding `gtd` to `bob_sase.private_sources`) closes this exposure permanently — `sase-bob`'s fail-closed `qualify_exposure` will then guarantee no `gtd` subtree task can ever leak to a public store even under a `+project` override.

Additionally, verifying `src/native/periods/draft.rs` confirms `bob periods draft` writes directly under the vault lock and never commits (`vault-sync` commits and syncs it). Because both `Summarize yesterday` and `Update last-week period note` run on `agents.writer` (`athena`), Agent 1 writes Sunday's summary directly to `~/bob/YYYY/YYYYMMDD.md` before returning `outcome=done` into Review; per `decisions:agents-wait-on-their-tag`, `bob agents requests` immediately marks `waits_for` as `finished`, releasing Agent 2 on `athena` to read Sunday's freshly drafted summary via `bob periods brief`.

---

## 3. Mental Model, Naming & Comparison With `%t`

### 3.1 How Configured Task Templates Compare With Existing Systems

Bob already has three template/snippet-like features. Keeping their boundaries sharp prevents overlap and confusion:

| Feature | Storage & Sync | Job | Placeholders | Multi-Task Output | Surfaces |
|---|---|---|---|---|---|
| **Task Templates** *(proposed)* | `~/.config/bob/config.yml` (`templates:`, synced via chezmoi) | Named, reusable 1-to-N task definitions spawned on demand with minimal keypresses | Optional! Zero-arg instant spawn, built-in date/period/note tokens (`{yesterday}`, `{last_week}`, `{note}`), and optional named `args:` | **Heterogeneous bundles** (N distinct tasks wired via `&-`, `~-\|"starts after"`, different homes/tags/blocks) | **Mac Capture (`⌃T`, `%t:`) + Obsidian (`⌃T` card, `add:` chips) + CLI (`bob templates`)** |
| **Bulk `%t` Templates** *(existing)* | `~/.local/state/bob-cli/capture/templates.json` (host-local auto-LRU shelf, currently 0 saved) | Ephemeral ad-hoc mail-merge: stamp 1 pattern across N data rows in one wave | Required `{0}`, `{1}`… positional slots + required data rows after blank line | **Homogeneous rows** (N copies of 1 pattern, no inter-row heterogeneity) | Mac Capture (`⌃T`, `%t`) + CLI (`bob capture`, `bob capture-templates`) |
| **Snipstop Snippets** (`bob-snippets`) | `snippets.yml` (warm JSON snapshot) | Text-level cursor expansion with tabstops while prose/recipe typing | Tabstops (`$1`, `${1:default}`) | None (pure editor text insertion, no vault writes) | Obsidian (`Tab`, picker) + Mac Capture (`Tab`, `⌃G S`) |
| **Copy Templates** (`copy.templates`) | `~/.config/bob/config.yml` (`copy:`) | Format a clipboard reference to the current note/task (`the ^{block_id} task...`) | `{path}`, `{note_name}`, `{block_id}` | None (clipboard only) | Obsidian `Cmd+Y` Copy Card + `bob capture -y` |

**Key takeaway:** Do **not** replace or break `%t` bulk templates (`cli_rules.md` forbids breaking existing commands, and `%t` excels at one-off batch waves like pasting 15 job applications). Instead, position them as two complementary layers of **Templates**:
- **Task Templates** = curated, named, cross-machine definitions in `config.yml`.
- **Bulk `%t` Templates** = auto-saved ephemeral row-expansion patterns on the host-local shelf.
- In Mac Capture's `Control-T` drawer, both appear in one unified **Templates** surface (Configured Templates pinned at top with accelerator keys; Recent `%t` Bulk Templates below when non-empty).

### 3.2 Naming the Saved Tasks & the Embedded Chip

Several terms are already claimed in Bob's glossary and should be avoided: **Recipe** (means both recurring carried anatomy and SASE launch blocks), **Snippet** (means Snipstop), **Macro** (means SASE `#macro`), and **Routine** (means SASE `axe.routines`, and only fits daily habits, not parameterized or multi-task templates).

**Concept name: `Task Templates`** (config key: `templates:`, CLI noun: `bob templates` with short hidden/documented convenience or `bob tpl`? Per `cli_rules.md`, keep one canonical public noun `bob templates` with bare invocation defaulting to read-only `list`). This matches Bryan's own intuition (*"maybe they are just task templates, like we have today, but more powerful?"*) while cleanly distinguishing *Task templates* (configured) from *Bulk `%t` templates* (shelf).

**Chip name: `Task chip`** with inline prefix **`add:`** (or **`add[Label]:`**) and optional block fence **`bob-add`**.

Why **`add:` / `bob-add`** beats `task:` / `bob-task`, `tpl:` / `bob-tpl`, and `run: bob templates run`:

1. **Imperative verb symmetry in `bob-chips`:** Every chip in `bob-chips` uses a 3–4 letter lowercase imperative verb as its inline prefix and `bob-<verb>` as its fence, paired with a plain noun name in docs:

| Chip Family | Inline Syntax | Block Fence | Well Hue (CSS Var) | Well Glyph | Line-End Keycap |
|---|---|---|---|---|---|
| **Copy chip** *(existing)* | `` `copy: …` `` / `` `copy[Label]: …` `` | `bob-copy` | Blue (`--bob-copy-chip-hue`, `--color-blue`) | `copy` (`⧉`) | (`gy`) |
| **Command chip** *(existing)* | `` `run: bob …` `` / `` `run[Label]: bob …` `` | `bob-run` | Accent (`--bob-run-chip-hue`, `--interactive-accent`) | `play` (`▶`) | `⌘↵ Run` |
| **Task chip** *(proposed)* | `` `add: <id>` `` / `` `add[Label]: <id>` `` | `bob-add` | Emerald/Green (`--bob-task-chip-hue`, `--color-green`) | `list-plus` / `plus` (`+`) | `⌘↵ Add` |

2. **Fallback legibility without plugins:** In raw Markdown, `` `task: summarize-yesterday` `` looks like a passive locator (cf. `Task: bob.md#^better-task-templates` in Bob task mirrors), whereas `` `add: summarize-yesterday` `` unmistakably communicates an action that creates task(s).
3. **Why a dedicated chip beats reusing `run: bob templates run ...`:**
   - **Distinct visual hierarchy:** On `gtd_daily.md`, `▶ bob gcal sync` (runs a CLI sync) and `+ Summarize yesterday` (creates an `#agent` task) are immediately distinguishable by hue and icon.
   - **Current-file resolution without breaking `run:` invariants:** `bob-chips` enforces that `run:` payloads are strictly literal with zero variables. A Task chip knows its source note (`sourcePath`) and passes `--here <sourcePath>` safely to `bob templates run` so templates with `home: current` work anywhere.
   - **Concise Markdown & DRY titles:** `` `add: summarize-yesterday` `` automatically renders the template's configured `name` (`+ Summarize yesterday`) and multi-task count (`· 2`) without forcing verbose `` `run[Summarize yesterday]: bob templates run summarize-yesterday` `` everywhere.
   - **Zero-subprocess live previews & idempotency:** Reading the warm `bob templates list -f json` snapshot lets `bob-chips` render rich task-bundle tooltips on hover, dim unknown template slugs with `⊘` before you click, and display a calm `Already added today` state on date-pinned templates.

---

## 4. System Architecture & Single-Source Data Flow

All template parsing, date/period interpolation, ID resolution, validation, dry-run previewing, and vault mutation live exclusively inside **`bob-cli`**, compiling into the existing transactional `CaptureBatchPlanner`. Both Bob Mac Capture (`decisions:mac-capture-is-a-thin-client`) and Obsidian (`bob-chips` / `bob-navigation-hotkeys`) remain thin clients over warm JSON snapshots (`decisions:obsidian-snippets-use-warm-snipstop-snapshots`).

```mermaid
---
title: "How do Task Templates stay single-source across all surfaces?"
accTitle: "Task Templates architecture and ownership"
accDescr: "Shows config.yml flowing through bob-cli Template Engine to Mac Capture and Obsidian thin clients, converging back into bob-cli Capture Planner and the Bob Vault."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart TB
  YAML["`**config.yml**<br/>templates: entries and keys`"]
  LOAD["`**bob-cli Template Engine**<br/>Validate, expand dates, args, IDs`"]
  MAC["`**Mac Capture**<br/>Ctrl-T shelf, %t: splice`"]
  OBS["`**Obsidian (bob-chips)**<br/>Ctrl-T card, add: chips`"]
  CAP["`**bob-cli Capture Planner**<br/>Atomic write, relations, guards`"]
  VAULT["`**Bob Vault**<br/>Tasks, LINKS, Today, #agent`"]

  YAML -->|"reads"| LOAD
  LOAD -.->|"list JSON"| MAC
  LOAD -.->|"list JSON"| OBS
  LOAD -->|"CLI direct"| CAP
  MAC -->|"bob capture"| CAP
  OBS -->|"bob templates run"| CAP
  CAP ==>|"all-or-nothing"| VAULT

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class YAML,MAC,OBS muted
  class LOAD,CAP focus
  class VAULT outcome
```

*Figure 1: `bob-cli` is the sole authority for loading `templates:` from `config.yml`, expanding variables and block IDs, and committing atomic writes through `CaptureBatchPlanner`; Mac Capture and Obsidian consume warm `bob templates list -f json` snapshots and delegate every write back to `bob`. (Rendered and verified via Mermaid CLI 12.0.0: 597 × 942 px, 94.8% PDF fit.)*

### 4.1 Configuration Schema (`~/.config/bob/config.yml`)

Top-level `templates:` mirrors `types:`, `relations:`, `questions:`, and `agent_card:`. Older `bob` builds ignore unknown top-level keys, so rolling out config entries across hosts is completely safe. Malformed entries emit bounded warnings and are skipped individually without breaking valid entries (matching `agent_card.recipes`).

```yaml
# Task templates (`bob templates`; docs/templates.md in bob-cli).
# Older bob builds ignore this block.
templates:
  # 1. Repeatable "forever" tasks (auto-suffixes block IDs on every spawn)
  - id: red-badges
    name: Red badges
    key: r                        # optional 1-char accelerator in Ctrl-T card/shelf
    home: gtd                     # target note stem (or `current`)
    link_today: true              # links into today's Pomodoro (auto-mints unique ^id)
    draft: "Red badges! ^red-badges"

  - id: water
    name: Drink 4oz of water
    key: w
    home: body
    link_today: true
    draft: "Drink 4oz of water ^water %o:off"

  - id: pushups
    name: Do 10 pushups
    key: p
    home: body
    link_today: true
    draft: "Do 10 pushups ^pushups %o:off"

  # 2. Daily period summary (#agent task, idempotent per day, no sase block needed once gtd routes privately)
  - id: summarize-yesterday
    name: Summarize yesterday
    key: s
    home: current                 # chip's / active note in Obsidian
    fallback_home: gtd_daily      # used from Mac Capture or non-task notes
    on_existing: refuse           # refuse duplicate ^summarize-{yesterday} (pass -F to override)
    draft: |
      Summarize {yesterday}'s daily note (`bob periods brief {yesterday}` prints the instructions and evidence) ^summarize-{yesterday} %o:agent

  # 3. Single period review tasks (used in PRE and POST fallbacks — DRY single definition!)
  - id: review-last-week
    name: Draft last week's review
    home: current
    fallback_home: gtd_daily
    on_existing: refuse
    draft: |
      Update the {last_week} period note (`bob periods brief {last_week}` prints the instructions and evidence; `bob periods show {last_week}` prints its path) ^review-{last_week} %o:agent

  # 4. Multi-task sequential bundle (Monday morning: daily -> starts after -> weekly!)
  - id: monday-review-drafts
    name: Daily + weekly review drafts
    key: m
    home: current
    fallback_home: gtd_daily
    on_existing: reuse            # if ^summarize-{yesterday} already exists, reuse it as the starts-after target!
    draft: |
      Summarize {yesterday}'s daily note (`bob periods brief {yesterday}` prints the instructions and evidence) ^summarize-{yesterday} %o:agent

      Update the {last_week} period note (`bob periods brief {last_week}` prints the instructions and evidence; `bob periods show {last_week}` prints its path) ^review-{last_week} %o:agent ~-|"starts after"

  # 5. Quarter-start 3-task sequential chain (Sunday -> Last Week -> Last Quarter)
  - id: quarter-review-drafts
    name: Daily + weekly + quarterly review drafts
    home: current
    fallback_home: gtd_daily
    on_existing: reuse
    draft: |
      Summarize {yesterday}'s daily note (`bob periods brief {yesterday}` prints the instructions and evidence) ^summarize-{yesterday} %o:agent

      Update the {last_week} period note (`bob periods brief {last_week}` prints the instructions and evidence; `bob periods show {last_week}` prints its path) ^review-{last_week} %o:agent ~-|"starts after"

      Update the {last_quarter} period note (`bob periods brief {last_quarter}` prints the instructions and evidence; `bob periods show {last_quarter}` prints its path) ^review-{last_quarter} %o:agent ~-|"starts after"

  # 6. Parameterized template (works in Mac Capture tabstops, Obsidian inline form, and CLI)
  - id: apply-job
    name: Apply to job
    key: j
    home: job
    args:
      - name: company
        prompt: Company name
      - name: url
        prompt: Posting URL
    draft: |
      Apply to {company}!
      - **URL**: {url}
```

#### Field Reference

| Field | Required | Default | Semantics |
|---|---|---|---|
| `id` | Yes | — | Unique lowercase kebab-case slug (`[a-z0-9][a-z0-9-]*`); used in `add: <id>`, `%t:<id>`, and `bob templates run <id>`. |
| `name` | Yes | — | Human label shown on Task chips, pickers, and notifications. |
| `draft` | Yes | — | Standard Bob Capture draft (single item or blank-line-separated multi-task bundle). Supports child reqs, drawers, notes, `%f`/`%s`/`%p`/`%z`/`%o:<tag>`, `%sase:`/````sase` fences, `&-`, `*-`, `~-\|"label"`, `~^id\|"label"`. |
| `key` | No | positional `1`–`9` | Unique 1-char lowercase letter/digit accelerator for `Control-T` / `Ctrl+T` cards. |
| `home` | No | `mac_inbox` | Default destination note stem, or literal `current` (resolves to `--here` active/chip note when it is an eligible task home, otherwise `fallback_home`). Any explicit `@route` inside `draft:` still overrides `home` per item. |
| `fallback_home` | No | `mac_inbox` | Fallback note stem when `home: current` is invoked from Mac Capture, CLI without `--here`, or a non-task note (`root.md`, `bank.md`, notebook, prose, `done/`). |
| `link_today` | No | `false` | Converts each top-level task's `^id` (or auto-mints one) into `:id` so spawned tasks link directly into today's open Pomodoro of their type (matching `Red badges!` / daily routine ergonomics). Note: `#agent` tasks already auto-link into Today per `decisions:agent-tasks-land-in-today`. |
| `on_existing` | No | `suffix` | Collision policy when a template task's `^id` already exists in the target note (active or `done/`): **`suffix`** auto-mints `^id-2`, `^id-3`, … (updating same-draft `~^id` / `&^id` references); **`refuse`** fails cleanly with `template_already_spawned` naming the existing locator (`-F/--force` falls back to `suffix`); **`reuse`** skips creating any already-present task and rewrites downstream same-draft `~-` / `~^id` / `&-` edges to point to the existing task on disk, returning `already_present` if every item already exists! |
| `args` | No | `[]` | Ordered list of `{ name, prompt?, default? }` user arguments (or short string form `args: [company, url]`). |

### 4.2 Deterministic Variables & Safety Invariants

Built-in tokens are resolved purely in Rust inside `bob-cli` against `bob_env::current_datetime()` (`BOB_NOW`-aware) and `periods::calendar`:

- **Dates:** `{today}` (`YYYY-MM-DD`), `{yesterday}`, `{tomorrow}`
- **ISO Periods:** `{this_week}` / `{last_week}` (`GGGG-Www`), `{this_quarter}` / `{last_quarter}` (`GGGG-Qn`), `{this_year}` / `{last_year}` (`GGGG`)
- **Context:** `{note}` (resolved target stem)
- **Escaping:** `{{` → `{`, `}}` → `}` (identical to `%t` and `copy.templates`).

**Reliability & security invariants:**
1. **No shell expansion, ever:** Pure single-pass token substitution; user `args` are never re-scanned for variables, and cannot inject `%c`, `%t`, or `%sase:` directives.
2. **Auto-minting `#agent` IDs for configured templates:** Raw freehand capture refuses `#agent` without an explicit `^id` (`decisions:agent-tasks-land-in-today`). Configured templates explicitly opt in via `home:` — if a template item carries `%o:agent` without an explicit `^id`, the template engine auto-mints a collision-free ID via `capture_block_ids::mint_block_id` before planning, while **still refusing** if the resolved `home` is an inbox (`agent_home_required`).
3. **Signed-agent & TODO guards inherited automatically:** Because `bob templates run` executes through `CaptureBatchPlanner`, `agent.name_env` still refuses any SASE agent attempting to spawn `#agent` tasks or write `sase` blocks, and `decisions:task-todos-ask-but-never-block` still protects tasks containing `TODO:`.
4. **Non-task destination guard:** `home: current` validates the `--here` note against Bob's `HomeResolver`; non-task homes (`root.md`, `bank.md`, notebooks, prose notes, `done/`, `_templates/`, `_conflicts/`) fall back cleanly to `fallback_home` (or refuse with a clear hint if no `fallback_home` is set).

### 4.3 CLI Surface & JSON Protocol (`cli_rules.md` Compliant)

```text
bob templates                       # bare defaults to read-only `list`
bob templates list [-f json|human]  # warm-cacheable catalog with pre-parsed task summaries
bob templates show <id> [-H/--here <note>] [-E/--expand] [-f json|human]
bob templates check [-f json|human] # strict validator (exit 0 ok, 2 invalid)
bob templates run <id> [-H/--here <note>] [-r/--route <note>] [-n/--dry-run]
                       [-F/--force] [-a/--arg k=v ...] [-f json|human] [-- <args>...]
```

- **`bob templates list -f json`** (`schema_version: 1`) reads **only** `~/.config/bob/config.yml` (zero vault scan, ~1–2 ms) and returns each template's metadata **plus** Bob-parsed `preview_tasks[]` (`title_pattern`, `has_agent`, `tags`, `task_type`, `sase_machine`, `waits_on_previous`, `default_home`, `link_today`). Clients render tooltips and badges directly from this JSON without ever parsing capture syntax.
- **`bob templates run -f json`** returns the standard `bob capture -f json` envelope plus `template_id`, `reused[]` (tasks skipped via `on_existing: reuse` with their `locator`), and `created[]` (with `path`, `line`, `block_id`, `title`, `linked_today`), plus structured error code `template_already_spawned` (carrying `existing[]` locators for click-to-jump UI!).
- **`bob __catalog`**: Exposes `templates list` (`reads`, `report`), `templates check` (`reads`, `report`), and `templates run` (`writes`, `preview-first` with `["--dry-run"]`, `invalidates: ["tasks"]`).

---

## 5. UX & Visual Design Across Surfaces

### 5.1 Bob Mac Capture: 2–3 Keystrokes, Thin Client, Inside Latency Budgets

1. **Unified `Control-T` Templates Shelf (Primary — 3 keys with preview safety net):**
   - `Control-T` already opens the saved-template shelf (`SavedTemplateShelf.swift`). Upgrade it to show two clean sections:
     - **TASK TEMPLATES** (configured from `bob templates list -f json`, pinned at top, each wearing its 1-char `key:` badge in a crisp keycap pill, task count badge `· 2` when multi-task, subtle `#agent` / `⧗` pills, and destination pill `→ gtd`).
     - **RECENT BULK (`%t`)** (the existing host-local shelf below, hidden when empty — keeping the drawer ultra-clean when Bryan has 0 bulk templates!).
   - **Action on pick (`<key>` or `Return`):**
     - **Zero-arg template:** Splices the expanded capture draft straight into the editor as one undoable edit (showing Bob's live `--dry-run` preview immediately!). Pressing **`Return`** submits. Total = **`⌃T` → `r` → `↩`** (3 keys, ~0.5 s). Consistent with `decisions:task-card-agent-stage` (*"a digit selects; only Enter launches"*), a stray keystroke can never launch an accidental `@xlarge` agent without seeing the preview first.
     - **Power shortcut:** **`⌃↩`** directly on a highlighted zero-arg shelf row commits immediately and opens the created note(s) in Obsidian (matching `⌃↩` everywhere else in Mac Capture!).
     - **Parameterized template (`Apply to job`):** Splices the draft with live snippet-style tabstops (`⇥ 1/2` over `{company}`, then `{url}`), reusing Mac Capture's existing tabstop engine (`docs/keyboard.md`)!
2. **Inline `%t:<slug>` Trigger (Composable in Bulk Captures):**
   - Typing **`\t:`** (`\` → `%` via existing sigil alias, zero Shift key!) opens Bob's `task_template` completion menu from `bob capture-complete` (config-only read: ~1–2 ms, far inside the ≤ 50 ms menu keystroke budget of `decisions:capture-keystrokes-have-latency-budgets`).
   - Selecting a template applies a single undoable `draft_edits` splice replacing `%t:<slug>` with the expanded capture item(s). Works seamlessly mid-draft alongside other capture items!
3. **Latency Budget Accounting (`decisions:capture-keystrokes-have-latency-budgets`):**
   - `Control-T` shelf open: **≤ 16 ms** (reads warm in-memory `SavedTemplateShelf` cache refreshed on launch/commit/5 s panel-show TTL — zero subprocesses on open or filter).
   - `%t:` completion lane: **≤ 10 ms** (reads only `~/.config/bob/config.yml`, zero vault file reads, zero scaling with vault size).
   - Dry-run preview after splice: identical to ordinary capture dry-run (≤ 150 ms p95 budget; benchmarked before/after via `scripts/dev/bench_capture` and `Scripts/capture-perf-report`).

### 5.2 Obsidian Quick-Create: `Ctrl+T` Task Templates Card

Expose a dedicated Obsidian command (**Bob: New from task template**, suggested default **`Ctrl+T`** to mirror Mac Capture's `Control-T` muscle memory; also surfaced in Command Mode `:` and the command palette).

```text
╭─ ⊕ TASK TEMPLATES ────────────────────────────── current: gtd_daily.md ─╮
│ Filter  [                                                             ] │
│                                                                         │
│  [s]  Summarize yesterday                1 task · #agent → current      │
│  [m]  Daily + weekly review drafts       2 tasks · ⧗ chain → current    │
│  [r]  Red badges                         1 task · today  → gtd          │
│  [w]  Drink 4oz of water                 1 task · #off   → body         │
│  [p]  Do 10 pushups                      1 task · #off   → body         │
│  [j]  Apply to job                       1 task · 2 args → job          │
│                                                                         │
│  Preview                                                                │
│    + Summarize 2026-12-26's daily note  #agent  PLAN  ^summarize-2026…  │
│                                                                         │
╰─ ⏎ add · ⇧⏎ dry-run · Tab target (current ⇄ default ⇄ pick) · Esc close ╯
```

- **Context-aware ranking:** Templates matching the active note (via `home: current` + `fallback_home` or `home == activeNote`) float to the top with a faint `this note` pill.
- **Destination toggle (`Tab`):** Cycles cleanly between `current note` (`--here`), the template's configured default `home`, and an inline vault note picker (`--route`) — answering Requirement 2's *"to the current (or any target?) file"* without cluttering the happy path.
- **Dismissal parity:** Follows `decisions:q-and-ctrl-bracket-mirror-esc` (`Esc`, `Ctrl+[`, and `q` outside text inputs).

### 5.3 Obsidian Embedded Task Chips (`bob-chips`)

Task chips join Copy chips and Command chips inside `bob-chips` with pixel-matched two-part capsule geometry (`0.1em 0.5em 0.12em`, `.92em`, `box-decoration-break: clone`, zero vertical or horizontal reflow across states).

#### Syntax Forms

| You type | Rendered pill / card | Behavior on Click or `⌘↵` |
|---|---|---|
| `` `add: summarize-yesterday` `` | `+` **Summarize yesterday** (emerald text-font pill) | Runs `bob templates run summarize-yesterday --here <note>` |
| `` `add[Draft summary]: summarize-yesterday` `` | `+` **Draft summary** (custom label override) | Same, with custom visible label |
| `` `add: monday-review-drafts` `` | `+` **Daily + weekly review drafts · 2** (subtle `· N` count) | Spawns both tasks atomically (or reuses existing daily task!) |
| `` `add: red-badges @gtd` `` | `+` **Red badges** (with `→ gtd` in tooltip) | Explicit target note override |
| `` `add: apply-job "Two Sigma" https://…` `` | `+` **Apply to job** | Runs with pre-bound args (omitted args open the inline arg form) |
| ` ```bob-add Launch prep ` fence *(Phase 4)* | Titled emerald card listing previewed tasks + **`[ Add N ]`** button | Runs the inline capture block through `bob capture` with `--here` |

#### Visual States & Micro-Interactions

| State | Visual Treatment |
|---|---|
| **Rest** | Solid emerald well (`--bob-task-chip-hue`, default `var(--color-green)`) with white `+` (Lucide `list-plus` or `plus`) glyph; 10% tinted body, 50% border, text-font label at weight 500, faint `· N` badge when N ≥ 2. |
| **Hover** | Body 17%, full-ink border (120 ms transition). After 0.4 s, structured DOM tooltip (zero subprocesses, read from warm snapshot): destination note, numbered task preview lines with `#agent` and `⧗ starts after` tags, and `"Click or ⌘↵ to add · ⇧Click previews · ⌥Click edits"`. |
| **Armed (`⌘↵` target)** | Full-ink border + soft green halo (zero size change), plus muted **`⌘↵ Add`** (or **`⌘↵ Add · LABEL`** when targeting another line of the task) keycap capsule at cursor line end. |
| **Adding (in flight)** | Spinner in fixed-width well (~30–60 ms). |
| **Added (1.6 s dwell)** | Bright green well with white `✓` check + single yank-flash pulse + clean Notice toast naming the created task(s) with clickable jump link (`Added 2 tasks → gtd_daily.md · Open`). |
| **Already exists (`on_existing: refuse` / all reused)** | Calm muted-check flash (never error red) + Notice `Already added today: Summarize 2026-12-26's daily note · Open`. |
| **Unknown / invalid template** | Pale well, muted `⊘`, dashed border; click shows one Notice naming the unknown slug or config error. |
| **Protected folder / Mobile** | Notes under `mail/`, `ref/`, `ref_history/`, `.bob/`, `_conflicts/`, unknown query rows, or mobile render dimmed/inert or copy-only (matching `bob-chips`'s existing security boundary). |
| **Print / PDF export** | Plain inline code (or plain task list for `bob-add` fences), matching `copy:` and `run:`. |

#### Unified `⌘↵` Resolution & `Mod+Shift+Y` Authoring Card

- **Unified `⌘↵` rule:** `bob-chips` resolves both `run:` and `add:` chips through one shared `actionChipAt` cursor → line → task precedence rule (links under cursor still win, matching existing `commandChips.chipAt`). If a task line holds both a `run:` and an `add:` chip and the cursor is on neither, it reports `2 chips on this line · move onto one` — never guesses.
- **Unified `Mod+Shift+Y` Make or Edit Chip card:** Upgrades the existing 2-way `[ Copy | ▶ Run ]` Kind selector to **`[ Copy | ▶ Run | + Add ]`**. In `Add` mode, a searchable template picker fills from the warm catalog, previews the live emerald pill + resolved tasks, allows optional Label / Target (`@note`) / Args overrides, and writes exact Markdown in one undoable transaction.

---

## 6. First Use Case: Line-by-Line Audit of `~/bob/gtd_daily.md`

### 6.1 Complete Inventory of All 10 Chips in `~/bob/gtd_daily.md`

| Line | Chore | Current Chip | Action | Target Chip / Notes |
|---|---|---|---|---|
| 14 | `#pre #sync` Run sync | `run: bob gcal sync -n 2 && bob gkeep pull && bob gmail sync` | **Keep `run:`** | CLI command sequence, not task creation. |
| 15 | `#pre #browser` Bank | `run: bob bank import -D ~/Downloads/*.qfx` | **Keep `run:`** | CLI import command. |
| 20 | `#pre #periods` **Summarize yesterday** | ``copy[summary prompt]: Summarize yesterday's daily note (`bob periods brief yesterday` …). %m:@xlarge`` | **Migrate** | `` `add: summarize-yesterday` `` → 1 `#agent` task (`^summarize-{yesterday}`). |
| 24 | `#pre #init` Reconcile | `run: bob task reconcile` | **Keep `run:`** | CLI maintenance command. |
| 26 | `#post #periods` **Weekly review** | ``copy[last-week prompt]: Update the last-week period note (`bob periods show last-week` …)`` *(drifted: missing `%m:@xlarge`)* | **Migrate** | `` `add: review-last-week` `` → fallback `#agent` task (`^review-{last_week}`); `on_existing: refuse` guards against duplicate if PRE already spawned it! |
| 27 | `#pre #terminal` **Ack external events** | `copy: bob gcal ack -n 7` | **Keep `copy:`** | Interactive terminal TUI (`a ack · n note · s skip`); requires a live TTY, not a background task. |
| 28 | `#pre #periods` **Start last week's review draft** | ``copy[last-week prompt]: Update the last-week period note (`bob periods show last-week` …). %m:@xlarge`` | **Migrate** | `` `add: monday-review-drafts` `` (`on_existing: reuse`) → if yesterday's summary already exists from line 20, spawns ONLY `^review-{last_week}` wired `starts after` `^summarize-{yesterday}`; if not yet spawned, spawns BOTH wired together! |
| 29 | **Quarterly review** | ``copy[last-quarter prompt]: …`` | **Migrate** | `` `add: review-last-quarter` `` (single fallback `#agent` task, `^review-{last_quarter}`). |
| 30 | **Yearly review** | ``copy[last-year prompt]: …`` | **Migrate** | `` `add: review-last-year` `` (single fallback `#agent` task, `^review-{last_year}`). |
| 31 | `#pre #periods` **Start last quarter's review draft** | ``copy[last-quarter prompt]: …`` | **Migrate** | `` `add: quarter-review-drafts` `` (`on_existing: reuse`) → 3-stage `starts after` chain (`Yesterday` → `Last Week` → `Last Quarter`), smoothly reusing any stage already created! |
| 32 | `#pre #periods` **Start last year's review draft** | ``copy[last-year prompt]: …`` | **Migrate** | `` `add: review-last-year` `` (spawns `^review-{last_year}` `#agent`; note chore text says finish Quarterly review first, so launching only after Bryan closes Q4 review stays deliberate). |

### 6.2 How Monday Morning Flows End-to-End

```mermaid
---
title: "How does one Meta+Enter spawn and sequence Monday period reviews?"
accTitle: "Monday period review Task Chip flow"
accDescr: "Traces activating add: monday-review-drafts through idempotent ID resolution, atomic capture, and sequential sase-bob dispatch."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 210
---
flowchart TD
  TRIG["`**Meta+Enter on add: chip**<br/>monday-review-drafts in gtd_daily`"]
  EXP["`**Expand via BOB_NOW**<br/>2026-12-27 and 2026-W52`"]
  CHK{{"`**Tasks exist?**`"}}
  BOTH["`**Already Added**<br/>No write; jump toast`"]
  REUSE["`**Reuse Daily**<br/>Spawn weekly linked<br/>starts after daily`"]
  SPAWN["`**Atomic Spawn**<br/>Create daily + weekly<br/>with starts after`"]
  A1["`**Agent 1 Runs**<br/>Private project drafts<br/>Sunday summary`"]
  A2["`**Agent 2 Waits**<br/>Held on #agent until<br/>Agent 1 lands`"]
  GO2["`**Agent 2 Runs**<br/>Reads Sunday summary,<br/>drafts 2026-W52`"]

  TRIG ==> EXP
  EXP --> CHK
  CHK -->|"Both"| BOTH
  CHK -->|"Daily only<br/>(reuse)"| REUSE
  CHK -->|"Neither"| SPAWN
  REUSE --> A2
  SPAWN --> A1
  SPAWN --> A2
  A1 -.->|"lands Review<br/>or Done"| A2
  A2 ==>|"waits_for finished"| GO2

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class TRIG,EXP,REUSE,SPAWN,A1,A2 focus
  class CHK decision
  class BOTH,GO2 outcome
```

*Figure 2: Activating `add: monday-review-drafts` in `gtd_daily.md` resolves `{yesterday}` and `{last_week}` against `BOB_NOW`, handles partial or full prior spawns without duplicates via `on_existing: reuse` (either branch feeds `Agent 2 Waits`), and relies on `decisions:agents-wait-on-their-tag` so Agent 2 launches automatically as soon as Agent 1's Sunday summary lands in Review or Done. (Rendered and verified via Mermaid CLI 12.0.0: 677 × 952 px, 93.8% PDF fit.)*

### 6.3 Before & After in `~/bob/gtd_daily.md`

**Before (lines 20 & 28):**
```markdown
- [ ] #task #gtd #pre #periods **Summarize yesterday**: launch an agent with ``copy[summary prompt]: Summarize yesterday's daily note (`bob periods brief yesterday` prints the instructions and evidence). %m:@xlarge`` · done once the agent runs, or when yesterday's summary is already drafted or edited. [repeat:: every day when done] [scheduled:: 2026-12-27] [created:: 2026-12-26]
- [?] #task #gtd #pre #periods **Start last week's review draft**: after **Summarize yesterday** (the week brief reads Sunday's summary), launch an agent with ``copy[last-week prompt]: Update the last-week period note (`bob periods show last-week` prints its path). %m:@xlarge`` · done once the agent runs, or when last week's Review is already drafted or edited. [repeat:: every week on Monday when done] [scheduled:: 2026-12-28] [created:: 2026-12-21]
```

**After (crisp, DRY, zero manual copy-paste, auto-sequenced):**
```markdown
- [ ] #task #gtd #pre #periods **Summarize yesterday**: `add: summarize-yesterday` · done once the task is spawned, or when yesterday's summary is already drafted or edited. [repeat:: every day when done] [scheduled:: 2026-12-27] [created:: 2026-12-26]
- [?] #task #gtd #pre #periods **Start last week's review draft**: `add: monday-review-drafts` (chains after yesterday's summary automatically) · done once the task is spawned, or when last week's Review is already drafted or edited. [repeat:: every week on Monday when done] [scheduled:: 2026-12-28] [created:: 2026-12-21]
```

Notice the morning review gesture on line 20: `]s` lands on **Summarize yesterday** → cursor line lights up with `⌘↵ Add` → press **`⌘↵`** (spawns `Summarize 2026-12-26's daily note`, tags `#agent`, links into today's `PLAN` Pomodoro, flashes `✓`) → press **`Ctrl+Enter`** (completes the PRE chore and advances `]s` to the next due chore!).

---

## 7. Recommended Solution & Phased Implementation Roadmap

### Phased Delivery Plan

| Phase | Repository / Owner | Deliverables | Key Verification |
|---|---|---|---|
| **Phase 0 (Prereq)** | User config (`~/.config/sase/sase.yml`, `~/bob/gtd.md`) | Pick or create a **private (`🔒`)** SASE project for `gtd`/`gtd_daily` (e.g., private `gtd` repo via `sase_project:` or `bob_sase.routes`) and add `gtd` to `bob_sase.private_sources`. | `sase bob scan --dry-run` shows a `🔒` destination and 0 exposure refusals on a test `#agent` task in `gtd_daily.md`. |
| **Phase 1 (Core Engine)** | `bob-cli` | `templates:` config loader + validator; built-in date/period/note token resolver (`BOB_NOW`-aware); `on_existing` (`suffix` / `refuse` / `reuse`) + `#agent` auto-ID minting compiling into `CaptureBatchPlanner`; `bob templates [list\|show\|check\|run]` CLI + JSON contracts + `bob __catalog` entries; `%t:<slug>` capture expansion & `capture-complete` menu (`GRAMMAR_REVISION` bump). | Rust unit + CLI integration tests covering single/multi-task bundles, `starts after` chains, `on_existing: reuse` partial overlap, `refuse` idempotency, signed-agent guards, TODO gates, and non-task home fallbacks. |
| **Phase 2 (Mac Capture)** | `bob-mac-capture` | Upgrade `SavedTemplateShelf` (`Control-T`) to fetch `bob templates list -f json` alongside `%t` shelf (Configured Templates pinned above Recent Bulk `%t` with 1-key badges, multi-task count, `#agent` pills, `⌃↩` fast-submit, tabstop splice for `args:`); wire `%t:` completion + `draft_edits` splice. | `just portable-check`, `Scripts/macos-ci-check`, and before/after capture latency bench (`scripts/dev/bench_capture`) proving zero regression against `decisions:capture-keystrokes-have-latency-budgets`. |
| **Phase 3 (Obsidian Card & Task Chips)** | `bob-plugins` (`bob-chips`, `bob-navigation-hotkeys`, `bob-command-mode`) | Warm `bob templates list -f json` snapshot store with last-good retention; **`Ctrl+T` Task Templates Card** (`Tab` target switcher, inline arg form, dry-run preview); first-class **Task chip (`add:` / `add[Label]:`)** in `bob-chips` (emerald well, `+` glyph, `· N` badge, warm tooltips, unified `⌘↵` resolution + `⌘↵ Add` keycap, `Shift+Click` dry-run, `Alt+Click` / `Mod+Shift+Y` 3-way `Copy \| Run \| Add` card, Command Mode writer execution + `Already added` jump toast). | `npm run validate`, unit + E2E Obsidian chip/card tests, `bob plugins sync`. |
| **Phase 4 (Polish & Migration)** | `bob-plugins`, user config & `~/bob/gtd_daily.md` | Optional `bob-add` multi-line fence cards for note-local task bundles; populate Bryan's `templates:` in `~/.config/bob/config.yml` (period drafts + repeatable `red-badges`/`water`/`pushups`); migrate the 7 period-review `copy:` chips in `~/bob/gtd_daily.md` (keeping `copy: bob gcal ack -n 7` and all 3 `run:` chips); resolve `^forever-tasks` (close Req. 1 as obsoleted, split or decline Req. 2 habit counters). | Real Monday dry-run & live run on `gtd_daily.md`; verify `sase-bob` dispatches Agent 1 then releases Agent 2 on `starts after`. |

### Open Decisions for Bryan Before Planning Locks

1. **Private SASE project for `gtd` / period reviews:** Should `gtd` route to a dedicated new private SASE project (e.g., `bbugyi200/gtd` or `bbugyi200/bob-vault`), or reuse an existing private project (like `fleet` / `body`)? *(Recommended: dedicated private `gtd` project + `gtd` in `bob_sase.private_sources`.)*
2. **Obsidian chip activation key:** Confirm adopting **`⌘↵` (`Meta+Enter`)** for Task chips to match `run:` command chips and keep `Ctrl+Enter` strictly for task completion? *(Recommended: Yes — `⌘↵` activates, `Ctrl+Enter` completes.)*
3. **Obsidian quick-create hotkey:** Confirm **`Ctrl+T`** to match Mac Capture's `Control-T` (with Command Mode `:` and palette fallback)? *(Recommended: Yes.)*
4. **Inline `bob-add` fences in v1 vs Phase 4:** Ship config-backed `` `add: <id>` `` first and defer inline `bob-add` fences to Phase 4, or include `bob-add` fences in the initial epic? *(Recommended: Ship config-backed `add:` in v1 for faster delivery and cleaner DRY notes; add `bob-add` fences in Phase 4 once real note-local demand appears.)*
5. **Remainder of `^forever-tasks`:** Once Task Templates ship, should Requirement 2 of `^forever-tasks` (daily/period habit quota counters with red badges) be split into a tiny standalone task or dropped?
