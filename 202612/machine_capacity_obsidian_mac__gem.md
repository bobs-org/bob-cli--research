# Live Machine Capacity in Obsidian and the Mac Menu Bar

**Bead:** `bob-cli-19n` (supersedes `dev-36`)  
**Scope:** Architecture, cross-repo integration (`sase-core`, `sase`, `sase-bob`, `bob-cli`, `bob-plugins`, `bob-mac-capture`), performance engineering for an 8 GB M1 MacBook, and visual/interaction design for showing live runner capacity across configured machines (`athena`, `apollo`, `mac`).

---

## Executive Summary

Showing live per-machine SASE runner capacity in Obsidian's footer and the macOS menu bar is a **strong, high-leverage idea**, provided we make **three structural adjustments** to the initial framing:

1. **Serve capacity natively from Rust `sase_gateway`, never via Python `sase` subprocesses or Git vault-sync.** A live benchmark on `apollo` measured `sase agent load -j` at **8.62 s wall / 2.08 s CPU** per call, whereas every building block of runner-capacity accounting (`runner_capacity_snapshot`, `get_runner_limit_override`, `agent_hold`, `HostOwnerLivenessObserver`, `query_agent_artifact_index`) already exists in pure Rust inside `sase-core`, and `sase_gateway` is already running 24/7 behind Tailscale HTTPS on all three machines (`athena`, `apollo`, `mac`). Adding a native `GET /api/v1/capacity` endpoint with `ETag` / `304 Not Modified` drops server cost to **< 2 ms** and MacBook polling overhead to **< 0.05% CPU** with zero extra daemons or vault churn.
2. **Use two-tier progressive disclosure and separate *machine identity* from *load pressure*.** Cramming full load details into a notched MacBook Pro menu bar (already carrying Hammerspoon's Pomodoro countdown, Ping indicator, and Bob Mac Capture's bullet-`b`) would crowd the bar and create a color collision between Bob's machine hues (`athena` = blue, `apollo` = orange, `mac` = green) and traffic-light load hues. Instead, show **compact stacked micro-gauges** (`key used/limit` + optional `+q` queued superscript over a 2 pt machine-colored Retina fill rail; **~108 pt total for all 3 machines**) in a dedicated sibling `NSStatusItem` next to bullet-`b`, and put full operational detail (active claims, models, durations, queued blockers, temporary overrides, holds) one click away in a native dropdown/popover.
3. **Extend the same cached snapshot to the point of dispatch decision.** Ambient footer/menu-bar visibility is useful, but the exact moment Bryan chooses `@athena`, `@apollo`, or `@mac` is inside **Bob Mac Capture's `%sase:` MACHINE menu** and **Obsidian's Task Card Agent Stage**. Reading the already-warm in-memory capacity cache adds **0 ms** to capture keystrokes while putting capacity right beside the machine selector.

---

## 1. Critique of the Plan & Justified Requirement Adjustments

### Is this a good idea?

**Yes.** Bryan runs SASE agents across three heterogeneous machines with very different resource profiles (`chezmoi/home/dot_config/sase/` and `home/dot_config/bob/config.yml`):

| Machine (`agents.machines`) | Role (`label`) | Bob Hue | Effective Cap Today | Gateway URL (already configured in `bob/config.yml`) |
| --- | --- | --- | --- | --- |
| `athena` (default `agents.writer`) | home server | `blue` | `8` (`max_running_agents: 8`) | `https://athena.tail297af1.ts.net` |
| `apollo` | rendezvous server | `orange` | `5` (TUI override over config `10`) | `https://apollo.tail297af1.ts.net` |
| `mac` (`hosts: [kellys-macbook-pro-local, …]`) | MacBook | `green` | `2` (`max_running_agents: 2`, 8 GB swapping) | `https://kellys-macbook-pro.tail297af1.ts.net` |

Because Bob's dispatch routing is **strictly pinned per machine** (`decisions:machine-owns-agent-request`, `decisions:machine-is-known-by-its-row`: *"no other machine takes over: a task for a machine that is down waits"*), dispatching a `#research_swarm` or `#plan` task blindly onto a saturated `apollo` (`5/5` with 3 queued) while `athena` sits at `2/8` wastes real wall-clock time. Making cross-machine headroom effortless to read directly serves Bryan's goal of choosing the right dispatch target when arming `#agent`.

### Where the initial plan needs adjustment (4 explicit calls)

| # | Original Assumption | Critique | Recommended Adjustment |
| --- | --- | --- | --- |
| **1** | **"Express full information" inside the Mac menu bar indicator** | Full SASE capacity includes occupied weighted units (floats like `3.5/8`), effective limit, temporary override provenance, queued count, active holds, admission-blocked errors, and per-agent claims/models (`sase/docs/reference/runner-slots.md`). Putting all of that inline in a notched MacBook menu bar next to Hammerspoon Pomodoro (`■ BUILD (50m) · 🍅 12:34`) and Ping (`✓ 30/30`) would consume 200+ pt and compete visually with the Pomodoro timer. | **Split into two tiers.** Tier 1 (always visible in bar/footer): machine identity + `used/limit` + `+q` queued badge (only when `q > 0`) + visual fill rail + health/blocked/offline state. Tier 2 (click popover/dropdown): full `sase agent load` breakdown (verdict, override provenance, active claims with model/duration, queued waiters & blockers, holds, refresh). |
| **2** | **Only show capacity in ambient edges (footer + menu bar)** | Both edges sit far from the user's focal point when actually picking a machine in Capture (`%sase:`) or Obsidian's Task Card (`a` Agent Stage). | **Keep both requested ambient surfaces in v1, and expose the same warm in-memory store to point-of-decision pickers** (`BobMacCapture`'s `%sase:` MACHINE menu rows and `bob-navigation-hotkeys`'s Task Card Agent Stage via `bob-ledger-tools`'s `api.machineCapacity`) as an immediate Phase 2 (zero extra network calls, 0 ms keystroke cost). |
| **3** | **Treat MacBook performance as requiring heavy local caching/IPC machinery ("maybe I'm wrong")** | Bryan is **100% right** if capacity is fetched by spawning Python `sase agent load -j` (measured **8.62 s wall / 2.08 s CPU** on `apollo`) or syncing through Git. He is **wrong that a complex Mac-side daemon/IPC cache is needed** once `sase_gateway` serves capacity natively in Rust (< 2 ms) with `ETag` `304` and sleep/focus pausing: direct polling costs **< 0.05% CPU** and **~5 KB/min** total. | **Optimize at the right layer:** put the fast path in Rust `sase_gateway` (already running on all 3 hosts) instead of building a fragile cross-app cache file/IPC protocol on the Mac. Pause Obsidian polling while unfocused and pause Mac Capture polling while locked/asleep. |
| **4** | **Put capacity inside Bob Mac Capture's bullet-`b` icon vs. beside it** | `StatusItemGlyph.swift` gives the bullet-`b` icon a tight 18×18 pt square canvas that already hosts the capture-landed pulse, top-right amber snooze beacon, bottom-right red conflict pill, and a 10-row Capture/Refs/Settings menu. Widening that button mixes capture controls with fleet telemetry. | **Own a dedicated sibling `NSStatusItem` inside `bob-mac-capture`** (positioned immediately beside bullet-`b` with `autosaveName`). One app process, zero extra memory footprint, clean separation of bullet-`b` alerts vs. fleet capacity, and clicking the capacity item opens a dedicated Capacity popover/menu directly. |

---

## 2. Current Ecosystem Findings (Across All Six Repos)

Codebase exploration across `sase-core`, `sase`, `sase-bob`, `bob-cli`, `bob-plugins`, `bob-mac-capture`, and `chezmoi` revealed that **~80% of the required infrastructure already exists**:

1. **`sase-core` already implements all capacity math and liveness probing in pure Rust:**
   - `crates/sase_core/src/runner_capacity/snapshot.rs` (`runner_capacity_snapshot`) computes weighted `occupied_capacity`, `occupied_lanes`, `claims`, `waiters`, `accounting_valid`, and `diagnostics` deterministically.
   - `crates/sase_core/src/runner_limit_override.rs` (`get_runner_limit_override`) reads `~/.sase/max_running_agents_override.json` with lock safety and expiry pruning.
   - `crates/sase_core/src/agent_hold.rs` owns `~/.sase/agent_holds.json`.
   - `crates/sase_core/src/host_liveness.rs` (`HostOwnerLivenessObserver`) performs the exact non-zombie SASE/Python PID + claim-identity check used by admission.
   - `crates/sase_core/src/agent_scan/index/query.rs` (`query_agent_artifact_index`) queries the local SQLite artifact index; `sase_gateway/src/fleet_reads/snapshot.rs` already calls it in-process.
   - `~/.sase/runner_slots.token` (19 bytes, bumped by `notify_runner_slot_state_changed()` on every claim/release/waiter change) already provides an O(1) host-wide change signal.
   - **What is missing in `sase_gateway`:** `router.rs` currently exposes `/api/v1/health`, `/api/v1/agents`, `/api/v1/events`, notifications/actions/helpers, and `/api/fleet/v1/summary`, but **no capacity route yet** (and `FleetLogicalAgentCountsWire` only counts integer `occupied_runner_slots: u64`, not weighted `occupied_capacity`, `effective_limit`, overrides, or queued waiters).
2. **`sase_gateway` is already enabled on all three of Bryan's machines:**
   - `chezmoi/home/dot_config/sase/sase_athena.yml`, `sase_apollo.yml`, and `sase_kellys_mbp.yml` all set `service.procs.gateway.enabled: true`, proxied via Tailscale Serve (`127.0.0.1:7629` → `https://<host>.tail297af1.ts.net`).
3. **Obsidian (`bob-ledger-tools`) already pairs with every machine's gateway:**
   - `plugins/bob-ledger-tools/src/142o-agent-gateway-model.js` and `271m-plugin-agent-gateway.js` already resolve `agents.machines[].gateway_url` into `agentGatewayTargets()`, pair per machine via `POST /api/v1/session/pair/finish`, and store device-local bearer tokens in `app.loadLocalStorage("bob-ledger-tools:sase-gateway-auth:v2")` (never vault, never `data.json`).
   - `264p-task-sase-machine-pill.js` already maps Bob's 8-slot `Hue` palette (`blue`, `orange`, `green`, …) to Obsidian CSS variables.
   - **Existing Obsidian status bar layout:** `.status-bar` is a right-anchored flexbox (`122-walker-footer-host.js:154-175`). `bob-conflicts` (`order: -1`) and `bob-command-mode` (`order: -1`) sit on the far left; `bob-ledger-tools` mounts Walker Footer → Gmail pill → Keep pill → Agents delegation status bar (`.bob-agents-status`, showing `🤖 2 · ? 1 · ✓ 3` from Agent Note frontmatter); `bob-navigation-hotkeys` mounts `[[ s t w a n b ]]`. Crucially, `walkerFooterOverlayFit` subtracts every sibling status-bar item's width from viewport width, so any always-visible right-edge item must stay narrow and degrade cleanly at split-screen widths.
4. **`bob-cli` has zero HTTP/TLS dependencies and already owns machine configuration:**
   - `Cargo.toml` has no `reqwest`, `ureq`, `rustls`, or `tokio`. `docs/agents.md` explicitly establishes the boundary: `bob-cli` owns vault notes and `agents.machines` config (`src/native/config/agents.rs`: `name`, `hosts`, `label`, `color`, `key`, `gateway_url`), and *"knows nothing about the tool that launched the agent."*
   - `src/native/capture_complete/machines.rs` (`own_letter`) already computes deterministic 1-letter machine accelerators (`athena → t`, `apollo → p`, `mac → m`, honoring explicit `agents.machines[].key` when configured).
5. **`bob-mac-capture` is a thin Swift client with zero YAML parsing and zero HTTP/Keychain code today:**
   - Verified across `Sources/`: `bob-mac-capture` never reads `~/.config/bob/config.yml` directly (`decisions:mac-capture-is-a-thin-client`); it queries `bob` subprocesses on named lanes (`BobProcessClient.swift`), runs `sase lsp` directly (`SaseLspStore.swift`), and uses `ConflictStatusStore` / `WalkAttentionStore` with `NSWorkspace` wake/active observers (`decisions:hidden-walk-marks-refresh-on-show`).
6. **`sase-bob` is a 1-minute batch dispatch bridge (`bob_dispatch`), not a real-time telemetry bus:**
   - `src/bob_sase/tick.py` runs once per minute per host (plus `bob_dispatch_lane` on incoming vault syncs) and already reports its dispatch intake state (`on` / `off` / `tripped`) into SASE core via `SaseAdmission.report()` (`tick.py:390`).
7. **SASE Fleet Federation (`sase machine` / `dispatch.machines`) is not enrolled on the MacBook today:**
   - `sase_kellys_mbp.yml` has no `dispatch.machines:` block (only `sase_athena.yml` enrolls `apollo`), whereas `bob/config.yml` already configures `gateway_url` for all three machines.

---

## 3. Evaluating Integration Architectures (`sase` ↔ `sase-bob` ↔ `bob-cli` ↔ Clients)

Five credible architectures were evaluated against freshness, 8 GB MacBook cost, reliability, security, and adherence to repo boundaries (`sase/AGENTS.md` §1.3, `decisions:mac-capture-is-a-thin-client`, `decisions:rust-core-required`):

| Option | Transport / Integration Seam | Freshness | 8 GB MacBook Impact | Reliability & Failure Isolation | Verdict |
| --- | --- | --- | --- | --- | --- |
| **A. Vault/Git telemetry via `sase-bob`** | `bob_dispatch` writes `.bob/capacity/<host>.json`; `bob vault-sync` commits/pushes/pulls | **60–180 s stale** (too slow for active dispatch) | **Poor:** fires `FSEvents` + Obsidian cache + Git commits every minute; ~8.6 s Python run per tick | Pollutes Git history; lock contention with `bob vault-sync` | **Reject** |
| **B. CLI subprocess polling (`sase agent load -j` / SSH)** | Clients spawn `sase` (local) + `ssh` (remote) on timers | 10–30 s | **Severe:** measured **8.62 s wall / 2.08 s CPU** + ~90 MB RSS per Python spawn on a swapping 8 GB Mac | Fragile SSH keys from GUI apps; breaks on mobile | **Reject** |
| **C. `bob-cli` HTTP proxy (`bob agents capacity`)** | Add `reqwest`/`rustls` to `bob-cli`; clients spawn `bob` every poll | 10–15 s | **Moderate-Poor:** `fork`/`exec` + cold TLS handshakes × 3 hosts every poll (no HTTP/2 keep-alive) | Bloats `bob-cli` with networking; breaks Obsidian's existing `localStorage` tokens | **Reject as data plane** (keep `bob` for local config only) |
| **D. Local `sase_federation_worker` aggregator** | Enroll `athena`/`apollo` on `mac` via `sase machine`; clients speak Unix IPC to federation worker | 5–15 s | **Medium:** extra local worker process (300 s idle timeout) + heavy 512-row catalog snapshots | Requires new fleet enrollment on Mac; local `sase` failure hides healthy remote servers; no Obsidian Mobile path | **Reject for v1** (still add `capacity` to `/api/fleet/v1/summary` for SASE TUI!) |
| **E. Rust `sase_gateway` `GET /api/v1/capacity` + Direct Thin Clients + `bob agents machines` config** | `sase_gateway` serves Rust-computed capacity over existing Tailscale HTTPS; `bob-cli` supplies local roster JSON; Obsidian & Mac Capture poll directly with `ETag` `304` | **0–15 s** (instant on focus/click/capture) | **Negligible:** **< 2 ms** server-side, **0 Python spawns**, **< 0.05% CPU**, **0 req/min** when locked/unfocused | Per-machine timeouts & backoff; 1 down host never blocks others; reuses Obsidian's existing tokens; zero vault writes | **Recommended** |

### Why Option E is the cleanest boundary between `sase`, `sase-bob`, and `bob-cli`

- **`sase-core` + `sase` own capacity truth.** Capacity is a SASE runtime concept (`runner_capacity_snapshot`, `max_running_agents`, temporary overrides, holds, waiters). Serving it from `sase_gateway` keeps one single Rust implementation (`decisions:rust-core-required`) shared by `sase agent load`, SASE TUI, Obsidian, Bob Mac Capture, and (later) SASE Android.
- **`bob-cli` owns machine roster, naming, and visual identity.** `bob/config.yml` already defines `agents.machines[]` (`name`, `label`, `color`, `hosts`, `key`, `gateway_url`) and `agents.writer`. Adding one zero-network, zero-vault-scan subcommand **`bob agents machines -f json`** (~3 ms) lets `bob-mac-capture` stay a strict thin client (`decisions:mac-capture-is-a-thin-client`) without adding a single HTTP crate to `bob-cli`.
- **`sase-bob` needs zero hot-path changes.** Because `sase-bob` already reports its `bob_dispatch` intake status (`on` / `off` / `tripped`) into SASE core's approved-launch store on every tick (`tick.py:390`), `sase_gateway` can optionally surface that paused/tripped flag inside `/api/v1/capacity` without coupling `sase-bob` to UI polling.

---

## 4. Backend Architecture & Wire Contracts

### 4.1 Native Rust `CapacityReadService` in `sase-core` (`sase_gateway`)

Instead of calling Python via `CommandAgentHostBridge` (which would reintroduce the 8.6 s Python cold start), `sase_gateway` should compute capacity **entirely in Rust** via a new `CapacityReadService` on `GatewayState`:

1. **Fast-path cache validation (< 0.2 ms):**
   - Read the 19-byte `~/.sase/runner_slots.token` and `stat` `~/.sase/max_running_agents_override.json`, `~/.sase/agent_holds.json`, and the SASE config files (`~/.config/sase/sase.yml`, `sase_<machine>.yml`).
   - If every signature matches the cached snapshot **and** the last PID liveness probe is < 10 s old, return the cached summary + `ETag` immediately (`304 Not Modified` when `If-None-Match` matches).
2. **Cache-miss refresh (~2–8 ms, single-flight coalesced):**
   - Query active records via `sase_core::agent_scan::query_agent_artifact_index` with `include_active: true, include_recent_completed: false, include_full_history: false` (typically 0–30 rows, never scanning historical runs).
   - Probe PID liveness via `HostOwnerLivenessObserver` (already wired in `FleetReadService`).
   - Resolve `configured_limit` via `sase_core::config::merge` (with mtime cache; fallback to `DEFAULT_MAX_RUNNING_AGENTS = 10` or a startup value from `prepare_mobile_gateway_service_launch()`), overlaid by `get_runner_limit_override(&sase_home, now)`.
   - Read active holds non-mutatingly from `agent_holds.json`.
   - Call `sase_core::runner_capacity::runner_capacity_snapshot(&request)` and compute the canonical `verdict` (`ok` / `tight` / `full` / `over` / `blocked` / `unknown`, porting the 45-line `_verdict()` rules from `_capacity_view_text.py` into `sase_core::runner_capacity` so Python CLI, TUI, and gateway share one verdict function!).
   - Stamp an `ETag` hashed from the stable summary fields (excluding `computed_at_unix` so idle polls return `304 Not Modified` instead of busting cache every tick!).
3. **Authentication & Security:**
   - `GET /api/v1/capacity` MUST require the existing mobile gateway bearer token (`authenticate(&state, &headers, "/api/v1/capacity")`). Do **not** leak live workload metadata on unauthenticated `/api/v1/health`, preserving `docs/reference/integrations/mobile-gateway.md`'s owner-local threat model.
   - Add `"capacity.read"` to `/api/v1/session` capabilities and register the route in `crates/sase_gateway/src/routes/router.rs`, `contract.rs`, and `crates/sase_gateway/README.md`.
4. **Bonus Fleet Synergy:**
   - Add an optional `capacity: Option<FleetCapacitySummaryWire>` field to `FleetSummaryResponseWire` (`GET /api/fleet/v1/summary`) backed by the exact same `CapacityReadService`, giving SASE's TUI Machines tab and Launch Target picker remote capacity for free.

### 4.2 `GET /api/v1/capacity` JSON Contract (`schema_version: 1`)

- Default `GET /api/v1/capacity` returns ~320 bytes (compact summary for 15 s polling).
- `GET /api/v1/capacity?detail=true` (fetched only when Bryan opens the popover/dropdown) populates `detail` with active `claims[]`, `waiters[]`, `holds[]`, and `diagnostics[]`.

```json
{
  "schema_version": 1,
  "machine": "apollo",
  "computed_at_unix": 1798487662.25,
  "scanned_at_unix": 1798487573.11,
  "scan_current": true,
  "effective_limit": 5.0,
  "configured_limit": 10,
  "limit_override": {
    "limit": 5,
    "source": "ace",
    "created_at_unix": 1788643457.45,
    "expires_at_unix": null
  },
  "occupied_capacity": 4.0,
  "occupied_lanes": 7,
  "free_capacity": 1.0,
  "over_limit": false,
  "accounting_valid": true,
  "queued_count": 0,
  "held_count": 0,
  "verdict": {
    "tone": "ok",
    "title": "1 unit free — room for 1 more default-weight agent",
    "detail": null
  },
  "intake": {
    "mode": "on",
    "paused": false
  },
  "detail": null
}
```

### 4.3 `bob-cli` Local Config Contract (`bob agents machines -f json`)

Add an opt-in `agents_capacity` block in `~/.config/bob/config.yml` (default off, matching `agents_dash` and `agent_card.gateway_answers` so older builds ignore unknown keys cleanly):

```yaml
agents_capacity:
  enabled: true
  obsidian_status_bar: true
  mac_menu_bar: true
```

And add a fast, pure-local CLI command **`bob agents machines -f json`** (reads only `bob/config.yml`, ~3 ms, zero vault scan, zero network):

```json
{
  "ok": true,
  "schema_version": 1,
  "current_host": "mac",
  "default_machine": "athena",
  "capacity": {
    "enabled": true,
    "obsidian_status_bar": true,
    "mac_menu_bar": true
  },
  "machines": [
    {
      "name": "athena",
      "label": "home server",
      "color": "blue",
      "key": "t",
      "key_explicit": false,
      "is_default": true,
      "is_local": false,
      "gateway_url": "https://athena.tail297af1.ts.net"
    },
    {
      "name": "apollo",
      "label": "rendezvous server",
      "color": "orange",
      "key": "p",
      "key_explicit": false,
      "is_default": false,
      "is_local": false,
      "gateway_url": "https://apollo.tail297af1.ts.net"
    },
    {
      "name": "mac",
      "label": "MacBook",
      "color": "green",
      "key": "m",
      "key_explicit": false,
      "is_default": false,
      "is_local": true,
      "gateway_url": "https://kellys-macbook-pro.tail297af1.ts.net"
    }
  ]
}
```

*Tip for Bryan's `bob/config.yml`:* Because `athena` and `apollo` both start with `a`, Bob's `own_letter` rule currently derives `t` / `p` / `m`. Setting explicit `key: a` on `athena`, `key: p` on `apollo`, and `key: m` on `mac` (already supported by `src/native/config/agents.rs:483`) makes **both** the Capture `%sase:` menu and the compact capacity indicators read `a` / `p` / `m` naturally.

---

## 5. Low-Resource Performance Engineering (8 GB M1 MacBook)

### Why naive polling fails and why native conditional polling needs no Mac IPC daemon

- **Measured baseline:** `time sase agent load -j` on `apollo` = **8.622 s real, 2.079 s user, 0.188 s sys**. Spawning Python every 15 s on an 8 GB swapping M1 MacBook is completely unacceptable.
- **Target cost with Rust `sase_gateway` + `ETag` `304`:**
  - Server CPU per warm `304`: **< 0.2 ms** (stat 3 files, compare `ETag`, write 0-byte body).
  - Network traffic per client while active (3 machines × 4 req/min): **~2.5 KB/min** over local Tailscale WireGuard / loopback.
  - Client RAM delta: **< 2 MB** in Swift (`MachineCapacityStore` + 1 Retina `NSImage`), **< 1 MB** in Obsidian.
  - **No shared Mac cache daemon needed:** Unlike `ping_indicator.lua` (which needed ~1,100 lines of state-file heartbeat/handoff code to avoid running two `/sbin/ping` streams), two apps issuing tiny HTTP/2 `304` checks when focused/awake costs < 0.05% CPU and keeps Obsidian completely independent of Bob Mac Capture.

### Adaptive Refresh & Wake/Sleep Policy

| Trigger / State | Bob Mac Capture (`URLSession`) | Obsidian (`bob-ledger-tools` `requestUrl`) |
| --- | --- | --- |
| **Screen locked / display asleep / off-console** | **Paused (0 req/min)** via `NSWorkspace` sleep/lock notifications & `CGSessionCopyCurrentDictionary` | **Paused (0 req/min)** |
| **App/window unfocused or minimized** | Active (menu bar is always visible while unlocked): **15 s** with `tolerance: 3 s` for macOS timer coalescing | **Paused while unfocused** (menu bar already covers Bryan when outside Obsidian!); immediate refresh on window `focus` (throttled ≥ 3 s) |
| **Active & focused** | **15 s** parallel `TaskGroup` across all configured machines, `2.5 s` timeout, `If-None-Match` (`304`) | **15 s** parallel `requestUrl`, `2.5 s` timeout, `If-None-Match` (`304`), skip DOM write when `paintKey` unchanged |
| **User interaction bursts** | Immediate on: wake (+1.5 s Tailscale grace), opening Capacity dropdown (`?detail=true`), opening Capture panel (> 5 s stale), submitting `#agent` capture (+5 s & +15 s follow-ups) | Immediate on: `layoutReady`, window `focus`, clicking footer popover (`?detail=true`), opening Task Card Agent Stage, Agent Note `metadataCache` change (2 s debounce) |
| **Local `mac` optimization** | When `is_local == true` and loopback `http://127.0.0.1:7629` is paired/reachable, skip Tailscale TLS hop | Same paired `gateway_url` (reuses existing `bob-ledger-tools:sase-gateway-auth:v2` tokens — zero new pairing!) |
| **Single host unreachable / offline** | Per-machine independent backoff: `15s → 30s → 60s → 120s` cap; never delays healthy hosts | Same per-machine backoff |
| **HTTP `401` (revoked token) or `404` (old gateway)** | Stop rapid polling immediately (no `audit.jsonl` spam); show actionable `pair` / `upgrade` state | Same; click opens existing `AgentGatewayPairModal` on `401` |

*Optional v1.5 upgrade (only if sub-second freshness is desired later):* Add a tiny file-watcher on `~/.sase/runner_slots.token` inside `sase_gateway` that emits `CapacityChanged` on the existing `GET /api/v1/events` SSE stream. Start with adaptive `ETag` polling in v1 because it handles Wi-Fi switches, Tailscale DERP handoffs, and lid sleep with zero hung-socket edge cases.

---

## 6. Visual & Interaction Design (Intuitive, Concise, Reliable, Beautiful)

### Solving the Machine-Hue vs. Load-Pressure Color Collision

Each machine already owns a Bob identity hue (`athena` = blue, `apollo` = orange, `mac` = green). Using standard green/orange/red fill colors for load would make an idle `apollo` look strained and a full `mac` look healthy. **Separate the two visual channels strictly:**

1. **Identity channel (always constant per machine):** fixed `agents.machines` order + 1-letter key (`a`/`p`/`m` or `t`/`p`/`m`) + the **machine's configured Bob hue** on the progress rail (and machine name in Obsidian).
2. **Load/health channel (typography + fill proportion + overflow/alert cues):**
   - **Room available (`free >= 1`):** calm primary label ink (`4/8`), rail filled proportionally in the machine's Bob hue against a 20% neutral track. Never shouts; lets Pomodoro stay visual primary.
   - **Tight (`0 < free < 1`) or Full (`free == 0`):** rail 100% solid, numerals shift to **semibold**, and a crisp `+q` superscript badge appears when `queued_count > 0` (e.g., `5/5⁺²`).
   - **Over budget (`occupied > limit`) or Admission blocked (`!accounting_valid`):** numerals and rail switch to **alert red** (`#E3413B` in macOS, `var(--color-red)` in Obsidian); over-limit renders the real fraction (`6/5`) with a limit tick on the rail, and blocked renders `!4/8` so it never lies about free capacity.
   - **Stale (last refresh failed, holding recent data < 120 s):** muted secondary ink + **dashed rail** (matching `bob-conflicts`'s stale treatment).
   - **Offline / unreachable:** tertiary ink `–/–` (en-dash, matching `ping_window.lua`) + faint hollow dashed rail.
   - **Unpaired (no token yet):** tertiary ink `·/·` + lock hint in tooltip; clicking jumps straight to pairing for that machine.

### 6.1 Mac Menu Bar Design (`bob-mac-capture` Sibling `NSStatusItem`)

Placed immediately beside Bob Mac Capture's 18×18 pt bullet-`b` icon as a separate AppKit `NSStatusItem` (`autosaveName = "BobMacCaptureCapacityItem"`), drawn via CoreGraphics (`NSImage(size:flipped:)`) at native 2×/3× Retina resolution so it looks razor-sharp on Light, Dark, and Liquid Glass menu bars.

**Default layout — Stacked Micro-Capsules (~108 pt wide for all 3 machines; ~82 pt in Ultra-Compact letterless mode):**

```text
  a 4/8    p 5/5⁺²   m 0/2          ← Top line: 10pt SF Mono tabular-nums (key in machine hue,
  ████░░   ███████   ░░░░░            fraction in labelColor; ⁺² in warm amber only when queued > 0)
  (blue)   (orange)  (green)        ← Bottom line: 2.5pt rounded Retina fill rail (cornerRadius 1.25pt)
```

Why this beats pure text (`at 4/8 · ap 5/5+2 · ma 0/2`, ~195 pt) and pure bars (`[▄█▁]`, no numbers):
- Uses the **22 pt vertical height** of the macOS menu bar to pack **exact tabular fractions + queued count + proportional fill bar + accessible non-color identity** into ~108 pt — almost half the width of inline text.
- Zero horizontal jitter as digits update (`monospacedDigitSystemFont` + fixed minimum per-machine cell width).
- Adapts to macOS High Contrast / Reduce Transparency automatically; respects `agents_capacity.mac_menu_bar` and a Settings toggle (`Show machine keys` on/off for ultra-compact 82 pt mode).

**Tier 2 — Click Dropdown / Popover on the Capacity `NSStatusItem`:**

```text
┌──────────────────────────────────────────────────────────┐
│  SASE Capacity · 6 free across 3 machines        4s ago  │
├──────────────────────────────────────────────────────────┤
│  ● athena · home server                      4/8  4 free │
│    ████ ████ ████ ████ ░░░░ ░░░░ ░░░░ ░░░░               │
│    bob-cli-19n.gem   neon-xhigh   1.0   12m              │
│    sase-4k.2         opus         1.0   28m   (+1 rider) │
│    … 2 more claims                                       │
│                                                          │
│  ● apollo · rendezvous server        5/5 · 2 queued  FULL│
│    ████ ████ ████ ████ ████          override 5 (cfg 10) │
│    Queued: #1 dev-42 (needs 1.0, 0 free) · +1 more       │
│                                                          │
│  ● mac · MacBook                             0/2  2 free │
│    ░░░░ ░░░░                                             │
│    Idle — room for 2 default-weight agents               │
├──────────────────────────────────────────────────────────┤
│  Refresh Now (⌘R)   ·   Gateways & Pairing…   ·   Copy   │
└──────────────────────────────────────────────────────────┘
```

### 6.2 Obsidian Far-Right Footer Design (`bob-ledger-tools`)

Mounted via `this.addStatusBarItem()` inside `bob-ledger-tools` (`setupStatusBarItems()`), desktop-only, styled with `order: 100` so it always anchors to the **literal far-right edge of the footer** behind a subtle hairline divider — cleanly separated from vault-level Agent Note counts (`.bob-agents-status`: `🤖 2 · ? 1 · ✓ 3`) and `[[ s t w a n b ]]`.

**Responsive width tiers (protecting Walker Footer room in `walkerFooterOverlayFit`):**

- **Wide window (≥ 1100 px, ~185 px):**
  ```text
  │ athena 4/8 · apollo 5/5⁺² · mac 0/2
    ████░░       ███████        ░░░░░     ← 2px bottom fill hairline in machine hue
  ```
- **Medium / split screen (780–1099 px, ~115 px):** automatically switches labels to 1-letter machine keys (`a 4/8 · p 5/5⁺² · m 0/2`).
- **Narrow (< 780 px, ~68 px):** collapses to a single compact summary button (`●●● 6 free`, 3 machine-hue micro-dots + total free count) that opens the full popover on click.

**Interaction:**
- Clicking any machine segment opens a clean, Bob-native **Machine Capacity Modal / Popover** (dismissible with `Esc`, `q`, or `Ctrl+[` per `decisions:q-and-ctrl-bracket-mirror-esc`, pre-focused on the clicked machine if desired, with `r` to refresh and `p` to jump directly into `AgentGatewayPairModal` for any unpaired machine!).
- Uses `paintKey` diffing so unchanged 15 s ticks perform **zero DOM mutations**.

### 6.3 Point-of-Decision Bonus (Phase 2 — Zero Extra Network Cost)

- **Bob Mac Capture `%sase:` MACHINE menu:** Each row already renders `name` + `detail` (`default · home server`). Appending a trailing cached capacity pill (`4/8` / `FULL +2` / `offline`, dimmed if stale) from `MachineCapacityStore`'s in-memory snapshot costs **0 ms** on keystrokes (`decisions:capture-keystrokes-have-latency-budgets`) and tells Bryan which machine has room *while his cursor is on `%sase:`*.
- **Obsidian Task Card Agent Stage (`bob-navigation-hotkeys`):** Reads `bob-ledger-tools.api.machineCapacity.snapshot()` (pure memory read) to render the same inline `(4 free)` / `(full · 2 queued)` hint next to each machine choice.

---

## 7. Recommended Implementation Plan (Phased Across Repos)

Each phase ships independently and non-breakingly, following repo release rules (`decisions:bob-cli-releases-ride-a-daily-train`, `sase-core` ratchet, `bob-mac-capture` `Scripts/macos-ci-check`, `bob-plugins` `bob plugins sync`):

1. **Phase 1 — `sase-core` & `sase` (Authoritative Rust Capacity API):**
   - Port `_verdict()` tone/title logic into `sase_core::runner_capacity` so Rust and Python share one source of truth.
   - Add `CapacityReadService` to `sase_gateway` (token-cached, active-only SQLite index, `HostOwnerLivenessObserver`, `get_runner_limit_override`, `agent_holds`, merged `max_running_agents`, optional `intake` state).
   - Expose authenticated `GET /api/v1/capacity[?detail=true]` with `ETag` / `304 Not Modified`, update `contract.rs` snapshots and `README.md`, and add optional `capacity` to `FleetSummaryResponseWire`.
   - Ratchet `sase-core-revision.txt` in `sase`, deploy, and restart `gateway` service proc on `athena`, `apollo`, and `mac`.
2. **Phase 2 — `bob-cli` (Config & Machine Roster CLI):**
   - Add `agents_capacity` config parsing/validation (`enabled`, `obsidian_status_bar`, `mac_menu_bar`, all default `false`) in `src/native/config/`.
   - Add `bob agents machines -f json` exposing normalized machines (`name`, `label`, `color`, `key`, `is_default`, `is_local`, `gateway_url`) + capacity flags with zero vault scan and zero network dependencies.
   - Document in `docs/agents.md` and `docs/reference/configuration.md`.
3. **Phase 3 — `bob-plugins` (`bob-ledger-tools` Obsidian Footer + Popover):**
   - Reuse existing `271m-plugin-agent-gateway.js` credentials and `agentGatewayTargets()` — zero new pairing required!
   - Add `MachineCapacityModel` (pure, unit-tested), `MachineCapacityPoller` (parallel `requestUrl`, `ETag` `304`, focus-paused, per-machine backoff), far-right `.bob-machine-capacity` footer strip (`order: 100`, 3 responsive density tiers), and `Esc`/`q`/`Ctrl+[` Capacity Modal with `r` refresh and `p` pair jump.
   - Expose read-only `api.machineCapacity` for `bob-navigation-hotkeys` Task Card Agent Stage enrichment.
4. **Phase 4 — `bob-mac-capture` (Mac Menu Bar + Keychain Pairing + `%sase:` Enrichment):**
   - Add `BobProcessClient.agentsMachines()` calling `bob agents machines -f json` (cached in memory, refreshed on launch/config change/Recheck Bob).
   - Add `GatewayCredentialStore` backed by macOS Keychain (`kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly`) + Settings pairing UI matching Obsidian's `sase mobile gateway pair` multi-line paste.
   - Add `MachineCapacityStore` (`URLSession` HTTP/2 keep-alive, `ETag` `304`, sleep/lock pause, wake grace, per-machine backoff, optional loopback shortcut for `is_local`).
   - Add sibling `NSStatusItem` (`CapacityStatusItemController` + Retina CoreGraphics stacked micro-capsules + click dropdown/popover) and wire cached badges into the `%sase:` MACHINE completion menu.
   - Verify with `just portable-check`, Mac scratch build, and `Scripts/macos-ci-check` / `--landed`.
5. **Phase 5 — `chezmoi` Rollout:**
   - Enable `agents_capacity` in `home/dot_config/bob/config.yml` (and optionally set `key: a` / `p` / `m` on `athena` / `apollo` / `mac`).
   - Pair Bob Mac Capture once with `athena`, `apollo`, and `mac` gateways via `sase mobile gateway pair`.

---

## 8. Open Decisions for Bryan (Small, High-Signal Choices)

1. **Machine short letters in compact views:** Would you like to set explicit `key: a`, `key: p`, `key: m` in `bob/config.yml` (so Capture `%sase:`, Mac menu bar, and compact Obsidian all read `a` / `p` / `m`), or keep Bob's automatic unique-letter derivation (`t` / `p` / `m`), or prefer the ultra-compact letterless bar (`4/8  5/5  0/2` over colored rails)?
2. **Point-of-decision pickers in v1 vs. follow-up:** Should inline cached capacity badges in Capture's `%sase:` MACHINE menu and Obsidian's Task Card Agent Stage ship alongside the footer/menu-bar work, or stay a separate follow-on phase?
3. **Obsidian footer ordering relative to Obsidian core items:** Putting `order: 100` anchors capacity at the absolute far-right corner (to the right of Obsidian's word count / backlinks). Confirm whether you want literal far-right (`order: 100`) or just right of `[[ s t w a n b ]]` (left of core word count).
