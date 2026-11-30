# bob-cli-s9 safety review: what could break how Bob works for you today

> **Research query:** Review the `bob-cli-s9` epic bead for any dangerous changes that
> might break my current behavior or expectations.

Reviewed 2026-11-30 around 10:45 ET. Sources: the epic, its 18 phase beads, plan
`plan:202611/bob_obsidian_mac_latency.md`, bob-cli `f9636505`, bob-plugins `460476d8`,
chezmoi `HEAD`, and read-only checks of `~/bob`. Your bead decisions are
`sync_interval = s60` and `walk_marks_lazy = yes`.

**Legend:** 🔴 live now · 🟠 fix before it lands · 🟡 worth a guard · 🟢 expected or low

## Bottom line

- **One phase has already landed.** `vault-config` (s9.4) pushed vault commit
  `d73fd76ca` at 10:35. It reaches every host on the next sync, and two of its changes are
  visible:
  1. **Inline fields now show as raw `[key:: value]` text in Live Preview.** The commit
     turned off Dataview's Live Preview pretty render. Your `dataview-properties` chip
     snippet and Bob's dashed-orange "repair me" flags both style that rendering, so both
     disappear.
  2. **`done/` and `_generated/` no longer appear in Search, Quick Switcher, Graph, or
     `[[` suggestions.** `done/` holds about 67% of all `#task` lines. `_generated/`
     holds 1,131 tag pages and query snapshots that Bob Home links to.
- **Four planned changes need a guard before they land (🟠).**
  - tick-gates can leave an ended meeting unsettled for hours.
  - SSH multiplexing can hang the Mac's vault-sync while it holds the lock.
  - The new cache can trust facts written by a different bob build.
  - Dependency gestures can miss ids that bob just wrote.
- **The rest only change speed, or are choices you already made.** Tests must prove their
  output is byte-identical; the choices are the 60 s Mac sync and lazy walk marks.

## Risk map

```mermaid
---
title: "Where do the s9 risks sit, and what must land first?"
accTitle: "bob-cli-s9 phases by repo and risk"
accDescr: "Phases grouped by the repo they change, coloured by break risk, with arrows from a phase to the phases that wait for it."
config:
  layout: dagre
  flowchart:
    rankSpacing: 20
    nodeSpacing: 8
    wrappingWidth: 200
---
flowchart LR
  subgraph OUT["Vault and Mac — outside the train"]
    VC["`**vault-config**<br/>LIVE since 10:35`"]
    MD["`**mac-dotfiles**`"]
    MW["`**mac-walks**`"]
  end
  subgraph PLG["bob-plugins — on plugins sync"]
    MO["`**mail-observer**`"]
    PH["`**perf-harness**`"]
    PB["`**plugin-background**`"]
    PE["`**plugin-editor**`"]
    PG["`**plugin-gestures**`"]
  end
  subgraph CLI["bob-cli — on the daily train"]
    BC["`**bench-clock**`"]
    DT["`**dedupe-tasks**`"]
    DN["`**dedupe-notes**`"]
    CC["`**cache-core**`"]
    CN["`**cache-notes**`"]
    SL["`**sync-lock**`"]
    RL["`**reconcile-lock**`"]
    TG["`**tick-gates**`"]
    PR["`**plugins-retire**`"]
  end
  BC --> DT --> CC --> CN
  BC --> DN --> CN
  CC --> TG
  SL --> RL --> TG
  MO --> PB
  MO --> PE
  MO --> PG
  PH --> PB
  PH --> PE
  PH --> PG
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class VC,MD,CC,TG,PG risk
  class BC,CN,SL,PB decision
  class MW,DT,DN,RL,PR,MO,PH,PE outcome
  style OUT fill:none,stroke:#C0392B
  style PLG fill:none,stroke:#6B7280
  style CLI fill:none,stroke:#6B7280
```

*Arrows mean "must land first". Red phases carry a 🔴 or 🟠 item, amber a 🟡 item, and
green only 🟢 items. `acceptance` (s9.18) waits on every phase and is not drawn. Only
vault-config has landed; the risky bob-cli phases (cache-core, tick-gates) land last.*

| | Phase | Change | What you would notice | Status |
|---|---|---|---|---|
| 🔴 | vault-config s9.4 | Dataview Live Preview pretty render turned off | Raw `[root:: gtd]` text, no chips, no repair flags | **Live** |
| 🔴 | vault-config s9.4 | Excluded files: `done/`, `_generated/`, `old_lib/`, `_meta/migration/`, `ref_history/`, `_conflicts/` | Search and Quick Switcher can't find done tasks or tag pages | **Live** |
| 🟡 | vault-config s9.4 | Dataview refresh, Linter, Tasks suggest, Metadata Menu, Publish | Small lags and typing changes ([table below](#3-smaller-live-changes)) | **Live** |
| 🟠 | tick-gates s9.12 | Skips `task reconcile` when inputs are unchanged | An ended off-clock meeting stays open up to 6 h | Planned |
| 🟠 | mac-dotfiles s9.3 | SSH ControlMaster for `github.com` with no keepalive | Mac vault-sync hangs after sleep and holds the lock | Planned |
| 🟠 | cache-core s9.9, cache-notes s9.10 | Cache keyed on the bob version string | Installed bob trusts facts a dev build wrote | Planned |
| 🟠 | plugin-gestures s9.16 | Dependency gestures prefilter from `metadataCache` | "Not found" or wrong deps right after a capture or sync | Planned |
| 🟡 | bench-clock s9.1 | `--cold` empties `~/.cache/bob-cli` | Live processes lose scripts, drawers, themes, gkeep state | Planned |
| 🟡 | sync-lock s9.5 | Lock-free precheck runs `git status` and writes the status file | Rare `index.lock` errors; a failure record overwritten | Planned |
| 🟡 | plugin-background s9.14 | Minute ticker idles while Obsidian is hidden | Stale Today or snooze state for up to a minute after you return | Planned |
| 🟡 | mac-dotfiles s9.3 | Hammerspoon ping every 10 s instead of 2 s | "Stale" flicker and a wrong "last N s" label | Planned |
| 🟢 | mac-dotfiles s9.3 | Mac sync every 60 s instead of 15 s (your choice) | Cross-host edits take up to about a minute | Planned |
| 🟢 | mac-walks s9.17 | Lazy hidden walk refresh (your choice) | First frame can show marks up to 60 s old | Planned |
| 🟢 | mail-observer s9.2 | 60 s freshness for archive receipt chips | Chips can lag up to 60 s after a note switch | Planned |
| 🟢 | All other phases | Clock fix, dedupe, reconcile-lock, plugins-retire, plugin-editor, perf-harness | Faster; output must be byte-identical | Planned |

## 🔴 Already live: vault commit `d73fd76ca`

### 1. Inline fields render raw in Live Preview

```mermaid
---
title: "What did the live vault commit change in Live Preview?"
accTitle: "Inline field rendering before and after d73fd76ca"
accDescr: "Before, Dataview turned inline fields into pills that your snippet and Bob styles decorate. After, Live Preview shows the raw bracket text."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 230
---
flowchart TB
  subgraph BEFORE["Before 10:35 today — pretty render on"]
    direction TB
    F1["`**[root:: gtd]**<br/>inline field in a task`"]
    P1["`**Dataview pill**<br/>.dataview.inline-field span`"]
    C1["`**Chip look**<br/>dataview-properties snippet`"]
    R1["`**Repair flag**<br/>dashed orange, fix with Alt+F`"]
    F1 -->|"Dataview renders"| P1
    P1 -->|"styled by"| C1
    P1 -->|"non-canonical stamp"| R1
  end
  subgraph AFTER["After d73fd76ca — live now"]
    direction TB
    F2["`**[root:: gtd]**<br/>inline field in a task`"]
    X2["`**Raw bracket text**<br/>no chip, no repair flag`"]
    F2 -->|"no pill rendered"| X2
  end
  BEFORE ~~~ AFTER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class F1,F2 focus
  class P1,C1,R1 outcome
  class X2 risk
  style BEFORE fill:none,stroke:#2E7D4F
  style AFTER fill:none,stroke:#C0392B
```

*Before the commit, Dataview turned each inline field into a pill that two sets of styles
decorate; now Live Preview shows the raw brackets.*

- **What changed:** `.obsidian/plugins/dataview/data.json` set
  `prettyRenderInlineFieldsInLivePreview` from `true` to `false`.
- **Why it shows everywhere:** live notes hold about 8,300 inline fields on 4,800 lines.
  The top keys are `created` (1,754), `t` (1,750), `fresh` (943), `scheduled` (763), and
  `priority` (648).
- **What depended on the pill:**
  - Your enabled `dataview-properties` snippet has 60+ selectors on
    `.dataview.inline-field`.
  - `bob-ledger-tools/styles.css` (L967, L1907, L2070, L6485) flags non-canonical
    `fresh`, `priority`, date, and `theme` stamps with a dashed orange border. That flag is
    scoped to Live Preview and needs the pill.
- **What should still work:** Bob's own date, priority, fresh, and theme marks draw their
  own decorations, so canonical stamps should look the same. Every other field (`root::`,
  `id::`, `off::`, `cat::`, and so on) falls back to raw text.
- **The plan's blind spot:** the plan lists this as an indexer speed setting. It never
  mentions the snippet or the repair flags.
- **Undo:** in Obsidian, open Dataview's settings and turn its inline-field Live Preview
  rendering back on. vault-sync commits the change. Or set the key back to `true`.

### 2. Cold folders vanish from Search and Quick Switcher

- **Excluded now:** `old_lib/`, `_generated/`, `_meta/migration/`, `done/`, `ref_history/`,
  and `_conflicts/`.
- **`done/`:** 57 notes that hold about 67% of all `#task` lines. Searching Obsidian for an
  old completed task now finds nothing.
- **`_generated/`:** 1,131 notes. They include 445 project, 193 topic, 186 person, and 91
  context tag pages, plus query snapshots. `_meta/Bob Home.md` links five of their
  indexes.
- **Unaffected:** clicking a link, Tasks queries, the bob CLI, and the Bob plugins (none
  call `isUserIgnored`). `dash.md` and `rotten.md` read the Tasks plugin and the
  ledger-tools API, not Dataview's index, so they keep working.
- **Who decided:** the plan excludes `done/` "unless the audit finds that Bryan relies on
  searching it". No file can show that, so an agent made the call for you.
- **Undo:** in Obsidian, go to Settings → Files and links → Excluded files.

### 3. Smaller live changes

| Setting | Before → after | Effect |
|---|---|---|
| Dataview `refreshInterval` | 2,500 → 30,000 ms | `dash.md` counts can update up to 30 s late |
| Linter `lintOnSave` | on → off | Its only rule, a blank line after YAML, no longer runs |
| Tasks `autoSuggestMinMatch` | 0 → 2 | Tasks' editor suggestions wait for 2 typed characters |
| Tasks `globalQuery` | adds `_generated`, `_templates` | Also changes `bob query`: drops the 3 template placeholder tasks |
| Community plugins | removes `metadata-menu`, `bob-copy-chips` | No `fileClass` use found; `bob-chips` replaces `bob-copy-chips` |
| Core plugins | Publish turned off | No publish config exists |

A Mac Obsidian that was running during the sync can write its old settings back over these
keys. Quit and reopen it once after the sync.

## 🟠 Fix before these land

### A. tick-gates (s9.12) can leave an ended meeting open for hours

```mermaid
---
title: "Can a gated tick leave an ended meeting open?"
accTitle: "Planned tick-gates skip rule and its missing boundary"
accDescr: "The planned gate skips task reconcile when inputs are unchanged and now is before next_boundary. Meeting end times are not in the planned boundary list, so settle can wait for an edit or the six-hour safety run."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 190
---
flowchart TD
  T["`**tick, every 15 min**<br/>runs task reconcile`"]
  Q1{{"`**Inputs unchanged?**`"}}
  Q2{{"`**Before next_boundary?**`"}}
  RUN["`**Reconcile runs**<br/>ended meeting settles`"]
  SKIP["`**Step skipped**<br/>receipt: unchanged`"]
  GAP["`**Meeting stays open**<br/>until an edit or 6 h run`"]
  B["`**Planned boundaries**<br/>scheduled, unblocked,<br/>holds, pomodoro, snooze`"]
  M["`**Missing**<br/>event end plus buffer`"]
  T --> Q1
  Q1 -->|No| RUN
  Q1 -->|Yes| Q2
  B -->|"sets"| Q2
  M -.->|"not counted"| Q2
  Q2 -->|No| RUN
  Q2 -->|Yes| SKIP
  SKIP -.->|"failure path"| GAP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class RUN,SKIP,B,T outcome
  class GAP,M risk
```

*The planned skip rule ignores meeting end times, so a quiet stretch with no edits can
delay settling for up to six hours.*

- **Today:** tick runs `bob task reconcile` every 15 minutes
  (`src/native/tick/catalog.rs:179-188`). Reconcile reads the clock and settles each ended
  off-clock Event Task into a closed MEET (`task_status_hooks/settle.rs:76-112`, called
  from `sync.rs:564`). `decisions:ended-off-clock-events-settle` governs this.
- **The plan:** skip when the input fingerprint is unchanged and `now < next_boundary`.
  Its boundary list covers scheduled dates, `[unblocked::]` recoveries, hold expiries, and
  pomodoro and snooze times. It names neither event end times (which include buffers, per
  `decisions:event-buffers-widen-the-span`) nor the settle decision.
- **When it bites:** during a meeting you aren't editing, so nothing changes. Unless some
  other writer touches the inputs, the meeting stays open until your next edit or the
  6-hour safety run.
- **Guard:** add "event end plus buffer" to `next_boundary`. Also require a test that fails
  when a clock read in `reconcile` or `projects sync` has no matching boundary.

### B. SSH multiplexing (s9.3) can wedge vault-sync on the Mac

```mermaid
---
title: "How can SSH multiplexing stall every Bob write on the Mac?"
accTitle: "Stale SSH master to held sync lock chain"
accDescr: "After sleep or a network change a persisted SSH master can be dead; git reuses it and hangs because vault-sync sets no network timeout, so bob_sync.lock stays held."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 240
---
flowchart TD
  S["`**Mac sleeps or switches network**<br/>ControlPersist keeps master 10 min`"]
  D["`**Dead master socket**<br/>no ServerAliveInterval planned`"]
  G["`**vault-sync fetch or push hangs**<br/>no git network timeout today`"]
  L["`**bob_sync.lock stays held**<br/>locked cycle never returns`"]
  W["`**Writers wait or time out**<br/>reconcile, tick steps, next syncs`"]
  S -->|"then"| D
  D -->|"git reuses it"| G
  G -->|"inside the lock"| L
  L -->|"blocks"| W
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class S,D focus
  class G,L,W risk
```

*A dead multiplexed connection after sleep makes git hang inside the locked sync cycle,
and nothing times it out.*

- **The plan** adds `ControlMaster auto` and `ControlPersist 10m` for
  `Host github-bob github.com`, with no keepalive.
- **Today:** bob passes only `GIT_SSH_COMMAND="ssh -o BatchMode=yes"`
  (`src/native/ob.rs:84-93`). vault-sync sets no network timeout on fetch or push.
- **Scope creep:** naming `github.com` multiplexes every GitHub SSH connection on the Mac,
  not just the vault's.
- **Guard:**
  - Add `ServerAliveInterval 15`, `ServerAliveCountMax 2`, and `ConnectTimeout 10`, either
    in that block or in bob's `GIT_SSH_COMMAND`.
  - Scope the block to `github-bob` only.

### C. The new cache (s9.9, s9.10) can serve facts from a different build

- **The plan** keys each cache namespace on the Tasks settings plus "the bob version and
  schema".
- **The gap:** the Cargo version changes only when the daily train ships. Until then, the
  installed `bob` and every master or dev build share one version string and one
  `~/.cache/bob-cli`. The plan's own `bench_scans --bob A --bob B` comparisons do exactly
  this.
- **Precedent:** `log_history` relies on a hand-bumped `CACHE_VERSION`
  (`src/native/log_history/scan.rs:19`). If a parser change forgets the bump, plan, walks,
  and `bob query` read stale task facts and give wrong Blocked, lane, or Ready answers,
  with no error.
- **Guard:** key the cache on build identity (git SHA or a hash of the binary), not the
  version string.

### D. Dependency gestures (s9.16) can miss ids bob just wrote

- **Today:** the dependency stage reads every Markdown file through `vault.cachedRead`,
  plus open editor buffers (`590-plugin-dependency-stage.js:91-103`). It always sees the
  newest block ids.
- **The plan:** prefilter candidates from Obsidian's `metadataCache` and keep a warm set
  that `changed` events invalidate.
- **The gap:** `metadataCache` re-parses a file only after Obsidian notices the write, so
  it lags behind writes made outside Obsidian, such as capture, tick, reconcile, and
  vault-sync pulls. A gesture right after one of them can miss a new
  id, and these gestures write to the vault.
- **Guard:** when the prefilter finds no match, fall back to the full disk read.

## 🟡 Worth a guard

- **bench-clock `--cold` (s9.1)** empties bob's whole CLI cache directory.
  - That directory also holds materialized `scripts/`, `drawers/`, `themes/`,
    `relations/`, `archive-pairs/`, and `log-history/`. Hosts that run gkeep also keep
    `gkeep/state.json` there (`src/runner.rs:2062`, `gkeep/adapter.rs:47`).
  - Run against the live vault, `--cold` deletes these while tick, the plugins, and Mac
    Capture are using them.
  - Guard: give the benchmarked process a temporary `XDG_CACHE_HOME`, which bob honors
    (`env.rs:358`).
- **sync-lock precheck (s9.5)** runs without the lock.
  - Its `git status` can take `.git/index.lock` while another process's locked cycle runs
    `git add`. The code already recognizes that error (`vault_sync.rs:2819`). Use
    `git --no-optional-locks status`.
  - Its status-file write can overwrite a concurrent cycle's failure record. Have it merge
    only its two timestamp fields.
- **plugin-background (s9.14)** idles the minute ticker while Obsidian is hidden.
  - That ticker drives the Today, snooze, and freshness rollover
    (`170-plugin-lifecycle.js:596-608`) and the midnight `bob periods ensure`
    (`292b-plugin-period-notes.js:474-492`).
  - Idling is fine if the ticker fires one catch-up tick when the window shows again. The
    plan doesn't say it will.
- **Hammerspoon (s9.3)** changes two menu-bar items.
  - **Ping:** `STALE_SECONDS` and `HANDOFF_SECONDS` are both 6 s, sized for the 2 s tick
    that `tmux_ping` shares (`ping_window.lua:10-16`, `:332`). Changing only
    `INTERVAL_SECONDS` to 10 can make the indicator show "stale" between pings and
    mislabel the window length.
  - **Pomodoro:** the `hs.task` rewrite must keep the fallback that retries without
    `--last` on exit 2. It must also keep `$HOME/bin` first on `PATH`
    (`init.lua:707-724`).

## 🟢 Low risk, checked

- **Clock fix (s9.1):** with `DATE=gdate`, bob now reads the clock in-process in the same
  zone. The repo's only fake `date` shim belongs to an unrelated sampler test.
- **dedupe-tasks (s9.7):** `_generated/` has no `#task` lines, and `_templates/` has
  three placeholders. Other scanners already skip both folders.
- **reconcile-lock (s9.11):** the write preflight already re-checks every captured input
  (`task_status_hooks_write/preflight.rs:80`). Moving planning outside the lock widens the
  race window only when the lock is contended.
- **plugins-retire (s9.6):** it deletes only stamped plugin folders, backs them up first,
  respects the dirty-file guard, and supports `--dry-run`.
- **plugin-editor, mail-observer, mac-walks:** visual or cadence changes. Existing e2e
  probes cover the first two, and you chose the third.

## Next steps

1. **Today:** decide whether to keep or undo the two 🔴 vault changes. Each section above
   gives the undo path.
2. **Before the 🟠 phases finish:** put the four guards on beads s9.12, s9.3, s9.9, and
   s9.16 so their workers build them in.
3. **When `acceptance` (s9.18) runs:** have it check the 🟡 items as well.

## Method and limits

- Checked against code: every file and line reference above, plus the live diff of
  `d73fd76ca`.
- Counted read-only in `~/bob`: the inline fields, folder sizes, and task lines.
- Not checked on the Mac: `ssh mac` and Obsidian screenshots were out of scope, so the
  Live Preview effect comes from the configuration and CSS, not from a screenshot.
