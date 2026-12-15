# `%o:<tag>` — one capture directive for the task-tag family

> **Research query:** How should the `^o-tag-directive` task in `~/bob/bob.md` be
> designed and implemented so the feature is intuitive, reliable, and beautiful? Is the
> plan a good idea at all, or would a different approach be better — with any justified
> requirement adjustments clearly called out and a recommended solution at the end?

![Infographic summarizing the proposal: typing \o;a after a task title in the Mac editor turns the draft "Review %o:agent" into the saved "Review #agent"; one menu offers six starter tags (#agent, #agent_plan, #agent_research, #off, and #on always recognized, plus #hide) configured in capture.tags; bare %o stops and offers %o:off, and %a is replaced by %o:agent.](percent_o_tag_family_infographic.png)

## Bottom line

**Verdict: build it, now.** All five researchers independently reached
[the same verdict](#why-build-it-now), and the lead concurs: **build**, as one
`feat(capture)!` grammar-50 change on the daily release train.

**Recommended solution in one paragraph.** Replace the per-tag `%o` and `%a` directives
with **one line-owned task directive, `%o:<tag>`**, backed by
[**one ordered tag catalog**](#config-shape): Bob's five reserved built-ins
(`agent`, `agent_plan`, `agent_research`, `off`, `on`) always parse, and
`capture.tags` in the chezmoi-managed bob config curates menu membership, order,
descriptions, accelerators, and personal tags. `%o;` is an editor-only `;`→`:` rewrite
alias. [One resolver](#one-resolver-on-every-surface) (Figure 1) is shared by
`capture-parse`, completion, dry run, and commit; one splice writes each tag after the
title in typed order, byte-identical to a hand-typed trailing tag. A dedicated
`task_tag` completion context serves config-only rows and the
[existing additive `auto_apply` expansion](#expansion-and-keystrokes), extended with
claimed one-letter accelerators, word-boundary segment matching, no trailing space, and
overtype absorption — so `\o;a` (four unshifted keys) gives `#agent` and typing
`%o:agent_plan` in full is never mangled. Bare `%o` and `%a` retire with one-click
teaching rewrites (`%o:off`, `%o:agent`). The Mac decodes and presents; it learns no
grammar.

## Why build it now

The evidence is unusually one-sided:

1. **The per-tag pattern has already cost ~3.3k lines.** `%o` (`#off`) shipped as 59
   files, +1508/−263 (grammar 37, commit `e9126cf44`); `%a` (`#agent`) as 77 files,
   +1838/−218 (grammar 49, commit `8e9839b5f`, 2026-12-14). Each has its own
   `DirectiveKind`, policy module (`offclock_policy.rs` 76 lines,
   `agent_request_policy.rs` 89 — near-copies), plan splice, refusal copy, span kind,
   and completion row. A third tag would copy all of it again.
2. **The pattern has already drifted.** The Mac paints `off_clock` spans but never got
   the `agent_request` span kind or color — `%a` renders `.neutral` today.
3. **The migration window is free.** Verified by the lead:
   `git merge-base --is-ancestor 8e9839b5f v0.9.1` is **false** — `%a` has never been
   in a release, so retiring it breaks no shipped contract. (`%o` **is** in v0.9.1.)
4. **Letters don't scale.** 10 of 26 `%` letters are claimed (`c n t l f s z p o a`);
   `#agent_plan`, `#agent_research`, `#on`, `#hide`, and personal tags have no gesture
   at all, and the Stage-1 `%` menu already strains the Mac's 9-row layout.
5. **A closed vocabulary prevents a silent failure.** Today a hand-typed `#agnet` is
   inert and nothing says so — for a dispatch tag, that is a task that quietly never
   gets delegated. `%o:agnet` refuses at parse time with a near-name rewrite.
6. **The vault wants it.** `#hide` is the most common hand-typed task tag (~47 open,
   ~380–460 total lines) and is untypeable at a capture edge today without `\#hide`.
   The agent-request family is the immediate driver.

## The ask and how it was researched

**Consolidated design research · vault task `bob.md#^o-tag-directive` · 2026-12-15**

Lead synthesis of five independent swarm reports — `percent_o_tag_family__cdx.md`,
`__cld.md`, `__grk.md`, `__mus.md`, `__gem.md` in this directory — plus the lead's own
verification pass (decisions roster and ten governing records, git ancestry of the `%o`
and `%a` commits, the directive registry and config loaders at bob-cli `c1cbd7b82`, the
chezmoi `capture:` block, and the task text in `~/bob/bob.md`).

> **The ask (verbatim sub-bullets from `^o-tag-directive`).** Make `%o:<tag>` (Obsidian
> tag directive) used for any supported tag. This includes `#agent`, so the `%a`
> directive should be migrated to `%o:agent`. The tags should be configurable
> (configured in the chezmoi repo). Typing `%o:` (or `%o;`) should trigger a completion
> menu of all supported tags, and the target tag should fully expand as soon as enough
> characters uniquely identify it.

## Requirement adjustments called out

| # | Adjustment | Kind |
|---|---|---|
| R1 | Bare `%o` stops writing `#off`; it is incomplete, opens the tag menu, and commit refuses with a one-click `%o:off` rewrite (transition-only). Supersedes `decisions:capture-percent-o-writes-off` in part. | **CHANGED** (ruling [§1](#bare-off-clock-token-retires)) |
| R2 | "Any supported tag" = the closed catalog: five always-parsing built-ins + `capture.tags`. Never vault-scraped, never free-form; Bob-written structural tags refused. | **CLARIFIED** |
| R3 | `%o;` is an editor keystroke alias (rewrite layer), not a second grammar spelling; CLI/paste forms refuse with rewrites. | **CLARIFIED** |
| R4 | "Expand when unique" uses the existing `auto_apply` contract extended to a `task_tag` context: claimed accelerator → unique full-name prefix → unique `_`/`-`/`/` segment prefix; no trailing space; overtype absorption. A new decision record extends the expansion-context set (that decision's reopen clause fires). | **REFINED** |
| R5 | Several distinct `%o:<tag>` tokens per line are allowed; duplicates and family conflicts refuse. (The old one-`%o`-one-`%a` booleans would wrongly reject tag combinations.) | **ADDED** |
| R6 | v1 is new-task-only; existing-task tagging is the first follow-up with its own decision record. | **CLARIFIED / DEFERRED** |
| R7 | `%a` retires with a teaching rewrite (never released, verified), not a permanent alias. | **CLARIFIED** |
| R8 | Seed catalog is six tags including `hide`; checklist/identity tags wait for a `slot` concept. | **ADDED** |

## Where the five reports agree

Adopt without further debate.

- **Generalize to one catalog directive; don't mint more letters** (all five). All
  rejected per-tag letters, overloading free edge `#` (it is the type sigil with
  1-key expansion — `#hide` would collide with type machinery), `%#tag` (shifted
  chord, zsh glob, breaks the `%` menu filter), and glued `%otag` (unreadable).
- **"Supported" means a closed, configured vocabulary** — never free-form, never
  scraped from the vault's tag cloud (structural noise, and per-keystroke vault reads
  would break `decisions:capture-keystrokes-have-latency-budgets`).
- **`%o;` is a rewrite alias only** (`expand_semicolon_colon_alias` precedent, with its
  own `AliasId` and alias tip); the lexer sees only `:`. Pasted/CLI `%o;agent` refuses
  with a one-click rewrite. Numeric directives stay glued (`%s3`); `%s:3` keeps its
  teaching refusal — colon is the separator for *named* arguments only.
- **Reuse the existing additive `auto_apply` machinery** for the "expand as soon as
  unique" bullet (`decisions:capture-expands-unique-type-prefixes`,
  `decisions:type-accelerators-claim-one-letter`,
  `decisions:route-scopes-expand-unique-word-boundary-matches`): Bob proves uniqueness
  over the full catalog, never visible rows; the Mac applies one undoable edit on a
  live keystroke with peel, ⌘Z restore, and the ~350 ms Return grace. Expansion never
  submits.
- **Writes are byte-identical to hand-typed trailing tags**; canonical spelling from
  case-insensitive match; free edge `#off`/`#agent` reserved hashes keep working
  (`decisions:capture-reserves-clock-tags` stands).
- **All existing guards carry forward**: new-task-only shapes, clock exclusivity
  (`off`/`on` plus deprecated aliases), one agent mode per task, and
  `agent_tags::refuse_added_for_agent` (agents cannot request agents) — enforced
  against the line's typed tags too (`#on` in the title conflicts with `%o:off`).
- **Thin client, grammar 50, daily train.** bob-cli lands first as `feat(capture)!`
  (JSON `schema_version` stays 1, fields additive); the Mac gates on grammar ≥ 50 and
  the exact-SHA macOS CI run; no `Cargo.toml`/`CHANGELOG.md` edits.
- **v1 is new-task-only.** Tagging an existing task (`@route:id %o:agent`) is the most
  valuable follow-up but reopens `decisions:capture-reserves-clock-tags` and the
  guarded task-edit path; it gets its own decision record later.

## Where they split and how the lead ruled

### Bare off-clock token retires

**§1. Bare `%o`:** keep as `#off` (cdx, grk, mus) or retire (cld, gem) → **retire**.

This is the only real design controversy (3–2 for keeping). The lead rules **retire**:
bare `%o` becomes an incomplete token that opens the tag menu; at commit it refuses
with a one-click rewrite to `%o:off` (dropped after a few release trains).

- *Reliability.* Once `%o:` exists, every tag gesture passes **through** the `%o`
  state. If bare `%o` stays complete, a hurried Return mid-way to `%o:agent` silently
  writes `#off` — the wrong one of six tags, with no diagnostic, on exactly the
  dispatch path this feature exists for. Incomplete-at-submit refuses and teaches
  instead. This risk is new with this feature; it did not exist when `%o` was a
  terminal gesture.
- *Evidence the muscle memory barely exists.* `#off` appears on ≈0 open tasks and ≈8
  ever, because `offclock: true` note defaults carry routine off-clock work
  (`decisions:off-clock-follows-tag-then-note-default`). `%o` shipped in v0.9.1, but
  shipped ≠ used.
- *One meaning per token, symmetric migration.* "`%a` moved into the family but `%o`
  didn't, because it came first" is a permanent wart; `%z` is the precedent for
  bare-is-incomplete. Stage 1 also shrinks back under the Mac's 9-row ceiling.
- *Cost, stated honestly.* Off-clock goes from 2 keys to 4 (`\o;o` with an optional
  `off` accelerator, or `%o:of`), and `decisions:capture-percent-o-writes-off` must be
  superseded in part by a new record (its reopen clause did not anticipate this task;
  the procedural path — new record, `superseded_by` back-link — is the same one
  `capture-percent-o-writes-off` itself used against `capture-reserves-clock-tags`,
  which had rejected a `%` clock directive).

This is called out as the
[top open question](#open-questions-with-recommended-defaults); "keep bare `%o` = `#off`
forever beside `%o:off`" (grk/mus A1) is the documented fallback if Bryan vetoes.

### Agent marker retires

**§2. `%a`:** retire (cdx, cld, grk, gem) or keep as permanent alias (mus) → **retire**.

The task says *migrate*; `%a` has never been released (verified); retirement-with-
teaching-rewrite is the house style (`decisions:capture-task-directives-are-line-owned`
— never silent aliases), and mus's keystroke concern is answered by the accelerator:
`\o;a` is four unshifted keys. A permanent second spelling would double docs, tests,
and menu rows for a two-day-old token.

### Config shape

**§3. Config shape** → **`capture.tags`: ordered sequence; built-ins always parse**.

Reports proposed `capture.obsidian_tags` (cdx), top-level `tags:` (cld),
`capture.tags` + separate `capture.tag_accelerators` (grk), `capture.tag_directives`
(mus), and `capture.tags` with rich entries (gem). Ruling: **`capture.tags`**, a YAML
sequence in menu order whose entries are a bare string or a map
(`tag`, `description`, `accelerator`) — the same loader pattern as
`capture.route_scopes`/`type_accelerators` (verified in chezmoi `config.yml:253–279`:
independent, tolerant, "older bob builds ignore this key"). Accelerators live inline
per entry, not in a parallel map. `slot:` (cld) and `color:` (gem) are deferred — see
[follow-ups](#follow-ups-beyond-v1). A top-level `tags:` block can be revisited if an
Obsidian-side picker ever consumes the same vocabulary.

Semantics that settle the sub-disagreements:

- **Absent key** → built-in default catalog (the six below), so fresh clones and
  fixtures work.
- **Present key** → authoritative for *menu membership, order, and metadata*. But the
  five reserved built-ins (`agent`, `agent_plan`, `agent_research`, `off`, `on`)
  **always parse when typed** even when unlisted (cld/grk, over cdx/gem): a config
  edit must never break `%o:agent` or dispatch. Unlisted built-ins follow the
  hidden-type rule — they compete for uniqueness but are never an expansion target.
- **Validation is lenient per entry** (cld/gem, over cdx's validate-as-a-unit): a bad
  entry warns and is skipped, never dropping the list — the established pattern in
  `src/native/config/capture.rs`. cdx's drift concern (a skipped entry making an
  ambiguous prefix unique) fails safe to a *visible* expansion on a live keystroke,
  and accelerators hold the deliberate shortcuts.
- **Bob-written structural tags are refused as entries**: `task`, `prj`,
  `prj_is_blocked`, `ref`, `chapter`, `awaiting_reply`, `unacked`, `now`, and the
  deprecated clock aliases (`offclock`, `off-clock`, `untracked`). Each has a writer
  with invariants (`#awaiting_reply` needs a nudge date; `#ref` needs a reference
  note). `gtd`/`pre`/`post` are *allowed* but unseeded — they belong in the lead slot
  for checklist glyph rendering, which v1 does not write (docs note the caveat).
- **Name rule (v1)**: letters, digits, `_`, `-`, optional `/`-separated nonempty
  segments, at least one non-digit, no `#`, no whitespace; ASCII case-insensitive
  match, canonical configured spelling written. A tag name may not collide with a
  configured type name or vice versa (warn + skip, naming both).

[The expansion-eligibility diagram](#figure-hidden-tag-matches) traces why unlisted
built-ins and disabled rows would still compete for a unique prefix, while only visible,
enabled rows could become the expansion.

<div id="figure-hidden-tag-matches">

```mermaid
---
title: "Which %o: matches could Bob expand?"
accTitle: "Proposed tag expansion eligibility"
accDescr: "All catalog matches count for uniqueness. An unlisted built-in still parses in full. A disabled row shows its reason. Only visible enabled rows can be expansion targets."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 18
    wrappingWidth: 230
---
flowchart TD
  ALL["`**Proposed catalog**<br/>All matches count for uniqueness`"]
  LIST{{"`**Listed in the menu?**`"}}
  ABLE{{"`**Row enabled?**`"}}
  HIDDEN["`**Unlisted built-in**<br/>Still parses in full`"]
  DIS["`**Disabled row**<br/>Shows the reason`"]
  BLOCK["`**Either counts**<br/>Neither can expand`"]
  CAND["`**May expand**<br/>If all checks pass`"]
  ALL -.->|for each match| LIST
  LIST -.->|No| HIDDEN
  LIST -.->|Yes| ABLE
  ABLE -.->|No| DIS
  ABLE -.->|Yes| CAND
  HIDDEN -.-> BLOCK
  DIS -.-> BLOCK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ALL,HIDDEN,DIS,BLOCK focus
  class LIST,ABLE decision
  class CAND outcome
  class ALL,HIDDEN,DIS,BLOCK,LIST,ABLE,CAND proposed
```

_Bob would check uniqueness across the full catalog, including hidden built-ins and disabled rows._

</div>

### Seed catalog

**§4. Seed catalog:** five (cdx) or six with `hide` (the other four) → **six**.

`agent` (accelerator `a`), `agent_plan`, `agent_research`, `off`, `on`, `hide`. The
census makes `hide` the single highest-value addition; one accelerator suffices
because word-boundary matching gives `p`, `r`, `h`, `of`, `on` for the rest.

### Configured edge tags stay unreserved

**§5. Edge `#hide` once configured:** reserve it (grk) or not (the other four) →
**don't reserve**.

Configured names must not become reserved edge hashes: that makes draft meaning depend
on config, and every configured tag prefix would start blocking type expansion (the
exact failure `capture-reserves-clock-tags` records). Instead, when an edge `#word`
fails as a type but names a configured tag, the `type_not_configured` refusal teaches:
"`#hide` is a tag, not a task type — write `%o:hide`", with a rewrite chip (cld).

### Naming

**§6. Naming** → user-facing copy says **"Tag"**, wire says **`task_tag`**.

grk is right that "Obsidian tag" is a poor mnemonic (everything Bob writes is
Obsidian, and `#` is the actual Obsidian sigil). Menu header **TAGS**, row summary
"Tag this task #agent". Wire: span kinds `task_tag_sigil` (`%o:`) + `task_tag` (name,
carrying an additive `hue`), completion context `task_tag`, intents
`task_tags: [{name, tag, origin}]`. Docs may note the vault task's phrase once.

## Design

### Token forms

Token forms under **grammar 50**:

| Typed at a line edge | Result |
|---|---|
| `%o:agent` | Writes `#agent` after the title (complete even though `agent` prefixes two longer names) |
| `%o:AGENT` | Same — case-insensitive match, canonical spelling written |
| `%o:hide` | Writes `#hide` when configured |
| `%o` · `%o:` | Incomplete (`needs: ["task_tag"]`); menu opens; commit refuses (R1 rewrite for bare `%o`) |
| `%o;agent` (CLI/paste) | Invalid → rewrite `%o:agent`; in the editor `;` rewrites live to `:` |
| `%oagent` · `%o:#agent` | Invalid → rewrite `%o:agent` when the remainder names a catalog tag |
| `%off` / `%on` | Invalid → rewrites `%o:off` / `%o:on` |
| `%o:offclock` etc. | Invalid (deprecated alias) → rewrite `%o:off` |
| `%o:agnet` | `tag_not_configured` + near-name rewrite |
| `%o:ref` · `%o:task` … | `tag_bob_owned`: says which writer owns the tag |
| `%a` | `retired_agent_marker`: "`%a` is now `%o:agent`" + rewrite |
| edge `#hide` (configured, not a type) | Type refusal teaches `%o:hide` + rewrite |
| mid-line `50%o:x` · `\%o:agent` · code | Prose / literal, unchanged |

One niche guard worth keeping from cdx: if a tag directive would fall to prose *only*
because raw reserved tags sit between it and the line edge (`Review %o:agent #off`),
refuse with a ranged "put the tag directive last" correction rather than silently
storing literal `%o:agent` in the title. Diagnostics only; no transparency-predicate
change.

### One resolver on every surface

```mermaid
---
title: "How does one %o: token resolve on every surface?"
accTitle: "Shared resolution rule for the %o tag directive"
accDescr: "Four checks run in the same order in capture-parse, completion, dry run, and commit; any failed check refuses with a teaching message and a one-click rewrite where one exists, otherwise bob writes the canonical tag after the new task's title."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 10
    wrappingWidth: 180
---
flowchart TD
  Q1{{"`**Tag name typed?**`"}}
  Q2{{"`**Name in catalog?**`"}}
  Q3{{"`**New-task line?**`"}}
  Q4{{"`**Conflict or guard?**`"}}
  INC["`**Incomplete**<br/>menu opens,<br/>submit refuses`"]
  R1["`**Refuse: unknown tag**<br/>near names offered`"]
  R2["`**Refuse: shape**<br/>says what this item writes`"]
  R3["`**Refuse: conflict**<br/>duplicate, off vs on,<br/>two agent modes,<br/>agent guard`"]
  W["`**Write #tag**<br/>after the title,<br/>typed order`"]
  Q1 -->|No| INC
  Q1 -->|Yes| Q2
  Q2 -->|No| R1
  Q2 -->|Yes| Q3
  Q3 -->|No| R2
  Q3 -->|Yes| Q4
  Q4 -->|Yes| R3
  Q4 ==>|No| W
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3,Q4 decision
  class W,INC outcome
  class R1,R2,R3 risk
```

*Figure 1. `capture-parse`, completion's disabled rows, the dry run, and commit ask the
same four questions in the same order; every refusal names the tag and the fix, and
only a clean pass writes — in typed order, byte-identical to hand-typed trailing tags.
Rendered: `percent_o_tag_family__final_assets/resolver.svg` (772.4 × 988 px, fit
84.5%, Mermaid CLI 12.0.0, PDF-mirroring config).*

Conflict checks read the owning line the way the vault reads it
(`clock_tags::line_clock_tag`, `agent_tags::line_tags` plus a boundary-aware plain-tag
reader that skips code and Markdown links), so a typed `#on` in the title conflicts
with `%o:off` and a typed `#agent_plan` with `%o:agent`. Codes:
`duplicate_capture_marker` (kept), `tag_conflict {group: clock|agent}` (replaces
`off_clock_conflict`), `agent_request_refused` (kept), `tag_not_configured`,
`tag_bob_owned`, `incomplete_task_tag`, `retired_agent_marker` (new).

### Recommended chezmoi block

In `home/dot_config/bob/config.yml`, inside `capture:`:

```yaml
  # Tags the %o:<tag> capture directive can write (docs/capture.md "Tags").
  # Order here is the %o: menu order. Names omit '#'; quote "off"/"on" for
  # YAML 1.1 readers. `accelerator` claims one letter of the name for instant
  # expansion even when another tag shares the prefix. The built-ins (agent,
  # agent_plan, agent_research, off, on) always parse when typed; listing them
  # sets their menu position. bob refuses tags it writes itself (task, prj,
  # ref, …). Older bob builds ignore this key.
  tags:
    - tag: agent
      accelerator: a
    - agent_plan
    - agent_research
    - "off"
    - "on"
    - hide
```

### Completion menus

**Stage 1 (bare `%`).** The Off-clock and Agent rows are replaced by one Task-group row:
**Tag** `%o:` — "Add a tag to this task", detail previewing the first few names.
Accepting inserts `%o:` (no space) and chains straight into the tag menu.

**Stage 2 (`task_tag` context, opened by `%o`, `%o:`, `%o;`).** Config-only rows —
`tag` (`#agent`), `name`, `summary`, `description`, `origin`, `accelerator`, `hue`,
`disabled_reason`, `replacement` (whole `%o:…` token), `cursor_after`. Empty query:
config order, `initial_selection: "none"` (matching bare `#`/`%`/`%z`); also `"none"`
when the query is already an exact complete tag at the token end, so Return submits
instead of re-accepting. Typed query ranks accelerator → exact → prefix → segment →
substring (substrings listed, never expansion proof). Disabled rows stay visible with
their reason ("#on — #off is already on this line", "#agent — agents cannot request
agents").

### Expansion and keystrokes

**Expansion proof (Bob-side, over the full catalog including unlisted built-ins and
disabled rows as competitors):**

1. a claimed `accelerator` letter;
2. else a unique full-name prefix;
3. else a unique `_`/`-`/`/` word-boundary segment prefix (route-scope rule B, plus
   `/` for nested tags);
4. else the menu stays.

Gates carried over unchanged from the type/route-scope decisions: nonempty, unquoted,
unescaped query at the token end; target row visible and enabled; replacement actually
changes the draft; reparse adds no diagnostic. Refinements for tags: **no trailing
space**, and the proposal carries `overtype` so the Mac absorbs continued letters of
the name — both `%o:a` → `%o:agent` → `_p` → `%o:agent_plan` and literally typing
`%o:agent_plan` work with zero Backspaces. Backspace peels and reopens the menu; ⌘Z
restores the typed query; neither re-expands; expansion never submits; submission
always revalidates the exact canonical name (a stale or pasted `%o:r` never means
research). [The after-expansion diagram](#figure-after-tag-expansion) maps the three
proposed paths out of an expanded `%o:agent`: typing `_p` extends it, Backspace reopens
the menu, and ⌘Z brings back `%o:a`.

<div id="figure-after-tag-expansion">

```mermaid
---
title: "What can you do after %o:a expands?"
accTitle: "Proposed Mac editor behavior after expanding a tag"
accDescr: "With the default shortcuts, expansion leaves the draft open. Continue typing to reach agent_plan, press Backspace to reopen the menu or undo to restore the query. Neither correction expands again."
---
stateDiagram-v2
  direction TB
  state "Typed query<br/>%o:a" as QUERY
  state "Proposed draft<br/>%o:agent" as FULL
  state "Longer tag<br/>%o:agent_plan" as PLAN
  state "Menu reopens<br/>No autofill" as PEEL
  state "%o:a restored<br/>No autofill" as UNDO
  QUERY --> FULL : Shortcut “a”
  FULL --> PLAN : Type _p
  FULL --> PEEL : Backspace
  FULL --> UNDO : Undo
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class QUERY muted
  class FULL focus
  class PLAN,PEEL,UNDO outcome
  class QUERY,FULL,PLAN,PEEL,UNDO proposed
```

_The proposed Mac shortcut leaves the draft open, and neither Backspace nor Undo triggers another expansion._

</div>

**Worked keystrokes on the seed catalog** (`\` is the unshifted `%` alias, `;` the
unshifted `:`):

| Goal | Keys | Why it works |
|---|---|---|
| `#agent` | `\o;a` (4) | claimed accelerator `a` |
| `#agent_plan` | `\o;p` (4) | unique segment `plan` |
| `#agent_research` | `\o;r` (4) | unique segment `research` |
| `#off` | `\o;of` (5) | `o` is ambiguous with `on`; `of` unique (optionally claim `o`) |
| `#on` | `\o;on` (5) | exact; Return submits |
| `#hide` | `\o;h` (4) | unique prefix |

Vocabulary drift fails safe: a new tag starting with `h` turns `h` back into a menu;
accelerators hold the deliberate shortcuts; the underline shows the change.

### What beautiful means concretely

- **In the draft:** two-part spans — `%o:` in a receded directive tint, the name in
  Bob's `hue` (violet for `agent*`, muted gray for `off`/`hide`, green for `on`; Bob
  reports the hue, the Mac only paints). The token stays `%o:agent` until commit
  (rewriting to `#agent` mid-draft would break spans and Backspace); the dry-run
  preview shows the real spliced `#agent` on the planned line.
- **In the menu:** header **TAGS**; compact ~38 pt rows — hue-tinted `#name` as primary
  text, one-line summary in secondary ink, accelerator letter underlined at its
  boundary (`agent_`<u>`p`</u>`lan`), disabled rows greyed with their reason. No vault
  data in rows, so the menu is instant. The Stage-2 stack gets its own bounded,
  scrollable layout (the existing directive stack assumes ≤ 9 rows at ~60 pt; test 6,
  20, and 100 entries).
- **In the vault:** canonical trailing placement keeps titles clean and preserves
  today's `%o`/`%a` bytes exactly; existing Obsidian marks keep rendering.

### Implementation seams

**bob-cli** (paths under `src/native/`):

- `config/capture.rs`: `capture.tags` loader (lenient per entry) + built-in
  metadata/blocklist; loaded once per process, passed to strict and editor paths.
- `capture_language/directive.rs`: one `DirectiveKind::TaskTag { name }` replaces
  `OffClock`/`AgentRequest`; the existing `%o`/`%a` prefix-match branch
  (`token_matches`, `classify_offclock` at :732, `classify_agent_request` at :761)
  becomes the catalog classifier (empty rest → incomplete; `:`/`;` rest → incomplete
  catalog; `:<slug>` → complete/unknown). Retired/invalid forms per the token table.
- `model.rs` / `item.rs` / `editor_parse.rs`: ordered `task_tags` intents with spans
  replace the two per-kind booleans in `TerminalMarkers`/`SeenMarkers` (audit
  `clip_placement.rs`, `drawer_bullet.rs`, early-return handlers for the old flags).
- One `task_tag_policy.rs` replaces `offclock_policy.rs` + `agent_request_policy.rs`
  (`clock_tags.rs`/`agent_tags.rs` stay — they are the vault readers; keep the final
  before/after `agent_tags::refuse_added_for_agent` check on dry run and writes).
- `capture/plan.rs` (~L3399–3503): one validated catalog splice replaces the two
  suffix splices; body-dependent freshness checks evaluate against the projected body.
- `capture_language/rewrite.rs` / `alias_tip.rs`: `%o;` → `%o:` with its own
  `AliasId`, firing only where the swap yields the `task_tag` context; protect
  `@route;`, lone `;`, record values.
- `capture_complete/`: new `task_tag` context (wired like `snooze`), rows above,
  `auto_apply` decoration with the 4-step proof, zsh `tags` group with no-space
  continuation.

[The shared-policy diagram](#figure-shared-tag-policy) sets today's separate Off-clock
and Agent paths beside the proposed single path, in which one Tag row, one policy, and
one write would replace each pair.

<div id="figure-shared-tag-policy">

```mermaid
---
title: "How would one tag directive replace two?"
accTitle: "Current code and proposed shared tag policy"
accDescr: "The current Off-clock and Agent rows have separate policies and writes. Grammar 50 proposes a single Tag row, one policy and one write in typed order."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 20
    wrappingWidth: 230
---
flowchart TB
  subgraph NEXT["Proposed · grammar 50"]
    direction TB
    TAG["`**Tag row**<br/>%o:`"]
    POLICY["`**Policy**<br/>All tag checks`"]
    WRITE["`**Write**<br/>Tags in order`"]
    TAG -.->|uses| POLICY
    POLICY -.->|if valid| WRITE
  end
  subgraph CURRENT["Current code · %a unreleased"]
    direction TB
    OFF["`**Off-clock row**<br/>%o`"]
    AG["`**Agent row**<br/>%a`"]
    OP["`**Policy**<br/>Clock checks`"]
    AP["`**Policy**<br/>Agent checks`"]
    OW["`**Write**<br/>#off`"]
    AW["`**Write**<br/>#agent`"]
    OFF -->|uses| OP
    AG -->|uses| AP
    OP -->|if valid| OW
    AP -->|if valid| AW
  end
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class OFF,AG,OP,AP,OW,AW muted
  class TAG,POLICY,WRITE focus
  class TAG,POLICY,WRITE proposed
  style CURRENT fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#3B78C2,stroke-dasharray:5 3
```

_Under grammar 50, Bob would check all requested tags together and append them after the title in typed order._

</div>

**Mac (bob-mac-capture, gated grammar ≥ 50):** decode the `task_tag` candidate fields
and span hue (`decodeIfPresent`); add `task_tag` to `CaptureTypeExpansionContext` and
`absorbableOvertype`; add `task_tag`/`task_tag_sigil` to `completionSpanKinds`; retire
the `off_clock` mapping; compact row rendering; reuse the entire `TypeExpansionArm`
stack (undo group, peel, ⌘Z, overtype, Return grace) — roughly tens of lines of glue.
Older Mac + new bob degrades gracefully (`label ?? replacement` rendering, rewrite
chips still work; only the pretty menu is missing). Watch the exact-SHA macOS CI run.

### Performance

All lanes stay config-sized: rows are O(|catalog|), zero vault I/O per keystroke, one
in-memory reparse proof for the proposed expansion. Expected added cost is sub-
millisecond per lane against the 50 ms type/name-menu and 150 ms settled-preview p95
budgets (cdx measured current warm baselines at p95 6.4–10 ms on athena). Per claim 6
of `decisions:capture-keystrokes-have-latency-budgets`, the plan must name the lanes
(`capture-parse`, `capture-complete`, `capture-rewrite`, dry run) and show
`scripts/dev/bench_capture` before/after; growth in vault size must add no tag reads.

### Migration and rollout

1. **chezmoi** — the `tags:` block is safe to land any time (older bob ignores it).
2. **bob-cli** — grammar 49 → 50 as one `feat(capture)!` on the train: `%o:` family,
   retirements with rewrites, unified policy/splice, `task_tag` completion + expansion,
   alias rule, zsh group, docs. Compatibility note: bare `%o` no longer writes `#off`;
   `%a` retired before ever releasing; `%o:<tag>` added.
3. **bob-mac-capture** — decode/present, gated on grammar ≥ 50; `scripts/dev/
   macos-ci-check` / exact-SHA watch. Update bob on all hosts before advertising the
   shortcut (grammar 49 suggests the wrong fix for `%o:` drafts).
4. **Docs** (read `sase/memory/docs.md` and `cli_rules.md` at plan time):
   `docs/capture.md` (Directives table + "Tags (`%o:`)" section, grammar log),
   `docs/reference/capture-syntax.md` (`%o`/`%a` cards → one `%o:<tag>` card),
   `configuration.md`, `compatibility.md`, `json-outputs.md`, generated CLI pages,
   search-smoke entries (`%a` → `%o:`).
5. **Memory** (via `/sase_memory_write`, after plan approval): a new decision —
   *`%o` is the tag directive family* — superseding
   `decisions:capture-percent-o-writes-off` in part (free edge hashes and the
   existing-task refusal stand); a sibling record adding the `task_tag` expansion
   context (extends `capture-expands-unique-type-prefixes`,
   `type-accelerators-claim-one-letter`, and route-scope rule B).

### Tests

**Tests that earn their keep:** byte-parity (`%o:off` ≡ old `%o`; `%o:agent` ≡ old
`%a`; `%o:off %o:agent` ≡ `%o %a`, frozen minute, full-line compare); lexer forms per
the token table (`%s:3` still teaches `%s3`); uniqueness (accelerator beats shared
prefix, drift fails safe to the menu, disabled/unlisted compete); conflicts against
typed line tags; agent-signer refusal; config validation (collision with `types:`,
duplicate accelerators, old-build ignore); completion payloads + `initial_selection`
rules + shell `nospace`; UTF-8 offsets after emoji, CRLF items, nested `/` tags,
escaped `\%o:`; template row rollback (failure leaves the batch unwritten); Mac
fixtures for arm/peel/undo/absorption/Return-grace and mixed-version behavior; bench
before/after.

## Open questions with recommended defaults

1. **Bare `%o`** — *Default: [retire](#bare-off-clock-token-retires)* (incomplete +
   transition rewrite to `%o:off`; supersede the decision in part). Fallback if vetoed:
   keep `%o` = `#off` beside `%o:off` and keep the Off-clock Stage-1 row; everything
   else in this report stands.
2. **Seed catalog** — *Default: the six above, `hide` included; checklist tags out.*
3. **Accelerators** — *Default: only `agent: a`;* add `off: o` if 5-key off-clock
   grates after the bare-`%o` retirement.
4. **Config key** — *Default: `capture.tags`* (sequence, string-or-map entries);
   revisit top-level `tags:` only when a second consumer exists.
5. **Stage-1 `%` menu** — *Default: one Tag row replacing Off-clock and Agent rows.*
6. **Edge `#<configured-tag>`** — *Default: teaching refusal with `%o:` rewrite; never
   a reserved hash.*
7. **Existing-task tagging** — *Default: defer; first follow-up, own decision record.*
8. **[Mixed-order raw-tag guard](#token-forms)** — *Default: include as
   diagnostics-only polish; descope freely if it grows.*

## Follow-ups beyond v1

1. **Tag existing tasks from capture** (`@route:id %o:agent`) — the natural delegation
   gesture the agent-delegation research expects; reopens two accepted decisions and
   needs the guarded task-edit path. File as a `feature` task bead when the plan lands.
2. **`slot: lead`** for identity tags (`gtd`/`pre`/`post` + stage tags) so checklist
   glyphs render; until then those tags stay out of the seed catalog.
3. **Per-tag `color:` in config** and an Obsidian mark for `#agent`.
4. **An Obsidian "toggle tag" picker** and/or a read-only `bob tags list -f json`
   sharing the same vocabulary (deferred from v1: `bob capture-complete 'x %o:'`
   already exposes the effective catalog for checking config).
5. **Recent unconfigured tags** below the catalog (like recent types) — only if the
   closed menu ever feels limiting.
6. If the delegation settle rule ships ("capture-origin `#agent` skips the settle
   window"), key it on capture provenance, not on the retired `%a` token.

## Sources

- Vault task `~/bob/bob.md` `^o-tag-directive` and sub-bullets (read 2026-12-15).
- The five swarm reports in this directory (each carries its own code citations,
  probes, and vault censuses; cdx's live `capture-parse`/`capture-complete`/dry-run
  probe table and gem's diagnostics matrix are the most detailed single references).
- Lead verification at bob-cli `c1cbd7b82`: `GRAMMAR_REVISION = 49`
  (`capture_language/mod.rs:129`); `git merge-base --is-ancestor` — `8e9839b5f` (%a)
  **not** in v0.9.1, `e9126cf44` (%o) in v0.9.1; `DIRECTIVE_SPECS` tokens and
  `classify_offclock`/`classify_agent_request` in `directive.rs`; tolerant per-key
  loaders in `config/capture.rs`.
- Chezmoi `home/dot_config/bob/config.yml:253–279` (`type_accelerators`,
  `route_scopes`, `route_scope_expand: unique`) via `sase repo open chezmoi`.
- Audited memory reads: `roster:decisions` plus
  `decisions:capture-percent-o-writes-off`, `capture-reserves-clock-tags`,
  `capture-sigils-say-where-what-how`, `capture-task-directives-are-line-owned`,
  `capture-expands-unique-type-prefixes`, `type-accelerators-claim-one-letter`,
  `route-scopes-expand-unique-word-boundary-matches`, `mac-capture-is-a-thin-client`,
  `capture-keystrokes-have-latency-budgets`,
  `off-clock-follows-tag-then-note-default`.
