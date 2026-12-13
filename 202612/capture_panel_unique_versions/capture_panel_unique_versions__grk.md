# Unique capture-panel versions, the SASE way

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should the capture panel show bob-cli and Bob Mac Capture versions so each is unique for a given commit, while staying intuitive, reliable, and beautiful? Critique `^better-versions`, adjust requirements where justified, and recommend a solution.
- **Vault task:** `^better-versions` in `~/bob/bob.md` — *Add much better support for bob version in capture panel.* Notes: drop the tracked `BOB` wordmark and keep the menu-bar glyph; show bob-cli and bob-mac-capture versions; make those versions unique for a given commit hash, following SASE.
- **Predecessor:** `^cap-panel-title` in `~/bob/done/bob_done.md` (completed 2026-12-10) shipped `BOB (<crate version>)` and documented that master builds report the last release.
- **Evidence:** vault screenshot `~/bob/img/20261210_073310.png`; bob-cli `src/runner.rs` clap `.version(CARGO_PKG_VERSION)`, `tests/cli/help.rs` (`bob {crate}\n` is the first line Mac parses), `src/native/catalog/assemble.rs` `bob_version`, `src/native/vault_cache.rs` `BuildIdentity`; Bob Mac Capture `CapturePanelTitleView.swift`, `CapturePanelTitlePresentation.swift`, `BobVersion.swift` (32-character cap, regex already allows `+` / `-` suffixes), `BobVersionStore.swift`, `BobProcessClient.bobVersion()`, `SettingsView.swift` Bob › Version, `Resources/Info.plist` (`0.1.0` / `1`), `Scripts/bundle.sh` (copies the plist unstamped); SASE `src/sase/version/_display.py`, `_git.py` (`rev-parse --short=9`, `describe --match v[0-9]* --abbrev=0`, `rev-list --count tag..ref`), `_host.py`, live `sase version`; `docs/reference/mac-capture/capture-panel.md` Title bullet; `docs/reference/mac-capture/settings.md` Version row; glossary Capture Panel; `cli_rules.md`; `docs.md`; `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`, `decisions:mac-capture-is-a-thin-client`.
- **Date of evidence:** 2026-12-13. bob-cli HEAD `9b60a310a` (`v0.8.0` + 130, `git describe --tags --always --abbrev=9` → `v0.8.0-130-g9b60a310a`); live `bob --version` → `bob 0.8.0`; Cargo.toml `0.8.0`. Bob Mac Capture HEAD `ca8f86cf8`, 926 commits, no `v*` tags, Info.plist still `0.1.0`. Live SASE host `0.19.0+554.gdb1149c40`.
- **Peer reports:** not consulted (per swarm instructions).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans, Puppeteer `--no-sandbox`.

| Figure | Size | Fit |
| --- | --- | --- |
| Title today versus proposed | 397.688 × 784 px | 100.0% |
| Display-version derivation | 639.402 × 808 px | 100.0% |
| Publish identity versus display identity | 449.672 × 860 px | 100.0% |

## Bottom line

**Yes — do this, and do it as a SASE-style *display* identity stamped at compile time.** Keep the crates.io / Cargo.toml / `bob_version` JSON *publish* identity on the daily train. The panel title drops the tracked `BOB` wordmark, keeps the menu-bar glyph, and shows both products on one line:

`0.8.0+130.g9b60a310a · 0.1.0+926.gca8f86cf8`

That string is unique for the two SHAs Bryan is actually running, it names how far each binary sits from its last tagged (or base) version, and it matches the live SASE host (`0.19.0+554.gdb1149c40`) so the family looks like one product.

The vault idea is good. The predecessor (`^cap-panel-title`) made the stale crate version *look* like a product title, and the capture-panel contract currently *endorses* that staleness (“Master builds report the last release”). This task is the correction, not a new ornament. The daily train (`decisions:bob-cli-releases-ride-a-daily-train`) *guarantees* Cargo.toml stays at `0.8.0` for a day’s worth of master — 130 commits today. Showing `0.8.0` on the panel is a designed lie unless a second identity exists.

The one approach I would not take: copy `git describe` onto `--version` (hyphens, `v` prefix, default 7-character SHA) or probe git at `bob --version` runtime. bob-cli is an installed binary; SASE can probe git at runtime because it is an editable Python install. Stamp once in `build.rs` / `bundle.sh`.

## Critique of the plan

The plan as stated, three bullets:

1. Remove `BOB`; keep the b-with-a-dot glyph.
2. Show bob-cli and bob-mac-capture versions.
3. Make those versions unique for a given commit hash, following SASE.

**The idea is good.** It is the missing half of `^cap-panel-title`. That ship put a trusted-looking title on a number the train is *required* not to bump. The screenshot from 2026-12-10 shows exactly that: a tracked small-caps `BOB (0.8.0)` centered on the traffic lights, while master was already moving. Live `bob --version` on 2026-12-13 is still `bob 0.8.0` at `v0.8.0` + 130.

**Uniqueness has to be a display identity, because the publish identity cannot move.** Agents never edit Cargo.toml or CHANGELOG.md. The train publishes at most one crates.io version per New York day, tagged on the exact CI SHA, then merged back (`decisions:release-bumps-merge-back`). If uniqueness meant bumping `0.8.0` per commit, the task would reopen the train. SASE already solved this split: `derive_display_version` in `_display.py` keeps the tagged/base version and adds `+{distance}.g{short9}[.dirty]`.

**The Mac is a thin client of `bob --version`, and that is the right transport.** `decisions:mac-capture-is-a-thin-client` says the app never decides bob’s identity. `BobProcessClient.bobVersion()` already spawns `bob --version` on its own non-cancelling `bob-version` lane (5 s timeout). `tests/cli/help.rs` even comments that the first line is what the panel parses. Change that first line to the display identity and today’s parser already accepts it: `BobVersion.parse` allows `[-+][0-9A-Za-z.+-]+` and the tests include `1.0.0+build.5`. The 32-character cap is the only parser defect.

**The two products are installed independently, so the title has to show two numbers.** There is no `bob mac` command. Info.plist is `0.1.0` / `CFBundleVersion` `1` for 926 commits, and `bundle.sh` copies that plist byte-for-byte. A bob-cli-only stamp would unique the *engine* immediately (the current title would start showing `0.8.0+130.g9b60a310a` inside the parentheses) and still leave the *shell* stuck at `0.1.0` nowhere on the title. Both stamps are in scope.

**Vault-cache uniqueness is already solved and is out of scope.** `BuildIdentity` fingerprints the running executable (path, size, mtime, device, inode, ctime). Another build never reuses stored results even when `package_version` is still `0.8.0`. Do not drive cache invalidation through the display string.

**Beauty is the wordmark, not a second row.** `CapturePanelTitleView` already forces `.lineLimit(1)` and `.fixedSize()`. `testContentMetricsAndEyeLineUnchangedAcrossVersionStates` requires panel height, content metrics, editor maxY, and footer height to stay put across unknown / quiet / updated. Two lines in the titlebar would fail that test and steal eye-line. Dropping tracked `BOB` is what makes a 43-character pair fit; the glyph is already the brand (the screenshot’s red box is mostly tracking and parentheses).

![Today the title stacks a glyph, a tracked BOB wordmark, and a crate-only version. The proposal keeps the glyph and puts unique bob-cli and Mac Capture versions on one line.](title_today_vs_proposed.png)

**Caption.** Today (left) the title is glyph plus tracked `BOB` plus `(0.8.0)`. Proposed (right) keeps the glyph, drops the wordmark, and sets bob-cli (primary) beside Mac Capture (tertiary) with a middot.

## Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — Split publish identity from display identity.** Cargo.toml, crates.io, and JSON `bob_version` stay the train version (`0.8.0` today). The panel, Settings, and `bob --version` show the SASE display identity. Uniqueness for a commit is a *display* requirement. Bumping the crate per commit is out of scope and would reopen `decisions:bob-cli-releases-ride-a-daily-train`.

**ADJ-2 — Use `+` build metadata, never `git describe` hyphens.** SemVer treats `0.8.0-130-g9b60a310a` as a prerelease of `0.8.0` (sorts *before* the release). SASE already uses `0.19.0+554.gdb1149c40`. PEP 440 local versions use the same `+`. The Mac regex already accepts `+`. Live `git describe --tags --always --abbrev=9` on bob-cli is `v0.8.0-130-g9b60a310a` — strip the `v`, replace the hyphens with `+` / `.g`, keep nine SHA characters.

**ADJ-3 — Stamp at compile / bundle time.** SASE probes git at runtime because the host is an editable checkout (`_host.py` says UI callers must leave the event loop). `bob` is a copied binary; runtime git would describe whatever tree happens to be cwd, or fail. `build.rs` writes `BOB_DISPLAY_VERSION`. `bundle.sh` writes a custom Info.plist key after copying the template. `bob --version` then reports the SHA it was *built from*.

**ADJ-4 — On an untagged Mac repo, use `{plist}+{commit_count}.g{short9}`, never the word `untagged`.** SASE’s no-tag branch is `{base}+untagged.g{short9}`. Bob Mac Capture has *never* had a `v*` tag (926 commits, `git describe --tags --always --abbrev=9` is just `ca8f86cf8`). Printing `untagged` on every build is noise. Commit count from `git rev-list --count HEAD` is the distance analog until a tag exists. Once a `v[0-9]*` tag exists, switch to the SASE tagged rule.

**ADJ-5 — A failed distance probe is `unknown`, never `0`.** Copied from SASE `_display.py`: claiming the bare tag when `rev-list --count` failed (shallow clone, missing tags in CI) would misattribute a master build as the release. Render `0.8.0+unknown.g9b60a310a`. CI should fetch tags and unshallow when it can; the string must stay honest when it cannot.

**ADJ-6 — No git, no stamp: print the crate / plist version.** crates.io source tarballs, `cargo install bob-cli` from the registry, and a plist-only ad-hoc copy have no `.git`. Bare `0.8.0` / `0.1.0` is correct there — that *is* the tagged release. Do not invent a SHA.

**ADJ-7 — JSON `bob_version` stays the crate version.** Catalog, completion manifests, and highlights `bob` fields are additive JSON. Changing them to a git suffix is a contract break (`!`) for no panel benefit. The Mac already has `--version`.

**ADJ-8 — Change `bob --version`’s first line to the display identity; mark `feat`, not `feat!`.** The line stays `bob <semver-with-optional-build-metadata>`. `BobVersion.parse` and its tests already accept `+build.5`. The exact-crate assertion in `tests/cli/help.rs` is a test of today’s stamp, not a published schema_version. Extra long-version lines (full SHA, dirty, crate) may follow; the Mac reads the first non-empty line only.

**ADJ-9 — Raise the Mac parse cap from 32 to 48.** Today’s `0.8.0+130.g9b60a310a` is 20 characters and would parse. `0.8.0-rc.1+unknown.g9b60a310a.dirty` is 35 and would silently become “unknown” — the panel would omit parentheses and look unresolved. 48 leaves room for a longer prerelease train without inviting a garbled essay.

**ADJ-10 — Drop parentheses; unlabeled middot pair in the title; name the products in Settings.** `(0.8.0)` was a companion to the wordmark. After the wordmark goes, parentheses are clutter. Order is stable: bob-cli (medium, the engine) then Mac Capture (tertiary, the shell), joined by ` · ` (already a Bob punctuation mark: agenda, wake notices, Settings captions). Settings grows from one “Version” row to two named rows, SASE-inventory style.

**ADJ-11 — Split the updated tint per product.** `BobVersionAcknowledgement` today keys one string. A Mac-only rebuild would not tint if acknowledgement stayed bob-cli-only; a composite string would tint on *either* change and then look as if bob moved. Two acknowledgements, two weights: tint only the side that changed, still clearing on the first shown-then-hidden cycle.

**ADJ-12 — Do not write the git identity into `CFBundleShortVersionString`.** Apple’s marketing version stays `0.1.0`. Stamp `BobDisplayVersion` (custom key) and optionally set `CFBundleVersion` to the integer commit count for Finder. Sparkle-style and `defaults` readers treat `0.1.0+926.gca8f86cf8` in the marketing field as a surprise.

**ADJ-13 — No `bob version --format json` in MVP.** A SASE-like inventory command is a good follow-up. The panel already has a dedicated `--version` lane. JSON would be a new surface, a schema_version, and a second Mac decoder. Ship stamps and title first.

**ADJ-14 — Do not wait for a Mac release train or a `bob mac` subcommand.** GitHub Actions is already the Mac gate. Uniqueness cannot depend on a train that does not exist. The app stamps itself at bundle time.

**ADJ-15 — Title stays one line; hosted layout tests remain the gate.** Overlay uses `.lineLimit(1)` + `.fixedSize()`. `testTitleCenteredAndClearOfZoomAtBothWidths` runs at 760 pt and 620 pt (`panelInitialContentWidth` / `panelMinimumContentWidth`). Dual current strings are 43 characters (`0.8.0+130.g9b60a310a · 0.1.0+926.gca8f86cf8`); dirty+unknown still fits 620 pt at 11 pt with the wordmark gone. If a future string intersects zoom, shorten SHA to seven characters before hiding a product.

**ADJ-16 — VoiceOver and the window title speak both products, still as “Bob …”.** Keep the glyph hidden from VoiceOver. Label: `Bob 0.8.0+130.g9b60a310a, Mac Capture 0.1.0+926.gca8f86cf8`. Unresolved bob omits the bob-cli number and uses the existing unresolved glyph; the Mac number still shows (the bundle always knows itself).

## What happens today

### bob-cli

| Surface | Value at HEAD `9b60a310a` |
| --- | --- |
| Cargo.toml / `CARGO_PKG_VERSION` | `0.8.0` |
| `bob --version` first line | `bob 0.8.0` (`clap` `.version(CARGO_PKG_VERSION)`) |
| JSON `bob_version` | crate version |
| Vault cache | crate version **and** executable fingerprint |
| `git describe --tags --always --abbrev=9` | `v0.8.0-130-g9b60a310a` |
| Proposed display | `0.8.0+130.g9b60a310a` (20 chars) |

`tests/cli/help.rs::version_flag_prints_package_version` pins the first line to the crate and comments that Mac Capture parses it.

### Bob Mac Capture

| Surface | Value at HEAD `ca8f86cf8` |
| --- | --- |
| Title | glyph + tracked `BOB` + `(<bob --version>)` |
| Title when bob is unknown | glyph ready, no parentheses |
| Title when bob is unresolved | glyph `!`, no version |
| Updated tint | accent + semibold on first show of a new bob-cli string |
| Settings › Bob › Version | same store: `0.8.0` / `Unknown` / `Not resolved` |
| Settings › app version | none |
| `CFBundleShortVersionString` | `0.1.0` |
| `CFBundleVersion` | `1` |
| `bundle.sh` | `cp Resources/Info.plist` with no stamp |
| Tags | none |
| Proposed display | `0.1.0+926.gca8f86cf8` (20 chars) |

`BobVersion.parse` (`Sources/CaptureCore/BobVersion.swift`): first non-empty line, optional `bob ` prefix, regex `^[0-9]+\.[0-9]+(\.[0-9]+)?([-+][0-9A-Za-z.+-]+)?$`, max 32 characters. Extra tokens, empty, and `error:` lines are unknown.

The capture-panel contract (`docs/reference/mac-capture/capture-panel.md`):

> Title. Centered on the traffic lights: menu-bar glyph, tracked `BOB`, and `(<version>)` from `bob --version`, identity-cached. … Master builds report the last release.

That last sentence is the defect this task exists to retire.

### SASE (the inspiration)

`derive_display_version(base, git)` in `_display.py`:

1. No git → `base` or `<unknown>`.
2. Tag `vX.Y.Z` visible, distance 0, clean tree → `X.Y.Z`.
3. Tag visible, distance known or dirty → `X.Y.Z+{distance\|unknown}.g{short9}[.dirty]`.
4. No tag → `{base}+untagged.g{short9}[.dirty]`.

Tag discovery is `git describe --tags --match v[0-9]* --abbrev=0`. Distance is `git rev-list --count {tag}..{ref}`. Short SHA is `git rev-parse --short=9`. Dirty is `git status --porcelain` at HEAD only. Live host: `0.19.0+554.gdb1149c40`. `sase version` prints a table of host, core, and plugins with that identity plus a code directory. Settings should feel like a two-row slice of that table.

Parser check against the Mac regex (all match; lengths in characters):

| String | Length | Parses at cap 32? |
| --- | --- | --- |
| `0.8.0` | 5 | yes |
| `0.8.0+130.g9b60a310a` | 20 | yes |
| `0.8.0+130.g9b60a310a.dirty` | 26 | yes |
| `0.8.0+unknown.g9b60a310a` | 24 | yes |
| `0.1.0+926.gca8f86cf8` | 20 | yes |
| `0.1.0+untagged.gca8f86cf8` | 25 | yes (rejected on taste, ADJ-4) |
| `0.8.0-rc.1+unknown.g9b60a310a.dirty` | 35 | **no — ADJ-9** |

## Display-version rule

![A clean tagged build stays the bare crate version. Any other git state adds distance or unknown, a nine-character SHA, and dirty when the tree is dirty.](display_version_rule.png)

**Caption.** A tagged, distance-0, clean tree prints the bare crate version. A visible tag with known distance prints `tag+distance.gSHA`. A visible tag whose distance probe failed prints `tag+unknown.gSHA` so the binary is never mistaken for the release. No version tag (Mac today) prints `base+count.gSHA`.

Copy SASE’s probe, with the Mac count fallback:

```text
short9     = git rev-parse --short=9 HEAD
tag        = git describe --tags --match 'v[0-9]*' --abbrev=0 HEAD   (or missing)
distance   = git rev-list --count ${tag}..HEAD                      (or unknown)
dirty      = git status --porcelain                                 (HEAD only)
count      = git rev-list --count HEAD                              (untagged fallback)
base       = CARGO_PKG_VERSION / CFBundleShortVersionString
```

Render:

```text
if no git:                          base
else if tag and distance==0 and !dirty:  tag_version          # "0.8.0"
else if tag:                        {tag_version}+{distance|unknown}.g{short9}[.dirty]
else:                               {base}+{count}.g{short9}[.dirty]
```

`tag_version` strips the leading `v`. bob-cli at this HEAD renders `0.8.0+130.g9b60a310a`. A train SHA that *is* `v0.8.0` renders `0.8.0`. Mac at this HEAD renders `0.1.0+926.gca8f86cf8`.

Dirty is a warning that the binary does not match the commit, not a content hash of the diff. Two dirty trees at the same SHA share a display string. The vault asked for uniqueness *for a given commit hash*; that is the SHA. Distance / count is the human “how far from the last release.”

## Where uniqueness lives

![Cargo.toml and crates.io stay the daily train. build.rs and bundle.sh stamp a git display identity that bob --version, the panel title, and Settings show.](publish_vs_display.png)

**Caption.** Publish identity (Cargo.toml, the crates.io train) stays `0.8.0` until the next tagged day. Display identity is stamped at compile time into `bob --version`, which the panel and Settings already read.

| Owner | Stamp | Reads |
| --- | --- | --- |
| bob-cli `build.rs` | `BOB_DISPLAY_VERSION` → clap `.version(...)` | `bob --version` first line; Mac title + Settings Bob row |
| Mac `bundle.sh` | `BobDisplayVersion` in the copied Info.plist | title Mac half + Settings App row |
| clap long-version (optional) | full SHA, dirty, crate | humans running `bob --version` in a terminal |
| JSON `bob_version` | crate, unchanged | catalog / completion |

`cargo:rerun-if-changed` must watch `.git/HEAD` and `.git/index` (and the gitdir file in a worktree). Missing git is a clean fallback to `CARGO_PKG_VERSION`, not a build failure — crates.io tarballs have to keep compiling.

Prefer a small `build.rs` that shells out to `git` the way SASE does over adding `vergen`. One less crate, identical strings, fixture-tested with temporary repos (tagged clean, tagged+N, dirty, shallow/unknown, no git, worktree).

## Title design

Intuitive: the glyph is Bob; the first number is the engine you just `cargo install`’d; the second is the app you just bundled. No legend required on the panel because Settings names the rows and the order never flips.

Reliable: the Mac still does not invent bob’s version. Unknown / unparseable / nonzero `--version` omits the bob-cli number the way it omits parentheses today. The Mac number comes from the bundle, so it survives `bob` missing. Identity-cache, launch prefetch, show re-read on identity change, Recheck Bob — keep `BobVersionStore` as it is, and add a sibling bundle read that never spawns.

Beautiful:

- Glyph 13 pt, secondary, unchanged.
- No wordmark, no parentheses, no `cli` / `mac` labels on the title.
- bob-cli: 11 pt, medium, `monospacedDigit`, secondary (semibold accent when *that* side is updated).
- Middot: tertiary, extra 4 pt leading (reuse `titleVersionSpacing`).
- Mac Capture: 11 pt, medium, `monospacedDigit`, tertiary (semibold accent when *that* side is updated).
- `.lineLimit(1)`, `.fixedSize()`, still centered on the traffic lights, still clear of zoom at 620 and 760.
- Inactive key window still 50% opacity.
- Reduce-motion still skips the 0.18 s opacity fade.

The tracked `BOB` in the screenshot is the loudest thing in the titlebar and says nothing the glyph does not. Replacing it with two honest numbers is the beauty win.

Width budget at 11 pt `monospacedDigit` is roughly 7 pt/character. 43 characters ≈ 300 pt. Centered in 620 pt, the title’s left edge sits near 160 pt; the zoom button lives under 80 pt. That is why ADJ-15 can keep nine SHA characters.

## Settings

Today, Settings › Bob has one Version row bound to `settings.bobVersionLabel` (`0.8.0` / `Unknown` / `Not resolved`). Grow the Bob section:

| Control | Value |
| --- | --- |
| Executable override | unchanged |
| Vault path | unchanged |
| Resolved path | unchanged |
| Bob | `0.8.0+130.g9b60a310a` (or `Unknown` / `Not resolved`) |
| App | `0.1.0+926.gca8f86cf8` |

That is a two-row slice of `sase version` (package, role, version). Recheck Bob refreshes the Bob row; the App row is bundle-constant for the running process (Restart Bob Mac Capture picks up a new bundle). Diagnostics may repeat both plus the full SHA and the resolved executable path.

## Phasing

Bob-cli uniqueness can land first. The current title will show the suffix inside the existing parentheses as soon as `--version` changes, because 20 characters parse today. That is already a win on master.

| Phase | Repo | Work | Commit |
| --- | --- | --- | --- |
| 1 | bob-cli | `build.rs` display stamp; clap `.version(display)`; rewrite `tests/cli/help.rs` to accept the display string; unit-test the four git states; docs: capture-panel Title bullet (via the mounted Mac docs) once the Mac half exists, plus a bob `--version` note in CLI reference | `feat(cli): stamp SASE display version on --version` |
| 2 | bob-mac-capture | parse cap 32→48; drop wordmark; dual title + split acknowledgement; `bundle.sh` plist stamp; Settings two rows; layout tests with long dual fixtures; `docs/capture-panel.md` and `docs/settings.md` | `feat(capture): show unique bob-cli and app versions` |
| 3 (follow-up) | either | optional `bob version --format json` inventory; Mac `v*` tags so ADJ-4’s count fallback becomes SASE distance; `CFBundleVersion` = commit count | separate beads |

Phase 1 is Linux/CI complete. Phase 2 waits on macOS CI (`scripts/dev/macos-ci-check` / watch the exact-SHA run). Do not block Phase 1 on Phase 2.

No `!` unless someone also changes JSON `bob_version` or the `--version` first-line *shape* (`bob <semver>`). Do not.

## Docs and tests

Per `docs.md`: this is a behavior change of a user-visible title and of `bob --version`, so the contract/reference pages move with the code.

- `docs/reference/mac-capture/capture-panel.md` Title bullet: drop “tracked `BOB`” and “Master builds report the last release.” State the glyph, the middot pair, identity-cache, updated tint per product, unknown omits bob-cli, unresolved uses `!` and still shows the app version.
- `docs/reference/mac-capture/settings.md` Bob table: two version rows.
- CLI `--version` help / reference: first line is the display identity; tagged clean SHA equals the crate version.
- `tests/cli/help.rs`: first line is `bob {display}\n`; keep a fixture where display equals crate (simulated no-git).
- Mac: `BobVersionTests` (48-cap, `+130.g9b60a310a`, `.dirty`, `unknown`); `CapturePanelTitlePresentationTests` (no wordmark, dual text, per-product emphasis); `CapturePanelTitleLayoutTests` (long dual string at 620 and 760, metrics unchanged across states); bundle-script test that a built plist contains `BobDisplayVersion`.

## Risks

- **Shallow CI** prints `unknown` until the workflow fetches tags / unshallows. Honest is better than a false `0.8.0`.
- **Dirty CI** would print `.dirty` if the checkout is unclean. Fail the build or `git status --porcelain` in CI; do not strip `.dirty` in the stamper.
- **Worktrees** have a `.git` *file*. Use `git rev-parse --show-toplevel` from the crate dir, the way SASE does.
- **Acknowledgement persistence** (`bobVersionAcknowledged` in UserDefaults) will treat the first display-suffix string as an update and tint once. That is the correct “you just got unique versions” flash.
- **Older Mac against newer bob:** a 32-character parser with a 20-character string still works. A future 35-character prerelease needs Phase 2’s cap. Ship ADJ-9 with the title work.
- **Older bob against newer Mac:** crate-only `0.8.0` still parses; the title shows `0.8.0 · 0.1.0+926.gca8f86cf8`. The engine half is unique only after Phase 1 is installed. Independent installs make that expected.
- **Width** is gated by existing hosted tests; do not ship a wrapping title.

## Alternatives considered

| Approach | Why it loses |
| --- | --- |
| Bump Cargo.toml per commit | Reopens the daily train; agents must not edit it |
| Show SHA only (`9b60a310a`) | Unique, but drops “how far from 0.8.0”; does not match SASE |
| Show date | Not unique per commit; timezone theatre |
| Runtime `git describe` inside `bob --version` | Describes cwd, fails for installed binaries |
| Raw `git describe` string | Hyphens look like SemVer prereleases; `v` prefix; 7-char SHA |
| SASE `untagged` on Mac | Every Mac build would say it |
| Two-line title | Breaks eye-line / content-metrics tests |
| Keep wordmark and add versions | Does not fit; redundant with the glyph |
| `bob version` JSON in v1 | New contract for a lane that already exists |
| Drive vault cache off the display string | `BuildIdentity` already fingerprints the executable |
| Wait for `bob mac` / a Mac train | Uniqueness would never land |
| Stuff git into `CFBundleShortVersionString` | Marketing-version surprise for Apple tooling |

## Verdict

Take the task. Split publish from display. Stamp SASE-shaped identities at compile time in both repos. Drop the wordmark. One line, middot, engine then shell. Settings names them. Keep JSON and Cargo.toml on the train. Raise the parser cap. Phase bob-cli first so master stops lying even before the Mac title is redesigned.

That is intuitive (glyph + two honest numbers), reliable (compile-time, `unknown` never claims the tag, thin client of `--version`, layout tests stay the gate), and beautiful (the screenshot’s tracked `BOB (0.8.0)` becomes a quiet pair that actually identifies the binaries).
