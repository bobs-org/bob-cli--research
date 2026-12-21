# Transparent Capture Panel Design (`^transparent-capture-panel`)

> **Task:** `bob.md` `^transparent-capture-panel` — *"Make the capture panel slightly transparent, so I can see the window behind it! The goal is to make it so the capture panel hides as little of the user's screen (they could be browsing Obsidian or their web browser, for example) while keeping the capture panel's contents highly readable."*
>
> **Scope:** `bob-mac-capture` only (zero `bob-cli` changes per `decisions:mac-capture-is-a-thin-client`). Targets macOS 26 Tahoe (`Package.swift`: `.macOS("26.0")`).
>
> **Governing decisions consulted:** `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:idle-capture-shows-ledger-agenda`, `decisions:idle-capture-mirrors-walk-attention`, `decisions:idle-capture-shows-day-ribbon`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:q-and-ctrl-bracket-mirror-esc`.

---

## Executive Summary

1. **The pain point is real, and the Capture Panel is overdue for a surface upgrade.** Capture is now the *only* solid opaque floating panel left in `bob-mac-capture` (`isOpaque = true`, solid `windowBackgroundColor`), landing dead-center at `760 pt` wide and growing downward to 400–600+ pt with the Idle Agenda or previews. Every sibling floating surface (`RefsPanel`, `SnoozeWakeHUD`, `RefsCopyHUD`, `HighlightsLinkHintsPanel`) already uses macOS 26 translucency — and ironically, 18+ views *inside* `CapturePanelView` already declare `.background(.regularMaterial)` or `.background(.thinMaterial)` on top of an opaque shell that hides the effect.
2. **Critique — static transparency alone cannot satisfy both halves of the goal.** "See the window behind it (Obsidian or a web browser)" and "keep the capture panel's contents highly readable" conceal an optical paradox:
   - **Blurred translucency** (native macOS frost / Liquid Glass) looks beautiful and preserves foreground legibility, **but Gaussian blur destroys 12–16 pt text in Chrome or Obsidian behind the panel** — you get ambient spatial context, not readable background text.
   - **Unblurred semi-transparency** (`alphaValue` or clear tinted backing) **fails both jobs at once**: at 85–90% opacity, background text is still hard to read while ghost glyphs intrude behind your draft; at 55–70% opacity, background text becomes legible only by washing out Capture's 20+ semantic syntax colors, `0.16` brown/teal washes, and `0.08–0.12` diff tints — especially in the killer cross-polarity case (**Dark Mode Capture Panel over a bright white Chrome webpage**).
3. **Recommended Solution — a cohesive three-part design:**
   - **Pillar 1 (Resting surface — beautiful & high-contrast):** Give `CapturePanelWindow` a **two-layer native macOS backdrop**: an AppKit `NSVisualEffectView` (`.behindWindow`, `state = .active`, `.popover` / `.hudWindow` material) behind a clear `NSHostingView`, paired with contrast-protected inner card wells (`0.5 pt` concentric hairline borders matching `RefsPanelView`, plus a light contrast floor inside `AutosizingCaptureEditor`). Configurable via a restrained 3-preset picker in Settings (**Frosted** [default], **Lighter**, **Opaque**), automatically falling back to **Opaque** whenever macOS Reduce Transparency is on.
   - **Pillar 2 (Active Peek Behind — true background reading):** Add **Hold-Option Peek** (`⌥` held alone for `300 ms`, mirroring Capture's existing `⌃`-alone `400 ms` Open-chip gesture). Holding `⌥` smoothly ghosts `panel.alphaValue` to `0.12` so Obsidian or Chrome directly underneath becomes **100% sharp and readable** without dismissing Capture, losing focus, or disturbing your draft; releasing `⌥` or pressing any key snaps immediately back to `1.0`.
   - **Pillar 3 (Effortless nudge aside):** Enable `panel.isMovableByWindowBackground = true` so dragging *any* non-interactive padding, margin, or footer gap slides the panel off an occluded paragraph for the current session (while preserving `CapturePanelPlacement`'s fixed eye line on the next show).
4. **Why `NSVisualEffectView` beats `NSGlassEffectView` for Capture (with a clean escape hatch):** Unlike fixed-size borderless `RefsPanel`, Capture is `.titled`, `.resizable`, preserves traffic-light alignment (`CapturePanelTitleLayoutTests`), resizes its frame synchronously on every keystroke (`setFrame`), stays floating when unfocused, and hosts dense syntax-highlighted editing. `NSVisualEffectView` avoids `.titled` double-shadow/corner conflicts, avoids Tahoe Liquid Glass refraction flicker during live `setFrame` resizes on Bryan's 8 GB M1, keeps `state = .active` when clicking Chrome/Obsidian, and follows Apple's Tahoe HIG rule against raw refractive glass behind dense text editing. Wrapping it in a narrow `CapturePanelBackdropHost` keeps swapping to `NSGlassEffectView` a ~30-line reversible A/B spike on real Mac hardware if desired.

---

## 1. Current State Audit (`bob-mac-capture`)

### 1.1 The Last Opaque Floating Panel in the App

| Floating Surface | Window Style | Backdrop Implementation | Opacity / Blur | Reduce Transparency |
| --- | --- | --- | --- | --- |
| **Bob Refs** (`Refs/RefsPanel.swift`, `RefsPanelView.swift`) | `.borderless`, `.nonactivatingPanel`, fixed size | `NSGlassEffectView(cornerRadius: 20)` + inner `.regularMaterial` well (`r = 12`, `0.5 pt` stroke) | Translucent glass shell + frosted well | Paints `windowBackgroundColor` base |
| **Snooze Wake HUD** (`SnoozeWakeHUD.swift`, `GlassPanelHost.swift`) | `.borderless`, `.nonactivatingPanel` | `GlassPanelHost.install` -> `NSGlassEffectView(cornerRadius: 24)` | Translucent glass | Solid `windowBackgroundColor` layer |
| **Refs Copy / Toast HUD** (`Refs/RefsCopyHUD.swift`, `GlassPanelHost.swift`) | `.borderless`, `.nonactivatingPanel`, pass-through | `GlassPanelHost.install` -> `NSGlassEffectView` | Translucent glass | Solid `windowBackgroundColor` layer |
| **Highlights Link Hints** (`Refs/HighlightsLinkHintsPanel.swift`) | `.borderless`, `.nonactivatingPanel` | Live `NSGlassEffectView` chips | Translucent glass | Solid `windowBackgroundColor` |
| **Capture Panel** (`CapturePanelController.swift:1213`) | `.nonactivatingPanel`, `.titled`, `.fullSizeContentView`, `.resizable` | Direct `NSHostingView` on opaque `NSPanel` (`isOpaque = true`, default `windowBackgroundColor`) | **100% opaque solid slab** | N/A (already opaque) |

### 1.2 The Material Irony Inside `CapturePanelView`

Auditing every `.background(...)` call in `Sources/BobMacCapture/*.swift` reveals that Capture's SwiftUI views were *already* authored with translucent materials:

- **Editor (`CapturePanelView.swift:2368-2376`):** `AutosizingCaptureEditor` already calls `.scrollContentBackground(.hidden)` on `TextEditor` and paints `.background(.regularMaterial)` clipped to `RoundedRectangle(cornerRadius: 8)`.
- **Primary panes (`CaptureAgendaView.swift:91`, `CapturePanelView.swift:1890, 5096`):** `CaptureAgendaPaneView`, `CapturePreviewPane`, and `CaptureCaretGotoCard` already use `.background(.thinMaterial)`.
- **Pickers, cards, and submodes:** `CapturePickerView` (7 sites), `RecordCardView`, `CaptureMoveChoiceView`, `CapturePullInChoiceView`, `CaptureInboxRouteChoiceView`, `CaptureMailCloseCardView`, `CaptureRefParentPickerView`, `CaptureSnippetPickerView`, `CaptureTookCardView`, `GapNoteCardView`, `GcalNotePickerView`, `GcalNoteEditorView`, `MeetingNotesPanelView`, and `CaptureOpenHintCapsule` all already use `.background(.regularMaterial)`.

Because `CapturePanelWindow` leaves `isOpaque = true` and `backgroundColor = .windowBackgroundColor`, AppKit paints a solid opaque backing underneath the entire window. Every `.regularMaterial` and `.thinMaterial` card simply composites over that flat gray/white rectangle, contributing zero behind-window see-through.

### 1.3 Why Capture Currently Hides So Much of the Screen

Three geometry facts compound the opaque-slab feel:

1. **Centered prime-viewport footprint:** `CapturePanelLayout.panelInitialContentWidth` is `760 pt` (minimum `620 pt`). `CapturePanelController.placePanelAtEyeLine` horizontally centers the window (`visibleFrame.midX - width / 2`) and anchors its top edge at AppKit's `center()` for the compact panel (`CapturePanelPlacement`), then grows **downward** right through the center of Obsidian or the browser.
2. **Tall idle & preview states:** With Idle Agenda enabled (`decisions:idle-capture-shows-ledger-agenda`), even an empty panel expands to 400–600+ pt tall before the user types a single character.
3. **Narrow drag handle:** `isMovableByWindowBackground` is default `false`, so sliding the panel out of the way requires grabbing the `28 pt` `titlebarDragInset` strip at the top edge.

### 1.4 Hard Invariants We Must Not Break

Any design for `^transparent-capture-panel` must respect five established invariants in `bob-mac-capture` and `bob-cli`:

1. **Performance budgets (`decisions:capture-keystrokes-have-latency-budgets`):** `hotkey-to-panel ≤ 60 ms`, `local picker filter ≤ 16 ms`, `type/name menu keystroke ≤ 50 ms`, measured on Bryan's 8 GB M1 Mac. Nothing added for translucency may add per-keystroke subprocesses or induce resize stutter during rapid `setFrame` updates.
2. **Dense semantic color legibility (`CaptureEditorPalette.swift`, `BlockDiffCard.swift`):** The editor renders 20+ adaptive semantic hues (accent routes, purple sections, indigo block IDs, green schedules, orange priorities, pink session starts, yellow repair warnings, gray drops, tertiary `#` / field keys, secondary tags) *plus* low-alpha washes (`0.16` brown project-note wash, `0.16` teal requirement wash, `0.06` agenda group fills, `0.08–0.12` diff row tints). Background bleed-through must never collapse contrast on these tokens.
3. **Window chrome & titlebar contract (`BobMacCaptureTests.swift:12-29`, `CapturePanelTitleLayoutTests.swift:369-400`):** Hosted tests assert `.titled`, `.fullSizeContentView`, `.resizable`, `.nonactivatingPanel`, and verify that `CapturePanelTitleView` aligns vertically with `panel.standardWindowButton(.closeButton)` (`midY` within `1 pt`), centers horizontally in `panel.contentView`, clears `.zoomButton`, and never moves the eye line.
4. **Dynamic top-anchored height sizing (`CapturePanelController.swift:1110-1117`):** Unlike fixed-size `RefsPanel` (`sizingOptions = []`), Capture sets `hostingView.sizingOptions = [.minSize, .maxSize]` and pins `panel.contentMinSize` / `panel.contentMaxSize` per metrics update so transient overshoot clips at the bottom without losing the editor or footer.
5. **Render fixtures (`RenderFixtureWriter.swift`, commit `e7f6d1a7`):** SwiftUI `.glassEffect()` blanks `ImageRenderer` snapshots. Window-level glass/blur MUST stay in AppKit at the panel shell so CI light/dark render fixtures (`capture-agenda`, `task-completion`, `similar-tasks`, etc.) continue rendering deterministically onto `RenderFixtureWriter`'s opaque base.

---

## 2. Critique of the Plan & The Optical Paradox

### 2.1 Is This a Good Idea?

**Yes — the underlying user problem is completely legitimate.** Quick capture is rarely done in a vacuum; you invoke `⌘\` or `⌃⇧⌘I` *because* something in Obsidian, Chrome, Mail, or a terminal just triggered a thought. Slamming an opaque 760 × 500 pt rectangle onto the exact center of the window you are looking at breaks flow and forces an annoying `Esc → read → ⌘\ → type → Esc → read` dance.

### 2.2 Where the Original Framing Has a Hidden Trap

The task asks for one property (*"slightly transparent"*) to achieve two outcomes (*"see the window behind it — Obsidian or web browser"* AND *"keep the capture panel's contents highly readable"*). In optical and perceptual terms, **those two outcomes pull against each other across a hard physical boundary**:

| Underlying Need | What It Optically Requires | Static Blurred Translucency (`NSVisualEffectView` / `NSGlassEffectView`) | Static Unblurred Semi-Transparency (`alphaValue` or clear tinted fill) |
| --- | --- | --- | --- |
| **Job A: Ambient context & visual lightness** (panel feels airy, unified with Tahoe/Refs, never visually heavy; Capture syntax & cards stay crisp) | Spatial diffusion (blur) so background edges/glyphs do not compete with foreground text, plus vibrant contrast adaptation | **Excels.** High foreground contrast; zero double-exposed text crowding; native macOS polish. | **Poor.** Unblurred text behind unblurred text creates double-exposure crowding; cross-polarity washes out subtle tints. |
| **Job B: Reading occluded content** (reading a URL, task title, date, or sentence directly behind the panel in Obsidian or Chrome) | Preserving high-frequency spatial detail (12–16 pt text strokes) with minimal attenuation | **Fails.** A 20–30 pt blur radius destroys all text legibility; you see colored blobs, never words. | **Fails at high opacity (80–90%); ruins Job A at low opacity (50–65%).** At ~85% opaque, 13 pt Chrome body text behind the panel is still squinting-level faint; at ~60% opaque, Capture's editor and Idle Agenda become painful to read. |

#### The Killer Failure Mode: Cross-Polarity Overlays

Most quick-capture transparency prototypes look deceptively decent in a single controlled screenshot (e.g., Dark Mode panel over a dark terminal or dark Obsidian note) and then **fall apart in real daily browsing**:

- **Dark Mode Capture Panel over a bright white Chrome webpage (`#FFFFFF`):**
  - With `panel.alphaValue = 0.80`: the dark panel (`~#1E1E1E`) composites against `#FFFFFF` to `0.80 × 30 + 0.20 × 255 = #4B4B4B`, while primary white text drops to 80% alpha and `.secondary` / `.tertiary` labels plus `0.16` syntax washes drop below WCAG AA contrast (`< 3:1`). Every black word on the webpage bleeds through as a distracting mid-gray shadow right through your typing line.
- **Light Mode Capture Panel over a dark terminal / IDE / video:**
  - The inverse occurs: dark chunks behind a lightly tinted translucent box turn the light panel muddy gray, muting `tertiaryLabelColor` (`#` markers, record field keys) and `.quinary` `BlockDiffCard` surfaces.

**Bottom line of the critique:**
If you implement `^transparent-capture-panel` *only* as static `alphaValue = 0.85`, it will feel cheap, muddy in cross-polarity browsing, and still won't cleanly let you read dense webpage text behind it. If you implement it *only* as native frosted glass/blur, it will look gorgeous and feel far lighter than today's slab — **but the first time you actually want to read a sentence in Chrome or Obsidian behind the panel, blur won't let you read it!**

---

## 3. Justified Adjustments to the Requirements

To solve the *actual* user goal (hide less of the screen, read what's behind when needed, keep Capture effortlessly readable and beautiful), I recommend four explicit adjustments to the task requirements:

| # | Original Requirement | Recommended Adjustment | Justification |
| --- | --- | --- | --- |
| **1** | One static "slightly transparent" setting | **Two complementary modes:** (a) **Always-on native frosted translucency** at rest, plus (b) **Hold-Option (`⌥`) Peek** that transiently ghosts the panel (`alphaValue = 0.12`) while held | Resolves the optical paradox cleanly: frosted translucency wins Job A (beauty + readability + ambient bearings), while Hold-Option Peek wins Job B (100% crisp reading of Chrome/Obsidian text behind the panel) with zero trade-off between them. |
| **2** | Unspecified configurability | **Restrained 3-preset Backdrop Picker** in Settings (`Frosted` [default], `Lighter`, `Opaque`) + `Hold Option to peek behind panel` toggle (default On) — **no continuous 0–100% opacity slider** | Matches `SettingsView.swift`'s crisp, opinionated design language; lets Bryan tune translucency depth or turn it off live without exposing broken low-opacity contrast regimes. |
| **3** | Transparency only (fixed drag handle) | **Enable `isMovableByWindowBackground = true`** while keeping the fixed eye line on the next show | When you need to read behind the panel *for 30 seconds while typing*, dragging any padding/margin/footer gap aside beats squinting through any transparency — and `CapturePanelPlacement` still preserves muscle memory on the next summon. |
| **4** | Implicit reliability / accessibility | **First-class Accessibility & Fixture Contracts:** live `Reduce Transparency` opaque fallback, `Increase Contrast` border/scrim boost, `Reduce Motion` instant peek, and AppKit-only backdrop (no SwiftUI `.glassEffect`) | Guarantees `RenderFixtureWriter` stays deterministic, macOS accessibility toggles apply live without restart, and 8 GB M1 latency budgets stay green. |

---

## 4. Technical Options Evaluated

Five concrete implementation strategies exist on macOS 26 (Tahoe):

| Approach | How It Works | Foreground Readability | Background Readability (Chrome/Obsidian text) | Beauty / Tahoe Fit | `.titled` + Dynamic `setFrame` Reliability | M1 8 GB Perf Cost | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **1. Static `panel.alphaValue`** (e.g., `0.85–0.90`) | Lower `NSPanel.alphaValue` globally | **Poor–Fair:** fades glyphs, destroys cross-polarity contrast & subtle washes | **Poor:** faint ghosting unless lowered to unreadable `< 0.65` | **Low:** feels washed-out, un-native | Perfect (0 layout changes) | ~0 ms | **Reject as default.** Reuse *only* for transient Hold-Option Peek (`0.12`). |
| **2. Unblurred clear tint** (`isOpaque = false` + `windowBackgroundColor.opacity(0.84)`) | Keep text 100% opaque over flat semi-transparent backing | **Fair:** sharp glyphs, but double-exposed background text crowds editor/agenda | **Poor–Fair:** large layouts recognizable, 13 pt text still noisy | **Low–Med:** looks like CSS `rgba()`, clashes with Tahoe/Refs | Moderate (must manually match Tahoe window corner radius) | ~0 ms | **Reject.** Text-over-text interference fails over Obsidian & browsers. |
| **3. macOS 26 `NSGlassEffectView`** (`.regular` / `.clear`, like `RefsPanel`) | Host `NSHostingView` inside `NSGlassEffectView` on clear `NSPanel` | **Good** (with inner `.regularMaterial` wells); **Poor** on `.clear` over white web pages | **Ambient only** (blur + edge refraction obliterates text behind) | **Very High:** identical Liquid Glass family to Bob Refs & HUDs | **Medium–High Risk:** `.titled` double-shadow/corner risk; real-time lensing during live `setFrame` resizes; inactive-state appearance shifts | **Needs M1 gate:** dynamic lensing during frequent resizes can stutter | **Runner-up / Optional Phase-3 A/B spike** behind `CapturePanelBackdropHost`. |
| **4. `NSVisualEffectView` (`.behindWindow`, `state = .active`)** | Host `NSHostingView` inside `NSVisualEffectView` (`.popover` / `.hudWindow`) + contrast-protected inner wells | **Excellent:** native vibrancy + calm non-refractive frost + crisp `0.5 pt` wells | **Ambient only** (Gaussian blur hides fine text) | **High:** timeless, calm native macOS floating palette; zero refractive distortion around dense syntax | **Excellent:** native `.titled` Tahoe corner clipping, single native shadow, `CapturePanelTitleLayoutTests` intact, `state = .active` prevents focus-loss graying | **Very Low:** mature WindowServer blur; smooth `setFrame` resizes | **Best resting shell** for a dynamically resizing, `.titled`, dense syntax editor. |
| **5. Two-Layer `NSVisualEffectView` + Hold-Option Peek + Background Drag** | Combine Approach 4 (resting) + Approach 1 on demand (`⌥` hold -> `0.12`) + `isMovableByWindowBackground` | **Excellent** (100% calm readability at rest) | **Excellent** (100% sharp unblurred view on `⌥` hold or effortless drag aside) | **Very High:** harmonized `0.5 pt` wells + native frost + crisp micro-interactions | **Excellent** | **Very Low** | **Recommended Solution.** |

### Deep Dive: `NSVisualEffectView` vs. `NSGlassEffectView` for Capture

Because `bob-mac-capture` already uses `NSGlassEffectView` in `RefsPanel.swift` and `GlassPanelHost.swift`, choosing `NSVisualEffectView` over `NSGlassEffectView` for Capture deserves explicit scrutiny:

1. **Fixed-size borderless vs. dynamically resizing titled panel:**
   - `RefsPanel` is **borderless, non-resizable, and fixed-size while open** (`hostingView.sizingOptions = []`, frame computed once in `orderFront()`). `NSGlassEffectView(cornerRadius: 20)` owns the entire silhouette and shadow cleanly.
   - `CapturePanel` is **`.titled`, `.fullSizeContentView`, `.resizable`** (width-draggable by the user, height-resized synchronously via `panel.setFrame(..., animate: false)` on nearly every typing burst, menu open, and preview settle), and **anchors `CapturePanelTitleView` directly to `standardWindowButton(.closeButton)`** (`CapturePanelTitleLayoutTests.swift:369-400`). Dropping `.titled` would break traffic-light layout tests, native edge resize cursors, and window drag chrome; keeping `.titled` with `NSGlassEffectView` risks Tahoe `NSThemeFrame` double shadows or corner-radius mismatch unless verified empirically on macOS 26.
2. **Apple's macOS 26 Tahoe HIG (Navigation Layer vs. Content Layer):**
   - Apple's Liquid Glass guidelines explicitly reserve refractive Liquid Glass for navigation, toolbars, and floating chrome — *never* behind dense text-editing canvases where dynamic lensing and edge refraction fatigue eye tracking. Even `RefsPanelView` had to shield its list and inspector inside a `.regularMaterial` content well (commit `3f66470c`).
   - In Capture, ~85% of the panel area is dense monospaced editing, syntax spans, `BlockDiffCard` diffs, and Idle Agenda rows. `NSVisualEffectView` provides serene, uniform Gaussian frost with zero specular edge-warping around text.
3. **Focus stability while Capture stays floating:**
   - Unlike `RefsPanel` (which hides immediately in `resignKey()`), **Capture intentionally stays visible when you click Obsidian or Chrome** (`CapturePanelController.windowDidResignKey` does not dismiss the panel). `NSVisualEffectView.state = .active` guarantees the backdrop stays visually steady when focus hops between Chrome and Capture, whereas `NSGlassEffectView` can visibly flatten or shift contrast on inactive windows.
4. **Dynamic resize performance on 8 GB M1 (`decisions:capture-keystrokes-have-latency-budgets`):**
   - `NSGlassEffectView` recalculates real-time refraction/lensing meshes across geometry changes (`setFrame`), introducing flicker and GPU frame drops during live resizing unless throttled. Capture's `panel-order ≤ 60 ms` and `local picker filter ≤ 16 ms` budgets favor WindowServer's zero-drama `NSVisualEffectView` compositing.
5. **Reversible abstraction:**
   - By isolating the backdrop behind a single AppKit helper (`CapturePanelBackdropHost`), `CapturePanelView` has zero knowledge of whether the backing view is `NSVisualEffectView` or `NSGlassEffectView`. If Bryan tests the landed `NSVisualEffectView` build on his Mac and wants to compare Tahoe's specular rim, a 15-minute prototype spike can swap in `NSGlassEffectView(style: .regular)` and verify `.titled` chrome, `setFrame` smoothness, and M1 signposts directly.

---

## 5. Recommended Solution: Detailed Design

### 5.1 Pillar 1 — Two-Layer Native Frosted Shell + Contrast-Protected Inner Wells

#### AppKit Layer (`CapturePanelController.swift` + new `CapturePanelBackdropView.swift`)

Configure `CapturePanelWindow` in `CapturePanelController.makePanel()` while preserving every existing `styleMask` flag:

- Keep `styleMask: [.nonactivatingPanel, .titled, .fullSizeContentView, .resizable]`, `titleVisibility = .hidden`, `titlebarAppearsTransparent = true`, `hasShadow = true`.
- Add `panel.isOpaque = false` and `panel.backgroundColor = .clear` (switched back to `isOpaque = true`, `backgroundColor = .windowBackgroundColor` when effective backdrop is `.opaque`).
- Install `CapturePanelBackdropView` (a thin `NSVisualEffectView` subclass or container) as `panel.contentView`, hosting `NSHostingView(rootView: CapturePanelView(...))` pinned edge-to-edge:
  - `blendingMode = .behindWindow`
  - `state = .active`
  - `hostingView.wantsLayer = true` and `hostingView.layer?.backgroundColor = NSColor.clear.cgColor`
  - Preserve `hostingView.sizingOptions = [.minSize, .maxSize]` and ensure `hostingView` tracks the backdrop bounds cleanly via Auto Layout constraints (`top/bottom/leading/trailing` pinned to `backdropView`) so top-anchored clipping behavior during transient overshoot stays identical.
  - Keep `CapturePanelController.updateTitlebarSafeAreaInset()` reading `hostingView.safeAreaInsets.top` (falling back to `panel.contentView?.safeAreaInsets.top`), and `updateTitlebarControlsCenterY()` converting `closeButton` into `hostingView` coordinates so `CapturePanelTitleLayoutTests` remains green to within `< 0.5 pt`.
  - Observe `NSWorkspace.accessibilityDisplayOptionsDidChangeNotification` (plus `appSettings.$panelBackdropStyle`) so toggling macOS **Reduce Transparency** or **Increase Contrast** or changing the Settings picker updates the live panel immediately without restart.

#### Three Curated Backdrop Presets (`CapturePanelBackdropStyle` in `CaptureCore`)

| Preset | Default? | AppKit Shell Configuration | Inner Contrast Floor | Intended Feel |
| --- | --- | --- | --- | --- |
| **`Frosted`** (`.frosted`) | **Yes** | `NSVisualEffectView` (`.popover`, `.behindWindow`, `state = .active`) + subtle shell contrast veil (`windowBackgroundColor` at `0.18` alpha, `0.40` under Increase Contrast) | Editor well: `.regularMaterial` + `textBackgroundColor` (`0.42` normal / `0.70` Increase Contrast) + `0.5 pt` stroke | Balanced, airy Tahoe frost; outer frame and margins clearly reveal ambient window colors/shapes while text stays rock-solid over bright Chrome in Dark Mode. |
| **`Lighter`** (`.lighter`) | No | `NSVisualEffectView` (`.hudWindow` / `.sidebar` — verify lightest crisp pairing on Mac — `.behindWindow`, `state = .active`), `0.0` shell veil | Editor well: `.regularMaterial` + `textBackgroundColor` (`0.22` normal / `0.55` Increase Contrast) + `0.5 pt` stroke | Maximum ambient translucency without losing Gaussian blur separation between background text and foreground glyphs. |
| **`Opaque`** (`.opaque`) | Fallback (also forced under Reduce Transparency) | `panel.isOpaque = true`, `panel.backgroundColor = .windowBackgroundColor`, backdrop effect bypassed | Identical to today's solid rendering (plus subtle `0.5 pt` well polish) | Classic solid Capture Panel; guaranteed parity for Reduce Transparency users. |

> **Why `.popover` / `.hudWindow` rather than hardcoded alpha tints:** Semantic `NSVisualEffectView.Material` constants automatically adapt luminance and vibrancy across Light Mode, Dark Mode, and desktop tinting. Exact material selection between `.popover`, `.hudWindow`, and `.menu` should be visually tuned on Bryan's Mac across all four polarity combinations during visual QA (Section 6).

#### SwiftUI Inner-Surface Audit & Visual Polish (`CapturePanelView.swift` & sibling views)

Switching the outer shell from opaque gray to frosted translucency makes subtle visual flaws visible unless the inner layer stack is tuned together. Every surface below should adopt one shared concentric token (`CaptureSurfaceStyle`, analogous to `RefsVisualTokens`):

1. **Editor well (`AutosizingCaptureEditor`, `CapturePanelView.swift:2375`):**
   - Currently `.background(.regularMaterial)` clipped to `r = 8`, with no border.
   - Upgrade to a contrast-protected well: `.regularMaterial` layered with an adaptive `Color(nsColor: .textBackgroundColor)` floor (0 when `.opaque`, gentle tint when `.frosted` / `.lighter`, raised under `colorSchemeContrast == .increased`), plus a **`0.5 pt` hairline border** (`Color.primary.opacity(contrast == .increased ? 0.25 : 0.10)`, matching `RefsPanelView.swift:101-104`).
   - Result: the typing area reads like crisp frosted vellum resting cleanly inside a more translucent glass frame — preserving every `CaptureEditorPalette` color, `0.16` brown/teal wash, dashed orange underline, and SASE recipe tint even over pure white web pages in Dark Mode.
2. **Primary auxiliary cards (`CaptureAgendaPaneView`, `CapturePreviewPane`, `CaptureCaretGotoCard`):**
   - Currently `.background(.thinMaterial)` with no outer stroke.
   - Add the matching `0.5 pt` hairline border (`Color.primary.opacity(contrast == .increased ? 0.25 : 0.08)`) and, under `.frosted` + Dark Mode or `Increase Contrast`, ensure `.thinMaterial` maintains legible separation for `BlockDiffCard` (`.quinary` fill + `0.08–0.12` diff washes) and `CaptureAgendaView` (`0.06` current-Pomodoro tint, muted Work Log rows).
3. **Modal pickers & choice cards (`CapturePickerView`, `RecordCardView`, `CaptureMoveChoiceView`, `CapturePullInChoiceView`, `CaptureInboxRouteChoiceView`, `CaptureMailCloseCardView`, `CaptureRefParentPickerView`, `CaptureSnippetPickerView`, `CaptureTookCardView`, `GapNoteCardView`):**
   - Already `.background(.regularMaterial)`. Adding the shared `0.5 pt` stroke unifies every surface in the panel into the same visual grammar as Bob Refs.
4. **Full-panel submodes (`GcalNotePickerView`, `GcalNoteEditorView`, `MeetingNotesPanelView`):**
   - Currently apply `.background(.regularMaterial)` edge-to-edge, which works naturally over the translucent shell (giving Event Notes and Meeting Notes a consistent frosted sheet feel while preserving full legibility). Verify titlebar safe-area clearance (`panelTitleOverlay`) looks clean over their translucent top edge.
5. **Bare chrome directly on the frosted shell (`CapturePanelTitleView`, `CapturePanelFooter`, `CaptureOpenHintChip`):**
   - `CapturePanelTitleView` currently renders `CLI` and `APP` labels in `.tertiary` (`CapturePanelTitleView.swift:103`). Directly over a translucent backdrop in cross-polarity mode, `.tertiary` at `9.5 pt` can fade too far; bump those labels to `.secondary` (or `.secondary.opacity(0.85)`) while translucent and verify in light + dark + cross-polarity.
   - `CaptureOpenHintChip` (`CapturePanelView.swift:2256`) and `CaptureKeycap` (`CaptureKeycap.swift:15`) use `.background(.background.opacity(0.6))` + `0.5 pt` stroke — verify keycap pills remain crisp against both bright and dark windows behind the footer.

#### Cross-Polarity & Accessibility Matrix

| Panel Appearance | Window Behind | `Frosted` (Default) Behavior | `Increase Contrast` Behavior | `Reduce Transparency` Behavior |
| --- | --- | --- | --- | --- |
| Dark | Dark (Obsidian dark, terminal) | Deep smoky translucency; subtle ambient glow; effortless contrast | Crisp `0.25` borders; richer well backing | Solid dark `windowBackgroundColor` |
| Dark | Light (White Chrome page) | Shell frosts smoothly without glaring; editor `textBackgroundColor` floor shields all 20+ syntax hues & `0.16` washes | Elevated scrim (`0.40` shell / `0.70` editor) + `0.25` borders | Solid dark `windowBackgroundColor` |
| Light | Light (Obsidian light, docs) | Bright airy frost; `0.5 pt` strokes clearly separate editor & cards from shell | Stronger `0.25` borders; clearer card definition | Solid light `windowBackgroundColor` |
| Light | Dark (Dark IDE, video) | Clean frosted veil prevents gray-muddiness; `.secondary`/`.tertiary` stay legible | Elevated scrim + `0.25` borders | Solid light `windowBackgroundColor` |

---

### 5.2 Pillar 2 — Hold-Option Peek (`⌥` Held Alone)

Static frosted translucency makes the panel beautiful and airy, but **Hold-Option Peek is what actually lets you read a sentence, number, or URL hidden directly behind Capture without closing it.**

#### Interaction Contract

- **Trigger:** While the Capture Panel is visible and key, press and hold **`⌥` (Option) alone** (no `⌘`, `⌃`, or `⇧`, no IME marked text) for **`300 ms`**.
- **Effect:** `panel.alphaValue` smoothly animates from `1.0` to **`0.12`** over **`0.12 s`** ease-out (`0.00 s` instant jump under macOS **Reduce Motion**).
  - Why `0.12` (not `0.00`)? At `0.12`, the underlying Obsidian or Chrome text is effectively **100% legible** while a whisper-faint outline reminds you Capture is still alive, focused, and holding your draft right there — zero "did my panel just crash or close?" moment!
- **Release & Instant Recovery:**
  - Lifting `⌥` restores `panel.alphaValue` to `1.0` over **`0.08 s`** (`0.00 s` under Reduce Motion).
  - Pressing **any key** (`keyDown`) while armed or peeking cancels Peek **synchronously (`0.00 s`)**, restores `alphaValue = 1.0`, marks the Option hold as chord-suppressed until all modifiers release, and passes the key straight through to normal routing — so you never lose a keystroke or type blindly!
  - Clicking inside the panel, losing key focus (`windowDidResignKey`), switching panels (`Ctrl+Tab`), or hiding the panel (`hidePanel`) immediately restores `alphaValue = 1.0`.
- **Pointer pass-through (`ignoresMouseEvents`):** Keep `panel.ignoresMouseEvents = false` while peeking in v1. Setting `ignoresMouseEvents = true` on a modifier hold risks accidental click-throughs into Chrome/Obsidian (e.g., triggering links or moving text cursors) if the user touches the trackpad while holding `⌥`. Because Capture already stays visible on `resignKey`, users who want to scroll or interact with Chrome/Obsidian can click or scroll outside the panel normally, or drag Capture aside via Pillar 3.
- **No permanent footer clutter:** Document Hold-Option Peek in `docs/keyboard.md` and expose its toggle in Settings (`Hold Option to peek behind panel`, default On); do not consume permanent pixels in the Capture footer.

#### Why `⌥` Alone Has Zero Practical Shortcut Conflicts

Audit against every binding in `docs/keyboard.md` and `CaptureKeyCommandRouter.swift`:

- `⌃` alone (`400 ms`): **Already claimed** by `CaptureOpenHintCapsule` (`CapturePanelModel.isControlHeldAlone`, `CapturePanelModel.swift:4655`).
- `⌘` alone: Frequently held momentarily while thinking about `⌘\` / `⌘E` / `⌘M` / `⌘S` / `⌘1..5` / `⌘X` / `⌘Z` / `⌘C` / `⌘V` (and intercepted by third-party shortcut-cheat-sheet apps).
- `⇧` alone: Used constantly during normal typing hesitation.
- **`⌥` alone (`300 ms` + `Chord Suppressed` latch):** Capture binds almost nothing on `⌥` (`⌥↩` newline, native `⌥←`/`⌥→`/`⌥⌫` word edit, macOS dead keys like `⌥e`, `⌥-`). All real Option chords press their second key within ~50–180 ms — well before `300 ms` — and the `Chord Suppressed` state guarantees that holding `⌥` while tapping `←` or `⌫` repeatedly never triggers Peek between key repeats.

#### State Machine (Pure, Unit-Testable in `CaptureCore`)

The state machine below can live as a pure `CapturePeekStateMachine` in `CaptureCore` (mirroring `CaptureTypeAheadHold` and tested on both Linux and macOS CI without timers or live windows).

*Figure 1 — Hold-Option Peek state transitions. Caption: Option must be held alone for 300 ms with no key press before the panel ghosts to 12% opacity; any key press, modifier change, focus loss, or release restores full opacity immediately, and key repeats stay suppressed until all modifiers lift.*

```mermaid
---
title: "How does Hold-Option Peek avoid shortcut collisions?"
accTitle: "Hold-Option Peek state machine"
accDescr: "Shows transitions between Normal, Armed, Peeking, and Chord Suppressed states so Option typing shortcuts never trigger Peek."
config:
  state:
    useMaxWidth: false
---
stateDiagram-v2
  state "Normal (alpha 1.0)" as NORMAL
  state "Armed (300 ms timer)" as ARMED
  state "Peeking (alpha 0.12)" as PEEKING
  state "Chord Suppressed (alpha 1.0)" as SUPPRESSED

  [*] --> NORMAL
  NORMAL --> ARMED : Option held alone
  ARMED --> PEEKING : 300 ms elapsed
  ARMED --> SUPPRESSED : Key down or click
  ARMED --> NORMAL : Option up or another modifier
  PEEKING --> SUPPRESSED : Key down (instant 1.0)
  PEEKING --> NORMAL : Option up, focus lost, or hide
  SUPPRESSED --> NORMAL : All modifiers released
```

*(Verified with Mermaid CLI 12.0.0 under the PDF-mirroring config: `653.6 × 760 px`, fit `99.9%`.)*

Wiring in `CapturePanelController.swift` reuses the existing local event monitor at line 3427 (`.flagsChanged`, `.keyDown`, `.leftMouseDown` / `.rightMouseDown` / `.otherMouseDown`) — adding zero new system monitors or permissions.

---

### 5.3 Pillar 3 — Effortless Repositioning (`isMovableByWindowBackground = true`)

- Set `panel.isMovableByWindowBackground = true` in `CapturePanelController.makePanel()`.
- **Why it pairs with Pillars 1 & 2:** Sometimes you don't want a 2-second peek — you want to read a paragraph in Obsidian or a Chrome tab *while continuously typing* a multi-line capture with bullets and tags. Grabbing any padding, margin, card gutter, or empty footer space to slide the panel 300 px aside solves that workflow immediately without compromising the panel's readability or transparency.
- **Interaction safety:** AppKit initiates background window dragging only when the hit-tested view returns `mouseDownCanMoveWindow == true`. `NSTextView`, `NSTextField`, `NSScrollView` scrollers, and SwiftUI `Button` controls return `false`, so text selection, scrolling, and clicks keep working cleanly. (Verify during Mac QA that `CapturePanelTitleAnchorView` and SwiftUI row tap targets behave as expected.)
- **Eye-line invariant preserved:** `CapturePanelController.replayLatestContentMetricsForPresentation()` keeps `pendingRecenter = true` on `show()`, so the *next* Capture summon still lands at the exact cached eye line (`decisions:idle-capture-shows-ledger-agenda`).

---

### 5.4 Settings & Persistence Design

Add a compact, focused **`Capture Panel`** (or **`Appearance`**) section in `SettingsView.swift` (and corresponding `AppSettings` properties persisted to `UserDefaults`, applied live via Combine sinks in `AppDelegate.swift`):

| Control | Key | Default | Values / Behavior |
| --- | --- | --- | --- |
| **Panel background** (`Picker`) | `capturePanelBackdropStyle` | `Frosted` (`.frosted`) | `Frosted` · `Lighter` · `Opaque`. Applies live while Capture is visible or hidden. |
| *(Conditional caption)* | — | Shown only when macOS Reduce Transparency is active | *"macOS Reduce Transparency is on; the panel stays opaque."* |
| **Hold Option to peek behind panel** (`Toggle`) | `capturePanelOptionPeekEnabled` | On (`true`) | *"Hold Option alone to fade the panel while reading the window behind it."* Applies live. |

- **No `bob-cli` config keys:** Pure presentation preferences live in `bob-mac-capture`'s `UserDefaults` (matching `agendaEnabled`, `similarTasksEnabled`, `typingTipsEnabled`, and `decisions:mac-capture-is-a-thin-client`).
- **No continuous slider:** Avoids broken low-opacity states and keeps testing bounded to 3 curated presets × 2 appearances × 2 contrast modes.

---

## 6. Engineering Risks, Subtle Invariants & Verification Plan

### 6.1 Concrete Code-Level Gotchas to Guard Against

1. **Hosting view sizing & top-anchoring (`CapturePanelController.swift:1110-1117`):**
   - `NSHostingView` must keep `sizingOptions = [.minSize, .maxSize]` inside `CapturePanelBackdropView`, pinned via Auto Layout constraints to all four edges. Verify that oversized Idle Agenda or long preview states still clip at the bottom without ever re-centering or hiding the editor/footer.
2. **`safeAreaInsets.top` & titlebar alignment (`CapturePanelController.swift:1150-1193`, `CapturePanelTitleLayoutTests.swift`):**
   - `updateTitlebarSafeAreaInset()` currently reads `panel?.contentView?.safeAreaInsets.top`. Ensure `CapturePanelBackdropView` forwards safe-area insets to `hostingView` (standard when pinned to all four edges inside a `.fullSizeContentView` window) and read `hostingView.safeAreaInsets.top` explicitly so the eye-line probe and `CapturePanelTitleView` alignment stay within `< 0.5 pt`.
3. **Editor text-configuration walk (`CaptureEditorTextConfiguration.swift`):**
   - `configureEditorTextViews(in: panel.contentView, ...)` recursively walks `subviews`, so nesting `hostingView` inside `CapturePanelBackdropView` works transparently.
4. **Hosted tests that swap `panel.contentView`:**
   - Multiple tests (`CaptureTaskTagHostedTests`, `CaptureRouteScopeExpansionHostedTests`, `CaptureRelationEqualsAliasTests`, `BobMacCaptureTests:3692`, etc.) call `panel.contentView = textView`. Never force-cast `panel.contentView as! CapturePanelBackdropView`; hold a dedicated `private weak var backdropView: CapturePanelBackdropView?` and `private weak var hostingView: NSHostingView<CapturePanelView>?` on `CapturePanelController`.
5. **Live Accessibility updates (`NSWorkspace.accessibilityDisplayOptionsDidChangeNotification`):**
   - Currently `CapturePanelController` does not observe live Reduce Transparency changes. Register an observer on `NSWorkspace.shared.notificationCenter` for `NSWorkspace.accessibilityDisplayOptionsDidChangeNotification` (cleaning it up in `deinit`) to re-apply the effective backdrop style immediately when the user toggles macOS System Settings.
6. **Peek alpha cleanup on hide / resign / dismiss:**
   - Ensure `hidePanel()`, `windowDidResignKey(_:)`, `windowWillClose(_:)`, and `show()` all unconditionally reset `panel.alphaValue = 1.0` and reset `CapturePeekStateMachine` so the panel can *never* reopen stuck at `0.12` opacity!
7. **Render fixtures (`RenderFixtureWriter.swift`):**
   - Because `NSVisualEffectView` lives exclusively in AppKit (`CapturePanelController`), `CapturePanelView` stays free of `.glassEffect()` and renders cleanly onto `RenderFixtureWriter`'s opaque `windowBackgroundColor` base in CI — while new `0.5 pt` well hairlines make the curated `docs/images/capture-agenda*.png` and `task-completion*.png` screenshots even sharper.
8. **Performance guard (`decisions:capture-keystrokes-have-latency-budgets`):**
   - Run `CaptureSignpost` measurements (`panel-order`, `capture-prepare`) on Bryan's 8 GB M1 Mac before and after the change to verify `panel-order ≤ 60 ms` and smooth, flicker-free `setFrame` vertical resizing while typing into Idle Agenda → Live Preview → Completion menus → Pickers.

### 6.2 Recommended Implementation Phases

1. **Phase 1 — AppKit Backdrop Host + Inner Well Polish + Background Drag + Settings**
   - Add `CapturePanelBackdropStyle` (`CaptureCore`) + `AppSettings` persistence + `SettingsView` section.
   - Add `CapturePanelBackdropView` (`NSVisualEffectView`, `.behindWindow`, `state = .active`, Reduce Transparency observer) wired in `CapturePanelController` behind `NSHostingView`; enable `isMovableByWindowBackground = true`.
   - Add shared `CaptureSurfaceStyle` (`0.5 pt` hairline border + subtle editor `textBackgroundColor` floor when translucent, responsive to `colorSchemeContrast` and `accessibilityReduceTransparency`) across editor, agenda, preview, pickers, and titlebar label polish.
   - Unit + hosted tests: `CapturePanelBackdropStyle` defaults/persistence, Reduce Transparency override, `BobMacCaptureTests`, `CapturePanelTitleLayoutTests`, `RenderFixtureWriter` fixtures.
2. **Phase 2 — Hold-Option Peek**
   - Add pure `CapturePeekStateMachine` in `CaptureCore` with exhaustive unit tests (300 ms arm, `⌥←` / `⌥⌫` / `⌥↩` fast chords, repeated-key chord suppression, IME guard, instant keyDown snap-back, focus loss / hide reset, setting disabled).
   - Wire into `CapturePanelController`'s existing `.flagsChanged` / `.keyDown` / mouse monitor + `Reduce Motion` duration switch + `alphaValue` guarantee on `show()` / `hidePanel()`.
3. **Phase 3 — Real-Mac Visual QA, M1 Signpost Check & Docs**
   - Visually inspect on Bryan's M1 Mac in all **4 polarity pairings** (Light/Dark Capture × Light/Dark Chrome & Obsidian) + Reduce Transparency + Increase Contrast + Reduce Motion; tune `.popover` vs. `.hudWindow` and scrim alpha values if needed.
   - *(Optional 15-minute spike)*: Swap `CapturePanelBackdropHost` to `NSGlassEffectView(style: .regular)` on a scratch branch on the Mac to compare Tahoe specular rim vs. `NSVisualEffectView` under live `setFrame` resizes and `.titled` chrome; adopt `NSGlassEffectView` **only** if double-shadow, inactive-window appearance, M1 resize smoothness, and cross-polarity legibility all pass cleanly.
   - Measure `panel-order` signposts on M1 (`≤ 60 ms`), run `Scripts/macos-ci-check`, update `docs/capture-panel.md`, `docs/keyboard.md`, and `docs/settings.md` (`just docs-check`), and watch exact-SHA macOS CI to green.

---

## 7. Summary of Recommendation

Do **not** ship a single raw opacity tweak (`panel.alphaValue = 0.85`). Ship a **two-layer native frosted shell (`NSVisualEffectView`, `.behindWindow`, `state = .active`) with contrast-protected `0.5 pt` inner wells**, paired with **Hold-Option Peek (`⌥` held 300 ms → `alphaValue = 0.12`, instant recovery)** and **drag-anywhere chrome (`isMovableByWindowBackground = true`)**, governed by a crisp 3-preset Settings control (`Frosted` / `Lighter` / `Opaque`) and full macOS Accessibility support.

This delivers all three things Bryan asked for:
- **Intuitive:** Works automatically out of the box, lets you glance cleanly behind the panel with one thumb on `⌥` (zero lost context), or shove the panel aside by grabbing any margin.
- **Reliable:** Preserves `.titled` / `.resizable` chrome, traffic-light alignment, fixed eye line, `RenderFixtureWriter` snapshots, Reduce Transparency / Increase Contrast / Reduce Motion, and M1 latency budgets.
- **Beautiful:** Retires the last opaque gray slab in `bob-mac-capture` and elevates Capture into the same tactile, concentric frosted-well design family as Bob Refs and macOS 26 Tahoe.
