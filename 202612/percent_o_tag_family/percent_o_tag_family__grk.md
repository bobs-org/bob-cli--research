# Capture `%o:<tag>`: a catalog tag directive

> **Research query:** How should Bob implement `^o-tag-directive` from
> `~/bob/bob.md` — `%o:<tag>` as an Obsidian tag directive for any supported
> tag, migrating `%a` to `%o:agent`, configuring the catalog in chezmoi, and
> opening a completion menu on `%o:` / `%o;` that unique-expands as soon as
> the name is identified — so the feature is intuitive, reliable, and
> beautiful? Critique the plan, call out justified requirement changes, and
> end with a recommended solution.

**Researcher:** `grk` (independent swarm report). Vault task
`bob__o-tag-directive` (`^o-tag-directive`), created 2026-12-15. bob-cli
grammar revision **49**. Chezmoi bob config at
`home/dot_config/bob/config.yml`.

## Bottom line

**Build the family. Keep bare `%o` as off-clock. Teach `%a` into `%o:agent`.**

The task is the right product: stop minting a new `%` letter every time a
task-line tag needs a how-gesture. `%o` already writes `#off`
(`decisions:capture-percent-o-writes-off`); `%a` already writes `#agent`
(grammar 49). A third letter for `#hide`, a fourth for `#agent_plan`, and
the alphabet is a toy. One parameterized `%o:<name>` catalog, completed
the way types and route scopes already unique-expand, is the shape that
stays small as the vocabulary grows.

The plan as written needs four load-bearing adjustments, all called out
below: keep the no-arg `%o` shortcut; treat “supported tags” as a **config
catalog plus built-in policy families**, not the vault’s tag cloud; make
exact catalog names and claimed accelerators beat naive prefixes so
`agent` can expand beside `agent_plan`; reserve each catalog name as an
edge tag, never a type.

User-facing name: **tag directive**, not “Obsidian tag”. Everything Bob
writes is Obsidian. The letter `o` is already claimed by off-clock; the
honest mnemonic is “the tag family whose no-arg form is off”.

## Critique of the plan

The task is a good idea. Capture already has two one-shot tag directives
that share one implementation pattern (`TagDirectiveRow` in
`capture_complete/directives.rs`, splice in `capture/plan.rs`). The next
tag will copy that pattern a third time unless the lexer grows a catalog.
`decisions:capture-sigils-say-where-what-how` still holds: `@` is where,
`#` is what (types and reserved hashes), `%` is how. A task-line tag that
changes clock, dispatch, or review membership is a how-answer. It belongs
on `%`.

Three parts of the raw write-up are weaker than the idea:

1. **“Obsidian tag” as the mnemonic.** `#` already is the Obsidian tag
   sigil. `%o` is already off-clock. Framing `%o:` as “Obsidian” teaches
   two meanings for one letter and invites dumping every vault tag into
   the menu. Frame it as the **task-tag family**.
2. **“Any supported tag” without a boundary.** A Dataview pass over
   `file.etags` on 2026-12-15 ranked `#gtd` (1769 notes), `#task` (717),
   `#hide` (457), `#prj` (110), area-like note tags (`#work`, `#dev`,
   `#love`), nested library tags (`#zorg/reference`, `#ai/reference`), and
   `#off` on only **six** notes. A vault-scraped menu would offer
   structural tags, types, and noise, and it would scale with the vault
   on every keystroke (`decisions:capture-keystrokes-have-latency-budgets`:
   nothing per keystroke scales with the vault). “Supported” has to mean
   **configured**, with built-in policy families always present.
3. **Unique prefix as specified, with no exact-match rule.** The seed
   catalog already contains `agent`, `agent_plan`, and `agent_research`.
   Under ordinary prefix uniqueness, the query `agent` matches all three
   forever, so the requested “expand as soon as the name is identified”
   never fires for the one tag `%a` is migrating to. Type expansion
   already special-cases exact `#agent` so it does not become `#agents`
   (`capture_complete/auto_apply.rs`). The tag catalog needs the same
   exact-match-wins rule, plus claimed letters in the
   `decisions:type-accelerators-claim-one-letter` style.

I would not pick a new letter (`%g`, `%k`, `%t` is template). I would not
fold policy tags into the `#` type picker
(`decisions:capture-reserves-clock-tags` exists because that mix was
wrong). I would not make bare `%o` incomplete. Muscle memory for
`Walk the dog %o` is the accepted decision; the colon is the discoverable
family.

## Justified requirement adjustments

Call these out as changes to the task text, not silent scope.

| # | Adjustment | Why it is justified |
| --- | --- | --- |
| A1 | **Bare `%o` stays complete and writes `#off`.** `%o:off` is the catalog spelling of the same write. | `decisions:capture-percent-o-writes-off` is accepted. Grammar 37 shipped the no-arg form. Off-clock is inherited from area/project defaults (`decisions:off-clock-follows-tag-then-note-default`); the directive is the per-task override. Stealing the token would break every live `%o` draft for a weaker mnemonic. |
| A2 | **“Supported tags” = built-in policy families + `capture.tags` in bob config (chezmoi-managed).** Not every tag in the vault. | Vault `file.etags` is a cloud of structural, area, nested, and note tags. The `%` menu has to stay a short, described catalog. Config already uses the “older bob builds ignore unknown `capture` keys” pattern. |
| A3 | **Exact catalog name and claimed accelerator expand immediately**, even when the name is a prefix of a longer tag. Unique full-name prefix and `_`/`-`/`/` segment prefix (route-scope rule B) expand next. Otherwise the menu stays. | Without exact-match-wins, `%o:agent` never auto-applies beside `agent_plan`. Accelerators are how `CHORE` keeps `#c` beside `CLEAN`. |
| A4 | **Migrate `%a` with a teaching error and rewrite to `%o:agent`**, the `s:` → `%s` house style. No silent alias. | Capture grammar retires spellings by teaching (`decisions:capture-task-directives-are-line-owned`). `%a` is grammar 49, so the window is cheap. `cli_rules.md` permanent aliases apply to commands, not capture tokens. |
| A5 | **Colon is the named-argument separator for this family only.** Numeric directives stay glued (`%s3`, `%p2`, `%f0`, `%z1530`). `%s:3` remains a teaching refusal. | The task asked for `%o:` / `%o;`. A name needs a separator; a number does not. Document the split so the colon does not look like a revival of `s:`. |
| A6 | **`%o;` aliases `%o:` through capture-rewrite**, extending the existing `;` → `:` picker alias. | The task asked for it. `;` is already the unshifted colon alias for Block ID, task-link, and move pickers (`capture_language/rewrite.rs`). |
| A7 | **Catalog names become reserved edge tags** (never types), matching clock and agent. Typing `#hide` at an item edge today is a type marker and refuses `type_not_configured`. | `%o:hide` splicing `#hide` while the hash form still errors would split the two spellings `%o` / `#off` already keep in parity. Config that collides with `types:` is skipped with a warning. |
| A8 | **Seed `#hide` in chezmoi `capture.tags`.** | 457 notes carry `#hide`; 6 carry `#off`. Hide-from-review is the high-frequency task-line tag the `%` menu does not teach. Hide-on-note-bullets (tracks/PDF) stays the free `#hide` token from `research:202612/hide_tag_reading_surfaces` — `%o:` writes **task-line** tags, new-task only. |
| A9 | **New-task, line-owned, same refusal matrix as `%o` / `%a`.** Existing-task capture still does not rewrite the target’s tags. | Current policy is “edit the task line to add #off / #agent”. v1 does not become a general tag editor. |
| A10 | **User-facing copy says “Tag”, never “Obsidian tag”.** | The `%` menu already says “Off-clock” and “Agent”. “Obsidian” is the vault, not the gesture. |

## What exists today

Verified in this pass on bob-cli grammar 49.

**Two tag directives, one pattern.** `%o` and `%a` are line-owned task
directives at either edge (`directive.rs` registry). Each takes no
argument; `%off`, `%o1`, `%oa`, `%a1`, `%agent` refuse with teaching copy;
`%on` teaches `#on`. They are new-task only. The planner splices
canonical `#off` then `#agent` onto the body so every downstream writer
sees a typed trailing tag (`capture/plan.rs`). Completion Stage 1 lists
them in the Task group with `kind` `off_clock` / `agent_request` and
**no continuation** (they are complete). Shared shape policy lives in
`offclock_policy.rs` and `agent_request_policy.rs`.

**Free hashes already write the same bytes.**
`decisions:capture-reserves-clock-tags` keeps `#off`, `#on`, and the
deprecated off aliases as task tags, never types. Grammar 49 reserves
`#agent`, `#agent_plan`, `#agent_research` the same way
(`reserved_tags.rs` has two families: Clock and AgentRequest). `#hide`
is **not** in that table.

**`#` is the type picker.** Configured `types:` plus history, unique
prefix auto-apply, claimed `capture.type_accelerators` (`CHORE: c`,
`CLEAN: l` in chezmoi). Mixing policy tags into that menu is the
failure `capture-reserves-clock-tags` recorded.

**Colon after `%` is currently an error.** `%s:3` rewrites to `%s3`.
No live `%` directive takes a `:` argument. `;` aliases `:` only for
Pomodoro Block ID, item-start task link, and move bullets — not after
`%o`.

**Mac is a thin client** (`decisions:mac-capture-is-a-thin-client`).
New syntax lands in bob-cli first. The Mac already applies Bob’s
`auto_apply` replacement as its own undo group for types and route
scopes.

**Chezmoi already hosts capture vocabulary.**
`home/dot_config/bob/config.yml` sets `capture.type_leads`,
`type_accelerators`, `route_scopes`, and `route_scope_expand: unique`,
each commented “older bob builds ignore this key”.

## Why a catalog family is the right product

`%` letters are a scarce UI. Item directives occupy `c n t l`; task
directives occupy `f s z p o a`. Off and agent are the same *kind* of
answer: write a reserved tag onto the new task. Hide is the same kind.
`agent_plan` and `agent_research` are the same kind. A catalog turns
that kind into one token with a name, instead of a growing pile of
Stage-1 rows.

The `%` menu stays teachable: one Tag family under Off-clock, with the
colon as the “show me the rest” key. Discovery is the feature. Bryan
should not have to remember that agent is `%a` and hide has no letter.

Reliability comes from one splice, one refusal matrix, one reserved-tag
family table keyed by catalog entry. Today off and agent already
duplicate that stack. A third copy for hide would be the wrong
abstraction.

## Letter, colon, and semicolon

**Keep `%o` as the family letter** because the no-arg form is already
the most common tag write, and because the task named `%o:<tag>`. The
docs mnemonic is “tag family”; the no-arg default is off-clock.

Lexer:

| Token | Status | Write |
| --- | --- | --- |
| `%o` | complete | `#off` (unchanged) |
| `%o:` / `%o;` | incomplete | opens the tag catalog |
| `%o:off` | complete | `#off` (same bytes as `%o`) |
| `%o:agent` | complete | `#agent` |
| `%o:hide` | complete | `#hide` when configured |
| `%o:agent_plan` | complete | `#agent_plan` |
| `%oa`, `%off`, `%o1` | invalid | keep today’s teaching; `%off` still rewrites to `%o` |
| `%a` | retired | teaching error, rewrite `%o:agent` |
| `%on` | invalid | teach `%o:on` **and** `#on` (A1 keeps `#on` working) |

`%o;` is a rewrite, not a second spelling in the parser: capture-rewrite
turns it into `%o:` wherever a colon would open the catalog, then the
lexer sees one token. Same opacity as today’s `;` → `:` picker alias
(spaced `;` inside a record value stays literal).

Colon is reserved for **named** `%` arguments. Glued digits stay glued.
Help and the unknown-directive sentence list `%o` / `%o:<tag>`, and the
`%s:3` refusal keeps saying `%s3`.

## Unique expansion

Reuse the additive `auto_apply` proposal
(`decisions:capture-expands-unique-type-prefixes`,
`decisions:route-scopes-expand-unique-word-boundary-matches`,
`decisions:type-accelerators-claim-one-letter`). Bob proves uniqueness
over the **full catalog**, not the visible rows. The Mac applies the
replacement after one live character, own undo group, peel on
Backspace, ⌘Z restores the typed query, no re-expand.

Order of proof (all case-insensitive, `normalize_component`):

1. **Claimed `capture.tag_accelerators` letter** — `%o:a` expands
   `agent` even though `a` prefixes `agent_plan`.
2. **Exact catalog name** — query `agent` selects `agent`. This is the
   rule that makes the `%a` migration unique-expand at all.
3. **Unique full-name prefix** among names that still remain.
4. **Unique `_` / `-` / `/` segment prefix** (route-scope rule B), so
   `%o:p` can reach `agent_plan` when `p` is unclaimed and no other
   segment starts with `p`.
5. **Otherwise the menu stays.** Rows underline Bob’s `accelerator`.

Hidden or invalid config entries compete for uniqueness and cannot be
the target (same as hidden types).

Submitting an incomplete `%o:` or an ambiguous `%o:ag` refuses with
teaching copy. Return does not silently pick a tag
(`initial_selection: none` on the incomplete catalog, matching bare `%`
and bare `%z`).

Lane: this is the type/name menu keystroke (p95 ≤ 50 ms). The catalog is
config-sized, not vault-sized. Plans name that lane and bench it
(`decisions:capture-keystrokes-have-latency-budgets`).

![When a %o: query expands](capture_o_tag_directive__grk_assets/unique_tag_expand.png)

**Caption.** Claimed letters and exact catalog names expand first, so
`agent` wins against `agent_plan`; a unique prefix or segment expands
next; otherwise the menu stays and underlines the accelerator.
Rendered 778.1 × 736 px, fit 83.9%, Mermaid CLI 12.0.0, PDF-mirroring
config.

## Completion and beauty

Stage 1, bare `%`, Task group:

- **Off-clock** `%o` — replacement `%o`, complete, no continuation.
  Detail teaches the family: `or type %o: for other tags`.
- **Tag** `%o:` — replacement `%o:`, continuation caret after the
  colon, `kind: task_tag`. This is the discoverable row. It appears
  only when a catalog entry other than `off` exists (always, because
  agent is built-in).
- **Agent `%a` is gone** from Stage 1 after the teaching retirement.

Stage 2, context `task_tag` (new, parallel to `snooze` for `%z`):

- One row per catalog entry, Bob-authored `token` (`%o:agent`),
  `name`, `summary`, `detail` (policy sentence), `accelerator`,
  replacement of the whole `%o:…` token, `cursor_after` at the token
  end.
- Built-in details stay in code so they cannot drift from splice
  policy (clock exclusivity, agent-cannot-request-agents, hide-from-review).
- Config `description` appends after the em dash for user tags, and
  may override the short summary.
- Disabled rows use the same sentence parse, preview, and commit will
  use (duplicate family, wrong shape, agent signer present).
- Groups: Clock, Agent, Other — short headers, not a second UI.
- `off` is a row in Stage 2 so `%o:o` / `%o:off` are reachable from
  the colon. Bare `%o` remains the fast path.

The directive **stays in the draft until commit**, like `%o` and `%a`
today. Unique expansion completes `%o:ag` → `%o:agent`; it does not
rewrite to `#agent` in the editor. Preview already shows the spliced
hash on the planned line. Peel/undo stay the type-expansion reflexes.
Rewriting to `#agent` mid-draft would drop directive spans and make
Backspace surprising.

Highlight the whole `%o:agent` token as one `task_tag` span (or reuse
`off_clock` / `agent_request` kinds for built-ins). The Mac decodes
additively.

![Which capture gesture writes a task-line tag](capture_o_tag_directive__grk_assets/tag_write_routing.png)

**Caption.** Types stay on `#`. Bare `%o` still writes `#off`. `%o:` /
`%o;` open the catalog. Typed `#off` / `#agent` remain reserved hashes.
`%a` becomes a teaching rewrite to `%o:agent`.
Rendered 695.4 × 932 px, fit 93.9%, Mermaid CLI 12.0.0, PDF-mirroring
config.

## Config and chezmoi

New keys, ignored by older bob builds:

```yaml
capture:
  # Built-in clock and agent families are always in the %o: catalog.
  # This map adds task-line tags and optional copy. Names collide with
  # types: or reserved families are skipped with a warning.
  tags:
    hide:
      description: Keep this task out of review, lanes, and dashboards
  tag_accelerators:
    agent: a
    hide: h
    agent_plan: p
    agent_research: r
```

Rules, matching `type_accelerators` validation in
`src/native/config/capture.rs`:

- Keys normalize like type names. Values are mappings; unknown fields
  warn and skip.
- `description` is one line, trimmed, length-capped (~80 chars).
- `tag_accelerators` maps a catalog name (built-in or configured) to
  one ASCII letter that occurs in the name. Duplicates skip. Clock-tag
  prefixes that would steal `o` from the family letter are allowed
  only for the `off` entry (`f` is the better letter).
- Built-ins cannot be removed. Config may supply description and
  accelerator only.
- A name in `types:` is refused as a tag. A tag name is refused as a
  type (A7).
- Nested names (`zorg/reference`) are legal catalog keys if configured;
  they are not scraped from the vault.

Chezmoi is the right home because it is already the source of
`capture.*` vocabulary. Do not add a second tag list in a chezmoi
template or an Obsidian plugin setting. Bob owns the catalog; the Mac
renders it.

## `#hide` and other catalog candidates

**Include hide in the seed config (A8).** On a **new task line** it
means today’s task-side hide: out of review, lanes, and dashboards
(`bob projects sync` already writes it on `^prj` rows). `%o:hide` is
the how-gesture for that write. Reserve `#hide` at the capture item
edge so the hash form matches, the way `#off` matches `%o`.

**Do not use `%o:hide` for note-bullet hiding.** Tracks and reading
editions filter non-task bullets tagged `#hide`
(`research:202612/hide_tag_reading_surfaces`). That remains a typed
`#hide` on a note line, which capture still needs to accept on
record/notebook notes as that work lands. One tag, two surfaces, two
gestures: `%o:` for tasks, `#hide` for notes.

**Do not catalog** `#task`, `#prj`, `#gtd`, `#pre`, `#post`,
`#prj_is_blocked`, `#now` (retired), or area-name tags. Those are
structure, walk tiers, or note tags. `%o:` is not a Dataview tag
sprinkler.

**Built-in always:** `off`, `on`, `agent`, `agent_plan`,
`agent_research`. `on` exists so the catalog can teach the on-clock
override; it stays rare because on-clock is the default.

## Migration, grammar, and contracts

One breaking grammar revision **50**, `feat(capture)!` on the daily
train (`decisions:bob-cli-releases-ride-a-daily-train`). Do not edit
`Cargo.toml` or `CHANGELOG.md`.

Breaks:

- `%o:` and `%o;<name>` become valid (today: “`%o` takes no argument”).
- `%a` becomes a teaching error.

JSON `schema_version` stays 1 with additive fields: parse span kind
for the catalog token, completion context `task_tag`, `kind: task_tag`
on Stage-2 rows, `auto_apply` on that context. The Mac uses
`decodeIfPresent`.

`%a` rewrite copy, in the voice of the `s:` retirement:

`` `%a` is retired — write `%o:agent` to tag this task #agent ``

Quick-fix applies the rewrite. Agents still cannot add the family
(`agent_tags::refuse_added_when`).

Multiple catalog directives compose when their families differ:
`%o %o:agent` and `%o:off %o:hide` are valid. Two members of the same
family (clock, agent) refuse with the existing “keep one” sentences,
generalized to name `%o:<tag>`.

## Implementation seams

One `DirectiveKind::TaskTag { name: String }` (or an interned catalog
id) replaces the forked `OffClock` / `AgentRequest` kinds over the
same change, so splice, completion, and parse cannot drift. Policy
hooks hang off the catalog entry:

- `family: clock | agent | none`
- `reserved: true` for built-ins
- `agent_may_add: false` for the agent family
- splice order: clock tags, then agent tags, then other catalog tags,
  matching today’s “agent after off” byte layout

`classify_offclock` today treats any suffix as invalid. The new
classifier:

- empty rest → off (complete)
- rest is `:` or `;` → incomplete catalog
- rest is `:<slug>` → complete if slug is in the catalog, else invalid
  with rewrite to `%o:` and a sentence that names the nearest names

`;` handling belongs in `expand_semicolon_colon_alias` (rewrite) so
the lexer sees only `:`.

New completion context `task_tag` in `capture_complete/engine.rs`,
wired like `snooze`. Extend `auto_apply` to that context with the
four-step uniqueness proof. Do not scrape the vault.

Docs (`docs.md`): `docs/capture.md` directives table and `%` menu
contract, `docs/reference/capture-syntax.md` (`#percent-offclock`,
`#percent-agent` → `#percent-tag`), `docs/reference/configuration.md`
`capture.tags` / `capture.tag_accelerators`, clap help for `bob
capture` and `bob capture-complete` (`cli_rules.md`: no new subcommand
under `bob capture`). Search-smoke entries for `%o:`, `%o;`,
`%o:agent`. `just docs-gen` / `just docs-check`.

Decision record, via `/sase_memory_write` after an approved plan:
**Capture percent-o is the tag family** — claim: `%o` writes `#off`;
`%o:<tag>` writes a catalog tag; `%a` is retired. Partly supersedes
`decisions:capture-percent-o-writes-off` (the “takes no argument”
clause only). The free edge hashes and existing-task refusal stand.
Reopens when capture should edit tags on existing tasks, or when the
catalog should include vault-scraped recent tags.

Mac follow-through is presentation: decode `task_tag`, render Stage-2
rows and accelerator underlines, apply `auto_apply` with the existing
arm/peel/undo/Return-grace. No Swift grammar
(`decisions:mac-capture-is-a-thin-client`). Watch the exact-SHA macOS
run after the Mac push.

Tests that earn their keep:

- Lexer: `%o`, `%o:`, `%o;`, `%o:agent`, `%o:agent_plan`, `%o:off`,
  `%oa` still invalid, `%a` teaching rewrite, `%s:3` still `%s3`.
- Uniqueness: `a` with accelerator → agent; `agent` exact → agent;
  `agent_` still a menu; `agent_p` → agent_plan; a new catalog name
  stealing a prefix fails safe to the menu.
- Splice parity: `%o:agent` byte-identical to today’s `%a`; `%o:off`
  byte-identical to `%o`; `%o %o:agent` matches `%o %a`.
- Agent signer still refuses added family tags.
- `#hide` at the new-task edge is reserved once configured, not a type.
- Completion: Stage 1 tokens, Stage 2 catalog, disabled reasons agree
  with commit, `auto_apply` payload, shell `nospace`.
- Config: collision with `types:`, duplicate accelerators, unknown
  keys on old bob ignored.
- Latency signpost: `task_tag` complete lane named; catalog of ~8
  names, no vault walk.

## Risks

- **Colon dialect split.** Users may retry `%s:3`. Mitigate in the
  `%s:3` sentence and the `%` menu detail (“names use `%o:`; numbers
  glue”).
- **Prefix theft.** Adding a tag whose name starts with `h` can steal
  hide’s unique prefix; accelerators hold the one-key path. Vocabulary
  drift fails safe to the menu.
- **Hide dual meaning.** Task hide vs note-bullet hide. Docs must say
  both in one paragraph, as the hide-tag research already drafted.
- **Fresh-washing of `%o:`.** Reflexive tagging. Catalog stays opt-in
  per item; no draft-wide form.
- **Grammar 49 `%a` users.** Few; teaching rewrite is the mitigation.
  Ship `%o:` in the next train after `%a` rather than leaving two
  spellings for a year.

## Open questions

Recommended defaults in parentheses.

1. **Stage-1 Tag row** — show a separate Tag (`%o:`) row in the bare
   `%` menu, or only teach it on the Off-clock detail? (**Show the
   row.** Discovery is the feature; Off-clock stays the one-key
   shortcut.)
2. **`%on` copy** — point at `%o:on`, `#on`, or both? (**Both.**)
3. **Recent unconfigured tags** below the catalog, like recent types?
   (**v2.** v1 is config-only plus built-ins, so the menu cannot
   surprise with `#gtd`.)
4. **Existing-task tag edits** — (`v2` / reopen the decision.)
5. **Note-line `%o:hide`** — (`No.` Notes use `#hide`.)

## Sources

- Vault task `~/bob/bob.md` `^o-tag-directive` / `bob__o-tag-directive`
  (2026-12-15) and sub-bullets (`%a` → `%o:agent`, chezmoi config,
  `%o:` / `%o;` menu, unique expand).
- bob-cli grammar 49: `src/native/capture_language/{mod.rs,directive.rs}`,
  `capture_complete/directives.rs`, `capture/plan.rs`,
  `agent_tags.rs`, `clock_tags.rs`, `reserved_tags.rs`,
  `offclock_policy.rs`, `agent_request_policy.rs`,
  `capture_complete/auto_apply.rs`, `capture_language/rewrite.rs`.
- Docs: `docs/capture.md` directives table and `%` menu,
  `docs/reference/capture-syntax.md` `#percent-offclock` /
  `#percent-agent`, `docs/reference/configuration.md` `capture.*`.
- Chezmoi `home/dot_config/bob/config.yml` `capture:` block and
  `types:`.
- Vault tag census via `bob query` on `file.etags` (2026-12-15):
  `#hide` 457, `#off` 6, `#agent` absent from etags, `#gtd` 1769,
  `#task` 717.
- Audited memory: `roster:decisions`;
  `decisions:capture-percent-o-writes-off`,
  `capture-reserves-clock-tags`, `capture-sigils-say-where-what-how`,
  `capture-task-directives-are-line-owned`,
  `capture-clip-is-line-owned`, `mac-capture-is-a-thin-client`,
  `capture-expands-unique-type-prefixes`,
  `capture-type-expansion-types-the-lead`,
  `type-accelerators-claim-one-letter`,
  `route-scopes-expand-unique-word-boundary-matches`,
  `off-clock-follows-tag-then-note-default`,
  `capture-keystrokes-have-latency-budgets`,
  `bob-cli-releases-ride-a-daily-train`;
  `cli_rules.md`, `docs.md`.
- Prior research (independent of this swarm):
  `research:202611/capture_percent_how_family/capture_percent_how_family.md`,
  `research:202612/hide_tag_reading_surfaces/hide_tag_reading_surfaces.md`
  (Q9: `%h` as a later nicety; this family subsumes that letter),
  `research:202612/capture_type_auto_apply`,
  `research:202612/capture_digit_route_scopes`.

## Recommended solution

Ship **grammar 50** as one `feat(capture)!` on the release train:

1. **`%o` remains the complete off-clock directive** and still writes
   canonical `#off`.
2. **`%o:` / `%o;` open a `task_tag` completion context** listing the
   built-in clock and agent families plus `capture.tags` from bob
   config (chezmoi). Accepting a row, or unique-expanding under A3,
   leaves a complete `%o:<name>` token in the draft. Commit splices
   the canonical `#name` onto the new task line, byte-identical to
   typing that reserved hash, through one catalog-driven splice.
3. **`%a` retires** with a rewrite to `%o:agent`. Agent-cannot-request
   and family exclusivity stay in code, keyed by catalog family, not
   by letter.
4. **Seed chezmoi** with `capture.tags.hide` and accelerators
   `agent: a`, `hide: h`, `agent_plan: p`, `agent_research: r`.
   Reserve configured names at the item edge so `#hide` and
   `%o:hide` are the same write.
5. **Mac** decodes the additive context and applies Bob’s
   `auto_apply`; it does not learn `%o:` itself.
6. **Record the decision** that `%o` is the tag family, partly
   superseding the no-argument clause of
   `decisions:capture-percent-o-writes-off`.

That is the intuitive path (one letter, colon for the rest, `;` for
the same key), the reliable path (one catalog, one splice, uniqueness
proved by Bob), and the beautiful path (a short described menu,
underlined accelerators, off-clock still one key).
