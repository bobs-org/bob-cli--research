# Better Versions in the Capture Panel (`^better-versions`) — Design Research & Critique

**Task:** `~/bob/bob.md` (`^better-versions`, linked from `[[done/bob_done#^cap-panel-title]]`, created 2026-12-10)
**Scope:** `bob-cli`, `bob-mac-capture`, and cross-repo consumers (`scripts/dev/bob-host-currency`, `bob-plugins`)
**Governing decisions:** `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`

---

## Executive Summary

**Yes — `^better-versions` is a strong, high-leverage improvement, not cosmetic polish.** The original `^cap-panel-title` implementation (`bob-mac-capture` commit `a0631921`) proved the titlebar mechanics, identity-cached `bob-version` lane, and first-show accent highlight, but left three real operational gaps for a `master`-tracking workflow:

1. **Redundant chrome:** `[b•] B O B (0.8.0)` repeats the Bob identity right next to the geometric bullet-`b` icon (`StatusItemGlyph`) inside a 28 pt macOS titlebar where horizontal calm matters.
2. **Stale `master` version:** `bob-cli` currently has **130 commits** past `v0.8.0`, yet `bob --version` prints `bob 0.8.0` for every single one of them. Consequently, the existing `BobVersionAcknowledgement` accent highlight is effectively dead on `master`, and `just install-all` produces zero visual confirmation in the Capture Panel.
3. **Invisible, unversioned Mac app:** `bob-mac-capture` has **0 git tags**, **926 commits**, and a hardcoded `0.1.0` / `1` in `Resources/Info.plist`. When a Swift change lands and `just install` restarts the app, nothing in the panel or Settings proves the new bundle took over.

**However, implementing the three task bullets literally would hit several traps** (runtime git probing like `sase` fails for compiled binaries; `sase`'s `+untagged` fallback and 9-char hashes would bloat an untagged 926-commit Mac app into noisy ~65-character titlebar strings; naive `CARGO_PKG_VERSION` replacement would leak `~/.cache/bob-cli/scripts/` directories, expose private SHAs in HTTP `User-Agent` headers, and break `scripts/dev/bob-host-currency`).

**Recommended solution in one sentence:** Stamp SemVer 2.0.0 commit-unique build metadata (`<tag>+<dist>.g<sha7>[.dirty]`, or `<base>+<total>.g<sha7>[.dirty]` when untagged, with clean `<tag>` on exact release tags and count-free/base fallbacks for shallow clones and tarballs) at **build time** via `bob-cli/build.rs` and `bob-mac-capture/Scripts/bundle.sh` (`Info.plist`), then render a centered, mouse-transparent titlebar cluster — **`[b•] │ CLI 0.8.0+130.g9b60a31 · MAC 0.1.0+926.gca8f86c`** — using two-tier typography (`.secondary` release core + quieter `.tertiary` monospaced build tail + amber `.dirty` tag) and **independent per-component update highlights** on first show, backed by selectable copyable rows in **Settings › Bob**.

---

## 1. Current State Audit

### 1.1 What `^cap-panel-title` Built (2026-12-09)

Commit `a0631921` (`feat(mac-capture): show BOB (<version>) in the capture panel title`) laid an unusually clean foundation across `CaptureCore` and `BobMacCapture`:

- **Title overlay (`CapturePanelTitleView.swift`, `CapturePanelView.swift:766-788`):** Centered horizontally at `geo.size.width / 2` and vertically on `titlebarControlsCenterY` (measured from `standardWindowButton(.closeButton)` so it sits dead-level with the macOS traffic lights). It is `.allowsHitTesting(false)` with a mouse-transparent `CapturePanelTitleAnchorView` so dragging the titlebar and editor focus are untouched.
- **Icon (`StatusItemGlyph.swift`):** A code-drawn monochrome template `18×18 pt` lowercase `b` with a centered bullet (`.ready`) or exclamation mark (`.bobUnresolved`). Drawn in code because `Scripts/bundle.sh` copies only the executable and `Info.plist`.
- **Independent version lane (`BobVersionStore.swift`, `BobProcessClient.swift:1306-1317`):** Runs `bob --version` on a dedicated non-cancelling `bob-version` lane (5 s timeout). Launch prefetches; panel show checks `client.identityToken` (stat fingerprint) on a detached `.utility` task and spawns nothing when the binary is unchanged; `Recheck Bob` resets the cache. Zero synchronous `stat` or subprocess work on the hotkey path (`decisions:capture-keystrokes-have-latency-budgets`).
- **Parser (`BobVersion.swift`):** Accepts first non-empty line `bob <v>` or `<v>` matching `^[0-9]+\.[0-9]+(\.[0-9]+)?([-+][0-9A-Za-z.+-]+)?$` up to `maxLength = 32`. **Important discovery:** this regex *already* accepts SemVer build metadata like `0.8.0+130.g9b60a31.dirty` (24 chars), so upgrading `bob-cli` will not break older `Bob Mac Capture.app` installs!
- **First-show highlight (`BobVersionAcknowledgement.swift`):** Pure state machine persisted under `UserDefaults` key `bobVersionAcknowledged`. First run acknowledges silently; a changed version renders `Color.accentColor` semibold on the first show where it is visible, then persists and settles to `.quiet` on hide.

### 1.2 Where Both Repositories Stand Today

| Dimension | `bob-cli` | `bob-mac-capture` |
|---|---|---|
| Artifact type | Compiled Rust binary (`~/.cargo/bin/bob`, GitHub Releases, future crates.io) | Compiled, codesigned Swift `.app` (`~/Applications/Bob Mac Capture.app`) |
| Current static version | `Cargo.toml` `0.8.0` (owned by `release-plz` daily train) | `Resources/Info.plist` `CFBundleShortVersionString = 0.1.0`, `CFBundleVersion = 1` |
| Git tags | `v0.2.0` … `v0.8.0` (plus `bob-obsidian-assets-v0.1.0`) | **None (0 tags)** |
| Commits on `master` | 3,306 total; **130 since `v0.8.0`** (`9b60a310`) | **926 total** (`ca8f86cf`) |
| Daily update path | `just install` (`[profile.local-install]`, incremental) / `just install-all` | `just install` (`Scripts/install.sh` → `Scripts/bundle.sh`) / `just install-all` |
| CI checkout depth | `release.yml`: `fetch-depth: 0`; `release-binaries.yml`: `refs/tags/vX.Y.Z` (shallow at exact tag) | `.github/workflows/ci.yml`: `actions/checkout@v4` (default `fetch-depth: 1`, shallow!) |
| Non-git build paths | `cargo package` / crates.io `.crate` tarball (no `.git`) | Mac scratch compile per `AGENTS.md` (rsync without `.build`/`.git`) |

### 1.3 How `sase` Does Commit-Unique Versions (and What Transfers vs. Doesn't)

Inspecting `sase/src/sase/version/` (`_display.py`, `_git.py`, `_collector.py`, `_sources.py`, `render.py`) reveals how `sase` produces strings such as `0.19.0+554.gdb1149c40`:

1. **Tag discovery:** `git describe --tags --match 'v[0-9]*' --abbrev=0 HEAD` — matches `v`-prefixed numeric tags only (naturally skipping non-root tags like `bob-obsidian-assets-v0.1.0`).
2. **Distance:** `git rev-list --count <tag>..HEAD`. Explicitly treats a failed probe as `unknown`, never `0`, so a broken probe never falsely claims an exact release.
3. **Short commit & dirty flag:** `git rev-parse --short=9 HEAD` and `bool(git status --porcelain)`.
4. **Formatting (`derive_display_version`):**
   - Reachable `v*` tag, `distance == 0`, clean → `<tag_version>` (e.g. `0.19.0`).
   - Reachable `v*` tag, `distance > 0` or dirty → `<tag_version>+<distance>.g<short>[.dirty]` (e.g. `0.19.0+554.gdb1149c40`).
   - No reachable `v*` tag → `<base_version>+untagged.g<short>[.dirty]`.
   - No git metadata → `<base_version>`.

**Crucial difference from `sase`:** `sase` is an **editable Python install** whose `direct_url.json` points directly to the live git working tree (`~/projects/github/sase-org/sase/src/sase`), so probing `git` at *runtime* truthfully describes the running code. By contrast, `bob` and `Bob Mac Capture.app` are **compiled binaries copied out of their repositories** into `~/.cargo/bin` and `~/Applications`. Probing git at runtime would either fail (no checkout path) or **lie** (reporting whatever commit `~/projects/github/bobs-org/*` currently has checked out, even if the installed binary was built days earlier). Therefore, Bob should adopt `sase`'s **version grammar**, NOT its runtime git probing: both repos must **stamp git metadata at build time** into the compiled artifact itself.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

Overall verdict: **The core vision is right on target.** Removing `"BOB"`, showing both `bob-cli` and `bob-mac-capture` versions, and making versions commit-unique directly solve the real failure modes of running two rapidly moving `master`-tracking repos behind a thin-client boundary (`decisions:mac-capture-is-a-thin-client`).

At the same time, a thorough critique uncovers **seven justified adjustments** to the raw requirements in `^better-versions`:

| # | Original Requirement / Assumption | Critique | Justified Adjustment |
|---|---|---|---|
| **1** | "see how the `sase` project does this for inspiration" | `sase` probes git at runtime because it uses editable Python installs. Compiled Rust/Swift artifacts live outside their repos and diverge from checkout `HEAD` the moment you `git pull` without installing. | **Stamp at build time** (`bob-cli/build.rs` and `bob-mac-capture/Scripts/bundle.sh` → `Info.plist`). Borrow `sase`'s SemVer `+build` format, not runtime probing. |
| **2** | Literal `sase` untagged fallback (`+untagged.g<sha>`) | `bob-mac-capture` has **0 tags** and 926 commits. Showing `0.1.0+untagged.gca8f86cf` every day looks like a broken build, wastes 9 characters in a tight titlebar, and loses monotonic commit progress. | When no `v[0-9]*` tag is reachable in a full repo, use **total commit count** (`0.1.0+926.gca8f86c`). In a **shallow clone**, omit the count (`0.1.0+gca8f86c`) so CI never fabricates `+1`. Outside git, fall back to base SemVer (`0.8.0` / `0.1.0`). |
| **3** | `sase`'s 9-char short SHA (`--short=9`) + uniform titlebar typography | Two 9-char strings with `.dirty` (`~66 chars`) crowd the `620 pt` minimum panel width and read like a terminal build log in a calm capture window. | Use **`--short=7`** (GitHub standard; auto-extends on collision; saves 4 chars / ~24 pt across the pair — or `--short=8` if Bryan prefers exact `git log --oneline` parity), and render **two-tier typography** (`.secondary` release core + quieter `.tertiary` monospaced build tail + soft amber `.dirty`). |
| **4** | Implicit `[b•]` = Mac version vs. explicit labels | Removing `"BOB"` might tempt dropping the `MAC` label (`[b•] 0.1.0+926.gca8f86c · >_ 0.8.0+130.g9b60a31`). That breaks semantically whenever `bob` (the CLI!) is unresolved and `[b•]` turns into `[b!]` right beside the *Mac* version. | Keep `[b•]` as the leading Bob emblem separated by a subtle hairline, followed by explicit symmetrical 3-letter micro-labels **`CLI`** and **`MAC`**, with **independent per-component update highlights** (`bobVersionAcknowledged` + `bobMacVersionAcknowledged`). |
| **5** | Clicking/hovering the titlebar for details or copy | `CapturePanel` is a `.nonactivatingPanel` with an active `NSTextView` and local key monitor (`CaptureKeyCommandRouter`), and the 28 pt titlebar is the window drag strip (`.allowsHitTesting(false)`). Adding interactive popovers to the titlebar risks drag regressions and focus steal. | Keep the titlebar strictly **mouse-transparent** (`allowsHitTesting(false)`). Put selectable, copyable full versions plus a one-click **Copy Versions** button in **Settings › Bob** (and keep full strings in `panel.title` and VoiceOver). |
| **6** | Replacing every `CARGO_PKG_VERSION` / `CFBundleShortVersionString` indiscriminately | Putting commit hashes into `script_cache_dir()` leaks a new `~/.cache/bob-cli/scripts/` directory on every commit; putting them in `fetch.rs`'s HTTP `User-Agent` leaks local commit/dirty state to third-party servers; putting `+...` into `CFBundleShortVersionString` violates Apple's numeric plist contract (`plutil`, LaunchServices, `SMAppService`, `SnoozeWakeNotifierClaim`). | Split **release version** (`CARGO_PKG_VERSION`, `CFBundleShortVersionString`) from **build version** (`BOB_BUILD_VERSION`, `Info.plist:BobAppVersion`). Set `CFBundleVersion` to the numeric commit count (`926`). |
| **7** | Adding a full `bob version` subcommand (like `sase version`) vs. upgrading `bob --version` | Adding a top-level `bob version` subcommand touches help goldens, completion engine, command catalog, and docs (`cli_rules.md`) without being needed by the Capture Panel. Meanwhile, changing `bob --version` *will* break `scripts/dev/bob-host-currency:310`'s strict `sed` regex unless updated in the same phase. | Upgrade **`bob --version` / `-V`** directly (zero protocol changes, backward-compatible with older Mac apps!) and **update `scripts/dev/bob-host-currency`** in the same `bob-cli` phase. Defer a rich `bob version` fleet-inventory command to a separate task if ever desired. |

---

## 3. Design Deep Dive & Option Trade-offs

### 3.1 Version String Grammar (Shared Across Both Repos)

Both `bob-cli` and `bob-mac-capture` should derive their canonical build version using one identical, deterministic table:

| Build Context | Example (`bob-cli`) | Example (`bob-mac-capture`) | SemVer 2.0.0 Valid? | Notes |
|---|---|---|---|---|
| **Exact clean `v*` tag** (`distance == 0`, clean) | `0.8.0` | `1.0.0` *(if ever tagged)* | Yes | Matches `release-binaries.yml` (`bob --version` matches tag) and `sase`. |
| **Tagged repo, ahead or dirty** (`distance > 0` or dirty) | `0.8.0+130.g9b60a31`<br/>`0.8.0+0.g9b60a31.dirty` | `1.0.0+4.gca8f86c`<br/>`1.0.0+4.gca8f86c.dirty` | Yes | Strictly monotonic between releases; unique per commit. |
| **Untagged full repo** (no reachable `v[0-9]*`, not shallow) | `0.8.0+3306.g9b60a31` | `0.1.0+926.gca8f86c`<br/>`0.1.0+926.gca8f86c.dirty` | Yes | Uses `git rev-list --count HEAD`; avoids ugly `+untagged` while preserving monotonic progress. |
| **Untagged shallow clone** (`--is-shallow-repository == true`) | `0.8.0+g9b60a31` | `0.1.0+gca8f86c` | Yes | Never lies with `+1`; handles CI `fetch-depth: 1` cleanly. |
| **Outside git** (crates.io `.crate` tarball, rsync without `.git`) | `0.8.0` | `0.1.0` | Yes | Clean fallback; `cargo package` and `AGENTS.md` Mac scratch builds never fail. |

**Short SHA length trade-off (7 vs. 8 vs. 9 hex chars):**
- **7 chars (`--short=7`, recommended):** Matches GitHub's UI standard, chunks cleanly at a glance, saves 4 characters (~24 pt) across the titlebar pair versus `sase`'s 9 chars, and Git automatically extends `--short=7` if an object prefix ever collides in the repository at build time.
- **8 chars (`--short=8`):** Matches `git log --oneline` in both `bob-cli` (`9b60a310`) and `bob-mac-capture` (`ca8f86cf`) today; adds only 12 pt across the pair. A trivial 1-digit preference knob if Bryan prefers exact `git log --oneline` parity.
- **9 chars (`--short=9`, `sase` default):** Designed for `sase`'s larger object store and wide terminal table; unnecessarily wide for a macOS titlebar holding two versions.

**Why `.dirty` without a working-tree content hash:**
Hashing every tracked/untracked file during `build.rs` or `bundle.sh` slows builds and introduces ignore-rule edge cases. Appending `.dirty` (matching `sase`) is instantaneous, guarantees any dirty build differs from its clean base commit, and flags uncommitted builds clearly in the UI.

**What about `bob-mac-capture`'s frozen `0.1.0` prefix?**
Because `bob-mac-capture` has no release train and 0 tags, `0.1.0+926.gca8f86c` keeps the static `0.1.0` base from `Resources/Info.plist`. Two honest choices exist:
- **Keep `0.1.0+926.gca8f86c` everywhere (recommended):** Zero manual version bumping (consistent with the lesson behind `decisions:bob-cli-releases-ride-a-daily-train`), 100% uniform SemVer grammar across both repos, and the moment `bob-mac-capture` ever adds a `v*` tag, the exact same script transitions cleanly to `<tag>+<dist>.g<sha>` with zero code changes.
- **Alternative (compact untagged display):** Omit `0.1.0+` in the *titlebar only* while untagged (`MAC r926.gca8f86c`), keeping `0.1.0+926.gca8f86c` in `Info.plist` and Settings. Slightly cleaner (-6 chars) if Bryan dislikes seeing `0.1.0`, at the minor cost of displaying two different strings for the same build.

---

### 3.2 Build-Time Stamping Mechanics

#### A. `bob-cli` (Rust `build.rs`)

Add a small, stdlib-only `build.rs` (zero new crate dependencies) that emits:
- `cargo::rustc-env=BOB_BUILD_VERSION=<derived>` (fallback: `CARGO_PKG_VERSION`)
- Optional override: `cargo::rerun-if-env-changed=BOB_BUILD_VERSION` (supports deterministic testing and CI overrides).

**Worktree-safe `rerun-if-changed` discipline (critical for SASE workspaces and incremental builds):**
1. Resolve git dirs with `git rev-parse --git-dir` and `git rev-parse --git-common-dir` (handles normal checkouts, `git worktree`, and SASE ephemeral clones where `.git` may be a file).
2. Emit `cargo::rerun-if-changed=<git-dir>/HEAD`, the resolved symbolic ref path (`<git-common-dir>/refs/heads/<branch>`), `<git-common-dir>/packed-refs`, `<git-common-dir>/refs/tags`, and `<git-dir>/index`.
3. Also emit `cargo::rerun-if-changed=src`, `Cargo.toml`, and `Cargo.lock` so an unstaged Rust edit flips the `.dirty` bit accurately (the 3 git calls take ~12 ms total, and `bob_cli` only recompiles when `src/` changed or `BOB_BUILD_VERSION` actually changes!).
4. Add `"/build.rs"` to `Cargo.toml`'s explicit `include = [...]` list (`Cargo.toml:20-37`) and verify via `just package-check`.

**Interaction with the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`):**
- On the release bump commit `B`, `release-plz` tags `vX.Y.Z` at detached `HEAD` (`B`). `release-binaries.yml` checks out `refs/tags/vX.Y.Z`, where `distance == 0 && !dirty` → `bob --version` prints exact `bob X.Y.Z`.
- When `B` merges back into a moved `master` as merge commit `M`, `git rev-list --count vX.Y.Z..M >= 1` → a `master` build from `M` truthfully prints `X.Y.Z+<n>.g<M_sha>`, never impersonating the release!
- A crates.io install (`cargo install bob-obsidian`) unpacks a `.crate` tarball with no `.git` → `build.rs` falls back cleanly to `CARGO_PKG_VERSION` (`X.Y.Z`).

**Selective `BOB_BUILD_VERSION` vs. `CARGO_PKG_VERSION` audit across `bob-cli`:**

| Call Site | Use | Rationale |
|---|---|---|
| `src/runner.rs:2393` (`bob --version` / `-V`) | **`BOB_BUILD_VERSION`** | User-facing CLI version and `BobMacCapture`'s source of truth. |
| `src/native/completion/tree.rs:321` | **`BOB_BUILD_VERSION`** | Parity with `runner.rs` clap tree. |
| `src/native/catalog/assemble.rs:109` (`bob __catalog`) | **`BOB_BUILD_VERSION`** | Gives Obsidian `bob-command-mode` commit-unique provenance in its command sheet and run store for free. |
| `src/native/completion/{install,report}.rs` | **`BOB_BUILD_VERSION`** | Accurate installed version in completion status/manifest. |
| `src/native/highlights_ref/source_store.rs:436` | **`BOB_BUILD_VERSION`** | Exact commit provenance in `.bob` reference records. |
| `src/runner.rs:2549` (`script_cache_dir`) | **Keep `CARGO_PKG_VERSION`** | `embedded_assets_hash()` already invalidates script changes; putting commit SHAs here would leak a new cache directory on every commit. |
| `src/native/highlights_ref/fetch.rs:381` (HTTP `User-Agent`) | **Keep `CARGO_PKG_VERSION`** | Never leak private repo SHAs or `.dirty` state to external websites. |
| `src/native/vault_cache.rs:854,881` | **Keep `CARGO_PKG_VERSION`** | Already paired with `BuildIdentity` (canonical exe path + inode/mtime/size fingerprint). |

**Downstream fixer (`scripts/dev/bob-host-currency:310`):**
Currently `sed -n 's/^VERSION=bob \([0-9][0-9.]*\)$/\1/p'` rejects any `+build` suffix and prints `unknown`! Updating it to strip optional `+<build>` for SemVer comparison — and optionally extracting `.g<sha>` to verify `--commit` directly via `git merge-base --is-ancestor` — prevents a regression and makes fleet currency checks work natively on `master` hosts without throwaway vault probes.

#### B. `bob-mac-capture` (`Scripts/bundle.sh` `Info.plist` Stamping vs. SwiftPM Plugin)

We compared two mechanisms for baking `bob-mac-capture`'s version into the app:

| Criterion | Option S1: `Scripts/bundle.sh` stamps `Info.plist` *(Recommended)* | Option S2: SwiftPM `.buildTool()` Plugin generates Swift file |
|---|---|---|
| Codesigning integrity | Stamped into `.app/Contents/Info.plist` *before* `codesign --deep --strict` — cryptographically sealed. | Compiled into Mach-O binary — also sealed. |
| Linux `just portable-check` | Completely untouched. | Plugin builds on Linux too; extra cross-platform maintenance. |
| macOS CLT + Sandbox risk | **Zero.** Standard bash + `git` + `PlistBuddy` in `bundle.sh`. | **High.** SwiftPM build plugins run under Apple `seatbelt` sandbox (blocks `.git` reads/subprocesses) and have fragile incremental cache invalidation in SwiftPM. |
| Rebuild speed on `just install` | **Instant** — stamping `Info.plist` never forces Swift recompilation when only non-Swift files or commits changed. | Regenerating a `.swift` file forces Swift recompilation + relinking on every commit. |
| `AGENTS.md` scratch rsync (no `.git`) | Clean fallback to `0.1.0` / `1` without breaking `set -euo pipefail`. | Same if guarded, but harder to test. |
| External shell inspectability | `PlistBuddy -c 'Print :BobAppVersion' "~/Applications/Bob Mac Capture.app/Contents/Info.plist"` works without launching the app (`install_all` and diagnostics can read it!). | Opaque inside Mach-O binary. |

**Exact `Info.plist` keys stamped by `Scripts/bundle.sh` (mutating ONLY the copied bundle plist, never `Resources/Info.plist`):**
- `CFBundleShortVersionString`: stays clean numeric `0.1.0` (Apple LaunchServices / `plutil` / `SMAppService` / `SnoozeWakeNotifierClaim.swift` stay 100% valid).
- `CFBundleVersion`: monotonic numeric commit count (e.g. `926`, or `1` when shallow/non-git — Apple-compliant integer build number!).
- `BobAppVersion`: canonical commit-unique string (e.g. `0.1.0+926.gca8f86c` or `0.1.0+926.gca8f86c.dirty`, fallback `0.1.0`).
- `BobGitCommit`: full 40-char SHA (optional, omitted outside git — useful in Settings/Diagnostics).
- `BobGitDirty`: boolean (`true`/`false`, omitted outside git).

Also update `.github/workflows/ci.yml:17` from default shallow checkout to `fetch-depth: 0` (while keeping unit tests for shallow-clone fallback in `Scripts/test_bundle_version.py` so both paths stay verified).

```mermaid
---
title: "How do both versions flow to the Capture Panel?"
accTitle: "Two-repository version stamping and presentation flow"
accDescr: "bob-cli stamps BOB_BUILD_VERSION in build.rs for bob --version; bob-mac-capture stamps BobAppVersion in Info.plist via bundle.sh; BobVersionStore combines them with independent acknowledgements for the titlebar and Settings."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 230
---
flowchart TB
  subgraph CLI["bob-cli (Rust)"]
    direction TB
    BUILD_RS["`**build.rs**<br/>Stamps BOB_BUILD_VERSION`"]
    BOB_BIN["`**bob --version**<br/>Prints bob 0.8.0+130.g9b60a31`"]
    BUILD_RS -->|"compile-time env!"| BOB_BIN
  end

  subgraph MAC["bob-mac-capture (Swift / App Bundle)"]
    direction TB
    BUNDLE["`**Scripts/bundle.sh**<br/>Stamps Info.plist before codesign`"]
    PLIST["`**Bundle.main Info.plist**<br/>BobAppVersion + CFBundleVersion`"]
    BUNDLE -->|"PlistBuddy"| PLIST
  end

  subgraph STORE["Runtime State & UI"]
    direction TB
    VSTORE["`**BobVersionStore**<br/>Cached bob-version lane + app version<br/>Two independent acknowledgements`"]
    TITLE["`**CapturePanelTitleView**<br/>Bullet-b icon + CLI & MAC pair<br/>Per-component accent tint`"]
    SETTINGS["`**Settings › Bob & Window**<br/>Selectable values + Copy Versions`"]
    VSTORE ==>|"presentation"| TITLE
    VSTORE -->|"labels"| SETTINGS
  end

  BOB_BIN -->|"5s non-cancelling lane<br/>stat-identity cached"| VSTORE
  PLIST -->|"sync launch read"| VSTORE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class BUILD_RS,BOB_BIN,BUNDLE,PLIST muted
  class VSTORE focus
  class TITLE,SETTINGS outcome
  style CLI fill:none,stroke:#6B78C2
  style MAC fill:none,stroke:#6B7280
  style STORE fill:none,stroke:#3B78C2
```

*Figure 1: Both repositories stamp commit-unique versions at build time and feed **both** inputs (converging arrows mean both) into `BobVersionStore`, preserving the thin-client boundary (`decisions:mac-capture-is-a-thin-client`) and zero-latency hotkey path (`decisions:capture-keystrokes-have-latency-budgets`).*

---

### 3.3 Capture Panel Titlebar UX & Visual Craft

#### Layout Geometry Audit (`620 pt` Minimum vs. `760 pt` Default Width)

In `CapturePanelView.swift`, the macOS traffic lights end around `x ≈ 68–72 pt`, leaving a symmetric centered budget of `620 - 2 × 76 = 468 pt` at minimum width (`608 pt` at default `760 pt`).

We evaluated four titlebar layouts against this geometry:

1. **Centered Emblem + Paired Two-Tier Versions *(Recommended)*:**
   `[b•]  │  CLI 0.8.0+130.g9b60a31  ·  MAC 0.1.0+926.gca8f86c`
   - Clean width at 10–11 pt: **~302 pt** (leaves **83 pt** of air on each side at `620 pt` minimum width, **153 pt** at default `760 pt`).
   - Both dirty width: **~374 pt** (still leaves **47 pt** of air on each side at `620 pt`!).
   - Clears the zoom button effortlessly in `CapturePanelTitleLayoutTests` at both widths.
2. **Centered `[b•]` Emblem + Trailing Right-Aligned Versions *(Rejected)*:**
   - At `620 pt`, center `[b•]` ends at `x = 317 pt` and the 18 pt right margin sits at `x = 602 pt`, leaving only `~273 pt` on the right. Two commit-unique versions (~280–360 pt) **collide with the centered icon at `620 pt`** unless you hide the commit hashes (defeating requirement #3).
3. **Implicit `[b•]` as Mac Label + SF Symbol `terminal` (`>_`) as CLI *(Rejected)*:**
   - Saves ~24 pt, but when `bob` (the CLI!) is unresolved, `StatusItemGlyph` switches to `[b!]` right beside the *Mac* version — visually misleading. Also places two distinct micro-icons in one 11 pt line, creating visual clutter.
4. **Compact Version in Titlebar + Clickable Popover *(Rejected)*:**
   - Requires disabling `.allowsHitTesting(false)`, threatening titlebar window drag and risking focus/Escape interactions inside `.nonactivatingPanel` + `CaptureKeyCommandRouter`. Better served by **Settings › Bob** + Copy button.

#### Visual Grammar & Typography Spec (Making It Beautiful)

The secret to making commit-unique version metadata look like refined macOS 26 Liquid Glass craft rather than a debug banner is **deliberate typographic recession** plus **semantic color reserved exclusively for state changes**:

- **Emblem (`StatusItemGlyph`):** `14×14 pt` monochrome template glyph (up 1 pt from `13 pt` now that `"BOB"` is gone, balancing the 12 pt optical weight of the macOS traffic lights), `.secondary` when healthy, subtle `.orange` tint on `[b!]` when `bob` is unresolved.
- **Emblem Hairline:** `0.5 pt × 10 pt` vertical divider in `.quaternary` (`7 pt` padding on each side), framing `[b•]` as the window emblem rather than gluing it to `CLI`.
- **Component Micro-Label (`CLI` / `MAC`):** `9.5 pt` `.semibold` uppercase small-caps, `+0.5 pt` tracking, `.tertiary` ink — crisp, symmetrical 3-letter tags that echo the repo names `bob-cli` and `bob-mac-capture` and visually separate the labels from hex characters.
- **Release Core (`0.8.0`, `0.1.0`):** `11 pt` `.medium` `.monospacedDigit()`, `.secondary` ink — primary glanceable anchor.
- **Build Tail (`+130.g9b60a31`, `+926.gca8f86c`):** `10 pt` `.regular` `.monospaced()`, `.tertiary` ink (quiet baseline-aligned recession — readable when you look for it, invisible when you're focused on capturing a thought!).
- **Dirty Suffix (`.dirty`):** `10 pt` `.medium` `.monospaced()`, soft amber (`Color.orange.opacity(0.85)`) — unmistakably flags local uncommitted builds without screaming.
- **Pair Divider:** `·` (`U+00B7`) in `.quaternary`, `6 pt` horizontal padding.
- **Per-Component Updated Highlight (First Show Only):** When **only** `CLI` or **only** `MAC` changed since last acknowledgement, *that component alone* wraps in a whisper-subtle accent micro-capsule (`Color.accentColor.opacity(0.10)`, corner radius `4 pt`, `4 pt` horizontal / `1 pt` vertical padding) with `Color.accentColor` `.semibold` text (keeping zero vertical height growth so `CapturePanelTitleLayoutTests` proves identical editor eye-line across all states!). When the panel hides, the updated component acknowledges and settles back to quiet (`.easeInOut(duration: 0.18)`, instant under Reduce Motion).
- **Inactive Window Dimming:** Keeps `.opacity(controlActiveState == .key ? 1 : 0.5)`.
- **Color Contrast / Accessibility:** Under `colorSchemeContrast == .increased`, bump `.tertiary` build tails to `.secondary` and accent capsule fill to `0.18` opacity.

#### All Titlebar States at a Glance

```text
1. Everyday master (both clean, quiet):
   ● ● ●              [b•]  │  CLI 0.8.0+130.g9b60a31  ·  MAC 0.1.0+926.gca8f86c

2. Exact release tag for bob-cli, master for Mac:
   ● ● ●                 [b•]  │  CLI 0.8.0  ·  MAC 0.1.0+926.gca8f86c

3. Just updated bob-cli via `just install` (first show — ONLY CLI highlighted in accent):
   ● ● ●             [b•]  │  [CLI 0.8.0+131.g4f2a8c1]  ·  MAC 0.1.0+926.gca8f86c

4. Local uncommitted build on Mac (amber `.dirty` cue):
   ● ● ●           [b•]  │  CLI 0.8.0+130.g9b60a31  ·  MAC 0.1.0+926.gca8f86c.dirty

5. `bob` unresolved (amber `[b!]`, MAC still proudly shown):
   ● ● ●                [b!]  │  CLI unresolved  ·  MAC 0.1.0+926.gca8f86c

6. `bob` resolved but `--version` failed / unparseable:
   ● ● ●                 [b•]  │  CLI unknown  ·  MAC 0.1.0+926.gca8f86c
```

#### Secondary Surfaces (`Settings › Bob`, `panel.title`, VoiceOver, Refs Panel)

- **Settings › Bob (`SettingsView.swift`):** Replace the single `LabeledContent("Version", ...)` row with:
  - `bob CLI`: `0.8.0+130.g9b60a31` (`.font(.system(.body, design: .monospaced))`, `.textSelection(.enabled)`)
  - `Bob Mac Capture`: `0.1.0+926.gca8f86c` (`.font(.system(.body, design: .monospaced))`, `.textSelection(.enabled)`)
  - Compact **"Copy Versions"** button that copies `bob-cli 0.8.0+130.g9b60a31\nbob-mac-capture 0.1.0+926.gca8f86c` to the pasteboard (ideal for bug reports and agent prompts).
- **Window title (`panel.title`):** `"Bob — CLI 0.8.0+130.g9b60a31 · MAC 0.1.0+926.gca8f86c"` (clean Window Switcher / Mission Control identity).
- **VoiceOver (`accessibilityLabel`):** `"Bob, CLI 0.8.0+130.g9b60a31, updated, Mac 0.1.0+926.gca8f86c"` (concise, announces which component updated or failed).
- **Status-item tooltip (`StatusItemPresentation`):** Optionally append the Mac app version (`"Bob Mac Capture 0.1.0+926.gca8f86c"`), leaving the status-item menu item order untouched (`docs/capture-panel.md:12-18`).
- **Bob Refs panel (`RefsPanelView.swift`):** Intentionally untouched — it is a borderless Spotlight-style glass slab with no macOS titlebar.

---

## 4. Recommended Solution & Implementation Plan

Land in two clean, independently shippable repository phases (following `decisions:mac-capture-is-a-thin-client`: `bob-cli` first, then `bob-mac-capture`):

### Phase 1: `bob-cli` — Build-Time Commit-Unique Versioning

1. **Add `build.rs` and `src/version.rs`:**
   - Implement the shared derivation tree (`derive_build_version`) with worktree-safe `git rev-parse --git-dir` / `--git-common-dir` `rerun-if-changed` directives, `--match 'v[0-9]*'`, `--short=7`, shallow guard, and non-git fallback to `CARGO_PKG_VERSION`.
   - Expose `pub fn build_version() -> &'static str` (`env!("BOB_BUILD_VERSION")`) alongside `CARGO_PKG_VERSION`.
   - Add `"/build.rs"` to `Cargo.toml`'s `include` list.
2. **Wire selective call sites:**
   - Switch `src/runner.rs:2393` (`--version` / `-V`), `src/native/completion/tree.rs:321`, `src/native/catalog/assemble.rs:109`, `src/native/completion/{install,report}.rs`, and `src/native/highlights_ref/source_store.rs:436` to `build_version()`.
   - Explicitly **keep `CARGO_PKG_VERSION`** in `src/runner.rs:2549` (`script_cache_dir`), `src/native/highlights_ref/fetch.rs:381` (HTTP `User-Agent`), and `src/native/vault_cache.rs:854,881`.
3. **Update `scripts/dev/bob-host-currency`:**
   - Fix line 310's `sed` regex so `bob 0.8.0+130.g9b60a31` parses cleanly instead of becoming `unknown`, and extract `.g<sha>` when present to verify `--commit` ancestry directly on `master`-tracking hosts.
4. **Tests & verification:**
   - Unit-test all 5 derivation branches (exact tag, ahead, dirty, untagged full, untagged shallow, non-git) in `src/version.rs`.
   - Update `tests/cli/help.rs`, `tests/cli/catalog.rs`, and `tests/cli/completion/lifecycle.rs` to assert `build_version()`.
   - Run `just check`, `just check-scripts`, and `just package-check` (verifying `build.rs` packages cleanly and builds from the extracted `.crate` without `.git`!).

### Phase 2: `bob-mac-capture` — Bundle Stamping, Dual-Version Model & Titlebar Redesign

1. **Bundle stamping (`Scripts/bundle.sh` + `Scripts/version-info.sh` helper):**
   - Compute `BobAppVersion`, numeric `CFBundleVersion`, `BobGitCommit`, and `BobGitDirty` using the exact same derivation rules as `bob-cli/build.rs`, guarded so a non-git scratch rsync (`AGENTS.md`) cleanly falls back to `0.1.0` / `1`.
   - Stamp the *copied* `${app_path}/Contents/Info.plist` via `/usr/libexec/PlistBuddy` before `codesign`, leaving `Resources/Info.plist` untouched in git and keeping `CFBundleShortVersionString` numeric `0.1.0`.
   - Update `.github/workflows/ci.yml` checkout to `fetch-depth: 0` and verify `BobAppVersion` in the CI "Verify plist and signature" step.
   - Add offline Python tests (`Scripts/test_bundle_version.py`) covering exact tag, ahead, dirty, untagged full, shallow, and non-git directories.
2. **Portable `CaptureCore` models (tested on Linux via `just portable-check`):**
   - `BobVersion.swift`: keep SemVer parsing, bump `maxLength` from `32` to `64`, and add a structured `ParsedVersion` splitter (`release`, `buildSuffix`, `isDirty`) so SwiftUI renders two-tier typography without ad-hoc string slicing in views.
   - `AppBundleVersion.swift`: pure reader from `Bundle` info dictionary (`BobAppVersion` → `CFBundleShortVersionString` → `nil`), fully injectable in tests.
   - `BobVersionAcknowledgement.swift`: reuse the proven pure state machine independently for `cli` (`bobVersionAcknowledged`) and `mac` (`bobMacVersionAcknowledged`).
   - `CapturePanelTitlePresentation.swift`: remove `wordmark = "BOB"`, hold both `cli` and `mac` `ComponentVersionPresentation` structs (each with `label`, `parsedVersion`, `state: .resolved | .unknown | .unresolved`, `emphasis: .quiet | .updated`), plus combined `windowTitle` and `accessibilityLabel`.
3. **AppKit / SwiftUI presentation (`BobMacCapture`):**
   - `BobVersionStore.swift`: hold `appVersion` (read once synchronously from `Bundle.main` at init) alongside the existing identity-cached `bob --version` lane; run both acknowledgement machines across `panelVisibilityDidChange(_:)`.
   - `CapturePanelTitleView.swift`: render `[b•]` (`14 pt`) + hairline + `CLI` and `MAC` two-tier segments + per-component accent micro-capsule when `.updated` + amber `.dirty`, keeping `.allowsHitTesting(false)` and `CapturePanelTitleAnchor()`.
   - `SettingsView.swift` & `AppSettings.swift`: show selectable `bob CLI` and `Bob Mac Capture` version rows plus **Copy Versions** in `Section("Bob")`.
4. **Tests, docs, and verification:**
   - Update `BobVersionTests`, `BobVersionStoreTests`, and `CapturePanelTitleLayoutTests` (including testing narrow `620 pt` clearance when **both** versions carry commit hashes and `.dirty`, plus verifying zero eye-line shift across quiet/updated/dirty/unresolved states!).
   - Update `docs/capture-panel.md`, `docs/protocol.md`, and `docs/settings.md` (`just docs-check`).
   - Verify with `just portable-check`, `just check-scripts`, `Scripts/macos-ci-check`, and watch exact-SHA macOS CI green.

---

## 5. Open Decisions for Bryan

Only two lightweight preference choices need your call before implementation:

1. **Short SHA length (`7` vs. `8` hex chars):** Recommend **7** (`0.8.0+130.g9b60a31`, GitHub standard, cleanest titlebar fit), or **8** (`0.8.0+130.g9b60a310`) if you want exact parity with `git log --oneline` in both Bob repos.
2. **Untagged `bob-mac-capture` base prefix:** Recommend keeping **`0.1.0+926.gca8f86c`** everywhere for uniform SemVer and zero manual version bumps (and automatic transition if you ever tag `v*` later). If seeing `0.1.0` bothers you, the clean alternative is rendering `MAC r926.gca8f86c` in the titlebar while untagged (still storing `0.1.0+926.gca8f86c` in `Info.plist` and Settings).
