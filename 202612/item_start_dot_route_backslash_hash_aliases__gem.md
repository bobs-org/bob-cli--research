# Critique & Implementation Design: Item-Start `.` → `@` and `\` → `#` Capture Aliases

**Date:** 2026-12-04  
**Researcher:** `gem`  
**Request:** Critique reversing the recent `bob-cli-tk` / `bob-cli-ud` item-start alias assignments so `.` expands to `@` and `\` expands to `#` at capture item starts (keeping `/` and `//` for Go To), superseding epic `bead:bob-cli-ud`, and recommend the best implementation plan.  
**Scope:** `bob-cli` (`HEAD` `76cb3515`, grammar 43), `bob-mac-capture` (`HEAD` `afe398d`), epic beads `bob-cli-s0`, `bob-cli-sz`, `bob-cli-tk`, and `bob-cli-ud`, and governing architecture decisions.

**Governing decisions consulted:**
- `decisions:mac-capture-is-a-thin-client`
- `decisions:capture-sigils-say-where-what-how`
- `decisions:relation-equals-alias-and-flips`
- `decisions:capture-type-expansion-types-the-lead`
- `decisions:capture-keystrokes-have-latency-budgets`
- `decisions:q-and-ctrl-bracket-mirror-esc`
- `decisions:bob-cli-releases-ride-a-daily-train`
- `decisions:decision-rules-are-read-at-planning-time`

---

## 1. Executive Verdict

> **Verdict: Approve, with adjustments A1–A6.** Keeping `.` → `@` at item starts and moving `#` back to `\` at item starts is the right design. It eliminates an unnecessary 2×2 key crossing, restores a single universal unshifted key for `@` everywhere, pairs the two slash keys (`/` mid-line, `\` item-start) for `#`, and returns to the exact mapping already designed and shipped in `bob-cli-s0` five days ago.

Three findings from code and git history make this decision unusually clean and low-risk:

1. **You already designed, shipped, and validated this exact mapping in `bob-cli-s0` (Nov 29–30).** The current crossed state (`\` → `@`, `.` → `#`) did not come from rejecting `bob-cli-s0`; it happened by path-dependence across three rapid follow-up epics (`bob-cli-sz` → `bob-cli-tk` → `bob-cli-ud`).
2. **Current `bob-mac-capture` `origin/master` (`afe398d`) already supports `.` → `@` and `\` → `#` at runtime.** Because `bob-cli-tk.2` (`58b5cfd`) generalized `hashItemStartRestoreArm` to echo Bob's `alias.key`, kept `\` → `#` in `hashAliasLiteralArm` and `HashAliasProbe`, kept `(".", "@")` in `modifierAliasOpeners` and `applyEqualsProbeRewrite`, and kept both `route_item_start` and `hash_item_start` in `CaptureAliasLesson.all`, an unmodified Mac binary already runs the restored mapping with near-zero version skew. The in-progress Swift work in `bob-cli-ud.2` (widening `hashAliasLiteralArm` to `@`) becomes completely unnecessary.
3. **Two sharp implementation traps must be avoided:** (a) do **not** `git revert 76cb3515` wholesale — that commit also contains an unrelated pandoc test-flake fix in `src/native/highlights_ref/callouts.rs` (`bob-cli-u1`); and (b) `bob-cli-ud.2` is currently `IN_PROGRESS`, so check whether it has landed on `bob-mac-capture` before closing `bob-cli-ud.2` and `bob-cli-ud` as `superseded`.

---

## 2. How the Crossed Mapping Happened (Five-Day Audit)

Tracing `src/native/capture_language/rewrite.rs`, `bob-mac-capture`, and the four beads reveals why the current mapping feels wrong:

| Stage (Date) | Epic / Commits | Blank `/` | Item-start `.` | Item-start `\` | Mid-line `.` | Mid-line `/` | Mid-line `\` | Why it changed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **0. Pre-Nov 29** (grammar ≤40) | Pre-`0b5ea0fd` / pre-`f3f21d6` | Go To (`/`, `//`) | `@` (`route_item_start`) | App-local Go To (`\`→`/`) | `@` / `&` | `#` | `%` | Needed an unshifted item-start `#` opener for type leads (`#fix Fix ▌`). |
| **1. Nov 29–30** (grammar 40–41) | **`bob-cli-s0`** (`0b5ea0fd`; Mac `f3f21d6`, `d2dbeee`) | Go To (`/`, `//`) | **`@`** (`route_item_start`) | **`#`** (`hash_item_start`) | `@` / `&` | `#` | `%` | Retired Mac's app-local `\` Go To so `\` could type `#` at empty item starts. **Exact mapping proposed now.** |
| **2. Dec 2** (grammar 42) | **`bob-cli-sz`** (`a5d1823b`; Mac `sz.2` never landed) | `#` (`hash_item_start`) | `@` (`route_item_start`) | Go To (`\`, `\\`) | `@` / `&` | `#` | `%` | Experimented with moving Go To to `\`/`\\` so `/` could be `#` everywhere and `Command-\` then `\` searched tasks. |
| **3. Dec 3** (grammar 43) | **`bob-cli-tk`** (`2cd09bff`; Mac `58b5cfd`) | Go To (`/`, `//`) | **`#`** (`hash_item_start`) | literal | `@` / `&` | `#` | `%` | Reversed `bob-cli-sz` back to `/` Go To, but assigned item-start `#` to `.` and retired `route_item_start`. |
| **4. Dec 4** (grammar 43 + `ud.1`) | **`bob-cli-ud`** (`76cb3515` landed; `ud.2` `IN_PROGRESS`) | Go To (`/`, `//`) | **`#`** (`hash_item_start`) | **`@`** (`route_item_start`) | `@` / `&` | `#` | `%` | Missed unshifted item-start `@` (e.g. record routes `@eat/ramen_nagi`), so `\` took `@` while `.` stayed `#`. |
| **5. Proposed** | Supersedes `bob-cli-ud` | Go To (`/`, `//`) | **`@`** (`route_item_start`) | **`#`** (`hash_item_start`) | `@` / `&` | `#` | `%` | Uncrosses the swap by returning directly to Stage 1 (`bob-cli-s0`). |

**Key takeaway:** Bryan never rejected Stage 1 (`bob-cli-s0`) on its own merits. The crossed mapping in Stage 4 emerged purely as a path-dependent byproduct of trying `\` Go To (`sz`), rolling Go To back while grabbing `.` for `#` (`tk`), and then discovering within 24 hours that an unshifted item-start `@` is still essential (`ud`).

---

## 3. Critique of the Request & Alternatives Analysis

### 3.1 Why the Current Crossed Mapping (`bob-cli-ud`) Fails Structurally

```mermaid
---
title: "Item-start alias mapping: crossed (bob-cli-ud) vs aligned (proposed)"
accTitle: "Comparison of current crossed item-start capture aliases and proposed aligned aliases"
accDescr: "Top subgraph shows bob-cli-ud where dot maps to hash at item start and at-sign after text, while backslash maps to at-sign at item start and percent after text. Bottom subgraph shows the proposed bob-cli-s0 mapping where dot maps to at-sign everywhere and backslash pairs with slash for hash at item start."
config:
  layout: dagre
  flowchart:
    rankSpacing: 34
    nodeSpacing: 20
    wrappingWidth: 220
    subGraphTitleMargin:
      top: 8
      bottom: 14
---
flowchart TD
  subgraph NOW["Current (bob-cli-ud) — crossed"]
    direction LR
    NK1["`**Key .**<br/>dot`"]
    NK2["`**Key /**`"]
    NK3["`**Key \\**<br/>backslash`"]
    NS1["`**@ route**<br/>where`"]
    NS2["`**# type**<br/>what`"]
    NS3["`**% directive**<br/>how`"]
    NK1 -->|"after text"| NS1
    NK1 -.->|"item start"| NS2
    NK2 -->|"after text"| NS2
    NK3 -.->|"item start"| NS1
    NK3 -->|"after text"| NS3
  end
  subgraph PROP["Proposed (bob-cli-s0) — aligned"]
    direction LR
    PK1["`**Key .**<br/>dot`"]
    PK2["`**Key /**`"]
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

*Figure 1. Restoring `.` → `@` and `\` → `#` at empty item starts keeps `.` as `@` in every position and pairs the two slash keys (`/` mid-line, `\` item-start) for `#`, eliminating the crossed 2×2 key swap that splits both `@` and `#` across unrelated keys. (Verified render via `@mermaid-js/mermaid-cli@12.0.0`: 629.2 × 857 px, 100.0% PDF fit scale.)*

Concrete defects of the current `bob-cli-ud` mapping:

1. **Position-dependent inversion on the highest-frequency key.** Every other `.` alias stays inside the destination/reference family (`@` route, `^` block ID / move, `&` dependency, `*` Work Log star, `~` past segment). Making `.` jump to `#` (task type) solely at column 0 — while moving `@` onto `\` solely at column 0 — breaks the `decisions:capture-sigils-say-where-what-how` mental model (`@` where, `#` what, `%` how).
2. **Splits two sigils across unrelated keys instead of one sigil across paired keys.**
   - Under `bob-cli-ud`: `@` splits across `.` and `\` (`CANDIDATES` has `('@', &[".", "\\"])`), **and** `#` splits across `/` and `.` (`('#', &["/", "."])`).
   - Under the proposed mapping: `@` uses **one** key (`.`) everywhere (`('@', &["."])`); `#` uses `/` everywhere except empty item starts (where `/` is Go To), falling back to its visual twin `\` (`('#', &["/", "\\"])`); `%` uses `\` after text / on bullets (where `\` never competes with empty item starts because `expand_directive_alias` explicitly refuses line-start `\`).
3. **Asymmetric escape contracts.** Under `bob-cli-ud`, item-start `\` → `@` had no Space or Escape restore (per `plan:202612/backslash_item_start_route_alias.md` Out of scope), whereas mid-line `.` → `@` has Space → `. `, Escape → `.`, and fast `..` → `.`. Restoring `.` → `@` at item start gives `@` one identical escape contract everywhere, while `\` → `#` gets **both** any-speed `\\` → `\` (`\\#fix` → `\#fix`) **and** Space/Escape/`Ctrl-[` restore on the empty type menu via `hashItemStartRestoreArm`.
4. **Better ergonomics for both primary item-start workflows.**
   - **Record & route-first captures:** `.eat/ramen_nagi` uses home-row-adjacent `.` (no pinky stretch to `\` before typing `e-a-t-/`), and naturally flows into `.` / `;` / `,` block-ID and parent suffixes.
   - **Type-lead captures (`decisions:capture-type-expansion-types-the-lead`):** Opening Capture with `Command-\` already places the right pinky on `\`; tapping `\` then `f` (`#fix Fix ▌`) is a zero-reposition same-finger roll — the exact reason `bob-cli-s0` chose `\` for `#`.

### 3.2 Honest Critique: Real Costs of `.` → `@` and `\` → `#`

To be fair, the proposed mapping is not cost-free. Four real trade-offs must be accepted with eyes open:

1. **`\` still has two roles by position** (`#` at empty item start, `%` after text / on `- \`). This is strictly cleaner than `bob-cli-ud` (where BOTH `.` and `\` crossed across families), because `expand_directive_alias` (`rewrite.rs:2086–2092`) already refuses any line-start `\`, so the two roles never overlap and `%` is naturally typed after text or a bullet marker.
2. **Pinky reach when opening Capture without `Command-\`.** When Capture is opened via `Control-Shift-Command-I` or when starting a second item in a bulk draft, `\` is a longer right-pinky reach than `.` for `#fix`. That is the necessary price of preserving `.` for `@` and `/` for Go To.
3. **Literal `\#fix` at an empty draft start takes `\\#fix` (or Undo).** Because `\` at an empty item start expands to `#`, typing a literal hash escape at byte 0 requires pressing `\` twice (`\\#fix` → `\#fix`, at any speed) or pressing Undo after `#`. Note that `bob-cli-ud` already pays this exact same `\\#fix` cost, and `\` typed *in front of* existing `#fix` stays literal because of the empty-line suffix guard.
4. **Literal dot-prefixed drafts (`.bashrc`, `.env`, `...`) require fast `..` (≤ 350 ms) or Escape/Undo.** Again, this cost is identical to `bob-cli-tk` and `bob-cli-ud` (which already alias item-start `.`), and identical to pre-`tk` grammar 41.

### 3.3 Evaluation of Every Credible Alternative at Empty Item Starts

An empty capture item start has finite unshifted punctuation real estate. Checking every unshifted punctuation key in `src/native/capture_language/rewrite.rs` and `completion.rs` confirms how constrained the slot really is:

- `/` — **Taken** by Go To · Tasks (`//` Go To Notes).
- `;` — **Taken** by `task_link_item` (`;` → `:` Task Link picker).
- `,` — **Taken** by `parent_task` (`,` → `+` whole-item Parent Task picker; verified at `docs/capture.md:10637` and `tests/rewrite.rs:1743`).
- `=` — **Taken** by real grammar (Pomodoro start).
- `-` — **Taken** by real grammar (bullets, checkboxes, `--` session shift).
- `[` / `(` — **Taken** by `[[` wikilink and `((` task wikilink.
- `'` / `` ` `` — Unusable (frequent literal prose / inline code starts).

Comparing the remaining credible designs:

| Option | Blank `/` | Item-start `@` | Item-start `#` | Assessment |
| --- | --- | --- | --- | --- |
| **A. Proposed (`bob-cli-s0` restored)** | Go To | `.` | `\` | **Recommended.** Uncrossed; `@` = `.` everywhere; `#` = `/` mid-line + `\` item-start; `Command-\` then `\` flows into type leads; Mac `afe398d` already supports it at runtime. |
| **B. Keep `bob-cli-ud`** | Go To | `\` | `.` | **Rejected.** Crosses `.` and `\` across `@`/`#`; splits both sigils across unrelated keys; requires finishing `bob-cli-ud.2` in Swift; drops Space/Escape restore on item-start `@`. |
| **C. Put `#` on `]`, keep `.` → `@` and `\` literal** | Go To | `.` | `]` | **Rejected.** `]` has no visual link to `#`, collides mentally with `Command-]` (Bob Refs hotkey), keeps right-pinky reach, and would require brand-new probe/arm/fixture plumbing in `bob-mac-capture`. |
| **D. Move Go To off `/` (`bob-cli-sz` revisit)** | `#` | `.` | `/` | **Rejected.** Already tried and rolled back in `bob-cli-tk`; breaks universal `/` = search muscle memory and requires a breaking grammar bump across both repos. |
| **E. Drop item-start `@` or item-start `#`** | Go To | none or `.` | `.` or none | **Rejected.** Dropping item-start `@` (`bob-cli-tk`) failed within 24 h due to `@eat/` record routes; dropping item-start `#` undermines one-key type leads (`decisions:capture-type-expansion-types-the-lead`). |

**Result:** Option A strictly dominates every credible alternative.

---

## 4. Adjustments & Subtle Traps (A1–A6)

Approving Option A should include six concrete adjustments discovered from the codebase:

### A1. Decide `. Buy milk` (cursor 1) vs. Empty-Line-Only for Item-Start `.` → `@`

There is a subtle behavioral difference between how pre-`tk` (`bob-cli-s0`, grammar 41) implemented item-start `.` → `@` and how `bob-cli-ud.1` implemented item-start `\` → `@`:

- **Pre-`tk` (`2cd09bff^:src/native/capture_language/rewrite.rs:988–1018`):** `expand_dot_route_alias` checked `spaced_alias_position_ok || item_start_alias_position_ok` plus `token.end == cursor` (no empty-suffix guard). That meant:
  - `.` → `@`, `  .` → `  @`, `Buy milk\n\n.` → `Buy milk\n\n@`, `@@cash\n.` → `@@cash\n@`, `.\n- child` → `@\n- child` all expanded; **and**
  - `. Buy milk` (cursor 1, space after `.`) **also** expanded to `@ Buy milk` (letting you prepend a route to an existing line separated by a space), while `.Buy milk` (glued) stayed literal.
  - Note one edge case if restoring pre-`tk` verbatim: on an already-routed line `. Buy milk @cash` (cursor 1), `alias_item_is_routed` returns `true`, `expand_dot_dependency_alias` returns `None` (requires `spaced_alias_position_ok`), and the fallback `.or_else(|| expand_dot_route_alias(..))` still fires because `completion_marker_index` (`completion.rs:3481–3486`) selects leading token 0 (`@`). Guarding item-start `.` → `@` with `!alias_item_is_routed` prevents suggesting a duplicate route on an already-routed line.
- **Empty-line-only (like `expand_item_start_hash_alias`):** Checks `suffix.bytes().all(|b| b == b' ' || b == b'\t')` so `. Buy milk` stays literal.

**Recommendation:**
- For **`\` → `#` (`expand_item_start_hash_alias`)**, **strictly keep the empty-line suffix guard** (spaces/tabs only after caret) so `\ Buy milk`, `\foo`, and `\#fix` before existing text never lose their literal escape.
- For **`.` → `@`**, either:
  - **Preferred:** Fold item-start `.` back into `expand_dot_route_alias` (restoring pre-`tk` grammar 41's `. Buy milk` → `@ Buy milk` affordance, while keeping `.Buy milk` literal, **plus** suppressing item-start `.` → `@` when `alias_item_is_routed` is already true so `. Buy milk @cash` doesn't add a second route). Note that `CapturePanelModel.swift:5360–5386` (`allBlank`) only inspects bytes *before* the caret, so fast `..` already works on `. Buy milk` too.
  - **Simpler alternative:** Keep an empty-line suffix guard on both `.` → `@` and `\` → `#` so every doc sentence reads symmetrically ("at an empty item start"). Worth surfacing as a 1-line decision in `/sase_plan`.

### A2. Fix `Ctrl-[` Parity for `.` → `@` Opener Restore in `bob-mac-capture`

Code inspection uncovered an asymmetry in `bob-mac-capture` (`afe398d`):

- `hashItemStartOpenerRestoreCommand` (`CaptureKeyCommandRouter.swift:1849–1877`) handles `Escape`, **`Ctrl-[`**, and `Space` — honoring `decisions:q-and-ctrl-bracket-mirror-esc`.
- `relationEqualsOpenerRestoreCommand` (`CaptureKeyCommandRouter.swift:1816–1847`) and the modifier-alias arm filter (`CapturePanelController.swift:3705–3715`) check **only** `event.keyCode == KeyCode.escape` (53) and `event.characters == " "` — they omit `KeyCode.leftBracket` with `modifiers == .control`.

As a result, pressing `Ctrl-[` on the empty route list opened by item-start `.` → `@` clears `equalsGestureArm` and dismisses completion *without* restoring `.` (leaving `@` in the editor), unlike `Escape`, which restores `.`.

**Recommendation:** Add `Ctrl-[` (`event.keyCode == KeyCode.leftBracket && ordinaryModifiers == .control`) to `relationEqualsOpenerRestoreCommand` and `CapturePanelController.swift:3710` (requiring empty modifiers for Space/Escape and `.control` for `[`) so `.` → `@` (and the other modifier openers `=`, spaced `.`, `;`) mirror `Escape` per `decisions:q-and-ctrl-bracket-mirror-esc`.

### A3. Keep Per-Item Scope (`scope = item`), Including `@@cash\n.` and `@@cash\n\`

Consistent with Bryan's prior reviewer decisions on `bob-cli-s0`, `bob-cli-tk`, and `bob-cli-ud`, both item-start aliases must fire on **every** item start (`lines[0]` of any capture item, including after blank lines, after a `@@route` declaration line such as `@@cash\n.` and `@@cash\n\`, and after `x\n\n`), not only byte 0 of the draft. Note that `bob-cli-ud.1` tested `@@cash\n\n\\` while `bob-cli-tk.1` tested `@@cash\n.`; test **both** single-newline `@@cash\n` and blank-line `@@cash\n\n` for both keys.

### A4. Do Not Bump `GRAMMAR_REVISION` (Keep 43), Do Mark `bob-cli` Commit `!`

- **Keep `GRAMMAR_REVISION = 43`** (`src/native/capture_language/mod.rs:109`). `GRAMMAR_REVISION` versions `capture-parse`, `capture-complete`, and `bob capture` syntax; none of those change here (`/` and `//` stay Go To, `\#fix` stays escape, `@` and `#` are unchanged). This matches `bob-cli-s0.1` (`0b5ea0fd`) and `bob-cli-ud.1` (`76cb3515`), neither of which bumped the revision. Update the grammar-43 summary prose in `docs/capture.md:8146` and `docs/reference/compatibility.md:70–74` so they no longer describe `.` → `#` / `\` → `@` as current behavior.
- **Mark the `bob-cli` commit `feat(capture)!:`** per `decisions:bob-cli-releases-ride-a-daily-train`. Unlike additive-only `s0.1` and `ud.1` (which turned previously literal keys into aliases), this commit changes the JSON output of two existing `capture-rewrite --cursor` inputs on `master` (`.` flips `#` → `@` and `\` flips `@` → `#`). (Note: the latest release tag `v0.6.0` at `c833be00` on 2026-11-22 predates `s0`, `sz`, `tk`, and `ud`, so no tagged release ever shipped grammar 42 or 43 yet; `!` still accurately flags the `master` CLI/JSON contract change for the next daily train.)
- **Keep `bob-mac-capture` commit non-breaking** (`feat(mac-capture):` or `chore(mac-capture):`), provided A5 keeps backward compatibility for grammar-43 Bob.

### A5. Critical Implementation & Operational Safety Traps

1. **Do NOT blindly `git revert 76cb3515` on `bob-cli`.** Commit `76cb3515` (`bob-cli-ud.1`) also fixed a parallel-test race (`bob-cli-u1`) by isolating `src/native/highlights_ref/callouts.rs` onto `tempfile::tempdir()` (21 lines). Reverting `76cb3515` wholesale would re-introduce that CI flake. Edit only the capture rewrite, `alias_tip`, CLI help, docs, glossary, and capture test files.
2. **Supersede `bob-cli-ud` cleanly (`bob-cli-ud.2` is `IN_PROGRESS`).**
   - `bob-cli-ud.1` is already `CLOSED` (`done`) — leave it closed.
   - `bob-cli-ud.2` (`Assignee: bob-cli-ud.2`) and `bob-cli-ud` (`Assignee: bob-cli-ud.land`) are currently `IN_PROGRESS`. As of this research, `bob-mac-capture` `origin/master` is `afe398d` (no `ud.2` commit has landed yet).
   - At plan/implementation time, verify whether `bob-cli-ud.2` has landed on `bob-mac-capture`:
     - If **not landed**: close `bob-cli-ud.2` first with `sase bead close bob-cli-ud.2 -R superseded --reason "Superseded by <new-epic>; item-start \\ returns to # and . returns to @"`, then close `bob-cli-ud` with `-R superseded` (closing never cascades in `sase bead`).
     - If **already landed**: revert `ud.2`'s widening of `hashAliasLiteralArm` and `HashAliasProbe` to accept `@` inside Phase 2 of the new epic before closing `bob-cli-ud` as `superseded`.
3. **Preserve backward compatibility in `bob-mac-capture`.** Keep `(".", "#")` in `modifierAliasOpeners` (`CapturePanelModel.swift:24793`) and `"#"` in `expectedSigils` for `"."` (`CapturePanelModel.swift:24392`). Because Bob alone decides which sigil `.` expands to (`decisions:mac-capture-is-a-thin-client`), keeping `(".", "#")` costs zero runtime overhead and guarantees zero breakage if the Mac app ever talks to a grammar-43 `bob` (`2cd09bff`..`76cb3515^`).

### A6. Bench, Typing-Tips Ledger, Glossary, and Anti-Oscillation Decision Record

- **Benchmark (`decisions:capture-keystrokes-have-latency-budgets`):** `scripts/dev/bench_capture:143` already uses `REWRITE_DRAFT = "."`, which will benchmark `route_item_start` after this change (same pure-lexical tokenize + `completion_field_at` path, zero vault I/O). Bench both `.` and `\` in A/B release builds on athena (both should hold ~5–6 ms p50/p95, well inside the 50 ms Mac keystroke budget).
- **Typing-tips ledger awareness:** `AliasTipLedger` (`CaptureAliasTip.swift:340–399`) persists fluency state by `lesson.id` (`route_item_start`, `hash_item_start`), not by key. Returning to `bob-cli-s0`'s keys aligns those IDs with Bryan's pre-`tk` history; if `hash_item_start` entered fluency during Dec 3–4 under `.`, `Next time \` for `#` will stay quiet until 2+ misses drop recent hit rate below 50% (or Settings → Typing Tips → Reset typing tips is clicked).
- **Memory & anti-oscillation recommendation:**
  1. Update `sase/memory/glossary/capture-alias.md` via `/sase_memory_write`, run `sase memory init`, and run `just docs-gen` (which regenerates `docs/reference/glossary.md`).
  2. **Recommended:** Author a short accepted decision record (e.g. `sase/memory/decisions/item-start-capture-aliases.md`) via `/sase_memory_write` recording the three-way empty-item-start assignment (`/` → Go To, `.` → `@`, `\` → `#`), why the four rejected alternatives lost, and what would reopen it. Four epics in six days (`s0` → `sz` → `tk` → `ud` → this work) happened largely because no decision record anchored this assignment at planning time (`decisions:decision-rules-are-read-at-planning-time`).

---

## 5. Recommended Implementation Blueprint

Follow `decisions:mac-capture-is-a-thin-client`: land `bob-cli` first (Phase 1), then update `bob-mac-capture` (Phase 2). Because `bob-mac-capture` `afe398d` already handles the restored aliases at runtime, there is no broken window between Phase 1 and Phase 2!

### 5.1 Complete Behavior Contract

| Draft | Cursor | `capture-rewrite` Result | `alias` Stamp | Tip on Typed Sigil |
| --- | --- | --- | --- | --- |
| `.` | 1 | `@` | `{route_item_start, ".", "@"}` (`at an item start`) | `@` at 1 → `route_item_start`, `keys: ["."]` |
| `  .` / `\t.` | 3 / 2 | `  @` / `\t@` | `route_item_start` | same |
| `Buy milk\n\n.` | 11 | `Buy milk\n\n@` | `route_item_start` | `Buy milk\n\n@` → `keys: ["."]` |
| `@@cash\n.` / `@@cash\n\n.` | end | `@@cash\n@` / `@@cash\n\n@` | `route_item_start` | — |
| `x\n\n.` | 4 | `x\n\n@` | `route_item_start` | — |
| `.\n- child` / `.  ` | 1 | `@\n- child` / `@  ` | `route_item_start` | — |
| `. Buy milk` | 1 | `@ Buy milk` (if A1 pre-`tk`) or unchanged (if A1 empty-only) | `route_item_start` / none | matches forward rule |
| `.Buy milk` / `Parent\n.` / `..` | 1 / 8 / 2 | unchanged | none | none |
| `\` | 1 | `#` | `{hash_item_start, "\\", "#"}` (`at an item start`) | `#` at 1 → `hash_item_start`, `keys: ["\\"]` |
| `  \` / `\t\` | 3 / 2 | `  #` / `\t#` | `hash_item_start` | same |
| `Buy milk\n\n\` | 11 | `Buy milk\n\n#` | `hash_item_start` | `Buy milk\n\n#` → `keys: ["\\"]` |
| `@@cash\n\` / `@@cash\n\n\` | end | `@@cash\n#` / `@@cash\n\n#` | `hash_item_start` | — |
| `x\n\n\` | 4 | `x\n\n#` | `hash_item_start` | — |
| `\\\n- child` / `\  ` | 1 | `#\n- child` / `#  ` | `hash_item_start` | — |
| `\ Buy milk` / `\Buy milk` / `\#fix` | 1 | unchanged (literal escape) | none | none |
| `Buy milk\n\` / `\\` | 10 / 2 | unchanged | none | none |
| `Buy milk .` / `Buy milk @foo:bar .` | end | `Buy milk @` / `Buy milk @foo:bar &` | `route_after_text` / `dependency` | unchanged |
| `Buy milk /` / `- /` (notebook) | end | `Buy milk #` / `- #` | `hash_menu` | unchanged |
| `Buy milk \` / `- \` | end | `Buy milk %` / `- %` | `directive_menu` | unchanged |
| `/` / `//` / `Buy milk\n\n/` | end | unchanged (Go To / literal) | none | none |
| Template draft / no `--cursor` | — | unchanged | none | none |

### 5.2 Phase 1: `bob-cli`

1. **Rewrite logic (`src/native/capture_language/rewrite.rs`):**
   - In `expand_sigil_alias`:
     - `\` arm: `expand_item_start_hash_alias(raw_text, start, cursor, "\\").or_else(|| expand_directive_alias(raw_text, start, cursor))`.
     - `.` arm: remove `expand_item_start_hash_alias(raw_text, start, cursor, ".")`; handle item-start `.` → `@` via either `expand_dot_route_alias` (with `!alias_item_is_routed` guard per A1) or `expand_item_start_route_alias(raw_text, start, cursor, ".")` depending on the A1 decision.
   - Update `AliasStamp` in `expand_item_start_route_alias` / `expand_dot_route_alias` to key `"."`, and in `expand_item_start_hash_alias` to key `"\\"`.
   - Confirm zero vault I/O is added: none of the four preflights in `src/native/capture_rewrite.rs` (`req_marker_…`, `drawer_marker_…`, `bullet_sigil_…`, `slash_route_…`) trigger for item-start `.` or `\`.
   - Refresh stale doc comments in `rewrite.rs` (`RewritePolicies`, `expand_sigil_alias`, `expand_dot_route_alias`, `expand_item_start_hash_alias`, `expand_hash_alias`, `expand_directive_alias`).
   - **Leave `src/native/highlights_ref/callouts.rs` untouched** (do not revert `76cb3515`!).
2. **Alias IDs & typing tips (`src/native/capture_language/alias_tip.rs`):**
   - Update doc comments on `RouteItemStart` (`"." -> "@"` at an item start) and `HashItemStart` (`"\\" -> "#"` at an empty item start). Both stay `tipped() == true`.
   - Update `CANDIDATES`:
     - `('@', &["."])` (drop `"\\"`)
     - `('#', &["/", "\\"])` (replace `"."` with `"\\"`)
3. **CLI help (`src/native/capture_rewrite.rs`, `src/native/capture_parse.rs`):**
   - `capture_rewrite.rs`: update Sigil alias paragraph (`:`165–207`), Typing tips paragraph (`:`298–313`), and CLI examples (`-c 1 -- '.'` → `@`, `-c 1 -- '\'` → `#`).
   - `capture_parse.rs`: update line `218` (`At an empty task-item start, '.' types '@', '\\' types '#'; '/' is not an item-start alias.`).
4. **Docs (`docs/capture.md`, `docs/reference/capture-syntax.md`, `docs/reference/compatibility.md`):**
   - `docs/capture.md`:
     - Type leads section (`:846–847`): "At an empty item start, type `\` to open the menu."
     - Record notes section (`:7543–7544`): "In Bob Mac Capture, `.` at an empty item start types `@`, so `.eat/` starts the route without Shift."
     - Grammar 43 note (`:8146`): update the item-start sentence so it reflects `.` → `@` and `\` → `#` (keeping `GRAMMAR_REVISION = 43`).
     - `bob capture-rewrite` Sigil alias (`:10605–10636`) and Typing tips (`:10862–10882`) paragraphs.
   - `docs/reference/capture-syntax.md`:
     - `#hash-picker` (`:1578–1585`): `\` types `#` at an empty item start (`\\#fix` or Undo/Space/Escape restores `\`), `.` types `@` at an item start, `/` stays Go To.
     - `#at-route` and Block IDs editor-alias sentences (from `76cb3515`).
   - `docs/reference/compatibility.md:70–74`: align the Grammar 43 summary paragraph.
   - Run `just docs-gen` (updates `docs/reference/cli/capture-rewrite.md`, `docs/reference/cli/capture-parse.md`, and `docs/reference/glossary.md`).
5. **Memory (via `/sase_memory_write`):**
   - Update `sase/memory/glossary/capture-alias.md` (`. ` → `@` item-start + after text; `\` → `#` at empty item start, `%` after text/bullet; escape sentences for `..`, `\\#fix`, and Space/Escape/`Ctrl-[` restores).
   - Optionally add `decisions:item-start-capture-aliases` if approved in planning.
   - Run `sase memory init` and `just docs-gen`.
6. **Tests & gates:**
   - Update `src/native/capture_language/tests/rewrite.rs`, `src/native/capture_language/tests/alias_tip.rs`, and `tests/cli/capture/rewrite.rs` to cover every row in §5.1 (including `@@cash\n.` and `@@cash\n\`, idempotence, and literal escape regressions for `\#fix`).
   - Bench on athena (release A/B) for `rewrite-alias` (`.` and `\`) and `parse-plain` in both binary orders; verify < 50 ms budget and no > 20% regression.
   - Run `just fmt`, `just docs-check`, `just lint`, `just test`.
   - Commit as `feat(capture)!: restore item-start . to @ and \ to #`.

### 5.3 Phase 2: `bob-mac-capture` + Epic Closeout

1. **Pre-flight check on `bob-cli-ud.2`:** Confirm `origin/master` has no `ud.2` commit (if `ud.2` landed in the interim, revert its `@` widening in `hashAliasLiteralArm` / `HashAliasProbe`).
2. **Minimal Swift changes:**
   - **Comments:** Update `Sources/CaptureCore/CaptureAliasTip.swift:20–25` (`routeItemStart` = current `.` → `@`, `hashItemStart` = current `\` → `#`, grammar-43 Bob `.` → `#`) and `Sources/BobMacCapture/CapturePanelModel.swift` (`CaptureHashItemStartRestoreArm` / `modifierAliasOpeners` comments).
   - **Adjustment A2 (`Ctrl-[` parity):** Add `KeyCode.leftBracket` + `.control` to `relationEqualsOpenerRestoreCommand` (`CaptureKeyCommandRouter.swift:1816–1847`) and `CapturePanelController.swift:3710`.
   - **Adjustment A5 (backward compatibility):** Keep `(".", "#")` in `modifierAliasOpeners` (`CapturePanelModel.swift:24793`) and `"#"` in `expectedSigils` for `"."` (`CapturePanelModel.swift:24392`) so grammar-43 Bob continues to work cleanly.
3. **Fixtures & tests:**
   - Regenerate item-start fixtures from the Phase 1 `bob` binary (`capture-rewrite-sigil-alias-route-item-start*.json`, `capture-rewrite-backslash-alias-item-start*.json`, `capture-rewrite-alias-tip-route-item-start.json`, `capture-rewrite-alias-tip-hash-item-start.json`).
   - Flip `Tests/Fixtures/fake-bob:2547–2612` so the **default** answers `.` → `@` (`route_item_start`) and `\` → `#` (`hash_item_start`), replacing `FAKE_BOB_GRAMMAR_41_ITEM_START` with an opt-in compatibility env var (e.g. `FAKE_BOB_GRAMMAR_43_DOT_HASH=1`) to keep coverage for grammar-43 Bob.
   - Update `CaptureDotRouteAliasTests.swift` (promote item-start `.` → `@` tests from older-Bob to default, add `Ctrl-[` restore test, verify `.eat/` and fast `..` → `.bashrc`), `CaptureHashAliasTests.swift` (promote item-start `\` → `#`, any-speed `\\` → `\`, `\\#fix` → `\#fix`, Space/Escape/`Ctrl-[` → `\ ` / `\`, and `\` `f` → `#fix Fix ▌` to default; retain one grammar-43 `.` → `#` compatibility test), `CaptureAliasTipDecodingTests.swift`, and `CaptureAliasTipPanelTests.swift`.
4. **Mounted docs (verified via `bob-cli`'s `just docs-check`):**
   - `docs/keyboard.md` (`.`, `..`, `\ or /`, `Escape / Ctrl-[`, line 380).
   - `docs/capture-panel.md` (`:274–290`).
   - `docs/typing-tips.md` (Lessons table `:34–37`, Fading `:55–60`, Compatibility table `:90–97` — see §5.4).
   - `docs/protocol.md` (`:251`), `docs/relationship-pickers.md` (`:56–62`), `docs/task-pickers.md`.
5. **Verify, land, and close `bob-cli-ud`:**
   - Run `just portable-check`, Mac scratch compile (`bundle.sh` + `just typecheck-tests`) if reachable, `Scripts/macos-ci-check`, push, and watch the exact-SHA macOS CI run to green.
   - Close `bob-cli-ud.2` then `bob-cli-ud` with `sase bead close -R superseded --reason "..."` (leaving `bob-cli-ud.1` closed as `done`).

### 5.4 Version-Skew Compatibility Matrix

| `bob-cli` build | `bob-mac-capture` build | Live Behavior |
| --- | --- | --- |
| **New `bob` (this work)** | **Current Mac (`afe398d`)** | **Full runtime parity** (`.` → `@` with fast `..`, Space, Escape, Undo, tip; `\` → `#` with any-speed `\\`, Space, Escape, `Ctrl-[`, Undo, tip, type leads). Only `Ctrl-[` restore on `.` → `@` awaits Phase 2. |
| **New `bob` (this work)** | **New Mac (Phase 2)** | Full parity including `Ctrl-[` restore on `.` → `@`, updated docs, and refreshed tests. |
| **Grammar-43 `bob` (`2cd09bff`..`76cb3515^`)** | **New Mac (Phase 2)** | Item-start `.` still gives `#` with fast `..` and Space/Escape/`Ctrl-[` restore (because A5 retains `(".", "#")` and dynamic `alias.key`); item-start `\` stays literal. |
| **Interim `bob-cli-ud.1` (`76cb3515`)** | **Any Mac** | Item-start `.` gives `#`, item-start `\` gives `@` (without `\\` restore on `afe398d`). Upgrade `bob`. |
| **Grammar ≤41 `bob` (`0b5ea0fd`..`a5d1823b^`)** | **New Mac (Phase 2)** | Identical to new × new (`.` → `@`, `\` → `#`). |

---

## 6. Open Decisions for Planning

Only two small choices need Bryan's sign-off in `/sase_plan`:

1. **Item-start `.` before space + existing text (`. Buy milk` at cursor 1 — A1):**
   - **Option 1 (Recommended):** Restore pre-`tk` behavior so `. Buy milk` (cursor 1) expands to `@ Buy milk` (with an `!alias_item_is_routed` guard so `. Buy milk @cash` stays literal), while `.Buy milk` stays literal and `\` → `#` remains strictly empty-line-only.
   - **Option 2:** Restrict both `.` → `@` and `\` → `#` to strictly empty physical lines (only spaces/tabs after caret) for symmetric docs and simpler guards.
2. **Durable decision record (A6):**
   - **Option 1 (Recommended):** Authorize adding `sase/memory/decisions/item-start-capture-aliases.md` alongside the `glossary:capture-alias` edit so the `/` / `.` / `\` item-start contract is permanently recorded and stops oscillating.
   - **Option 2:** Update `glossary:capture-alias` only.
