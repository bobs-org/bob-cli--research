# Capture panel versions (`^better-versions`) — research report

Researcher: mus. Question: how should bob-cli + bob-mac-capture implement the
`^better-versions` task in `~/bob/bob.md` (remove "BOB", show both versions,
unique-per-commit versions)? Below: current state from source, critique of the
plan as written, required adjustments, and a recommended solution.

## 1. The task as written

`bob.md` `^better-versions` (in-progress, kept 2x) asks for three things:

1. Remove "BOB" — show only the bullet-b icon (the b-with-a-dot).
2. Show bob-cli version and bob-mac-capture version somehow.
3. Make versions always unique for a given commit hash, "see how the sase
   project does this for inspiration".

Context: `done/bob_done.md` `^cap-panel-title` ("Show nice `BOB (<version>)`
title", completed 2026-12-10) links here. The attached screenshot
(`~/bob/img/20261210_073310.png`, viewed for this report) shows the current
title: glyph + letterspaced small-caps `BOB` + tertiary `(0.8.0)`, centered
above the capture field. So item 1 is a direct visual follow-up: the wordmark
plus parenthesized version reads heavy next to an already-distinctive icon.

## 2. Current state (what the code actually does)

### 2.1 bob-cli version plumbing

- `Cargo.toml` `[package] version = "0.8.0"`. No `build.rs` exists (checked:
  no `build.rs`, no `src/build*`). The binary version is exactly the release
  version, so **every commit on top of a release reports the identical
  string**. I confirmed the failure mode live: a stale
  `./target/debug/bob` in the same checkout printed `bob 0.6.0` while the
  current source is `0.8.0` — same invocation shape, no way to tell the build
  apart beyond the number.
- `src/runner.rs` `build_cli()` sets `.version(env!("CARGO_PKG_VERSION"))`;
  `bob --version` prints `bob 0.8.0` (first line). No `long_version`, no git
  SHA, no dirty flag anywhere in `src/`.
- The version string fans out beyond `--version`:
  - `src/native/catalog/assemble.rs` embeds `bob_version` (tested in
    `src/native/catalog/tests.rs` as equal to `CARGO_PKG_VERSION`);
  - `src/native/completion/manifest.rs` embeds `bob_version` in install
    manifests; `script_cache_dir()` in `runner.rs` keys the script cache on
    `CARGO_PKG_VERSION` + asset hash;
  - `src/native/vault_cache.rs` writes `package_version` and **validates the
    cache with an equality check** against `CARGO_PKG_VERSION` — any format
    change must update this comparison or every upgrade/downgrade invalidates
    (or worse, falsely validates) the cache.
- Release constraint (`decisions:bob-cli-releases-ride-a-daily-train`,
  `release-plz.toml` `git_only = true` rehearsal): agents never hand-edit
  `Cargo.toml` version or `CHANGELOG.md`; release-plz owns them. A `build.rs`
  that *reads* git state at compile time does not touch either file and is
  compatible with the train. A runtime `git rev-parse` inside `bob` is not:
  installed binaries (cargo-dist tarballs, `bob plugins sync` targets) have
  no `.git` next to them.

### 2.2 Capture-panel title plumbing (bob-mac-capture)

- `Sources/CaptureCore/CapturePanelTitlePresentation.swift`: `wordmark =
  "BOB"` (hardcoded), `versionText = "(\(version))"`, plus `windowTitle`
  (`"Bob <v>"`) and `accessibilityLabel`. Four states: resolved/updated,
  resolved/quiet, unknown, unresolved.
- `Sources/BobMacCapture/CapturePanelTitleView.swift`: `HStack` of glyph (13pt
  template image from `StatusItemGlyph`, the bullet-b drawn in code so no
  bundled assets break the hand-assembled codesigned `.app`) + small-caps bold
  11pt wordmark with 2.4 tracking + monospaced-digit version, accent-colored
  only when `emphasis == .updated`, dimmed to 0.5 opacity when the panel is
  not key. Layout constants live in `CapturePanelView.swift`
  (`CapturePanelLayout`: `titlebarDragInset 28`, `titleMarkSpacing 5`,
  `titleVersionSpacing 4`).
- `Sources/BobMacCapture/BobVersionStore.swift`: independent `bob-version`
  lane, `bob --version` with 5s timeout, identity-keyed cache
  (`BobProcessClient.identityToken` = path|device|inode|size|mtime), first-run
  silent acknowledge, accent highlight until the updated version has been
  presented for a full panel show (`BobVersionAcknowledgement` state machine,
  no timers). `settingsLabel` is `"bob <v>"` / `"Unknown"` / `"Not resolved"`.
- `Sources/CaptureCore/BobVersion.swift`: parser takes the first non-empty
  line, strips one `bob ` prefix, and accepts `^[0-9]+\.[0-9]+(\.[0-9]+)?([-+][0-9A-Za-z.+-]+)?$`
  capped at **32 characters**. The existing tests (`Tests/CaptureCoreTests/BobVersionTests.swift`)
  already accept `0.9.0-alpha.2+exp.sha.5114f85` — build metadata was
  anticipated, but the 32-char cap is tight (that example is 29 chars).
- Settings (`Sources/BobMacCapture/SettingsView.swift` `Section("Bob")`) shows
  executable override, vault path, resolved path, and one `Version` row bound
  to `settings.bobVersionLabel` — i.e. **CLI version only; the app's own
  version appears nowhere in Settings or the panel**.
- App version today: `Resources/Info.plist` is static
  (`CFBundleShortVersionString 0.1.0`, `CFBundleVersion 1`). `bundle.sh`
  copies the executable + plist with no stamping, so every build of the app
  reports the same version — the exact disease the task wants cured, on the
  other side of the pair.

### 2.3 What sase actually does ("for inspiration")

`sase` does **not** put a full commit hash in its version. `src/sase/version/_display.py`
`derive_display_version()`: clean checkout exactly on a tag → bare tag version
(`0.19.0`); otherwise `<tag>+<distance>.g<short>` (`0.19.0+3.g1a2b3c4d5`),
`+untagged.g<short>` with no tag, and `+.dirty` appended when the tree is
dirty. Git state comes from a **runtime** probe (`_git.py`, 1s timeout,
warnings-not-errors) of the source checkout — correct for sase because sase
runs from a checkout/venv, but wrong for bob-cli's distributed binary (see
2.1). The portable lesson is the **display format** (bare release numbers stay
pretty; dev builds carry `distance.g<short>[.dirty]`), not the probing
mechanism. sase also ships `sase version` human (Rich runtime + package tables)
and `--json` (`schema_version`, per-package audit incl. git root/commit/tag)
via `version/render.py` — the shape to copy for a future `bob version --json`,
not for the panel title.

### 2.4 Governing constraints

- `decisions:mac-capture-is-a-thin-client`: capture behavior lands in bob-cli
  first, Mac decodes additively (`decodeIfPresent`), Mac never reimplements.
  Version work follows the same order: bob-cli emits, Mac presents.
- `decisions:bob-cli-releases-ride-a-daily-train` (+ `release-bumps-merge-back`):
  don't hand-edit versions/changelog; mark CLI/JSON contract breaks with `!`.
- `cli_rules` (reference memory): keep help excellent, options sorted, no
  subcommand under `bob capture`, never hard-rename.

## 3. Critique of the plan as written

**Is this a good idea? Yes — with adjustments.** Two independently installed
binaries negotiate an additive JSON contract (`schema_version` today, plus
`decodeIfPresent` fields); when Bryan reports "capture did X", the first
question is always "which bob + which app". Static `0.8.0` / `0.1.0(1)` strings
cannot answer it. The task attacks a real debugging tax.

Subtask verdicts:

1. **Remove "BOB", keep the icon: agree, and it's the easy win.** The bullet-b
   (`StatusItemGlyph`, drawn in code, template-tinted) already reads as "b for
   Bob / bullet for capture". Beside it, a tracked-out `BOB` plus a
   parenthesized version is double framing. Risk is near zero provided the
   *semantic* wordmark stays: `accessibilityLabel` ("Bob …") and `windowTitle`
   ("Bob …") must keep saying "Bob" for VoiceOver and window managers; only the
   visual `Text(wordmark)` goes. The hosted-title anchor test
   (`CapturePanelController.swift:410`) measures alignment against traffic
   lights, so removing a text element needs its measurement updated, not
   deleted.
2. **Show both versions "somehow": agree with the problem, not with putting
   both full versions in the title.** The title bar is ~11pt centered chrome;
   `0.8.0+12.g1a2b3c + 0.1.0(47)` at full brightness is clutter that fights
   the capture field for attention. Hierarchy wanted: title carries the
   *compact* signal (CLI version; app build only as a short suffix or in
   tooltip), Settings/tooltip carries the *complete* signal (full SHAs, paths,
   copy-paste block). The plan's "somehow" should be resolved as: compact in
   title, complete in Settings + tooltip + About, not "both full strings in
   the title".
3. **"Always unique for a given commit hash": agree with the goal, reword the
   requirement.** Taken literally (full 40-hex SHA in the version string) it
   breaks the 32-char Mac parser, wrecks title layout, and isn't what sase
   does. What sase guarantees is *builds from different commits report
   different strings, and dirty trees never masquerade as clean ones*. Short
   SHA (9) + distance + `.dirty` achieves that within ~26 chars. Also note the
   plan omits the dirty case entirely — for Bryan's workflow (running dev
   builds from dirty trees next to release builds) the dirty bit is the
   highest-value suffix.

## 4. Adjustments to the requirements (explicit)

1. **Port sase's display format, not its runtime probe.** bob-cli must embed
   git state at *compile time* (`build.rs`), because installed binaries have
   no `.git`. (Justification: 2.1; a runtime probe would silently report
   `<unknown>` exactly where uniqueness matters — the installed app.)
2. **Clean releases keep the bare number.** A clean build exactly on tag `vX`
   reports `X` with no suffix (sase behavior). "Unique per commit" holds
   because a tag names one commit; releases stay as pretty as today
   (`0.8.0`, not `0.8.0+0.gdeadbee`).
3. **Suffix format: `+<distance>.g<short>[.dirty]`, `+untagged.g<short>[.dirty]`
   with no tag.** 9-hex short matches sase; total stays under 32 chars for
   realistic tags/distances.
4. **Title shows compact; Settings + tooltip show complete.** New requirement:
   Settings › Bob gains an App row and a copy-versions action; the title
   tooltip lists CLI full version + SHA, app version + build + SHA, and the
   resolved `bob` path.
5. **Raise the Mac parser cap 32 → 64 chars** and add cases for the new
   suffixes. The 32 cap predates suffixes; prerelease+build already reaches 29.
6. **Track CLI version for the "updated" accent; app version never triggers
   it.** Behavior is determined by the CLI (thin-client decision); an app-only
   rebuild must not paint the title accent.
7. **Drop the parentheses in the title** (`(0.8.0)` → `0.8.0`): with the
   wordmark gone the parens are leftover framing. Keep them out of
   `versionText`; full diagnostics live in Settings.
8. **Contract handling:** changing `bob_version`'s string shape is a string-
   contract change — ship it as `feat!:` per the train rules, update
   `vault_cache`'s equality check (compare base version or accept build
   metadata explicitly), and add additive `bob_commit`/`bob_dirty` (full SHA,
   bool) to the catalog JSON rather than overloading the display string for
   machines. Mac side stays additive (`decodeIfPresent`), per the thin-client
   rule.

## 5. Recommended solution

### 5.1 bob-cli: compile-time unique version (do first)

- Add root `build.rs` (~30 lines, no new dependency): run
  `git describe --tags --match 'v[0-9]*' --abbrev=0`, `git rev-parse --short=9
  HEAD`, `git rev-list --count <tag>..HEAD`, `git status --porcelain`; emit
  `cargo:rustc-env=BOB_VERSION_FULL=<display>`, plus `BOB_GIT_SHA` (full),
  `BOB_GIT_DISTANCE`, `BOB_GIT_DIRTY`. `rerun-if-changed=.git/HEAD`,
  `.git/refs/tags`, and `rerun-if-env-changed`. No-`.git` (crates.io) →
  fallback `CARGO_PKG_VERSION` (documented; the train always builds from git).
  Dirty detection must respect the release build's `GIT_DIRTY` semantics
  (untracked-only trees: release-plz leaves no tracked modifications; decide
  tracked-vs-any and document it in the `build.rs` header).
- `src/runner.rs`: `.version(option_env!("BOB_VERSION_FULL").unwrap_or(env!("CARGO_PKG_VERSION")))`.
  `bob --version` first line stays `bob <full>` so the current Mac parser
  works unchanged during rollout. Consider `long_version` later only if a
  two-line (human + `commit … dirty …`) output is wanted; single-line keeps
  every fixture script (`Scripts/generate-*-fixtures.sh` parse
  `bob --version | head -n 1`) green.
- Update `catalog assemble.rs` (`bob_version` = full display), add additive
  `bob_commit: <full sha>`, `bob_dirty: bool`; update `catalog/tests.rs`,
  `completion/manifest.rs`, `vault_cache.rs` comparison, `script_cache_dir`
  comment (per-commit cache partitioning is now automatic — a feature, note
  the extra disk dirs in the PR). Conventional-commit subject with `!`
  (`feat!:`) per the train.
- Tests: matrix over format cases (tagged-clean → bare; tagged+3 clean;
  dirty; untagged; no-git fallback); assert all outputs ≤ 32 chars (or the new
  cap); golden `bob --version` first-line parse via the Mac regex copy.

### 5.2 bob-mac-capture: icon-only title + two-version surfacing (do second)

- `CapturePanelTitlePresentation`: add `cliVersion: String?`,
  `appVersion: String` (`"<short> (<build>)"`), `cliFull` for tooltip; drop
  visual wordmark (keep `wordmark` property for `windowTitle`/
  `accessibilityLabel` computation or replace with `"Bob"` constant there).
  `versionText` becomes the bare CLI display version (no parens).
- `CapturePanelTitleView`: `HStack(glyph, cliVersion.tertiary,
  appVersion.quaternary-caption)` — CLI 11pt semibold/mono-digit only when
  updated else medium; app version 10pt tertiary, never accented. Delete the
  wordmark `Text` + `titleWordmarkTracking` cuar; keep the anchor view and
  update hosted alignment tests. Tooltip (`help()`): three lines —
  `bob <full>`, `Bob Mac Capture <short> (<build>, g<sha>)`, resolved path.
- `BobVersionStore`/`BobProcessClient`: no lane changes (already isolated,
  5s, identity-cached). Parser: 64-char cap + tests for
  `0.8.0+12.g1a2b3c4d5`, `+untagged.g…`, `.dirty`. Acknowledgement keys on CLI
  version only. Optional hardening: re-read when a `show` finds the binary's
  size changed within the same mtime tick (cheap `stat` compare; fixes the
  same-second reinstall alias).
- App stamping: extend `Scripts/bundle.sh` to `PlistBuddy`-set
  `:CFBundleVersion` to `git rev-list --count HEAD` and add `:BobBuildSHA`
  = `<short>[.dirty]`; surface `Bundle.main` values in Settings › Bob as an
  `App` row (`0.1.0 (47, g1a2b3c4d5)`), plus a "Copy versions" button writing
  the same block the tooltip shows. Update `BobVersionTests`,
  `CapturePanelTitlePresentationTests` (wordmark gone from view, parens gone),
  and the bundle/plist test asserting `CFBundleVersion == 1`.
- Rollout order (thin-client rule): land the tolerant Mac parser first, then
  bob-cli's new strings, then the title/Settings UI + app stamping. Each step
  is usable alone and old↔new combinations degrade to "Unknown", never to a
  garbled string.

### 5.3 Docs, help, and gates

- `docs/` + `mkdocs.yml` + `tools/docs` implications: read `sase/memory/docs.md`
  before editing; the version-format contract belongs in `docs/capture.md`
  (protocol-adjacent) or the CLI help for `--version`, not scattered.
- `cli_rules`: no new subcommand is required; if a future `bob version -f
  json` is added it stays top-level (never under `bob capture`), alphabetical,
  with short flag and excellent `-h`.
- Gates: bob-cli `just check`-class suite + catalog/vault-cache tests;
  macOS side `Scripts/macos-ci-check` before landing and exact-SHA watch
  after pushing (per that repo's AGENTS.md). Screenshot the new title at 1x/2x
  + key/non-key states for the "beautiful" bar.

### 5.4 Alternatives considered and rejected

- **Runtime `git rev-parse` in bob:** correct for checkouts, useless for
  installed binaries; rejected (2.1).
- **`vergen`/`shadow-rs` crate:** less code, but a new semver-exempt-style
  dependency for ~30 lines of `git` calls; hand-rolled `build.rs` wins on
  auditability. Revisit if build-info needs (rustc version, timestamps).
- **Full SHA in `--version`/title:** unique but unreadable and over the parser
  cap; full SHA belongs in JSON (`bob_commit`) + Settings, per 4.8.
- **macOS `CFBundleVersion` = SHA:** violates Apple's numeric-build
  expectation (Sparkle/TestFlight ordering); use count + separate SHA key.
- **Status-bar or About-menu-only versions:** keeps the title minimal but
  hides the one signal Bryan checks daily (did my new bob get picked up?);
  the accent-on-CLI-change in the title is the feature's point.

## 6. Open questions for Bryan

1. Should a dirty-tree dev build's title show a visible marker (e.g. `•` or
   `.dirty` suffix) or stay pretty with full state one hover away? I recommend
   showing `.dirty` — silent dirty is how "works on my machine" starts.
2. Copy-versions button in Settings: include vault path? Useful for
   multi-vault debugging, but it's machine-specific in pasted bug reports.
3. `bob --version` second line (`commit <full-sha>`) vs JSON-only full SHA?
   Second line breaks `head -n 1` fixture scripts unless they already pin
   line 1 (they do) — still, JSON-only is the conservative pick.

## 7. Evidence and verification notes

- Read: `Cargo.toml`, `release-plz.toml`, `src/runner.rs` (`build_cli`,
  `script_cache_dir`), `catalog/{assemble,json}.rs`, `vault_cache.rs`,
  `completion/manifest.rs`; mac `CapturePanelTitlePresentation.swift`,
  `CapturePanelTitleView.swift`, `BobVersionStore.swift`,
  `BobVersionAcknowledgement.swift`, `BobVersion.swift`,
  `BobProcessClient.swift` (`bobVersion`, `identityToken`),
  `SettingsView.swift` Bob section, `AppSettings.swift`, `StatusItemGlyph.swift`,
  `Resources/Info.plist`, `Tests/CaptureCoreTests/BobVersionTests.swift`,
  `bundle.sh`/`justfile` version handling; sase `version/{_display,_git,render}.py`,
  `__init__.py`; `sase/memory/cli_rules.md`; decisions roster +
  `decisions:bob-cli-releases-ride-a-daily-train`,
  `decisions:mac-capture-is-a-thin-client`; `bob.md^better-versions`,
  `bob_done.md^cap-panel-title`; viewed `~/bob/img/20261210_073310.png`.
- Ran: `sase repo list/open` for `bob-mac-capture` and `sase` (external);
  `grep` suites above; `bob --version` against checked-out source (note: stale
  `target/debug/bob` printed `0.6.0` vs source `0.8.0` — itself evidence for
  this task). No builds, no test suites, no doc edits: research only, per the
  prompt. macOS-only Swift targets unverifiable from this Linux host by design.
- Deliberately not consulted: sibling swarm researchers' reports (`__cdx`,
  `__cld`, `__grk`, `__gem`) — independent conclusions per the brief.
