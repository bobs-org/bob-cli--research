# Capture `%f` and the `%` how-family: consolidated design

> **Research query:** How should bob-cli implement a new `%f` (fresh) capture directive
> — valid only when capturing a new task, giving it a `fresh` property so it does not
> show up in the GTD review walk right away, defaulting to Next status with `%f0` for
> Ready (P0) — while migrating `s:<N>`, `z:<Z>`, and `$<N>` to new `%s<N>` (defaulting
> to 1), `%z<Z>`, and `%p<N>` directives, each with excellent completion support and
> descriptions? Is this plan a good idea, would a different approach be better, which
> requirement adjustments are justified, and what intuitive, reliable, and beautiful
> solution is recommended?

![Infographic overview of the capture %f fresh directive and the % how-family directive design](capture_percent_how_family_infographic.png)

## Bottom line

**Build it.** All five researchers independently concluded the feature is right, and
the strongest argument is already a recorded decision:
`decisions:capture-sigils-say-where-what-how` says `@` is *where*, `#` is *what*, and
`%` is *how*. Schedule (`s:<N>`), snooze (`z:<Z>`), and priority (`$<N>`) are three
"how" markers living outside `%` — trailing-only, shell-hostile (`$2` expands in
bash/zsh), prose-colliding (`Pay Bob $3`), and invisible to the one menu that teaches.
`%f` then fills a real gap: today there is **no** "I already triaged this at capture"
gesture — a bare capture lands in NEW this morning, and even a plain Next task would
walk today as a due NEXT row.

Recommended shape, [one breaking grammar revision (34 → 35)](#contracts), shipped
`feat(capture)!` on the release train (`decisions:bob-cli-releases-ride-a-daily-train`):

| Token | Meaning | Default / validity |
| --- | --- | --- |
| `%f` | Fresh **Next**: `[*]` + `[fresh:: today]` via `stamp_fresh`; **no Today link** | No argument; `%f1`–`%f9` refuse with teaching copy |
| `%f0` | Fresh **Ready (P0)**: `[ ]` + `[fresh:: today]`; no priority field | `0` = P0/Ready, never "zero days fresh" |
| `%s` / `%s<N>` | Schedule N days out, `[?]` Blocked (today's `s:<N>` semantics) | `%s` = `%s1`; `%s0` kept for parity; no leading zeros |
| `%z<when>` | Snooze until later today (today's `z:` time grammar) | Bare `%z` is incomplete and opens the time picker |
| `%p` / `%p<N>` | Configured priority level N + rolled date + Schedule Log (today's `$` semantics) | `%p` = `%p1`; `%p0` refuses, teaching `%f0` |

- `%s`/`%p`/`%z` are **byte-identical in behavior** to `s:`/`$`/`z:`; only spelling and
  position change. They stay **[line-owned](#implementation-seam)** (they configure the
  task their own line writes), now at either edge of that line.
- [Retire `s:`/`z:` with teaching errors](#migration-of-the-old-spellings) (the `p:`
  precedent); retire `$` selectively — teaching error only for bare `$` and the
  configured level range, with `$5+` and decimals (`$19.99`) released to prose
  immediately. Re-point the existing `p:<N>` error at `%p<N>`.
- [Completion](#completion-design): every row in the existing `directive` context,
  two-stage via the already-shipped continuation protocol, with bob-computed live
  descriptions (dates, intervals, priority windows, meeting-end snooze times). This
  incidentally fixes a verified gap: **[the Mac has never shown bob's `z:` snooze
  picker](#completion-context-for-snooze)**.

The one expectation to set before implementation (all five reports converge on this):
with default `freshness.next_interval = 1`, **`%f` buys exactly today** — the task
returns tomorrow in NEXT. `%f0` is the long leash (quiet for the Ready interval,
default 7 days, then ROTTEN). Completion copy must show both cadences live; see
[which birth gestures skip the walk](#which-birth-gestures-skip-the-walk-today).

## Requirement adjustments explicitly called out

1. **`%f` is two writes, both load-bearing**: Next `[*]` *and* `[fresh:: today]`.
   Stamp-only or lane-only each fail the stated goal ([which birth gestures skip the
   walk](#which-birth-gestures-skip-the-walk-today)). No Today link, no block ID, no
   `[refresh::]`, no keep streak or Rotten Log at birth
   (`decisions:task-decay-is-one-ladder`).
2. **"Doesn't show up right away" means one calendar day for `%f`** under default
   `next_interval` — not a 7-day hide, and a near-midnight capture returns within
   hours. Surfaced live in completion; confirm this matches intent ([open
   questions](#open-questions-for-bryan)).
3. **`%f0` = Ready + implicit P0** (absence of the priority field, not a value);
   `%p0` refuses and teaches `%f0`. Only `0` is a valid `%f` suffix (see [the fresh
   Ready spelling](#fresh-ready-spelling)).
4. **The three migrated directives are line-owned**, not item-wide like `%c` — this
   preserves today's per-bullet semantics on multi-line items and ~20 planners (see
   [the implementation seam](#implementation-seam)).
5. **"Migrate" = teaching-error retirement**, not silent reinterpretation and not
   permanent aliases; `$` is retired selectively so currency works day one (see
   [migration of the old spellings](#migration-of-the-old-spellings)).
6. **Defaults**: `%s` = `%s1` (as requested), `%p` = `%p1` (parity with bare `$`),
   bare `%z` = incomplete picker (a snooze time has no natural default).
7. **Fresh refuses `%s`/`%p`/`%z` in v1** (not in the request; the reversible-scope
   choice) while **derived Blocked composes** — `%f` never bypasses dependencies or
   blocked projects, and such tasks return as TICKLER (see [what composes with
   fresh](#what-composes-with-fresh)).
8. **One grammar revision (35) for the whole family** — splitting `%f` from the
   migration would teach the `%` card twice and ship two breaks.
9. **Fix in the same change**: the three pre-existing parser/completion bugs ([what
   exists today](#what-exists-today)) and the false `docs/freshness.md` §5 row.

## Which birth gestures skip the walk today

![A new task walks in NEW only when it is Ready and unstamped; fresh-Ready lands in the READY pool, and fresh-Next, schedule, priority, and snooze all skip today's walk by different mechanisms.](fresh_walk_birth.png)

**Caption.** Skip-today is not one mechanism: `%f0` confirms Ready into the pool
(quiet for the Ready interval, then ROTTEN); `%f` parks Next until tomorrow
(`next_interval`); `%s`/`%p` leave the walk because the row is Blocked; `%z` because
the task is planned for later today. The pair of writes in `%f` is load-bearing —
Next-unstamped would walk today as NEXT, and Ready-stamped is `%f0`, not `%f`.
*(Figure authored and render-verified by grk: 544.9 × 538 px, fit 100%, PDF-mirroring
config.)*

## What exists today

Facts below were re-verified in this pass unless marked otherwise; file:line
references are at `0b5ea0fd`.

- **Two dialects answer "how".** `src/native/capture_language/directive.rs` lexes edge
  `%` tokens (`%c`/`%c<N>`, `%n`, `%t`, `%l`; bare `%` incomplete; anything else
  `unknown_directive` — so `%f`/`%s`/`%z`/`%p` are currently *errors, not prose*, and
  no existing draft changes meaning). `src/native/capture_language/markers.rs` extracts
  terminal `s:<digits>` (markers.rs:11), `$`/`$<N>` with bare `$` = level 1
  (markers.rs:22), the retired `p:<N>` teaching error (markers.rs:35,67), and `z:<when>`
  — trailing-region only, per line, at most one of each.
- **Freshness is confirmation.** Ordinary capture never stamps `[fresh::]`; an
  unstamped Ready task is NEW today, and an unstamped Next task is a due NEXT row today
  (`docs/freshness.md` §§1,4). `freshness::placement::stamp_fresh`
  (src/native/freshness/placement.rs:115) owns canonical placement (`fresh` before
  `created`, duplicate/keep/unblocked cleanup) — capture must call it, never
  hand-format.
- **A capture gesture already stamps.** Snooze raises Ready to Next and stamps:
  verified by `tests/cli/capture/snooze.rs:95` (existing task) and by cld's dry-run of
  a new-task `Fix sink z:19` → `- [*] #task Fix sink [fresh:: D] [created::D] ^id`.
  This contradicts `docs/freshness.md:672`, whose §5 table claims `bob capture` never
  stamps "new tasks on any route" — a **pre-existing doc inaccuracy to fix in this
  change**.
- **Next is a sticky lane, not a Today link.** `decisions:task-lanes-are-sticky` (no
  unlink or hooks run lowers a lane) and `decisions:today-is-read-from-the-ledger`
  (Today = Task Links under today's open Pomodoros, computed at read time) make an
  unlinked `[*]` task a perfectly normal state.
- **Status is assembled from parts capture already has.**
  `capture_task_status(default, scheduled)` (src/native/capture/plan.rs:6122) returns
  `"?"` when scheduled, else the caller's default — a lane override threads naturally.
- **Completion machinery mostly exists.** `DirectiveCandidate`
  (src/native/capture_complete/model.rs:995) carries `token`, `name`, `summary`,
  `detail`, `disabled_reason`, `replacement`, `cursor_after` — but `name`/`summary` are
  `&'static str` (cannot carry configured priority labels), and the struct lacks the
  `CandidateContinuation` (model.rs:78) other candidate kinds already use. The snooze
  engine (`capture_complete/snooze.rs`) already suggests meeting ends, relative times,
  and times used today.
- **Mac client facts (both verified this pass):**
  - `CapturePanelModel.swift:24678`: the `completionNeeds` set contains `"directive"`
    but **not** `"snooze"` — bob's `z:` time picker has never been requested, let alone
    rendered, on the Mac.
  - `CaptureModels.swift:11826` decodes a candidate-level `"continuation"` key, and
    `applySelectedCompletionReplacement` (CapturePanelModel.swift:15452–15505)
    generically splices the replacement, moves the caret to `continuation.cursor`, and
    immediately fires a new `capture-complete`. **Two-stage chaining ships in the
    current Mac binary** — bob only has to attach continuations
    (`decisions:mac-capture-is-a-thin-client` holds: zero Swift grammar work).
- **Three pre-existing bugs sit exactly where this feature lands** (all verified):
  1. `directive.rs` `resolve()` (~:489–504): any second `%` marker that is
     incomplete/unknown/invalid is misreported as a hardcoded duplicate
     `"directive (%c)"`. With a bigger family, `Fix sink %f %` while typing becomes a
     normal state; this must be fixed first.
  2. `editor_parse.rs:252`: `SeenMarkers` maps every `SpanKind::Directive` span onto
     one `clip` boolean, so distinct directives would collide.
  3. `record.rs:578` hardcodes `matches!(token, "%c" | "%n" | "%l")` (and item.rs has a
     similar list) instead of asking the directive module.
- **Completion dispatch ordering trap** (verified): the generic directive-completion
  check (capture_language/completion.rs:2268) runs **before** the snooze check (:2277).
  Without explicit handling, `%z15…` would be treated as a directive-name query and
  lose its time suggestions.
- `GRAMMAR_REVISION = 34` (capture_language/mod.rs:82); capture-parse/-complete
  `schema_version` is 1; Mac tints `z:`/`s:`/`$` spans by their semantic span kinds.

## Where the five reports disagreed and the resolutions

### Fresh and the Today link

**Does `%f` link the task into Today? — No.**

`mus` alone claimed "default Next is not a flag — it is the Pomodoro path: mint a block
ID + file a Task Link into today's plan." That conflates the Next *lane* with the
Today *ledger*. `decisions:task-lanes-are-sticky` and
`decisions:today-is-read-from-the-ledger` separate them, snooze already writes `[*]`
with no Pomodoro link, and the whole point of `%f` is the missing row between "inbox
dump" and "planned today": **Next, unlinked, stamped, due tomorrow**. cdx, cld, grk,
and gem all agree. `%f` writes no Task Link and mints no block ID (unless another
marker on the line already requires one). The Today gesture remains the colon link.

### Fresh Ready spelling

**`%f0` or `%F`? — `%f0`.**

`mus` alone proposed `%F` (own completion row; avoids a digit suffix). Rejected 4–1:
the `0` *is* the semantics — P0 is the implicit absence of a priority field, `%f0`
reads "fresh, Ready, P0" right next to `%p1`–`%p4` and the decay ladder
(`decisions:task-decay-is-one-ladder` ends Next → Ready/P0 → P1…); the grammar is
lowercase-only throughout; the Mac `\` alias makes `\f0` shift-free while `\F` is not;
and `%f0` gets its own completion row regardless (typing `%f` lists both). `%f1`–`%f9`
refuse with copy teaching `%f`/`%f0`/`%p<N>`.

### Migration of the old spellings

**Migration: hard retire, silent aliases, or a deprecation window? — Teaching-error
retirement, `$` handled specially.**

The widest split. grk and mus wanted the old spellings kept as permanent silent
aliases; cdx wanted a bounded deprecation window; cld and gem wanted teaching-error
retirement following the `p:` precedent.

Resolution: **teaching-error retirement**, because (a) the request says *migrate*, not
*alias*; (b) the repo has done exactly this twice (`p:` → `$` on 2026-10-16; trailing
`#` → `%n` and URL `%`/`@` → `%l` on 2026-10-31, both `feat(capture)!`); (c) permanent
aliases double the docs, completion, tests, and the teaching surface forever, against
"one sigil per question"; and (d) a teaching error is loss-proof — a stale draft or Mac
template fails loudly instead of silently writing a junk task like `Fix sink s:3`.
Retired spellings are recognized **only in their formerly valid positions** and report
structured codes (`retired_schedule_marker`, `retired_snooze_marker`,
`retired_priority_marker`) with gem's one-click `DiagnosticRewrite` quick-fixes
(`s:3` → `%s3`, `z:1530` → `%z1530`, `$2` → `%p2`), so the Mac can offer the rewrite
inline. [The retirement-routing diagram](#figure-legacy-retirement-routing) traces how
an old marker's former position, and for `$` the configured priority range, routes it to
a teaching error or leaves it as literal prose.

<div id="figure-legacy-retirement-routing">

```mermaid
---
title: "Proposed: how are old markers retired?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 200
---
flowchart TD
  POS{{"`**Formerly valid position?**`"}}
  FORM{{"`**Which old form?**`"}}
  RANGE{{"`**Bare or configured level?**`"}}
  PROSE["`**Literal prose**<br/>Preserve the text`"]
  ERROR["`**Teaching error**<br/>Offer canonical % rewrite`"]
  POS -.->|"No: outside old marker position"| PROSE
  POS -.->|"Yes: trailing marker region"| FORM
  FORM -.->|"s:N or z:when"| ERROR
  FORM -.->|"Dollar token"| RANGE
  RANGE -.->|"Yes: bare $ or configured $N"| ERROR
  RANGE -.->|"Above range or decimal"| PROSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class POS,FORM,RANGE decision
  class PROSE outcome
  class ERROR risk
  class POS,FORM,RANGE,PROSE,ERROR proposed
```

_Proposed retirement protects old marker positions with teaching errors while releasing larger dollar amounts and decimals to prose._

</div>

`$` gets gem's selective treatment: the teaching error covers only bare `$` and the
configured level range (`$1`–`$4` typically); `$5+` and decimals (`$19.99`) become
literal prose on day one, and `\$` unescaping is preserved for the covered range.
Whether the `$` error eventually expires so `Pay Bob $3` becomes plain prose is
Bryan's call ([open questions](#open-questions-for-bryan)). The existing `p:<N>` error
must be re-pointed at `%p<N>` so nobody is taught a two-hop migration.

One deliberate nuance survives from the alias camp: retirement is a *teaching* change,
not a silent reinterpretation — nothing old is ever quietly accepted with new
semantics, and bare `s:` (never valid) does not become valid.

### What composes with fresh

**What composes with `%f`? — Refuse the time markers; let derived state win.**

Positions ranged from cld's maximally compositional "`%f` always stamps; status-deciding
markers keep deciding" (allow `%f %s3`, returning Ready as TICKLER) to gem/grk's strict
refusals. Resolution — a rule that is teachable and only loosens over time (refuse →
allow is non-breaking; allow → refuse is not):

> `%s`, `%p`, and `%z` answer the same question as `%f` — *how does this task leave
> today's walk?* Typing two answers refuses. Markers that answer **other** questions
> (routes, types, clips, templates, relations, prerequisites) compose, and derived
> Blocked always wins over the requested lane.

| Combination | Verdict |
| --- | --- |
| `%f` / `%f0` + `%s`/`%p`/`%z` (or their retired spellings) | **Refuse**, teaching copy names both roles ("`%f` parks Next until tomorrow; `%s3` defers to Wed Dec 2 — drop one") |
| `%f` + new `@route:id` link (with body) | Allow: the link owns Today/Next; `%f` adds the stamp so a later unlink does not dump the row into NEW |
| `%f0` + `@route:id`, `%f0` + `*` onto a committed (`[*]`/`[/]`) target | **Refuse**: Ready contradicts a marker that forces Next |
| `%f` / `%f0` + `&prereq`, or into a blocked project | Allow: derived Blocked overrides the lane (`decisions:task-lanes-are-sticky`), the stamp stays, and recovery returns the task as **TICKLER instead of NEW** (`decisions:unblocked-tasks-resurface-as-ticklers`) — preview shows `Blocked · confirmed today` |
| `%f` + `%c`, `%t`, `#type`, `~`/`*` relations, `<` merge-in | Compose (one eligible created task is stamped) |
| `%f` + `%f0`, or two of one family (`%s1 %s2`, `%s3 s:4`) | Duplicate, never last-wins |
| `%f` on anything that does not create one ordinary non-recurring task — existing-task ops (`@r+id`, solo `@r:id`, `!`), notes, bullets, drawers, records, notebooks, refs/`%l`, `%n`, list headers, new `^prj` (v1), recurring/PRE/POST, transfers, session ops | **Refuse** per-kind, naming what the item writes instead ("adds to an existing task — press Alt+F on it") |
| `%s` + `%p` | Allow (today's rule): explicit date wins, no roll, no Schedule Log |
| `%z` existing conflicts (`%s`, `%p`, Pomodoro names, session ops, `!`) and existing-task snooze support | Preserved verbatim under the new spelling |

The refused `%f %s3` is explicitly a v1 scope cut, not a semantic judgment: cld's
"stamped schedule returns as TICKLER" semantics are coherent and can be allowed later
without breaking anyone; the derived-blocker row already delivers that payoff where it
matters most. cdx's framing decides the boundary: *typed contradictions refuse; derived
blockers win honestly*. `%f` never bypasses dependencies, project blocking, or review
cadences, and no hidden "restore the captured lane" state is ever stored.

### Implementation seam

**Implementation seam: item-wide directive resolver or per-line extractor? — Per-line,
with directive-lexer recognition.**

gem designed everything into `directive.rs`'s item-wide model; cld showed why that
breaks semantics: `s:`/`$`/`z:` are **per line** today (a list bullet
`- Call the bank s:2` schedules that bullet's task; project-note seeds and multi-target
items likewise), and roughly 20 planner files read `scheduled_offset` /
`priority_level` / `snooze` from the per-line extraction. Resolution (cld's seam, which
grk's "line whose task they configure" rule matches):

- `directive.rs` **recognizes** the four letters at line edges — so masking, `\%`
  escaping, protected ranges, unknown-directive handling, and the `%` menu stay one
  system — but keeps them out of item-wide resolution.
- `extract_terminal_markers` accepts the canonical spellings into the **same**
  `TerminalMarkers` fields (plus a new `fresh: Option<FreshLane>`), extended to the
  line's leading edge. Every downstream planner keeps working unchanged.
- The user-facing rule: *item directives* (`%c %n %t %l`) shape the whole item; *task
  directives* (`%f %s %z %p`) configure the task their own line writes, at either edge
  of that line. For one-line captures — most captures — the scopes are identical.
- Retired spellings stay terminal-only, so a leading `s:3` remains prose exactly as
  today, while leading `%s3 Buy milk @home` becomes the new, beautiful form.

Prerequisite fixes ([bugs 1–3 under what exists today](#what-exists-today)) land first;
they are latent today and live once two `%` tokens per item become normal.

### Wire spans

**Wire spans: `directive` kind or semantic kinds? — Semantic kinds.**

gem kept `kind: "directive"` with a `span.directive` discriminator (Swift switches on
it); cld kept the existing *semantic* kinds. Resolution: **semantic kinds** — `%s3` is
a `schedule` span, `%p2` `priority`, `%z1530` `snooze`, and `%f`/`%f0` a new `fresh`
kind (older Mac draws it neutral). This gives the current Mac correct green/orange
tinting on day one with no decode change, keeps `reportsClipDirective` and
`SeenMarkers` honest (task directives never enter `SpanKind::Directive`), and is
semantically true: the markers kept their meaning and changed their spelling. Result
JSON gains additive `fresh: "YYYY-MM-DD"` and `fresh_lane: "next" | "ready"`;
`schema_version` stays 1; human output reads e.g. `ok captured · Next · fresh`.

### Completion context for snooze

**Completion context for `%z`: `snooze` context or `directive` rows? — `directive`
rows.**

cdx proposed exposing the existing `context: snooze` with value-only replacement; cld
and gem proposed serving snooze times as `directive` rows with full-token replacements
(`%z1530`). The verified Mac facts decide it: `"snooze"` is absent from
`completionNeeds`, so the snooze context has *never* rendered on the Mac, while
`"directive"` rows render today. Reuse `snooze::candidates` (meeting ends, relative
offsets, times used today, `parse_snooze_when` live validation) mapped into
`DirectiveCandidate`s — the Mac finally gets the snooze picker as a side effect, with
zero Swift work. cdx's three polish traps still bind: the dispatch at completion.rs:2268
must route `%z<partial>` to time candidates rather than a directive-name query; `%z`
insertion takes no trailing space (shell `nospace` included); and replacements own the
whole token span with UTF-8-safe cursor handling.

## Completion design

(The "beautiful" part.)

All rows stay in the `directive` context. `DirectiveCandidate.name`/`summary` become
owned `String`s (config-driven priority labels); additive optional fields:
`continuation` (reusing `CandidateContinuation`), `group` (section headers), and a
semantic kind for badge tinting. All additive — an un-updated Mac renders everything
acceptably today, and chains stages via the already-shipped continuation path.

**Stage 1 — bare `%`** (task-creating item; `%l` appears only on URLs; existing rows
first so the card does not reshuffle under muscle memory):

```text
CAPTURE AS
%c  Clip            Paste clipboard content
%n  Pomodoro note   Add a note to a Pomodoro        → 12:00–12:30 RUNNING
%t  Template        Expand this draft once per row
TASK
%f  Fresh           Reviewed now · Next — back in the walk tomorrow
%s  Schedule        Defer N days — %s is tomorrow, Mon Nov 30
%z  Snooze          Later today — pick a time
%p  Priority        P1 · high — rolls a date 2–7 days out
```

Accepting `%f`/`%s`/`%p` inserts the already-valid default token with a continuation
cursor after the letter, opening Stage 2; `%z` inserts with no trailing space and the
incomplete parse opens the time picker. Disabled rows stay visible with exactly the
refusal copy execution would print (completion never offers what execution refuses),
and drop out of shell completion. [The Mac completion-exchange
diagram](#figure-mac-completion-exchange) follows the proposed round trip: the Mac's
existing continuation path inserts a valid default and re-asks bob, which answers
incomplete `%z` with full-token time rows.

<div id="figure-mac-completion-exchange">

```mermaid
---
title: "Proposed Mac completion"
config:
  sequence:
    actorMargin: 40
    width: 165
    messageMargin: 18
    mirrorActors: false
    wrap: true
---
sequenceDiagram
  autonumber
  participant MAC as Mac capture panel
  participant BOB as Bob CLI
  MAC->>BOB: capture-complete for bare %
  BOB-->>MAC: directive rows, with continuation support
  Note over MAC: On accepting a task directive
  alt %f, %s or %p
    MAC->>MAC: Insert valid default and<br/>move continuation cursor
  else %z
    MAC->>MAC: Insert incomplete %z with<br/>no trailing space
  end
  MAC->>BOB: capture-complete at the token cursor
  Note over BOB: Route %z partials to time candidates
  BOB-->>MAC: directive rows:<br/>full-token replacements + live details
```

_Proposed task completion keeps the existing Mac protocol; bob supplies directive rows and live details for valid defaults and incomplete snooze tokens._

</div>

**Stage 2 rows, every description computed live by bob** (dates assume Sun Nov 29):

- `%f` → `%f  Fresh · Next — skip today's walk; back in NEXT tomorrow, Mon Nov 30` and
  `%f0  Fresh · Ready (P0) — quiet for 7 days; ROTTEN Sun Dec 6`. Details read the
  routed note's `task_refresh`, `freshness.next_interval` ("Next isn't walked" when
  `false`), and optionally the Next lane count against its soft cap.
- `%s` → weekday-labelled presets (`%s` Tomorrow · Mon Nov 30, `%s2` … `%s7`, `%s14`,
  `%s30`), plus a synthesized top row echoing any typed `%s10` with its exact weekday
  and date; `%s0` appears only when typed, honestly described as today-Blocked. When
  `%p` is on the line: "sets the date; `%p2` still writes P2, no roll".
- `%p` → one row per **configured** level with its label and window (`%p1  P1 · high ·
  rolls 2–7 days (Dec 1 – Dec 6) · 🎲 Schedule Log`). Missing/invalid priority config
  shows one disabled explanatory row. cdx's honesty rule binds: show the window, never
  promise a dry-run roll's exact random date.
- `%z` → `snooze::candidates` mapped to full tokens (`%z1300  13:00 · after Yogi
  interview`, `%z1233  +30m`, …), grouped (meetings / relative / used today), with
  live validation of typed values (`%z3p` → "Today at 15:00 · wakes in 42m"; a past
  time gets a disabled teaching row pointing at `%s`).

Keyboard contract preserved: bare `%` and bare `%z` keep `initial_selection: none`
(Return submits what was typed and earns an honest diagnostic; nothing silently picks a
time), Tab accepts, Escape dismisses. Shell completion gains all four pickers via the
existing `directives` group plus `nospace` on continuation rows — and `%p2` finally
tab-completes without quoting `$`.

## Implementation plan

### Planner

Resolve canonical tokens (and, during parse of retired spellings, nothing — they
error) into the existing `scheduled_offset`/`priority_level`/`snooze` fields, plus new
`fresh` intent. Choose the base status before `capture_task_status` (`"*"` for `%f`,
`" "` for `%f0`; a derived schedule/prereq still yields `"?"`), then apply
`stamp_fresh(&line, today)` as the **last** line transformation — producing exactly
the line shape new-task snooze writes today. One resolved local date per run (template
expansion rows share it); eligibility re-checked after template expansion; a failed
batch item leaves everything unchanged; dry-run and execution previews show
`Next · fresh` / `Ready (P0) · fresh` / `Blocked · confirmed today`.

### Contracts

Grammar 35; JSON `schema_version` 1 with additive `fresh`/`fresh_lane` and the new
`fresh` span kind; `feat(capture)!` commit; no Cargo.toml/CHANGELOG edits. Mac's
general grammar gate does not prove directive support — an older bob answers `%f` with
its ordinary unknown-directive error, which is acceptable.

### Docs and memory

`docs/capture.md` (grammar glance, scheduling/priority, snooze, directives table,
retired forms), `docs/reference/capture-syntax.md`, `docs/snooze.md` + guide,
`docs/projects.md`, `vault-format.md`, `configuration.md`, `compatibility.md`, clap help
(read `cli_rules.md` and `docs.md` reference memory first), and the token-coverage
search-smoke entries. `docs/freshness.md` §1/§5 gain the explicit exception —
*creation stamps only on the human `%f`/`%f0` gesture (and the pre-existing new-task
snooze); automation still never stamps* — fixing the already-false §5 row. Glossary
strands `task-freshness`, `schedule-log`, `snoozed-task` (via `/sase_memory_write`).
Two decision records: **"Capture task properties are line-owned `%` directives"**
(partly superseding the directive list in `capture-sigils-say-where-what-how`) and
**"`%f` confirms a task at birth"** (linking `ready-is-freshness-gated`, whose spirit
survives: default capture stays unstamped, and this is a human gesture, not
automation).

### Mac and plugins follow-through

(Optional polish, additive.) Fresh span tint, `TASK` group header, protocol/keyboard
docs, removal of dead `z:` notes; update the shared snooze refusal copy ("Schedule
(`s:`)" → "`%s`") in bob-cli and
`bob-plugins/plugins/bob-navigation-hotkeys/src/743-snooze-card-model.js` (deploy via
`bob plugins sync`). Every bob-mac-capture push watches the exact-SHA macOS run.

### Tests that earn their keep

(Merged from all five.) Lexer forms incl. `%f1`, `%s01`, `%s:3`/colon-typo rewrites,
`\%f` escapes, uppercase stays unknown; edge vs terminal (`%s Buy milk @home`
schedules; leading `s:1` stays prose; `Pay Bob $50` stays money); byte-parity of
`%s2`/`%p2`/`%z1530` against fixed-clock/seed `s:2`/`$2`/`z:1530` pre-change
postimages incl. Schedule Log and snooze rows; every conflict-matrix row in both token
orders; `%f` line shape + evaluator proof (no NEW/NEXT today, NEXT tomorrow, `%f0`
ROTTEN at interval); derived-blocker rows (prereq + blocked project → Blocked, stamped,
TICKLER return); transaction atomicity and dry-run purity; completion row order, both
`%f` rows on the `%f` query, config-driven `%p` labels, `%z` context handoff, disabled
reasons, shell `nospace`; capture-parse additive fields with schema 1 and grammar 35;
Mac decode of additive fields; Unicode cursor spans; near-midnight and DST snooze
values.

### Phasing

One release day for 1–3 so the break ships once:

- ① pre-req bug fixes + lexer/extractor/retirements
- ② `%f` planner + freshness contract + decision records
- ③ completion
- ④ docs/glossary sweep
- ⑤ optional Mac/plugins polish

## Open questions for Bryan

1. **Cadence confirmation**: `%f` back tomorrow in NEXT, `%f0` quiet for the Ready
   interval then ROTTEN — is that the intended "not right away"?
2. **`$` endgame**: keep the `$1`–`$4` teaching error permanently (like `p:`), or lift
   it after the muscle-memory window so `Pay Bob $3` becomes plain prose?
3. **`upkeep_today`**: a `%f0` capture counts as a stamp made today on a non-WIP/Next
   task and would tick the `✓ N today` meter — acceptable, or exclude
   `created == fresh == today`?
4. **`%f` row extras**: show the live Next lane count (`Next 9/15`) in its completion
   row? (Worth noting: `%f` is also a way around the per-note Ready cap, since Next is
   outside the Ready lane — `decisions:note-ready-cap-counts-the-lane`.)
5. **Deferred scope**: `%f` on list headers (apply to every bullet) and on new `^prj`
   project creation are excluded from v1; revisit on demand.

## Risks

- **Fresh-washing**: reflexive `%f` erodes NEW's safety net for hasty captures. Kept
  opt-in per item (no config default, no draft-wide form); the one-day leash bounds the
  damage.
- **Churn**: third priority spelling in six weeks; ~110 old-marker mentions across
  ~20 doc pages, large test suites, and possibly saved Mac templates — budgeted by the
  teaching errors, quick-fix rewrites, and a single-revision docs sweep.
- **Completion-copy drift**: live detail strings promise evaluator behavior; the
  shared refusal/description copy must come from one place so execution, parse, and
  completion can never disagree.

## Sources and provenance

Lead-researcher synthesis, 2026-11-29. Merges five independent swarm reports — `cdx`,
`cld`, `grk`, `mus`, `gem` (siblings in this directory) — plus my own verification
pass over bob-cli at `0b5ea0fd` (capture grammar revision 34) and bob-mac-capture at
`origin/master`. Where the reports disagreed, [the disagreements
section](#where-the-five-reports-disagreed-and-the-resolutions) names the conflict, the
evidence, and the resolution. Governing decisions were read through the audited roster
(`decisions:decision-rules-are-read-at-planning-time`).

- **cdx**: conflict-matrix discipline, derived-vs-typed blocker rule, completion polish
  traps (value ownership, nospace, UTF-8), resolver-bug discovery, honesty rules for
  priority rolls.
- **cld**: probe-verified line shapes, line-owned seam, "Alt+N/Alt+F at birth" framing,
  live-description completion design, §5 doc inaccuracy, decision/memory checklist,
  open questions 2–4.
- **grk**: evaluator math making both `%f` writes load-bearing, figure carried as [the
  birth-gestures section](#which-birth-gestures-skip-the-walk-today), edge-vs-terminal
  placement rules, ADJ-table rigor.
- **mus**: `stamp_fresh` reuse and placement-conformance vectors, per-kind refusal copy
  standard (dissents on `%F` and Today-linking recorded in [the disagreements
  section](#where-the-five-reports-disagreed-and-the-resolutions)).
- **gem**: Mac continuation discovery, two-stage completion architecture, selective `$`
  retirement, colon-typo quick-fixes, the two companion pre-existing bugs, cross-repo
  blueprint.
- **Lead pass**: independent verification of every fact in [what exists
  today](#what-exists-today),
  both Mac claims, the decisions roster, and the resolutions in [the disagreements
  section](#where-the-five-reports-disagreed-and-the-resolutions).
