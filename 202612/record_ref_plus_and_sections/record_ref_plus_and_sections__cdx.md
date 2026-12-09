# Record links in capture: use `+`, keep `#` for sections

Independent research by **cdx**, 2026-12-09. This report critiques `bead:bob-cli-w9` and `plan:202612/record_links.md`; it does not consult any other report or findings from the `research.6d` swarm.

**Recommendation:** keep the record-link feature, use **`+stem`** for a same-album record reference and **`,` as its typing alias**, and give **`#` / `/` an explicit record-section selector contract**. Store ordinary titled wikilinks. Preserve the Links cabinet, with corrections to its empty-state and cache rules. This requires a replacement design, not a mechanical `#` → `+` substitution.

This is a research deliverable for the lead’s synthesis. I have not created a competing successor epic or changed the old epic’s lifecycle. The lead should create one successor after synthesis, link it with the native `supersedes` relation, and close `bob-cli-w9` and its unfinished descendants as **superseded**, using the procedure below. At inspection, the old epic and its five phases were still `in_progress` despite the agents having been killed.

## Evidence and limits

I read the stopped epic and its approved plan through audited SASE commands, consulted the decisions roster and relevant decision/glossary strands, inspected the CLI, Mac, and plugin source, and ran isolated read-only CLI probes against a temporary synthetic vault. I did not inspect peers’ reports, their chats, other workspaces, or the live vault.

Source revisions:

| Repository | Inspected revision |
| --- | --- |
| bob-cli | `c3340e0440c9f59d93f4f09ddb7b52497025c0a4` |
| bob-mac-capture | `1c3bfbaf310f2bf32b00c520f07ad144f8a2ca3f` |
| bob-plugins | `a20290fe4e5f59af9591379ffff58de5bf8c6ce1` |

The installed executable identified itself as `bob 0.8.0`, and its parse responses reported grammar **43**, matching the source’s grammar revision. Its exact build SHA was not established; the experiments are labeled executable observations, supported separately by source inspection. No performance benchmark, Mac UI test, new-feature implementation, or fresh vault link census was performed. The old plan’s “161 links in 66 of 74 zettels” is prior-plan evidence, not my measurement.

### What the probes found

The fixture defined an `ideas` album, record `alpha`, and existing `## Notes` and `## Evidence` sections. Commands used explicit `BOB_DIR`, `BOB_CONFIG_FILE`, and `BOB_NOW`, plus `capture-parse`, `capture-complete`, `capture-rewrite`, and `capture --dry-run`; no capture commit ran. Temporary files were removed afterward.

| Input or action | Observed result on grammar 43 |
| --- | --- |
| `@ideas/alpha` followed by `- **Evidence**` and nested `- New evidence.` | Dry-run appends the bullet to existing `## Evidence`; no duplicate heading. |
| Same draft using `- #Evidence` | Dry-run writes a literal `#Evidence` bullet and its child under `## Notes`; it does **not** select the existing H2. |
| Completion at `@ideas/alpha` / `- #Evidence` or bare `- #` | Context is `drawer`. Thus a generic completion context is not proof that record commit semantics match it. |
| `@ideas/alpha` / `- See +beta.` | `record_marker_unsupported`; current record parsing treats this as a task marker. |
| `@ideas/alpha` / `- See ,`, then rewrite | Produces `- See +`, with alias id `parent_task`. |
| Completion at that resulting `- See +` | Context is **`task_parent`**, not a record picker. |
| `@ideas/alpha` / `- /`, then rewrite | Produces `- #`, alias id `hash_menu`. |
| `@ideas/alpha` / `- C++ is useful.` | Valid record update. |
| `@ideas/alpha` / `- Improved by +5.` | Currently refuses as an unsupported task marker. |
| `@ideas/alpha` / `- See +beta,`, then rewrite | Unchanged; the comma did not start another picker in this probe. Preserve that property. |

The H2 distinction matters. A Task Drawer is a bold child container; a record’s equivalent capture group writes an H2. The user’s expectation is a good requirement, but the shorthand is not fully implemented for records today. The successor must establish that behavior explicitly. [Record capture docs](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/docs/capture.md#record-notes), [record group parser](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/src/native/capture_language/record.rs#L869), [section writer](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/src/native/records/render.rs#L1578).

## Is the feature worth building?

Yes. It improves two separate operations: writing a reference without remembering a folder path, and seeing related records without reading every source note. The cabinet can show existing authored links before the new shorthand ships. Keeping those independently deliverable was a strong part of the old plan.

Keep the storage model ordinary. `+beta` should write `[[ideas/beta|Beta]]`; the cabinet should derive relationships from those links. There is no need for a new persistent edge database, reciprocal source edits, or a record-specific link syntax on disk. Obsidian already supports vault-root folder paths, display text after `|`, and optional automatic link updates on rename. Rename behavior depends on that setting; it is not an unconditional guarantee. [Obsidian internal links](https://obsidian.md/help/links).

The cost is another contextual capture operator. That is justified only if the context is visible, the picker is fast, and preview and commit agree. A shorter input that sometimes opens a task picker or files under the wrong heading is worse than typing `[[`.

The strongest simpler alternative is to improve `[[` completion with same-album ranking and ship only the cabinet. That avoids a new strict token grammar and remains the fallback if the alias cannot meet latency or correctness requirements. I prefer `+` here because the requested single-key entry is useful and the existing comma-to-plus habit can transfer. Keep `[[` available for cross-album links, unusual filenames, heading/block links, and deliberately authored links outside the shorthand’s scope.

## Why `+` wins

There is no unused punctuation character with perfect semantics. Judge collisions by **where they occur**, not by whether a symbol appears anywhere in the grammar.

| Candidate | Benefit | Collision or cost | Verdict |
| --- | --- | --- | --- |
| **`+`** | Already has the easy `,` alias; reads reasonably as adding a connection; does not create an Obsidian tag. | Parent Task selectors, session adjustments, arithmetic, and `C++`. Needs record-owned parsing and literal guards. | **Best fit.** Contexts can be kept separate. |
| `#` | Familiar, already has `/` alias. | Bullet-start drawers/sections, task types, `#hide`, clock tags, and native tags all overlap this proposal. | Reject. It consumes the symbol the user needs for section placement. |
| `@` | Familiar mention convention. | Already owns routes, record create/update targets, and global destinations. | Reject: an especially important existing boundary. |
| `~` | Already means a relationship in task capture. | Would import task relation/direction expectations and the `=` alias; also used in time syntax. | Plausible runner-up, but more semantic confusion. |
| `&` | Suggests association. | Means Depends On, with another established alias. | Reject: sibling links are not dependencies. |
| `:` or `^` | Existing selectors. | Task links, task IDs, block IDs, and emoji/prose collisions. | No advantage over `+`. |
| `!`, `*`, `%` | Visually prominent. | Embeds/task completion, Blocks/Work Log, and directives respectively. | Wrong existing meaning. |
| `$`, `?`, `>` | Some are less occupied in this exact position. | Money, ordinary questions, blockquotes, or awkward new habits; none has an established matching alias. | No compensating benefit. |
| `,` as canonical syntax | No Shift. | Ordinary punctuation; would make pasted commas meaningful. | Use only as a typing alias. |
| `[[` | Familiar and expressive; already canonical. | Two characters and a larger selection scope. | Keep as the universal escape hatch and simpler alternative. |

`#word` has a native tagging meaning and slash-separated nested tags in Obsidian, while entirely numeric tags are invalid. Those facts drove several special cases in the old plan. They do not justify the same cases for `+`. [Obsidian tags](https://obsidian.md/help/tags).

A `+` followed by whitespace can also be a Markdown bullet marker. That does not make glued `+stem` unusable: distinguish `+ item` from `+stem`, and let the capture draft parser own the outer `- ` bullet first. [CommonMark list items](https://spec.commonmark.org/0.31.2/#list-items).

This is an engineering judgment based on current grammar and typing conventions, not a claim from a comparative usability study.

## Recommended capture contract

The teachable rule is: **`#` chooses a section; `+` links a sibling; `@` chooses the destination.** In the Mac editor, `/`, `,`, and the existing route alias provide convenient entry. Aliases remain typing operations, not CLI/paste syntax.

Example of the intended completed draft:

```text
@ideas/alpha
- #Evidence
  - Complements +beta.
```

After section-picker acceptance, the section header should be the existing canonical `- **Evidence**` form. The parsed shorthand itself should have equivalent placement semantics, so a typed/pasted complete selector cannot quietly become prose. The resulting record content is:

```markdown
## Evidence
- Complements [[ideas/beta|Beta]].
```

An album with dated notes adds its normal write-minute stamp; the example omits it for clarity.

### Reference scope and resolution

- Recognize `+stem` only in authored **record-note prose**: the update parent’s note text, ordinary first-level and nested note bullets, and notes inside H2 groups.
- Do not resolve it in create titles, section titles, `key:: value` fields, code, comments, wikilinks, Markdown link destinations, autolinks, or URLs. Field values remain opaque to this grammar. Ref-like tokens in create/section titles should produce a clear placement refusal and an escape rewrite; code and explicitly escaped text stay literal.
- A valid record item owns completion and rewrite before generic task selectors. A broken claimed album route stays an album error; it must not fall through to `task_parent`. Scope each item independently in a mixed bulk draft.
- Typed or pasted complete shorthand is supported. A pasted comma is just a comma. No global find/replace of `+` or `,`.
- Match an exact stem in the item’s album using the catalog’s existing case-folded identity rules; ambiguous identities refuse. Completion can search title and aliases, but commit must never resolve a prefix/fuzzy/title match by guessing.
- Preserve the existing catalog’s conservative ambiguity behavior rather than introducing the old plan’s “exact-case wins among case-fold duplicates.” `FolderIndex::lookup_stem` currently returns `Ambiguous` for multiple folded matches. Case-sensitive exceptions add portability and identity complexity without helping ordinary use. [Catalog lookup](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/src/native/records/catalog.rs#L190).
- Unknown shorthand and self-reference refuse with a precise span, useful explicit fixes, and “Keep as text.” Never create a target or redirect to a similar record automatically. Preserve ordinary manually authored wikilinks; this is a shorthand restriction, not a vault-wide ban on self-links.
- Resolve all targets before installing any writes. Revalidate canonical target identity and membership at commit, including a target removed or renamed since completion. A stale menu row is not authorization to write a dangling or different link.
- Keep same-album scope. Do not add forward references to records created elsewhere in the same draft in this iteration. Both remain available through explicit ordinary links where appropriate.

### Token boundaries: do not copy the old tag lexer blindly

Define a conservative shorthand alphabet separately from the much broader route-stem predicate. Recommend Unicode letters/numbers plus `_` and `-`, with at least one letter or underscore. Thus `+beta`, `+2fa`, and `+some_record` qualify; purely numerical/operator expressions do not. Filenames outside this set use `[[`.

Start a token at note-text start, whitespace, or a supported opening delimiter. Keep adjacent-word plus signs literal. Preserve punctuation in `(see +beta).` and `+beta's`. Do not partially link an unsupported path/identifier such as `+beta/child` or `+beta.v2`; refuse the whole ref-like expression and offer ordinary wikilink/text alternatives. A final period is punctuation; a period continuing an identifier is not. The same scanner must define completion ranges and commit expansion.

Explicit literal cases: `C++`, `a+b`, `Ctrl+C`, `A+`, `++x`, `+ 5`, `+5`, `+1.5`, and `+1-2`. **Adjustment:** allowing the signed numeric cases as literal record prose improves on today’s broad unsupported-marker refusal. Their meaning must never change merely because a numeric record gets created later. A record named `123` remains reachable with `[[ideas/123]]`.

An explicit escape such as `\+beta` stays text. Protect balanced and unclosed code spans, escaped markers, `%%…%%`, HTML comments, links, and URL content using the existing shared lexical protection machinery. Specify behavior for incomplete and unsupported tokens as well as successful ones; do not let an incomplete record ref revive task parsing.

### H2 section selection is a real requirement

Implement a record-specific section selection path, backed by the same named-group writer as `- **Evidence**`. Offer the existing record’s eligible H2s in document order and valid sections staged earlier in the item/draft where the writer supports them. Creates can select or create named groups. Preserve authored heading case and the existing writer’s normalization policy.

A first-level `- #Evidence` is a section selector, with notes beneath it. `- /` opens the same picker while typing. Explicit whole-bold headers keep working. A childless section selector remains incomplete/refused rather than creating an empty section. Unknown selections can offer an explicit create choice, following the existing section/drawer convention; do not fuzzy-select a different H2.

Exact `#hide` on a note bullet and its subtree must retain their current hiding semantics. If an H2 is literally named `hide`, select it through an unambiguous quoted selector or the bold form; test this collision explicitly. Other `#` positions retain their existing semantics instead of becoming record links. Do not gratuitously relax existing task-marker refusals.

Duplicate normalized H2 names should be refused when selection cannot identify one destination. The current writer finds the first matching H2, so a new selector cannot promise unambiguous destination choice without a guard. This is a narrow selector-safety requirement, not a request for a global section cleanup. [Section matching implementation](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/src/native/records/render.rs#L1578).

### Completion, alias, and client behavior

Add `record_ref` completion with an album-labelled header, title/status rows, and a dim `+stem`. Keep explicit selection and no auto-apply, even for one match. Preserve the old approved choice that acceptance inserts compact **`+stem`**, with the canonical link shown in preview. Inserting the full wikilink is a reasonable future alternative if draft readability or target renames prove troublesome; it is not necessary for this replacement.

Implement comma eligibility by asking whether the swapped `+` produces the authoritative **record_ref** context. Keep ordinary `parent_task` behavior for task items. Use distinct alias metadata for the record action so the typing tip says “link a record,” not “choose a parent task.” Current code calls generic completion and only recognizes `Task`/`TaskParent`; widening that match without making the context record-aware would preserve the underlying defect. [Comma rewrite](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/src/native/capture_language/rewrite.rs#L1674).

Do not add automatic comma-separated reference lists. In `+beta,` the comma is punctuation; a second reference begins after a space. `hello,` and commas inside fields, code, or existing links remain untouched. Undo restores the original typed key. Space/Escape on an untouched empty alias picker should restore a literal comma; accept and submit must not happen on the same Return. Test rapid typing, moving the caret, Unicode byte ranges, paste, timeout, and stale responses.

Mac must remain a thin client. Its current `recordTarget` row is reusable visually, but its accessibility hint says “Updates this existing record,” so a new context must say that it inserts a link. The unknown-context fallback renders a neutral row; this only proves a rendering path exists, not that selection, alias restoration, held keys, and submit are safe under version skew. The inspected opener-restoration table also does not include comma, so do not assume comma inherits every slash/equal escape gesture. [Row presentation](https://github.com/bobs-org/bob-mac-capture/blob/1c3bfbaf310f2bf32b00c520f07ad144f8a2ca3f/Sources/CaptureCore/CompletionRowContent.swift#L1298), [alias restoration](https://github.com/bobs-org/bob-mac-capture/blob/1c3bfbaf310f2bf32b00c520f07ad144f8a2ca3f/Sources/BobMacCapture/CapturePanelModel.swift#L25111).

## Critique of the remaining old plan

**Keep the derived Links cabinet and ordinary-link graph.** Same-album canonical records, separate outgoing/incoming lanes, deduplication per neighbour per direction, and exclusion of generated walk links, album indexes, track projections, and self-links are sensible. Count authored links to a walk neighbour; exclude only the generated occurrence. Embeds contribute one edge without recursive traversal. Heading/block links resolve to their containing record. Source identity should use the existing plugin identity model, not a folder-prefix approximation. [Record identity](https://github.com/bobs-org/bob-plugins/blob/a20290fe4e5f59af9591379ffff58de5bf8c6ce1/plugins/bob-ledger-tools/src/242ia-plugin-record-sheet-identity.js#L87).

**Fix the zero-visible-link contradiction.** The old plan hides the cabinet when displayed link count is zero, yet also promises hidden-link reveal and broken-link surfacing. A record with only hidden links or only broken links needs a cabinet to expose those controls. Suppress it only when visible, hidden, and broken sets are all empty and the state is known. Keep hidden snippet text out of the default display. Distinguish unavailable/cold state from known empty; retain the last valid view while refreshing.

**Strengthen invalidation.** Membership fingerprints alone cannot detect a new body link between existing members. Key or invalidate the model with source-link/content revisions, metadata resolution changes, membership changes, and visibility changes. Replacing an edge must remove the old outgoing/incoming contribution before adding the new one. Rename, delete, parent/type change, and previously unresolved target creation all need explicit cases.

**A per-process catalog is not a warm typing cache.** `RecordCatalog` memoizes per invocation, but `load_folder` enumerates candidates and `index_file` reads frontmatter. A fresh subprocess can repeat that work for every keystroke. Require validated warm snapshots or incremental cache behavior for the new menu; “we already loaded FolderIndex” is not a performance proof. Cold initialization may scale with the album; warm query keystrokes should not reread every record. [Catalog load](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/src/native/records/catalog.rs#L739), [frontmatter reads](https://github.com/bobs-org/bob-cli/blob/c3340e0440c9f59d93f4f09ddb7b52497025c0a4/src/native/records/catalog.rs#L861).

**Keep presentation extras subordinate to correctness.** The old plan added snippets, mention jumps, broken-link diagnostics, group chips, counts, dates, and an already-linked badge. The cabinet’s essential value is reliable directions and navigable rows. Retain these extras if they fit existing infrastructure, but lazy-load snippets only for visible rows and never make body reads part of ordinary completion. If sequencing needs simplification, prioritize basic correct rows, record syntax, and H2 placement before decorative metadata. Preserve the previous hidden-link choice and configurable open threshold; these do not need relitigation merely because the sigil changes.

**Retain the record footer rename to “Walk.”** It distinguishes sequential album navigation from authored links without changing keys. Record foot hosting still needs implementation: the inspected source provides a Properties foot, not an existing extra-cabinet stack ready to use. [Record foot adapter](https://github.com/bobs-org/bob-plugins/blob/a20290fe4e5f59af9591379ffff58de5bf8c6ce1/plugins/bob-ledger-tools/src/242kc-plugin-record-sheet-foot.js).

**Do not hardcode grammar 44 into a restarted epic.** Grammar is 43 in this checkout, but other work can land first. Bump from the actual base at implementation time and mark CLI/JSON contract breaks with `!`; do not edit release versions or CHANGELOG. Verify old/new app and CLI combinations before enabling the typing path. A new context is additive JSON, but a contextual meaning change and enum-dependent client behavior still deserve compatibility tests.

## Explicit adjustments to the stopped plan

| Adjustment | Reason |
| --- | --- |
| `#stem` / `/` references → **`+stem` / `,`** references. | Preserve section/drawer meaning and native tag behavior. |
| Add complete record **H2 selector** semantics for `#` / `/`. | The user asks for this; observed completion and writing currently disagree. |
| Remove the record-ref menu’s `#hide` utility row and all clock-tag/nested-tag/all-digit-tag policies. | Those were artifacts of selecting `#`; `#hide` belongs to existing note semantics, not the new link menu. |
| Keep unknown ref refusal, but apply it only to explicitly defined `+` tokens. | Prevent silent typos without turning arithmetic or `C++` into links. |
| Numeric/operator-only plus tokens stay literal irrespective of catalog contents. | Avoid data-dependent prose interpretation; intentionally improve today’s broad refusal. |
| Preserve case-fold ambiguity refusal rather than exact-case tie-breaking. | Reuse existing identity semantics and avoid platform-sensitive choices. |
| Keep compact stem insertion, canonical storage, explicit selection, and same-album scope. | These were useful settled requirements, unaffected by the collision. |
| Show hidden-only/broken-only cabinets; separate unknown from empty. | Otherwise promised reveal and repair paths disappear. |
| Require content-aware invalidation and warm typing behavior. | Membership/per-invocation caching alone cannot deliver freshness or latency. |
| Expand compatibility/alias tests and choose the next actual grammar revision. | A symbol change crosses parser, completion, rewrite, and Mac input state. |

## Acceptance evidence the successor should require

Use one fixture matrix across parser, completion, rewrite, preview, and commit. Test the behavior at the boundaries, not merely the new enum value.

1. **Placement and links together:** `- #Evidence` with a nested `+beta` writes exactly one new note in `## Evidence` and exactly one titled wikilink; bold and shorthand section forms agree. New/existing/duplicate headings, empty selectors, and `#hide` collisions are covered.
2. **Context isolation:** same draft includes record A, record B from another album, and an ordinary task. `+` resolves against the right album only; task `+`, attached `@route+id`, `#type`, session operators, and their aliases remain correct. Invalid record schemas never open task pickers.
3. **Literal/protected matrix:** code/comments/URLs/fields, escaped plus, `C++`, arithmetic, terminal punctuation, apostrophes, Unicode, unusual filename fallbacks, and malformed glued paths.
4. **Resolution and transactions:** unknown/self/ambiguous refs refuse without any partial writes; deleted/renamed/reparented targets and changed source/album preimages are handled. Dry-run and commit produce identical planned bytes for the same validated snapshot.
5. **Input state:** comma aliases only at eligible positions; bare plus has no auto-selected row; acceptance never submits; Undo, empty-picker Space/Escape, paste, fast input, timeouts, and stale responses work on Mac. Old/new CLI/app combinations are exercised, not inferred from decoding alone.
6. **Cabinet model:** directed dedupe, mutual rows, heading/block links, embeds, generated-occurrence exclusion, authored neighbour links, property-link exclusions, hidden subtree rules, broken-only/hidden-only visibility, and edits/renames/deletes without membership changes.
7. **Performance:** measure both new record lanes and unchanged task lanes, warm and cold. Apply `decisions:capture-keystrokes-have-latency-budgets`: menu keystroke p95 ≤ 50 ms, first picker open ≤ 100 ms, local filter ≤ 16 ms, settled preview ≤ 150 ms; >20% regression blocks landing without an explicit revised decision. Include file-open/scaling counters and bounded payloads. Athena measurements do not substitute for Mac p95.
8. **Delivery:** use existing Rust and plugin suites, rebuild plugin fragments, run docs checks and `bob plugins sync` when plugins change. Compile Swift; require the Mac repo’s portable checks, macOS pre-landing gate, and exact-SHA macOS CI watch after every push. Do not close Mac work on unverified builds.

This report only performed the baseline synthetic probes described above; these are requirements for the implementation, not checks already passed.

## Successor epic and closure procedure

The lead should author a fresh plan through `/sase_plan` after synthesizing the independent reports. Suggested title: **Record links with `+` references and `#` section routing**. Preserve the independently deliverable plugin index/cabinet work, add record-section semantics explicitly, and sequence CLI grammar/completion/rewrite before the Mac integration that consumes them. Inspect available committed work from the stopped epic before reimplementing it; killing agents does not prove their work was absent or safe to reuse. Do not auto-resume the old epic with `sase bead work bob-cli-w9`.

Governing decisions to carry forward are `decisions:capture-sigils-say-where-what-how`, `decisions:capture-bullets-mirror-the-task-block`, `decisions:drawers-keep-their-names`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, and the old plan’s applicable cabinet/album/release decisions. The replacement adds a record-specific `+` meaning and record section shorthand; it should not claim the old `#`-as-reference decision is still its design.

If the successor changes memory, it needs its own properly scoped memory decisions under `/sase_memory_write`; the old plan’s accepted memory option is not blanket authorization for this research turn or an unrelated new plan. This report changes no memory.

After a real successor plan and bead exist, the lead can perform the following operations. Replace the placeholders with the actual canonical refs and IDs; these are **templates, not commands already executed**:

```sh
sase artifact link add bead:<new-epic-id> supersedes bead:bob-cli-w9 \
  "Replaces hash record refs with plus refs and explicit record H2 routing"

sase artifact link add plan:<new-plan-path> supersedes plan:202612/record_links.md \
  "Preserves the link feature while replacing its conflicting capture grammar"

sase bead note bob-cli-w9 \
  "SUPERSEDED BY bead:<new-epic-id> (plan:<new-plan-path>): use + and comma for record refs; preserve # and slash for record sections. Do not resume this epic."

sase bead note <new-epic-id> \
  "SUPERSEDES bead:bob-cli-w9 and plan:202612/record_links.md; reuse only reviewed work consistent with the replacement contract."

sase bead close bob-cli-w9 --force --resolution superseded \
  --reason "Replaced by <new-epic-id>; the user stopped the original agents because # conflicts with capture section selection."

sase bead read bob-cli-w9 <new-epic-id> \
  -r "Verify old epic closure and replacement identity"
```

The typed artifact relation supplies the inverse **superseded-by** link automatically. A `depends-on` edge is the wrong relation: a replacement should not wait for obsolete work to finish. Closing normally does not cascade; `--force` is deliberate here because the old epic has unfinished phases, and it requires a non-`done` resolution and a reason. The user explicitly requested closure, so this is a supersession operation, not a claim that the old implementation completed. Check that all unfinished descendants are closed and that historical completed work remains accurately recorded.

The usual memory rule leaves parent epic closure to its land agent; this explicit user-requested retirement is a separate operation. There is no need to ask the user to repeat that authorization. One lead should make these shared mutations after synthesis, preventing four independent researchers from creating four successor epics or racing to close the same tree.

## Recommended solution

**Build the feature with `+stem` and the `,` typing alias. Reserve `#` / `/` for record H2 placement, keep ordinary wikilinks as storage and fallback, and make record context authoritative across parsing, completion, rewrite, preview, and commit.** Preserve the Links cabinet, correcting its hidden/broken-only visibility and content invalidation. Replace the stopped epic with one linked successor and close `bob-cli-w9` as superseded once that successor exists. The feature is worthwhile; the larger improvement is eliminating disagreement between what capture offers and what it writes.
