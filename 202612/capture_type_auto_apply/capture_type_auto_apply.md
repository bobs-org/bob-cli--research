# Unique-prefix task-type expansion in the capture panel (`#`, `=`, `x=`) — consolidated report

> **Research query:** How should the capture panel's task-type completion (triggered by `#`, and also by the `=` and `x=` capture syntaxes, which should not insert a space after the type name) automatically select the matching configured task type once the minimal number of characters uniquely identifies it, possibly by disallowing historical custom Pomodoro names? Is this a good idea, would a different approach be better, which requirement adjustments are justified, and what is the recommended solution?

![Infographic summarizing unique-prefix task-type auto-expansion for the capture panel's #, =, and x= syntaxes](capture_type_auto_apply_infographic.png)

## Bottom line

**Verdict: build it.** All five researchers independently said yes, and the vault is unusually well positioned: the seven configured types (`BUILD`, `CHORE`, `FIX`, `MEET`, `PLAN`, `READ`, `WRITE`) have distinct first letters, so every type is one key today.

Implement it as a [**general minimal-unique-prefix rule over the configured `types:` vocabulary, computed by bob, applied by the Mac**](#recommended-solution) — never "expand after one character" hardcoded, and never inferred from visible menu rows.

Retiring custom Pomodoro names is **justified by the data and worth doing** (you stopped using them over a month ago), but it is a [**separate breaking change**](#phase-a-in-bob-cli), not a prerequisite: the expansion feature works the day it lands even while create rows still exist, because they are [excluded from the uniqueness domain](#custom-name-closure-as-a-prerequisite).

## Requirement adjustments

**Explicitly called out:** the request as written needs these corrections — each changes the stated requirements:

| # | Request said | Adjusted to | Why |
|---|---|---|---|
| R1 | "after the minimal number of characters" (example: one key) | General minimal-unique-prefix over configured `types:`; one key is today's coincidence | Adding `REVIEW` must make `#r` fall back to the menu, not mis-expand |
| R2 | "`=` and `x=` … trigger task type completion" | They trigger **Pomodoro-name** completion (`pomodoro_start_name` / `pomodoro_past_name`) built from types + today's ledger | Different context, different domain; the implementation must branch (mus) |
| R3 | "should not insert a space" on `=`/`x=` | Already the wire rule; restate as "reuse each row's existing replacement, timing-preserving" | No new behavior needed; `=3f`→`=3fix`, `=f3`→`=fix3` come free |
| R4 | `#f` → `#fix ␣` | Marker-only expansion; the configured lead stays a Tab gesture on the armed state | Task's literal spec + lead-consent research + 4-of-5 majority ([type leads](#type-leads-as-marker-only-or-expand-with-lead)) |
| R5 | "might require disallowing custom pomodoro names" | **Not required** for the feature; recommended as a separate `feat(capture)!` phase | Create rows are excluded from uniqueness either way ([custom-name closure](#custom-name-closure-as-a-prerequisite)) |
| R6 | Backspace reverses and re-triggers completion | Generalized: revert to trigger-minus-last-char, reopen the menu except on bare `=`; ⌘Z restores literal typed text | [Backspace revert target](#backspace-revert-target) |
| R7 | (unstated) | Expansion fires only on a single typed character at a collapsed caret in an eligible field; never substring, quoted, escaped, empty, hidden-target, clock-tag-prefixed, or non-typing edits | The consensus guardrails ([consensus core](#consensus-core)) |

## Recommended solution

Phases A and B are independent bob-cli trains (A first preferred); C follows B; D follows A. No `Cargo.toml`/`CHANGELOG.md` edits; A is `!`.

### Phase A in bob-cli

**Close Pomodoro-name creation (`feat(capture)!`).** When `types:` is configured and valid: creating or renaming to a Pomodoro name whose `+`-components are not all configured types **refuses** with a `type_not_configured`-style teaching error ("add it under `types:`"), across `=`/`x=` capture, `capture-pomodoro-name`, `bob ref today -p`, `types rename`/`split` targets (sources stay open for migration), and link-suffix name creation. Unnamed entries, composites of configured types, selecting existing legacy entries, `bob gcal sync` MEET, unconfigured vaults, and every read path (history, Stats, `types list -a`, hues, plan lints) stay unchanged. Drop non-type `creates_pomodoro` rows from completion; remove inventory labels from the creatable set (MISC would cost MEET its `m`). Record a new decision via `/sase_memory_write` citing the censuses.

*Open sub-decisions for Bryan:*

1. **Quoted escape hatch** — cld/gem close quoted `=#"LABEL"` creation too (full symmetry, retire the label machinery); cdx/grk keep it as the explicit non-automatic path. Lead's lean: close it — "add the type" is the one documented way to mint a name, matching your "ready to migrate" framing; reopening is one config line.
2. **CLI commit-time prefix matching** — gem's Option A retires `select_named`'s prefix fallback for exact-match (consistent with `#`, breaking for shell `bob capture '=f'`); grk/cdx keep commit matching untouched. Lead's lean: keep prefix matching against *today's rows* (it selects existing sessions, which closure makes type-named anyway) and defer Option A unless it bites.

### Phase B in bob-cli

**Additive `auto_apply` on `capture-complete`.** On `task_type`, `pomodoro_start_name`, and `pomodoro_past_name` responses, when the decoded query is a non-empty, unquoted, strict-or-completing prefix of **exactly one** expandable name in the domain (configured types; hidden block-not-target; reserved clock tags block in `#`; Today selectable names block in `=`/`x=`; refused/create/utility/substring rows excluded), emit one additive object. A re-parse self-check (cld) — the accepted draft must yield the same field naming that type — catches grammar-reserved shapes by construction. [The auto-apply eligibility diagram](#figure-auto-apply-eligibility) shows each branch that keeps the menu instead: no unique configured match, a hidden target, a competing clock-tag or Today-name prefix, or a failed re-parse.

<div id="figure-auto-apply-eligibility">

```mermaid
---
title: "Proposed: when may bob offer auto_apply?"
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TD
  UNIQUE{{"`**One configured match?**<br/>Prefix only`"}}
  HIDDEN{{"`**Hidden type?**`"}}
  BLOCK{{"`**Conflicting prefix?**`"}}
  PARSE{{"`**Same field and type?**<br/>Re-parse replacement`"}}
  MENU["`**Keep the menu**<br/>No automatic expansion`"]
  OFFER["`**Offer auto_apply**<br/>Existing replacement, no lead`"]
  UNIQUE -.->|"Zero or multiple"| MENU
  UNIQUE -.->|"Exactly one"| HIDDEN
  HIDDEN -.->|"Yes"| MENU
  HIDDEN -.->|"No"| BLOCK
  BLOCK -.->|"#: clock tag<br/>= or x=: other Today name"| MENU
  BLOCK -.->|"No competing prefix"| PARSE
  PARSE -.->|"No"| MENU
  PARSE -.->|"Yes"| OFFER
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class UNIQUE,HIDDEN,BLOCK,PARSE decision
  class OFFER outcome
  class MENU muted
  class UNIQUE,HIDDEN,BLOCK,PARSE,OFFER,MENU proposed
```

_For eligible typed prefixes, one visible configured match, no contextual conflict and a successful re-parse permit an auto_apply offer._

</div>

For that object, grk's shape is the cleanest:

```json
"auto_apply": {
  "index": 0,                      // candidate whose replacement/cursor_after/lead apply
  "include_lead": false,
  "peel": { "text": "#", "cursor_after": 1 },   // Backspace restore, e.g. "#", "=3", "x=", "=#"
  "overtype": "ix"                 // remaining slug; null for task_type
}
```

`schema_version` stays 1, grammar stays 40, shell completion omits it. Tests: the worked-example tables in grk §"Worked examples" and cld §"Test vectors" merged — the seven one-key expansions, `#o`/`#x` substring non-triggers, `#fix` under a FIX+FIXES fixture, hidden-competitor, clock-tag fixture (`OPS`), quoted/escaped/empty, trailing-marker spacing, `=3f`/`=f3`/`x=2f` timing, `=#2fa` hashed, Today-name blocker (`=b` with an open `BOB`), no-config and invalid-config off-switches, shell omission. Docs: `docs/capture.md` typing-tasks and named-start/past, generated `capture-complete.md`, `docs/task-types.md`.

### Phase C in bob-mac-capture

**Apply, arm, peel.**

- Request completion **without the 50 ms debounce** for the narrow trigger (one typed character at a collapsed caret in an eligible field); keep the debounce everywhere else. Apply `auto_apply` only when draft + caret + generation still match, never on paste/delete/caret-move/undo/IME/template/restore, as a native edit in its own undo group (the `applyTaskTypeLeadReplacement` marker-half pattern).
- Arm one expansion state storing the peel, pending lead, and overtype suffix: Backspace → apply `peel`, reopen completion, never re-expand; Tab → insert lead or consume once (focus guard); letters → absorb per [the overtype resolution](#overtype-absorption-after-expansion) (`=`/`x=` only); any other edit/caret move disarms; ⌘Z → literal typed text, one-shot suppression.
- **Submit guard:** Return with an eligible expansion request in flight resolves it first (hold-Return precedent), so `=f⏎` can never submit an unexpanded `=f`. Optional 350 ms Return-grace for the transition.
- Underline each row's `accelerator` (its minimal unique prefix, additive per-row field) in the menu so vocabulary drift is visible — cld's cheap, high-value teaching touch.
- Measure real on-Mac keystroke-to-expansion latency during review; if it cannot land between real keystrokes, fall back to gem's `capture-rewrite --expand-types` + `CaptureTypeAheadHold` design (documented in `__gem` §4–5). Gate with the exact-SHA macOS CI run.

### Phase D in bob-plugins

**Picker alignment.** Suppress unconfigured "new"/"split" rows in the Obsidian Pomodoro pickers when `configured_themes` is non-empty; deploy with `bob plugins sync`. Depends on Phase A's decision record.

## Risks

- **Vocabulary drift** silently changes prefixes (adding `REVIEW` kills one-key `#r`). Fails safe to the menu; accelerator underlines make it visible; per-type configured keys (cld's option E) stay the escape hatch if collisions ever become common.
- **Fast typing** remains the hard part even with the mitigations: a key typed inside the request window can suppress expansion (acceptable) — the engineering must ensure it can never corrupt the draft or submit a half-token (generation tags + submit guard are the invariants to test, including delayed/reordered replies, panel hide, and config/process-client changes mid-flight).
- **Muscle-memory transition** (`#fix⇥`, `=f⏎⏎`): Tab-arm and Return-grace cover the common reflexes; expect a few weeks of `#fix ix`-style visible noise on `#`.
- **Closure is a behavior break**: anyone (or any script) relying on `=newname` creation gets a refusal; history and composites are untouched; unconfigured vaults unaffected.

## Verified ground truth

The lead re-verified every load-bearing claim this session (bob-cli at `a1668b17`, bob-mac-capture master, live config and vault):

- **The task text** commits to three things only: expansion for `#<type>` after one key, a trailing space (`#fix ␣`), and one Backspace restoring `#` with the type menu reopened. The `=` / `x=` extension and the custom-name question come from the request, not the vault task. The task's work log holds only this swarm's own entry — no in-flight implementation.
- **Vocabulary and usage.** `types:` = 7 names, first letters all distinct. `bob types list`: 7 configured / 77 known / 71 hidden. Three independent censuses agree custom names are behaviorally dead: **0 non-type name components across ~670–738 named sessions since 2026-10-20** (cld, gem; grk cites `research:202611/pomodoro_names_follow_task_types` — November was 0/94). Last custom components (`MEMORY`, `PUBLIC`, `BUGS`) were 2026-10-19; last inventory-label use (`MISC`, `LATER`, `NEW FEATURES`) was 2026-09-29.
- **`#` is already a closed vocabulary.** Commit resolution is exact — `type_marker.rs`: "Prefixes never match" — and unconfigured names refuse with `type_not_configured`. Only `=` / `x=` still create arbitrary names (the `creation_candidate` rows in `capture_complete/theme_menu.rs`, soft `theme_not_configured` warning).
- **Completion ranking mixes ranks.** `task_types.rs::match_rank` is exact (0), prefix (1), **substring (2)**; a refused `typed` row is appended for any non-exact query; a leading-edge marker's replacement appends one space iff the next byte is not whitespace; trailing markers get no space; `=`/`x=` replacements cover only the name span (timing/counts preserved) and never append a space. Live probes in multiple reports: `#o` returns CHORE (substring) plus a refused row — so "exactly one usable row" is **not** uniqueness.
- **Commit matching for `=`/`x=`** is whole-slug-then-prefix against today's ledger (`capture_pomodoros.rs::select_named`, verified: "slug-then-prefix for plain selectors… `#"BOB"` never prefix-matches an open `BOB BUILD`").
- **The Mac machinery both architectures need exists**: 50 ms analysis debounce (`debounceNanoseconds = 50_000_000`), `CaptureTypeAheadHold` with `holdInputUntilRewrite` on the un-debounced rewrite lane, `typeLeadPeel` / `consumeTypeLeadBackspace`, requirement/drawer overtype arms, and `applyTabEditorAssist` (Tab with no menu open escapes editor focus).
- **One major factual correction:** gem's architecture pick rested on the claim that `capture-rewrite` "already reads `load_theme_sources()` + `load_type_leads_config()`". **That is false.** The generated CLI doc and `capture_rewrite.rs` confirm the lane is *"purely lexical except bounded route-policy reads"* (notebook frontmatter, album heads) — it loads no theme catalog and no leads config. A type-prefix rule would be the lane's first catalog-dependent behavior, a real contract change.
- **Governing decisions** (roster + records read this session): `decisions:mac-capture-is-a-thin-client` (bob is the only grammar authority; the app may filter/rank, never decides syntax; JSON grows additively via `decodeIfPresent`), `decisions:capture-sigils-say-where-what-how` (commit matching stays exact; "prefix assistance never decides what exists" — editor expansion that writes the full name before commit is compliant), `decisions:capture-reserves-clock-tags` (`#off`, `#on`, `#offclock`, `#off-clock`, `#untracked` are tags, never types), `decisions:theme-hide-is-recent-only` (hide affects suggestion rows only; typing stays unchanged), `decisions:pomodoro-theme-is-one-component` (identity by `normalize_component` key), `decisions:open-pomodoro-names-follow-task-links` (names agree with Task Links; labels/containers exist), `decisions:bob-cli-releases-ride-a-daily-train` (`!` for behavior breaks, no version edits).

## Consensus core

These points were reached independently five times (all five reports) and survive verification; treat them as settled:

1. **bob computes uniqueness; the Mac applies bytes.** Client-side "one visible row" counting is wrong (`#o` → CHORE substring; `=f` → FIX + create `#"F"` + a running utility row) and would violate the thin-client decision.
2. **Prefix-only matching.** Substring matches (`match_rank == 2`) never trigger or block expansion. `#o` must never become `#chore `.
3. **Domain = the configured `types:` vocabulary**, compared on normalized keys/slugs, never the truncated/filtered menu, history names, inventory labels, or refused/create/utility rows. No configured vocabulary → the feature is off entirely.
4. **Reserved clock tags compete as blockers in `#` context.** A future `OPS` type must not swallow `#o` before `#off` / `#on` can be typed. Zero cost today.
5. **Conservative rule for nested names.** If `FIX` and `FIXES` were both configured, `#fix` matches two prefixes and stays a menu; only `#fixe` expands. An exact-wins hybrid would steal the longer name from fast typists.
6. **Reuse each candidate's existing server replacement verbatim** — leading `#` gets the trailing space, trailing `#` doesn't, `=`/`x=` get no space ever and preserve counts/timing/hash/quote spelling (`=3f` → `=3fix`, `=f3` → `=fix3`, `=#2fa` stays hashed). "No space on `=`/`x=`" is already the wire rule, not a new requirement.
7. **Never expand on**: empty query, quoted/escaped input (`#"…`, `=#"…`, `\#`), non-typing edits (paste, deletion, caret move, undo/redo, stash restore, template insertion, IME composition), ineligible contexts (drawers, sections, headings, wikilinks, `=/` split, `=*` merge, shell completion).
8. **Reversibility.** One Backspace on an untouched expansion restores the pre-expansion state and reopens the menu; the restored state never re-expands (it is ambiguous/empty by construction). ⌘Z restores the literal typed text with one-shot re-expansion suppression.
9. **Expansion edits the draft only.** It never starts or records a Pomodoro, never retypes a task, never submits. Commit matching stays exact (grammar untouched).
10. **Additive, version-skew-safe wiring.** Older app + newer bob: field ignored. Newer app + older bob: field absent, today's menu. No lockstep release.

## Disagreements resolved

### Transport via capture-complete field or capture-rewrite rule

Four reports (cdx `type_expansion`, cld `auto_accept`, grk `auto_apply`, mus `unique_expansion` — the same design under four names) put an **additive object on `bob capture-complete`**. gem alone proposed a new `expand_type_prefix` rule on `bob capture-rewrite --expand-types` (grammar 40 → 41), driven by the un-debounced rewrite lane plus `CaptureTypeAheadHold`.

**Resolution: the completion lane wins, with one borrowed idea.** Reasons:

- gem's factual premise (rewrite already reads theme config) is wrong (see [verified ground truth](#verified-ground-truth)); the rule would break the lane's documented "lexical except bounded route reads" contract and would make letters rewrite triggers for the first time.
- The uniqueness computation wants data `capture-complete` already loads — the catalog *and* today's ledger rows (needed as blockers; see [the uniqueness domain](#uniqueness-domain-for-pomodoro-names)) — while `capture-rewrite` is fast precisely because it reads neither.
- The additive-field pattern (`initial_selection`, `lead`, `override`) is proven; no grammar bump, no new flag, shell completion (`build_for_shell`) naturally omits it.
- gem's **latency critique is still real and must be engineered around**: 50 ms debounce + ~20–80 ms subprocess means the expansion lands well after fast follow-up keys. Mitigations, in order: (a) **bypass the debounce for this narrow trigger** — a single character typed at a collapsed caret inside an eligible field (cdx proposed exactly this); (b) **generation-tagged application** — a response applies only if draft, caret, and request generation still match, so stale results drop harmlessly; (c) **a submit guard** — Return while an expansion request is in flight resolves or re-requests before capture, reusing the existing deferred-edit/hold infrastructure (`meaningChangingRewriteHold` precedent), so a fast `=f⏎` can never silently submit `=f`.
- Fallback, explicitly documented: if on-Mac measurement shows the completion lane still cannot land expansions between real keystrokes, gem's rewrite-lane design is the worked-out plan B (its §4–5 are implementation-ready). The failure mode of the completion lane is "expansion sometimes doesn't fire for very fast typists", which is safe-but-inconsistent, never corrupting.

[The pending-Return safety diagram](#figure-pending-return-safety) shows the order of events when Return races an in-flight expansion: stale responses drop, and the held Return resolves or re-requests before capture.

<div id="figure-pending-return-safety">

```mermaid
---
title: "Proposed: how is a fast Return kept safe?"
config:
  sequence:
    actorMargin: 30
    messageMargin: 22
    boxMargin: 7
    width: 135
    height: 45
    mirrorActors: false
---
sequenceDiagram
  autonumber
  participant T as Typist
  participant M as Mac capture panel
  participant B as bob
  T->>M: Type eligible =f
  M->>B: capture-complete<br/>No debounce
  opt Return while pending
    T->>M: Return
    M->>M: Hold submission
  end
  B-->>M: auto_apply response
  alt Draft, caret, generation match
    M->>M: Apply replacement<br/>Edit draft only
  else Response is stale
    M->>M: Drop response<br/>Preserve current draft
  end
  opt Return is held
    M->>M: Resolve or re-request<br/>before capture
    M->>B: capture resolved draft
  end
```

_Stale replies leave the draft intact; a held Return resolves expansion before capture, and expansion alone never submits._

</div>

### Type leads as marker-only or expand-with-lead

**Marker-only (4 reports) vs expand-with-lead (gem).** gem argued expansion should insert the configured lead too (`#f` → `#fix Fix `) with a 2-step Backspace, because 5/7 types have leads covering ~84% of Pomodoros. The other four chose **marker-only expansion with the lead armed on Tab**, and that is the right call:

- The vault task literally specifies `#f` → `#fix ␣` and one Backspace → `#`.
- Prior research (`research:202611/capture_type_lead_words`) rejected auto-inserting leads without the consent gesture; the lead is title text, not vocabulary.
- cld quantified it: marker-only + Tab is expected-keystroke-cheaper for every type except FIX, where it loses by under a third of a key.
- Leads are not "dead code" under marker-only: **Tab while the expansion arm is live inserts the lead**, so the existing `#f⇥` reflex produces byte-identical `#fix Fix ▌` through the existing `applyTaskTypeLeadReplacement` path, and the existing lead peel still works on top.

### Custom-name closure as a prerequisite

**Is custom-name closure a prerequisite for `=` / `x=` expansion?** cld and gem said yes (an open vocabulary means `=f` legitimately denotes "create F", so uniqueness is unprovable); cdx, grk, and mus said no (exclude create rows from the uniqueness domain; they remain reachable via explicit accept or Backspace).

**Resolution: not a prerequisite, but do it anyway, as its own change.** Excluding `creates_pomodoro` rows from the domain is a coherent policy — the create row stays in the *menu* whenever uniqueness fails and never blocks it — so expansion ships independently. But closure is what the request gestured at, Bryan states he is ready, the usage data shows zero cost, and closure removes the two residual uglinesses: typing a custom name that shares a configured prefix costs an Undo, and a fast unexpanded `=f⏎` would otherwise silently create a session named `F` (after closure it refuses with teaching copy instead). Sequencing both ways works; landing **closure first** makes the expansion's `=`/`x=` domain nearly tautological.

### Uniqueness domain for Pomodoro names

**Uniqueness domain for `=` / `x=`.** mus and gem wanted configured-types-only; grk and cdx add **today's selectable ledger names as blockers**. grk/cdx are right while anything non-type can be open today: with an open custom `BOB`, `=b` must not snap to `=build` and steal the session the user meant. Rule: a Today selectable row that prefix-matches and is not the same type identity blocks expansion (menu stays). Create rows, `requires_name` utilities, the running-session utility row, and substring rows never count either way. After closure, Today names collapse into configured types and composites, and this guard becomes almost free. Composites stay conservative: an open `BUILD + READ` with no plain BUILD row means `=b` shows the menu rather than guessing (cdx's probe shows commit-side prefix matching would target the composite; don't let expansion silently pick that).

### Hidden configured types

cld/gem: hidden types compete fully (hide is Recent-only; typing unchanged). mus/cdx: hidden types **block uniqueness but are never expansion targets** (exact match still works). grk: hidden join on exact match only, like today's menu.

**Resolution: block-but-never-target (mus/cdx).** Auto-writing a hidden name into the draft is functionally a suggestion, which `decisions:theme-hide-is-recent-only` says hide suppresses; refusing to *target* hidden names while letting them *block* keeps both the hide gesture and prefix stability honest. (Today no configured type is hidden, so this costs nothing.)

### Overtype absorption after expansion

cld: absorb remaining name letters everywhere (muscle-memory `#fix` typed through the expansion). gem: **never absorb letters on `#`** — prose starts immediately after the marker, so after `#r` → `#read ␣` an absorbed `E` would silently eat the first letter of "Email triage" (one-in-a-few-dozen captures, silent title corruption); absorb letters **only on `=` / `x=`** where no letter can legally extend a complete type name without changing it, plus at most one redundant Space on `#`. grk: no holds/absorption in v1 at all, generation tags only. cdx: cautious; test rapid full-name typing first.

**Resolution: gem's split is correct.** Absorb case-insensitive remaining-slug letters on `=`/`x=` while the expansion is untouched; on `#` absorb only one redundant immediate Space; never absorb letters on `#`. The cost is that muscle-memory `#fix` typed through an expansion briefly yields visible `#fix ix` — noticeable and fixable — versus cld's silent title corruption, which is worse. Revisit after a transition period; grk's no-absorption position remains the fallback if the arms prove fiddly.

### Tab and Return just after expansion

Merged design: **Tab while armed** inserts the lead when one applies (old `#f⇥` reflex preserved) and is otherwise consumed once as a no-op — the second half matters because with the menu closed, `applyTabEditorAssist` otherwise lets Tab eject editor focus (gem's catch). **Return**: first Return after `=f` → `=fix` now submits (old muscle memory expected accept-then-submit); cld's optional ~350 ms grace window (Return-within-grace acts like Tab) smooths the transition and can be removed after a few weeks if telemetry shows it idle. The submit guard from [the transport resolution](#transport-via-capture-complete-field-or-capture-rewrite-rule) covers Return racing the in-flight expansion.

### Backspace revert target

Three formulations — "restore the pre-trigger draft" (cdx), "longest ambiguous prefix" (cld), "trigger minus the last typed character" (gem) — **coincide** whenever expansion fires at the first unique character of live typing, which is the only time it fires. Today that is always `#`, `=`, `=3`, `=#`, `x=`, `x=2`, exactly matching the vault example. In a future `BUILD`+`BUG` vocabulary, `#bui` → `#build ␣` reverts to `#bu` with the filtered menu open. Reverting `=fix` lands on bare `=`, which by design has no menu (bare `=` is a complete start-next action with live preview); `=#f` and `x=f` reverts reopen their name menus. cld's optional A7 (make bare `=` open the start-name menu unselected) is a separate idle-view change — nice for discoverability, not required; flag it as its own small decision.

## About this report

**Date:** 2026-12-01 · **Lead:** consolidation of five independent swarm reports (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`, in this directory) plus the lead's own verification pass. **Task:** `~/bob/bob.md ^type-cmpl-in-one-key` — *"Make `#<type>` capture panel expansion happen after a single key press!"* with the committed example `#f` → `#fix ␣` and one Backspace restoring `#` and re-opening type completion.

### What the companion reports add

- `__cdx` — deepest on reversibility receipts, undo/redo, IME/UTF-16 offsets, the pending-submit race, and why menu-row counting fails; strongest test matrix.
- `__cld` — the usage censuses, expected-keystroke lead analysis, accelerator idea, Return-grace, and the full closure design with refusal copy.
- `__grk` — the cleanest wire shape (`auto_apply` + `peel`), the uniqueness-domain formulation with Today-name blockers, and the two rendered figures (`unique_apply_rule.png`, `today_vs_proposed.png`).
- `__mus` — the `=`/`x=`-aren't-task-type correction, hidden block-not-target rule, and the narrow-vs-wide domain framing.
- `__gem` — the latency measurements, the `#`-vs-`=` overtype asymmetry, the Tab focus-escape trap, the end-to-end behavior matrix, and the fully specified rewrite-lane fallback (note its premise about rewrite reading theme config is corrected in [verified ground truth](#verified-ground-truth)).

### Sources

- `~/bob/bob.md ^type-cmpl-in-one-key` (verified 2026-12-01).
- bob-cli `a1668b17`: `src/native/capture_complete/{task_types,theme_menu,pomodoros,model,engine}.rs`, `src/native/capture_language/{type_marker,completion,rewrite}.rs`, `src/native/capture_rewrite.rs`, `src/native/capture_pomodoros.rs` (`select_named`), `docs/reference/cli/capture-rewrite.md`, `docs/task-types.md`, `docs/capture.md`.
- bob-mac-capture (master): `CapturePanelModel.swift` (debounce, holds, `isMeaningChangingAlias`, `typeLeadPeel`, overtype arms), `CapturePanelController.swift` (`applyTabEditorAssist`, delete-backward chain, `CaptureTypeAheadHold`), `AGENTS.md` (macOS CI gate).
- Decisions read this session: `mac-capture-is-a-thin-client`, `capture-sigils-say-where-what-how`, `capture-reserves-clock-tags`, `theme-hide-is-recent-only`, `pomodoro-theme-is-one-component`, `open-pomodoro-names-follow-task-links`; roster `roster:decisions`.
- Prior research: `research:202611/capture_type_lead_words/capture_type_lead_words.md`, `research:202611/pomodoro_names_follow_task_types/pomodoro_names_follow_task_types.md`.
- The five swarm reports in this directory, each independently probed live `bob capture-complete` / `bob capture --dry-run` and the vault census.
