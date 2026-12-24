# "Needs review" for returned agent work: a lane, not a checkbox

**Date:** 2026-12-24 · **Researcher:** cld · **Task:** `sase_bob.md#^needs-review-task-status` (bead `bob-cli-15t`)

## Bottom line

**Build it. The need is real and today's numbers show it.** But build it as a **REVIEW lane that Bob
reads from the agent note**, not as a new checkbox symbol that agents write on the task line.

- The daily row becomes `TODAY 6/13 · REVIEW 39/8 · PENDING 10/13 · NEXT 15/21 · READY 22/34`.
- A task enters REVIEW when its agent returns and leaves when you accept, drop, redo, or close it.
  Nothing writes the task line, so there is nothing to queue and nothing to conflict.
- The task keeps `[/]`, so it keeps the WIP freshness interval with no new setting.
- The one real loss: plain Markdown still shows `[/]`. In Obsidian the row can be restyled to look
  like its own status.

If you want the symbol in the raw file, or want to mark tasks "needs review" by hand with no agent,
use the fallback in [Option C](#options), not a write from the agent's server.

## Is this a good idea?

Yes. Measured on 2026-12-24, about 10:20:

| Fact | Value |
| --- | --- |
| Visible `[/]` tasks outside Today (the PENDING badge) | **49**, against a cap of 13 |
| …of those, the agent has returned or failed and waits on you | **39** |
| …of those, still moving (6 queued or running) or yours (4 with no agent) | **10** |
| All `[/]` tasks, Today included | 54: 41 waiting on you, 13 not |

PENDING mixes two opposite things: work that moves without you, and work that is stuck on you. It is
red today only because of the second kind. Take the returned work out and PENDING is a calm 10/13.

The existing `a` mark (`a39` in your screenshot) already counts this pile, but it has no limit, sits
outside the daily row, and leaves PENDING wrong. That gap is what this feature should fill.

**You have tried this before.** `submitted` (cancelled 2026-09-30), `assigned` (deferred to March
2027), `waiting` (cancelled 2026-12-06), and `snoozed` (cancelled 2026-12-16) were all proposed as
statuses. `decisions:task-lanes-are-sticky` records the first as a rejected alternative ("WIP fills the
role"). The need keeps coming back. The checkbox keeps being the wrong tool for it.

The `waiting` study (`research:202612/wip_vs_waiting/wip_vs_waiting__final.md`) set triggers for
revisiting a stored status. Two arguably fire now: a separate cap, and a wait state that automation
can write. But the second has since been met another way. Agent notes now hold that state, in a file
only the owning server and your own answers write.

## What the request assumes, checked

**"Always from in-progress, right?" Yes, with one exception.** A claim raises Ready and Next to `[/]`
(`docs/agents.md`, Bind step 4). It leaves Blocked `[?]` alone, so an agent can return on a Blocked
task. Today all 41 waiting tasks are `[/]`.

**"Properly queued": the queue exists but is not on.**

- The Mac enrolled on 2026-12-23 and can make every current change type.
- `notes.servers` is still commented out in the chezmoi config, so servers write notes directly.
- The queue has delivered nothing yet. It also has no "status changed" operation. The generic
  `edit_task` holds the change for a manual answer if you edited the same words.

**The risk is not theoretical.** This morning's one conflict was exactly this kind of write. Athena
claimed `^q-area-to-root` and set it to `[/]`. The Mac had the same line at `[*]` with a new
`[fresh::]` stamp. The two commits landed 22 seconds apart, and your edit was set aside. A write on every return
would hit the rows your review stamps every day.

**The limit of 8 is strict but sensible.** 28 and 30 agents returned on Dec 22 and 23. At that rate,
staying under 8 means each return waits about 6–7 hours on average, or two to three review passes a
day. You already clear work fast: all 60 closed agent tasks I could date closed the same day or the
next. Expect red on day one (39/8) and on most mornings. These rates come from ten days of data.

SASE's own default for holding new launches on unreviewed returns is also 8
(`bead.approved_launch.unreviewed_hold`). You turned that off on purpose. The badge should stay the
soft version: it reports and never blocks a launch.

## Options

| | A. Server writes a new symbol on return | **B. Lane read from the agent note** | C. Mac writes a symbol during reconcile |
| --- | --- | --- | --- |
| Writes to the task line | One per return (~30/day) | **None** | One per change, from one machine |
| Needs the note queue | Yes, plus a new operation | **No** | No |
| Can disagree with the agent's state | Yes | **No** | Up to 15 minutes, then self-heals |
| After accept, drop, redo | Each needs another write | **Correct at once** | Next reconcile |
| Shows in raw Markdown | Yes | No | Yes |
| Can be set by hand | Yes | No | No, reconcile would undo it |
| Code that must learn a new symbol | All of it (below) | **None** | All of it (below) |

**The cost of a new symbol.** A pattern scan of non-test source found places that test the lane
symbols by hand: about 72 in 46 Rust files, 128 in 80 plugin files, and up to 30 in 23 Swift files.
Most are closed lists such as `' ' | '*' | '/' | '?'`. A symbol outside the list is not an error. The
task silently disappears. On any machine or plugin not yet updated, a task marked "needs review" would
drop out of:

- the `]a` agent walk itself (`AGENT_WALK_OPEN_STATUSES`; `src/native/walks/agents.rs`)
- the review walk (`lane_for_row`, `src/native/freshness/state.rs`)
- the lost-task guard in vault-sync, for tasks nothing links to (`src/native/vault_task_loss.rs`)
- Gmail reply tracking (`OPEN_STATUSES`, `src/native/gmail/sync/scan.rs`)

It would also change the task's `intent_digest`, which covers the checkbox and tells dispatch whether
the request changed.

**Why B wins.** The fact "this agent returned" is already stored once, by the machine that owns it. A
checkbox would be a second copy to keep in step. Bob already made this choice for Today
(`decisions:today-is-read-from-the-ledger`) and for NEW and ROTTEN
(`decisions:ready-is-freshness-gated`). B also reuses a tested rule: the `a` walk's predicate exists in
both Rust and JavaScript and is pinned by vectors A1–A16.

## Recommended design

### The rule

> A task is in **REVIEW** when it is `[/]`, visible in its lane, and its own line links an agent that
> waits on you, by the exact rule of the `a` walk. Every other visible `[/]` task is **PENDING**.

- "Waits on you" means `review`, `review_thin`, `failed`, or `needs_you`. Superseded runs and runs
  already sent back with redo do not count.
- REVIEW + PENDING always equals the old PENDING. This is the main test. Today: 39 + 10 = 49.
- Like its neighbours, the badge leaves out tasks planned for today. TODAY already counts those.
- Blocked, Next, and Ready tasks never enter REVIEW. `]a` still finds them.

### The badge

```text
[TODAY 6/13] [REVIEW 39/8] [PENDING 10/13] [NEXT 15/21] [READY 22/34] [CROWDED 3↗]
```

- **Colors:** the shared seven-step ladder (`workBadgeTone`), unchanged. Grey at 0, blue through
  orange as it fills, magenta at 8, red above.
- **Setting:** `plan.max_review`, built-in default 10, set to **8** in chezmoi.
- **Tooltip:** `39 waiting on you: 38 to review · 1 failed · oldest 1d. 2 more in TODAY. ]a walks all 41.`
- **Warning line when over:** `REVIEW has 39/8 tasks; walk them with ]a`. Not "release with Alt+N":
  releasing hides finished work.
- **Not ready:** while agent notes are still being indexed, REVIEW and PENDING both show `–`. A flash
  of `PENDING 49/13` at startup would be worse than a blank.
- **Row width:** in your screenshot the five badges already fill the line to within a few pixels. A
  sixth will wrap. Check this with a screenshot at that width before landing. My pick is to let
  CROWDED start the second line, since it counts notes, not tasks.

### Each badge gets one walk

| Badge | Walk | Mark lights when |
| --- | --- | --- |
| TODAY | `t` | over the cap |
| **REVIEW** | **`a`** | anything waits on you (unchanged) |
| PENDING, NEXT, READY | `w` | any lane is over its cap |

`w` must count the new, smaller PENDING. Keep REVIEW out of `w`, or two marks would light for the same
tasks. `w` then goes quiet today, which is correct.

### The row

Give a REVIEW row its own look: a blue accent and tint with a small eye in the checkbox, in place of
WIP's yellow `/`. Blue is the one free hue among the task colors (WIP yellow, Next green, Blocked red).
The plugin adds a line class and overrides the three CSS variables the status snippet already uses.
The agent chip beside it keeps saying which kind: `✓ review · 2`, `✕ failed`, `? Needs you`.

### What stays the same

- **Freshness:** these rows are still `[/]`, so `pending_interval: 1` applies.
- **The `]s` review walk:** they stay in its PENDING group. A separate group is optional later work.
  The similar GMAIL group took about 2,900 lines in bob-cli alone.
- **Decay:** unchanged. It rarely matters, because returned work seldom lives three days.
- **Agent commands, sase-bob, and SASE:** no change. Mac Capture: no change expected, since it shows
  the `a` and `w` facts Bob reports.

## Changes to your requirements

| You asked for | I recommend | Why |
| --- | --- | --- |
| A new Obsidian task status | A lane read from the agent note, with its own row style | Same view, no second copy to keep in step, no silent drop-outs |
| Switch the task when the agent returns | Nothing is switched; membership follows the agent's state | Also right after redo, drop, and accept |
| Queue the changes | No change to queue | The safest write is none. Turn the queue on anyway, for claims |
| Same freshness interval as WIP | **Kept**, no new key | The row is still `[/]` |
| Own badge, gradient, limit of 8 | **Kept**; the limit warns and never blocks | You already turned off SASE's blocking version |
| Between TODAY and PENDING | **Kept** | |
| *(not stated)* | PENDING stops counting returned work | Otherwise the same 39 tasks are red twice |
| *(not stated)* | Failed runs and pending questions count too | They also wait on you, and the badge then matches `]a` |

## Building it

1. **bob-cli:** add `plan.max_review`; share the `a` predicate; split the lane in `bob plan` (text and
   JSON) and in `w` of `bob walks`; update `docs/plan.md` and `docs/walks.md`. The JSON `pending` count
   changes meaning, so mark the commit `!`.
2. **bob-plugins (ledger-tools):** the same split for the badges and the `]w` queue; the REVIEW badge;
   an `isInReview(task)` API; the row style. Navigation notices read the same budget.
3. **chezmoi:** `max_review: 8`. An older Bob ignores the key, so the order does not matter.
4. **`dash.md`, by you:** agents may not edit the vault, and without this the dash lists 49 PENDING
   tasks under a badge that says 10. Add one line to the PENDING block, and a REVIEW block above it:

   ```text
   filter by function globalThis.app?.plugins?.plugins?.["bob-ledger-tools"]?.api?.isInReview?.(task) !== true
   ```

   The REVIEW block is a copy of the PENDING block with `=== true`.
5. **Decision record:** REVIEW is a read-time lane. It partly supersedes
   `decisions:task-lanes-are-sticky` (PENDING is no longer every `[/]` task) and cites
   `decisions:agent-walk-counts-waiting-tasks` and `decisions:w-count-reads-lane-excess`.

**Tests that matter:** the partition (REVIEW + PENDING = old PENDING); A1–A16 replayed for REVIEW in
both engines; redo moves a task back to PENDING with no file change; an unindexed note gives `–`; the
task note is byte-identical before and after a return.

**Do separately, soon:** finish [turning on the note queue](https://github.com/bobs-org/bob-cli/blob/master/docs/vault-git-sync.md#turning-it-on).
From apollo, only the config step looks left. I did not check athena. It would have avoided this
morning's race between two machines writing the same line.

**Worth a follow-up:** 22 closed tasks link agents still marked `review`, because closing a task does
not settle its agent. Counts of agent *notes* are therefore too high. REVIEW counts tasks, so it is
not affected.

## What would change my mind

- You want "needs review" on tasks **no agent touched**. B cannot do that.
- You often read these tasks **where the plugins do not run**, and `[/]` there misleads you.

For the second, choose C: the Mac's reconcile writes the symbol from the agent's state, as it already
does for Blocked. First replace the hand-written symbol lists with one shared status test in each
repo. For the first, a plain tag is cheaper than a status. I would not choose A in either case.

## Recommended solution

**Ship Option B as one small change across bob-cli and bob-plugins:** the REVIEW lane and badge with a
limit of 8, PENDING narrowed to work that is still moving, and the blue row style. Paste the `dash.md`
filter on the same day. Leave the separate `]s` group for later, and turn the note queue on as its own
step. After two weeks, if REVIEW has been red nearly every day, change the limit or the review habit:
a badge that is always red stops telling you anything.

## Evidence and limits

- **Source read at:** bob-cli `b36229fa8`, bob-plugins `da8191de`, sase-bob `f4851c6`, sase
  `25ab53dd15`, bob-mac-capture `f2189e95`, chezmoi `793ce5b0`.
- **Live data:** `bob walks`, `bob plan`, `bob agents list`, and `bob vault-sync status` on apollo, plus
  a read-only scan of the vault's task lines. The Mac may have been a sync cycle ahead.
- **The conflict:** journal entry of 2026-12-24 07:41, comparing athena's commit `48ddb09ec` (07:40:57)
  with the Mac's `986ecf8ab` (07:41:19).
- **Symbol counts** come from a text pattern, so treat them as size, not as an exact list.
- **Not tested:** no plugin code was run. The row wrap is judged from your screenshot, and the row
  style is a proposal without a mockup.
