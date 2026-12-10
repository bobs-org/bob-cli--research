# Capture type filters @4–@7 (leaf / root / project / area): research report

Researcher: mus (`research.*.mus`) — independent report, `__mus` suffix.
Date: 2026-12-10. Repo state: bob-cli HEAD with `bob-cli-we` IN_PROGRESS,
`bob-cli-uj` CLOSED 2026-12-05. Grammar revision 48 per `docs/capture.md`
(the `we` plan was written against 45; deltas noted below).

## Summary verdict

BUILD a narrowed version of the proposal, with renamed taxonomy and fewer
overlapping scopes. The core idea — digit-scoped route menus for task-bearing
notes, mirroring `we`'s `@1`/`@2`/`@3` — is sound and high-value. The proposed
four-way split (`@4` leaf, `@5` root, `@6` all projects, `@7` all areas) is not:
`@4 ⊆ @6`, `@7 ∩ @5 ≠ ∅`, and `@5` spans two different kinds (areas +
`root:true` projects). Four overlapping menus quadruple the teaching,
testing, and uniqueness-proof surface while shrinking each domain so far that
the expansion benefit flattens. Ship two task-home scopes first
(`@4` projects, `@5` areas), render leaf/root as badges and ranking inside
those menus, and only add `@6`/`@7`-style position filters if measured
triage data demands them.

Concretely: extend `capture.route_scopes` with exactly two new kinds
(`project`, `area`), reuse the entire `we` contract (config, `route_scope`
span, `route_scope_unresolved` refusal, rule-B match/tiers, per-scope
uniqueness, `auto_apply` + peel, Mac defer/apply, grammar bump), and defer
leaf/root to menu metadata. Add two glossary terms (`capture type filter`,
`root note`) and consolidate three existing strands that already say "root".

## What `we` built (the foundation this extends)

`bob-cli-we` (IN_PROGRESS) adds config-gated kind-scoped overlays on `@`
route completion (see `sase bead read bob-cli-we`, plan
`plan:202612/capture_digit_route_scopes.md`):

- Config: `capture.route_scopes: {1: album, 2: notebook, 3: prose}` plus
  `capture.route_scope_expand: off|unique`. Single digits 1–9, warn-and-skip,
  unconfigured vaults byte-identical (`src/native/config/capture.rs`,
  `parse_route_scopes_config`).
- Lexing: `@<d><rest>` is a `route_scope` span only when `<d>` is configured
  and `<rest>` does not start with a digit; `@10`, `@2024`, `x@2`,
  `@@1`, `@route:id` stay ordinary
  (`src/native/capture_language/model.rs:RouteScopeKind`,
  `draft.rs:route_scope_tokens_for_item`, `editor_parse.rs`).
- Menus: warm `scan_capture_targets_with_notebooks_for_completion` inventory,
  rule-B rank (exact > stem-prefix > `_`/`-` segment-prefix > substring;
  substring shown but never counts), stable order, `match_kind` tiers
  (`src/native/capture_complete/candidates.rs:scoped_route_candidates`).
- Expansion: opt-in unique-prefix `auto_apply` with destination-proof reparse,
  peel (`@1z`→`@1`), notebook-only overtype, per-row `accelerator`,
  no lead (`src/native/capture_complete/engine.rs`).
- Refusal: `bob capture` / `--dry-run` refuse unresolved scopes with
  `route_scope_unresolved`, zero writes, grammar bump (now 48, was 46 in plan).
- Mac: thin-client defers on `route_scope` spans, decodes additive
  `route_scope: {key,kind,label}`, kind header / empty state / continuations
  (`decisions:mac-capture-is-a-thin-client`).
- Docs: `docs/capture.md` route-scope section, grammar-revision log.

This is the entire machinery `@4–@7` should reuse. No new sigil, no fuzzy
matching, no `@@`/transfer/`&`/`~`/`[[…]]` scopes — all out of scope in `we`
for good reasons that still hold.

## Note taxonomy (what the four proposed filters actually denote)

Read via `sase memory read` (audited); do not open memory files directly.

- **Area note** (`glossary:area-note`): `type: [[area]]`, no `^prj`, no
  lifecycle, always open. `parent` is `[[root]]` (top-level) or another area.
  Holds tasks belonging to no finite project. Every area note is an `@route`
  capture target today.
- **Project note** (`glossary:project-note`): `type: [[project]]` with a
  `^prj` project-task. Open/closed via `status`; terminal statuses are
  excluded from `capture-targets` (`src/native/capture_targets.rs:
  scan_root_entry` — `has_project && !is_terminal()`).
- **Top-level project** (`glossary:top-level-project`): project whose parent
  walk reaches an area before any other project. The project grain of
  `root_parent` reporting.
- **Leaf project** (`glossary:leaf-project`): project that is *not* its own
  root-parent — a sub-project at any depth whose parent walk meets another
  project first and that does not set `root: true`. "Leaf" is a reporting
  role, not tree position; a leaf may have sub-projects. Derived at gesture
  time, never stored.
- **Root parent** (`glossary:root-parent`): derived reporting root — an area
  at any depth, a `root: true` project, or the outermost project. Never
  stored; `[root:: NOTE]` override is reporting-only. Stats dimension
  `root_parent` (`docs/pomodoro-homes.md`).
- **Root card** (`glossary:root-card`): the vault-root property card for
  `root.md` (formerly `org.md`). Path-canonical, untyped, parentless,
  taskless (`decisions:vault-root-is-path-canonical`,
  `decisions:areas-hang-from-the-vault-root`). Not a task home.
- **No `root note` term exists.** The request's "`root note` (areas or root
  projects — likely long-term)" collides with three neighbours: root card
  (the one `root.md`), root parent (a derived per-task reporting root), and
  top-level project (a structural position). This is the glossary gap to fix.

Today `scan_capture_targets` yields one flat task-home domain: inbox (1) +
areas (all areas with `has_area`, currently ~17 in Bryan's vault per the `we`
plan's `@sa` census) + projects (all non-terminal projects, ~45). Notebook
(~38) and record (~8) rows are filtered per scope. So the proposal maps to:

| Proposed | Denotation | Set relation |
|---|---|---|
| `@4` leaf projects | sub-projects, not own root | strict subset of `@6` |
| `@5` "root notes" | areas + `root:true`/outermost projects | crosses kinds; overlaps `@6` and `@7` |
| `@6` project notes | all non-terminal projects | superset of `@4`, intersects `@5` |
| `@7` area notes | all areas | overlaps `@5` (top-level areas are both) |

Every task home would appear in at least two menus. That is the central
design problem.

## Critique 1: is this a good idea?

Yes for the *mechanism*, no for the *four-way split* as specified.

For (mechanism): task-home routing is the highest-frequency `@` completion
(areas + projects ≈ 62 of 109 mixed routes in the `we` census). The same
"38-row `@sa` buries the target" argument that justified `@1–@3` applies
with full force. Per-kind menus, rule-B uniqueness, and
`route_scope_expand: unique` transfer directly. Cost is incremental:
same warm inventory (`scan_completion_route_inventory`), same span/refusal/
proof/peel/accelerator/Mac-defer machinery, plus a parent-walk classifier
for leaf/root. Latency stays in the keystroke budget
(`decisions:capture-keystrokes-have-latency-budgets`) because areas and
projects are already in the warm report — no new vault scan.

Against (four overlapping filters): (a) **Intuition.** `@1–@3` each own a
disjoint kind with a distinct write semantic (record `/`, note, `stem#` +
section). `@4–@7` all write the same thing (a task in a home) and differ
only by tree position, which is invisible at typing time. Users must
memorize a 2×2 (kind × position) matrix to pick a digit; a wrong digit
still resolves to a legal home, so errors are silent. (b) **Reliability.**
Uniqueness is per-scope, so `@4x` and `@6x` can expand to *different* notes
for the same `x` — correct per spec, baffling in practice. Overlapping
domains also double the accelerator/proof/test matrix. (c) **Beauty.**
Four near-identical "Projects… / Areas… / Roots… / Leaves…" headers with
different counts for the same underlying homes is clutter, not clarity.
(d) **Value density.** Splitting 62 homes into 4 overlapping sets of
~10–45 rows each buys less per-digit narrowing than `@1` (109→8) did,
while costing ~2× the `we` implementation (classifier + 4 ranking paths +
Mac headers + docs + e2e).

The "likely short-term / likely long-term" gloss (leaf = short, root =
long) is also folk longevity, not a stored property. Leafness and
rootness describe *position*, not duration; a leaf can live for years and
a root can be a quarterly push. Baking duration into the digit name
teaches a false promise. If Bryan wants a duration cut, it should be an
explicit opt-in frontmatter key, not an inference — and that is a separate
proposal.

## Critique 2: parallel with `bob-cli-uj` + `@xlarge` for every phase

- **Parallel with `uj`: moot, and "not more so" is already satisfied.**
  `bob-cli-uj` (album subtracks) CLOSED 2026-12-05; its capture touchpoint
  (`uj.7` record-value breadcrumbs → `detail` on `cardValue`) is landed and
  owned by `bob-cli-uk` phase `uk.6` for the Mac card. There is nothing live
  to coordinate with. The only shared file family is
  `capture_complete/candidates.rs` + `capture_targets.rs`, currently owned
  by active epic `we`. So: sequence *after* `we`'s `scope-menus` +
  `scope-expand` (rebase onto them, reuse `rank_scoped_targets`,
  `route_scope_at`, `auto_apply`), do not gate on anything in `uj`.
  Treating a closed epic as a parallel dependency would idle this work.
- **`@xlarge` for each phase: unjustified.** The request cites spare opus
  credits, which is a budget fact, not a sizing argument. Config loader +
  grammar span (`scope-grammar` analogue) is small/medium mechanical work;
  the model earnestness belongs on the two genuinely hard pieces — menu
  ranking/copy and Mac expansion reflexes — and on glossary/decision prose.
  Running every phase at `@xlarge` burns review attention (larger diffs,
  more speculative helpers) for no latency gain. Recommend: default sizing
  per phase, `@xlarge` only for the ranking/UX phase and the glossary
  consolidation if Bryan insists.

## Design analysis: intuitive, reliable, beautiful

**Intuitive.** Keep the `we` invariants that make `@1–@3` teachable: digits
live only in config (nothing hardwired; unset key = byte-identical
behaviour), a scope fires only when the digit is configured *and* the next
char is not a digit (`@10`, `@2024`, `x@2` untouched), paste/undo/caret-move
never expand, bare `@4` opens the menu but never fires, and the refusal copy
names the kind and digit ("`@4sa` is a project scope: pick a project from
the `@4` menu"). For task homes the replacement must be the ordinary route
(`stem`, no trailing-space games — unlike albums' `dir/` and prose's
`stem#`): the item stays a task, the mode does not change, and the existing
task-type/drawer/section continuations apply unchanged. That makes `@4/@5`
feel like "narrow `@`, then `@` as usual", which is the correct mental
model. Four digits break this: no user can predict whether `foo` is a leaf,
a root, or both without opening two menus. Two digits (projects vs areas)
match the existing kind vocabulary (`CaptureTargetKind::Project/Area`,
`bob capture-targets` groups, `parent_candidates` in `parent_notes.rs`).

**Reliable.** Reuse the `we` proof shape, adapted: reparse with the
replacement applied; pass iff the `route_scope` span is gone, the route
resolves to the selected row's kind, and no new diagnostic appears beyond
the destination's expected `needs`. No `prose_holds_no_tasks`-style refusal
is needed (areas/projects both hold tasks); keep the existing
closed-project/terminal filter and the `unknown_note` / `not_area_or_project`
guards. Uniqueness must be proved against the *full* scope domain, never the
visible truncated list, and hidden/closed rows count as blockers. Parent
walks for leaf/root badges must come from the already-warm snapshot index
(`snapshot.index()`, `parent_raw` carried by `with_parent` in
`capture_targets.rs`), never a per-keystroke vault walk, or the
p95 keystroke budget fails. Overlapping scopes would force four
near-identical proof paths with different domains — the strongest
reliability argument for two disjoint scopes.

**Beautiful.** One header per menu ("Projects", "Areas"), one empty state
each, per-row `accelerator` (shortest unique rule-B prefix) as in `we`.
For task homes add what `@1–@3` did not need: a one-line breadcrumb or
root-parent chip (`cash / website_redesign`), `status` for projects, and a
leaf (`leaf`) / root (`root`) glyph derived at rank time — metadata inside
a disjoint menu, not a separate menu. That surfaces the leaf/root
distinction exactly where the user is already choosing, with zero extra
digits to memorize. Rank exact > prefix > segment > substring as in `we`;
within equal tiers, boost the user's recent homes (existing recency
machinery) rather than inventing a duration sort.

## Glossary: what to add and what to consolidate

Add two terms; edit three neighbours. All via `/sase_memory_write`
procedure (memory files are not ordinary files).

1. **NEW `glossary:capture-type-filter`** (canonical; alias `route scope`,
   `digit scope`). Definition: a configured `@<digit>` overlay on `@`
   route completion that narrows the menu to one note kind. Cover:
   config-only digits (`capture.route_scopes`), `route_scope` span +
   `needs: ["route"]`, `route_scope_unresolved` zero-write refusal,
   rule-B matching, per-scope uniqueness + `route_scope_expand: unique`,
   peel/accelerator, thin-client Mac application. Explicitly state the
   current closed kind set and that `@1–@3` vs `@4+` differ only in domain,
   not mechanism. Cross-link `glossary:capture-alias` (`.1z` rides the
   item-start dot alias), `glossary:capture`, `decisions:mac-capture-is-a-thin-client`.
   This retires the ad-hoc "route scope" vs "capture type filter" doublet:
   use **capture type filter** for the user-facing feature and **route scope**
   only for the wire/span names (`route_scope`, `RouteScopeKind`).
2. **NEW `glossary:root-note`** (aliases: none — do not alias `root`). Draft:
   "A task-bearing note that is a reporting root: a top-level area, a
   sub-area, or a project that is its own root-parent (an area at any depth,
   a `root: true` project, or the outermost project when none is marked)."
   State what it is not: not `root.md` (`glossary:root-card`), not the
   per-task derived value (`glossary:root-parent`), not a structural
   top-level project alone. Note leaf/root are complementary reporting
   roles computed from the same walk; a note is either a root note or it
   hangs under one; `root: true` opts a sub-project into rootness.
3. **Consolidate `glossary:leaf-project`**: keep, but rewrite its first line
   to reference `root-note` ("a project note that is not a root note") and
   drop the duplicated root-parent restatement; leave the walk semantics to
   `root-parent`/`root-note`.
4. **Consolidate `glossary:root-parent`**: add a one-line pointer
   ("a task's root note is the note this walk names") without duplicating
   the definition.
5. **Consolidate `glossary:root-card`**: add a "Not a root note" line to the
   existing Not-a list (it already lists root-parent, `root: true`, `[root::]`
   — append root note). No semantic change.

Do not create `leaf note` / `area root` / `long-term project` synonyms;
each would re-split the same walk a third way.

## Recommended solution (concrete)

**Scope the epic to two new filters, with leaf/root as in-menu metadata.**

- Digits (config example; digits themselves stay config-only, no hardwire):
  `@4: project`, `@5: area`. Reserve `@6–@9` for future kinds (reference?
  record-group?) rather than spending them on overlapping position cuts now.
  If Bryan insists on four digits, map them to disjoint sets instead:
  `@4` leaf-projects, `@5` root-projects (`root:true`/outermost only, *not*
  areas), `@6` all-projects (superset — still discouraged), `@7` areas —
  but this report recommends against landing that variant.
- Config: extend the closed kind set in `parse_route_scopes_config`
  (`src/native/config/capture.rs:327-329`) with `project` and `area`;
  keep warn-and-skip, single digits 1–9, YAML int/string equivalence, and
  the `route_scope_expand` gate. Docs in
  `docs/reference/configuration.md` (watch the 6000-word reference cap that
  already overruns on `we` — note `bob-cli-we` note #1).
- Grammar: `RouteScopeKind::{Project,Area}` + `menu_label` ("Projects",
  "Areas"), same claim rules (configured digit + non-digit next char),
  same `route_scope_unresolved` refusal, grammar revision +1 (now 49 given
  docs report 48; verify at plan time per the `we` plan's code-differs rule).
- Completion: `scoped_route_candidates` gains two branches filtering
  `CaptureTargetKind::Project` / `::Area` from the same warm inventory;
  reuse `rank_scoped_targets`, tier strings, stable order, `accelerator`
  computation, and the destination-proof helper. Attach per-row
  `breadcrumb` (parent chain, 1–2 levels), `status` (projects), and
  `leaf: bool` / `root_note: bool` additive display fields — never
  separate domains. Replacement: bare `stem`, caret after stem, no trailing
  space, no continuation beyond the standard route continuations (task-type,
  drawer, block-id). `overtype: null` for both (fast typing after `@4py`
  must not eat letters — same argument as `we`'s notebook/album choice).
- Expansion: same `auto_apply` shape (index, peel = token minus last char,
  `overtype: null`), same arm/peel/⌘Z/Return-grace reuse, no lead.
- Mac: extend the `route_scope` allowlist/decoder with the two new kinds,
  headers, empty states, and breadcrumb detail rows; no new gestures.
- Docs/tests: `docs/capture.md` scope table + worked examples
  (`@4`/`@5` menus, `@4x` vs `@5x` divergence explained by domain, bare-digit
  no-fire, `@10` escape, paste literal), `docs/reference/json-outputs.md`
  additive fields, CLI tests beside `tests/cli/capture/root_home.rs` and
  `capture_language/tests/grammar.rs` (configured/unconfigured, refusal
  zero-write, uniqueness blockers incl. hidden+closed, peel, accelerator),
  bench lane cost per `decisions:capture-keystrokes-have-latency-budgets`.
- Memory: the two glossary terms + three consolidations above, plus a
  sibling decisions strand if the planner wants one (e.g.
  `decisions:scoped-task-home-filters-are-kind-not-position`, superseding
  nothing — `capture-expands-unique-type-prefixes` already names this
  reopen). Do not let the epic sprawl into duration inference, `@@`
  scoping, or `capture-targets` reshaping.

**Phasing (3–4 phases, default model sizes; `@xlarge` only where marked):**

1. Config + grammar + refusal (`small`, default model).
2. Project/area menus + ranking + badges + proofs + docs/bench (`medium`,
   `@xlarge` justified — this is the UX core).
3. Mac headers/apply (`medium`, default; `@xlarge` optional).
4. Glossary + chezmoi enablement + acceptance (`small`, default; glossary
   prose may use `@xlarge`).

Sequence after `we` `scope-menus`/`scope-expand`; no `uj` gate.

## Adjustments to the request (explicit)

1. Four overlapping scopes → two disjoint kind scopes; leaf/root become
   badges, not digits. (Biggest change; see overlap table.)
2. "`root notes` (areas or root projects)" → define `root note` as above
   (areas at any depth + own-root projects); do not merge areas and roots
   into one digit.
3. "Leaf = short-term, root = long-term" → drop duration language; position
   ≠ longevity. File a separate proposal if duration filtering is wanted.
4. "Parallel with `uj` as much as possible" → no parallel needed; `uj` is
   closed. Sequence after `we` instead.
5. "`@xlarge` for each phase" → default sizing; `@xlarge` for phase 2 (and
   optionally glossary) only.
6. "Capture type filter" naming → adopt it as the user-facing term, keep
   `route_scope` for wire/span identifiers; add the glossary term to lock
   this in.

## Open questions for Bryan (answer before planning)

1. Two digits (`@4` project / `@5` area) vs four — will you accept badges
   over extra digits?
2. Confirm digit numbers, or let config decide (recommend `@4`/`@5` as
   above, reserve `@6–@9`)?
3. Is a duration/longevity cut actually wanted as a separate feature, or
   can we drop that language entirely?

## Sources checked

- Beads: `sase bead read bob-cli-we`, `sase bead read bob-cli-uj`.
- Plan: `sase/repos/plans/202612/capture_digit_route_scopes.md` (§§ contract,
  code-differs, fixed choices).
- Code: `src/native/capture_targets.rs` (≈ kinds, `scan_root_entry`,
  warm completion inventory), `src/native/capture_language/model.rs`
  (`RouteScopeKind`), `draft.rs` (scope tokens + refusal),
  `src/native/capture_complete/candidates.rs`
  (`scoped_route_candidates`, rule-B tiers),
  `engine.rs` (scope branch + `auto_apply`), `src/native/config/capture.rs`
  (loader), `src/native/parent_notes.rs` (task-home set), `docs/capture.md`
  (scope docs, grammar-48 log).
- Memory (via `sase memory read`): `roster:decisions`, `roster:glossary`,
  `glossary:capture-alias/capture/leaf-project/project-note/
  project-note-capture/top-level-project/area-note/prose-note`,
  `decisions:capture-expands-unique-type-prefixes/
  capture-type-expansion-types-the-lead/notebook-routes-write-notes/
  capture-sigils-say-where-what-how/vault-root-is-path-canonical/
  areas-hang-from-the-vault-root`.
- Vault census numbers (`@sa`: 45 projects / 38 notebooks / 17 areas /
  8 albums) from the `we` plan's context section — re-verify at plan time
  against the live vault.

