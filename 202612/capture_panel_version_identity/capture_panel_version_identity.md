# Capture panel version identity — consolidated design (`^better-versions`)

> **Research query:** Lead the design of the `^better-versions` task in `~/bob/bob.md`:
> what is the best way to implement it so that the feature is intuitive, reliable, and
> beautiful? Critique the plan in general: is it a good idea, would a different approach
> be better, which justified requirement adjustments should be clearly called out, and
> what solution is recommended?

![Infographic titled "Know exactly what is running", recommending that commit-unique versions be built: the release number hides the installed build, publish identity is split from display identity, the title shows labeled CLI and APP versions, stamping happens at build time, uncertain builds are marked, and the work ships in two phases](capture_panel_version_identity_infographic.png)

## Bottom line

**Verdict: build it.** All five researchers independently reached the same verdict, and
my verification confirms their evidence. This is not cosmetic polish; it is the
correction to the predecessor task `^cap-panel-title`, which gave a trusted-looking
title to a number the release train *guarantees* goes stale
([the evidence](#why-build-it)).

The design is to split **publish identity** from **display identity**:

- **Publish identity does not move.** Cargo.toml, crates.io, the CHANGELOG, and every
  JSON `bob_version` field stay the train-owned release number
  (`decisions:bob-cli-releases-ride-a-daily-train`,
  `decisions:release-bumps-merge-back` — agents never touch them).
- **A new SASE-shaped display identity is stamped at build time into each binary.** It
  is `<base>+<distance>.g<sha9>[.dirty]`, bare `<base>` on an exact clean tag
  ([the full grammar](#display-version-grammar)). It enters `bob --version` via an
  [environment variable read only by the `bob` binary crate](#how-to-stamp-bob-cli),
  and the Mac app's [copied `Info.plist`](#how-to-stamp-the-mac-app) by `bundle.sh`
  before codesigning.
- **The title drops the wordmark** and shows the glyph plus both identities on one
  line, each with a quiet micro-label and its own update-accent
  ([title spec](#panel-title)). Full selectable strings and a Copy Versions button live
  in [Settings](#settings-rows).
- **The Mac stays a pure presenter** of `bob --version` on its existing
  identity-cached `bob-version` lane (`decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets` — zero new keystroke-lane work).

```text
today:     ● ● ●        [b•]  B O B  (0.8.0)
proposed:  ● ● ●        [b•]  CLI 0.8.0+130.g9b60a310a · APP 0.1.0+926.gca8f86cf8
```

Ship bob-cli first: [Phase 1](#phase-1-in-bob-cli) is Linux-complete and ships alone,
[Phase 2](#phase-2-in-bob-mac-capture) is macOS CI gated, and
[Phase 3](#phase-3-follow-up-beads) is separate, optional follow-up beads. The
[explicit adjustments to the task as written](#explicit-adjustments-to-the-task-as-written)
are called out below, and each
[open question](#open-questions-with-recommended-defaults) has a recommended default.

## Why build it

Bryan and his agents track master on both repos and install many times a day. "Which
bob + which app am I actually running?" is the first question of every capture bug
report, and today it is unanswerable from the panel. The evidence:

- `bob --version` prints `bob 0.8.0` for **131 different commits** today
  (`src/runner.rs:2393` uses `CARGO_PKG_VERSION`; `tests/cli/help.rs:19` pins the
  exact output and comments that the Mac panel parses this first line). The worst
  historical case (`0.4.0`) covered 501 commits.
- The Mac app has **zero tags and 926 commits** behind a hardcoded
  `Resources/Info.plist` of `0.1.0` / `1`; `Scripts/bundle.sh` copies that plist
  byte-for-byte before codesigning. No surface anywhere shows the app's build.
- The capture-panel contract (`docs/reference/mac-capture/capture-panel.md`)
  currently *documents* the defect: "Master builds report the last release." The
  existing updated-version accent is effectively dead on master because the string
  never changes between releases.
- The attached screenshot (`img/20261210_073310.png`, viewed) shows the tracked
  small-caps `BOB (0.8.0)` as the loudest element in the titlebar, saying nothing
  the glyph doesn't.

## Explicit adjustments to the task as written

The task, `~/bob/bob.md` `^better-versions` — *Add much better support for bob version
in capture panel!* — has three subtasks: drop the `BOB` wordmark (keep the bullet-b
glyph), show both bob-cli and bob-mac-capture versions, and make versions unique per
commit, SASE-style. The adjustments:

1. **"Unique for a given commit hash" → unique per clean stamped build.** Dirty
   and unstamped builds are *marked* (amber), not fingerprinted; the SHA is the
   identity, SemVer `+` metadata is the carrier.
2. **Split publish vs display identity** — the requirement cannot be met by
   version numbers the train owns; it must not touch Cargo.toml/CHANGELOG.
3. **Port SASE's format, not its runtime probe** — SASE runs from an editable
   checkout; bob and the app are copied binaries. Stamp at build time.
4. **Keep micro-labels** (adjusting "just show the icon"): the icon replaces the
   wordmark, but two unlabeled numbers don't identify themselves, and
   accessibility keeps the name "Bob".
5. **Added**: [Settings rows + Copy Versions](#settings-rows); per-side update accent;
   `unknown` / `not found` placeholders instead of silent omission.
6. **Added**: same-phase updates to `bob-host-currency`, the help test, and
   fixture scripts, so no consumer regresses to `unknown`.
7. **Untagged Mac repo prints commit count**, not SASE's literal `+untagged`.
8. **JSON contracts untouched in v1** (catalog/completion `bob_version` stay the
   crate version); a structured `bob version --format json` is a
   [follow-up bead](#phase-3-follow-up-beads), not part of this task.

## What the panel and Settings show

Figures: grk's rendered before/after (`title_today_vs_proposed.png`,
`display_version_rule.png`, `publish_vs_display.png`) and cld's state sheet and
option comparison (`capture_panel_commit_unique_versions__cld_assets/title-states.png`,
`capture_panel_commit_unique_versions__cld_assets/title-options.png`), all in this
directory.

### Panel title

The title is one line, mouse-transparent, with unchanged geometry.

- **Glyph**: the existing code-drawn bullet-b (`StatusItemGlyph`), 13 → 14 pt now
  that it carries the brand alone; keep the `!` variant for bob-unresolved. No new
  assets. Wordmark `Text` and its tracking constant deleted; parentheses deleted.
- **Two labeled halves, CLI first**: micro-labels `CLI` / `APP` at ~9.5 pt
  small-caps/uppercase, `.tertiary`; versions at 11 pt `.medium`
  `.monospacedDigit()`, `.secondary`; middot separator `.tertiary`. Labels stay —
  two bare version strings are a puzzle (cld's option sheet makes this vivid), and
  the glyph cannot label the *pair*: when bob is unresolved it turns into `[b!]`
  right next to the app's number.
- **Amber has exactly one meaning**: *this label does not name one commit* —
  `.dirty`, `+unstamped`, `unknown`, `not found`. The update accent keeps its
  existing meaning (changed since last acknowledged) and splits per side: two
  acknowledgement state machines (`bobVersionAcknowledged` +
  a new app-side key), so a Mac-only rebuild tints only `APP`, a bob install only
  `CLI`. First stamped string after upgrade tints once — a correct "you now have
  unique versions" receipt.
- **Never drop a half**: `CLI unknown` (probe failed/unparseable), `CLI not found`
  (unresolved); the APP value always renders (the bundle always knows itself).
  Today the version silently disappears, which would be ambiguous with two halves.
- **Geometry and input are frozen**: one line, `.lineLimit(1)` + `.fixedSize()`,
  centered on the traffic lights, `.allowsHitTesting(false)` preserved
  (`CapturePanelView.swift:774`) — **no popover, no clickable title**. The panel is
  a non-activating panel with a key-command router; interactive titlebar chrome
  risks drag/focus regressions for detail that Settings serves better. (Four of
  five reports agree; cdx proposed a popover but named Settings as its own
  fallback.) Note: with hit-testing off, tooltips don't fire either — mus's
  tooltip idea doesn't work here; Settings and the window title carry the detail.
- **Width**: the 43-char clean pair ≈ 300–320 pt at 11 pt, clearing the zoom button
  comfortably at the 620 pt minimum; the hosted layout tests
  (`CapturePanelTitleLayoutTests`, 620/760 pt) stay the gate, extended with the
  worst-case both-dirty fixture. The eye-line test (content metrics unchanged
  across version states) must keep passing.
- **Accessibility**: the visual wordmark goes; the *semantic* one stays. Window
  title and VoiceOver keep saying "Bob": e.g.
  `Bob, CLI 0.8.0 plus 130 commits, updated; App 0.1.0 plus 926 commits` — never
  spell a hash character-by-character. Inactive-window 50% dimming and
  Reduce Motion behavior unchanged.

### Title states

| Situation | Title | Notes |
| --- | --- | --- |
| Both known, clean | `CLI 0.8.0+130.g9b60a310a · APP 0.1.0+926.gca8f86cf8` | quiet |
| Exact bob release | `CLI 0.8.0 · APP …` | bare tag stays pretty |
| Just installed bob | CLI half accented, first show only | per-side acknowledgement |
| Dirty build | `….dirty` in amber on that half | warning, not fingerprint |
| Unstamped build | `0.8.0+unstamped` in amber | self-corrects next `just install` |
| `--version` failed/unparseable | `CLI unknown` (amber) | app half still shown |
| bob not found | `[b!]` + `CLI not found` | existing Recheck/Settings recovery |
| CLI pending at launch | `CLI …` | no spinner over capture |

### Settings rows

In **Settings › Bob**, grow the single `LabeledContent("Version", …)` row
(`SettingsView.swift:34`) into two named, selectable, monospaced rows — `Bob CLI` and
`Bob Mac Capture` — plus a **Copy Versions** button that writes:

```text
bob-cli 0.8.0+130.g9b60a310a
bob-mac-capture 0.1.0+926.gca8f86cf8
bob: ~/.cargo/bin/bob
```

(resolved executable path included — the configured binary, not whatever a shell
finds; vault path and full environment excluded from pasted bug reports). Recheck
Bob refreshes the CLI row; the APP row is constant for the running process.

## Display-version grammar

This grammar is shared by both repos. Borrow SASE's `derive_display_version` grammar
(`src/sase/version/_display.py`), with one deviation for the untagged Mac repo and one
simplification:

| Build state | Output (bob-cli example) | Output (Mac example) |
| --- | --- | --- |
| Exact clean `v*` tag | `0.8.0` | — (no tags yet) |
| Past tag, clean | `0.8.0+130.g9b60a310a` | — |
| Dirty tree | `0.8.0+130.g9b60a310a.dirty` (at-tag dirty: `0.8.0+0.g781fa1724.dirty`) | `0.1.0+926.gca8f86cf8.dirty` |
| Untagged repo | — | `0.1.0+926.gca8f86cf8` (total commit count) |
| Tag/count unavailable (shallow clone, missing tags) | `0.8.0+g9b60a310a` | `0.1.0+gca8f86cf8` |
| No git / stamp bypassed | `0.8.0+unstamped` | `0.1.0+unstamped` |

Rules, with rationale:

- **`+` build metadata, never `git describe` hyphens.** SemVer sorts
  `0.8.0-130-g…` as a *prerelease before* 0.8.0; `+` metadata is ignored in
  precedence and matches SASE and PEP 440. The installed Mac parser
  (`Sources/CaptureCore/BobVersion.swift`, regex
  `^[0-9]+\.[0-9]+(\.[0-9]+)?([-+][0-9A-Za-z.+-]+)?$`) already accepts every `+`
  form above.
- **SHA fixed at 9 hex chars** (`git rev-parse --short=9`), SASE parity. Fixed
  length matters: git's automatic abbreviation varies per clone, which would give
  one commit two names. cld computed the string for all 1,834 commits since v0.2.0:
  all unique.
- **The SHA is the identity; distance/count is human garnish** ("how far past the
  release"). When the distance probe fails, omit it (`+g<sha9>`) — never claim `0`,
  never print the word `unknown` or `untagged` in the string (SASE's `+untagged`
  would appear on *every* Mac build forever; total commit count is the distance
  analog until a `v*` tag exists, and the same script switches to tag-distance
  automatically if one ever appears).
- **Dirty** = tracked modifications, or untracked files under build inputs (`src/`
  for bob-cli, `Sources/` for the Mac). `.dirty` is a warning that the binary may
  not match the commit, not a fingerprint: two different dirty trees at one SHA
  share a string. That satisfies the vault wording ("unique for a given commit
  hash") honestly — cdx's stricter dirty-fingerprint idea is explicitly out of
  scope for v1.
- **`+unstamped`** marks any build that bypassed stamping (plain `cargo build`,
  `cargo install --git`, scratch rsync without `.git`). Honest, visually amber (see
  [title spec](#panel-title)), self-correcting at the next `just install`.

## How to stamp bob-cli

**Use an environment variable, not `build.rs`.**

### Measured rebuild cost

This was the one real disagreement among the five reports, and it is settled by
measurement. cld built both mechanisms on a scratch clone of the real crate
(1.17 M lines) and timed the rebuild when *only the commit* changed (the docs-only
pull case, and every local commit while iterating):

| Mechanism | Rebuild cost when only the commit changed |
| --- | --- |
| **Env var read by the `bob` bin crate (use this)** | **~1.1 s** (one compile unit) |
| Git-aware `build.rs` emitting `rustc-env` (grk/mus/gem's proposal, also how `vergen` works) | ~48.9 s (full library rebuild) |
| Runtime `git` probe (SASE's own mechanism) | n/a — **wrong**: describes whatever the checkout has moved to, not the installed binary |
| Bump Cargo.toml per commit | n/a — reopens the daily train |

The mechanism behind the numbers: a build script's output invalidates **every
compile unit in the package** when it changes (the package is one crate: lib
`bob_cli` plus four bins), so a new SHA forces the whole 1.17 M-line library to
recompile — and the value changes precisely when stamping matters. An
`option_env!` read is tracked per-unit in rustc's dep-info, so only the tiny bin
unit recompiles. gem's claim that build.rs rebuilds are cheap misses this; cld's
measurement and the mechanism agree.

### Implementation steps

These anchors are verified:

1. **`scripts/build-version`** — cld's tested ~25-line bash script (appendix of the
   cld report) implementing the [grammar table](#display-version-grammar) above.
   ~40 ms, never fails a build, handles worktrees (`rev-parse --show-toplevel`),
   shallow clones, nested checkouts, and no-git. Unit-test each table row with
   temporary repos.
2. **`justfile install`** — the recipe already runs
   `env RUSTC_WRAPPER= cargo install --path . --locked --profile local-install`
   (justfile:142–163); add `BOB_BUILD_VERSION="$(scripts/build-version)"` to that
   env. Re-run the script after the build and warn if the checkout moved meanwhile.
   Cargo tracks the variable itself (cld verified `cargo install --path` picks up
   each new value and falls back cleanly when unset).
3. **`src/main.rs`** reads
   `option_env!("BOB_BUILD_VERSION")`, falling back to
   `concat!(env!("CARGO_PKG_VERSION"), "+unstamped")`, and **passes the string into
   the library** (parameter or OnceCell into `build_cli`). Critical detail: the
   read must live in the bin unit, *not* in `src/runner.rs` — an `env!` inside the
   library would re-create the full-rebuild cost the env-var approach exists to
   avoid. `runner.rs:2393`'s `.version(env!("CARGO_PKG_VERSION"))` becomes
   `.version(display_version)`.
4. **`release-binaries.yml`** checks out `refs/tags/vX.Y.Z` (its header comments
   "so `bob --version` matches the tag"); set `BOB_BUILD_VERSION` there via the
   same script and **fail the job if `bob --version` output doesn't equal the
   tag**. At an exact clean tag the script prints the bare version, so release
   binaries print the same bytes as today.
5. **Change only `--version`.** `CARGO_PKG_VERSION` stays everywhere else — script
   cache dir (`script_cache_dir`), HTTP `User-Agent` (no private SHA/dirty leakage
   to third parties), vault-cache `package_version` (executable uniqueness is
   already solved there by `BuildIdentity`'s inode/mtime/size fingerprint), catalog
   and completion-manifest JSON (contract-quiet, see the
   [adjustments above](#explicit-adjustments-to-the-task-as-written)). This
   confinement is a second advantage of the env-var approach: the change physically
   cannot fan out.
6. **`scripts/dev/bob-host-currency:310`** — verified: its
   `sed -n 's/^VERSION=bob \([0-9][0-9.]*\)$/\1/p'` rejects any `+` suffix and
   would report every stamped host as `unknown`. Update it in the same phase;
   better, have it extract `.g<sha>` and answer `--commit` questions by ancestry
   (`git merge-base --is-ancestor`) instead of behavior probes.
7. **Docs and tests**: `tests/cli/help.rs` (first line becomes `bob <display>\n`,
   keep a no-git fixture where display = crate), CLI reference,
   `docs/guides/install-a-tagged-release.md` (note the `cargo install --git --tag`
   route prints `+unstamped`), fixture scripts that parse `bob --version`.

[The stamp-placement diagram](#figure-stamp-placement) contrasts what a changed stamp
forces to recompile when it is read in the bin unit, in the library, or through a build
script.

<div id="figure-stamp-placement">

```mermaid
---
title: "Which stamp placement keeps rebuilds small?"
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  PLACE{{"`**Where is stamp read?**`"}}
  BIN["`**Proposed: main.rs**<br/>Bin-only option_env!`"]
  LIB["`**Library env!**<br/>Placement trap`"]
  SCRIPT["`**Git-aware build.rs**<br/>Rejected approach`"]
  SMALL["`**Only bob binary**<br/>Recompiles`"]
  AGAIN["`**Library rebuild**<br/>Cost returns`"]
  PACKAGE["`**Whole package**<br/>Library + four binaries`"]
  PLACE -.->|"proposed: bin unit"| BIN
  PLACE -->|"library unit"| LIB
  PLACE -->|"build script"| SCRIPT
  BIN -.->|"changed stamp invalidates"| SMALL
  LIB -->|"changed stamp invalidates"| AGAIN
  SCRIPT -->|"changed output invalidates"| PACKAGE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PLACE decision
  class BIN,SMALL outcome
  class BIN,SMALL proposed
  class LIB,SCRIPT,AGAIN,PACKAGE risk
```

_Read the stamp only in the bob binary; library or build-script placement brings library rebuilds back._

</div>

### Crates io follow-up

**This is a follow-up, not now.** Crates.io publishing is still in git-only rehearsal. A
registry install would print `0.9.0+unstamped`. Before the first live publish, add a
minimal `build.rs` that reads only `.cargo_vcs_info.json` (the file Cargo embeds in
published packages) — it never executes git and its output is constant per source
tree, so it does not reintroduce the rebuild cost.

## How to stamp the Mac app

**`bundle.sh` stamps `Info.plist`.** `Scripts/bundle.sh` already copies the executable
and `Resources/Info.plist` into the bundle and then codesigns (lines 62–70, verified).
Between copy and sign, use `PlistBuddy` on the **copied** plist only:

- `BobDisplayVersion` = the display string (`0.1.0+926.gca8f86cf8[.dirty]`,
  fallback `0.1.0+unstamped` when no `.git` — scratch rsync builds per that repo's
  AGENTS.md must not fail `set -euo pipefail`).
- `CFBundleVersion` = the integer commit count (`926`) — Apple-compliant monotonic
  build number, readable in Finder/Get Info.
- `BobGitCommit` = full 40-char SHA (optional, for Settings/diagnostics).
- **`CFBundleShortVersionString` stays numeric `0.1.0`.** Apple's marketing-version
  field tolerates only digits and periods; a git suffix there surprises
  LaunchServices/`plutil`/Sparkle-style readers. (Unanimous across reports.)

Why not a SwiftPM build-tool plugin: plugins run under Apple's seatbelt sandbox
(blocking `.git` reads and subprocesses), force Swift recompiles per commit, and
are invisible to shell diagnostics. Plist stamping compiles nothing, is sealed by
the signature, and `PlistBuddy -c 'Print :BobDisplayVersion'` works without
launching the app.

The app reads the key **once at launch** from `Bundle.main` and keeps it for the
process lifetime: a running process must keep reporting the build it *is*, even if
a newer bundle replaces it on disk (restart picks up the new one).
[The app-lifetime diagram](#figure-app-lifetime) follows the proposed launch-time read
through a bundle replacement, showing why the reported build changes only after a
restart.

<div id="figure-app-lifetime">

```mermaid
---
title: "Proposed: which build does the running app name?"
config:
  sequence:
    actorMargin: 22
    diagramMarginX: 8
    messageMargin: 26
    noteMargin: 8
    width: 170
---
sequenceDiagram
  autonumber
  participant B as Bundle on disk
  participant A as Mac app process
  participant U as Title and Settings
  A->>B: At launch: read BobDisplayVersion
  B-->>A: Current build identity
  A->>U: Present current build
  opt Bundle replaced while app runs
    Note over B: New build on disk
    A->>U: Still present running build
  end
  opt After replacement, if app restarts
    A->>B: At launch: read BobDisplayVersion
    B-->>A: New build identity
    A->>U: Present new build
  end
```

_The running app keeps its launch-time identity; a replacement bundle supplies a new identity only after restart._

</div>

Also set `.github/workflows/ci.yml` checkout to `fetch-depth: 0` (verified: today
it is the default shallow checkout, which would stamp `+gca8f86cf8` with no count),
and keep an offline unit test covering the shallow and no-git fallbacks.

## What not to do

Each of these is unanimous or settled:

- No runtime `git` probing in either binary (wrong once the checkout moves).
- No per-commit Cargo.toml bumps; no hand-edited CHANGELOG (train owns both).
- No full 40-char SHA in the title or `--version` first line (breaks the deployed
  32-char parser; belongs in Settings/diagnostics).
- No git suffix in `CFBundleShortVersionString`.
- No clickable titlebar/popover; no second version-polling service; no
  per-keystroke version work; no vault reads
  (`decisions:capture-keystrokes-have-latency-budgets`).
- No update checker / "am I behind?" network check — this feature says what *is*
  running, and `just install-all` already reports what it pulled.
- No display-string-driven cache invalidation (vault cache already fingerprints
  the executable).
- No two-line title (breaks the frozen eye-line/content-metrics tests).
- No `vergen`/`shadow-rs` dependency (and no git-probing `build.rs` at all — see
  the [measured rebuild cost](#measured-rebuild-cost)).

## Compatibility and risks

- **Old Mac app + new bob (Phase 1 alone):** the deployed parser accepts
  `0.8.0+130.g9b60a310a` (20 chars ≤ 32, `+` allowed), so the *existing* title
  immediately shows `BOB (0.8.0+130.g9b60a310a)` — Phase 1 is independently
  valuable. The 32-char cap only bites exotic futures
  (`0.8.0-rc.1+unknown.g….dirty` ≈ 35 chars); Phase 2 raises it.
- **New Mac app + old bob:** `CLI 0.8.0` renders and looks like an exact release
  until the next install; `just install-all` installs bob first, so the window is
  short. Accepted.
- **Acknowledgement migration:** the first suffixed string reads as "updated" and
  tints once; correct behavior, not a bug.
- **Shallow/dirty CI:** strings degrade honestly (`+g<sha>`, `.dirty`); never
  strip `.dirty` in the stamper — fail or clean the checkout instead. Mac CI needs
  `fetch-depth: 0` for the count.
- **Accent fatigue:** the per-install flash lasts one panel show; if it grates,
  remove it rather than adding a setting (cld).
- **Contract marking:** ship Phase 1 as `feat(cli):` **without `!`**. Rationale:
  release-tag output is byte-identical; the documented first-line shape
  `bob <semver>` still holds (build metadata is valid SemVer the deployed parser
  already accepts); every known consumer (Mac parser, help test, host-currency,
  fixture scripts) is updated in the same change. Dissent recorded: mus and cdx
  preferred `!`; if the implementer judges the pinned-exact-output test to be a
  published contract, `!` is the conservative fallback
  (`decisions:bob-cli-releases-ride-a-daily-train` governs).
- **Record a decision** when this lands (via the memory-write flow): installed
  builds name their commit; the stamp enters through the environment and only the
  bin crate reads it; publish identity and JSON contracts stay on the train.
  Without a record, someone will reasonably "clean this up" into a `build.rs` and
  reintroduce the [49 s rebuild](#measured-rebuild-cost).

## Phasing

### Phase 1 in bob-cli

**Linux-complete, ships alone.** `scripts/build-version` + tests; `just install` env
stamp with post-build drift warning; `main.rs` `option_env!` threaded into `build_cli`;
`release-binaries.yml` stamp + tag-match assertion; `bob-host-currency` update;
`tests/cli/help.rs`, CLI reference, release/install docs
([implementation steps](#implementation-steps)). Commit
`feat(cli): name the built commit in bob --version` (no `!`,
[see above](#compatibility-and-risks)). The train ships it on its own schedule.

### Phase 2 in bob-mac-capture

**macOS CI gated.** `bundle.sh` [plist stamp](#how-to-stamp-the-mac-app) +
shallow/no-git tests + `ci.yml` fetch-depth; parser cap 32 → 64 with new fixtures;
presentation model with two component halves + split acknowledgement;
[title redesign](#panel-title) (wordmark/parens out, glyph 14 pt, labels, amber rule);
[Settings rows + Copy Versions](#settings-rows); window title/VoiceOver; layout tests
(620/760, both-dirty worst case, eye-line unchanged); `capture-panel.md` (retire
"Master builds report the last release"), `settings.md`. Watch the exact-SHA macOS
run green per that repo's rule. Screenshot normal/updated/dirty/unknown/narrow
states for the "beautiful" bar.

### Phase 3 follow-up beads

**Separate, optional.** `bob version --format json` (SASE-inventory style, top-level
command per cli_rules); `.cargo_vcs_info.json` build.rs before the
[first live crates.io publish](#crates-io-follow-up); Mac `v*` tags if a Mac release
cadence ever appears (the same script then switches to tag-distance automatically).

## Open questions with recommended defaults

| # | Question | Default (use unless Bryan objects) | Alternatives considered |
| --- | --- | --- | --- |
| 1 | Short SHA length | **9, fixed** (SASE parity; verified unique over 1,834 commits; fits 620 pt) | 7 (GitHub style, −24 pt) if width ever bites |
| 2 | Title labels | **`CLI` / `APP` micro-labels, CLI first** | unlabeled middot pair (grk); `MAC` instead of `APP` (gem) |
| 3 | Mark `bob --version` change with `!` | **No** — tagged output identical, shape preserved, consumers updated in-phase | `!` if the exact-output test is deemed a published contract (mus, cdx) |
| 4 | Mac parser cap | **64** (from 32) | 48 (grk) — either works; 64 costs nothing |
| 5 | Amber scope | **All non-commit-unique states** (.dirty, +unstamped, unknown, not found) | amber only for dirty/unresolved (gem) |
| 6 | `CFBundleVersion` | **Stamp integer commit count** | leave at `1` (cdx treated it as separate concern) |
| 7 | No-git fallback string | **`<base>+unstamped`, amber** (both repos) | bare `<base>` (gem/grk; looks like an exact release — rejected for honesty) |
| 8 | Distance probe fails | **Omit count: `+g<sha9>`** | `+unknown.g<sha9>` (grk; the word is noise, the omission is just as honest) |
| 9 | Copy Versions content | **Two name+display lines + resolved bob path; no vault path** | include full 40-char SHAs as extra lines (harmless if wanted) |
| 10 | JSON `bob_version` fields | **Unchanged in v1** | switch to display string (`!` ripple — rejected); additive `bob_commit` fields → Phase 3 |
| 11 | Dirty visible in title | **Yes, `.dirty` in amber** (silent dirty is how "works on my machine" starts) | hide behind Settings (mus floated, then recommended showing) |

## How the five reports were reconciled

All five agreed on the core: build it; publish/display split; build-time stamping;
SASE grammar with `+` metadata; wordmark out, glyph stays; both components shown;
plist stamping before codesign; thin-client and latency decisions respected;
bob-cli first. The settled disagreements:

- **Stamp mechanism** — cld's measured env-var approach (1.1 s) beats the build.rs
  consensus of grk/mus/gem (48.9 s full lib rebuild; the build-script output
  invalidates every unit in the package, and the lead verified the crate is one
  package: lib + four bins). See the [measured rebuild cost](#measured-rebuild-cost).
- **Interactivity** — cdx's versions popover rejected in favor of the Settings surface
  everyone else chose (non-activating panel, hit-testing-off titlebar).
- **Canonical key** — cdx's "full commit ID, no distance" became "SHA is the identity,
  distance is garnish", keeping the human-readable distance the other four wanted.
- **Labels** — grk's unlabeled pair lost to explicit micro-labels (three reports;
  unlabeled numbers are a puzzle and `[b!]` sits beside the APP number).
- **JSON scope** — grk's contract-quiet v1 won over mus/gem's catalog changes (the
  panel needs only `--version`; structured JSON is Phase 3).
- **`!` marking** — majority no-`!` with the dissent and fallback
  [recorded above](#compatibility-and-risks).

## Sources

This is the lead consolidation of five independent researcher reports (cdx, cld, grk,
mus, gem) plus the lead's own verification pass, 2026-12-13. Evidence verified at
bob-cli `9b60a310a` (= `v0.8.0-130-g9b60a310a`), bob-mac-capture `ca8f86cf8` (926
commits, zero tags), live SASE host `0.19.0+554.gdb1149c40`.

- The five sibling reports in this directory (read via their registered artifacts):
  `capture_panel_version_identity__{cdx,cld,grk,mus,gem}.md`.
- Lead verification (2026-12-13):
  - bob-cli workspace — `src/runner.rs:2393`, `tests/cli/help.rs:19`,
    `justfile:142–171`, `Cargo.toml` (single package, explicit include list, no
    build.rs), `scripts/dev/bob-host-currency:310`,
    `.github/workflows/release-binaries.yml`, `git describe` / `rev-list --count`;
  - bob-mac-capture checkout — `Sources/CaptureCore/BobVersion.swift` (pattern +
    32-char cap), `Scripts/bundle.sh:62–70`, `Resources/Info.plist`,
    `.github/workflows/ci.yml:17` (shallow), `CapturePanelView.swift:774`
    (`allowsHitTesting(false)`), `SettingsView.swift:34`, zero tags / 926 commits;
  - vault — `bob.md#^better-versions`, screenshot `img/20261210_073310.png` (viewed).
- Decisions (read via audited memory): `decisions:bob-cli-releases-ride-a-daily-train`,
  `decisions:release-bumps-merge-back`, `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets`; roster scanned for other
  governing records (none apply beyond `decisions:q-and-ctrl-bracket-mirror-esc`,
  which only binds if a new panel layer were added — this design adds none).
- External: [SemVer 2.0.0 §10](https://semver.org/),
  [git-describe](https://git-scm.com/docs/git-describe),
  [Cargo build scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html),
  Apple [CFBundleShortVersionString](https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring)
  / [CFBundleVersion](https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion).
