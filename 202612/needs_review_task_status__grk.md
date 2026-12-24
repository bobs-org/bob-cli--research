# Needs Review: a returned-agent lane, not a second Waiting status

**Date:** 2026-12-24
**Bead:** bob-cli-15t
**Question:** When a bound agent returns, should the Obsidian task leave In Progress for a new Needs Review status, with its own daily badge between TODAY and PENDING?

## Verdict

Build it. Keep it narrow.

Needs Review is a real checkbox, symbol `>`, Tasks name "Needs Review", chip label `REVIEW`. It is the lane a task enters when the agent bound to it has returned and Bryan has not accepted, redone, or dropped that run. It uses the existing In Progress freshness interval, its own cap (`plan.max_review`, 8 in chezmoi and as the code default), and the same grey-to-red work gradient the other lane chips already use. The chip sits after TODAY (and after the snooze chip, when that chip is present) and before PENDING.

It is not the waiting status researched on 2026-12-06, and it should not reopen that design. That report (`research:202612/wip_vs_waiting/wip_vs_waiting__final.md`) rightly refused a stored checkbox whose only meaning was "started, but not on today's plan." Needs Review means something the ledger cannot say: the bound agent note is in a returned state. The Tasks queries that paint PENDING cannot see that note, so the bit has to live on the checkbox or the PENDING section will keep listing finished agent work.

Answer to the parenthetical in the task: no, the checkbox is not always In Progress when the agent returns. Move it only from `[/]`.

## What is true today

A bind or a dispatch claim raises Ready `[ ]` and Next `[*]` to In Progress `[/]`. It never lowers a lane, and it never touches Blocked `[?]`. `bob agents update` then records the return on the agent note only. The task line stays `[/]` until Bryan runs `bob agents accept`, which completes the task.

That is why returned work inflates PENDING. The chip labeled PENDING is the `[/]` lane (`decisions:task-lanes-are-sticky` R12: the symbol and the Tasks type stay "In Progress"; only the dash and the chips say PENDING). The daily row in the attached screenshot is TODAY, then the marked gap, then PENDING, NEXT, READY, and CROWDED when CROWDED is hot. Chezmoi's caps match that row: `max_pending: 13`, `max_next: 21`, `max_ready: 34`, `max_links: 13`. There is no review cap yet. The 8 in the task is the new cap, not an existing one.

The return is already visible in two quieter places. The agent chip on the task line reads the note (`✓ review`, `✕ failed`, and the rest). The `a` walk counts open tasks whose linked agent is `needs_you`, `failed`, `review`, or `review_thin`. Neither one pulls the task out of the PENDING query. The dashboard PENDING block is `status.type is IN_PROGRESS`, and the native lane query is `status.symbol is /`. Both match every slash checkbox, returned or not.

Freshness agrees. `lane(t)` is pending only for `/`, next only for `*`, and ready for a TODO checkbox. Any other open symbol is not walked. `freshness.pending_interval` is 1 day in chezmoi. Decay, separately, steps a due WIP keep down toward Next after `pending_keeps: 2`. The December research found that this pending walk is Bryan's agent-completion sweep, not a decay ladder: most answers there close the task.

Writes from a server already queue task-line edits for anchor, bind, and refuse, planned against the note with earlier queued edits applied. `bob agents update` is not in that set. A return today writes the agent note directly and does not touch the task. `is_completable_status` accepts only space, `?`, `*`, and `/`. Its own comment names `[>]` as the example of a custom open status the completer refuses. Gmail's open-status allowlist is the same four characters. A new symbol that misses those lists is either uncompletable or invisible to mail sync.

The class name `bob-plan-review` is already taken by the NEW and ROTTEN chips. The new chip needs its own class.

## Is this a good idea?

Yes, for this trigger and not for a general waiting lane.

`decisions:task-status-is-derived` reopens when a status is needed that no ledger, dependency, or schedule input can express. Next and In Progress have since become sticky lanes; Blocked is still the derived one. An agent return is exactly the case the reopen names. The agent note can express it, and the task line cannot see the note, so storing the bit on the checkbox is the join.

`decisions:task-lanes-are-sticky` rejected a Submitted/Waiting status because "WIP status should fill this role." That rejection still holds for "parked off today's plan." It does not hold for "the agent handed this back." The December escalation list even named this shape: a machine-writable wait that changes a cap or a review cadence, not just a color. A cap of 8 and a chip between TODAY and PENDING are that change. Building a general `[w]` lane in the same epic would mix two products and undo the December recommendation.

A read-time badge alone, leaving the checkbox as `[/]`, fails the task. The plugin could count agent notes and paint a chip, but the Tasks block on the dashboard would still list those rows under PENDING. The raw checkbox, which is what shows up in every project note and on a phone, would still say in progress. The task asks for a status change, and it asks for that change to be queued. Both point at a stored symbol.

The cost is real and should stay inside one epic: one new symbol taught to the open-status allowlists, a queued edit on the existing return command, a freshness tier that reuses the pending interval, and one chip. It is not a reason to refuse the feature.

## Adjustments

These differ from the task text. Each one is deliberate.

| # | As written | Adjustment | Why |
| --- | --- | --- | --- |
| 1 | Switch the task whenever an agent working the bead returns, "always from in-progress" | Only the bound agent note moves the checkbox, and only from `[/]` to `[>]` | A research swarm binds once, through the planner. Other members never own the task line. Bind itself only raises Ready and Next; Blocked stays `[?]`, and a release during the run stays released. Forcing those into Needs Review would undo Bryan's edit. |
| 2 | A new status, unspecified symbol and Tasks type | Symbol `>`, name "Needs Review", type `ON_HOLD`, next symbol `x` | `[>]` is already the completer's named example of a refused custom open mark. Type `IN_PROGRESS` would fall into the dashboard PENDING query. Type `TODO` would fall into Ready. `ON_HOLD` is what Next and Blocked already use, and Bob selects those by symbol, not by that type. |
| 3 | Same freshness interval as WIP | Reuse `freshness.pending_interval`. Do not add a config key. Add a walk tier `review` immediately before PENDING. | A second interval would drift from WIP the first time one of them changes. Leaving the rows inside the PENDING tier would label them WIP in the morning walk and would offer the WIP-to-Next decay card. |
| 4 | *(unspecified)* decay | Needs Review does not enter the decay ladder. A keep restamps freshness and does not step the task down to Next. | Stepping to Next throws away "an agent finished." The answers on this row are accept, redo, and keep. |
| 5 | *(unspecified)* which returns qualify | `review`, `review_thin`, `failed`, `declined`, and `unknown` qualify. `needs_you` does not. A pending redo `change_request` does not. | `needs_you` is a question in the middle of a run. The `a` walk already puts it first. Declined and unknown are returns the `a` walk currently ignores; the lane should still show them, because Bryan has something to settle. |
| 6 | *(unspecified)* redo, drop, and the next bind | Redo and drop move `[>]` back to `[/]`. A later bind or claim does the same, alongside the existing Ready and Next raise. | Redo already means "Bryan has reviewed" (`change_request` takes the task off the `a` walk) even though the note state stays `review`. Drop today does not touch the task line; leaving `[>]` would keep a dead run on the badge. The next worker must not find the task still sitting in the review cap. |
| 7 | *(unspecified)* accept | `>` becomes a completable status, so accept completes it the way it completes `[/]`. | Without that one-character allowlist change, accept refuses the new status. The completer comment already warns about this. |
| 8 | Queued status changes | The task-line edit is queued by `bob agents update` through the same note queue as bind, anchor, and refuse. sase-bob does not grow a vault write. | Servers already queue task-line edits so the enrolled machine is the only writer. Update is the command sase-bob already calls on return. A second command would split the return in two. |
| 9 | Badge between TODAY and PENDING | Order is TODAY, the snooze chip when present, REVIEW, PENDING, NEXT, READY, then CROWDED only while CROWDED is hot. The same insertion goes on the dashboard Work row. | The snooze chip is already glued to TODAY. Putting REVIEW between snooze and PENDING keeps that pair and still fills the marked gap. The dashboard Work row is the same four chips; leaving REVIEW off it would make the daily note and the dash disagree. |
| 10 | A color gradient and a limit of 8 | Use the existing work-badge tones. No new palette. Code default and the chezmoi value are both 8. The chip is always shown, including `REVIEW 0/8` in grey. | Magenta already means "exactly full," and no other chip uses it. A new hue would break that. Hiding the zero, the way CROWDED does, would make the row jump. For a cap of 8 the bands are 0 grey, 1–3 blue, 4 green, 5–6 yellow, 7 orange, 8 magenta, and 9 or more red. |
| 11 | *(unspecified)* the `w` mark and the `a` walk | Do not add REVIEW to the `w` excess sum. Leave the `a` walk's membership alone. | `w` means "release some WIP, Next, or Ready." Review pressure has its own red chip. `a` still answers "which agent is waiting on me," with questions before failures before reviews. The overlap on `review` and `failed` is useful, not a second source to delete. |
| 12 | *(unspecified)* Blocked | Blocked still overrides `[>]`. Recovery does not restore it. There is no hidden previous-status field. | That is the standing rule. The agent chip and the `a` walk still show the return. Restoring `[>]` on every unblock would also undo a deliberate release. |

One vault consequence belongs in the epic even though this research does not edit the vault. The Tasks custom-status entry lives in the vault's Tasks plugin data, and the chip should open `dash#REVIEW Tasks` the way READY opens `dash#READY Tasks`. Both files are vault files. The epic owns those two edits. Bob's existing "Blocked status missing from the registry" check should grow the same check for `>`.

## Recommended design

### The checkbox

```text
- [>] #task Fix images from Google Keep! [[agents/2026/bob-cli-k3|🤖 bob-cli-k3]] ^gkeep-images
```

Tasks registry entry, once, in the vault:

```json
{
  "symbol": ">",
  "name": "Needs Review",
  "nextStatusSymbol": "x",
  "availableAsCommand": true,
  "type": "ON_HOLD"
}
```

The visible chip says `REVIEW`, not `NEEDS REVIEW`. The row is already small-caps and crowded. The full name belongs on the checkbox, where Obsidian shows the status name. CSS class is `bob-plan-returned`, never `bob-plan-review`.

`>` is not a capture sigil. The open-status allowlists that must gain it are the completer, Gmail's `OPEN_STATUSES`, the agent `Lane` enum, freshness, and the plan counter. Lists that must keep matching only `/` are the PENDING query, the `w` excess, and the decay rung. A shared helper for "this symbol is Needs Review" is enough. This epic does not need the full status-classifier rewrite the December report described; it does need a test that fails if a new raw `/` lane check forgets to say whether `>` belongs with it.

### When the checkbox moves

```mermaid
---
title: "When does the checkbox become Needs Review?"
accTitle: "Needs Review checkbox lifecycle"
accDescr: "Bind raises Ready or Next to In Progress. Only a slash checkbox moves to Needs Review when the bound agent returns. Redo, drop, and a new bind go back to In Progress. Accept completes. Release returns to Ready."
config:
  state:
    rankSpacing: 18
    nodeSpacing: 28
---
stateDiagram-v2
  state "Ready" as Ready
  state "Next" as Next
  state "In Progress" as Progress
  state "Needs Review" as Review
  state "Done" as Done
  Ready --> Progress: bind
  Next --> Progress: bind
  Progress --> Review: agent returns
  Review --> Progress: redo, drop, rebind
  Review --> Done: accept
  Review --> Ready: release
  Progress --> Ready: release
  Next --> Ready: release
```

*Caption: Only a slash checkbox becomes Needs Review, and only when the bound agent returns. Redo, drop, and the next bind put it back to In Progress. Accept completes it. Release, including the new lane, returns it to Ready.*

Rendered with Mermaid CLI 12.0.0: 461.906×582 px, fit 100%. Blocked is omitted on purpose. It still overrides every open lane, and recovery still does not remember this one.

The return transition lives in `bob agents update`, in the same locked plan as the agent-note write:

- The new state is `review`, `review_thin`, `failed`, `declined`, or `unknown`.
- The note is the one linked on the task, not a superseded generation (`next` is empty).
- There is no pending `change_request`.
- The task line, read through the note-queue projection, is still `[/]`.

Then queue a one-character edit to `>`. If this machine is the enrolled writer, the queue machinery writes it now, together with the agent note. Otherwise it queues it, and the report says `queued: true`, the same sentence bind already prints. Replaying the same return is a no-op on both files.

If the checkbox is anything else, the agent note still updates and the checkbox does not. The JSON report includes `lane_changed: false` and a short `lane_skip` (`blocked`, `released`, `closed`, `already_review`). The return must not fail because Bryan moved the task.

Redo and drop queue the reverse edit, `>` back to `/`, under the same rules, and only when the projected symbol is `>`. Bind's raise set becomes Ready, Next, and Needs Review. Accept's completable set gains `>`. A Gmail task still follows the existing accept exception: the note can become `accepted` while the task stays open, but if the return had set `>`, the symbol is in `OPEN_STATUSES` so the watcher does not treat it as closed.

`bob task reconcile` is the backstop, not a second writer with its own opinion. On each pass, only these two repairs:

- Linked agent is in a qualifying returned state, no `change_request`, checkbox is `[/]`, task is not blocked: set `>`.
- Checkbox is `>` and the linked agent is running, claimed, queued, dropped, or has a `change_request`: set `/`.

Ready, Next, Done, Cancelled, and Blocked are never rewritten by this repair. An Alt+N release of `[>]` to Ready therefore sticks. A hand-set `[>]` with no agent note also sticks and counts toward the cap. That is the same sticky-lane rule In Progress already has.

An epic that rebinds the same task between phases will show Needs Review in the gap after one phase returns and before the next claim. That is the honest reading of "when the agent returns," not a flicker to smooth over.

### Freshness

Add tier `review` to the walk immediately before PENDING:

`PRE → GMAIL → NEW → PROJECTS → REVIEW → PENDING → NEXT → RECURRING → TICKLER → ROTTEN → POST`

Interval is `pending_interval`, source name `pending`, so chezmoi's 1-day WIP cadence applies with no new key. `decide` is false on this tier. A keep writes the freshness stamp and a rotten-log line, and it does not open the decay card. The tier is a commitment, in the same sense PENDING is: it sits before the commitments-done boundary, and the upkeep budget does not hide it.

This bumps the freshness JSON schema from 17 to 18. That is a contract break and should be marked `!`. bob-cli and bob-ledger-tools move together. The walker footer labels the group `REVIEW`, not `WIP`. Old clients that reject an unknown tier are the reason to bump the schema rather than hide the rows inside PENDING.

### The chip

Daily `bob-plan` and the dashboard Work row both gain the chip. Count rule matches PENDING's section rule: the number on the chip excludes tasks that are also in TODAY; the tooltip reports the whole lane, the cap, how many sit in TODAY, and how many are over the whole-lane cap. Color is `workBadgeTone(section, cap)` and nothing else. Unavailable data is `REVIEW –`, never a synthetic zero. A real zero is `REVIEW 0/8`, grey, always painted.

Over-cap lint, under the chips, follows the PENDING sentence shape:

```text
REVIEW has 9/8 tasks; accept or redo them from the agent card
```

Click and Enter open `dash#REVIEW Tasks`. The dashboard section is a Tasks block with the PENDING filters and `status.symbol is >` instead of `status.type is IN_PROGRESS`. Mod-click opens it in a new tab. Hover preview matches the other lane chips.

`bob plan` prints the meter in the same line as PENDING and NEXT: `REVIEW 3/8` between the TODAY gloss and PENDING. `plan.max_review` sits next to `max_pending` in config, integer at least 1, default 8. Chezmoi sets it explicitly:

```yaml
max_review: 8 # [>] Needs Review lane soft cap, shown as REVIEW
```

Mac Capture does not paint the PENDING row. It decodes `plan_budget` with the usual Swift rule that unknown keys are ignored, so an additive `review` meter does not need a Mac chip. Do not add one in this epic. If a decoder test shows a strict parse, ignore the new key and stop there.

The `t` mark stays tied to the TODAY badge. The `w` mark stays WIP plus NEXT plus READY. REVIEW going red is its own signal.

### What workers have to cover

Repos: bob-cli (the transition, the queue operation, accept, bind, redo, drop, reconcile repair, freshness schema 18, `bob plan`), bob-plugins (the chip, the dashboard row, the walk tier, the decay exclusion), chezmoi (the one config line). sase-bob stays a caller of `bob agents update` and must not write the vault. The sase repo has no decision that governs this.

Vault, owned by the epic and not by this research: the Tasks custom status, and the `### REVIEW Tasks` section on `dash.md`.

Decisions the workers should read before editing: `decisions:task-lanes-are-sticky`, `decisions:task-status-is-derived`, `decisions:task-decay-is-one-ladder`, `decisions:today-is-read-from-the-ledger`, `decisions:servers-queue-note-writes`, `decisions:today-walk-follows-the-badge`, `decisions:w-count-reads-lane-excess`, `decisions:ready-is-freshness-gated`. A new decision should record the narrow lane and point at the December report so nobody "finishes" this by building stored Waiting. The sticky-lanes rejection of Submitted/Waiting stays in force for the off-today meaning.

Do not edit `Cargo.toml`'s version or `CHANGELOG.md`. Mark the freshness schema break with `!`.

Tests that define done:

- Return from `[/]` queues `>` and is idempotent. Return from `[?]`, `[*]`, `[ ]`, `[x]`, and `[-]` updates the note and skips the checkbox.
- `needs_you` does not change the checkbox. A `change_request` does not enter the lane.
- Redo, drop, and a new bind move `>` back to `/`. Accept completes `>`.
- A server queues the edit; the enrolled machine applies it; a replay after a crash converges.
- Reconcile repairs a missed `[/]` and does not undo a release to Ready.
- Gmail still treats `>` as open.
- Freshness walks the new tier on `pending_interval` and does not offer decay.
- The daily chip order is TODAY, snooze, REVIEW, PENDING, NEXT, READY. Tones at cap 8 match the bands above. `w` is unchanged.

### What not to build

- A stored waiting or parked lane for every off-today `[/]`. The December recommendation stands.
- A read-time badge that leaves the checkbox as `[/]`.
- A new freshness interval, a decay rung, or a `w` term.
- A Mac agenda chip.
- A sase-bob vault write, or a second CLI verb beside `bob agents update`.
- A rename of PENDING to WIP. The naming mess is real, and this epic should not take it on.

## Provenance

bob-cli at the workspace checkout: `src/native/agents/bind.rs` (raise only Ready and Next), `src/native/agents/requests.rs` (`Lane`), `src/native/agents/queued.rs` (anchor, bind, and refuse queue; a hand bind does not), `src/native/agents/accept.rs`, `src/native/task_complete/mod.rs` (`is_completable_status`, and the `[>]` comment), `src/native/gmail/sync/scan.rs` (`OPEN_STATUSES`), `src/native/config/plan.rs` (default `max_pending` 10), `docs/agents.md`, `docs/plan.md`, `docs/freshness.md`, `docs/dashboard.md`, `docs/walks.md`. bob-plugins: `plugins/bob-ledger-tools/src/290-plugin-today-and-location.js` (chip order), `src/075-work-badge-tone.js`, `styles.css` (`.bob-plan-review` already used). sase-bob: `src/bob_sase/run_end.py` and `docs/macro.md` (the bound run ends in `bob agents update`; the plugin never writes the vault). Chezmoi: `home/dot_config/bob/config.yml` plan and freshness blocks. sase decisions roster has nothing on Bob task lanes. Screenshot `image-1.png` on the bead: the red ring is the gap, not an existing chip.

Prior research used on purpose, from a different bead: `research:202612/wip_vs_waiting/wip_vs_waiting__final.md`. This report does not treat that design as the thing to build. It treats the escalation trigger in its §5.4 as the reason this narrower lane is the one that should be stored.
