# Tags on the Task Card: `o` toggles the `%o` catalog on existing tasks

> **Research query.** Work the `^tag-task-card-opt` task in `~/bob/bob.md`: *"Add new
> (`g` or `T`?) option to Obsidian task card that allows you to add/remove one or more
> configured tags!"*, with the child note *"This should be the same set of tags
> supported by the `%o` capture directive!"*. Lead the design so it is intuitive,
> reliable, and beautiful. Critique the plan, adjust the requirements where justified
> (called out), and end with a recommended solution.
>
> **Researcher:** cld (one of four in this swarm), 2026-12-16. Evidence comes from the
> bob-cli workspace at `1c069079`, the bob-plugins linked checkout at `aa9b0421`, the
> live vault and `~/.config/bob/config.yml`, live `bob capture-complete` output, audited
> SASE decision records, and the prior `%o` swarm's final report.

---

## TL;DR

**Build it. It is the right next step for the `%o` tag family**, and two accepted
decisions anticipate it: their "Reopens when" clauses name exactly this case (*tags on
existing tasks*; *a second consumer of the tag vocabulary*). Right now a catalog tag can
be written only at birth. After that it means hand-typing `#agent` or `#hide` into the
line, which brings back the typos, deprecated spellings, group conflicts, and misplaced
tokens that the closed catalog was built to prevent.

Six adjustments to the request, each argued below:

1. **Use `o`, not `g` or `T`** (with `#` as a silent alias). `o` is already Bob's "tag"
   letter (`%o:`), and the card can reuse capture's accelerators unchanged. `Ctrl+Shift+P`
   `o h ↵` hides a task, and `o a ↵` asks for an agent: the same letters you type after
   `\o;` in capture. `⇧T` would break the card's Shift grammar, where Shift means "the
   reverse relation" (`b`/`⇧B`, `l`/`⇧L`).
2. **Stage changes, then commit once.** Toggles collect in a checklist and `↵` writes
   them together. That gives one guarded write, one `Ctrl+Z`, one notice, and at most
   one walk advance. Toggling live, the way Linear does, would scatter each of those.
3. **Get the catalog from Bob, not from config.** Add a read-only `bob tags -f json`,
   cached through a new `api.taskTags` in bob-ledger-tools. The plugin never
   re-implements `capture.tags` loading or validation.
4. **Refuse tags a Bob writer would revert.** `bob projects sync` owns `#hide` on every
   `^prj` line, and it strips `#hide` from ordinary tasks in a project with a project
   date. Toggling `#hide` there "works" for a few minutes and then silently undoes
   itself. 62 of the 66 open `#hide` tags in the vault sit on `^prj` lines.
5. **Group tags behave as radio buttons.** Picking `#agent_research` on an `#agent` task
   swaps the two, and the row says so (`↔ replaces #agent`). Capture refuses a conflict
   because it cannot ask; a picker can resolve it in place.
6. **Write a new decision record** (*Task Card tags toggle the catalog on existing
   tasks*), plus a shared line-edit contract with vectors (a Rust owner and a JS twin).
   This keeps the card's writes byte-compatible with `%o` and ready for the anticipated
   `@route:id %o:agent` capture follow-up.

---

## 1. What exists today (verified)

### 1.1 The Task Card and its free keys

The Task Card (`Ctrl+Shift+P`) is the property hub for a task, a dedicated Task Link,
or a counted batch (`docs/task-card.md` in bob-plugins). Its root key model is
`resolveTaskCardKey` (`plugins/bob-navigation-hotkeys/src/314-task-card-key-model.js`):

| Bound at the card root | Meaning |
| --- | --- |
| `0`–`9` | priority levels |
| `b` / `⇧B` | Depends on / Blocks (**reverse** pair) |
| `l` / `⇧L` | Links to / Linked from (**reverse** pair) |
| `f`, `t`, `x`, `z` | Review every, **Type**, Cancel, Snooze |
| `Enter`, `Backspace` | open the selected row, back |
| `Ctrl+Enter`/`⌘↵`, `Alt+P`, `Ctrl+R`, `Ctrl+D`, `Alt+N` | recommendation, refresh, delete property, lane |
| `Esc`, `q`, `Q`, `Ctrl+[` | close (`469-ctrl-modifiers.js`, per `decisions:q-and-ctrl-bracket-mirror-esc`) |

**`o`, `g`, `T`, and `#` are all unbound** (grep of the card, picker, and key model).
The rows are, in order, `schedule, snooze, depends-on, blocks, links-to, linked-from,
review-every, lane, theme (Type), cancel` (`TASK_CARD_ROW_ORDER`).

The closest analogue is the **Type stage** (`t`, `315-task-card-theme-stage.js`,
`352-picker-task-card-theme-stage.js`):

- A filtered picker with hue pills.
- A one-line **consequence** under the selected row (`link moves FIX → BUILD`).
- Writes through Ledger Tools setters with guarded identity.
- Never stamps freshness and never advances the walk.

Its vocabulary comes from a cached `bob themes list -a -f json`, which bob-ledger-tools
spawns, caches stale-while-revalidate, and serves as `api.themes`
(`279-plugin-pomodoro-themes.js`). That is the pattern to copy.

### 1.2 The `%o` catalog

`src/native/task_tags.rs` owns `TaskTagCatalog`:

- **Five reserved built-ins** that always parse: `agent`, `agent_plan`, `agent_research`
  (group **agent**), and `off`, `on` (group **clock**).
- **`hide`**, seeded by default and ungrouped.
- **Config:** `capture.tags` (authoritative order, descriptions, accelerators).
- **Personal tags:** no group, no hue.
- **Eleven Bob-owned tags** that are never catalog names: `task`, `prj`,
  `prj_is_blocked`, `ref`, `chapter`, `awaiting_reply`, `unacked`, `now`, plus the
  deprecated clock spellings `offclock`, `off-clock`, and `untracked`, which rewrite to
  `off`.

Bryan's live config lists exactly the six seed tags, with `accelerator: a` on `agent`
(`~/.config/bob/config.yml:287`). `bob capture-complete -f json --cursor 10 'Fix it %o:'`
returns the TAGS rows with `tag`, `name`, `summary`, `description`, `origin`, `hue`
(`violet` for agents, `green` for `on`, none for `off`/`hide`), `accelerator` (`of`,
`h`, …), and `disabled_reason`. In this SASE agent shell the agent rows came back
disabled: *"agents cannot request agents"*.

Per `decisions:task-tags-expand-unique-matches`, the seed catalog's accelerators are
**`a`, `p`, `r`, `of`, `on`, `h`**: a claimed letter first, then a unique name prefix,
then a unique `_`/`-`/`/` segment. Bryan asked for this himself in the `^o-tag-directive`
notes (*"fully expand the target tag as soon as enough characters are typed to uniquely
identify the tag name"*).

### 1.3 The decisions this task reopens or touches

| Decision | What it says that matters here |
| --- | --- |
| `capture-percent-o-tags-tasks` | v1 is **new-task only**. *Reopens when* capture should tag existing tasks **or a second consumer of the tag vocabulary appears**. The Task Card is that second consumer. |
| `task-tags-expand-unique-matches` | The accelerator rule. *Reopens when* Bryan wants … **tags on existing tasks**. |
| `answering-advances-the-walk` | *A resolving Task Card commit* on a `]s` landing advances the walk once. Every card write closes the card. |
| `q-and-ctrl-bracket-mirror-esc` | `q` and `Ctrl+[` alias Esc's layer. `q` types inside text controls. |
| `off-clock-follows-tag-then-note-default` | Clock resolution is `#on` > `#off` (or a deprecated alias) > nearest note default > on-clock. Closed rows stay frozen. |
| `gmail-reply-wait-is-a-tagged-hold` | `#awaiting_reply` is Bob-owned and is never offered. |
| `mac-capture-is-a-thin-client` | Any later Mac "tag an existing task" must come from bob, so the line contract should live in bob-cli. |
| `card-editors-cover-authored-type-fields` | Governs property-card `=` editors, not the Task Card. It is still the precedent for "an authored key ships with its editor". |

The prior swarm's final report (`research:202612/percent_o_tag_family/…__final.md`)
already lists this work as follow-up #4: *"An Obsidian 'toggle tag' picker and/or a
read-only `bob tags list -f json` sharing the same vocabulary."* Its follow-up #1,
*"Tag existing tasks from capture"*, is the Mac counterpart.

### 1.4 What the vault says

A census of the 971 open `#task` lines outside `done/`:

| Tag | Open lines | Notes |
| --- | ---: | --- |
| `#hide` | 66 | **62 are on `^prj` lines, which `bob projects sync` owns.** 4 are on ordinary tasks (3 `#ref`, 1 `^trip`). |
| `#agent*` | 0 | Agent requests are brand new: one closed task has one (2026-12-15), and it was hand-typed between fields. |
| `#off` / `#on` | 0 / 0 | One deprecated `#offclock` survives, and one retired `#now`. |
| `#gtd` / `#pre` / `#post` | 42 / 29 / 9 | Checklist lead-slot tags. Not in the catalog. |
| free tags (`#browser`, `#terminal`, `#athena`, `#person/jenika`, …) | ~20 | Not in the catalog. Must be left alone. |

Hand-typed tags sit wherever Bryan's cursor happened to be:
`[fresh:: …] #hide ^ref`, `[created::…] #hide [priority:: high] ^trip`, and
`[created_at:: …] #agent [created::…]`. Any reader or remover has to find them anywhere
on the line.

### 1.5 Writer-owned tag contexts (the reliability trap)

`docs/projects.md` (§Sync Rules and the ordinary-task table) and
`src/native/projects/model.rs`:

- **`^prj` lines:** sync owns `#hide`. It removes `#hide` when the project has no
  unhidden open work, adds it back otherwise, and forces exactly one `#hide` while a
  project date is in the future. `docs/freshness.md:630` agrees: *"bob projects sync
  owns that tag."*
- **Ordinary tasks in a project whose `^prj` carries a valid project date:**
  `ordinary_hide_needs_removal` strips every whole-token `#hide` on each run.
- **Event Tasks:** `#off`/`#on` follow Google until you edit them. *"Your add/remove
  wins and is reported once"* (`docs/gcal.md:782`). Card edits are fine here and worth
  saying out loud.

A naive tag toggle would let Bryan add `#hide` to a `^prj` line or a dated-project task
and watch the next `bob tick` remove it. That is the most important reliability rule in
this design.

### 1.6 Side effects per tag

- **`#hide`** takes the task out of walks, plan counts, and pull-in offers
  (`docs/plan.md`, `docs/freshness.md`). On a `]s` landing, adding it removes the row
  from the walk, so per `answering-advances-the-walk` the commit **advances**.
- **`#agent*`** makes an open Ready, Next, or WIP task appear in `bob agents requests`
  (`eligible: true`). Blocked tasks are listed but `eligible: false`
  (`docs/agents.md` §Requests). The SASE bridge does the dispatch, writer-pinned by
  `agents.writer`, which is **not set** in the live config today, so dispatch writes
  currently fail closed. Removing the tag withdraws the request. A bound
  `[[agents/…|🤖 …]]` link stays.
- **`#off`/`#on`** change the *effective* clock for future stamps. Closed rows stay
  frozen. bob-ledger-tools already resolves the effective clock in JS
  (`taskEffectiveClockResolution`, `036-pomodoro-clock.js`).

---

## 2. Is this a good idea?

**Yes.** Five reasons:

1. **It closes an asymmetry.** The catalog exists so tags are spelled right, don't
   conflict, and land in the right place. Today that guarantee lasts exactly until a
   task is born. Every later tag is a hand edit, as the `#offclock` and `#now` drift and
   the `#agent`-between-fields placement show.
2. **Agent delegation of existing work is the headline use.** `#agent` on a task that
   already exists, with its notes, reqs, and parent chain, is what the dispatch bridge
   consumes. The morning walk is where Bryan decides "an agent should do this". `]s`,
   then `Ctrl+Shift+P o r ↵`, delegates a research task from the landing.
3. **`#hide` becomes a walk answer.** "Not now, and stop showing me" is currently a hand
   edit. As a card commit it advances the walk like any resolving answer.
4. **It is cheap to learn.** Same letter family (`o`), same accelerators, same hues,
   same catalog as capture. No new vocabulary.
5. **The infrastructure is there.** Type-stage UI and consequence line, theme-style
   cached bob JSON, guarded editor transactions, walk-advance plumbing, the JS clock
   resolver, and the twin-with-vectors convention (`014b-req-instants-twin.js` and its
   siblings).

**Risks, each with a mitigation in §4:**

- **`#agent` is a "launch" button on a fast key path.** No `↵` on an untouched stage,
  nothing preselected, a consequence line, and a second `↵` for batches.
- **Writer-owned contexts** (§1.5). Show disabled rows with the owner's reason.
- **Catalog freshness on mobile**, where bob cannot run. Persist the last snapshot and
  fall back to the reserved five.
- **Card density.** It adds one row and one header line, both using existing patterns.
- **Low current usage** (§1.4). The value is forward-looking: agents and personal tags.
  That is why the v1 scope below stays tight.

**Would I take a different approach?** Not a different surface. The Task Card is where
task properties live, and a separate "tag card" would be a second hub. I would change
*how* it works: the key, staged commits, a Bob-sourced catalog, writer-owned refusals,
and group swaps (§3).

---

## 3. Requirement adjustments (called out)

| # | Change | Kind | Why |
| --- | --- | --- | --- |
| **R1** | The key is **`o`**, with `#` as an alias. Not `g`, not `T`. | CHANGED | `o` is Bob's tag letter (`%o:`), and capture's accelerators carry over unchanged. `⇧T` breaks the card's Shift = reverse grammar (`b`/`⇧B`, `l`/`⇧L`). `g` is free but arbitrary, and the fallback if Bryan prefers it. |
| **R2** | Multi-toggle is **staged; `↵` commits once.** | CLARIFIED | The task says "one or more". One write, one undo, one notice, and one walk decision per gesture match every other card write ("every card gesture that writes closes the card"). |
| **R3** | The catalog comes from Bob: a new read-only **`bob tags -f json`**, cached as `api.taskTags`. | ADDED | "The same set as `%o`" must hold even for bad config entries, unlisted reserved built-ins, and Bob-owned refusals. Only Bob's loader guarantees that. |
| **R4** | Rows a Bob writer would revert are **disabled with the owner's reason**: `#hide` on `^prj`, and `#hide` in a dated project. | ADDED | Otherwise the edit silently undoes itself on the next `bob tick`. |
| **R5** | Group tags (agent, clock) are **radio-like**: picking one swaps out its sibling. | ADDED | Capture refuses conflicts because it cannot ask. A picker can resolve them visibly (`↔ replaces #agent`). |
| **R6** | Only **catalog** tags are editable. Free, checklist, and Bob-owned tags appear read-only. No tag creation from the card. | CLARIFIED | The vocabulary is closed and config-owned (`capture-percent-o-tags-tasks`). An unknown typed name offers near names and points at `capture.tags`. |
| **R7** | A catalog tag **already on the line** always gets a row, even when unlisted (for example, a reserved `#on` that config omits). | ADDED | You must always be able to remove what you can see. |
| **R8** | **Closed tasks are skipped** (listed as ineligible, like Snooze). | ADDED | Tags on history mean nothing, and `#agent` on a closed task is never eligible. |
| **R9** | A **decision record** plus a shared **task-line-tags contract** (Rust owner, JS twin, vectors). | ADDED | Two decisions' reopen clauses fire. The contract keeps the card byte-compatible with `%o` and serves the Mac follow-up. |
| **R10** | Keep the config key **`capture.tags`**, but reword its comment to name both writers. | CLARIFIED | The prior swarm deferred a top-level `tags:` "until a second consumer exists". The card is defined as *the `%o` catalog on existing tasks*, so the key still tells the truth. Revisit when a consumer needs a different set, such as `slot: lead` checklist tags. |

---

## 4. Design

### 4.1 Opening the stage

| Gesture | Result |
| --- | --- |
| `o` (alias `#`) at the card root | Opens the **Tags** stage. |
| `Enter` on the **Tags** row | Same stage. |
| New command `bob-navigation-hotkeys:task-card-tags` (no default hotkey) | Opens the stage directly, like `Ctrl+Shift+B`/`L` do for their stages. Bryan can bind `Alt+T` or similar. |
| `Ctrl+D` on the Tags row | Removes **every editable catalog tag** on the target(s) in one write (consistent with Ctrl+D "delete the selected property"). Disabled rows' tags stay. |

The Tags row sits **right after Type** (`… lane, theme, tags, cancel`), with shortcut
badge `o`. The header gains a Tags line under the Type line:

```
Type  [BUILD] from dev
Tags  #agent_research  #hide   · o to edit          (or)   Tags none · o to add
```

The header uses the catalog hue pills from Type (`.bob-task-card-theme-pill.is-violet`
and so on), muted for unhued tags. Batches read `Tags mixed · 3 tasks`. Color is never
the only signal: the pill text is the tag.

### 4.2 Stage anatomy

The stage reuses Type's filtered-picker frame and pill CSS:

```
╭───────────────────────────────────────────────────────────────────────────╮
│ ‹  Tags · Plan trip                                            ~/bob/…md   │
│    Ready · P2 · in 9 days                                                  │
├───────────────────────────────────────────────────────────────────────────┤
│  #▏                                                                         │
│                                                                             │
│   a   ○  #agent            Ask Bob to hand this task to a SASE agent        │
│   p   ○  #agent_plan       … a SASE planning agent                          │
│   r   ◉  #agent_research   … a SASE research agent              + add       │
│   of  ○  #off              Off the work clock        ◌ inherited · love    │
│   on  ○  #on               Keep on the work clock                           │
│   h   ☐  #hide             Hide from walks, plan counts, pull-in   − remove │
│                                                                             │
│   also on this line   #person/jenika                                        │
├───────────────────────────────────────────────────────────────────────────┤
│  + #agent_research   − #hide                                                │
│  🤖 asks SASE for a research agent · back in walks and plan counts          │
│  … Plan trip #agent_research [fresh:: 2026-10-08] [created::…] ^trip        │
│  letters toggle · space toggles · ↵ apply 2 changes · esc discards          │
╰───────────────────────────────────────────────────────────────────────────╯
```

**Row anatomy, left to right:**

1. **Key badge.** Bob's per-row accelerator from `bob tags`.
2. **State glyph.**
   - `☐`/`☑` for ungrouped tags.
   - `○`/`◉` (radio) for grouped tags.
   - `◐` for **mixed** in a batch.
   - `⊘` for disabled.
3. **Hue pill.** The `#tag` itself.
4. **Description**, muted, from the catalog.
5. **Right-hand annotation**, only when something will change:
   - `+ add` (green ink).
   - `− remove` (struck, red ink).
   - `↔ replaces #agent` (amber).
   - On mixed batches: `+ on 3 of 5`.

**Ghost state** (clock rows only). When the line has no clock tag but the effective
clock is inherited, the matching row carries a quiet `◌ inherited · love` (or
`· offclock_types on love`). Picking `#on` then reads `overrides love's off-clock
default`. Bryan never adds a redundant `#off`, and he can see why a task is already off
the clock.

**Footer**, three quiet lines:

1. The **diff chips**: what `↵` will do.
2. The **consequence strip**: at most three clauses (§4.5).
3. A **line preview**: the post-write task line, ellipsized from the left. Inserted
   tokens are underlined in green and removed tokens are struck. You see the exact bytes
   before you commit. This is the reliability feature that makes the card trustworthy.

The key hint line adapts: `↵ apply 2 changes`, `↵ toggle #hide and apply` (nothing
staged, a row highlighted), or `nothing to apply` (untouched).

**"Also on this line"** lists non-catalog tags read-only:

- Checklist lead tags (`#gtd #pre`) and free tags appear plain.
- Bob-owned tags (`#prj`, `#prj_is_blocked`, `#awaiting_reply`, `#unacked`) are omitted.
  They already have marks and owners.
- A deprecated clock spelling appears as `#offclock → #off` with a hint that toggling
  `#off` writes the canonical spelling.

**Accessibility.** Rows use `role="menuitemcheckbox"`/`menuitemradio` with
`aria-checked="true|false|mixed"` (WAI-ARIA tri-state), and tooltips never contain `::`
(the Dataview rule the plugins already follow).

### 4.3 Keys inside the stage

This mirrors capture's TAGS menu, but with toggles instead of insertions.

| Key | Effect |
| --- | --- |
| letters, digits, `_`, `-`, `/` | Typed into the filter. **When the query equals a row's accelerator, that row toggles**, the query clears, and the row flashes. Otherwise rows filter by capture's ranking: accelerator, exact, prefix, segment, substring. |
| keys that continue the just-toggled tag's name | **Absorbed** (capture's `overtype`), so typing `hide` in full toggles once. Ends on the first non-matching key. |
| `Space` / `Tab` | Toggle the highlighted row. |
| `↑`/`↓`, `Ctrl+P`/`Ctrl+N` | Move the highlight. **Nothing is highlighted on open** (capture's `initial_selection: none`). |
| `↵` | Apply staged changes. With nothing staged and a row highlighted: toggle that row and apply (the single-pick fast path). With nothing staged and nothing highlighted: `nothing to apply`, no write. |
| `Ctrl+D` | Stage removal of every present, editable catalog tag. |
| `Backspace` on an empty query / Back | Return to the card without writing (card convention). |
| `Esc`, `Ctrl+[` | Clear a non-empty query first, then back out (`q-and-ctrl-bracket-mirror-esc`). `q` types in the filter, as that decision requires for text controls. |
| a disabled row's accelerator | Flash the row and its reason, with no toggle. A claimed letter never reaches another tag (`task-tags-expand-unique-matches`). |

The fast paths on the seed catalog:

| Intent | Keys after `Ctrl+Shift+P` |
| --- | --- |
| hide / unhide | `o h ↵` |
| ask for an agent / planning / research agent | `o a ↵` · `o p ↵` · `o r ↵` |
| take off the clock / pin on the clock | `o o f ↵` · `o o n ↵` |
| research agent **and** hide | `o r h ↵` |
| strip every catalog tag | `Ctrl+D` on the Tags row (or `o Ctrl+D ↵`) |

**Why not let the accelerator commit by itself** (`o h` with no `↵`)? It would make
"one or more" impossible without a modifier. It would also let an `a` launch an agent
one keystroke after opening the card. One explicit `↵` is the right price.

### 4.4 Row states and batches

- **Single target:** checked when the line carries the tag, as read by the vault reader
  for that tag's group (§4.6). Toggling flips the staged state.
- **Batch** (counted or Task Link targets): `☑` all, `☐` none, `◐` some. A mixed row
  cycles **some → all → none → some (as is)**, the APG tri-state cycle, where "mixed"
  means *leave each target alone*. The annotation names the count (`+ on 3 of 5`).
- **Groups:** staging an agent tag unstages or removes the other agent tags on each
  target. Clock works the same way (`#off` ↔ `#on`, and any deprecated off spelling
  goes with it).
- **Disabled rows** (`⊘` + reason, still visible so the vocabulary stays learnable):

| Row | When | Reason copy |
| --- | --- | --- |
| `#hide` | target is a `^prj` line | `bob projects sync owns #hide on ^prj` |
| `#hide` | ordinary task whose note's `^prj` carries a valid project date | `bob projects sync removes #hide while <stem> has a project date` |
| any | target closed | `closed tasks keep their history` (batch: skipped and listed) |
| any | catalog unavailable and not cached | `Tags need bob once on desktop` |

In a batch, a row disabled for some targets applies to the others and lists the skipped
ones. That matches how Snooze treats ineligible targets.

### 4.5 Consequence copy

The consequences are computed in JS from facts the card already holds, the way the Type
stage does it. Keep them to one short clause each, Bob vocabulary only.

| Change | Condition | Clause |
| --- | --- | --- |
| `+ #hide` | ordinary | `leaves walks, plan counts, and pull-in offers` |
| `+ #hide` | on a `]s` landing | append `· walk moves on` |
| `+ #hide` | Next or In Progress | `stays Next · skips its daily lane review` |
| `− #hide` | — | `back in walks and plan counts` |
| `+ #agent*` | Ready, Next, or WIP | `🤖 asks SASE for an agent` (`… a planning agent`, `… a research agent`) |
| `+ #agent*` | Blocked | `🤖 request waits · Blocked tasks are not dispatched` |
| swap agent mode | — | `🤖 agent → research agent` |
| `− #agent*` | — | `withdraws the agent request` (+ `· 🤖 <name> keeps running` when an agent link is bound) |
| `+ #off` | effective clock on | `clock on → off for future sessions · closed rows keep theirs` |
| `+ #off` | already off by inheritance | `already off via love · the tag pins it` |
| `+ #on` | effective off by inheritance | `overrides love's off-clock default` |
| `± #off`/`#on` | Event Task | `your clock tag now wins over Google's` |
| any | recurring task | `carries to each next occurrence` |
| personal tag | — | its configured description, or `tags this task #<name>` |

A **batch that adds any agent tag to two or more targets** arms a second press, reusing
the counted-close confirm pattern: `🤖 Asks SASE for 4 agents — ↵ again to confirm`.

### 4.6 What a commit writes

**Reading "present".** Use one reader per group, matching the vault readers:

- clock: `clock_tags::line_clock_tag`, which includes deprecated spellings and `#on`
  wins;
- agent: `agent_tags::line_tag_spans`;
- ungrouped: the boundary-aware `line_tag_spelling`.

All three are case-insensitive, whole-token, and ignore code spans and Markdown links.

**Adding** a tag writes the catalog spelling:

- If the line already carries catalog tags, insert the new one **right after the last of
  them**, so tags stay clustered in the order they were added.
- Otherwise insert at the **`%o` slot**: after the task text, before the trailing
  metadata run (inline fields, Tasks emoji fields, the block ID).

On a new-task-shaped line this is byte-identical to what `%o:<tag>` writes at birth. On
**Event Task** rows the slot is gcal's row *suffix* (`RowSpans`), never inside the bold
Google title span.

Worked example on this very task:

```
- [*] #task Add new (`g` or `T`?) option … tags! [created_at:: 2026-12-16T11:31] [created::2026-12-16] ^tag-task-card-opt
                                     o a ↵  ⇒
- [*] #task Add new (`g` or `T`?) option … tags! #agent [created_at:: 2026-12-16T11:31] [created::2026-12-16] ^tag-task-card-opt
```

**Removing** a tag deletes every whole-token occurrence, case-insensitive, outside code
spans and links. For `#off`, that includes the deprecated spellings. Each removal takes
exactly one adjacent space. Existing double spaces between Tasks fields stay
byte-identical.

**Never touched:** `#task`, the lead slot (`#gtd #pre`), Bob-owned tags, free tags, any
field, the status box, or the block ID.

**Write path:**

- One guarded editor transaction per gesture, with a preimage guard on each target's
  exact line text from when the card opened. A stale line refuses with the card's usual
  stale notice.
- Use the editor when the note is open, else the vault process with the same guard
  (the Type stage's `Ledger Tools setters with guarded identity`).
- **One `Ctrl+Z`** for a single-note edit. Cross-note batches undo per editor (the
  existing Snooze and Type rule).

**Notice:** `🏷 #agent_research added · #hide removed`, with pills and the usual undo
hint. In a batch: `🏷 #hide on 3 tasks · 2 skipped (closed)`.

### 4.7 Lanes, freshness, and the walk

A tag commit:

- changes **no status, lane, schedule, priority, ID, or Work Log**;
- **never stamps freshness**, the same as Type;
- advances the walk **only through the existing resolving-commit rule**
  (`answering-advances-the-walk`): on a `]s` landing, a commit whose write takes the row
  out of today's walk (in practice `+ #hide`) advances exactly once, and everything else
  stays.

No new walk rule is needed. Nav already judges the outcome through
`reviewWalk` capture/continue.

### 4.8 Mobile and no-bob

`api.taskTags.fetch()` is desktop-only, like `api.themes`. The last good report is
persisted in plugin data. Without a fresh fetch, the stage uses the persisted snapshot.
With no snapshot at all, it falls back to the **five reserved built-ins**, which always
parse whatever the config says, with a quiet footer: `bob unavailable · showing built-in
tags`. The line twin is pure JS, so writes work on mobile.

---

## 5. Architecture: where the rules live

| | **A.** Plugin reads `config.yml` + JS catalog twin | **B.** bob write op (`bob task tag … --dry-run/apply`) | **C. Recommended:** Bob catalog JSON + JS line twin over shared vectors |
| --- | --- | --- | --- |
| Catalog parity with `%o` | Re-implements loader, validation, warnings, reserved/unlisted/Bob-owned rules: drift | exact | exact |
| Write latency | instant | 100–300 ms spawn + external file write | instant |
| Undo | `Ctrl+Z` | notice "Undo" button | `Ctrl+Z` |
| Unsaved-buffer safety | editor transaction | needs flush, then an external modify of an open note | editor transaction |
| Mobile | no (`~/.config/bob` is not on mobile) | no | yes (persisted snapshot) |
| Reuse by Mac `@route:id %o:` / CLI | none | yes | yes: the Rust `task_line_tags` owns the contract |
| Precedent | — | `bob task relate`, `bob projects cancel` (cross-note, many-line ops) | `api.themes` + the Type stage; `*-twin.js` + `tests/fixtures/*/vectors.json` |

**Recommendation: C.** A tag toggle is a single-line, local edit, which is exactly what
the card already writes in JS (Type, priority, schedule, cancel). Bob owns the
*vocabulary* and the *line contract*. The plugin owns the *gesture*. Option B pays
latency and undo ergonomics for nothing in v1, though C keeps the door open: the same
Rust module would back a later `bob task tag` or the Mac existing-task directive.

---

## 6. bob-cli pieces

1. **`bob tags`.** A top-level, read-only group under *Tasks and projects*. A bare `bob
   tags` defaults to the flag-only, read-only `list`, which `cli_rules` allows; `bob tags
   list -f json|text` gets short aliases for every long option.
   - **Text output** is a colored table: accelerator (underlined), hue-swatched `#tag`,
     group, description, origin, plus config warnings on stderr and a closing line
     `Write with %o:<tag> in capture or o on the Task Card.`
   - **JSON** (`schema_version: 1`):

     ```json
     {"ok": true, "schema_version": 1, "source": "config",
      "tags": [{"name": "agent", "tag": "#agent", "description": "…",
                "accelerator": "a", "origin": "builtin", "group": "agent",
                "hue": "violet", "listed": true, "reserved": true}, …],
      "deprecated": {"offclock": "off", "off-clock": "off", "untracked": "off"},
      "bob_owned": [{"name": "prj", "owner": "…"}, …],
      "warnings": []}
     ```

   - `accelerator` must come from the **same function** `capture-complete` uses, computed
     context-free (no disabled rows), so the card's letters equal capture's letters.
   - Unlisted reserved built-ins are emitted with `listed: false`, so R7 can draw them
     when present.
2. **`src/native/task_line_tags.rs`**: `read(line) → present catalog tags with spans`,
   `place(line, entry)`, and `remove(line, entry)`, built on the existing group readers.
   - The contract is documented in a new `docs/task-tags.md`. It is also the natural home
     for the catalog table now duplicated in `docs/capture.md`.
   - Vectors live at `tests/fixtures/task_line_tags/vectors.json`. They cover: plain
     lines, Tasks emoji fields, double-spaced fields, block IDs, `^prj`, `#gtd #pre`
     leads, Event Task rows, code spans and links containing `#hide`, `#Hide`, `#hidden`,
     `#hide/x`, deprecated clock spellings, `#on` + `#off` conflicts, repeats, and a
     **capture-parity** class (for new-task-shaped lines, `place` equals what `%o` writes).
   - Capture's own writer need not be refactored in v1. The parity vectors pin
     agreement instead.
3. **Teaching copy.** `existing_task_error` in `task_tag_policy.rs` currently says *"edit
   the task line to add #hide"*. Point it at the card instead: *"… — on the Task Card,
   `o` adds #hide"*. This is a small, additive text change. Mac rendering is verbatim, so
   coordinate it with the Mac repo per the usual capture-contract rule.
4. **The decision record** (written through `/sase_memory_write` by the implementing
   plan, not by this research). Draft below.

> **Task Card Tags Toggle The `%o` Catalog On Existing Tasks**
> (`task-card-tags-toggle-the-catalog`)
>
> **Applies to.** bob-plugins (bob-navigation-hotkeys Task Card, bob-ledger-tools
> `api.taskTags`), bob-cli (`bob tags`, `task_line_tags`), the vault.
>
> **Claim.** The Task Card's Tags stage (`o`, alias `#`) is the existing-task surface for
> the `%o` catalog:
>
> - It reads the catalog from `bob tags -f json`.
> - It toggles listed tags, plus any catalog tag already on the line. Agent and clock
>   groups swap like radio buttons.
> - It commits staged changes in one guarded write at the `task_line_tags` slot and never
>   touches non-catalog or Bob-owned tags.
> - It disables tags a Bob writer would revert (`#hide` on `^prj` and in dated projects)
>   and skips closed tasks.
> - It follows the card's commit rules: it closes the card, undoes as one edit, and
>   advances the walk only when the row leaves it.
>
> Capture stays new-task only.
>
> **Rejected:** per-tag card keys; live per-toggle writes; reading `capture.tags` in the
> plugin; a bob write op for v1; free-form tags; `⇧T`.
>
> **Reopens when:** capture tags existing tasks (`@route:id %o:`); a consumer needs a set
> other than `%o`'s; or tags need a slot other than after the title (`slot: lead`).

---

## 7. bob-plugins pieces

1. **bob-ledger-tools: `api.taskTags` v1.**
   - Members: `version`, `available()`, `fetch()` (stale-while-revalidate, a single
     flight), `snapshot()`, `onChange(cb)`.
   - Spawns `bob tags -f json` through the existing `apiStatsBobPath` resolver.
   - Refreshes on shared-config snapshot changes.
   - Persists the last good report.
   - Modeled line for line on `apiThemesFetch`.
   - Also exposes the existing `taskEffectiveClockResolution` (an additive member) if
     nav cannot reach it today. It is exported in `350-exports.js` but is not on an api
     namespace.
2. **bob-navigation-hotkeys**, where hand-edited fragments must stay ≤ 1000 lines:
   - `0xx-task-line-tags-twin.js`, the JS twin (`bob-task-line-tags-twin-v1` header,
     vectors copied byte for byte into `scripts/fixtures/task_line_tags/`, plus a parity
     script).
   - `31x-task-card-tags-stage.js`, a pure model: rows from catalog + targets, tri-state,
     staging, group swap, writer-owned disables, consequences, per-target edit plan.
   - `35x-picker-task-card-tags-stage.js`, the UI on Type's picker frame, with hue pills
     reused from `styles.css` (`.bob-task-card-theme-pill.is-*`) and new classes for the
     state glyph, annotation, and line-preview diff.
   - `314-task-card-key-model.js`: add `o` and `#` to `actionKey`, route them to the
     `tags` row, extend `TASK_CARD_ROW_ORDER` and `TASK_CARD_ROW_SHORTCUTS`, and add Ctrl+D
     on `tags`.
   - `310-task-card-previews.js` / `320-task-card-header.js`: the Tags row and the header
     Tags line.
   - The new `task-card-tags` command.
3. **Docs.**
   - `docs/task-card.md`: a gesture-table row, a "Tags" section, a "Scope and previews"
     line.
   - bob-cli `docs/capture.md`: the "New tasks only" paragraph links to the card.
   - Command catalog entry for `bob tags`.
   - Config comment for `capture.tags` (R10) in Bryan's chezmoi source.
   - Run `npm run docs:check` and `bob plugins sync`.

---

## 8. Tests that earn their keep

- **Vectors** (both languages): every placement and removal class in §6.2, including
  capture parity and an Event Task row.
- **Stage model:**
  - accelerator equality toggles;
  - overtype absorption (`hide` typed in full toggles once);
  - an ambiguous `o` filters without toggling;
  - a disabled row's accelerator flashes without reaching another tag;
  - group swaps;
  - the tri-state cycle on a batch;
  - R7 (an unlisted present `#on` row);
  - writer-owned disables (`^prj`, dated project);
  - closed-target skips;
  - the batch agent double-`↵`.
- **Commit integration:**
  - one editor transaction, one `Ctrl+Z`;
  - a stale preimage refuses;
  - a `]s` landing with `+ #hide` advances once;
  - `+ #agent` on a landing stays;
  - no freshness stamp;
  - mobile fallback renders the reserved five.
- **Copy:** consequence clauses per §4.5, and no `::` in tooltips.
- **bob-cli:** a `bob tags` JSON snapshot plus help-snapshot fixtures, and accelerator
  parity with `capture-complete`'s TAGS rows on the seed and a personal-tag catalog.

---

## 9. Alternatives considered and rejected

| Alternative | Why not |
| --- | --- |
| **Per-tag card keys** (`h` toggles `#hide` from the card root) | Collides with existing card letters (`b f l t x z`). Letters run out as personal tags grow. This is the same reason `%o` rejected per-tag `%` letters. |
| **Live toggles** (Linear-style, each press writes) | N writes, N undos, N notices, ambiguous walk advance, and it breaks "every card write closes the card". |
| **Accelerator commits without `↵`** | Makes multi-select impossible without a modifier and turns `o a` into a two-key agent launch. |
| **`⇧T`** | Shift means "reverse relation" on this card. |
| **`g`** | Free, but carries no Bob meaning. `o` reuses capture muscle memory. Acceptable fallback. |
| **A separate Tag card / command-palette "Toggle #x" commands** | A second task hub; no batches, consequences, or shared stage. |
| **Plugin reads `capture.tags` itself** | Duplicates Bob's loader and refusals (drift), and fails on mobile anyway. |
| **bob write op for v1** | Latency, notice-only undo, external writes to open notes. Keep it for the Mac/CLI follow-up. |
| **Free-form tags / creating tags in the card** | Reopens the closed-vocabulary decision. Typos become permanent. |
| **Auto-rewriting deprecated `#offclock` on open** | A read must not write. The card rewrites only when Bryan toggles the clock. |

---

## 10. Open questions for Bryan

1. **`o` or `g`?** I recommend `o` (+ `#`). If muscle memory wants `g`, everything else
   stands.
2. **Mixed-row cycle.** Is some → all → none → some-as-is right, or would you rather a
   mixed row only go to "all" or "none"?
3. **`+ #hide` on a Next/WIP task.** Allow it with the warning clause (proposed), or
   refuse it, since hidden Next tasks dodge their daily review?
4. **Agent dispatch is not configured** (`agents.writer` is unset in the live config).
   Should the `+ #agent` clause say so (`· dispatch not configured on this vault`), or
   stay silent, since the request is still recorded?

---

## 11. Follow-ups (not v1)

1. **`@route:id %o:<tag>` in capture** (Mac + CLI), the prior swarm's follow-up #1. It
   reuses `task_line_tags` and needs its own decision record (reopens
   `capture-percent-o-tags-tasks`).
2. **Converge Bob's ad-hoc tag splices** (`gcal::add_unacked_tag`,
   `projects::remove_all_task_tags`, `gmail::hold::remove_exact_token_all`) onto
   `task_line_tags`.
3. **`#hide` reader drift.** `docs/plan.md` treats `#hide/x` and `#Hide` as hidden
   (case-insensitive substring), while projects sync is whole-token. Worth a bead if the
   card's whole-token reader exposes the difference.
4. **An Obsidian mark for `#agent`** (prior follow-up #3) would make the card's agent
   rows feel native on the line too.

---

## 12. Recommended solution

**Ship a Tags stage on the Task Card, opened with `o` (alias `#`), that toggles the
`%o` catalog on existing tasks.**

- **Vocabulary from Bob.** A new read-only `bob tags -f json` (accelerators from the same
  function as `capture-complete`), cached and persisted by `api.taskTags` in
  bob-ledger-tools. Mobile falls back to the snapshot, then to the reserved five.
- **Interaction.** A checklist with Bob's accelerator badges and hue pills, nothing
  preselected. Typing a tag's accelerator toggles it, with overtype absorbed. Space or
  Tab toggles the highlight. Agent and clock rows swap like radio buttons. Batches use
  tri-state rows. `↵` applies all staged changes at once. With nothing staged, `↵` toggles
  the highlighted row and applies. `Ctrl+D` clears. Esc, `q`, and `Ctrl+[` follow the
  card's layering.
- **Truthful previews.** A diff-chip line, at most three Bob-vocabulary consequence
  clauses, and a post-write line preview showing inserted and removed tokens. Clock rows
  show the inherited clock as a ghost.
- **Reliability.**
  - Disable `#hide` where `bob projects sync` owns or strips it, and skip closed tasks.
  - Read present tags with the vault's own group readers.
  - Write one guarded editor transaction through a JS twin of a bob-cli
    `task_line_tags` contract with shared vectors (byte-identical to `%o` at birth,
    clustered with existing tags, never touching non-catalog tags or fields).
  - One `Ctrl+Z`.
  - Advance the walk only when the row leaves it (`+ #hide`), and never stamp freshness.
  - Arm a second `↵` before asking for two or more agents at once.
- **Governance.** Write the `task-card-tags-toggle-the-catalog` decision record, link
  it from the two decisions whose reopen clauses fire, keep `capture.tags` as the key
  with an updated comment, and point capture's existing-task refusal at the card.

The result is about one stage, one CLI read, and one contract, all following patterns
the card and Bob already use. Hiding becomes `o h ↵` and delegating becomes `o r ↵`, the
same letters as at capture time.

---

## Sources

**Vault and config.** `~/bob/bob.md` `^tag-task-card-opt` (line 37) and the closed
`^o-tag-directive` notes (line 718); the vault census of open `#task` lines (§1.4);
`~/.config/bob/config.yml` `capture.tags` (lines 279–294), with no `agents:` block.

**bob-cli.**
- Code: `src/native/task_tags.rs`, `src/native/task_tag_policy.rs`,
  `src/native/projects/{model,edits,sync}.rs`, `src/native/gcal/lifecycle.rs`.
- Docs: `docs/capture.md` §Tags, `docs/projects.md` §Sync Rules, `docs/freshness.md`
  (line 630), `docs/plan.md` (`#hide` predicate), `docs/agents.md` §Requests/§Writer pin,
  `docs/gcal.md` (ownership table, line 782), `docs/off-clock-link-chips.md` §Resolution.
- Live output: `bob capture-complete -f json --cursor 10 'Fix it %o:'`.

**bob-plugins.**
- `docs/task-card.md`.
- `plugins/bob-navigation-hotkeys/src/{314-task-card-key-model,310-task-card-previews,315-task-card-theme-stage,352-picker-task-card-theme-stage,469-ctrl-modifiers,014b-req-instants-twin}.js`.
- `plugins/bob-navigation-hotkeys/styles.css` (`.bob-task-card-theme-pill.is-*`).
- `plugins/bob-ledger-tools/src/{279-plugin-pomodoro-themes,279-plugin-task-theme-api,172-plugin-relation-labels,036-pomodoro-clock,138-prj-hide-marks,138-task-tag-marks}.js`.
- `docs/develop/plugin-apis.md` (twin contracts), `docs/agent-chips.md`.

**SASE memory (audited reads).** `decisions:` `capture-percent-o-tags-tasks`,
`task-tags-expand-unique-matches`, `capture-percent-o-writes-off`,
`answering-advances-the-walk`, `q-and-ctrl-bracket-mirror-esc`,
`off-clock-follows-tag-then-note-default`, `gmail-reply-wait-is-a-tagged-hold`,
`card-editors-cover-authored-type-fields`, `type-accelerators-claim-one-letter`; the
decisions roster; `glossary:task-type`, `glossary:off-clock-pomodoro`; `cli_rules`.

**Prior research.** `research:202612/percent_o_tag_family/percent_o_tag_family__final.md`
(follow-ups #1 and #4, config-key deferral);
`research:202612/hide_tag_reading_surfaces/hide_tag_reading_surfaces__final.md`
(context only).

**External UI patterns.**
- [Linear: Labels](https://linear.app/docs/labels): the `L` shortcut opens the label
  picker, and only one label per label group applies, which parallels the agent and clock
  groups.
- [Things: keyboard shortcuts](https://www.culturedcode.com/things/support/articles/2785159):
  per-tag shortcut letters toggle a tag, which parallels Bob's accelerators.
- [W3C WAI-ARIA APG: Checkbox pattern](https://w3.org/WAI/ARIA/apg/patterns/checkbox)
  and [its mixed-state example](https://w3.org/WAI/ARIA/apg/example-index/checkbox/checkbox-mixed.html):
  the tri-state `aria-checked="mixed"` used for batch rows.
- [TidBITS on Gmail's label menu](https://tidbits.com/2009/02/04/gmail-adds-move-to-and-label-menus-to-toolbar/):
  checkbox menus for applying several labels quickly.
- [Mozilla bug 364348](https://bugzilla.mozilla.org/show_bug.cgi?id=364348):
  three-state checkboxes for multi-selection tagging.
