# Commit-unique versions in the capture panel title

- **Task:** `bob#^better-versions`, "Add much better support for bob version in capture panel!"
- **Date:** 2026-12-13
- **Researcher:** cld (one of five independent reports)
- **Read at:** bob-cli `9b60a310a`, bob-mac-capture `ca8f86cf8`, sase `db1149c40`

## Recommendation

Build it, in the reverse of the order the task lists. Make the versions name a commit first, then redesign the title around them.

1. **One version format for both halves**, borrowed from SASE: `0.8.0+130.g9b60a310a`. That reads as release 0.8.0, plus 130 commits, at commit `9b60a310a`. An exact release stays plain `0.8.0`.
2. **Stamp it at install time.** `just install` passes the string to Cargo as an environment variable that only `main.rs` reads. `Scripts/bundle.sh` writes the Mac app's string into `Info.plist` before signing. Do not use a git-aware `build.rs`: on this crate it costs 49 s where the environment variable costs 1 s.
3. **Replace `BOB (0.8.0)` with the glyph and two labelled versions**, `cli …` and `app …`. Show the whole string, so any screenshot of the panel says exactly what was running.

![The proposed title in every state: installed from master, just updated, exact release, uncommitted edits, bob not found, dark mode, and the worst case at minimum width](capture_panel_commit_unique_versions__cld_assets/title-states.png)

## Is this a good idea?

Yes. The current number is close to useless, and the history shows how badly:

| What the panel shows or could show | Commits that share it |
| --- | --- |
| `0.8.0` today | 131 |
| `0.4.0`, the worst case so far | 501 |
| The Mac app's `0.1.0`, unchanged since August | 925 |

So the third bullet, unique versions, is the real feature. The other two are presentation. Shipping them first would swap one stale number for two, because the app's `0.1.0` has never changed.

Two limits are worth stating up front:

- **This says which build is running, not whether it is the newest.** Answering "am I behind?" needs a network check, and `just install-all` already reports what it pulled. I would not add it to the panel.
- **Copy SASE's format, not its method.** SASE asks git at run time, which works because it runs straight from its checkout. `bob` is a copied binary. Its checkout moves on after the install, so asking git later would give the wrong commit.

## Changes to the requirements

| You asked for | I would change it to | Why |
| --- | --- | --- |
| Remove "BOB", show just the icon | Remove "BOB", but add small `cli` and `app` labels | Two bare version numbers are a puzzle (option D below) |
| Versions always unique for a commit hash | Unique for every **installed build from a clean checkout** | Builds with uncommitted edits get `.dirty`. Builds that skip the install scripts get `+unstamped`. Both show in amber, rather than claiming a commit they do not match |
| *(not mentioned)* | Keep the "just updated" accent, separately for each half | It fires only on release bumps today. With unique versions it becomes a receipt after every install that changed something, and shows which half changed |
| *(not mentioned)* | Add both versions to Settings as selectable text, with a Copy button | The title ignores the mouse so that dragging the window keeps working |
| *(not mentioned)* | Teach `bob-host-currency` the new format | Its pattern accepts only digits and dots, so it would report every stamped host as `unknown` |

## The title

![Four options compared with today's title: full identity, count only, hash only, and unlabelled](capture_panel_commit_unique_versions__cld_assets/title-options.png)

**Choose A.** B is the prettiest and would be my pick if this were decoration. But this task, like many of yours, carries a screenshot of the panel, and that screenshot says only `0.8.0`. With A, the same picture gives an agent the exact commit of both halves. A is also the string `bob --version` prints, so there is one thing to read, search for, and paste.

C loses the sense of older and newer. D needs explaining.

Design details:

- **Hierarchy.** Labels are `.tertiary`. Versions are `.secondary`, with the release part in medium weight and the rest regular. Today's version text is `.tertiary`, which is too faint for a hash that has to survive a screenshot.
- **Glyph.** Grow it from 13 to 14 pt, since it now carries the identity alone. Keep the "!" variant for when `bob` is not found.
- **Amber has one meaning:** this label does not name one commit. It covers `.dirty`, `+unstamped`, `unknown`, and `not found`.
- **Never drop a half.** If `bob --version` fails, show `cli unknown`. Today the version simply disappears, which would be confusing with two halves.
- **Width.** In the mockup the normal title is about 320 pt wide. The worst case, both halves dirty in a 620 pt panel, still clears the zoom button by about 50 pt. The mockup uses Inter, not SF Pro, so the hosted layout test must confirm this.
- **Unchanged:** position, zero added height, window dragging, dimming when inactive, and Reduce Motion.

## How to stamp bob-cli

I built the stamp both ways on a scratch clone of the real crate (1.17 million lines) and timed a rebuild where only the commit changed. This is the docs-only pull case. These are single runs on apollo (16 cores, some other load), so read them as scale, not precision.

| Approach | Rebuild when only the commit changed | Verdict |
| --- | --- | --- |
| Environment variable read by `main.rs` | **1.1 s**, 1 compile unit | **Use this** |
| Git-aware `build.rs` (also how crates such as `vergen` work) | 48.9 s, 2 compile units | Rejected: it rebuilds the whole library |
| Ask git at run time, as SASE does | none | Rejected: wrong once the checkout moves |
| Bump `Cargo.toml` on every commit | n/a | Rejected: the release train owns that number (`decisions:bob-cli-releases-ride-a-daily-train`) |

Cargo tracks the variable by itself. In a small test, `cargo install --path` picked up each new value and dropped back to `+unstamped` when the variable was unset.

**Why `+`, and not rustc's `0.8.0 (9b60a310a 2026-12-13)`?** The rustc style reads well, but the panel you already have installed rejects it and would show no version at all. Its pattern accepts every `+` form proposed here, within its 32-character limit. So the bob-cli half can ship first, and your current panel will show `BOB (0.8.0+130.g9b60a310a)` straight away. SemVer also says build metadata after `+` is ignored when comparing versions.

**Is it really unique?** I computed the string for all 1,834 commits on master since v0.2.0 and got 1,834 different strings. The hash is fixed at 9 characters, as in SASE. Git's automatic length varies between clones, which would give one commit two names.

### What each kind of build prints

I ran the script in the appendix against real clones of bob-cli:

| Checkout | Result |
| --- | --- |
| master | `0.8.0+130.g9b60a310a` |
| master, linked worktree | `0.8.0+130.g9b60a310a` |
| release tag | `0.8.0` |
| release tag with edited source | `0.8.0+0.g781fa1724.dirty` |
| new untracked file in `src/` | `0.8.0+130.g9b60a310a.dirty` |
| untracked file elsewhere | `0.8.0+130.g9b60a310a` |
| tags missing, or shallow clone | `0.8.0+g9b60a310a` (still names the commit) |
| no `.git`, or nested in another repo | `0.8.0+unstamped` |

It takes about 40 ms and never fails the build.

### Do not replace the version everywhere

`CARGO_PKG_VERSION` is also used for things that are not the build's identity: a cache key, the script cache directory, the web-fetch user agent, and the docs catalog. Change only what `bob --version` prints. A blanket replacement would also pull the stamp into the library and bring back the 49 s rebuild.

## How to stamp the Mac app

`bundle.sh` already copies `Info.plist` into the app and then signs it. Set two values between those steps:

- `BobBuildVersion` = `0.1.0+926.gca8f86cf8`, a custom key that the title reads.
- `CFBundleVersion` = `926`, the commit count.

Leave `CFBundleShortVersionString` at `0.1.0`. Apple allows only digits and periods there, so the full string cannot go in it.

This compiles nothing extra, and signing seals the value. The app should read the key once at launch, so it reports the code that is running even if a newer bundle lands on disk.

The app has no release tags, so count all of its commits. For the same reason SASE's own rule would print `0.1.0+untagged.gca8f86cf8`, which is uglier and tells you less. Two other differences from bob-cli:

- SwiftPM compiles every file under `Sources/`, so untracked files there must count as dirty.
- Scratch copies made without `.git` must print `+unstamped`, not fail.

## Plan

**Phase 1: bob-cli.** Useful alone, with no Mac change.

1. Add `scripts/build-version` (appendix), with a test for each row of the table above.
2. In `just install`, add `BOB_BUILD_VERSION` to the existing `env RUSTC_WRAPPER= cargo install …` call. Compare the stamp again after the build, and warn if the checkout moved meanwhile.
3. In `main.rs`, read `option_env!("BOB_BUILD_VERSION")`, fall back to `+unstamped`, and pass the result to the library for `--version`.
4. Set the same variable in `release-binaries.yml`, and fail the job if `bob --version` does not match the tag.
5. Update `bob-host-currency` for the new format. Better still, have it check whether the stamped commit contains the required one. That answers directly what its hand-written behaviour probes answer indirectly.
6. Update `tests/cli/help.rs`, `docs/reference/releases.md`, and `docs/guides/install-a-tagged-release.md`. The documented `cargo install --git --tag` route will print `+unstamped`.

Commit it as `feat(cli):` without `!`. Release binaries print the same bytes as before, and the documented first line is still `bob <version>`.

**Phase 2: bob-mac-capture.**

1. Stamp `Info.plist` in `bundle.sh`.
2. Give `CapturePanelTitlePresentation` two halves, each with its own state and its own "last seen" value.
3. Redraw the title, Settings rows, window title, and VoiceOver label. VoiceOver should say "CLI 0.8.0 plus 130 commits", not spell out the hash.
4. Extend the layout tests with the dirty worst case at 620 pt, and update `capture-panel.md`, `settings.md`, and `protocol.md`.

Neither phase touches a keystroke lane or makes the app read the vault. The title keeps its current `bob --version` lane (`decisions:capture-keystrokes-have-latency-budgets`, `decisions:mac-capture-is-a-thin-client`).

**Record a decision** when this lands: installed builds name their commit, the stamp enters through the environment and only `main.rs`, and keys and protocols keep the plain version. Without it, someone will reasonably "clean this up" into a `build.rs`.

## Risks

- **An older `bob` with the new panel** shows `cli 0.8.0`, which looks like an exact release. It corrects itself at the next install, and `just install-all` installs `bob` first.
- **crates.io.** Publishing is still in rehearsal. A crates.io install would print `0.9.0+unstamped`. Before that goes live, add a tiny `build.rs` that only checks for `.cargo_vcs_info.json`, the file Cargo puts in published packages. It never looks at git, so it avoids the rebuild cost. It is not needed now.
- **The accent may feel busy** if you install many times a day. It lasts for one showing of the panel. If it grates, remove it rather than adding a setting.

## Not verified

- No Swift was compiled or run; this host has no Swift toolchain. I tested the installed panel's version pattern by running the same expression in Python.
- Build times are from apollo, not the Mac.
- The `Info.plist` steps come from reading `bundle.sh` and Apple's documentation, not from a signed build.

## Appendix: tested `scripts/build-version`

```bash
#!/usr/bin/env bash
# Print this checkout's exact identity. Never fails a build.
set -uo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
base="$(sed -n 's/^version = "\(.*\)"$/\1/p' "$root/Cargo.toml" | head -n 1)"
g() { git -C "$root" "$@" 2>/dev/null; }

sha="$(g rev-parse --verify 'HEAD^{commit}')" || sha=""
top="$(g rev-parse --show-toplevel)" || top=""
if [[ -z "$sha" || "$(cd "$top" && pwd -P)" != "$root" ]]; then
  printf '%s+unstamped\n' "$base"; exit 0
fi
dirty=".dirty"
if edits="$(g status --porcelain --untracked-files=no)" &&
   extra="$(g ls-files --others --exclude-standard -- src)" &&
   [[ -z "$edits$extra" ]]; then dirty=""; fi
tag="refs/tags/v$base"
if [[ -z "$dirty" && "$(g rev-parse --verify "$tag^{commit}")" == "$sha" ]]; then
  printf '%s\n' "$base"; exit 0
fi
count=""
if [[ "$(g rev-parse --is-shallow-repository)" == false ]] &&
   n="$(g rev-list --count "$tag..HEAD")"; then count="$n."; fi
printf '%s+%sg%s%s\n' "$base" "$count" "${sha:0:9}" "$dirty"
```

## Sources

- **bob-cli:** `src/main.rs`, `src/runner.rs`, `src/native/vault_cache.rs`, `justfile`, `Cargo.toml`, `release-plz.toml`, `.github/workflows/release-binaries.yml`, `scripts/dev/bob-host-currency`, `tests/cli/help.rs`
- **bob-mac-capture:** `BobVersion.swift`, `BobVersionStore.swift`, `BobVersionAcknowledgement.swift`, `CapturePanelTitlePresentation.swift`, `CapturePanelTitleView.swift`, `CapturePanelTitleLayoutTests.swift`, `Scripts/bundle.sh`, `Scripts/install.sh`
- **sase:** `src/sase/version/_display.py`, `src/sase/version/_git.py`, `src/sase/ace/tui/util/app_version.py`
- **Earlier design:** `plan:202612/cap_panel_title.md`, `plan:202610/fast_just_install.md`
- **Decisions:** `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`
- **External:** [Cargo build scripts](https://doc.rust-lang.org/cargo/reference/build-scripts.html), [SemVer, item 10](https://semver.org/), [git describe](https://git-scm.com/docs/git-describe), Apple's [CFBundleShortVersionString](https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleshortversionstring) and [CFBundleVersion](https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion)
