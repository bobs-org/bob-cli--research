# Cabinet cardinality defaults and a child-prose cabinet

Independent research by **cdx**, 2026-11-28. No other report or findings from the `research.6r` swarm were consulted. This report recommends an implementation; it does not change plugins, the vault, or chezmoi configuration.

**Recommendation:** extend the existing `cabinets.<card-type>.<cabinet>` configuration with `{open_up_to: N}`, preserve scalar `open`/`closed` and their precedence, count actual collection members, and treat the result as an initial session default. Add a **Prose** cabinet of immediate child prose notes using the existing tree index. Start Bryan's child collections at a common five-item limit, preserve `album.schema: open`, and leave Outline, Properties, and Setup closed by default. Avoid live automatic folding and a new generated prose catalog.

## What exists today

The inspected checkouts were:

| Repository | Revision | Relevant responsibility |
| --- | --- | --- |
| bob-cli | `400a240259c4da26f31a0c6a7fa33c6bd130f356` | Catalog writers, prose contracts, copied plugin docs |
| bob-plugins | `1d5595b734f2047f5b172fa51f0dde583e4bae0c` | Configuration loader, cabinets, parent index, rendering |
| chezmoi | `cfa9315057f736fc2c64252952f8c7f29d6ac5e7` | `home/dot_config/bob/config.yml` |

All paths below are repository-relative. Source anchors are listed near the end.

The live plugin implementation already has a well-defined configuration system:

- `240wn-plugin-cabinet-defaults.js` loads Bob's YAML using the existing configuration path and a stat-keyed cache. Values currently normalize to booleans from `open` or `closed`.
- Precedence is `(type, cabinet)` → `(type, all)` → `(all, cabinet)` → `(all, all)` → built-in closed. `article` is an alias for card type `prose`. Invalid entries are ignored individually with warnings; the rest remain usable.
- Content-cabinet manual choices live in a session map keyed by normalized note path and semantic cabinet kind. Properties and the existing Outline/Schema/Setup folds retain separate state owners. Rename/delete/unload handling already exists.
- Provider `applies()` is synchronous over available source/cache data. `buildBody()` is lazy and may be asynchronous. Cabinet assembly currently passes species and problems into the default resolver, **not a numeric count**.
- A configuration edit affects a cabinet with no manual session choice on its next paint. Problems do not force expansion. [S1–S4]

Bryan's current chezmoi block contains only:

```yaml
cabinets:
  album:
    schema: open
```

Preserve this explicit preference. There is no evidence that Bryan wants Schema automatically closed when it grows. [S10]

A documentation discrepancy matters for implementation: `bob-plugins:docs/cabinets.md` describes the current all-closed defaults and configuration. The inspected `bob-cli:docs/reference/plugins/cabinets.md` still says Records starts open and Outline/Schema/Setup open for problems. Use the source implementation and plugin documentation as the baseline, then refresh the copied documentation through its normal publishing workflow. Do not revive those old defaults by accident. [S1, S9]

Three existing decisions govern the design:

- **`decisions:cabinets-absorb-catalogs-at-render-time`**: stored generated catalogs remain byte-for-byte intact; hide nothing without a working replacement; retain one fixed stack order and avoid nested scrollers.
- **`decisions:prose-notes-are-owned-prose`**: authored prose keeps its words and structure; legacy `[[article]]` remains a permanent alias.
- **`decisions:tree-notes-walk-sibling-rings`**: tree membership is derived, sibling order is consistent, and the navigation rail remains below every cabinet.

## Evidence for defaults

I used read-only `bob ... list -f json` and `bob query` commands against Bryan's default local vault, with installed `bob 0.6.0`. These are observations from this host's snapshot, not measurements of interaction frequency or of the Mac's rendered layout.

| Collection | Observed sizes | Consequence of `open_up_to: 5` |
| --- | --- | --- |
| Notebook catalogs | 13 catalogs: six of size 1, four of size 2, one of size 3, one of size 4, one of size 18 | Opens 12 small catalogs and keeps the 18-notebook catalog closed |
| Area catalogs | Five generated catalogs contain 1, 4, 5, 6, and 18 area rows | Three qualify; the root type-note catalog is included in this inventory, so these are not five guaranteed mounted cards |
| Project catalogs | 21 catalogs; 19 contain at most 4 projects, the remaining two contain 8 and 61 | Opens 19 small catalogs; keeps the two large ones closed |
| Album catalogs | Five catalogs: four of size 1 and one of size 2 | All five qualify |
| Records | Six albums contain 12, 15, 23, 28, 30, and 106 records | All six remain closed; future small albums can open |
| Prose children | The filtered Dataview query found one prose note under `sase_blog` | Useful for the existing case, but too little data to optimize a separate threshold |

The notebook report returned `ok: false`, with 2 errors and 13 warnings; all 13 catalog entries above were reported current. Therefore this is a catalog-size observation, not a clean-vault certification. Raw Dataview type totals included templates; the notebook CLI inventory and the prose query with `_templates/` and `done/` excluded avoid treating those templates as ordinary children. Dataview also printed unrelated ambiguous-link warnings. No repairs were attempted.

This evidence supports **one understandable five-item threshold** more strongly than a family of unmeasured values such as Areas 3, Notebooks 5, and Prose 7. Four and five currently make the same notebook split, so five is a convenient starting choice and matches the requested example; it is not a scientifically established optimum.

Proposed chezmoi configuration:

```yaml
# Initial session expansion for small child collections.
# Counts are actual members, including nested members where the catalog includes them.
# A manual choice wins for the session; empty collections remain absent.
cabinets:
  all:
    areas: {open_up_to: 5}
    projects: {open_up_to: 5}
    notebooks: {open_up_to: 5}
    albums: {open_up_to: 5}
    records: {open_up_to: 5}
    prose: {open_up_to: 5}
    outline: closed
    properties: closed
    setup: closed
  album:
    schema: open
```

The explicit closed entries document intent; omitting them would have the same current result. Do not use a blanket `all: open` or change built-in defaults for everyone. Keeping personalization in chezmoi makes rollout reversible and preserves existing behavior for configurations without the new entries.

Outline is different from a child list: it repeats navigation over writing already present in the note. Keep it closed initially even though its section count can support an optional threshold. Properties and Setup are maintenance surfaces whose relevance is not well predicted by their length. Schema retains Bryan's chosen open state.

## Is cardinality a good idea?

Yes, as a modest convenience. A closed cabinet containing one or two links imposes an extra action for little space savings. Showing a small list makes child material easier to notice; hiding large catalogs prevents them from dominating a card. GOV.UK's accordion guidance recognizes this pattern's usefulness for regular users, while warning that hidden material can be missed and that excessive content can hurt loading performance. That supports cautious disclosure, not any particular numeric cutoff. [GOV.UK Accordion](https://design-system.service.gov.uk/components/accordion/)

The main limitations are practical:

1. **Item count is a proxy for height.** Five short links and five wrapped notebook summaries occupy different space. Nested groups and closed project sections also affect height. Accept that approximation rather than measuring DOM height and feeding layout changes back into folding.
2. **Several small cabinets can still make a tall card.** Five qualifying cabinets could expose 25 rows. Test a combined area/project card at narrow width, and adjust particular defaults if necessary. A global row budget would make the same five-item cabinet behave differently depending on its neighbors; that is harder to explain and debug.
3. **Live threshold crossings can disrupt reading.** A background refresh that changes 5 to 6 should not make a body disappear or move focus. Defaults should initialize state rather than continually control it.
4. **A child-prose cabinet overlaps with extraction stubs.** It is a directory for finding children, not a replacement for their authored positions in the parent's writing. Keep both.
5. **A large collapsed collection still needs a useful header.** Retain the count, attention indicators, existing actions, and explicit reveal behavior. A threshold is not a substitute for discoverability.

I would not start with a preview of the first N rows plus “show all”: that adds a second partial-disclosure state, and truncating hierarchical catalogs introduces ordering and omitted-content questions. Likewise, no adaptive frequency model, viewport-dependent rules, persistent per-note settings, or expression language is justified here.

## Proposed rule contract

Keep the existing nested map and add one value form:

```yaml
cabinets:
  all:
    notebooks: {open_up_to: 5}
  project:
    notebooks: open
  prose:
    prose: {open_up_to: 3}  # child prose notes, not this file's Outline
```

`open_up_to` is inclusive. Accept a nonnegative safe integer and reject booleans, strings such as `"5"`, negative numbers, fractional values, lists, and unknown mapping keys. Zero means no nonempty collection opens automatically. An empty collection still follows its existing omission/status rules; configuration does not manufacture empty cabinets. A damaged or missing catalog can retain its useful diagnostic header.

The loader should return tagged policies, for example `fixed(open)` and `upTo(maxItems)`, instead of prematurely converting everything to a boolean. Select the winning policy using today's precedence **before evaluating it**. A higher-priority threshold that evaluates false must not fall through to a lower-priority `open` rule. For example, `area.notebooks: {open_up_to: 5}` with six notebooks remains closed even if `all.notebooks: open` exists.

An unavailable count is `null`, never zero. Do not parse counts out of a localized summary or inspect DOM child elements. Unknown means provisionally closed for a conditional rule, without recording a manual choice or consuming the initial default. Scalar `open` remains unconditional.

**Scope adjustment:** implement conditional rules first for actual collections: Areas, Projects, Notebooks, Albums, Records, Prose, and Outline. Retain scalar rules for Schema, Setup, and Properties. Schema fields and top-level YAML properties could acquire clear counts later, but Setup mixes accounts, categories, rules, and other settings; an arbitrary sum is not a useful common item definition. Explicit conditional values on those three utility cabinet kinds should be invalid with the existing per-entry warning behavior. A conditional `all` cabinet wildcard should apply to the count-capable collection kinds only, and this must be documented; scalar wildcard behavior stays unchanged. This is a deliberate narrowing of “each cabinet,” not an accidental omission.

If supporting thresholds for every utility cabinet immediately is a hard requirement, define Schema as declared field definitions and Properties as displayed top-level YAML keys counted once, then separately agree what constitutes one Setup item. That broader option requires plumbing counts through each existing fold owner; changing the content provider alone will not implement it.

## Cardinality must describe the body

Add an explicit `itemCount: number | null` to each collection provider's application result, paired with the same generation/fingerprint used for its body. Keep the header count consistent with that value.

| Cabinet | Count definition |
| --- | --- |
| Areas | Area member rows in the represented catalog, including nested area members |
| Projects | Project members in the represented catalog across open, blocked, closed, and warning partitions, without double counting |
| Notebooks | Notebook members throughout the represented tree; exclude owner/project grouping rows and notebook bullet-note counts |
| Albums | Album members; exclude project/owner group labels and the records inside those albums |
| Records | Record members across all represented groups; exclude group headers and metadata cells |
| Prose | Distinct immediate child prose-note paths in the resolved parent group |
| Outline | Section entries from the existing cached outline, excluding findings, word-count badges, and action controls |

Count everything the cabinet represents, not just rows revealed by its current inner folds. Otherwise opening a group could change the outer cabinet's count. Preserve each existing catalog's scope: a notebook catalog is not merely the host's direct children; it can include nested notebooks and notebooks grouped under eligible descendant projects. The new Prose cabinet is intentionally direct-child-only.

A concrete trap in the current source is `propertyCardCabinetHostSourceCounts()`: it counts every bullet containing a wikilink, categorizing only indentation. A project grouping bullet in a notebook catalog therefore contributes to its generic source count. `propertyCardCabinetHostApply()` prefers that stored count when present, even though the report's `catalog.notebooks` measures notebook members. Reusing that number blindly can make “five notebooks” fail the requested test. [S5]

Use the validated source catalog's parsed member rows for the initial threshold and the body. A confirmed matching report can supply typed metadata, but a stale report must not describe a different catalog while deciding the visible one's expansion. If source evidence is damaged, ambiguous, or insufficient to distinguish members from containers, use `null`; do not silently substitute a tempting zero or an unrelated report count. Existing status-only cabinets keep their diagnostic header and explicit Sync action. [S5–S6]

This does not authorize a vault scan, Bob subprocess, or eager body mount to obtain the count. The purpose is to decide cheaply whether the already-supported lazy body should open.

## Initial expansion and manual control

I recommend distinguishing **automatic initialization** from **manual session state**:

1. A manual click, keyboard toggle, or existing explicit reveal/jump choice wins exactly as it does today.
2. Without that choice, evaluate a conditional default when a reliable count first becomes available for this note and kind. Store the automatic result separately from the manual map.
3. Keep that automatic result for this session and policy version. Counts and bodies continue to refresh, but crossing the limit alone does not refold a mounted or revisited cabinet.
4. A semantic change to the winning configuration rule may invalidate its automatic initialization on the next paint; manual choices remain intact. Ignore unrelated configuration changes.
5. Rename moves both session records; delete and plugin unload clear them. Same-note panes share the semantic choice while keeping separate DOM identifiers.
6. A cold/unknown count stays provisionally closed and does not latch. A later warm snapshot may initialize it once. A manual close during loading still wins.

This preserves useful live configuration behavior while removing surprise folds caused by data refreshes. It is a deliberate refinement of today's unchosen-default-on-every-paint behavior. It also clarifies the user's “iff”: the condition governs **default initialization**, not an invariant the UI must enforce after a user acts or data changes.

Implementation can keep an additional small map keyed by path/kind with `{policySignature, open}` for conditional defaults. It must not seed the manual map; doing that would make configuration changes appear broken. A cache's lookup should validate the winning policy signature. Count changes belong in provider paint keys, not in the automatic-default cache key.

For a new prose provider, consider cold readiness separately from ordinary generation bumps: the existing tree index warms outside paint, and merely returning no provider result while cold is insufficient unless the host schedules a repaint when warming finishes. A provider that has never mounted cannot rely exclusively on its own `onMounted` subscription.

## The child-prose cabinet

Use canonical cabinet kind `prose`, visible noun **Prose**, and summaries such as “1 prose note” and “4 prose notes.” The distinction from the `prose` card type is unambiguous inside the existing two-level configuration map, just as other card types and cabinet nouns already overlap.

Membership should mean: a recognized prose note (including legacy `[[article]]`) whose one resolved `parent` points to the current file. It does not mean files in the same directory, backlinks, filename prefixes, descendants, or notes containing paragraphs. Resolve relative/path-qualified/aliased/heading-form parents through the same identity rules as the existing navigation index. Reject malformed/list/unresolved/self/cyclic parent relationships as that model already does; do not invent a second, looser resolver. Keep path identity distinct even when titles or basenames match. [S7]

The existing `navGroupsTreeTables` already has nodes and sorted rings. `navGroupsTreeRingKey("prose", null, parentPath)` identifies the needed direct-child family. Add a small read-only accessor for a parent and kind over **fresh** tables, with a cold/indexing result, rather than using the current note's sibling answer or exposing mutable maps. The existing `navGroupsResolve(currentFile)` answers the current file's own family; it is not a child-directory query. Reuse its classification, parent resolution, and folded-title/path ordering. [S7]

This accessor can support the cabinet on any **existing supported property-card host** that has qualifying children, not just Area and Project. Prose-on-Prose nesting matters. This does not require adding property cards to arbitrary untyped files, Source view, mobile, embeds, or hover previews. The current prose extraction command supports only area/project/prose hosts; a cabinet should not silently broaden that writer contract. [S8]

Render a compact link list using the same label precedence as the prose card: `title`, then alias, then humanized stem. Reuse the existing text-safe link rendering and modified-click behavior. Start with titles only; summaries are optional future enrichment because the tree index currently invalidates on kind/lane/parent/label, not on prose `summary` changes. Adding summaries without extending that invalidation would create stale rows.

Register a normal collection provider with synchronous `applies`, a generation-based `paintKey`, and lazy `buildBody`. Subscribe at the host/plugin level so create/delete/rename/reparent/title/type changes update membership and repaint both former and new parent cards. Do not call the index's synchronous full-build path from `applies`; use its off-paint warm scheduling and a ready notification. Count and body should come from one snapshot, with stale asynchronous builds unable to attach after switching notes.

Place Prose **after Albums and before Records/Outline** in the fixed content stack (for example, rank 45). This groups child-note directories together and keeps Outline below child prose on a prose card. Preserve Properties last and the navigation rail beneath it. Reuse existing semantic numbering, `_`, `__`, and `-`; a stack change while a numbered pick is armed must retain its current cancel-safe behavior.

**Do not add a generated `## Prose` or `[!prose]` catalog in this iteration.** The existing prose contract says Bob does not add authored structure, and the derived index already provides this directory. The new cabinet claims no absorption ranges. In particular, never hide the authored heading/link stub left by `bob prose extract`: that stub is contextual writing structure and the inverse inline operation depends on it. [S8]

The tradeoff is explicit: the new derived directory is unavailable wherever property cards are unavailable. Native authored links and extraction stubs remain visible there. If a full prose directory in plain Markdown/mobile later becomes a requirement, treat a persistent catalog as a separate design decision with ownership and synchronization rules.

## Implementation and validation implications

The principal implementation belongs in bob-plugins; the defaults belong in chezmoi. No new CLI command, CLI version bump, vault writer, Dataview runtime dependency, or Mac Capture change is required for the recommended scope.

Likely work areas:

| Area | Changes |
| --- | --- |
| Rule parsing and evaluation | `240wn-plugin-cabinet-defaults.js`; preserve precedence, validation, caching, warnings, and aliases |
| Kind and state models | `240wa-plugin-cabinet-model.js`, `240wb-plugin-cabinet-state.js`; new prose kind and separate conditional initialization |
| Count plumbing | `240wl-plugin-cabinet-stack.js`, host catalog and Records providers; Outline's existing fold owner and cached section snapshot |
| Prose membership | `296h`/`296i` tree model/index; small parent-child accessor and ready/invalidation integration |
| Prose body | New focused cabinet provider fragment, exports, registration, teardown, and fragment manifest entries |
| Defaults and docs | chezmoi config; plugin cabinet reference; Bob config reference and copied plugin docs through their normal workflow |

The existing plugin fragment build must regenerate `main.js`; generated entrypoints should not be hand edited. Follow the repository's build/test/docs checks and required `bob plugins sync` deployment workflow during implementation. Chez-moi deployment must follow that repository's apply-after-commit rule. Deploy support before applying configuration, since old clients reject the new mapping values and unknown `prose` cabinet key while retaining valid siblings. That is a tolerable closed fallback, not a reason to call old clients feature-complete.

Focused baseline verification during research:

```text
node --test scripts/test-ledger-tools-cabinet-defaults.cjs \
  scripts/test-ledger-tools-nav-groups-tree.cjs
35 passed, 0 failed
```

This verifies the inspected baseline only. No prototype UI or new implementation was tested.

Implementation acceptance should cover meaningful behavior:

- Inclusive boundaries: 0, 1, N, N+1; unknown → known; invalid values; all precedence rungs; threshold false never falling through to `open`.
- Five notebooks plus a project grouping label still counts five; six nested notebook members counts six. Similar member-versus-group cases for Records and Albums; all project partitions count once.
- Manual open and close win across repaint, data arrival, threshold crossing, pane changes, rename, and configuration edits. Automatic state is not mistaken for a manual choice.
- Prose membership: legacy article, immediate versus grandchild, two identical basenames in different folders, aliases/fragments, missing/list/self/cyclic parent, excluded directories, empty families, reparenting, type changes, title changes, and warm-index completion.
- Live Preview and Reading agree; keyboard picks remain semantic; the rail remains last. Existing catalog fingerprints, source fallback, Find/heading reveal, and failure recovery continue to work.
- Passive paint/count/toggle paths neither write vault bytes nor spawn Bob. A closed large cabinet remains lazy. Warm parent lookups do not rescan the vault per card.
- Visual check of a parent with several small cabinets and a prose parent with both Prose and Outline, including narrow width, long titles, keyboard focus, and asynchronous refresh.

Reuse existing accessible disclosure controls. W3C's accordion pattern specifies header buttons, Enter/Space activation, `aria-expanded`, and `aria-controls`; the new provider should inherit these rather than invent a second control pattern. Ensure hidden content stays outside the usable tab sequence and automatic updates never strand focus. [W3C Accordion Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/accordion/)

## Source anchors and limits

These sources were read directly in the opened checkouts, not fetched from repository web pages. The relevant memory decisions were read through audited `sase memory read` calls. No peer report was read.

- **S1 — configuration:** bob-plugins `plugins/bob-ledger-tools/src/240wn-plugin-cabinet-defaults.js`, especially `loadPropertyCardCabinetDefaults` and `propertyCardCabinetConfiguredOpen`; `scripts/test-ledger-tools-cabinet-defaults.cjs`.
- **S2 — state/kinds:** bob-plugins `240wa-plugin-cabinet-model.js`, `240wb-plugin-cabinet-state.js`, and `240p-plugin-property-card-foot-state.js` under the same source directory.
- **S3 — providers/rendering:** bob-plugins `240wc-plugin-cabinet-providers.js` and `240wl-plugin-cabinet-stack.js`; particularly `propertyCardCabinetBuildProviderPanel` and `propertyCardCabinetProviderBody`.
- **S4 — separate fold owners:** bob-plugins `249n-plugin-prose-note-card-host.js`, `241v-plugin-album-header.js`, and `248c-plugin-bank-setup-hosts.js`.
- **S5 — collection counters:** bob-plugins `241al-plugin-cabinet-host-catalogs.js`, particularly `propertyCardCabinetHostSourceCounts`, `propertyCardCabinetHostReportTally`, and `propertyCardCabinetHostApply`.
- **S6 — Records/Outline:** bob-plugins `241tb-plugin-cabinet-records.js` and `249p-plugin-prose-note-card-outline.js`; the latter already exposes section-array length from a cached outline.
- **S7 — parent index:** bob-plugins `296h-plugin-nav-groups-tree-model.js`, `296ha-plugin-nav-groups-tree-answer.js`, `296i-plugin-nav-groups-tree-index.js`, `296k-plugin-tree-walk-rail.js`, and `scripts/test-ledger-tools-nav-groups-tree.cjs`.
- **S8 — persisted note semantics:** bob-cli `docs/notebooks.md` (catalog scope and ownership), `docs/prose.md` (Terms, X2/X3 extraction, I3/I5 inline prerequisites), and `src/native/prose/vault.rs`.
- **S9 — cabinet documentation:** bob-plugins `docs/cabinets.md`; bob-cli `docs/reference/plugins/cabinets.md` and `docs/reference/configuration.md`.
- **S10 — personal configuration:** chezmoi `home/dot_config/bob/config.yml`, cabinet block around line 237.

The report's numeric defaults and initial-state policy are recommendations, not existing guarantees. Source inspection and local read-only reports cannot establish Bryan's preferred screen density, cross-device vault freshness, or runtime performance of code that has not yet been implemented. Existing tests passed, but no Obsidian screenshot or end-to-end interaction was taken for this research.

## Recommended solution

Proceed with **`open_up_to: N` for collection cabinets**, an explicit member-count contract, and **session-stable automatic initialization beneath manual choices**. Put a five-item default on Areas, Projects, Notebooks, Albums, Records, and Prose in chezmoi; preserve Schema's existing open override and keep utility surfaces closed by default. Build Prose as a direct-child directory over the existing fresh tree index, available on existing card hosts, with no generated catalog and no absorption of authored stubs.

The justified requirement adjustments are: interpret the threshold as an initial default rather than continuous enforcement; exclude container/group rows from cardinality; scope the first conditional feature to actual collections; make prose children immediate, path-resolved children; and preserve authored Markdown without introducing a new persisted catalog. These changes keep the useful part of the proposal—small collections visible with less effort—while making its behavior predictable and its implementation fit the architecture already in place.
