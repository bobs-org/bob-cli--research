# Capture `%f` (fresh) directive + `%s` / `%z` / `%p` migration

Research report (`__mus`) for the lead. Question: how should bob-cli implement
a new `%f` capture directive (fresh task that skips the GTD review walk), with
`%f0`/`%F` selecting Ready over Next, while migrating `s:<N>` / `z:<Z>` /
`$<N>` to `%s<N>` / `%z<Z>` / `%p<N>` — with first-class completion and
descriptions throughout?

Governing records consulted (roster read 2026-11-29):
`decisions:capture-sigils-say-where-what-how`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:task-lanes-are-sticky`, `decisions:recurring-occurrences-walk-when-due`,
`decisions:review-walk-is-tiered`, `decisions:ready-is-freshness-gated`,
`decisions:today-is-read-from-the-ledger`,
`decisions:bob-cli-releases-ride-a-daily-train`;
glossary `Task Freshness` (+ `Walker Footer`).

## TL;DR recommendation

Yes, build it — but with three adjustments to the brief (all justified below):

1. **`%F`, not `%f0`, for the Ready variant.** The `%c<N>` suffix convention
   rejects leading zeros (`invalid_clip_count_error`), so `%f0` reads as an
   invalid count under the one numeric-suffix rule the lexer has. More
   importantly, completion rows are per-token: `%F` gets its own menu row with
   its own name/summary/detail, while `%f0` would be an undiscoverable blind
   suffix. Teach `%f0` → `%F` with an Invalid (not Unknown) diagnostic,
   mirroring the retired-`p:` precedent.
2. **Additive migration, not a migration.** Keep `s:` / `z:` / `$` lexing
   forever (or until a later deprecation decision). Ship `%s` / `%z` / `%p`
   as canonical aliases, prefer them in completion and docs, but do not refuse
   the old spellings. `$` is one keystroke; the Mac client, muscle memory, and
   a large test/docs corpus all speak the old forms. A hard cut buys nothing
   and breaks the thin client contract.
3. **`%f` stamps `[fresh:: today]` at creation — document it as the single
   sanctioned exception to "creation never stamps."** Everything else follows
   from existing machinery; this is the only rule that bends, so it needs a
   decision-grade paper trail and an explicit callout in `docs/freshness.md`.

Phasing: one grammar+completion change (`classify_token`, `Directives`,
`candidates()`), plan support for `%f`/`%F`, then docs. Land `%f`/`%F` first
(the real feature); `%s`/`%z`/`%p` are pure syntax aliases that ride the same
lexer path.

## 2. Current state (verified in tree)

**`%` lexer** (`src/native/capture_language/directive.rs`): recognizes
`%c`/`%c<N>`, `%n`, `%t`, `%l`; anything else at an edge is `Unknown`, a bare
`%` is `Incomplete`. `classify_token` is the single extension point;
`is_directive_token` already covers `\%` escapes and `masked_source` blanks
all occurrence kinds generically — so `%f`/`%F`/`%s`/`%z`/`%p` need lexer
support only in `classify_token` (+ new `DirectiveKind` variants and fields
on `Directives`), not new masking logic. Note `%s`/`%z`/`%p` take trailing
values like `%c<N>` does, while `%F` is a bare letter like `%n`/`%t`/`%l`.

**Edge placement composes with terminal markers** — the key migration
finding. `is_trailing_transparent` (`dependencies.rs:527-535`) treats `@route`
tokens, `s:`, `$`/`\$`, `z:`, *and every `%…` token* as transparent in edge
runs, and `scan_line_inner`/`edge_run_is_transparent` admit those spans. So
`buy milk @groceries %s1` and `%s1 buy milk @groceries` lex exactly where
`buy milk @groceries s:1` does today. No placement regression is expected, but
the plan must add an edge-matrix test proving both sides of `@route` (see §6).

**Terminal markers** (`markers.rs`): `parse_schedule_token` (`s:<digits>`,
lowercase-only — `S:1` stays literal per `tests/grammar.rs`), `parse_priority
_token` (`$` or `$<N>`, bare `$` = level 1; `$0` parses but has no configured
level, so `resolve_priority` refuses it), `parse_retired_priority_token`
(`p:<N>`, still lexed but answered with a teaching error — the precedent for
how to handle `%f0`). `extract_terminal_markers` takes at most one of each,
in either order, on either side of a trailing route.

**Snooze** (`snooze.rs` + `docs/capture.md:130`): lowercase `z:` only; value
forms `z:1530`, `z:19`, `z:+1h`; bare `z:` is incomplete. A new-task snooze
mints a block ID, creates a **Next** task, and files its Task Link in today's
`## Snoozed`. Existing-task snooze links nothing and takes no children/clip;
lists refuse `z:`. Hard conflicts: `s:`, `$`, `=<X>`, `=x`, `!`,
`#<pomodoro>` — each with its own teaching diagnostic.

**Next vs Ready mechanics** (`capture/plan.rs`): a plain task
(`CaptureKind::Task`) formats via `format_task_line` with status `" "` unless
scheduled (then `"?"` Blocked — `capture_task_status`). A colon task
(`CaptureKind::Pomodoro`, `@route:block-id`) formats with `"*"` (`[*]`) *and*
files a Task Link into the type-placed Pomodoro. So "default Next" is not a
flag — it is the Pomodoro path: **mint a block ID + link**. This is the same
machinery the snooze path already uses (`needs_new_task_id` minting), which
is why `%f` composes naturally with `z:` and why `%f` + explicit `:id` is
trivially coherent (keep the typed ID, add the stamp, skip the mint).

**Freshness** (`docs/freshness.md` §1, glossary `Task Freshness`): every new
capture arrives *without* `fresh` and is due as NEW; only due tasks walk, and
a task stamped today drops out. Freshness never changes lane, Today, schedule,
or priority. Creation stamping is currently forbidden ("creation and
automation never do"). Canonical placement is handled by `stamp_fresh`
(`freshness/placement_tests.rs`: `Buy milk [fresh:: 2026-10-08]
[created::2026-09-29]` — fresh *before* created) — the plan should reuse it,
not hand-format. Tiers (`decisions:recurring-occurrences-walk-when-due`):
PRE → NEW → PROJECTS → PENDING → NEXT → RECURRING → TICKLER → ROTTEN → POST;
Pending/Next lanes re-walk daily by default
(`decisions:review-walk-is-tiered`). Sticky lanes
(`decisions:task-lanes-are-sticky`): linking raises Ready→Next; only Alt+N
returns a task to Ready.

**Completion** (`capture_complete/directives.rs` + `model.rs`): `candidates()`
emits `DirectiveCandidate { token, name, summary, detail, disabled_reason,
replacement, cursor_after }` rows for `%c`/`%n`/`%t` (+`%l` for refs), filtered
by first-letter query; the shell groups them under `"directives"`. Tests pin
the ordered menu (`tests/directives.rs`: `["%c", "%n", "%t"]`) and the shell
rows (`["%c", "%t"]`) — both need updating. `GRAMMAR_REVISION = 34`
(`capture_language/mod.rs:82`); directive-adjacent completion asserts it, so
bump to 35. Value completion already exists for snooze (`SnoozeCandidate`:
four-digit replacement + label) — `%z` must reuse it, not reinvent it.

**Thin client + train** (`decisions:mac-capture-is-a-thin-client`,
`decisions:bob-cli-releases-ride-a-daily-train`): Bob Mac Capture runs bob's
grammar/completion/preview, so new rows flow through `bob capture-complete`
JSON with no Mac-side grammar work — but the new rows' `name`/`summary`/
`detail` strings render verbatim in the Mac panel, so copy must be
Mac-legible, and every push gates on the macOS run
(`scripts/dev/macos-ci-check`). No `Cargo.toml`/`CHANGELOG.md` edits; CLI/JSON
breaks get `!`.

## 3. Critique — is this a good idea?

**Yes, with the adjustments in §1.** The strongest argument for it is already
a recorded decision: `decisions:capture-sigils-say-where-what-how` says `@`
says where, `#` names a place/type, **`%` says how**. Today `s:`/`z:`/`$`
are three more "how" markers living outside `%`, invisible to the directive
completion menu — the one surface that teaches. Unifying them under `%` is not
churn; it completes that decision. Discoverability is the real payoff: nobody
can discover `s:` from the `%` menu, but everyone will discover `%s`.

Points of caution, one by one:

- **Default-Next is a bigger claim than "skip review."** `%f` ⇒ Next means
  minting an ID *and filing a Task Link into today's plan* (Today is read
  from the ledger — `decisions:today-is-read-from-the-ledger`). A fresh Next
  task does not just skip the NEW tier; it shows up for execution today. That
  is presumably exactly what Bryan wants ("already triaged, do it"), but the
  `%f` detail copy must say "links into today's plan" explicitly, or the first
  `%f` capture will surprise him. The quieter option — Ready + fresh (pool,
  no review, no plan intrusion) — is what `%F` is for; keep both, label the
  difference in the menu, and the design is honest.
- **NEW-tier bypass is the point, but it is also a triage hole.** A `%f`
  task never gets a second pair of eyes from the morning review. That is the
  requested behavior; mitigate with copy ("skips the NEW review"), not with
  friction.
- **Sticky-lane interaction is safe.** Linking raises Ready→Next and only
  Alt+N returns (`decisions:task-lanes-are-sticky`); creating Next directly
  at capture adds no new transition, it just starts one rung higher. No
  reconcile/hook changes needed.
- **Do not fight `$`'s ergonomics.** `$` is one keystroke for the most-used
  marker. `%p` costs two. If `%p` is positioned as a *replacement*, daily
  capture gets slower and the change feels like a tax. Positioned as the
  *discoverable canonical alias* (menu row, docs, guides) with `$` kept
  valid, it costs nobody anything. Same for `s:`/`z:`.
- **`%f` on non-task kinds must refuse loudly**, mirroring
  `snooze_unsupported_kind_error` / `snooze_multi_target_error`: bullets,
  refs (`%l` items), records, notebooks, lists, project-note moves, and
  marker-only existing-task links (`@route+id`, `@route:id`). A `%f` there is
  always a mistake, and silent acceptance would stamp-or-link something the
  user did not mean.

## 4. Detailed design

### 4.1 Lexer (`directive.rs`, `markers.rs`)

- `classify_token` gains: `%f` (Complete, fresh-next), `%F` (Complete,
  fresh-ready), `%s` + `%s<N>` (mirror `classify_clip` numeric handling, but
  bare `%s` is Complete-with-default-1 rather than Incomplete — the `$`-bare
  precedent, not the `%c` precedent), `%z` + `%z<value>` (value grammar owned
  by `snooze.rs`: reuse `snooze_value` validation; bare `%z` ⇒ Incomplete
  with `incomplete_snooze_error`), `%p` + `%p<N>` (bare `%p` = level 1).
- `%f0`, `%s0`, `%p0`: `%f0` ⇒ Invalid teaching `%F` (new; no legacy to
  honor). `%s0`/`%p0` must behave *identically* to `s:0`/`$0` (aliases, not
  new semantics — `s:0` schedules today, `$0` fails `resolve_priority`).
  `%c`-style leading-zero rejection (`%s01`) should apply to `%s<N>`/`%p<N>`
  for consistency.
- Keep lexing `s:`/`$`/`z:` untouched. `extract_terminal_markers` additionally
  accepts the `%` aliases into the same `TerminalMarkers` struct (one schedule
  source wins; `%s1` + `s:2` on one item ⇒ duplicate-marker diagnostic, same
  as `s:1` + `s:2` today). Case: `%S`/`%Z`/`%P` stay Unknown (lowercase-only
  ethos preserved); `%F` is the sole sanctioned uppercase.
- Escapes `\%f`/`\%s`/`\%z`/`\%p`/`\%F` keep literal text via the existing
  `Escaped` path — no work needed, but test each once.

### 4.2 Conflict matrix (new rows; existing `s:`/`$`/`z:` rows unchanged)

| Combination | Verdict |
|---|---|
| `%f` + new plain task | Next + mint ID + link (type-placed) + `stamp_fresh` |
| `%F` + new plain task | Ready (`[ ]`), no link, + `stamp_fresh` |
| `%f` + explicit `:id` | Allow: keep typed ID/link, add stamp, skip mint |
| `%F` + `:id` | **Refuse** (Ready vs Next contradiction; teach `%f`) |
| `%f`/`%F` + `s:`/`%s` | **Refuse** (Next-now vs Blocked-future; mirror `snooze_schedule`) |
| `%f`/`%F` + `$`/`%p` | **Refuse** (priority roll can schedule; mirror `snooze_priority`) |
| `%f` + `z:`/`%z` | Allow: fresh snoozed Next via the existing snooze path + stamp |
| `%F` + `z:`/`%z` | **Refuse** (snooze *is* Next+link) |
| `%f`/`%F` + `=X`/`=x`/`!`/`#pom`/`%c`-note/`%n`/`%t` | **Refuse** (same grounds as the snooze equivalents) |
| `%f`/`%F` on bullets/refs/records/lists/existing links | **Refuse** per-kind (mirror `snooze_unsupported_kind_error`) |
| `%s`/`%z`/`%p` anywhere `s:`/`z:`/`$` is legal | Allow with identical semantics (they *are* the same markers) |

### 4.3 Plan (`capture/plan.rs`)

- Resolve `%s`/`%p`/`%z` into the existing `scheduled_offset` /
  `priority_level` / `snooze` fields pre-plan, so all downstream logic
  (priority roll, `capture_task_status`, schedule log, snooze link filing) is
  shared, not forked. One `scheduled` source: explicit `%s` beats rolled
  `%p`, exactly as explicit `s:` beats rolled `$` today.
- `%f`: after the capture line is built, apply `freshness::stamp_fresh(line,
  today)` (reuse — canonical field order, `fresh`-before-`created`, comes
  free). `%f`+Next goes through the Pomodoro mint+link path (same as a
  `:id` item without a typed ID); `%F` stays on the plain-`Task` path with no
  link. No `keeps::`/`unblocked::` on new lines; `fresh_misplaced` lint must
  accept capture-emitted order (add a vector).
- Preview/JSON: `scheduled`, `priority`, `placement`, `block_link` already
  exist on the result; add a `fresh: <date|null>` field (a `!`-marked JSON
  addition per the train decision).

### 4.4 Completion (the "beautiful" part)

New `DirectiveCandidate` rows in `candidates()`, each with distinct
name/summary/detail and per-kind `disabled_reason` (e.g. `%f` disabled on
refs, bullets, lists, existing-link items with the same text the plan refusal
uses — completion must never offer what execution refuses):

- `%f` — **Fresh Next** — "Skip the NEW review; link into today's plan" —
  detail: "Creates a `[*]` Next task stamped `[fresh:: today]`, with its Task
  Link filed like `:id`. Skips the morning NEW tier; use `%F` to rest in
  Ready instead."
- `%F` — **Fresh Ready** — "Skip the NEW review; rest in the Ready pool" —
  detail: "Creates a `[ ]` Ready task stamped `[fresh:: today]`. No Task
  Link; walks only when its interval expires."
- `%s` — **Schedule** — "Defer N days (`%s` = tomorrow)" — detail mirrors
  the `s:<N>` teaching copy; value typed after the token like `%c3`.
- `%z` — **Snooze** — "Revisit today at `1530`, `19`, or `+1h`" — reuses the
  `SnoozeCandidate` value completions after the token.
- `%p` — **Priority** — "Set P-level (`%p` = P1; may roll a schedule)" —
  detail names the P1–P4 window consequence honestly.

Menu order: keep `%c`, `%n`, `%t` first (existing tests pin this), then `%f`,
`%F`, `%p`, `%s`, `%z` — creation-affecting before deferral, alphabetical
within. Query filtering is first-letter (`token[1..]`), so `%f`/`%F` share a
query row pair — both must show (case-insensitive match already lowercases
the query; verify the `%F` row is not filtered out).

## 5. Docs, help, and Mac surface

- `docs/capture.md`: grammar table (new `%` rows), Directives section,
  scheduling/priority sections gain "prefer `%s`/`%p`/`%z`; `s:`/`$`/`z:`
  remain valid" notes. `docs/freshness.md` §1: record the creation-stamp
  exception ("only via explicit `%f`/`%F`; automation still never stamps").
- `bob capture --help`: directive list gains five rows (planner must read
  `sase/memory/cli_rules.md` before touching help text — I could not load
  that reference memory from this shell, so this is flagged, not skipped).
- Mac panel: no grammar work (thin client), but proofread each new
  name/summary/detail at panel width; gate with `scripts/dev/macos-ci-check`
  and the exact-SHA macOS run per repo instructions.

## 6. Test matrix (minimum)

- Lexer: each new token at leading/trailing edges; both sides of `@route`;
  `%f0` Invalid-with-teaching; `%s01` leading-zero Invalid; `\%f` etc.
  escaped; `%S`/`%Z`/`%P` Unknown; `%s`+`s:` duplicate diagnostic.
- Masking: `%f`/`%F`/`%s2`/`%z19`/`%p1` blanked from body text like `%c`.
- Completion: menu order with five new rows; query `%f` shows both `%f`/`%F`;
  disabled reasons on ref/bullet/list/existing-link items; shell
  `"directives"` group gains rows (update the two pinning tests);
  `GRAMMAR_REVISION` 34 → 35.
- Plan: `%f` line shape (`- [*] #task … [fresh:: today] … ^minted` + link in
  type-placed Pomodoro); `%F` line shape (no link); `%s` ≡ `s:1` byte-for-byte
  incl. schedule log; `%p2` ≡ `$2` incl. roll; `%z1530` ≡ `z:1530`;
  every Refuse row in §4.2 produces its teaching error; `%f`+`:id` keeps the
  typed ID.
- Freshness: capture-stamped line accepted by `fresh_misplaced`/placement
  conformance (new vectors); stamped-today task absent from the NEW tier.

## 7. Gaps in this report (not verified)

- `sase/memory/cli_rules.md` and `sase/memory/docs.md` bodies (reference
  memories would not load via `sase memory read` from this shell); the
  implementing plan must read both before editing help/docs.
- Mac-panel rendering of the proposed copy (needs the macOS gate run).
- Full `SnoozeCandidate` wiring for `%z` values (assumed reusable from
  `capture_complete/tests/snooze.rs`, not traced end to end).
- No code was executed; line citations are from reads on 2026-11-29 and
  should be re-pinned at implementation time.

## 1. What the request asks (restated)

- `%f` valid only when capturing a **new task**: stamp it `fresh` (today) so
  it does not walk in the GTD review (`]s`) right away.
- Default `%f` ⇒ **Next** (`[*]`) task; `%f0` ⇒ **Ready** (`[ ]`, "P0") task.
- Migrate `s:<N>` ⇒ `%s<N>` (bare `%s` defaults to 1), `z:<Z>` ⇒ `%z<Z>`,
  `$<N>` ⇒ `%p<N>`.
- Excellent completion + descriptions for every new directive.
- Design freedom explicitly granted ("lead the design… intuitive, reliable,
  beautiful").
