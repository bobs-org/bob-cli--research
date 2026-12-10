# Capture filters @4–@7: one route picker, two useful ways to narrow it

Independent research by **cdx**, 2026-12-10. Source inspection completed at approximately 13:21 UTC. This report does not consult the other reports or researchers in this swarm.

**Recommendation: build this as a small extension of digit route scopes.** Keep the requested mapping: `@4` Leaf projects, `@5` Root notes, `@6` Project notes, and `@7` Area notes. Define the first pair by Bob's existing reporting roles and the second pair by note type. Reuse the existing route grammar, matching, refusal, expansion, and Mac interaction machinery. The substantive work is a reliable shared classification of candidate notes, clear terminology, and careful enablement across hosts—not four new capture modes.

The proposal is worthwhile, with two qualifications. “Leaf” does not mean “has no children” in Bob, and neither leaf nor root reliably measures project duration. Also, the requested parallelism premise has changed: **`bob-cli-uj` is closed; the unfinished foundation is `bob-cli-we`.** The new epic should overlap with independent work in `we`, while waiting for its specific expansion and Mac phases before modifying those surfaces.

**1. What exists, and what is still promised**

I inspected bob-cli at `9014326a7f5d3020506a6173b1db643613f82d1e`, the opened bob-mac-capture checkout at `ad10249420ecc865bfa90cf5efa87c6c586e71cf`, the audited bead records, the approved `plan:202612/capture_digit_route_scopes.md`, relevant glossary strands, and governing decisions. These are observations of those snapshots, not claims about whatever lands next.

| Evidence | Observed state | Consequence |
| --- | --- | --- |
| `bob-cli-we` | In progress. Phases `.1` prose refusal, `.2` grammar/config, and `.3` scoped candidates are closed. `.4` expansion, `.5` Mac menus, `.6` Mac expansion, and `.7` config enablement are in progress. | Do not assume all of the approved behavior has shipped. |
| `bob-cli-uj` | Album-subtracks epic; closed as done on 2026-12-05 at 21:51:40 UTC, all twelve phases closed. | No remaining dependency on `uj` is justified by the named request. Preserve its record-choice breadcrumb behavior as regression coverage. |
| `RouteScopeKind` | Only `Album`, `Notebook`, `Prose`; config loader accepts only those spellings. | Add four domain values to the existing mechanism. |
| Scoped completion | Uses the existing completion inventory and returns `route_scope: {key, kind, label}` in `context: "route"`. | Keep this contract rather than introduce a second filter protocol. |
| Mac snapshot | No `route_scope` implementation found; `cachedRouteCompletion` currently defers for global routes and record-route continuations. | The new Mac work needs the landed `we.5`/`.6` baseline, not an independent implementation of their work. |
| Root resolution | `HomeResolver::resolve_note` already computes roots from note metadata and resolved parent links. | Use this authority for structural filters. |

The predecessor plan recorded 109 mixed routes, including 45 projects and 17 areas. Those are historical measurements from that plan, not a fresh census here. They suggest a real narrowing opportunity, but do not establish the new filters' actual keystroke savings. Measure those against the live vault during acceptance.

Primary evidence: [we bead](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-we/README.md), [uj bead](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-uj/README.md), and the audited plan reference above; implementation sources are linked below.

**2. Is this a good idea?**

Yes. The user often knows either the organizational role of the destination (“this belongs to a focused subproject”) or its note type (“this belongs to an area”). These are useful, overlapping entry points into the same destinations. A filter need not form a disjoint category with every other filter: email's “Unread” and “Inbox” overlap for the same reason.

The main cost is remembering four more arbitrary digits. The solution is visible labels and consistent behavior. NN/g's recognition-over-recall guidance supports keeping choices and contextual cues available instead of requiring users to memorize them; it does not prove these particular digit assignments optimal. [Memory Recognition and Recall in User Interfaces](https://www.nngroup.com/articles/recognition-and-recall/).

I would not replace the digits with a new `@p`/`@a` syntax in this epic. Those spellings compete with ordinary note stems, and the numeric mechanism is already approved and partly implemented. I would also avoid configurable Boolean predicates, duration inference, a new project lifecycle, nested filter expressions, persistent filter state, or a second picker. Those changes would turn a useful navigation improvement into a new taxonomy and query language.

Keep `@6` and `@7`, despite their overlap with `@4` and `@5`. They are the simple escape hatch when a user knows a note's type but does not remember whether it is a reporting root. `@6` should mean all eligible project notes, not “root projects left over after @4.”

**3. Exact semantics**

Use the existing capture-route eligibility policy as the outer boundary: eligible root-directory route files, existing route spelling rules, and existing non-terminal project filtering. “Root-directory” here is physical file placement, entirely separate from being a **Root Note** in the reporting graph. Do not expand route completion to arbitrary nested filesystem notes in this epic.

Let `U` be eligible existing area/project capture destinations. Let `R(n)` be the canonical root returned by resolving **the note itself**, without any task's `[root::]` override. Define the filters as follows:

| Digit | Suggested config value | Visible label | Predicate within the eligible destination inventory |
| --- | --- | --- | --- |
| `4` | `leaf_project` | Leaf projects | Project note whose `R(n)` differs from its own canonical path |
| `5` | `root` | Root notes | Area or project note whose `R(n)` equals its own canonical path |
| `6` | `project` | Project notes | Every eligible project note |
| `7` | `area` | Area notes | Every eligible area note |

`root` is a filter kind, not a new frontmatter type. Use the same kind precedence as the canonical metadata parser if legacy frontmatter names several types.

For ordinary valid graphs, this gives useful invariants:

- `@4` is a subset of `@6`.
- `@7` is a subset of `@5`.
- `@4` and `@5` are disjoint.
- `@5` contains areas plus the projects in `@6` that are not in `@4`.

A root project includes a project directly beneath an area or sub-area, a project that explicitly sets `root: true`, or an outermost project in an area-less chain. A project under another project is a leaf unless it establishes its own root. Ordinary wrapper notes do not necessarily break the walk. A leaf can have project children. These follow Bob's existing resolver and glossary, not a new interpretation of graph leaves.

| Illustrative note situation | `@4` | `@5` | `@6` | `@7` |
| --- | :---: | :---: | :---: | :---: |
| `dev`: area under the vault hub | — | ✓ | — | ✓ |
| `writing`: sub-area beneath `dev` | — | ✓ | — | ✓ |
| `sase`: project beneath `dev` | — | ✓ | ✓ | — |
| `sase_release`: project beneath `sase`, no root flag | ✓ | — | ✓ | — |
| `sase_release_docs`: child project beneath that leaf | ✓ | — | ✓ | — |
| `sase_blog`: nested project with `root: true` | — | ✓ | ✓ | — |
| `blog_migration`: unflagged child of `sase_blog` | ✓ | — | ✓ | — |
| A lone project with no resolved project ancestor | — | ✓ | ✓ | — |
| A terminal project excluded by the existing route inventory | — | — | — | — |
| Exact vault hub `root.md`, a record, notebook, or prose note | — | — | — | — |

These examples describe a fixture, not assertions about the current private vault.

**Explicit edge policies:**

- Include graph sub-areas in both `@5` and `@7`; “area” does not mean only the six top-level areas.
- Include an inbox in those filters if its actual metadata classifies it as an area. Preserve its inbox presentation, but do not pin it above other scoped matches. The synthetic default `mac_inbox` row must not enter a typed filter merely because it is always in unscoped completion; classify the underlying note. This avoids accidentally excluding a real area because its presentation kind is `inbox`.
- Keep blocked, paused, and otherwise non-terminal projects according to the existing inventory policy. Do not confuse being a valid filing destination with having Ready work.
- A task's `[root::]` affects attribution, not the membership of its residence note in these menus.
- Exclude exact `root.md` explicitly even if it has stray area/project frontmatter. The path-canonical vault-hub decision takes precedence. Do not infer hub identity from every file whose basename is `root`.
- Preserve the canonical resolver's fallback behavior on missing/ambiguous parent links and its bounded cycle handling. It currently stops on repetition and can classify a cyclic project under another reached project; do not quietly introduce a second, “cleaner” root algorithm in capture. Regression-test those cases. A graph-repair policy would be separate work.

Sources: `glossary:leaf-project`, `glossary:root-parent`, `glossary:top-level-project`, `glossary:area-note`, `glossary:root-card`; [canonical resolver](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/pomodoro_homes/resolve.rs#L464), [root examples and cycle behavior](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/pomodoro_homes/tests.rs#L633).

**4. Interaction contract: narrow, choose, continue**

Retain the existing configuration names and opt-in default:

```yaml
capture:
  route_scopes:
    1: album
    2: notebook
    3: prose
    4: leaf_project
    5: root
    6: project
    7: area
  route_scope_expand: unique
```

These are Bryan's intended mappings, not mandatory global assignments. Preserve integer/string digit equivalence, remapping, and the ability for two digits to name one domain. Keep unset behavior unchanged.

`@4` opens “Leaf projects.” `@4rel` searches only eligible leaf projects. Picking `sase_release` produces the ordinary route `@sase_release`, with no `#`, `/`, task-type lead, or project-creation gesture appended. All four new kinds use ordinary bare-stem insertion and no special continuation. The existing spacing/caret behavior for plain routes should remain authoritative. `@7cash` selects an existing area; it does not create an area note.

Filters remain local to the supported leading/trailing route slot. Preserve `we`'s boundaries: no scope extension into `@@`, task-link suffixes, global route directives, mid-word text, or arbitrary bullets. `@40` remains an ordinary digit-leading route token under the existing second-digit exclusion. An item-start typed `.4rel` can work through the existing dot-to-`@` alias; pasted `.4rel` stays literal. A configured but unresolved `@4rel` refuses with `route_scope_unresolved`, including in dry-run and mixed-item captures, before any note is written. Teach: “Choose a leaf project from the @4 menu.”

Reuse rule-B matching: case-insensitive exact stem, stem prefix, underscore/hyphen segment prefix, then lower-ranked substring results. Only stem/segment-prefix matches participate in uniqueness. Titles, aliases, summaries, and breadcrumb text remain display context in this first release. Do not silently give project scopes a broader alias matcher than album/notebook scopes.

Auto-apply must count distinct destinations across the **full eligible scoped domain before truncation**, not the visible rows or only the highest ranking tier. An exact `release` still competes with `release_notes`. Bare `@4` never auto-applies. Reparse the resulting draft to prove that the scope disappeared, the selected route resolves to the intended destination, and no unexpected diagnostic appeared. Preserve `we`'s undo group, Backspace peel, armed Tab/Return behavior, in-flight submission guard, and stale draft/caret/generation checks. Never automatically file the capture merely because a route became unique.

I recommend one small extension to the predecessor's notebook-only overtype rule: **all new project/area rows should absorb the remaining stem letters after a stem-prefix auto-expansion**, exactly as notebook rows do. They also insert bare stems, so continuing to type should not duplicate the filename. Segment-prefix matches still have no overtype; album and prose behavior stays as approved. This is a deliberate requirement adjustment and must be reflected in the route-expansion decision after `we.4` lands, rather than editing an accepted decision body in place.

Once a filter resolves, it is gone. Subsequent capture uses an explicit ordinary route. If that note later changes its reporting parent, do not reinterpret the draft or silently redirect the capture. The filter helped select a destination; it is not a persistent constraint or stored task metadata.

Sources: audited `plan:202612/capture_digit_route_scopes.md`; [scope lexing](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/capture_language/draft.rs#L135), [scoped candidates](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/capture_complete/candidates.rs#L171).

**5. A beautiful picker is one that explains where the work will go**

Use one restrained, stable list. The header names the active filter and its shortcut. Each row gives the destination name, a small role/type label where useful, and a quiet parent breadcrumb. Reuse the application's existing typography, selection treatment, and palette. Do not introduce seven competing colors, animated rearrangement, a new card species, or a permanently expanded taxonomy legend.

Illustrative layout, with invented fixture data:

```text
Leaf projects                                      @4
Projects that report under another project

  sase_release                         Leaf project
  Dev › SASE

  blog_migration                       Leaf project
  Dev › SASE › SASE Blog

↑↓ Choose       Tab Accept       Esc Dismiss
```

For `@5`, the subtitle is “Areas and projects that report under themselves.” Area rows say “Area”; project rows say “Root project.” For `@6`, a small “Leaf” or “Root” detail can make the overlap understandable without requiring the user to open another menu. Use the stem as the primary searchable identity and an existing human title as secondary text if available. Bob supplies the metadata; Swift does not inspect the vault or infer ancestry.

The initial design should work without new titles or summaries. Breadcrumb enrichment is worthwhile only when it can reuse the current snapshot and existing row fields. Do not read note bodies merely to improve a completion row.

Use a subtle filter legend in help or the bare route menu: “4 Leaf · 5 Roots · 6 Projects · 7 Areas,” alongside the existing 1–3 meanings. If presented inside a live menu, the mappings must come from Bob's loaded configuration, not hard-coded Swift assumptions. A compact optional `available_route_scopes` metadata list would be reasonable if no predecessor field supplies it; it should never occupy selectable route rows or reorder unscoped results. Static docs can show the intended default mapping.

Show empty state inside the same list frame: “No leaf projects match ‘xyz’.” A secondary hint can teach “Try @6 for all project notes.” Use the configured key for such a hint, and omit it if that domain is not configured. Never fall back to an unfiltered destination or manufacture `4xyz.md`. Keep previous visual content while a replacement request is pending, but disable acceptance of an obsolete response.

Accessibility acceptance should include keyboard-only use, VoiceOver announcements of filter and row meaning, light/dark appearance, long names, and reduced-motion settings. Preserve the app's established Escape and acceptance behavior. The WAI combobox pattern is a useful interaction reference for keeping editing, navigation, acceptance, and dismissal distinct; it is web guidance, not a claim that native SwiftUI should implement ARIA attributes. [WAI Combobox Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/).

**6. Implementation: reuse root semantics without importing task-close policy**

The easiest wrong implementation is `kind == project && parent_is_project`. It misses wrapper notes, `root: true`, orphans, and canonical link resolution. Another tempting mistake is calling `task_complete::keep_moving::is_leaf_project` directly. That helper requires a valid project surface and one open `^prj`, excludes inboxes and archives, and belongs to successor-offer eligibility. Its reporting-root comparison is useful; its entire policy is not a capture-domain predicate. See [keep-moving classifier](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/task_complete/keep_moving.rs#L225).

Recommended implementation shape:

1. Add a small capture inventory classification layer using the already-loaded `VaultSnapshot`, its canonical note index, and a shared `HomeResolver` for the request. Implement a `HomeSource` adapter that returns `NoteFacts::parse` over cached **headers**, not full note bodies and not disk reads. The snapshot already retains headers, parent metadata, and type/status facts. Its lightweight struct does not currently expose `root`, but the header contains it; a cache-schema change is not necessary merely to recover that flag.
2. Resolve roles from the full snapshot before filtering candidate membership. Ancestors need not themselves be eligible capture targets: a closed or non-routable parent can still matter to its child's reporting root. Memoize facts/resolutions per request. Respect the existing depth bound and link-resolution policy.
3. Carry this classification in the completion inventory or internal maps keyed by canonical path. Avoid globally changing the `capture-targets` JSON contract just to implement a scope. Project/area rows retain their real candidate kind; `leaf_project` and `root` describe the filter, not new note species.
4. Extend `RouteScopeKind`, config validation/copy, menu labels, unresolved-token teaching text, and candidate-domain dispatch. Prefer explicit enum matches and one shared description helper so adding a kind cannot leave a misleading error message behind.
5. After `we.4`, extend its destination proof and bare-stem overtype support for these rows. After `we.5`/`.6`, extend generic Mac presentation/tests; ensure its cached unscoped route path still defers whenever Bob reports a scope span at the caret. Keep all classification and uniqueness in Rust.

Likely Bob files: `src/native/capture_language/model.rs`, `src/native/config/capture.rs`, `src/native/capture_language/draft.rs`, `src/native/capture_targets.rs`, and `src/native/capture_complete/{candidates,model,auto_apply,engine}.rs`. A small new classification module would keep the graph adapter from expanding the already-large candidate module. Likely Mac files are the predecessor's response decoder, route presentation, and expansion tests; avoid another broad rewrite of `CapturePanelModel.swift`.

Sources: [warm inventory](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/capture_targets.rs#L330), [snapshot facts and headers](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/notebooks/snapshot.rs#L30), [note metadata parsing](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/pomodoro_homes/facts.rs#L90), [Mac cached routes at the inspected baseline](https://github.com/bobs-org/bob-mac-capture/blob/ad10249420ecc865bfa90cf5efa87c6c586e71cf/Sources/BobMacCapture/CapturePanelModel.swift#L28093).

**7. Glossary consolidation**

The user's terminology is usable if we explicitly distinguish filtering a destination from typing a task. I recommend the following short entries as the substantive definitions; the implementation phase should adapt them to the memory web's metadata/link conventions.

> **Capture Type Filter** — A configured digit after `@` that narrows capture's destination menu to a family of existing notes. Also called a **route scope**. The family may be a note type, such as Project Note or Area Note, or a reporting role, such as Leaf Project or Root Note. Typing `@4rel` searches the configured family; accepting a result replaces the filter with an ordinary explicit route. An unresolved filter cannot be submitted. It does not set a task's type, create a note type, or decide whether a project is short-term. See Capture, Capture Alias, and the route-scope configuration reference.

> **Root Note** — An Area Note or Project Note that is its own root for Bob's reporting. Every area, including a sub-area, is a root note. A project is a root note when it sets `root: true`, or when it is the outermost project reached before an area or the end of the resolved parent chain. Other projects report under a root project and are Leaf Projects. Rootness is derived from note metadata and the parent walk; it is not a separate frontmatter type or a duration category. A task's Root Parent names its attribution result and may start from `[root::]`; that field does not change which notes are roots. The special vault hub `root.md` is not a Root Note in this reporting sense. Capture's root-note filter additionally limits results to eligible capture destinations.

Retain **Root Parent** as a distinct, shortened entry about the attribution relationship: task override and fallback, wrapper traversal, `@unfiled`/`@unlinked`, and the `root_parent` JSON dimension. Link it to Root Note for the shared structural definition. Do not make the two titles aliases: a note's role and a task's attribution result are different concepts.

Consolidate **Route Scope** with **Capture Type Filter**. `we.4` is authorized to add a Route Scope glossary strand; wait for that result and update it rather than creating two independent definitions. Use Capture Type Filter as the user-facing title, retain Route Scope as an alias, and preserve the landed `glossary:route-scope` reference identity. If no such strand exists after that phase, create one canonical entry with both names.

Make narrow related corrections: Root Card should say “the vault's one root hub” rather than “the vault's one root note”; Leaf Project should link to Root Note and retain the explicit “may have subprojects” warning; Top-Level Project should explain that it is one kind of root project, not the entirety of Root Note. The duplicated heading visible in the current Leaf Project rendering can be cleaned up while that requested consolidation is edited. Keep Task Type separate and retain the capture-alias explanation from `we`.

I used `/sase_memory_write` before forming these recommendations. This research does not change canonical memory. The eventual epic should enumerate each intended memory change, following that skill's authorization and per-note decision rules, and regenerate memory/docs through the normal tools. A new accepted expansion decision, if needed for overtype, must supersede the affected claim rather than rewrite an immutable decision in place.

**8. Parallel delivery, with @xlarge on every phase**

Do not gate the whole epic on the whole `we` epic. Use the narrow dependency edges below and refresh the bead states before creating them. There is no remaining `uj` work to coordinate at the observed snapshot; if a different epic was intended, that is an unresolved identifier question, not permission to substitute one silently.

| Suggested phase | Deliverable | Dependencies | Model |
| --- | --- | --- | --- |
| A. Root classification | Snapshot-backed note-role helper and semantic fixtures | Landed `we.2`/`.3` baseline; can proceed alongside unfinished `we` expansion/Mac work | `@xlarge` |
| B. Four filter domains | Config, enum, scoped candidates, refusal, safe expansion and overtype integration | A and `bob-cli-we.4`; avoid editing its expansion surface before it lands | `@xlarge` |
| C. Mac presentation | Labels, role detail, discovery, empty state, keyboard/race coverage | B and `bob-cli-we.5`/`.6`; visual fixtures can be drafted earlier | `@xlarge` |
| D. Vocabulary and docs | Consolidated glossary and concise user/reference docs | Stable B contract and `we.4` glossary/decision result; can run alongside C | `@xlarge` |
| E. Acceptance | Cross-version fixtures, real-Mac build/test/performance and interaction acceptance | B, C, D | `@xlarge` |
| F. Enablement | Chezmoi mappings, per-host capability proof, deployment verification | E and `bob-cli-we.7` to serialize edits to the same config block | `@xlarge` |

A phase's **model** must explicitly resolve through `@xlarge`; setting an epic's model alone selects its land agent and does not guarantee its phase models. Do not confuse the alias with a phase size. The planner should retain honest sizes and assign the requested model to every phase, including docs and rollout. Using `@xlarge` for the land agent as well would be consistent, but is separate from the user's per-phase requirement.

The work is naturally parallel between Bob semantic fixtures, later Mac presentation, and vocabulary/docs. Splitting each digit into its own phase would create contention in the same enum, config loader, candidate builder, and tests; that is artificial parallelism. No bob-plugins change is necessary for the proposed scope.

**9. Reliability, performance, and rollout gates**

A compact but meaningful test matrix should cover these behaviors:

| Layer | Required evidence |
| --- | --- |
| Classification | All table examples; flagged nested root; wrappers; orphan; missing and ambiguous parent; cycles/depth bounds; sub-area; terminal project; actual typed inbox versus synthetic default; path-canonical hub exclusion; task root override has no effect |
| Membership invariants | `@4 ⊆ @6`, `@7 ⊆ @5`, disjoint role filters and their union for valid graphs; canonical-path deduplication |
| Grammar/config | All four keys, remapped keys, integer/string keys, unknown kinds, no config, leading/trailing route slots, multi-digit exclusions, global/suffixed non-scope forms, typed dot alias versus paste |
| Completion | Shared ranking; zero rows retain scope header; all four accept to ordinary routes; no task-type lead; full-domain uniqueness including a hidden competitor; malformed/incomplete inventory cannot prove uniqueness |
| Capture safety | Strict and dry-run unresolved refusal; no accidental digit-note creation; one unresolved item prevents every write in a batch; reparse resolves chosen destination |
| Mac behavior | Bare-scope cache deferral, unknown/additive fields, plain route kinds, undo/peel, held Return, typing ahead/overtype, stale/reordered requests, caret movement, filter edits, VoiceOver and keyboard-only use |
| Refresh/regression | Add/delete/rename candidate; parent change; root-flag toggle; close/reopen project; fresh config; unchanged `@1`–`@3`, unscoped `@`, `#` type expansion, and album record-choice details |

Performance work belongs to `capture-parse` and route `capture-complete`, plus Mac request/paint timing. Use one existing snapshot per request and no new disk body reads for role classification. Do not build a fresh `DiskHomeSource` for each row, reconstruct the note index per candidate, or instantiate a full task/Stats scanner. Ancestor lookups should reuse cached header facts and the canonical bounded walk. No new vault-wide scan should be introduced on each keystroke.

Bench the landed predecessor against the change on a real Mac using `@`, bare `@4`–`@7`, ambiguous and unique prefixes, and invalidation after a parent/root edit. Record p50/p95, payload, and attributable reads, not just total unit-test time. Applicable policy budgets include 50 ms menu keystrokes, 100 ms first picker open, 16 ms local filtering, and a blocking greater-than-20% regression. Existing documentation records outstanding/missed lanes; cite those honestly and do not claim this extension meets a budget merely because it adds little work. This research ran no performance benchmark and supplies no invented latency result. See [capture performance runbook](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/docs/develop/capture-performance.md).

The largest rollout hazard is **old Bob plus newly deployed config**. The current loader warns and skips unrecognized domain strings. An older build encountering `4: leaf_project` can leave digit 4 unreserved, so `@4foo` falls back to ordinary route grammar. “Unknown config is ignored” is not a sufficient safety argument here. [Config loader](https://github.com/bobs-org/bob-cli/blob/9014326a7f5d3020506a6173b1db643613f82d1e/src/native/config/capture.rs#L271).

Ship support through the normal daily release train, then enable the four mappings only after each capture host recognizes them. Use temporary config and a temporary fixture vault to probe the actual installed executable: each key must produce `route_scope`, the expected kind/label, and strict `route_scope_unresolved` on a deliberately unresolved draft. Do not run potentially misinterpreted probes as live captures. Verify the Mac's actually resolved Bob executable, not merely the executable first on an interactive shell's PATH. Probe results are stronger than a guessed minimum version; a new grammar revision/capability can supplement them if the implementation introduces one. Do not renumber existing JSON fields or bump the schema solely to add filter values; follow the actual wire compatibility requirements after rebasing on `we`.

Mac work must satisfy its repository instructions: compile portable targets, type-check macOS app/tests in a scratch Mac checkout when available, and gate exact-SHA macOS CI before landing/after pushes. An offline Mac does not waive CI. Never edit the installed plugins or live capture config as a substitute for source-controlled deployment. Use `sase repo open chezmoi` for the eventual config change. No `Cargo.toml` version or changelog editing is part of this epic.

Documentation should stay small: update the scope table and add a short explanation of role versus type, reusing links for the glossary and root semantics. `we` already has tracked reference-page word-budget failures; avoid a duplicate chapter that makes those harder to resolve, and run the required docs checks.

**10. Adjustments to the request, explicitly called out**

1. Treat “likely short-term / likely long-term” as workflow intuition, not duration predicates or UI labels. A short project directly beneath an area is still a root; a lengthy subproject can still be a leaf.
2. Define `@5` as reporting roots, including all eligible areas, and exclude the special vault hub. Retain Root Parent as the attribution relationship; consolidate its repeated structural definition with the new Root Note entry.
3. Make Capture Type Filter and Route Scope one concept with preserved reference identity. Keep established `route_scopes` config/wire names.
4. Limit all four filters to the existing capture destination universe. Do not promise archive browsing, arbitrary filesystem routing, project creation, or a new global `@@` mode.
5. Extend notebook-style overtype to the new bare-stem project/area rows, with the appropriate explicit decision update. All other expansion semantics remain the predecessor's.
6. Replace a blanket parallelism claim with verified phase dependencies. `uj` is complete; overlap with `we` where safe and serialize shared expansion, Mac, memory, and config surfaces.
7. Make host capability verification a prerequisite for enabling the mappings, because warn-and-skip configuration handling does not keep the new digits reserved on older Bob builds.

The governing decisions consulted were `decisions:mac-capture-is-a-thin-client`, `decisions:capture-sigils-say-where-what-how`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:areas-hang-from-the-vault-root`, and `decisions:vault-root-is-path-canonical`, with the predecessor plan supplying the accepted scope-expansion contract. The future planner must reread the roster and the route-expansion decision that `we.4` is scheduled to add. Release handling follows the project's daily-train rule. No peer research, private transcripts, live vault mutation, implementation edits, or new epic/bead creation were used in this research.

**Recommended solution.** Build the requested four configurable filters on top of the landed digit-scope foundation. Classify eligible note destinations through Bob's canonical, snapshot-backed root resolver; retain type-based menus as the simpler fallback; present named filters with quiet ancestry detail; keep submission explicit and unresolved filters write-proof. Consolidate Capture Type Filter/Route Scope and Root Note/Root Parent carefully, use `@xlarge` for every phase, and enable the mappings only after the supported clients and host executables pass the concrete acceptance gates above. This preserves the speed of the numeric workflow while making its meaning visible and dependable.
