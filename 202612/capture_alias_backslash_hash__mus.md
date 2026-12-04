# Capture item-start aliases: should `\` type `#` and `.` stay `@`? (`__mus`)

Researcher: mus (independent swarm member; did not consult peer `__cdx` / `__cld` / `__grk` / `__gem` reports).
Date: 2026-12-04. Question: critique Bryan's proposal to swap the current
item-start mapping (`\` → `@`, `.` → `#`) back to (`. `→ `@`, `\` → `#`),
and, if approved with adjustments, recommend the implementation.
Epic context: `bob-cli-ud` ("Type @ from an item-start backslash").

## TL;DR verdict

- The three factual premises in the request are all **correct**.
- The proposed end state (`. `→ `@` at item start, `\` → `#` at item start) is
  **coherent, historically grounded, and ergonomically defensible** — it is exactly the
  2026-11-29 mapping, and it fixes the one real inconsistency in the current design
  (`. `means `@` after text but `#` at item start).
- But the request as written is **not ready to implement**: it under-specifies the tip,
  Mac, docs, and bench consequences, and its bead instruction ("close `bob-cli-ud` as
  superseded by this work") **violates bead lifecycle** and would orphan in-flight Mac
  work. Approve only with the adjustments in §5, as a **successor epic**, not a
  supersede-close of `bob-cli-ud`.

## 1. What the request claims, and what is actually true

### Claim A: "recently `\` and `.` expand to `@` and `#` at the start of a capture"

**True.** That is exactly HEAD (`76cb3515`, `feat(capture): type @ from an
item-start backslash`, landed 2026-12-04 as `bob-cli-ud.1`):

- `src/native/capture_language/rewrite.rs::expand_item_start_route_alias` rewrites a lone
  `\` at an empty item start to `@` wherever the swapped `@` opens `Route`
  (`AliasId::RouteItemStart`, `key: "\\"`).
- `src/native/capture_language/rewrite.rs::expand_item_start_hash_alias(raw, start, cursor, ".")`
  rewrites a lone `.` at an empty item start to `#` wherever the swapped `#` opens
  `task_type` (`AliasId::HashItemStart`, `key: "."`).
- Dispatch in `expand_sigil_alias`: the `\` arm tries
  `expand_item_start_route_alias(..).or_else(expand_directive_alias(..))`; the `.` arm
  tries `expand_item_start_hash_alias(.., ".")` before `expand_dot_route_alias`.
- CLI proof: `tests/cli/capture/rewrite.rs` asserts
  `{"id": "route_item_start", "key": "\\", "sigil": "@"}` for `-c 1 -- '\'` and
  `{"id": "hash_item_start", "key": ".", "sigil": "#"}` for `-c 1 -- '.'`; unit vectors
  `rewrite_draft_expands_item_start_backslash_route_alias` and
  `rewrite_draft_expands_item_start_dot_hash_alias` pin both rows, plus
  `rewrite_draft_never_uses_backslash_as_the_item_start_hash_alias` ("Typing `\` never
  becomes `#`").
- Docs pin it: `docs/capture.md` Sigil-alias section ("At an empty item start, `\`
  becomes `@` … At an empty item start, `.` becomes `#` … Typing `\` never becomes `#`"),
  grammar-43 history note ("An empty task-item start's `.` types `#` … In the editor, an
  empty item start's `\` types `@`"), `docs/reference/cli/capture-rewrite.md` help, and
  `sase/memory/glossary/capture-alias.md` (both bullets).

### Claim B: "`.` is already used for `@`, so keep using it at the start too"

**True as a fact, valid as a consistency argument, but incomplete.**

- `.` → `@` after body text is live and long-standing:
  `expand_dot_route_alias` (`Buy milk .` → `Buy milk @`), stamped
  `AliasId::RouteAfterText`, and the tip table
  `src/native/capture_language/alias_tip.rs::CANDIDATES` lists `('@', &[".", "\\"])`.
- So the current design splits `.` by position: **`.` = `#` at item start, `@` after
  text**. The proposal unifies `.` to `@` in both bare-draft positions — the two
  positions a new user meets first. That is genuinely easier to teach ("`.` types `@`
  wherever you're starting or continuing an unrouted item").
- The incompleteness: `.` is the most overloaded alias key in the system, so "`.` means
  `@`" was never literally true and would still not be true under the proposal. The same
  glossary strand lists: `.` → `^` right after `@route` (`@errands.` → `@errands^`); `.`
  → `&` once routed (`Buy milk @foo:bar .` → `… &`); `.` → `*` as a Work Log head
  (`x` then `- .` → `- *`); `.` → `~` inside `x=` (`x=build1.` → `x=build1~`); glued `.`
  block-ID separator toggle (`@route:id.` ↔ `@route^id`). The proposal removes only the
  start-vs-after-text split, not the rest. That is still a real simplification, but the
  report and the plan should state it honestly rather than implying `.` becomes
  unambiguous.

### Claim C: "`/` is already used for `#`, but `/` triggers task search (`//` note search), so it can't do `#` at the start"

**True, and this is the strongest part of the request.**

- `/` → `#` everywhere a `#` menu would open (task type, section, Pomodoro name,
  wikilink heading, etc.) is live in `expand_hash_alias`, and the tip table has
  `('#', &["/", "."])`.
- But `expand_hash_alias` explicitly refuses a `/` with only whitespace before it on its
  physical line, so `/` stays literal at an empty item start. Reason: whole-draft
  `/query` is Go To Tasks and `//query` is Go To Notes (grammar 43, restored by
  `2cd09bff`). Grep `rewrite_draft_leaves_item_start_slash_literal` pins this.
- Using `/` for `#` at item start would therefore collide with Go To. The request is
  right: the start-position `#` key must be something other than `/`, and `\` is the only
  free unshifted candidate (it has not meant Go To since grammar 43 retired
  `\query`/`\\query` back to ordinary text). This is exactly why the 2026-11-29 design
  used `\` for `#` at item start — the proposal re-discovers a real constraint, not a
  preference.

## 2. History: the proposal is a revert to 2026-11-29, not a new idea

| Date / commit | Item-start `.` | Item-start `\` | Whole-draft Go To |
|---|---|---|---|
| 2026-11-17 `9b8ab39c` | `.` → `@` (`route_item_start`, key `.`) added | `\` only → `%` | `/`, `//` |
| 2026-11-29 `0b5ea0fd` | `.` → `@` kept | `\` → `#` (`hash_item_start`, key `\`) added | `/`, `//` |
| 2026-12-03 `2cd09bff` (grammar 43, `!`) | `.` → `#` (same id, key `.`→`. `); `.` → `@` at start **retired** | `\` back to only `%` | Go To **returned** to `/`, `//` (retired `\`, `\\`) |
| 2026-12-04 `76cb3515` (HEAD, `bob-cli-ud.1`) | `.` → `#` kept | `\` → `@` (`route_item_start` re-added, key `\`) | `/`, `//` kept |
| Proposed | `.` → `@` (re-add `route_item_start` key `.`, retire `.` → `#` at start) | `\` → `#` (move `hash_item_start` key `.`→`\`) | `/`, `//` unchanged |

So the proposal = restore the 11-29 two-alias coexistence (`. `→ `@` + `\` → `#`) while
keeping the 12-03 Go To restoration. It is implementable by substantially reverting
`2cd09bff`'s alias hunk and `76cb3515`'s alias hunk, not by editing from scratch. Any
plan should say so and start from
`git show 0b5ea0fd -- src/native/capture_language/rewrite.rs src/native/capture_language/alias_tip.rs`
as the reference implementation rather than re-deriving guards.

## 3. Is the swap the right approach? Critique

**In favor (substantive, not just taste):**

1. **Consistency where it matters most.** The two bare-draft positions (empty item start
   vs. after body text) are the first two things a user learns. Current: `.` means two
   different sigils across those two positions. Proposed: `.` means `@` in both (until
   routed, where `&` takes over by existing rule), and `#` means `\`-at-start vs.
   `/`-elsewhere. Each key still splits somewhere (unavoidable — see below), but the
   split moves off the most visible key (`.`) onto the documented Go To hole (`/`
   can't do start, so `\` covers start). The teaching sentence becomes: "`.` types `@`
   in an unrouted item; `\` types `#` at an empty start, `/` types `#` anywhere else."
2. **Frequency/ergonomics points the same way.** `.` (bottom row, no stretch) is easier
   than `\` (far-right pinky). Record-note captures *always* start `@eat/…` (per the
   `docs/capture.md` records guide and Bryan's own premise), i.e. the `@`-at-start slot
   is hit constantly; `#`-at-start (task-type menu) is comparatively rarer. Giving the
   easier key to the more frequent sigil is the right default. Caveat: this is an
   inference from docs/commit messages, not a measurement — the plan should either
   accept Bryan's stated frequency or count a week of drafts before overruling him.
3. **No Go To cost.** Both current and proposed keep Go To on `/`/`//`; the swap touches
   only the `expand_sigil_alias` `\` and `.` arms, not `task_goto`/`note_goto`. Precedent
   (`9b8ab39c`, `0b5ea0fd`, `76cb3515` all shipped without `!` or grammar bump) says an
   alias-only swap is non-breaking: JSON shape unchanged, both ids (`route_item_start`,
   `hash_item_start`) already known to the Mac lesson map.

**Against / costs (must be owned, not hand-waved):**

1. **Churn inside one week.** `.`-at-start has meant `@` (11-17), then `#` (12-03), and
   `\`-at-start has meant `#` (11-29), then literal (12-03), then `@` (12-04). A fourth
   meaning in ~17 days taxes the one person whose muscle memory matters (Bryan). Cheap
   only because the 12-03/12-04 meanings are 1 day old; the plan should say that
   explicitly and land fast or not at all.
2. **The split does not disappear.** Proposed still splits `\` (`#` at start vs. `%`
   after text) and `/`+`\` for `#` by position. Anyone selling "`.` always means `@`"
   without the routed/`^`/`&`/`*`/`~` qualifications repeats the same oversimplification
   being criticized. Docs and tips must carry the qualifications.
3. **Escape symmetry is a wash.** Both designs escape the same way: literal `\#fix` at
   item start needs `\\#fix` (second `\` at any speed) under *both* mappings; literal `.`
   at item start needs `..` (350 ms window), Undo, or Space/Escape under *both*. No
   advantage either way — worth stating so nobody claims one.
4. **Mac rework, not reuse.** `bob-cli-ud.2` (IN_PROGRESS) widens the Mac
   `CaptureHashAliasArm` literal arm and `HashAliasProbe` fast path to accept `@` (for
   the second-`\` escape off an item-start `@`) plus docs. Under the proposal that work
   is wrong-shaped: the second-`\` escape would come off an item-start `#`, and the
   `..` fast escape would come off an item-start `@`. The Mac phase must be re-scoped,
   not landed as-is.

**Bottom line:** the direction is right, but only as a deliberate revert-with-Go-To-kept
plus tip/Mac/docs/bench updates — not as the one-line "keep `.` for `@`, use `\` for `#`"
the request implies.

## 4. What the request gets wrong or leaves out

1. **Bead instruction is incorrect.** "See the `bob-cli-ud` epic bead … should be closed
   (superseded) by this work" cannot be executed as written:
   - `bob-cli-ud` is `IN_PROGRESS` with `bob-cli-ud.2` still `IN_PROGRESS`. Per
     `sase/memory/sase_beads.md`, closing never cascades — a close with any unclosed
     descendant is rejected, and `--force` sweeps unfinished descendants closed,
     requires `--reason` plus a non-`done` resolution, and is destructive.
   - "Never close the parent epic bead; its land agent does that." A research swarm has
     no authority to close the epic out from under its land agent.
   - `superseded` implies a successor exists; no successor plan/bead exists yet. The
     correct sequence is: finish or re-scope `ud.2` under its land agent, then open a
     *successor epic* for the swap that cites `ud` as context. See §5.4.
2. **Tip change is missing.** `CANDIDATES` must change from `('@', [".", "\\"])` /
   `('#', ["/", "."])` to `('@', ["."])` / `('#', ["/", "\\"])` in effect (forward
   rewrite proves only one key per position anyway, but the candidate list, preference
   order, and `alias_tip.rs` tests all need updating, plus the `route_after_text` vs.
   `route_item_start` stamp expectations in `tests/cli/capture/rewrite.rs:1819-1828`).
3. **Mac change is missing.** Beyond `ud.2` rework (above), the Mac lesson map already
   knows both ids, but the *key* shown per id changes (`route_item_start` key
   `\`→`.`, `hash_item_start` key `.`→`\`). Mounted docs under
   `docs/reference/mac-capture/` (owned by `mac_escape`) need regeneration after the Mac
   lands.
4. **No lane-cost plan.** Per `decisions:capture-keystrokes-have-latency-budgets`, every
   capture change states its lane cost with bench before/after, and a >20% regression or
   budget miss blocks landing. The swapped lanes (`capture-rewrite` item-start `\` and
   `.`) each cost one lexical tokenize plus one `completion_field_at` probe with no
   vault I/O today; the swap keeps that shape (same guards, different swapped sigil and
   `Route` vs. `TaskType` context), but `scripts/dev/bench_capture` for `rewrite-alias`
   and `parse-plain` in both binary orders must still be re-run per the `ud.1` precedent
   (Note #1 on `bob-cli-ud.1`).
5. **Release-train hygiene unsaid.** Per `decisions:bob-cli-releases-ride-a-daily-train`
   (gotcha), never edit `Cargo.toml`/`CHANGELOG.md`; alias-only swaps ride the train
   with no `!` (precedent above) since the wire ids are reused. The plan must state this
   so a worker does not "fix" versions or add a grammar bump. Grammar history in
   `docs/capture.md` still needs one new paragraph describing the swap (following the
   `76cb3515` pattern of updating the grammar-43 note without bumping the number,
   unless the team decides a grammar 44 is warranted — recommend no bump, Go To
   untouched).

## 5. Recommended implementation (successor epic, after adjustments)

### 5.1 Behavior contract (delta from HEAD)

- `.` at an empty item start → `@` wherever the swapped `@` opens `Route`
  (`route_item_start`, key `.`), same four guards as today's
  `expand_item_start_route_alias` (item-start position, whitespace-only suffix,
  not in wikilink, `completion_field_at` reports `Route` with empty replacement).
  Later blank-line items included (keep `scope = item` from `ud`; do not re-litigate
  `scope = draft` here).
- `\` at an empty item start → `#` wherever the swapped `#` opens `task_type`
  (`hash_item_start`, key `\`), same guards as today's
  `expand_item_start_hash_alias` (whitespace-only suffix, `TaskType` context with
  `(start, cursor)` replacement).
- Everything else unchanged: `\` → `%` where the directive menu opens (never at line
  start); `/` → `#` everywhere except line start; `.` → `@`/`&` after text per
  `alias_item_is_routed`; `.` → `^` after `@route`, `;` → `:`/`*`, `,` → `+`, `=` → `~`
  per existing lanes; paste/`bob capture`/`capture-parse`/stdin/templates keep
  literals; `\` before title text (`\#fix`), continuation lines, `\\`, and `.` before
  title text stay literal.
- Escapes: Undo restores either key; second `\` at any speed leaves one literal `\`
  (`\\#fix` types `\#fix`); fast `..` (350 ms), Undo, Space/Escape on the empty menu
  restore literal `.`; idempotence (rewriting `@`/`#` at the same caret returns
  `rule: None`).

### 5.2 Code, tips, help, docs, memory

1. `src/native/capture_language/rewrite.rs`: move the `expand_item_start_route_alias`
   call from the `\` arm to the `.` arm (before `expand_dot_route_alias`, mirroring
   today's ordering comment — item-start lane first), and parameterize the `\` arm with
   `expand_item_start_hash_alias(.., "\\")` before `expand_directive_alias`. Update the
   stale doc comments on `expand_sigil_alias`, `expand_directive_alias`,
   `expand_hash_alias`, and `RewritePolicies` (the "`\` never becomes `#`" sentence
   flips back to "`.` never becomes `#`"-style wording per `0b5ea0fd`; copy that
   commit's phrasing).
2. `src/native/capture_language/alias_tip.rs`: restore `RouteItemStart` with doc
   "`.` -> `@` at an empty item start"; keep `HashItemStart` but doc "`\` -> `#` …";
   set `CANDIDATES` to `('@', &["."])`, `('#', &["/", "\\"])` (check preference order:
   `/` first for `#`, matching `2cd09bff`'s post-Go-To order); keep both ids
   `tipped()`.
3. `src/native/capture_rewrite.rs` help + `docs/capture.md` + `docs/reference/*`:
   swap the two item-start sentences, swap the tip candidate keys (`.` for `@`, `\`
   for `#` at start, `/` for `#` elsewhere), swap the `\\#fix` vs `..` escape examples
   back to the `0b5ea0fd` wording, add one records-guide sentence (`\eat/` no longer
   valid; `.eat/` starts the route — verify against the actual rewritten text, since
   `\eat/` today means `@eat/`), fix the `Typing \ never becomes #` family of claims
   (grep `docs/`, `src/` outside mounted Mac docs, as `ud.1` step 5 did), run
   `just docs-gen`.
4. `sase/memory/glossary/capture-alias.md` via the memory-write path, then
   `sase memory init` + `just docs-gen` (same lane `ud.1` used; only
   `glossary:capture-alias` is authorized per the `ud` reviewer decisions — a successor
   plan needs its own `memory_glossary` authorization; do not edit other strands).
5. Tests: mirror `ud.1` vectors with keys swapped — unit (`rewrite.rs`: every row of
   the `ud` plan's vector table with `.`↔`\` exchanged, idempotence both ways,
   template/no-cursor literals), tip (`alias_tip.rs`: `@`-at-start proves
   `route_item_start`/`.`, `#`-at-start proves `hash_item_start`/`\`), CLI
   (`tests/cli/capture/rewrite.rs`: JSON for `-c 1 -- '.'` → `@`,
   `-c 1 -- '\'` → `#`, tips on `'@'`/`'#'`, unchanged `- \` → `- %` and
   `Buy milk \` → `%`). Keep `rewrite_draft_leaves_item_start_slash_literal`.

### 5.3 Bench and gates

- On athena, release binaries for base (`76cb3515`) vs. change; run
  `scripts/dev/bench_capture` (`rewrite-alias`, `parse-plain`, both orders) plus a
  60-run loop of `bob capture-rewrite -c 1 -f json -- '.'` and `-- '\'`; block on budget
  miss or >20% p50 regression per `decisions:capture-keystrokes-have-latency-budgets`.
- `just fmt`, `just docs-check`, then `just lint` + `just test` via monitor; pre-existing
  failures get `/sase_new_task` beads, not drive-by fixes (per `ud.1` step 8).
- Commit `feat(capture): type # from an item-start backslash and @ from a dot` (no `!`,
  no version/changelog edits, bench table in body), citing the revert lineage.

### 5.4 Beads: do not supersede-close `bob-cli-ud` from here

- Leave `bob-cli-ud`/`ud.2` to their land agent. Options for `ud.2` once the successor
  is approved: (a) land it if the swap is deferred (keeps HEAD shippable); or
  (b) re-scope it to the swapped sigils (literal arm accepts `#` for `\`, fast probe
  handles `..` for `.`) under the successor epic. Either way the decision belongs in a
  plan review with the Mac repo open (`sase repo open bob-mac-capture`), macOS CI green
  on the exact SHA, and the thin-client rule (`decisions:mac-capture-is-a-thin-client`:
  bob lands first, Mac applies bob's single edit natively, no alias table in Swift).
- Open the swap as a new epic (fresh `sase plan propose`) whose plan cites
  `decisions:mac-capture-is-a-thin-client`, `decisions:capture-sigils-say-where-what-how`,
  `decisions:capture-keystrokes-have-latency-budgets`,
  `decisions:bob-cli-releases-ride-a-daily-train`, and
  `decisions:decision-rules-are-read-at-planning-time`, and links `bob-cli-ud` as
  context — not as a bead it closes.

## 6. Evidence consulted (so the lead can re-verify without re-deriving)

- Beads (audited reads): `bob-cli-ud` (epic, IN_PROGRESS), `bob-cli-ud.1` (CLOSED, Notes
  #1–3 with bench table and file list), `bob-cli-ud.2` (IN_PROGRESS); plan
  `sase/repos/plans/202612/backslash_item_start_route_alias.md` (goal, behavior
  contract, version-skew note).
- Commits: `9b8ab39c` (`.` → `@` at start added), `0b5ea0fd` (`\` → `#` at start added —
  the proposal's target state), `2cd09bff` (`!`, Go To→`/`, `.`→`#`, `.`→`@` retired),
  `76cb3515` (HEAD, `\`→`@` re-added); `git show` diffs for `rewrite.rs`/`alias_tip.rs`
  confirm guard and candidate movement.
- Code at HEAD: `rewrite.rs::expand_sigil_alias` dispatch, `expand_item_start_route_alias`,
  `expand_item_start_hash_alias`, `expand_directive_alias`, `expand_hash_alias`;
  `alias_tip.rs::CANDIDATES` and `tipped()`; `docs/capture.md` Sigil-alias prose and
  grammar-43 note; `glossary:capture-alias` strand (both item-start bullets + escape
  list); decisions listed in §5.4 (read via `sase memory read`).
- Bead lifecycle: `sase/memory/sase_beads.md` (non-cascading close, `--force` sweep
  rules, "never close the parent epic; its land agent does that") and
  `sase bead close --help`.

## 7. Open questions for the lead / Bryan (do not guess)

1. Frequency tiebreak: if `#`-at-start turns out more frequent than `@`-at-start in
   Bryan's real drafts, the ergonomic argument flips (easier `.` should type `#`,
   i.e. keep HEAD). One week of draft counts settles it.
2. Mac probe detail: whether the swapped second-key escapes (`\\` off `#`, `..` off
   `@`) reuse the existing `CaptureHashAliasArm`/`HashAliasProbe` arms or need new
   ones — requires opening `bob-mac-capture` (not done in this research pass).
3. Grammar number: recommend no bump (Go To untouched, precedent), but confirm the
   team wants the swap folded into the grammar-43 history note vs. a new grammar-44
   entry.
