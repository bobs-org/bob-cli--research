# Same-Capture Dependencies: Numbered Steps and `&^name`

*Research for `bob#^local-dep-capture-syntax` — "Add capture syntax for depending on
tasks that are captured in the same bulk capture!" (researcher `cld`, 2026-12-21,
bob-cli `12682e39`, grammar revision 52).*

## Bottom line

- **Build it, and build it as two front doors over one engine:**
  1. **Numbered steps mean "in this order."** Two or more adjacent `1.` / `2.` / `3.`
     lines become separate tasks, and each step depends on the step before it. Chains
     are by far the most common shape, and this covers them with no sigils at all.
  2. **`^name` names a task; `&^name` depends on it.** This handles every other shape
     (fan-in, fan-out, out-of-order) inside one draft, with no route and no invented
     note locator. `*^name`, `~^name`, and `~~^name` come along for free.

  Above both, the existing `&` / `*` / `~` pickers gain an **In this capture** group
  that writes the `^name` pair for you. Whichever door you use, the vault ends up with
  ordinary `⛓️ DEPENDS ON` / `🧱 BLOCKS` lines, byte-for-byte what any other
  dependency writes.
- **Most of the engine is already there.** Today a later item can depend on an earlier
  one if you invent a block ID and repeat its route (`Buy paint @home^paint`, then
  `Paint the fence @home &home:paint`). I ran this against a scratch vault and it
  works. The real gaps are about ergonomics and reliability:
  - you have to invent the ID and repeat the route;
  - forward references are refused;
  - the `&` picker can't see tasks in the draft;
  - a bare ` ^id` on a standalone item is written into the task text instead of becoming
    its ID;
  - new project-note bullets refuse `&` altogether;
  - the `*` spelling of the same edge stamps `[fresh::]` on a task that was just born,
    which is a bug.
- **The demand is real.** 188 of the vault's 378 dependency edges (50%) join tasks
  created on the same day, and 157 of those are in the same note. Chains dominate:
  115 of the 127 same-day dependents have exactly one same-day prerequisite, and 40
  tasks are both a prerequisite and a dependent (the middle of a chain).
- **Adjustments to the request (details in
  [Requirement adjustments](#requirement-adjustments)):**
  - references don't depend on order or route;
  - names resolve only inside the draft;
  - tasks born together never get freshness stamps, link consumption, or lane
    inheritance;
  - a sequence form is added (numbered steps);
  - standalone items accept a trailing ` ^name` (a `!` change);
  - new project-note bullets are added in a later phase;
  - positional references like `&2` and a relative `&^` are explicitly rejected.

```mermaid
---
title: "Proposed: how one capture draft becomes dependency edges"
accTitle: "Same-capture dependency resolution"
accDescr: "Numbered steps, named references, and picker rows all lower into one edge table. bob refuses the whole draft on an unresolved or duplicate name or a cycle; otherwise it plans every task and then writes ordinary Depends-On and BLOCKS lines."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  subgraph DRAFT["Draft text (what you type)"]
    STEPS["`**Numbered steps**<br/>1. 2. 3. run in order`"]
    NAMED["`**Named refs**<br/>^paint … &^paint`"]
    PICK["`**Picker row**<br/>In this capture`"]
  end
  TABLE["`**Edge table**<br/>built after every item parses`"]
  Q1{{"`**Names resolve, no cycle?**`"}}
  REFUSE["`**Refuse whole draft**<br/>nothing written`"]
  PLAN["`**Plan tasks in draft order**<br/>then add born-together edges`"]
  VAULT["`**Ordinary Depends-On / BLOCKS**<br/>same as any dependency`"]
  STEPS -->|"previous step"| TABLE
  NAMED -->|"by name"| TABLE
  PICK -->|"writes a named ref"| TABLE
  TABLE --> Q1
  Q1 -->|No| REFUSE
  Q1 -->|Yes| PLAN
  PLAN ==>|"one all-or-nothing write"| VAULT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class STEPS,NAMED,PICK,TABLE,PLAN,VAULT focus
  class Q1 decision
  class REFUSE risk
  style DRAFT fill:none,stroke:#3B78C2
```

*Figure 1. All three ways of writing a same-capture dependency become one edge table,
which is validated as a whole. Tasks are planned first and the edges are added after,
so the order of the draft and the direction of each reference (`&` or `*`) never
change what gets written.*

## The three drafts, side by side

Here is the same three-step chain written today and with the proposal. Every "today"
draft below was dry-run against a scratch vault on bob `0.10.0+116.g12682e3`.

**Today (109 characters, works, but the IDs are invented and the routes repeated):**

```text
Buy paint @mac_inbox^paint

Paint the fence @mac_inbox^fence &mac_inbox:paint

Clean brushes &mac_inbox:fence
```

**Proposed, numbered steps (48 characters):**

```text
1. Buy paint
2. Paint the fence
3. Clean brushes
```

**Proposed, named references (for anything that isn't a straight chain):**

```text
@sase_blog_drafts
- Draft "Why a TUI?" ^tui
- Draft "Bead Lifecycle" ^beads
- Wave 1 review &^tui &^beads
```

All three write the same kind of vault lines:

```markdown
- [ ] #task Buy paint [created_at:: …] [created::2026-12-21] [id:: mac_inbox__buy-paint] ^buy-paint
	- 🧱 **BLOCKS:** [[#^paint-fence]]
- [?] #task Paint the fence [created_at:: …] [created::2026-12-21] [id:: …] [dependsOn:: mac_inbox__buy-paint] ^paint-fence
	- ⛓️ **DEPENDS ON:** [[#^buy-paint]]
	- 🧱 **BLOCKS:** [[#^clean-brushes]]
```

Nothing in the vault records that the edge was born in a draft. That is deliberate,
because a dependency is a dependency (`decisions:task-deps-are-depends-on-links`).

## What works today (verified)

| Draft | Result today | Notes |
| --- | --- | --- |
| `Buy paint @home^paint` ⏎⏎ `Paint the fence @home &home:paint` | ✅ Edge written; dependent `[?]` with minted `^paint-fence` | A backward reference resolves against the batch's staged text (`staged_note_index`, `src/native/capture/dependencies.rs:1199`) |
| `@home` / `- Buy paint ^paint` / `- Paint the fence &home:paint` | ✅ Same | Documented in `docs/capture.md` (Lists: "A later bullet may name a task an earlier bullet creates") |
| `Paint the fence @home &home:paint` ⏎⏎ `Buy paint @home^paint` | ❌ `no task with block ID ^paint in home.md` | Forward references fail because items plan in order |
| `@home` / `- Paint the fence ^fence` / `- Buy paint *home:fence` | ⚠️ Edge written, **but** the newborn `Paint the fence` gets `[fresh:: 2026-12-21]` | `plan_existing_task_dependencies` stamps fresh (`dependencies.rs:3073`); the `&` spelling of the same edge does not. This breaks `decisions:fresh-confirms-at-birth` ("plain capture must stay unstamped so NEW keeps its safety net") |
| `Buy paint @home^paint` ⏎⏎ `Paint …` with the `&` picker open on `&pa` | ❌ `candidates: []` | `capture-complete` only knows vault tasks, so draft tasks are invisible |
| `Buy paint ^paint` (standalone item) | ⚠️ Writes `- [ ] #task Buy paint ^paint [created_at:: …] [created::…]` | The caret ends up mid-line as prose, so Obsidian sees no block ID. List and project bullets already treat ` ^id` as a name |
| `Fence project @home^fence@` + `- Paint the fence &home_fence:paint` | ❌ `'&note:block-id' cannot attach to a project-note capture` | Project-note bullets can't carry dependencies at all |
| `&^paint`, `*^fence`, `~^fence` | ❌ "selection is incomplete" | Free syntax: always refused today |
| Two adjacent `1.` / `2.` lines (also `1)`) | ❌ "capture line 2 must be a column-zero bullet…" | Free syntax: always refused today |
| A single `1. Buy paint` line | ✅ Task text `1. Buy paint` | **Not** free. It must keep meaning prose |
| `1.` typed in the editor | `capture-rewrite` leaves it literal | The `.` → `@` alias doesn't fire on a glued dot |

So the request is not "make the impossible possible." It is "make the possible pleasant,
complete, and safe." That changes what the design should optimize for: fewer
characters, no invented IDs, no order trap, discoverability, and one set of vault side
effects whichever way the edge is spelled.

## Evidence: how born-together dependencies look in the vault

I scanned every `#task` and `⛓️ **DEPENDS ON:**` line under `~/bob` (read-only),
skipping dot-directories, `_generated`, `_conflicts`, and `_templates`:

| Measure | Value |
| --- | --- |
| Dependency edges (resolved) | 378 |
| …joining tasks with the same `[created::]` day | **188 (50%)** |
| …same day **and** same note | 157 |
| Distinct same-day, same-note dependents | 127 |
| Dependents with exactly 1 same-day prerequisite | **115 (91%)** |
| Dependents with 2–5 same-day prerequisites (fan-in) | 12 |
| Chain middles (both a prerequisite and a dependent) | 40 |
| Prerequisites blocking more than one same-day dependent (fan-out) | 18 |
| Busiest notes | `sase_blog_drafts` (52), `done/bob_done` (37), `done/sase_blog_done` (14), `done/sase_done` (11) |

Caveats:

- `[created::]` has day resolution only. `[created_at::]` exists on just 240 of 6,716
  tasks, so "same day" over-counts "same capture."
- Many of these edges were written in Obsidian or by agents, not through capture.
- The figures show that the *shape* is real and common. They don't show how often
  capture would have been the authoring surface.

Even so, the shapes settle the priorities: **chains first, fan-in second, and nothing
exotic.** Examples from the vault:

- **Chain:** "Finish `#epic` prompt" → "Read critique of `#epic` prompt" → "Launch
  `#epic` agent", in `sase_dyn_agent_fam`.
- **Fan-in:** "Wave 1 review" waits on five "Draft or cut …" tasks, in
  `sase_blog_drafts`.

## Is this a good idea?

**Yes, with one strong caveat: the capture grammar is already very large.**
`docs/capture.md` is 13,460 lines, `GRAMMAR_REVISION` is 52, and there are about
20 sigil aliases. Every new form costs teaching, parser vectors, Mac spans, and docs.
So the bar is that the feature must add **no new sigil** and **no new concept**. My
design meets that bar:

- **Names reuse block IDs.** A ` ^name` is the existing block-ID token, and it becomes
  the ID that gets written.
- **References reuse `&`, `*`, and `~`.** `&^name` is Obsidian's own same-note block
  reference idea (`[[#^name]]`, with "note omitted" meaning "here") moved to capture,
  where "here" means *this capture*.
- **Sequences reuse Markdown.** An ordered list means order, and every reader of
  Markdown already knows that. Org-mode's `ORDERED` property blocks each child until all
  earlier siblings are done ([Org manual §5.2.7](https://www.gnu.org/software/emacs/manual/html_node/org/TODO-dependencies.html)).
  OmniFocus marks a project sequential with `@parallel(false)` in TaskPaper
  ([OmniFocus TaskPaper reference](https://support.omnigroup.com/omnifocus-TaskPaper-reference/)).
  Both are the same "sequential versus parallel group" idea that numbered versus
  bulleted lists express visually.

Why it pays off beyond typing speed:

- **Only the first step is actionable.** Later steps start Blocked, so the NEW review,
  Next lane, and walk only see the step you can actually do.
- **Sequences advance themselves.** Finishing step 1 through a managed Done gesture
  recovers step 2 and offers it as a successor (`decisions:unblocked-tasks-are-offered`).
  That is the "rolling next action" GTD loop with no new machinery.
- **Ordering is decided while the plan is in your head,** not hours later in Obsidian
  with `Space b` per edge.

What would make it a *bad* idea:

- **Positional references** (`&2`, "item above"). They retarget silently when you
  insert or reorder a line. Capture is an editing surface, so lines move constantly.
- **Dependencies that resolve differently depending on order or spelling.** That
  already happens today with `&` versus `*`, as shown above.
- **A third or fourth syntax for the same edge.** This design caps it at two
  (steps and names). The picker writes names; it adds no syntax.

## Requirement adjustments

Each adjustment is called out explicitly because it goes beyond, or narrows, the
literal request.

| # | Adjustment | Kind | Why |
| --- | --- | --- | --- |
| A1 | **Order-independent.** `&^name` and `*^name` may point forward or backward in the draft. | Added | Forward references fail today. Making order irrelevant removes the only "gotcha" a user can't see in the draft. |
| A2 | **Route-independent.** References name the task (`&^paint`), never the note (`&home:paint`). | Changed | A route copied into a reference breaks as soon as you re-route the task, and it doubles the characters. |
| A3 | **Draft-only scope.** `&^name` resolves only to a task *this capture creates*. It never falls back to the destination note or the vault. | Added | One meaning per token. When the name is missing from the draft but exists in the note, the error teaches `&home:paint`. |
| A4 | **Born-together edges have no side effects.** No `[fresh::]` stamp, no Task Link consumption, no lane inheritance, no `[unblocked::]`. The `&` and `*` spellings, in either order, produce byte-identical vault output. | Added (fixes a bug) | Today `*` stamps fresh on a newborn task and `&` doesn't, which breaks `decisions:fresh-confirms-at-birth`. |
| A5 | **Add a sequence form: numbered steps.** | Added | 91% of same-day dependents have exactly one same-day prerequisite. The common case deserves the most beautiful form. |
| A6 | **A trailing ` ^name` names a standalone item** (as it already does for list and project bullets). | Changed (`!`) | Today it writes broken, mid-line prose. Without it, naming an unrouted item would need `@mac_inbox^paint`, which also overrides `@@`. |
| A7 | **Extend to new project-note bullets** (`@area^slug@` plus bullets). | Added, later phase | The busiest same-day edges live in project notes, and a project's steps are the canonical sequence. Today `&` refuses there entirely. |
| A8 | **Picker group "In this capture."** | Added | Discoverability. Typing `&` should show the tasks you just typed, nearest one above first. |
| — | **Not doing:** `&2`-style positional refs, relative `&^` ("item above"), list-level `%seq` directives, nested sub-sequences, or dependencies on notes, records, or Pomodoro operators. | Rejected | See [Alternatives](#alternatives-considered). |

## Design

### 1. Naming a task in the draft

A task-creating line names its task in one of these ways. Each name **is** the block ID
that gets written.

| Form | Exists today? | Meaning |
| --- | --- | --- |
| `@route^name` | ✅ | Routed task with ID `^name` |
| `@route:name` | ✅ | Next plus a Pomodoro link, with ID `^name` |
| `- text ^name` / `- text :name` (list bullet) | ✅ | Named list task (`:` also links) |
| `- text ^name` (new project-note bullet) | ✅ | Named `## Tasks` row |
| `text ^name` (standalone item, trailing edge) | **New (A6)** | Same as a list bullet. Today the token is written as prose |

The rules reuse what exists. IDs are validated by the shared block-ID validator
(`A-Z a-z 0-9 -`). A name already present in the destination note refuses with today's
`block ID ^x already exists in note.md` error. Two items in one draft with the same name
refuse as `duplicate_capture_name`, naming both lines; this generalizes today's
list-only `duplicate_project_task_id`.

### 2. Referencing a named task

| Token | Edge stored | Line that changes |
| --- | --- | --- |
| `&^name` | this task → `^name` (this waits on it) | this task's Depends-On |
| `*^name` | `^name` → this task (it waits on this) | `^name`'s Depends-On |
| `~^name` / `~~^name` | relation (labels allowed: `~^name\|see`) | LINKS / LINKED FROM, as today |

- **Lexing:** a `^` immediately after the sigil, then block-ID characters up to
  whitespace. Placement follows the existing `&` / `*` / `~` leading and trailing
  modifier runs, escapes (`\&`), and protected ranges (wikilinks, code).
  All of these inputs are refused as incomplete today, so the change is additive for
  every input that currently succeeds.
- **`!^name` is refused.** You can't complete a task the same capture creates; the
  error message teaches what to do instead.
- **Owner rules don't change.** The reference attaches to the line's task, a new task,
  or an explicit `@route+id` owner. An existing owner may reference a newborn task
  (`@home+existing &^paint`), and that edge follows the existing-dependent rules for the
  *existing* end only.

### 3. Numbered steps

**What counts as a sequence.** A sequence is **two or more adjacent column-zero lines
that start with `N.` or `N)` followed by a space or tab**. That shape fails today in
every context. Where sequences apply:

- **Under an `@route` list header:** the steps are list items, and today's list-bullet
  rules apply (`list_bullet_marker` and the rest).
- **In a header-less block:** each step is its own item with its own markers and route,
  so `1. Buy paint @errands` / `2. Paint the fence @home` works across notes, and
  `@@route` still fills in unrouted steps.
- **On new project-note bullets** (phase 4): steps become `## Tasks` rows.

A single numbered line, and numbered lines separated by blank lines, keep today's prose
meaning (`1. Buy paint` is task text). That keeps the claim non-breaking.

**How steps chain.**

- Each step depends on the previous step in the same block.
- The numbers are cosmetic: `1. 1. 1.` and `3. 7. 9.` chain the same way, as in
  CommonMark.
- Bob may offer a `renumber_steps` rewrite as polish.
- A `-` bullet inside a mixed list is a parallel side task. It neither joins nor breaks
  the chain.
- A blank line ends the sequence. To start a second, independent chain, start a new
  block.

**Children.** Two-space nested `-` lines under a step are that step's children (notes,
drawers, requirements), exactly as under a bullet. Nested numbered lines are refused
(`nested_steps`) in v1.

**Combining with explicit references.** Steps can still use explicit references:
`2. Paint the fence &^primer` waits on both step 1 and `^primer`. Cycles are refused
across the combined edge set.

**Where steps are refused.**

- Note routes (`@route#section` lists, notebooks, records), Pomodoro operators, and
  `%t` template bodies refuse steps with a targeted code (`steps_need_tasks`) instead of
  guessing.
- A linked later step (` :id`, `@route:id`) is refused: "step 2 waits on step 1, so it
  can't be linked today; link step 1 instead." This follows the existing rule that a
  Blocked task keeps no live Task Links (`decisions:projects-block-from-prj-line`).
- A later link gesture in the same draft that targets a same-capture dependent is also
  refused, rather than dropping the brand-new edge through
  `decisions:capture-link-drops-blocking-deps`. Dropping an edge the same draft just
  created would make the draft contradict itself.

**Lanes don't change.** Step 1 is born like any capture: NEW, unstamped, unless `%f`
or `%f0`. Later steps are born `[?]` Blocked. `%s`, `%p`, `%f`, `%o`, and `#type` on any
step behave as they do on any task.

### 4. Engine: one edge table, one final pass

1. **Parse.** Parse every item, which already happens, and collect each item's
   `capture_name` and its draft-local references and steps.
2. **Build the edge table.** Turn steps into `(step k, step k−1)` pairs and references
   into `(dependent, prerequisite)` pairs. Reject unknown or duplicate names, self-edges,
   and cycles before anything is planned. The cycle check reuses `reject_new_cycles`,
   which already covers cross-item cycles.
3. **Plan items** in draft order with the draft-local edges removed. Every newborn task
   gets its ID: the authored name, or one minted by the existing capture ID minter.
4. **Final pass.** Apply each draft-local edge through the existing Depends-On writer
   (the `plan_existing_task_dependencies` family) with a new `born_together` option:
   - suppress `stamp_fresh`, link consumption, and the `*` lane inheritance;
   - still flip the dependent to `[?]`, stage the `🧱 BLOCKS` mirror, and absorb any
     plain-link tie.

   Because every edge goes through the final pass, both `&^x` and `*^x` and either draft
   order produce the same bytes.

Rejected engine alternative: "normalize each edge onto whichever endpoint is planned
later, swapping `&` and `*`." It would reuse today's backward path, but it inherits
exactly the `*` side effects that A4 must remove.

The cost is that a draft with draft-local edges re-stages each dependent's note once
more. That stays inside one batch, inside the existing all-or-nothing commit and
on-disk checks, and touches no new files.

### 5. Output (bob owns it; the Mac renders it)

**Human output (`bob capture`):**

```text
steps  home.md · 3 in order
[dry-run] ok would capture  1/3  home.md
  - [ ] #task Buy paint … ^buy-paint
[dry-run] ok would capture  2/3  home.md
  - [?] #task Paint the fence … ^paint-fence
  ⛓ after 1/3 "Buy paint"  (this capture)
[dry-run] ok would capture  3/3  home.md
  - [?] #task Clean brushes … ^clean-brushes
  ⛓ after 2/3 "Paint the fence"  (this capture)
```

Today the human output shows the BLOCKS mirror only on the item that triggers it.
After the final pass, item 1's preview should show its `🧱 BLOCKS` line too, so the
preview equals the written note.

**JSON changes.** All of these are additive:

- `dependencies[]` / `blocked_tasks[]` / `relations[]` entries gain `scope: "capture"`,
  `name`, and `item` (1-based).
- `dependency_updates[].prerequisites[]` gain `same_capture: true` and `item`.
- Each result gains `step: {position, count}`.
- The list object gains `ordered: true`.

**`capture-parse` spans:** `capture_name`, `capture_name_ref`, and `step_marker`.
`step_marker` carries `next: "3. "` so the client can continue the list without parsing
it.

**New refusal codes:**

- `duplicate_capture_name`
- `unknown_capture_name` ("no task in this capture is named `^paint`"; adds "home.md
  already has `^paint`; write `&home:paint`" when that is true)
- `capture_name_on_existing_task`
- `nested_steps`
- `steps_need_tasks`
- `linked_step`

### 6. Bob Mac Capture (thin client, `decisions:mac-capture-is-a-thin-client`)

- **Spans.** Paint `step_marker` (muted numeral), `capture_name`, and
  `capture_name_ref` from bob's spans. Swift never scans `^`.
- **Preview.** A steps capsule reads `3 steps in order → home.md`. Rows render
  `⛓ after · Buy paint · step 1` in place of the vault locator, since the target
  doesn't exist yet. The notification reads "3 tasks · in order".
- **Continuation.** Ctrl-J at the end of a step inserts bob's `step_marker.next`
  (`\n3. `) instead of `- `. Return still captures and Shift-Return stays a newline,
  so no existing key changes meaning.
- **Picker (phase 3).** The `&` / `*` / `~` card shows an **In this capture** group
  first, built by `capture-complete` from the draft alone:
  - **Order:** the item directly above first, then the rest in draft order. So `&` ↩
    reads as "after the previous one."
  - **Disabled rows** (with bob's reasons): self, would-cycle, existing-task items, and
    note items.
  - **Accepting a named row** inserts `&^name`.
  - **Accepting an unnamed row** inserts `&^name` *and* appends ` ^name` to that item's
    line, using bob's first free suggestion from the existing block-ID suggestion
    algorithm.
  - **One undo step.** Both edits arrive as one `splice` (a range covering both points),
    so one native Undo reverts the pair. This is the same mechanism as today's
    `block_id.splice`, which already puts an ID on another line.
- **Latency.** The group is computed from the draft text plus the destination notes'
  ID sets, which the list block-ID prompt already reads. Nothing scales with the vault,
  so the ≤100 ms first-open budget holds (`decisions:capture-keystrokes-have-latency-budgets`).
  The implementing change should still state its bench lane cost, as that decision
  requires.

## Alternatives considered

| Alternative | Verdict | Why |
| --- | --- | --- |
| Do nothing (today's `@route^id` + `&route:id`) | ✗ | Works backward only. It costs 109 characters versus 48 for a three-step chain, the picker is blind, and re-routing breaks references |
| Picker only, inserting today's `&route:id` | ✗ | No grammar change, but forward references still fail and references break when an item is re-routed. It hides the cost instead of removing it |
| Positional numbers `&2` (MS Project-style predecessor rows; Taskwarrior `depends:1,2` uses working-set IDs, see [task(1)](https://manpages.ubuntu.com/manpages/jammy/man1/task.1.html)) | ✗ | Inserting, deleting, or reordering a line silently retargets the reference. It also takes the bare-digit space the Blocked `numbered-capture-refs` / `ranked-task-links` work wants for today's lineup (`2#read`) |
| Relative `&^` = "item above" (org-edna's `previous-sibling`, see [org-edna manual](https://nongnu.org/org-edna-el)) | Defer | Terse and order-shaped, but it retargets silently on insert. Numbered steps cover chains more readably, and the picker's "nearest above first" gives `&` ↩. Revisit if steps prove too rigid |
| List-level directive (`@home %seq`; OmniFocus `@parallel(false)`; org `ORDERED`) | ✗ | The semantics are right, but they're invisible on each line. Numbering shows the order on every line and needs no new `%` letter |
| Arrow chains on one line (`Buy paint → Paint fence @home`) | ✗ | Breaks "one line is one item," collides with prose arrows, and has no room for per-step markers or children |
| YAML-style anchors (`&name` defines, `*name` references) | ✗ | `&` and `*` already mean *depends on* and *blocks* in capture |
| Draft-only labels distinct from block IDs | ✗ | Two names for one thing. "The ID you typed is the ID you get" is simpler and matches list bullets |
| Post-capture "Order these?" card | Complement, not core | Two writes and no unified preview. It belongs with `bob#^successor-deps` (adding dependencies from offer menus), which this design composes with |
| `&^name` falls back to the destination note when the draft lacks it (`[[#^x]]` semantics) | ✗ | Ambiguous: "draft or note?" Draft-only scope gives one meaning and a teaching error |

## Risks and open questions

1. **Should a restarted `1.` in the same block start a new chain?** I recommend **no**
   for v1, because the blank line is the boundary. Under CommonMark a renumbered list is
   still one list. Ask Bryan.
2. **`!` and the release train.** The trailing ` ^name` claim (A6) changes what a
   previously successful draft writes. Ship it as `feat(capture)!` with a
   `GRAMMAR_REVISION` bump through the daily train
   (`decisions:bob-cli-releases-ride-a-daily-train`). Everything else claims inputs that
   are refused today.
3. **Bob and the Mac ship separately.** An older Mac against a newer bob still captures
   correctly, because bob does all the work. It just shows today's generic preview rows
   and no Ctrl-J step continuation. An older bob refuses steps and `&^` exactly as
   today, so nothing is ever captured wrongly.
4. **The fresh-stamp bug exists today,** independent of this feature: the `*` spelling
   of a same-capture edge stamps a newborn dependent fresh. Fix it in phase 1 through
   `born_together`, or earlier as a one-line guard if phase 1 slips.
5. **Lexer vectors to freeze:**
   - `1.` and `2)` stay literal under every alias (verified for `1.` today);
   - `Research & Development` and `R&D` stay prose;
   - `x^2` stays glued prose;
   - `\&^name` is an escaped literal;
   - `- ^id` on a project-note bullet stays the move form, while `&^id` glued is a
     reference;
   - a single `1. Buy paint` stays task text.
6. **Project-note bullets (phase 4)** need the `^prj` rules. A `^prj` can't wait on its
   own residents (`docs/task-dependencies.md` §13.10 refuses same-note targets on a
   `^prj`), but residents depending on each other is ordinary, and that is all steps
   need. The parent line stays outside the edge table.

## Governing decisions

| Decision | How this design respects it |
| --- | --- |
| `task-deps-are-depends-on-links` | Edges are stored only on the managed Depends-On line, and BLOCKS stays the generated mirror |
| `capture-star-blocks-existing-tasks` | `*^name` is the draft-local dual of `*note:id`. Its consumption and inheritance stay for existing targets only |
| `capture-sigils-say-where-what-how` | No new sigil. `^` keeps meaning "block ID" |
| `capture-task-directives-are-line-owned` | Each step's `%` directives configure that step's line |
| `fresh-confirms-at-birth` | Born-together edges never stamp, which fixes the current `*` violation |
| `unblocked-tasks-are-offered` | Finishing a step offers the next one; nothing is auto-linked |
| `capture-link-drops-blocking-deps` | Doesn't apply to same-capture edges: a contradictory draft is refused, not resolved by dropping |
| `projects-block-from-prj-line` | A Blocked step can't hold a Task Link, so linked later steps are refused |
| `mac-capture-is-a-thin-client` | All grammar, spans, groups, splices, and previews come from bob |
| `capture-keystrokes-have-latency-budgets` | Picker rows are computed from the draft alone; the bench delta goes in the change |
| `bob-cli-releases-ride-a-daily-train` | One `!` (A6) and a `GRAMMAR_REVISION` bump; no version or changelog edits |

## Recommended solution

Ship **same-capture dependencies** as one epic in four phases. Write a decision record
first ("Same-capture dependencies are numbered steps or named refs") through
`/sase_memory_write`.

**Phase 1 — Engine and names (bob-cli, with Mac rendering only).**

- ` ^name` on standalone items (A6, `!`).
- `&^name`, `*^name`, `~^name`, and `~~^name` with draft-only resolution, in either
  order.
- The edge table and final pass with `born_together`, which fixes the fresh-stamp bug
  and makes `&` and `*` byte-identical.
- The refusal codes, human and JSON output, and `docs/capture.md` "Same-capture
  dependencies."
- Conformance vectors:
  - forward equals backward;
  - `&` equals `*`;
  - reordering named lines doesn't change the edges;
  - cycles across items are refused with the vault untouched;
  - dry-run equals commit.

**Phase 2 — Numbered steps.**

- Header lists and header-less blocks of two or more adjacent `N.` / `N)` lines.
- Each step depends on the previous step; `-` items stay parallel; a blank line ends
  the sequence.
- Linked later steps are refused.
- `step_marker` spans with `next`, Mac Ctrl-J continuation, and the
  `3 steps in order → note` capsule.

**Phase 3 — The "In this capture" picker group.**

- Rows ordered nearest-above first.
- One-splice naming of unnamed rows.
- Disabled-row reasons.
- Bench numbers against the picker budget.

**Phase 4 — New project-note bullets.** Names, references, and numbered steps on
`@area^slug@` bullets, so a new project can be born already sequenced.

If only one thing ships, ship phases 1 and 2 together. Together they turn the common
case from 109 characters of invented IDs into a numbered list you would have written
anyway, and they make the rare case exact.

## Sources

- bob-cli `docs/capture.md`:
  - "Adding prerequisites with '&'" and "Blocking existing tasks with '*'";
  - "Multi-item capture" and "Lists";
  - `bob capture-rewrite` (the multi-edit `edits[]` contract);
  - `bob capture-complete` (`block_id.splice`);
  - `bob capture-task-id`.
- bob-cli source:
  - `src/native/capture/dependencies.rs` (`staged_note_index`, `reject_new_cycles`, and
    the fresh stamp at line 3073);
  - `src/native/capture_language/dependencies.rs` (`scan_modifier_with_sigil`);
  - `src/native/capture/blocked_tasks.rs`.
- Bob Mac Capture `docs/relationship-pickers.md`, `docs/capture-lists.md`,
  `docs/capture-previews.md`, and `docs/keyboard.md`.
- SASE decisions cited above, and the glossary entries `bulk-capture`, `capture`,
  `capture-alias`, `task-dependency-link`, `task-relation`, and `successor-offer`.
- Prior research `research:202610/capture_star_blocks_modifier/capture_star_blocks_modifier.md`,
  which named the "two-item draft with a block ID you invent yourself" workaround.
- Scratch-vault experiments (`BOB_DIR` pointed at a throwaway vault holding a copy of
  the Tasks plugin settings) and a read-only scan of `~/bob` for dependency shapes.
- External prior art:
  - [Org manual §5.2.7 TODO dependencies](https://www.gnu.org/software/emacs/manual/html_node/org/TODO-dependencies.html)
  - [OmniFocus TaskPaper reference](https://support.omnigroup.com/omnifocus-TaskPaper-reference/)
  - [org-edna manual](https://nongnu.org/org-edna-el)
  - [Taskwarrior task(1)](https://manpages.ubuntu.com/manpages/jammy/man1/task.1.html)
