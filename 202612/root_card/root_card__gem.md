# Migrating `org.md` to `root.md` and Designing the Root Card

> **Research question:** How should Bryan migrate the Bob Obsidian vault tree apex from `org.md` to `root.md`, modernize the note to match his best area notes, design an intuitive, reliable, and beautiful **Root Card** property card (including cabinets and special functionality), and define a new **Root Card** glossary term? Is this plan a good idea, what should be adjusted, and what is the recommended implementation?

---

## Executive Summary

**Verdict: Strongly recommended — with six concrete architectural adjustments.** Migrating `~/bob/org.md` to `~/bob/root.md` retires the last Zorg-converted relic at the top of the vault, completes Bob's Property Card family with a calm **Vault Atlas & Compass**, and touches a surprisingly narrow surface across the codebase (20 vault files, 4 Rust production files in `bob-cli`, 0 runtime references in `bob-plugins` or `bob-mac-capture`).

**Recommended target design, in one sentence:** `~/bob/root.md` becomes an **untyped, path-canonical, taskless vault apex** (~10 lines of human-owned Markdown with no `type:` and no `parent:`), with `all_time.md` and `type.md` pointing to it directly, the 14 Zorg-era structure notes quarantined cleanly beneath a new `legacy_org.md` hub (`parent: "[[root]]"`), and a new **`Root Card`** property card (`data-card-kind="root"`, circular `compass` tile, neutral paper, Portal Strip for live vault landmarks, and **five derived vault-wide cabinets** — `Areas`, `Projects`, `Notebooks`, `Albums`, `Prose` — stacked above the shared `-0` Properties foot with an aggregated Vault Health lint chip).

### Summary of Justified Requirement Adjustments

| # | Original Assumption / Wording | Recommended Adjustment | Why It Matters |
|---|---|---|---|
| **1** | `~/org/org.md` → `~/org/root.md` | **`~/bob/org.md` → `~/bob/root.md`** | `~/org/` is the retired Zorg vault (`org.zo`, Jan 2026) and has no `.md` files. The live Obsidian vault is `~/bob/`, where `bob.md:77` tracks `Migrate [[org]] to [[root]]!`. |
| **2** | "Make it look like some of my better area notes" | **Visual & editorial parity only — keep `root.md` untyped and path-canonical, never `type: "[[area]]"`** | Mirrors `decisions:bank-hub-is-path-canonical-never-area`. Typing `root.md` as an area would cause dual-card ownership, force a `parent:` key on the parentless apex, pollute `bob areas`, and expose meaningless Area Settings and capture routes. |
| **3** | "Every other note's parent chain should link to it" | **Keep `area.md` as the Area root sentinel (`area` → `area.md` → `type.md` → `root.md`); do not reparent top-level areas to `root.md`** | Top-level areas (`body`, `cash`, `dev`, `gtd`, `job`, `love`) already reach `root.md` via `area.md` → `type.md`. Reparenting them breaks `bob areas` root resolution, `decisions:theme-hue-is-config-pin-exempt-area-hash`, `pomodoro_homes`, and `navGroupsTree`. |
| **4** | Direct rename of all `parent: [[org]]` links | **Quarantine the 14 Zorg-era structure notes under `legacy_org.md` (`parent: "[[root]]"`), fixing their unquoted `parent: [[org]]` YAML lists** | Directly reparenting 14 dead Zorg hubs (`fake_zo_data`, `nozo`, `z_key`, `ticktock`, etc.) floods `root.md` (`Ctrl+=` shows 17 children instead of 3). A `legacy_org.md` hub mirrors Bryan's `legacy_cash`/`legacy_dev`/`legacy_gtd` pattern while keeping all 425 legacy descendants rooted at `root.md`. |
| **5** | Cabinets like an Area Card | **Five vault-wide *derived* cabinets (`Areas`, `Projects`, `Notebooks`, `Albums`, `Prose`) + `-0` Properties — zero stored `> [!…]` callouts in `root.md`** | Avoids duplicating `area.md`'s `## Areas` callout, prevents nightly sync churn on a 250-line generated `root.md`, eliminates absorption DOM fragility, and reuses `bob-ledger-tools`'s 4 already-cached report services + `navGroupsTree` with zero new CLI commands or paint-time spawns. |
| **6** | Terminology & rollout order | **Explicitly disambiguate `Root Card` from `Root Parent` / `area.md`, and ship `bob-cli` before updating `all_time.md`** | "Root" already names `Root Parent` (`[root::]`, `root: true` pill) and `area.md` (area root). Shipping `bob-cli` (`all_time` → `[[root]]`) ahead of the vault edit respects `decisions:bob-cli-releases-ride-a-daily-train` so older hosts never raise `wrong_parent` in `bob periods list -p`. |

---

## 1. Empirical Audit: What Actually Exists Today

### 1.1 Vault Ground Truth (`~/bob/`)

Direct inspection of `~/bob/` (4,465 active-tree notes scanned outside `done/`, `ref/`, `mail/`, `_generated/`, `_meta/`, `_conflicts/`, `_templates/`, plus targeted audits of `done/`, `ref/`, and `mail/`) establishes:

- **`~/bob/org.md`** is a 27-line Zorg-converted file (`generated_from_zorg: true`, 7 `zorg_*` frontmatter keys, `zorg_source_abs: "/home/bryan/org/org.zo"`). Its body consists of 18 lines of `# `-prefixed Zorg comments (rendered as 18 consecutive H1 headings in Obsidian) listing obsolete Zorg shortcuts (`[[fake_zo_data]]`, `[[nozo]]`, `[[z_key]]`, `[[ticktock]]`, `[[query]]`, etc.).
- **Every modern Bob note already reaches `org.md` cleanly:**
  - **All 18 areas, 104 projects, 39 notebooks, 7 albums, 248 records, 1 prose note (`sase_blog_contents.md`), `bank.md` (+ 2 bank months), `dash.md` (+ `dash_stats`, `dash_projects`, `dash_references`), 57 `done/*` archives, and 33 `mail/*` notes** reach `org.md` via `type.md` (`539` active-tree descendants under `type.md`, of which `438` sit beneath `area.md`).
  - **All canonical period and 2026+ daily notes** (`725` active-tree descendants) reach `org.md` via `all_time.md`.
  - **Modern `ref/` notes** (`1,423` total in `ref/`) reach `org.md` through their reading-task home (e.g., `bob`, `sase`, `dev` → `area` → `type` → `org`) or legacy `*_ref` hubs (`ref.md` → `type` → `org`).
  - **Unrooted historical notes** are almost exclusively pre-period Zorg dailies (`2023/*`, `2024/*`, `2025/*` pointing to retired monthly stubs like `2025/202511`), Zorg archived project stubs (`paused_projects#rap`), and dotfile/agent config notes (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `obsidian_vimrc.md`). Touching those 2,700+ historical Zorg files is out of scope.
- **Exactly 20 active files in `~/bob/` reference `org`:**

| Group | Count | Files | Current Form |
|---|---|---|---|
| **Live structural children** | 2 | `all_time.md`, `type.md` | Quoted `parent: "[[org]]"` (+ `[[org\|↑ org]]` nav line on `all_time.md`) |
| **Templater defaults** | 2 | `_templates/new_note.md`, `_templates/new_prose.md` | Fallback `'[[org]]'` when no active file exists |
| **Zorg-era structure hubs** | 14 | `fake_zo_data.md`, `horizon.md`, `howto.md`, `log.md`, `math.md`, `maybe.md`, `nozo.md`, `projects.md`, `query.md`, `template.md`, `term.md`, `tick.md`, `ticktock.md`, `z_key.md` | **Unquoted** `parent: [[org]]` (parses as YAML nested list `[['org']]`!) anchoring **425** Zorg-era descendants |
| **Stray scratch note** | 1 | `Untitled 3.md` | 6-line empty note from `2026-06-07` (`parent: "[[org]]"`, body `# Untitled 3`) |
| **Task / note mentions** | 1 | `bob.md` | Line 77 (`^migrate-org-root`, this task), line 400 (`^ch-jumper-keymaps`, cites `org`'s shortcut table), line 743 (historical `2026-06-07` bullet) |

- **Obsidian configuration & plugins in `~/bob/.obsidian/`:** Zero references to `org` or `org.md` in `hotkeys.json`, `bookmarks.json`, `app.json`, `obsidian_vimrc.md`, or any plugin `data.json`.

### 1.2 Codebase Ground Truth Across All Three Repositories

| Repository | Exact Touchpoints Found | Notes |
|---|---|---|
| **`bob-cli`** | • `src/native/periods/scaffold.rs:55,205` (`parent: "[[org]]"`, `[[org\|↑ org]]`)<br>• `src/native/periods/problems.rs:168` (`None => "[[org]]"`)<br>• `src/native/periods/report.rs:759` (`{ "id": "org", "path": "org.md", "label": "↑ org" }`)<br>• `src/native/periods/labels.rs:144,149,230` (`↑ org`)<br>• `tests/fixtures/periods/scaffold-all_time.md` & `tests/cli/periods.rs` (5 tests)<br>• `docs/periods.md`, `docs/reference/vault-format.md`, `docs/reference/glossary.md` | Plus additive `root.md` support mirroring `bank.md`: `NoteKind::Root` in `src/native/props/roles.rs` (guarding `parent`), `@root` task-capture refusal in `src/native/capture_language/` & `src/native/capture/plan.rs` & `src/native/capture_parse.rs`, and `note_catalog` classification. |
| **`bob-plugins`** | • **Zero runtime references to `org.md`**<br>• Docs: `docs/bob-ledger-tools.md:631` (mentions `all_time.md` next to `org.md`)<br>• Fixtures/tests: `plugins/bob-ledger-tools/scripts/fixtures/stats/period-strip-when-all.json`, `scripts/test-ledger-tools-period-notes.cjs`, `scripts/test-navigation-parent-change.cjs`, `scripts/test-navigation-period-links.cjs` | All new Root Card & derived-cabinet code lives in `plugins/bob-ledger-tools/src/` (plus a small UX polish in `bob-navigation-hotkeys`). |
| **`bob-mac-capture`** | • **Zero runtime references to `org.md`**<br>• Only 1 transfer-merge test fixture (`Tests/Fixtures/capture-transfer-merge.json`, `CaptureTransferPresentationTests.swift`, `generate-transfer-preview-fixtures.sh`) quoting `bob.md`'s old task text. | Thin-client contract (`decisions:mac-capture-is-a-thin-client`) automatically surfaces `bob-cli`'s `@root` capture refusal with zero Swift code changes. |

---

## 2. Critique of the Proposal & Architectural Trade-Offs

### 2.1 Is This a Good Idea?

**Yes — both structurally and experientially.**
1. **Navigational completeness:** Pressing `Ctrl+-` (`open-parent-note`) from anywhere in the vault currently culminates in a broken-looking Zorg comment file (`org.md`). Landing instead on a serene, authoritative `root.md` with a live Root Card makes the vault's hierarchy feel intentional from leaf to summit.
2. **Real operational value:** Bob currently has **no single surface** that shows all 7 albums (`album.md` just tells you to run `bob albums list`), all 39 notebooks by owner, all 18 areas with hue dots and rolled-up counts, all active projects, and vault-wide catalog staleness in one calm place. `dash.md` is a tactical *task execution* board; `dash_stats.md` is a *time analytics* mirror. A **Vault Atlas & Compass** at `root.md` fills a genuine third role without overlapping either dashboard.
3. **Low risk, high leverage:** The Property Card kit (`createPropertyCardHost`, `propertyCardAdoptTitle`, `propertyCardFrontmatterOwnMounted`, `propertyCardFootBuildEl`, `propertyCardCabinetStack`, `propertyCardNoteSpecies`) and all 5 backing data sources (`areas`, `projects`, `notebooks`, `albums` shared report services + `navGroupsTree`) are already built, tested, and running in `bob-ledger-tools`.

### 2.2 The Five Design Traps to Avoid

#### Trap 1: Typing `root.md` as `type: "[[area]]"`
Bryan asked to *"make it look like some of my better area notes, for example."* Treating that as a schema requirement (`type: "[[area]]"`) would recreate the exact failure mode documented in `decisions:bank-hub-is-path-canonical-never-area` (`research:202611/bank_hub_demotion/bank_hub_demotion.md`):
- Two card owners fighting over the title slot (`Area Card` vs `Root Card`).
- `bob areas check` emitting a permanent `area_parent_missing` hard error (the root has no parent!).
- `root` polluting `area.md`'s `## Areas` catalog, capture `@route` targets, `bob plan` Ready caps, and `pomodoro_homes`.
- Eight Area Settings (`Hue`, `Default type`, `Clock`, `Ready cap`, `Review`, `Capture names`, `Lives under`) that are nonsensical on a taskless vault apex.

**Resolution:** `root.md` is an **untyped, path-canonical hub** (`^root\.md$` at the vault root), matching `bank.md` verbatim in architectural pattern:
- Precedence in `propertyCardNoteSpecies` (`240t-plugin-property-card-note-species.js`): `root` (path) → `bank` (path) → exclusions → `album` → `record` → `area`/`project` → temporal → `notebook` → `prose` → `ref`. Even if someone accidentally adds `type: "[[area]]"` to `root.md`, the path rule wins so two cards can never mount together, and the foot lint warns about the accidental `type:` key.
- In `bob-cli`: `NoteKind::Root` (`"root"`) in `src/native/props/roles.rs` matched by path `root.md` right beside `bank.md`; `parent` is classified as `Role::Identity` (`"root.md is the vault apex and has no parent"`) alongside `type`; no `props_contract_v1` / Area Settings; `setting.*` ops refuse with `prop_setting_disabled`.
- In `bob capture`: `@root` refuses task writes (`root_holds_no_tasks`: `"root.md is the vault root and holds no tasks — capture into an area/project or leave unrouted for @mac_inbox"`), mirroring `BANK_HOLDS_NO_TASKS_CODE`.
- In `bob-plugins`: exclude `"root.md"` in `HOME_CARD_TYPE_NOTES` (`249b`), `noteCardPathExcluded` (`240t`), and `navGroupsTreeExcludedFastNormalized` (`296h`).

#### Trap 2: Conflating the Vault Root (`root.md`) with the Area Root (`area.md`)
Today's vault has a clean two-tier top:

```text
TODAY (org.md — 17 direct children)             PROPOSED (root.md — 3 direct children)
───────────────────────────────────             ──────────────────────────────────────
org.md  (Zorg relic)                            root.md  (untyped apex + Root Card)
├── type.md  (539 active descendants)           ├── type.md  (539 active descendants)
│   ├── area.md  (area root, 18 areas)          │   ├── area.md  (area root — UNCHANGED)
│   │   ├── body, cash, dev, gtd, job, love     │   │   ├── body, cash, dev, gtd, job, love
│   └── project, notebook, album, record, ...   │   └── project, notebook, album, record, ...
├── all_time.md  (725 active descendants)       ├── all_time.md  (725 active descendants)
├── [14 Zorg hubs w/ unquoted [[org]]] (425)    └── legacy_org.md  (archived org.zo index)
└── Untitled 3.md  (empty scratch)                  └── [14 Zorg hubs w/ quoted "[[legacy_org]]"]
```

Keeping `area.md` as the parent of the 6 top-level areas preserves `bob areas` (`src/native/areas/graph.rs`), `decisions:theme-hue-is-config-pin-exempt-area-hash` (top-level area = `parent: "[[area]]"`), `pomodoro_homes`, `props` parent validation, and `navGroupsTree` (`NAV_GROUPS_TREE_SENTINEL_AREA = "area.md"`). Every area still terminates at `root.md` in two clean hops (`area` → `area.md` → `type.md` → `root.md`).

#### Trap 3: Flooding `root.md` with 14 Legacy Zorg Structure Notes
All 14 Zorg-era children of `org.md` (`fake_zo_data`, `horizon`, `howto`, `log`, `math`, `maybe`, `nozo`, `projects`, `query`, `template`, `term`, `tick`, `ticktock`, `z_key`) carry `generated_from_zorg: true` and broken unquoted YAML `parent: [[org]]`. They still anchor 425 historical notes (e.g., `horizon.md` has 192 descendants, `projects.md` has 84, `tick.md` has 49, `z_key.md` has 48).
- **Deleting `org.md` without reparenting** orphans 425 notes.
- **Reparenting all 14 directly to `[[root]]`** ruins `root.md`'s child list (`Ctrl+=` becomes a wall of Zorg ghosts).
- **Recommended adjustment (`legacy_org.md`):** Follow Bryan's established convention (`legacy_cash`, `legacy_dev`, `legacy_body`, `legacy_gtd`, `legacy_inbox`): create `~/bob/legacy_org.md` with `parent: "[[root]]"`, preserve `org.zo`'s shortcut table inside it (keeping `bob.md:400` `^ch-jumper-keymaps` valid), and reparent the 14 Zorg hubs to quoted `parent: "[[legacy_org]]"`. Delete the empty 6-line `Untitled 3.md` (or ask Bryan to confirm deletion). Result: **100% of historical parent chains still terminate at `root.md`**, and `root.md` has just **3 crystal-clear direct children** (`all_time.md`, `type.md`, `legacy_org.md`).

#### Trap 4: Storing Generated Catalog Callouts Inside `root.md`
We evaluated three cabinet architectures for `root.md`:

| Model | Mechanism | Pros | Cons | Verdict |
|---|---|---|---|---|
| **A. Stored catalogs** | Make `bob areas/projects/notebooks/albums sync` write `> [!…]` callouts into `root.md` | Works in Source/mobile with full lists | Duplicates `area.md`'s `## Areas`; turns `root.md` into a 250-line machine-churned file touched on every nightly commit; breaks the ownership model (root doesn't directly own projects/notebooks/albums) | **Reject** |
| **B. Properties-only (`-0`)** | No content cabinets (like Day/Period cards) | Minimal code | Misses vault exploration, loses `-`/`--` cabinet ergonomics, manual body drifts as areas/albums/prose grow | **Reject** |
| **C. Derived vault-wide cabinets (`derived: true`)** | Same 5 cabinet kinds (`Areas`, `Projects`, `Notebooks`, `Albums`, `Prose`) rendered lazily from already-warmed shared report services + `navGroupsTree`, zero stored callouts | **Zero git churn on `root.md`**, zero duplication with `area.md`, zero absorption DOM hiding, zero new CLI commands or paint-time spawns, identical `-0`..`-5` muscle memory as Area/Project cards, surfaces vault-wide stale-catalog `↻ Sync` actions | Requires desktop plugin + warm report cache (gracefully absent when cold or on mobile; 10-line Markdown body remains 100% navigable offline/mobile) | **Recommend** |

Look closely at how well Option C fits `decisions:cabinets-absorb-catalogs-at-render-time` and the existing `Prose` cabinet precedent (`241tc-plugin-cabinet-prose.js`, `240wc-plugin-cabinet-providers.js:61`):
- **Nothing is hidden** in `root.md` (so fail-open is trivial and 100% lossless).
- **Zero new cabinet kinds** are added to `PROPERTY_CARD_CABINET_KINDS` (`240wa`) or `config.yml`'s cabinet vocabulary — only `"root"` is added to `PROPERTY_CARD_CABINET_DEFAULT_TYPES` (`240wn`).
- The existing provider map in `240wc` is already keyed by cabinet `kind` and passes `context.species` into `applies(context)` and `buildBody(context)`. Extending `241al` (`areas`, `projects`, `notebooks`, `albums`) and `241tc` (`prose`) with a clean `species === "root"` derived branch reuses the entire cabinet chrome, `-` pick, `--` ladder, walker-footer overlay, and `config.yml` defaults machinery untouched.

#### Trap 5: Naming Collisions with "Root"
"Root" is already overloaded across Bob:
1. **`Root Parent`** (`glossary:root-parent`, `[root:: NOTE]`, `root: true` project flag, `ROOT` pill on `Project Card`, Stats `root_parent` dimension).
2. **Area Root** (`docs/areas.md` calls `area.md` "the root", `HostKind::Root`).
3. **`data-root-hue`** (CSS attribute for top-level area hue across `bob-ledger-tools`).

**Resolution:** Keep `root.md` and **Root Card** (far clearer and shorter than invented names like `apex`, `vault`, or `index`, and `bob.md` is already taken by the `bob` project), but enforce crisp boundaries:
- `data-card-kind="root"`, `NoteKind::Root` (`"root"`), `cabinets.root` — none collide with `data-root-hue` or `data-home-pill="root"` (scoped inside `data-card-kind="project"`).
- The new **Root Card** glossary entry explicitly disambiguates itself from `[[root-parent]]`, `area.md`, `dash.md`, and `[[stats-dash]]`.
- Update `docs/areas.md` phrasing where helpful to say "area root (`area.md`)" rather than bare "the root" when contrasting with `root.md`.

---

## 3. Designing `~/bob/root.md` (The Modernized Note)

Modeling on Bryan's cleanest area notes (`cash.md`, `dev.md`, `love.md`, `bank.md`), the stored Markdown should be **calm, sparse, human-owned, zero-churn, and completely readable on mobile or with plugins off**:

```markdown
---
summary: Root of the Bob vault tree — areas, projects, knowledge, records, and time.
created: 2026-12-02
---

# Root

Apex of the Bob vault tree. Every active note's `parent` chain terminates here through [[type]] (note types and the [[area]] hierarchy) or [[all_time|All time]] (years, quarters, weeks, and days).

Related: [[dash|Dashboard]] [[dash_stats|Stats]] [[bank|Bank]] [[dash_references|Reading]] [[legacy_org|Legacy Zorg]]
```

**Why this 10-line shape wins:**
- **No `type:` and no `parent:`** — cleanly untyped and parentless.
- **No `generated_from_zorg` or `zorg_*` provenance** — those stay in `legacy_org.md` (which preserves the original `org.zo` shortcut table for historical reference and `bob.md#^ch-jumper-keymaps`).
- **No `aliases: [Bob]`** — avoids Quick Switcher collision with the `bob.md` project note (`aliases: ["Vault Root"]` is optional; stem `root` + H1 `# Root` already resolve cleanly).
- **No redundant `## Dashboards` or `## Areas` prose sections** — the Root Card's Portal Strip and derived cabinets render the live atlas above this prose without duplicating it or needing absorption hiding, while the 2-line body still links every major pillar in Source mode, mobile, and Git.
- **Room to grow:** Bryan remains free to author personal `## Principles` or `## Notes` below if he ever wants to, and Bob will never overwrite a byte of the body.

---

## 4. Designing the Root Card (Intuitive, Reliable, Beautiful)

### 4.1 Visual Identity & Species Grammar

Bob's Property Card identity rule (`240f-plugin-property-card-species.js:2`) states: *"Hue says where, form says what, and words say both. A species never gets a hue of its own: its tile form and kicker word carry it."*

- **Species entry (`PROPERTY_CARD_SPECIES.root`):**
  ```js
  root: Object.freeze({ kind: "root", word: "Root", tile: "compass", icon: "compass", band: "", temporal: false, foldDefault: true }),
  ```
- **Tile form — `compass` (circular double-ringed medallion):**
  - Every one of the 12 existing species uses a rectilinear or notched-rectangle tile (`plain`, `field`, `leaf`, `spine`, `stack`, `sheet`, `folio`, `pennant`, `ribbon`). None is circular.
  - A circular medallion (`border-radius: 999px`) with a delicate inset inner hairline ring (`::after { inset: 3px; border-radius: 999px; border: 1px solid color-mix(in srgb, var(--bob-property-card-tile-edge) 55%, transparent); }`) around Lucide's **`compass`** icon is instantly recognizable in light mode, dark mode, grayscale, AND `forced-colors` (unlike `clip-path` shapes, `border-radius: 999px` preserves crisp system borders under `forced-colors`).
- **Paper & Accent — Calm neutral slate (never a single area's hue):**
  - `root.md` sits above all six top-level areas (`body` green, `cash` magenta, `dev` blue, `gtd` grey, `job` aqua, `love` yellow). Wearing any single area hue would misattribute the vault; inventing a 9th hue would violate Bob's rule.
  - Neutral architectural paper (`--bob-property-card-tint: 0%`, subtle neutral border + 2px muted-ink leading rail) lets the **6 vivid area hue dots** inside the `Areas` cabinet and the temporal cyan dot on `Today` provide restrained, meaningful color accents.
- **Kicker:** `ROOT · bob` (species word `ROOT`, plus the non-clickable vault directory name `bob` as a quiet subtitle part; zero parent breadcrumbs!).
- **Title:** `# Root` (adopted and hidden in Live Preview / Reading view via `propertyCardAdoptTitle`; falls back to first alias or `"Root"`). `propertyCardAccessibleName("root", "Root")` already deduplicates to `"Root"` (not `"Root: Root"`).
- **Subtitle:** Authored `summary:` from frontmatter, or a quiet `＋ Add summary` ghost button (matching `Notebook Card` and `Prose Card`) that opens the Property Editor on `summary`.
- **Header actions:** Compact collapse chevron (`▸`/`▾`, collapses Portal Strip + summary for the session; keeps kicker, title, and cabinet stack visible). **No `⊞ Settings` button** (unlike Area/Project Cards, `root.md` has no typed settings contract; `=` edits `summary` and `+` opens the generic Property Editor).

### 4.2 Portal Strip (Special Root Functionality — Without Duplicating Dashboards)

Inside the card body — between the title block and the cabinet stack, collapsible with the card's chevron — sits a single, compact wrapping strip of **Vault Landmark Portals**:

| Portal Chip | Target | Visual Cue / Opportunistic Live Readout (omitted if cold!) | Behavior |
|---|---|---|---|
| **Today** | `YYYY/YYYYMMDD.md` (local date) | Temporal cyan dot + short date (`Today · Dec 2`); dashed `+` cue if not yet created | Opens (or creates via daily flow) today's daily note |
| **All time** | `all_time.md` | Temporal glyph; direct child of `root.md` | Opens `all_time.md` |
| **Dash** | `dash.md` | Quiet `N today` pill when `bob-ledger-tools` Today cache is warm | Opens `dash.md` |
| **Stats** | `dash_stats.md` | Quiet chart glyph | Opens `dash_stats.md` |
| **Bank** | `bank.md` | Quiet amber `N waiting` badge when cached bank report reports `waiting.all > 0` | Opens `bank.md` |
| **Reading** | `dash_references.md` | Quiet `N reading` badge when `refLibraryReportState()` is warm | Opens `dash_references.md` |
| **Types** | `type.md` | Quiet `11` count (derived from `metadataCache` children of `type.md`); direct child of `root.md` | Opens `type.md` |

**Why a Portal Strip instead of a `Refs` or `Time` or `Types` cabinet:**
- `ref/` has **1,423 notes** — far too large for a cabinet drawer; `dash_references.md` (Reading Board) and Bob Refs own browsing it.
- `all_time.md` and `type.md` are single-hop landmarks, not multi-row catalogs Bryan needs to unfold from `root.md` daily.
- Keeping **only non-cabinet landmarks** in the Portal Strip and **collection counts exclusively on the cabinet fronts** eliminates all duplicate numbers on the card!
- Every portal link supports Obsidian hover preview (`hover-link`) and Mod-click / middle-click new tab, and omits any target file that does not exist (except `Today`).

### 4.3 The Cabinet Stack: Exact Specification

The Root Card reuses the **exact five content cabinets** of `Area Card` and `Project Card`, in the **exact same canonical rank order** (`240wa-plugin-cabinet-model.js`), numbered bottom-up above Properties (`-0`):

| Key | Cabinet | Closed Summary Line | Count for `open_up_to` | Data Source (Zero New Spawns!) | Drawer Body Design (Lazy-Built on Open) | Attention & Explicit Action |
|---|---|---|---|---|---|---|
| **`-5`** | **Areas** | `6 top-level · 18 areas` (or `18 areas · 12 nested`) | `18` (all areas, matching `docs/cabinets.md`) | `areasReportState()` (`bob areas list -f json`) | Nested tree reusing `areasPaintCallout` row chrome (hue dot, bold link, summary, `＋ Add summary` ghost, project count chip, Today hue pill). **Root polish:** top-level areas start with sub-areas **folded** (`▸`), showing 6 crisp color-coded rows (`body`, `cash`, `dev`, `gtd`, `job`, `love`) with rolled-up subtree project/today counts; clicking `▸` unfolds sub-areas in place (session state). | `⚠ N stale` / `⚠ N unplaced` / `⚠ damaged` + `↻ Sync` (`bob areas sync`) |
| **`-4`** | **Projects** | `45 active · 59 closed` | `45` (active open projects, matching `docs/cabinets.md`) | `projectsReportState()` (`bob projects list -f json`) | Active projects **grouped by top-level area** (with area hue dot group headers); nested sub-projects fold under their parent project by default (so 30+ `sase_*` subprojects stay tidy under `▸ sase · +32`), plus a folded `▸ Closed (59)` row and a quiet `↗ Projects` link to `dash_projects.md`. | `⚠ N stale` / `⚠ damaged` + `↻ Sync` (`bob projects sync`) |
| **`-3`** | **Notebooks** | `39 notebooks · 11 owners` | `39` (all notebooks) | `notebookCatalogState()` (`bob notebooks list -f json`) | Notebooks grouped by owner area/project (matching `bob notebooks list`), showing title link, one-line summary, note count, and section count (`12 notes · 5 §`). Owners with ≥5 notebooks (e.g., `dev`) fold cleanly by default. | `⚠ N stale` / `⚠ damaged` + `↻ Sync` (`bob notebooks sync`) |
| **`-2`** | **Albums** | `7 albums · 248 records` | `7` (all albums) | `albumReportState()` (`bob albums list -f json`) | One clean row per album across the vault: emoji + bold link + summary + record count + first nonempty group chip (`🔖 16 to try`, `🤔 9 to decide`, `🎧 9 subscribed`) + latest-record age + quiet owner area chip (`abby`, `body`, `cash`, `dev`, `fun`, `sase_blog`). | `⚠ N stale` / `⚠ damaged` + `↻ Sync` (`bob albums sync`) |
| **`-1`** | **Prose** | `1 prose note` (omitted when 0) | `1` (all prose notes vault-wide) | `navGroupsTree` (all `kind === "prose"` nodes vault-wide) | One row per prose note: link + quiet owner area/project crumb + one-line summary (or `＋ Add summary` ghost opening the child note on `summary`). | `⚠ no summary +N` (when any prose note lacks a summary) |
| **`-0`** | **Properties** | `2 keys` | none (`docs/cabinets.md`) | Shared kit foot (`240o` / `240r`) | `created` stamp, **Vault Health lint chip**, direct-children readout when stray root children exist, and every top-level YAML key in source order. | Local lint (`type:` or `parent:` present on `root.md`) + aggregated vault catalog/graph issue count |

### 4.4 Visual Wireframe (Desktop Live Preview / Reading View)

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│  ╭───╮  ROOT · bob                                                      ▾    │
│  │ 🧭 │  Root                                                                │
│  ╰───╯  Root of the Bob vault tree — areas, projects, knowledge, records,    │
│         and time.                                                            │
│                                                                              │
│  [● Today · Dec 2] [All time] [Dash · 3 today] [Stats] [Bank] [Reading] [Types · 11] │
├──────────────────────────────────────────────────────────────────────────────┤
│  ▾ Areas      · 6 top-level · 18 areas                                  5    │
│  ┌────────────────────────────────────────────────────────────────────────┐  │
│  │   ● body  — Health and self-care: doctors, meds, scans, dental, food.  │  │
│  │ ▸ ● cash  — Money, purchases, and paperwork: accounts, benefits, tax.  │  │
│  │   ● dev   — My software projects (bob, SASE), dev tooling, athena…     │  │
│  │                                                 40 projects · ● 2 today│  │
│  │ ▸ ● gtd   — Running my GTD practice: planning, reviews, Pomodoros…     │  │
│  │                                                              2 projects│  │
│  │   ● job   — My job search: recruiter emails, applications, prep…       │  │
│  │                                                              2 projects│  │
│  │ ▸ ● love  — Family and relationships: Kelly, Abby, dogs, fun, trips.   │  │
│  │                                                  1 project · ● 1 today │  │
│  └────────────────────────────────────────────────────────────────────────┘  │
│  ▸ Projects   · 45 active · 59 closed                                   4    │
│  ▸ Notebooks  · 39 notebooks · 11 owners                                3    │
│  ┆▸ Albums    · 7 albums · 248 records                        [-] open  2┆   │
│  ▸ Prose      · 1 prose note                                            1    │
│                                                                              │
│  ▸ Properties · 2 keys · created Dec 2 · ✓ vault clean                  0    │
└──────────────────────────────────────────────────────────────────────────────┘
```
*(Dashed accent ring on `Albums` illustrates `-` pick preview when `Areas` is open and heading is up; resting state shows quiet hover keycaps `-5`…`-0`.)*

### 4.5 Aggregated Vault Health & Stray-Child Guard (Foot Lint)

Instead of inventing a noisy "Health" cabinet, the Root Card's shared foot lint chip passively aggregates signals already in memory:
1. **Local root invariants (0 ms, `metadataCache` + source):** warns if `root.md` carries an accidental `type:` key, an accidental `parent:` key, or malformed/duplicate YAML.
2. **Stale/damaged vault catalogs (cached reports):** sums `stale + missing + damaged` catalogs and hard findings across `areas`, `projects`, `notebooks`, and `albums`. When clean, the foot stays quiet (no fake green clutter unless desired; or a subtle muted tooltip — matching Bob's existing foot convention where clean lint stays silent!). When nonzero, the amber/red lint chip (`⚠ 2 stale` or `⚠ 1 error`) lists each subsystem in its tooltip and clicking focuses/opens the first affected cabinet (or Property Editor for local frontmatter lint).
3. **Unexpected direct children (local `metadataCache`):** if any non-excluded Markdown file outside `{all_time.md, type.md, legacy_org.md}` has `parent: "[[root]]"` (e.g., a stray `Untitled` note created from a blank tab), a quiet foot notice or tooltip surfaces `N unfiled under root` and clicking invokes `bob-navigation-hotkeys`'s child picker (`Ctrl+=`) so Bryan can inspect and reparent them!

### 4.6 Interaction, Navigation & Config Defaults

- **Keyboard contract (Live Preview Vim normal mode):**
  - `=` → Focus-or-add `summary` in the shared Property Editor (`props_v1`, matching `Notebook Card` — no redundant bespoke modal!).
  - `+` → Opens the generic Property Editor (`props_v1`; `type` and `parent` are locked as `identity`).
  - `-` → Arms the cabinet pick and shows the live `--` ladder preview + walker-footer overlay.
  - `-0` → Toggles Properties; `-1`…`-5` toggle numbered cabinets bottom-up; `--` takes one ladder step.
  - Bare `_` → Vim's first-non-blank motion (never stolen).
- **Navigation (`bob-navigation-hotkeys`):**
  - `Ctrl+-` (`open-parent-note`) on `root.md` shows `"Already at the vault root"` instead of `"No parent link found"`.
  - `Ctrl+=` (`open-child-note`) opens the clean 3-item child picker (`all_time`, `legacy_org`, `type`).
  - **No link-walk rail** at the floor of the card (`root.md` has no parent and no same-type siblings; excluded from `navGroupsTree`).
- **`config.yml` `cabinets:` defaults:**
  - Add `"root"` to `PROPERTY_CARD_CABINET_DEFAULT_TYPES` (`240wn-plugin-cabinet-defaults.js`).
  - Built-in default for every cabinet remains `closed` (honoring `docs/cabinets.md`).
  - **Important quirk caught from Bryan's current `~/.config/bob/config.yml`:** Bryan's `cabinets.all` sets `{ open_up_to: 5 }` on all five content cabinets. On `root.md`, `Areas` (18), `Projects` (45), `Notebooks` (39), and `Albums` (7) are all `> 5` (so they'd start closed), while `Prose` (`1 <= 5`) would pop open alone at the bottom! Recommend Bryan add an explicit block to `~/.config/bob/config.yml`:
    ```yaml
    cabinets:
      root:
        areas: open
        albums: open   # optional: 7 compact rows
        prose: closed
    ```
- **Passive, Cold-Start, & Fail-Open Guarantees:**
  - Frame 0 (0 ms, synchronous): paints title block, Portal Strip (local targets only), and `-0` Properties foot — never zeros missing report counts, never writes the vault, never spawns `bob` from paint.
  - Subscribing to the 4 shared report services (`apiAreasSubscribe`, `apiProjectsSubscribe`, `apiNotebookCatalogSubscribe`, `apiAlbumSubscribe`) triggers their existing background stale-while-revalidate warming; each cabinet and opportunistic Portal badge patches smoothly in place when warm, and retains its last warm snapshot across revalidations (zero flicker).
  - Whole-frontmatter ownership gates on `props_v1` + confirmed source/cache agreement + working editor routing (works on day 1 even before `bob-cli` ships `NoteKind::Root`!). Source mode, embeds, hover popovers, canvas, print, mobile, invalid YAML, or failed mounts restore native title, `# Root`, and native Properties in the same frame.

---

## 5. Proposed Glossary Entry (`Root Card`)

Add a new glossary strand `sase/memory/glossary/root-card.md` (via `/sase_memory_write`, regenerating `AGENTS.md` and `docs/reference/glossary.md`) and add `[[root-card]]` cross-references to `property-card.md`, `cabinet.md`, `root-parent.md`, and `period-note.md`:

```markdown
---
title: Root Card
aliases:
  - root title card
---

The note-top [[property-card]] for the vault's path-canonical apex note, `root.md`.
Bob Ledger Tools paints it in desktop Live Preview and Reading view, replacing native
Properties and the matching `# Root` H1 when `props_v1`, confirmed source/cache
evidence, and editor routing are ready. `root.md` is untyped, parentless, and taskless
(like `bank.md`, identified strictly by vault-root path, never `type: "[[area]]"`).

- **Identity.** A circular double-ringed compass tile (`compass` icon) and a `ROOT`
  kicker naming the vault (never parent crumbs) lead the title (`# Root`, else first
  alias, else `Root`) and its authored `summary:` dek (or a quiet `＋ Add summary`
  ghost) on neutral paper—never borrowing a single area's hue.
- **Portal strip.** One compact row of clickable landmarks for vault hubs that are not
  cabinets: Today, All time, Dash, Stats, Bank, Reading, and Types, with opportunistic
  live counts painted only from already-warmed caches; missing data stays absent, never
  zero.
- **Cabinets.** Five derived, vault-wide content [[cabinet]]s stack above the shared
  `-0` Properties foot in Bob's canonical order: Areas (nested under the top-level
  areas, sub-areas folded by default), Projects (grouped by top-level area), Notebooks,
  Albums, and Prose (omitted when empty). None absorbs or writes a stored callout in
  `root.md`; each reads its shared cached report or tree index and surfaces stale
  vault catalogs with an explicit `↻ Sync` action. The foot carries `created`, an
  aggregated vault-health lint chip, and every top-level YAML key. There is no
  [[link-walk]] rail.
- **Keys.** In Live Preview Vim normal mode, `=` focuses or adds `summary`, `+` opens
  the generic Property Editor (`type` and `parent` stay locked as identity), `-` arms
  the cabinet pick, `-0` toggles Properties, `-1` through `-5` toggle numbered
  cabinets above it, and `--` steps the ladder. Bare `_` stays Vim's first-non-blank
  motion.
- **Passive.** Painting reads local metadata, confirmed source, and cached reports; it
  never writes the vault or spawns `bob`. Source mode, embeds, hover, canvas, print,
  mobile, and uncertain evidence restore native rendering.

Not a [[root-parent]] (`[root:: NOTE]` or a project's `root: true` pill), the
`area.md` area-root sentinel, an [[area-card]], `dash.md`, or the [[stats-dash]]. See
`docs/reference/plugins/root-card.md`.
```

Also record a short accepted decision strand (e.g., `decisions:vault-root-is-path-canonical-never-area`) alongside `decisions:bank-hub-is-path-canonical-never-area` once Bryan approves the plan.

---

## 6. Recommended Implementation Plan & Sequencing

### Ownership Matrix (Across Layers & Version Skew)

| Layer | Owns | Depends On | Ships Via |
|---|---|---|---|
| **`bob-cli`** | `NoteKind::Root` (`props/roles.rs`, `parent` locked as `identity`); `@root` capture refusal (`root_holds_no_tasks`); `periods` (`all_time` parent `[[root]]`, `[[root\|↑ root]]`, `labels`, `problems`, `report`); `note_catalog` classification; docs & glossary | Independent (ship first!) | Daily release train (`decisions:bob-cli-releases-ride-a-daily-train`) |
| **`bob-plugins`** | `root` species (`240f`, `240t`, `styles.css` compass tile); `root.md` exclusions (`249b`, `296h`); `root` cabinet defaults (`240wn`); derived `species === "root"` branches in `241al` & `241tc`; new `249x*` Root Card model/DOM/host/foot fragments; `Ctrl+-` root notice in `bob-navigation-hotkeys`; `root-card.md` docs | `props_v1` only (works immediately even with pre-release `bob`!) | `bob plugins sync` |
| **Vault (`~/bob/`)** | `org.md` → `root.md` + `legacy_org.md`; `all_time.md`, `type.md`, 14 Zorg hubs (`"[[legacy_org]]"`), 2 Templater templates, `bob.md:400`, optional `Untitled 3.md` cleanup; optional `cabinets.root` in `~/.config/bob/config.yml` | Ship **`bob-cli` first** (so `bob periods list -p` expects `[[root]]` on all hosts before `all_time.md` changes!) | One scoped vault migration commit |

### Phased Rollout

1. **Phase 1 — `bob-cli` contract & period root update**
   - Update `src/native/periods/{scaffold,problems,report,labels}.rs`, golden fixture `tests/fixtures/periods/scaffold-all_time.md`, and `tests/cli/periods.rs` from `org` → `root`.
   - Add `NoteKind::Root` (`"root"`) in `src/native/props/roles.rs` (matched on path `root.md` beside `bank.md`, `parent` locked as `Role::Identity`, no `props_contract_v1`, `setting.*` refused with `prop_setting_disabled`) + `golden.rs` and tests.
   - Add `is_root_hub_route` / `ROOT_HOLDS_NO_TASKS_CODE` (`root_holds_no_tasks`) refusal in `src/native/capture_language/`, `src/native/capture/plan.rs`, and `src/native/capture_parse.rs` (mirroring `bank.md`), plus `note_catalog` exclusion from task capture routes.
   - Update `docs/periods.md`, `docs/reference/vault-format.md`, `docs/props.md`, `docs/areas.md`.
   - Let the daily release train ship (or install updated `bob` on all hosts before Phase 3's `all_time.md` edit).
2. **Phase 2 — `bob-plugins` Root Card & Vault-Wide Derived Cabinets**
   - Add `"root"` species (`tile: "compass"`, `icon: "compass"`) to `240f-plugin-property-card-species.js`, circular double-ringed tile CSS to `styles.css`, and path-first `"root"` precedence to `240t-plugin-property-card-note-species.js`.
   - Exclude `"root.md"` from `HOME_CARD_TYPE_NOTES` (`249b`), `noteCardPathExcluded` (`240t`), and `navGroupsTreeExcludedFastNormalized` (`296h`); add `root: "Root"` to `PROPERTY_EDITOR_NOTE_KIND_LABELS` (`298e`); add `"root"` to `PROPERTY_CARD_CABINET_DEFAULT_TYPES` (`240wn`).
   - Add derived `species === "root"` paths in `241al-plugin-cabinet-host-catalogs.js` (`areas` with folded sub-areas default, `projects` grouped by top-level area, `notebooks` grouped by owner, `albums` flat with owner badges) and `241tc-plugin-cabinet-prose.js` (vault-wide prose notes).
   - Add new Root Card fragments (keeping each `<= 1000` lines per `bob-plugins/AGENTS.md`): model (identity, Portal Strip, aggregated vault health, stray-child detector), DOM, host (`createPropertyCardHost` + `props_v1` frontmatter ownership + `=` registered to focus/add `summary`), foot adapter, and exports; wire setup/teardown into `170-plugin-lifecycle*.js` and `src/fragments.json`.
   - Add `"Already at the vault root"` notice for `Ctrl+-` on `root.md` in `bob-navigation-hotkeys`.
   - Write unit tests + real-Obsidian acceptance tests (mirroring `obsidian-note-cards-e2e.cjs`), update `docs/root-card.md`, `docs/cabinets.md`, `docs/bob-ledger-tools.md`, run `npm run build && npm test && npm run docs:check`, and deploy via `bob plugins sync`.
3. **Phase 3 — Vault Migration (`~/bob/`) & Config Polish**
   - Create `~/bob/legacy_org.md` (`parent: "[[root]]"`, preserving `org.zo` shortcut table & provenance); migrate `~/bob/org.md` → `~/bob/root.md` (clean 10-line note).
   - Update `all_time.md` (`parent: "[[root]]"` + `[[root|↑ root]]`), `type.md` (`parent: "[[root]]"`), the 14 Zorg structure hubs (`parent: "[[legacy_org]]"`), `_templates/new_note.md`, `_templates/new_prose.md`, and `bob.md:400` (`[[legacy_org]]`). Remove `Untitled 3.md` if Bryan approves.
   - Add recommended `cabinets.root` block to `~/.config/bob/config.yml`.
   - Verify with `bob periods list -p`, `bob areas check`, `bob projects check`, `bob notebooks check`, `bob albums check`, `bob props show root.md -f json`, and a zero-hit vault scan for dangling `[[org]]` links.
4. **Phase 4 — Memory & Glossary Finalization**
   - Via `/sase_memory_write`, create `sase/memory/glossary/root-card.md`, update cross-references in `property-card.md`, `cabinet.md`, `root-parent.md`, and `period-note.md`, and record `decisions:vault-root-is-path-canonical-never-area`.
   - Update the single transfer-merge test fixture in `bob-mac-capture` only if desired (optional — it's an inert fixture string, not live behavior).

---

## 7. Risks, Mitigations & Acceptance Criteria

| Risk | Mitigation |
|---|---|
| **Version skew on `all_time.md`** (`bob periods list -p` on a host running pre-release `bob` flags `parent: "[[root]]"` as `wrong_parent`) | Land Phase 1 (`bob-cli`) on the daily release train before mutating `all_time.md` in Phase 3; `bob-plugins` Root Card has zero dependency on the new `bob-cli` because it gates on `props_v1` alone. |
| **Cold-start flicker or empty-looking Root Card** if `root.md` is the very first tab opened on launch | Paint title block, Portal Strip, and `-0` Properties at 0 ms; subscribe to the 4 shared services so cabinets patch in place as each warms; keep stale-while-revalidate snapshots during vault edits so cabinets never flash away. |
| **Overwhelming drawer height in `Projects` (45 active) or `Notebooks` (39)** | Group `Projects` by top-level area with nested sub-projects folded (`▸ sase · +32`) and `Closed (59)` folded; group `Notebooks` by owner with large owners folded; fold sub-areas under the 6 top-level areas in `Areas`. |
| **Accidental `type: "[[area]]"` or `parent:` added to `root.md`** | Four independent guards: `NoteKind::Root` locks `type` & `parent` as `identity` in `bob props`; `propertyCardNoteSpecies` matches `root.md` by path before frontmatter; `homeCardPathExcluded` excludes `root.md`; foot lint warns on any local `type:`/`parent:`. |
| **Dangling `[[org]]` references left behind** | Run post-migration ripgrep + `bob query` audit confirming zero active `parent: [[org]]` or `[[org|↑ org]]` links remain (excluding historical `_meta/migration/`, `_conflicts/`, and closed `done/` archives). |

### Acceptance Criteria (Definition of Done)
- `~/bob/root.md` exists, `~/bob/org.md` is retired, `bob periods list -p` reports zero `wrong_parent` errors on `all_time.md`, and every active vault note's parent chain terminates at `root.md`.
- Opening `root.md` in desktop Live Preview and Reading view mounts exactly one **Root Card** in the title slot (compass tile, `ROOT · bob`, `# Root` hidden, `summary` dek, Portal Strip, 5 derived cabinets `-5`…`-1` + `-0` Properties), hides native Properties under `props_v1`, and performs zero vault writes or `bob` spawns on paint.
- `-`, `-0`…`-5`, `--`, `=`, `+`, `_`, `Ctrl+-`, and `Ctrl+=` all work cleanly; Source mode, embeds, hover, canvas, print, mobile, and invalid YAML fail open cleanly to native rendering.
- `@root` task captures refuse with `root_holds_no_tasks`; `bob props show root.md -f json` reports `"note_kind": "root"` with `parent` locked as `identity`.
- `glossary:root-card` is published and cross-linked from `property-card`, `cabinet`, `root-parent`, and `period-note`.

---

## 8. Open Questions for Bryan (Confirm at Plan Time)

1. **`legacy_org.md` quarantine vs. direct reparenting:** Confirm creating `~/bob/legacy_org.md` (`parent: "[[root]]"`) to house the 14 Zorg-era structure hubs (recommended — keeps `root.md` at 3 clean direct children), vs. reparenting all 14 directly to `root.md`.
2. **Cabinet defaults on `root.md`:** Confirm adding `cabinets.root: { areas: open, prose: closed }` (and optionally `albums: open`) to `~/.config/bob/config.yml`, vs. keeping all cabinets closed by default.
3. **Scope of `Projects` / `Notebooks` cabinets on `root.md`:** Confirm including all 5 vault-wide derived cabinets (`Areas`, `Projects`, `Notebooks`, `Albums`, `Prose`) for exact parity with Area/Project Cards, vs. a slimmer 3-cabinet set (`Areas`, `Albums`, `Prose`) that delegates Projects/Notebooks to `dash_projects.md` / `notebooks.base`.
4. **Stray `Untitled 3.md`:** Confirm deleting the 6-line empty `~/bob/Untitled 3.md` during Phase 3 migration.

---

## Sources & Governing Decisions Consulted

- **Governing decisions (`sase memory read`):** `decisions:bank-hub-is-path-canonical-never-area`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`, `decisions:theme-hue-is-config-pin-exempt-area-hash`, `decisions:note-ready-cap-counts-the-lane`, `decisions:prose-notes-are-owned-prose`, `decisions:bob-cli-releases-ride-a-daily-train`.
- **Glossary (`sase memory read`):** `property-card`, `area-card`, `area-note`, `project-card`, `bank-card`, `cabinet`, `notebook-card`, `prose-card`, `ref-card`, `record-card`, `album-card`, `day-and-period-card`, `root-parent`, `stats-strip`, `stats-dash`, `link-walk`, `walker-footer`, `top-level-project`.
- **Prior art:** `research:202611/bank_hub_demotion/bank_hub_demotion.md` (read via `sase artifact read`).
- **Repositories & vault inspected:** `bob-cli` (`src/native/{periods,props,areas,capture,capture_language,note_catalog}/`, `docs/`), `bob-plugins` (`plugins/bob-ledger-tools/src/{240*,241*,248*,249*,296*,298*}`, `plugins/bob-ledger-tools/styles.css`, `plugins/bob-navigation-hotkeys/src/`, `docs/`), `bob-mac-capture`, `~/bob/` (full parent-graph audit + `bob areas/projects/notebooks/albums/prose/periods list`), and `~/.config/bob/config.yml`.
