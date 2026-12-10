# Task-home route scopes: `@4` leaf · `@5` root · `@6` project · `@7` area

*Researcher: cld · 2026-12-10 · bob-cli `9014326a`, bob-mac-capture `ad102494`, live
vault as of today*

**Verdict: BUILD, with ten requirement adjustments.** The `bob-cli-we` machinery covers
about 80% of this. The new work is four enum arms, one role classifier that already
exists in the codebase, better row detail, and a vocabulary cleanup that matters more
than the code does.

## TL;DR

- **The idea is sound and cheap.** `@1`–`@3` built a closed set of scope kinds behind
  `capture.route_scopes`. Four more kinds slot into the same loader, refusal, domain
  switch, ranking, and `auto_apply` path. Nothing in the grammar changes.
- **The four filters form two partitions of the same 63 task homes.** `@4`|`@5` split
  them by *role* (leaf | root). `@6`|`@7` split them by *type* (project | area). That is
  the mnemonic, and it is why the user's digit assignment should stay.
- **Value is uneven, measured on the live vault.** `@7` averages **1.5 keys** per area.
  Today `@c` substring-matches 33 routes and `@s` matches 58. `@5` averages 2.05 keys.
  `@4` saves almost nothing over `@6` (2.94 vs 3.08 keys for the same 38 leaf projects).
  Its value is curation: it hides the 7 umbrella projects.
- **Biggest risk: vocabulary, not code.** "Root note" already means **three different
  things** in Bob's docs and code. "Capture type filter" collides with Task Type, the `#`
  menu's "type". And `bob-cli-we.4` is about to create a *Route Scope* glossary strand for
  the same concept. Recommendation: one strand for the concept (headline **Route Scope**,
  aka *capture type filter*), and a **Root Note** strand that takes exactly one meaning
  and consolidates Root Parent, Leaf Project, Top-Level Project, and Root Card around it.
- **One real UX gap to fix.** In `@4`/`@6`, almost every accelerator is a *segment* match,
  because 33 of 38 leaves start with `sase_`. Under `bob-cli-we`'s notebook-only,
  prefix-only `overtype`, a fast `@4monitor` therefore becomes `@sase_monitoritor`, and
  `bob capture` silently creates `sase_monitoritor.md` (verified with `--dry-run`).
  Extend overtype to every continuation-less row and to segment matches.
- **Beauty:** scoped home rows should carry their parent trail and summary
  (`sase_memory_webs · dev › sase › sase_memory`). Today the Mac shows the file name
  (`abby.md`) as every area or project row's secondary text.
- **Parallelism:** `bob-cli-uj` is **closed**: it was album subtracks, done 2026-12-05.
  I read the request as `bob-cli-we`, which has phases `we.4`–`we.7` in progress. The
  core bob phase can start **now**. Expansion, glossary, Mac, and config phases each wait
  on exactly the `we` phase whose files or contract they share. Every phase is
  `model: "@xlarge"`.

## 1. What exists today

| Piece                                   | State                                                                                                                                       | Anchor                                                                                                                                   |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- |
| Prose refusal, scope grammar, scoped menus | **Landed**: `32c1ddc3`, `2aec368b`, `983b5134` (`we.1`–`we.3`)                                                                               | `RouteScopeKind` is a closed `Album`/`Notebook`/`Prose` enum (`src/native/capture_language/model.rs:12`)                               |
| Config loader                           | Landed. Unknown kinds warn and skip ("must be album, notebook, or prose")                                                                     | `src/native/config/capture.rs:327`                                                                                                       |
| Unresolved-scope refusal                | Landed, with per-kind wording                                                                                                               | `src/native/capture_language/draft.rs:1776`                                                                                              |
| Scoped domains and rule-B ranking       | Landed, as a per-kind `match`                                                                                                                 | `src/native/capture_complete/candidates.rs:191`; inventory `src/native/capture_targets.rs:332` (prose pass gated by `with_prose`)        |
| `auto_apply`, peel, overtype, accelerators | **In progress** (`we.4`). Overtype covers notebook rows reached by a stem-prefix match only                                                | plan `plan:202612/capture_digit_route_scopes.md`, "Auto-apply proposal"                                                                  |
| Mac deferral, header, expansion         | **In progress** (`we.5`, `we.6`). bob-mac-capture `master` has no `route_scope` code yet                                                      | `Sources/CaptureCore/CompletionRowContent.swift:606` renders route rows                                                                  |
| Bryan's config `1`/`2`/`3`              | In progress (`we.7`)                                                                                                                        | chezmoi `home/dot_config/bob/config.yml`                                                                                                 |
| Route Scope glossary and decision record | **Not written yet.** Owned by `we.4`'s memory decisions                                                                                      | `sase memory read glossary:route-scope` is still unknown                                                                                 |
| Root and leaf roles                     | Already derived, one rule                                                                                                                   | `Home.root_parent` (`src/native/pomodoro_homes/resolve.rs:124`); `is_leaf_project` (`src/native/task_complete/keep_moving.rs:227`); the notebooks scan already resolves host roots from the warm snapshot (`src/native/notebooks/scan.rs:497`) |

The vault task is `^leaf-root-area-prj-nums` in `bob.md`: "Add support for `.4` and
`.5` for leaf/root notes!", with the sub-item "Use `.6` and `.7` for project/area
notes!" The dot forms come free through the existing item-start `.` → `@` alias.

## 2. Live-vault measurements

`bob capture-targets -f json` returns 109 routes: 45 projects, 38 notebooks, 17 areas,
8 albums, and 1 inbox (`mac_inbox`, also an area note). The only `root: true` project is
`sase_blog`. The **7 root projects** are `abby_connect_four`, `bob`,
`dev_plex_hack_patch`, `gkeep_gdocs_inbox_dump`, `job_2026`, `sase`, and `sase_blog`.
The other **38** open projects are leaves.

For each row, I computed the shortest query that matches only that row under rule B
(stem prefix, or a prefix of a `_`/`-` segment) within its scope's domain.

| Menu                                | Rows | Mean keys | 1-key rows | Rows with no accelerator (exact name is a prefix of another) |
| ----------------------------------- | ---: | --------: | ---------: | ----------------------------------------------------------- |
| `@` today (substring, no expansion) |  109 |         — |          — | `@s` matches 58 rows, `@c` 33, `@b` 41                      |
| `@4` Leaf projects                  |   38 |      2.94 |          4 | `sase_art`, `sase_memory`                                   |
| `@5` Root notes                     |   25 |      2.05 |          6 | `abby`, `dev`, `gtd`, `inbox`, `job`, `sase`                |
| `@6` Projects                       |   45 |      2.92 |          4 | `bob`, `sase`, `sase_art`, `sase_blog`, `sase_memory`       |
| `@7` Areas (inboxes included)       |   18 |      1.50 |          8 | `gtd`, `inbox`                                              |

What the numbers say:

1. **`@7` is the headline win.** `@7c` → `@cash`, `@7l` → `@love`, `@7k` → `@kelly`, and
   `@7gm` → `@gmail_inbox`.
2. **`@4` and `@6` cost almost the same keystrokes.** The same 38 leaves average 2.94
   keys in `@4` and 3.08 in `@6`. `@4` earns its digit by *showing less*, not by being
   faster. It hides `bob`, `sase`, `sase_blog`, `job_2026`, and the other umbrellas you
   rarely file a concrete task into.
3. **`@5` pays for mixing roles.** Three areas share a prefix with their own top-level
   project: `abby`/`abby_connect_four`, `dev`/`dev_plex_hack_patch`, and `job`/`job_2026`.
   Those three areas never auto-expand in `@5`; the menu ranks the exact row first and
   Tab accepts it. The accelerator underline shows this, and `@7` reaches them in one or
   two keys.
4. **Most `@4`/`@6` accelerators are segment matches** (`mon` → `sase_monitor`,
   `w` → `sase_memory_webs`, `de` → `bob_better_type_descs`). This drives adjustment R6.
5. **Digit-led segments cannot be accelerators.** By `we`'s own lexing rule, `@52` is
   never a scope, so `job_2026`'s naive accelerator `2` is unreachable. Its real
   accelerator is `job_` in `@5`. Accelerator computation must skip digit-led queries
   (R10).

My script approximates bob's rule. The phases must re-measure these numbers with bob's
own `accelerator` output.

## 3. Critique: is this a good idea?

**Yes.** It reuses a shipped, bench-gated machine. It is config-gated, so it changes
nothing for anyone who does not opt in. It answers the real pain: `@s` drowns in 58 rows.
And it matches how Bryan already thinks: short-lived work goes in a leaf; long-lived work
goes in an area or root project.

```mermaid
---
title: "Which @4–@7 menus list a destination?"
accTitle: "Route scope membership rule"
accDescr: "An area note joins the Root notes and Areas menus. A project that is its own root parent joins Root notes and Projects. Any other project is a leaf project and joins Leaf projects and Projects."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  T["`**Open task home**<br/>capture-targets area or project row`"]
  Q1{{"`**Area note?**`"}}
  Q2{{"`**Own root parent?**`"}}
  A["`**Area note** · 18 live<br/>@5 Root notes · @7 Areas`"]
  R["`**Root project** · 7 live<br/>@5 Root notes · @6 Projects`"]
  L["`**Leaf project** · 38 live<br/>@4 Leaf projects · @6 Projects`"]
  T --> Q1
  Q1 -->|"Yes, inboxes included"| A
  Q1 -->|"No, a project"| Q2
  Q2 -->|"Yes: top-level,<br/>root: true, or orphan"| R
  Q2 -->|"No: rolls up<br/>to another project"| L
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class T focus
  class Q1,Q2 decision
  class A,R,L outcome
```

*Every open task home lands in exactly two menus: one by role (`@4` or `@5`) and one by
type (`@6` or `@7`).*

**What I would push back on**

- **`@4` is the weakest filter.** It is still worth a digit: it costs one enum arm, and
  its value grows as Bryan adds root projects. But don't sell it as a speed feature.
- **Role filters drift.** Re-parenting a project or toggling `root: true` moves it
  between `@4` and `@5` with no edit to the note itself. That is correct, because it
  mirrors Stats. Expansion fails safe: a changed role just shows the menu, and the
  accelerator underline teaches the new key.
- **The names are the real hazard** (R2, R3). Fix them in the same epic, or the
  `docs/capture.md` "Route scopes" section will say "prose is root notes" (meaning
  vault-root *files*) two paragraphs above "`@5` lists root notes" (meaning *root
  parents*).

**Alternatives I rejected**

| Alternative                                                  | Why not                                                                                                                                                                          |
| ------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `@5` = root *projects* only (7 rows, 1.33 keys)              | Faster, and it would make `@4` + `@5` = `@6`. But it breaks "Root Note = whatever a root parent can name", and it loses the "any long-lived home" menu Bryan asked for. `@7` already covers areas. |
| Exclude inboxes from `@5`/`@7` (saves ≈0.2 keys per row)     | A filter called "Areas" that hides five area notes is a lie, and refiling into `gmail_inbox` is a real move. Keep the domain honest.                                           |
| Letter scopes (`@a`, `@p`) or a new sigil                    | These collide with route stems and violate `decisions:capture-sigils-say-where-what-how`.                                                                                       |
| Drill-down (pick a root, then a continuation menu of its leaves) | Needs new route grammar (`@sase/` is already album syntax) and a second picker step. Rule-B segment matching already reaches most leaves in 2–3 keys.                       |
| Hardwire 4–7 in bob                                          | Breaks `bob-cli-we`'s adopted A1 ("digits live only in config").                                                                                                                 |
| Frecency ranking instead of filters                          | Complementary, not a substitute. Worth a follow-up for unscoped `@`.                                                                                                             |

## 4. Requirement adjustments (called out)

| #       | Your requirement                                | Adjustment                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Why                                                                                                                                                                                                                                        |
| ------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **R1**  | "In parallel with `bob-cli-uj`"                 | Plan the parallelism against **`bob-cli-we`**. If you meant a different live epic, only the external dependency edges change.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              | `bob-cli-uj` (album subtracks) closed on 2026-12-05. `bob-cli-we` is the epic this builds on, and it has four phases in flight.                                                                                                             |
| **R2**  | New glossary term "capture type filter"         | **No second strand.** Make *capture type filter* an alias on the **Route Scope** strand that `we.4` creates, and widen that strand to seven kinds. The headline is a plan decision; my default is `route_scope`.                                                                                                                                                                                                                                                                                                                                                                                                                                                           | One concept, one strand. Config, JSON, error codes, and docs already say `route_scope` (`capture.route_scopes`, `route_scope` span, `route_scope_unresolved`, the "Route scopes" docs section). In capture, "type" means Task Type (`#FIX`; `decisions:capture-expands-unique-type-prefixes`). And `@4`/`@5` are roles, not note types. |
| **R3**  | New glossary term "root note"                   | Keep the name, but give it **one meaning**: an area at any depth, or a project that is its own root parent. Retire the other two meanings in user-facing text: "vault-root file" for a file in the vault's root folder, and "the vault root" for `root.md`. Make Root Parent, Leaf Project, Top-Level Project, and Root Card cite it.                                                                                                                                                                                                                                                                                                                                 | "Root note" means a vault-root-directory file in `docs/capture.md` (6×), `docs/ref.md`, `docs/records.md`, `docs/highlights-ref-sync.md`, CLI help (`capture-task-id --route`), and the `ref_residence` warning "is not a root note". It means `root.md` in `glossary:root-card` and the `areas` graph error. It means a root parent in `docs/pomodoro-homes.md`, `docs/plan.md`, and `glossary:event-task`/`task-split`. `decisions:vault-root-is-path-canonical` already lists "root is overloaded" as a cost. |
| **R4**  | (implied) config names                          | Kinds `leaf`, `root`, `project`, and `area`. Menu labels "Leaf projects", "Root notes", "Projects", and "Areas".                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | These parallel `album`/`notebook`/`prose`: one short noun per kind, matching glossary heads.                                                                                                                                              |
| **R5**  | "area notes"                                    | **Inboxes count** as area notes in `@7`, and as root notes in `@5`. That includes `mac_inbox`, which `capture-targets` reports with kind `inbox`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | `glossary:area-note`: "the inboxes … are area notes".                                                                                                                                                                                       |
| **R6**  | (inherited) notebook-only, prefix-only overtype | Every scoped row **without a continuation** gets `overtype`: notebook, leaf, root, project, and area rows. It holds the stem's characters after the query, for **stem-prefix and segment matches** alike. Album and prose rows stay `null`.                                                                                                                                                                                                                                                                                                                                                                                                                                | Without it, `@4monitor` typed fast yields `@sase_monitoritor`, which captures into a brand-new `sase_monitoritor.md` (verified). This widens `we.4`'s rule, so it needs a new decision record that supersedes that rule in part.                |
| **R7**  | "beautiful"                                     | Scoped home rows carry `breadcrumb` (ancestor stems, then the row; never `root.md`) and `summary` (frontmatter `summary:`). The Mac renders them in place of the `abby.md` file-name line. Unscoped `@` stays byte-identical.                                                                                                                                                                                                                                                                                                                                                                                                                                              | 33 of the 38 `@4` rows are `sase_*` stems. The trail shows which root each one rolls up to. Both fields already exist on `RouteCandidate`; they are just notebook-only today.                                                                      |
| **R8**  | (implied) grammar                               | **No grammar bump.** The lexing rule is unchanged; only new `kind` values are added. `mac-home-rows` must prove the Mac never switches on scope kind beyond decoding it.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | The `we.2` bump touched about 40 test files. A bump here would buy nothing.                                                                                                                                                                |
| **R9**  | (implied) enablement                            | Turn on digits 4–7 only after the train has shipped the new kinds to **every host**. Check with a host-currency probe, as the areas re-root did.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | An older bob reads `4: leaf` as "must be album, notebook, or prose; skipping". `capture-parse` reports that on every keystroke (`src/native/capture_parse.rs:185`).                                                                       |
| **R10** | (implied) accelerators                          | Never offer a digit-led accelerator.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     | `@<d><digit>` is never a scope (`bob-cli-we` A5). Any row with a numeric segment, such as `job_2026`, would advertise a key that cannot fire.                                                                                              |

## 5. Recommended design (the contract)

### Config

```yaml
capture:
  route_scopes:
    1: album
    2: notebook
    3: prose
    4: leaf     # leaf projects: short-lived work
    5: root     # root notes: areas and root projects, long-lived homes
    6: project  # every open project note
    7: area     # every area note, inboxes included
  route_scope_expand: unique
```

The mnemonic for the config comment: **4|5 split by role, 6|7 split by type.**

### Kinds, labels, and refusal text

| Kind      | Label         | Refusal (`route_scope_unresolved`)                                  |
| --------- | ------------- | ------------------------------------------------------------------- |
| `leaf`    | Leaf projects | "`@4sa` is a leaf-project scope: pick a leaf project from the `@4` menu" |
| `root`    | Root notes    | "`@5sa` is a root-note scope: pick a root note from the `@5` menu"  |
| `project` | Projects      | "`@6sa` is a project scope: pick a project from the `@6` menu"      |
| `area`    | Areas         | "`@7sa` is an area scope: pick an area from the `@7` menu"          |

### Domains

All four domains come from the same warm `scan_completion_route_inventory` rows, so
terminal projects stay excluded, as they are today.

| Kind      | Rows                                                                                           |
| --------- | ---------------------------------------------------------------------------------------------- |
| `area`    | rows of kind `area` or `inbox`                                                                 |
| `project` | rows of kind `project`                                                                         |
| `root`    | `area` and `inbox` rows, plus `project` rows whose resolved root parent is themselves          |
| `leaf`    | `project` rows whose resolved root parent is another note                                      |

- **Role classifier.** Run `HomeResolver::resolve_note(path).root_parent == path` over an
  `IndexedHomeSource` built from the **same snapshot**, exactly as the notebooks scan
  does for hosts. That keeps the rule identical to Stats (`root: true`, top-level,
  orphan, and nearest-root grouping) with **no new reads**. Gate it with a
  `with_roles` flag, as prose uses `with_prose`, so `@`, `@1`–`@3`, `@6`, and `@7` pay
  nothing.
- **Parity test.** Over a fixture tree, assert that the classifier agrees with
  `is_leaf_project` and with Stats `root_parent`. The fixture needs: an area under an
  area, a top-level project, a `root: true` sub-project, a leaf under it, an orphan
  project, a broken parent link, a terminal project, and an inbox area.

### Matching, replacement, and expansion

- **Matching:** rule B and its ranking tiers are unchanged. So are uniqueness over the
  full domain, the exact-but-prefix block, and "never on a bare digit".
- **Replacement:** the bare route `stem`, with **no continuation**, like notebooks.
  `:`/`^`/`#`/`+` keep working after it, because it is an ordinary route.
- **Overtype (R6):** the stem's characters after the query, for prefix and segment
  matches alike. Examples: `@7c` → `@cash` with overtype `ash`; `@4mon` →
  `@sase_monitor` with overtype `itor`. The Mac absorbs each typed character that equals
  the next overtype character, case-insensitively; any other key ends absorption. That
  covers `_`, `-`, and digits too.
- **Accelerators:** the `we.4` gates, plus R10.

### Row detail (R7)

```text
Leaf projects                                     @4m      [accelerator]
  sase_memory_webs      dev › sase › sase_memory           [w]
  sase_monitor          dev › sase                         [mon]
  sase_more_agent_clis  dev › sase                         [cl]
Areas                                             @7
  love    Family and relationships: life with Kelly and Abby, our dogs…   [l]
  kelly   love                                                            [k]
```

- `breadcrumb`: ancestor stems from the top-level area down, then the row itself (the
  same shape as notebook breadcrumbs). It is empty for a top-level area.
- `summary`: from the snapshot's `summary_raw`. Today 18 of the 63 homes have one.
- The Mac shows crumbs as secondary text and the summary as dimmed detail. It drops the
  `*.md` label whenever `breadcrumb` is present.

### Worked acceptance examples (live vault, config above)

- `@7` → "Areas", 18 rows, no fire.
- `@7c` → `@cash`, and typing on through `ash` is absorbed.
- `@7g` → menu (`gkeep_inbox`, `gmail_inbox`, `gtd`, `gtd_daily`); `@7gm` → `@gmail_inbox`.
- `@5bl` → `@sase_blog` (segment match), and typing on through `og` is absorbed.
- `@5abby` → menu, exact `abby` first, no fire. `@5co` → `@abby_connect_four`.
- `@4mon` → `@sase_monitor`; `@4w` → `@sase_memory_webs`; `@4mem` → menu.
- `@6em` → `@job_email_recruiters`. `job_2026` advertises no digit-led accelerator.
- `.7c` (empty item) and `Pay rent .7c` → `@cash` through the dot alias.
- An unexpanded `@4sa test` + Return → refused, zero writes, no `4sa.md`.
- With 4–7 unconfigured, everything above behaves exactly as today. `@1`–`@3` and `#f`
  stay byte-identical, apart from notebook segment-match overtype under R6.

### Latency

The lane is `capture-complete` route keystroke (≤ 50 ms Mac p95) and picker first open
(≤ 100 ms). Bench `@`, `@4`, `@4m`, `@5`, `@6`, and `@7c`, before and after
(`decisions:capture-keystrokes-have-latency-budgets`). The role pass walks at most 63
homes through parent chains of depth 4 or less, using facts already in memory.

### Glossary drafts (for the memory phase, via `/sase_memory_write`)

**Root Note** *(aka root)*: an [[area-note]] at any depth, or a [[project-note]] that is
its own [[root-parent]]. That means a [[top-level-project]], a project marked
`root: true`, or a project with nothing above it. Root notes are the long-lived homes
Bob reports by. Every other open project is a [[leaf-project]], so area and project
notes split exactly into root notes and leaf projects. Bob derives the role from the
current note tree with the resolver Stats uses, so re-parenting a project or toggling
`root: true` changes it at once; only that flag is stored. A task's root parent is the
first root note on its note chain, starting with the note that holds it. A `root`-kind
[[route-scope]] (`@5` in Bryan's config) lists every open root note, inboxes included.
**Not:**
- `root.md`, the vault root that every `parent:` chain ends at ([[root-card]]). It is
  untyped, refuses tasks, and is never a route.
- A *vault-root file*, which is any note in the vault's root folder.
- A task's `[root:: NOTE]` field, which only says where a walk starts.
- The ROOT pill, which marks only `root: true`.

**Route Scope** *(aka capture type filter, digit scope)*: a configured digit typed right
after a capture route `@`, or after `.` through the item-start [[capture-alias]]. It
narrows the route menu to one kind of destination. `capture.route_scopes` maps each
digit 1–9 to one of seven kinds:
- `album`, `notebook`, and `prose`: note types;
- `leaf` and `root`: reporting roles ([[leaf-project]], [[root-note]]);
- `project` and `area`: task-home types.

Bryan's config uses 1–7 in that order, so `@4`|`@5` split task homes by role and
`@6`|`@7` split them by type. An unconfigured digit, a digit followed by a digit
(`@10`, `@2024`), `@@`, and `@route:id` keep their ordinary meanings. With
`capture.route_scope_expand: unique`, a query that matches exactly one row of the whole
scope at a word boundary expands at once (`@7c` → `@cash`). Each row underlines its
shortest such query. An unresolved scope never captures (`route_scope_unresolved`). Not
a [[task-type]] filter: the `#` menu and type expansion are separate.

**Consolidation edits**

- **Root Parent:** replace the rule sentence ("An area at any depth, … or the outermost
  project when none is marked") with "It is the first [[root-note]] on that walk,
  starting with the task's own note."
- **Leaf Project:** open with "A [[project-note]] that is not a [[root-note]]". Also drop
  the strand's duplicated `# Leaf Project` heading, which is visible in today's
  `sase memory read` output.
- **Top-Level Project:** add "Every top-level project is a [[root-note]]."
- **Root Card:** change "the vault's one root note, `root.md`" to "the vault root,
  `root.md`", and add [[root-note]] to its "Not" list.
- **Event Task, Task Split:** link their existing "root note" uses to [[root-note]].
  Their meaning already matches.

### Decision record (new; `decisions` entries are immutable)

`decisions:route-scopes-cover-task-homes`.

- **Applies to:** bob-cli completion and refusal, Bob Mac Capture's scoped menus, and
  the chezmoi config.
- **Claim:** the four kinds, their domains, and inbox membership. Roles come from
  `HomeResolver`. The continuation-less overtype rule (R6), the row detail (R7), and no
  grammar bump.
- **Why:** the measurements in §2 and the rejected alternatives in §3.
- **Cost:** role drift, and the `@5` area-versus-project prefix clashes.
- **Reopens when:** Stats changes what a root parent is, or Bryan wants frecency ranking
  in scoped menus.
- **Supersedes in part:** `we.4`'s route-scope record (its notebook-only, prefix-only
  overtype clause), with a `[[...]]` back-link.

## 6. Epic shape and parallelism

```mermaid
---
title: "What can start now, and what waits on bob-cli-we?"
accTitle: "Cross-epic phase graph"
accDescr: "home-scopes starts now in parallel with the in-progress bob-cli-we phases. home-expand waits on we.4. root-glossary waits on home-scopes and we.4. mac-home-rows waits on we.5, we.6, and home-expand. home-config lands last, after we.7."
config:
  layout: dagre
  flowchart:
    rankSpacing: 22
    nodeSpacing: 10
    wrappingWidth: 260
---
flowchart LR
  subgraph WE["bob-cli-we · in progress"]
    direction TB
    W4["`**we.4 scope-expand**<br/>bob auto_apply`"]
    W5["`**we.5 Mac menus**`"]
    W6["`**we.6 Mac expand**`"]
    W7["`**we.7 config 1–3**`"]
  end
  P1["`**home-scopes**<br/>bob · starts now`"]
  P2["`**home-expand**<br/>bob · overtype`"]
  P3["`**root-glossary**<br/>memory`"]
  P4["`**mac-home-rows**<br/>Mac · crumbs`"]
  P5["`**home-config**<br/>digits 4–7 on`"]
  P1 ==> P2
  W4 --> P2
  P1 --> P3
  W4 --> P3
  P2 --> P4
  W5 --> P4
  W6 --> P4
  P4 --> P5
  W7 --> P5
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class W4,W5,W6,W7 muted
  class P2,P3,P4,P5 outcome
  class P1 focus
  style WE fill:none,stroke:#6B7280
```

*Arrows mean "must land before"; a phase waits for **all** of its incoming arrows. Only
`home-scopes` can start today. Each later phase waits on exactly the `bob-cli-we` phase
whose files or contract it shares.*

| Phase           | Repo                                 | Size   | Depends on                                     | Scope                                                                                                                                                                                                                                                                                                                                                                                                                  |
| --------------- | ------------------------------------ | ------ | ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `home-scopes`   | bob-cli `feat(capture)`              | medium | none (`we.2` and `we.3` landed)                | `RouteScopeKind` arms, loader, labels, and refusal wording. Role classifier with a `with_roles` gate, the four domains, bare-stem replacement, and `breadcrumb`/`summary` on scoped home rows. Parity and fixture tests, bench, and the "Route scopes" docs. Mind the 6000-word caps: `configuration.md` and `json-outputs.md` are already near them (`bob-cli-we` notes #1–#2). Touches `candidates.rs` beside `we.4`; rebase, don't wait. |
| `home-expand`   | bob-cli `feat(capture)`              | small  | `home-scopes`, **`bob-cli-we.4`**              | Overtype for continuation-less rows and segment matches (R6), digit-led accelerator exclusion (R10), and every worked example. Prove `@1`–`@3` byte-identical except notebook segment overtype. Writes `decisions:route-scopes-cover-task-homes` and marks `we.4`'s record superseded in part.                                                                                                                           |
| `root-glossary` | memory + bob-cli `docs`              | small  | `home-scopes`, **`bob-cli-we.4`**              | Root Note, the Route Scope alias and kinds, and the consolidation edits. Sweep the "vault-root file" and "vault root" wording in user-facing docs, plus three user-visible strings: `ref_residence` "not a root note", `capture-task-id` help, and the `areas` graph error.                                                                                                                                                       |
| `mac-home-rows` | bob-mac-capture                      | medium | `home-expand`, **`bob-cli-we.5`**, **`bob-cli-we.6`** | Render crumbs and summary for `area`/`project`/`inbox` rows and drop the `*.md` label. Prove that new `route_scope.kind` values decode, and that headers and empty states come from bob's label. Absorb non-letter overtype. Real-bob fixture tests. Gate: exact-SHA macOS CI via `/sase_monitor` or `scripts/dev/macos-ci-check`.                                                                                   |
| `home-config`   | chezmoi                              | small  | `mac-home-rows`, **`bob-cli-we.7`**, host-currency probe | Add `4: leaf … 7: area` to the config comment block that `we.7` writes. Smoke-test `@7c` and `@4sa test` on each host.                                                                                                                                                                                                                                                                                       |

Every phase sets `model: "@xlarge"`. The plan validator allows an explicit phase `model`
only when the user requested one, and you did. Set the top-level `model` (land agent)
the same way. Cross-epic edges go in as bead dependencies on the `bob-cli-we.N` phase
beads.

**Plan decisions (at most 5, memory last)**

1. `segment_overtype`: rows without a continuation absorb the rest of the stem after
   segment matches too. Default **yes**; the `@sase_monitoritor` hazard.
2. `home_row_detail`: scoped home rows carry crumbs and summary, and the Mac renders
   them. Default **yes**. With **no**, `mac-home-rows` shrinks to decode and overtype
   checks.
3. `glossary_headline`: `route_scope` (aka capture type filter) or `capture_type_filter`
   (aka route scope). Default **`route_scope`**.
4. `memory_root_glossary` 🧠: `glossary` web, `glossary:root-parent`,
   `glossary:leaf-project`, `glossary:top-level-project`, `glossary:root-card`,
   `glossary:route-scope`, `glossary:event-task`, and `glossary:task-split`. Use the
   `requested:` quote from this prompt.
5. `memory_home_scope_decision` 🧠: the new decision record, plus the superseded-in-part
   marker on `we.4`'s record.

## 7. Risks

- **`we.4`/`we.6` drift.** If they ship overtype as a literal `kind == notebook` check,
  `home-expand` and `mac-home-rows` must generalize it. Before planning, leave a
  coordination note on `bob-cli-we.4` and `bob-cli-we.6` asking for a predicate keyed on
  "row has no continuation".
- **Shadowing.** With `4`–`7` configured, a route literally named `4x`…`7x` becomes
  unreachable from the panel. None exists today; `--route` is the escape.
- **Docs-sweep churn.** Up to 19 doc lines (the `pomodoro-homes` and `plan` uses already mean root parent and need only links) and 3 strings. Two tests assert
  "not a root note"; update them in the same commit.
- **Mac acceptance needs a Mac session.** Athena floors never qualify. If no phase can
  run one, record a `PROPOSED FOLLOW-UP:` instead of claiming the budget.

## 8. Recommended solution

Build `@4` leaf, `@5` root, `@6` project, and `@7` area as **four new kinds in
`bob-cli-we`'s route-scope machine**, with no new grammar and no Mac-side matching:

1. **Kinds and domains.** Kinds `leaf`/`root`/`project`/`area`, configured in Bryan's
   config, never hardwired. Domains come from the warm completion scan, and roles come
   from the same `HomeResolver` Stats uses. Inboxes count as areas.
2. **Insert and absorb.** Rows insert the bare route. Every continuation-less row
   absorbs the rest of its stem after a prefix **or segment** match, so fast typing
   never creates a misspelled note.
3. **Show where a row lives.** Scoped home rows show their parent trail and summary.
   That makes `@4`'s 33 `sase_*` rows readable at a glance.
4. **Fix the words in the same epic.** One Route Scope strand, with *capture type
   filter* as an alias. One Root Note strand that means root parent and nothing else.
   Root Parent, Leaf Project, Top-Level Project, and Root Card point at it. User-facing
   docs stop calling vault-root files and `root.md` "root notes".
5. **Run it as a five-phase `@xlarge` epic beside `bob-cli-we`.** `home-scopes` starts
   today. Each later phase waits only on the `we` phase it shares code or contract with.
   Bryan's config turns digits 4–7 on last, once every host runs the new bob.

---

**Evidence:** `bob-cli-we` bead and `plan:202612/capture_digit_route_scopes.md`;
`bob-cli-uj` bead (closed 2026-12-05); bob-cli commits `32c1ddc3`, `2aec368b`,
`983b5134`; the code anchors in §1; bob-mac-capture
`Sources/CaptureCore/CompletionRowContent.swift:606-655`; live `bob capture-targets -f
json` and `bob capture --dry-run '@sase_monitoritor test idea'` (→ `would capture
sase_monitoritor.md`); vault task `^leaf-root-area-prj-nums`; decisions
`vault-root-is-path-canonical`, `areas-hang-from-the-vault-root`,
`capture-expands-unique-type-prefixes`, `capture-type-expansion-types-the-lead`,
`capture-keystrokes-have-latency-budgets`, `mac-capture-is-a-thin-client`, and
`capture-sigils-say-where-what-how`; glossary `root-parent`, `leaf-project`,
`top-level-project`, `root-card`, `area-note`, `project-note`, and `capture-alias`. Both
figures were rendered with mermaid-cli 12.0.0 under the PDF config (fit 92.0% and
82.4%).
