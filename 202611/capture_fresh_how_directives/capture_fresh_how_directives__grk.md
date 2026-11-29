# Capture `%f` and the how-family migration

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should Bob add a `%f` (fresh) capture directive for new tasks, migrate `s:<N>` / `z:<Z>` / `$<N>` onto `%s` / `%z` / `%p`, and make each new directive completable and beautiful? Lead the design, critique the request, adjust requirements where justified, and recommend a solution.
- **Evidence:** bob-cli `src/native/capture_language/{directive,markers,snooze,completion,model,mod}.rs`; `src/native/capture_complete/{directives,snooze,model,engine}.rs`; `src/native/capture/{plan,cli,snooze}.rs`; `src/native/capture_parse.rs`; `src/native/freshness/state.rs`; `docs/capture.md` (grammar glance, scheduling, directives, snooze); `docs/freshness.md` §§1, 4, 8; `docs/guides/snooze-task-for-later-today.md`; glossary Capture, Capture Alias, Task Freshness, Snoozed Task; `decisions:capture-sigils-say-where-what-how`, `decisions:ready-is-freshness-gated`, `decisions:mac-capture-is-a-thin-client`, `decisions:task-decay-is-one-ladder`, `decisions:review-walk-is-tiered`, `decisions:bob-cli-releases-ride-a-daily-train`; `cli_rules.md`; prior independent design `research:202610/capture_drawer_and_directive_grammar/capture_drawer_and_directive_grammar__grk.md`.
- **Date of evidence:** 2026-11-29 (bob-cli grammar revision 34, capture-parse / capture-complete `schema_version` 1).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| How-family before / after | 483.094 × 336 px | 100.0% |
| Morning-walk birth | 544.916 × 538 px | 100.0% |

## Bottom line

**Yes: do this.** `%f` fills a real gap, and moving schedule, snooze, and priority onto `%` is the same cleanup that made `#` name and `%` direct.

The rule that makes the feature intuitive:

**`%` says how this item happens.** Clipboard, Pomodoro note, template, and listen already live there. Freshness, schedule, snooze, and priority are the same question asked of a new task: how is it born?

Default `%f` must do **two** writes, and both are load-bearing:

1. Mint Next (`[*]`), with **no** Today link.
2. Stamp `[fresh:: today]` through `stamp_fresh`.

A Next task with no stamp is `lane_due` today (`docs/freshness.md`: no `fresh` ⇒ the Next lane walks). Stamping without changing the lane leaves a Ready task in NEW (NEW is Ready ∧ unstamped). Only Next **and** a today-stamp skips this morning's review and returns tomorrow under `freshness.next_interval` (default 1). `%f0` is the other triage answer: Ready, implicit P0, stamped, in the READY pool, rotten after the Ready interval (default 7).

Migrate `s:` / `$` / `z:` onto `%s` / `%p` / `%z` as the canonical spellings. Keep the old tokens as **silent aliases** with byte-identical behavior and optional rewrite tips. Do not hard-retire them the way `p:` was retired.

![Today percent owns clip, note, template, and listen at item edges, while schedule, dollar, and snooze sit at the line end. The proposal moves those three into the percent family and keeps the old spellings as silent aliases.](how_family_before_after.png)

**Caption.** Schedule, snooze, and priority join clip, note, template, and listen in the percent how-family. The old line-end spellings stay typeable.

## Is this a good idea?

**Yes.** Three product problems are real, and they share one cause.

### 1. There is no "I already triaged this" birth gesture

Bare capture writes Ready (`[ ]`) with no `[fresh::]`. `docs/freshness.md` §1 is explicit: every new capture arrives without `fresh` and is due as NEW. Glossary Task Freshness says creation never stamps.

That default is correct for inbox dump. It is wrong for the capture Bryan already understands: a real Next task that should not open the morning walk, or a confirmed Ready task that belongs in the backlog.

Today's nearby gestures do not fill that hole:

| Gesture | Lane | Stamp | Today-linked? | Walk today? |
| --- | --- | --- | --- | --- |
| Bare task | Ready | no | no | NEW |
| `@route:id` with body | Next | no | yes | no (`planned_today`) |
| `z:<when>` new task | Next | yes (like linking) | snooze row, not a Pomodoro | no (`planned_today`) |
| `s:<N>` | Blocked `[?]` | no | no | no (not Ready, not a walked lane) |
| `$<N>` | Blocked (rolled date) | no | no | no |

`@route:id` skips review by making the task Today. `z:` skips it by parking a same-day wake. Neither is "this is Next, but not today." `%f` is that missing row: Next, unlinked, stamped, due tomorrow.

### 2. Combining freshness and lane is required, not decorative

The request pairs "give it a `fresh` property so it does not show up in the GTD review walk right away" with "default to Next" and "`%f0` for Ready / P0." Those look like two features. The walk evaluator makes them one:

```text
in_scope(t) = Ready TODO ∧ lane-visible ∧ ¬recurring ∧ ¬daily-note ∧ ¬planned_today
state NEW   = Ready ∧ no fresh
lane_due(t) = walked Next/Pending ∧ (no fresh ∨ today ≥ fresh + lane_interval)
tier NEW    = Ready ∧ state NEW
tier NEXT   = lane next ∧ walk_scope ∧ lane_due
```

Consequences:

- Ready, no stamp → NEW today. (`%f` without a lane change fails the request.)
- Next, no stamp → NEXT today. (`%f` as Next without a stamp fails the request.)
- Next, stamped today → skip until tomorrow. (Default `%f`.)
- Ready, stamped today → READY pool, not NEW. (`%f0`.)

Do not invent `%f<N>` as "refresh in N days." `[refresh:: N]` is a different field, and a future-dated `[fresh::]` is already a lint that evaluates as unstamped.

### 3. `s:` / `$` / `z:` are how-markers wearing terminal clothing

`decisions:capture-sigils-say-where-what-how` already says `@` is where, `#` is a place or type, and `%` is how. The 2026-10 drawer/directive design made that teachable: `%c` clip, `%n` note, `%t` template, `%l` listen. Schedule, priority, and snooze still sit in a second dialect — terminal-region tokens, extracted by `extract_terminal_markers`, painted as `SpanKind::Schedule` / `Priority` / `Snooze`, documented apart from the `%` table.

`$` is also shell-hostile (`bob capture buy milk '$2'`). `%p2` is the same intent without quoting. That alone would justify the rename; folding it into the `%` menu is how people learn it.

The current `%` menu is three rows (`%c`, `%n`, `%t`) plus URL-only `%l`. That card is the teaching surface. Adding `%f` / `%s` / `%z` / `%p` there is how the migration becomes obvious instead of a second cheat-sheet.

## Would I take a different approach?

I would still ship this. I would not split `%f` from the how-family migration, and I would not hard-retire `s:` / `$` / `z:`.

**I would ship `%f` and the three migrations in one grammar revision.** Splitting "add `%f` now, rename the others later" teaches the `%` card twice. Grammar 35 should be the whole how-family.

**I would keep `s:` / `$` / `z:` as silent aliases**, not teaching errors. `p:` was retired because `$` had already replaced it. These three are the live spellings, high-frequency, and `$` still has to stay literal mid-line (`Pay $3 to Bob`). Silent aliases match `cli_rules.md`'s command spirit: old spelling, byte-identical behavior, no deprecation output, help prints only the canonical `%` forms. Optional `sigil_alias_tip`-style copy ("Next time write `%s1`") is the teaching channel, the same way Mac already teaches `\` → `%`.

**I would not auto-link `%f` into Today.** Colon-link is the Today gesture. `%f` is the unlinked Next gesture. Mixing them silently would collapse the gap this feature exists to fill.

**I would not auto-stamp every new capture.** NEW exists so inbox dump still walks. `%f` is the opt-in confirmation at birth. Glossary copy has to change from "creation never stamps" to "creation stamps only on explicit `%f` / `%f0`."

**I would not make `%f<N>` mean a freshness interval.** `%f` and `%f0` only. `%f1` is a teaching error, not P1 and not "refresh in one day."

**I would parse `%s` / `%p` / `%z` into the existing `scheduled_offset` / `priority_level` / `snooze` fields.** The planner already knows those. `%f` is the only new planner intent.

**I would keep alias extraction terminal-only** so `Pay $3` and a leading `$2` stay money, while canonical `%p` uses the ordinary `%` edge rule (`%p Buy milk` is valid). That is the one place old and new spellings differ, and it is a gift.

## Requirement adjustments

Call-outs the lead should adopt or explicitly reject.

| ID | Adjustment | Why it is justified |
| --- | --- | --- |
| **ADJ-1** | `%f` writes Next (`[*]`) **and** `[fresh:: today]` via `stamp_fresh`. No Today link. No extra block ID unless another marker already mints one. | Next without a stamp walks today. A Today link is a different gesture (`@route:id`). |
| **ADJ-2** | `%f0` writes Ready (`[ ]`), implicit P0 (no priority field), and `[fresh:: today]`. | Matches the request's "ready / P0" reading. There is still no `$0` / `%p0`. |
| **ADJ-3** | `%f1`, `%f2`, …, `%f01`, and `%f` plus any non-`0` suffix are invalid. Teach: "`%f` is Next; `%f0` is Ready." | `%c0` is already invalid. Reusing the digit as a refresh interval or a priority would collide with both `%c` and `%p`. |
| **ADJ-4** | `%f` is valid only on a **new task** item (bare task, routed task, list bullet, `@route^id` new-id, `@route:id` **with body**). Refuse existing-task forms, notes, drawers, records, notebooks, refs, `%n`, completions, transfers, project-note captures, and requirement bullets. | The request. Existing tasks already have Alt+F. |
| **ADJ-5** | Allow `%f` with a new-task colon link (`Fix sink @home:fix %f`): the colon already makes Next + Today; `%f` adds the stamp so a later unlink does not dump the row into NEW. Refuse `%f0` with a colon link. | Link raises Ready to Next. Ready + Today-link is two lanes at once. |
| **ADJ-6** | Refuse `%f` with `%s` / `%p` / `%z`. Schedule and priority force `[?]`. Snooze already stamps and raises Next, and `%f0` + snooze contradicts Ready. | One birth lane per item. Existing `z:` already refuses `s:` and `$`. |
| **ADJ-7** | Compose `%f` with `%c` (clipboard children under a fresh task). Allow `%t` + `%f` so each expansion is born fresh. Keep current `%t` refusals for `%c` and session operators. | Clip-onto-a-confirmed-task is a real gesture. Template expansion already copies item markers. |
| **ADJ-8** | Canonical spellings are glued, no colon: `%s3`, `%z1530`, `%p2`. `%s:3` and `%z:1530` are `unknown_directive` with copy that names the glued form. | `%` directives never used a colon. Teaching `s:` leftovers as errors is cheaper than accepting two shapes. |
| **ADJ-9** | `%s` with no digits is `%s1` (tomorrow). `%s0` is today Blocked, matching `s:0`. The `s:<N>` alias still requires digits, matching today's lexer. | The request's default. Changing bare `s:` would not be byte-identical. |
| **ADJ-10** | `%p` with no digits is `%p1`, matching `$`. `%p0` is invalid: "P0 is implicit; omit `%p`. To skip NEW on a Ready task, write `%f0`." | `parse_priority_token("$0")` currently lexes and later dies at `resolve_priority`. Fail at the letter, and point at `%f0`. |
| **ADJ-11** | `%z` without a time is incomplete (picker), matching `z:`. After `%z`, completion switches to the existing `snooze` context; accept inserts a glued `%zHHMM`. | Snooze already has the best picker in capture. Do not rebuild it under `directive`. |
| **ADJ-12** | Keep `s:<N>`, `$` / `$<N>`, and `z:<when>` as silent aliases: same writes, same conflicts, still terminal-region only. Help, preview captions, and the `%` menu print only `%s` / `%p` / `%z`. Optional rewrite tip when the old token is typed. | Hard retirement is harsher than `p:` was. Muscle memory and `$` quoting stay working. |
| **ADJ-13** | Canonical `%` forms use the **edge** rule (either end of a physical line, other markers transparent). Aliases stay terminal-only. | `%s Buy milk @home` is the beautiful leading form. Leading `$2 Buy milk` must not become P2. |
| **ADJ-14** | Grammar revision **35**. capture-parse / capture-complete `schema_version` stays **1** with additive `span.directive` values (`fresh`, `schedule`, `priority`, `snooze`) and additive result `fresh`. Mark `!` only if aliases are dropped. | New letters make previously-invalid `%f` succeed; that is a grammar bump, not a JSON break. `decisions:bob-cli-releases-ride-a-daily-train`. |
| **ADJ-15** | Amend `docs/freshness.md` §1, glossary Task Freshness, and `docs/freshness.md` §8's capture row. `%f` is an explicit human confirmation at birth, not automation. | Today's contract says creation never stamps. Shipping `%f` without that amendment makes the evaluator docs false. |
| **ADJ-16** | Record a decision amending `capture-sigils-say-where-what-how`: `%` how includes birth (fresh / schedule / snooze / priority), not only payload expansion. | The 2026-10 record lists only `%c` `%n` `%t` `%l`. This is the same sigil, a wider job. |
| **ADJ-17** | `DirectiveCandidate.name` / `summary` become owned `String`s so `%p` rows can carry configured level labels. JSON shape stays the same. | Today's `&'static str` cannot name P1–P4 from config. |
| **ADJ-18** | Do not mint `[refresh::]`, future `fresh` dates, or a keep streak. Do not write a Rotten Log entry at birth. | `%f` is confirmation, not a keep. Decay starts at 0. |
| **ADJ-19** | Mac paints from `span.kind` + additive `span.directive`, never from `z:` / `s:` / `$` bytes. `%z` must keep the snooze picker. `\` → `%` already opens the menu (`AliasId::DirectiveMenu`). | `decisions:mac-capture-is-a-thin-client`. Byte matching would miss `%z`. |

## Current grammar, in enough detail to extend it cleanly

### Two dialects for "how"

`directive.rs` lexes edge `%` tokens. Complete kinds today are `Clip { count }`, `Note`, `Template`, `Listen`. Bare `%` is incomplete. `%c0` and leading zeros are invalid. Unknown `%f` / `%s` / `%z` / `%p` already fail with `unknown_directive`, so the new letters are currently errors, not prose.

`markers.rs` + `snooze.rs` extract terminal `s:<digits>`, `$` / `$<N>`, retired `p:<digits>` (teaching error), and `z:<when>`. `s:` without digits is **not** a schedule token. `$` defaults to 1. `$0` lexes as level 0 and dies later ("not a configured priority level"). Implicit P0 is the absence of a priority field (`docs/capture.md`).

`ParsedCaptureText` already carries `scheduled_offset`, `priority_level`, and `snooze`. There is no freshness field. `format_task_line` writes `[ ]` unless a schedule is present (`[?]`); `format_pomodoro_task_line` writes `[*]` for Today-linked new tasks. Snooze on a new task reuses ordinary construction, mints an id, writes Next, stamps like linking, and parks the link under `## Snoozed` with no Pomodoro row.

### Completion

`CompletionContext::Directive` replaces the whole `%…` token. The menu at bare `%` is `%c`, `%n`, `%t`, plus `%l` on a URL. Each row has `token`, `name`, `summary`, `detail`, `disabled_reason`, `replacement`, `cursor_after`. Disabled rows stay visible in the editor and drop out of shell completion.

`CompletionContext::Snooze` replaces **only the value after `z:`**. Candidates are four-digit `HHMM` with labels (meeting ends, `+30m` / `+1h` / `+2h`, existing snooze times). Bare `z:` uses `initial_selection: "none"`.

There is no completion context for `s:` or `$`. That is the completion hole the migration should close.

### Walk contract

NEW is Ready and unstamped. READY is confirmed or exempt Ready. Next walks on `lane_due`, default interval 1 day, so a today-stamp drops it until tomorrow. Snoozed and Today-linked tasks are `planned_today` and out of scope. Freshness never changes a lane; writers do. `%f` is a writer.

![A new task walks in NEW only when it is Ready and unstamped. Percent-f0 confirms Ready into the pool. Percent-f, schedule, priority, and snooze skip today's walk.](fresh_walk_birth.png)

**Caption.** Skip-today is not one mechanism. `%f0` confirms Ready. `%f` parks Next until tomorrow. `%s` / `%p` / `%z` leave the walk because the row is Blocked or planned for later today.

### Wire

`capture-parse` `schema_version` is 1. `span.directive` is omitted or `"clip"` / `"note"` / `"listen"` / `"template"`. Grammar is advertised as `GRAMMAR_REVISION` (34). Clients already `decodeIfPresent`. Adding directive names is additive; changing what `%f` means (error → success) is the grammar bump.

## Recommended design

### Tokens

| Typed | Status | Writes | Morning walk today |
| --- | --- | --- | --- |
| `%f` | complete | `[*]` `#task` … `[fresh:: today]` | skip (Next, stamped today) |
| `%f0` | complete | `[ ]` `#task` … `[fresh:: today]` | skip (READY, FRESH) |
| `%s` / `%s1` | complete | `[?]` + `[scheduled:: tomorrow]` | skip |
| `%s0` | complete | `[?]` + `[scheduled:: today]` | skip (Blocked) |
| `%s<N>` | complete | `[?]` + date today+N | skip |
| `%p` / `%p1` | complete | `[?]` + configured P1 + rolled date + Schedule Log | skip |
| `%p<N>` | complete | same at level N | skip |
| `%z` | incomplete | — | picker |
| `%z<when>` | complete | Next + stamp + snooze row, no Pomodoro link | skip (`planned_today`) |
| `s:<N>` `$<N>` `z:<when>` | aliases | identical to `%s` / `%p` / `%z` | same |

Letters stay lowercase. One of each letter per item (`duplicate_capture_marker`). `%f` and `%f0` share the fresh discriminant: you cannot write both.

### Conflict matrix

Keep today's snooze/schedule/priority refusals, restated on the canonical tokens:

| Pair | Result |
| --- | --- |
| `%s` + `%z` | refuse (day vs later-today) |
| `%p` + `%z` | refuse |
| `%s` + `%p` | allowed: explicit `%s` wins the date, `%p` still writes priority, no roll / no Schedule Log (today's `$` + `s:` rule) |
| `%f` + `%s` / `%p` / `%z` | refuse |
| `%f0` + colon-link | refuse |
| `%f` + `%c` | compose |
| `%f` + `#<type>` | compose |
| `%f` + `&` / `*` / `~` on a **new** task | compose; mint id as those modifiers already require |
| `%n` / `%l` / notes / existing-task / `%f` | refuse `%f` |

Error copy names the canonical token first, then the alias if that is what was typed: "fresh `%f` cannot be combined with `%s`; drop one of them (`%f` parks Next until tomorrow, `%s` defers to another day)."

### Completion copy

Bare `%` menu, editor order (existing three first so the card does not reshuffle under muscle memory, then birth, then URL-only listen):

| token | name | summary | detail |
| --- | --- | --- | --- |
| `%c` | Clip | Paste clipboard content | Add a count, such as `%c3`, to paste the last three clips. |
| `%n` | Pomodoro note / New notebook | (existing context copy) | (existing) |
| `%t` | Template | Expand this draft once per row | (existing) |
| `%f` | Fresh Next | Skip morning review; land in Next | Writes `[*]` and `[fresh:: today]`. Due tomorrow. Not Today. `%f0` keeps Ready / P0 instead. |
| `%s` | Schedule | Defer N days (default tomorrow) | `%s` is tomorrow. `%s0` is today Blocked. `%s3` is in three days. |
| `%p` | Priority | Set Pn and roll a date | `%p` is P1. Levels come from config. P0 is implicit: omit `%p`, or write `%f0` to confirm Ready. |
| `%z` | Snooze | Later today, same day only | Opens the snooze picker. `%z1530`, `%z19`, `%z+1h`. For another day, use `%s`. |
| `%l` | Listen | (existing, URL-only) | (existing) |

Disable in place, with reasons, when the item cannot use that letter:

- `%f` / `%f0`: "Fresh applies to a new task."
- `%s` / `%p`: reuse today's "this capture form takes no `s:<N>`" family, wording updated to `%s` / `%p`.
- `%z`: reuse today's snooze-needs-a-task copy.
- `%f` when `%s` / `%p` / `%z` already present: the conflict sentence.
- `%p<N>` past the configured count: the existing level error, `%p` spelling.

Query filter stays "letter after `%`." `%f` shows `%f` and `%f0`. `%s` shows `%s`, `%s0`, `%s1` (and typed `%s3` as a valid count row, same pattern as `%c3`). `%p` lists every configured level with its label and window (`P1 · high · 2–7 days`). `%z` **leaves** the directive menu as soon as the token is `%z` or `%z…` and serves `CompletionContext::Snooze`; `replacement` covers the whole `%z<when>` token; candidate `replacement` is `%z` plus `HHMM`.

Shell completion keeps the `directives` group and omits disabled rows. `%p` is the spelling zsh can complete without quoting `$`.

### Planner

1. Extend `DirectiveKind` with `Fresh { ready: bool }`, `Schedule { days: u64 }`, `Priority { level: u64 }`, `Snooze { raw: String }`.
2. `resolve()` fills existing `scheduled_offset` / `priority_level` / `snooze` from `%s` / `%p` / `%z` **or** from the terminal aliases (at most one source per field).
3. Add `fresh: Option<FreshIntent>` on `ParsedCaptureText` (`Next` or `Ready`).
4. `format_task_line` takes an optional lane override: Next `*`, Ready ` `, scheduled still `?` and wins over `%f` because that pair is refused first.
5. After the line is built, `stamp_fresh(&line, today)` so placement, `[unblocked::]` clearing, and keep clearing match every other human stamp. New tasks have no keeps.
6. Preview / dry-run shows the stamp and lane on the planned line. Human output mentions `fresh Next` or `fresh Ready`. JSON adds optional `fresh: { "lane": "next" | "ready" }`.
7. Multi-note items refuse `%f` the way they already refuse `s:` / `$` / `%c` (`multi_note_marker`).

### Editor spans

Keep `SpanKind::Directive` for every `%` token so Mac highlighting stays one hue for the family. Stamp additive `span.directive`:

- `%f` / `%f0` → `"fresh"` (optional `fresh_lane`: `"next"` | `"ready"`)
- `%s<N>` → `"schedule"` (optional `days`)
- `%p<N>` → `"priority"` (optional `level`)
- `%z<when>` → `"snooze"`

Alias tokens keep today's `Schedule` / `Priority` / `Snooze` kinds so an older Mac still paints `z:1530`. A current Mac that already keys snooze tint off `kind: "snooze"` will paint `%z` once `directive: "snooze"` is decoded; if any Swift path matches the `z:` prefix, fix that in the Mac follow-through, not by making `%z` a second grammar.

### Docs and help

- `docs/capture.md` glance: drop the extra "`z:` snoozes…" sentence; `%` says how, including birth.
- Scheduling / snooze sections teach `%s` / `%p` / `%z` first, aliases in a short "still type" paragraph.
- Directives table gains the four rows; incomplete `%` copy lists `%c %n %t %f %s %p %z` and URL `%l`.
- `src/native/capture/cli.rs` help (then `just docs-gen`) uses the same order.
- `docs/guides/snooze-task-for-later-today.md` examples become `%z1530` with `z:` as alias.
- Freshness contract amendments in **ADJ-15**.

### Tests worth writing first

- Lexer: `%f`, `%f0`, invalid `%f1` / `%f01`; `%s` = 1, `%s0`, `%s:3` unknown; `%p` = 1, `%p0` invalid; `%z` incomplete, `%z1530` complete, `%z:1530` unknown.
- Edge vs terminal: `%s Buy milk @home` schedules; `s:1 Buy milk` stays prose; `Pay $3` stays money; `%p2 Pay Bob` is P2.
- Aliases: `s:2`, `$`, `z:19` still plan identically, including conflicts.
- Planner: `%f` line is `[*]` + `[fresh:: today]` + no Task Link; `%f0` is `[ ]` + stamp, no priority field; evaluator says no NEW / no NEXT today.
- `%f` + `%c` writes stamped Next with clip children.
- `%f` refused on `@route:id` with empty body; allowed with body; `%f0` + colon-link refused.
- Completion: bare `%` row order; `%f` query shows `%f` / `%f0`; `%z` switches context; `%p` rows use config labels; disabled reasons on note items.
- capture-parse: additive `directive` values, schema still 1, grammar 35.

## Critique of the request, compressed

The request is the right feature with the right letters. Three places I would not follow it literally:

1. **Do not hard-migrate off `s:` / `$` / `z:` in the same breath as adding `%f`.** Canonicalize, alias, teach through the menu and tips. Retire later only if the tips show the old spellings are gone.
2. **Do not let `%f<N>` grow.** The `0` in `%f0` is P0 / Ready, taught against `%p0` being invalid. Further digits would impersonate `%p` and `%c`.
3. **Do not treat `%f` as stamp-only with Next as a separate default that could be dropped.** Next-unstamped walks today. The pair is the feature.

Everything else in the request — new-task only, default Next, `%f0` Ready, `%s` default 1, `%z` keeping its when-grammar, excellent completion — should stand.

## Recommended solution

Ship **grammar 35** as one how-family epic, bob-cli first, Mac decode second (`decisions:mac-capture-is-a-thin-client`).

1. **`%f` / `%f0`** on new tasks only. Default Next + `stamp_fresh` today, unlinked. `%f0` Ready / implicit P0 + stamp. No `%f<N>` beyond `0`. No Today link, no `[refresh::]`, no Rotten Log at birth.
2. **Canonical `%s<N>` / `%p<N>` / `%z<when>`** at item edges, parsed into the existing schedule / priority / snooze planner fields. `%s` = 1, `%p` = 1, `%z` incomplete until a time. No colons inside `%` tokens.
3. **Silent aliases** `s:<N>` / `$<N>` / `z:<when>`, terminal-region, byte-identical, optional rewrite tips. Help and the `%` menu print only the new spellings.
4. **Completion** extends the directive card with the copy table above, disables inapplicable rows, lists configured `%p` levels, and hands `%z` to the existing snooze picker with a glued `%zHHMM` replacement.
5. **Contracts:** grammar 35; JSON schema 1 additive; no `!` unless aliases are dropped; freshness docs and glossary amended so creation may stamp on explicit `%f`; decision record widens `%` how to include birth.

That is the design I would implement: one sigil for how, two freshness answers (`%f` / `%f0`), three migrated birth markers, and the old keystrokes still in the muscle.
