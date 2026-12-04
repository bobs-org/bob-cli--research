# Restore `.` → `@` and `\` → `#` at an empty item start

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** Bryan recently made empty-item-start `\` expand to `@` and `.` expand to `#`, then judged that a mistake because `.` already aliases `@`. Should `.` keep aliasing `@` at item start, with `\` taking `#` because `/` is Go To? Critique the request, adjust it, and recommend how to implement the surviving design. Close epic `bob-cli-ud` as superseded by this work.
- **Evidence:** bob-cli `src/native/capture_language/{rewrite,alias_tip}.rs` at `76cb3515`; live `bob capture-rewrite --cursor` on workspace `cargo run` and installed `bob 0.6.0`; `docs/capture.md` Sigil alias; `docs/reference/{capture-syntax,glossary,compatibility}.md`; mounted Mac `docs/{keyboard,typing-tips,capture-panel}.md`; Mac `CapturePanelModel.swift` restore arms and `CaptureAliasTip.swift` lesson map; glossary `capture-alias`; plans `plan:202611/item_start_dot_route_alias.md`, `plan:202611/backslash_hash_item_start_alias.md`, `plan:202611/slash_hash_alias.md`, `plan:202612/slash_goto_dot_hash_alias.md`, `plan:202612/backslash_item_start_route_alias.md`; beads `bob-cli-ud`, `bob-cli-ud.1`, `bob-cli-ud.2`; commits `9b8ab39c`, `0b5ea0fd`, `a5d1823b`, `2cd09bff`, `76cb3515`; `decisions:capture-sigils-say-where-what-how`, `decisions:mac-capture-is-a-thin-client`, `decisions:relation-equals-alias-and-flips`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:capture-type-expansion-types-the-lead`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:decision-rules-are-read-at-planning-time`; `cli_rules.md`; `docs.md`.
- **Date of evidence:** 2026-12-04. bob-cli `origin/master` = `76cb3515` (grammar revision 43, rewrite-only `route_item_start` with key `\`). Installed `/home/bryan/.cargo/bin/bob` is `0.6.0` without that rewrite. Bob Mac Capture `origin/master` still documents grammar 43 (`.` → `#`, `\` literal at start). Epic `bob-cli-ud.2` is in progress.
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| How did the item-start keys move? | 500.523 × 942 px | 94.8% |
| Do unshifted keys stay in one sigil family? | 508.012 × 942 px | 94.8% |

## Recommendation

**Approve the request, as a restore of a mapping Bob already shipped, with four adjustments.**

The current item-start pair on bob-cli master is crossed:

| Position | `.` | `\` | `/` |
| --- | --- | --- | --- |
| Empty item start | `#` (`hash_item_start`) | `@` (`route_item_start`) | Go To Tasks (parse claim) |
| After body text | `@` (`route_after_text`) | `%` (`directive_menu`) | `#` (`hash_menu`) |

`.` already means `@` after a word (`Buy milk .` → `Buy milk @`). Using it for `#` at item start is the one place the where-key types a what-sigil. `\` then inherited `@` only because grammar 43 had already given `#` to `.` and left `\` free. That is the mistake.

The mapping to ship is the grammar 41 item-start pair, with grammar 43's `/` / `//` Go To kept:

| Position | `.` | `\` | `/` |
| --- | --- | --- | --- |
| Empty item start | `@` (`route_item_start`) | `#` (`hash_item_start`) | Go To Tasks |
| After body text | `@` (unchanged) | `%` (unchanged) | `#` (unchanged) |

That pair already landed as `9b8ab39c` (`.` → `@`, 2026-11-17) plus `0b5ea0fd` (`.` kept, `\` → `#`, 2026-11-29, epic `bob-cli-s0`). Grammar 43 (`2cd09bff`) stole `.` for `#` on the claim that item-start `@` was rare. `bob-cli-ud` (`76cb3515`) then hung `@` on the leftover `\`. This request undoes those two steps and returns to the last complete unshifted pair.

**Adjustments:**

1. **Treat this as a restore, not a new alias invention.** Keep alias ids `route_item_start` and `hash_item_start`. Swap only their keys. The wire ids name position and sigil, which is why `hash_item_start` survived the `/` → `.` key move in grammar 43.
2. **Keep `/` and `//` as Go To.** A whole-draft `/` is `task_goto` and `//` is `note_goto` (grammar 43, restoring grammar 41). `/` cannot be the item-start `#` alias. Grammar 42's `\` Go To lasted one day and is closed as superseded (`bob-cli-sz`).
3. **Keep item scope, not draft-only.** Empty item start includes later blank-line items in a bulk capture, matching `;` → `:` (`task_link_item`) and the accepted `scope = item` branch of both `bob-cli-tk` and `bob-cli-ud`.
4. **Stop `bob-cli-ud.2`.** The Mac phase widens the same-key literal arm so a second `\` restores `@` → `\`. That arm already accepts `\` → `#`. Restoring `hash_item_start` onto `\` reuses it. Do not teach the Mac that `\` types `@`.

Close `bob-cli-ud` as `superseded`. Implement the restore as a new bob-cli-then-Mac epic. No grammar revision bump and no `!`: this is rewrite-only, the same class as `9b8ab39c`, `0b5ea0fd`, and `76cb3515`.

![Grammar 41 paired dot with at and backslash with hash. Grammar 43 gave hash to dot. bob-cli-ud hung at on backslash. The proposal restores the grammar 41 pair.](item_start_capture_alias_keys__grk_assets/mapping_history.png)

**Caption.** Slash Go To is constant in grammar 41, grammar 43, bob-cli-ud, and the restore. The moving piece is which leftover unshifted key types `#` versus `@` at an empty item start.

## Critique of the request

The request is right about the inconsistency and slightly off about what "recently" changed.

**What actually moved.** `.` → `#` at item start is grammar 43 (`2cd09bff`, 2026-12-03, epic `bob-cli-tk` / `plan:202612/slash_goto_dot_hash_alias.md`). `\` → `@` at item start is `bob-cli-ud.1` (`76cb3515`, 2026-12-04). Installed `bob 0.6.0` still leaves a lone `\` literal. The Mac's mounted `docs/keyboard.md` still says a `\` at an empty item start stays literal so a draft can start with `\#fix`. Only workspace bob, from `cargo run`, rewrites `\` to `@` and teaches `keys: ["\\"]` on a typed `@`.

**The grammar 43 rationale is the thing being reversed.** That plan's proposed decision record said "Bryan wants `/` for task search and rarely uses `.` → `@` at an item start", named `bob-cli-s0` as a rejected `\` item-start alias, and accepted the cost "no item-start `@` alias". The toggle `memory_decision_record` defaulted to **false** (`provenance: not_asked`). No decisions-web strand currently locks `.` as the item-start `#` key. The mapping lives in code, docs, and the glossary strand only.

**`.` for `@` at item start is the original product intent.** `plan:202611/item_start_dot_route_alias.md` exists because a leading `.` previewed as an inbox task titled `.`. Record captures start `@eat/ramen_nagi`; the unshifted opener was `.`. Mac Capture still lists `route_item_start` with key `.` as "older Bob only" and still has `CaptureDotRouteAliasTests` for that path.

**`\` for `#` at item start is also already designed.** `plan:202611/backslash_hash_item_start_alias.md` (epic `bob-cli-s0`) put `#` on `\` because `/` is Go To at a line start, and because after-text `\` already types `%`. The s0 commit message calls the type menu "reachable from the same key that types `%` after body text." Type leads were `\` `f` Tab → `#fix Fix ▌` (`decisions:capture-type-expansion-types-the-lead`).

**The crossed mapping is worse than either consistent pair.** `decisions:capture-sigils-say-where-what-how` assigns `@` to where, `#` to what, `%` to how. `.` is already the where-family key after text (`@`), after a route (`^`), and once routed (`&`). Giving it `#` at item start puts a what-sigil on the where-key. Giving `\` `@` at item start then puts a where-sigil on the how-key. The user is noticing that mode error: they type `.` expecting `@` and get the type menu.

![Today the dot types hash at item start and at after text, while backslash types at at item start. The proposal keeps the dot on at and puts leftover item-start hash on backslash.](item_start_capture_alias_keys__grk_assets/family_alignment.png)

**Caption.** The red node is the crossed `@`: backslash types where at item start while the dot types where after text. The restore gives the dot `@` in both positions. Backslash keeps `%` after text and takes leftover `#` at item start because slash already owns Go To.

**`/` cannot take item-start `#`.** Probed: `bob capture-rewrite -c 1 -- '/'` is unchanged (`rule: None`); whole-draft `/` is `task_goto` and `//` is `note_goto`. Mid-line `/` still aliases `#` (`Buy milk /` → `Buy milk #`, `hash_menu`). That split is load-bearing and should stay.

## Live mapping (2026-12-04)

Workspace `cargo run --bin bob -- capture-rewrite --cursor` at `76cb3515`:

| Draft | Cursor | Result | Alias |
| --- | --- | --- | --- |
| `.` | 1 | `#` | `hash_item_start` key `.` |
| `\` | 1 | `@` | `route_item_start` key `\` |
| `@` | 1 | unchanged | tip `route_item_start` keys `["\\"]` |
| `#` | 1 | unchanged | tip `hash_item_start` keys `["."]` |
| `Buy milk .` | 10 | `Buy milk @` | `route_after_text` |
| `Buy milk \` | 10 | `Buy milk %` | `directive_menu` |
| `Buy milk /` | 10 | `Buy milk #` | `hash_menu` |
| `/` | 1 | unchanged | Go To, not an alias |
| `\Buy milk`, `\#fix` | 1 | unchanged | escape before title text |
| `- \` | 3 | `- %` | directive, line-start guard skipped because of `-` |
| `Buy milk\n\n.` | 11 | `Buy milk\n\n#` | later item, `hash_item_start` |

Installed `bob 0.6.0` matches the `.` / `/` / after-text rows and **leaves a lone `\` literal**. Mac master still documents that literal-`\` escape. Users have not been taught `\` → `@` on the shipping Mac.

## Why grammar 43 gave `#` to `.`

`plan:202612/slash_goto_dot_hash_alias.md` had a real job: put Go To back on `/` after grammar 42's one-day `\` Go To. `/` therefore could not keep `hash_item_start`. The planner then had to park `#` on some other unshifted key.

`.` was chosen because:

- Every item start where `.` → `@` fired was also an item start where a swapped `#` opened `task_type`, so dropping item-start `@` needed no fallback.
- Type leads wanted an easy opener: `.` `f` Tab on the home-row-adjacent period key.
- The plan claimed item-start `@` was rare.

That last claim is what this request retracts. Record-note capture (`@eat/…`) was the original reason `.` got `route_item_start`. Once `@` needed an unshifted item-start key again, hanging it on `\` (ud) preserved the grammar 43 type-lead opener and broke the where-family. The user now prefers the where-family over the one-day-old type-lead opener.

The type-lead cost is real and should be named in the new decision: the opener becomes `\` `f` Tab, which is s0's original gesture and a slightly worse reach than `.` `f` Tab on a US keyboard. If empty-draft *type* is the dominant first key, grammar 43 was right and this restore is wrong. Bryan's present request says empty-draft *route* is the key that should sit on `.`.

## Escapes that have to move with the keys

Aliases exist only while typing (`decisions:relation-equals-alias-and-flips`). `bob capture`, `capture-parse`, paste, and stdin keep the typed byte.

| Gesture | Today (ud / grammar 43) | Restore |
| --- | --- | --- |
| Fast `..` at item start | one literal `.` (type menu) so `.bashrc` works | one literal `.` (route list), same Mac opener `(".", "@")` already in `modifierAliasOpeners` |
| Space / Escape on the empty type menu | restore `. ` / `.` | restore `\ ` / `\` via `hashItemStartRestoreArm.key` (already reads bob's `alias.key`) |
| Second `\` at any speed | ud.2 would restore `@` → `\`; Mac has not landed this | restore `#` → `\`; `hashAliasLiteralArm` already accepts replacement `#` with trigger `\` |
| `\#fix` as a new draft | grammar 43: type `\` then `#fix` (literal `\` at start). ud: `\\#fix` | `\\#fix` (double-tap then `#fix`), which is s0's contract |
| Undo | restores the typed key | unchanged, native edit |

The `\#fix` cost is the honest price of putting any alias on item-start `\`. Grammar 43 made that draft easier by leaving `\` literal. The restore gives up that ease to get unshifted `#`.

## Mac Capture is already closer to the restore than to ud.2

`decisions:mac-capture-is-a-thin-client`: bob decides; the Mac applies one edit.

Observed on Mac `origin/master`:

- `hashItemStartRestoreArm` is created when `alias.id == hash_item_start` and `alias.key == triggeredCharacter`. It already works for `.` (Bob 43) and `\` (older Bob). Restoring `hash_item_start` key `\` needs no new arm.
- `hashAliasLiteralArm` is created when the replacement is `#` or `%` and the trigger is `\` or `/`. Restoring `\` → `#` hits this arm. ud.2's job is to also accept replacement `@`. That widening is the wrong direction.
- `modifierAliasOpeners` already includes `(".", "@")` and `(".", "#")`. Item-start `.` → `@` reuses the `@` opener (fast `..`, Space, Escape). The `#` opener remains for an older Bob that still answers `#` for `.`.
- `CaptureAliasLesson.routeItemStart` is still registered with host `.completionList`. The comment says "older Bob only". Flip that comment: current Bob types `@` from `.` again; Bob 43 typed `#`.
- `docs/typing-tips.md` compatibility row "41 or older \| this release" already describes the restore: item-start `.` gives `@`, item-start `\` gives `#`.

Bob lands first. The Mac phase is mostly fixtures, comments, docs, and tests. It is smaller than ud.2.

## Implementation sketch

New epic, two phases, bob-cli first. Governing decisions to cite: `decisions:mac-capture-is-a-thin-client`, `decisions:capture-sigils-say-where-what-how`, `decisions:relation-equals-alias-and-flips`, `decisions:capture-keystrokes-have-latency-budgets` (lane `capture-rewrite`, same lexical tokenize + `completion_field_at` cost as today), `decisions:capture-type-expansion-types-the-lead` (opener becomes `\`), `decisions:bob-cli-releases-ride-a-daily-train` (no Cargo.toml / CHANGELOG; no `!`), `decisions:decision-rules-are-read-at-planning-time`.

### Phase `bob_alias`

In `src/native/capture_language/rewrite.rs`:

- Parameterize `expand_item_start_route_alias` with `key` the way `expand_item_start_hash_alias` already takes `key`.
- `.` arm, after past-segment / Work Log star / block-id, call `expand_item_start_route_alias(..., ".")`. Remove the current `expand_item_start_hash_alias(..., ".")` call from this arm.
- `\` arm: `expand_item_start_hash_alias(..., "\\").or_else(|| expand_directive_alias(...))`. The two still cannot both match: directive alias refuses a line-start `\`.
- Stamp `RouteItemStart` with key `"."` and `HashItemStart` with key `"\\"`.
- `CANDIDATES` in `alias_tip.rs`: `'@'` → `&["."]`; `'#'` → `&["/", "\\"]`. A typed `@` at item start proves `route_item_start` keys `["."]`. A typed `#` at item start proves `hash_item_start` keys `["\\"]`. A typed `#` after `Buy milk ` still proves `hash_menu` keys `["/"]`.
- Help, `docs/capture.md` Sigil alias and Typing tips, `docs/reference/capture-syntax.md`, glossary `capture-alias` (`.` → `@` at item start; `\` → `#` at item start; `\` → `%` never at a line start because that start types `#`). `just docs-gen`. Docs name no bead IDs (`docs.md`).
- Tests: flip the vector table in `capture_language/tests/rewrite.rs`, `alias_tip.rs`, and `tests/cli/capture/rewrite.rs`. Pin `\eat/` → `@eat/` only after `.eat/` is the rewrite; pin `\` → `#`; pin later-item `.` → `@` and later-item `\` → `#`; pin `Buy milk .` / `Buy milk \` / `Buy milk /` / `- \` unchanged; pin `\#fix` and continuation-line `\` literal.
- Bench `scripts/dev/bench_capture` `rewrite-alias` (draft `.` now types `@`) plus a `\` item-start loop, both binary orders, against `76cb3515`. Budget: type/name menu keystroke ≤ 50 ms; no >20% p50 regression (`decisions:capture-keystrokes-have-latency-budgets`).
- Commit `feat(capture): type @ from an item-start dot and # from a backslash`.

No `GRAMMAR_REVISION` bump. `capture-parse` / `bob capture` stay on grammar 43: `/` and `//` Go To, literal `.` and `\`.

### Phase `mac_escape`

Depends on `bob_alias`. Open bob-mac-capture with `/sase_repo`.

- Do not land `bob-cli-ud.2`. Rebase onto current Mac master.
- Lesson comments: `routeItemStart` is current (key `.`); `hashItemStart` is current (key `\`), with Bob 43's `.` as the older-bob row.
- Keep `hashItemStartRestoreArm` keyed off `alias.key`. Cover Space / Escape / Ctrl+[ restoring `\`.
- Keep `hashAliasLiteralArm` on `#`/`%` from `\`/`/`. Do not add `@`.
- Fast `..` on item-start `.` → `@` through existing `(".", "@")`.
- Regenerate fixtures from the phase-1 bob. Rework `CaptureDotRouteAliasTests` (item-start `.` → `@` is current again) and `CaptureHashAliasTests` (item-start `\` → `#`, `hashItemStartRestoreArm?.key == "\\"`).
- Docs: `keyboard.md` `.` / `..` / `\ or /` rows; `capture-panel.md`; `typing-tips.md` lesson table and compatibility; the "A `\` at an empty item start stays literal" sentence becomes "types `#`; a second `\` leaves one literal, so `\\#fix` starts a draft with `\#fix`".
- Verify per Mac `AGENTS.md`: `just portable-check`, scratch typecheck on the Mac, `Scripts/macos-ci-check`, exact-SHA watch.
- Commit `feat(mac-capture): restore item-start dot-to-at and backslash-to-hash`.

### Decision record (write it this time)

Grammar 43 skipped this. The new plan should default `memory_decision_record` **true** and record:

- **Claim.** Go To owns whole-draft `/` and `//`. At an empty item start, `.` types `@` wherever route completion would open, and `\` types `#` wherever the type menu would open. After text, `.` still types `@`, `/` still types `#`, and `\` still types `%`.
- **Why.** `.` is the where-family key. Grammar 43's "rarely uses item-start `@`" did not hold. The crossed ud mapping put `@` on two keys and `#` on `.`.
- **Rejected.** Keep ud (`\` → `@`, `.` → `#`). Leave item-start `@` on Shift-2. Move Go To off `/` again. Invent a third key for `#`.
- **Cost.** Type-lead opener is `\` `f` Tab. `\#fix` needs a double-tap. Grammar 43 muscle memory for `.` → type menu is discarded after one day.
- **Reopens when.** Empty-draft type is measured as the dominant first key, or Bryan wants the type-lead opener back on `.`.

Glossary `capture-alias` is the only other memory note that must change.

## Alternatives rejected

| Alternative | Why it loses |
| --- | --- |
| Keep ud (`\` → `@`, `.` → `#`) | Crosses where and what. `.` means `@` after text and `#` at start. Mac has not learned it yet; do not teach it. |
| Grammar 43 original (`.` → `#`, no item-start `@`) | This is the state the user is leaving. Record routes go back to Shift-2. |
| Unshifted `@` on `.`, Shift-3 for `#`, `\` literal | Simplest `\#fix`. Drops unshifted type leads at the position s0 and grammar 43 both treated as important. Only take this if Bryan retracts "start using `\` for `#`". |
| Move Go To off `/` so `/` can be item-start `#` | Grammar 42. Reversed in a day. `research:202611/note_goto_double_slash` and the doubling idiom (`/` tasks, `//` notes) stay. |
| Draft-only aliases (`scope = draft`) | Later blank-line items would keep today's crossed keys. `;` and both recent epics chose item. |

## Closing `bob-cli-ud`

The epic's goal is "an unshifted `\` typed at an empty capture-item start becomes `@`". That goal is the crossed mapping. `bob-cli-ud.1` is closed `done` on bob-cli master. `bob-cli-ud.2` is in progress and would teach the Mac the same mapping.

Closing the parent with `-R superseded --force` is the right resolution: the Mac phase must not land, and a new epic owns the restore. `ud.1`'s commit stays on master until the restore commit replaces the keys; it is an intermediate SHA, not a destination.

## Residual risks

- **Type-lead reach.** `\` `f` Tab is worse than `.` `f` Tab. Name it in the decision's cost line.
- **One-day grammar 43 habit.** Anyone who already learned `.` opens the type menu will relearn. The Mac still documents that habit; the restore should ship before more days accrue.
- **Version skew.** New bob + today's Mac: `.` → `@` still opens the route list through the existing `@` opener; `\` → `#` already has the `#` literal arm. Older bob (grammar 43) + new Mac: `.` → `#` still restores through `alias.key`. Installed `0.6.0` + new Mac: `\` stays literal until the train picks up the restore.
- **Latency.** Same rewrite lane as today. Bench is mandatory; a budget miss blocks landing.

The request, after those adjustments, is the right design. Implement it as a restore of `route_item_start` key `.` and `hash_item_start` key `\`, keep `/` Go To, and supersede `bob-cli-ud` before the Mac learns the crossed pair.
