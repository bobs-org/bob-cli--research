# `%o:<tag>` Obsidian tag directive — design research (`__mus`)

Date: 2026-12-15. Task: `bob.md ^o-tag-directive` ("Make `%o:<tag>` used for any
supported tag!"). Researcher `mus`, independent report for the 5-researcher swarm.

Task text (from `~/bob/bob.md`, block `^o-tag-directive`):

- Make `%o:<tag>` (Obsidian tag directive) usable for any supported tag.
- Sub-bullets: migrate `%a` to `%o:agent`; tags configurable (configured in chezmoi
  repo); typing `%o:` (or `%o;`) opens a completion menu of all supported Obsidian
  tags; 08:49 note: fully expand the target tag as soon as enough characters are typed
  to uniquely identify it.

Goal for this report: decide the best implementation, critique the plan, adjust
requirements where justified, and end with a recommended solution. Optimized for
intuitive, reliable, and beautiful.

## 1. Summary verdict

Good idea, worth building, with adjustments. The current design has two one-off tag
directives (`%o` → `#off`, `%a` → `#agent`) that do not scale. Generalizing to one
`%o:<tag>` family is the right unification: one `%` menu teaches every "how" answer,
one parser rule covers every tag, and one config list controls the vocabulary.

Recommended solution in one paragraph: keep bare `%o` meaning `#off` forever; add a
parameterized `%o:<tag>` form where `<tag>` must be a member of an explicit allowlist
loaded from bob config (default: the already-reserved clock + agent families plus
`hide`; Bryan overrides it in chezmoi `home/dot_config/bob/config.yml`); accept `%o;`
only as a keystroke rewrite alias for `%o:` (never a second grammar spelling);
serve the `%o:` picker and unique-prefix auto-expansion from `bob capture-complete`
with the existing additive `auto_apply`/`accelerator` machinery; write the tag
byte-identical to a typed trailing `#tag`; keep `%a` as a permanent shortcut alias for
`%o:agent` instead of deleting it; land everything in bob-cli plus `docs/capture.md`
first per the thin-client rule, then present it in Bob Mac Capture with no Swift
grammar.

Requirement adjustments (all justified in §3):

1. "Any supported tag" means allowlist-only, never free-form. Arbitrary `%o:foo`
   would let typos mint new vault tags that no query, Dataview index, or walk lane
   understands.
2. Keep `%a`. Migrating `%a` → `%o:agent` as the canonical spelling is right, but
   deleting `%a` is wrong: it is the highest-frequency tag directive and one keystroke
   versus nine. Keep `%a` as a pinned alias row.
3. `%o;` is a rewrite alias, not grammar. The canonical stored/parsed spelling is
   always `%o:`; `;` exists only because `:` needs Shift on US keyboards, exactly like
   the existing `;`→`:` alias for block IDs and task links.
4. Unique-expansion ships behind an explicit `unique` switch (default on, but
   switchable), reusing the route-scope `auto_apply` contract, with a latency bench
   per the keystroke-budget decision.
5. v1 vocabulary is 6 tags: `off`, `on`, `agent`, `agent_plan`, `agent_research`,
   `hide`. Everything else is config-added, never hard-coded per tag.

## 2. Current state (what exists today)

### 2.1 The two tag directives

- Registry: `src/native/capture_language/directive.rs`, `DIRECTIVE_SPECS` lists ten
  directives; the last two are `token: "%o", name: "Off-clock"` and
  `token: "%a", name: "Agent"`. `DirectiveKind::{OffClock, AgentRequest}` carries no
  payload — each writes exactly one hard-coded tag.
- Intents: `src/native/capture_language/model.rs`, `OffClockIntent` ("`%o` tags the
  new task `#off`") and `AgentRequestIntent` ("`%a` tags the new task `#agent`").
- Token matching: `directive.rs::token_matches` treats `"%s" | "%p" | "%z" | "%f" |
  "%o" | "%a"` as prefix matches (`token.starts_with(spec.token)`), which is why
  `%o1`, `%ox`, `%on`, `%a1`, `%ax`, `%agent` currently fall into the
  invalid-with-teaching-copy path instead of `unknown_directive`. That prefix branch
  is exactly where `%o:<tag>` must hook in.
- Refusal/error copy is registry-owned per token: `classify_offclock`,
  `classify_agent_request`, `*_refusal` helpers for existing-task, child-line,
  duplicate clock/request-tag conflict, `#on` conflict, and project-capture cases;
  `offclock_policy.rs` gates which new-task shapes may take `%o`. Any generic form
  must reuse this matrix, not copy it per tag.
- Write path: `src/native/capture/plan.rs` formats `"{trimmed} {}",
  clock_tags::OFF_TAG` and `"{}", agent_tags::AGENT_TAG`. Contract is byte-identical
  to a typed trailing tag (decision `capture-percent-o-writes-off`; `docs/capture.md`
  grammar table rows "`%o` → `#off`, byte-identical" and "`%a` → `#agent`,
  byte-identical").
- Reserved vocabulary: `src/native/clock_tags.rs` (`OFF_TAG="#off"`,
  `ON_TAG="#on"`, `DEPRECATED_OFF_TAGS=["#offclock","#off-clock","#untracked"]`) and
  `src/native/agent_tags.rs` (`AGENT_REQUEST_TAGS=[#agent,#agent_plan,#agent_research]`,
  `AGENT_TAG="#agent"`), unified by `src/native/reserved_tags.rs`
  (`ReservedTagFamily::{Clock,AgentRequest}`, `capture_edge_tag`,
  `is_reserved_type_name`). Free tags at item edges are task tags, never types, for
  exactly these families (`type_marker.rs::reserved_tag_at_item_edge`).
- Grammar history: `docs/capture.md` reports grammar 37 adds `%o` and grammar 49 adds
  `%a`; `src/native/capture_language/mod.rs` documents both revisions. `docs/capture.md`
  §§ Directives, Clock tags, Agent tags and `docs/reference/capture-syntax.md`
  §§ `%o`, `%a`, directive picker are the contracts to extend.

### 2.2 Completion today

- Entry: `src/native/capture_complete/directives.rs::candidates` dispatches on the
  first query byte: `b'o' → offclock_candidates`, `b'a' → agent_request_candidates`,
  else `stage_one_candidates`.
- Tag rows: `TagDirectiveRow { token, kind, name, summary, row_kind, detail }` with
  `OFF_CLOCK_ROW` (`%o`, `off_clock`, "Tag this task #off") and `AGENT_REQUEST_ROW`
  (`%a`, `agent_request`, "Tag this task #agent"). `tag_directive_row` /
  `tag_directive_candidates` build the single row, surface `task_directive_refusal`
  copy as the disabled reason, and note "no Stage 2". `%f/%s/%p/%o/%a` are listed as
  opening Stage-2 rows in `docs/capture.md` (really: filtered single-row answers).
- Tests: `src/native/capture_complete/tests/directives.rs` asserts the ordered menu
  `["%c","%n","%t","%f","%s","%z","%p","%o","%a"]`, the task-directive group rows, and
  the `off_clock`/`agent_request` row kinds. Any new family changes these expectations.

### 2.3 Adjacent machinery to reuse

- Unique-prefix expansion already exists twice: type-prefix `auto_apply` (decisions
  `capture-expands-unique-type-prefixes`, `capture-type-expansion-types-the-lead`,
  `type-accelerators-claim-one-letter`) and `capture.route_scope_expand: unique`
  (decision `route-scopes-expand-unique-word-boundary-matches`). Both serve additive
  `auto_apply { index, peel, cursor_after }` plus per-row `accelerator`, and the Mac
  applies them as its own undo group with peel/⌘Z semantics. The 08:49 "fully expand
  as soon as uniquely identified" note is this exact feature for tags. Do not invent
  a third protocol.
- `;`→`:` aliasing already exists: `rewrite.rs::expand_semicolon_colon_alias` rewrites
  typed `;` to `:` where `:` would open a block-ID / task-link / move picker. `%o;`
  should follow the same pattern: rewrite-layer alias, parser sees only `:`.
- Thin client: decision `mac-capture-is-a-thin-client` — bob-cli owns grammar,
  completion data, preview, and mutation; the Mac renders spans/candidates/previews
  from `capture-parse` / `capture-complete` / `capture --dry-run` JSON and submits one
  aggregate `bob capture`. New fields must be additive (`decodeIfPresent`) and the
  schema version must not break older clients.
- Latency: decision `capture-keystrokes-have-latency-budgets` — every capture change
  names its lane and shows `scripts/dev/bench_capture` before/after; type/name menu
  keystroke ≤ 50 ms, nothing per keystroke scales with vault or tasks×lines, caches
  patched never deleted. A tag picker over a small config list is cheap; a vault-wide
  tag census would violate this. So the picker vocabulary must be config-only.
- Sigil mental model: decision `capture-sigils-say-where-what-how` (`@` where,
  `#` what, `%` how). `%o:<tag>` fits: `%` says how (by tagging), the suffix names
  what. Keep that story in docs.

## 3. Critique of the plan as written

**Is it a good idea? Yes.** Two hard-coded tag directives plus free-edge tags is the
worst of both worlds: discoverability lives in the `%` menu but the vocabulary lives
in tribal memory (`#agent_plan`? `#hide`? `#awaiting_reply`?). One parameterized
directive fixes discoverability, typos, and extensibility at once, and the config list
gives Bryan a single place to say which tags are "supported". The Keep link on the
task suggests this came from real capture friction, which is the right reason.

**What is underspecified or risky, and how to fix it:**

1. *"Any supported tag" needs a definition.* Without an allowlist, `%o:foo` mints
   arbitrary vault tags. Tags in Bob are not inert: `#off`/`#on` drive the work
   clock, `#agent*` drives dispatch, `#hide` hides, `#awaiting_reply` is a
   system-written schedule hold, `#chapter` is book-project machinery,
   `#prj_is_blocked` is system-written, `#now` is retired. A free-form directive
   would let a typo (`%o:agnt`) create a tag no lane, query, or Dataview index
   honors, silently losing the task. **Fix: allowlist-only.** Unknown `%o:<name>`
   refuses with teaching copy listing the configured names (same pattern as
   `%z:1530`-style and `type_not_configured` refusals).
2. *Deleting `%a` optimizes uniformity over keystrokes.* `%a` is likely the most
   typed tag directive. `%o:agent` is 9 characters; `%a` is 2. Beauty here is fewer
   keystrokes for the common case plus discoverability for the rare ones — the same
   logic as type accelerators coexisting with full type names. **Fix: keep `%a` as a
   pinned shortcut alias for `%o:agent`** (same intent, same write, same refusals;
   docs mark `%o:agent` canonical). Cost is one extra registry row, not a second
   grammar.
3. *`%o;` as grammar would double the language.* Two spellings for one parameter
   separator means two lexer paths, two completion paths, and twice the docs/tests.
   The existing `;` handling is already a rewrite alias, not grammar. **Fix:
   canonical `:`; `;` rewrites to `:` at the rewrite layer only.**
4. *"Fully expand as soon as unique" needs the standard machinery.* Eagerly rewriting
   the draft on every keystroke outside `auto_apply` would fight Backspace/⌘Z
   semantics and the Mac's undo-group protocol. **Fix: serve `auto_apply` +
   `accelerator` exactly like route scopes; the Mac applies after one live character
   when draft/caret/generation match.**
5. *`%o` mnemonic collision.* Today `o` = off-clock. Under the proposal `o` =
   Obsidian. Bare `%o` must keep writing `#off` or every muscle memory and all 37/49
   grammar docs break. **Fix: bare `%o` (no colon) is frozen as `#off`; `%o:` is the
   generic family.** Document the mnemonic shift explicitly ("`%o` is the Obsidian-tag
   family; bare `%o` is its oldest member").
6. *Config location.* "Configurable (and configured in my chezmoi repo)" is right, but
   the bob config must define the schema and defaults so a fresh clone without
   chezmoi still parses. **Fix: `capture.tag_directives` (or `capture.obsidian_tags`)
   block in bob `config.yml` with built-in defaults; chezmoi
   `home/dot_config/bob/config.yml` overrides.** Unknown/empty config degrades to the
   built-in default with a warning, never to zero tags (which would make `%o:` a dead
   menu).

## 4. Design

### 4.1 Grammar and lexing

- Canonical form: `%o:<name>` where `<name>` is `[A-Za-z0-9_]+` (Obsidian tag-name
  characters; no `#`, no spaces, no `/` nesting in v1). Case-insensitive match,
  canonical-case write (config lists canonical spellings like `agent_plan`).
- Bare `%o` unchanged: `DirectiveKind::OffClock`, writes `#off`. `%o:` with empty
  `<name>` is incomplete-needing-tag (opens the picker, like bare `%` opens the
  directive menu and bare `#` opens the type menu with no selection).
- `%o:<prefix>` with a non-unique or unknown prefix stays a complete-but-filtering
  completion token; submit-time validation refuses unknown names with
  `` `%o:foo` is not a supported tag; choose from … `` plus the closest-match rewrite
  hint (reuse the `%off`/`%agent`-style teaching-copy pattern).
- `;` handling: `rewrite.rs` gains an `%o;`→`%o:` alias on the same terms as
  `expand_semicolon_colon_alias` (only where `:` would open the tag picker; inside
  record field values `;` stays literal). The lexer never sees `;`.
- Grammar revision: bump once (49 → 50), documented in `mod.rs` revision comment and
  `docs/capture.md` grammar log, following the 37/49 precedent. Mark the CLI/JSON
  delta with `!` per the release-train gotcha if any JSON shape breaks (it should not
  — see §4.3).

### 4.2 Vocabulary and config

- New config block (name bikeshed at plan time; this report uses
  `capture.tag_directives`), e.g.:

  ```yaml
  capture:
    tag_directives:
      - tag: off
      - tag: on
      - tag: agent
      - tag: agent_plan
      - tag: agent_research
      - tag: hide
    tag_directive_expand: unique  # off | unique, default unique
  ```

- Semantics: `tag` omits `#`, matched with `plan_budget::normalize_component`
  (same normalization as `is_reserved_type_name`), so `Agent_Plan` and `agent_plan`
  are one entry. Validation rejects blanks, names with `#`/whitespace/`/`, and names
  that collide with type-accelerator reserved-prefix rules only where they actually
  collide (reuse `clock_tags::is_reserved_prefix` messaging, do not re-derive).
- Defaults ship in code (the 6 above) so behavior without config equals today plus
  the newly reachable `#on`, `#agent_plan`, `#agent_research`, `#hide`. Chezmoi
  overrides/adds. Rationale for the 6: they are the only tags that are (a) meaningful
  on a brand-new task, (b) already reserved at capture edges, and (c) safe for a user
  to add by hand. Explicitly excluded from v1 defaults: `awaiting_reply` (system hold
  with a scheduled date — hand-adding it without the date corrupts the hold),
  `chapter` (book-project machinery), `prj_is_blocked` (system-written),
  `now` (retired), deprecated `#offclock/#off-clock/#untracked` (never write
  deprecated spellings; they remain readable).
- Config errors follow the `priority`/`freshness` pattern: `capture-complete` builds
  even with bad config and surfaces the error as disabled rows; `bob capture`
  exits 2 with the file/line and the rejected name.

### 4.3 Completion (`capture-complete`, Mac presentation)

- `%o:` or `%o;`-rewritten-to-`%o:` with the caret after the colon opens context
  `directive` filtered to the tag family: one row per configured tag, ordered
  config-first (or alphabetically when unconfigured — pick one at plan time and
  document it). Row shape reuses `candidate(...)`: `token: "%o:<tag>"`,
  `name` = human label, `summary` = "Tag this task #<tag>", `row_kind` = e.g.
  `"obsidian_tag"`, `detail` = one line saying what the tag does (clock effect,
  dispatch effect, hide effect). The existing `off_clock`/`agent_request` row kinds
  stay for the bare `%o`/`%a` rows so older Mac builds keep rendering.
- Filtering: substring/prefix match on `<tag>` (same rules as the `%` menu's query
  filtering); empty query lists all with `initial_selection: "none"` (matches bare
  `#`/`%` behavior).
- Auto-expansion: when the typed `<prefix>` uniquely prefixes exactly one configured
  tag (hidden/disabled rows count as competitors and block, mirroring type-expansion
  rules) and applying it adds no diagnostic, include the additive
  `auto_apply { index, peel, cursor_after }` plus per-row `accelerator` (shortest
  safe prefix). Disabled/refused targets never auto-apply. This satisfies the 08:49
  note without bespoke Mac logic.
- Disabled rows: reuse `task_directive_refusal` per resolved tag (existing-task,
  child-line, duplicate-tag-on-line, `#off`/`#on` conflict, project-capture,
  agent-on-agent). The refusal copy stays registry-owned; generic `%o:<tag>` rows
  parameterize the tag name into the existing templates rather than forking them.

### 4.4 Write path (`bob capture`, dry-run preview)

- Each `%o:<tag>` appends `" #<canonical-tag>"` to its own line's new task, in
  authored order, byte-identical to typing the trailing tag. Multiple distinct
  `%o:<tag>` on one line are allowed (unlike today, where at most one `%o` and one
  `%a` can coexist); exact duplicates refuse with the existing keep-one copy.
- Interaction with free-edge tags: `%o:off` plus a trailing `#off` on the same line
  is the same duplicate refusal as `%o` + `#off` today. `#on` + `%o:off` is the same
  clock conflict. No new conflict kinds.
- Existing-task / project-note / notebook-record / pomodoro-note target guards behave
  exactly as `%o`/`%a` do today for the corresponding tag family; the generic path
  calls the same `offclock_policy` and agent-request guards with the resolved tag.
- Preview (`capture --dry-run`) and `capture-parse` spans: one `directive` span per
  `%o:<tag>` with `directive: "obsidian_tag"` (or the tag name) plus the tag payload,
  additive to the existing `off_clock`/`agent_request` spans so old Mac decoders keep
  working.

### 4.5 What happens to `%a`

Keep it. Implementation: `%a` becomes a registry alias whose intent, write
(`#agent`), refusals, completion row, and tests are shared with `%o:agent`. Docs list
`%o:agent` canonical, `%a` shortcut. If Bryan later wants deletion, do it as a
separate deprecation (teaching rewrite `%a` → `%o:agent` for one release train, then
remove) — not inside this feature.

### 4.6 Docs, help, and Mac

- bob-cli first: `docs/capture.md` (Directives table, `%o`/`%a` sections, completion
  section, grammar log), `docs/reference/capture-syntax.md` (`%o`/`%a` → new
  `%o:<tag>` section), `docs/completion.md` if the picker contract changes, and
  `capture-parse`/`capture-complete` JSON docs. Then the Mac decodes and presents;
  no Swift grammar (thin-client decision).
- CLI help: if new `capture.*` config keys are added, `bob capture --help` and config
  docs gain them per `sase/memory/cli_rules.md` and `sase/memory/docs.md` (read both
  at plan time; this research did not re-read them to stay within the single-turn
  budget — flagging so the planner does).
- Beautiful details: rows show the `#tag` chip glyph the vault uses; the `%o:` menu
  header reads "Tag…" rather than "Directive…"; replacement inserts `%o:<full-tag>`
  plus a trailing space exactly like `tag_directive_row` does today (no caret trap);
  Backspace peels per `auto_apply.peel`, ⌘Z restores literal text (inherited Mac
  behavior, verify in Mac QA).

### 4.7 Tests and rollout

- Unit: lexer (`%o:` empty/partial/unknown/alias), config load/validate/defaults,
  completion (empty lists all; prefix filters; unique prefix yields `auto_apply`;
  refused target yields disabled row with registry copy; `%o;` rewrites to `%o:`),
  plan (each of the 6 tags byte-identical; duplicates/conflicts refuse; multi-tag
  order preserved).
- CLI: `capture --dry-run` JSON for `%o:agent`, `%o:hide`, unknown `%o:foo`,
  `%o:off` + `#off`, `%a` equivalence.
- Perf: `scripts/dev/bench_capture` before/after on the `directive` lane; assert no
  vault I/O per keystroke (config-only vocabulary). Budget miss blocks landing per
  the latency decision.
- Rollout: additive JSON only; Mac gates on the exact-SHA macOS run
  (`scripts/dev/macos-ci-check` or `/sase_monitor` watch) after the bob-cli push;
  release rides the daily train (no version/CHANGELOG edits, `!` marker if the JSON
  contract breaks — it should not).

## 5. Alternatives considered (and why not)

- **Free-form `%o:<anything>`.** Rejected: mints typo tags, bypasses the reserved-type
  system, and makes completion unlistable. The allowlist is the feature.
- **One directive per tag (`%h` for hide, `%A` for agent_plan, …).** Rejected:
  single-letter namespace is exhausted and undiscoverable; the parameterized family
  scales without new letters.
- **`#`-triggered tag picker instead of `%o:`.** Rejected: `#` already means
  type-marker at the edge with its own expansion/accelerator semantics and reserved
  boundaries; overloading it would blur the `@/#/%` story and risk type/tag
  confusion on submit.
- **Config-free hard-coded list.** Rejected: Bryan explicitly wants chezmoi-owned
  vocabulary, and different vaults age into different tags. Code ships safe defaults;
  config owns the list.
- **Deleting `%a`.** Rejected (see §4.5): keystroke cost with zero grammar savings,
  since the alias row is one line.

## 6. Open questions for the planner (not blockers)

1. Exact config key name (`capture.tag_directives` vs `capture.obsidian_tags`) and
   whether `tag_directive_expand` reuses the `route_scope_expand` enum spelling.
2. Whether `#on` belongs in defaults (it is occasionally the right explicit override
   of an inherited `offclock: true`, but it may confuse). Default-in with docs, or
   default-out and chezmoi-opts-in — planner picks one.
3. Row ordering in the `%o:` menu (config order vs alphabetical) and whether the two
   shortcut rows (`%o`, `%a`) pin to the top of the `%o:` menu as accelerators.
4. Whether `%o:<tag>` participates in `capture-rewrite` teaching (e.g. rewriting a
   typed trailing `#agent_plan` to `%o:agent_plan` on new-task lines) or stays
   write-only in v1. Recommendation: write-only in v1.

## 7. Recommended solution (build order)

1. Config: add `capture.tag_directives` (+ `tag_directive_expand: off|unique`,
   default `unique`) with the 6-tag default, validation, and disabled-row surfacing.
   Override in chezmoi `home/dot_config/bob/config.yml`.
2. Lexer/parser: `%o:<name>` complete tokens; bare `%o` frozen; `;`→`:` rewrite alias
   only; unknown names invalid-with-teaching-copy; duplicate/conflict/existing-task/
   child-line/project guards parameterized by tag.
3. Completion: `%o:` picker (all configured tags on empty query), per-row filtering,
   `auto_apply`/`accelerator` on unique prefix, disabled rows with registry copy.
   Keep `%a` as alias row.
4. Write path: append each resolved `#tag` byte-identical, authored order; multi-tag
   allowed, duplicates refused.
5. Docs + grammar bump (49→50) + JSON additive fields; Mac presentation second; bench
   + full `capture-complete`/`capture` test suites; daily-train release.

The plan as written is directionally right; with the six adjustments in §1 it becomes
intuitive (one family, discoverable picker, shortcut preserved), reliable (allowlist,
shared guards, config-owned vocabulary, no vault scans per keystroke), and beautiful
(`%o:` lists everything, unique prefixes finish themselves, `;` saves a Shift key,
draft text stays clean until submit writes the real `#tag`).
