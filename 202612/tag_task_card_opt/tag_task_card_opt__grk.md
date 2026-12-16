# Task Card tags: a stay-open toggle of the `%o:` catalog

> **Research query:** How should Bob implement `^tag-task-card-opt` from
> `~/bob/bob.md` — a new Task Card option that adds or removes one or more
> configured tags, the same set `%o:` already writes — so the feature is
> intuitive, reliable, and beautiful? Critique the plan, call out justified
> requirement changes, and end with a recommended solution.

**Researcher:** `grk` (independent swarm report). Vault task
`bob.md#^tag-task-card-opt`, created 2026-12-16. bob-cli grammar **50**.
Live catalog from `bob capture-complete -c 10 -f json -- 'Fix it %o:'`.

## Recommended solution

**Build it. Put it on the Task Card. Bind `o`. Let Bob own the write.**

This is the right product and the right moment. Capture already tags *new*
tasks through one closed catalog (`decisions:capture-percent-o-tags-tasks`).
That record's reopen clause names two follow-ups: tagging an existing task
from capture, and a second consumer of the vocabulary. The Task Card is that
second consumer. The `%o:` family plan already listed it as follow-up 4
("An Obsidian toggle-tag picker and/or a read-only `bob tags list -f json`").

Ship one **Tags** row on the Task Card, letter **`o`**, opening a stay-open
toggle stage of the listed `capture.tags` catalog. Space drafts; a clock or
agent mate is replaced, not refused; Enter commits **one** `bob task tag`
splice. The plugin presents. Bob proves the catalog, the groups, the
bob-owned refusals, and the bytes.

That is the whole feature. Capture `@route:id %o:agent` stays a later epic.

## Bottom line

The raw task is a good idea with four load-bearing adjustments:

1. **The letter is `o`, not `g` or `T`.** `t` is already Type.
   `⇧T` is the reverse-pair grammar (`b`/`⇧B`, `l`/`⇧L`). `o` is unbound
   on the card and is the family letter `%o:` already taught.
2. **Group conflict on the card is replace, not refuse.** Capture refuses
   `%o:on` beside `#off` because a *draft* would be contradictory. A card
   is editing live state: choosing On turns Off off.
3. **`#hide` on a `^prj` is not a user toggle.** Every open `#hide` in the
   vault today sits on a project lifecycle task. `bob projects sync` owns
   that tag (`decisions:recurring-occurrences-walk-when-due`). The hide
   mark's tooltip already says so.
4. **Bob writes.** The plugin already has a hide splice that inserts
   before the trailing `^id`, while capture inserts after the title and
   before fields. A second JS writer would recreate the per-tag drift the
   `%o:` family was built to stop.

`g` is the left-hand fallback if Bryan wants `o` kept free. Keep
`capture.tags` as the config key; expose it through `bob tags list -f json`
rather than renaming chezmoi in this epic.

## Critique of the plan

The task text is two sentences:

> Add new (`g` or `T`?) option to Obsidian task card that allows you to
> add/remove one or more configured tags!
>
> This should be the same set of tags supported by the `%o` capture
> directive!

That is a complete product idea and an incomplete design. The "same set"
clause is the load-bearing one: it forbids a vault-scraped tag cloud, a
second vocabulary, and a plugin-local list of favorites. Everything else
is implied by the Task Card as it exists today.

Three parts of the raw write-up are weaker than the idea:

1. **`g` or `T` as the letter.** `T` collides with Type. On this card,
   Shift plus a letter already means the reverse of the unshifted letter.
   `g` is free and easy to hit, and it is what Bryan wrote first, but it
   teaches nothing. `%o:` has just spent a grammar break teaching that
   `o` is the tag family. Spend that teaching on the card.
2. **"Add/remove one or more" without a commit model.** A Type-style
   "Enter writes and closes" cannot add two tags without opening the
   card twice. A per-keystroke write cannot undo as one gesture. The card
   already knows the better shape: a stage that drafts, then one write.
3. **Silence about `#hide` on `^prj`, clock groups, and walk advance.**
   Those three are the ways a tag is *not* a sticker. Hide removes a row
   from `]s`. Off/On change the clock
   (`decisions:off-clock-follows-tag-then-note-default`). Agent tags
   appear in `bob agents requests`. A picker that treats them as
   independent checkboxes will fight sync, write `#off #on` on one line,
   or dispatch nothing while looking like it did.

I would still build a Task Card option. I would not build this as Command
Mode, as a click on the live `#hide` glyph, or as capture existing-task
tagging in the same epic. Command Mode runs bob commands; this edits one
task's line. The glyph is display-only (`docs/task-tag-marks.md`). Capture
existing-task tagging reopens `decisions:capture-reserves-clock-tags` and
the guarded task-edit path; the card already has a guarded write path.

## Justified requirement adjustments

Call these out as changes to the raw task, not as extras.

| # | Adjustment | Why it is justified |
| --- | --- | --- |
| A1 | Bind **`o`**. Keep `g` as the documented fallback. Reject `T`. | `t` is Type (`TASK_CARD_ROW_SHORTCUTS.theme`). Shifted letters on this card are reverse pairs. `o` is unbound in `resolveTaskCardKey` (`/^[0-9bflxtz]$/i`). |
| A2 | Stay-open **toggle stage**, Space drafts, Enter commits once. | "One or more" is a list edit. Type is single-select; tags are a set. |
| A3 | Clock and agent groups **replace** on the card. | Capture refusal copy is for a contradictory draft. The card is the editor for live exclusive state. |
| A4 | **Refuse** toggling `#hide` on a `^prj` (reason: projects sync owns it). Ordinary tasks may toggle `#hide`. | Vault census 2026-12-16: 52 open `#hide`, **all** on `#prj`/`^prj` lines; 0 on other open tasks. Hide mark tooltip: "bob writes and removes this tag". |
| A5 | Writer is **`bob task tag`**. Catalog JSON is **`bob tags list`**. Plugin is a thin client. | `cli_rules.md`: `bob task <verb>` rewrites task lines. `%o:` reopen clause: a second consumer gets its own record. Capture splice and plugin hide splice already disagree on insertion point. |
| A6 | Keep config key **`capture.tags`**. Do not rename to top-level `tags:` in this epic. | The `%o:` plan said to revisit the key when a second consumer exists. Revisit means a shared *API*, not a chezmoi churn while the loader is a week old. |
| A7 | Adding `#hide` on a `]s` landing **advances** the walk. Other tag edits stay, like Type. | `decisions:answering-advances-the-walk`: a resolving Task Card commit whose write takes the landed row out of today's walk advances once. Hide does that. Type explicitly does not. |
| A8 | Show **foreign** tags (`#gtd`, `#browser`, …) as a read-only "Also" strip. They are never rows. | Closed catalog. The card must not look like it deleted `#gtd`. |
| A9 | Do **not** ship `@route:id %o:` here. | That is `%o:` follow-up 1, with its own decision record. The card unblocks the same user job for the task under the cursor. |
| A10 | **Ctrl+D** on the Tags row clears listed catalog tags only. | Matches Ctrl+D on Type (clear to default) and on Links to (clear outgoing). Bob-owned and foreign tags stay. |

## What exists today

### The Task Card

Opened by `Ctrl+Shift+P`. Rows, in order: Schedule, Snooze `z`, Depends on
`b`, Blocks `⇧B`, Links to `l`, Linked from `⇧L`, Review every `f`, Next/Ready
`Alt+N`, Type `t`, Cancel `x`. Unbound letters include `o`, `g`, `h`, `a`,
`p`, `r`. Direct chords already skip the home row for Depends on and Links;
Type lives only as `t` on the card. Tags should follow Type: a home-row
letter is enough.

Type is the sibling to copy for *chrome* and to refuse for *commit*:

- Header line with a hue-tinted pill, `t to set` in the copy.
- Filtered stage, consequence strip (`link moves FIX → BUILD`).
- Ledger Tools setters, then a guarded link relocate.
- Enter writes and closes. Type is one value. Tags are a set.

The card already mutates `#hide` as a *side effect* of project schedule
(`normalizeProjectLifecycleHideTag` in
`bob-navigation-hotkeys/src/250-task-move.js`): insert before the trailing
block id, or strip whole-token spans. Notices say `removed #hide from N
tasks`. That path is for project occupancy, not a user toggle.

### The `%o:` catalog

Grammar 50, live on this host. Listed built-ins, in menu order:

| Tag | Group | Hue | Accelerator | Meaning |
| --- | --- | --- | --- | --- |
| `#agent` | agent | violet | `a` | Hand to a SASE agent |
| `#agent_plan` | agent | violet | `p` (segment) | Planning agent |
| `#agent_research` | agent | violet | `r` (segment) | Research agent |
| `#off` | clock | muted | `of` | Off the work clock |
| `#on` | clock | green | (exact name) | On the work clock |
| `#hide` | — | muted | `h` | Out of walks, counts, pull-in |

Five reserved names always parse; `hide` is listed by default and drops
out of the menu if `capture.tags` omits it. Bob-owned tags are never
catalog names: `#task`, `#prj`, `#prj_is_blocked`, `#ref`, `#chapter`,
`#awaiting_reply`, `#unacked`, retired `#now`, deprecated `#offclock` /
`#off-clock` / `#untracked`.

Capture writes tags after the title, before `[created::]`, priority,
`[scheduled::]`, freshness, and the block id, in typed order, catalog
spelling. v1 is new-task only. The existing-task refusal copy is "edit the
task line to add `#agent`". The Task Card *is* that edit.

A capture-complete probe from this signed agent run disabled every agent
row (`agents cannot request agents — ask Bryan to add `#agent``). The
Obsidian card Bryan uses is unsigned. The writer still has to run that
guard, because `bob task tag` is a vault writer.

### The vault

Census of `#task` lines under `~/bob` on 2026-12-16 (indented open
checkboxes `[ ]`, `[*]`, `[/]`, `[?]`, `[!]`):

| Tag | Open `#task` lines | All `#task` lines |
| --- | ---: | ---: |
| `#task` | 876 | — |
| `#hide` | 52 | 384 |
| `#agent` | 0 | 1 |
| `#off` | 0 | 8 |
| `#on` | 0 | 0 |
| `#agent_plan` / `#agent_research` | 0 | 0 |

All 52 open `#hide` lines are project tasks (`#prj` / `^prj`). Zero open
non-project tasks currently wear a catalog tag. The card's job is
**adding** `#agent`, `#off`, `#on`, `#hide`, and personal `capture.tags`
entries to tasks that already exist, and **taking them off** later. It is
not a manager for a large live set.

Foreign tags on open tasks (`#gtd` 21, `#pre` 15, `#browser` 4, `#athena`
3, …) stay authored. Lead-slot identity (`#task #gtd #pre`) is a
different family (`slot: lead` is `%o:` follow-up 2) and must not appear
as trailing `%o:` rows.

### Marks already in the editor

Exact `#hide` already renders as a quiet grey eye-off
(`bob-hide-tag-mark`, tooltip "hidden from review and lanes / bob writes
and removes this tag"). Type already renders as a hue-tinted `#TYPE`
pill, with hover copy `Ctrl+Shift+P t to change`. Agent tags still render
as ordinary violet Obsidian pills. The card should speak this visual
language, not invent a new one.

## Alternatives and why they lose

| Approach | Why it loses |
| --- | --- |
| **`T` as the letter** | Shifted letters are reverse pairs on this card. `T` would read as "the reverse of Type". |
| **`g` as the letter** | Free and left-hand, but mute. Use it only if Bryan vetoes `o`. |
| **One-shot keys without a stage** (`h` hide, `a` agent, …) | Letters collide with Type-stage filtering and with future catalog growth. "One or more" becomes N gestures and N undos. |
| **Type-style Enter-writes-and-closes** | Two tags need two card opens. |
| **Per-toggle write, stay open** | N undos, N notices, partial failure mid-set. |
| **Plugin-local splice only** | Hide insert (before `^id`) and capture insert (before fields) already disagree. Groups, deprecated clock aliases, bob-owned refusals, and the agent guard live in Rust. |
| **`bob capture-complete 'x %o:'` as the catalog API** | It is a capture protocol, cursor-shaped, new-task-shaped, and it disables rows for the *draft*. The card needs listed rows plus live line state. |
| **Command Mode row** | Command Mode runs bob commands from a sheet. This is a per-task property edit on the card Bryan already opens with `Ctrl+Shift+P`. |
| **Click the live `#hide` / `#agent` pill** | Marks are display-only; cursor/click reveals source (`docs/task-tag-marks.md`). A v1 click target fights that contract. |
| **Capture `@route:id %o:agent` in this epic** | Reopens two accepted decisions and the guarded task-edit path. Separate follow-up. |
| **Vault-scraped extra rows** | `%o:` already rejected this (`decisions:capture-keystrokes-have-latency-budgets`). Same catalog, same rule. |
| **Rename `capture.tags` → `tags:` now** | Shared *API* is the second consumer. Renaming the key is a chezmoi and loader churn with no user-visible gain. |

## Recommended design

### Surface

Add a **Tags** row to `planTaskCard`, after Type and before Cancel.

- Label: `Tags`
- Shortcut: `o`
- Detail: current listed tags as hue-tinted pills, or `none`, or `mixed`
- `Ctrl+D` on that row: clear every listed catalog tag on every target
  (foreign and bob-owned stay)

Header, under the Type line, gets the same pills so the home row teaches
the stage before `o` is pressed: `Tags [o] #hide` / `Tags [o] none` /
`Tags [o] mixed`.

`o` and Enter-on-the-row open the stage. A dedicated
`bob-navigation-hotkeys:task-card-tags` command, parallel to
`task-card-depends-on`, is optional polish and not required for v1.

### Stage

Stay-open, catalog order, compact rows in the Type-stage visual language:

- Hue-tinted `#name` pill (violet `agent*`, green `on`, muted otherwise)
- One-line description from the catalog
- Accelerator underlined at its boundary (`a`, `of`, `h`, …)
- A check well: on / off / mixed (dash)
- `#hide` well uses the existing eye-off glyph
- Disabled rows grey, with the reason (see policy)
- Consequence strip under the highlight, Type-style:
  `adds #agent · shows in bob agents requests`
  `switches #off → #on · this task on the work clock`
  `adds #hide · leaves today's walk`
  `projects sync owns #hide on ^prj`

Keys:

| Key | Action |
| --- | --- |
| `Space` or `Enter` on a row | Toggle that row in the **draft** (group replace if needed) |
| Empty-query accelerator (`a`, `h`, `of`, …) | Same as Space on that row |
| Typed query | Filter, same ranking as the TAGS menu |
| `Ctrl+Enter` or `Enter` with a nonempty draft and no row-activation | Commit the draft |
| `Esc` / `Ctrl+[` / empty Enter | Discard, back to the card |
| `Ctrl+D` | Draft-clear every listed tag |

Empty-query accelerators fire only while the filter is empty, so typing
`hide` still filters. Expansion never submits; Enter on a filtered unique
row toggles that row in the draft.

### Commit

One transaction, one notice, one undo.

```
bob task tag --dry-run -f json   # plan
bob task tag                     # apply the same plan
```

Identity is the Task Card's existing target set (cursor task, Task Link,
counted batch). The plan names, per target: tags added, tags removed,
group replacements, refusals. Mixed batches unify on first toggle (off →
all on, mixed → all on, on → all off), same as "set this property on N
tasks".

Walk rule: if the gesture started on a `]s` landing and the committed
write adds `#hide` to that landed row (and the row is in today's walk),
advance once. Removing `#hide`, toggling clock or agent, and off-landing
edits stay. Match Type's "never stamps freshness" rule: tag edits never
write `[fresh::]`.

### Writer and catalog API

**`bob tags list -f json`** (read-only, top-level; a bare `bob tags` may
default to it per `cli_rules.md`). Payload: listed entries with `name`,
`tag`, `group`, `hue`, `accelerator`, `description`, `origin`, plus
unlisted reserved built-ins as `listed: false`. Zero vault I/O. Same
loader as capture.

**`bob task tag`** (write; `--dry-run` default in the house style until
the apply flag is passed, matching `bob task relate`). Responsibilities:

1. Resolve whole-token spans with the same boundaries capture and
   `getWholeTaskTagSpans` already share (left: start/whitespace/`([{`;
   right: end/whitespace/`])}:.,;!?`).
2. Treat deprecated `#offclock` / `#off-clock` / `#untracked` as the
   clock group's Off member: removing Off removes those spellings too;
   adding Off writes canonical `#off`.
3. **Add** at the capture slot: after title, before fields / priority /
   dates / freshness / block id. Several new tags keep draft order.
4. **Remove** wherever the exact token sits, including after fields.
5. Refuse bob-owned names, unlisted non-reserved names, agent-signed
   *adds* of the agent group, `#hide` on `^prj`, and child/req lines.
6. Byte-compare against the capture splice vectors for adds.

The plugin calls these two commands. It does not parse `capture.tags`
itself. It may cache `bob tags list` for the lifetime of the card.

### Policy matrix

| Situation | Card behavior |
| --- | --- |
| Listed tag absent | Off well; Space drafts add |
| Listed tag present | On well; Space drafts remove |
| Other clock/agent tag present | Choosing this one drafts a replace |
| `#hide` on `^prj` | Disabled: `projects sync owns #hide on ^prj` |
| Agent-signed writer adding agent | Disabled with the existing refusal copy |
| Bob-owned tag on the line | Invisible as a row; never cleared |
| Foreign tag on the line | Read-only "Also `#browser`" strip |
| Deprecated `#offclock` present | Clock group shows On-well for Off; replace writes `#off` or clears |
| Requirement line | Opens the owning task, like Type |
| Counted / Task Link batch | Mixed well; first toggle unifies |
| Empty catalog (misconfig) | Row disabled: `no configured tags` |

### Beauty, concretely

- **Home row.** Type pills already exist. Tags pills sit on the next
  line in the same radius, gap, and hue mix (16% light / 24% dark tint,
  48% border). `none` is faint `o to set`, matching `t to set`.
- **Stage rows.** ~38 pt, the Mac TAGS menu's compact height, not the
  60 pt directive stack. Check well on the left, pill, description,
  accelerator. Hide's well is the eye-off already in
  `--bob-hide-tag-glyph`.
- **Draft vs live.** A drafted add tints the well; a drafted remove
  hollows it. The header pills update as the draft changes, before
  Enter, so the user sees the line they are about to write.
- **Notice.** One chip: `added #agent`, `removed #hide`,
  `switched #off → #on`, `cleared tags`. Tone `ok` for add, `info` for
  remove, matching `removed #hide from N tasks` today.
- **After write.** The editor's existing marks take over: eye-off for
  hide, ordinary violet pill for agent until `%o:` follow-up 3 ships an
  agent mark. The card does not paint a second mark system.

### Docs and memory

- Plugin reference: `docs/task-card.md` Card gestures table, a Tags
  section parallel to Type, walk-advance sentence.
- CLI: `just docs-gen` for `bob tags` / `bob task tag`; a short
  "Editing tags on existing tasks" paragraph in `docs/capture.md` Tags
  that points at the card and says capture remains new-task-only.
- Decision record, after plan approval, via `/sase_memory_write`:
  *The Task Card is the second consumer of the task-tag catalog*.
  Cites `decisions:capture-percent-o-tags-tasks` (reopen: second
  consumer), `decisions:answering-advances-the-walk` (hide advances),
  `decisions:recurring-occurrences-walk-when-due` (`^prj` hide),
  `decisions:off-clock-follows-tag-then-note-default` (clock replace).
  Group-replace-on-the-card is the claim that would reopen if Bryan
  wants capture-style refusal on the picker.

## Figures

**Reader question:** Who owns the catalog and the write?

**Caption:** Bob owns the closed `capture.tags` catalog and the
`bob task tag` splice; the Task Card drafts toggles and commits once.

![Who owns the catalog and the write?](ownership.png)

Rendered size: 655.9 × 680 px; fit scale: 99.5%. Mermaid CLI 12.0.0.

**Reader question:** How does a tag change land?

**Caption:** Space drafts a toggle or a clock/agent replace; Enter
writes one splice; adding `#hide` on a `]s` landing advances the walk
once.

![How does a tag change land?](commit-flow.png)

Rendered size: 421.5 × 1086 px; fit scale: 82.2%. Mermaid CLI 12.0.0.

## Implementation seams

**bob-cli**

- `src/native/task_tags.rs` — already the catalog. `bob tags list` is a
  thin JSON dump of `TaskTagCatalog`.
- New `src/native/task_tag_edit.rs` (name flexible) — splice, group
  replace, `^prj` hide refusal, agent-signed add refusal. Reuse
  `task_tag_policy` messages where they still apply; the shape refusal
  "new-task only" does **not** apply here.
- `src/runner.rs` — `bob tags` group (read-only default `list`) and
  `bob task tag` under the task-rewrite noun.
- Tests: capture add-slot byte parity; remove-anywhere including
  post-field `#hide`; `#offclock` → `#off`; group replace; `^prj` hide
  refuse; agent-signed add refuse; foreign tags preserved; mixed
  deprecated + canonical Off.

**bob-plugins** (`bob-navigation-hotkeys`)

- `314-task-card-key-model.js` — `o` in the action-key regex and
  `TASK_CARD_ROW_SHORTCUTS.tags = "o"`. Insert `tags` in
  `TASK_CARD_ROW_ORDER` after `theme`.
- `310-task-card-previews.js` — Tags row projection from the catalog
  JSON plus per-target whole-token spans.
- New stage mixin, cloned from `352-picker-task-card-theme-stage.js`
  for chrome, not for commit.
- `330-task-card-view.js` — header Tags line, pill reuse of
  `.bob-task-card-theme-pill`.
- `docs/task-card.md` — gestures table and Tags section.

**chezmoi**

- No change if `capture.tags` already lists the six. Personal tags
  appear on the card the moment they appear in that list.

**Not in this epic**

- Capture existing-task tagging.
- `slot: lead` for `#gtd` / `#pre` / `#post`.
- Per-tag `color:` and an `#agent` mark.
- Click-to-toggle on the live eye-off glyph.
- Renaming `capture.tags`.

## Risks

- **Sync fight.** A user-toggleable `#hide` on `^prj` would bounce every
  15 minutes. A4 closes this. If Bryan wants an explicit "keep this
  project hidden even when it has open work", that is a projects-sync
  flag, not a card toggle.
- **Two hide splices.** Until `bob task tag` exists, the plugin's
  project-schedule hide path stays. Do not route that path through the
  new writer in v1; occupancy hide is a different owner. Document the
  two writers so the next hide change consolidates them.
- **Walk surprise.** Adding `#hide` during `]s` will feel like Cancel
  (the row vanishes). The consequence strip and notice must say
  `leaves today's walk` before Enter. Alt+F remains the stay answer
  *on the walk*, not on this card.
- **Agent theatre.** Adding `#agent` does not dispatch. The description
  already says "Ask Bob to hand this task to a SASE agent"; the
  consequence strip should stay in that tense (`shows in bob agents
  requests`), never `dispatches now`.
- **Letter veto.** If Bryan wants `g`, the rest of this design is
  unchanged. If he wants `T`, push back: it breaks the reverse-pair
  grammar the card already taught.

## Open questions, each with a default

1. **Letter.** *Default: `o`.* Fallback: `g`. Reject `T`.
2. **`^prj` hide.** *Default: disabled row.* Fallback: confirm card that
   names the next `bob projects sync` rewrite.
3. **Group replace.** *Default: replace.* Fallback: disable the other
   group member's add, capture-style, which is worse on an editor.
4. **Direct command** `task-card-tags`. *Default: skip in v1*; `o` on
   the card is enough, matching Type.
5. **Bare `bob tags`.** *Default: alias of `bob tags list`*, flag-only
   read-only, per `cli_rules.md`.

## Sources

- Vault task `~/bob/bob.md` `^tag-task-card-opt` and its sub-bullet
  (read 2026-12-16).
- Audited memory: `roster:decisions`;
  `decisions:capture-percent-o-tags-tasks`,
  `decisions:task-tags-expand-unique-matches`,
  `decisions:answering-advances-the-walk`,
  `decisions:recurring-occurrences-walk-when-due`,
  `decisions:off-clock-follows-tag-then-note-default`,
  `decisions:capture-reserves-clock-tags`,
  `decisions:gmail-reply-wait-is-a-tagged-hold`,
  `decisions:type-accelerators-claim-one-letter`,
  `cli_rules.md`.
- `%o:` family lead report and plan:
  `research:202612/percent_o_tag_family/percent_o_tag_family__final.md`,
  `plan:202612/percent_o_tag_family.md` (follow-ups 1 and 4; config-key
  clause).
- Code: `src/native/task_tags.rs`, `src/native/task_tag_policy.rs`,
  `src/native/capture/plan.rs` splice at the task-tag loop,
  `src/native/capture_complete/task_tags.rs`,
  `bob-plugins` `314-task-card-key-model.js`,
  `310-task-card-previews.js` `planTaskCard`,
  `250-task-move.js` `getWholeTaskTagSpans` /
  `normalizeProjectLifecycleHideTag`,
  `352-picker-task-card-theme-stage.js`,
  `docs/task-card.md`, `docs/capture.md` Tags, `docs/task-tag-marks.md`,
  hide mark tooltip in `138-prj-hide-marks.js`.
- Live probe: `bob capture-complete -c 10 -f json -- 'Fix it %o:'`
  (grammar 50, six listed rows, agent rows disabled under
  `agent.name_env`).
- Vault census 2026-12-16 of open `#task` lines under `~/bob`.
