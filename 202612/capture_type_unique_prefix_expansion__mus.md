# Capture-panel task-type completion on minimal unique prefix (`#`, `=`, `x=`) — research (`__mus`)

- Researcher: `mus` (independent swarm member; did not consult `__cdx` / `__cld` / `__grk` / `__gem` reports).
- Date: 2026-12-01. Vault host context: `~/bob/bob.md` task `^type-cmpl-in-one-key`.
- Question: should the capture panel auto-expand task-type completion after the
  minimal characters needed to uniquely identify a configured task type, do the
  same for `=` / `x=`, and disallow custom pomodoro names to make that safe?

## TL;DR

Yes, with adjustments. Today's 7-type vocabulary (`BUILD CHORE FIX MEET PLAN READ
WRITE`, see `~/.config/bob/config.yml` `types:`) has distinct initials, so `#f` →
`#fix␣` works today — but hard-coding "one key" is wrong. Implement general
minimal-unique-prefix expansion over the **configured** vocabulary, computed
**server-side** (thin-client rule), surfaced additively, applied client-side as a
reversible splice. Do **not** insert a trailing space for `=` / `x=`. Do **not**
hard-disallow custom pomodoro names yet: keep the create path reachable via
explicit accept and let unique-prefix expansion cover only the configured set,
with Backspace/⌘Z undo as the escape hatch. Close the vocabulary later only if
telemetry/usage shows the escape hatch is never used.

Concretely: add one additive hint to `bob capture-complete` (e.g.
`unique_expansion` on `task_type`, `pomodoro_start_name`, `pomodoro_past_name`
responses), compute it from `types:` config order + `normalize_component` /
`selector_slug` prefix relations, and have Mac Capture apply the candidate's own
`replacement` + `cursor_after` through the existing Tab-accept path when the hint
is present. Gate everything on "a `types:` vocabulary is configured"; without one
keep today's menu.

## Source task and what it actually says

`~/bob/bob.md` (checked 2026-12-01):

```text
- [/] #task Make `#<type>` capture panel expansion happen after a single key press! [fresh:: 2026-12-01] ^type-cmpl-in-one-key
    - [ ] Pressing backspace should reverse the expansion and re-trigger task type completion.
    - Notes: Ex: Typing `#f` should expand to `#fix `. Pressing backspace at that
      point should result in `#` and re-trigger task type completion.
```

So the committed requirement is only about `#<type>`, plus reversible Backspace.
The swarm prompt adds two extensions I was asked to evaluate, not blindly accept:

1. do the same for `=` and `x=`, without a trailing space;
2. possibly disallow custom pomodoro names.

Both need correction (see §3 and §5).

## 1. Current behavior (bob-cli side)

### 1.1 `#` is `task_type` completion; `=` / `x=` are not

- `#` at either item edge opens `task_type` completion. Lexer:
  `src/native/capture_language/type_marker.rs` (`scan_line`,
  `scan_line_with_positions`, `completion_at`, `completion_at_raw`).
  Dispatch: `src/native/capture_language/completion.rs`
  `completion_field_at*` → `CompletionContext::TaskType` (line ~2405), with
  `query` = decoded type name, `replacement` = whole marker (`#` included),
  `bare_name: false`.
- `=name` / `=<X>name` / `=<X>#name` is `CompletionContext::PomodoroStartName`
  (`pomodoro_start_name_field_at`, `named_start_name_at`). `x=E…` is
  `CompletionContext::PomodoroPastName` (`pomodoro_past_name_field`), plus
  `PomodoroPastSegment` for the `~` suffix and link-tail fields. Help text
  (`bob capture-complete --help`) states this explicitly; `task_type` help
  paragraph covers only marker-position `#<type>`.
- Correction to the prompt: `=` / `x=` do **not** "trigger task type completion"
  today. They trigger **pomodoro-name completion** whose rows happen to be built
  from task-type-derived history plus today's ledger entries
  (`src/native/capture_complete/pomodoros.rs`, `theme_menu.rs`). Any "do the same
  for `=` / `x=`" work is therefore a second feature over two different contexts,
  not a free reuse of the `#` path. The report keeps the prompt's shorthand but
  the implementation must branch on context.

### 1.2 `task_type` candidate construction today

- Builder: `src/native/capture_complete/task_types.rs` (`build`,
  `build_for_shell`, `build_inner`). Source: `Catalog::load_for_completion`
  (`src/native/pomodoro_themes/mod.rs`) with `extra_keys` = normalized query so
  a never-used typed string still loads.
- Ranking: `match_rank(name, key, query)` — exact (`0`), prefix (`1`),
  substring (`2`), else filtered out; empty query shows all non-hidden in
  `rows_in_empty_order`. Hidden rows stay eligible only on exact match
  (`rows_in_empty_order`, `build_inner`).
- Replacement: `replacement_for(name, key)` in
  `src/native/capture_language/type_marker.rs` → `#slug` when the slug
  round-trips (`selector_slug(name)` in `src/native/capture_language/line.rs`),
  else `#"NAME"` literal. Then `candidate()` in `task_types.rs` appends one
  space iff `leading && next char is not whitespace`. So `#fix` at a leading
  edge becomes `#fix␣`; attached/trailing markers get no space. `cursor_after =
  replacement.start + replacement.len()`.
- Typed fallback: if no exact match and `canonical_theme_name(query)` is valid
  (`src/native/task_fields.rs` → `capture_pomodoros::canonicalize_pomodoro_name`
  → `capture_drawers::is_pomodoro_name`), push a `typed` candidate. Its
  `refused` is `type_not_configured` when
  `resolve_accepted_type_name(catalog, name, false)` is `None`
  (`type_marker.rs`). Shell completion never inserts refused rows
  (`capture-complete --help`, `cli.rs`).
- Refusal rule (PT12 + help): with a configured `types:` vocabulary, `#`
  **refuses** unconfigured names at commit. Without a vocabulary, history names
  (minus inventory labels) are accepted. This is the one place custom names are
  already closed.
- Truncation: empty query shows at most 12 rows when configured, else 5
  (`build_inner`); non-empty shows at most 12. `similar_to`, `current` /
  `inherited` / `effect` (`Set`/`Clear`/`Keep`), `subject` (`new`/`existing`),
  `theme_suggestion`, and editor-only `lead` (`attach_leads`, `probe_lead`)
  ride along. `lead` only applies to leading new-task markers with whitespace
  to line end, and is irrelevant to minimal-prefix expansion except that
  expansion must run before lead insertion (expand `#f` → `#fix␣`, then leads
  appends `Fix␣` → `#fix Fix ▌` per `config.yml` comment).

### 1.3 `=` / `x=` candidate construction today

- `pomodoro_start_name` / `pomodoro_past_name` rows come from
  `src/native/capture_complete/pomodoros.rs` (`pomodoro_candidates`,
  `pomodoro_past_candidates`, `today_start_rows`,
  `pomodoro_name_candidates_from_entries`) composed by
  `src/native/capture_complete/theme_menu.rs` (`compose`, `compose_task_aware`).
  Menu order PT7: Today matches → Recent exact/prefix → create row → Recent
  substring → utilities (`requires_name`, running entry last).
- Create row: `canonicalize_pomodoro_name(query)` → `creation_candidate` whenever
  no exact Today/Recent match and the day file can place (`can_place`). It
  carries `creates_pomodoro: true`, canonical `name`, and PT8
  `lossless_replacement` (`slug` vs `#"NAME"`). Unlike `#`, there is **no**
  `type_not_configured` refusal here: any valid new spelling creates. That is
  the "custom pomodoro name" the prompt means.
- Bare vs hash: `bare_name` flag + `apply_bare_start_name_replacements`
  (`pomodoros.rs`): bare-spellable names drop `#` (`=fix`), others keep it
  (`=#c++`, `=#"DEEP WORK"`). Timing bytes flank (`=3fix`, `x=3fix`,
  `=fix3`); replacement covers only the name part, never timing/counts/`!`/
  second-`=`/`@<D>`/suffixes. So "no space on expansion" is already the wire
  rule for these contexts — just reuse `replacement` + `cursor_after` verbatim.
- `x=` additionally has count/repair/timing/link-tail/segment sub-grammars that
  must never expand (`past_token_len`, `past_name_extent`,
  `pomodoro_past_segment_field_at`, `pomodoro_past_link_tail_field`). Expansion
  applies only when the field context is exactly `PomodoroStartName` /
  `PomodoroPastName` and the cursor is inside the name span, never on `=<X>`,
  `#` byte itself, counts, `!`, `~`, `,` separators.

### 1.4 Capture-panel (Mac) side today

- `docs/reference/mac-capture/capture-panel.md` ("Inline completion", "Editor"):
  panel calls `bob capture-complete --all-tasks --cursor BYTE --format json`,
  applies server `replacement` + `cursor_after` exactly, 50 ms debounce, `#`
  plus letter at either edge opens the type menu, bare `#` opens it
  unselected (`initial_selection: "none"`), Return captures as-typed, Tab takes
  first row.
- Precedents for single-key accept already exist and should be reused:
  typing `+` after a partial route accepts the selected route and opens the
  task picker; `,` accepts + rewrites to `+`; `^`/`:`/`+` after `@route:id`
  switch separators via `capture-rewrite`; `@@` triggers rewrite;
  `x1`+`2` auto-inserts `,` in close lists. All are client-applied splices of
  server bytes with one-step Undo. Minimal-prefix expansion should follow that
  pattern, not invent a new transport.
- Thin-client boundary (`decisions:mac-capture-is-a-thin-client`, read
  2026-12-01): bob-cli owns grammar/completion/preview; the app "may filter or
  rank what bob returned, but never decides syntax itself". Uniqueness over the
  vocabulary is a grammar/vocabulary fact, so the **server must compute it**.
  Client-side "exactly one row returned" is not sufficient (see §4.1).

## 2. Vocabulary facts that make this tractable — and fragile

- Configured: `BUILD CHORE FIX MEET PLAN READ WRITE` (7, `types:` in
  `~/.config/bob/config.yml`; `bob types list` confirms 7 configured, 77 known,
  71 hidden). Each initial is distinct (`B C F M P R W`), so one letter
  suffices **today**. This is a coincidence, not a contract.
- Any new type can break single-key uniqueness (`BUG` vs `BUILD`, `REVIEW` vs
  `READ`). The implementation must compute minimal unique prefixes generally
  (trie over normalized keys/slugs), not "expand after 1 char".
- Normalization matters: key = `normalize_component`
  (`src/native/plan_budget/mod.rs`: collapse whitespace, lowercase); slug =
  `selector_slug` (`line.rs`); display = most-recent spelling. Matching is
  ASCII case-insensitive on slugs. `canonical_theme_name` rejects `+` and empty
  (`task_fields.rs`); `is_pomodoro_name` (`capture_drawers.rs`) requires
  leading alnum + at least one uppercase letter. Prefix must be evaluated on
  the same normalized forms the ranker uses, or `#f` and `#F` diverge.
- Special spellings that can never be "typed bare" and need `#`/literals:
  names with `-`, trailing digits, leading digits, close shapes (`x`, `2x`),
  `C++`, multiword (`DEEP WORK` vs `DEEP-WORK` distinct by key). Expansion must
  emit the row's own `replacement` (which already encodes `#` vs `#"…"` vs bare)
  rather than re-deriving spelling client-side (PT8 lossless acceptance,
  `theme_menu.rs::lossless_replacement`).

## 3. What "minimal unique prefix" should mean (proposed contract)

For `#` (`task_type` context only):

- Consider the **configured vocabulary** when present (`catalog.configured() ==
  Some(true)`); else disable auto-expansion (fall back to today's menu). Do not
  consider history-only names, hidden-state, Today rows, `similar_to`,
  substring matches, inventory labels (`LATER MISC NEW FEATURES` are storage,
  not types), or the `typed` refused row. Hidden configured types: include in
  the trie (they are still types) but never auto-expand to a hidden spelling
  unless the query already exactly equals it — otherwise typing would surface a
  name Bryan hid. Simplest consistent rule: hidden keys participate in
  *blocking* uniqueness (they prevent expansion of a shared prefix) but are
  never expansion *targets* except on exact match.
- A query `q` (decoded, normalized the same way as `match_rank`) auto-expands
  to configured type `T` iff: `q` is a non-empty strict prefix of exactly one
  visible configured type's slug/key (case-insensitive), and `q` is not itself
  an exact match of a different visible type, and `T` needs no literal quoting
  beyond what its own `replacement` already encodes. Single-char `q` qualifies
  only when initials are distinct (true today, not guaranteed).
- Only prefix matches count. Substring matches (`match_rank == 2`) must not
  block or trigger expansion; otherwise `#ead` (substring of `READ`) would
  spuriously expand.
- Emit the matched row's server `replacement` + `cursor_after` exactly
  (including the leading-space rule and literal quoting). For `#` leading
  markers that means the trailing space; the panel's Backspace handler then
  deletes the whole splice in one step back to `#` + re-fetch (per bob.md).

For `=` / `x=` (`pomodoro_start_name` / `pomodoro_past_name` only):

- Same configured-type trie, but the *target set* question is open. Two
  defensible scopes:
  - (a) **Narrow (recommended): single-component configured types only.**
    Expand `=f` → `=fix`, `x=f` → `x=fix` using the same 7-type trie, reusing
    the bare/hash spelling rule. Do not consider Today's composite names
    (`BOB+SASE`), Again rows, or history-only names. Rationale: `=`/`x=` names
    are full Pomodoro names (possibly multi-component), but the prompt asks for
    "task type name" expansion; composites need `+` handling and full-name
    ranking, which is a larger feature.
  - (b) Wide: today's entries + history + configured, i.e. "unique among what
    the menu shows". Rejected: menu is truncated (5/12 caps), Today order and
    `requires_name`/running rows pollute uniqueness, and composites make
    "minimal prefix" ill-defined (`B` could mean `BUILD` or `BOB+SASE`).
- No trailing space in either scope (already the wire rule). Preserve timing
  bytes; only the name span is replaced. Never expand on `=<X>` / `#` byte /
  counts / `!` / `~` / `,` / link tails / segment suffixes.

## 4. Where to implement (thin-client-compliant)

### Option A — server hint + client splice (recommended)

- `capture-complete` adds one additive field on the three contexts, e.g.
  `unique_expansion: { replacement, cursor_after, key } | null`, set exactly
  when §3 holds. Alternatively per-row `auto_expand: true` on the single
  qualifying row — equivalent, but a top-level hint is cheaper for the client
  than scanning rows. Additive JSON only (new optional field, `schema_version`
  stays 1); older Mac builds ignore it and keep today's menu (protocol rule in
  `docs/reference/mac-capture/protocol.md`).
- Mac panel: when the hint is present **and** the visible draft still equals
  the submitted draft (same guard as the `+`/`,`/`@@` rewrite lane), apply the
  splice immediately, move caret to `cursor_after`, announce via the existing
  completion announcement path, and push one Undo step so Backspace/⌘Z restores
  the pre-expansion query and re-fetches (satisfies `^type-cmpl-in-one-key`).
  No new key handling beyond the existing inline-completion splice + Undo.
- Why server-side: returned lists are truncated/filtered; "exactly one row
  shown" ≠ "exactly one type matches". Only the server sees the full
  configured set + normalization + hidden/inventory/exempt flags. Client-side
  counting would also duplicate `match_rank`/`selector_slug`/`normalize_component`
  in Swift, violating the thin-client decision.

### Option B — `capture-rewrite` single-key rule (close second)

- Add a rewrite rule parallel to `expand_hash_alias` / route `+` acceptance:
  after inserting the typed char, if §3 holds, return a `DraftRewrite` that
  expands to the full marker. Reuses the rewrite lane the panel already calls
  per keystroke for `+ , ^ : . @@ / \` (see `rewrite.rs`, `capture-panel.md`
  "Typing `+`…/`,`…/`^`…").
- Pros: single transport for all single-key expansions; Undo already defined.
  Cons: doubles subprocess traffic per keystroke (complete + rewrite) unless
  the panel already calls rewrite on those keys; harder to gate on menu state.
  Prefer Option A unless the Mac team wants all expansions on one lane.

### Option C — client-only counting (not recommended)

- Expand when the fetched menu has exactly one non-refused, non-create row.
  Zero server change, but wrong whenever truncation hides a second match, when
  substring vs prefix differ, or when normalization differs between Rust and
  Swift. Also forces Swift to reimplement slug/key rules. Violates the spirit
  of `mac-capture-is-a-thin-client`. Do not do this.

Performance note: uniqueness is a trie/prefix-count over ≤ ~dozens of
configured keys — negligible vs the existing `Catalog::load_for_completion`
scan. No new filesystem reads; compute from the already-loaded `Catalog` in
`build_inner` / `theme_menu::compose`. Stays within the PT3 +5 ms p95 budget.

## 5. Custom pomodoro names: the actual trade-off

- What they are: `=` / `x=` today accept **any** valid new spelling via the
  create row (`canonicalize_pomodoro_name(query)` → `creation_candidate` in
  `theme_menu.rs`). `#` does not (unconfigured `#` is refused
  `type_not_configured`). So "disallowing custom pomodoro names" means closing
  `=`/`x=` to the configured 7, a breaking behavior change carried on the
  release train (`!`, no version edits per
  `decisions:bob-cli-releases-ride-a-daily-train`).
- Why the prompt suggests it: with an open vocabulary, **any** prefix could be
  the start of a new custom name, so auto-expansion can steal keystrokes. E.g.
  Bryan invents `FOCUS`: typing `=f` would snap to `=fix`, forcing Undo before
  `FOCUS` is typable. If custom names are truly unused ("historical artifact"),
  closing the vocabulary removes the ambiguity and makes §3 airtight.
- Why not to hard-close yet:
  1. Evidence is missing. `bob types list` shows 77 known vs 7 configured —
     history has many non-configured spellings. Some may be one-off experiments,
     but composites (`BOB+SASE`-style), `MEET` variants, and ad-hoc `x=` past
     records may still be in active use. A hard refusal would break `=myidea`
     and `x=myidea` captures that succeed today, with no migration path in the
     prompt.
  2. `#` already refuses custom types, so the `#` half of the feature needs no
     vocabulary closure at all. Only `=`/`x=` need the decision.
  3. Reversible expansion already mitigates the theft: `#f` → `#fix␣`,
     Backspace → `#` + menu. The cost of a false expansion is one keystroke,
     not data loss. The same holds for `=f` → `=fix` with Undo.
- Adjusted requirement (recommended): **keep custom names reachable, but make
  them explicit.** Auto-expand only over the configured set per §3; the create
  row stays available for anything else via continued typing + Tab/Return (or
  typing past the expansion and Undoing once). Document that typing a custom
  name sharing a configured prefix costs one Undo. Revisit a hard refusal only
  after observing that nobody pays that cost. If Bryan insists on closure now,
  do it as a separate breaking change (`=`/`x=` return `type_not_configured`
  like `#`, create row becomes a refused no-op with teaching copy), not
  bundled silently inside "expansion".

## 6. Critique of the plan as stated

- Good idea, with real capture-speed payoff. Capture is keystroke-counted work;
  `#fix` today costs `# f i x ␣` or `# f ⇥` (menu must be open, selection
  correct). Unique-prefix expansion cuts the common case to `# f` with no
  menu dwell. The Backspace-reversal requirement is the right reversibility
  companion, and the route-`+`/`,` rewrite precedents prove the panel can do
  one-step Undo splices already.
- "After a single key press" / "after minimal chars" overfits today's initials.
  Ship minimal-unique-prefix, not one-key. With `BUG` added later, `#b` must
  stop expanding (ambiguous `BUILD`/`BUG`) and `#bu`/`#bug` take over. Tests
  must cover the ambiguous-prefix case or the feature will silently mis-expand
  after the next vocabulary edit.
- "`=` and `x=` both trigger task type completion" is inaccurate (see §1.1) and
  "no space" is already the wire rule there — restate the requirement as
  "same minimal-prefix expansion over `pomodoro_start_name` /
  `pomodoro_past_name` name spans, reusing each row's own replacement (no
  appended space), timing-aware".
- Disallowing custom names is disproportionate as a prerequisite. It converts a
  small UX win into a breaking grammar change affecting `bob capture` CLI,
  shell completion, Obsidian pickers, and `bob plan` caps, all for an ambiguity
  that reversible expansion already handles. Prefer the §5 adjustment.
- Missing from the prompt: hidden/inventory/exempt handling, literal spellings,
  leading-vs-trailing `#` space rule, child bullets (`- #f`), drawer `#` at
  bullet start (must never expand as a type), split/merge `#type` selectors
  (`=/`, `=*`, which have their own completion contexts and must be excluded),
  notebook/record `#` (sections, not types), clock tags at edges (never types
  per `decisions:capture-reserves-clock-tags`), `%` directives, and
  accessibility announcements for auto-expansion (VoiceOver must announce the
  expansion, like picker opens do). All are in scope for implementation.

## 7. Recommended solution (phased)

**Phase 0 — contract (bob-cli first, per thin-client rule).**

- Specify §3 in `docs/task-types.md` (new PT section, e.g. PT14) and
  `docs/capture.md` typing-tasks + named-start/past sections, plus
  `docs/reference/mac-capture/protocol.md` additive-field row and
  `capture-complete.md` CLI doc. Mark any `=`/`x=` refusal change with `!`
  only if Bryan chooses hard closure (not recommended for v1).
- No `Cargo.toml` / `CHANGELOG.md` edits (release train).

**Phase 1 — server hint for `#` (smallest safe slice).**

- In `task_types.rs::build_inner`, after ranking, compute §3 over
  `catalog.configured_themes()` keys. When exactly one visible configured type
  has the normalized query as a strict prefix and no other visible configured
  type shares it, set `unique_expansion` to that row's `replacement` +
  `cursor_after`. Return `null` on empty query, exact match (already complete),
  ambiguous prefix, hidden-target, literal-only edge cases, refused-only, or no
  configured vocabulary.
- Unit tests in `src/native/capture_complete/task_types.rs::tests` (or
  `tests/`): `#f`→`#fix␣`, `#b`→`#build␣` today; synthetic two-type fixtures
  for ambiguity (`BU` shared → null; `BUG` exact → null/replacement as typed);
  hidden-type blocking; inventory exclusion; literal (`C++` needs `#`);
  case-insensitivity; trailing-marker no-space; substring non-trigger
  (`#ead` must not expand to `READ`).

**Phase 2 — client splice + Backspace reversal.**

- Mac panel applies the hint via the existing inline-completion splice path,
  single Undo unit, re-fetch on Undo (same as `+`/`,`/`@@` lanes).
  Announce expansion for VoiceOver; keep `initial_selection: "none"` semantics
  for the pre-expansion menu so Return-as-typed still works before expansion.
- Gate macOS CI per repo rule (exact-SHA run to green via `/sase_monitor` or
  `scripts/dev/macos-ci-check`).

**Phase 3 — `=` / `x=` expansion (narrow scope).**

- Same hint on `pomodoro_start_name` / `pomodoro_past_name`, computed over the
  configured-type trie only (§3 narrow), name-span only, timing-preserving, no
  space. Explicitly exclude `PomodoroSplitType`/`MergeDest`/`PastSegment`/
  link tails/suffix cursors. Tests: `=f`→`=fix`, `x=f`→`x=fix`, `=3f`→`=3fix`
  (timing kept), `=#c`→`=#c++` (hash kept), `x=#b`→`x=#build`-family, ambiguous
  `=b` with `BUG` added → null, custom `=focus` still creatable via Tab after
  Undo.
- Keep the create row. Do not refuse custom names in v1.

**Phase 4 (optional, separate decision) — close the vocabulary.**

- Only if the Undo escape hatch proves unused: make `=`/`x=` unconfigured
  names refused `type_not_configured` like `#`, turn the create row into a
  teaching no-op, update `capture-syntax.md`, `task-pickers.md`, shell
  completion, and Obsidian pickers consistently. Ship as a breaking `!` on the
  daily train with a migration note (rename ad-hoc history into `types:` or
  stop using it).

## 8. Test / rollout checklist

- Rust: `just check` (or repo-configured gate) + `capture_complete`,
  `capture_language`, `pomodoro_themes`, `capture_parse` suites; new
  unique-prefix fixtures including hidden, inventory, exempt (`PLAN`), similar
  (`FIX`/`FIXES` singular/plural rule must not affect expansion), literals,
  timing (`=3`, `x=3`, trailing `3`), counts, split/merge selectors, drawer
  `#`, notebook/record `#`, clock tags, directives, child bullets, existing vs
  new subjects.
- Docs: `task-types.md`, `capture.md`, `reference/cli/capture-complete.md`,
  `reference/mac-capture/{protocol,capture-panel,task-pickers,typing-tips}.md`.
- Mac: exact-SHA macOS run green before merge; verify 50 ms debounce +
  expansion race (stale hint must not apply to a changed draft), Undo single
  step, VoiceOver announcement, `x=` bound/assist interplay
  (`capture-panel.md` assist section), and older-bob fallback (no hint → menu).
- Release: daily train only; no manual version edits.

## 9. Open questions for Bryan (need answers before planning)

1. Confirm the `=`/`x=` scope: single-component configured types only (my
   recommendation), or full Pomodoro-name uniqueness including Today's
   composites and history? The latter is a bigger feature.
2. Confirm custom names stay allowed in v1 (explicit-create escape hatch) vs
   hard refusal now. I recommend the former; a hard refusal is breaking.
3. Confirm hidden types block but never target expansion (my §3 rule), and that
   expansion stays disabled entirely when no `types:` vocabulary is configured.

## Key references (all verified this session)

- Task: `~/bob/bob.md` `^type-cmpl-in-one-key` (`#f` → `#fix␣`, Backspace → `#`).
- Config: `~/.config/bob/config.yml` (`types:`, `capture.type_leads`); live
  `bob types list` (7 configured / 77 known / 71 hidden).
- Contract: `docs/task-types.md` (PT1 PT2 PT7 PT8 PT12 PT13), `docs/capture.md`,
  `docs/reference/capture-syntax.md` (`=name`, `x=E`, `=/`, `=*`),
  `docs/reference/mac-capture/capture-panel.md` (inline completion, rewrite
  lanes, `x=` assist), `task-pickers.md` (§§ Sections/Pomodoros, Starting a
  named session), `protocol.md` (additive JSON rule).
- Code: `src/native/capture_language/type_marker.rs`
  (`completion_at`, `replacement_for`, `resolve_accepted_type_name`,
  `match_rank` analog), `completion.rs` (`CompletionContext::{TaskType,
  PomodoroStartName, PomodoroPastName}`, `pomodoro_start_name_field_at`,
  `pomodoro_past_name_field`, split/merge guards, `x=` tail guards),
  `capture_complete/task_types.rs` (`build_inner`, `match_rank`,
  `rows_in_empty_order`, `candidate` space rule, typed `type_not_configured`
  row, `attach_leads`), `capture_complete/theme_menu.rs` (`compose`,
  `lossless_replacement`, create row), `capture_complete/pomodoros.rs`
  (`today_start_rows`, `apply_bare_start_name_replacements`,
  `creation_candidate`), `capture_complete/engine.rs` (context dispatch),
  `capture_complete/model.rs` (`TaskTypeCandidate::{replacement, cursor_after,
  refused, lead}`, `PomodoroNameCandidate::{replacement, bare_name,
  requires_name, creates_pomodoro}`), `capture_language/rewrite.rs`
  (`expand_hash_alias`, TaskType/Drawer rewrite guards),
  `task_fields.rs::canonical_theme_name`,
  `capture_drawers.rs::is_pomodoro_name`, `pomodoro_themes/mod.rs`
  (`load_for_completion`, `configured`, `is_inventory`, `is_hidden`).
- Decisions: `decisions:mac-capture-is-a-thin-client` (server computes
  uniqueness), `decisions:capture-sigils-say-where-what-how`,
  `decisions:capture-reserves-clock-tags`,
  `decisions:bob-cli-releases-ride-a-daily-train`.
