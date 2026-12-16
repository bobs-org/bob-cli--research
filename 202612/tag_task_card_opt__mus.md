# Tag task-card option (`^tag-task-card-opt`): research and recommended design

Date: 2026-12-16
Task: `bob.md#^tag-task-card-opt` — "Add new (`g` or `T`?) option to Obsidian task card
that allows you to add/remove one or more configured tags! This should be the same set
of tags supported by the `%o` capture directive!"
Researcher: mus (independent swarm report, `__mus` suffix)

## Verdict up front

Yes, this is a good idea, and it is the exact follow-up the `%o` family predicted.
`decisions:capture-percent-o-tags-tasks` ships v1 as new-task-only and names "tags on
existing tasks" as the reopen condition; this task is that reopen. Do it, but with
adjustments: pick `g` (not `T`), add a real Tags row plus a multi-toggle Tags stage
(not a one-shot key), and back it with a small typed `bob` writer rather than a
plugin-only line splice.

The one-line task text plus its sub-bullet already constrain the scope correctly
("same set of tags as `%o`"), so keep that constraint verbatim. The adjustments below
are all about key choice, interaction shape, and where validation lives.

## What the task actually asks

The vault task is one line plus one clarifying child:

- Add a new card option, tentatively `g` or `T`, that adds/removes one or more
  configured tags on the card's task.
- The vocabulary must be the same closed catalog `%o:<tag>` resolves against.

There is no mention of free-form tags, vault-scraped tags, Bob-owned tags, batch
behavior, or previews. Those gaps are where the design work is.

## Current state

### 1. The `%o` catalog is closed, ordered, grouped, and config-owned

Source of truth: `src/native/task_tags.rs` (`TaskTagCatalog`, `TaskTagEntry`,
`ConfiguredTaskTag`), policy in `src/native/task_tag_policy.rs`, completion in
`src/native/capture_complete/task_tags.rs`, config loader in
`src/native/config/capture.rs`, contract in `docs/capture.md#tags`.

- Default (no `capture.tags` key): six listed entries in menu order — `agent`,
  `agent_plan`, `agent_research`, `off`, `on`, `hide`. The first five are reserved
  built-ins and always parse; `hide` is seeded but not reserved.
- Configured (`capture.tags` present): the list is authoritative for menu order,
  membership, descriptions, and accelerators. Personal tags carry no group and no hue
  and conflict only with themselves. Reserved built-ins left out still parse but become
  unlisted (compete for uniqueness, never menu rows or expansion targets).
- Groups: `clock` (`off`/`on`, at most one per task), `agent`
  (`agent`/`agent_plan`/`agent_research`, at most one agent mode per task).
  Unlisted reserved entries still compete. Ungrouped tags conflict only with
  themselves.
- Accelerators: one claimed lowercase letter per entry at most (built-in default is
  `agent: a`). Each enabled menu row also computes the shortest proving query
  (`auto_apply::decorate_task_tag`). Expansion order is accelerator, then exact, then
  name-prefix, then `_`/`-`/`/` segment-prefix, then substring (listed but never proof).
- Refusals are shared: child line, non-new-task shape, duplicate, same-group conflict,
  typed-tag conflict (including deprecated `#offclock`/`#off-clock`/`#untracked`
  counting as `#off`), Bob-owned tags (`#task`, `#prj`, `#ref`, `#chapter`,
  `#awaiting_reply`, `#unacked`, retired `#now`, deprecated clock spellings),
  agent-request guard, malformed spellings with near-name rewrites.
- Writing: name matches ignoring ASCII case, Bob writes catalog spelling after the
  task text, before `[created::]`, priority, `[scheduled::]`, fresh stamp, and block ID,
  in typed order, byte-identical to hand-typed trailing tags.

Governing record: `decisions:capture-percent-o-tags-tasks` (plus
`decisions:task-tags-expand-unique-matches` for the menu/expansion half). The record
explicitly says v1 is new-task-only and reopens "when a second consumer of the tag
vocabulary appears." The task card is that second consumer.

### 2. The Task Card has a full row model and only a few free keys

Contract: `plugins/bob-navigation-hotkeys/docs/task-card.md`; model:
`plugins/bob-navigation-hotkeys/src/310-task-card-previews.js` (`planTaskCard`);
keys: `plugins/bob-navigation-hotkeys/src/314-task-card-key-model.js`
(`resolveTaskCardKey`); view: `src/330-task-card-view.js`; picker chrome:
`src/350-picker-task-card.js`.

Current rows in order (`TASK_CARD_ROW_ORDER`): `schedule`, `snooze`, `depends-on`,
`blocks`, `links-to`, `linked-from`, `review-every`, `lane`, `theme`, `cancel`.
Shortcuts (`TASK_CARD_ROW_SHORTCUTS`): `Enter`, `z`, `b`, `⇧B`, `l`, `⇧L`, `f`,
`Alt+N`, `t`, `x`, plus `1`–`9`/`0` priority digits, `Ctrl+Enter`/`Alt+P` apply,
`Ctrl+R` refresh, `Ctrl+D` clear, `Ctrl+H` hidden-section, `Backspace`/`Esc`/`q`/
`Ctrl+[` close.

Key audit for the proposal:

- `t` is taken by Type (`if (!modified && lower === "t")`). Because the test
  lowercases, a bare `T` without Shift handling would collide in the user's mind even
  if Shift made it technically distinct. `T` (Shift+T) is technically free today —
  only `⇧B`/`⇧L` use Shift+letter — but it reads as "capital Type" and will be
  mis-remembered as Type. Do not ship `T`.
- `g`/`G` are both free. No `lower === "g"` branch exists, and `G` has no Shift
  handler. `g` is the natural mnemonic left over after `t` (think "tag", as `f` means
  "fresh/refresh" and `z` means "snooze").
- Digits, `b`/`l` families, `f`, `x`, `z` are all taken. `c`, `d`, `e`, `g`, `h`,
  `k`, `m`, `n`, `o`, `p`, `r`, `s`, `u`, `v`, `w`, `y` are candidates by exclusion,
  but `g` already has the task author's blessing as one of two options and needs no
  further invention.

Row-placement implication: Tags deserves its own row (like Type/Links), not a hidden
accelerator. The card's visual order groups scheduling first, relations middle, and
Type/Cancel last. Tags is task-identity metadata like Type, so it belongs adjacent to
the `theme` row (either directly above or below it), with shortcut `g` shown in the
row hint the way `t` shows for Type.

### 3. There is no existing-task tag writer today

`bob task` today is archive, merge, move, reconcile, reroll, split, tidy,
rename-drawer, relate, restore (`src/runner.rs` `task` group, `TASK_AFTER_HELP`).
None of them adds or removes trailing `#tags`. The `%o` refusal copy says it outright:
"`%o:` tags a new task; this item edits an existing task — edit the task line to add
the tag" (`task_tag_policy::existing_task_error`, surfaced in
`capture_complete/directives.rs` and `capture_language/item.rs` for clock tags).

That means the card cannot delegate to an existing op the way the Type row delegates
through Ledger Tools setters plus `planTaskCardTypeRelocation`, or the way Links rows
delegate through `bob task relate`. A new writer is required. This is also why a
plugin-only string splice is tempting but wrong (see below).

Relevant constraints already in the tree:

- `decisions:task-block-anatomy` — a task block has one closed role set; tags live on
  the `#task` line itself, not on children. A tag stage must refuse on requirement
  lines the same way `Ctrl+Shift+P` already opens the owning task's card there, and
  must never write tags onto req/drawer/log/link lines.
- `decisions:card-editors-cover-authored-type-fields` — new authored keys ship with a
  typed op, preview, exact inverse, and a coverage test. Tags are not property-card
  fields, but the principle transfers: a new task-line mutation needs a typed writer
  with preview and undo, not a regex in the plugin.
- `decisions:mac-capture-is-a-thin-client` — the Mac learns no tag vocabulary. A card
  stage that reuses the same catalog keeps that invariant; a vault-scraping or
  client-side list would break it.
- `decisions:capture-keystrokes-have-latency-budgets` — the TAGS menu costs
  `O(|catalog|)` plus one item parse and does no vault reads. The card stage must keep
  the same budget: catalog-only, no per-keystroke vault scan.

## Critique: good idea, with five adjustments

**1. Keep the "same set as `%o`" constraint. It is the whole point.**
A second vocabulary (free-form, vault-scanned, or a separate card-only list) would
reintroduce the typo-permanence and drift problems the closed catalog was built to
kill. The card must read the same `TaskTagCatalog` (built-in default plus
`capture.tags` overrides, same case-folding, same groups, same Bob-owned refusals,
same disabled reasons). If the card ever needs a tag `%o` cannot write, that is a
catalog change, not a card exception.

**2. Choose `g`, not `T`.**
`T` loses on three counts: it is visually `t` (Type) with Shift held, the card's
existing Shift letters are paired opposites (`B`/`⇧B`, `L`/`⇧L`) while `t`/`T` would
be unrelated neighbors, and discoverability suffers because users will try lowercase
`t` first and land on Type. `g` is free, unpaired, and already proposed. Document it
as `g · Tags` alongside `t · Type`.

**3. Ship a Tags stage, not a one-key toggle.**
One key cannot express "one or more configured tags" once the catalog grows past the
six defaults. Personal tags (`waiting`, `area/sub-tag`, etc.) make single-press
cycling or bare-`%o:off`-style shortcuts insufficient. The stage should list the
catalog in order with the same ranking, disabled reasons, descriptions, hues, and
accelerators as the TAGS menu, support Space/checkbox multi-toggle plus type-ahead
filter, and commit once on Enter. Single-tag fast paths can live inside the stage
(accelerator keys, `a` for `#agent` on the seed catalog), not as card-level keys.

**4. Add/remove must be explicit and previewed, especially for `#hide` and groups.**
`#hide` removes the task from walks, plan counts, and pull-in offers; `#off`/`#on`
moves clock accounting; `#agent*` requests agent dispatch. These are not cosmetic.
The stage needs a consequence line per selection (same pattern as the Type row's
`link moves FIX → BUILD` copy and the Links stage's `takes its N open tasks` copy),
a group-conflict guard (selecting `#on` while `#off` is present either refuses or
offers swap, never writes both), and a batch-aware mixed-state header. Do not
auto-submit on first toggle; toggles accumulate and Enter commits atomically.

**5. The writer belongs in `bob`, not in the plugin.**
A plugin-side splice can add `#hide` to a line, but it cannot cheaply reproduce the
resolver order (shape → duplicate/group → typed-tag conflict → agent guard), the
Bob-owned refusals, the trailing-tag placement rule (after title, before managed
fields), the code-span/link exclusion for "already has this tag" checks, or the
walk/ledger consequences (`#hide` pull-in suppression, clock-tag session accounting,
agent-request eligibility). The Type row's lesson applies: guarded identity plus a
revalidated default plus exact inverse through a typed op. Propose `bob task tags`
(or `bob task tag` — pick one, see naming note) with `--dry-run`/JSON preview and a
single-undo write, and keep the card as a thin client over it.

## Design sketch (what "intuitive, reliable, beautiful" means here)

### Intuitive

- **Entry:** `g` from the card opens Tags. The Tags row shows current tags as a
  trailing summary (`#off · #hide`, or `no tags`, or `mixed` for batches) so the
  state is visible before opening.
- **Stage:** checkbox list in catalog order. Each row shows the tag pill, one-line
  description, origin (`builtin`/`config`), group label where relevant, and claimed
  accelerator or shortest proving query underlined (reuse `accelerator` from
  `capture-complete`). Typing filters with the same rank as the TAGS menu
  (accelerator → exact → prefix → segment → substring); disabled rows stay visible
  greyed with the resolver's reason, exactly like capture.
- **Toggle semantics:** Space toggles the highlighted row; accelerator letters toggle
  directly; `Ctrl+D` on a selected row clears it (matching the card's clear idiom);
  `Enter` commits the accumulated add/remove set; `Esc`/`Backspace` backs out without
  writing. Group behavior: picking the other member of an occupied group swaps
  (staged as remove-old + add-new in one write), with the consequence line naming the
  swap. Never stage both members.
- **Batches:** counted sessions and Task Link batches show `N tasks` scope, mark
  mixed tags (`◆ mixed`), and apply the same staged set to every eligible target;
  ineligible targets (closed tasks, req-line owners resolved to owners, tasks already
  carrying a conflicting group member where swap was not requested) are listed as
  skipped with reasons. One gesture advances the review walk at most once, matching
  the existing batch rule.

### Reliable

- **Reuse, do not reimplement:** the stage reads `TaskTagCatalog` (same loader,
  same warnings surface) and asks `task_tag_policy` for every disabled reason. The
  writer reuses `valid_tag_name`, `bob_owned_tag`, `near_names` for rewrites, and the
  trailing-tag placement/warning logic from `task_status_hooks/reconcile/fields.rs`
  (fields before trailing tags) and `capture_language` (tags after title).
- **New op shape (proposal):** `bob task tags <selector> [--add TAG...] [--remove
  TAG...] [--dry-run] [-f json]`. Validation order mirrors capture: catalog
  membership (with near-name suggestion) → Bob-owned refusal → shape (exactly one
  ordinary open task line per target; refuse closed/cancelled/done, req lines resolve
  to owners or refuse with the lane copy, child/log/link lines refuse) → duplicate →
  group conflict (against both the line's existing tags and the staged set) → agent
  guard (mirror `agent_request_refused` semantics for existing tasks: who may request
  agents needs a decision — see open questions). Dry-run prints per-target
  before/after lines plus warnings; real run writes one undoable transaction per note
  (Obsidian `Ctrl+Z` granularity must match today's card edits).
- **Placement details to pin in the plan:** tags splice after the title text and
  before `[created::]`/priority/`[scheduled::]`/fresh/`^block-id`, preserving
  existing spacing and field order; removal deletes the token plus exactly one
  adjacent space, never joining words; code spans and Markdown links named like tags
  do not count as "already has"; deprecated `#offclock` spellings count as `#off`
  for conflict purposes (same as capture) but are normalized only when touched, not
  opportunistically rewritten.
- **Consequences to verify, not assume:** `#hide` hides from walks/plan/pull-in
  (confirm pull-in and walk caches refresh the way `normalize_task_hide_tag` paths
  do); `#off`/`#on` changes the session clock (confirm no walk advancement, matching
  the Type edit's "never advances the walk" rule); `#agent*` on an existing task must
  define whether dispatch fires immediately or only on next walk (capture refuses
  agent-on-agent; the card needs the same guard against double-dispatch).
- **Refusals to carry over:** closed tasks (history stays frozen), recurring sources
  where close is disabled (check whether tag edits are likewise disabled or allowed —
  default to allowed with a test, since tags are not closes), inbox tasks (route
  prompt first, same as priority picks), `^prj` tasks (tag edits must not disturb the
  project cascade; test `project_cancel`-adjacent paths), and tasks without write
  access (read-only vault states refuse with reason, same as other rows).

### Beautiful

Follow the card's existing visual language rather than inventing one:

- Tag pills reuse the TAGS-menu hues: violet for the agent family, green for `#on`,
  muted ink for `#off`/`#hide`/personal tags, grey for disabled rows. The Type row's
  tinted pill + swatch pattern (`bob-task-card-theme-pill`, `bob-cnp-theme-swatch`)
  is the template.
- Disabled reasons render in the same greyed-row + reason style as capture's TAGS
  menu and the Links stage's guarded-cycle rows. Mixed batch state uses the card's
  existing `mixed` chip treatment, not a new glyph.
- The consequence strip under the selection (one line, winner-first, like the BLOCKED
  chip's `via project`/`awaiting reply`/`until` list) names walk, clock, and dispatch
  effects before Enter. No new modal, no new color system, no YAML editing.

## Options considered

| Option | Shape | Verdict |
| --- | --- | --- |
| A · Plugin-only splice | JS regex adds/removes `#tag` on the line | Rejected: duplicates the resolver, placement, and guard logic; drifts from `decisions:mac-capture-is-a-thin-client` and the latency budget |
| B · New `bob task tags` op + thin Tags stage (recommended) | Card lists catalog, `bob` validates/previews/writes | Recommended: one authority for tags, preview + undo, testable without Obsidian |
| C · Reuse capture draft machinery | Card synthesizes a `%o:` draft and submits it | Rejected: capture creates new tasks by construction; bending it to edit existing lines inverts its shape checks and error copy |

Naming note: `bob task` verbs today are archive/merge/move/reconcile/reroll/split/
tidy/rename-drawer/relate/restore. A noun-plural `tags` subcommand reads oddly next
to them; `bob task tag` (singular, like `bob ref create`) is cleaner, but either is
defensible. Pick one in the plan and keep the `--dry-run`/`-f json` flags consistent
with the family. Do not also add `bob task untag` — `--add`/`--remove` on one command
covers both directions and keeps batch atomics simple.

## Edge cases the plan must cover

- Group swaps (`#off`↔`#on`, `#agent`↔`#agent_plan`↔`#agent_research`) staged atomically.
- Deprecated `#offclock`/`#off-clock`/`#untracked` lines conflicting with `#on`.
- Bob-owned tags never offered, never writable, with the owner's name in the refusal
  (same copy as `%o:task` etc.).
- `capture.tags` misconfigurations: bad entries warn and are skipped; the stage shows
  the same `warnings` the TAGS menu carries. A `capture.tags` list without `hide`
  makes `#hide` refuse with `tag_not_configured` — the card must show that, not a
  generic error.
- Case: `%o:AGENT` writes `#agent`; the card likewise writes catalog spelling
  regardless of how the filter was typed.
- Personal `area/sub-tag` names with `/` segments: filter by segment prefix, write
  verbatim, no hue.
- Type-name collisions: a tag sharing a configured type name is skipped at load with
  a warning; the card never offers it (edge `#name` always means the type).
- Closed/cancelled/done tasks, req lines, drawers, managed link/log lines, code
  spans, and multi-note batches, as above.
- Agent guard on existing tasks: define before shipping (see below).

## Open questions for the lead plan

1. Does adding `#agent*` to an existing open task immediately request dispatch, and
   does removing it cancel a pending request? Capture's `agent_request_refused` guard
   assumes a capture-time agent signature; the card needs the existing-task analogue.
2. Does `#hide` on a `^prj` task hide only the task or affect project membership
   counts? Confirm against pull-in and plan-count readers before writing copy.
3. Should the Tags row live above or below Type? Recommend adjacent to Type; confirm
   with one screenshot pass rather than bike-shedding in text.
4. Should removal of a tag stamp freshness or write a log row? Type edits stamp
   nothing; tag edits should default to the same (no freshness change, no log row)
   unless the plan finds a reader that depends on it.

## Sources consulted

- Vault task: `bob.md#^tag-task-card-opt` (one line + `%o`-parity child).
- `docs/capture.md#tags` and `#tag-expansion`; `docs/reference/configuration.md`
  (`capture.tags`); `docs/task-card.md` (gestures, rows, stages).
- `src/native/task_tags.rs`, `src/native/task_tag_policy.rs`,
  `src/native/capture_complete/task_tags.rs`,
  `src/native/capture_complete/directives.rs`,
  `src/native/capture_complete/auto_apply.rs`,
  `src/native/config/capture.rs`, `src/native/capture_language/tests/task_tags.rs`.
- `plugins/bob-navigation-hotkeys/src/310-task-card-previews.js`,
  `src/314-task-card-key-model.js`, `src/330-task-card-view.js`,
  `src/350-picker-task-card.js`.
- Memory: `decisions:capture-percent-o-tags-tasks`,
  `decisions:task-tags-expand-unique-matches`,
  `decisions:task-block-anatomy`,
  `decisions:card-editors-cover-authored-type-fields`,
  `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets`; glossary `task-type`,
  `task-relation`, `task-dependency-link`.
- Prior art: `research:202612/percent_o_tag_family/percent_o_tag_family__final.md`
  (closed catalog rationale, group model, accelerator/expansion tiers).

## Recommended solution

1. Reserve `g` for Tags; document `g · Tags` next to `t · Type`; leave `T` unbound.
   Add a Tags row adjacent to Type showing current/mixed tags.
2. Build a Tags stage over the live `TaskTagCatalog`: ordered checkbox list, same
   ranking/disabled reasons/descriptions/hues/accelerators as the TAGS menu, Space to
   toggle, type-ahead filter, staged add/remove set, consequence strip, Enter to
   commit, Esc to discard. Batches share one staged set with mixed-state header and
   per-target skip reasons.
3. Add `bob task tag` (or `tags`, one name): catalog-validated, conflict-checked,
   previewable (`--dry-run`, JSON), single-transaction writer that splices trailing
   tags in canonical placement with exact inverse for undo. The card calls it and
   renders its preview/refusals; it never splices lines itself.
4. Gate on the same refusals as `%o` (shape, duplicate, group, typed-tag, Bob-owned,
   agent guard) plus existing-task shapes (closed history, req ownership, `^prj`
   safety, inbox routing, read-only). No walk advancement on tag edits; `#hide`,
   clock, and dispatch consequences stated in the preview.
5. Style with existing pills, hues, disabled-row, mixed-chip, and consequence-strip
   patterns. No new modal language, no free-form tags, no vault reads per keystroke.
6. Tests: catalog parity (card list equals `%o` list for the same config), group-swap
   atomics, placement/removal spacing, code-span/link exclusion, deprecated-clock
   conflicts, near-name rewrites, batch mixed/skip paths, undo granularity, and the
   agent/`hide` consequence paths. Cover the Tasks row the way the Type row's
   relocation and the Links stage's tie/pill paths are covered.
