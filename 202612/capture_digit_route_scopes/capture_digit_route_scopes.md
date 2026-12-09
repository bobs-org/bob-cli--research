# Digit route scopes: `@1`/`@2`/`@3` capture completion for albums, notebooks, and prose — consolidated report

> **Research query:** What is the best way to implement the `^album-nbook-prose-file-cmpl` task in `~/bob/bob.md`, and is the plan a good idea? Critique it, say whether a different approach would be better, clearly call out any justified changes to its requirements, and end with a recommended solution.

![Infographic: faster capture with digit scopes. A BUILD recommendation showing the @1 albums, @2 notebooks, and @3 prose scopes, example expansions, expansion only when a match is proven unique, the unsafe paths to fix first, and bob proving uniqueness while the Mac applies the replacement](capture_digit_route_scopes_infographic.png)

## Bottom line

**Verdict: BUILD.** All four researchers independently reached **build it**, and the lead verification agrees.
The feature is a **config-gated, kind-scoped overlay on `@` route completion**: a configured
digit after `@` filters the route menu to one note kind, and an opt-in expansion mode applies
the single matching row as soon as the typed query is provably unique. Bob proves everything;
the Mac applies bytes. This reuses the shipped `auto_apply`/peel/arm machinery rather than
building a new subsystem.

The need is real and measured: typing `@sa` today returns 38 of 109 mixed routes, and the one
album you want is buried among 35 projects. A digit scope cuts the domain to 8 albums,
38 notebooks, or 2 prose notes, where one or two characters are usually unique. Both of the
task's [worked examples](#worked-acceptance-examples) (`@1sa` and `.1z` → `@sase_blog_zettel/`) work under the [recommended
matching rule](#matching-rule), verified against the live vault.

Two requirements in the task as written would be unsafe verbatim and are [adjusted below](#adjusted-requirements)
(substring-anywhere immediate expansion; prose completion "the same" as albums). One
[pre-existing bug](#verified-ground-truth) was found and confirmed (tasks captured into prose notes). Nothing argues
for a different architecture.

## The task

From `^album-nbook-prose-file-cmpl` (created 2026-12-09, in progress):

1. `@1` opens completion for album note files only, `@2` for notebooks only, `@3` for prose
   notes only.
2. The digit→kind mapping comes from bob configuration; Bryan's config uses `1/2/3` as above.
3. Expansion can be configured to fire on the first unique character match, including middle
   characters — "similar to type leads, but more powerful."
4. Bryan's chezmoi config enables that expansion.
5. Goal: much faster expansion of the album, notebook, or prose note in the capture panel.
6. Worked example: `.1z` ≡ `@1sa`, both expanding to `@sase_blog_zettel/`.

Sibling task `^remove-trailing-space` (same day, in progress) wants album completion to land
on `@stem/` with the caret after `/` and the record menu open — this defines the album accept
contract this feature must match.

## Adjusted requirements

Changes from the task as written, called out:

| # | Task says | Adjusted to | Why |
| --- | --- | --- | --- |
| A1 | `@1/@2/@3` trigger kind completion | Digits live **only** in config (`capture.route_scopes`); nothing is hardwired in bob; unset = today's behavior byte-identical | Task asked for config; other vaults keep `@1` → `sase_blog_v1_draft` |
| A2 | "expand on first unique character, middle characters too" | Word-boundary uniqueness (see [the matching rule](#matching-rule)), proved by bob against the full scope domain; opt-in via `capture.route_scope_expand: unique`; never on bare digit, paste, deletion, undo, or caret move | Measured zero misfires; arbitrary substrings are slower and tiered prefix rules misfire 12/63; types keep their stricter prefix-only rule in their own decision |
| A3 | `@3` completes prose "the same" | Prose rows insert `stem#` + section menu; task-on-prose-route is refused (bug fix in-epic) | Prose notes hold no `#task` lines (glossary + decision); confirmed live bug |
| A4 | (unstated) unresolved `@1sa` meaning | Picker-only token: parse reports `needs:["route"]`; capture/dry-run refuse with zero writes; grammar 44 | Today it creates `1sa.md`; the Mac also needs the span to defer its local cache |
| A5 | (unstated) digit collisions | Scope key fires only when the digit is configured **and** the next character is not a digit; `@10`, `@10:00`, `@2024` stay ordinary routes; `x@2` close-glue and `@route:id` are untouched (different lexical positions); `--route` is the CLI escape hatch | Protects times/years and digit-led legacy notes; documents the residual shadowing |
| A6 | album expansion target | `@stem/`, **no trailing space**, caret after `/`, record menu continuation | Matches the task example and sibling `^remove-trailing-space`; do not reuse the current `"stem/ "` + next-missing-field row |
| A7 | (unstated) discoverability | Scoped menu shows a kind header ("Albums"), an empty state, and underlines each row's `accelerator` (shortest query that would fire) | Magic digits are otherwise unteachable (mus); accelerators make vocabulary drift visible (cld, grk) |
| A8 | "similar to type leads" | Reuse `auto_apply`/peel/arm/⌘Z/Return-grace verbatim; **no lead**; the existing mode-equality safety check is adapted: completing a scope deliberately transitions mode, so the proof becomes "replacement parses to the selected destination with no new diagnostic" | Type leads insert title text after `#`; this picks a destination (grk); cdx identified the mode-equality blocker |

Out of scope, explicitly: new sigils, fuzzy/subsequence matching, prose notes as
`capture-targets` rows (that list feeds other consumers), any `note_goto` involvement, a new
prose write mode, bob-plugins changes, `@@`/transfer/`&`/`~`/`[[…]]` positions (v1 claims
only ordinary local route slots).

## Recommended solution

### Config

bob-cli loader, tolerant warn-and-skip like `type_leads`; both keys off when
unset:

```yaml
capture:
  route_scopes:        # digit → kind; single digits 1–9; closed set album|notebook|prose
    1: album
    2: notebook
    3: prose
  route_scope_expand: unique   # off (default) | unique
```

### Phasing

Each phase lands on the daily release train; no `Cargo.toml`/`CHANGELOG.md` edits:

0. **Prerequisites (bob-cli).** (a) `fix(capture):` refuse task items on prose routes with a
   teaching suggestion of `@<prose>#`. (b) Land sibling `^remove-trailing-space` first or on
   the same train — the album accept contract depends on it.
1. **Scoped menus (bob-cli, `feat(capture):`).** Config loader; `route_scope` parse span via
   `EditorParseOptions` with the next-char-not-a-digit rule; unresolved-scope refusal with
   zero writes; scoped candidate sources (albums = record targets, notebooks = notebook
   targets, prose = root notes whose cached snapshot `type_names` are prose/article — verify
   the snapshot-load cost, per cdx, rather than assuming cache = cheap); ranking
   exact → prefix → boundary → substring; replacements per [A3/A6](#adjusted-requirements); per-row `accelerator`;
   grammar 44; `docs/capture.md` + configuration reference + help text; bench before/after.
   The filtered menu alone is the load-bearing win (grk) and works with an older Mac via
   Tab/Return.
2. **Auto-apply (bob-cli).** [Rule-B uniqueness](#matching-rule) in `auto_apply.rs` as a new scope branch,
   gated on `route_scope_expand: unique`; adapted destination-proof reparse check; `peel`
   (scope token minus last character); notebook-only [`overtype`](#overtype); never fire on bare digit.
3. **Mac (bob-mac-capture).** `cachedRouteCompletion` returns nil when the parse carries a
   `route_scope` span (same pattern as `global_route`); extend the expansion allowlist to
   `context == "route" && route_scope != nil` only (bare routes stay rejected, existing test
   preserved); zero-debounce single-live-character analysis; reuse the shipped arm state
   (Backspace peels and reopens without re-expanding, ⌘Z restores typed text, Tab consumed,
   Return grace ~350 ms and in-flight submit guard); scope header, empty state, accelerator
   underline, prose icon/badge; gate on `grammar >= 44`; watch the exact-SHA macOS CI run to
   green. Version skew is safe both directions (older Mac finds no local match for `@1z` and
   asks bob; older bob reports no span and nothing changes).
4. **Chezmoi.** Add both keys beside `capture.type_leads` in
   `home/dot_config/bob/config.yml`; deploy per that repo's instructions. Safe to land
   early — older bob ignores unknown capture keys — but enabling `unique` expansion should
   wait until phases 2–3 are live (cdx).
5. **Memory (via `/sase_memory_write`).** New decision record (roughly "route scopes expand
   unique word-boundary matches"), a **sibling** to
   `decisions:capture-expands-unique-type-prefixes` (whose reopen clause this task
   triggers) — types stay prefix-only; glossary term "Route Scope" plus a `capture-alias`
   note that `.1z` rides the existing item-start alias.

### Latency compliance

Lane: the `capture-complete` route keystroke (≤ 50 ms p95 Mac) and
picker first open (≤ 100 ms). Scoped domains are subsets of the existing 109-target scan;
prose adds two cached snapshot facts; `note_goto` is never consulted. Run
`scripts/dev/bench_capture` before/after for `@`, `@1`, `@1z`, `@2py`, `@3s`; Mac acceptance
is Mac-measured (athena floors never qualify).

### Worked acceptance examples

Config as above, live vault: `@1` → album menu (8 rows), no
fire; `@1z` and `@1sa` → `@sase_blog_zettel/` + record menu; `.1z` → same via the alias;
`@1s` → menu (zettel, subscriptions); `@10` → ordinary route query; `@2py` → `@python`;
`@2vim` → menu (`vim`, `vim_plugins`); `@3s` → `@sase_blog_contents#` + section menu;
unexpanded `@1sa` on Return → refusal, zero writes, no `1sa.md`; `#f` type expansion
unchanged; pasted `.1z` stays literal.

## Risks

- **Fast typing races.** Keys in flight during an expansion request; rely on the shipped
  generation guards and latest-wins lanes; test delayed/reordered replies, held Return, and
  the rapid `.`-then-`1z` sequence (the alias already holds later keys).
- **Vocabulary drift.** A new album starting with `p` steals one-key `podcasts`; fails safe
  to the menu and the accelerator underline shows it.
- **Residual shadowing.** With `1` configured, a hypothetical route literally named `1sa`
  becomes unreachable from the panel; `--route` is the escape; no such routes exist today.
- **Notebook expectations.** The `legacy_*` cluster keeps notebook averages at ~2.9 keys;
  accelerators teach the real prefixes. Optional follow-ups: archive the 12 `legacy_*`
  notebooks (average drops to ~2.1), retire the `word_of_day` prose stub.
- **`@3` value is thin today** (2 prose notes). It is nearly free once the machinery exists
  and grows with the prose corpus.

## Open questions with recommended defaults

1. **[Prose continuation](#prose-continuation):** insert `stem#` and open the section menu (default) vs bare
   `stem` — default `stem#` (decision-compliant; grk's dissent noted).
2. **Prose-route task refusal:** in-epic prerequisite fix (default) vs separate follow-up.
3. **Scope positions in v1:** ordinary local route slots, leading and trailing (default);
   exclude `@@`, transfer, and reference positions.
4. **[Overtype](#overtype):** notebook rows only (default); none at all is the conservative fallback;
   album overtype rejected.
5. **[Match keys](#match-keys):** stems only (default); title matching as a possible later flag.
6. **Config names:** `capture.route_scopes` + `capture.route_scope_expand` (default); exact
   names finalizable at implementation.
7. **Key range:** digits `1`–`9` (default); `0` adds nothing.
8. **`^remove-trailing-space`:** land first or same train as a dependency (default), not
   folded invisibly into this epic.
9. **Expansion enablement order:** chezmoi may ship the scope map with phase 1, but set
   `route_scope_expand: unique` only after [phases 2–3](#phasing) are deployed (default).

## Verified ground truth

Every load-bearing claim below was confirmed by the lead against the live vault
(2026-12-09), the bob-cli workspace checkout, and the bob-mac-capture checkout; items marked
(†) resolve a disagreement between reports.

- **Inventory.** `bob capture-targets -f json`: 109 routes = 45 projects + 38 notebooks +
  17 areas + 8 records (album routes) + 1 inbox. **Zero digit-led routes.** No `prose` kind
  exists (`CaptureTargetKind` is Inbox/Area/Project/Record/Notebook,
  `src/native/capture_targets.rs:253`). `bob prose -f json` lists exactly **2 root prose
  notes**: `sase_blog_contents.md` and `word_of_day.md` (†: cdx's "3" was a vault-wide
  metadata count; mus's "~13" is not reproducible — the routable domain is the 2 root notes).
- **† Unresolved digit queries mint junk notes today.** `bob capture --dry-run '@1sa test'`
  returns `placement: "created"`, target `1sa.md`. The grk report claimed submit "refuses";
  that is **wrong** — cdx, cld, mus, and the lead's probe all confirm fall-through creation.
  A [parse/execution guard](#parse-guard-and-grammar-bump) is therefore mandatory, not optional.
- **† Pre-existing bug: prose routes accept tasks.** `bob capture --dry-run
  '@sase_blog_contents test idea'` appends `- [ ] #task …` to a prose note. The glossary
  (`glossary:prose-note`) and `decisions:prose-notes-are-owned-prose` say a prose note
  "holds no `#task` lines." Confirmed by lead probe. Section bullets
  (`@prose#section …`) are the legal prose capture and already work.
- **`@1` already matches a real route.** Plain `@1` substring-matches `sase_blog_v1_draft`
  (the `1` in `v1`), so the digit cannot be seized unconditionally.
- **Auto-apply exists but is type-only.** `capture_complete/auto_apply.rs` gates on
  `CompletionContext::TaskType | PomodoroStartName | PomodoroPastName` (verified). Bob proves
  unique prefixes, returns `auto_apply` (row index, peel, overtype) and per-row
  `accelerator`. `decisions:capture-expands-unique-type-prefixes` rejected substring matching
  *for types* and lists "different eligible contexts or ambiguity rules" as its explicit
  reopen condition — this vault task is that reopening, so the new rule belongs in a
  **sibling decision**, not a weakening of the type rule.
- **The Mac allowlist is hardcoded to the three type contexts**
  (`Sources/CaptureCore/CaptureTypeExpansion.swift:7-9`, verified). bob-only changes are a
  Mac no-op; the Mac half is mandatory.
- **† The Mac filters routes locally.** `cachedRouteCompletion`
  (`CapturePanelModel.swift:28041`, verified) answers route keystrokes from its cached
  `capture-targets` snapshot and defers to bob **only when a bob parse span tells it to**
  (today: `global_route`, whole-draft `record_route`). Without a new parse span, bare `@1`
  would show the local substring match for `sase_blog_v1_draft` and never ask bob. This makes
  the parse-level `route_scope` span load-bearing for correctness, not just for the no-create
  guard. (cdx's "no route pool in the snapshot store" referred to the separate completion
  snapshot store; both claims are true.)
- **Config-dependent grammar has precedent.** `priority_level_count` flows through
  `EditorParseOptions` (`capture_language/model.rs:45,110`, verified). `capture.type_leads`
  already ships in chezmoi under a tolerant warn-and-skip loader; older bob ignores unknown
  `capture` keys.
- **`.1z` needs no rewrite work.** The item-start `.` → `@` alias fires sequentially (`.`
  rewrites while the suffix is empty, then `1z` is typed). A pasted `.1z` does not rewrite,
  and should not.
- **No Obsidian work.** bob-plugins never calls `capture-complete` (cld grep).
- **Latency law.** `decisions:capture-keystrokes-have-latency-budgets`: type/name menu
  keystroke ≤ 50 ms p95, picker first open ≤ 100 ms, local filter ≤ 16 ms; nothing per
  keystroke scales with the vault; every capture change names its lane with bench
  before/after; a budget miss or >20% regression blocks landing. The 4130-note `note_goto`
  catalog is therefore the wrong domain for `@3`.

[The Mac scope-deferral diagram](#figure-mac-scope-deferral) contrasts today's local substring match of `@1` to `sase_blog_v1_draft` with the proposed configured path, where a `route_scope` span makes `cachedRouteCompletion` defer to bob for album rows.

<div id="figure-mac-scope-deferral">

```mermaid
---
title: "Why must the Mac see the scope parse span?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  subgraph TODAY["Today: @1 uses the cached route filter"]
    M0["`**Mac route completion**<br/>Query: @1`"]
    C0["`**Candidates**<br/>Local substring filter`"]
    R0["`**Result**<br/>sase_blog_v1_draft`"]
    M0 -->|Filters cached routes| C0
    C0 -->|Matches 1 in v1| R0
  end
  subgraph PROPOSED["Proposed: configured @1, grammar 44"]
    P1["`**Bob parse**<br/>Returns route_scope span`"]
    M1["`**Mac route completion**<br/>Bypasses local route cache`"]
    C1["`**Candidates**<br/>Bob filters to albums`"]
    R1["`**Result**<br/>Scoped menu; no bare-digit expansion`"]
    P1 -.->|Tells Mac to defer| M1
    M1 -.->|Requests Bob completion| C1
    C1 -.->|Returns album rows| R1
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class M0,C0,R0 muted
  class P1,M1,C1 focus
  class R1 outcome
  style TODAY fill:none,stroke:#6B7280
  style PROPOSED fill:none,stroke:#3B78C2
```

_The proposed parse span redirects configured @1 from the Mac’s local substring filter to Bob’s album candidates; bare @1 never auto-expands._

</div>

## Resolved disagreements

The four reports agreed on the core design (config-gated, bob-proved, thin-client, album
accept = `stem/` with no trailing space, never create from an unresolved scope). They
disagreed on five points; resolutions with reasoning:

### Parse guard and grammar bump

**Required** (cdx, cld, mus over grk).

grk proposed stripping the digit only in `capture-complete` with no grammar change, claiming
unresolved submits refuse. The [lead probe](#verified-ground-truth) disproves the refusal claim, and the verified Mac
local-cache behavior independently requires a parse span for the Mac to defer. **Resolution:**
thread `route_scopes` through `EditorParseOptions`; a configured scope token produces an
additive `route_scope` span with `needs: ["route"]`; `bob capture` and `--dry-run` refuse an
unresolved scope with zero writes and a teaching error ("pick an album from the `@1` menu");
bump `grammar` 43 → 44 so the Mac can gate. This is additive `feat(capture):`, **not** a `!`
break: unconfigured vaults are byte-identical (explicitly assessed, per cdx's demand).

### Matching rule

**Word-boundary uniqueness** (cld's measured rule B).

Four proposals: prefix-only (mus), substring-anywhere (cdx), prefix-then-infix tiers (grk),
word-boundary (cld). cld simulated all four against the live vault with natural typing:

| Rule | Albums: wrong / unreachable | Notebooks: wrong / unreachable | Satisfies `.1z`? |
| --- | --- | --- | --- |
| Prefix-only (mus) | 1 / 4 | **12** / 13 | **No** |
| Prefix-then-infix tiers (grk) | 1 / 0 | **12** / 5 | Yes |
| Substring anywhere (cdx) | 0 / 0 | 0 / 13, slower (more competitors) | Yes |
| **Word-boundary (cld) — adopted** | **0 / 0** | **0 / 12** | **Yes** |

Prefix-only fails the task's own `.1z` example. Tiered rules misfire because the prefix tier
ignores boundary competitors (`do` fires `dog` while typing toward `bugyi_dog_policy`).
**Resolution:** a row **matches** when the query is a case-insensitive prefix of the stem or
of any `_`/`-`-delimited segment of the stem ("middle characters" = segment starts, not
arbitrary substrings). Auto-fire requires a nonempty, unquoted, unescaped query with
**exactly one** matching row counted across the scope's full pre-truncation domain, proved by
bob (visible-row count is never uniqueness). Bare `@1` never fires. The menu may additionally
display plain-substring matches in a lower rank tier for discoverability, but they never
fire. Fallback for the permanently ambiguous stems (`dog`, `meet`, `vim`) is the menu with
exact-match-first ranking plus Tab/Return. Under this rule 6 of 8 albums expand after one
key, both prose notes after one key, and notebooks average ~2.9 keys to their shortest
unique key. [The unique-scope proof diagram](#figure-unique-scope-proof) traces bob's two checks before auto-apply: exactly one word-boundary match across the full domain, then a reparse to the selected destination without new diagnostics.

<div id="figure-unique-scope-proof">

```mermaid
---
title: "Proposed: does this scoped match qualify for expansion?"
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  COUNT["`**Count stem/segment prefixes**<br/>Case-insensitive, full scope`"]
  ONE{{"`**Exactly one match?**`"}}
  PROOF{{"`**Valid replacement?**<br/>Selected destination; no new diagnostic`"}}
  APPLY["`**Auto-apply**<br/>Use Bob's proven replacement`"]
  MENU["`**Keep scoped menu**<br/>Choose with Tab or Return`"]
  COUNT -.->|Before truncation| ONE
  ONE -.->|Yes| PROOF
  ONE -.->|No| MENU
  PROOF -.->|Yes| APPLY
  PROOF -.->|No| MENU
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class ONE,PROOF decision
  class COUNT focus
  class APPLY,MENU outcome
```

_Eligible live queries in unique mode need one stem or `_`/`-` segment prefix and a valid destination; either failure leaves the menu._

</div>

### Prose continuation

**`@stem#` with the section menu** (cdx, cld over grk, mus).

mus's `@3`-as-goto contradicts the task's stated goal ("expand … in the capture panel" —
an insertion, not navigation); rejected. grk's bare `@stem` lands the draft on the exact
path that writes a `#task` into a prose note — the confirmed bug. **Resolution:** a prose row
replaces with `stem#` and opens the existing section-completion menu; accepted content uses
the already-shipped section-bullet writer. No new prose write mode. Additionally, fix the
pre-existing bug in the same epic: capture refuses a task item on a prose route
(`fix(capture):`) and teaches `@<prose>#…`. The fix is small, decision-compliant, and `@3`
making prose one keystroke away is the reason to do it now (cld); grk's
"document-it-as-follow-up" position loses because the glossary definition is unambiguous.

### Overtype

**Notebook rows only in v1** (cld over grk and cdx).

grk wanted overtype (remaining stem letters absorbed) on album prefix expansions too; cdx
wanted none at all. After an album expansion the record menu opens, and typed letters there
are legitimately a **new record query** — absorbing them would invisibly eat the first
letters of a record name (invisible loss beats visible noise is the wrong trade). After a
notebook expansion the route token is simply finished, so absorbing leftover stem letters
(as `=`/`x=` names already do) prevents a bogus `@pythonx`. **Resolution:** `overtype` =
remaining stem letters on notebook rows; `null` on album and prose rows and on
boundary-segment (non-prefix) matches. Revisit after real fast-typing experience (cdx's
caution recorded). [The notebook overtype diagram](#figure-notebook-overtype) branches first on prefix versus segment-start match, then on route kind, so only notebook prefix matches end up absorbing leftover stem letters.

<div id="figure-notebook-overtype">

```mermaid
---
title: "Proposed: when are remaining stem letters absorbed?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  MATCH{{"`**Matched at stem start?**`"}}
  KIND{{"`**Which route kind?**`"}}
  BOUNDARY["`**Segment-start match**<br/>No overtype absorption`"]
  NOTEBOOK["`**Notebook route finished**<br/>Absorb remaining stem letters`"]
  ALBUM["`**Album record menu opens**<br/>No overtype absorption`"]
  PROSE["`**Prose section menu opens**<br/>No overtype absorption`"]
  MATCH -.->|No: boundary segment only| BOUNDARY
  MATCH -.->|Yes| KIND
  KIND -.->|Notebook| NOTEBOOK
  KIND -.->|Album| ALBUM
  KIND -.->|Prose| PROSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class MATCH,KIND decision
  class NOTEBOOK outcome
  class BOUNDARY,ALBUM,PROSE muted
```

_Only notebook matches at the stem start absorb remaining letters; album record queries, prose section queries and boundary matches remain unabsorbed._

</div>

### Match keys

**Stems only in v1** (cdx, cld over grk).

grk wanted titles and aliases as match keys. cld measured titles on the live vault: they
make `sa` ambiguous via "salary" and `ne` via "Neovim", hurting more than helping. The stem
is what gets inserted and what Bryan already types. **Resolution:** match stems only; titles,
summaries, and breadcrumbs stay display-only row detail. A title-matching flag is a possible
follow-up.

## Sources

This report consolidates four independent research reports on vault task `^album-nbook-prose-file-cmpl`
(`~/bob/bob.md:54`), plus the lead researcher's own verification of every contested claim.
Sibling reports in this directory: `__cdx` (numeric note selectors), `__cld` (route scopes,
with measured matching-rule simulations), `__grk` (kind keys, with worked examples and
figures in `capture_route_kind_keys__grk_assets/`), `__mus` (collision and catalog critique).
Provenance note: the cdx report was registered twice; the two snapshots are byte-identical,
so exactly one cdx report exists.

- Vault: `~/bob/bob.md` `^album-nbook-prose-file-cmpl`, sibling `^remove-trailing-space`.
- Lead probes (2026-12-09, read-only/dry-run): `bob capture-targets -f json`,
  `bob prose -f json`, `bob capture --dry-run` for `@1sa test` and
  `@sase_blog_contents test idea`.
- bob-cli (workspace checkout): `src/native/capture_targets.rs`,
  `src/native/capture_complete/{auto_apply,candidates,engine}.rs`,
  `src/native/capture_language/{completion,model}.rs`, `src/native/config/capture.rs`,
  `src/native/capture/sections.rs`, `src/native/notebooks/snapshot.rs`, `docs/capture.md`,
  `docs/prose.md`.
- bob-mac-capture (linked checkout): `Sources/CaptureCore/CaptureTypeExpansion.swift`,
  `Sources/BobMacCapture/CapturePanelModel.swift` (`cachedRouteCompletion` 28041, deferral
  spans, expansion apply path).
- chezmoi: `home/dot_config/bob/config.yml` `capture:` block (per researcher reports).
- Decisions (audited reads): `mac-capture-is-a-thin-client`,
  `capture-expands-unique-type-prefixes`, `capture-type-expansion-types-the-lead`,
  `capture-keystrokes-have-latency-budgets`, `capture-sigils-say-where-what-how`,
  `notebook-routes-write-notes`, `prose-notes-are-owned-prose`; gotcha
  `bob-cli-releases-ride-a-daily-train`.
- Glossary (audited reads): Prose Note, Album Note, Notebook, Capture Alias, Record Note,
  Capture.
- Researcher reports: `capture_digit_route_scopes__{cdx,cld,grk,mus}.md` in this directory;
  cld's matching-rule simulation is the quantitative basis for the rule-B adoption; grk's
  figures remain in `capture_route_kind_keys__grk_assets/`.
