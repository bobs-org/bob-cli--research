# `%o:<tag>` — one capture directive for every Obsidian tag

*Design research for vault task `bob#^o-tag-directive` · researcher `cld` · 2026-12-15*

> **The ask (verbatim from `~/bob/bob.md`).** "Make `%o:<tag>` (Obsidian tag directive) used
> for any supported tag!"
>
> - This includes the `#agent` tag, so the `%a` capture directive should be migrated to `%o:agent`!
> - These tags should be configurable (and configured in my chezmoi repo)!
> - When `%o:` (or `%o;`) is typed, we should trigger a completion menu that shows all supported
>   Obsidian tags.
>   - *2026-12-15 08:49* — We should fully expand the target tag as soon as enough characters are
>     typed to uniquely identify the tag name.

## TL;DR

**Build it.** The idea is sound, and now is the cheapest time to do it, for four reasons.

1. **Two one-tag directives have already cost about 3.3k lines.** `%o` (`#off`) and `%a`
   (`#agent`) each shipped as a separate directive: 59 files, +1508/−263 lines for `%o`, and
   77 files, +1838/−218 for `%a`. Each has its own policy module, writer splice, refusal copy,
   span kind, and completion row.
2. **The per-tag approach has already drifted.** The Mac never got a color or a completion
   continuation for `%a`'s `agent_request` span. It paints as `.neutral`.
3. **`%a` has never shipped.** It landed on Dec 14 and is not in v0.9.1, so retiring it breaks
   no released contract.
4. **A closed, configured vocabulary prevents a silent failure.** A typo like `#agnet` would
   never dispatch an agent, and nothing would tell Bryan.

**I would change five things in the stated requirements.** Each is called out in
[§4](#4-requirement-adjustments-called-out):

- **Bare `%o` stops meaning "off-clock".** It becomes an incomplete token that opens the tag
  menu. The old meaning moves to `%o:off`, with a one-click teaching rewrite.
- **Bob's own tags always parse.** These are the reserved clock and agent tags. Config decides
  what the menu suggests, in what order, and adds Bryan's personal tags.
- **Tags have a placement slot.** Most tags trail the title. Identity tags (`#gtd #pre` …) can
  opt into the lead slot so Obsidian's checklist glyphs still render.
- **Expansion absorbs the rest of the name instead of adding a space.** `agent` is a prefix of
  `agent_plan`, and a trailing space would block reaching it.
- **v1 stays new-task-only.** Tagging an *existing* task (`@bob:x %o:agent`) is the most valuable
  follow-up for agent delegation. It reopens two accepted decisions, so it gets its own record.

The recommended solution is in [§9](#9-recommended-solution).

---

## 1. What exists today (evidence)

### 1.1 Grammar

- **An edge `#word` is a task type, not a tag.** `#fix` at an item edge writes `[type:: FIX]`,
  and an unknown name refuses with `type_not_configured`
  (`docs/reference/capture-syntax.md` §`#<type>`; `decisions:capture-sigils-say-where-what-how`).
- **Only reserved tags are exempt from that rule.** These are the five clock spellings (`#off`,
  `#on`, `#offclock`, `#off-clock`, `#untracked`) and the three agent request tags (`#agent`,
  `#agent_plan`, `#agent_research`). They stay verbatim on new tasks and are refused on
  existing ones (`src/native/reserved_tags.rs`, `decisions:capture-reserves-clock-tags`).
  - Any other tag today needs the escape (`\#foo`) or a mid-line position, where it stays prose.
- **`%o` writes canonical `#off` after the new task's text.** It is new-task-only, refuses when
  the line already has a clock tag or `#on`, and refuses on child lines, existing tasks, and
  projects. Shipped in grammar 37 (`decisions:capture-percent-o-writes-off`).
- **`%a` writes `#agent` the same way.** It lands after any `%o` tag, and an agent running under
  `agent.name_env` is refused (`agents cannot request agents`). Shipped in grammar 49 by commit
  `8e9839b5` on 2026-12-14.
  - `git merge-base --is-ancestor 8e9839b5 v0.9.1` is false, so `%a` has never been in a
    release. The installed dev build (`0.9.1+17`) has it.
  - No vault task carries `#agent` yet.
- **Directives already refuse colons.** `%s:3`, `%p:2`, and `%z:1530` are teaching refusals
  (`colon_typo_error` in `capture_language/directive.rs`). `%o:` is the first directive that
  takes a **named** argument, and a separator is justified there: `%oagent` is unreadable, and
  `%on`/`%off` already exist as refusals.
- **`;` → `:` is already a Mac sigil alias after `@route`** (glossary `Capture Alias`). Adding
  `%o;` → `%o:` uses the same mechanism and is not a new concept.
- **10 of 26 directive letters are used:** `c n t l f s z p o a`. One letter per tag cannot scale.

### 1.2 Cost of the one-tag-per-directive pattern

| Commit | Directive | Files | Lines |
| --- | --- | --- | --- |
| `e9126cf4` | `%o` → `#off` | 59 | +1508 / −263 |
| `8e9839b5` | `%a` → `#agent` | 77 | +1838 / −218 |

The two policy modules are near-copies of each other:

- `src/native/offclock_policy.rs` is 76 lines; `src/native/agent_request_policy.rs` is 89.
- So are the two body splices in `capture/plan.rs` and the two sets of refusal copy.

On the Mac, `CompletionRowContent.swift` maps `off_clock` to a gray `.offClock` category, while
`agent_request` falls through to `.neutral`. `agent_request` is also missing from
`CapturePanelModel`'s `completionSpanKinds`. The third tag would repeat all of this.

### 1.3 How tags are actually used in the vault

Here are the tags on task lines across `~/bob`, excluding templates. "Open" means `[ ] [*] [?] [/]`.

| Tag | all | open | Who writes it |
| --- | ---: | ---: | --- |
| `#ref` | 1028 | 77 | `bob ref` (reading tasks) |
| `#gtd` / `#pre` / `#post` | 781 / 629 / 137 | 42 / 29 / 9 | Bryan (GTD checklist) |
| `#hide` | 396 | 64 | `bob projects sync` on `^prj`; Bryan elsewhere |
| `#prj` / `#prj_is_blocked` | 122 / 80 | 60 / 78 | Bob project writers |
| stage tags (`#browser #terminal #periods #sync #init #intentions`) | 380 | 24 | Bryan (`freshness.pre_stages` / `post_stages`) |
| `#sase #dad #home #athena #work #love …` | small | small | Bryan (topical, usually **leading**) |
| `#off` (aliases: 1 `#offclock`, 1 `#untracked`) | 8 (+2) | 0 (+1 `#offclock`) | `%o` or by hand |
| `#agent` | 0 | 0 | new |

**There are two placement conventions, and both are deliberate:**

- **Identity tags lead,** right after `#task`: `#task #prj …`, `#task #ref …`,
  `#task #gtd #pre #browser …`, `#task #dad …`.
- **Metadata tags trail** the title: `… Ship it #hide ^prj`, and `%o`/`%a` write their tags
  after the text.

**For one family, leading is required for the vault to render well.** `docs/task-tag-marks.md`
§GTD checklist tasks says the ☀/⚑ glyph replaces the canonical run `#task #gtd #pre|#post`
only in the identity slot. The stage label renders only when the stage tag immediately follows
that run. Vector SL4 shows that `#task #gtd #pre Weather #browser` gets "☀ only; native pill at
the end." A directive that always appends tags would produce ugly checklist rows.

### 1.4 Bob-written tags that capture must never mint

`#task` (the Tasks global filter), `#prj`, `#prj_is_blocked`, `#ref`, `#chapter`,
`#awaiting_reply`, and `#unacked` each have a dedicated writer with invariants.

- `#awaiting_reply` needs a scheduled nudge date and a mail link
  (`decisions:gmail-reply-wait-is-a-tagged-hold`).
- `#ref` needs a reference note.

Each appears as a `"#…"` literal in 1–23 source files. On `^prj` lines, `#hide` is owned by
`bob projects sync` (`docs/freshness.md`). On ordinary tasks it is user-meaningful.

### 1.5 Governing decisions (read at planning time)

| Decision | How it bears on this design |
| --- | --- |
| `decisions:capture-sigils-say-where-what-how` | `%` says *how*; `#` stays the type sigil. Supports a `%` directive over overloading `#`. |
| `decisions:capture-task-directives-are-line-owned` | `%o:` is line-owned and works at either edge. Retirements carry rewrites, never silent aliases. |
| `decisions:capture-percent-o-writes-off` | **Superseded in part.** Bare `%o` stops writing `#off`; `%o:off` does. |
| `decisions:capture-reserves-clock-tags` | Stands. Free edge clock and agent tags keep working, and the existing-task refusal stands in v1. |
| `decisions:capture-expands-unique-type-prefixes` | `task_tag` becomes a sibling eligible context. Its "reopens when … different eligible contexts" condition fires, so a new record is needed. |
| `decisions:type-accelerators-claim-one-letter` | A per-tag `key` mirrors `capture.type_accelerators`. The record rejects putting the letter in an *existing* value shape; the risk it names does not apply to a new block. |
| `decisions:mac-capture-is-a-thin-client` | Bob owns vocabulary, rows, hue, expansion, and rewrite. The Mac only renders and applies. |
| `decisions:capture-keystrokes-have-latency-budgets` | Tag rows come from config only, with no vault reads. Bench `capture-parse` and `capture-complete` before and after. |
| `decisions:off-clock-follows-tag-then-note-default` | Unchanged, and `%o:on` becomes possible (today `%on` refuses). |
| `decisions:theme-hide-is-recent-only` | Precedent: "suggested" and "accepted" are different sets. |
| `decisions:bob-cli-releases-ride-a-daily-train` | Grammar 50 is a `feat(capture)!`. No `Cargo.toml` or CHANGELOG edits. |

---

## 2. Critique: is this a good idea?

**Yes — the direction is right.** Below are the benefits, then the honest costs.

### Why it is right

1. **Scalability.** One directive with a vocabulary replaces N directives with N letters, N
   policy modules, and N Mac categories. Adding the next tag becomes a config line, not a
   ~1.5k-line change.
2. **Reliability through a closed vocabulary.** `%o:agnet` refuses at parse time with
   "did you mean `%o:agent`?". Today, a hand-typed `#agnet` is silently inert, and for a
   dispatch tag that means a task that quietly never gets delegated.
3. **It respects the sigil grammar.** Tags stay out of the `#` type namespace, so type prefix
   expansion, accelerators, and `type_not_configured` keep their meaning.
4. **Configuration is versioned with the dotfiles,** as Bryan asked, in
   `home/dot_config/bob/config.yml` in chezmoi.
5. **One code path means one set of rules.** Refusal copy, conflict detection, and the
   agent guard become data on registry entries instead of parallel modules.

### What it costs

- **More keystrokes for the two existing tags.** `%a` (2 keys) becomes `%o:a` or `%o;a`
  (4 keys, with `a` claimed). `%o` (2 keys) becomes `%o;o` (4 keys). Free edge `#off` and
  `#agent` keep working as a 4–6 key alternative.
- **A muscle-memory break for bare `%o`.** It was released in grammar 37. The teaching rewrite
  softens this, and the vault shows only about 8 `#off` tasks ever, so usage is low.
- **Prefix overlap.** `agent` is a prefix of `agent_plan` and `agent_research`, so pure
  unique-prefix expansion can never pick `agent`. A one-letter `key` and letter absorption fix
  this ([§6.5](#65-completion-expansion-and-the-menu)).
- **Cross-repo coordination.** bob-cli ships grammar 50, the Mac must admit a new context, and
  chezmoi gets a block. This is ordinary for capture changes.

### Alternatives I considered and rejected

| Alternative | Why not |
| --- | --- |
| **One directive per tag** (`%a`, `%h`, …) | Runs out of letters, keeps the per-tag cost and drift (§1.2), and cannot be configured. |
| **Configured edge tags as free `#tag`** (extend the reserved carve-out to every configured tag) | Most WYSIWYG, but it overloads `#` further: type, drawer, heading, Pomodoro name, reserved tag. Every tag prefix would block type expansion, as clock tags already do. Tag and type names in one namespace would be ambiguous. Instead, an edge `#gtd` that names a configured tag should refuse with a rewrite to `%o:gtd` ([§6.1](#61-token-forms)). |
| **Open vocabulary** (`%o:<anything>`, menu only suggests) | Typos silently create inert tags, and the ask says "supported tag". `\#foo` already covers rare one-offs. |
| **`%#agent`** | Visually lovely, but it collides with the `#` machinery: the type menu, the `/`→`#` alias, and the `\#` double-tap escape. The `\`→`%` alias followed by `#` becomes ambiguous. |
| **Bare `%o` stays `#off`** (a "bare = default argument" convention, like `%s`=`%s1`) | The default is arbitrary: `#agent` will soon outnumber `#off`. It also gives `%o` two meanings and goes against "every tag is `%o:<name>`". `%z` is the precedent for bare-is-incomplete. |
| **Mac auto-inserts `:` after `%o<letter>`** (`%oa` → `%o:agent`) | Fast, but `%off` typed from muscle memory would become `%o:ff`. Too magical for the gain. |

---

## 3. Design goals as tests

| Goal | Test the design must pass |
| --- | --- |
| **Intuitive** | One rule: "`%o:` adds a tag." The menu appears without having to remember a name. Old spellings teach the new one. Draft order is vault order. |
| **Reliable** | parse, complete, dry-run, and commit share one resolver with the same codes and sentences. Unknown, Bob-owned, deprecated, conflicting, and agent-guarded tags all refuse before anything is written. A bad config entry is skipped with a warning; it never drops the whole list. |
| **Beautiful** | The draft paints the tag name like the tag it becomes. Menu rows read as `#name — summary` with the underlined key. The vault line uses the slot conventions Bob's Obsidian marks already render. |

---

## 4. Requirement adjustments (called out)

Each item is marked **ADDED**, **CHANGED**, or **DEFERRED** relative to the task's bullets.

| # | Adjustment | Kind | Why |
| --- | --- | --- | --- |
| A1 | **Bare `%o` is incomplete** (`needs: ["task_tag"]`) and opens the tag menu. At commit it refuses with "`%o` needs a tag — `%o:off` keeps a task off the clock" plus a one-click rewrite to `%o:off`. That rewrite should be dropped after a few release trains. | CHANGED | One meaning per token. Follows the retirement-with-rewrite precedent. |
| A2 | **The menu opens at `%o`, `%o:`, and `%o;`.** The `%` menu also gets a **Tag** row (`%o:` — "Add an Obsidian tag") that types `%o:` and chains into the tag menu. | ADDED | More discoverable. Matches the existing Stage-2 directive flow. |
| A3 | **`;` is an editor-only sigil alias** (`%o;` → `%o:` through `capture-rewrite`, with a `sigil_alias_tip`). In the CLI or a paste, `%o;agent` refuses with a rewrite to `%o:agent`. | CHANGED (clarified) | Aliases are rewrite-only by design (glossary `Capture Alias`). Also, `;` is a shell separator when unquoted. |
| A4 | **The vocabulary is Bob's tags plus configured tags.** Bob's reserved clock and agent tags (`off`, `on`, `agent`, `agent_plan`, `agent_research`) **always parse**. `tags:` in config decides **menu membership and order**, can override a summary or key, and adds personal tags. | CHANGED | "Configurable" without letting a config edit break `%o:agent` or dispatch. Mirrors "hidden types still work when typed". |
| A5 | **Bob-written tags cannot be configured:** `task`, `prj`, `prj_is_blocked`, `ref`, `chapter`, `awaiting_reply`, `unacked`, and the deprecated clock aliases. | ADDED | Those tags have writers with invariants (§1.4). |
| A6 | **Expansion fires on a unique prefix or a configured one-letter `key`.** It **absorbs the rest of the name** as Bryan types and adds **no** trailing space. | CHANGED (refined) | `agent` is a prefix of `agent_plan`. Absorption keeps "type the whole name" working after an early expansion (the Pomodoro-name precedent). |
| A7 | **Tags have a `slot`:** `trail` (default; after the title, in typed order) or `lead` (right after `#task`). | ADDED | Keeps the vault's two conventions. Lets `%o:gtd %o:pre %o:browser` produce the canonical checklist run that renders ☀ + stage label. |
| A8 | **Several `%o:` tokens per line are allowed.** Duplicates and group conflicts refuse: `off`/`on` (and aliases), and one agent mode per task. | ADDED | A general tag directive must allow more than one tag. The conflict rules carry forward from `%o`/`%a`. |
| A9 | **New tasks only in v1.** Existing-task tagging is a filed follow-up with its own decision record. | DEFERRED | It is high value (delegating an existing task), but it reopens `capture-percent-o-writes-off` and `capture-reserves-clock-tags`, and it needs the guarded task-edit path. |
| A10 | **A read-only `bob tags list [-f json]` command** shows the effective vocabulary and its warnings. | ADDED | Lets Bryan check his chezmoi block. Also the future data source for an Obsidian tag picker. |

---

## 5. Recommended vocabulary and config

### 5.1 Shape

Add a new **top-level** `tags:` block, a sibling of `types:`. Tags are vault vocabulary, not just
a capture setting: a future Obsidian picker and `bob tags list` read it too. Older bob builds
ignore unknown top-level keys; the config module has no `deny_unknown_fields`.

It is a YAML map in menu order. Each value can be one of three things:

- **null** — use Bob's summary (built-ins only).
- **a string** — the summary.
- **a map** with optional keys:
  - `summary` — one line shown in the menu.
  - `key` — one letter of the name that claims expansion in the `task_tag` menu, like
    `capture.type_accelerators`. It must appear in the name and be unique.
  - `slot` — `trail` (default) or `lead`.

Bob's built-ins carry fixed meanings that config cannot change:

- **Exclusive group:** `off`/`on` form the clock group; `agent`, `agent_plan`, and
  `agent_research` form the agent group.
- **Guard:** the agent group cannot be added by an agent.
- **Slot:** `trail`, which preserves today's `%o`/`%a` bytes.

**Validation is lenient per entry** (the pattern in `src/native/config/capture.rs`). A bad entry
warns and is skipped; it never drops the list. Each rule names the problem it catches:

- **Invalid Obsidian tag:** letters, digits, `_`, `-`, `/`, no spaces, not all digits, not
  starting with `/`.
- **Bob-owned name:** see A5.
- **Bad key:** not a letter of the name, or claimed twice.
- **Shared name with a type:** this only warns, e.g. "tag `read` shares a name with type READ;
  an edge `#read` still types the task".

### 5.2 Proposed block for chezmoi `home/dot_config/bob/config.yml`

```yaml
# Obsidian tags capture adds with `%o:<tag>` (bob-cli docs/capture.md "Tags").
# Order is the `%o:` menu order. A value is the menu summary, or a map with
# `summary`, `key` (one letter of the name that expands it, like
# capture.type_accelerators), and `slot`: `trail` (default) writes the tag after
# the title; `lead` writes it right after #task, where identity tags such as
# #gtd #pre live. Bob's own tags (agent, agent_plan, agent_research, off, on)
# always work when typed; list one here to place it in the menu or to give it a
# key. bob refuses tags it writes itself (prj, ref, awaiting_reply, …).
# `bob tags list` shows the effective list. Older bob builds ignore this block.
tags:
  agent: { key: a }
  agent_plan:
  agent_research:
  off: { key: o }
  on:
  hide: Keep it out of review and lanes
  # gtd:  { summary: GTD checklist task, slot: lead }
  # pre:  { summary: PRE (opens the walk), slot: lead }
  # post: { summary: POST (closes the walk), slot: lead }
```

The checklist tags are commented out because new checklist rows also need `[repeat::]`, which
capture does not write. Bryan can uncomment them if he wants to capture them.

---

## 6. Design detail

### 6.1 Token forms

| Typed at a line edge | Result |
| --- | --- |
| `%o:agent` | Writes `#agent` (trail slot) |
| `%o:Agent` | Writes `#agent`. Names match case-insensitively; the canonical spelling is written. |
| `%o:person/jenika` | Writes `#person/jenika` if configured |
| `%o` · `%o:` | Incomplete, `needs: ["task_tag"]`; the menu opens. Commit: A1 refusal plus the `%o:off` rewrite. |
| `%o;agent` (CLI or paste) | Invalid, rewrite to `%o:agent` |
| `%oagent` · `%o-agent` · `%o:#agent` | Invalid, rewrite to `%o:agent` when the remainder names a known tag |
| `%on` · `%off` | Invalid, rewrites to `%o:on` / `%o:off` (today `%on` refuses with "write `#on`" and `%off` rewrites to `%o`) |
| `%o:offclock` · `%o:off-clock` · `%o:untracked` | Invalid (deprecated alias), rewrite to `%o:off` |
| `%o:agnet` | `tag_not_configured`, offering up to two near names; a rewrite when exactly one is near |
| `%o:prj` · `%o:ref` · `%o:task` … | `tag_bob_owned`: "bob writes `#ref` when `bob ref` files a reference" |
| `%a` · `%a…` | Retired (never released): "`%a` is now `%o:agent`", with a rewrite |
| edge `#gtd` where `gtd` is a configured tag and not a type | `type_not_configured` copy becomes "`#gtd` is a tag, not a task type — write `%o:gtd`", with a rewrite |
| mid-line `50%o:x` · `\%o:agent` | Prose / literal, unchanged |

### 6.2 Resolution and refusals

One resolver owns every `%o:` decision for `capture-parse`, the menu's disabled rows, the dry
run, and the commit, the same way `%c` has one resolver today.

```mermaid
---
title: "How does bob resolve one %o: token?"
accTitle: "Resolution rule for the %o tag directive"
accDescr: "Four checks run in the same order in capture-parse, completion, dry run, and commit; any failed check refuses with a teaching message, otherwise bob writes the tag into its slot."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Name typed?**`"}}
  Q2{{"`**Known tag?**`"}}
  Q3{{"`**New task line?**`"}}
  Q4{{"`**Clash or guard?**`"}}
  INC["`**Incomplete**<br/>tag menu opens`"]
  R1["`**tag_not_configured**<br/>near names offered`"]
  R2["`**Shape refusal**<br/>says what the item writes`"]
  R3["`**Refuse**<br/>duplicate, off vs on,<br/>two agent modes,<br/>agent adding #agent`"]
  W["`**Write #tag**<br/>in its slot, typed order`"]
  Q1 -->|No| INC
  Q1 -->|Yes| Q2
  Q2 -->|No| R1
  Q2 -->|Yes| Q3
  Q3 -->|No| R2
  Q3 -->|Yes| Q4
  Q4 -->|Yes| R3
  Q4 -->|No| W
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3,Q4 decision
  class W,INC outcome
  class R1,R2,R3 risk
```

*Figure 1. Every surface asks the same four questions in the same order. A refusal always names
the tag and says what to do; only a clean pass writes. Rendered:
`o_tag_directive_design__cld_assets/resolve.svg` (810 × 982 px, 80.6% fit).*

The shape refusals are today's `%a` matrix (`agent_request_policy::refuse_shape`), with the tag
filled in. For example: "`%o:agent` tags a new task; this item edits an existing task — edit the
task line to add #agent."

The conflict checks read the **owning line's writable text** the way the vault reads it, using
the existing `clock_tags::line_clock_tag` and `agent_tags::line_tags`. That way:

- A typed `#on` in the title conflicts with `%o:off`.
- A typed `#agent_plan` conflicts with `%o:agent`.

The codes are:

- `duplicate_capture_marker` — kept.
- `tag_conflict` — new; carries `group: "clock" | "agent"` and replaces `off_clock_conflict`.
- `agent_request_refused` — kept.
- `tag_not_configured` and `tag_bob_owned` — new.

### 6.3 Placement

- **Trail slot:** after the title text and before Bob's inline fields and the block ID. This is
  exactly where `%o`/`%a` write today, so their bytes are preserved.
- **Lead slot:** immediately after `#task`, after any identity tag Bob itself writes.
- **Order within a slot is typed order:** left to right across the line, leading-edge tokens
  before trailing-edge ones. The result is byte-identical to Bryan typing the tags himself,
  which is the existing contract language ("byte-identical to a typed trailing `#off`").

```text
Triage the inbox rules @work %o:agent
- [ ] #task Triage the inbox rules #agent [created_at:: 2026-12-15T09:12] [created::2026-12-15]

%o:dad Call about the hoop %o:off @love          (dad: slot lead)
- [ ] #task #dad Call about the hoop #off [created_at:: …] [created::…]

%o:gtd %o:pre %o:browser Check the forecast @gtd   (gtd/pre/browser: slot lead)
- [ ] #task #gtd #pre #browser Check the forecast [created_at:: …] [created::…]
   → renders as ☀ browser  Check the forecast      (docs/task-tag-marks.md SL1)
```

A free edge `#off` or `#agent` that Bryan types himself stays where he typed it, as today.

### 6.4 Wire contract (grammar 50, `feat(capture)!`)

- **`capture-parse`:**
  - **Spans:** `task_tag` covers the whole token. It has two sub-spans: `task_tag_marker`
    (`%o:`) and `task_tag_name` (`agent`). Each span carries Bob's `hue`.
  - **Item fields:** `task_tags: [{name, tag, slot, origin}]` replaces the per-directive
    `off_clock` / `agent_request` intents.
  - **Needs:** `needs: ["task_tag"]` when the name is missing.
- **`capture-complete`:** a new `task_tag` context, described in §6.5.
- **`capture-rewrite`:** a new `expand_sigil_alias` rule for `%o;` → `%o:`, with
  `sigil_alias_tip`.
- **`bob capture` human echo:** `tags → #agent #off`, beside the existing `type → FIX` line.
- **Shell completion:** a `tags` group, e.g. `bob capture 'Fix it %o:<TAB>'` →
  `%o:agent -- Hand this task to a SASE agent`.
- **Grammar revision:** `GRAMMAR_REVISION` goes from 49 to 50. The compatibility note says:
  - bare `%o` no longer writes `#off`;
  - `%a` is retired before release;
  - `%o:<tag>` is added.

### 6.5 Completion, expansion, and the menu

```mermaid
---
title: "What happens when Bryan types %o;a?"
accTitle: "Typing flow for the %o tag directive in Mac Capture"
accDescr: "bob answers every keystroke: it rewrites the semicolon alias, serves the tag menu from config, proves the unique expansion, and writes the tag at capture."
config:
  sequence:
    actorMargin: 14
    width: 118
    messageMargin: 22
---
sequenceDiagram
  autonumber
  participant B as Bryan
  participant M as Mac Capture
  participant O as bob
  participant V as Vault
  B->>M: %o#59;
  M->>O: capture-rewrite
  O-->>M: %o: (alias)
  M->>O: capture-complete
  O-->>M: tag rows (config)
  B->>M: a
  M->>O: capture-complete
  O-->>M: auto_apply %o:agent
  B->>M: Return
  M->>O: bob capture
  O->>V: #35;agent after title
```

*Figure 2. Four keystrokes give `#agent`. bob decides the alias, the rows, the expansion, and
the write; the Mac only applies bytes. Rendered: `o_tag_directive_design__cld_assets/typing.svg`
(782 × 721 px, 83.5% fit).*

**Rows.** Each row carries:

- `replacement` and `cursor_after`;
- `name` and `tag` (`#agent`);
- `summary`;
- `origin` (`bob` | `config`);
- `accelerator`, `slot`, and `hue`;
- `disabled_reason`.

Ordering and selection:

- **Empty query** uses config order, or Bob's order when there is no `tags:` block. It returns
  `initial_selection: "none"`, as bare `#`, `%`, and `%z` already do.
- **Typed query** ranks exact, then prefix, then substring, the same as `task_type`.

Disabled rows stay visible and explain themselves:

- `#on — #off is already on this line`
- `#agent_plan — this task already asks for #agent`
- `#agent — agents cannot request agents`
- `#hide — already on this line`

**Auto-expansion** extends `decisions:capture-expands-unique-type-prefixes` and
`decisions:type-accelerators-claim-one-letter` to one more context. Bob adds `auto_apply` when
all of these hold:

- The query is a claimed `key`, **or** a unique prefix across the whole vocabulary. Built-ins
  that aren't listed in config still compete but cannot be the target, following the
  hidden-type rule.
- The replacement changes the draft.
- The reparse adds no diagnostic.

Two refinements for tags:

- **No trailing space.** The expansion inserts `%o:agent` with the caret after it.
- **Absorption.** Bob marks the proposal `absorb: "name"`, and the Mac absorbs the following
  typed letters that match the rest of the name, case-insensitively. This is the same behavior
  `isPomodoroName` gives `=`/`x=` today. So both of these work:
  - `%o:a` → `%o:agent`, then `_p` → `%o:agent_plan`.
  - Typing `%o:agent` in full is never mangled.

For Bryan's starting list, the effective one-to-three-key picks are:

| Tag | Shortest pick |
| --- | --- |
| `agent` | `a` |
| `agent_plan` | `agent_p` (or `a` then `_p`) |
| `agent_research` | `a` then `_r` |
| `off` | `o` |
| `on` | `on` |
| `hide` | `h` |

**The `%` menu** replaces the Off-clock and Agent rows with one Task-group row:
**Tag** `%o:` — "Add an Obsidian tag". Its detail previews the first few names
(`agent · off · on · hide`). Accepting it types `%o:` and continues straight into the tag menu.

### 6.6 What "beautiful" means concretely

- **In the draft:**
  - `%o:` paints in the directive teal at reduced emphasis.
  - The tag name paints in the tag's `hue`. Bob reports the hue; the Mac only renders it.
  - Default hues: violet, the "tags" ink in `docs/task-tag-marks.md`'s ink table; gray for
    `off`/`on`, which keeps today's off-clock gray.
  - The visible result reads as the tag Bryan is about to get.
- **In the menu:** `#agent` as the primary text, the summary as secondary text, the key letter
  underlined, and disabled rows greyed with their reason. There is no vault data in the rows,
  so the menu is instant.
- **In the vault:** canonical placement, so existing Obsidian marks render. These are the ☀/⚑
  checklist glyph, stage labels, and the `#hide` eye-off. Trailing tags keep titles clean.
- **Deferred:** per-tag `color:` in config (a palette slot, as `types:` has), and an Obsidian
  mark for `#agent` (for example a 🤖 glyph that becomes the agent wire). These are follow-ups,
  not v1.

### 6.7 Performance

The vocabulary is config only and is loaded once per process; `capture-parse` already reads
config for types and accelerators. Rows are O(number of tags) with no vault reads. That keeps
the type/name menu keystroke lane well inside its 50 ms budget.

Per `decisions:capture-keystrokes-have-latency-budgets` §6, the plan must still state the lanes
(`capture-parse`, `capture-complete`, `capture-rewrite`) and show `scripts/dev/bench_capture`
before and after.

### 6.8 Migration and rollout order

1. **chezmoi first.** Add the `tags:` block. Today's bob ignores it, so this is safe on every
   host.
2. **bob-cli.**
   - Land the vocabulary module and `bob tags list` as an ordinary `feat`.
   - Land grammar 50 (`%o:`, the retirements, the rewrites, the unified policy and splice, the
     completion context, the alias rule, shell completion, and docs) as `feat(capture)!`.
   - Delete `offclock_policy.rs` and `agent_request_policy.rs` in favor of one `task_tag_policy`.
     `clock_tags.rs` and `agent_tags.rs` stay; they are the vault readers.
3. **bob-mac-capture.**
   - Gate the new handling on grammar ≥ 50.
   - Add `task_tag` and `task_tag_name` to `completionSpanKinds`.
   - Add `task_tag` to `CaptureTypeExpansionContext`, with letter absorption driven by Bob's
     `absorb`.
   - Add a `taskTag` category painted from the span `hue`, and map row content.
   - Retire the `offClock` span mapping and add fixtures.
   - Watch the exact-SHA macOS CI run to green, as that repo requires.
   - **Before the Mac update:** a new bob still accepts typed `%o:agent`, and the Mac shows
     Bob's diagnostics and rewrite chips. Only the menu is missing.
4. **Memory and docs.**
   - Write a new decision record (for example `capture-percent-o-writes-tags`) that supersedes
     `decisions:capture-percent-o-writes-off` in part.
   - Write a sibling expansion-context clause.
   - Update `docs/capture.md` (the Directives table and a new "Tags (`%o:`)" section).
   - Update `docs/reference/capture-syntax.md` (replace the `%o` and `%a` cards with one
     `%o:<tag>` card, and update the summary table).
   - Update `docs/reference/configuration.md` (`tags`), `compatibility.md` (grammar 50),
     `json-outputs.md`, the generated CLI pages, and `_meta/search_smoke.yml` (`%a` → `%o:`).
   - Make all memory edits through `/sase_memory_write`.

---

## 7. Follow-ups (not v1)

1. **Tag existing tasks from capture: `@bob:o-tag-directive %o:agent`.** This is the natural way
   to delegate a task Bryan has already written. It is the hand-written path the delegation
   research expects (`research:202612/bob_task_agent_delegation/bob_task_agent_delegation.md`
   names hand tagging, capture, and a Task Card action as request sources).
   - It reuses the retype writer that `#type` already uses on existing targets.
   - It needs a decision about closed rows ("closed rows stay frozen" in
     `decisions:off-clock-follows-tag-then-note-default`).
   - Agent-guard checks would go through `agent_tags::refuse_added_for_agent`, which already
     covers task-edit plans.
   - File it as a `feature` task bead.
2. **An Obsidian "Toggle tag" picker** for the current task (a sibling of the Ctrl+Shift+P
   bullet-property picker) that reads `bob tags list -f json`. The same vocabulary would then
   serve both surfaces.
3. **Config-defined exclusive groups** (for example `pre`/`post`; `docs/freshness.md` calls
   both together a conflict where "PRE wins"), and per-tag `color:`.
4. **`%o:` on project captures** to tag the new `^prj` line. Today this refuses, and
   `bob projects sync` owns `#hide` there, so it needs its own rule.
5. **Delegation settle rule.** The delegation research says capture-origin `#agent` skips the
   settle window. If that is implemented, it must key on capture provenance, not on the
   retired `%a` token.

## 8. Open questions for Bryan

1. **Bare `%o`:** incomplete with a teaching rewrite (recommended), or keep it as `%o:off` forever?
2. **The starting tag list:** is the §5.2 list right? Should `hide` and the checklist tags be in
   the menu?
3. **`slot: lead`:** worth having in v1, or should every tag trail and the checklist case wait?
4. **Priority of existing-task tagging** (follow-up 1), given the bob-sase delegation work.

---

## 9. Recommended solution

Replace the per-tag `%o` and `%a` directives with **one line-owned task directive, `%o:<tag>`**,
backed by **one tag vocabulary**. bob owns it; it lives in chezmoi and Bryan curates it.

1. **Grammar (bob-cli, `feat(capture)!`, grammar 50).**
   - `%o:<name>` at either line edge writes `#<name>` onto the new task its line creates.
   - Any number of distinct tags are allowed per line. Names match case-insensitively and are
     written in canonical spelling.
   - Bare `%o` and `%o:` are incomplete. During the transition, bare `%o` at commit offers a
     one-click rewrite to `%o:off`.
   - `%a`, `%on`, `%off`, `%oagent`, `%o;agent`, `%o:#agent`, and the deprecated clock aliases
     all refuse with one-click rewrites.
   - An edge `#gtd` that names a configured tag teaches `%o:gtd`.
2. **Vocabulary (top-level `tags:`).**
   - Bob's reserved tags (`agent`, `agent_plan`, `agent_research`, `off`, `on`) always parse,
     with Bob-owned meanings: the clock and agent exclusive groups, the agent guard, and the
     trail slot.
   - Config sets menu order and membership, summaries, a one-letter `key`, and `slot`
     (`trail` | `lead`), and adds personal tags.
   - Bob-written tags (`task`, `prj`, `prj_is_blocked`, `ref`, `chapter`, `awaiting_reply`,
     `unacked`) and deprecated aliases are refused.
   - Validation is lenient per entry.
   - `bob tags list [-f json]` shows the effective vocabulary.
3. **One resolver** (Figure 1) shared by `capture-parse`, completion, dry run, and commit.
   - Unknown tags refuse with near names.
   - Shape refusals carry forward from the `%o`/`%a` matrix, so v1 is new-task-only.
   - Duplicates and clock/agent-group conflicts refuse, read the way the vault reads the line.
   - The agent guard is unchanged.
   - One splice writes each tag in its slot, in typed order. Trail-slot bytes match today's
     `%o`/`%a` output.
4. **Completion** (Figure 2).
   - A `task_tag` context opens at `%o`, `%o:`, and `%o;`, and from the `%` menu's single
     **Tag** row.
   - It returns config-only rows: `#name`, summary, key, hue, and disabled reasons.
   - It offers `auto_apply` on a unique prefix or a claimed key, absorbing the rest of the name
     and adding no space.
   - `capture-rewrite` adds `%o;` → `%o:`, and zsh gets a `tags` group.
5. **Mac** (thin client).
   - Admit `task_tag` for completion and expansion, and paint `task_tag_name` in Bob's hue.
   - Gate on grammar 50, and watch the macOS CI run to green.
6. **chezmoi.** Add the `tags:` block from §5.2: `agent` (key `a`), `agent_plan`,
   `agent_research`, `off` (key `o`), `on`, `hide`, with checklist tags commented out.
7. **Records.**
   - A new decision supersedes `decisions:capture-percent-o-writes-off` in part.
   - Another records the `task_tag` expansion context, extending
     `decisions:capture-expands-unique-type-prefixes` and
     `decisions:type-accelerators-claim-one-letter`.
   - File a `feature` bead for existing-task tagging (`@route:id %o:agent`) as the first
     follow-up.

**Expected outcome.** Four keystrokes (`%o;a`) give `#agent`. The next tag Bryan wants is one
line of YAML, not a 60-file change. A typo can no longer create a tag that silently does nothing.
