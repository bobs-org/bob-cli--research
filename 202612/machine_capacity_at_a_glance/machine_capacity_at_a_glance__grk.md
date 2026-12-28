# Machine capacity in Obsidian and the Mac menu bar

**Question.** How should Bryan see the current agent capacity of every configured machine (`mac`, `apollo`, `athena`) in Obsidian and in the Mac menu bar, so he can choose where a Bob agent runs, without spending the MacBook's scarce CPU on the measurement?

**Recommendation.** Show SASE runner capacity, the same budget `sase agent load` and the TUI already use, as a quiet free-count for each `agents.machines` row. Measure it on the machine that admits the work, publish a small postcard, and let both screens watch one file. Put a sibling status item next to the Bob Mac Capture glyph, a trailing Obsidian status-bar item to the right of the walker footer, and the same token on the capture MACHINE menu, which is where the choice is actually made.

This is a good idea. The TUI already draws `⌂athena cap 5/8` and then says, in the tooltip, that remote capacity is not shown. The missing piece is that remote number, at the moment Bryan writes `sase @apollo` or picks a row in the MACHINE menu. It is a display of an admission budget he already has. It should not become a second accountant, a CPU meter, or an automatic router.

## What capacity means here

The linked task `dev-36` stated the goal this replacement kept: make each machine's capacity obvious, so choosing a machine for a `sase` block and an `#agent` tag is easier. The replacement dropped that Goals section and left the surfaces (Obsidian footer, Mac menu bar). The goal still governs. "Capacity" in this system is runner admission weight, not host resources.

SASE already defines it.

- `max_running_agents` is the cap (default 10). A default worker charges `1.0`. Some monitors charge the starter's weight, some charge `0`, and queued or not-yet-started work charges nothing.
- `sase agent load` prints the authoritative report: occupied units against the effective limit, a verdict, and who holds the weight. `sase agent load -j` is the stable JSON. Display reads reuse the scan cache and do not take `runner_slots.lock`.
- The verdict in `src/sase/core/runner_slots/_capacity_view_text.py` is the policy clients must not reinvent:
  - `unknown` when holder accounting is unavailable
  - `blocked` when accounting is invalid (the occupied figure is a known subtotal, never free capacity)
  - `over` when occupied is past the limit (nothing new starts until load drops)
  - `full` when free is about `0`
  - `tight` when `0 < free < 1` (a default-weight agent would queue)
  - `ok` otherwise, and the number of default-weight agents that fit is `floor(free)`
- A stale report is older than 25 seconds (`CAPACITY_REPORT_STALE_AFTER_SECONDS`). Display rescans are limited to one every 120 seconds. The TUI feed re-reads the cache every 10 seconds in-process.

A machine can read `ok` while its CPU is busy, and `full` while its CPU is idle. A load-average gauge would answer a different question and would sometimes send a task to a machine that will only queue it.

## Is this a good idea?

Yes, with the scope held to that budget.

Bryan already chooses a machine explicitly. `decisions:machine-owns-agent-request` (partly superseded by `decisions:machine-is-known-by-its-row`) makes the direct `sase @<machine>` opener the owner. An absent name uses `agents.writer`. An unknown name is still written by the default, so only one host records the refusal. Two machines must not both claim one task. The menu exists so he can pick: with two or more `agents.machines`, `bob capture-complete` opens the MACHINE menu, default first, then config order (`docs/capture.md`). Today those rows carry a label and a one-letter key, and no capacity.

The TUI chip is the local half of the same idea (`src/sase/ace/tui/widgets/agent_load_indicator.py`). Its tooltip ends with "This chip is this machine's capacity; remote capacity is not shown." Obsidian and the menu bar are where he is when he is not in that TUI. Showing the three numbers there closes a real gap.

It is a bad idea if it grows into any of these:

- Measuring CPU, RAM, or load average and calling that capacity.
- Auto-selecting the emptiest machine, or moving the MACHINE menu cursor off the default. Return on an untouched menu writes the default on purpose.
- Refusing a launch because the postcard looks full. The target's admission gate remains the authority. A 30-second-old postcard can be wrong; a queued agent on the machine he named is the safe failure.
- Polling `sase agent load`, SSH, or `bob` from Obsidian or from a Hammerspoon timer.

The MacBook constraint is real for process startup and for SSH, and it is not a reason to make the admission scan faster. That scan is already cache-backed. The Mac should read a few hundred bytes, on a human timescale.

## What the three repos already do

### sase

Capacity accounting, the verdict, the TUI chip, and `sase agent load` all live here. The chip's text is `⌂<machine> cap <occupied>/<limit>`, colored by free percent, with `*` for an override, `⟳` plus age when stale, `!` when accounting is invalid, and `▲` when over limit. Compact density drops the machine name and keeps `cap`.

Remote machines are a different subsystem. `sase machine` enrolls a viewer-local alias against a fleet gateway (`docs/reference/integrations/remote-dispatch.md`). The gateway is loopback `sase_gateway` on port 7629, exposed over the tailnet, and the `gateway` service proc is disabled until a machine enables it. `sase machine status` is an authenticated hello. It does not return capacity. The same process also serves the mobile gateway (`/api/v1/...`) that Obsidian uses, with a per-device pairing token, to answer gates. That token is for gates, not for a menu-bar poll.

`get_local_machine_name()` is the SASE owner name, else a valid selector, else the OS node name. Bob's row name can differ from the hostname: the Mac row is `mac` with `hosts` listing the slug form of `Kellys-MacBook-Pro.local` (`docs/agents.md`). `decisions:machine-is-known-by-its-row` says Bob compares and stamps the row name. A postcard tagged with the SASE name still has to join through that rule.

### bob-cli

`agents.machines` is the catalog Bryan dispatches to: `name`, `label`, `color`, optional `hosts`, `key`, and `gateway_url`. `agents.writer` is the default. The example rows are athena (blue, key `t`), apollo (orange, key `p`), and mac (green). The MACHINE menu is:

```text
MACHINE
▸ athena  default · home server  t
  apollo  rendezvous server      p
Where should this run? · ⏎ default · ⌫ keep %o:agent
```

One letter picks a row. The configured `key` wins; otherwise the first letter of the name that no other name contains. There is no menu unless at least two machines are configured.

`decisions:mac-capture-is-a-thin-client` says bob-cli is the only implementation of capture grammar, completion, preview, and vault writes. The app spawns `bob` and renders what comes back. New capture behavior lands in bob-cli and `docs/capture.md` first. JSON grows additively; the app uses `decodeIfPresent` and rejects an unexpected `schema_version`.

### sase-bob

`sase bob` is the intake bridge. It reads `bob agents requests` (schema 3 or 4), including `machine` and the envelope `machines`, and it refuses `%dispatch` inside a Bob recipe (`write %sase:<machine> instead`). Dispatch counts in `sase bob dispatch` are ledger states, not runner weight. sase-bob has no capacity view and should not gain one in this feature. A later refusal line ("apollo is full") would be a different task, and it would still have to lose to a fresh admission check on the target.

### The two screens

Obsidian's status bar is fixed and right-anchored (`plugins/bob-ledger-tools/src/122-walker-footer-host.js`). The walker footer is one contextual panel for the active bracket family (`s` / `t` / `w` / `a` / `n` / `b`). It sheds from the end when the bar is narrow. It is the wrong slot for a number that must stay visible in every walk, including when no walk is selected.

The agents status bar (`244d-plugin-agents-status-bar.js`) is a different fact: non-zero delegation counts from Agent Note frontmatter. It hides at zero, defaults off, and does no polling and no subprocesses. Capacity should not be folded into that chip. A healthy machine at `0` occupied is useful; a delegation count of zero is not.

Bob Mac Capture owns one square status item: the bullet glyph, a snooze beacon, and a conflict badge (`StatusItemController`, `StatusItemGlyph.swift`). Conflicts poll `bob` every 60 seconds (`ConflictStatus.pollInterval`). The Hammerspoon Pomodoro item is a separate status item and is not the capture icon (`glossary:mac-menu-bar-pomodoro-indicator`). macOS will not keep a Hammerspoon item next to another app's icon. A second `NSStatusItem` created by Bob Mac Capture will.

## Critique of the sketch

The sketch is right about the two places and about staying concise. Three adjustments to the sketch itself:

1. **"Far right of the footer" should be a sibling of the footer, not a cell inside it.** The footer explains the active walk and is allowed to shed. Capacity is ambient. The status bar is already right-anchored, so the last status-bar item is the far-right edge of the screen. `flex-shrink: 0` keeps the capacity item whole while the walker footer gives up words.

2. **"Near the capture icon" should be a second item owned by the same app, not text on the glyph.** The glyph is a template image with two badges that already mean "bob is unresolved", "a snoozed task is ready", and "sync needs an answer". Painting `ath5 apo6 mac2` onto that image mixes capture health with admission weight, and it forces the square item to grow. A sibling item sits beside it, has its own menu, and can be tested the way `StatusItemPresentation` is tested, without a live `NSStatusItem`.

3. **The Mac does not need a faster scan.** He asked whether the MacBook's limits mean the feature must be as fast as possible, and allowed that he might be wrong. The measurement is already cheap on the machine that owns it. What would be expensive is starting `sase` or SSH from the Mac every few seconds. Both UIs should do what the agents status bar already committed to: paint from local state, with no timer subprocess. Freshness of about 30 seconds matches a human choice. The Pomodoro item's 60-second poll, and the conflict item's 60-second `bob` poll, are the existing cadence. Capacity should not add a third periodic spawn.

A fourth surface is worth adding even though the sketch did not name it. The MACHINE menu is the decision. The footer and the menu bar are memory aids. The same token belongs on each MACHINE row, read inside the `bob capture-complete` process that is already running. No extra process, no network.

## Adjustments to the requirements

These are deliberate changes to the ask. Each one is load-bearing.

| Ask | Adjustment | Why |
| --- | --- | --- |
| Show capacity | Show runner admission weight, using the existing verdict. Never CPU, RAM, or load average. | That is the quantity that decides whether `sase @apollo` starts or queues. |
| Footer, far right | A new status-bar item at the trailing edge, outside the walker footer. | The footer is one walk family and sheds under pressure. |
| Menu bar, near the capture icon | A second status item created by Bob Mac Capture, immediately after the glyph item. | Same-app items stay together. The glyph already has a meaning. |
| Full information, concise | Three layers: glance, tooltip, menu. The glance is the free count only. | Occupied/limit, the verdict sentence, the queue head, and the top holders fit a menu. They do not fit a menu-bar title. |
| As fast as possible on the Mac | The Mac reads a file. Peers are fetched by one zero-weight sase proc about every 30 seconds. | Admission is already cached. Process startup is the cost. |
| sase and bob-cli integration | sase measures and fetches. bob-cli joins `agents.machines` and is the only schema the clients parse. The app and the plugin only paint. | Matches the thin-client decision and keeps one verdict implementation. |
| (not asked) MACHINE menu | Add a trailing token on each row. Leave the default cursor where it is. | This is the moment of choice. Moving the cursor would change what Return does. |
| (not asked) stale peers | A missing, stale, or failed peer renders as an em dash, never as a free number. | A dead machine must not look like a good place to send work. |
| (not asked) enrollment | Remote numbers come from the fleet gateway. No SSH fallback. | SSH from the Mac is the cost this design exists to avoid. An unenrolled machine stays dashed and the menu says it is not enrolled. |
| Display only | The postcard never admits, refuses, or reroutes a launch. | `decisions:machine-owns-agent-request`. The target queue is the real answer. |

## Recommended design

### Three layers of information

The glance answers one question: how many default-weight agents fit on each configured machine right now?

Order matches the MACHINE menu, so the eye learns it once: `agents.writer` first, then the rest in config order. For the documented config that is athena, apollo, mac. Stems are the first three letters of the row name (`ath`, `apo`, `mac`). The one-letter `key` stays the capture accelerator. It is the wrong token for a glance, because `t` and `p` are cryptic outside the menu.

```text
ath 5   apo 6   mac <1
```

The local machine's stem carries a small underline (or a one-pixel dot) so "this Mac" is visible without a word. Counts use tabular figures.

Tone changes the count, not the stem. Healthy numbers stay in the ordinary menu-bar foreground. A rainbow on three healthy machines looks like an alarm, and the TUI's ten-bucket free-percent palette is the wrong transfer: that chip has no room for a word, and this one does. The stem uses the machine color Bob already configures (`blue`, `orange`, `green` in the example), the same hue the agent chip uses for `@apollo`. Attention color is reserved for the count:

| Tone | Glance count | Count color |
| --- | --- | --- |
| `ok`, `floor(free) >= 1` | `floor(free)` | ordinary foreground |
| `tight` (`0 < free < 1`) | `<1` | amber |
| `full` | `0` | warm, steady, not flashing |
| `over` | `▲` | the exhausted color, with the tooltip saying how far over |
| `blocked` | `!` | the fault color |
| `unknown`, stale, unreachable, not enrolled | `–` | the whole cluster at reduced opacity |

Nothing flashes. The Pomodoro item flashes when a session is overdue. The conflict badge already owns "needs an answer". Capacity is a gauge.

The tooltip is one sentence, also the accessibility label:

```text
Agent capacity. Athena, 5 free of 8. Apollo, 6 free of 8.
Mac, less than 1 free of 3, a default agent would queue.
Oldest reading 12 seconds ago. Not CPU.
```

The menu (Mac) and the popover (Obsidian) are the full picture, one block per machine, same order. A colored swatch, the full name, the label, then `occupied of limit`. The verdict title from the postcard is the subtitle, omitted when the tone is `ok` and nothing is queued, because the numbers already say that. When something is queued, the subtitle names the count and the head blocker. Up to three holders follow (`name` and weight), then an age. The local row ends with "this Mac". A dim footer line says the reading is agent slots, not CPU. One **Refresh** row asks the fetcher to pull now. That spawn is user-initiated.

```text
Agent capacity

● athena   home server     3 of 8 · 5 free
● apollo   rendezvous      2 of 8 · 6 free
    1 still queued · #2 bob-cli-19n.plan: waiting on capacity
● mac      MacBook         2.6 of 3 · <1 free     this Mac
    0.4 unit free — a default-weight agent would queue
    updated 4s ago

Not CPU.  Refresh
```

A queued agent holds no weight, so "5 free" can be true while someone is waiting. The glance stays the free count. The menu carries the queue. Mixing them into `5+` on the glance makes the number ambiguous.

With fewer than two configured machines there is nothing to compare. Hide the item, the same gate the MACHINE menu uses. Mobile Obsidian hides it and does no I/O.

### Postcard and fleet file

sase writes the postcard as a projection of `MachineCapacityReport` plus `capacity_view`, at the moment the scan cache is already being written. No second walk of agent artifacts. The verdict function stays the only place that turns numbers into `ok` / `tight` / `full` / `over` / `blocked` / `unknown`.

One machine:

```json
{
  "schema_version": 1,
  "machine": "apollo",
  "computed_at": 1766950000,
  "scan_current": true,
  "accounting_valid": true,
  "accounting_available": true,
  "effective_limit": 8,
  "occupied_capacity": 2,
  "free": 6,
  "over_limit": false,
  "tone": "ok",
  "verdict_title": "6 units free — room for 6 more default-weight agents",
  "verdict_detail": null,
  "queued_count": 0,
  "queue_head": null,
  "holders": [{"name": "bob-cli-4a", "weight": 1}],
  "holders_omitted": 0,
  "override_active": false
}
```

When `tone` is `blocked` or `unknown`, `free` is `null`. Clients paint the tone they are given. They do not recompute free from occupied and limit, because an invalid snapshot's occupied value is a subtotal.

The Mac-side fetcher writes one fleet file, atomically, mode `0600`, under the sase home (the scan cache already lives there as `runner_slots.scan.json`):

```json
{
  "schema_version": 1,
  "generated_at": 1766950030,
  "entries": [
    {"postcard": { }, "enrolled": true, "fetch": "ok", "age_seconds": 4}
  ]
}
```

`fetch` is `ok`, `stale`, `unreachable`, or `not_enrolled`. The fetcher is a zero-weight service proc on the Mac. Every 30 seconds it copies the local postcard in-process and GETs each enrolled peer's postcard from the fleet gateway, 2-second timeout, peers in parallel, one failure isolated from the others. It uses the enrollment credentials sase already stores. It does not SSH. It does not run on apollo or athena for this feature: those machines only measure themselves, which their admission scan already does. The Mac does not need its own gateway just to publish; the servers do, because the Mac is the reader.

A peer is `stale` after 45 seconds and stays dashed. It is not dropped after three minutes. Dropping it would look like the machine was removed from config. Local data can be newer than a peer. The tooltip's age is the oldest entry.

`bob agents capacity -f json` is the client contract. It reads the fleet file and joins `agents.machines` with the hostname rule in `decisions:machine-is-known-by-its-row`, so a postcard named `kellys-macbook-pro-local` attaches to the `mac` row. The command adds `label`, `color`, `key`, `is_default`, `is_local`, and menu order. It does not hit the network and it does not rescan. Unmatched postcards appear in the CLI output as unrecognized and do not grow a fourth glance chip. A configured row with no postcard is `not_enrolled` or `unknown`, dashed.

The fetcher refreshes display metadata by running that command when the bob config file changes, and it writes the joined document the UIs watch. Number updates rewrite the joined document from the cached metadata plus the new postcards, without spawning `bob` every tick. One short `bob` spawn on config change is enough. If `bob` is missing, the UIs still paint names and numbers from the fleet file and leave color off.

Obsidian and Bob Mac Capture watch the joined file with a file monitor. They do not call `bob` or `sase` on a timer. **Refresh** may ask the fetcher to run once.

The fleet GET is a new authenticated read on the existing fleet API, returning that machine's postcard only. It does not go on the mobile gateway. Obsidian's pairing token stays for gate answers (`docs/reference/plugins/agent-chips.md`). Putting capacity on `/api/v1/notifications` would mix a phone session with a menu-bar poll.

Until a machine is enrolled, its chip is an em dash and the menu says "not enrolled — capacity stays on that machine." That is the v1 failure state, not a secret SSH path.

### Obsidian

`bob-ledger-tools` gains one desktop-only status-bar item. It is appended so it sits at the far right of the right-anchored bar, after the walker footer. It does not participate in the footer's shed order. If the window is so narrow that the item itself cannot fit, it collapses to the three counts (`5  6  <1`) and keeps the tooltip. It paints from the joined file, skips unchanged frames the way the agents status bar skips on `paintKey`, and is visible when every machine is healthy.

Click opens a small popover with the menu content above. It does not open a note, start a walk, or write the vault.

The item is on whenever two or more machines are configured. That is the opposite default from the delegation chip, which hides at zero and defaults off. Hiding a full set of healthy machines would hide the answer.

### Mac menu bar

Bob Mac Capture creates a second `NSStatusItem` with a variable length, after the square glyph item, so the system keeps them together. Presentation is a pure value, tested without AppKit, in the same style as `StatusItemPresentation` / `StatusItemFrame`. A custom view draws the stems and counts so the machine color and the tone color survive light and dark menu bars. Template-image titles cannot carry those two colors.

The item's menu is the full picture above. The capture item's menu stays about capture, resolution, and conflicts. One optional dim line at the bottom of the capture menu may repeat the glance for people who open the wrong item. It does not duplicate the holder list.

The app reads the joined file on launch, on wake, and whenever the file changes. It does not add a poll beside the 60-second conflict poll. If the file is missing, every configured machine the app last learned about renders dashed, and the tooltip says the capacity feed is stopped. The app does not spawn `sase` to heal that.

### MACHINE menu

`bob capture-complete` already has the machines in memory. It attaches the joined token while building the `sase_machine` rows. The row gains a trailing column and nothing else:

```text
MACHINE
▸ athena  default · home server  t   5 free
  apollo  rendezvous server      p   6 free
  mac     MacBook                m   tight
Where should this run? · ⏎ default · ⌫ keep %o:agent
```

`tight`, `full`, `over`, `blocked`, and `stale` use those words. `ok` uses `<n> free`. A null free value never prints a number. The preselected row stays the default. Return still writes the default. An older app that does not know the field ignores it (`decodeIfPresent`). A schema version other than the one the app expects is still rejected, per the thin-client decision.

The Agent stage on the Task Card lists machines only if it already does. Workers should look before adding a third paint. If it has a machine list, it uses this same token. If it does not, leave it alone.

### Who owns which change

| Repo | Owns |
| --- | --- |
| sase | Postcard projection, verdict reuse, fleet GET, Mac fetcher proc, fleet file. Docs for the new read and the proc. |
| sase-core | Only if the postcard or the GET cannot be a projection over the existing snapshot. Prefer a Python projection over the report sase already builds. Do not fork the accountant. |
| bob-cli | `bob agents capacity` join, MACHINE menu column, additive complete JSON, `docs/capture.md` and `docs/agents.md`. |
| bob-plugins | The status-bar item and popover in `bob-ledger-tools`. No subprocess on the timer. No vault writes. |
| bob-mac-capture | The sibling status item, its view, menu, file watch, and unit tests. macOS CI before and after land. |
| sase-bob | Nothing in this feature. |

Bob config and SASE's local machine name stay two catalogs joined at read time. Do not copy `agents.machines` into sase config, and do not copy runner limits into bob config.

### Performance budget

On apollo and athena, the extra work is serializing a postcard beside a scan that admission already runs, plus answering a fleet GET from the Mac twice a minute. That GET returns the postcard, not a rescan. The 120-second display rescan limit still applies.

On the Mac, steady state is a file-watch wake in two already-running GUI processes, and one sase proc that does a local memory copy plus two timed-out HTTPS calls every 30 seconds. The proc's queue weight is `0`, the same idea as a wait monitor that must not occupy a slot on the machine this feature is trying to spare. `bob` starts only when `~/.config/bob/config.yml` changes.

Obsidian must not grow a `setInterval` that spawns `bob`. The menu bar must not grow a second `pollTask` that spawns `bob`. Those are the regressions to test for.

### Failure behavior

- Invalid accounting: `!`, tooltip uses the verdict title, never a free count.
- Over limit: `▲`, menu includes the over-budget sentence. No new work is implied to fit.
- One peer times out: that cluster dashes; the others keep their last good reading until it too is 45 seconds old.
- Fetcher not running: all clusters dash after the file's `generated_at` is 45 seconds old; tooltip says the feed is stopped.
- Clock skew: age is computed from `computed_at` against the fetcher's clock when the GET returns, stored in the fleet file, so the GUI does not need the peer's clock.
- Override in force: the menu names it. The glance does not grow an asterisk unless the limit the number was divided by is the override. The occupied/limit line in the menu is enough.

### What not to build

- A Hammerspoon indicator. It will not stay next to the capture icon, and it would shell out.
- Capacity painted on the bullet glyph, the snooze beacon, or the conflict badge.
- A walker-footer slot, or a new bracket family.
- Vault files, git commits, or note-queue records of the postcard. A 30-second write would fight vault sync.
- SSH, `sase agent load` over SSH, or Tailscale SSH from the GUI.
- Reusing the Obsidian gateway pairing token for this poll.
- Auto-routing, cursor changes in the MACHINE menu, or a dispatch refusal based on the postcard.
- A live holder list in the glance.

### Slices for the planner

Workers need these constraints in the plan. Cite `decisions:mac-capture-is-a-thin-client`, `decisions:machine-owns-agent-request`, and `decisions:machine-is-known-by-its-row`. Bob-cli ships on the daily release train: no hand-edited `Cargo.toml` version and no `CHANGELOG.md`. A JSON contract addition is additive; a break would be marked `!`, and this design is additive. Read `sase/memory/docs.md` before editing `docs/` or user-facing help. Read `sase/memory/cli_rules.md` before adding `bob agents capacity`. Mac phases compile Swift, run `Scripts/macos-ci-check` before landing and `Scripts/macos-ci-check --landed` after push, both through the monitor flow. On a host without Xcode, `just portable-check` is the local gate and macOS CI still runs the tests.

1. **Postcard.** Project the existing report and verdict into the JSON above whenever the scan cache is written. Unit tests next to the capacity view tests. `sase agent load -j` stays the full report; the postcard is a new small document, not a replacement.
2. **Fleet GET and fetcher.** Authenticated read of the local postcard. Zero-weight Mac proc, 30-second interval, 2-second timeout, atomic fleet file, per-peer failure. Docs in the remote-dispatch page and the machine CLI page.
3. **bob join and MACHINE column.** `bob agents capacity -f json` with the hostname join. Capture-complete trailing column. Tests that a `blocked` postcard cannot render as free, and that Return still selects the default.
4. **Obsidian item.** Trailing status-bar item, file watch, popover, hidden below two machines, hidden on mobile, no subprocess. The walker footer's shed behavior stays covered by its existing tests.
5. **Mac item.** Second status item, pure presentation tests, file watch, menu. Do not extend `StatusItemController`'s glyph states.

Slice 1 is useful alone only as a local chip. The feature is not done until configured remote machines show a number or an honest dash. Shipping the Mac item against local data only, with remotes omitted, would look finished and would miss the goal.

## How Bryan checks

- With two or more machines configured, the Obsidian status bar's rightmost item reads `ath 5  apo 6  mac 2` (real numbers), stems in the configured colors, the Mac stem marked as local. The walker footer still sheds on a narrow window, and this item does not.
- The menu-bar item sits beside the Bob glyph. Its tooltip is the sentence above. Its menu shows occupied/limit, a verdict when the machine is tight or queued, and "Not CPU."
- Filling a machine until free drops below 1 changes that count to `<1` in amber. An invalid or stopped feed turns that cluster into `–` and does not show a free number.
- In capture, `%sase:` still opens the MACHINE menu with the default row selected. Each row has a trailing `5 free` or `tight` / `stale`. Return still writes the default machine.
- On the Mac, sampling the process list during a quiet minute shows no new periodic `bob` or `sase agent load` from Obsidian or from Bob Mac Capture. The fetcher's own HTTPS calls are the only steady network.

## Sources

- sase `src/sase/ace/tui/widgets/agent_load_indicator.py` — local chip, remote-capacity note, glyphs.
- sase `src/sase/core/runner_slots/_capacity_view.py` — tones, 25-second stale mark, view model.
- sase `src/sase/core/runner_slots/_capacity_view_text.py` — verdict thresholds.
- sase `src/sase/core/runner_slots/_machine_capacity.py` — report, 120-second display rescan, no admission lock.
- sase `src/sase/core/runner_slots/_scan_cache.py` — host-wide scan cache; the TUI feed re-reads it every 10 seconds.
- sase `src/sase/ace/tui/actions/event_refresh/_auto_refresh_capacity_signatures.py` — `CAPACITY_REPORT_POLL_SECONDS = 10`.
- sase `docs/reference/cli/agent.md` — `sase agent load`.
- sase `docs/reference/integrations/remote-dispatch.md` — fleet gateway, disabled until enabled.
- sase `docs/reference/cli/machine.md` — `sase machine status` is a hello.
- sase `src/sase/core/local_machine.py`, `src/sase/config/_owner.py` — local machine label.
- bob-cli `docs/agents.md` — `agents.machines`, hostname slug, writer pin.
- bob-cli `docs/capture.md` — MACHINE menu order, keys, default Return.
- bob-cli `docs/reference/plugins/agent-chips.md` — mobile gateway pairing, not a capacity API.
- bob-cli `decisions:mac-capture-is-a-thin-client`, `decisions:machine-owns-agent-request`, `decisions:machine-is-known-by-its-row`.
- bob-plugins `plugins/bob-ledger-tools/src/122-walker-footer-host.js` — right-anchored status bar, shed order.
- bob-plugins `plugins/bob-ledger-tools/src/244d-plugin-agents-status-bar.js` — delegation counts, zero subprocesses.
- bob-mac-capture `Sources/BobMacCapture/StatusItemController.swift`, `StatusItemGlyph.swift`.
- bob-mac-capture `Sources/CaptureCore/ConflictStatus.swift` — 60-second poll.
- sase-bob `README.md`, `docs/commands.md` — dispatch reads requests; `%dispatch` is refused in Bob recipes.
- glossary `mac-menu-bar-pomodoro-indicator` — Hammerspoon item, separate from Bob Mac Capture.
- Bead `dev-36` Bob Task Goals, superseded by `bob-cli-19n` with the same goal.
