# Item-start capture aliases: should `.` type `@` and `\` type `#`?

_Researcher: cld · 2026-12-04 · bob-cli `76cb3515`, bob-mac-capture `afe398d`_

## The question

Today, on bob-cli master, at an empty capture-item start:

- `.` types `#` (`hash_item_start`, grammar 43, `2cd09bff`);
- `\` types `@` (`route_item_start`, `76cb3515`, epic `bob-cli-ud`).

Bryan suspects this is backwards. `.` already means `@` after body text. So the proposal
is that `.` should keep meaning `@` at an item start too, and `\` should type `#` there.
`/` is the mid-line `#` alias, but it can't be used at an item start because a whole-draft
`/` opens Go To Tasks and `//` opens Go To Notes. The `bob-cli-ud` epic should then be
closed as superseded.

## Verdict

**Approve it.** Put `.` back on `@` and move the item-start `#` alias to `\`. Make three
adjustments (see [Recommendation](#recommendation)):

1. Record a decision this time, with explicit conditions for reopening it.
2. Keep today's stricter item-start guard for the `.` lane. Don't revive grammar 41's
   looser one.
3. Ship it as a bob-only behavior change. The Mac work is docs and labels only.

Four reasons:

1. **`.` is Bryan's `@` key.** Spaced `.` → `@` (`route_after_text`) is his most-used
   alias by far: 102–177 hits a week, with 0–1 misses a week since W47. With the
   proposal, the `@` sigil is reached by exactly one key in every position.
2. **`\` is the natural stand-in for `/`.** `/` is already the `#` alias everywhere
   except at a line start, where Go To owns it. `\` is its mirror glyph and takes over
   exactly where `/` can't. "Slashes type `#`" is a rule you can remember. Today's
   layout splits both sigils across keys by position.
3. **The Mac already supports every escape for this layout.** No Swift logic has to
   change. Today's layout is the one with a live gap: since the Mac phase `bob-cli-ud.2`
   was superseded, a second `\` after the item-start `@` does not restore `\`.
4. **The change is tiny and checked.** A prototype swap is a 6-line bob diff. It
   produced exactly the intended vectors. In the capture suites (about 4,800 unit and
   CLI tests), only the 11 tests that pin the current mapping failed.

**The main argument against** is frequency. This week, item-start `#` (46 uses) was
about 6× as common as item-start `@` (8 uses). So the proposal moves the more common
sigil to the key that is harder to reach. Both keys are unshifted single presses, so the
difference in reach is small. The cost of wrong-key errors from a split mental model is
larger. And the `#` alias is not a habit yet: 43% of item-start `#`s this week were typed
with Shift-3. That makes `#` the cheaper key to move.

## What the request really is: a return to grammar 41's layout

The item-start alias keys have changed four times in 17 days. The proposal is exactly
the layout that held from Nov 29 to Dec 2.

| Date (2026)     | Commit / epic                     | Item-start `.` | Item-start `\`                 | Item-start `/` | Go To      |
| --------------- | --------------------------------- | -------------- | ------------------------------ | -------------- | ---------- |
| before Nov 17   | —                                 | literal        | Mac-local blank-draft `\` → Go To | Go To (blank) | `/`, `//` |
| Nov 17          | `9b8ab39c`                        | **`@`**        | (Mac Go To gesture)            | Go To          | `/`, `//`  |
| Nov 29          | `0b5ea0fd` · `bob-cli-s0`         | `@`            | **`#`**                        | Go To          | `/`, `//`  |
| Dec 2 (gr. 42)  | `a5d1823b` · `bob-cli-sz`         | `@`            | **Go To** (`\`, `\\`)          | **`#`**        | `\`, `\\`  |
| Dec 3 (gr. 43)  | `2cd09bff` · `bob-cli-tk`         | **`#`**        | literal                        | Go To          | `/`, `//`  |
| Dec 4           | `76cb3515` · `bob-cli-ud.1`       | `#`            | **`@`**                        | Go To          | `/`, `//`  |
| **Proposed**    | —                                 | **`@`**        | **`#`**                        | Go To          | `/`, `//`  |

The planning prompts show why each step happened:

- **`bob-cli-s0`** made `\` the item-start `#` so that type leads (`\` `f` Tab →
  `#fix Fix ▌`) need no Shift. Its Mac phase removed the old app-local blank-draft
  `\` → Go To gesture.
- **`bob-cli-sz`** moved Go To to `\` so that `/` could be the `#` alias everywhere,
  including item starts. It was reversed within a day. `/` Go To is too strongly
  trained, and the Mac half never landed.
- **`bob-cli-tk`**'s prompt (chat `1jd--plan`): "I rarely (if ever) use `.` at the
  start of a capture for this [`@`]", so `.` was given to `#`. The prompt gives no
  reason for not putting `#` back on `\`. tk declined the optional decision record.
- **`bob-cli-ud`**'s prompt (chat `1jz--plan`): `@` at an item start is now needed for
  record notes (`@eat/ramen_nagi`). Record notes were new and invalidated the "rarely"
  premise one day later, so `\` → `@` was added.

The pattern is that each change was planned in isolation and moved only one key. A
decision record would have shown that tk's premise depended on how often an item-start
`@` is needed, and the album/record work changed that.

## Evidence

### 1. Usage: the Mac typing-tips ledger

Bob Mac Capture keeps a per-week, per-lesson hit/miss ledger in UserDefaults
(`org.bobs.bob-mac-capture.typing-tips`; read-only over Tailscale SSH). A **hit** is a
forward alias that survived. A **miss** is a sigil typed with Shift where bob proved an
alias would have worked; misses are recorded only for lessons that existed at the time.

| ISO week (2026)       | `route_after_text` (spaced `.`→`@`) | `route_item_start` (item-start `@`) | `hash_item_start` (item-start `#`) | `hash_menu` (`/`→`#`) |
| --------------------- | ----------------------------------- | ----------------------------------- | ---------------------------------- | --------------------- |
| W46 · Nov 9–15        | 102 hit / 77 miss                   | — (no alias yet)                    | — (no alias yet)                   | 72 / 2                |
| W47 · Nov 16–22       | 177 / 0                             | 8 / 0                               | —                                  | 63 / 1                |
| W48 · Nov 23–29       | 111 / 0                             | 5 / 0                               | 1 / 0                              | 37 / 3                |
| W49 · Nov 30–Dec 4    | 125 / 1                             | 8 / 0                               | 26 / **20** (4 tips shown)         | 26 / 4                |

What the ledger shows:

- **`.` = `@` is a habit.** About 100–180 uses a week. Misses fell from 77 to 0 within
  one week of learning (W46 → W47). The item-start `.` → `@` alias collected 21 hits and
  0 misses over W47–W49.
- **Item-start `#` is used more often than item-start `@`.** W49 had 46 item-start `#`
  events (26 through the alias, 20 typed with Shift-3) against 8 item-start `@`s. That
  is the one real argument for today's layout.
- **The item-start `#` key isn't learned yet.** Its 43% miss rate in W49 coincides with
  the key moving `\` → `/` → `.` within four days. Moving it once more costs little;
  moving `@` off `.` works against the strongest habit in the ledger.
- **Caveats.**
  - W49 `route_item_start` hits can't be split between `.` (through about Dec 2–3) and
    `\` (Dec 4).
  - The Mac's installed bob may lag master, so the mapping dates are approximate.
  - Misses aren't recorded when no alias exists. Item-start `#` frequency before Nov 29
    is unknown (the cumulative `ineligible` counter has `#`: 43, `@`: 37).

### 2. Which keys type which sigil

| Layout                       | Keys that type `@`                           | Keys that type `#`                             | What `\` means                 |
| ---------------------------- | -------------------------------------------- | ---------------------------------------------- | ------------------------------ |
| **Today** (A)                | `.` mid-line, **`\` at an item start**       | `/` mid-line, **`.` at an item start**         | `@` at an item start, `%` mid-line |
| **Proposed** (B = grammar 41) | `.` everywhere (`&` once routed)            | `/` mid-line, `\` at an item start (mirror)    | `#` at an item start, `%` mid-line |

In A, both sigils depend on position, and `.` means two different sigils depending on
where the caret is. In B, only `#` depends on position, and the two keys for it are
mirror images. B also fits the existing `.` rule: an unrouted item gets `@`, a routed
one gets `&`. An item start is never routed, so `.` → `@` is just that rule applied.

### 3. Mac support already in place (no Swift logic change)

All references are to `bob-mac-capture` master `afe398d`.

- **`.` → `@` at an item start** uses the generic modifier-opener record.
  `modifierAliasOpeners` already contains `(".", "@")` (`CapturePanelModel.swift:24789`).
  That gives:
  - a fast `..` (350 ms) types one literal `.`;
  - Space or Escape on the still-empty route list restores the key
    (`relationEqualsOpenerRestorable`, which excludes only `#`, `CapturePanelModel.swift:~25043`);
  - Undo restores `.`;
  - the `route_item_start` lesson is still registered (`CaptureAliasTip.swift:19-22`, 39).
- **`\` → `#` at an item start** uses two existing arms:
  - The **same-key literal arm** accepts replacement `#` or `%` from trigger `\` or `/`
    (`CapturePanelModel.swift:24839-24854`). So `\` `\` at any speed leaves one `\`,
    and `\\#fix` types `\#fix`.
  - The **fast probe** for a second key typed before bob replies has the same
    `#`/`%` guard (`applyHashAliasProbeRewrite`, `CapturePanelModel.swift:24195ff`).
  - The **`hash_item_start` restore arm** follows bob's echoed `alias.key`, "`.` today,
    `\` from an older Bob" (`CapturePanelModel.swift:24815-24838`). Space restores `\ `,
    and Escape or Ctrl+[ restores `\`.
- **Fixtures and tests already pin both behaviors, labelled "older Bob".**
  - Fixtures: `capture-rewrite-sigil-alias-route-item-start{,-later}.json`,
    `capture-rewrite-backslash-alias-item-start{,-later}.json`,
    `capture-rewrite-alias-tip-route-item-start.json`, and
    `capture-rewrite-alias-tip-hash-item-start-backslash.json`.
  - The tk.2 acceptance covered "an older-bob `route_item_start` fixture still opening
    route completion with its escapes" and "an older-bob `\` `hash_item_start` fixture
    still restoring `\`".
- **Today's layout is the one with a gap on the Mac.**
  - The literal arm and the fast probe do not accept `@`. So wherever bob is at or after
    `76cb3515`, `\` `\` at an item start leaves `@\` instead of `\`. Widening those two
    guards was `bob-cli-ud.2`, which is now closed as superseded.
  - The mounted Mac docs still say a line-start `\` stays literal (`docs/keyboard.md:127`,
    `docs/task-pickers.md:95`), which contradicts bob master.

### 4. Prototype (applied in place, built, probed, then reverted)

The swap touches two files:

- **`rewrite.rs`**
  - The `\` arm calls `expand_item_start_hash_alias(.., "\\")`, then falls back to
    `expand_directive_alias`.
  - The `.` arm calls `expand_item_start_route_alias(.., ".")` where it calls the hash
    lane today.
  - `expand_item_start_route_alias` gains a `key: &str` parameter for its stamp.
- **`alias_tip.rs`**: `CANDIDATES` becomes `'@' → ["."]` and `'#' → ["/", "\\"]`.

That is 6 insertions and 5 deletions. Probing a debug build of the patch:

| Draft (caret at end unless noted)                      | Result                                       |
| ------------------------------------------------------ | -------------------------------------------- |
| `.`, `  .`, `\t.`, `.⏎- child` (caret 1)               | `@`, `route_item_start`, key `.`             |
| `Buy milk⏎⏎.`, `@@cash⏎⏎.`, `x⏎⏎.`                     | `@` (later items)                            |
| `\`, `  \`, `\⏎- child` (caret 1), `Buy milk⏎⏎\`, `@@cash⏎⏎\`, `x⏎⏎\` | `#`, `hash_item_start`, key `\`  |
| `Buy milk⏎.`, `Buy milk⏎\` (continuation lines)        | literal                                      |
| `.Buy milk`, `. Buy milk`, `\#fix`, `\ Buy` (caret 1)  | literal (key typed before title text)        |
| `\\`, `#\`, `@.`                                       | literal (the Mac arms handle the escapes)    |
| `Buy milk .` / `Buy milk @foo:bar .` / `Buy milk \` / `- \` | `@` / `&` / `%` / `%` (unchanged)       |
| `@eat.`, `x .`, `x⏎- .`, `- .`, `- [ ] .`              | `^`, `*`, `*`, literal, literal (unchanged)  |
| Typed `@` at an item start / typed `#` there           | tip `route_item_start ["."]` / `hash_item_start ["\\"]` |
| `Buy milk #` / `Buy milk @`                            | tip `hash_menu ["/"]` / `route_after_text ["."]` |

The patch was then tested with `cargo test --lib -- native::capture` and
`cargo test --test cli -- capture::`. Only these tests failed, and each one asserts the
current mapping:

- **Unit tests** (2433 passed, 6 failed):
  - `alias_tip::{item_start_at_teaches_backslash_not_dot, every_alias_id_has_a_stamped_forward_fixture, sigil_alias_tip_proves_each_positive_row}`
  - `rewrite::{rewrite_draft_expands_item_start_backslash_route_alias, rewrite_draft_expands_item_start_dot_hash_alias, rewrite_draft_keeps_record_field_values_literal}`.
    The last one ends with "item-start `.` → `#` still fires".
- **CLI tests** (2382 passed, 5 failed):
  - `capture::rewrite::{…expands_a_later_item_backslash_route_alias, …expands_an_item_start_backslash_route_alias, …expands_an_item_start_dot_hash_alias, …stamps_the_alias_on_forward_sigil_aliases, …tips_name_every_key_that_would_have_typed_the_sigil}`

## Critique of the request

**What the request gets right**

- The premise is correct. `.` is the `@` key in Bryan's hands (see the ledger).
- The `/` constraint is real. Grammar 42 tested giving `/` to `#` at an item start, and
  it was reverted within a day because `/` and `//` Go To matter more.
- `\` → `#` is a layout he has already used. The Mac still carries its full escape
  support.

**Caveats to state up front**

- **Frequency favors today's layout.** Item-start `#` (type leads such as `#fix Fix …`)
  is the more common item-start sigil, and B gives it the harder-to-reach key. This is
  acceptable because:
  1. both keys are unshifted, which is where most of the savings come from;
  2. an alias that types the wrong sigil costs an Undo plus a retype, which is more than
     a slightly longer reach;
  3. `#`'s current key isn't learned yet, so moving it is cheap.

  If the ledger still shows a high item-start `#` miss rate two weeks after landing,
  that is the signal to reopen (see the decision record below).
- **Churn.** This is the fifth item-start mapping in 17 days. Each change costs docs,
  Mac labels, tips, and retraining. The fix is the decision record, not refusing a
  correct change.
- **Literal-key escapes change, but only the way grammar 41 had them.**
  - A draft starting with a literal `.` (for example `.bashrc`) needs a fast `..`. A
    slow `..` leaves `@.`; Space, Escape, or Undo on the empty route list restores `.`.
  - A draft starting with `\#fix` is typed `\` `\` `#fix`.
- **It isn't a pure revert.** Grammar 41's item-start `.` → `@` was a branch inside
  `expand_dot_route_alias` with a looser guard: a `.` typed in front of " title" could
  still fire. Keep today's `expand_item_start_route_alias`. It requires the rest of the
  line to be empty and a `Route` field whose replacement is `(cursor, cursor)`. It runs
  before the routed/unrouted lanes, so both item-start lanes share one set of guards.

## Alternatives considered

| Option | Verdict | Why |
| --- | --- | --- |
| **A. Keep today's layout** (`.`→`#`, `\`→`@`) and land the superseded `bob-cli-ud.2` Mac escape | Reject | Splits both sigils by position. Needs Swift changes plus macOS CI just to make `\\` work. Fights the strongest habit in the ledger. Its only advantage is reach for the more frequent `#`. |
| **B. Proposed** (`.`→`@`, `\`→`#`) | **Adopt** | One key for `@`; mirrored slash keys for `#`. Zero Swift logic. A 6-line bob diff. A layout Bryan has already used. |
| C. `.`→`@` and no item-start `#` alias (before Nov 29) | Reject | Brings back Shift-3 for type leads, the most frequent item-start sigil. |
| D. `/`→`#` at an item start, Go To moved elsewhere (grammar 42) | Reject | Already tried and reverted within a day. |
| E. `,` (or another free key) for `#` at an item start | Reject | `,` means `+`; no mnemonic link to `#`. |
| F. `.` gives `@` where route completion opens and falls back to `#` elsewhere | Reject | Gives one key two meanings at item starts, decided by a completion probe Bryan can't see. The grammar-43 planning probe found that every item start where `@` opens route completion also opens the `#` type menu, so any fallback would cover only odd corners. |

## Recommendation

Adopt B as a small two-phase epic modelled on `bob-cli-tk` and `bob-cli-ud`, with the
adjustments below.

### Governing decisions to cite

- `decisions:mac-capture-is-a-thin-client`: bob alone decides both aliases. The Mac
  keeps keying on the echoed `alias.key`. bob lands first.
- `decisions:capture-sigils-say-where-what-how`: `@` still says where and a free `#`
  still names a type. Each alias fires only where bob's completion grammar opens
  `Route` or `TaskType`.
- `decisions:relation-equals-alias-and-flips` (precedent): aliases exist only while
  typing. `bob capture`, `capture-parse`, paste, and stdin keep the literal text.
- `decisions:q-and-ctrl-bracket-mirror-esc`: Escape and Ctrl+[ restore on the empty
  item-start type menu now restore `\`, through the existing arm.
- `decisions:capture-type-expansion-types-the-lead`: `\` `f` Tab types the lead.
- `decisions:capture-keystrokes-have-latency-budgets`: the lane is `capture-rewrite`.
  Cost is unchanged in kind: one lexical tokenize plus one `completion_field_at`, with
  no vault I/O. `bob-cli-ud.1` measured the item-start `\`→`@` rewrite at p50
  5.66 ms against 5.19 ms when it stayed literal. Bench `rewrite-alias` (draft `.`, now
  measuring `route_item_start`) and an item-start `\` draft, before and after.
- `decisions:bob-cli-releases-ride-a-daily-train`: don't touch `Cargo.toml` or
  `CHANGELOG.md`. **No `!`.** The JSON shape, the alias ids, and the `alias.key` echo
  are unchanged, and every shipped Mac handles both mappings. This follows the
  `9b8ab39c`, `0b5ea0fd`, and `76cb3515` precedent; `2cd09bff`'s `!` was for the Go To
  claim change. **No grammar bump**: this is a rewrite-only change, and the Mac gates
  nothing on aliases by revision (`CaptureGrammarGate.minimumRevision = 15`).
- `decisions:decision-rules-are-read-at-planning-time`.

### Phase 1: bob-cli (size small to medium)

1. **Rewrite and tips.** Apply the prototype swap described in
   [Prototype](#4-prototype-applied-in-place-built-probed-then-reverted)
   (`rewrite.rs:756-759`, `:791-795`, `:1865-1898`; `alias_tip.rs:174-176`). Then
   rewrite the doc comments that become stale:
   - `expand_sigil_alias` (`rewrite.rs:726-731`);
   - `expand_item_start_route_alias` and `expand_item_start_hash_alias` (they now name
     their keys `.` and `\`);
   - `expand_hash_alias`'s trailing `\` paragraph (`:1950-1952`);
   - `expand_directive_alias` (`:2071-2077`: "the item-start `#` alias is `\`" and "a
     line-start `\` types `#`");
   - `RewritePolicies`;
   - the `GRAMMAR_REVISION` comment in `capture_language/mod.rs:105-107`.

   Optionally make `item_start_alias_position_ok`'s doc say "key" instead of "`.`".
2. **Tests.** Flip the 11 tests listed above. Add both later-item vectors and the `.`
   idempotence check (rewriting `@` at cursor 1 returns no rule). Keep the existing
   literal vectors: `.Buy milk`, `. Buy milk`, `\#fix`, continuation lines, `\\`,
   templates, and no cursor.
3. **Help and docs.** Change only the claims that become false:
   - **`src/native/capture_rewrite.rs`**: lines 167, 202, and 310-311, plus the
     `-c 1 -- '\'` example that ud.1 added, which now returns `#`. Then run
     `just docs-gen` to regenerate `docs/reference/cli/capture-rewrite.md`.
   - **`docs/capture.md`**:
     - `:847`, the Type leads paragraph: "type `\` to open the menu".
     - `:7543`, the Records sentence: "`.` at an empty item start types `@`, so
       `.eat/` starts the route without Shift".
     - `:8146`, the grammar-43 note.
     - The Sigil alias and Typing tips paragraphs: `:10586`, `:10606`, `:10621`,
       `:10880`.
   - **`docs/reference/capture-syntax.md`**:
     - `:399` and `:1582-1584`;
     - the `#at-route` sentence and the `\#fix` editor note that ud.1 added (now:
       "type `\\#fix`, or Undo the `#`").
   - **`docs/reference/compatibility.md:73`**: the grammar-43 sentence "An empty
     task-item start's `.` types `#`" is now history. Say that alias keys are
     rewrite-only and point to the Sigil alias section.
   - Grep `docs/` and `src/` for `route_item_start`, "item start", `\eat/`, and
     "teaches '.'"/"teaches '\\'", outside the mounted `docs/reference/mac-capture/`.
4. **Memory**, through `/sase_memory_write`, as plan decisions:
   - **`glossary:capture-alias`**:
     - swap the two item-start bullets (`.` → `@` with `.eat/` → `@eat/`; `\` → `#`
       with type leads);
     - in the `\` → `%` bullet, "an empty item start types `#`";
     - in the escape list, the item-start `.` takes a fast `..` or a Space/Escape
       restore; a second `\` after the item-start `#` leaves one `\` (`\\#fix`);
     - the Space/Escape restore clause.

     Then run `sase memory init` and `just docs-gen`.
   - **A new decision record** (recommend default **yes**, unlike tk). Suggested
     keyword: `capture-item-start-aliases-follow-their-keys`.
     - **Claim:** at an empty capture-item start, `.` types `@` and `\` types `#`. `/`
       and `//` stay whole-draft Go To.
     - **Why:** `.` is the `@` key everywhere (ledger: 100–180 hits a week). `/`'s `#`
       meaning is blocked at a line start by Go To, and `\` is its mirror. The Mac
       already escapes both.
     - **Rejected:** the grammar-43 / `76cb3515` split (`bob-cli-tk`, `bob-cli-ud`),
       `\` Go To (`bob-cli-sz`), and no item-start `#` alias.
     - **Cost:** the more frequent item-start sigil (`#`, about 6:1 in W49) gets the
       farther key, and `\` means `#` at a line start but `%` mid-line.
     - **Reopens when:** the ledger shows `hash_item_start` misses at or above 30% two
       weeks after landing; Go To leaves `/`; or Bryan changes keyboard layout.
     - **Evidence:** the plan and this report.
5. **Bench and gates.** Run `scripts/dev/bench_capture` for `rewrite-alias` and
   `parse-plain` in both binary orders, and time an item-start `\` on both binaries.
   Run `just fmt` and `just docs-check`, then `just lint` and `just test` through
   `/sase_monitor`.
6. **Commit and close.**
   - Commit as `feat(capture): type @ from an item-start dot and # from an item-start
     backslash`. Put the bench table in the body, and say that `route_item_start`'s
     key returns to `.` and `hash_item_start`'s to `\`.
   - Close `bob-cli-ud` with `-R superseded`, naming the new epic.
     - `bob-cli-ud.1` stays closed as done. Its unrelated fixes stay: the restored
       grammar-41 `/` and `//` capture-parse help and the pandoc tempdir isolation.
     - `bob-cli-ud.2` is already closed as superseded.
     - `sase bead epic-symbols bob-cli-ud` is clean, and no `bob-cli-ud` agent is live.

### Phase 2: Mac Capture (size small; docs, comments, and labels; no logic)

1. **Docs** (mounted into bob's site):
   - `docs/typing-tips.md:35,37,55,59-60`, and rewrite the Compatibility table at
     `:94-97` (see the skew below);
   - `docs/keyboard.md:120` (`.` row), `:121` (`..`), `:127` (`\ or /`), `:133`
     (Escape / Ctrl-[);
   - `docs/capture-panel.md:275-289`;
   - `docs/protocol.md:251`;
   - `docs/task-pickers.md:95` ("a blank-draft `\` stays literal" becomes "types `#`").
2. **Comments and labels.**
   - `CaptureAliasTip.swift:20-24`: `route_item_start` is current, with key `.`.
     `hash_item_start` is `\` on current bob and `.` on grammar-43 bob up to
     `76cb3515`.
   - `CapturePanelModel.swift:24786-24788`, `:24815-24816`, and `:301`.
   - Rename the "older Bob" test labels and fixtures that now describe current bob.
   - Keep the `(".", "#")` opener and the `.`-keyed restore so that skew with
     grammar-43 bob still works.
3. **Fixtures.** Regenerate the item-start fixtures from a bob built at or after phase 1
   (`cargo run -- capture-rewrite …`) and confirm they match the existing "older Bob"
   ones byte for byte.
4. **Verify and land** per `AGENTS.md`: `just portable-check`, then `Scripts/macos-ci-check`
   through `/sase_monitor`, then watch the exact-SHA run. If only Markdown changes,
   CI should be trivial. Touching Swift comments or tests still means compiling before
   landing.

### Version skew after phase 1

| bob | Mac | Behavior |
| --- | --- | --- |
| B (new) | any Mac since tk.2 (`58b5cfd`), including today's | Everything works. Item-start `.` gives `@` with fast `..`, Space/Escape, Undo, and the tip. Item-start `\` gives `#` with `\\` at any speed, Space/Escape/Ctrl+[, Undo, and the tip. |
| `76cb3515` (today) | today's | `\` gives `@`, but `\\` leaves `@\` (no arm). `.` gives `#` with full escapes. This is the state to retire. |
| grammar 43 before `76cb3515` | any | `.` gives `#`; `\` stays literal. |
| grammar 41 | today's | Same as B, which is why the Mac needs no logic change. |

## Open questions for Bryan

1. **Decision record:** accept it this time? This report recommends yes, to stop the
   churn.
2. **Typing-tips ledger:** `hash_item_start` and `route_item_start` are both marked
   "fluent" with eight recent hits, so new-key tips stay hidden until misses pull the
   hit rate below 50%. Settings → Reset typing tips makes "Next time `\`" appear
   sooner, but it erases the usage history used above. A `defaults read` snapshot
   first would preserve it.
3. **Mac phase:** ship it as Markdown only, deferring the Swift comment and label
   cleanup? Comment edits still trigger the macOS compile rule.

## Sources

- **Code:**
  - bob-cli `src/native/capture_language/rewrite.rs`, `alias_tip.rs`, and
    `capture_rewrite.rs` at `76cb3515`;
  - grammar-41 `rewrite.rs` at `a5d1823b^`;
  - bob-mac-capture `Sources/BobMacCapture/CapturePanelModel.swift` and
    `Sources/CaptureCore/CaptureAliasTip.swift` at `afe398d`.
- **Commits:** `9b8ab39c`, `0b5ea0fd`, `a5d1823b`, `c4ae66b4`, `2cd09bff`, `76cb3515`;
  Mac `394b344`, `58b5cfd`.
- **Plans:**
  - `plan:202611/backslash_hash_item_start_alias.md` (`bob-cli-s0`);
  - `plan:202612/backslash_goto_slash_item_start.md` (`bob-cli-sz`);
  - `plan:202612/slash_goto_dot_hash_alias.md` (`bob-cli-tk`);
  - `plan:202612/backslash_item_start_route_alias.md` (`bob-cli-ud`).
- **Beads:** `bob-cli-ud`, `bob-cli-ud.1`, `bob-cli-ud.2`, `bob-cli-sz`, `bob-cli-tk`.
- **Planning chats:** `gh_bobs_org__bob_cli-ace_run-1jd__plan-261203_062403` (tk prompt)
  and `gh_bobs_org__bob_cli-ace_run-1jz__plan-261204_090247` (ud prompt).
- **Memory:** `glossary:capture-alias`, `decisions:bob-cli-releases-ride-a-daily-train`,
  and `decisions:capture-keystrokes-have-latency-budgets`.
- **Usage data:** the Bob Mac Capture typing-tips ledger
  (`defaults read org.bobs.bob-mac-capture org.bobs.bob-mac-capture.typing-tips`, read
  2026-12-04).
- **Prototype:** an in-place patch of `rewrite.rs` and `alias_tip.rs` (11 lines), a
  debug build, the probes above, `cargo test --lib -- native::capture`, and
  `cargo test --test cli -- capture::`. The patch was reverted, and the workspace is
  clean.
