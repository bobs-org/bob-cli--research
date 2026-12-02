# A proper home for Bob: root.md and the Root Card

Independent research by **cdx**, 2 December 2026. Research and design recommendation; no vault migration or product implementation was performed. No other report or finding from this research swarm was consulted.

## Decision in brief

**Proceed with the rename and a dedicated Root Card. Keep the root an untyped, taskless structural anchor, preserve the existing Area and type-note hierarchy, and make the card an elegant place to navigate from.** Use four primary destinations, a derived **Branches** cabinet for direct children, and the standard **Properties** cabinet. Preserve useful plain Markdown when the plugin is unavailable.

The largest risk is treating this as a filename-and-CSS change. There are hard-coded `org` references in the period subsystem, legacy parent representations in the vault, and notes that already fail the stated universal parent-chain invariant. The migration must account for these separately.

## What I verified

The code baseline was bob-cli `01294411aa1c6725fa184604b74452ae6e94591a` and bob-plugins `c929ef4b5859b5a6e38a694f5644a683d7a6de23`. Live vault observations came through read-only `bob query`, `bob props show`, and `bob areas list`. These observations are a sample and inventory of relevant metadata, **not a completed whole-vault ancestry audit**.

| Observation | Design or migration implication |
| --- | --- |
| Current project instructions and CLI defaults identify `~/bob` as the vault; the request names `~/org`. The queried root's importer metadata refers to an old `org.zo` source under `~/org`. | Resolve the actual active vault before implementation. This research did not establish that the two directories are the same or that one is a symlink. Use the active vault's `org.md → root.md`; do not rename an old source tree by assumption. |
| `org.md` currently has Zorg conversion provenance, and no authored `summary`, `parent`, `type`, or aliases in the returned frontmatter. `bob props` identifies it as ordinary `note`, with `props_v1`. | There is a good reason to modernize its presentation. Preserve import provenance; the existing Properties machinery already groups importer-owned fields as derived. |
| A metadata query returned 17 notes whose parent matched `org`, including `type.md`, `all_time.md`, and several legacy utility notes. Parent values include both link objects and legacy plain `org` scalars. | A migration that rewrites only the literal string `[[org]]` misses part of the tree. A direct-child list alone would also make a poor primary home screen. |
| The relevant chain is `Area → area.md → type.md → org.md`. `project.md`, `ref.md`, `notebook.md`, and `album.md` also parent under `type.md`. | Preserve the taxonomy. Useful shortcuts can cross levels without changing ownership. |
| `bob areas list -f json` reports 18 Areas, 6 top-level Areas, 5 current catalogs, zero warnings/errors, and `area.md` as its root sentinel. | Do not move the six top-level Areas under `root.md` or repurpose `area.md`. The existing Area graph is healthy. |
| There is already `_generated/tag_pages/topic/root.md`, while the query found no vault-root `root.md`. | Root identity must use the exact vault-relative path. A basename search while the canonical root is absent can accidentally select the generated tag page. |
| A query for missing parents, excluding `_generated/` and `_templates/`, returned historical daily notes, beginning in July 2023. | “Every other note already reaches org” is not a safe assumption. A full tree guarantee is a separate audited outcome. |
| Period scaffolding, navigation JSON, labels, and parent validation explicitly name `org`. | Update producers and validators before migrating the live vault. A manual Obsidian rename alone cannot update these code contracts. |
| The Property Card kit already supplies title ownership, source/cache guards, shared Properties, editor dispatch, cabinets, and fail-open behavior. A derived Prose cabinet already lists children without rewriting or absorbing source. | Reuse this kit and the derived-child pattern. A new dashboard framework or a copied Area implementation is unnecessary. |

The root's outgoing-link metadata still includes the older horizon/template/maybe/term/howto/projects/index destinations. I did not retrieve its entire raw Markdown body or inspect the live Obsidian window. Do not interpret this report as permission to delete those contents. Historical plugin acceptance images were consulted only as visual references; they are not evidence that the proposed Root Card has been rendered or tested.

## Critique and explicit requirement adjustments

The idea is sound. `root.md` describes the note's actual structural role, whereas `org.md` carries the old system's name. A dedicated card can explain that role and make the destination useful. The rename by itself has little practical benefit; reliability and a better first screen provide the value.

I recommend these adjustments explicitly:

1. **Resolve the directory discrepancy.** Specify the change as `<active vault>/org.md → <active vault>/root.md`, with the actual location verified at migration time. Do not migrate two directories or rename the vault folder.
2. **Preserve structure while improving navigation.** Keeping `area.md`, `type.md`, and their existing edges is a requirement. Do not make every note a direct child of Root.
3. **Define the universal-tree scope.** Every ordinary, in-scope note should have one unambiguous parent chain terminating at `root.md`; Root itself has no parent. Generated indexes, templates, conflict copies, hidden machine state, vendored text, and attachment/source bundles need explicit exclusions. Archived user notes remain in scope through their appropriate archive/owner chain. Historical daily notes require an explicit adoption policy, not an incidental bulk `parent: [[root]]` insertion.
4. **Separate rename correctness from historical repair.** Require zero ancestry regressions for migration. Publish remaining pre-existing violations and repair them as a separately reviewed pass. If the universal invariant is a release condition, that repair pass must finish before claiming the entire feature complete. A rename alone must never earn an “all connected” claim.
5. **Root is a navigation hub, not an Area or a reporting root.** No Area type, `root: true`, task lane, Ready cap, off-clock default, or inherited task policy belongs on it. Bob's existing **Root Parent** means an Area/project attribution boundary, not the ultimate structural ancestor.
6. **Keep the first version small.** No global dashboard, task backlog, automatic tree repair, or custom settings subsystem. Add the requested Root Card glossary entry when the feature is implemented; the wording below is a proposed definition, not an announcement that the feature exists.

These adjustments make the request more precise without abandoning its aim.

## Identity and the root invariant

Use a dedicated Property Card species, `root`, identified only by the exact path `root.md` relative to the active vault. Keep the note untyped. This follows the useful architectural precedent in `decisions:bank-hub-is-path-canonical-never-area`, without pretending that decision already governs Root.

Do not introduce `type: "[[root]]"`: that makes the canonical root double as its own type note and adds classifiers for a singleton already identified by path. Do not set `root: true`, which has established project-reporting semantics. Do not make `parent: "[[root]]"` on Root to satisfy a generic missing-parent rule; that creates a cycle.

Centralize canonical and legacy root resolution in Bob, with matching exact-path logic in the plugin:

| Files present | Expected behavior |
| --- | --- |
| Only exact `org.md` | Transitional readers recognize the old root. Migration is available. |
| Only exact `root.md` | Canonical state. Root Card and all new writers target it. |
| Both | Migration refuses a collision. Do not guess which note should replace the other. |
| Neither | Explicit missing-root condition. Never adopt a nested namesake. |

Bob's shared `NoteIndex` prefers an exact path, but it falls back to a unique basename. That fallback is useful for ordinary links and insufficient for singleton identity. Use an exact-path membership check for Root. Test the generated `topic/root.md` case with the canonical file both present and absent.

An optional `org` alias can help search and recognition after migration. It is not a redirect contract. Obsidian's own alias documentation describes inserting the canonical filename with an alternate display label, and Bob's shared link index is path/basename based rather than an alias registry. Rewrite structural references to the actual new target. [Obsidian aliases](https://help.obsidian.md/aliases)

Protect the root's structural role through ordinary product boundaries: the parent editor and Change parent command should explain that Root has no parent; task capture and task-move destinations should refuse Root and offer the existing Area/project picker or configured inbox. Do not silently reroute a task. Direct Markdown editing remains possible, so malformed root metadata or resident tasks should be diagnosed, not deleted during rendering.

## The Root Card

### The screen it should produce

The card should answer three questions in order: **Where am I? Where can I go? What lives directly here?**

```text
┌──────────────────────────────────────────────────────────────┐
│  [root icon]  VAULT ROOT                                      │
│               Root                                           │
│               A starting place for my work, knowledge,        │
│               and the record of my days.                      │
│                                                              │
│  Areas                         Projects                       │
│  Ongoing responsibilities      Outcomes I am working toward   │
│                                                              │
│  References                    Timeline                       │
│  Reading and annotations       Days, weeks, and longer views  │
│                                                              │
│  ▸ Branches       17 direct child notes                  -1   │
│  ▸ Properties     authored and managed fields             -0   │
└──────────────────────────────────────────────────────────────┘

More places
Notebooks · Albums · Dashboard · Stats

[Existing useful root prose and legacy index remain below.]
```

The count above illustrates the observed parent query, not a hard-coded target or a guarantee about the final migrated tree.

Use the existing card width, typography, corner radius, title-block component, and cabinet front/tray treatment. Give Root a quiet monochrome branching/root icon and a neutral surface with the theme accent used sparingly for focus and links. Root has no Area hue to inherit. Do not borrow an arbitrary Area's color or introduce a rainbow hero, huge banner, illustration, greeting, clock, or decorative animation.

Use `# Root` as the initial authored title, with the ordinary title fallback rules. The species kicker reads “VAULT ROOT” and the accessible identity remains “Root”. The summary is one authored sentence. No breadcrumb is necessary above the ultimate ancestor. The existing Project `ROOT` badge continues to mean a reporting-root project and remains distinct from this card's full wording.

The four destination links are ordinary links to verified existing hubs: `area.md`, `project.md`, `ref.md`, and `all_time.md`. “Timeline” is presentation text for All time, not a new note. Notice that `project.md`, the current type/catalog hub, is different from legacy `projects.md` already linked by the old root. Preserve that old link in the legacy content until its purpose is reviewed.

At narrow widths, stack destinations in one column. Use real links, visible focus, normal modifier-click behavior, and useful text without hover. Destination descriptions should wrap rather than become clipped tooltips. Disclosure fronts are buttons with correct `aria-expanded` and Enter/Space behavior. Aim for comfortable 40–44 px row controls; WCAG's AA minimum is 24 by 24 CSS pixels subject to exceptions, not 44 px. [WAI disclosure pattern](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/), [WAI target-size guidance](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)

### Store useful content as Markdown

Author the primary links in one simple `## Start here` section. The Root Card may render that section as its four-link grid using a small, conservative source-range adapter. This avoids a new frontmatter navigation DSL or a plugin settings copy of the same links.

The adapter should recognize exactly one section containing ordinary link bullets and optional one-line descriptions. Only hide that exact section after the navigation grid has mounted successfully and current bytes match the parsed source. Extra prose, duplicate sections, tasks, or unsupported syntax leave the section visible. Editing the section reveals the raw Markdown. A failed navigation adapter should leave the rest of the card usable and the authored section visible.

This is a **new, explicitly limited source-ownership feature**, not permission to absorb arbitrary root prose. If it proves disproportionate during implementation, the acceptable smaller first release leaves Start here as a styled Markdown section immediately below the card. The structural and migration work does not depend on this enhancement.

A schematic source shape:

```markdown
---
summary: A starting place for my work, knowledge, and the record of my days.
aliases:
  - org
# Keep the existing importer provenance fields with their existing values.
---

# Root

## Start here

- [[area|Areas]] — Ongoing responsibilities.
- [[project|Projects]] — Outcomes I am working toward.
- [[ref|References]] — Reading and annotations.
- [[all_time|Timeline]] — Days, weeks, and longer views.

## More places

[[notebook|Notebooks]] · [[album|Albums]] · [[dash|Dashboard]] · [[dash_stats|Stats]]

<!-- Preserve the old body and existing link anchors below. -->
```

This is a design sketch, not a whole-file replacement template. Do not invent a `created` date. Do not delete `zorg_*` fields just to make Properties shorter; the shared Managed grouping is the correct presentation treatment. Preserve all original block IDs and any headings targeted by inbound links. A heading rename requires an explicit fragment mapping.

## Cabinet decisions

| Candidate | Decision | Reason |
| --- | --- | --- |
| **Branches** | Include when there are known direct children. | Explains the root's actual structure, including untyped hubs. It has one precise membership rule. |
| **Properties** | Include, last, numbered `0`. | Retains the family contract and gives import metadata a quiet home. |
| Areas | Do not include in v1; use the primary Areas link. | The Area catalog belongs to `area.md`. Root's direct children are not the six top-level Areas. A transitive mirror adds a second surface and ownership questions. |
| Projects / Notebooks / Albums / References | Use links to existing hubs. | Vault-wide catalogs make the root enormous; direct-only versions would often be empty or misleading. |
| Tasks / Today / Inbox / Review | Omit. | Existing capture, day, dashboard, and walk surfaces already own these workflows. Root should not become a second task engine. |
| Stats / Bank | Omit. | Existing destinations provide the detail without adding refresh traffic or distracting counts to every root visit. |
| Tree health / Repairs | Defer. | A credible health claim requires a complete scoped audit, freshness evidence, and actionable diagnostics. Direct-child membership proves none of these. |
| Setup / Root Settings | Omit. | There is no substantial root-specific configuration to justify another editor. |

**Branches membership:** notes whose single valid `parent` resolves to the canonical root, using the same parent/link semantics as navigation. Do not use backlinks, incoming mentions, folder membership, or every descendant. Normalize recognized legacy scalar parents during migration; diagnose ambiguous or invalid shapes instead of inventing membership.

Rows show title/link, optional authored summary, and a quiet existing note-kind indicator where available. Sort deterministically by display title, then path. Do not turn missing summaries on old utility notes into a permanent alarm. A child row opens that note; it never reparents it. No automatic pruning of legacy branches.

Implement Branches as a **derived cabinet**, following the existing Prose cabinet pattern. It consumes a shared, warmed child index, takes no source-absorption claim, and hides no root content. This respects `decisions:cabinets-absorb-catalogs-at-render-time`: existing Bob-owned catalogs remain byte-for-byte intact. It also avoids duplicating the Area catalog into Root.

Branches starts closed under the family default. Add `root` to the cabinet configuration vocabulary and `branches` as a root-only content kind before Properties. An optional `open_up_to` rule counts direct children only. Session choices win and new counts must not refold a cabinet while the user reads it. `-1`, `-0`, and `--` use the existing numbering and ladder unchanged; no new keyboard grammar.

A cold or failed index must not paint “0 children” or a reassuring health state. Preserve a previously known snapshot with a quiet stale indication, or omit the derived cabinet until data is ready. Filter vault events and rebuild the shared index once; do not scan the vault or spawn Bob per card paint. Branches is an enhanced desktop view; the authored Start here/More places links remain useful in mobile, Source, print, embeds, and plugin-disabled views.

## Special functionality worth adding

- **Open vault root** in the command palette, with no default hotkey assignment. Resolve the exact canonical path; report a missing root rather than creating it or opening a nested namesake. Allow transitional exact `org.md` only under the migration compatibility rule.
- **A sensible end of upward navigation.** At Root, Open parent says “At vault root” and stays put. The existing child picker remains the way to choose a direct child. Root has no fabricated sibling ring or previous/next rail.
- **Ordinary property editing.** `+` opens the generic Property Editor; `=` uses the shared dispatcher to focus the authored summary, with normal editor fallback. Root has no Area Settings. Keep unknown properties visible in Properties.
- **Single ownership.** Root's path identity excludes competing Area/Project/Prose/Ref card mounts even if erroneous type metadata appears. Surface the conflict rather than rendering two cards or silently rewriting metadata.

Do not add “fix all parents,” capture directly into Root, recurring repair, or live health percentages. Those are separate behaviors with much larger consequences than the home note needs.

## Migration design and implementation boundaries

### Inventory before mutation

Build a dry-run manifest against the verified active vault, identifying the exact old file, target absence, preimage hashes, planned file changes, and unresolved findings. Inventory:

- Quoted and unquoted YAML links, plain scalar parents, wiki links, embedded links, display aliases, heading and block fragments, Markdown relative links, and encoded link destinations.
- Both historical and active notes, with explicit scope exclusions. Preserve note identity and anchors; do not substitute the substring `org` in arbitrary prose, URLs, code examples, or importer metadata.
- Templates, generated-note producers, Dataview/Tasks queries, `.base` files, bookmarks, homepage settings, workspace references, and any launchers/deep links naming the old path. Machine-local workspace state should be repaired through the appropriate application path, not indiscriminately committed.
- Parent graph findings: missing parents, dangling targets, ambiguous targets, invalid/multiple parent values, self-links, cycles, and chains ending elsewhere. Report the actual path and cause, without attaching everything to Root automatically.

Obsidian can update internal links during its own rename operation, but this does not cover external code, plain legacy parent scalars, or semantic validators. The native rename is useful evidence and a possible UI entrypoint; it is not the complete migration protocol. [Obsidian internal links](https://help.obsidian.md/links), [Obsidian note management](https://help.obsidian.md/manage-notes)

### Change writers before the live rename

The observed hard-coded migration surface in bob-cli is small but important:

| Location | Required consideration |
| --- | --- |
| `src/native/periods/scaffold.rs:55,205` | All-time frontmatter and rendered upward link. |
| `src/native/periods/report.rs:759` | Navigation JSON currently returns `org.md`, `id: org`, and `↑ org`. |
| `src/native/periods/problems.rs:168` | All-time expected-parent validation. Keep its canonical link spelling consistent with the writer. |
| `src/native/periods/labels.rs:144–149` | Upward label and tests. |
| `tests/fixtures/periods/scaffold-all_time.md`, related CLI fixtures | Canonical output and compatibility coverage. |
| `docs/periods.md`, `docs/reference/vault-format.md` | Published parent-chain contract. |
| `src/native/props/roles.rs`, capture and task destination checks | Root's editor/card identity and taskless boundaries. |

Use a staged-compatible release: readers accept exact old and new states; pre-migration writers continue to target the existing old root; post-migration writers target `root.md`. Never generate links to a not-yet-created canonical file that could resolve to the nested tag page. Both files present is an explicit ambiguity, not a silent tie-break. Test each state.

bob-cli ships through its daily release train. Let the compatible CLI reach every writing host before cutover; do not edit Cargo versions or CHANGELOG manually. Mark contract-breaking changes with `!` as required by `decisions:bob-cli-releases-ride-a-daily-train`. This is a product rollout dependency, not just a local rename test.

### Apply a guarded, recoverable transaction

Reuse the existing `vault_rewrite` machinery where suitable: vault identity, the shared lock, pre-sync/replan, exact preimage checks, no-overwrite target creation, durable recovery intent, verification, a scoped commit, and post-sync reporting. Existing reference-rename link planning is useful prior art, but `bob ref rename` itself is not a supported generic note rename and should not be invoked on this note.

The file rename, resolved inbound references, root content modernization, and `all_time` parent/nav should form one reviewable migration transaction. Quiesce competing writers during cutover and make sure open editors have saved. The shared CLI lock does not by itself prevent a user editing an Obsidian pane.

Verification must compare the intended graph before and after, preserve existing anchors, confirm all rewritten links resolve to exact `root.md`, and show zero new violations. Re-run the migration planner: the second run should be a no-op. Post-sync failure after a successful commit must be reported as “committed, sync pending,” not retried as though no local migration occurred.

Prefer no persistent `org.md` stub. It creates a second structural-looking note and masks missed rewrites. Retain a deliberately parented compatibility stub only if a concrete external consumer cannot be migrated, and track that exception and retirement condition. No filesystem symlink inside the vault.

Rollback uses the recorded preimages or a scoped reverting migration while preserving newer unrelated changes. Test interrupted application and target-file races. Do not advertise all-file atomicity merely because each individual file write is atomic.

### Product work in bob-plugins

Build a small Root adapter on the existing title-slot, foot, dispatcher, and mount kit. Relevant extension points include:

- `240f-plugin-property-card-species.js`: species vocabulary and accessible identity.
- `240t-plugin-property-card-note-species.js` and home-card exclusions: canonical precedence.
- `240q-plugin-property-card-frontmatter-ownership.js`: source/cache evidence and release behavior.
- `240wa-plugin-cabinet-model.js`, `240wn-plugin-cabinet-defaults.js`: Branches ordering and Root config keys.
- `241tc-plugin-cabinet-prose.js`: passive child-provider pattern, with an extension for untyped children rather than restricting Root to existing typed sibling rings.
- Shared title, source-range, and reveal helpers: conservative Start here projection and normal Markdown restoration.

The current host-catalog adapter explicitly admits only Area/Project species. Do not simply add Root to that list and assume the catalog membership is correct. Root needs its own direct-child provider.

Edit source fragments, rebuild generated entrypoints, and deploy through `bob plugins sync` from the linked source repository. Root presentation should survive missing report services; it should not add a mandatory new polling endpoint. A focused migration/audit tool may be justified, but a new public `bob root` command family is not required merely to paint this card.

## Acceptance evidence to require

These are implementation gates, not tests executed by this research.

| Concern | Demonstration |
| --- | --- |
| Identity | Only exact `root.md` receives Root Card, including when nested `root.md` files and accidental `type` values exist. Missing canonical root never selects the generated tag page. |
| Migration references | Fixtures cover legacy scalar parents, YAML lists/duplicates that must refuse, aliases, Markdown links, embeds, fragments, code/provenance exclusions, both-files collisions, and a second no-op run. |
| Tree meaning | Area count and top-level classification stay unchanged on a fixed fixture; Area/project Root Parent attribution is unchanged for unaffected tasks. Existing errors and new errors are reported separately. |
| Period behavior | All-time creation, reporting, checks, and migration agree on the new parent. Old-only and new-only compatibility states both work. |
| Source preservation | Root source and plugin-disabled rendering retain authored links, provenance, headings, and anchors. Unsupported Start here shapes remain visible. |
| Passive UI | Mounting, expanding, and repainting cause no vault writes, task changes, per-card Bob spawns, or repeated full-vault scans. |
| Degraded modes | Failed mounts, stale metadata, malformed YAML, unsupported capabilities, Source, mobile, print, embeds, and unload restore native properties/content. Missing child data is not zero. |
| Interaction | Existing cabinet keys, screen-reader disclosure state, normal link behavior, Ctrl+- at Root, child picker, and property editor dispatch work in Reading and Live Preview. |
| Visual quality | Review dark/light and wide/narrow screenshots of the actual Root Card; long summary, long child titles, many legacy branches, and keyboard focus remain readable without nested scrollers. |
| Deployment and recovery | Compatible CLI on writing hosts, plugin source build/check, deploy provenance, migration journal recovery, sync-pending behavior, and scoped rollback are demonstrated. |

No full macOS application change is implied by the card. If root-route refusal changes capture results, the Mac should display Bob's result under its thin-client contract; any necessary native change needs the project's exact-SHA macOS CI gate.

## Proposed glossary term

**Root Card** — alias: **vault root card**; canonical strand: `glossary:root-card`.

> The Property Card at the top of the vault's canonical `root.md`, the structural ancestor where ordinary note parent chains end. Root has no parent and is an untyped, taskless navigation hub. Its title and authored summary identify the vault's home; Start here links lead to chosen destinations without changing their parents.
>
> Its Branches cabinet lists only notes whose parent resolves directly to Root, including untyped hubs. It is derived, hides no stored content, and starts closed under the shared cabinet defaults. The Properties cabinet stays last, numbered `0`, with importer provenance under Managed. Cabinet state is session-only.
>
> The card uses the shared title, property-editor, and mount rules. Painting never writes notes or starts Bob; uncertain ownership restores native properties and Markdown. Root is identified by its exact vault-relative path, never by a nested file's basename or a `type` or `root: true` property.
>
> A Root Card is not an Area Card, the `area.md` catalog sentinel, a task's Root Parent, or a project bearing the ROOT badge. It provides orientation, not task scheduling or whole-vault health certification.

When implementing, author the canonical glossary strand with links to `property-card`, `cabinet`, `area-card`, and `root-parent`, then regenerate memory instructions and the generated glossary page. Update the Property Card family definition and Cabinet vocabulary to include the new member; preserve the existing Root Parent meaning. The user explicitly requested the new term, so it belongs in the implementation scope. Do not hand-edit only `docs/reference/glossary.md`, which is generated from memory strands.

## Evidence and governing context

All paths below are repository-relative and independent of an ephemeral research workspace.

- **Live read-only observations:** `bob query --format markdown --query 'TABLE WITHOUT ID file.path AS Path, parent AS Parent, type AS Type, aliases AS Aliases, summary AS Summary WHERE file.name = "org" OR file.name = "root" OR parent = [[org]] OR parent = [[root]] SORT file.path ASC'`; focused queries for the named hubs and missing parents; `bob props show org -f json`; `bob areas list -f json`. Native query warnings included unrelated ambiguous basename links; a resolved direct-child query is not a comprehensive integrity verdict.
- **Exact-path versus basename resolution:** [bob-cli vault_links.rs](https://github.com/bobs-org/bob-cli/blob/01294411aa1c6725fa184604b74452ae6e94591a/src/native/vault_links.rs).
- **Area sentinel semantics:** [bob-cli areas/graph.rs](https://github.com/bobs-org/bob-cli/blob/01294411aa1c6725fa184604b74452ae6e94591a/src/native/areas/graph.rs).
- **Old root production and validation:** [period scaffolding](https://github.com/bobs-org/bob-cli/blob/01294411aa1c6725fa184604b74452ae6e94591a/src/native/periods/scaffold.rs), [period navigation report](https://github.com/bobs-org/bob-cli/blob/01294411aa1c6725fa184604b74452ae6e94591a/src/native/periods/report.rs), [period checks](https://github.com/bobs-org/bob-cli/blob/01294411aa1c6725fa184604b74452ae6e94591a/src/native/periods/problems.rs).
- **Recoverable mutation prior art:** [vault_rewrite](https://github.com/bobs-org/bob-cli/blob/01294411aa1c6725fa184604b74452ae6e94591a/src/native/vault_rewrite/mod.rs), [reference inbound-link planning](https://github.com/bobs-org/bob-cli/blob/01294411aa1c6725fa184604b74452ae6e94591a/src/native/highlights_ref/rename/links.rs).
- **Existing presentation contracts:** [Area and Project Cards](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/docs/area-and-project-cards.md), [Cabinets](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/docs/cabinets.md), [derived Prose cabinet](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/plugins/bob-ledger-tools/src/241tc-plugin-cabinet-prose.js).
- **Audited memory:** `glossary:property-card`, `glossary:area-card`, `glossary:cabinet`, `glossary:root-parent`; `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:bank-hub-is-path-canonical-never-area`, and `decisions:tree-notes-walk-sibling-rings`. The decisions roster was reviewed before recommending the design. Root is a new recommendation, not an already accepted decision.
- **External primary references:** Obsidian's official internal-link, alias, and rename documentation and W3C's disclosure/target-size guidance, linked beside the claims they support. No third-party homepage-gallery trend is necessary to justify this design.

## Recommended solution

**Migrate the active vault's `org.md` to exact `root.md` through a guarded, repeatable migration, after compatible writers are deployed. Ship a distinct untyped Root Card using the existing kit, with four authored navigation links, a passive Branches cabinet, and Properties. Preserve `area.md → type.md → root.md`, existing note contents and anchors, and all reporting-root semantics.**

Make the card beautiful through restrained typography, space, clear destinations, and reliable fallback. Add the Root Card glossary term with the implementation. Audit the whole parent graph and explicitly finish or separately scope historical repairs; never imply the rename repaired the entire tree. This delivers a useful and trustworthy home without making Root another dashboard or another Area.
