# Machine capacity in Obsidian and the Mac menu bar

- **Date:** 2026-12-28
- **Researcher:** `cld` (one of four independent reports)
- **Task:** bead `bob-cli-19n`, which replaces the canceled `dev-36`
- **Repos read:** sase, sase-core, sase-bob, bob-cli, bob-plugins, bob-mac-capture

## Answer

Build it, with one shift in emphasis: **show how much room each machine has, not how
busy it is.** The question behind this feature is "where do I send the next agent?"

1. **SASE** adds one small read, `GET /api/v1/capacity`, to the gateway that already runs
   on all three machines.
2. **bob** adds `bob agents capacity`. It asks the three gateways at once, keeps one
   shared cache, and is the only thing the two apps talk to.
3. **Bob Mac Capture** widens its existing menu bar icon with three digits, each over a
   thin gauge in the machine's color.
4. **Obsidian** shows the same three numbers, with names, at the far right of the footer.
5. **The machine pickers** show the same numbers, because that is where the choice is made.

The Mac cost is about 0.03 s of CPU per refresh. The one thing to avoid is starting
Python on the Mac for every refresh.

## What I measured

Live values on 2026-12-28, about 20:00 UTC:

| Machine | In use / limit | Free | Default agents that fit | Queued |
| --- | --- | --- | --- | --- |
| athena | 7.25 / 8 | 0.75 | 0 | 2 |
| apollo | 4 / 5 | 1 | 1 | 0 |
| mac | 0 / 2 | 2 | 2 | 0 |

Cost of getting them:

| Operation | Mac (8 GB M1) | athena | apollo |
| --- | --- | --- | --- |
| `sase agent load -j`, wall time | 0.37–0.42 s | 0.84–0.88 s | 2.2–4.7 s |
| Same, user CPU | 0.33 s | 0.75 s | 1.2–1.5 s |
| Repeat report inside a warm process | 1 ms | not measured | about 50 ms |
| Fetch all three gateways' `/health`, in parallel | 74 ms wall, 0.03 s CPU | – | – |

**Is the Mac's speed a real concern?** Partly.

- Small HTTP reads are close to free. One refresh a minute is about 0.05% of one core.
- Starting `sase` is the expensive part. If both apps ran it every 10 seconds, that alone
  would be about 4 CPU-seconds a minute, or 6–7% of one core, before asking the other two
  machines.
- So the design needs one shared fetch and no Python in the clients. It does not need a
  daemon, a push channel, or a Rust port.

## What already exists

- **SASE already has the right number.** `sase agent load -j` uses the same Rust snapshot
  that decides whether an agent may start. It covers weights, holds, limit overrides,
  queue, and invalid states. It also writes the verdict in words, such as "0.75 unit free
  — a default-weight agent would queue". (`src/sase/core/runner_slots/_machine_capacity.py`,
  `_capacity_view_text.py`)
- **All three gateways are up** and answered from the tailnet in 70–150 ms.
- **Bob already lists the machines.** `agents.machines` has each name, label, color, and
  `gateway_url`. Both apps already draw machines in those colors.
- **The Mac app already has the pattern** for a badge on the icon and for tagged rows at
  the top of its menu (`StatusItemController.applyConflict`).

### Three traps

1. **The fleet summary's `occupied_runner_slots` is not capacity.** It counts live agent
   turns, ignores weights, and has no limit (`fleet_reads/resolution.rs`). By that rule
   apollo's 7 agents would read as 7, when they use 4 of 5 units. I read this in the code
   and did not call the endpoint.
2. **SASE's own machine enrollment does not cover this.** Only athena has an enrolled
   machine (apollo). The Mac and apollo have none, so the list must come from bob's config.
3. **SASE's name for the Mac is not `mac`.** Its report uses a hostname-based label. Bob
   should name each answer by the row whose URL it asked.

## Critique of the plan

**It is a good idea.** The three machines have very different limits (8, 5, and 2), and
nothing shows them together. Two weaknesses are worth fixing.

**A passive indicator is far from the decision.** You pick a machine in the `%sase:` menu
or on the Task Card. A number in the corner makes you look away, remember, and come back.
`dev-36` stated this goal directly: make it easier to decide which machine to dispatch to.
The new task dropped that line, but I think it is still the real goal.

**Free units do not prove that a machine is healthy.** While I worked, apollo had 1 free
unit but was refusing to clone repositories, because its disk was under SASE's 20 GiB
floor. An agent sent there would have started and then struggled, as this one did.

### Would I take a different approach?

The real alternative is to stop choosing: `%sase:auto` would pick the machine with the
most room. I would not start there. The machines are not interchangeable, since only the
Mac runs macOS work, and `decisions:machine-owns-agent-request` needs one named owner.

It is a good follow-up. Bob could turn `auto` into a concrete `sase @apollo` when the
capture is submitted, which keeps that rule intact. It would reuse everything built here.

## Changes to the requirements

| # | You asked for | I recommend | Why |
| --- | --- | --- | --- |
| 1 | Current capacity | Lead with **room**: how many default agents fit now | Bigger means "send it here". `7.25/8` needs arithmetic, and the answer there is 0 |
| 2 | An indicator near the app's icon | **Widen the existing icon** | Apple's `NSStatusItem` docs offer no way to keep two items adjacent |
| 3 | Obsidian and the menu bar | Also the **machine pickers** | That is where you decide |
| 4 | Capacity only | Add a **warnings** list, starting with low disk | Free units were misleading today |
| 5 | Full information, concisely | Three layers: glance, hover, click | The icon cannot hold queue and limits legibly |
| 6 | All configured machines | Bob's `agents.machines`, in config order | It is the list you dispatch to |

Out of scope for the first version: phones, agent names in the payload, history, and
alerts when a slot opens.

## Design

### Menu bar

I rendered four candidates at real menu bar size, in light and dark:

| Candidate | Result |
| --- | --- |
| Digits only | Readable, but nothing tells the machines apart |
| Vertical bars | athena and apollo look alike, though only apollo has room |
| Stacked blocks, one per unit | Turns to mush at 8 units |
| **Digit over a thin gauge** | **Clear at real size. Recommended** |

```text
 b   0   1   2
     ▬   ▬   ▬
     │   │   └ mac, green, empty gauge
     │   └ apollo, orange, 4/5 filled
     └ athena, blue, nearly full; the 0 is dimmed
```

- The digit is the number of default agents that fit. It uses the normal menu bar ink, and
  a `0` is dimmed so your eye goes to machines with room.
- The gauge is the share in use, in the machine's existing Bob color.
- Position follows config order and never changes.
- The whole item is about 60 pt wide. macOS can hide menu bar items when space is short,
  so offer one setting to turn the numbers off.
- Leave the queue out of the icon. A small dot beside the digit read as `0°`.

Rows at the top of the menu:

```text
● athena   0 free    7.25 of 8 in use · 2 queued
● apollo   1 free    4 of 5 in use · ⚠ low disk
● mac      2 free    0 of 2 in use
Updated 20 seconds ago
```

### Obsidian footer

```text
athena 0 · apollo 1⚠ · mac 2
```

- Names use the machine colors, digits are bold, and zeros are dim.
- A CSS `order` keeps it at the far right. The plugins already order footer items this way.
- When the window is narrow, names shrink to colored dots.
- Hover shows the same rows as the Mac menu. Click opens them and refreshes.

### Machine pickers

Each row gains a short suffix, such as `● apollo   1 free`. The app adds it from the
numbers it already holds. Typing never waits for the network, so
`decisions:capture-keystrokes-have-latency-budgets` still holds.

### States

A number you cannot trust must never look like room.

| State | Icon and footer | Detail |
| --- | --- | --- |
| Has room | Digit | "1 free" |
| Full, or under one unit free | Dimmed `0` | SASE's verdict |
| Over the limit | Dimmed `0`, full gauge | "Over by 1.5" |
| SASE's count is invalid | `!` | "New agents are blocked", never "free" |
| No answer, or older than 5 minutes | `–`, no gauge | "Last seen 4 of 5, 12 minutes ago" |
| Gateway too old for the endpoint | `–` | "Update SASE on athena" |

## Architecture

```text
 athena ─┐  each gateway: GET /api/v1/capacity
 apollo ─┼──► bob agents capacity ──► one cache on the Mac ──┬─► menu bar and picker
 mac ────┘    one parallel curl                              └─► Obsidian footer and card
```

SASE owns what capacity means. Bob owns which machines exist and how they are described.
The apps only draw. This extends `decisions:mac-capture-is-a-thin-client`.

### SASE: one endpoint

```json
{
  "schema_version": 1,
  "state": "tight",
  "used": 7.25, "limit": 8, "free": 0.75, "room": 0,
  "agents": 9, "queued": 2,
  "summary": "0.75 unit free — a default-weight agent would queue",
  "warnings": [],
  "computed_at": "2026-12-28T20:00:00Z",
  "refreshing": false
}
```

- **Source:** a new gateway bridge operation that calls the existing capacity report.
  Do not compute capacity a second way.
- **Refresh only on demand.** Keep the last answer in the gateway. Rebuild when the
  `runner_slots.token` file changes or the answer is a minute old. Run one rebuild at a
  time, and return the old answer with `refreshing: true` if it takes over 2 seconds.
- **Skip idle work.** If nothing is running or queued and neither the token nor the limit
  has changed, reuse the answer. An idle Mac then does almost nothing.
- **Do not log each read.** Authenticated gateway calls append an audit line today, and a
  poll every minute would fill that file.
- **No agent names, prompts, or projects** in the response.

### Access

Today every gateway route except health and pairing needs a device token. Obsidian keeps
its tokens in private storage that bob cannot read.

| Option | Verdict |
| --- | --- |
| **Trust the tailnet login that Tailscale Serve adds, for this one route** | **Recommended.** No pairing and no stored secret |
| Give bob its own device token | Good second choice. Adds pairing on each machine |
| Add the numbers to the open health route | Simplest, but every device on the tailnet could read them |
| SSH and run `sase` | Slow, and starts Python on every machine |
| Sync the numbers through the vault | Adds a commit for every change |

Tailscale documents that Serve sets `Tailscale-User-Login` and removes any copy a client
sends. It leaves the header out for tagged devices and public Funnel traffic. Shared users
do get one, so the gateway must match an exact allowed login, not just check that a header
exists. The gateways already listen only on loopback, which Tailscale recommends for this.

I did not test the header end to end. That is the first thing to prove, on the Mac too.

### bob: one command

`bob agents capacity` prints a small table. `-f json` serves the apps, `-r` refreshes, and
`-m 30s` sets how old the cache may be. This follows the pattern of `bob gkeep status`.

- One `curl` call asks all machines in parallel, with a 2-second limit.
- A lock lets two apps share one fetch, and answers under 20 seconds old are reused.
- One machine failing never hides the others.

### When the apps refresh

- Every 60 seconds while in use: the screen is awake and unlocked for the Mac app, and the
  window is visible for Obsidian.
- Right away on wake, on opening the menu or capture panel, and shortly after you submit an
  `#agent` task.
- Never while the screen is asleep. Every 5 minutes in Low Power Mode.

`decisions:hidden-walk-marks-refresh-on-show` avoids background work on this Mac. The menu
bar is always visible, so a timer is justified here, but record it as a new decision.

## Build order

| Step | Repo | Work | Done when |
| --- | --- | --- | --- |
| 1 | sase-core, sase | Endpoint, bridge operation, access rule | All three machines answer the Mac, and a login that is not allowed is refused |
| 2 | bob-cli | `bob agents capacity`, cache, docs | It matches `sase agent load` on each machine, and one machine down affects only its row |
| 3 | bob-mac-capture | Icon, menu rows, picker suffix | Existing badges still sit correctly on the wider icon |
| 4 | bob-plugins | Footer, card and picker suffix | It stays at the far right and hides cleanly without `agents.machines` |

- Steps 3 and 4 are independent once step 2 lands.
- Step 1 must be running on every machine first. Until then a machine shows `–`.
- `sase-bob` needs no change. It relies on SASE's limit and does not own capacity.
- In step 3, today's badges are drawn around the center of a square icon. That layout has
  to be anchored to the `b` before the icon can widen.

## Open questions

1. Is a tailnet login acceptable for this one read-only route? I recommend yes.
2. Is "room for default agents" the right headline? Research swarms use quarter-weight
   agents, so athena's `0` could still take three of those. I would keep whole agents and
   show the fraction in the menu.
3. **Is apollo's limit of 5 intentional?** Its config says 10. An override set on
   2026-09-05 is still active, and SASE flags it as old.

## What would change this recommendation

- **The Tailscale header does not arrive reliably:** use a device token for bob.
- **apollo's rebuilds become a burden:** compute capacity in Rust inside the gateway.
  Nearly all of the cost is the cold start (a repeat report in a warm process takes about
  50 ms), and most of the logic is already in sase-core.
- **You always pick the machine with the most room:** build `%sase:auto` next.

## Sources

- **SASE:** `src/sase/core/runner_slots/`, `src/sase/agents/cli_load.py`,
  `src/sase/core/clone_admission.py`, `docs/reference/integrations/mobile-gateway.md`
- **sase-core:** `crates/sase_gateway/src/` (`routes/`, `fleet_reads/`, `host_bridge.rs`),
  `crates/sase_core/src/runner_capacity/`
- **bob-cli:** `src/native/config/agents.rs`, `src/native/capture_complete/machines.rs`
- **bob-mac-capture:** `StatusItemGlyph.swift`, `StatusItemController.swift`,
  `SaseMachineView.swift`, `KeepStatusStore.swift`
- **bob-plugins:** `244d-plugin-agents-status-bar.js`, `142o-agent-gateway-model.js`,
  `264p-task-sase-machine-pill.js`
- **Decisions:** `mac-capture-is-a-thin-client`, `machine-owns-agent-request`,
  `machine-is-known-by-its-row`, `hidden-walk-marks-refresh-on-show`,
  `capture-keystrokes-have-latency-budgets`
- **Tailscale Serve identity headers:** <https://tailscale.com/kb/1312/serve>
- **Apple `NSStatusItem`:** <https://developer.apple.com/documentation/appkit/nsstatusitem>.
  The page says nothing about position, so "no way to keep two items adjacent" is my
  reading of that silence. The note that macOS hides items comes from a summary of Apple's
  interface guidelines, not the exact text.
