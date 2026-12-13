# Better versions: a quiet capture header with trustworthy build identity

Independent research by **cdx**, 2026-12-13, for `bob.md#^better-versions`.

## Recommendation at a glance

Do this feature. It solves a real diagnostic problem, and removing the redundant wordmark is a sensible visual improvement. Build it as **two explicitly named component identities behind one small, polished header control**: the existing bullet-b logo, an App value, a CLI value, and a disclosure affordance. A small Versions view supplies full hashes and Copy Versions.

The more important work is underneath the header: compile source identity into both products, keep release numbers separate from commit identity, and query the exact CLI executable that capture uses. Preserve the existing asynchronous version lane and its executable-change invalidation. Avoid runtime checkout inspection, per-keystroke version queries, synchronized version numbering, and update checking.

I recommend borrowing SASE's distinction between release version and source revision, **without adopting its tag-distance string as Bob's canonical identity**. A component-qualified full Git object ID is the stable identity; short hashes are presentation. Dirty and unavailable source states must be explicit.

## 1. Request, evidence, and limits

The task returned by a read-only `bob query` against the `bob` note is:

> Add much better support for bob version in capture panel!
>
> - Remove “BOB” (just show bob-mac-capture icon—the b with a dot inside it).
> - Show bob-cli version and bob-mac-capture version somehow.
> - Make the versions always unique for a given commit hash; see how SASE does this for inspiration.

Its notes reference `img/20261210_073310.png`, and it links back to `done/bob_done#^cap-panel-title`. I used the task text and current implementation as the inputs. I did not read any peer research report, peer transcript, or peer findings. I did not consult earlier research artifacts either.

Source snapshots inspected:

| Repository | Commit | Scope |
| --- | --- | --- |
| bob-cli | `9b60a310a9fc0c93eb467f6ff7313730db795627` | Version output, command routing, Cargo packaging, release train |
| bob-mac-capture | `ca8f86cf8cb6b5f3f307e3c334c8400cabebc858` | Header rendering, version cache, executable identity, bundle assembly, tests |
| sase | `db1149c40ec7dda5f79c6edeb64a5bca9f18ee9e` | Display-version derivation, Git probing, runtime inventory, TUI title |

The linked/external repositories were opened through `sase repo open`. External documentation was checked on the research date. This is design research, not an implementation or a measured UI prototype. No Swift code was changed or compiled. The task's reference PNG was not inspected: the vault was readable through `bob query`, but was not available through the configured `sase repo open bob` name. Consequently the visual recommendations below are grounded in current layout source and tests, not a claim of pixel-level review of that screenshot.

## 2. What already exists—and why the current result is insufficient

### The header is already a restrained title overlay

`CapturePanelTitleView` draws the existing `StatusItemGlyph`, the tracked small-caps “BOB” wordmark, and a parenthesized CLI version. Its typography is 11 pt; the glyph is 13 pt. `CapturePanelView` centers the overlay on the titlebar controls and makes it mouse-transparent. The normal content width is 760 pt and the minimum is 620 pt. Hosted tests cover centering, traffic-light clearance, and an unchanged editor eye line across version states. These are valuable constraints to preserve. [Mac title view](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Sources/BobMacCapture/CapturePanelTitleView.swift), [layout and overlay](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Sources/BobMacCapture/CapturePanelView.swift), [layout tests](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Tests/BobMacCaptureTests/CapturePanelTitleLayoutTests.swift).

The requested b-with-dot already exists as vector drawing code. Reuse it; no new logo asset, icon font, or generated illustration is needed. It is a template image with a defined 18 pt canvas and an unresolved variant. [Glyph source](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Sources/BobMacCapture/StatusItemGlyph.swift).

### The version-fetch architecture is mostly right

`BobVersionStore` reads the CLI asynchronously at launch, checks executable identity on show, retries after failure, and resets on Recheck Bob. It uses an independent `bob-version` lane with a five-second timeout and does not cancel capture work. Acknowledgment highlights a changed version during its first presented show, then persists it when the panel hides; the first observation is quiet. Reuse these mechanisms rather than creating a second polling service. [Store](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Sources/BobMacCapture/BobVersionStore.swift), [process client](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Sources/CaptureCore/BobProcessClient.swift), [acknowledgment state](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Sources/CaptureCore/BobVersionAcknowledgement.swift).

The missing information is upstream. Bob's Clap command uses `CARGO_PKG_VERSION`, currently `0.8.0`. A test explicitly requires `bob <package-version>\n`. The observed checkout was **130 commits beyond `v0.8.0`** (`git describe` returned `v0.8.0-130-g9b60a310`), while its Cargo version remained `0.8.0`. Separately, the installed `bob --version` returned `bob 0.8.0`; that output does not prove which commit produced that installed binary. This is exactly the ambiguity the task should remove. [Runner](https://github.com/bobs-org/bob-cli/blob/9b60a310a9fc0c93eb467f6ff7313730db795627/src/runner.rs), [exact-output test](https://github.com/bobs-org/bob-cli/blob/9b60a310a9fc0c93eb467f6ff7313730db795627/tests/cli/help.rs).

### The app has no useful source identity yet

The checked-in plist has `CFBundleShortVersionString = 0.1.0` and `CFBundleVersion = 1`. `Scripts/bundle.sh` builds, copies the executable and unchanged plist, then signs the bundle. Merely displaying that plist value would fulfill the checkbox superficially while preserving the underlying ambiguity. [Plist](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Resources/Info.plist), [bundle script](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Scripts/bundle.sh).

There is also a migration trap: the current CLI-version parser rejects strings longer than **32 characters**, additional tokens, and non-version prose. Full hashes cannot simply be appended to the old output without considering deployed apps. Ordinary short build-metadata suffixes are already accepted. [Parser](https://github.com/bobs-org/bob-mac-capture/blob/ca8f86cf8cb6b5f3f307e3c334c8400cabebc858/Sources/CaptureCore/BobVersion.swift).

## 3. Critique and explicit requirement adjustments

The idea is good because App and CLI are installed independently and can change several times between named releases. A bug report needs both identities. The icon-only brand also frees titlebar space for useful information.

The risk is turning a fast capture surface into a deployment console. The feature succeeds when ordinary capture remains visually calm, while answering “what am I running?” takes one glance and copying exact evidence takes one click.

I propose the following adjustments:

| Original ambiguity | Recommended requirement | Reason |
| --- | --- | --- |
| “Always unique for a given commit hash” | Every supported clean-source build exposes a stable identity comprising component + object algorithm + full commit ID. Different commits yield different identities, subject to Git's normal hash assumptions. | A release number or short hash alone is insufficient. The same SHA in unrelated repos is not an application identity. |
| “Version” as one string | Distinguish package/release version, source identity, and runtime compatibility. | They answer different questions. App and CLI numbers need not match. |
| Dirty builds unspecified | Mark modified sources explicitly; do not promise that two different dirty trees at the same commit have distinct identities in v1. | `.dirty` is a warning, not a fingerprint of all changes. Supporting dirty-tree identity requires a separate source-snapshot contract. |
| Missing Git unspecified | Display “build unknown,” with nullable provenance fields. Official distribution builds must have known provenance. | Guessing a hash or quietly presenting a release as exact would be misleading. |
| “Show both somehow” | Both components are named in the header at supported widths; full values are available in one Versions view and Settings. | Removes label ambiguity without exposing long diagnostics permanently. |
| Icon replaces wordmark | Remove visual “BOB,” but preserve the window's accessible Bob Capture name. | Brand recognition should not remove assistive-technology context. |
| No interaction specified | Add a small disclosure control and Copy Versions, using the same model as Settings. | Makes exact identities useful without forcing people to transcribe hashes. |
| No operational scope stated | No update checker, release browser, plugin inventory, forced restart, or version-equality compatibility gate in this feature. | Each would add independent behavior unrelated to trustworthy identity. |

A clean source identity is **not** an artifact checksum. The same commit can produce different architectures, debug/release builds, signatures, or binaries compiled with different toolchains. Include target and build configuration in details; introduce artifact digests only if byte-level reproducibility becomes a separate requirement.

## 4. What to borrow from SASE

SASE's display function returns the tag version for an exact clean tag, `version+distance.gshortsha` after a tag, an added `.dirty` marker for changes, and `base+untagged.gshortsha` without a usable tag. A missing distance is explicitly `unknown`, not falsely zero. Its Git probe retains the full commit and obtains a short abbreviation with `--short=9`. Its TUI initially paints a cheap release string, then resolves richer metadata off the event loop. [Display function](https://github.com/sase-org/sase/blob/db1149c40ec7dda5f79c6edeb64a5bca9f18ee9e/src/sase/version/_display.py), [Git probe](https://github.com/sase-org/sase/blob/db1149c40ec7dda5f79c6edeb64a5bca9f18ee9e/src/sase/version/_git.py), [TUI helper](https://github.com/sase-org/sase/blob/db1149c40ec7dda5f79c6edeb64a5bca9f18ee9e/src/sase/ace/tui/util/app_version.py).

Borrow explicit component records, readable build suffixes, honest unknown states, and nonblocking presentation. Do not copy runtime Git lookup into compiled Bob binaries: a checkout can advance after installation, move, disappear, or belong to a different installed executable.

Also avoid using tag distance as the canonical key. `git describe` depends on available reachable tags; Git documents both its tag selection and abbreviated-name behavior. Shallow clones, later-added tags, and tag availability can change the description without changing the commit. A source ID based directly on the full commit avoids that dependency. [Git describe documentation](https://git-scm.com/docs/git-describe).

SASE is inspiration, not evidence that its whole version-inventory system belongs in Bob. Two small build records are enough here.

## 5. Proposed experience

### Resting header

One centered titlebar group, on the existing titlebar baseline:

```text
 [existing bullet-b]   App 0.1.0 · ca8f86cf    CLI 0.8.0 · 9b60a310   ⌄
```

These are illustrative strings derived from inspected revisions, not a claim that these builds are installed on the Mac. Eight hexadecimal characters in this compact view are abbreviations; identity comparisons and copying use the full ID. The machine-readable display string uses a longer abbreviation, proposed at 12 characters.

- Reuse the current vector mark, approximately its existing 13 pt size. Remove the wordmark completely.
- Keep the current 11 pt text as the starting point. Use normal system type for labels and versions, a monospaced treatment for hash fragments, and restrained secondary colors with adequate contrast.
- Let whitespace separate App and CLI; avoid boxes around every value, bright badges, or a two-line status strip.
- Give the combined group a proper button affordance, focus ring, hover/pressed states, and the tooltip “Show versions.” A quiet chevron makes its action discoverable. A bare clickable logo is too hidden.
- Keep the titlebar height, editor eye line, footer position, and hotkey behavior unchanged. A version result must not resize the panel.
- Measure the safe center span against the traffic lights. If long versions exceed it, omit hash fragments from the header before truncating component names or shrinking type. The Versions view retains everything. Both App and CLI stay named at 620 and 760 pt.

Apple recommends transient popovers for a small set of related details and actions, and recognizable button behavior with suitable labels and interaction feedback. That fits a single Versions view; it does not justify a dashboard. [Apple popover guidance](https://developer.apple.com/design/human-interface-guidelines/popovers), [Apple button guidance](https://developer.apple.com/design/human-interface-guidelines/buttons).

### Versions view

```text
Versions

Bob Mac Capture
0.1.0+gca8f86cf8cb6
Commit       ca8f86cf8cb6b5f3f307e3c334c8400cabebc858
Source       Clean
Target       macOS arm64 · release

Bob CLI
0.8.0+g9b60a310a9fc
Commit       9b60a310a9fc0c93eb467f6ff7313730db795627
Source       Clean
Executable   ~/.cargo/bin/bob

[Copy Versions]                         [Recheck Bob]
```

Target/configuration values above are mockup examples. Use actual embedded values in the implementation. The app's name is expanded here so “App” has an obvious meaning. The CLI path is useful because the configured executable, not whichever `bob` a terminal shell finds, is the one being diagnosed.

Copy Versions produces plain text containing both component names, base versions, full source IDs, source state, targets, and CLI executable path. It should exclude draft contents, vault paths, environment dumps, and unrelated settings. Copy does not dismiss the capture panel; a brief “Copied” label is enough feedback.

The view is read-only except for Copy Versions and the existing Recheck Bob action. It opens only on explicit interaction, never when a new version arrives. Escape, `q`, and Ctrl+[ dismiss this layer through the normal dismissal path and return focus and selection to the retained draft. If selection/copy controls are implemented as text controls, apply the existing `q` text-context exception. Return while this view has focus must not accidentally submit the hidden draft.

Keep blank titlebar regions draggable. The current full overlay has `.allowsHitTesting(false)`: changing that to true for its entire GeometryReader would risk intercepting the editor/window. Only the bounded header control should receive input. Preserve the measurement anchor or replace it with an equivalent test seam.

### State treatment

| Situation | Header | Details/action |
| --- | --- | --- |
| Known clean App and CLI | Both compact versions and hashes | Full source IDs |
| First launch, CLI pending | App known; `CLI …` | Loading text, no blocking spinner over capture |
| Old CLI with only a release number | `CLI 0.8.0` | “Commit unavailable in this build” |
| CLI cannot be located | `CLI not found` | Existing Settings/Recheck recovery |
| Version probe fails but executable exists | `CLI unknown` | Distinguish timeout, exit failure, or invalid response |
| New executable detected, query pending | Keep old value only if visibly marked “checking” | Never describe it as the verified identity of the new file |
| Modified source build | A small `modified` qualifier where space permits | Clear source-state text; no clean-build claim |
| Known source ID changed | Brief emphasis on the affected component during first shown session | Accessible “build changed”; clear on hide |

“Changed” is more accurate than “updated”: a rollback or branch switch is also a change. Do not compare hashes lexicographically or interpret App/CLI number differences as a problem. First observation, migration from a release-only acknowledgment, and unknown metadata should not generate celebratory change indicators. If a fingerprint for dirty source is not implemented, dirty-to-dirty changes are simply not distinguishable.

## 6. Identity and CLI contract

### Embed one record per component

Use a small, versioned build-information record. A proposed CLI response is:

```json
{
  "schema_version": 1,
  "component": "bob-cli",
  "package_version": "0.8.0",
  "display_version": "0.8.0+g9b60a310a9fc",
  "source": {
    "kind": "git",
    "algorithm": "sha1",
    "commit": "9b60a310a9fc0c93eb467f6ff7313730db795627",
    "dirty": false
  },
  "target": "aarch64-apple-darwin",
  "profile": "release"
}
```

The target/profile here illustrate the wire shape. `dirty` is nullable when cleanliness is unknown; commit and algorithm are nullable without source metadata. `kind` distinguishes Git checkout, packaged VCS metadata, explicit build provenance, and unknown. Validate lengths/types and tolerate additive fields. The source ID is derived from component, algorithm, and full commit; do not maintain an independent counter as a second source of identity.

For clean builds, use `<base>+g<12-hex>` as the readable build string, including builds at tags. This makes the mapping independent of tag availability. Dirty builds append `.dirty`; fully unknown builds use an explicit unknown state. Full identity remains available even if a compact label collides. Keep repository naming explicit when copying records from the two repos.

SemVer build metadata does not change version precedence. These suffixes identify builds; they are not a mechanism for sorting updates or proving compatibility. [Semantic Versioning 2.0.0](https://semver.org/).

### Add a structured read-only command

Propose `bob version -f json` / `bob version --format json`, with a human-readable default. Place it in the appropriate Setup/help inventory; use the normal command registry and completion mechanisms. It must work without a vault, config file, network, source checkout, or runtime Git executable. It should return compiled data directly.

Use the same build record for `bob --version`. My preferred eventual output is:

```text
bob 0.8.0+g9b60a310a9fc
```

This is a deliberate behavior change from an explicitly tested exact output. Mark the CLI change with `!`, update its output contract and documentation, and let the scheduled release train determine the new package version. Do not manually bump Cargo or changelog versions. The `0.8.0` example is illustrative; the actual release containing a breaking contract change will follow the existing train policy.

Roll out the structured endpoint and new Mac decoder before relying on the changed flag output. New Mac + old CLI falls back to the current `--version` parser and reports the commit as unavailable. Recognize an unsupported command/format as that fallback case; a timeout or malformed response from a supposedly supported endpoint should remain a diagnostic failure, not be silently laundered into success. Cache unsupported capability by executable identity so it does not cause two process launches on every show.

The known older Mac parser accepts typical 12-character suffixes within its 32-character limit. Test actual release and dirty examples during rollout; do not assume all future long base versions will fit. New UI rendering must not inherit that parser's display-length limit.

An even narrower alternative is to leave `--version` permanently release-only and expose exact identity solely through `bob version`. That avoids the output break, but preserves an easy-to-misread diagnostic command. I prefer the coordinated change because this task explicitly aims to make versions useful for identifying commits.

## 7. Build and runtime reliability

### Rust build provenance

Add a build-time producer and a small typed runtime module. Preserve `CARGO_PKG_VERSION` as the release authority. The producer obtains the current package's full commit and cleanliness without networking, then writes generated Rust/constants in Cargo's `OUT_DIR`.

Recommended provenance order is contextual, not blind Git discovery:

1. A validated explicit build manifest when building an exported source tree; validate it against the actual checkout if both exist.
2. Packaged `.cargo_vcs_info.json` for Cargo-packaged source, including its dirty flag.
3. Git metadata for the repository that owns this package, when building directly from that checkout.
4. Explicit unknown fields for unsupported/local archive cases.

Never accidentally use a parent repository's SHA when a source archive is unpacked inside another checkout. Cargo documents packaged VCS metadata as best-effort information rather than cryptographic proof that the tarball matches it; treat it accordingly. [Cargo package documentation](https://doc.rust-lang.org/cargo/commands/cargo-package.html).

Correctness must hold on incremental builds. Watching only a literal `.git/HEAD` is inadequate: symbolic HEAD may stay unchanged while its branch ref advances, refs may be packed, and `.git` may be a worktree pointer file. Dirty/clean transitions can occur without a commit. Use Git-resolved metadata paths, relevant package/source inputs and build-manifest inputs; test invalidation before optimizing it. Exclude generated outputs from dirtiness. Cargo supports input invalidation directives and compile-time environment values; generated output belongs in `OUT_DIR`. [Cargo build-script documentation](https://doc.rust-lang.org/cargo/reference/build-scripts.html).

The existing explicit Cargo package include list deserves a package-content check for every newly introduced helper/input. Prove the extracted crate can produce the same provenance without the checkout. A build script that works only in a full development clone is not sufficient.

The release-binaries workflow checks out the release tag, while the release train creates a separate bump commit. Build identity must describe the **checked-out build commit**, not the triggering workflow's `github.sha`, the pre-bump CI SHA, or the master tip. Existing release decisions remain intact. [Binary workflow](https://github.com/bobs-org/bob-cli/blob/9b60a310a9fc0c93eb467f6ff7313730db795627/.github/workflows/release-binaries.yml).

### Swift build provenance

Generate an immutable Swift build record before compilation and use that in the running app. The bundler should consume the same build manifest for any custom plist fields, validate consistency, and sign only afterward. Do not independently run Git after compiling and stamp that newer answer onto an older executable.

Cover the supported `just` build/bundle paths, CI, install helper, and raw SwiftPM development entry points. An unstamped developer build must show unknown identity rather than accidentally reusing an old generated source file. The generation mechanism should make changed metadata a build input, avoid tracked source-file churn, and verify that source state did not change during official build/bundle assembly. A focused implementation spike should choose the SwiftPM plugin versus wrapper integration and prove these paths on macOS before wider UI work; the invariant matters more than the generator language.

Keep the record compiled into the process. Replacing an installed `.app` while an older process is still alive must not make that process advertise the replacement's revision. Runtime inspection of the installed bundle or source checkout is not the source of truth for the running executable.

Use custom metadata/compiled fields for hashes. Apple's `CFBundleShortVersionString` uses three numeric components, and `CFBundleVersion` uses numeric components as well; neither is the place for a Git suffix. Numeric distribution build sequencing remains a separate packaging concern. There is no reason to add an App Store release pipeline to complete this source-build feature. [Apple version number](https://developer.apple.com/help/glossary/version-number/), [Apple build version](https://developer.apple.com/documentation/bundleresources/information-property-list/cfbundleversion).

### Runtime freshness and races

Keep the existing version-store lifecycle. Read the app record synchronously from compiled data; query CLI identity on the background version lane at launch, on relevant show/invalidation, and on explicit recheck. Add zero per-keystroke processes and zero vault scans.

The existing executable token includes path, device, inode, size, and modification time. Extend/verify it for configured symlink paths and their targets; a target replacement must invalidate identity even when the link itself is unchanged. Use the same resolved path and process environment as capture—never a separate shell `which bob`.

A result should be accepted only for the client generation and executable identity it queried. Compare identity before and after the probe, discard a raced replacement, and allow one coalesced retry. If the file keeps changing, retain an explicit uncertain state. This is enough for practical freshness; it is not an attestation that every future capture process must execute identical bytes.

Do not hash the entire binary every time the panel opens. File identity is an invalidation signal; the queried compiled record is the report. If a visible Versions view offers Recheck Bob, a continuously running file watcher is unnecessary in v1. Document freshness as “checked on launch, show, and recheck,” not live installation monitoring.

## 8. Compatibility, decisions, and implementation boundaries

The relevant decisions were read through audited memory access:

- `decisions:mac-capture-is-a-thin-client`: CLI owns its metadata and protocol; Swift owns presentation and orchestration. No capture grammar moves into Swift.
- `decisions:capture-keystrokes-have-latency-budgets`: no version work on the input lane; preserve hotkey-to-panel p95 ≤ 60 ms and the existing lane budgets. Mac measurements, not Linux source inspection, qualify acceptance.
- `decisions:bob-cli-releases-ride-a-daily-train` and `decisions:release-bumps-merge-back`: preserve train ownership and tag/bump semantics; mark actual CLI output breaks with `!`.
- `decisions:q-and-ctrl-bracket-mirror-esc`: the new detail layer must participate in existing dismissal dispatch.

Bob's schemas and capability/grammar checks already govern whether operations are supported. A version display should not add a broad green “compatible” claim or block capture because two release numbers differ. A build-info schema version is only the schema of that small response; it does not certify capture compatibility.

Likely implementation surfaces:

| Area | Existing anchors / proposed additions |
| --- | --- |
| CLI provenance | New build-time producer and typed build-info module; `src/runner.rs`; CLI registry/completion |
| CLI validation | Existing `tests/cli/help.rs`; provenance fixtures; package/archive and incremental-build tests |
| Mac decoding | `BobProcessClient`, `BobVersion` fallback, new structured build-info value |
| Mac state | Extend `BobVersionStore`; compare component source IDs; migrate acknowledgment state quietly |
| Mac presentation | `CapturePanelTitlePresentation`, `CapturePanelTitleView`, bounded title overlay, Versions view, Settings |
| App packaging | `Scripts/bundle.sh`, Swift build entry points, compiled build record, consistency/signing checks |
| Documentation | CLI version/release reference, Mac capture panel/protocol/install docs, copied-output examples |

Do not globally replace `CARGO_PKG_VERSION` in cache keys or catalogs as part of this work. Those fields have separate contracts. The new source identity should be used where this feature needs it; cache invalidation redesign is outside scope.

## 9. Alternatives and tradeoffs

| Approach | Benefit | Cost / decision |
| --- | --- | --- |
| Just remove BOB and show two plist/package numbers | Very small UI change | Does not distinguish source builds; reject as incomplete |
| Show both full version strings/hashes permanently | Maximum immediate detail | Crowds capture and long values collide with chrome; keep full values in details |
| Icon only, versions only in Settings | Most minimal header | Misses the requested at-a-glance visibility and hides which component changed |
| Copy SASE tag-distance formatting exactly | Familiar dev-version style | Depends on local tag/history availability; useful optional detail, poor canonical key |
| One common version for App and CLI | Looks simple | Requires lockstep releases without proving wire compatibility; reject |
| New timestamp or build counter for every compile | Distinguishes build events | Same source becomes a different identity after rebuild; branch/count issues remain |
| Embedded source identities with compact dual labels | Accurate, small, works offline | Requires careful build stamping and a small new protocol; recommended |

The details popover adds interaction complexity because this is a non-activating panel. If a macOS prototype cannot preserve focus, dismissal, and dragging reliably, ship the same two visible labels with an explicit Versions action in the existing menu/Settings first. Do not compromise capture mechanics to force a titlebar popover. That is a bounded fallback, not a reason to delay provenance work.

## 10. Delivery sequence and acceptance evidence

This is a recommended work breakdown, not a staged SASE implementation plan.

1. **Prove provenance.** Implement the CLI record/endpoint and app stamping through real build paths. Demonstrate two commits with the same package version yield different source identities; demonstrate rebuilding one clean commit yields the same identity.
2. **Integrate state.** Decode structured metadata, add legacy fallback, retain identity caching, handle replacement races, and migrate acknowledgment state. Expose both records in Settings and copied text first.
3. **Finish the header.** Remove BOB, add compact labeled values, implement the bounded control/detail layer, and validate geometry/focus on macOS.
4. **Coordinate output and ship.** Make the agreed `--version` contract change, update docs/tests, run required repository checks, and follow the existing release train. Keep exact-SHA macOS CI verification mandatory for Swift changes.

Acceptance cases should test behavior, not merely assert implementation strings:

| Test area | Required evidence |
| --- | --- |
| Identity | Same clean commit across rebuilds is stable; distinct commits with unchanged base version differ; full IDs survive copy/JSON |
| Source states | Clean, tracked edit, untracked source input, staged edit, dirty-to-clean, missing Git, missing provenance, packaged metadata |
| Repository shapes | Normal clone, detached HEAD, shallow/no-tag checkout, packed refs, Git worktree, exported source inside an unrelated repo |
| Incremental build | Commit-only change and source-state transition update the embedded record without a manual clean |
| Packaging | Extracted crate and signed `.app` report the build manifest's revision; tag/bump SHA is correct; metadata is generated before signing |
| Runtime replacement | Same-path CLI replacement, symlink-target change, path override change, slow older probe arriving after a newer client |
| App replacement | Old process retains its compiled identity after installation is replaced; restarted process reports the new one |
| Legacy/failure | Old CLI, unsupported build-info schema, malformed JSON, missing fields, timeout, nonzero exit, executable missing; capture stays usable where it was usable before |
| UI | 620/760 pt widths; long values; light/dark/inactive/high-contrast states; Retina/non-Retina; no traffic-light overlap or editor movement |
| Interaction | Keyboard access, VoiceOver labels, copy feedback, retained draft/selection, layered Esc/q/Ctrl+[, Return isolation, blank-titlebar dragging |
| Performance | No per-keystroke version calls; unchanged executable causes no repeated version spawn; hotkey/typing benchmarks remain within project budgets |

Use the existing portable version/parser/store tests and hosted title geometry tests as starting points. The Mac repository explicitly requires compilation and macOS CI; portable tests alone cannot validate the AppKit/SwiftUI targets. The final visual acceptance should include actual Mac screenshots of normal, changed, unknown, and narrow states. None of those implementation acceptance checks has been claimed as completed by this research.

## 11. Recommended solution

**Implement a compact bullet-b header with separately labeled App and CLI builds, backed by immutable build-time source identities and one small Versions view with Copy Versions.** Keep existing release numbering and asynchronous refresh behavior. Add a structured `bob version -f json` response, then coordinate a short commit suffix in `bob --version` as an explicit output-contract change. Store and compare full component-qualified commits; abbreviate only for display. Treat dirty and unavailable provenance honestly, preserve capture focus and latency, and validate the build/invalidation paths before polishing the final titlebar.

This is worth doing. The success criterion is simple: Bryan can recognize the two running components immediately, copy exact identities without investigation, and continue capturing without noticing any additional machinery.
