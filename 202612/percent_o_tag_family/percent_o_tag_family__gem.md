# Research & Design: `%o:<tag>` Obsidian Tag Directive (`^o-tag-directive`)

**Date:** 2026-12-15
**Task:** `^o-tag-directive` in `~/bob/bob.md`
**Scope:** `bob-cli`, `bob-mac-capture`, `chezmoi` (`home/dot_config/bob/config.yml`), and `sase/memory/decisions/`
**Governing decisions:** `decisions:capture-percent-o-writes-off` (superseded by this design), `decisions:capture-sigils-say-where-what-how`, `decisions:capture-task-directives-are-line-owned`, `decisions:capture-clip-is-line-owned`, `decisions:capture-reserves-clock-tags`, `decisions:capture-expands-unique-type-prefixes`, `decisions:type-accelerators-claim-one-letter`, `decisions:route-scopes-expand-unique-word-boundary-matches`, `decisions:route-scopes-cover-task-homes`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:mac-capture-is-a-thin-client`, `decisions:off-clock-follows-tag-then-note-default`, `decisions:bob-cli-releases-ride-a-daily-train`.

---

## 1. Executive Summary

Unifying tag-writing capture directives into **`%o:<tag>`** is **a strong, timely architectural move** — not just cosmetic cleanup, but the right fix for two scaling problems that just became acute on 2026-12-14 when `%a` shipped (`8e9839b5f`) alongside `%o` (`e9126cf44`):

1. **Single-letter directive exhaustion and code duplication.** Ten of 26 `%` letters are already claimed (`%c`, `%n`, `%t`, `%l`, `%f`, `%s`, `%z`, `%p`, `%o`, `%a`), spilling Stage 1 of the `%` menu past Bob Mac Capture's 9-row layout ceiling, while `#agent_plan`, `#agent_research`, `#on`, `#hide`, and personal tags still have no `%` directive at all. Each new tag directive previously duplicated a `DirectiveKind`, a `SpanKind`, a `TerminalMarkers` field, a `SeenMarkers` flag, a `*_policy.rs` module, and a `plan.rs` splice block.
2. **Edge `#` is owned by task types.** Because free `#<word>` at a capture edge sets `[type:: ...]` with 1-key auto-expansion (`#b`→`BUILD`, `#c`→`CHORE`, `#f`→`FIX`, `#l`→`CLEAN`, `#m`→`MEET`, `#p`→`PLAN`, `#r`→`READ`, `#t`→`TEST`, `#w`→`WRITE`), typing `#hide`, `#pre`, `#post`, `#context/home`, or `#work` at a capture edge either refuses (`type_not_configured`) or triggers the wrong task-type expansion.

**Key critique findings and adjustments (A1–A9):**
- **The prefix-shadowing trap (A5):** Bryan's own agent tags (`agent`, `agent_plan`, `agent_research`) expose a critical flaw in naive prefix auto-expansion: `agent` is a strict prefix of `agent_plan` and `agent_research`, so pure prefix matching **never** auto-expands `agent` and takes 7 keystrokes (`agent_p` / `agent_r`) for the other two. Combining **Rule B word-boundary matching** (splitting on `_`, `-`, `/`, reused from `@<digit>` route scopes) with **optional one-letter accelerators** (reused from `capture.type_accelerators`) and **overtype absorption** makes **both** the fast unshifted path (`\o;a` → `%o:agent`, `\o;p` → `%o:agent_plan`, `\o;r` → `%o:agent_research`, `\o;h` → `%o:hide`) and literal typing (`%o:agent_plan`) work without a single Backspace.
- **Retire bare `%o` cleanly (A1):** Keeping bare `%o` as shorthand for `#off` while `%o:<tag>` means "Obsidian tag" creates a dual-meaning pun and a silent mis-tagging footgun. An audit of Bryan's live vault (`~/bob`) found **`#off` on 0 open tasks** (5 non-done, 3 in `done/`), because `offclock: true` on `love.md` handles routine off-clock work (`decisions:off-clock-follows-tag-then-note-default`). Retiring both bare `%o` (incomplete, with a 1-click rewrite to `%o:off`) and `%a` (retired teaching error with a 1-click rewrite to `%o:agent`) yields one unambiguous directive (`%o` = Obsidian tag) and shrinks Stage 1 back to 9 rows.
- **Multi-tag lines, dedicated completion context, and thin-client beauty (A2, A4, A8):** A single task line can carry multiple distinct `%o:<tag>` directives (`%o:agent %o:hide %o:off`) while enforcing duplicate, clock-conflict, and agent-mode exclusivity guards. Giving `%o:` its own **`obsidian_tag`** completion context (like `%z` → `snooze`) unlocks zero-debounce auto-apply on Mac Capture, compact color-badged rows with underlined accelerators, and two-part editor syntax spans (`obsidian_tag_sigil` `%o:` muted + `obsidian_tag` `<tag>` in Bob's semantic `Hue`).

---

## 2. Ground-Truth Inventory

### 2.1 Current Capture Tag Architecture (`bob-cli`, grammar 49)

| Component | Current implementation | Limitation |
|---|---|---|
| Directive lexer (`src/native/capture_language/directive.rs`) | Separate `DirectiveKind::OffClock` (`%o`) and `DirectiveKind::AgentRequest` (`%a`); each takes no argument and allows at most one per line. | Every new tag requires a new `%` letter, enum variant, and grammar bump. |
| Shape policies (`src/native/offclock_policy.rs`, `src/native/agent_request_policy.rs`) | Two near-identical modules rejecting non-`NewTask` shapes via `capture_shape.rs`. | Pure structural duplication. |
| Reserved edge tags (`src/native/reserved_tags.rs`, `clock_tags.rs`, `agent_tags.rs`) | Hardcoded `Clock` (`#off`, `#on`, `#offclock`, `#off-clock`, `#untracked`) and `AgentRequest` (`#agent`, `#agent_plan`, `#agent_research`) families stay literal at item edges; `agent_tags::refuse_added_for_agent` blocks agents from adding any request tag. | Covers only 2 built-in families; `#agent_plan`, `#agent_research`, `#on`, `#hide`, and personal tags have no `%` directive. |
| Completion (`src/native/capture_complete/directives.rs`) | Stage 1 lists 4 Item rows (`%c`, `%n`, `%t`, `%l`) + 6 Task rows (`%f`, `%s`, `%z`, `%p`, `%o`, `%a`) = 10 rows. `%o` and `%a` have no Stage 2 and no `auto_apply`. | Exceeds Mac's 9-row Stage-1 comment; no tag picker or auto-expand. |
| Sigil aliases (`src/native/capture_language/rewrite.rs`, `alias_tip.rs`) | `\` → `%` (`DirectiveMenu`); `;` → `:` (`LinkAfterRoute`, `TaskLinkItem`, `MoveBulletColon`) and `*` (`BlockedTask`). Reverse check (`sigil_alias_tip_with`) already maps `:` → `;`. | `;` after `%o` is not yet wired to `:` in `expand_semicolon_colon_alias`. |
| Planner splice (`src/native/capture/plan.rs` L3438–3503) | Appends `#off` then `#agent` onto `parsed_item.parsed.body` before `format_task_line_with_status` adds `[type::]`, `[created_at::]`, `[created::]`, `[priority::]`, `[scheduled::]`, `[fresh::]`, `^id`. | Hardcoded two-branch splice; already guarantees byte-for-byte parity with trailing `#<tag>`. |

### 2.2 Live Vault Tag Census (`~/bob`, 2026-12-15)

Scanning all Markdown files in `~/bob` (skipping frontmatter, code fences, inline code, and Markdown links) reveals how Obsidian tags are actually used:

| Tag category | Open tasks (non-`done/`) | All tasks (non-`done/`) | `done/` tasks | Notes / takeaway |
|---|---:|---:|---:|---|
| Bob-managed structural | `#task` (627), `#prj_is_blocked` (78), `#prj` (47), `#ref` (37), `#chapter` (16) | `#task` (1666), `#ref` (393), `#prj` (107), `#prj_is_blocked` (79), `#chapter` (30) | `#task` (4705), `#ref` (569) | Owned by Bob automation — **must be blocked** from `%o:<tag>`. |
| User-authored Bob-semantic | `#hide` (47), `#gtd` (21), `#pre` (15), `#periods` (6), `#post` (4), `#browser` (4), `#terminal` (2), `#sync` (1), `#init` (1), `#intentions` (1) | `#hide` (378), `#gtd` (59), `#pre` (35), `#browser` (12), `#periods` (10), `#post` (7), `#off` (5), `#terminal` (5) | `#gtd` (715), `#pre` (580), `#browser` (142), `#post` (125), `#off` (3), `#awaiting_reply` (1) | `#hide` is by far the most common manual task tag (47 open / 378 total), yet impossible to type at a capture edge today without `\#hide`. `#off` is rare (0 open) thanks to `offclock: true` note defaults. |
| Agent request family (shipped 2026-12-14) | 0 (brand new) | 0 | 0 | `#agent`, `#agent_plan`, `#agent_research` (`bob agents requests` / `bob agents bind`). Primary immediate driver of `%o:<tag>`. |
| Personal / hierarchical tags | `#dad` (3), `#person/abby` (2), `#person/jenika` (1), `#car` (1), `#dev` (1), `#home` (1), `#athena` (1) | `#context/home` (8), `#dev` (6), `#wip` (4), `#dad` (3), `#home` (2), `#love` (2), `#person/abby` (2), `#read` (1) | `#sase` (100), `#read` (11), `#work` (9), `#love` (8), `#person/jenika` (5), `#context/home` (4) | Hierarchical `/` tags (`context/home`, `person/abby`) are real in Bryan's vault; `#read` and `#build` overlap configured `types:` (`READ`, `BUILD`). |

### 2.3 Mac Capture & Chezmoi Baseline

- **`bob-mac-capture` (`Sources/CaptureCore/CaptureTypeExpansion.swift`, `CapturePanelModel.swift`):**
  - `CaptureTypeExpansionContext` gates zero-debounce analysis and `auto_apply` purely on Bob's `response.context` (`task_type`, `pomodoro_start_name`, `pomodoro_past_name`, plus `route` with `route_scope`). No Swift-side grammar sniffing.
  - `CapturePanelController.swift` L1519 already forwards `;` to `bob capture-rewrite`, so `%o;` → `%o:` works with **zero** new keyboard interception in Swift.
  - `CapturePanelModel.swift` L28179 lists `"off_clock"` in `completionSpanKinds` and `CaptureEditorPalette.swift` L100 paints `.offClock` muted gray — notably, `"agent_request"` had not even landed on the Mac yet, so replacing both with a unified `obsidian_tag` span carrying Bob's `hue` avoids an extra Mac follow-up for `%a`.
  - `CompletionRowContent.swift` L1457 gracefully renders unknown completion contexts using `candidate.label ?? candidate.replacement`, giving safe forward degradation if `bob` upgrades before the Mac app.
- **`chezmoi` (`home/dot_config/bob/config.yml`):**
  - Already keeps all capture authoring preferences under `capture:` (`clipboard_history`, `copy_template`, `type_leads`, `type_accelerators`, `route_scopes`, `route_scope_expand`), each loaded independently and tolerantly in `src/native/config/capture.rs` and ignored by older `bob` builds.

---

## 3. Plan Critique & Alternatives Evaluated

### 3.1 Is `%o:<tag>` a Good Idea?

**Yes — unequivocally.** It consolidates a growing family of one-off single-letter directives into one scalable, config-driven surface that aligns cleanly with `decisions:capture-sigils-say-where-what-how` (`%` = how), `decisions:capture-task-directives-are-line-owned`, and `decisions:mac-capture-is-a-thin-client`.

### 3.2 Alternative Approaches Considered

| Alternative | How it would work | Why it is worse than `%o:<tag>` |
|---|---|---|
| **A. Make configured `#<tag>` work directly at item edges** (generalize `reserved_tags.rs`) | Put user tags in `config.yml`; treat `#hide`, `#pre`, `#context/home`, etc. as literal tags instead of task types. | **Breaks `#` task-type auto-expansion.** In Bryan's `config.yml`, 9 letters (`b,c,f,l,m,p,r,t,w`) already expand on 1 key after `#`. Typing `#pre` expands `#plan Plan ` on `p`; `#context/home` expands `#chore Buy ` on `c`; `#read` collides identically with `READ`. Also provides no tag completion menu without polluting the `#` Task Type menu. |
| **B. `%#<tag>` instead of `%o:<tag>`** | `%#agent`, `%#off`, `%#hide` (with `\`→`%`, `/`→`#`). | Strongest syntactic rival (1 character shorter, visual `#`, no colon mismatch with `%s`/`%p`/`%z`). **Loses on 4 counts:** (1) Shifted `%#` requires two adjacent number-row chords (`Shift+5` then `Shift+3`); unshifted `\/` uses right-pinky top-row then bottom-row. (2) `#` is a glob metacharacter in zsh `EXTENDED_GLOB` (and Bob ships zsh completion!). (3) Breaks the `%<letter>` Stage-1 directive filter (`%c %n %t %l %f %s %z %p %o`). (4) Still leaves bare `%o` (`#off`) as an awkward special-case duplicate unless bare `%o` is retired anyway. |
| **C. `%o<tag>` (no colon)** | `%oagent`, `%ooff`, `%ohide` (like `%s3`, `%p2`, `%z1530`). | Unreadable for letter-led arguments (`%ooff`, `%oon`, `%oagent` look like typos). `%s3`/`%p2`/`%c3`/`%f0` work without `:` only because digit-led arguments supply a natural visual boundary. |
| **D. `##<tag>`** | `##agent`, `##off`, `##hide`. | Collides with Markdown H2 headings (`type_marker.rs` explicitly keeps `##…` prose), collides with `//` Go To Notes at blank drafts, and disappears from the `%` menu. |
| **E. Keep bare `%o` as shorthand for `#off` alongside `%o:<tag>`** | `%o` writes `#off`; `%o:agent` writes `#agent`. | Creates a dual-meaning pun (`o` = "off-clock" bare, "Obsidian tag" with `:`) and a silent mis-tagging footgun if you press Return after `%o`. Vault data shows `#off` on **0 open tasks** — retiring bare `%o` costs almost nothing and yields a crisp mental model matching `%z` (incomplete until completed). |
| **F. Keep `%o:` inside `CompletionContext::Directive`** | Reuse `DirectiveCandidate` rows for Stage 2 tag picking. | Forces either all `%` directives to skip debounce or Swift to sniff `%o:` (violating `decisions:mac-capture-is-a-thin-client`), inherits `Directive`'s always-`"none"` `initial_selection` (blocking Tab/Return on filtered queries), and forces chunky 60 pt 3-line directive rows instead of a compact tag picker. |

---

## 4. Justified Adjustments to Requirements

All adjustments below refine Bryan's `^o-tag-directive` checklist so the implementation is intuitive, reliable, and free of subtle traps:

| ID | Adjustment | Rationale |
|---|---|---|
| **A1** | **Retire bare `%o` alongside `%a`**, both with `DiagnosticRewrite`s (`%o` → `%o:off`, `%a` → `%o:agent`), while keeping direct edge `#off`/`#on`/`#agent`/`#agent_plan`/`#agent_research` working. | Eliminates dual-meaning `%o` and silent `#off` mis-tagging; follows the retired-marker teaching-error precedent (`decisions:capture-task-directives-are-line-owned`); supersedes `decisions:capture-percent-o-writes-off`. |
| **A2** | **Allow multiple distinct `%o:<tag>` directives on one physical line** (`%o:off %o:agent %o:hide`), refusing exact duplicates and built-in family conflicts (`off` vs `on`, multiple `agent*` modes). | Tasks legitimately carry multiple tags. Existing single-slot booleans (`off_clock`, `agent_request`) would wrongly reject combining tags. |
| **A3** | **Implement `%o;` as a live `bob capture-rewrite` sigil alias (`;` → `:`)**, never a second grammar syntax; pasted/CLI `%o;tag` refuses with a 1-click rewrite to `%o:tag`. | Matches every other `;`→`:` alias in Bob (`@route;id`, `;`, `- ;`), automatically earns Bob's reverse alias-tip lesson (`AliasId::DirectiveTagColon`), and keeps one canonical grammar. |
| **A4** | **Give `%o:` a dedicated `obsidian_tag` completion context** (like `%z` → `snooze`), keeping `%o` (before `:`) as the filtered Stage-1 directive row whose accept inserts `%o:` with continuation. | Unlocks zero-debounce auto-apply in Mac Capture without syntax sniffing, clean exact-match `initial_selection: "none"`, compact ~38 pt rows, and clean zsh grouping. |
| **A5** | **Use Rule B word-boundary matching (`_`, `-`, `/`) + optional 1-letter `accelerator` + `overtype` absorption** for `%o:` auto-expansion. | Fixes the `agent` / `agent_plan` / `agent_research` prefix-shadowing trap and supports hierarchical Obsidian tags (`context/home`, `person/abby`). Makes both `\o;a`/`\o;p`/`\o;r` (4 unshifted keys) and literal `%o:agent_plan` seamless. |
| **A6** | **Configure under `capture.tags` with built-in defaults when absent, explicit override when present, and a structural-tag blocklist** (`task`, `prj`, `prj_is_blocked`, `chapter`, `ref`, `unacked`, `now`, deprecated clock aliases). Never auto-reserve user tags in `reserved_tags.rs`. | Keeps out-of-the-box CLI/tests working, prevents corrupting Bob-owned structural tags, and prevents user tags like `read` or `pre` from breaking `#<type>` expansion. |
| **A7** | **Preserve all built-in semantic guards in one unified `obsidian_tag_policy.rs`** (clock conflict, single agent request mode per task, `agent_request_refused` when an agent runs `bob capture`). | Generalizing syntax must never weaken Bob's clock or agent-dispatch safety invariants. |
| **A8** | **Emit two-part editor spans (`obsidian_tag_sigil` + hue-tinted `obsidian_tag`) and omit trailing auto-space at end-of-line on expansion.** | Makes `%o:agent %o:hide` calm and scannable in the editor (`%o:` recedes, tag name wears Bob's `Hue`), and lets `overtype` absorb remaining letters cleanly (matching `@<digit>` task-home scopes). |
| **A9** | **Keep v1 new-task only** (matching `%f`, old `%o`, old `%a`, including task-list bullets and `%t` templates), deferring existing-task tagging (`@route+id %o:tag`) to an additive follow-up. | Avoids existing-task line mutation / running-Pomodoro reconcile complexity in v1; lifting the refusal later is strictly non-breaking. |

---

## 5. Recommended Solution

### 5.1 Capture Grammar & Diagnostics (`bob-cli`, grammar 50)

**Canonical form:** `%o:<tag>` at either edge of a physical line (with only other markers between it and the edge), line-owned like `%f`/`%s`/`%z`/`%p`/`%c`:

```text
bob capture 'Fix flaky test @bob %o:agent'
  → - [ ] #task Fix flaky test #agent [created_at:: 2026-12-15T09:00] [created::2026-12-15]

bob capture '%o:off %o:hide Walk the dog @love %s2'
  → - [?] #task Walk the dog #off #hide [created_at:: 2026-12-15T09:00] [created::2026-12-15] [scheduled::2026-12-17]
```

- **Placement & parity:** The planner (`src/native/capture/plan.rs`) appends each tag in authored order (` #tag1 #tag2`) onto `parsed_item.parsed.body` (trailing whitespace trimmed) before `format_task_line_with_status` adds `[type::]`, `[created_at::]`, `[created::]`, `[priority::]`, `[scheduled::]`, `[fresh::]`, `^id`. Parity with trailing `#<tag>` holds by construction, including Pomodoro create-and-close (`Walk dog @love:walk=x %o:off` → `[off:: Nm]`).
- **Case & escaping:** `%o:` prefix is lowercase-only (`%O:agent` is `unknown_directive`). `<tag>` matches the active catalog ASCII case-insensitively and always emits the canonical configured spelling (`%o:AGENT` → `#agent`). Mid-line `%o:agent` stays prose; `\%o:agent` writes literal `%o:agent`.
- **Multi-tag composition:** Any number of distinct tags compose on one line (`%o:off %o:agent %o:hide`) and with `%f`/`%f0`, `%s`, `%p`, `%z`, `%c`, `%t`, `#type`, `@route^id`, `&`/`*`/`~`/`~~`, `<`, task-list bullets, and new-task Pomodoro links.
- **Scope (v1):** `CaptureShape::NewTask` only. Child lines (notes/reqs under a task) and list headers refuse with line-owned copy.

| Input | Code | Message / `DiagnosticRewrite` |
|---|---|---|
| `%a` (or `%a…`) | `retired_agent_directive` | `` `%a` was replaced by `%o:agent` `` (rewrite → `%o:agent` when `agent` is active) |
| `%o` (bare) | `incomplete_obsidian_tag` | `` `%o` needs a tag: write `%o:<tag>` (for `#off`, write `%o:off`) `` (rewrite → `%o:off` when `off` is active) |
| `%o:` (bare) | `incomplete_obsidian_tag` | `` `%o:` is incomplete: add a tag name (for example `%o:agent`), or write `\%o:` to keep the text `` |
| `%o;<rest>` (pasted/CLI) | `invalid_obsidian_tag` | `` `%o;<rest>` is invalid: write `%o:<rest>` `` (rewrite → `%o:<rest>`) |
| `%off` / `%on` | `invalid_obsidian_tag` | `` `%off` is invalid: write `%o:off` `` (rewrite → `%o:off` / `%o:on` when active) |
| `%o<tag>` (missing `:`, matches catalog) | `invalid_obsidian_tag` | `` `%oagent` is missing `:`: write `%o:agent` `` (rewrite → `%o:agent`) |
| `%o:<unknown>` (near miss, edit distance ≤ 2) | `unknown_obsidian_tag` | `` `%o:agnet` is not a configured tag — did you mean `%o:agent`? `` (rewrite → `%o:agent`) |
| `%o:<unknown>` (no near miss) | `unknown_obsidian_tag` | `` `%o:bogus` is not a configured tag (configure `capture.tags` in config.yml) `` |
| `%o:hide %o:hide` or `… #hide %o:hide` | `duplicate_capture_marker` | `` `%o:hide` writes `#hide`, but this line already has `#hide` — keep one `` |
| `%o:off %o:on` or `… #on %o:off` | `off_clock_conflict` | `` `%o:off` and `#on` conflict on the work clock — keep one `` |
| `%o:agent %o:agent_plan` or `… #agent_plan %o:agent` | `agent_request_conflict` | `` `%o:agent` and `#agent_plan` both request an agent mode — keep one `` |
| Agent-run `%o:agent` / `%o:agent_plan` / `%o:agent_research` | `agent_request_refused` | `agents cannot request agents — ask Bryan to add #agent` (existing `agent_tags` postimage guard) |
| `@route+id %o:agent` (existing task) | `obsidian_tag_existing_task` | `` `%o:agent` tags a new task `#agent`; this item edits an existing task — edit the task line to add `#agent` `` |

### 5.2 Architecture Cleanup in `bob-cli`

| Today (grammar 49) | Proposed (grammar 50) |
|---|---|
| `DirectiveKind::OffClock`, `DirectiveKind::AgentRequest` | Single `DirectiveKind::ObsidianTag { tag: String }` |
| `TerminalMarkers.{off_clock, agent_request}` | Single `obsidian_tags: Vec<ObsidianTagIntent>` (ordered, with byte spans) |
| `SeenMarkers.{off_clock, agent_request}` (`bool`) | `obsidian_tags: BTreeSet<String>` + `clock_kind` + `agent_request_seen` |
| `offclock_policy.rs` + `agent_request_policy.rs` | Single `obsidian_tag_policy.rs` (shared `capture_shape` + built-in clock/agent family guards + generic inline `#tag` duplicate scanner reusing `mask_code_and_markdown_links`) |
| `SpanKind::OffClock`, `SpanKind::AgentRequest` | `SpanKind::ObsidianTagSigil` (`%o:`) + `SpanKind::ObsidianTag` (`<tag>`, carrying optional additive `hue: Option<Hue>` on `Span`) |
| 10 Stage-1 `%` rows (`%o`, `%a` leaf rows) | 9 Stage-1 `%` rows (one `%o:` row with `continuation` into `obsidian_tag`) |

### 5.3 Configuration Schema (`capture.tags`) & Recommended Chezmoi Config

Load `capture.tags` independently and tolerantly in `src/native/config/capture.rs` (same pattern as `capture.route_scopes`, `capture.type_leads`, and `capture.type_accelerators`: invalid entries warn and skip without affecting sibling settings; older `bob` builds ignore the key).

- **Absent key:** Defaults to Bob's built-in semantic capture tags (`agent`, `agent_plan`, `agent_research`, `off`, `on`, `hide`) so out-of-the-box CLI usage and fixtures keep working.
- **Present key:** Authoritative ordered list; `capture.tags: []` explicitly disables `%o:`.
- **Entry shapes** (YAML sequence, preserving menu order — mirrors `relations.cancel_labels` and `copy.templates`):
  - Bare string: `"hide"` or `"context/home"` (inherits built-in description & hue if known to Bob, else plain muted/teal).
  - Rich mapping: `{ tag: agent, description: "…", accelerator: a, color: violet }`.
    - `tag`: required string, omits leading `#`, valid Obsidian tag (`[A-Za-z0-9_/-]+` with ≥1 non-digit, no leading/trailing `/` or `//`), case-insensitively unique, and **not** in the Bob-managed structural blocklist (`task`, `prj`, `prj_is_blocked`, `chapter`, `ref`, `unacked`, `now`, `offclock`, `off-clock`, `untracked`).
    - `description`: optional one-line string (≤ 120 chars); falls back to Bob's built-in description for `agent`, `agent_plan`, `agent_research`, `off`, `on`, `hide`.
    - `accelerator`: optional single ASCII lowercase letter (must appear in `tag`, unique across `capture.tags`).
    - `color`: optional `Hue` slot (`blue`, `orange`, `aqua`, `yellow`, `magenta`, `green`, `violet`, `red`) or `muted` (falls back to built-in hue: `violet` for `agent*`, `muted` for `off`/`hide`, `green` for `on`).

**Recommended `chezmoi` addition** (`home/dot_config/bob/config.yml`, inside `capture:`):

```yaml
  # Obsidian tags for the `%o:<tag>` directive (`\o;` in Mac Capture; docs/capture.md).
  # Order here is the `%o:` menu order. Names omit `#`; quote `"off"`/`"on"` for YAML 1.1
  # highlighters. `accelerator` claims one letter for instant expansion even when another
  # tag shares the prefix (`agent` vs `agent_plan`/`agent_research`). Built-in tags
  # (`agent*`, `off`, `on`, `hide`) inherit default descriptions and colors when omitted.
  # Older bob builds ignore this key.
  tags:
    - tag: agent
      accelerator: a
      color: violet
    - tag: agent_plan
      color: violet        # `p` expands via segment `plan`
    - tag: agent_research
      color: violet        # `r` expands via segment `research`
    - tag: "off"
      color: muted         # `of` expands (or add `accelerator: o`)
    - tag: "on"
      color: green
    - tag: hide
      color: muted         # `h` expands
    # Add personal tags as bare strings or objects whenever desired:
    # - context/home
    # - tag: dad
    #   description: Family / dad task
```

### 5.4 Completion (`obsidian_tag`), Auto-Expansion, and Unshifted Typing Flow

1. **Stage 1 (`%` → `directive` context):** Shows `%o:` (`Obsidian tag`, `"Tag this task with an Obsidian #tag"`, detail naming the configured tags count/preview, `replacement: "%o:"`, `continuation: { cursor, next_missing_field: false }`). Typing `%o` filters Stage 1 to this row; accepting inserts `%o:` and immediately opens Stage 2.
2. **Sigil alias (`%o;` → `%o:`):** Add `AliasId::DirectiveTagColon` (`tipped() == true`, position `"after %o"`) in `expand_semicolon_colon_alias` (`src/native/capture_language/rewrite.rs`), firing only when swapping `;` → `:` at the cursor produces `CompletionContext::ObsidianTag` with an empty query. Zero vault I/O, zero config reads. Typing Shift+`:` automatically triggers Bob's reverse alias-tip lesson teaching `;`.
3. **Stage 2 (`%o:` / `%o:<query>` → `obsidian_tag` context):**
   - `replacement`: covers the full `%o:<query>` token (sigil included), `query`: decoded text after `%o:`.
   - `initial_selection`: `"none"` when `query` is empty **or** when `query` is already an exact complete configured tag at `cursor == replacement.end` (so Return submits instead of re-accepting a complete tag); omitted otherwise (row 0 preselected).
   - `ObsidianTagCandidate` fields (additive, `schema_version: 1`): `tag`, `label` (`"#agent"` — enables graceful fallback on older Mac apps), `description`, `hue`, `accelerator`, `disabled_reason`, `replacement` (`"%o:agent"`, adding a space only when leading and immediately followed by non-whitespace), `cursor_after`.
   - **Ranking:** Empty query uses `capture.tags` config order. Nonempty query ranks: claimed accelerator → exact → prefix → word-boundary segment (`_`, `-`, `/`) → substring, breaking ties by config order.
4. **Auto-expansion (`auto_apply.rs::decorate_obsidian_tag`):**

```mermaid
---
title: "When does a %o: tag query auto-expand?"
accTitle: "Auto-expansion decision rule for %o:tag"
accDescr: "Four checks decide whether a typed %o: query stays an interactive menu or auto-expands with peel and overtype."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Nonempty end query?**`"}}
  Q2{{"`**Claimed 1-letter key?**`"}}
  Q3{{"`**Unique boundary match?**`"}}
  Q4{{"`**Enabled and safe?**`"}}
  MENU["`**Keep menu open**<br/>Exact match clears selection`"]
  EXP["`**Emit auto_apply**<br/>Expand, arm peel and overtype`"]
  Q1 -->|No| MENU
  Q1 -->|Yes| Q2
  Q2 -->|Yes| Q4
  Q2 -->|No| Q3
  Q3 -->|No| MENU
  Q3 -->|Yes| Q4
  Q4 -->|No| MENU
  Q4 ==>|Yes| EXP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3,Q4 decision
  class MENU muted
  class EXP outcome
```

*Caption: Every `No` path keeps the `obsidian_tag` menu open; either a claimed one-letter accelerator or a unique word-boundary match in the full configured catalog proceeds to the enabled-row and editor-reparse safety gate before emitting `auto_apply` with `peel` and `overtype`. (Rendered with Mermaid CLI 12.0.0: 602.8×954 px, 93.6% PDF fit.)*

**Worked choreography on the recommended 6-tag catalog (`agent [a]`, `agent_plan`, `agent_research`, `off`, `on`, `hide`):**

| User goal | Unshifted keys | Draft evolution | Overtype / peel safety |
|---|---|---|---|
| Tag `#agent` | `\o;a` (4 keys) | `%` → `%o` → `%o:` → **`%o:agent`** | Overtype `"gent"` absorbs fast-typed `gent`; 1 Backspace peels to `%o:` and reopens menu; ⌘Z restores `%o:a`. |
| Tag `#agent_plan` (fast) | `\o;p` (4 keys) | `%` → `%o` → `%o:` → **`%o:agent_plan`** | Segment match on `plan`; overtype `"lan"`. |
| Tag `#agent_plan` (literal) | `%o:agent_plan` | `%o:a` → `%o:agent` → absorbs `gent` → `_` opens menu (`%o:agent_`) → `p` → **`%o:agent_plan`** | Zero Backspaces needed even when typing the full tag literally! |
| Tag `#agent_research` | `\o;r` (4 keys) | `%` → `%o` → `%o:` → **`%o:agent_research`** | Segment match on `research`; overtype `"esearch"`. |
| Tag `#off` | `\o;of` (5 keys) | `%o:o` shows `off`/`on` → `f` → **`%o:off`** | Overtype `"f"`; Backspace peels to `%o:o` and reopens filtered menu. |
| Tag `#on` | `\o;on` (5 keys) | `%o:o` shows `off`/`on` → `n` → **`%o:on`** | Already exact (`replacement == original`); `initial_selection: "none"` lets Return submit immediately. |
| Tag `#hide` | `\o;h` (4 keys) | `%` → `%o` → `%o:` → **`%o:hide`** | Overtype `"ide"`. |

### 5.5 Visual & Interaction Polish in Bob Mac Capture

Staying 100% within `decisions:mac-capture-is-a-thin-client`:

1. **Editor highlighting:**
   - `obsidian_tag_sigil` (`%o:`): soft muted directive tint (`.secondary` / dimmed `.teal`) so repeated `%o:` prefixes recede visually.
   - `obsidian_tag` (`<tag>`): tinted by Bob's span `hue` via the existing `PomodoroHomeHue` color table (`violet` for `agent*`, muted `.gray` for `off`/`hide`, `green` for `on`, `.teal` default). Error diagnostics draw the existing underline + 1-click rewrite fix chip.
2. **Compact `OBSIDIAN TAGS` menu (~38 pt rows):**
   - Header: `OBSIDIAN TAGS` (matching `CAPTURE AS` / `ALBUMS` / `TASK TYPES`).
   - Row layout: `[hue-tinted # pill / dot]` **`agent_plan`** (with Bob's `accelerator` underlined at the matched boundary: `agent_`<u>`p`</u>`lan`) + right-aligned calm secondary `description` + muted badge if disabled (`Already on line` / `Conflicts with #off` / `New tasks only`).
   - Footer: `⇥ take the first · type underlined key to expand · ⏎ capture as typed` when unselected, or the highlighted row's full explanation / disabled reason.
3. **Zero-debounce + `TypeExpansionArm` reuse:**
   - Add `"obsidian_tag"` to `CaptureTypeExpansionContext` (gated on `grammar >= 50`) and return `overtype ?? ""` in `absorbableOvertype`.
   - Add `"obsidian_tag"` and `"obsidian_tag_sigil"` to `completionSpanKinds` in `CapturePanelModel.swift`.
   - Reuses the entire tested `TypeExpansionArm` stack (undo group, Backspace peel, ⌘Z literal restore, overtype absorption, 350 ms Return grace) with ~40 lines of Swift glue.

### 5.6 Latency Budget Impact (`decisions:capture-keystrokes-have-latency-budgets`)

| Lane | Added work | Vault I/O | Expected cost | Frozen Mac p95 budget |
|---|---|---|---:|---:|
| `capture-rewrite` (`%o;` → `%o:`) | Lexical check in `expand_semicolon_colon_alias` | 0 | < 0.05 ms | ≤ 50 ms |
| `capture-parse` (every keystroke) | Parse `capture.tags` from already-read `config.yml` | 0 | < 0.05 ms | ≤ 25 ms |
| `capture-complete` (`obsidian_tag`) | Filter O(\|tags\|) (~6–20 rows) + 1 in-memory reparse proof | 0 | < 0.5 ms | ≤ 50 ms |
| `capture --dry-run` / `capture` | Validate tags + splice onto `body` | 0 | < 0.05 ms | ≤ 150 ms |

Nothing scales with vault size or tasks × lines. Implementation plans should still run `scripts/dev/bench_capture` before and after per claim 6 of `decisions:capture-keystrokes-have-latency-budgets`.

### 5.7 Rollout Order Across Repositories

1. **`bob-cli` (`feat(capture)!`, grammar 49 → 50, `schema_version` stays 1):**
   - Add `capture.tags` config loader + built-in metadata/blocklist in `src/native/config/capture.rs`.
   - Replace `OffClock`/`AgentRequest` with multi-tag `ObsidianTag` across `directive.rs`, `item.rs`, `editor_model.rs`, `editor_parse.rs`, `obsidian_tag_policy.rs`, and `plan.rs`; add `%a` and bare `%o` retired/incomplete diagnostics with rewrites.
   - Add `AliasId::DirectiveTagColon` in `rewrite.rs` / `alias_tip.rs`.
   - Add `CompletionContext::ObsidianTag`, `obsidian_tags.rs` candidates, `auto_apply::decorate_obsidian_tag`, and zsh completion group; update `docs/capture.md`, `docs/reference/capture-syntax.md`, `docs/reference/json-outputs.md`, `docs/reference/compatibility.md`.
   - Record new decision `decisions:capture-percent-o-writes-obsidian-tags` and mark `decisions:capture-percent-o-writes-off` superseded.
2. **`bob-mac-capture` (gated on `grammar >= 50`, macOS CI verified):**
   - Decode `obsidian_tag` candidates (`label`, `tag`, `description`, `hue`, `accelerator`) and span `hue`.
   - Wire `CaptureTypeExpansionContext` + `overtype` + `completionSpanKinds` + `CaptureEditorPalette` + compact `OBSIDIAN TAGS` menu rows.
3. **`chezmoi`:**
   - Add `capture.tags` block to `home/dot_config/bob/config.yml` (safe before or after `bob-cli` ships because older `bob` ignores unknown `capture:` keys).
