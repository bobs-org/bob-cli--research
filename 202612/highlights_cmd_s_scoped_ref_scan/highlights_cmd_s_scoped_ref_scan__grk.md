# Highlights Command-S runs a full-library `bob ref scan`, and that is why it feels slow

- **Date:** 2026-12-07
- **Researcher:** `grk` (swarm `research.8a`)
- **Question:** Command-S in Highlights sometimes freezes the app for a few seconds, and the command it fires (`bob ref sync`, in the request) takes longer than it should. If that cost is remote work against apollo and athena, should remote PDF sync hide behind a new CLI flag that the Highlights keymap passes? What is the best fix?
- **Verdict in one line:** The keymap already runs a full-library `bob ref scan -a -w`; remote host pulls are gone. Import the saved PDF only, and leave `-w` off on that gesture.

---

## 1. Bottom line

The Highlights Command-S overlay and the slow command are the same pipeline, and it is the wrong command for "I just saved this PDF."

1. **The keymap is Bob Mac Capture, listening while Highlights is frontmost.** It uses `NSEvent.addGlobalMonitorForEvents(matching: .keyDown)`. That API never consumes the event. Highlights still receives Command-S and runs its own save. There is no Highlights-owned remap to `bob ref sync`.
2. **After a 1–10 s settle wait, the overlay runs `bob ref scan -a -w -f json` over the whole library.** That is the same argv Bob Refs Command-S uses. `bob ref sync` is a different, one-PDF command, and this gesture never calls it.
3. **The 8-second wait is planning every library PDF** (~350 in the Mac Capture comment; ~469 and 7–8 s in the October 2026 ingest research). A one-PDF `bob ref sync` in that same research was 0.07–0.08 s.
4. **Remote apollo/athena PDF pull is already retired.** Chezmoi commit `9ee5fd2a` (2026-10-18) deleted `bob_xlib_pull`, lists it in `.chezmoiremove`, and replaced `highlights.pre_scan_hook` with a comment that each host drains its own `xlib/` via `bob ref scan --intake-only`. Live `~/.config/bob/config.yml` has no hook. Athena and apollo run `bob-ref-intake.timer` → `bob ref scan --intake-only`. The Mac's `bob tick` refs step is `bob ref scan -w` every 15 minutes when `lib/` or `xlib/` changed.
5. **A new remote-hosts flag would gate work that no longer runs.** `-n, --no-hooks` already skips `highlights.pre_scan_hook` on `scan` and `doctor`. Adding a flag and threading it through the keymap would leave the 8-second full-library plan in place.

**Ship this instead:** keep the passive listener and the settle wait; pass the front-tab PDF that the overlay already reads; teach `bob ref scan` optional PDF operands so Mac Capture keeps its scan JSON contract; omit `-w` on the Highlights-save origin so bob does not coordinate-write the PDF the user just saved. Bob Refs Command-S stays `bob ref scan -a -w`. The 15-minute tick stays `bob ref scan -w`.

Governing decisions: `decisions:mac-capture-is-a-thin-client`, `decisions:open-pdf-writes-are-coordinated`, `decisions:references-are-ingested-at-birth`.

---

## 2. Two delays, two mechanisms

The request names two feelings: Highlights hitching for a few seconds, and the follow-up command taking too long. They stack. They have different owners.

| When it shows up | Owner | Mechanism |
| --- | --- | --- |
| At the key | Highlights | Native PDF save. Bob's monitor is listen-only, so it cannot swallow the key or postpone Highlights' save. A large annotated PDF can hitch here with bob idle. |
| 1–10 s after the key | Bob Mac Capture | `HighlightsSaveScanTrigger`: 1 s quiet after a library file event, 2.5 s fallback if none, hard cap 10 s. Then it fires the scan. |
| After the wait, ~8 s | `bob ref scan` | `prepare_full_scan` plans xlib intake, then every PDF under `lib/`. Mac Capture documents ~350 PDFs / 8 s. |
| After the plan, up to 10 s per PDF | Coordinated `-w` | With `highlights.coordinate_pdf_writes: true` (live config) and `-a` (never hold for reading), a PDF whose marker needs a write goes through `NSFileCoordinator` `.forMerging`: Highlights saves again, bob writes, Highlights reloads the tab. Budget 10 s per PDF, 30 s per scan (`PDF_WRITE_BUDGET` / `PDF_SCAN_BUDGET`). |

A hitch *at the key* is Highlights saving. A hitch *a couple of seconds later* is the settle wait plus the full-library plan, sometimes plus a coordinated reload of the open tab. Treating both as "remote SSH to apollo" will miss the actual cost.

---

## 3. What actually runs after Command-S

![What actually runs after Command-S in Highlights?](current-cmd-s-pipeline.png)

*Command-S still saves in Highlights. Bob Mac Capture listens without consuming the key, waits for the save to settle, then runs a full-library `bob ref scan -a -w` that plans every PDF.*

Rendered with Mermaid CLI 12.0.0 (PDF-mirroring config, DejaVu Sans, `useMaxWidth: false`). SVG 544.328 × 814 px, fit scale 100%.

### 3.1 The listener does not bind the key

`HighlightsSaveKeyMonitor` (bob-mac-capture) installs only while Highlights is frontmost, Accessibility is trusted, and **Scan after ⌘S in Highlights** is on (default on). The comment on the type is the contract:

> Observes Command-S passively while Highlights is frontmost. The original key event is never consumed, modified, or re-posted.

`AppKitGlobalKeyMonitorInstaller` calls `NSEvent.addGlobalMonitorForEvents(matching: .keyDown, ...)`. Global monitors observe; they do not take the event. Docs agree: `docs/keyboard.md` "the key reaches Highlights unchanged"; `docs/permissions.md` "It never consumes or re-posts the key."

So the keymap in the request is this overlay, not a Highlights app shortcut and not a Hammerspoon bind.

### 3.2 The overlay already knows which PDF, then throws the path away

On Command-S it reads the front tab through Accessibility (`snapshot.currentTab?.documentPath` in `AppDelegate.swift`). `HighlightsSaveScanScope.isLibraryDocument` keeps the cycle only when the path is under vault `lib/` or `xlib/`. An outside path disarms. A missing path is *permissive*: the comment says "a scan is harmless when Accessibility could not resolve the selected document," and the full library scan still runs.

`onScan` is `{ model?.requestScan(origin: .highlightsSave) }`. The path is not forwarded. `RefsLibrary.runScanPass` always calls `fetcher.scan()`, and origin only changes queueing (Highlights-save may queue one follow-up; panel Command-S ignores a busy lane).

### 3.3 The argv is a full attended writing scan

`BobRefsFetcher.scan()`:

```swift
var arguments = ["ref", "scan", "-w", "-f", "json"]
let sendAttended = !client.attendedFlagKnownUnsupported
if sendAttended {
    arguments = ["ref", "scan", "-a", "-w", "-f", "json"]
}
```

Timeout 300 s on lane `refs-scan`. The comment above that constant is leftover from the hook era:

> A scan takes seconds: the hook can wait out SSH timeouts and a 347-PDF scan takes about 8 s, so the scan lane allows 5 minutes.

`docs/refs.md` states the same command and the same 8 s / ~350 PDF figure, plus the settle timings (1 s / 2.5 s / 10 s).

`bob ref scan` accepts no PDF operands today (`docs/highlights-ref-sync.md`: `bob ref scan [-b|--bob-dir PATH] … [-w|--write-pdfs] …`). `bob ref sync <pdf>` is the one-PDF cousin: no `-f json`, no `-a`, no `-n`. Mac Capture never calls it.

### 3.4 `-a -w` on an open PDF is a second save/reload when the marker moved

`MarkerWriteSession::for_scan(attended: true)` sets `ReadingHoldMode::Exempt`. Attended scans skip the "you are reading" hold. Live config has `coordinate_pdf_writes: true`. `decisions:open-pdf-writes-are-coordinated`: each marker write is one bounded `.forMerging` request — Highlights saves unsaved annotations, bob writes on top of the fresh bytes, Highlights reloads the same tab.

`execute_pdf_sync` skips that wrapper when `!plan.marker_write_needed`. Annotation-only saves often leave the page-1 marker (status, parent, title) unchanged, so many Highlights-save scans will plan for ~8 s and then write notes without coordinating. When `status_sync: pending` (for example after `bob ref today`), the same gesture *will* coordinate-write the PDF the user just saved, and Highlights will hitch again after the plan.

The 15-minute tick already exists to catch those marker writes (`docs/tick.md`: refs child is `bob ref scan -w`, no `-a`, so it *will* hold while you read).

---

## 4. Remote apollo/athena work is already gone

The request’s working hypothesis: Command-S is slow because bob syncs PDFs from apollo and athena. That was true of `bob_xlib_pull`. It is not true of today’s binary or config.

| Layer | What it does now |
| --- | --- |
| Chezmoi `9ee5fd2a` (2026-10-18) | `feat(chezmoi)!: retire cross-host highlights intake bridge`. Deleted 282-line `bob_xlib_pull`. Breaking note: drain queued references on the host that owns them with `bob ref scan -i`. |
| `home/.chezmoiremove` | `bin/bob_xlib_pull` |
| `home/dot_config/bob/config.yml` | No `pre_scan_hook`. Comment: "Each host drains its own xlib/ with bob ref scan --intake-only." `coordinate_pdf_writes: true`. `tick.steps.refs: 15m`. |
| Athena / apollo | `bob-ref-intake.timer` → `bob-ref-intake.service` → `bob ref scan --intake-only` |
| Mac | `bob tick` every 5 minutes; refs step runs `bob ref scan -w` when the lib/xlib fingerprint changed, or at least every 6 hours (`src/native/tick/gates.rs`). A configured pre-scan hook would force every scheduled refs run; none is configured, so `refs_hook_configured()` is false. |
| `bob ref scan -i` | Skips the annotation pass *and* the pre-scan hook (`intake_only_arg` help). |
| `bob ref scan -n` | Already ignores `highlights.pre_scan_hook`. Only `scan` and `doctor` honor it; a parent `--no-hooks` before `sync` is accepted and ignored. |

`decisions:references-are-ingested-at-birth`: the creating host files the PDF, note, and reading task under `bob_sync.lock` → `scan.lock`. Annotation sync stays the Mac’s full scan. Git vault-sync carries a complete reference to the other hosts. The Mac does not rsync xlib queues from Linux.

The 300 s scan timeout and the "hook can wait out SSH timeouts" comment are fossils of `bob_xlib_pull`. They describe a cost the Highlights overlay no longer pays.

A new `--remote-hosts` / `--no-remote` flag would therefore skip an empty hook and leave the full-library plan untouched. The user’s *instinct* (Highlights Command-S should skip cross-host work) is already how intake is split by caller: targeted save-scan skips intake; panel Command-S and tick keep the full scan. The missing piece is targeting the saved PDF.

---

## 5. Critique of the proposed flag

The proposal: make remote-machine PDF work conditional on a CLI flag, and pass that flag from the Highlights Command-S integration.

**What is right about the instinct**

- Highlights Command-S is a "this PDF just saved" gesture. It should stay off the network and off the rest of the library.
- The Mac Capture integration is the right place to choose a cheaper argv. `decisions:mac-capture-is-a-thin-client`: the app spawns `bob` and decodes JSON; it does not reimplement scan.

**What is wrong about the mechanism**

1. **The expensive work is local.** `prepare_full_scan` always calls `plan_xlib_intake` and then plans the library. That is disk and CPU on the Mac, on the order of 8 s, independent of Tailscale.
2. **The flag would duplicate `-n`.** If a hook ever comes back, `-n` already skips it on `scan`. A second "no remote" switch is another knob with the same effect on a hook and no effect on planning.
3. **Threading a new flag through Mac Capture still runs `-a -w` on every PDF.** Origin is already plumbed (`RefsScanOrigin.highlightsSave` vs `.panelKey`) and ignored at argv construction. The cheaper change is a different argv per origin, not a new bob-cli remote mode.
4. **Keeping `-w` on this gesture fights `decisions:open-pdf-writes-are-coordinated`.** Coordination is the right protocol for *unattended* marker writes against an open document. Asking Highlights to save-and-reload the tab the user just saved is how a "few seconds" freeze appears *after* the native save.

---

## 6. Options

| Option | What it does | Cost of the Highlights-save gesture | Verdict |
| --- | --- | --- | --- |
| **A. Targeted `bob ref scan` operands** | `bob ref scan` accepts optional PDF paths. Highlights-save passes the Accessibility path, omits `-w`, keeps `-f json`. | Settle wait + one-PDF plan (~0.08 s in Oct 2026) | **Recommended.** One JSON contract, thin client, additive CLI. |
| **B. Call `bob ref sync <abs-path>`** | One-PDF command that already exists. | Same order of magnitude as A, if the path is absolute | Weaker. No JSON schema 1, no `-a`/`-n`, and `required_path` only expands `~` (relative `lib/…` still looks like a new note; Oct 2026 reproduced this). Mac Capture would grow a second decode path. |
| **C. New remote-hosts flag** | Gate apollo/athena work. | Still ~8 s | Misses the cost. Hook already absent. |
| **D. Drop `-w` only, keep the full scan** | Avoids coordinated reload of the open tab. | Still ~8 s plan | Fixes one freeze mode, leaves the "command is slow" complaint. |
| **E. Disable the Highlights overlay** | Only Bob Refs Command-S and tick scan. | Zero from this keymap | Loses "save, then the note updates." The setting already exists (`refsScanOnHighlightsSave`). Turning it off is a workaround, not a design. |
| **F. Shorten the settle wait only** | Fire sooner. | Still ~8 s after a shorter wait | The wait is there so Highlights can flush. Targeting makes the wait the remaining cost, which is the right remaining cost. |

Option A is the one that matches both symptoms: the command becomes a one-PDF import, and bob stops asking Highlights to save the same file again.

---

## 7. Recommended split

![Which command should each Highlights gesture run?](recommended-gesture-split.png)

*Highlights Command-S should import annotations from the saved PDF only. Bob Refs Command-S and the 15-minute tick keep the full library scan. The remote-host flag idea addresses a hook retired in October 2026.*

Rendered with Mermaid CLI 12.0.0. SVG 783.667 × 562 px, fit scale 83.3%.

### 7.1 Highlights Command-S (save overlay)

After the existing settle wait, run a **targeted note import** of the front-tab PDF:

- Pass the absolute Accessibility path (already resolved, currently discarded).
- Omit `-w`. Sidecar → note annotation sync does not need marker write-back. Marker catch-up belongs on the tick, which already runs `bob ref scan -w` once the save changes the lib fingerprint.
- Keep `-f json` so Just scanned / holds / failures stay on the existing schema 1 decoder.
- Pass `-n` as hygiene so a future hook cannot sneak onto this gesture.
- If Accessibility returns no path, **skip** (today this case full-scans). The user still has Bob Refs Command-S for an explicit full scan. Paying ~8 s because the tab path was empty is how "unknown is harmless" became expensive.

Expected remaining latency: 1–2.5 s settle (10 s cap on a noisy library) plus ~0.1 s of bob. The native Highlights save hitch at the key is unchanged; bob cannot remove it.

### 7.2 Bob Refs Command-S (panel)

Leave `bob ref scan -a -w -f json`. This is the "scan for new references now" key (`docs/refs.md` keyboard table). It should still take intake, plan the library, and write markers with attended coordination. `-a` is correct here: the user asked, so do not hold for reading.

### 7.3 Fifteen-minute tick

Leave `bob ref scan -w` without `-a` (`docs/tick.md`, `config.yml` `tick.steps.refs: 15m`). Unattended scans hold while Highlights is frontmost and input is fresh (`editor_active`). That is the coordinated-write policy working as designed.

### 7.4 Why extend `scan` rather than switch the overlay to `sync`

Mac Capture is a thin client of the **scan report** (`docs/protocol.md`, `docs/refs.md`: schema version 1, `held[]`, `notes[].marker_write`, Darwin `org.bobs.bob.ref.scan-finished`). `bob ref sync` speaks human text and has no format flag. Adding JSON to `sync` is a second contract. Adding optional PDF operands to `scan` is additive: no-operand `scan` stays byte-identical; `scan PDF…` emits the same schema with a one-row plan.

CLI rules: prefer positional PDFs over a new long option (a new public long option would also need a short alias). Canonicalize before `pdf_path_metadata` so a relative `lib/…` cannot look like an out-of-library create. `--intake-only` should refuse operands (intake is the xlib queue, not a named library PDF).

---

## 8. Implementation notes for whoever ships this

These are design constraints, not a patch.

**bob-cli**

- `scan_command` / `with_scan_args`: optional remaining `PDF…` values, same `pdf_arg` parser, not required.
- When operands are present: skip `plan_xlib_intake` for the rest of the library; plan only the canonicalized paths; still honor `-d`, `-f`, `-w`, `-n`, `-j`.
- xlib edge: `HighlightsSaveScanScope` treats `xlib/` as in-scope. Saving a queued PDF should ingest *that* file (the create-at-birth leftover path), not annotation-sync a PDF that has no library slot yet. A library `lib/` path should skip intake.
- Path canonicalization belongs in bob (`required_path` today only expands `~`). Mac Capture should still pass the absolute `documentPath`.

**bob-mac-capture**

- `BobRefsFetcher.scan` needs an origin- or path-aware argv. Today origin never reaches the fetcher.
- Highlights-save: `ref scan -n -f json -- <abs-pdf>` (no `-w`, no `-a` once `-w` is off).
- Panel: keep `ref scan -a -w -f json`.
- Unknown path: do not start a scan.
- Rewrite the `scanTimeout` comment. 300 s is a hook-era budget; a targeted scan can use a much smaller timeout (30 s is already the server-side scan coordination cap). Keep a longer budget on the panel full scan.
- Setting copy in `SettingsView.swift` ("Runs `bob ref scan -a -w` once Highlights finishes saving") will be wrong the day the overlay stops passing `-w`.

**docs**

- `docs/highlights-ref-sync.md` usage line for `scan`.
- bob-mac-capture `docs/refs.md` "Scan after saving in Highlights" (today it documents the full-library `-a -w` command and the 8 s figure).
- `just docs-gen` for clap help.

**What to leave alone**

- `coordinate_pdf_writes: true` and the `.forMerging` protocol. They are the right answer for tick and for panel Command-S (`decisions:open-pdf-writes-are-coordinated`).
- Per-host `bob ref scan --intake-only` on athena/apollo. That is ingest-at-birth’s drain, unrelated to this keymap.
- The settle wait. It exists so the sidecar and PDF bytes exist before import. A later polish can watch *that PDF’s* mtime instead of any library event; it is optional once the plan is one file.

---

## 9. How to confirm on the Mac

This report did not time a live Highlights save on the Mac. The 8 s / 0.08 s figures are from bob-mac-capture comments and from `research:202610/ref_create_auto_ingest_across_tailnet/ref_create_auto_ingest_across_tailnet.md`. Re-measure before calling the fix done:

1. In Highlights, save a library PDF. Note hitch at the key (native save) versus hitch after ~1 s (overlay).
2. Activity Monitor / `sample`: `bob ref scan` should appear after the settle wait, with argv currently `-a -w -f json` and no PDF operand.
3. Time `bob ref scan -a -w -f json` vs `bob ref sync <abs-path>` vs a future `bob ref scan -n -f json -- <abs-path>` on the same vault.
4. After the change: Highlights Command-S should import new highlights into the note without a coordinated tab reload; a pending `status_sync` should still clear on the next tick `bob ref scan -w`.

---

## 10. Sources

**Decisions (read for this report)**

- `decisions:mac-capture-is-a-thin-client` — spawn `bob`, decode JSON, do not reimplement scan.
- `decisions:open-pdf-writes-are-coordinated` — `.forMerging`, 10 s / 30 s, holds, cron keeps `-w`.
- `decisions:references-are-ingested-at-birth` — creating host files the reference; Mac owns annotation sync.

**bob-cli**

- `src/native/highlights_ref/cli.rs` — `scan` has no PDF operand; `sync` requires one; `-n` / `-a` / `-w`.
- `src/native/highlights_ref/scan_plan.rs` — `prepare_full_scan` always `plan_xlib_intake` then the library.
- `src/native/highlights_ref/scan_apply.rs` — hook, then prepare, then writes.
- `src/native/highlights_ref/marker_write.rs` — `for_scan(attended)` → `Exempt`; skip coordination when `!marker_write_needed`.
- `src/native/highlights_ref/pdf_write_policy.rs` — 10 s / 30 s budgets.
- `src/native/highlights_ref/hooks.rs` — hook runs from `BOB_DIR` with no locks held.
- `src/native/highlights_ref/note.rs` — `required_path` expands `~` only.
- `src/native/tick/gates.rs` — refs fingerprint over `lib/` + `xlib/`; hook forces scheduled runs; 6 h full-scan ceiling.
- `docs/highlights-ref-sync.md` — scan vs sync vs intake-only; PDFs open in Highlights.
- `docs/tick.md` — refs child `bob ref scan -w`, 15 m, 30 m budget.

**bob-mac-capture**

- `Sources/BobMacCapture/HighlightsSaveKeyMonitor.swift`
- `Sources/RefsCore/HighlightsSaveScan.swift`
- `Sources/RefsCore/RefsFetching.swift` (`scanTimeout` 300 s, argv)
- `Sources/BobMacCapture/Refs/RefsLibrary.swift` (`runScanPass` ignores origin for argv)
- `Sources/BobMacCapture/AppDelegate.swift` (path read, path discarded)
- `docs/refs.md`, `docs/keyboard.md`, `docs/permissions.md`, `docs/protocol.md`

**chezmoi**

- `9ee5fd2a` 2026-10-18 retire `bob_xlib_pull`
- `home/dot_config/bob/config.yml`
- `home/.chezmoiremove`
- `home/dot_config/systemd/user/bob-ref-intake.{timer,service}`

**Prior independent research**

- `research:202610/ref_create_auto_ingest_across_tailnet/ref_create_auto_ingest_across_tailnet.md` — ingest at birth; 7–8 s full scan vs 0.07–0.08 s one-PDF sync; retire Mac `bob_xlib_pull`.
- `research:202610/highlights_open_pdf_coordinated_marker_writes/highlights_open_pdf_coordinated_marker_writes.md` — `.forMerging` save-then-reload; `-a` never holds.

**Glossary**

- `glossary:ref-panel` — Bob Refs Command-S runs `bob ref scan -a -w`.
