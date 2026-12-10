---
title: Extend route scopes to leaf, root-parent, project, and area
author: research.8w.grk
date: 2026-12-10
---

# Extend digit route scopes to leaf, root-parent, project, and area — researcher `grk`

> **Research query:** What is the best way to add `@4` / `@5` / `@6` / `@7` capture type filters (leaf projects, root notes, project notes, area notes) on top of bob-cli-we, in parallel with bob-cli-uj as much as possible, with `@xlarge` phase models, new glossary terms for "capture type filter" and "root note", and a design that is intuitive, reliable, and beautiful? Critique the plan, adjust requirements that need it, and recommend a solution.

## Bottom line

**Verdict: BUILD, as a sibling epic to bob-cli-we, not as a we phase and not as work beside bob-cli-uj.** The idea is right. The shipped `@1` / `@2` / `@3` overlay is the correct architecture, and the live vault still hides the notes you actually file tasks into: **45 projects and 17 areas** sit in the same unscoped `@` menu that we already had to carve albums out of. Adding four more **config kinds** on that overlay is the natural next cut.

Two requirements in the request as written should change before anyone plans the epic.

1. **Do not parallelize with bob-cli-uj.** That epic closed on 2026-12-05. The live neighbor is **bob-cli-we**, which is still in progress (phases 4–7). Treat the "parallel with uj" sentence as leftover from the described-choices swarm. The justified neighbor rule is: **plan now, implement after we.4, Mac after we.5, chezmoi after we.7.**
2. **Do not name the `@5` domain "root notes."** [[glossary:root-card]] already calls `root.md` "the vault's one root note." A new glossary term that means "areas plus root projects" would collide with the Root Card, the vault root, and [[glossary:root-parent]]. The `@5` kind is **root-parent notes**: notes that **are** their own root parent.

Keep the four-way split. Live uniqueness says it is not redundant. `@5bob` fires `bob`; `@6bob` is a five-row menu; `@4bob` is the four `bob_*` leaves. `@7job` fires the `job` area; `@5job` is `job` versus `job_2026`; `@4job` fires `job_email_recruiters`. That is the beauty: **horizon** (`@4` / `@5`) and **species** (`@6` / `@7`) on the same `@<digit>` overlay.

Canonical vocabulary stays **route scope**. "Capture type filter" becomes a glossary alias of that term. "Type" already means [[glossary:task-type]].

## The request is a good idea, with the neighbor and the name repaired

bob-cli-we already proved the overlay. Configured `capture.route_scopes` maps digits `1`–`9` onto a closed kind set. A configured `@<digit><query>` in an ordinary local route slot is a picker-only token: parse reports `needs: ["route"]`, unresolved submit refuses with `route_scope_unresolved`, and `capture-complete` answers from that kind's domain. Unique expansion is opt-in (`capture.route_scope_expand: unique`) and uses word-boundary uniqueness, not type-lead prefixes. The Mac is a thin client. That contract is in `plan:202612/capture_digit_route_scopes.md` and in `docs/capture.md` ("Route scopes").

The we research measured why albums needed a digit: `@sa` returned **38 of 109** mixed routes, **35 of them projects**. we shipped `@1` albums (8), `@2` notebooks (38), `@3` prose (2). It left the **45 projects and 17 areas** unscoped. This request is that leftover, plus a GTD cut the original overlay did not attempt: short-horizon leaves versus long-horizon homes.

It is a good idea because:

- The grammar, the parse span, the refusal, the ranking tiers, and the Mac deferral already exist. New kinds are **filter predicates** on the warm `capture-targets` inventory, not a second completion system.
- `@` still says where ([[decisions:capture-sigils-say-where-what-how]]). The digit still only narrows which "where" the menu offers.
- Unconfigured vaults stay byte-identical. Digits live only in config (we requirement A1). Bryan's `4`/`5`/`6`/`7` mapping is a chezmoi default, never a hardcoded table.
- The four domains are small enough that rule-B expansion is worth turning on, and large enough that an unscoped `@sase` (35 project hits) is still the pain this overlay exists to cut.

A different approach I considered and rejected: **only add `project` and `area`**, matching the type-pure trio album / notebook / prose, and leave leaf / root-parent for a later epic. That would be tidier in `RouteScopeKind`. It would also throw away the actual win. `@6bob` cannot fire; `@5bob` can. `@4blog` is a four-row menu of blog children; `@5blog` fires `sase_blog`. Horizon is the reason to type a digit instead of `@`.

A second rejected approach: **fold `@4`–`@7` into bob-cli-we.** we's plan froze the kind set at album / notebook / prose, capped its memory decisions, and still has auto-apply, Mac, and chezmoi phases in flight. Reopening we to grow the enum while we.4 is rewriting `auto_apply.rs` is how you get a merge mess and a decision record that says two different closed sets. Sibling epic.

A third rejected approach: **new sigils** (`@l`, `@r`, a second `@`). Digits `1`–`9` are already reserved in the loader. A new sigil would reopen [[decisions:capture-sigils-say-where-what-how]] for a problem the overlay already solves.

## Live inventory, 2026-12-10

`bob capture-targets -f json` still reports **109** routes: 1 inbox, **17 areas**, **45 projects**, 38 notebooks, 8 records. `bob query` for `type` containing `project` and `root = true` returns **one** note: `sase_blog.md`.

From the capture-targets parent graph plus that `root: true` flag, using the glossary definition of a leaf (a project that is not its own root parent):

| Domain | Count | Who |
| --- | ---: | --- |
| Leaf projects (`@4`) | **38** | Every sub-project except `sase_blog` |
| Root-parent projects | **7** | `abby_connect_four`, `bob`, `dev_plex_hack_patch`, `gkeep_gdocs_inbox_dump`, `job_2026`, `sase`, `sase_blog` |
| Root-parent notes (`@5`) | **24** | 17 areas + those 7 |
| Open projects (`@6`) | **45** | All capture-targets projects (terminal projects already excluded) |
| Area notes (`@7`) | **17** | `abby` through `vacation`, including inbox-shaped areas; **not** `mac_inbox` (kind `inbox`) |

`sase_blog` is the load-bearing edge case. Its parent is `sase` (a project), so a naive "parent is a project ⇒ leaf" rule would put it in `@4`. It sets `root: true`, so [[glossary:leaf-project]] and `is_leaf_project` in `src/native/task_complete/keep_moving.rs` both say it is a **root**, never a leaf. The `@5` domain without that flag is wrong.

`gkeep_gdocs_inbox_dump` parents at `mac_inbox`. The parent walk hits an inbox / area before any project, so it is a root-parent project, not a leaf. Leave it in `@5` / `@6` by definition. Do not special-case inbox-parented projects.

<div id="figure-digit-overlay">

![Rendered digit overlay](capture_type_filters__grk_assets/digit_overlay.png)

_Shipped `@1` / `@2` / `@3` stay as they are. `@4`–`@7` are four more config kinds on the same overlay, never a new sigil._

Rendered size: 402.3 × 1016 px; fit scale: 87.9%. Mermaid CLI 12.0.0.

</div>

## Uniqueness is why all four digits earn their keep

Rule B, the matching rule we already adopted: a query matches a stem when it is a case-insensitive prefix of the stem or of any `_` / `-` segment. Auto-apply fires only when the full pre-truncation domain has exactly one match. Simulated against today's live stems:

| Domain | n | Unique | Never unique | Mean keys | Unique at 1 key |
| --- | ---: | ---: | ---: | ---: | ---: |
| Albums (`@1`, shipped) | 8 | 8 | 0 | 1.25 | 6 |
| Notebooks (`@2`, shipped) | 38 | 35 | 3 (`dog`, `meet`, `vim`) | 2.91 | 3 |
| Leaf projects (`@4`) | 38 | 36 | 2 (`sase_art`, `sase_memory`) | **2.94** | 4 |
| Root-parent notes (`@5`) | 24 | 18 | 6 (`abby`, `dev`, `gtd`, `inbox`, `job`, `sase`) | **2.00** | 7 |
| All projects (`@6`) | 45 | 40 | 5 (`bob`, `sase`, `sase_art`, `sase_blog`, `sase_memory`) | 2.92 | 4 |
| Areas (`@7`) | 17 | 15 | 2 (`gtd`, `inbox`) | **1.40** | **9** |
| Mixed unscoped `@` | 109 | 88 | 21 | 3.74 | 5 |

`@6` is the weakest of the four: it is `@4` plus the seven root-parent projects, and those seven are exactly the stems that make `bob`, `sase`, and `sase_blog` unexpandable. I still keep `@6`. It is the type-pure project filter, the one you type when you remember the species and not the horizon. Dropping it would force every "I know it is a project" capture through `@4` or `@5` and fail when the guess is wrong.

The union in `@5` has a real uniqueness cost versus `@7`. Mixing areas with root projects makes `job` compete with `job_2026`, `dev` with `dev_plex_hack_patch`, `abby` with `abby_connect_four`, `sase` with `sase_blog`. **Keep the union anyway.** `@5` is the long-horizon home: "I want the thing I file life under, whether it is an area or a flagged project." `@7` is the escape hatch for the collisions. Exact-first ranking, already shipped for scoped menus, puts `sase` above `sase_blog` when both match `@5sase`. Auto-apply stays silent; the menu is still two rows, not thirty-five.

Worked queries against the live vault:

| Typed | `@4` leaf | `@5` root-parent | `@6` project | `@7` area |
| --- | --- | --- | --- | --- |
| `bob` | 4-row menu of `bob_*` | **fires `bob`** | 5-row menu | empty |
| `job` | **fires `job_email_recruiters`** | menu `job` / `job_2026` | menu `job_2026` / `job_email_recruiters` | **fires `job`** |
| `dev` | empty | menu `dev` / `dev_plex_hack_patch` | **fires `dev_plex_hack_patch`** | **fires `dev`** |
| `blog` | 4-row menu of blog children | **fires `sase_blog`** | 5-row menu | empty |
| `sase` | 33-row menu | 2-row menu `sase` / `sase_blog` | 35-row menu | empty |
| `git` | **fires `bob_git`** | empty | **fires `bob_git`** | empty |
| `cash` | empty | **fires `cash`** | empty | **fires `cash`** |

That table is the design review. If a digit cannot change what happens for at least one of those queries, it does not belong. All four change the result.

## Adjusted requirements

Changes from the request as written, called out:

| # | Request says | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 | Perform this in parallel with bob-cli-uj | **Parallelize with bob-cli-we, not uj.** uj is closed. Plan the sibling epic now; do not edit `auto_apply.rs`, Mac scoped-menu chrome, or chezmoi `route_scopes` until we.4 / we.5 / we.7 close | uj closed 2026-12-05; we.4–we.7 are in progress and own those files |
| R2 | New glossary term "root note" for areas-or-root-projects | Canonical term **Root-Parent Note**. Optional alias `root note` only if the first sentence says it is not `root.md`. Update [[glossary:root-card]], [[glossary:root-parent]], and [[glossary:leaf-project]] to point at it | Root Card already uses "root note" for `root.md` |
| R3 | New glossary term "capture type filter" as the feature name | Canonical term stays **Route Scope** (we.4 is already authorized to add it). "Capture type filter" is an **alias** of Route Scope, with a sentence that this is not a [[glossary:task-type]] | "Type" is taken; the code, docs, JSON, and we plan already say `route_scope` |
| R4 | `@4` leaf, `@5` root notes, `@6` projects, `@7` areas | Keep the digits as **chezmoi defaults**. Kind slugs in config: `leaf`, `root_parent`, `project`, `area`. **Never `root`** | `@root` already refuses tasks ([[decisions:vault-root-is-path-canonical]]). Digits stay config-only, same as we A1 |
| R5 | `@xlarge` for each phase | Honor `@xlarge` on the **epic and every phase** as requested. The SASE size scale reserves xlarge for work too large to plan alone; this epic is a bounded overlay extension. The extra credits buy review quality, not a larger scope | User was explicit; the size note stops a later agent from "correcting" the models down |
| R6 | (unstated) how leaf is computed | Derive leaf / root-parent from the **warm capture-targets parent graph plus a `root: true` flag**, and **prove the predicate against `is_leaf_project`**. Do not call `HomeResolver` on the keystroke lane | [[decisions:capture-keystrokes-have-latency-budgets]]; snapshot already has `parent`; `root: true` is one frontmatter key |
| R7 | (unstated) accept / overtype | Accept like a notebook: replacement is the route stem, no trailing space, no `#`, no `/`. **Overtype on**, same as notebooks | After a project or area expansion the route token is finished; leftover stem letters would otherwise become `@bobx` |
| R8 | (unstated) inbox | `@7` is `CaptureTargetKind::Area` only. `mac_inbox` stays kind `inbox` and out of `@7`. Inbox-shaped **areas** (`inbox`, `gkeep_inbox`, …) stay in `@7` and `@5` | Matches `type: [[area]]`, not the synthetic inbox row |
| R9 | (unstated) docs | Put the new kinds in `docs/capture.md` "Route scopes". Do not grow `docs/reference/configuration.md` or `json-outputs.md` without a shrink; we.2 already put both over the 6000-word cap | we epic notes #1 and #2 |
| R10 | (unstated) grammar | **No grammar bump** unless parse changes. New kinds are config values and candidate filters. Mac renders `route_scope.label` from JSON | Parse already claims any configured digit `1`–`9` |

Out of scope, explicitly: new sigils; folding into we; reopening uj; fuzzy matching; title matching (we already measured it hurts `sa` / `ne`); putting prose, notebooks, or albums into `@4`–`@7`; `@@` / transfer / `@route:id` positions; bob-plugins (it still never calls `capture-complete`); treating `root.md` as a capture target (`@root` stays a refusal).

## Recommended solution

### Architecture

One overlay, seven kinds. Extend `RouteScopeKind` in `src/native/capture_language/model.rs`:

```text
album | notebook | prose | leaf | root_parent | project | area
```

The loader in `src/native/config/capture.rs` already accepts digits `1`–`9` and warn-and-skips unknown kinds. Teach it the four new slugs. Refusal copy in `route_scope_refusal` grows four arms ("pick a leaf project from the `@4` menu"). `scoped_route_candidates` grows four filters on the **same** `scan_completion_route_inventory(..., with_prose: false)` scan. Do not turn `with_prose` on for these kinds.

Chezmoi, after we.7, adds:

```yaml
capture:
  route_scopes:
    1: album
    2: notebook
    3: prose
    4: leaf
    5: root_parent
    6: project
    7: area
  route_scope_expand: unique
```

Older bob ignores unknown kind values with the existing skip warning. Older Macs that already render `route_scope.label` show "Leaf projects" / "Root parents" / "Projects" / "Areas" without a Swift enum change. Confirm that in we.5's landed code; if we.5 switches on `kind` for the header, the Mac phase adds the four labels.

<div id="figure-leaf-derivation">

![Rendered leaf versus root-parent derivation](capture_type_filters__grk_assets/leaf_derivation.png)

_A note is a root-parent note when it is an area, a `root: true` project, a top-level project, or an orphan. A project is a leaf when its parent walk meets another project first and it does not set `root: true`. `@6` is every open project._

Rendered size: 786.5 × 960 px; fit scale: 83.0%. Mermaid CLI 12.0.0.

</div>

### Inventory plumbing

Add `root: bool` (frontmatter `root: true`) to the warm capture-target row, filled from the snapshot header the scan already reads. Compute:

- **area scope:** `kind == Area`
- **project scope:** `kind == Project`
- **root-parent scope:** `kind == Area` OR (`kind == Project` AND the note is its own root parent)
- **leaf scope:** `kind == Project` AND the note is not its own root parent

"Own root parent" is the glossary walk: `root: true`, or the parent chain hits an area / inbox / `root` before another project, or the parent is missing. Fixture tests must agree with `keep_moving::is_leaf_project` on `sase_blog` (root, not leaf), `sase_art` (leaf, even though it has children), `bob` (root), and `gkeep_gdocs_inbox_dump` (root).

Do not persist a stored `leaf:` field. Leafness stays derived ([[glossary:leaf-project]]).

### Completion contract

Reuse we's ranking (exact → prefix → segment → substring), accelerators, empty-state `route_scope` object, and rule-B auto-apply. The auto-apply branch we.4 is landing is kind-agnostic once the candidate list is filtered; the new epic should **not** fork uniqueness. After we.4 closes, prove `@4git`, `@5bob`, `@5blog`, `@7job`, `@7dev`, and the never-unique cases (`@4sase_art`, `@5sase`, `@6bob`) against the live vault.

Row chrome that makes the four-way split teachable:

- Header from `kind.menu_label()`: `Leaf projects`, `Root parents`, `Projects`, `Areas`.
- `detail` = parent breadcrumb (`sase → sase_art → sase_art_file`), the same slot uj.7 used for choice breadcrumbs. Notebooks already ship `breadcrumb`; project and area rows already ship `parent`.
- Empty `@4` / `@5` / `@6` / `@7` still returns the `route_scope` object with zero rows, never an error.
- Status on project rows stays (WIP / …). A `root: true` project may show the same ROOT hint the Project Card already uses, as display-only detail.

Replacement is the stem. Continuation is none. Overtype is the remaining stem letters on prefix matches, `null` on segment-start matches, matching we's notebook rule.

### Beauty, not decoration

Intuitive means the digit you reach for matches the question you are asking. `@4` is "the short project I am in the middle of." `@5` is "the home this work lives under." `@6` is "I know it is a project." `@7` is "I know it is an area." The headers say those sentences. The accelerators show the shortest unique query, so `sase_art` versus `sase_art_file` is visible as a longer underline instead of a silent misfire.

Reliable means the predicate matches keep-moving, the unresolved token still cannot mint `4sa.md`, `@10` is still an ordinary route, and a new `root: true` project moves from `@4` to `@5` on the next warm scan without a config edit.

Beautiful means the scoped empty state is a tiny legend (kind name, count, one example accelerator), exact matches sort first so `@5sase` opens on `sase`, and the Mac never invents syntax. Bob proves; the panel paints.

### Phasing (sibling epic, `@xlarge` on every phase)

Do **not** reopen we. Create a new epic-tier plan bead. Suggested phases, each `@xlarge` as requested:

1. **inventory-roles** (bob-cli). `root` flag on capture-targets; leaf / root-parent predicates; fixture parity with `is_leaf_project`. No user-visible digit yet. Can start as soon as the plan is approved; it does not need we.4.
2. **scope-kinds** (bob-cli). Extend `RouteScopeKind`, config slugs, `scoped_route_candidates`, refusal copy, tests, `docs/capture.md`. **Waits on we.4** so auto-apply stays one branch. Bench `@4`, `@4git`, `@5bob`, `@6sase`, `@7job` against the unscoped `@` baseline; a scoped response must not be slower than the unscoped scan it filters. Lane: `capture-complete` route keystroke.
3. **mac-labels** (bob-mac-capture). **Waits on we.5.** Confirm label-from-JSON; add icons or badges for the four kinds; empty states; hosted tests; watch the exact-SHA macOS CI run.
4. **chezmoi-and-memory**. **Waits on we.7** for the config file, and on we.4 for the Route Scope glossary strand. Add digits 4–7. Glossary: alias **Capture Type Filter** → Route Scope; add **Root-Parent Note**; patch Root Card, Root Parent, and Leaf Project. Decision record: "Route scopes include derived reporting roles," sibling to we.4's uniqueness record, closed kind set now seven slugs, `root` rejected as a slug.

Memory edits go through `/sase_memory_write` under plan decisions. The we.4 decision currently authorizes only `glossary:capture-alias` plus a Route Scope strand; this epic needs its own memory decisions.

### Coordination with we, in one paragraph

we.1–we.3 are closed (prose refusal, parse span, scoped menus). we.4 (rule-B auto-apply + decision + Route Scope glossary), we.5 (Mac defers and presents), we.6 (Mac applies expansions), and we.7 (chezmoi `{1: album, 2: notebook, 3: prose}`) are in progress. Shared files: `RouteScopeKind`, `parse_route_scopes_config`, `scoped_route_candidates`, `route_scope_refusal`, `docs/capture.md`, Mac `route_scope` decoding, chezmoi `capture.route_scopes`. The new epic may **plan** and may land **inventory-roles** in parallel. It must not race we.4 on `auto_apply.rs`, we.5 on scoped-menu chrome, or we.7 on the chezmoi map. bob-cli-uj is closed; there is nothing to wait on there, and nothing to share.

### Latency

These domains are subsets of the 109-row scan we.3 already benches as noise-even with unscoped `@`. Deriving leafness is a walk of at most a few dozen parent pointers already in memory. Forbidding `HomeResolver` and `with_prose: true` is the whole latency design. Name the `capture-complete` route lane; bench before and after; a >20% regression blocks.

### Risks

- **`sase_*` clustering.** `@4sase` is still 33 rows. The overlay cannot invent uniqueness the vocabulary does not have. Accelerators and parent breadcrumbs are the honest UI. Archiving or renaming is a vault choice, not this epic.
- **`sase_art` / `sase_memory` never unique.** Children share the full stem prefix. Menu with exact-first ranking is the designed fallback, same as `vim` on `@2`.
- **we.4 still in flight.** If we.4's uniqueness branch switches on `RouteScopeKind` exhaustively, phase 2 rebases and adds arms. If it only sees the filtered candidate list, phase 2 is a filter plus labels.
- **Docs budget.** we.2 left `configuration.md` at 6031/6000 and `json-outputs.md` at 6042/6000. This epic documents kinds in `docs/capture.md` and shrinks or omits the reference pages.
- **Vocabulary drift on `@5`.** A new top-level project named `job_something` steals `@5job`. Fails safe to the menu; `@7job` still fires the area.

## Glossary and memory, led from this design

**Route Scope** (canonical; we.4 may already add it). A configured `@<digit>` in an ordinary local capture route slot that narrows the route menu to one note kind. Kinds are `album`, `notebook`, `prose`, `leaf`, `root_parent`, `project`, and `area`. Unconfigured digits are ordinary route text.

**Capture Type Filter** (alias of Route Scope). Same object. The body must say it is **not** a task-type lead (`#fix`). Use this alias in user-facing talk if "route scope" feels internal; keep JSON, config, and span kind as `route_scope`.

**Root-Parent Note** (new). An [[glossary:area-note]], a [[glossary:project-note]] with `root: true`, a [[glossary:top-level-project]], or an orphan project: a note that is its own [[glossary:root-parent]]. Distinct from the vault root `root.md` and from the [[glossary:root-card]]. `@5` offers these. Not `root.md`; `@root` still refuses tasks.

Patches, not new competing terms:

- [[glossary:root-card]]: keep "the vault's one root note, `root.md`." Add that a Root-Parent Note is a different object, and that this card is not in any capture route scope.
- [[glossary:root-parent]]: add that some notes **are** root-parent notes, which is what `@5` filters on, and that the `[root::]` field remains a task-level override of the walk, never a capture kind.
- [[glossary:leaf-project]]: add that `@4` offers leaf projects, derived the same way keep-moving does, never stored.

Do not add a glossary **Root Note** that means `@5`. If Bryan insists on the phrase, it is an alias of Root-Parent Note whose first sentence is "not `root.md`."

## Critique of the plan in general

The product instinct is excellent: the overlay that made albums one or two keys should do the same for the notes that hold tasks, and the leaf / root-parent cut is how Bryan already thinks about time. The four digits, the `@xlarge` models, and the request to lead the design are all compatible with building it well.

The plan as literally written would stumble in three places. It names the wrong neighbor epic (uj, closed). It names the `@5` domain with a word the Root Card already owns. It names the feature with a word task types already own. Repair those, keep the overlay, keep the four-way split, wait on we.4 / we.5 / we.7 for the files they own, and this is a small, high-leverage sibling epic.

I would not take a smaller approach (project + area only) and I would not take a larger one (new sigils, title matching, HomeResolver on the keystroke, folding into we). The recommended solution is the request, with R1–R10 applied.

## Sources

- Live vault, 2026-12-10: `bob capture-targets -f json` (109 routes); `bob query` for `root = true` projects (`sase_blog.md` only); parent-graph classification of the 45 projects.
- Rule-B uniqueness simulation on those stems (this report).
- bob-cli checkout: `src/native/capture_language/model.rs` (`RouteScopeKind`), `src/native/config/capture.rs` (digits `1`–`9`, kinds album / notebook / prose), `src/native/capture_complete/candidates.rs` (`scoped_route_candidates`), `src/native/capture_language/draft.rs` (`route_scope_refusal`), `src/native/task_complete/keep_moving.rs` (`is_leaf_project`), `src/native/capture_targets.rs` (kinds Inbox / Area / Project / Record / Notebook; `parent` already on the row).
- `docs/capture.md` "Route scopes"; grammar 46 notes in `docs/reference/compatibility.md`.
- Beads: [bob-cli-we](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-we/README.md) (in progress, we.1–we.3 closed, we.4–we.7 in progress); [bob-cli-uj](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-uj/README.md) (closed 2026-12-05).
- `plan:202612/capture_digit_route_scopes.md`; `research:202612/capture_digit_route_scopes/capture_digit_route_scopes.md`.
- Decisions (audited reads): `mac-capture-is-a-thin-client`, `capture-sigils-say-where-what-how`, `capture-keystrokes-have-latency-budgets`, `vault-root-is-path-canonical`, `areas-hang-from-the-vault-root`, `notebook-routes-write-notes`, `prose-notes-are-owned-prose`, `capture-expands-unique-type-prefixes`.
- Glossary (audited reads): Capture, Capture Alias, Capture Panel, Leaf Project, Root Card, Root Parent, Top-Level Project, Project Note, Area Note, Project Note Capture, Property Card.
- CLI / docs / artifact memory: `cli_rules.md`, `docs.md`, `sase_artifacts.md`; size guidance `sase/memory/sase_sizes.md`.
- we.2 / we.3 notes on `docs/reference/configuration.md` and `json-outputs.md` word-budget overage.
