# Machine capacity at a glance: Obsidian and the Mac menu bar

> **Research query:** What is the best way to show the current capacity of all configured machines
> (mac, apollo, and athena) in Obsidian (on the far right side of the footer?) and in the Mac menu bar
> (near the bob-mac-capture icon?), as concisely as possible while still expressing full information? Is
> this a good idea or would a different approach be better, how fast can it be (or does it need to be)
> on a low-resource MacBook, and what are the best integration points between sase and bob-cli? Design
> it to be intuitive, reliable, and beautiful, clearly call out any justified changes to the
> requirements, and end with a recommended solution.

![Proposed design infographic titled Machine capacity at a glance, asking how many default agents fit on each machine. An example Mac menu bar shows b followed by a dim 0 for athena with 0.75 unit free, 1 for apollo with 1.75 units free, and 2 for mac with 2 units free, each over a gauge of the fraction of capacity free. The Obsidian footer reads athena 0, apollo 1, mac 2 free, and the machine picker lists the same numbers. SASE publishes every 15 seconds and both apps share a 20-second cache. A dash means unknown, for a reading that is missing or over 3 minutes old, and zero means no whole agent fits.](machine_capacity_at_a_glance_infographic.png)

## Bottom line

**Build it.** Show how much *room* each machine has, because the question behind the
feature is "where do I send the next agent?" `dev-36` said so directly: "make it easier for
me to decide which machine to dispatch to". The new brief dropped that line, but it should
still drive the design.

The recommended solution has four parts:

1. **SASE** [publishes a small capacity file](#sase-publishes-then-serves) on each machine from a process that is already
   running. The existing gateway serves that file.
2. **bob** gets [one command](#one-bob-command), `bob agents capacity`, that asks all three gateways at once and
   keeps one short-lived cache. Both apps read only this.
3. [**The menu bar**](#menu-bar) shows three digits beside the `b`, each over a thin gauge.
   [**Obsidian**](#obsidian-footer) shows the same digits with names at the far right of the footer.
4. [**The machine picker**](#machine-picker) shows the same numbers, because that is where you choose.

One thing must be proved first: that the gateway sees your Tailscale login on requests from
the Mac. If it does not, bob needs a paired token instead (see [Access](#access)).

## Is the plan a good idea

Yes. The limits differ (8, 5 and 2), work never moves to another machine by itself
(`decisions:machine-owns-agent-request`), and nothing shows the three together today. Even
SASE's own load indicator says that remote capacity is not shown.

It has three weaknesses:

- **A corner number is far from the decision.** You would look away, remember it, and come
  back. That is why the picker belongs in the first version.
- **Free units do not prove that work will start.** While `cld` was working, apollo had a
  free unit but refused to clone repositories because its disk was low. It has 27 GB free
  now (87% used), so this can happen again.
- **The number lags your own requests.** Bob's dispatcher normally runs once a minute, so a
  task you just sent to apollo is not counted yet. Three quick tasks could all see "1 free".

### Would I take a different approach

The real alternative is `%sase:auto`, where bob picks
the machine with the most room. I would not start there. The machines are not
interchangeable, since only the Mac can run macOS work, and each request needs one named
owner. It is a good follow-up that reuses everything here.

## Changes to your requirements

| You asked for | I recommend | Why |
| --- | --- | --- |
| Current capacity | SASE runner units, shown as **how many default agents fit now** | It is the budget that decides whether an agent starts. CPU and memory answer a different question |
| An indicator near the app's icon | **Widen the existing icon** | It is the only layout that guarantees they stay together |
| Full information, concisely | Three layers: glance, hover, click | Limits and queues are not legible at icon size |
| Obsidian and the menu bar | Also the `%sase:` **machine picker** | That is the moment of choice |
| As fast as possible | Avoid starting Python on a timer; otherwise keep it simple | See [the measurements below](#what-it-costs) |
| All configured machines | `agents.machines`, in the picker's order | One order to learn everywhere |

Left out of the first version: phones, history, alerts, agent names, automatic routing, and
refusing a launch because a number looks full.

## Design

### Menu bar

I drew the competing layouts at menu bar size, in light and dark, with live values. Digits
over gauges were the clearest and half the width of fractions.

```text
 b   0   1   2
     ▏── █── ███
     │   │   └ mac: both slots free, full green gauge
     │   └ apollo: room for 1, orange, about a third free
     └ athena: 0.75 unit free, so no whole agent fits; dim 0, sliver of blue
```

- **The digit** is the number of default agents that fit now. A `0` is dimmed.
- **The gauge fills with free space, like a battery.** `cld` and `gem` filled it with *used*
  space. In the mockup that gave the brightest bar to the machine with no room. Filling with
  free space makes digit and bar agree, so more color means "send it here".
- **The empty part keeps a faint tint** of the machine's color, so a full machine is still
  recognizable. Colors come from `agents.machines`. Order never changes.
- **Hover** spells it out: "athena, no room, 7.25 of 8 in use, 2 queued".
- **One setting** turns the numbers off and restores today's square icon.

The top of the existing menu gains these rows, below any warning rows:

```text
● athena   0 free    7.25 of 8 in use · 2 queued
● apollo   1 free    3.25 of 5 in use
● mac      2 free    0 of 2 in use
Updated 20 seconds ago
```

### Obsidian footer

```text
athena 0 · apollo 1 · mac 2 free
```

- The word "free" makes the direction clear. Names use the machine colors, and zeros are dim.
- It is a separate status bar item, not part of the walk footer. Bob's plugins already use
  CSS `order` values up to 2, so a higher one puts it at the far right.
- Names shrink to colored dots in a narrow window. It must stay slim because the walk footer
  gets whatever width is left.
- Hover shows the same rows as [the Mac menu](#menu-bar). Click opens them and refreshes. Desktop only.

### Machine picker

Each row gains a short suffix, such as `● apollo   1 free`. `bob capture-complete` reads it
from bob's cache file and never fetches, so typing never waits for the network. The default
machine stays selected, and Return does what it does today. If the Task Card already lists
machines, it uses the same suffix.

### When the number cannot be trusted

A missing reading must never look like room, or like zero.

| State | Glance | Detail |
| --- | --- | --- |
| Has room | Digit | "1 free" |
| Full, or under one unit free | Dim `0` | "0.75 unit free, a default agent would queue" |
| Over the limit | Dim `0`, empty gauge | "Over by 1.5" |
| SASE's own count is invalid | `!` | "New agents are blocked" |
| No answer, or older than 3 minutes | `–`, no gauge | "Last seen 4 of 5, 12 minutes ago" |
| Gateway too old | `–` | "Update SASE on athena" |

## How it fits together

```text
each machine:  SASE scheduler ─► capacity file ─► gateway: GET /api/v1/capacity
                                                        │
Mac:                       bob agents capacity ◄────────┘  (all three in parallel)
                              └► one cache file ─┬► menu bar and picker
                                                 └► Obsidian footer
```

SASE decides what capacity means. Bob decides which machines exist and what they are called.
The apps only draw, as `decisions:mac-capture-is-a-thin-client` requires. **`sase-bob` needs
no change**; it has no capacity code today.

### SASE publishes then serves

- **Publish from the scheduler.** All three machines, including the Mac, already run
  `sase scheduler run`. A small background thread there calls the existing
  `machine_capacity_report()` every 15 seconds and writes a private file atomically. Do not
  make it a scheduled job: jobs start a new Python process each time.
- **Rescan only on change.** Rescan when `runner_slots.token` has changed, at most every 30
  seconds. SASE's current floor for displays is 120 seconds, which is too slow here.
- **Serve the file.** The gateway only reads it, so a request never starts a scan or Python.
  It also returns the reading's age by its own clock, so clocks need not match.
- **Do not audit each successful read.** Audit refusals only.

[The rescan-policy diagram](#figure-capacity-rescans) traces the proposed publisher as it checks for
changed runner slots, then the minimum interval between rescans, while the gateway serves the file
independently.

<div id="figure-capacity-rescans">

```mermaid
---
title: "What triggers a capacity rescan?"
accTitle: "Proposed rescan policy in SASE"
accDescr: "The scheduler publishes every 15 seconds. It rescans only when runner slots change and at least 30 seconds have passed since a rescan. The gateway only reads the file."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 210
---
flowchart TB
  subgraph PUB["Scheduler · Proposed check"]
    TICK["`**Runner capacity**<br/>Every 15 seconds`"]
    CHANGED{{"`**Slots changed?**`"}}
    TIME{{"`**Last scan at least<br/>30 seconds ago?**`"}}
    SCAN["`**Rescan records**`"]
    SKIP["`**Skip rescan**`"]
    FILE["`**Write capacity file**<br/>After either path`"]
    TICK -.-> CHANGED
    CHANGED -.->|"Yes"| TIME
    CHANGED -.->|"No"| SKIP
    TIME -.->|"Yes"| SCAN
    TIME -.->|"No"| SKIP
    SCAN -.-> FILE
    SKIP -.-> FILE
  end
  subgraph READ["Gateway · Proposed read"]
    REQ["`**Bob asks**<br/>for capacity`"]
    GET["`**Read file**<br/>No scan or Python`"]
    REPLY["`**Return reading**<br/>Include its age`"]
    REQ -.-> GET
    GET -.-> REPLY
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TICK,SCAN,SKIP,REQ,GET focus
  class CHANGED,TIME decision
  class FILE,REPLY outcome
  class TICK,CHANGED,TIME,SCAN,SKIP,FILE,REQ,GET,REPLY proposed
  style PUB fill:none,stroke:#3B78C2
  style READ fill:none,stroke:#3B78C2
```

_SASE would publish every 15 seconds but rescan only after runner slots change and at least 30 seconds have passed since the last scan._

</div>

### What the gateway returns

```json
{
  "schema_version": 1,
  "state": "tight",
  "used": 7.25, "limit": 8, "free": 0.75, "room": 0,
  "queued": 2,
  "summary": "0.75 unit free — a default-weight agent would queue",
  "warnings": [],
  "age_seconds": 6
}
```

`state` and `summary` come from SASE's existing verdict. `room` and `free` are null when the
count is invalid. `warnings` is there from day one so that low disk or paused Bob dispatch
can be added without a new format.

Do not use the fleet summary's `occupied_runner_slots`. It counts agents, ignores their
weights, and has no limit.

### Access

Every gateway route except health and pairing needs a token today. I recommend one narrow
exception: this route also accepts an exact, configured Tailscale login.
[The access-choice diagram](#figure-capacity-access) shows the proposed login test on all three
gateways coming before the choice between exact login checks and pairing bob with each gateway.

<div id="figure-capacity-access">

```mermaid
---
title: "When would Bob need paired tokens?"
accTitle: "Proposed access to machine capacity"
accDescr: "First check the Mac login on all three gateways. If the test fails, pair Bob with each gateway. If it passes, allow a capacity read without a token only for the configured Tailscale login."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  PROBE["`**Proposed test from the Mac**<br/>Include its own gateway`"]
  ALL{{"`**Expected login on all three?**`"}}
  PAIR["`**Fallback**<br/>Pair Bob once per gateway`"]
  TOKENS["`**Store tokens**<br/>On the Mac`"]
  READ["`**Proposed capacity read**<br/>Without a token`"]
  MATCH{{"`**Exact login match?**`"}}
  ALLOW["`**Allow read**<br/>Capacity only`"]
  DENY["`**Refuse read**<br/>Audit the refusal`"]
  PROBE -.->|"check Tailscale login"| ALL
  ALL -.->|"No"| PAIR
  PAIR -.-> TOKENS
  ALL -.->|"Yes"| READ
  READ -.->|"check configured login"| MATCH
  MATCH -.->|"Yes"| ALLOW
  MATCH -.->|"No or absent"| DENY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PROBE,READ,PAIR,TOKENS,ALLOW focus
  class ALL,MATCH decision
  class DENY risk
  class PROBE,READ,ALL,PAIR,TOKENS,MATCH,ALLOW,DENY proposed
```

_If any gateway misses the expected login during testing, Bob would pair with each gateway and store the tokens on the Mac._

</div>

- Tailscale Serve adds `Tailscale-User-Login` and removes copies sent by the caller. It
  leaves the header out for tagged devices and public Funnel traffic.
- People you share a device with do get the header, so the gateway must match your exact
  login, not just check that the header exists.
- All three gateways listen only on loopback, as Tailscale advises. A local program could
  still fake the header, but it would learn only these counts.
- All three machines are untagged and belong to your login, and apollo resolves to that
  login when it looks itself up. I did **not** test the header itself through Serve.

**Fallback:** pair bob once with each gateway and store the tokens on the Mac.

### One bob command

`bob agents capacity` prints a small table. `-f json` serves the apps and `-r` refreshes.

- It makes one parallel `curl` call with a 2-second limit. bob has no web library today, and
  this does not justify adding one.
- A lock and a 20-second cache let both apps share one fetch. `bob gkeep status` is the
  pattern to copy.
- Each result is named by the row whose URL was asked. SASE calls the Mac `kellys_mbp`, so
  matching on SASE's name would fail.
- Each row carries a `stale_at` time, so an app can switch to `–` even if bob stops working.
- `docs/agents.md` says bob knows nothing about the tool that launched an agent. That
  sentence needs a small update.

[The reading-expiry diagram](#figure-reading-expiry) traces the proposed exchange: a missing gateway
reply affects one row, and the app can retire an old reading even if bob stops.

<div id="figure-reading-expiry">

```mermaid
---
title: "When does the app show a dash?"
accTitle: "Proposed handling of a missing or expired capacity reading"
accDescr: "Bob asks for capacity in parallel. If one gateway does not answer, only that row shows a dash. If a reading arrives, the app receives an expiry time and can hide that reading even if Bob stops."
config:
  sequence:
    actorMargin: 52
    width: 130
    messageMargin: 30
    mirrorActors: false
    diagramMarginX: 18
    diagramMarginY: 15
---
sequenceDiagram
  autonumber
  participant A as App
  participant B as Bob
  participant G as One gateway
  Note over A,G: Proposed capacity check for one machine
  A-->>B: Ask for capacity
  B-->>G: Ask all gateways<br/>in parallel<br/>2-second limit
  alt No reply
    B-->>A: This row alone<br/>is unavailable
    Note over A,G: The app shows a dash without a gauge for that row.
  else Valid reading
    G-->>B: Count and age<br/>by gateway clock
    B-->>A: Count and expiry<br/>for this row
    Note over A,G: Once the reading is over 3 minutes old, the app<br/>can show a dash even if Bob has stopped.
  end
```

_A missing reply affects only its machine, and each row’s expiry time lets the app hide readings older than three minutes._

</div>

### When the apps refresh

- Every 60 seconds while the screen is on (Mac app) or the window is visible (Obsidian). The
  Mac app already runs bob every 60 seconds to check for conflicts.
- Right away on wake, on opening the menu, on opening the capture panel, and on a click.
- With these settings a normal reading is at most about two minutes old, which is why
  [`–` appears only after three](#when-the-number-cannot-be-trusted).

## Where the reports disagreed

| Question | Positions | Decision | Deciding evidence |
| --- | --- | --- | --- |
| What does the glance show? | Used/limit (`cdx`, `gem`) or room (`cld`, `grk`) | **Room** | Usage is often fractional: I saw 7.25/8 and 3.25/5. At those values fractions took 142–154 pt in my mockup, against 77 pt for digits |
| One menu bar item or two? | One (`cdx`, `cld`) or two (`grk`, `gem`) | **One** | I found no Apple guarantee that two items stay adjacent. `gem` argued from a notch, but this Mac is a 13-inch M1, which has none |
| Who computes the number? | Python on request (`cld`), new process (`cdx`), Mac fetcher (`grk`), Rust in the gateway (`gem`) | **A warm process that already runs** | See [the next section](#what-it-costs) |
| How does the Mac read it? | bob (`cld`), SASE fleet (`cdx`, `grk`), or each app directly (`gem`) | **bob** | Fleet needs new enrollments on the Mac. Direct reads put networking and stored tokens in the Mac app |

Three proposals do not hold up against the source:

- **Publishing whenever the scan cache is written** (`grk`). Only waiting agents and capacity
  displays write that cache. If the last agent finishes and nobody is looking, the published
  number stays wrong.
- **Computing it in Rust now** (`gem`). The final sum is in Rust, but the code that turns
  agent records into claims is still Python, and nothing in the Rust gateway reads
  `max_running_agents`. A gateway-only port would be a second accountant. The quoted 2–8 ms
  is an estimate, not a measurement.
- **Polling with the normal device token every 15 seconds from both apps** (`gem`). Each
  authenticated request appends an audit line and forces it to disk. That is about 11,500
  lines per machine per day.

## What it costs

Measured today, in CPU time unless noted:

| Operation | Mac (8 GB M1) | apollo | athena |
| --- | --- | --- | --- |
| Start `sase` and report once | 0.41 s | 2–4 s | 0.78 s |
| Repeat report in a warm process | **5.5 ms** | **43 ms** | not measured |
| Full rescan of agent records | about 15 ms once warm | about 1.25 s | about 1.6 s |
| Reach all three gateways from the Mac | under 0.07 s elapsed each | – | – |

So your concern about the Mac is half right. Starting Python on a timer would be wasteful,
but small web requests are nearly free. No new background process is needed on the Mac.

The expensive step is the rescan on the servers, and it is needed only when a runner slot
changes. On a busy apollo, nothing changed during a 36-second sample.

## Build order

| Step | Repo | Work | Done when |
| --- | --- | --- | --- |
| 0 | none | Prove the login header, including the Mac asking itself | Expected login arrives from the Mac on all three; otherwise use [the fallback](#access) |
| 1 | sase, sase-core | Publisher, endpoint, access rule | Each machine matches `sase agent load`; another login is refused |
| 2 | bob-cli | Command, cache, picker suffix, docs | One machine down affects only its row; the capture benchmark holds |
| 3 | bob-mac-capture | Wider icon, menu rows, setting | Snooze and conflict badges still sit on the `b` |
| 4 | bob-plugins | Footer item, hover, click | Stays at the far right; the walk footer still fits |

Steps 3 and 4 can run in parallel. Step 1 must be live on all three machines first, or they
show `–`.

### Traps for workers

- Today's badges are centered on the whole menu bar button. Anchor them to the `b` before
  widening it, or they will land on the digits.
- The picker suffix touches a typing path, so `decisions:capture-keystrokes-have-latency-budgets`
  requires a benchmark before and after.
- Bob's `choices()` hides a list with only one machine. The capacity command must not.
- Mac changes go through `Scripts/macos-ci-check` before landing and `--landed` after.
- Record two decisions: that the glance shows room rather than usage, and that bob may read
  the SASE gateway.

## Open questions

| Question | Recommended default |
| --- | --- |
| Is your Tailscale login enough for [this one read-only route](#access)? | Yes |
| Whole default agents, although research swarms use smaller ones? | Yes. A dim `0` with a sliver of color shows that something smaller may fit |
| Show the queue in the glance? | No. Keep it in hover and click |
| Add low-disk and paused-dispatch warnings now? | Next, right after the first version |
| Is apollo's limit of 5 intentional? | Please check. Its configured limit is 10, and an override with no end date has been in place since 5 September |

## What would change this recommendation

- **The scheduler is a poor home for the publisher**, for example if a rescan delays its
  other work. Run the publisher as its own small service instead, at the cost of one more
  Python process on the Mac.
- **You always pick the machine with the most room.** Build [`%sase:auto`](#would-i-take-a-different-approach) next.
- **SASE moves its claim logic to Rust for its own reasons.** The gateway could then compute
  the answer directly, and nothing above it would change.

## Basis and limits of this research

- **Date:** 2026-12-28
- **Task:** bead `bob-cli-19n`, which replaces the cancelled `dev-36`
- **Basis:** four independent reports (`cdx`, `cld`, `grk`, `gem`) plus my own checks of the
  source and the three live machines

### Limits

- The mockups used Linux fonts. Check widths and contrast on the real Mac.
- The scheduler publisher is a design based on reading the code. I did not build it.
- Costs are small samples from one afternoon.

## Sources

- **Reports:** `machine_capacity_at_a_glance__{cdx,cld,grk,gem}.md` in this directory
- **SASE:** `src/sase/core/runner_slots/` (`_machine_capacity.py`, `_scan_cache.py`,
  `_capacity_view_text.py`, `_admission_capacity_records.py`), `src/sase/axe/orchestrator.py`,
  `src/sase/axe/chop_script_runner.py`
- **sase-core:** `crates/sase_gateway/src/routes/{router,support}.rs`, `storage.rs`
- **bob-cli:** `src/native/config/agents.rs`, `src/native/capture_complete/machines.rs`,
  `src/native/gkeep/status_cache.rs`, `docs/agents.md`
- **bob-mac-capture:** `AppDelegate.swift`, `StatusItemGlyph.swift`,
  `StatusItemController.swift`, `ConflictStatusStore.swift`
- **bob-plugins:** `122-walker-footer-host.js`, `294-keep-inbox-indicator.js`,
  `142o-agent-gateway-model.js`
- **Decisions:** `mac-capture-is-a-thin-client`, `machine-owns-agent-request`,
  `machine-is-known-by-its-row`, `capture-keystrokes-have-latency-budgets`,
  `hidden-walk-marks-refresh-on-show`
- **Tailscale Serve identity headers:** <https://tailscale.com/kb/1312/serve>
- **Apple:** the [menu bar guidelines](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar)
  page returned no text to my reader, so the adjacency point is an absence of evidence, not
  a quoted rule
