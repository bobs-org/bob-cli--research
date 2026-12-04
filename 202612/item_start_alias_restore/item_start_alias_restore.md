# Restore `.` → `@` and `\` → `#` at an empty capture-item start

> **Research query:** Having recently made the `\` and `.` capture aliases expand to `@`
> and `#` at the start of a capture, should `.` keep typing `@` there (since `.` is
> already the `@` key) and `\` take `#` instead, given that `/` (already used for `#`)
> triggers task search and `//` note search at the start of a capture? Critique the
> request and, if approved after adjustments, help decide the best way to implement it,
> with the `bob-cli-ud` epic closed as superseded by this work.

![Infographic "Restore the familiar capture keys": at an empty capture-item start, dot types @ and backslash types #, while whole-draft /query and //query search and the after-text aliases stay familiar](item_start_alias_restore_infographic.png)

## Bottom line

**Approve the request, with adjustments.** All five researchers independently reached
the same conclusion, and the lead's verification supports it: at an otherwise-empty
capture-item start, `.` should type `@` (`route_item_start`, key `.`) and `\` should
type `#` (`hash_item_start`, key `\`), while `/` and `//` keep their whole-draft Go To
Tasks / Go To Notes meanings and every mid-line alias stays as it is.

The request's three premises are all correct:

1. The current mapping (HEAD `76cb3515`) really is crossed: `.` types `#` at an item
   start but `@` after body text, and `\` types `@` at an item start but `%` after text.
2. `.` really is the established `@` key — the strongest typing habit in the Mac's
   typing-tips ledger (see
   [the typing-tips ledger evidence](#usage-from-the-mac-typing-tips-ledger)).
3. `/` really cannot take item-start `#`: whole-draft `/query` is Go To Tasks and
   `//query` is Go To Notes; grammar 42 tried moving Go To off `/` and was reverted
   within a day (`bob-cli-sz`).

The most important reframing, found independently by every researcher: **this is not a
new design — it is a
[restore of a mapping Bob already shipped](#how-the-crossed-mapping-happened).** `.` →
`@` (`9b8ab39c`, Nov 17) plus `\` → `#` (`0b5ea0fd`, epic `bob-cli-s0`, Nov 29) held as
the complete item-start pair through Dec 2, and Bryan never rejected it on its merits.
The crossed state emerged by path dependence across three rapid single-key epics. The
Mac app still carries
[full escape and gesture support for the restored mapping](#the-mac-already-supports-the-restored-mapping),
so [the Mac phase](#phase-2-mac-capture) needs no new Swift logic, and cld's
[in-place prototype](#prototype) confirmed the bob-cli swap is an 11-line diff whose
only test fallout is the 11 tests that pin the current mapping.

The epic disposition the request asked for is already done: `bob-cli-ud` and both phases
are CLOSED (verified live during consolidation; details in
[Epic disposition](#epic-disposition)).

## How the crossed mapping happened

The item-start keys moved four times in 17 days, each change planned in isolation:

| Date (2026) | Commit / epic | Item-start `.` | Item-start `\` | Whole-draft Go To |
| --- | --- | --- | --- | --- |
| Nov 17 | `9b8ab39c` | **`@`** (`route_item_start`) | literal (Mac-local Go To gesture) | `/`, `//` |
| Nov 29 | `0b5ea0fd` · `bob-cli-s0` | `@` | **`#`** (`hash_item_start`) | `/`, `//` |
| Dec 2 (grammar 42) | `a5d1823b!` · `bob-cli-sz` | `@` | **Go To** (`\`, `\\`) | `\`, `\\` |
| Dec 3 (grammar 43) | `2cd09bff!` · `bob-cli-tk` | **`#`** | literal | `/`, `//` restored |
| Dec 4 | `76cb3515` · `bob-cli-ud.1` | `#` | **`@`** | `/`, `//` |
| **Proposed** | — | **`@`** | **`#`** | `/`, `//` |

Why each step happened (from the planning chats and plans):

- `bob-cli-s0` put `#` on `\` so type leads (`\` `f` Tab → `#fix Fix ▌`) need no Shift.
- `bob-cli-sz` moved Go To to `\` so `/` could be `#` everywhere; reversed within a day
  because `/` / `//` search is too strongly trained.
- `bob-cli-tk`'s prompt said "I rarely (if ever) use `.` at the start of a capture for
  this [`@`]", so `.` was handed to `#` — and tk declined the optional decision record.
- `bob-cli-ud`'s prompt noted record-note capture (`@eat/ramen_nagi`) needs an unshifted
  item-start `@` — invalidating tk's "rarely" premise one day later — so `@` was hung on
  the leftover `\`.

A decision record at tk time would have exposed that its premise depended on item-start
`@` staying rare, which the album/record work changed within 24 hours. That is the
process fix this round should include (see [Decision record](#decision-record)).

```mermaid
---
title: "What does the alias swap change at an empty item start?"
accTitle: "Comparison of current crossed item-start capture aliases and proposed aligned aliases"
accDescr: "Top subgraph shows the current mapping where dot types hash at an item start but at-sign after text, while backslash types at-sign at an item start and percent after text. Bottom subgraph shows the proposed mapping where dot types at-sign everywhere and backslash pairs with slash for hash."
config:
  layout: dagre
  flowchart:
    rankSpacing: 34
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  subgraph NOW["Current (bob-cli-ud) — crossed"]
    direction LR
    NK1["`**Key .**<br/>dot`"]
    NK2["`**Key /**<br/>slash`"]
    NK3["`**Key \\**<br/>backslash`"]
    NS1["`**@ route**<br/>where`"]
    NS2["`**# type**<br/>what`"]
    NS3["`**% directive**<br/>how`"]
    NK1 -->|"after text"| NS1
    NK1 -->|"item start"| NS2
    NK2 -->|"after text"| NS2
    NK3 -->|"item start"| NS1
    NK3 -->|"after text"| NS3
  end
  subgraph PROP["Proposed restore (bob-cli-s0) — aligned"]
    direction LR
    PK1["`**Key .**<br/>dot`"]
    PK2["`**Key /**<br/>slash`"]
    PK3["`**Key \\**<br/>backslash`"]
    PS1["`**@ route**<br/>where`"]
    PS2["`**# type**<br/>what`"]
    PS3["`**% directive**<br/>how`"]
    PK1 ==>|"everywhere"| PS1
    PK2 -->|"after text"| PS2
    PK3 -->|"item start<br/>(/ is Go To)"| PS2
    PK3 -->|"after text"| PS3
  end
  NOW ~~~ PROP
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class NK1,NK2,NK3,PK1,PK2,PK3 muted
  class NS1,NS2 risk
  class NS3 muted
  class PS1,PS2,PS3 outcome
  style NOW fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F
```

**Caption.** Restoring `.` → `@` and `\` → `#` at empty item starts gives `.` the `@`
sigil in every position and pairs the two slash-shaped keys (`/` mid-line, `\` at an
item start, where `/` is Go To) for `#`, removing the crossed mapping in which `.` and
`\` each type a different sigil family depending on caret position. Adapted from the
`__gem` report; verified render via `@mermaid-js/mermaid-cli@12.0.0` under the
PDF-mirroring config: 537.6 × 816 px, 100% fit. (The `__grk` report carries equivalent
figures as PNGs in `item_start_capture_alias_keys__grk_assets/`.)

## Evidence

### Usage from the Mac typing-tips ledger

_Unique to `__cld`._ The Mac's per-week, per-lesson hit/miss ledger (UserDefaults
`org.bobs.bob-mac-capture.typing-tips`, read 2026-12-04) is the only quantitative usage
evidence any researcher found:

- **`.` → `@` after text (`route_after_text`) is Bryan's dominant alias**: 102–177 hits
  a week, with misses falling from 77 to 0 within one week of learning it and 0–1 a
  week since. Item-start `@` (`route_item_start`) added 21 hits / 0 misses over
  W47–W49.
- **Item-start `#` is the more frequent item-start sigil**: in W49, 46 item-start `#`
  events versus 8 item-start `@`s. This is the one real argument for the current
  layout — it gives the more common sigil the easier key.
- **But the item-start `#` key is not a habit**: 43% of those W49 `#`s were typed with
  Shift-3 (misses), after the key moved `\` → `/` → `.` within four days. Moving `#`
  once more is cheap; moving `@` off `.` fights the strongest habit in the ledger.

So the honest frequency story is: raw frequency slightly favors keeping `#` on `.`,
while habit strength, the where/what/how family model, and one-key-per-sigil teaching
all favor the swap. Both keys are unshifted single presses, so the reach difference is
small, and a wrong-sigil expansion (Undo plus retype) costs more than a longer reach.
If the ledger still shows a high `hash_item_start` miss rate two weeks after landing,
that is the reopen signal for the [decision record](#decision-record).

### Design coherence

`decisions:capture-sigils-say-where-what-how` assigns `@` to where, `#` to what, `%` to
how. `.` is already the where-family key after text (`@`), after a route (`^`), and once
routed (`&`); an item start is never routed, so item-start `.` → `@` is the existing
rule applied, not a new rule. Under the restore, only `#` stays position-split, and its
two keys are mirror glyphs with a memorable rule: slashes type `#`; the backslash covers
exactly the position where the forward slash is claimed by Go To.

One caveat to keep docs honest (from `__mus`): `.` remains the most overloaded alias key
(`^`, `&`, `*`, `~`, block-ID toggle). Document "`.` opens a route at an empty item
start or after unrouted text", never "`.` always means `@`".

### The Mac already supports the restored mapping

_All five reports; lead-verified._ At Mac HEAD `afe398d` (confirmed unchanged —
`bob-cli-ud.2` never landed):

- `modifierAliasOpeners` already contains `(".", "@")`: fast `..` (350 ms) types one
  literal `.`; Space/Escape on the still-empty route list restores the key; Undo works.
- The same-key literal arm (`hashAliasLiteralArm`) and the fast probe
  (`applyHashAliasProbeRewrite`) already accept replacement `#` from trigger `\`: a
  second `\` at any speed leaves one literal `\`, so `\\#fix` types `\#fix`.
- `hashItemStartOpenerRestoreCommand` keys off Bob's echoed `alias.key`, so Space,
  Escape, and Ctrl+[ restore `\` with no code change.
- Both lesson ids (`route_item_start`, `hash_item_start`) are still registered, and the
  "older Bob" fixtures and tests (`CaptureDotRouteAliasTests`, `CaptureHashAliasTests`)
  already pin exactly the restored behaviors.

Meanwhile **today's layout is the one with a live gap**: those arms do not accept `@`,
so against bob `76cb3515` a second `\` after the item-start `@` leaves `@\` instead of
`\`. Fixing that was `bob-cli-ud.2` — Swift work the restore makes unnecessary.

One genuinely new Mac finding (`__gem`, verified by the lead in
`CaptureKeyCommandRouter.swift`): `relationEqualsOpenerRestoreCommand` — the restore
path for the modifier-alias openers, including item-start `.` → `@` — accepts only
Escape and Space, and its guard rejects any Control-modified key, while
`hashItemStartOpenerRestoreCommand` explicitly accepts `Ctrl-[`. So `Ctrl-[` on the
empty route list dismisses completion without restoring `.`. This is a pre-existing
parity gap against `decisions:q-and-ctrl-bracket-mirror-esc` (it affects the spaced-`.`,
`=`, `;`, and `,` openers today too), not something the swap introduces — a small
optional Swift fix for the Mac phase.
[The empty-picker restoration diagram](#figure-empty-picker-restoration) contrasts the
two openers under the proposed mapping: Space and Escape restore either key, while
`Ctrl-[` restores only the backslash.

<div id="figure-empty-picker-restoration">

```mermaid
---
title: "After the proposed restore, which keys restore the opener?"
accTitle: "Empty picker restoration and the pre-existing Control bracket gap"
accDescr: "With the proposed mapping and existing Mac behavior, Space or Escape restores either typed key. Control bracket restores backslash from the type picker, but dismisses the route picker and leaves at-sign."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  subgraph ROUTE["Proposed dot-to-route mapping · existing Mac behavior"]
    direction LR
    R["`**Empty route picker**<br/>@ from dot`"]
    D["`**Dot restored**<br/>Literal .`"]
    G["`**Ctrl-[ gap**<br/>Dismissed; @ remains`"]
    R -->|"Space or Escape"| D
    R -->|"Ctrl-["| G
  end
  subgraph HASH["Proposed backslash-to-type mapping · existing Mac behavior"]
    direction LR
    H["`**Empty type picker**<br/># from backslash`"]
    B["`**Backslash restored**<br/>Literal #92;`"]
    H -->|"Space, Escape,<br/>or Ctrl-["| B
  end
  ROUTE ~~~ HASH
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class R,H focus
  class D,B outcome
  class G risk
  style ROUTE fill:none,stroke:#3B78C2
  style HASH fill:none,stroke:#3B78C2
```

_Space/Escape restores both opener keys; Ctrl-[ restores backslash but leaves @ in the route picker until the optional parity fix._

</div>

### Prototype

_Unique to `__cld`; applied, built, probed, reverted._ The bob-cli swap is 6 insertions
/ 5 deletions across `rewrite.rs` and `alias_tip.rs`. A debug build produced exactly the
intended vectors: item-start (and later-item) `.` → `@` and `\` → `#`; continuation
lines, `.Buy milk`, `\#fix`, `\\`, templates, and no-cursor drafts literal; every
mid-line alias, `@eat.` → `^`, Work Log `*`, `- \` → `- %`, and `/` / `//` Go To
unchanged. Across ~4,800 capture unit and CLI tests, only the 11 tests that pin the
current mapping failed (6 unit, 5 CLI — enumerated in the `__cld` report). This moves
the swap from "should work" to "demonstrated".

### Deployment skew to remember

_From `__cdx`._ The installed `bob 0.6.0` predates all four mapping changes (last
release tag Nov 22), so probes of the installed binary do not reflect master, and no
tagged release has ever shipped grammar 42, 43, or the crossed mapping. Generate Mac
fixtures from the newly built CLI, not the installed binary, and verify which bob the
Mac actually talks to before judging escape behavior by hand.

## Costs to accept with eyes open

- **Churn.** This is the fifth item-start mapping in 17 days. The remedy is landing
  fast (the Dec 3–4 habits are one day old; the Mac still documents the pre-crossed
  behavior) and writing the decision record so the next "one key looks free" plan reads
  the whole contract first.
- **Type leads move to `\`.** The opener becomes `\` `f` Tab — s0's original gesture, a
  slightly longer right-pinky reach than `.` `f` Tab, though `Command-\` opens Capture
  with the pinky already on `\`. If empty-draft type-first capture is the dominant
  workflow, grammar 43 was right and this restore is wrong; Bryan's request and the
  ledger's habit data say otherwise.
- **Literal escapes.** A draft starting with literal `\#fix` takes `\\#fix` (any
  speed); the current mapping pays this identical cost. A literal leading `.`
  (`.bashrc`, `...`) takes a fast `..`, Undo, or Space/Escape restore — identical to
  today, where item-start `.` also aliases.
- **The split does not disappear.** `\` still means `#` at an item start and `%` after
  text; `.` keeps its `^`/`&`/`*`/`~`/block-ID meanings. The two roles never collide
  (`expand_directive_alias` refuses a line-start `\`), but docs and tips must carry the
  qualifications.

## Points the swarm disagreed on, resolved

1. **Breaking-change marker (`!`).** cdx and gem argued for `!` (the change flips
   `capture-rewrite` output for two existing inputs); cld, grk, and mus argued against.
   The lead re-read the commit history: `a5d1823b!` and `2cd09bff!` carried `!` for
   **parse-contract** changes (Go To keys changing what `bob capture` accepts), while
   all three purely alias-layer commits (`9b8ab39c`, `0b5ea0fd`, `76cb3515`) shipped
   without `!`. The swap is rewrite-only: JSON shape, alias ids, and the `alias.key`
   echo are unchanged; the interface is explicitly designed so clients follow the
   echoed key rather than hardcoding the mapping; and no tagged release ever shipped
   the current mapping. **Consolidated position: no `!`, no `GRAMMAR_REVISION` bump**
   (the latter is unanimous). Stakes are low either way since `2cd09bff!` is already on
   master since the last release; the plan reviewer can overrule.
2. **Closing `bob-cli-ud`.** mus argued a research swarm must not force-close an
   in-progress epic (`superseded` with no successor; land agent owns the close). In
   fact cdx had already executed
   `sase bead close bob-cli-ud --force --resolution superseded` at Bryan's explicit
   instruction in the request, and the lead verified the live state (see
   [Epic disposition](#epic-disposition)): `bob-cli-ud` and `bob-cli-ud.2` are CLOSED
   (superseded, 2026-12-04T16:43:22Z, `.2` swept by the forced close), `bob-cli-ud.1`
   stays CLOSED (done). The lifecycle concern is noted but moot; the user's instruction
   authorized it. What remains: the successor epic's plan should cite `bob-cli-ud` as
   context, and nothing needs reverting — in particular **do not `git revert 76cb3515`
   wholesale**, because it also contains the unrelated pandoc tempdir test-flake fix
   (`bob-cli-u1`) in `src/native/highlights_ref/callouts.rs` (gem's catch). Edit
   forward from HEAD using the existing helpers.
3. **Guard scope for item-start `.` → `@`.** gem preferred restoring the pre-grammar-43
   looser guard (where `. Buy milk` with the caret after the dot became `@ Buy milk`),
   with an added `!alias_item_is_routed` guard; cdx, cld, and grk all recommend keeping
   today's stricter `expand_item_start_route_alias` guards (rest of the physical line
   empty apart from spaces/tabs; canonical completion proof; exact replacement ranges).
   **Consolidated position: keep the strict empty-suffix guard for both keys** — it is
   symmetric, already implemented and tested, keeps `\ Buy milk` / `\#fix` /
   `. Buy milk` literal, and avoids re-deriving grammar-41 edge cases (including the
   duplicate-route corner gem itself found in the old code). Surface gem's looser
   option as a one-line plan decision if Bryan wants the prepend affordance back.
4. **Mac phase scope.** cld called it docs/labels-only; gem proposed small Swift
   (Ctrl-[ parity, fixture default flips). Reconciled: **no Swift logic is required**
   for the restore itself; the phase is docs, comments, labels, fixtures, and test
   promotion, plus the optional verified Ctrl-[ parity fix. Note the Mac repo's
   AGENTS.md: even comment-only Swift edits trigger the compile and exact-SHA macOS CI
   gates, and only-Markdown changes keep the phase trivial.

## Implementation blueprint

Successor epic, two phases, bob lands first.

Governing decisions to cite in the plan: `decisions:mac-capture-is-a-thin-client`,
`decisions:capture-sigils-say-where-what-how`, `decisions:relation-equals-alias-and-flips`,
`decisions:capture-type-expansion-types-the-lead`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:bob-cli-releases-ride-a-daily-train`,
`decisions:decision-rules-are-read-at-planning-time`.

### Phase 1 bob-cli

_Small/medium._

1. **Dispatch swap** in `src/native/capture_language/rewrite.rs` (~lines 757, 792): the
   `\` arm calls `expand_item_start_hash_alias(…, "\\")` then falls back to
   `expand_directive_alias`; the `.` arm calls `expand_item_start_route_alias(…, ".")`
   (parameterize it with a `key` argument like the hash helper) in place of the current
   hash call, preserving the earlier past-segment / Work Log / block-ID branches and
   later route/dependency precedence. Keep both helpers' existing guards; keep the
   alias ids — they name position and sigil, not a keyboard key.
2. **Tips**: `alias_tip.rs::CANDIDATES` becomes `('@', &["."])` and
   `('#', &["/", "\\"])` (keep `/` first). A typed `@` at an item start teaches `.`; a
   typed `#` there teaches `\`; mid-line tips unchanged.
3. **Stale prose**: doc comments on `expand_sigil_alias`, both item-start helpers,
   `expand_hash_alias`, `expand_directive_alias`, `RewritePolicies`, and the
   `GRAMMAR_REVISION` comment; CLI help in `capture_rewrite.rs` (sigil-alias and
   typing-tips paragraphs plus the `-c 1 -- '\'` example) and `capture_parse.rs:218`;
   `docs/capture.md` (type leads, records sentence — `.eat/` again, grammar-43 note,
   sigil-alias and typing-tips sections), `docs/reference/capture-syntax.md`,
   `docs/reference/compatibility.md:70–74`; then `just docs-gen`. Grep `docs/` and
   `src/` for the flipped claims ("never becomes `#`", `\eat/`, "teaches …") outside
   mounted `docs/reference/mac-capture/`. The `__cld` report carries exact line
   numbers for every edit.
4. **Tests**: flip the 11 pinned tests (enumerated in `__cld`), rename
   `rewrite_draft_never_uses_backslash_as_the_item_start_hash_alias`-style names that
   would lie, keep every literal/boundary vector (continuations, `.Buy milk`, `\#fix`,
   `\\`, templates, no cursor, code/wikilink contexts), add later-item vectors for both
   keys (including `@@cash\n…` single- and double-newline forms) and idempotence both
   ways. Full target vector tables are in `__cld` and `__gem` §5.1.
5. **Memory** (via `/sase_memory_write`, as plan decisions): update
   `glossary:capture-alias` (swap the two item-start bullets and the escape sentences),
   then `sase memory init` + `just docs-gen`. The superseded `ud` plan's memory
   authorization does not carry over; the new plan needs its own.
6. **Bench and gates** per `decisions:capture-keystrokes-have-latency-budgets`: the
   lane is `capture-rewrite`, same lexical tokenize + `completion_field_at` shape, no
   vault I/O; `scripts/dev/bench_capture`'s `REWRITE_DRAFT = "."` already covers the
   changed lane — run `rewrite-alias` and `parse-plain` in both binary orders plus an
   item-start `\` loop against base `76cb3515` (`ud.1` measured ~5–6 ms p50; >20%
   regression blocks). Then `just fmt`, `just docs-check`, `just lint`, `just test`
   (long commands through `/sase_monitor`).
7. **Commit**: `feat(capture): type @ from an item-start dot and # from an item-start
   backslash` — no `!`, no `GRAMMAR_REVISION` bump, no `Cargo.toml`/`CHANGELOG.md`
   edits (release train), bench table in the body.

### Phase 2 Mac Capture

_Small; mostly non-logic._

1. **Do not land the superseded `ud.2` design** (widening the literal arm to `@`); it
   never reached master, so nothing needs reverting.
2. **Docs** (mounted into bob's site): `docs/keyboard.md` (`.`, `..`, `\ or /`,
   Escape/Ctrl-[ rows; the "line-start `\` stays literal" claim), `docs/capture-panel.md`,
   `docs/typing-tips.md` (lesson table and the compatibility table, which currently
   lumps all "43 or newer" together — distinguish the three grammar-43-era mappings by
   behavior, not revision), `docs/protocol.md`, `docs/task-pickers.md`,
   `docs/relationship-pickers.md`.
3. **Comments, labels, fixtures, tests**: flip the "older Bob only" framing in
   `CaptureAliasTip.swift` and `CapturePanelModel.swift`; regenerate the item-start
   fixtures from the Phase 1 bob build and promote the existing "older Bob"
   `CaptureDotRouteAliasTests` / `CaptureHashAliasTests` cases to current-default
   coverage; **keep** `(".", "#")` in `modifierAliasOpeners` and `"#"` in
   `expectedSigils` for `"."` so a grammar-43 bob still works (thin-client rule: Bob
   stays the semantic authority; no alias table in Swift).
4. **Optional (recommended) Swift fix**: add `Ctrl-[` (`KeyCode.leftBracket` +
   `.control`) to `relationEqualsOpenerRestoreCommand` and the matching controller
   filter so the `.` → `@` opener restore mirrors Escape per
   `decisions:q-and-ctrl-bracket-mirror-esc`.
5. **Gates** per the Mac `AGENTS.md`: `just portable-check`, best-effort scratch
   compile/typecheck on the Mac for any Swift-file touch (even comments),
   `Scripts/macos-ci-check` before landing, exact-SHA macOS CI watch after pushing.

### Version skew after Phase 1

- **New bob + today's Mac (`afe398d`)**: full parity already — `.` → `@` with fast
  `..`, Space/Escape, Undo, and tips; `\` → `#` with any-speed `\\`, Space/Escape/
  Ctrl+[, Undo, tips, and type leads. Only the (pre-existing) Ctrl-[ gap on the route
  opener awaits Phase 2.
- **Grammar-43 bob (`2cd09bff`..`76cb3515^`) + new Mac**: `.` still gives `#` with full
  escapes (the Mac keys off `alias.key` and keeps the `(".", "#")` opener); `\` stays
  literal.
- **Installed `bob 0.6.0` + any Mac**: both keys literal at an item start until the
  release train ships the restore.
- **Today's crossed bob + today's Mac** is the state to retire: `\` → `@` with no `\\`
  escape.

### Decision record

**Write it this time.** Recommend defaulting `memory_decision_record` to **yes** (tk
declined one and the churn followed). Suggested keyword:
`capture-item-start-aliases-follow-their-keys`.

- **Claim**: whole-draft `/` and `//` are Go To; at an empty capture-item start (item
  scope, per the splitter), `.` types `@` wherever route completion opens and `\` types
  `#` wherever the type menu opens; after text, `.` → `@`/`&`, `/` → `#`, `\` → `%`
  are unchanged.
- **Why**: `.` is the where-family key and the ledger's strongest habit (100–180
  hits/week); grammar 43's "rarely uses item-start `@`" premise fell to record routes
  within a day; `\` is `/`'s mirror and covers exactly the position Go To claims; the
  Mac already supports every escape.
- **Rejected**: the crossed `tk`+`ud` layout; `\` Go To (`sz`); no item-start `#`
  (pre-s0); `/` as item-start `#` (grammar 42); a third key or configurable mappings.
- **Cost**: the more frequent item-start sigil (`#`, ~6:1 in W49) gets the farther key;
  `\` stays position-split; `\\#fix` and fast-`..` literal escapes.
- **Reopens when**: `hash_item_start` misses stay ≥30% two weeks after landing;
  empty-draft type-first capture is measured dominant; Go To leaves `/`; keyboard
  layout changes.

## Epic disposition

**Already executed.** Verified live during consolidation: `bob-cli-ud` CLOSED
(superseded), `bob-cli-ud.1` CLOSED (done — its landed commit stays, including the
unrelated pandoc flake fix), `bob-cli-ud.2` CLOSED (superseded, swept by the forced
close before any Mac code landed). The close was performed by `research.68.cdx` per the
explicit instruction in the research request, with grk's supersession rationale recorded
as Note #1 on the epic. No agent is still assigned, and Mac master contains no `ud.2`
work. The successor epic links `bob-cli-ud` as context; administrative supersession is
not evidence the replacement exists.

## Open questions for Bryan

1. **Decision record** — accept `capture-item-start-aliases-follow-their-keys`
   (recommended yes, to stop the churn)? See [Decision record](#decision-record).
2. **Typing-tips ledger** — both affected lesson ids are currently marked fluent, so
   new-key tips stay quiet until misses pull the recent hit rate below 50%. Options:
   let misses retrain naturally (cheapest); a one-time targeted reset of just the two
   lessons when the new mapping is first observed from Bob (cdx's suggestion, small
   Swift); or a manual Settings → Reset typing tips (erases the usage history — take a
   `defaults read` snapshot first).
3. **Guard scope** — keep the strict empty-suffix guard for item-start `.` → `@`
   (recommended), or restore grammar 41's `. Buy milk` → `@ Buy milk` prepend
   affordance (gem's option, needs an `!alias_item_is_routed` guard)?
4. **Mac phase scope** — include the `Ctrl-[` parity fix and test/fixture promotion
   (recommended), or ship Markdown-only and defer all Swift touches? See
   [Phase 2](#phase-2-mac-capture).

## Sources

Consolidated report, 2026-12-04. Lead researcher merging five independent swarm reports
(`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`, all in this directory) plus the lead's own
verification. Evidence pinned to bob-cli `76cb3515` (grammar 43) and bob-mac-capture
`afe398d`, both re-confirmed as the live HEADs during consolidation.

- **Component reports** (this directory): `item_start_alias_restore__cdx.md` (behavior
  contract, acceptance matrix, tip-ledger migration, deployment-skew caution, epic
  close execution), `__cld.md` (typing-tips ledger data, in-place prototype and test
  census, exact line-numbered edit list, no-`!` precedent argument), `__grk.md`
  (where/what/how family analysis, grammar-43 rationale archaeology, Mermaid history
  figures), `__mus.md` (bead-lifecycle critique, `.`-overload honesty, revert-lineage
  framing), `__gem.md` (five-day audit table, A1–A6 adjustments including the verified
  `Ctrl-[` gap and the `76cb3515` pandoc-fix revert trap, version-skew matrix).
- **Lead verification**: bob-cli HEAD dispatch and `CANDIDATES` at `76cb3515`; commit
  messages of `9b8ab39c`, `0b5ea0fd`, `a5d1823b!`, `2cd09bff!` (full body), `76cb3515`;
  live bead reads of `bob-cli-ud` and `bob-cli-ud.2`; Mac
  `CaptureKeyCommandRouter.swift` restore commands at `afe398d` (Ctrl-[ gap confirmed);
  decisions roster scan for governing records.
- **Memory**: `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-sigils-say-where-what-how`,
  `decisions:capture-keystrokes-have-latency-budgets`,
  `decisions:capture-type-expansion-types-the-lead`,
  `decisions:relation-equals-alias-and-flips`,
  `decisions:q-and-ctrl-bracket-mirror-esc`,
  `decisions:bob-cli-releases-ride-a-daily-train`,
  `decisions:decision-rules-are-read-at-planning-time`, `glossary:capture-alias`,
  `sase_beads.md`.
- **Plans/beads**: `plan:202612/backslash_item_start_route_alias.md` (`bob-cli-ud`) and
  the `bob-cli-s0`, `bob-cli-sz`, `bob-cli-tk` plans and planning chats cited in the
  component reports.
