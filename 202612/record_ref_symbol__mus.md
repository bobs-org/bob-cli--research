# Record-ref sigil: keep `#`, reject `+`, reserve leading `- #` for drawers/sections

## Summary

Keep the bob-cli-w9 design's `#stem` spelling for sibling-record refs and do not
switch the canonical sigil to `+` with a `,` alias. The `+`/`,` idea fails on three
independent grounds: `+` already means parent-task/pomodoro-count in every task
context, `+` is common in record prose (`C++`, `a+b`, `2+2`), and a `,` alias inside
note text would destroy ordinary commas because `,` is the most common prose
punctuation in the vault. The `#` collision the request worries about is real but
narrow and already solvable by position: a leading `- #...` on a first-level bullet
is the drawer/section selector, and every other `#stem` in note text is the record
ref. That is one documented edge case (`- #stem` where the stem is both a section and
a sibling record resolves as the section; the link-only bullet is written `[[...]]`),
not a reason to mint a new sigil. If `#` later proves intolerable because unmatched
`#words` mint Obsidian tags, the fallback is not `+` but a tag-free sigil (cleanest is
`?`, runner-up `>`), or no new sigil at all (`[[`-first with sibling-scoped
completion). The new epic should supersede bob-cli-w9 with explicit bead links and
close w9's phases first; the w9 plan text is otherwise sound and needs only small
adjustments.

## What bob-cli-w9 planned (baseline)

- Epic bob-cli-w9 (plan `plan:202612/record_links.md`) adds `#stem` record refs in
  record-note text: lex `#` at a Tasks-style left boundary, resolve against the item's
  album snapshot, refuse unknown/self/title placements with did-you-mean rewrites,
  expand to titled `[[<album>/<stem>|<Title>]]` wikilinks at commit, add `record_ref`
  spans plus `record.links` JSON, bump `GRAMMAR_REVISION` 43 to 44 as a `!` break.
- Refs live only in note bullets (first-level, nested, inside bold groups) and an
  update's parent-line text. Create titles refuse, `key::` values stay opaque, and
  `#hide` stays reserved. Scope is same-album, item-local in bulk drafts; task items
  keep `#type`.
- The vault already holds 161 hand-typed same-album links in 66 of 74 `sase_blog_zettel`
  records, so the Links cabinet lights up existing data on day one. That demand signal
  is the strongest argument the feature is worth building.

## Where `#` actually collides (and where it does not)

Verified against the capture grammar (`src/native/capture_language/`):

- `- / * +` first: task drawers. A `#` that begins a first-level bullet's body names a
  drawer (`src/native/capture_language/drawer_bullet.rs`); the menu-readable form is
  `- #future-work` becoming `- **Future Work**`. Record H2 sections reuse the same
  span family: a bold container `- **Title**` opens a new record note group
  (`record.rs` renders its title as `SpanKind::DrawerBullet`). So leading `- #...` is
  the drawer/section lane in both task and record-adjacent contexts.
- `/` is the existing alias for `#` wherever a `#` menu would open
  (`AliasId::HashMenu`, `expand_hash_alias`); `\` aliases `#` at an empty item start.
  A first-level notebook section bullet also uses `/`/`#` for its section menu.
- `,` is the existing alias for `+` where the Parent Task picker would open
  (`AliasId::ParentTask`, `expand_parent_task_comma_alias`); glued `,` continues a
  target run. `+` after a route (`@route+id`) is the parent-task slot, and `+N`/`++N`
  count pomodoro sessions. `+` is also a bullet marker.
- Completion today opens `CompletionContext::TaskType` on a record `#`, with the exact
  `#hide` candidate returning first; `record.rs` `refuse_record_markers` gives way in
  note text under the w9 plan so `#TYPE` names lose meaning there.

Consequences:

- Inline `#stem` (after words, inside nested bullets, inside bold groups, in update
  parent text) does not collide with the drawer lane. Only the whole-bullet form
  `- #stem` is ambiguous: drawer/section selector versus link-only note bullet.
- Task items are unaffected: they keep `#type` per ADJ-8, so no mixed-meaning `#` in
  the same item kind. Bulk drafts mixing task and record items resolve each record
  item against its own album; task items never run ref resolution.
- The remaining `#` carve-outs in the w9 plan (`C#`, `##`, `#-`, `\#`, code spans,
  comments, wikilink interiors, autolinks, URLs, all-digit `#123` fallthrough,
  `#hide`, clock-tag spellings) are all still required under any `#` design. They are
  the price of reusing an Obsidian-tag character, not evidence the design is wrong.

## Why `+` with a `,` alias is the wrong replacement

1. `+` already has a capture meaning. `@route+id`, the `+` parent-task picker, the
   glued `,` continuation, and `+N` pomodoro counts are load-bearing task grammar.
   Giving `+stem` a second meaning (sibling record) in record note text is
   mode-dependent reuse of a task sigil. It violates the one-sigil-per-question rule
   (`decisions:capture-sigils-say-where-what-how`) and confuses bulk drafts where the
   same draft holds task items (`+` = parent) and record items (`+` = sibling link).
2. `+` is noisy in prose. `C++`, `a+b`, `2+2`, `email+tag`, `cross+up` shapes appear in
   real notes far more often than `#word` shapes. Every one needs a left-boundary plus
   glued-punctuation guard, and `C++`-style runs need multi-char lookahead the `#`
   lexer does not need.
3. `,` as an inline alias breaks commas. The current `,` alias only fires where the
   Parent Task picker would open; in record note text that picker does not open, so a
   new `,`-to-`+` lane would have to fire after ordinary words. But ordinary prose is
   `word, next`: the comma is glued to the word. Firing there turns every typed comma
   into a `+` record-ref trigger. Guarding it (only before a stem, only with a trailing
   space) still hijacks the most common keystroke in notes and makes Undo-per-comma
   the norm. `/`-to-`#` avoids this because `/` is rare mid-sentence and already has
   glued-word, doubled-`//`, field, path, and album-route guards; `,` has no such
   safe harbor.
4. Ergonomics do not save it. `+` needs Shift on US keyboards just like `#`, so the
   alias is doing all the speed work — but `,` is the worst possible alias key inside
   prose, while `/` is a proven good one. `+`/`,` is slower and more error-prone than
   the status quo, not faster.
5. Retraining cost with no mnemonic gain. `#` already teaches "tag-like link" from
   Obsidian/Notion/Roam muscle memory and reuses the `hash_menu` lesson map, the `/`
   tip, and the Mac picker's `#` affordances (`decisions:mac-capture-is-a-thin-client`).
   `+` teaches "add/parent/count" everywhere else in the same app. Nothing about `+`
   says "sibling record".

Verdict on the first thought: reject `+`/`,`. Do not implement it even as an
experiment; the comma lane alone is disqualifying.

## Systematic single-character alternatives

Constraint set for any canonical record-ref sigil: no existing task meaning in any
mode (positional reuse still confuses), rare glued-to-word in record prose, a safe
unshifted alias key, and at least a weak "link" mnemonic.

- `#`: familiar, alias (`/`) and menu infra already exist, left-boundary rules
  written. Costs: drawer/type/section overlap at exactly one position
  (first-level leading), Obsidian-tag minting on fail-open (forces fail-closed with
  carve-outs), clock-tag/`#hide` exceptions. Net: best single character.
- `+`: fails all four constraints (see above). Worst viable candidate.
- `@ ^ : ~ & * % ! =`: all name task concepts (route, block id, task link/move,
  relation, depends, blocks, directive, close, relation-flip/pomodoro-name). Reuse in
  record text is mode-dependent and unteachable. Reject.
- `. , / \ ; - x s`: all are alias or toggle keys with task lanes. Reuse as canonical
  collides with their alias contracts. Reject.
- `$`: prices, shell vars, math (`$3`, `$HOME`). Tag-free but noisy and unmnemonic.
  Reject.
- `_`: emphasis and `snake_case`. `__bold__` alternative collides. Reject.
- `|`: tables and `[[a|b]]` alias separator plus the `|` label-attach lane. Glued
  `|stem` is rare, but the label lane and table syntax make it load-bearing
  elsewhere. Weak mnemonic. Reject.
- `>`: arrow-like (`->` link intuition), glued `>stem` rare in prose. But `>` is the
  transfer operator (`@a+x > @c+tid`), line-start blockquote (`- > quote`), and
  `=>`/`->` syntax. Needs quote/transfer guards plus a new alias (no unshifted key is
  free). Runner-up at best.
- `?`: the only ASCII punctuation with no sigil, alias, or syntax meaning at token
  start (`[?]` ticklers are bracketed). Glued `?stem` is nearly absent from prose
  (`word?` trails, never leads). Tag-free, so fail-open is safe prose instead of a
  minted tag. Costs: weak mnemonic ("query" not "link"), needs Shift like `#`, needs a
  brand-new alias lane (natural key `/` is taken by `#`), new completion context, new
  lesson map, new lexer guards anyway. Viable only if `#` tag-minting proves
  intolerable — and even then `[[`-first (below) likely beats it.
- Digraph/`[[`-only (not a single char, listed for completeness): zero new sigil, zero
  collision, zero tag risk. Type `[[` + stem, completion scoped to album siblings.
  Costs: two chars plus Shift, loses one-keystroke discoverability and the
  exact-or-refuse did-you-mean path unless deliberately added for `[[album/...]]`.
  Cheapest safe fallback; consider it before any novel sigil.

No free character beats `#` on familiarity plus infra reuse. The ranking is
`#` first, `[[`-first second, `?` a distant third for a future tag-free redesign, `>`
fourth, and `+` last (do not pick).

## Critique of the w9 plan (beyond the symbol)

The plan is sound and should be kept. Adjustments worth making in the superseding
epic (all small; none relitigates the shipped verdict):

- ADJ-A (leading-bullet precedence): state explicitly that a first-level leading
  `#` is always the drawer/section selector. A note bullet that is only a record
  link is written `[[<album>/<stem>]]` or with leading prose (`see #stem`). Add one
  test: `- #<stem>` where the stem is both a section and a sibling resolves as the
  section.
- ADJ-B (size the `!` break): audit existing `#word` tokens in album record notes
  before grammar 44 lands. Any `#tag` Bryan actually uses in record text (beyond
  `#hide` and clock tags) becomes a refusal after the bump. List them in the epic as
  known-breaks with rewrites, the same way clock tags are handled.
- ADJ-C (clock tags): keep `clock_tag_spellings = uniform` (refuse `#on`/`#off`/etc.
  in record text). The literal branch preserves today's behavior but permanently
  reserves five common English words from ever being record stems. Uniformity is the
  cleaner long-term rule; the `!` line already announces it.
- ADJ-D (bulk locality): keep item-local resolution and no forward refs to records
  created in the same draft. Document the workaround (commit the create, then link)
  in `docs/records.md` so the refusal copy does not read as a bug.
- ADJ-E (Mac rollout): keep additive JSON plus neutral-fallback rendering, and keep
  the hardware-verification gate. Do not add a capability-negotiation flag unless
  the fallback proves unusable on CI or hardware.
- ADJ-F (latency): keep the lane-cost discipline
  (`decisions:capture-keystrokes-have-latency-budgets`). Record items reuse the
  already-loaded album `FolderIndex`; task drafts pay nothing. Bench
  capture-parse and dry-run/commit on record items before and after, per the plan.
- Non-goals to preserve: no quoted titles, no `|alias` syntax, no cross-album `#`,
  no creating records from unmatched refs, no auto-apply of unique prefixes
  (`decisions:capture-type-expansion-types-the-lead`). Each would reintroduce guessing
  at commit time.

Is this a good idea at all? Yes. Hand-typed `[[album/stem|Title]]` links already
exist at scale, the Links cabinet (`decisions:cabinets-absorb-catalogs-at-render-time`)
makes them visible in walk order with mutual/hidden/broken handling, and capture-time
`#stem` with exact-or-refuse removes the two current failure modes (typo'd stems and
accidental tags). The `!` grammar bump rides the normal daily train
(`decisions:bob-cli-releases-ride-a-daily-train`); no version or changelog edits.

## Recommended solution

1. Keep `#stem` as the canonical record-ref spelling and `/` as its capture alias.
   No `+`, no `,` lane, no new sigil, no new alias id.
2. Adopt ADJ-A through ADJ-F above into the superseding epic; everything else in
   `plan:202612/record_links.md` (phases, contract, decisions, thresholds, footer
   rename, docs, tests) carries over unchanged.
3. Grammar and JSON stay as planned: `GRAMMAR_REVISION = 44`, `record_ref` spans with
   `resolved | unknown | self | in_title`, `record.links` / `note_files[].links`,
   human copy `+N links → Title[, Title…]`.
4. Docs: `docs/capture.md` (sigil alias section keeps `/` → `#`; add the
   first-level-bullet precedence sentence) and `docs/records.md` (record-note marker
   section plus "Hidden notes" cross-reference). Read the docs reference memory before
   editing docs.
5. Tests: the plan's list plus the ADJ-A leading-bullet test and the ADJ-B audit
   fixtures (one test per grandfathered `#word` shape refused with rewrites).

## Superseding bob-cli-w9 (how to link and close)

Do not edit history or hand-flip statuses. From a workspace checkout:

- Draft the replacement epic plan first (it cites this research and the carried-over
  w9 plan), then create the new epic bead from it. Before creating any bead, use the
  new-task skill flow so duplicates and active-epic ownership are checked.
- Link the two epics in both directions with a bead note on each naming the other
  bead id (old epic notes the superseding epic id and reason; new epic plan references
  the superseded `bob-cli-w9` id and its plan artifact). Use `sase bead ref` or
  `sase bead dep` linkage if the bead help offers a supersedes relation; otherwise the
  paired notes plus the plan reference are the link.
- Close w9 last, not first: every w9 phase (`bob-cli-w9.1`–`.5`) is currently
  `in_progress` with agents killed, so close or cancel each unfinished phase
  explicitly (resolution `superseded`/`canceled` with a reason naming the new epic),
  then close `bob-cli-w9` itself with resolution `superseded` and a reason naming the
  new epic id. Closing never cascades, so the epic close is rejected until its
  descendants are finished; `--force` with a non-`done` resolution exists but prefer
  explicit per-phase closes so the audit trail shows what was dropped versus carried.
- Never close the replacement epic as part of this operation; its land agent owns its
  lifecycle. The killed w9 agents' partial work is abandoned; do not cherry-pick their
  trees into the new epic except through the new epic's own phases.
