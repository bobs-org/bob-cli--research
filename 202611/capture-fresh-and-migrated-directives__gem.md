# Capture `%f` (Fresh) Directive and `%s` / `%p` / `%z` Migration Design

## 1. Executive Summary

Adding `%f` / `%f0` (fresh) and migrating `s:<N>`, `z:<Z>`, and `$<N>` to `%s<N>`, `%z<Z>`, and `%p<N>` is a **strong architectural and ergonomic upgrade** for Bob's capture language. It completes the governing sigil taxonomy (`decisions:capture-sigils-say-where-what-how` — `@` says *where*, `#` says *what*, `&`/`*`/`~` say *relationships*, and `%` says *how*), eliminates the last three ad-hoc terminal-marker lexers (`s:`, `z:`, `$`), removes shell `$2` expansion and currency collisions, unlocks leading-edge placement and uniform `\%` escaping, and brings every task-lifecycle modifier into one Bob-authored, two-stage completion surface across Bob Mac Capture and shell completion.

The proposal is sound overall, but deep inspection of `bob-cli`, `bob-mac-capture`, and `bob-plugins` reveals **seven justified adjustments and critical implementation traps** that should be addressed up front:

| Area | Proposed Requirement | Recommended Adjustment |
| :--- | :--- | :--- |
| **`%f` review cadence** | `%f` sets `[fresh::]` + Next (`[*]`) so the task skips GTD review right away | Keep `%f` (Next `[*]`) and `%f0` (Ready `[ ]` P0), **and surface the real cadence explicitly**: under `freshness.next_interval` (default `1` day), `%f` skips *today's* walk and enters `NEXT` *tomorrow*, while `%f0` skips `NEW` for `freshness.interval` days (3d in Bryan's vault / 7d default) before entering `ROTTEN`. |
| **Bare `%p` default** | Migrate `$<N>` → `%p<N>` | Make **bare `%p` mean `%p1`** (matching bare `$` = `$1`, `%s` = `%s1`, and `%c` = `%c1`), while keeping the Stage 2 P1–P4 picker open at `%p|`; refuse `%p0` with a teaching hint pointing to `%f0`. |
| **Retiring `$<N>` safely** | Migrate `$<N>` → `%p<N>` | Hard-retire `s:<N>` and `z:<Z>` with `DiagnosticRewrite` quick-fixes; for `$`, **immediately release `$5+` and decimals (`$50`, `$19.99`) back to literal prose** and only emit a retired teaching error + quick-fix for bare `$` and `$1`–`$K` (configured priority range, typically `$1`–`$4`), plus update legacy `p:<N>` teaching copy to point to `%p<N>`. |
| **Colon muscle memory** | Drop `:` in `%s<N>`, `%z<Z>`, `%p<N>` | Catch `%s:2`, `%p:2`, `%z:1530` with dedicated teaching diagnostics and one-click `DiagnosticRewrite` fixes (`%s:2` → `%s2`, `%z:1530` → `%z1530`) instead of generic `unknown_directive`. |
| **`%s0` handling** | `<N>` defaults to `1` when omitted | Keep `%s0` (schedule for today as Blocked `[?]`) valid for lossless migration parity, reject leading zeros (`%s01`), and omit `%s0` from Stage 2 default presets unless explicitly typed. |
| **Multi-directive parser bugs** | Compose directives (`%p2 %s3 %c`, `%f %c`) | Fix two pre-existing bugs before adding directives: `directive::resolve` misreports an incomplete/unknown second directive (`Buy milk %f %`) as duplicate `%c`, and `SeenMarkers` in `editor_parse.rs` collapses all `SpanKind::Directive` spans into a single `clip` boolean. |
| **Two-stage completion** | Excellent completion & descriptions | Route Stage 1 (`%`) and Stage 2 (`%f`, `%s`, `%p`, `%z`) through a unified Bob-authored `Directive` completion pipeline using `bob-mac-capture`'s **existing generic `CandidateContinuation` chaining**, fixing the gap where `CompletionContext::Snooze` is not yet wired into Mac Capture and giving bash/zsh/fish all four pickers for free. |

### Unified `%` Directive Roster After Migration

| Directive | Name | Role | Valid Targets | Composes With |
| :--- | :--- | :--- | :--- | :--- |
| **`%f`** *(new)* | Fresh (Next) | `[fresh:: YYYY-MM-DD]` + Next `[*]` | New tasks (incl. `@route:id` new tasks, list items, project-note child tasks) | `%c`, `%t`, `#type`, `*`, `~`, `<` |
| **`%f0`** *(new)* | Fresh (Ready · P0) | `[fresh:: YYYY-MM-DD]` + Ready `[ ]` | New tasks (not `@route:id` new tasks) | `%c`, `%t`, `#type`, `~`, `<` (and `*` when target is not committed) |
| **`%s`** / **`%s<N>`** *(migrated from `s:<N>`)* | Schedule | `[scheduled:: today+N]` + Blocked `[?]` (`%s` = `+1d`) | New tasks, project-note `^prj` & child tasks, section bullets, single sub-bullets | `%p<N>`, `%c`, `%t`, `#type`, `&`, `*`, `~`, `<` |
| **`%p`** / **`%p<N>`** *(migrated from `$`/`$<N>`)* | Priority | `[priority:: <val>]` + rolled schedule + Blocked `[?]` (`%p` = `%p1`) | Same as `%s<N>` | `%s<N>`, `%c`, `%t`, `#type`, `&`, `*`, `~`, `<` |
| **`%z<Z>`** *(migrated from `z:<Z>`)* | Snooze | Same-day `## Snoozed` row (`[*]` + `[fresh:: today]`) | New tasks, existing tasks (`@route:id`, `^route:id`, `@route+id`) | `%c` (new tasks only), `%t`, `#type`, `~` |
| **`%c`** / **`%c<N>`** *(existing)* | Clip | Attach clipboard (`%c` = 1, `%c<N>` = last N) | New tasks, bullets, sub-bullets, Pomodoro notes | `%f`/`%f0`, `%s`, `%p`, `%z` (new tasks), `%n` |
| **`%n`** *(existing)* | Note / Notebook | Append Pomodoro note, or create notebook on `@parent^id@` | Pomodoro note / sealed caret note | `%c`, `%t` |
| **`%t`** *(existing)* | Template | Expand first item once per row | Item 1 of multi-item draft | `%f`/`%f0`, `%s`, `%p`, `%z`, `%n`, `%l` |
| **`%l`** *(existing)* | Listen | Queue bare URL with companion audio | Bare URL references | `%t` |

---

## 2. Plan Critique: Strengths, Tensions, and Justified Adjustments

### 2.1 Why This Migration Is a Great Idea

1. **Completes `decisions:capture-sigils-say-where-what-how`.** Today's capture grammar assigns `@` to *where*, `#` to *what*, `&`/`*`/`~` to *relationships*, and `%` to *how* — except schedule (`s:<N>`), snooze (`z:<Z>`), and priority (`$<N>`) were legacy holdovers parsed by separate terminal-only passes in `src/native/capture_language/markers.rs` and `src/native/capture_language/snooze.rs`. Moving all three under `%` makes the sigil contract truly uniform: *every* capture execution/lifecycle modifier lives behind `%`.
2. **Eliminates real shell and prose footguns.**
   - In bash and zsh, unquoted `bob capture Fix bug $2` expands `$2` to the empty string, silently downgrading a P2 task to P0 — a hazard currently important enough to carry a dedicated warning in `docs/capture.md`.
   - Trailing currency tokens (`Pay Bob $50`, `Refund $2`) currently collide with `parse_priority_token`, requiring bespoke `\$` escaping (`markers.rs`). Moving priority to `%p<N>` returns `$` to prose.
3. **Unlocks leading-edge placement and one escape rule.** `markers.rs::extract_terminal_markers` only recognizes `s:`, `z:`, and `$` in the trailing marker region around a route. `directive.rs` scans **both leading and trailing edges of every physical line** (protecting child bullet prefixes, wikilinks, backticks, and `&`/`*`/`~` spans) and uses one literal escape (`\%`). Leading forms such as `%s Call mom`, `%f Fix flaky test @dev`, and `%z1530 @job:email-dan` work automatically.
4. **Improves typing ergonomics in Bob Mac Capture instead of hurting them.** At first glance, `%s2`, `%p2`, and `%z1530` look like they trade unshifted `s:`/`z:` for shifted `%`. In Bob Mac Capture, however, `\` after body text already aliases to `%` (`AliasId::DirectiveMenu` in `src/native/capture_language/rewrite.rs`) with zero Shift keys:
   - Old: `$2` (Shift+4, `2`), `s:1` (`s`, Shift+`;`, `1`), `z:1530` (`z`, Shift+`;`, `1530`).
   - New in Mac Capture: `\p2` (0 shifts), `\s` (0 shifts — 2 keystrokes vs 3!), `\z1530` (0 shifts — drops the shifted `:`), `\f` (0 shifts).
   - Even on the CLI with literal `%`, dropping `:` from `s:` and `z:` keeps keystroke count equal or smaller (`%s` = 2 chars vs `s:1` = 3 chars; `%z1530` = 6 chars vs `z:1530` = 6 chars).
5. **Unblocks completion for all four modifiers at once.** Today in `bob-mac-capture`, `s:<N>` and `$<N>` have **no completion support at all**, and `bob-cli`'s `CompletionContext::Snooze` is not wired into `CapturePanelModel.swift`'s `completionSpanKinds` or `CompletionRowContent.swift`. Unifying all four under `%` brings every modifier into one discoverable, Bob-authored menu.

### 2.2 Critical Critique of `%f` / `%f0`

The `%f` / `%f0` design is clever and ergonomic, but it carries **three real design tensions** that deserve candid scrutiny before committing:

#### Tension 1: The `next_interval: 1` Review-Walk Subtlety

In `src/native/freshness/state.rs` and `docs/freshness.md`:
- A **Ready (`[ ]`)** task without `[fresh::]` is immediately due in `NEW`. Stamping `[fresh:: today]` (`%f0`) removes it from `NEW` and keeps it quiet for `freshness.interval` days (default `7` days; Bryan's configured vault uses `3` days), after which it surfaces in `ROTTEN`.
- A **Next (`[*]`)** task is *never* in `NEW`, and its freshness cadence is governed by `freshness.next_interval` (**default `1` day**). An *unstamped* Next task is due **today** in `NEXT` (`read.fresh == None => lane_due = true`). Stamping `[fresh:: today]` (`%f`) keeps it out of **today's** `]s` walk, and it becomes due **tomorrow morning** in `NEXT` (`today >= fresh + 1`).

This is actually very coherent — *"I already decided to commit this to Next; don't bounce it into today's walk, review it tomorrow in NEXT"* — **as long as nobody assumes `%f` hides a Next task for 3–7 days like `%f0` does**. That distinction MUST be shown live in completion rows and documentation (e.g., `%f` displays `due in NEXT tomorrow (Mon, Nov 30)` while `%f0` displays `due in ROTTEN in 3d (Wed, Dec 2)`).

#### Tension 2: Overloading Freshness + Lane Promotion (`[*]`) in One Letter

`%f` does two things simultaneously: stamps `[fresh:: YYYY-MM-DD]` **and** promotes status from Ready (`[ ]`) to Next (`[*]`), while `%f0` adds `0` to keep Ready (`[ ]`, implicit P0). Let's weigh the credible alternatives honestly:

| Option | Syntax | Pros | Cons |
| :--- | :--- | :--- | :--- |
| **A. User's proposal (Recommended)** | `%f` = Fresh + Next `[*]`; `%f0` = Fresh + Ready `[ ]` (P0) | Fastest for Bryan's #1 case (2 chars, `\f`); `0` mirrors implicit P0 right above `%p1`–`%p4`; impossible to accidentally create an *unstamped* `[*]` (which would immediately fire as due in today's `NEXT` tier). | Surprising if a reader assumes "f = fresh only, keeps `[ ]`"; requires explicit lane display in UI and preview. |
| **B. Invert default** | `%f` = Fresh + Ready `[ ]`; `%f*` = Fresh + Next `[*]` | Literally faithful to name ("fresh" doesn't silently change status); `*` visually echoes `[*]`. | Costs an extra shifted character (`*`) for the primary Next workflow; breaks `0` / P0 symmetry with `%p1`–`%p4`. |
| **C. Orthogonal directives** | `%f` = `[fresh::]` only; `%q` / `%*` = Next lane | Clean separation of concerns; could stamp `[fresh::]` on `%s`/`%p` tasks so they resurface as `TICKLER` instead of `NEW`. | `%n` is already taken (`Pomodoro note`), `%*` is awkward; creates a footgun where bare Next without `%f` is due immediately in today's `NEXT`; requires two directives for the common case. |

**Recommendation:** Keep **Option A (`%f` = Fresh + Next `[*]`, `%f0` = Fresh + Ready `[ ]`)**, mitigated by making the resulting status unmistakable in four places: Stage 1 description, Stage 2 picker, live Mac Capture task card (`Next · fresh` vs `Ready (P0) · fresh`), and CLI dry-run output.

#### Tension 3: Reconciling with Freshness & Lane Decision Records

Two accepted decision records touch this feature directly:
- `decisions:ready-is-freshness-gated` states that *"capture never stamps `fresh`"* so every new capture passes through `NEW` until a human confirms it.
- `decisions:task-lanes-are-sticky` states that lanes are only changed by explicit human action (linking to Today or `Alt+N`).

`%f` / `%f0` **preserves the spirit of both decisions** because default capture stays unstamped Ready (`NEW`) and automation still never stamps `fresh` or sets `[*]`; `%f` / `%f0` is an explicit, opt-in human confirmation gesture authored right at capture time (just like `Alt+N` or `Alt+F` in Obsidian, or `%z` snooze which already creates `[*] [fresh:: today]`). However, the wording of `decisions:ready-is-freshness-gated` and `decisions:task-lanes-are-sticky` should be formally updated via a new decision record (e.g., `decisions:capture-fresh-directive-confirms-at-creation`) rather than letting the code silently drift from accepted decisions.

### 2.3 Critique of Each Migrated Directive & Justified Adjustments

1. **Adjustment #1 — Bare `%p` should default to `%p1` (and `%p0` should teach `%f0`).**
   - Today bare `$` means `$1` (P1). Making bare `%p` mean `%p1` preserves exact behavioral parity and establishes one universal rule across every numeric `%` directive: **omit `<N>` for `1`** (`%c` = `%c1`, `%s` = `%s1`, `%p` = `%p1`).
   - Does making bare `%p` complete cause accidental P1 submissions in Mac Capture? **No**: when the cursor sits at `%p|`, the Stage 2 Priority menu opens showing `%p1`–`%p4`; pressing `Return` while a completion menu is open accepts the highlighted row (never submits the form), and typing `2` immediately refines to `%p2`.
   - Reject `%p0` with a targeted teaching error: ``"`%p0` is not valid: Ready (P0) needs no priority — drop `%p0`, or use `%f0` for a fresh Ready task"``.

2. **Adjustment #2 — Retire `s:<N>` and `z:<Z>` hard, but retire `$<N>` selectively so currency (`$50`) works immediately.**
   - Following `bob-cli`'s established precedent (`docs/reference/capture-syntax.md` § Retired and rejected forms), `s:<N>` and `z:<Z>` should fail immediately with teaching errors and `DiagnosticRewrite` quick-fixes (`retired_schedule_marker` → `%s<N>` / `%s` for `s:1`; `retired_snooze_marker` → `%z<Z>` / `%z` for `z:`). Neither string occurs naturally in prose.
   - `$<N>` is different: **`Pay Bob $50` or `Refund $20` IS natural prose.** Previously `parse_priority_token` claimed *every* trailing `$<digits>`, forcing `\$50` escaping even though only `$1`–`$4` were valid priority levels.
   - **Recommended middle path:** Immediately release `$5+` (anything above configured levels, or >4 in pure lexing) and decimals (`$19.99`) back to literal prose with zero escaping required. Keep a `retired_priority_marker` teaching error + `DiagnosticRewrite` (`$2` → `%p2`) **only** for bare `$` and `$1`–`$4` (configured range), and preserve `\$` unescaping for those tokens (so `Pay Bob \$2` keeps working cleanly).
   - **Alternative to note for Bryan:** If Bryan prefers zero `$` magic from day one (accepting that a muscle-memory `Fix bug $2` would file literally as `"Fix bug $2"` rather than erroring), `$` recognition can be removed completely in one shot. Either way, **update the legacy `p:<N>` retired error in `markers.rs`** so it recommends `%p2` instead of the newly retired `$2`!

3. **Adjustment #3 — Dedicated colon-typo recovery (`%s:2`, `%p:2`, `%z:1530`).**
   - Muscle memory from `s:2` and `z:1530` will inevitably produce `%s:2` and `%z:1530`. Instead of letting those fall through to generic `unknown_directive`, detect `%s:<rest>`, `%p:<rest>`, and `%z:<rest>` in `directive.rs` and emit a tailored diagnostic + one-click `DiagnosticRewrite` (`"Drop the ':' — write %s2"`, `"Drop the ':' — write %z1530"`, `"Drop the ':' — write %p2"`).

4. **Adjustment #4 — Keep `%s0` valid for parity, reject leading zeros, omit `%s0` from default presets.**
   - `s:0` is currently documented and tested (`[?]` scheduled for today). Keeping `%s0` valid avoids silently breaking existing scripts/tests while rejecting zero-padded forms (`%s01`, `%s00`, `%p01`, matching `%c01`). In Stage 2 completion, show `%s` (Tomorrow) first and only render a `%s0` row if the user explicitly types `0`.
   - **Scope discipline on `%s`:** Resist adding weekday words (`%smon`) or week suffixes (`%s2w`) in this change. Keeping `<N>` strictly integer days avoids lexer ambiguity, while showing **weekday + calendar date** on every Stage 2 preset (including a dynamic "Next Monday" row!) and live date preview for any typed `%s<N>` gives almost all the UX benefit with zero grammar complexity.

5. **Adjustment #5 — Fix pre-existing multi-directive parser bugs before landing new directives.**
   - **`src/native/capture_language/directive.rs:489-504`**: Currently, whenever an item has `markers.len() > 1` and at least one marker is `Incomplete`/`Unknown`/`Invalid`, `resolve()` returns `duplicate_capture_marker` with hardcoded `"directive (%c)"`! Today that rarely triggered because `%c`/`%n`/`%t`/`%l` seldom compose, but with `%p2 %s3 %c` and `%f %c`, typing a second directive (`Buy milk %f %`) would immediately explode with a bogus `"directive (%c) may only be used once per item"` error! Fix `resolve()` to check per-discriminant duplicates *only* among complete/same-family directives, and then report any `Incomplete`/`Unknown`/`Invalid` occurrence directly with its real span and error code.
   - **`src/native/capture_language/editor_parse.rs:252`**: `SeenMarkers::absorb_terminal_spans` sets `self.clip = true` for *every* `SpanKind::Directive`. Replace that single boolean with per-directive-family flags (or delegate duplicate checking exclusively to `directive::resolve`).
   - **Hardcoded directive allowlists**: `src/native/capture_language/record.rs:578` hardcodes `matches!(token, "%c" | "%n" | "%l")` in `is_edge_task_marker`, and `src/native/capture_language/item.rs:1932` checks `is_list_header_marker_token`. Both must switch to `directive::is_directive_token` / `directive::scan_line`.

6. **Adjustment #6 — Clarify `%f` / `%f0` scope across every task-creating surface.**
   - **Allow `%f` on `@route:id` new tasks (`Fix bug @dev:fix-bug %f`), refuse `%f0`:** `@route:id` creates a new `[*]` Next task linked to Today (without `[fresh::]`); `%f` adds `[fresh:: today]` cleanly, whereas `%f0` contradicts `[*]` and gets a crisp error (`"@dev:fix-bug links as Next ([*]); use %f instead of %f0"`). Solo existing-task `@route:id` refuses both.
   - **Allow `%f` / `%f0` on list bullets (`@work\n- task %f`) and authored project-note child task bullets (`@dev^auth@ Title\n- task %f`), refuse on list headers (`@work %f`) and project-note `^prj` headers (`@dev^auth@ Title %f`):** Matches `list_header_marker_error` and preserves the special container lifecycle of `^prj` while allowing every newly authored leaf task to opt into freshness.
   - **Allow `%f` / `%f0` inside `%t` templates:** Unlike `%c` (which would duplicate clipboard content across rows), `%t Fix {1} @dev %f` is genuinely useful for batch-capturing pre-vetted Next/Ready tasks.
   - **Allow `%f` / `%f0` on unrouted captures (`mac_inbox.md`) with clear preview:** Do not forbid inbox `%f`/`%f0` (users may capture a quick Next task without stopping to pick a route, or rely on a global `@route` header); the live preview clearly shows `mac_inbox.md · Next · fresh`.
   - **Refuse `%f` / `%f0` with `&prereq`:** Open prerequisites force Blocked `[?]` (`decisions:task-lanes-are-sticky`) and unblocked tasks automatically resurface as `TICKLER` (`decisions:unblocked-tasks-resurface-as-ticklers`), so `%f` / `%f0` + `&` is contradictory.
   - **Allow `%f` with `*blocks`; refuse `%f0` when `*blocks` inherits Next (`[*]`):** Under `decisions:capture-star-blocks-existing-tasks`, a new prerequisite inherits the blocked target's commitment up to `[*]`. `%f` agrees with `[*]`; `%f0` only conflicts when the target is committed (`[*]`/`[/]`), which can be refused cleanly at execution planning with an exact message.
   - **Preserve `%s<N>` and `%p<N>` on section bullets, single sub-bullets, and project-note `^prj`:** These already render `[priority::]` and `[scheduled::]` (`format_bullet_line`, `format_sub_bullet_line`, `project_note.rs`). Keeping parity ensures a lossless migration; only `%f` / `%f0` is strictly new-task-only.

7. **Adjustment #7 — Snooze drop stays `@route:id!`; update shared snooze teaching copy across repos.**
   - `@route:id!` is a target suffix, not `z:` syntax, and remains unchanged.
   - Existing-task snooze (`@route:id %z1530`, `^route:id %z1530`, `@route+id %z1530`) is preserved and gains leading-edge support (`%z1530 @route:id`).
   - Update shared refusal copy `"same-day only — Schedule (s:) defers to another day"` → `"same-day only — Schedule (%s) defers to another day"` in both `bob-cli` (`src/native/snooze/when.rs`, `src/native/capture/snooze.rs`) and `bob-plugins` (`plugins/bob-navigation-hotkeys/src/743-snooze-card-model.js`).

---

## 3. Semantics, Placement, and Compatibility Specification

### 3.1 Task Lane, Freshness, and First Review Walk

```mermaid
---
title: "How does a capture directive set a new task's lane and first review?"
accTitle: "Capture directive lane and review walk outcomes"
accDescr: "Five branches from a new task capture showing how no directive, %f, %f0, %z, and %s or %p set initial status, freshness, and first review-walk tier."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 165
---
flowchart LR
  START["`**New task**<br/>captured line`"]
  R0["`**Ready [ ]**<br/>no fresh`"]
  NF["`**Next [*]**<br/>fresh today`"]
  RF["`**Ready [ ]**<br/>fresh today`"]
  SN["`**Next [*]**<br/>fresh + snooze`"]
  SC["`**Blocked [?]**<br/>scheduled date`"]
  W0["`**NEW tier**<br/>due now`"]
  WN["`**NEXT tier**<br/>due tomorrow`"]
  WR["`**ROTTEN tier**<br/>after interval`"]
  WS["`**Today ledger**<br/>wakes later`"]
  WC["`**NEW tier**<br/>on due date`"]

  START -->|"none"| R0
  START -.->|"%f (new)"| NF
  START -.->|"%f0 (new)"| RF
  START -->|"%z"| SN
  START -->|"%s / %p"| SC

  R0 --> W0
  NF -.-> WN
  RF -.-> WR
  SN --> WS
  SC --> WC

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class START focus
  class R0,W0,SC,WC muted
  class NF,RF,SN,WN,WR,WS outcome
  class NF proposed
  class RF proposed
  class WN proposed
  class WR proposed
```

*Caption: Each task-lifecycle directive selects a distinct initial lane and first review-walk tier; `%f` skips today and enters `NEXT` tomorrow under `next_interval: 1`, while `%f0` skips `NEW` for the Ready freshness interval (`freshness.interval`).*

### 3.2 Canonical Task-Line Rendering

Per `src/native/freshness/placement.rs`, `[fresh:: YYYY-MM-DD]` MUST sit **immediately before** the trailing Tasks suffix (`[created::...]`, `[priority::...]`, `[scheduled::...]`, `[id::...]`, `[dependsOn::...]`, `#tags`, `^id`) and uses the canonical space after `::`. Capture MUST format the task line and then pass it through `freshness::stamp_fresh(&line, today)` rather than hand-concatenating `[fresh::]` after `[created::]`:

- Plain capture: `- [ ] #task Buy milk [created::2026-11-29]`
- With `%f`: `- [*] #task Buy milk [fresh:: 2026-11-29] [created::2026-11-29]`
- With `%f0`: `- [ ] #task Buy milk [fresh:: 2026-11-29] [created::2026-11-29]`
- With `%f` + `@dev^fix`: `- [*] #task Fix bug [fresh:: 2026-11-29] [created::2026-11-29] ^fix`
- With `%f` + `#work`: `- [*] #task #work Fix bug [fresh:: 2026-11-29] [created::2026-11-29]` *(verify `#type` placement before `stamp_fresh` so `[fresh::]` stays ahead of `[created::]` and trailing tags)*

Note Ready cap (`decisions:note-ready-cap-counts-the-lane`) and `plan.max_next`:
- `%f0` creates a Ready `[ ]` task, which counts toward the destination note's Ready cap (freshness does not exempt a task from the Ready cap).
- `%f` creates a Next `[*]` task, which does not count toward the note Ready cap (it belongs to the Next lane).
- If the destination project is itself blocked (`project_status: blocked` or `^prj` is `[?]`/`[x]`/`[-]`), capturing `%f` (requesting Next `[*]`) into a blocked project should emit a non-fatal warning (or refuse `%f` with `"@proj is blocked — tasks inside a blocked project cannot start in Next"` while allowing `%f0` or plain capture; refusing `%f` into a blocked project matches `LinkGuardVerdict::Blocked` and prevents misleading `[*]` rows inside a blocked project).

### 3.3 Directive × Directive Compatibility Matrix

Each directive family appears at most once per item (e.g., `%f %f0`, `%s1 %s2`, `%p1 %p2`, `%z1530 %z19` are all `duplicate_capture_marker`). Cross-family rules:

| | `%f` | `%f0` | `%s<N>` | `%p<N>` | `%z<Z>` | `%c<N>` | `%n` | `%t` | `%l` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`%f`** | Dup | Dup | **Refuse** | **Refuse** | **Refuse** | Allow | Refuse | Allow | Refuse |
| **`%f0`** | Dup | Dup | **Refuse** | **Refuse** | **Refuse** | Allow | Refuse | Allow | Refuse |
| **`%s<N>`** | **Refuse** | **Refuse** | Dup | **Allow** | **Refuse** | Allow | Refuse | Allow | Refuse |
| **`%p<N>`** | **Refuse** | **Refuse** | **Allow** | Dup | **Refuse** | Allow | Refuse | Allow | Refuse |
| **`%z<Z>`** | **Refuse** | **Refuse** | **Refuse** | **Refuse** | Dup | Allow* | Refuse | Allow | Refuse |
| **`%c<N>`** | Allow | Allow | Allow | Allow | Allow* | Dup | Allow | Refuse | Refuse |

*\*`%z<Z> %c<N>` is allowed on new tasks and refused on existing-task snoozes (preserving `snooze_existing_clip_error`).*

Key conflict messages (shared across `bob capture`, `bob capture-parse`, and `bob capture-complete` disabled rows):
- `%f` / `%f0` + `%s<N>`: ``"`%f` creates an active task for now and cannot be combined with `%s<N>` (which defers to another day as Blocked)"``
- `%f` / `%f0` + `%p<N>`: ``"`%f`/`%f0` cannot be combined with `%p<N>`: priority tasks roll a future schedule and start Blocked (`[?]`)"``
- `%f` + `%z<Z>`: ``"`%z<Z>` already creates a fresh Next task; drop `%f`"``
- `%f0` + `%z<Z>`: ``"`%z<Z>` snoozes a Next (`[*]`) task and cannot be combined with `%f0` (Ready)"``
- `%s<N>` + `%z<Z>`: ``"`%z<Z>` snoozes until later today and cannot be combined with `%s<N>` (another day)"``
- `%p<N>` + `%z<Z>`: ``"`%z<Z>` cannot be combined with `%p<N>`; drop one of them"``

### 3.4 Directive × Capture Kind / Modifier Matrix

| Capture Shape | `%f` | `%f0` | `%s<N>` | `%p<N>` | `%z<Z>` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| New task (`Buy milk`, `Buy milk @work`, `Buy milk @work^id`) | Allow | Allow | Allow | Allow | Allow |
| New Pomodoro-linked task (`Fix bug @dev:fix-bug`) | Allow | **Refuse** | Allow* | Allow* | Allow |
| List item (`@work\n- task ...`) | Allow | Allow | Allow | Allow | Allow |
| List header (`@work ...`) | Refuse | Refuse | Refuse | Refuse | Refuse |
| Project-note child task (`@dev^auth@ Title\n- task ...`) | Allow | Allow† | Allow | Allow | Refuse |
| Project-note `^prj` header (`@dev^auth@ Title ...`) | Refuse | Refuse | Allow | Allow | Refuse |
| Section bullet (`@route#Sec note`) / single sub-bullet (`@route+id note`) | Refuse | Refuse | Allow | Allow | Refuse |
| Existing-task target (`@route:id`, `^route:id`, `@route+id` solo) | Refuse | Refuse | Refuse | Refuse | **Allow** |
| New task + `&prereq` | **Refuse** | **Refuse** | Allow | Allow | Refuse‡ |
| New task + `*blocks` | Allow | Conditional§ | Allow | Allow | Allow |
| New task + `~rel` / `~~rel` or `< @a+x` merge-in | Allow | Allow | Allow | Allow | Allow (on `~`) |
| Multi-note `@route+id`, Toggle `!`, Complete `!`, Snooze drop `@r:id!`, Pomodoro ops (`=`, `x`, `x=`, `+N`, `++N`, `=/`, `=*`, `%n`), Ref/URL, Notebook, Record, Transfer `>`, Go To `@r^id` | Refuse | Refuse | Refuse | Refuse | Refuse |

*\*Matches existing behavior: future `%s`/`%p` on a new `@route:id` task lands `[?]` unlinked via link guard.*
*†Refuse `%f0` if the project-note child bullet also carries `:id` (which forces Next `[*]`).*
*‡Open `&prereq` makes the task Blocked, which `snooze::plan_add` refuses.*
*§`%f0` + `*blocks` succeeds when the blocked target is Ready/Blocked, and refuses at execution when `*` would inherit Next (`[*]`) from a committed target.*

### 3.5 Lexical Rules, Escaping, and Sigil Aliasing

- **Placement:** Leading or trailing edge of any physical line of an item, separated from that edge only by whitespace and other transparent edge markers (`@route`, `#type`, `&`/`*`/`~`, other `%` directives). Mid-sentence `%f`, `%s`, `%p`, `%z` (e.g., `Save 50% on rent`, `printf %s foo`) stay literal prose!
- **Case sensitivity:** Strictly lowercase directive letters (`%f`, `%s`, `%p`, `%z`). Uppercase `%F`, `%S`, `%P`, `%Z` at a line edge remain `unknown_directive` (matching existing `directive.rs` where every `%`-prefixed edge token is claimed unless escaped with `\%`).
- **Escaping:** Single uniform escape `\%` at line edges (`\%f`, `\%s2`, `\%p1`, `\%z1530`, `\%`).
- **Sigil alias (`\` → `%`):** In Bob Mac Capture, typing `\` after body text/spaces triggers `AliasId::DirectiveMenu` (`\` → `%`), so `\f`, `\f0`, `\s`, `\s3`, `\p2`, `\z1530` all work without Shift. Note that at **column 0 of an empty item**, `\` still aliases to `#` (task-type menu, `AliasId::TaskTypeMenu`); leading-edge directives still work cleanly via literal `%` (`%f Buy milk`). Keep column-0 `\` bound to `#` so task-type capture muscle memory is undisturbed.

---

## 4. Completion & User Experience Design

The core goal is for the expanded `%` system to feel **effortless to discover, impossible to misuse, and visually native to Bob Mac Capture**.

### 4.1 Two-Stage Completion Flow Powered by Existing `CandidateContinuation`

```mermaid
---
title: "How does two-stage directive completion chain?"
accTitle: "Two-stage directive completion flow"
accDescr: "Flow from typing % or backslash into Stage 1 directive menu, branching to instant insertion or continuation-chained Stage 2 pickers for fresh, schedule, priority, and snooze."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  TYPE["`**Type % or backslash**<br/>at a line edge`"]
  S1["`**Stage 1: DIRECTIVES menu**<br/>Bob filters & disables conflicts`"]
  Q{{"`**Needs a value?**`"}}
  INST["`**Instant directives**<br/>%c, %n, %t, %l`"]
  S2["`**Stage 2: Value picker (proposed)**<br/>chained via continuation cursor<br/>%f Fresh · %s Schedule<br/>%p Priority · %z Snooze`"]
  APPLY["`**Insert token**<br/>close menu & preview`"]

  TYPE --> S1
  S1 --> Q
  Q -->|"No"| INST
  Q -.->|"Yes (proposed)"| S2
  INST --> APPLY
  S2 -.->|"pick or type value"| APPLY

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class TYPE,S1,INST focus
  class Q decision
  class S2,APPLY outcome
  class S2 proposed
```

*Caption: Typing `%` (or `\`) opens the Stage 1 directive menu; instant directives insert directly, while parameterized directives return a continuation cursor that immediately chains into a Stage 2 value picker.*

**Key architectural discovery in `bob-mac-capture`:** `CapturePanelModel.swift` (`applySelectedCompletionReplacement`, lines 15468–15504) **already implements generic continuation chaining** via `candidate.recordContinuation` (JSON key `"continuation": { "cursor": N, "next_missing_field": false }`). When Bob attaches `continuation: Some(CandidateContinuation { cursor: start + token.len(), next_missing_field: false })` to a Stage 1 `DirectiveCandidate` (`%f`, `%s`, `%p`, `%z`), Mac Capture automatically splices the token, places the caret right after the letter (with no trailing space), and immediately fires `bob capture-complete` at that cursor — opening Stage 2 seamlessly with zero Swift-side parsing (`decisions:mac-capture-is-a-thin-client`)!

### 4.2 Why Both Stages Should Use Unified `CompletionContext::Directive`

Compare two protocol options for Stage 2:
- **Option 1 (Recommended): Unified `CompletionContext::Directive` with additive metadata.** Stage 1 and all four Stage 2 pickers (`%f`, `%s`, `%p`, `%z`) emit `context: "directive"` with `DirectiveCandidate` rows plus four small additive fields:
  - Response-level `menu_title: Option<String>` (e.g., `"Directives"`, `"Fresh"`, `"Schedule"`, `"Priority"`, `"Snooze"`).
  - Candidate-level `continuation: Option<CandidateContinuation>` (already decoded by `CaptureModels.swift`!).
  - Candidate-level `semantic_kind: Option<&'static str>` (`"directive" | "fresh" | "schedule" | "priority" | "snooze"`) for badge tinting.
  - Candidate-level `group: Option<&'static str>` (for Snooze sub-headers: `"After meetings"`, `"Relative"`, `"Already snoozed"`).
- **Option 2: Four separate `CompletionContext` variants** (`DirectiveFresh`, `DirectiveSchedule`, `DirectivePriority`, `Snooze`).

**Why Option 1 wins decisively:**
1. **Instant forward compatibility:** Even an un-updated `bob-mac-capture` binary already decodes `context: "directive"` and `DirectiveCandidate` (`token`, `name`, `summary`, `detail`, `disabled_reason`, `cursor_after`, `continuation`)! That means `%f`, `%s`, `%p`, AND `%z` (whose `CompletionContext::Snooze` was previously unwired in Mac Capture!) work on day one of the `bob-cli` release, before the thin Swift polish commit even lands.
2. **Free shell completion (`shell.rs`):** `capture_complete/shell.rs` already formats every `DirectiveCandidate` into `full` + `summary · detail`. Adding `nospace: item.continuation.is_some()` gives bash, zsh, and fish instant two-stage tab completion (`bob capture "Call Dan %<TAB>"` → `%s` without trailing space → `<TAB>` → `%s1`, `%s2`, `%s7` with calendar dates!).
3. **Zero client branching:** Mac Capture renders one clean, cohesive directive row component (`CompletionRowContent.swift`) instead of maintaining four near-duplicate SwiftUI switch arms.

*(Note: Once `z:` is retired, `CompletionContext::Snooze` is no longer emitted; its internal candidate builder in `src/native/capture_complete/snooze.rs` stays right where it is and feeds Stage 2 `%z` `DirectiveCandidate` rows!)*

### 4.3 Stage 1 (`%`) Menu Design: Context-Aware & Uncluttered

With 8 directives, a flat static list would feel noisy when half the rows are disabled. Apply three rules:

1. **Contextual visibility & ordering:**
   - Keep `%l` hidden unless the item is a bare URL reference (existing behavior).
   - On **new-task drafts** (the 90% case), order enabled task-lifecycle directives first, followed by general directives: `%f`, `%s`, `%p`, `%z`, `%c`, `%n`, `%t`.
   - On **existing-task drafts** (`@job:email-dan %`), hoist `%z` (Snooze) to row 1; disabled rows sort below enabled rows (and remain discoverable when typed, e.g., `%f` shows `"%f only applies when capturing a new task"`).
   - On **bare URL drafts**, hoist `%l` (Listen) to row 1.
   - On **sealed caret drafts** (`@parent^id@ Summary %`), hoist `%n` ("Create notebook"), `%s`, `%p` above disabled rows.
2. **Live conflict disabling:** Reuse `directive_refusal` (dry-running the parser against the candidate item) so if `%s2` is already present, `%f` and `%z` appear dimmed with their exact conflict explanation while `%p` stays enabled with `"Set priority P1–P4 · keeps %s2 schedule"` and `%c` stays enabled.
3. **Crisp Stage 1 copy (on a new-task draft):**

| Token | Badge Tint | Name | Summary | Detail | On Accept |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`%f`** | Teal (`.directive`) | Fresh | Create as Next `[*]`, skip today's walk | Use `%f0` for Ready `[ ]` (P0). | Chain → `%f` picker |
| **`%s`** | Green (`.schedule`) | Schedule | Defer to another day (`%s` = tomorrow) | Add days, such as `%s3` or `%s7`. | Chain → `%s` picker |
| **`%p`** | Orange (`.priority`) | Priority | Set P1–P4 and roll a schedule date | Bare `%p` = P1; combines with `%s<N>`. | Chain → `%p` picker |
| **`%z`** | Green (`.schedule`) | Snooze | Wake into Today later (`%z1530`, `%z+1h`) | Same-day only; promotes task to Next. | Chain → `%z` picker |
| **`%c`** | Teal (`.directive`) | Clip | Paste clipboard content | Add a count, such as `%c3`, for last three clips. | Insert `%c` |
| **`%n`** | Teal (`.directive`) | Pomodoro note | Add a note to a Pomodoro | *(live active Pomodoro target)* | Insert `%n` |
| **`%t`** | Teal (`.directive`) | Template | Expand this draft once per row | Put a blank line after item 1, then one row per capture. | Insert `%t` |

### 4.4 Stage 2 Value Pickers (The "Beautiful" Part)

Every Stage 2 picker is triggered either by accepting a Stage 1 row via `continuation` OR by typing `%f`, `%s`, `%p`, `%z` (plus any argument prefix) directly in the editor.

#### 1. `%f` — `FRESH` Picker (reads live `freshness.interval` & `freshness.next_interval`)

When cursor is at `%f|` (suppose today is Sun, Nov 29, `next_interval = 1`, `interval = 3`):

| Token | Name | Summary | Detail |
| :--- | :--- | :--- | :--- |
| **`%f`** | Fresh · Next `[*]` | Skips today's walk; due in NEXT tomorrow (Mon, Nov 30) | Stamps `[fresh:: 2026-11-29]` and sets status to `[*]`. |
| **`%f0`** | Fresh · Ready `[ ]` (P0) | Skips NEW; due in ROTTEN in 3 days (Wed, Dec 2) | Stamps `[fresh:: 2026-11-29]` and keeps status `[ ]`. |

- On a new `@route:id` task (`Fix bug @dev:fix-bug %f|`): `%f` is enabled and `%f0` is disabled (`"@dev:fix-bug links as Next ([*]); use %f instead of %f0"`).
- Typing `0` filters cleanly to `%f0`. Accepting inserts `%f` or `%f0` (plus a trailing space at leading edge) and closes the menu.

#### 2. `%s` — `SCHEDULE` Picker (live calendar dates + arbitrary `%s<N>` preview)

When cursor is at `%s|` (empty query — suppose today is Thu, Dec 3):

| Token | Name | Summary | Detail |
| :--- | :--- | :--- | :--- |
| **`%s`** | Tomorrow *(default)* | Fri, Dec 4 (+1d) | Same as `%s1`; starts Blocked `[?]`. |
| **`%s2`** | In 2 days | Sat, Dec 5 | Starts Blocked `[?]`. |
| **`%s3`** | In 3 days | Sun, Dec 6 | Starts Blocked `[?]`. |
| **`%s4`** | Next Monday | Mon, Dec 7 (+4d) | *(Dynamic weekday anchor — inserted only when Next Monday isn't already in `+1/+2/+3/+7`!)* |
| **`%s7`** | Next week | Thu, Dec 10 (+7d) | Starts Blocked `[?]`. |
| **`%s14`** | In 2 weeks | Thu, Dec 17 (+14d) | Starts Blocked `[?]`. |
| **`%s30`** | In 30 days | Sat, Jan 2, 2027 | Starts Blocked `[?]`. |

- **Live typed preview:** If the user types `%s10|`, Bob synthesizes a top live row **`%s10` · In 10 days · Sun, Dec 13, 2026** so the user sees the exact weekday and calendar date *before* pressing Return!
- If the user types `%s0|`, Bob shows **`%s0` · Today (Blocked `[?]`) · Thu, Dec 3** with clear explanation (`"Schedules for today as Blocked; drop %s0 for an active task"`).
- If `%p<N>` is already on the item, each row's detail updates dynamically: `"Pins schedule to Fri, Dec 4 instead of rolling P2 (8–30d)"`!

#### 3. `%p` — `PRIORITY` Picker (config-driven via `load_priority_property`)

When cursor is at `%p|` (suppose today is Sun, Nov 29, standard P1–P4 config):

| Token | Name | Summary | Detail |
| :--- | :--- | :--- | :--- |
| **`%p1`** | P1 · High *(default)* | Rolls 2–7 days (Dec 1 – Dec 6) | Bare `%p` also means P1; starts Blocked `[?]`. |
| **`%p2`** | P2 · Medium | Rolls 8–30 days (Dec 7 – Dec 29) | Starts Blocked `[?]`. |
| **`%p3`** | P3 · Low | Rolls 31–90 days (Dec 30 – Feb 27) | Starts Blocked `[?]`. |
| **`%p4`** | P4 · Lowest | Rolls 91–365 days (Feb 28 – Nov 29, 2027) | Starts Blocked `[?]`. |

- **Schedule-aware copy:** When `%s3` is already on the item, summaries switch to `"Priority medium · keeps %s3 schedule (Wed, Dec 2)"` instead of promising a random roll.
- **Missing/broken config:** Displays a single disabled row explaining the `priority_property` config issue rather than an empty popup.

#### 4. `%z` — `SNOOZE` Picker (meetings + relative offsets + live clock preview)

Reuses `src/native/capture_complete/snooze.rs` with replacements prefixed by `%z` and grouped with `group`:
- **Group `After meetings`:** e.g. **`%z1530` · 15:30 · After Yogi interview** *(detail: `in 1h 12m`)*
- **Group `Relative`:** **`%z+30m` · +30m · Today at 14:48**, **`%z+1h` · +1h · Today at 15:18**, **`%z+2h` · +2h · Today at 16:18**
- **Group `Today's snoozes`:** existing active `## Snoozed` target times from today's daily note (deduped against meetings)
- **Live typed preview:** When the user types a custom time (`%z3p|`, `%z1730|`, `%z+45m|`), run `parse_snooze_when(query, clock)`:
  - Valid → top row **`%z3p` · Today at 15:00 · Wakes in 42m**!
  - Past or past-midnight → disabled teaching row (`"10:00 has passed — same-day only; use %s for tomorrow"`), giving instant feedback while typing rather than waiting for submit!

### 4.5 Visual Polish in Bob Mac Capture & CLI

1. **Semantic Editor Highlighting (`CaptureEditorPalette.swift`):**
   Keep `CaptureSpan.kind == "directive"` and inspect `span.directive` inside `captureSemanticCategory(forSpan:)` so the editor preserves Bryan's established color language with zero new hue clutter:
   - `"schedule"`, `"snooze"` → `.schedule` (**green**)
   - `"priority"` → `.priority` (**orange**)
   - `"fresh"`, `"clip"`, `"note"`, `"template"`, `"listen"` → `.directive` (**teal**)
   - Completion badges resolve through the exact same `CaptureEditorPalette.color(for:)` map via `candidate.semanticKind`, so the 8-row `%` menu immediately color-codes green (time/schedule/snooze), orange (priority), and teal (fresh/directives)!
2. **Live Task Preview & CLI Output:**
   - Add additive `fresh: Option<String>` on `CaptureItemResult` (`src/native/capture/output.rs`) and `fresh: String?` on `CaptureCommandSuccess` (`CaptureModels.swift`), matching the existing `fresh` key already used on `CaptureProjectTaskMove` and `CaptureTransferMovedTask`.
   - In Mac Capture's preview header (`CapturePanelView.swift`), show a compact teal capsule when `success.fresh != nil`: **`Fresh · Next`** (for `*`) or **`Fresh · P0`** (for ` `), while the task card itself already renders the blue `circle.inset.filled` Next icon (`[*]`) vs muted `circle` Ready icon (`[ ]`) and the exact `[fresh:: YYYY-MM-DD]` line from `--dry-run`.
   - In human CLI output (`bob capture` / `bob capture --dry-run`), print `Fresh: 2026-11-29 (Next)` or `Fresh: 2026-11-29 (Ready)` cleanly alongside `Scheduled:` and `Priority:`.
3. **One-Click Migration Quick-Fixes (`DiagnosticRewrite`):**
   - `s:1` → `%s`, `s:3` → `%s3`
   - `z:1530` → `%z1530`, `z:` → `%z`
   - `$` → `%p1` (or `%p`), `$2` → `%p2`, `p:2` → `%p2`
   - `%s:2` → `%s2`, `%p:2` → `%p2`, `%z:1530` → `%z1530`

---

## 5. Architecture & Cross-Repo Implementation Blueprint

### 5.1 `bob-cli` Changes

1. **Grammar & Lexer (`src/native/capture_language/`):**
   - `mod.rs`: Bump `GRAMMAR_REVISION` `34` → `35`.
   - `directive.rs`:
     - Extend `DirectiveKind` with `Fresh { ready: bool }`, `Schedule { days: usize }`, `Priority { level: NonZeroUsize }`, `Snooze { raw: String }`.
     - Add `DirectiveOccurrence::IncompleteValue { family, span }` (for bare `%z`) and colon-typo diagnostics with `DiagnosticRewrite` (`%s:`, `%p:`, `%z:`).
     - Extend `Directives` struct with `fresh: Option<FreshDirective>`, `scheduled_offset: Option<usize>`, `priority_level: Option<usize>`, `snooze: Option<SnoozeIntent>`.
     - **Fix `resolve()`** (lines 489–504): check per-family duplicate discriminants across all 8 families, then report `Incomplete` / `IncompleteValue` / `Unknown` / `Invalid` cleanly without ever emitting a false `"directive (%c)"` duplicate error when composing directives.
     - Add `directive_name(kind)` helper returning `"clip" | "note" | "template" | "listen" | "fresh" | "schedule" | "priority" | "snooze"` for `capture-parse` span stamping.
   - `markers.rs` & `snooze.rs`:
     - Retire `s:<N>` (`retired_schedule_marker`) and `z:<Z>` (`retired_snooze_marker`) with `DiagnosticRewrite` to `%s<N>` / `%z<Z>`.
     - Update `$<N>` in `markers.rs`: release `$5+` (beyond configured levels) and decimals to prose; emit `retired_priority_marker` + `DiagnosticRewrite` for bare `$` and `$1`–`$4` (or full release if Bryan chooses); keep `\$` unescape for that range; update legacy `p:<N>` teaching message to recommend `%p<N>`.
     - Keep `parse_snooze_drop_token` (`@route:id!`) and snooze conflict error constructors (updating their wording from `z:`/`s:`/`$` to `%z`/`%s`/`%p`).
   - `item.rs`, `editor_parse.rs`, `target_runs.rs`, `record.rs`, `project_tasks.rs`, `dependencies.rs`:
     - Wire `directives.fresh`, `directives.scheduled_offset`, `directives.priority_level`, `directives.snooze` into `ParsedCaptureText` and editor state (eliminating duplicate extraction in `markers.rs` / `target_runs.rs`).
     - Fix `SeenMarkers` in `editor_parse.rs:252` so distinct `SpanKind::Directive` spans don't collide on `self.clip`.
     - Replace hardcoded `matches!(token, "%c" | "%n" | "%l")` in `record.rs:578` with `directive::is_directive_token`.
     - Enforce the compatibility matrices (§3.3–§3.4) identically in `item.rs` and `editor_parse.rs` (including project-note child bullets in `project_tasks.rs`).
     - In `capture_parse.rs::stamp_directive_spans`, stamp `span.directive` for all 8 directive names (and omit `directive` for bare `%` or unknown tokens).
2. **Completion (`src/native/capture_complete/`):**
   - `model.rs`: Add optional `continuation: Option<CandidateContinuation>`, `semantic_kind: Option<&'static str>`, and `group: Option<&'static str>` to `DirectiveCandidate`, plus optional `menu_title: Option<String>` on `CaptureCompleteResult`.
   - `capture_language/completion.rs`: Ensure `directive_completion_field_at` covers all `%` tokens (including `%f`, `%f0`, `%s...`, `%p...`, `%z...`, and `%z:`/`%s:`/`%p:`) and remove the legacy `z:` trigger for `CompletionContext::Snooze`.
   - `directives.rs`: Split cleanly into Stage 1 (`%` / prefix matching across the 8-directive roster with contextual ordering and conflict disabling) and Stage 2 builders (`fresh_candidates`, `schedule_candidates`, `priority_candidates`, `snooze_candidates` delegating to `snooze.rs` + live `parse_snooze_when`).
   - `shell.rs`: Honor `nospace: item.continuation.is_some()` on `Directive` shell rows so Stage 1 → Stage 2 tab completion chains cleanly in bash/zsh/fish.
3. **Execution & Output (`src/native/capture/` & `src/native/snooze/`):**
   - `capture/plan.rs`:
     - Thread `fresh: Option<FreshMode>` (`Next` / `Ready`) into new-task formatting (`format_task_line`, `format_task_with_block_id_line`, `format_pomodoro_task_line`, and project-note child task formatting).
     - Set status `"*"` for `FreshMode::Next`, `" "` for `FreshMode::Ready` (refusing `%f` into blocked projects and `%f0` when `*blocks` inherits Next).
     - Apply `freshness::stamp_fresh(&line, today)` as the final line-formatting step so `[fresh:: YYYY-MM-DD]` always lands in canonical position before `[created::...]`.
     - Populate `CaptureItemResult.fresh = Some(date_string(today))` and `status_symbol` / `status_name` on fresh new tasks.
   - `capture/output.rs`: Serialize additive `fresh` (with `skip_serializing_if = "Option::is_none"`) and display `Fresh: YYYY-MM-DD (Next|Ready)` in human output.
   - `snooze/when.rs` & `capture/snooze.rs`: Update `"Schedule (s:)"` → `"Schedule (%s)"` and `"use \`s:1\` for tomorrow"` → `"use \`%s\` for tomorrow"`.

### 5.2 `bob-mac-capture` Changes (Thin Client)

- `Sources/CaptureCore/CaptureModels.swift`:
  - Decode additive `fresh: String?` on `CaptureCommandSuccess`.
  - Decode additive `menuTitle: String?` on `CaptureCompletionResponse` and `semanticKind: String?` / `group: String?` on `CaptureCompletionCandidate` (note `recordContinuation` already decodes `"continuation"`!).
- `Sources/BobMacCapture/CapturePanelView.swift` & `CaptureEditorPalette.swift`:
  - Map `span.directive` (`"schedule"` / `"snooze"` → `.schedule`, `"priority"` → `.priority`, `"fresh"` / others → `.directive`) in `captureSemanticCategory(forSpan:)`.
  - Render a subtle teal `Fresh · Next` / `Fresh · P0` capsule in `standardHeader` when `success.fresh != nil`.
- `Sources/CaptureCore/CompletionRowContent.swift` & `CaptureCompletionMenu.swift`:
  - Tint directive token badges by `candidate.semanticKind` (falling back to `.directive`).
  - Use `response.menuTitle` (falling back to `"Directives"`) for the menu header, and render lightweight group dividers when `DirectiveCandidate.group` is present (for `%z` Snooze).
- Verify exact-SHA macOS CI green via GitHub Actions (`scripts/dev/macos-ci-check` / `/sase_monitor`) per `bob-mac-capture` project rules.

### 5.3 `bob-plugins`, Docs, and Rollout Sequence

- **`bob-plugins`:** Update the shared snooze refusal string in `plugins/bob-navigation-hotkeys/src/743-snooze-card-model.js:221` (`"Schedule (s:)"` → `"Schedule (%s)"`) and sync via `bob plugins sync`.
- **Docs & Decision Records:**
  - Update `docs/reference/capture-syntax.md`, `docs/capture.md`, `docs/freshness.md`, `docs/snooze.md`, and CLI `--help` text.
  - Add/update decision records (`capture-sigils-say-where-what-how`, `ready-is-freshness-gated`, `task-lanes-are-sticky`).
- **Release & Rollout Sequencing (`decisions:bob-cli-releases-ride-a-daily-train`):**
  1. Ship **`bob-cli`** with a `!` Conventional Commit (breaking CLI capture grammar change: retiring `s:`, `z:`, `$` and bumping `GRAMMAR_REVISION` to `35`). Because Stage 1 and Stage 2 both use `CompletionContext::Directive` + `CandidateContinuation`, **existing `bob-mac-capture` immediately gets working Stage 1 + Stage 2 completion for `%f`, `%s`, `%p`, `%z` and live dry-run preview of `[*]` / `[fresh::]`** even before the Mac app updates!
  2. Ship **`bob-mac-capture`** polish (per-directive colors, `menu_title`, `%z` group headers, `Fresh` preview pill) — forward- and backward-compatible with older `bob-cli` because all new JSON fields are additive and optional.
  3. Ship **`bob-plugins`** copy update (`s:` → `%s` in snooze refusal string).

### 5.4 Verification Checklist

- **Lexer & parity tests:** `bob capture` and `bob capture-parse` agree byte-for-byte on every valid, incomplete, conflicting, retired, colon-typo, and leading/trailing-edge form (`%f`, `%f0`, `%s`, `%s0`, `%s7`, `%p`, `%p2`, `%z1530`, `%z+1h`, `%p2 %s3 %c`, `%f %c`, `Buy milk %f %`, `Pay Bob $50`).
- **Freshness placement & walk tests:** Verify `[fresh:: YYYY-MM-DD]` precedes `[created::YYYY-MM-DD]` and `^id`; verify `%f` task skips today's walk and enters `NEXT` on `today + next_interval`, while `%f0` skips `NEW` and enters `ROTTEN` on `today + interval`.
- **Completion tests:** Stage 1 ordering & conflict disabling, Stage 2 live dates (`%s5`), config-driven priority windows (`%p` with and without `%s3`), live snooze time validation (`%z3p` vs past time), and shell `nospace` chaining (`shell.rs`).
- **Mac Capture Swift tests & macOS CI:** Decoding of additive fields, semantic span coloring, continuation chaining `%` → `%f`/`%s`/`%p`/`%z`, and `Fresh` preview pill.

---

## 6. Recommended Solution

Proceed with the migration and `%f` / `%f0` feature using the unified `%` directive architecture designed above:

1. **Add `%f` (Fresh + Next `[*]`) and `%f0` (Fresh + Ready `[ ]`, P0)** on new tasks (including new `@route:id` tasks for `%f`, list bullets, project-note child task bullets, and `%t` templates), stamping `[fresh:: YYYY-MM-DD]` canonically via `freshness::stamp_fresh` and exposing additive `fresh` in capture JSON/human output.
2. **Migrate `s:<N>` → `%s` / `%s<N>` (default `1`), `z:<Z>` → `%z<Z>`, and `$`/`$<N>` → `%p` / `%p<N>` (default `1`)** inside `directive.rs`, fixing `directive::resolve` multi-directive handling and `SeenMarkers` first.
3. **Retire old forms cleanly with `DiagnosticRewrite` quick-fixes** — hard retirement for `s:<N>` and `z:<Z>`, selective retirement for `$`/`$1`–`$4` while immediately releasing `$5+` currency to literal prose, updated `p:<N>` teaching copy, and dedicated `%s:`/`%p:`/`%z:` colon-typo quick-fixes.
4. **Build two-stage completion (`%` → `%f`/`%s`/`%p`/`%z`) through unified `CompletionContext::Directive` + `CandidateContinuation`**, with live review dates (`%f`), live weekday calendar dates & arbitrary `%s<N>` preview (`%s`), config-driven P1–P4 windows (`%p`), and grouped meeting/relative/live-clock snooze suggestions (`%z`) — paired with Mac Capture semantic palette tinting (`.schedule` green, `.priority` orange, `.directive` teal) and `Fresh` preview capsules.

### Two Quick Confirmations Before Implementation

1. **Confirm `%f`'s `next_interval: 1` review cadence:** Are you happy with `%f` skipping *today's* walk and surfacing *tomorrow* in `NEXT` (the existing `next_interval: 1` behavior for Next tasks), while `%f0` stays quiet for `freshness.interval` days before `ROTTEN`?
2. **Confirm `$` retirement preference:** Do you prefer **selective retirement** (`$5+` immediately becomes literal prose like `Pay Bob $50`, while `$` and `$1`–`$4` trigger a quick-fix teaching error to `%p1`–`%p4` during migration), or **full day-one release** (no `$` error at all, freeing even `$2` immediately at the cost of silently capturing a muscle-memory `$2` as literal text)?
