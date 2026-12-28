# Runner capacity at a glance

Independent design research for Bob task `bob-cli-19n` · cdx · 28 December 2026

**Build it.** The useful moment is the second before choosing where a task should run. Let Bryan see the same three fractions in the same order wherever he is working. Each fraction means **weighted SASE runner units in use / current effective limit**. A machine at zero load is worth showing. A machine we cannot measure must look different from one at zero.

**The engineering decision** is to let each machine report its own numbers through SASE. Collect them once per viewing computer. Both displays can then read a small local result through Bob. The first thing to prove is the Mac’s access to both servers.

```text
Obsidian    … review     mail     keep     agents      cap   T 5/8   P 5/5   M 1/2
macOS       …                                           [b]  T5/8 P5/5 M1/2
```

These are example values. The bracketed b represents the current Bob icon. Read left to right, Athena has three units of headroom, Apollo is full and the Mac has one unit. A weight-two request would fit only on Athena under the current global limits. That still says nothing about its place in the queue. The display helps Bryan choose. It never edits or reroutes a request.

## What I would change in the brief

| Open question | Design decision and cost |
|---|---|
| Which capacity? | Use the runner budget that SASE itself shows. CPU, RAM, disk, subscription allowance, launch rate and the number of visible agents answer different questions. This will not diagnose a slow laptop. |
| Which machines? | All of Bob’s configured agent targets, including the local row, in the order of the MACHINE picker. A missing SASE connection leaves a named slot. Extra SASE remotes stay out. This is a deliberate scope choice and makes the display match the decision Bryan is making. |
| How current? | Describe a recent observation with an age and a hard expiry. Never suggest that an agent has been admitted. A temporarily unavailable reading is preferable to guessing. |
| Far right and beside the icon? | Use the trailing end of **Bob’s** desktop status items and the **existing** Mac Capture button. OS layout and other plugins control absolute placement. Offer a menu-only preference on small displays. |
| Full information? | Show each normal ratio at rest. One click exposes exact fractions, full names, headroom, waiting counts, override and freshness. Keep individual jobs, history, routing, alerts and limit controls out. |

## Design the two surfaces as one

Use **T** for a**t**hena, **P** for a**p**ollo and **M** for **m**ac. These are real Bob accelerators. A read-only probe of the installed MACHINE completion returned `athena/t/blue`, `apollo/p/orange`, `mac/m/green`, in that order. Initials alone would give Athena and Apollo the same letter. The expanded view teaches the letters and the hover text spells them out. Keep the order stable through outages and load changes. Do not move the local host to the front or sort by available units.

```text
Runner capacity                                      Used / limit
 T   Athena      5 / 8      3 free                       8s ago
 P   Apollo      5 / 5      Full · 2 waiting              4s ago
 M   Mac         1 / 2      1 free · This Mac             1s ago
```

For a temporary limit, add “Temporary limit 5 · normally 8” and its end time when available. For queued work with spare units, show both facts. Holds, priorities and per-launch budgets affect admission. Keep the last update out of the resting title. Calculate ages when details open and when the visible state crosses a deadline. No ticking seconds, animation, traffic lights, sounds or new notification count.

| Example at rest | Detail and behavior |
|---|---|
| `M0/2` | Idle, two units free. Keep the zero. |
| `P4.5/5` | Half a unit free. Never round to 4 or 5. |
| `P5/5` | Full. Weight the numerator slightly more heavily if space permits. Full is ordinary. |
| `T9/8` | “1 over limit”. Keep both numbers. A lower override can leave existing work running. |
| `P~` | “Last known 4/5 · 73s ago · connection timed out”. Keep the old ratio in details only. |
| `T!` | “Accounting invalid · capacity blocked”. A known subtotal cannot establish free capacity. |
| `M?` | No trustworthy reading. Explain “Waiting for first reading”, “Not enrolled”, “Update SASE”, “Clock mismatch” or “No recent reading” as appropriate. |

Use the native status font at normal size, tabular digits, quieter denominators and generous space **between** machines. Use the machine hue on the letter or a short underline in Obsidian only when it remains readable. In the menu bar, stay monochrome and let AppKit supply selection and contrast. Color never carries the status by itself. Reserve enough space for the normal three fractions, including placeholders, so small changes leave neighboring items steady. Speak “Athena, five of eight runner units used, three free” in place of punctuation. Preserve keyboard focus through updates and avoid announcing unchanged samples.

### Why the fractions earn their space

I measured the advance of unstyled text with Pillow at 130 px and divided by ten, a rough 13 pt layout comparison. These are **Linux font proxies**, excluding the icon, padding and tracking. Verify with the actual system font on the Mac.

| Title | Nimbus Sans | DejaVu Sans | What a glance loses |
|---|---:|---:|---|
| `athena 5/8   apollo 5/5   mac 1/2` | 186 | 213 | Nothing, but about twice the width |
| **`T5/8 P5/5 M1/2`** | **89** | **98** | Full spellings |
| `T3 P0 M1 free` | 82 | 90 | Denominators and evidence of a changed limit |
| `T3 P0 M1` | 56 | 60 | Even the direction is ambiguous |
| `T7.5/8  P4.5/5  M1.5/2` | 129 | 144 | Nothing about the values, but costly when every value is fractional |

Saving 7–8 points by switching to labeled headroom is a bad trade. A single fleet total is worse. Four free units spread across machines cannot necessarily take a four-unit job. Three dots or microbars throw away denominators and can look like existing badges.

Start with a **110 pt text budget** on macOS, measured using the real attributed string. Fit normal tokens with stable gaps. For an unusually wide value or a longer roster, retain the largest stable prefix of complete tokens plus `+N` hidden machines. Append `?` if a hidden reading is uncertain or `!` for a hidden fault. If even one cannot fit, use `Cap` with the same attention suffix. Keep all rows in the menu. Restore a wider layout only after the extra room persists across two updates. Never truncate a number, shrink text to microprint, cycle through hosts, or round across a threshold. Test the budget on Bryan’s crowded menu bar before fixing it. A “Show numbers next to Bob” switch should let him reclaim the entire title.

### Obsidian

Add one desktop-only `addStatusBarItem()` to **bob-ledger-tools** with one focusable button wrapping the three segments. Put it after the agents item in `src/294-keep-inbox-indicator.js::setupStatusBarItems`. Give it its own setup, refresh and teardown in the existing fragment lifecycle, independent of the agent dashboard’s enabled and zero-count rules. The current `244d-plugin-agents-status-bar.js` counts delegation states from metadata. Keep that meaning and its zero-subprocess behavior intact. Borrow its paint-key guard and `142p-agent-machines.js` hue treatment.

Click, Enter or Space opens a small anchored list with the full rows. Escape closes it and restores focus. Add a “Show runner capacity” command for hidden bars and keyboard users. In tight windows drop `cap` first, then use the compact title, then a single `Cap` button. Fit to the actual space left by siblings, with priority to conflicts and active walk key hints. Refit the existing overlay when capacity changes width. `122-walker-footer-host.js::walkerFooterOverlayFit` already handles a right-anchored bar that can grow off the left edge. Avoid global CSS reordering of other plugins.

[Obsidian’s status-bar API](https://docs.obsidian.md/plugins/ui/status-bar) supports a grouped item on desktop. The plugin itself is mobile-capable. Keep any desktop I/O behind its platform guard and desktop adapter, including module imports. Use the committed `src/fragments.json` build path. Do not patch bundled JavaScript or vault files.

### Bob Mac Capture

Use the existing template bullet-b and [status button](https://developer.apple.com/documentation/appkit/nsstatusbarbutton), with image leading and one attributed title. Keep the ordinary menu and existing hotkey. Put the three full lines under “Runner capacity · used / limit” after the primary capture and reference commands and above Settings. Keep issue and conflict rows at the top. Refresh details from memory just before the menu opens. No blocking fetch, popover or new menu extra. [Apple’s menu-bar guidance](https://developer.apple.com/design/human-interface-guidelines/the-menu-bar) explains why a second item can disappear or land elsewhere. Bob’s separate Hammerspoon Pomodoro item has its own timing and alert behavior and should stay independent.

**A geometry trap matters here.** `Sources/BobMacCapture/AppDelegate.swift:572–614` currently creates an image-only square and sets the badge view to the entire button. `StatusItemGlyph.swift:248–295` centers the badge in those bounds. Simply changing to [variable length](https://developer.apple.com/documentation/appkit/nsstatusitem/variablelength) would center the snooze and conflict badges over the numbers. Anchor that mouse-transparent view to the actual image rectangle after layout, for example with [imageRect(forBounds:)](https://developer.apple.com/documentation/appkit/nscell/imagerect%28forbounds%3A%29), and remove whole-button resizing. Verify the rectangle on both backing scales.

Keep capacity alongside the existing presentation in `StatusItemController.swift`, including every frame of the capture pulse. Rebuilding presentation on snooze, recheck or conflict changes must preserve capacity, and a sample must never cancel a pulse, drop a warning or erase existing accessibility text. Give the capacity menu group its own tag and leave order stable while tracking. Restore the old square exactly when disabled. Reuse the bounded versioned decoding style of `Sources/CaptureCore/SnoozeWakeReceipt.swift` and the wake and cancellation patterns in `WalkAttentionStore.swift`.

## What the repositories establish

These observations refer to the revisions inspected on 28 December. Paths below are relative to their named repository. The proposed endpoint, cache and Bob command in the next section are new.

| Source | What matters for this decision |
|---|---|
| **sase** `42c5c5b869` · `docs/reference/runner-slots.md`, `src/sase/agents/cli_load.py`, `src/sase/core/runner_slots/_machine_capacity.py:58–258` | `sase agent load -j` is the reference for **one** machine. `machine_capacity_report()` uses the scan cache, live process checks, holds, temporary override and admission’s Rust snapshot without the admission lock. A successful process exit can still mean invalid accounting. |
| **sase-core** `b93cd578` · `crates/sase_core/src/runner_capacity/{snapshot,claims,accounting}.rs` | The snapshot sums weighted claims, can charge a shared claim once, supports fractional and zero-weight work, and reports invalid accounting. Counting live processes or Bob tasks changes the answer. A per-launch budget can differ from the machine limit. |
| **sase-core** · `crates/sase_core/src/fleet_contract/reads.rs:233–277`, `crates/sase_gateway/src/routes/{router,fleet_handlers}.rs` | Fleet `occupied_runner_slots` is an integer that increments once per selected logical row with a boolean set. It cannot express a 0.5-unit claim or the effective limit. The authenticated hello and summary both call the fleet summary path. Neither is a weighted report. |
| **sase** · `docs/reference/tui/machines-and-tools.md:55–64`, `src/sase/ace/tui/widgets/agent_load_indicator.py` | Even the Machines tab documents remote capacity as unreported. The familiar cap indicator is explicitly local. There is no ready-made all-machine capacity query to wrap. |
| **bob-cli** `b2cb57cf7` · `src/native/config/agents.rs`, `src/native/agents/ownership.rs`, `src/native/capture_complete/machines.rs`, `src/native/task_tags.rs:379–444` | Bob owns the ordered targets, machine names, hostname aliases, labels, colors and proved accelerators. The picker puts the default first. Extract that ordering and accelerator logic for reuse. Its current `choices()` deliberately omits a lone target, which the capacity display must include. A multi-letter accelerator or full name is safer than a collision. |
| **sase-bob** `a6e5caa` · `src/bob_sase/{default_config.yml,intake.py,scan.py,health.py}`, `docs/dispatch.md` | Dispatch is about Bob requests on their owning machine. The normal tick is 60 seconds, the default note heartbeat 600 seconds, and `tick_launch_cap` limits bursts. None measures host-wide runner usage. The short lane and gateway gate IDs have unrelated jobs. Keep them out of this feature. |
| **bob-plugins** `229b939a` · `plugins/bob-ledger-tools/src/{142o-agent-gateway-model,271m-plugin-agent-gateway}.js` | Agent Card pairs devices per URL and stores tokens inside Obsidian. Those credentials are for mobile API routes and cannot serve as a general Mac app or fleet credential store. |
| **bob-mac-capture** `18446182` · status files above and `Tests/BobMacCaptureTests/StatusItemGlyph{,Design}Tests.swift` | The existing status item already signals setup problems, conflicts, snoozes and successful captures. It has both behavior tests and visual rendering probes. Protect these first. |

Relevant Bob decisions are `decisions:machine-is-known-by-its-row`, `decisions:machine-owns-agent-request`, `decisions:mac-capture-is-a-thin-client` and `decisions:w-count-reads-lane-excess`. They support canonical ownership and Bob-computed facts with thin views. SASE’s `decisions:rust-core-required` puts shared deterministic backend behavior and wire types in sase-core. Keep Python for host integration and I/O.

### A deployment dependency worth discovering early

The managed configuration in **chezmoi** `5acf2cda`, `home/dot_config/bob/config.yml` and `home/dot_config/sase/sase_{athena,apollo,kellys_mbp}.yml`, declares the three Bob rows and enables gateways. I found an Athena → Apollo dispatch entry. I did **not** find the two Mac → server entries there. Local inventory on Apollo returned zero remote entries. That establishes neither the live Mac inventory nor whether its gateways are reachable. This research did not contact or reconfigure the Mac.

Verify enrollment **from the computer running each display**. The two servers being mutually reachable or already paired to Obsidian does not establish this. The Mac’s SASE name is `kellys_mbp`, while Bob’s row is `mac`. Joining on the unqualified report’s `machine` string would lose it.

- For the SASE local record use Bob’s existing exact hostname-to-row resolution. If no row matches, mark the local mapping unresolved. Do not substitute `agents.writer`.
- Match remote rows by Bob name to the controller’s enrolled alias, verified by pinned installation ID. Prefer enrolling as `athena`, `apollo` and, where remote, `mac`. Support an explicit alias map only if an actual mismatch requires it. Never infer identity from labels, colors, host substrings or gateway URLs.
- Include a named `?` for each absent enrollment. Reject alias or identity collisions, forget cached values on pin changes and ignore unconfigured remotes. A disabled roster mounts nothing. Malformed config gets one diagnostic and no speculative rows.

## Cost of the obvious implementation

I took these small read-only samples on **Apollo, Linux**, during ordinary activity. They show where the work goes on this host. The Mac has yet to be measured. No remote calls, forced rescans, edited vault data or saved full reports were needed.

| Probe | Result |
|---|---|
| Three sequential fresh-process `sase agent load -j` calls, direct argv, captured output | 7.066, 3.416 and 11.847 s elapsed. 2.177, 2.340 and 2.507 s child CPU. Each response was 149,087 bytes. |
| Compact JSON subset of those responses | 220 bytes for machine, occupied, limit, current/valid/available/over flags and the two timestamps. The production wire would add fields. |
| Nine `machine_capacity_report()` calls in one Python process, 250 ms apart, matching scan token | First call after import took 4.02 s wall and 1.895 s CPU. Median of the next eight was 140.8 ms wall and 52.6 ms CPU. A separate run measured about 91 MiB resident for the entire warmed interpreter via Linux process status. |
| Fifteen direct installed `bob capture-complete` calls at an empty machine selector with a nonexistent vault root | Median 10.5 ms wall and 9.71 ms child CPU. The first took 115 ms wall. This is a proxy for a config-only read. Measure the new command separately. |

Timing used a monotonic clock, child resource usage for subprocesses and process CPU time in-process. All three CLI readings showed 4/5, valid and current, even though the scan was over 150 seconds old. In the warm run that scan exceeded five minutes. **Base freshness on the latest verified observation.** The report rechecks live inputs even when it can reuse old records.

At a 20-second interval, two independent views querying three owners would initiate **1,080 full command executions per hour** across the fleet. One collector on the viewing machine reading two small remote summaries at the same interval makes 360 remote reads per hour, with zero remote command launches. A 53 ms warm CPU sample every 20 seconds would average about 0.27% of one core on this workload. Cold starts, memory pressure, repeated wakeups and unnecessary reads matter more than drawing three fractions.

## Recommended integration

Keep the network and owner accounting in SASE. Give Bob one **local, read-only** projection. This avoids a dependency on an open TUI, an open capture panel or one UI acting as the other’s server.

```text
Athena   SASE report → local summary → authenticated gateway ─┐
Apollo   SASE report → local summary → authenticated gateway ─┤
                                                            ↓
Mac      SASE report ────────────→ one local SASE collector + snapshot
                                                  ↓
                                 bob capacity -f json   (local only)
                                        ↙                 ↘
                            Obsidian desktop          Bob Mac Capture
```

### 1. Publish the smallest truthful report on each owner

Add an opt-in capacity publisher supervised by `sase service`. Use one warm service proc per enabled machine with a single in-flight sample and one coalesced retry. On the viewing machine that same proc also coordinates remote reads. Owner-only machines need no remote poller. Keep this work outside the host’s child supervision loop and outside the admission lock. SASE’s `docs/reference/config/runtime-and-storage.md` describes supported service procs.

Start with the existing report builder. If model enrichment is material, factor out a compact projection from the **same** snapshot before `_report_from_snapshot` builds `record_inputs`. Test it against the full report, including SASE’s floating-point tolerance and validity flags. Place shared wire validation and arithmetic in `sase_core::runner_capacity`. Keep config, holds, liveness and cache access in SASE. Publish a small owner-only file atomically in private SASE state. A gateway request must never trigger a scan, start Python or call a shell.

The TUI’s `src/sase/ace/tui/actions/event_refresh/_auto_refresh_capacity{,_probe}.py` already demonstrates token, holds, override expiry, process liveness, coalescing and unchanged-paint suppression. Reuse the non-UI parts if optimizing. A token alone misses time and liveness changes. Keep the warm process’s config current across live edits, including limit overrides. Do not import Textual into the publisher or depend on the TUI timer.

### 2. Add a bounded fleet read

Propose **`GET /api/fleet/v1/capacity`** authenticated like the summary route, using `fleet.summary.read` for this aggregate. Advertise the new resource separately from permission to read it. Preserve hello and summary wire shapes. Return the installation ID and the owner’s compact observation, never its collected fleet. The handler reads just the published local file. The ordinary presentation snapshot can be 60 seconds old before revalidation starts, per `crates/sase_gateway/README.md`. Avoid coupling this read to that rebuild.

Extend the federation worker with an explicit capacity operation and the Python `dispatch/federation/_facade.py` adapter. Limit it to opted-in aliases. Reuse pin checking, bounded concurrency and deadlines from `crates/sase_gateway/src/federation_worker/imp/remote_hosts.rs`. Keep unsupported capacity and its backoff isolated from unrelated catalog, attention and dispatch operations. A first hello may still build a summary. Establish it off the display path. Verify every returned installation ID, including after reconnection. Avoid rewriting the general worker cache for every small heartbeat if the collector already owns the durable view.

Use the existing SASE controller store. A dedicated monitoring enrollment needs only hello and summary read access, subject to verifying the enrollment flow with those scopes. The default fleet scope list includes write operations. Check `src/sase/dispatch/machine_service.py`, `docs/reference/cli/machine.md` and `crates/sase_gateway/src/fleet_auth.rs` during rollout. No auto-enrollment, public health data, copied Obsidian tokens, or automatic fallback to SSH. Return a typed unavailable state for old gateways, denied access and expired credentials. Test route registration plus the fleet contract snapshot, old workers and the SASE core-version pin.

### 3. Let Bob do the join once per read

Publish a documented, versioned aggregate, for example `$SASE_HOME/capacity/display-v1.json`, with a single local writer. Include local versus remote, verified alias and identity, last attempted contact, last accepted observation and typed error per host. Replace the file atomically after each bounded collection cycle, preserving unaffected peers. A remote failure must never retimestamp the old observation. No private worker-cache parsing, vault files, agent names, model names, paths, claims, tokens or free-form diagnostics in the payload.

Add a proposed top-level **`bob capacity -f json`** with a short human mode. It reads only that public file and Bob’s machine config. Reuse `load_agents_config` and the picker logic. Return the ordered, labeled rows, safe watch locations and explicit freshness deadlines. The clients never need SASE internals. A sample **row**, with illustrative UTC times, could be:

```json
{
  "name": "apollo", "short": "P", "label": "rendezvous server", "hue": "orange",
  "local": false, "state": "full", "compact": "P5/5",
  "used": 5, "limit": 5, "headroom": 0, "waiting": 2,
  "override": null, "observed_at": "2026-12-28T17:10:00Z",
  "stale_at": "2026-12-28T17:11:00Z", "expires_at": "2026-12-28T17:15:00Z",
  "reason": null
}
```

Use a `schema_version: 1` envelope. Require explicit status, finite nonnegative load, positive limit and trustworthy timestamps for numeric current rows. Do not round fractional units to admission thresholds. Send unknown values as null and old numbers in a distinct last-known field. Omit waiting when unavailable. Reject incompatible versions, duplicate identities, invalid numbers and oversized input. Ignore additive fields. A missing source with valid config still returns the roster. Keep an older valid snapshot only within its original deadlines, and surface a decode or refresh error immediately. Ensure GUI and service launch environments resolve the same SASE home, Bob configuration and host aliases.

Run Bob directly on initial display, aggregate replacement and config change. Keep the watcher on Bob-reported paths only, never a path from a remote row. Budget one short invocation per visible client per coalesced update, independent of machine count. Use a local timeout and one trailing refresh. Ignore out-of-order completions and never block a capture request. If launch overhead is significant in Mac tests, have a single host-side adapter produce the identical Bob JSON for both views to watch. Do not begin by maintaining two wire readers in each client.

**No required change to sase-bob.** An optional later `sase bob doctor` check could compare Bob’s target list and the available sources. Capacity must work independently of Bob task dispatch, task intake, note sync and `bob walks`.

## Keeping a quiet display honest

These are proposed starting budgets, adjustable after measurement.

- **Sample and collect every 20 seconds** while enabled and awake, with small jitter and a coalesced local refresh on meaningful input changes. Never force a rescan on a timer. One local sample can precede a remote collection by nearly a whole cycle, so allow roughly 40 seconds plus transport for a healthy remote change. Use independent per-host deadlines around 3 seconds, two concurrent remote reads for this roster, one in flight per host. Back off failing hosts to 40, 80, then 120 seconds. Wake and network recovery permit one early retry. Never prevent sleep.
- **Fresh for less than 60 seconds from successful owner computation or full revalidation.** Unlike SASE’s local 25-second chip threshold, this accommodates two periodic stages. Include age at the gateway and elapsed time since receipt. Expire conservatively across sleep, restarts and clock jumps. A re-served cache entry, file mtime or successful HTTP response alone cannot renew the reading. Use local monotonic time between observations and wall-clock deadlines for resume. Invalid or unexplained future timestamps mean unknown.
- **Downgrade immediately** on a failed fetch, stale worker fallback, token mismatch (`scan_current: false`) or expired override with no replacement. The existing 120-second display rescan throttle in `_machine_capacity.py` is process-local and can temporarily return old records during churn. A long-lived producer must retain the stale flag, retry when eligible or when a fresh shared scan appears, and measure how often this happens. Never use repeated CLI starts to defeat the throttle. A freshly invalid report is blocked even if an older valid one exists. If accounting is unavailable, show `?`. Quarantine or identity mismatch clears the prior values.
- **After five minutes**, remove last-known numbers from the UI entirely. Stale and expiry transitions must fire even if the collector dies and there are no more events. Set a single next-deadline timer, reevaluate at wake, focus and menu open, and ignore redundant visual updates.
- **Watch the parent directory**, debounce 200 ms, then reopen the named file. Atomic replacement changes the inode. Reattach if the directory is recreated and allow a slow recovery check if watching fails. Reuse Bob’s minute ticker in Obsidian for recovery. Suspend hidden-window work and catch up on visibility. In Swift use a dispatch source or the existing file-event pattern. Cancel tasks, file descriptors, observers and timers on disable, unload or executable change. See [Node’s watcher caveats](https://nodejs.org/api/fs.html#caveats) and [Apple’s energy guidance](https://developer.apple.com/library/archive/documentation/Performance/Conceptual/power_efficiency_guidelines_osx/Timers.html).
- Keep the opt-in publisher separate from UI visibility so either UI works alone. Run the remote collector only on display hosts that need it. If both views are off, disable the collection role there. Do not make a Mac that serves no other viewer run a gateway solely to show its own local number.

## Alternatives and the decision to ship

**First prove one remote round trip.** The uncertainty is the continuous cost and enrollment burden of getting correct remote numbers. Before polishing both clients, compare a local Mac sample and one server sample against each owner’s `sase agent load -j`. Change an override in a fixture and simulate an offline peer. If only on-demand remote queries meet the budget, keep the always-visible local reading and offer explicitly dated remote details as an interim mode. Label that as partial delivery.

| Approach | Benefit | Why I would pass or defer |
|---|---|---|
| SSH and run the exact CLI on every refresh | Quick parity experiment | Slow cold starts, large private reports, shell and reachability issues, duplicated across apps. |
| Reuse fleet row counts or Bob agent notes | No new endpoint | Wrong unit, wrong population, missing overrides and stale notes. |
| Independent gateway requests from Swift and JavaScript | Less controller plumbing | Duplicates authorization, retries and work. Obsidian’s pairing store is private to that app. |
| Push via a permanent stream or new broker | Faster changes in ideal conditions | More lifecycle and recovery code for three small records. Consider only if a measured 20-second cadence misses real decisions. |
| Small SASE aggregate plus local Bob read | Matching owner and display values and no background vault activity | Requires an additive gateway and worker change, enrollment and a warm publisher. Measure the new resident memory cost. |

### Verification that would change my recommendation

1. **Correctness.** Run shared synthetic fixtures across Rust, SASE, Bob, JS and Swift for idle, fractional and shared claims, zero-weight monitors, queued/held work, over-limit, override expiry, invalid accounting, old schema, a still-current old scan and a fresh-looking stale scan. Assert fractions, reasons and spoken text. Simulate clock skew, transport replay, reassigned aliases, repeated failures, recovery and two clients with one collector. Ensure no calls on the capture typing path and no vault access.
2. **Design.** Test a narrow Obsidian window with the walker overlay, all counts, conflicts and long labels. Test one, three and seven machines, dark and light modes, high contrast, zoom and keyboard access. On the Mac test a crowded and notched display, selected and inactive states, VoiceOver, Reduce Motion and both backing scales during a pulse with both badges. Ask Bryan which host can fit two units and which has old data after a two-second glance. If the letters fail, test `At`, `Ap`, `M` or full names in Obsidian before adding colors.
3. **Resource use.** Compare disabled, Mac only, Obsidian only and both in repeated 30-minute idle, active and disconnected runs on Bryan’s laptop. Measure whole-feature CPU, memory, wakeups, network bytes, child launches and existing capture p95 signposts, including the SASE proc and worker. Target under 1% of one core on average when idle, under 5 MiB extra per UI, no capture p95 regression beyond 5%, no increased remote requests with both views, and no more than one ordinary read per remote per cycle. Flag an extra resident process footprint above 100 MiB for redesign before default enablement. If expensive, remove model enrichment, share a warm SASE process where safe, then reduce unchanged reads. Never replace measured units with estimates.
4. **Rollout.** Start opt-in. Land the owner contract and version-compatible fleet support before Bob’s local report, then the Obsidian and Mac readers. Check plugins with their fragment build and unit tests. Future Swift work must pass the Mac repository’s portable checks and both monitored macOS CI checks before landing and after push. Old Bob or disabled capacity should leave today’s UI usable. Provide independent switches for the display and collector.

## Recommended solution

Ship **`T5/8 P5/5 M1/2` beside the existing Bob icon and at the end of Bob’s Obsidian status items**, with full names and exact details one click away. Have each SASE owner publish a compact verified snapshot, collect once on the viewing host over authenticated fleet reads, and let `bob capacity` supply the same ordered, time-bounded rows to both clients. Prove that one remote reading stays correct, affordable and visibly stale on failure before making the feature a daily fixture.
