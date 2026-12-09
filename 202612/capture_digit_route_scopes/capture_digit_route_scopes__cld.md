# `@1`–`@3` scoped route completion for albums, notebooks, and prose notes (cld)

> **Research query:** Implement vault task `^album-nbook-prose-file-cmpl` in `~/bob/bob.md`.
> In the capture panel, `@1` should open completion for album notes only, `@2` for notebooks
> only, and `@3` for prose notes only. The digit-to-kind mapping comes from bob config, and
> Bryan's chezmoi config should set it. A config option should also make these menus expand
> as soon as the typed characters match only one note, including on characters in the
> middle of a name. Example: `.1z` and `@1sa` should both expand to `@sase_blog_zettel/`.
> What is the best implementation? Critique the plan, adjust the requirements where justified,
> and end with a recommended solution.

## Bottom line

**Verdict: build it, with five changes to the requirements.** The idea is sound. A digit
scope cuts the route list from 109 targets to 8 albums, 38 notebooks, or 2 prose notes, so a
match becomes unique after one or two keys. With all 109 routes in play, auto-expansion is not
safe, because an unknown `@route` creates a new note.

Measured on the live vault (see the [simulation](#the-matching-rule-measured-on-the-vault)):
with the recommended matching rule, **6 of 8 albums expand after one key and the other 2 after
two**. Notebooks need **2.9 keys** on average for their shortest unique key (2.1 if the 12
`legacy_*` notebooks were archived). The simulation produced **zero wrong expansions**.

Both of Bryan's examples work as written: `@1sa` and `@1z` each match only
`sase_blog_zettel`.

The five changes, explained in [Requirement adjustments](#requirement-adjustments):

1. **`@3` must land on a section, not a task.** Today, `@sase_blog_contents foo` writes a
   `#task` into a prose note, which prose notes must never hold. That is a
   [pre-existing bug](#a-pre-existing-bug-prose-routes-accept-tasks) to fix first.
2. **"Match middle characters" should mean word boundaries.** A match may start at the
   beginning of any `_` or `-` segment of the stem, not at any arbitrary position.
3. **Uniqueness is strict and proved by bob.** bob decides, the Mac applies the result, and the
   bare digit never expands.
4. **A configured digit becomes a picker-only token.** An unresolved `@1sa` is refused at submit
   instead of creating `1sa.md`.
5. **Each row shows its shortest unique key.** This makes the one-key paths visible.

## Verified ground truth (what exists today)

| Fact | Evidence |
| --- | --- |
| Route completion comes from `capture-targets`, which contains only `inbox`, `area`, `project`, `record` (album folders, routed as `eat/`), and `notebook` targets. **Prose notes are not capture targets** and never appear in `@` completion. | `src/native/capture_targets.rs:253` (`CaptureTargetKind`); `bob capture-targets -f json` returns 45 projects, 38 notebooks, 17 areas, 8 records, 1 inbox. |
| Ranking is prefix, then project-name alias, then substring, matched against the route. | `rank_route_targets`, `src/native/capture_complete/candidates.rs:138`. |
| An album row's replacement currently ends in a space (`eat/ `). | `record_aware_route_candidate`, `candidates.rs:69`. Sibling task `^remove-trailing-space` (in progress, not landed on master) changes this to `@eat/` with the record menu open. |
| Unique-prefix `auto_apply` already exists, but only for `task_type`, `pomodoro_start_name`, and `pomodoro_past_name`. bob proves uniqueness and returns `index`, `peel`, `overtype`, and per-row `accelerator`. | `src/native/capture_complete/auto_apply.rs`; decisions `capture-expands-unique-type-prefixes` and `capture-type-expansion-types-the-lead`. |
| The Mac applies `auto_apply` only for those three contexts, through a hardcoded allowlist, and skips the debounce for them. | `bob-mac-capture/Sources/CaptureCore/CaptureTypeExpansion.swift:5`; `CapturePanelModel.swift:~5880`. |
| **The Mac filters routes locally** from its cached `capture-targets` snapshot (`cachedRouteCompletion`) and asks bob only in some cases. | `CapturePanelModel.swift:28041`. Today `@1` already matches `sase_blog_v1_draft` by substring (verified with `bob capture-complete --cursor 2 "@1"`). |
| `@<digit>…` is a legal route today: `@1sa foo` dry-runs as a new `1sa.md`. The vault root holds digit-led legacy notes from the zorg import (`12qs.md`, `2024.md`, `2026.md`, …), but none is a capture target, and nothing in chezmoi captures to `@<digit>`. | `bob capture --dry-run "@1sa foo"`; `ls ~/bob/[0-9]*`; `git grep` in chezmoi. |
| `@digit` already means something **glued to a close**: `x@2` keeps task 2 in progress, and `x @2 foo` is a named teaching error. | `docs/capture.md:428-433`. |
| **The `.` → `@` alias already fires at an empty item start**, so `.1z` becomes `@1z` with no rewrite changes. `@1` itself triggers no rewrite. | `bob capture-rewrite --cursor 1 "."` returns rule `expand_sigil_alias`, `route_item_start`. |
| **Config-dependent grammar already has a precedent:** `priority_level_count` reaches the editor parser through `EditorParseOptions`. | `src/native/capture_language/model.rs:93-110`. |
| `capture.type_leads` already sits in Bryan's config, under a tolerant per-key loader that collects warnings instead of failing. | `chezmoi/home/dot_config/bob/config.yml:219-234`; `src/native/config/capture.rs:215-400`. |
| The vault snapshot caches each note's frontmatter `type_names`, so prose notes can be found without opening note bodies. | `SnapshotFileFact.type_names`, `src/native/notebooks/snapshot.rs:50`; `projects::is_prose_type_name`. |
| Inventory: **8 albums, 38 notebooks (12 named `legacy_*`), 2 prose notes.** One prose note, `word_of_day`, is a "Moved:" stub. | `bob albums list`, `bob capture-targets`, `bob prose list`. |
| bob-plugins does not call `capture-complete`, so Obsidian needs no change. | `git grep` in bob-plugins. |

### A pre-existing bug: prose routes accept tasks

```text
$ bob capture --dry-run --no-clip "@sase_blog_contents test idea"
[dry-run] ok would capture  sase_blog_contents.md
  - [ ] #task test idea [created::2026-12-09]
```

Prose notes "hold no `#task` lines" (glossary `prose-note`; decision
`prose-notes-are-owned-prose`). The prose formatter refuses such a note with `holds-tasks`
(`docs/prose.md`). Capture should refuse a task item on a prose route and suggest
`@sase_blog_contents#…`, the section-bullet form, which already works and already matches
headings by identity. `@3` would make prose routes one keystroke away, so this fix should
land first or alongside.

## Is this a good idea?

**Yes.** Three reasons, plus the costs.

- **It removes the real bottleneck.** In the full `@` list (109 targets), short queries are
  ambiguous almost everywhere. Auto-expanding there would also hijack new-route creation,
  because an unknown `@foo` creates `foo.md`. A digit scope shrinks the candidate set by roughly 3–55× (109 targets down to 38, 8, or 2),
  and none of these scopes ever creates a note, so uniqueness is both fast and safe.
- **Digits are free.** No capture target starts with a digit. The only digit-led root notes
  are legacy zorg imports that are never offered as routes.
- **It reuses machinery that has already shipped.** bob already proves uniqueness and sends
  `auto_apply`, `peel`, and `accelerator`. The Mac already has the apply, arm, and peel flow.
  This feature adds one context to both, rather than a new subsystem.

**Costs worth naming:**

- A configured digit permanently shadows `@<digit>…` routes. This is acceptable, but it must
  be documented.
- `@3` has little value today: one real prose note plus one stub. It is cheap once the
  machinery exists, and more valuable if prose grows.
- The Mac half is gated by macOS CI and by the keystroke latency budget.

### Alternatives considered

| Alternative | Why not |
| --- | --- |
| Auto-expand ordinary `@` routes on a unique match, with no digits | Uniqueness arrives late across 109 routes. It would also hijack `@newnote` creation and break the decision `capture-sigils-say-where-what-how` ("commit matching is exact and creation is on demand"). |
| Mnemonic letters (`@a`, `@n`, `@p`) | Letters collide with real route names, so they cannot be reserved. |
| A Mac-only kind filter (for example, Tab to cycle the route menu between kinds) | Filtering on the Mac is allowed, but proving uniqueness on the Mac is not (decision `mac-capture-is-a-thin-client`; "visible-row count is not uniqueness"). It also costs an extra key. |
| Expanding at submit time (`@1z foo` resolves when captured) | Contradicts exact commit matching. Changes in the vault could silently retarget old drafts and scripts. |
| A new sigil (`@/`, `@.`) | `/` and `.` already carry alias meanings in this lane (`@eat/` is the record route, and `.` after a route becomes `^`). Digits are the free space. |

## Requirement adjustments

**Explicitly called out.** Each row changes or sharpens what the task says.

| # | Task says | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 | `@3` completes prose notes "the same" way | `@3` expands to `@<prose>#` and opens the section menu. Capture also refuses a task on a prose route (`prose_route_takes_sections`) and suggests `@<prose>#`. | Prose notes hold no tasks. The [bug above](#a-pre-existing-bug-prose-routes-accept-tasks) writes `#task` lines today. Section bullets are the legal prose capture. |
| R2 | "match middle characters too if there is no ambiguity" | **Word-boundary matching.** A row matches when the query is a prefix of the stem, or of the part of the stem that starts at any `_` or `-` boundary (`z` → `…_zettel`, `blog_z` → `…blog_zettel`). Arbitrary mid-word substrings do not count. | Measured on the vault: zero wrong expansions, the fewest keys, and nothing unreachable that substrings could reach. Arbitrary substrings were slower (albums 1.77 vs 1.31 keys). Prefix-first ranking caused 12 wrong expansions in 63 notebook trials ([table](#the-matching-rule-measured-on-the-vault)). |
| R3 | "expand immediately on the first unique character match" | **Strict uniqueness, proved by bob.** Expand only when exactly one row in the scope matches the nonempty query. Never expand on the bare digit, a paste, a deletion, an undo, or a caret move. | Same guardrails as decision `capture-expands-unique-type-prefixes`. A bare `@3` with only one prose note would otherwise expand before Bryan has chosen anything. |
| R4 | (unstated) what an unexpanded `@1sa` means | When a digit is configured, `@<digit><query>` is a picker-only token. Capture refuses it unresolved, with `needs: ["route"]` and a teaching error, and never creates `1sa.md`. An unconfigured digit keeps today's route behavior. | Matches how unfinished picker queries (`:dee`, `/fix`, `!fix`) are already refused (glossary `capture`), and keeps commit matching exact. |
| R5 | (unstated) | Every scoped row carries its **shortest unique key**, as the existing `accelerator` field, and the Mac underlines it. | Shows Bryan which single key reaches each note (`z`/`b` for zettel, `e` for eat), and makes changes visible when a new album steals a key. The type-expansion research recommended the same. |
| R6 | "Configure my bob" | Add `capture.route_scopes` (digit → `album`/`notebook`/`prose`) plus `capture.route_scope_expand: unique`. **Both are off when unset.** Use a tolerant loader in the style of `type_leads`: an invalid entry produces a warning and is skipped, never a failure. | Bryan asked for config-gated behavior. Tolerant loading means a typo cannot break capture. |
| R7 | (unstated) Mac behavior after expansion | Backspace peels back to `@1` plus the query minus its last character and reopens the scoped menu, without expanding again. ⌘Z restores the literal typed text. Tab while armed is consumed. Return within about 350 ms, or while an expansion request is in flight, is consumed. **Letter absorption applies only to notebook rows.** | Same flow as the shipped type expansion. Album and prose rows open a menu where typed letters start a new query, so absorbing letters there would silently eat the first letters of a record or section name. Notebook rows end the route token, so leftover letters would only create a bogus `@pythonx`. |

## The matching rule, measured on the vault

Method: scripts read `bob capture-targets -f json` and simulated "natural typing". For each
target and each word in its stem, type that word one letter at a time and record (a) when
expansion fires, (b) whether it fires to the wrong note, and (c) whether it never fires. All
numbers use the live vault on 2026-12-09. Scripts were in `/tmp/cld_scripts/` (not kept).

| Rule | Albums (13 trials): OK / avg keys / wrong / never | Notebooks (63 trials): OK / avg keys / wrong / never |
| --- | --- | --- |
| A. Unique stem prefix only (today's rule for types) | 8 / 1.25 / 1 / 4 | 38 / 4.00 / **12** / 13 |
| **B. Unique word-boundary match (recommended)** | **13 / 1.31 / 0 / 0** | **51 / 3.78 / 0 / 12** |
| C. Unique substring anywhere | 13 / 1.77 / 0 / 0 | 50 / 4.00 / 0 / 13 |
| D. Tiers: prefix, then word boundary, then substring | 12 / 1.17 / 1 / 0 | 46 / 3.63 / **12** / 5 |

Wrong expansions under A and D are expansions to the wrong note, for example `do` → `dog`
when typing "dog" from `bugyi_dog_policy`, or `t` → `tv` when typing "the" from
`word_of_the_day`. Under rule B, the 12 notebook "never" trials are words that no rule can
disambiguate (`ideas`, `plugins`, `dev`, `gtd`, `kelly`, `meet`). Those fall back to the menu,
where Tab or Return accepts.

**Shortest unique key per row under rule B** (what the accelerator underline would show):

- **Albums (all 8 reachable):** `adventures`→`a`, `eat`→`e`, `movies`→`m`, `podcasts`→`p`,
  `sase_blog_zettel`→`b` (also `z`, `sa`), `subscriptions`→`su`, `tv`→`tv`,
  `word_of_the_day`→`w`.
- **Notebooks:** 3 need one key, 22 need two. Only `dog`, `meet`, and `vim` can never expand
  alone, because each is the start of another stem (`bugyi_dog_policy`, `legacy_meet`,
  `vim_plugins`). For those, type the name and accept the exact match, which ranks first, with
  Tab or Return. Average 2.91 keys. Without the 12 `legacy_*` notebooks: 26 rows, average 2.08,
  4 need one key, and only `dog` and `vim` stay ambiguous.
- **Prose:** `sase_blog_contents`→`s`, `word_of_day`→`w`.

Matching on display titles as well (for example `@1r` → `eat` via "Restaurants") helps albums
slightly. It hurts notebooks: `sa` becomes ambiguous through "salary", and `ne` through
"Neovim". **Recommendation: match route stems only in v1.** The stem is exactly what gets
inserted, and Bryan already types stems. Titles can still appear as row detail.

## Design

### Config (bob-cli loader, Bryan's chezmoi)

```yaml
capture:
  # Route scopes: `@<digit>` (or `.<digit>` at an empty item start) opens the
  # route menu for one note kind. Unset = `@<digit>` stays an ordinary route.
  route_scopes:
    1: album
    2: notebook
    3: prose
  # unique = apply the only matching row as soon as it is unique (word-boundary
  # match on the route stem); off (default) = menu only.
  route_scope_expand: unique
```

- Keys: one digit, `0`–`9`. Accept both YAML integers and strings.
- Values: a closed set, `album | notebook | prose`, so later kinds such as `area` or `project`
  can be added. An unknown value produces a warning and is skipped.
- Expose the parsed scopes in `bob config` / `bob doctor` output if those surfaces list
  capture keys.

### bob-cli (the grammar owner)

1. **Parse.** Thread `route_scopes` through `EditorParseOptions`, following the
   `priority_level_count` precedent.
   - In a **route-token position only** (leading `@`, trailing `@`, and the `@@` declaration),
     a configured `@<d>` followed by an optional query produces an additive `route_scope` span
     and `needs: ["route"]`.
   - It never fires inside `x@2`, `x=…@N`, `@route:id`, or the `x @2 foo` error path.
   - `bob capture` refuses an unresolved scope token with zero writes. The error names the
     scope, for example "pick an album from the `@1` menu".
   - Bump `grammar` (43 → 44) so the Mac can gate on it.
   - This is an additive `feat(capture):`, not a `!` break, because unconfigured vaults are
     byte-identical.
2. **Candidate sources** (no new vault reads per keystroke):
   - `album`: the existing `record` targets.
   - `notebook`: the existing `notebook` targets.
   - `prose`: **root-level** notes whose cached `type_names` include `prose` or `article`.
     Routes are vault-root stems, so a non-root prose note cannot be routed.
   - **Prose is not added to `capture-targets` itself.** That list also feeds the Mac's route
     cache and the ref File-under picker, where prose rows would be wrong.
   - Each scope intersects with the rows bob already allows at that position. For example,
     `@@` and reference items keep their existing filters.
3. **Completion.**
   - Use context `route`, keeping every existing accept flow including record continuations,
     plus an additive `route_scope` object: `{key, kind, label: "Albums", query, range}`.
   - The replacement range covers the digit and the query.
   - Row replacements: album `eat/` (after `^remove-trailing-space` lands; until then, reuse
     whatever the record row carries), notebook `vim`, prose `sase_blog_contents#` with a
     section-menu continuation.
   - Ranking: exact stem, then stem prefix, then word-boundary match, keeping scan order
     within each tier. The menu filters with rule B.
   - Optional: the bare-`@` response lists the configured scopes for a teaching footer
     (`1 Albums · 2 Notebooks · 3 Prose`).
4. **Auto-apply.** Add a route-scope branch to `auto_apply.rs`:
   - Only when `route_scope_expand: unique` is set, the query is nonempty and contains no
     quote or escape, and exactly one row matches under rule B.
   - Reuse the existing reparse safety check: the expanded draft must keep its item mode and
     gain no new diagnostic.
   - Send `peel` and, for notebook rows only, an `overtype` holding the rest of the stem after
     the matched part.
   - Every row gets its `accelerator`.
5. **Docs.** Update `docs/capture.md` (route scopes, the refusal, the prose-route refusal) and
   the `capture-complete`, `capture-parse`, and `capture` help text. Run `just docs-check`.
6. **Bench.** The decision `capture-keystrokes-have-latency-budgets` requires stating the lane
   cost. Run `scripts/dev/bench_capture` before and after for `@1`, `@1z`, `@2py`, and `@3s`.
   The scoped payloads are smaller than the full route list (8, 38, or 2 rows instead of 109).

### bob-mac-capture (presentation only)

- **Defer to bob for scope tokens.** When bob's parse reports a `route_scope` span,
  `cachedRouteCompletion` must return nil, the same way it already defers for `@@` and
  whole-draft `record_route`. This decision comes from bob's spans, never from Swift grammar.
  Without it, `@1` shows `sase_blog_v1_draft` from the local cache.
- **Allow expansion for scoped routes.** Admit context `route` into the expansion allowlist
  only when the last response carried `route_scope`, so ordinary `@foo` routes never expand.
  Use the same zero-debounce, generation-checked, separate-undo-group apply as for types.
- **Armed state** per R7: Backspace peels and reopens, ⌘Z restores, Tab and Return are
  consumed, and absorption applies only to notebook rows. **After an album expansion, open
  bob's record menu after `/`.** After a prose expansion, open bob's section menu.
- **Menu presentation:** a scope header ("Albums"), an empty state ("No albums match `x`"),
  and underlined accelerators.
- Gate on `grammar >= 44`. Watch the exact-SHA macOS CI run to green.
- **Compatibility:** an older Mac with a newer bob still works without expansion. The local
  filter for `@1z` finds nothing, so it asks bob, which returns the scoped rows for Tab or
  Return. An older bob with a newer Mac also works: no `route_scope` is reported, so behavior
  is unchanged.

### Memory and vocabulary (via `/sase_memory_write`)

- **A new decision record, roughly "Route scopes expand unique word-boundary matches."** It
  should cite the type-expansion decision, whose rejection of "auto-applying any fuzzy match"
  was argued for the type vocabulary. This record carves out a scoped, kind-filtered domain
  with strict uniqueness, so it supersedes nothing.
- **A glossary term "Route Scope".** Also add a line to `capture-alias` noting that `.1z` works
  through the existing item-start alias.

## Risks

- **Fast typing.** A key typed while the expansion request is in flight can suppress or race
  the expansion. Rely on the existing generation tags and the submit guard. Test delayed and
  reordered replies, and a hidden panel.
- **Inventory changes shift keys.** A new album that starts with `p` takes `@1p` away from
  `podcasts`. This fails safe to the menu, and the accelerator underline shows the change.
- **Shadowed routes.** With a digit configured, `@2024`-style routes cannot be reached from
  capture. Document this. The affected notes are legacy imports, and none is a capture target.
- **Dependency on `^remove-trailing-space`.** The `@1` example assumes `@sase_blog_zettel/`
  with no trailing space and the record menu open. Land that task first, or in the same train.
- **Latency.** Scoped completion goes through bob instead of the Mac's local filter. Payloads
  are smaller, but measure on the Mac against the ≤ 50 ms menu-keystroke budget.

## Recommended solution

Build it as **bob-proved, config-gated route scopes with strict word-boundary uniqueness**, in
this order:

1. **Prerequisites (bob-cli).**
   - Make capture refuse task items on prose routes, with a teaching rewrite to `@<prose>#`
     (`fix(capture):`).
   - Land `^remove-trailing-space`, so album rows become `@eat/` with the record menu open.
2. **Phase A (bob-cli, `feat(capture):`).** The `capture.route_scopes` and
   `capture.route_scope_expand` loader, the parse span and refusal, the scoped candidate
   sources (prose from snapshot `type_names`), rule-B filtering and ranking, the additive
   `route_scope` object, per-row `accelerator`, scoped `auto_apply` with peel and notebook-only
   overtype, grammar 44, docs, and a bench before and after. Do not edit `Cargo.toml` or
   `CHANGELOG.md` (release-train decision).
3. **Phase B (bob-mac-capture).** Defer the local route cache to bob for `route_scope` spans,
   allow `auto_apply` for scoped routes, the armed state, the scope header and accelerator
   underline, the grammar gate, and green exact-SHA macOS CI.
4. **Phase C (chezmoi).** Add the YAML above to `home/dot_config/bob/config.yml`:
   `1: album`, `2: notebook`, `3: prose`, `route_scope_expand: unique`.
5. **Phase D (memory).** Add the decision record and the glossary term.
6. **Optional follow-ups.**
   - Archive or hide the 12 `legacy_*` notebooks, which cuts the `@2` average from 2.9 to
     2.1 keys.
   - Delete or retype the `word_of_day` prose stub.
   - Accept an exact match on a route terminator (Space, `#`) for the always-ambiguous
     `dog`, `meet`, and `vim`.
   - Add title-word matching behind a flag if it is ever wanted.

Result: `.1z` → `@1z` → `@sase_blog_zettel/` with the zettel record menu open, after three keys
and no Tab. `@2py` → `@python`. `@3s` → `@sase_blog_contents#` with the section menu open.

## Sources

- Vault task `^album-nbook-prose-file-cmpl`, `~/bob/bob.md:54`; sibling task
  `^remove-trailing-space`.
- bob-cli:
  - `src/native/capture_complete/{auto_apply,candidates,engine}.rs`
  - `src/native/capture_targets.rs`
  - `src/native/capture_language/{completion,model}.rs`
  - `src/native/config/capture.rs`
  - `src/native/notebooks/snapshot.rs`
  - `src/native/capture/sections.rs`
  - `docs/capture.md` (routing, section bullets, close `@N`)
  - `docs/prose.md`
- bob-mac-capture:
  - `Sources/CaptureCore/CaptureTypeExpansion.swift`
  - `Sources/BobMacCapture/CapturePanelModel.swift` (`cachedRouteCompletion`, auto-apply
    trigger)
- chezmoi: `home/dot_config/bob/config.yml` (`capture:` block).
- Decisions:
  - `mac-capture-is-a-thin-client`
  - `capture-expands-unique-type-prefixes`
  - `capture-type-expansion-types-the-lead`
  - `capture-keystrokes-have-latency-budgets`
  - `capture-sigils-say-where-what-how`
  - `notebook-routes-write-notes`
  - `prose-notes-are-owned-prose`
  - `bob-cli-releases-ride-a-daily-train`
- Glossary: `capture`, `capture-panel`, `capture-alias`, `album-note`, `notebook`,
  `prose-note`, `record-note`.
- Prior research: `research:202612/capture_type_auto_apply/capture_type_auto_apply.md`
  (apply, arm, and peel design; overtype and Return rules).
- Live probes on 2026-12-09:
  - `bob capture-targets -f json`, `bob albums list`, `bob prose list`
  - `bob capture --dry-run` for `@1sa foo` and the prose route
  - `bob capture-complete --cursor 2 "@1"`
  - `bob capture-rewrite --cursor 1 "."`
