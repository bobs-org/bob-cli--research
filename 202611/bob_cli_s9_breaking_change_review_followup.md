# bob-cli-s9 follow-up: what landed since the first report, and what it got wrong

> **Research query:** Keep digging into the `bob-cli-s9` epic and report new findings and
> corrections to [[bob_cli_s9_breaking_change_review]] (reviewed ~10:45 ET).

Reviewed 2026-11-30 at 11:00 ET. The epic is moving fast: three more phases produced
landed code in the 35 minutes after the first report, and one phase grew a child epic.
Sources: chezmoi `74807555`, bob-plugins `443f9e7e`, bob-mac-capture `0f81b5cc`, bob-cli
`580e9b9c`, the s9 beads and their worker notes, `plan:202611/obsidian_performance_harness.md`,
and read-only checks on apollo plus SSH spot-checks on athena and the Mac (it was awake).

**Legend:** 🔴 live now · 🟠 fix before it goes live · 🟡 worth a guard · 🟢 expected or low

## Bottom line

- **Three more phases landed, but only one is running anywhere.** mail-observer (s9.2)
  is live in athena's Obsidian; the Mac keeps its old bundles until someone runs
  `bob plugins sync` there. mac-dotfiles (s9.3) is committed to chezmoi but applied on
  **no machine yet** — not athena, apollo, or the Mac (all three verified). mac-walks
  (s9.17) is on bob-mac-capture master, waiting on its macOS CI watch and an app update.
- **The first report's top SSH worry needs recalibrating, in both directions.**
  Softer: athena and apollo have been running the same keepalive-free GitHub
  multiplexing all along, from unmanaged `~/.ssh/config` blocks — the plan copies a
  working convention, and both those hosts never sleep. Harder: the landed commit built
  in **none** of the suggested guards, and it extends multiplexing to bare `github.com`
  and to the sleeping Mac. The fix is still three lines, but it now has to happen
  **before the Mac's next `chezmoi apply`** instead of before the phase lands.
- **Two of the first report's four 🟠 guards are resolved, two still open.** The
  Hammerspoon stale-threshold fear was handled in the landed code (STALE 6 → 15 s), and
  the pomodoro-rewrite worries (PATH, `--last` fallback, dropped `DATE=gdate`) all
  checked out safe — dropping `DATE` *is* the clock fix. tick-gates (s9.12) and the
  shared cache (s9.9/s9.10) have no code or notes yet, so those guards stand.
- **The Mac did not write old settings back over the vault config.** It synced at 10:40
  and 10:47 touching content only; every s9.4 setting is still live as committed.

```mermaid
---
title: "Which landed s9 changes run where, and what turns on the rest?"
accTitle: "Deployment status of the four landed s9 phases"
accDescr: "Four landed changes and the per-machine switch each waits behind. Only the vault-config settings are live everywhere."
config:
  layout: dagre
  flowchart:
    rankSpacing: 22
    nodeSpacing: 10
    wrappingWidth: 210
---
flowchart LR
  VC["`**vault-config s9.4**<br/>.obsidian settings, d73fd76ca`"]
  MO["`**mail-observer s9.2**<br/>bob-mail and ledger-tools bundles`"]
  DF["`**mac-dotfiles s9.3**<br/>SSH mux, 60 s sync, Hammerspoon`"]
  MW["`**mac-walks s9.17**<br/>lazy hidden walk marks`"]
  ALL["`**Every Obsidian**<br/>live since the 10:35 sync`"]
  ATH["`**athena Obsidian**<br/>live since 10:52`"]
  MACO["`**Mac Obsidian**<br/>still on old bundles`"]
  MACH["`**Mac, athena, apollo**<br/>config not yet applied`"]
  CAPP["`**Mac Capture app**<br/>not yet rebuilt`"]
  VC ==>|"vault git sync, automatic"| ALL
  MO -->|"bob plugins sync ran on athena"| ATH
  MO -.->|"waits: plugins sync on the Mac"| MACO
  DF -.->|"waits: chezmoi apply per machine"| MACH
  MW -.->|"waits: macOS CI green, then app update"| CAPP
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class VC,ALL,DF risk
  class MO,ATH,MW outcome
  class MACO,MACH,CAPP muted
```

*Each landed change waits behind its own per-machine switch; dashed arrows are switches
that have not been flipped. Plugin bundles are gitignored in the vault, so they deploy
per host and never ride vault git.*

## What landed after the first report

| When (ET) | Repo | Commit | What | Running where |
|---|---|---|---|---|
| 10:38 | bob-cli | `580e9b9c` | s9.17's decision record `decisions:hidden-walk-marks-refresh-on-show` (the one authorized memory edit) | n/a — memory only |
| 10:39 | bob-mac-capture | `0f81b5cc` | s9.17 lazy hidden walk marks | Nowhere — macOS CI watch open, app not rebuilt |
| 10:46 | chezmoi | `74807555` | s9.3: SSH multiplexing, 60 s sync plist + reload script, Hammerspoon 10 s ping and `hs.task` pomodoro | Nowhere — no machine has applied it |
| 10:54 | bob-plugins | `443f9e7e` | s9.2: gated Gmail receipt refresh, scoped Find-panel observer | athena Obsidian (deployed 10:52); Mac pending |

Two other morning commits are **not** s9 work: bob-cli `0ce0766a` (projects-sync
spacing) and bob-plugins `1c01e1a8` (cabinet drawer fronts). Both ride their normal
release paths.

## Corrections to the first report

### 1. 🟠 SSH multiplexing: not new — but landed with no guard

The first report treated multiplexing as a new behavior that could wedge the Mac's
vault-sync. Live-config checks show athena and apollo **already run it**, unmanaged:

```
Host github-bob            # in ~/.ssh/config on BOTH athena and apollo today
  HostName ssh.github.com
  Port 443
  ...
  ControlMaster auto
  ControlPath ~/.ssh/cm-%r@%h:%p
  ControlPersist 10m       # no ServerAliveInterval, no ConnectTimeout
```

Both hosts have a live `~/.ssh/cm-git@ssh.github.com:443` socket (apollo's from 07:42
today, before the epic existed). So the hang scenario — dead master after sleep, git
waits forever inside the sync lock — has never had a chance to fire, because the two
hosts running it never sleep. The landed commit copies this convention into chezmoi and
extends it in three ways: to the **Mac** (which sleeps constantly), to **bare
`github.com`** (every GitHub SSH connection, not just the vault's), and to all three
machines via an Include that is deliberately prepended first so it wins over the
unmanaged blocks. It includes **none** of the first report's guards — no
`ServerAliveInterval`, `ServerAliveCountMax`, or `ConnectTimeout`.

```mermaid
---
title: "What does the landed SSH config change on each machine?"
accTitle: "SSH multiplexing today versus after chezmoi apply"
accDescr: "Athena and apollo already multiplex github-bob without a keepalive; the landed config extends that to bare github.com on all machines and to the sleeping Mac."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 24
    wrappingWidth: 230
---
flowchart LR
  subgraph NOW["Already true today, unmanaged ~/.ssh/config"]
    direction TB
    AT["`**athena**<br/>github-bob multiplexed, no keepalive`"]
    AP["`**apollo**<br/>github-bob multiplexed, no keepalive`"]
    MC["`**Mac**<br/>no multiplexing`"]
  end
  subgraph NEXT["After the next chezmoi apply, commit 74807555"]
    direction TB
    AT2["`**athena**<br/>adds bare github.com`"]
    AP2["`**apollo**<br/>adds bare github.com`"]
    MC2["`**Mac**<br/>github-bob and github.com, still no keepalive`"]
  end
  AT -.->|"chezmoi apply"| AT2
  AP -.->|"chezmoi apply"| AP2
  MC -.->|"chezmoi apply"| MC2
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class AT,AP,MC muted
  class AT2,AP2 focus
  class MC2 risk
  style NOW fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#3B78C2
```

*The risky part is one cell: the Mac is the only machine that sleeps, and the landed
config reaches it with no keepalive. No cron job runs `chezmoi apply`, so nothing goes
live until each machine's next manual or post-commit apply.*

**Fix (3 lines in `home/private_dot_ssh/private_github.conf`, before the Mac applies):**
`ServerAliveInterval 15`, `ServerAliveCountMax 2`, `ConnectTimeout 10`. Scoping back to
`github-bob` only would also keep agent/gh traffic out of it.

### 2. 🟢 Hammerspoon ping: the flicker fear was already handled

The first report warned that moving the ping from 2 s to 10 s without touching the 6 s
stale threshold would flash "stale" between pings. The landed commit **did** retune the
thresholds: `STALE_SECONDS` 6 → 15 and `WEB_CHECK_GRACE_SECONDS` 10 → 18, in both
`tmux_ping` and `ping_window.lua`, with the test fixtures updated. Residual nit:
`HANDOFF_SECONDS` stays 6, which is now shorter than the 10 s heartbeat, so during the
last ~4 s of each beat `tmux_ping` drops into its fallback path (takes the flock,
re-reads state). A second freshness check — last sample younger than 10 s — stops it
from actually pinging, so the cost is lock churn and at most an occasional duplicate
ping at the beat boundary, not a visible indicator problem.

### 3. 🟢 Pomodoro rewrite: all three worries check out safe

- **`--last` fallback:** kept — exit code 2 retries without `--last` (`init.lua`).
- **Hardcoded `~/.cargo/bin/bob`:** correct. Verified over SSH: the Mac has
  `~/.cargo/bin/bob` (fresh today) and **no** `~/bin/bob`, so dropping `$HOME/bin` from
  PATH loses nothing.
- **Dropped `DATE=gdate`:** this *is* the clock fix, not a sequencing hazard. With
  `DATE` unset, bob reads the clock in-process in the configured day zone
  (`src/native/env.rs:483-498`); setting `DATE` to a command makes bob spawn that
  command on every clock read. s9.2 likewise stripped `DATE` from both plugin spawn-env
  builders. The first report's "clock fix lands with s9.1" framing had the dependency
  backwards — removing the env var needs nothing from the release train.

### 4. 🔴→🟡 Excluded files: "can't find" overstated, and the audit had evidence

Two softenings and one new wrinkle for the live vault change:

- Obsidian's Excluded files setting **hides results in Search behind a toggle** and
  only **downranks** (dims, sorts lower) files in the Quick Switcher and `[[` link
  suggestions — it does not remove them there. "Searching for an old completed task now
  finds nothing" was too strong: one click in the search pane shows excluded results.
  (Community sources: [plugin page describing the de-emphasis](https://community.obsidian.md/plugins/hide-excluded-files-more),
  [forum: down-ranked in Quick Switcher and link suggestions, excluded in search and graph](https://forum.obsidian.md/t/config-to-ignore-hide-select-files-and-folders/4186),
  [rename request quoting the setting's own description](https://forum.obsidian.md/t/faded-files/110052).)
- The first report said an agent excluded `done/` "with no evidence". Unfair: the s9.4
  audit note shows it checked `workspace.json` search history — Bryan links into
  `done/` heavily (2,771 links, 571 embeds) but does not appear to search it.
- New wrinkle from the audit's read of Obsidian's bundled code: the ignore filter also
  skips **tags, properties, and backlinks** indexing. Links written inside `done/` or
  `_generated/` notes may stop appearing in live notes' backlinks panes, and tag-pane
  counts drop. Community sources disagree on backlinks, so treat this as
  version-dependent until seen. Nothing in bob or the Bob plugins reads Obsidian's
  backlink index, so the exposure is Obsidian UI only.

### 5. 🟡 The "indexer trim" skips the heaviest indexer

The s9.4 commit also extended Dataview's `excludedFolders`, but the bundled Dataview
0.5.68 **never reads that key** — it indexes every Markdown file via
`getMarkdownFiles()`, which ignores the Excluded-files filter too. So Dataview still
walks all 7,087 notes (plus the 1,131 `_generated/` ones) on every index build, and the
exclusions' indexing win is smaller than the first report implied. The s9.4 worker
filed the right follow-up on its bead: upgrade Dataview past 0.5.68.

## New findings

- **mail-observer's live changes on athena** (🟢, verified scope): Gmail receipt chips
  refresh through a 60 s TTL with coalesced waiters, resolved threads unsubscribe, the
  `240wg` MutationObserver is scoped to claimed editor roots with rAF debouncing, and a
  double editor redraw is now one dispatch. 10,625 unit tests and 28 perf tests pass.
- **s9.13 grew a child epic** (`bob-cli-s9.13.1`, plan
  `plan:202611/obsidian_performance_harness.md`): real-Obsidian gesture profiling on an
  isolated copy of the private vault on athena, plus bundle and editor-CPU budgets. The
  plan's privacy and isolation guards are unusually thorough — fresh `0700` scratch
  outside any repo, separate HOME/XDG/profile, no git remotes or auth copied, network
  sync prevented, scratch deleted even on failure (explicitly ignoring the e2e keep
  flag), and published artifacts limited to sanitized JSON/Markdown with a sentinel
  check for private strings. Main caveats the plan itself states: athena numbers are
  not Mac memory-pressure numbers, and budgets are enforced from best-of-batch CPU
  samples. Nothing here touches your live vault; risk is 🟢 as planned.
- **A decision is waiting on you from the s9.4 audit** (the first report missed it):
  `mail/2025/250625_external_missed_appointment.md` is 738 KB and owned by bob-gmail —
  the worker suggests splitting or quarantining but explicitly won't move it without
  you, since bob may regenerate mail notes.
- **Worker-filed follow-ups worth knowing about:** bob-plugins' `docs-check` drift on
  `docs/develop/decisions.md` (pre-existing, reproduces on a clean tree), and
  bob-mac-capture's repo-wide swift-format drift on Linux (9,353 warnings, untouched
  files included).

## What still stands from the first report

Unchanged, with no code or notes on their beads yet: the **tick-gates meeting-settle
gap** (s9.12; `decisions:ended-off-clock-events-settle` still needs "event end plus
buffer" in the boundary list), the **cache keyed on a version string that only changes
at release** (s9.9/s9.10), the **dependency-gesture `metadataCache` lag** (s9.16), the
**bench `--cold` cache wipe** (s9.1), the **sync-lock precheck races** (s9.5), and the
**hidden-ticker catch-up tick** question (s9.14). The undo paths for the two live vault
changes are unchanged from the first report.

## Updated risk table

| | Item | First report | Now |
|---|---|---|---|
| 🟠 | SSH multiplexing (s9.3) | Planned; fix before landing | **Landed unguarded**, live nowhere yet; 3-line fix before the Mac's next `chezmoi apply`; athena/apollo precedent lowers surprise |
| 🟢 | Hammerspoon ping (s9.3) | 🟡 stale flicker | Thresholds retuned in the landed code; only a benign handoff nit remains |
| 🟢 | Pomodoro `hs.task` rewrite (s9.3) | 🟡 keep fallback + PATH | Fallback kept; hardcoded path verified right on the Mac; `DATE` drop is the fix itself |
| 🟡 | Excluded files (s9.4, live) | 🔴 "can't find" in Search/Switcher | Search is one toggle away; Switcher/`[[` downrank only; new backlinks/tags caveat |
| 🟡 | Dataview (s9.4, live) | (not covered) | 0.5.68 ignores `excludedFolders`; still walks everything until upgraded |
| 🟢 | mail-observer (s9.2) | 🟢 planned | Live on athena; Mac waits on a plugins sync there |
| 🟢 | mac-walks (s9.17) | 🟢 your choice | Code + decision record landed; macOS CI watch open |
| 🟢 | Profiling child epic (s9.13.1) | (did not exist) | Strong privacy/isolation guards; athena-only, scratch-only |
| 🟠 | tick-gates, cache, gestures, `--cold` | 🟠/🟡 | Unchanged — no activity yet, guards still needed |

## Next steps

1. **Before any machine runs `chezmoi apply`** (nothing auto-applies, so you control
   the moment): add the three keepalive lines to `private_github.conf`, or scope it to
   `github-bob`. This is the only landed-but-unguarded item.
2. The guards for s9.12, s9.9/s9.10, and s9.16 are still worth posting on those beads —
   their workers haven't started.
3. When convenient on the Mac: `bob plugins sync` (picks up s9.2, clears the stale
   `bob-copy-chips` folder early) and answer the 738 KB mail-note question from the
   s9.4 audit.

## Method and limits

- Verified against live state: apollo's and athena's `~/.ssh/config` and control
  sockets, the Mac's `~/.ssh`, LaunchAgent plist, and bob install path (all read-only
  over SSH; the Mac was awake), the vault's `.obsidian` files and git log, and the
  rendered cron data for all three machines (no `chezmoi apply` job exists).
- Verified in code: chezmoi `74807555` (full diff), `tmux_ping` handoff logic,
  `env.rs` clock path, the vault's plugin gitignore, and the s9.2/s9.4/s9.17 bead
  worker notes.
- Not verified: Hammerspoon runtime behavior on the Mac (config-level reasoning only)
  and the exact backlinks behavior of excluded files in the vault's Obsidian version —
  the audit's code read and community reports conflict, flagged above.
