# Why `bob ref sync` feels slow after ⌘S in Highlights — and the best fix

Research report (independent researcher `mus`).

## Verdict

The user's hypothesis — that the ⌘S-triggered sync talks to apollo/athena and
should grow a skip-remote flag — is **not where the time goes**. Neither
`bob ref sync` nor the save-triggered `bob ref scan` contacts apollo, athena,
or any remote host. The slowness is local and structural: **every ⌘S fires a
full-library scan that plans all ~863 PDFs even when nothing changed**
(measured 4m20s dry-run on the live vault), where a targeted single-PDF sync
of the just-saved file takes under a second. The recommended fix is to **scope
the save path to the saved PDF**, not to add a remote-skip flag (which would
be a placebo on this path).

Governing decisions: `decisions:references-are-ingested-at-birth`,
`decisions:open-pdf-writes-are-coordinated`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:bob-cli-releases-ride-a-daily-train`.

## What the ⌘S path actually is

There are two ⌘S surfaces and both run a **full** scan, never a single-PDF sync:

1. **⌘S inside Highlights** (the freeze report): Bob Mac Capture's
   `HighlightsSaveKeyMonitor` watches for non-repeating Cmd+S via
   Accessibility, waits for the library PDF to settle (1.0s quiet / 2.5s
   fallback / 10s cap in `HighlightsSaveScanTrigger`), then runs
   `bob ref scan -a -w -f json` — the whole library. The key "reaches
   Highlights unchanged" (`docs/keyboard.md` in bob-mac-capture).
2. **⌘S in Bob Refs**: "Command-S runs `bob ref scan -a -w`" (glossary
   `ref-panel`).

`bob ref sync <pdf>` is the single-PDF command, but nothing on the save path
calls it today. `bob ref scan` accepts **no path filter** (`with_scan_args`
in `src/native/highlights_ref/cli.rs`), so the save integration cannot scope
even if it wants to.

## No remote work exists on this path (evidence)

- `run_sync` (`src/native/highlights_ref/mod.rs`) calls `sync_pdf`, which
  plans one PDF, checks the scoped dirty preflight, and writes the note (and
  the marker with `--write-pdf`). **No lock acquisition, no pre-scan hook, no
  vault-sync, no network.**
- Full `scan` likewise performs no vault-sync: "Writing scans never run
  vault-sync themselves; vault-sync's next cycle after the scan releases the
  lock commits the PDF and note together"
  (`docs/highlights-ref-sync.md`, "Coherence contract"). Only
  `scan --intake-only` drains (`IntakeSession::pre_sync`/`post_sync` in
  `src/native/highlights_ref/intake.rs`) — and that command is what the
  athena/apollo timers run, not what ⌘S runs.
- No `pre_scan_hook` is configured in the checked-in bob config
  (`home/dot_config/bob/config.yml` in chezmoi), and `sync` ignores hooks
  anyway.

The grain of truth in the remote hypothesis is **lock serialization**: a
writing scan needs `bob_sync.lock` then `scan.lock`, retrying every 250ms for
up to 120s each (`src/native/highlights_ref/scan_json.rs`). Background
vault-sync (15s LaunchAgent, Mac Capture's `vault-sync -q` pull, the
`bob tick` refs step) holds `bob_sync.lock` while doing git network I/O —
which on a PDF-heavy vault does move large packs carrying athena/apollo
commits. So a save can stall *behind* remote sync, but adding a skip-remote
flag to `sync`/`scan` changes nothing: there is no remote step to skip, and
the lock wait is the price of the coherence contract, not a redundant fetch.

## Measurements (this host, installed `bob 0.7.0`, vault = 863 PDFs)

All `sync`/`scan` runs below are dry-runs (read-only; dry runs take no locks
and never write). `/tmp` benches used 580-byte synthetic marker PDFs.

| Case | Result |
|---|---|
| `sync --dry-run`, 1 real-vault PDF | **0.86s** |
| `sync --dry-run`, 1 synthetic PDF (`-b /tmp/refbench2`) | 0.01s |
| `scan --dry-run`, 50 synthetic PDFs | 0.08s |
| `scan --dry-run`, full vault (**863 PDFs, 863 unchanged, 0 writes**) | **4m20s elapsed, 613s CPU (259% util)** |

The last row is the finding: a fully-no-op save scan still plans every PDF
(PDF parse, marker read, note/sidecar read, projection hashes, task index)
before concluding nothing changed. The save path therefore costs **~300x**
the targeted alternative on today's library, and it grows with every added
paper. (The 0.85s gap between the two `sync` rows is the fixed per-invocation
cost of building the task index over `ref/` — worth knowing, but noise next
to minutes.)

## Why Highlights freezes (ranked, partly unverified)

1. **CPU/IO saturation from the full scan.** 259% CPU for minutes on the Mac
   will jank Highlights; users feel this as a freeze right after ⌘S.
2. **Coordinated marker write + tab reload.** With
   `highlights.coordinate_pdf_writes: true`, each `-w` write asks Highlights
   to save, rewrites the PDF, and Highlights reloads the tab in place
   (`decisions:open-pdf-writes-are-coordinated`; 10s-per-PDF / 30s-scan cap).
   Reloading a large PDF reads as a multi-second stall. This is decided,
   correct behavior — but today it is triggered by *every save*, not just
   saves that need a marker update.
3. **Lock waits behind vault-sync network I/O** (up to 120s; prints
   `waiting for another vault maintenance run…`). Matches "sometimes".
4. **A synchronous Highlights-side script is unproven.** No Hammerspoon
   binding or chezmoi config runs `bob ref` on ⌘S; the Mac Capture path is
   async. Before building, rule this out on the Mac (check Highlights'
   own shortcut/action settings and any Keyboard Maestro/BetterTouchTool
   recipe): a synchronous hook would freeze Highlights for exactly the
   command's duration and would be fixed by making it async, independent of
   everything else.

## Option evaluation

- **(User's) `--no-remote`/`--local` flag on sync, used by the Highlights
  integration: recommend against.** No remote step exists to skip, so the
  flag cannot move the measured 4m20s. It adds CLI surface (per `cli_rules.md`
  every public long option needs a short alias) and implies a network cause
  that the code refutes.
- **(Recommended) Scope the save to the saved PDF.** Mac Capture already
  knows the saved path (`HighlightsSaveScanScope::isLibraryDocument`). Two
  implementations: (a) call `bob ref sync <pdf> -w` from the monitor —
    needs machine-readable output added to `sync` (it has no `-f json`;
    adding one is a `!` contract break under the release-train rules); or
    (b) add a path filter to `scan` (e.g. `scan --only <pdf>`) that keeps
    the existing receipt/Darwin-notification protocol Mac Capture already
    parses, while skipping intake moves and the pre-scan hook for scoped
    runs. (b) is the smaller cross-repo change. Full scans stay on the
    15-minute tick and manual ⌘R, preserving
    `decisions:references-are-ingested-at-birth` ("annotation sync remains
    the Mac's full scan" — full scan remains, it just stops running per
    keystroke).
- **(Cheap, partial) Note-only save scans.** Drop `-w` on the save path so
  no coordinated PDF rewrite/tab reload happens per save; marker write-back
  rides the scheduled scan. Faster and freeze-free, but `status:` in the
  open PDF lags until the next full scan — a product trade-off for Bryan.
- **Do not "fix" by weakening coordination or locks.** Bounded
  `.forMerging` coordination and the lock order are decided
  (`decisions:open-pdf-writes-are-coordinated`); bypassing them reopens
  silent annotation loss.

## Suggested next step

Write a SASE plan citing the four decisions above that (1) rules out the
synchronous-script hypothesis on the Mac, (2) implements the scoped-scan
option (b) behind a plan-chosen flag spelling per `cli_rules.md`, (3)
updates `docs/highlights-ref-sync.md` (+ `docs.md` memory read first), the
Mac Capture keyboard/settings docs, and the `recover-bob-refs` guide, and
(4) ships via the daily release train (no `Cargo.toml`/`CHANGELOG.md`
edits; `!` marker for the JSON/receipt contract if touched) with the
macOS-only gate (`scripts/dev/macos-ci-check`) green on the exact SHA.

## Gaps

- Freeze-mechanism ranking (1)–(3) needs Mac-side confirmation (Activity
  Monitor sample / `scan -v` timings during a real ⌘S); this box is Linux
  and Questo analysis is static plus dry-run timing.
- Absolute save-scan wall time on the Mac was not measured here (dry-run
  planning is a lower bound; writing adds locks, coordination, receipt).
- No peer-report content was consulted; conclusions are my own.
