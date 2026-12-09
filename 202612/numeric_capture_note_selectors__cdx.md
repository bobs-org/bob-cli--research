# Numeric capture pickers for albums, notebooks, and prose

Independent research by **cdx**, 2026-12-09, for `bob.md#^album-nbook-prose-file-cmpl`.

This report evaluates the requested feature; it does not implement it or mark the vault task complete. No other researcher's report, findings, or transcript was consulted. Recommendations below are proposals, not changes to accepted decisions.

## Finding

**Implement the feature, with explicit semantics for selection, matching, and incomplete drafts.** Configurable type-scoped pickers solve a real discovery problem and fit the existing capture interface. Automatic substring expansion can be useful for Bryan's vault, but it must be a separate opt-in behavior with backend-proved uniqueness and native undo. It cannot safely be implemented as three Swift filters over the current route menu.

The most consequential adjustment is that a file selection should insert the existing capture form appropriate to its type: `@album/`, `@notebook`, or `@prose#`. The numeric selector is temporary editor input, never a destination that execution guesses or creates.

## What the task actually asks

I read the task through `bob query`, verified its `blockId` is `album-nbook-prose-file-cmpl`, and inspected its children. The task requests:

- A Bob configuration mapping numbers to file types; Bryan wants `1 → album`, `2 → notebook`, `3 → prose`.
- Completion menus triggered by `@1`, `@2`, and `@3`, each containing only its associated type.
- Separately configurable expansion as soon as the typed query uniquely identifies a file, including middle-character matches.
- Enabling that behavior in Bryan's chezmoi-managed Bob configuration.
- The example `.1z` and `@1sa` both expanding to **`@sase_blog_zettel/`**.

The stated goal is faster expansion in the capture panel. The task does not specify prose's output form, substring versus fuzzy matching, candidate eligibility, numeric-route conflicts, behavior before selection, or undo semantics. Those gaps matter more than the menu's appearance.

## Evidence and present behavior

### Current vault inventory

A read-only Dataview query for exact note types returned 8 albums, 39 notebooks, and 3 prose notes, with no legacy article-typed notes. Of these, 8 albums, 38 notebooks, and 2 prose notes are at the vault root. These are metadata counts, not a claim that every note passes all capture eligibility checks. Subdirectory notes need separate treatment because ordinary capture routes are root stems.

Among the eight root album stems:

| Query | Matches |
| --- | --- |
| `s` | `adventures`, `movies`, `podcasts`, `sase_blog_zettel`, `subscriptions` |
| `sa` | `sase_blog_zettel` |
| `z` | `sase_blog_zettel` |

Thus the example works under case-insensitive contiguous substring matching of stems, without fuzzy scoring or title matching.

Substring matching is not uniformly faster. In this inventory, six albums have a unique one-character **prefix**, but only three have a unique one-character **substring**. For notebooks, 29 of 38 have a shortest unique substring of two characters, four need three, one needs one, and four have no unique substring at all: `dog`, `meet`, `vim`, and `vim_plugins`. Their entire stems occur inside other notebook stems. These calculations are over root stems only; they are not latency or usability measurements.

This argues for retaining manual selection and exact-match ranking. It also argues against promising that every file will get a one-key accelerator. A vocabulary that changes over time cannot provide permanent inferred shortcuts.

### Code and read-only probes

I inspected bob-cli at `cb89a291255002e3daa0414db8def628979c4e61`, Bob Mac Capture at `da24d7626effa03bde620ebb92549e4e2a887c21`, and chezmoi at `4f1a262678ff3dd3b6c10955b95f7d17fc5cbb65`. The installed `bob` reports version `0.8.0` and its parse response reports grammar 43; the inspected checkout documents grammar 44. Runtime observations below are therefore **installed-build probes**, supported where indicated by current source, not tests of a freshly built checkout.

Synthetic vault probes used isolated temporary directories, `BOB_DIR`, `BOB_CONFIG_FILE`, JSON completion/parse/rewrite calls, and `capture --dry-run`. Temporary files were removed; no capture was committed.

| Probe | Observed result | Consequence |
| --- | --- | --- |
| `capture-complete '@1'` / `'@1sa'` | Ordinary `route` field, no matches | Numeric type filtering does not exist. |
| `capture-complete '@sa'` with an album | `kind: record`, replacement `sase_blog_zettel/ ` | Ordinary album-route completion includes a trailing space and a create-field continuation. |
| `capture-complete '@garden'` with a notebook | Notebook row with title, summary, owner, breadcrumb | Reuse existing notebook semantics and presentation data. |
| `capture-complete '@essay'` with a prose note | No candidates | Prose needs discovery support, not just another menu filter. |
| `capture-parse '@1'` | `note_pull`, route `1` | The empty numeric opener already has another parse meaning. |
| `capture --dry-run '@1sa test'` | Task creation in `1sa.md` | An unresolved selector must not fall through to an ordinary route. The hypothetical file was not created. |
| `capture --dry-run '@essay new thought'` | Task appended to the prose note | Inserting bare `@prose` would advertise the wrong writing mode. |
| `capture --dry-run '@essay#Ideas new thought'` | Plain bullet inserted under `## 1. Ideas` | Existing prose section capture is sufficient; a new prose writer is unnecessary. |
| `capture-rewrite '.'` | Rewrites to `@` | The normal typed-dot alias already supplies the first step of `.1z`. |
| `capture-rewrite '.1z'` in one call | Unchanged | Typing and pasting the example are different; rapid keystrokes require an integration test. |

Current source corroborates the architecture:

- `capture_complete/candidates.rs::route_candidates` uses the notebook-inclusive capture-target scanner. Ranking is canonical prefix, project alias, then substring. `record_aware_route_candidate` adds the album route's space and next-field continuation.
- `capture_targets.rs` explicitly separates task-only discovery from notebook-inclusive discovery. Its target kinds are inbox, area, project, record, notebook; prose is absent. Do not add prose to all consumers indiscriminately.
- `capture/sections.rs` already recognizes canonical prose and legacy article frontmatter and matches de-numbered headings. `docs/capture.md`, “Section bullets,” documents those writes.
- `docs/capture.md`, “Record notes,” says a bare `@eat/` opens the album's records in Mac Capture. A slash is therefore an intentional continuation, not cosmetic punctuation.
- `capture_complete/auto_apply.rs` currently proves unique **prefixes of configured task types**, checks parser safety, and offers a row index plus peel text/caret. It is not a general file-selection algorithm.
- `CaptureTypeExpansion.swift` explicitly whitelists `task_type`, `pomodoro_start_name`, and `pomodoro_past_name`. Simply adding `auto_apply` to a route response will not enable Mac expansion.
- `CapturePanelModel.swift` already guards live typed characters, draft/caret/generation identity, process identity, native undo, and suppression after peeling. Reuse this machinery rather than creating a parallel event-handling implementation.
- `home/dot_config/bob/config.yml` in chezmoi has `capture.type_leads`, clipboard history, and copy-template settings. It has no numeric note selectors. Type leads are not an existing user-configurable file expansion policy.

## Critique and alternatives

**Type-scoped selection is a good idea.** The root notebook vocabulary is large enough that a three-character family/query shortcut can eliminate substantial repeated typing. The numeric mnemonic is arbitrary but acceptable when explicitly configured for one user's muscle memory. The menu should label its scope visibly—Albums, Notebooks, or Prose—and show the canonical stem alongside title/summary so the inserted text is predictable.

**Automatic selection needs narrower semantics than “first unique match.”** A sole displayed row may be the result of truncation, filtering, a stale snapshot, an unreadable competing file, or ranking. None proves uniqueness. The backend must decide against the complete relevant candidate set before truncation. An exact or high-ranked match must not automatically beat another substring match.

**Substring matching has a real cost.** It satisfies `.1z`, but more competitors can make a formerly unique prefix ambiguous. Short names contained in longer names never become unique. That is a reason to retain explicit acceptance, not to invent confidence thresholds or silently change algorithms near an exact match.

**The feature should remain a completion affordance.** Turning `@1sa` into a persistent symbolic route would make saved drafts and scripts change meaning when files or configuration change. Expanding once to a canonical route avoids that. Direct execution should require selection first, even when the current inventory has one match.

| Alternative | Assessment |
| --- | --- |
| Three Swift-only filters | Reject: duplicates type classification/matching and leaves the backend able to execute unresolved input as a route. |
| Numeric rewrite to ordinary `@query` | Reject: loses type scope before selection and cannot express the prose continuation safely. |
| Prefix-only expansion | Predictable fallback, but does not satisfy `.1z`. Allow manual mode rather than silently weakening the requirement. |
| General fuzzy subsequence auto-expansion | Reject for this task: ranking is not a uniqueness proof; typo tolerance makes automatic edits harder to explain. |
| Explicit per-file aliases | Stable and useful for a few favorites, but creates a second maintenance vocabulary and does not solve discovery broadly. Reconsider if inferred shortcuts prove unstable. |
| Reuse `//` Go To Notes | Useful for opening files; it does not produce the requested capture destination. Keep navigation and capture selection distinct. |
| Type-scoped backend selector plus optional substring expansion | Recommended: preserves the requested gesture and existing writers while defining a clear safety boundary. |

External guidance supports separating a displayed suggestion from acceptance and preserving ordinary editing/escape behavior. The W3C combobox pattern distinguishes manual selection, automatic selection, and inline completion; none makes immediate irreversible acceptance mandatory. This is an interaction analogy for the native editor, not an instruction to add browser ARIA attributes to AppKit. [W3C Combobox Pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/)

## Proposed requirements, with adjustments called out

### 1. Explicit configuration, absent by default

A small per-key map is sufficient. Illustrative names, to finalize during implementation:

```yaml
capture:
  note_selectors:
    "1": {kind: album, auto_expand: unique_substring}
    "2": {kind: notebook, auto_expand: unique_substring}
    "3": {kind: prose, auto_expand: unique_substring}
```

Support single digit keys `1`–`9`; an absent map enables nothing. An entry without `auto_expand` defaults to manual selection. Use a small closed enum such as `off | unique_substring`, not an open expression language. Validate keys and kinds, normalize quoted/unquoted YAML digit keys deliberately, and report malformed entries without changing unrelated capture settings. Reject duplicate normalized keys explicitly.

**Adjustment:** do not hardwire the three associations or automatic expansion globally. Enable them in Bryan's managed configuration only after both backend and Mac support land. Source location is chezmoi's `home/dot_config/bob/config.yml`; deployment must follow that repo's apply instructions.

### 2. A temporary selector with a write-free unresolved state

Claim `@<configured digit><query>` at existing local route-completion positions. The digit chooses a family, the remaining token is the query. Bare `@1` opens a menu with an empty query and never auto-selects, even if only one album exists.

`capture-parse` should report the configured selector as incomplete, with a distinct need and a backend-authored selection hint. `capture --dry-run` and execution must refuse an unresolved selector without writes; never resolve it merely because it is unique. Completing the row replaces the whole selector with canonical text.

**Adjustment:** this is more than a completion-only change. Configured numeric prefixes are already legal route spellings and require a shared parser/execution guard. Inventory existing digit-prefixed routes before enabling the config. Document that enabling a key reserves its local `@digit...` spelling, with `--route` as the explicit canonical CLI escape hatch. Do not dynamically let an exact filename steal the selector based on vault contents. When configuration is absent, preserve existing behavior.

Keep v1 scoped to local unsuffixed route slots. Do not extend it to `@@`, transfer syntax, `&`/`~` references, `[[...]]`, or arbitrary prose. Within a claimed selector, unsupported suffixes must teach selection first rather than accidentally escape the guard. Code, escapes, quoted literals, and record field values retain their established protection.

### 3. Type-specific replacement and continuation

| Family | Canonical replacement | Next interaction |
| --- | --- | --- |
| Album | `@sase_blog_zettel/` | Keep the caret immediately after `/`; use the existing record picker. |
| Notebook | `@garden_notes` | Existing notebook capture; a typed `#`, `+`, or `^` continues through existing menus. |
| Prose | `@sase_blog_contents#` | Open existing section completion; accepted content uses section-bullet capture. |

**Adjustment:** preserve the album example exactly, including **no trailing space**. Do not blindly reuse the ordinary record route candidate's `".../ "` replacement or its next-missing-field continuation; that chooses the create-record workflow prematurely. Selecting a family/file is not permission to create a record or automatically accept the next picker.

**Adjustment:** prose selection inserts `#`, not a bare task route. The existing author-owned prose body is not reformatted or rewritten by selection. This proposal intentionally uses the already-supported bullet capture mode; it does not add paragraph capture or make prose a task residence. If free-form prose capture is desired, that is a separate writer contract.

### 4. A precise definition of unique

For v1, match case-insensitive **contiguous substrings of canonical root stems**. A prefix is naturally a substring. Rank exact stems first, then prefixes, then other substring matches, using deterministic order inside groups. Deduplicate by canonical note path before counting. Titles, summaries, and parent breadcrumbs are display information, not additional automatic-match keys.

**Adjustment:** “middle characters” means contiguous substrings, not fuzzy subsequences. Restricting v1 to stem matching makes the actual example work and avoids invisible title/alias collisions. Broader manual search can be considered later with an explicit matching contract.

An auto proposal requires a nonempty query, exactly one distinct matching eligible destination, a visible enabled row, and a complete healthy inventory. Count matching disabled/hidden competitors conservatively if they belong to the selector's inventory, but never auto-select them. Excluded archive/generated tiers are outside the live capture domain. An unreadable or incompletely classified inventory can still show known choices but must withhold auto-apply. Missing optional summaries should not make otherwise usable notes disappear.

A full exact stem that also occurs in another stem remains ambiguous for auto-apply. Tab or explicit row selection accepts it. This is essential for the four notebook counterexamples above.

**Adjustment:** restrict v1 to root files that existing capture syntax can address. Exclude records, tracks, archived notes, and arbitrary nested Markdown. Include `[[article]]` as prose through the existing canonical predicate. A filename/title containing “prose” is not type evidence; mixed or invalid type claims must not produce automatic destinations.

### 5. Reversible native application

Reuse the existing live-character intent and generation guards. Expansion is a native editor change, never a submit, open-file operation, or vault write. Keep normal manual acceptance when auto mode is off or ambiguous.

Require exact current draft, caret, completion generation, Bob identity, and applicable config/catalog generation. Never apply an old proposal after another keystroke, selection movement, paste, deletion, IME composition, undo, or programmatic rewrite. Cached rows may remain visible while refreshing, but a stale list cannot authorize automatic edits.

Command-Z restores the literal typed selector. Backspace immediately after expansion peels to Bob-authored selector text and reopens that scoped menu; neither undo nor peel immediately re-expands. Keep the existing protection against a Return already in flight submitting a just-expanded draft. Do not copy task-type lead insertion behavior into file selection.

**Adjustment:** do not copy Pomodoro suffix-letter absorption mechanically. A substring can occur in several places in one stem, and a letter after a notebook route can be content rather than the rest of a filename. V1 should use ordinary typing plus native undo, with clear expansion feedback; any optional overtype proposal must be unambiguous and authored by Bob. Test realistic fast typing before deciding whether a further overtype feature is justified.

`.1z` should work as the existing typed `.` → `@` alias followed by the selector. Do not promise paste-time expansion of `.1z`. Test both slow and rapid physical keystrokes, including when the alias response arrives after subsequent input; the existing rewrite lane and completion lane must not lose or duplicate characters.

## Implementation implications and validation

A cohesive backend selector path is preferable to adding prose to the global task-target enum. A dedicated completion context (for example `note_selector`) can reuse candidate presentation fields while identifying the configured key and selected note kind explicitly. It needs Bob-authored full-token replacement, final caret, continuation, and optional auto-apply/peel metadata. Stable note identity must be separate from its displayed title and capture action.

Reuse `frontmatter_is_prose`, notebook policy, album schema/route validation, and cached note facts. The `note_catalog` module has useful classification precedent but does not currently expose a prose kind, and its `scan` reads vault-wide prefixes. The notebook snapshot stores raw type names, but its current load still collects paths. **Neither function is automatically cheap enough just because it uses a cache.** Avoid invoking a whole-vault scan or album record counting on every selector character.

Use a narrow, versioned inventory of selectable root notes, refreshed from relevant creation/rename/type/config changes and existing cache invalidation. A warm query should filter that typed inventory; lazy record indexes load only after an album has been selected. The Mac can reuse Bob-authored pools for display, but backend auto-apply remains authoritative. The current Mac snapshot store has no route/selector pool and its keys do not include selector config generation; this needs explicit design and measurement, not an assumption that existing task pools cover it.

The current auto-apply safety check requires the before/after editor mode to be equal. That cannot be copied unchanged: completing an unresolved selector deliberately transitions into notebook, record, or section capture. Add a selector-specific proof that the canonical replacement resolves to the chosen destination/action and preserves all other draft bytes, with no new unrelated errors. Preserve the existing type-prefix rules unchanged.

Keep JSON additions optional where possible and test old/new client combinations. Older clients must degrade to no automatic expansion or an ordinary manual flow, never submit an unresolved selector. Because the parser meaning changes under opted-in configuration, assess the grammar revision and breaking-contract marker explicitly; do not hide it as a presentation-only patch. Follow the release train rather than editing versions or changelogs.

Required verification is behavioral, not just a candidate-count unit test:

| Area | Acceptance cases |
| --- | --- |
| Configuration | Absent/off, valid three mappings, remapping, malformed kind/key, duplicate normalized key, unrelated config still loading, config changed while picker is open. |
| Matching | Exact/prefix/interior, case, two matches despite one displayed row, duplicate display titles, whole-stem substring collision, hidden/disabled competitors, incomplete catalog. |
| Discovery | Album versus record/track, notebook versus prose, legacy article, archived/nested/unroutable files, create/rename/delete/retype invalidation. |
| Parse/execution | Configured opener/query is incomplete; Return and direct CLI refuse with zero writes; unconfigured numeric routes retain behavior; protected lexical positions stay literal. |
| Replacement | Whole selector replaced once; surrounding text retained; album slash has no space; notebook remains note capture; prose opens section completion; continuation does not auto-accept another row. |
| Native editor | One live character, Unicode offsets, rapid `.1z`, fast `@1sa`, late response, caret movement, paste, IME, Backspace, native undo/redo, held Return, reopened panel. |
| Performance | Cold opener and warm filtering measured on representative vaults; no per-character whole-vault reads; existing capture lanes remain within budget. |

Honor `decisions:capture-keystrokes-have-latency-budgets`: picker first open p95 ≤100 ms, local filtering ≤16 ms, and the applicable type/name-style live lane ≤50 ms if this path uses that lane. Define the new lane explicitly and collect before/after measurements; a >20% regression or budget miss blocks landing under the existing decision. Linux probes are not Mac acceptance evidence. Use the Mac repo's portable checks, actual macOS compilation/test gate, and exact-SHA CI requirements for changed Swift targets.

This is a moderate change across bob-cli, Bob Mac Capture, and chezmoi. A plugin deployment is not inherently required: the requested scope is the Mac capture panel. I opened the plugin source repo to establish its boundary but found no need to expand this task into an Obsidian editor feature. Do not add a daemon, new general search language, arbitrary regex configuration, global fuzzy auto-apply, or a new prose-writing mode.

## Governing decisions and source map

The following were read through audited SASE memory access:

- `decisions:mac-capture-is-a-thin-client`: Bob owns grammar, candidates, replacement bytes, and writes; Swift owns presentation and application.
- `decisions:capture-expands-unique-type-prefixes`: current auto-apply eligibility is restricted to configured type contexts and prefixes. The requested file context is an explicit extension, not permission to weaken existing type matching.
- `decisions:capture-type-expansion-types-the-lead`: preserve the existing type/lead behavior while factoring shared mechanics.
- `decisions:capture-keystrokes-have-latency-budgets`: warm state, scoped work, latest-wins, and measured Mac performance.
- `decisions:notebook-routes-write-notes`: notebooks keep note semantics and `@@` remains draft-wide.
- `decisions:prose-notes-are-owned-prose`: canonical and legacy prose recognition; author-owned content and no task-role expansion.

Primary source entry points, all inspected locally:

- [Task query interface](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/docs/reference/cli/query.md), plus the live task returned by `bob query` from `bob.md` (line field 53; Dataview indexing).
- [Capture contract](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/docs/capture.md): “Record notes,” “Section bullets,” “Sigil alias,” route completion, and unique-prefix auto-apply.
- [Route discovery](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/capture_targets.rs), [route candidates](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/capture_complete/candidates.rs), [completion engine](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/capture_complete/engine.rs).
- [Type auto-apply](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/capture_complete/auto_apply.rs), [completion grammar](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/capture_language/completion.rs), [capture configuration](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/config/capture.rs).
- [Section writer](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/capture/sections.rs), [cached note facts](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/notebooks/snapshot.rs), [Go To catalog](https://github.com/bobs-org/bob-cli/blob/cb89a291255002e3daa0414db8def628979c4e61/src/native/note_catalog/mod.rs).
- Bob Mac Capture at the SHA above: `Sources/CaptureCore/CaptureTypeExpansion.swift`, `CaptureCompletionSnapshotStore.swift`, `CaptureModels.swift`; `Sources/BobMacCapture/CapturePanelModel.swift`, especially live-character intent, `applyTypeExpansionIfEligible`, and debounce scheduling; `AGENTS.md` for verification requirements.
- Chezmoi at the SHA above: `home/dot_config/bob/config.yml`, capture block around line 219; `AGENTS.md` for deployment requirements.

Confidence is high in the task interpretation, existing replacement semantics, and the need for an unresolved-selector guard. The exact cache/API shape is a design recommendation that needs profiling. No new code was compiled, no Mac UI session was exercised, and no speed improvement has been measured for the proposed feature.

## Recommended solution

Build one **Bob-owned, configurable note selector** for `@digit`, with opt-in unique contiguous-substring expansion and manual selection always available. Configure Bryan's `1/2/3` mappings in chezmoi after the backend and Mac client are compatible. Select albums into `@album/` without a space, notebooks into `@notebook`, and prose into `@prose#`. Keep unresolved selectors write-free, count the complete candidate domain, and apply only fresh backend proposals as reversible native edits. Reuse existing capture writers and editor infrastructure; keep this release focused on these three families and prove the keystroke behavior and Mac latency before enabling the convenience by default in Bryan's configuration.
