# Album / Notebook / Prose file completion triggers (`@1`–`@3`) — research

Scope: vault task `^album-nbook-prose-file-cmpl` ("Add new `@1-3` capture panel
completion triggers!") in `~/bob/bob.md`. Two asks:

1. `@1` completes album note files only, `@2` notebook files only, `@3` prose
   note files only, with the digit→kind mapping in bob config (Bryan's chezmoi
   enables his `1→album, 2→notebook, 3→prose` association).
2. Those `@1-3` menus get an opt-in "expand on first unique character" mode —
   like type-lead auto-apply but stronger: substring/middle-character matches
   count, so the first unambiguous character applies immediately.

Example from the task: typing `.1z` ≡ `@1sa`, both expanding to
`@sase_blog_zettel/`.

This report was produced independently for the `mus` leg of a 4-researcher
swarm. Method: read the task text, `docs/capture.md`, `docs/completion.md`,
the live `capture-complete` / `capture-targets` / `capture-parse` /
`capture-rewrite` behavior against the real vault, the current
`capture.type_leads` config, and the governing SASE decisions
(`decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:capture-type-expansion-types-the-lead`,
`decisions:capture-expands-unique-type-prefixes`).

## What exists today

- Route completion (`context: "route"`, backed by the same scan as
  `bob capture-targets`) covers a bare `@`, `@fragment`, and the route part of
  `@^…`/`@+…`/`@:…`/`@#…`/`@@…`. Ranking in `rank_route_targets` is
  prefix-first, then `project_name_aliases`, then substring, each in scan order.
  One row per route; empty query keeps everything.
- Route kinds today are `inbox / area / project / notebook / record`. There is
  **no `prose` kind**: `capture-targets` lists 109 targets (45 project, 38
  notebook, 17 area, 8 record, 1 inbox). Prose notes (`type: [[prose]]`, ~13
  files vault-wide) are not capture routes at all.
- "Album" in the task means **album-backed record routes** (`@eat/`,
  `@sase_blog_zettel/`, kind `record`), per the task's own example
  (`@1sa` → `@sase_blog_zettel/`). Album notes themselves (`eat.md`,
  `sase_blog_zettel.md`, `type: [[album]]`) are not routes either.
- `@`-digit queries are live ordinary route queries today, and they already
  match digit-containing routes: `@1` currently offers `sase_blog_v1_draft`
  (substring `1`); `@1sa` offers nothing. `capture-parse` accepts `@1sa` as
  `route: "1sa"` with no diagnostics, and `bob capture --dry-run -- '@1sa test'`
  plans to **create a new note `1sa.md`** (`placement: created`). So the
  digit namespace is occupied, and mistyped filtered queries can mint junk
  notes today.
- The `.`→`@` item-start alias exists (`AliasId::RouteItemStart`), so `.1z`
  already rewrites toward `@1z` positionally; the `1` handling is what's new.
- The closest precedent for ask (2) is type-lead `auto_apply` + `accelerator`
  (`capture_complete/auto_apply.rs`, `decisions:capture-type-expansion-types-the-lead`):
  Bob proposes expansion only for a **unique prefix of one configured type**,
  hidden types compete and block, the proposal must preserve editor mode and
  add no diagnostic, and the Mac applies it as its own undo group. Substring
  matching was **explicitly rejected** there ("Substring matches … do not prove
  the user's intended configured type").
- Hard constraints: thin-client rule (grammar/completion live in bob-cli +
  `docs/capture.md` first, Mac decodes second) and the frozen keystroke latency
  budgets (type/name menu ≤ 50 ms p95, nothing per keystroke scales with the
  vault, caches patched never deleted, every capture change shows bench
  before/after).

## Critique of the plan as written

**The core idea is good.** Scoped route menus solve a real scaling problem:
109 targets in one flat prefix/substring list means short queries drown
(`@s` matches dozens of `sase_*` projects before the one record row you want).
A kind-scoped trigger is the cheapest way to cut that list by ~5–10× with one
keystroke, and it composes with the existing `.`→`@` alias. The task is also
right to demand config rather than hard-coding `1/2/3`.

**But five parts of the plan need rework:**

1. **The `@<digit>` slot collides with real routes.** Queries starting with a
   digit are valid route queries today (`sase_blog_v1_draft` matched `@1` in
   testing). Carving `@1…` out as a filter prefix removes those routes from
   reach of their natural query and silently changes ranking for anyone who
   does not opt in. The filter prefix must be lexically unambiguous — e.g. only
   active when the digit is followed by a query char and the digit is a
   *configured* trigger, with bare `@1` still offering digit routes — or it
   needs an escape hatch. As specified ("typing `@1` triggers album-only
   completion") there is no hatch.
2. **Ask (2) contradicts a settled decision.** "Match middle characters too if
   there is no ambiguity" re-litigates `decisions:capture-type-expansion-types-the-lead`,
   which rejected substring auto-apply because a unique substring does not prove
   intent. Typing `z` to mean `sase_blog_zettel/` is exactly the shape that was
   rejected for types, and routes are *less* safe than types: the vocabulary is
   109 vault-derived names Bryan does not fully control, not 8 configured
   words. First-unique-char substring expansion will misfire on short
   fast-typed queries with no undo affordance beyond Backspace-peel.
3. **"No ambiguity" is doing too much work.** With substring matching, "unique"
   is unstable: vault state (new notes, renames) changes what is unique
   between keystrokes, and the response must prove uniqueness against the same
   catalog snapshot the menu shows. The type-lead design already solved this
   (hidden competitors block, Today-name collisions block, parser re-check);
   the plan's "more powerful" variant drops those guards without replacements.
4. **`@3 → prose` has no target catalog.** Prose notes are not capture
   destinations; there is nothing for a `@3` route menu to list. Either `@3`
   must mean something other than a route ("open a prose note": a `note_goto`
   filtered to `type: [[prose]]`), or the plan must first make prose notes
   routable — a much bigger change (what does capturing a task "to a prose
   note" even mean, given prose notes hold no tasks by definition?).
   The task as written assumes a catalog that does not exist.
5. **Magic digits are undiscoverable.** `@1/@2/@3` carry no mnemonic; the menu
   must teach the mapping every time (scope chip / footer copy), and the
   `capture-complete` JSON needs a `scope` descriptor so the Mac can render it
   without re-implementing the mapping (thin-client rule). The task does not
   mention the Mac side at all, but every completion change lands twice.

## Options considered

| Option | Shape | Upside | Downside |
| --- | --- | --- | --- |
| A. Digit-prefix filter (task as written) | `@1sa` = album-scoped query `sa` | One extra keystroke, composes with `.` alias | Collides with digit routes; magic numbers; `@3` catalog missing |
| B. Letter mnemonic prefix | `@a`/`@n`/`@p`-style kind sigils | Self-teaching | Worse collision: eats single-letter route prefixes (`@p` matches plenty) |
| C. Scoped picker continuation | `@` menu gains kind-group headers + `#`/key to narrow | No grammar change, no collision | More keystrokes; Mac menu work instead of bob work |
| D. Rank groups, no filter | kind-grouped display, record/notebook de-emphasis | Zero grammar risk | Does not solve the 109-row problem for short queries |

A is still the best core — *if* the collision and catalog gaps are fixed. C is
a reasonable fallback if A proves too invasive in the tokenizer, but it should
not be the first attempt.

## Adjustments I would make (called out)

1. **Scope the trigger lexically, don't seize `@<digit>` globally.** Only treat
   a leading digit as a kind trigger when it is in the configured map *and*
   followed by at least zero query chars *and* the remainder still completes
   normally; keep digit-leading routes reachable (e.g. `@#1…` escape or "also
   show digit-route matches in a second group"). Never let a filtered query
   fall through to note creation: a kind-scoped query with no match must be an
   incomplete/refused state, not `placement: created` for `1sa.md`.
2. **Downgrade ask (2) to prefix-only auto-apply, gated per trigger.**
   Reuse the `auto_apply`/`accelerator` machinery verbatim (unique *prefix*,
   hidden competitors block, parser re-check, peel/undo semantics) and extend it
   to the route-kind scope — do not ship substring/middle-match expansion in
   v1. If substring expansion is still wanted, gate it behind a second
   explicit config flag and require ≥2 query characters, so one fast `z`
   cannot rewire a draft.
3. **Define `@3` as prose-note *goto*, not prose-route capture.** `@1`/`@2`
   filter the route menu (record-kind rows / notebook-kind rows); `@3` opens a
   `note_goto`-shaped menu filtered to `type: [[prose]]` whose accept *opens*
   the note instead of inserting a route. Document the asymmetry; do not make
   prose notes capture targets to serve this feature.
4. **Put the mapping in `capture:` config as digit→kind, additive and
   unknown-key-tolerant** (same tolerance as `type_leads`: older builds ignore
   it). Ship `1/2/3` only in Bryan's chezmoi layer, not in bob defaults, so a
   fresh vault keeps today's behavior byte-for-byte.
5. **Treat the Mac half as part of done.** `capture-complete` gains a `scope`
   descriptor (trigger digit, kind, "no-create" flag); the Mac renders the
   scope chip and applies `auto_apply` replacements exactly like type leads.
   No Mac-side filtering logic (thin-client rule). macOS CI gate applies.
6. **Latency proof required.** Route-candidate filtering must reuse the warm
   `capture-targets` snapshot (no new per-keystroke scan; kind is already on
   every row), with `bench_capture` before/after on the type/name lane and the
   ≤50 ms p95 budget held. Prose-goto listing reuses the `note_goto` living-note
   walk with a frontmatter-type filter, capped like other vault-wide lists.

## Recommended solution

**Do it, with the adjustments above — phased:**

- **Phase 1 — bob-cli route scoping (no auto-apply).** Config
  (`capture.route_triggers: {"1": "record", "2": "notebook"}` plus a separate
  `"3": "prose_goto"` pin), tokenizer/completion support for the digit-prefix
  field (query = remainder, replacement covers the whole token), kind-filtered
  candidates reusing the existing ranker, no-create refusal for filtered
  queries, `scope` in the JSON response, `docs/capture.md` update, latency
  bench. Verify: `@1sa` → only record rows incl. `sase_blog_zettel/`;
  `@1sa` with no match → incomplete, never `1sa.md`; unconfigured digits and
  digit routes unchanged.
- **Phase 2 — prefix-only auto-apply for scoped menus.** Port the type-lead
  `auto_apply` gates to the scoped route context (unique prefix, competitors
  block, parser re-check, peel/undo copy), behind `expand_on_unique_prefix`
  per trigger. Explicitly defer substring matching to a later decision, with
  the `capture-type-expansion-types-the-lead` rationale cited.
- **Phase 3 — Mac presentation + chezmoi enablement.** Mac renders scope chip
  and consumes `auto_apply` (no filtering logic client-side); Bryan's chezmoi
  sets his `1/2/3` mapping. macOS exact-SHA run to green.
- **Explicitly out of scope:** making prose notes capture targets; substring
  auto-expansion; new top-level sigils; changing default (unconfigured)
  `@`-digit behavior.

The plan's instinct — kind-scoped triggers plus instant expansion — is right
for a 109-route vault, but as written it collides with live route queries,
contradicts the settled prefix-only expansion rule, and assumes a prose-route
catalog that does not exist. With a lexically safe trigger, prefix-only
v1 expansion, and `@3`-as-goto, it becomes a small, bench-clean change that
fits the thin-client architecture instead of fighting it.
