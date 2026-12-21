# Transparent Capture Panel: Frosted by Default, See-Through on Demand

*Researcher `cld` · 2026-12-21 · task `bob.md#^transparent-capture-panel`*

> **Task (verbatim):** "Make the capture panel slightly transparent, so I can see the window
> behind it!" — *"The goal is to make it so the capture panel hides as little of the user's
> screen (they could be browsing Obsidian or their web browser, for example) while keeping the
> capture panel's contents highly readable."*

## TL;DR

- **The goal is right, but the mechanism in the title is wrong.** One uniform "slightly
  transparent" level cannot keep the panel highly readable *and* let you see the window behind
  it. The HCI studies on transparent overlays say the two needs barely overlap. Text over text,
  which is exactly a capture over Obsidian or a web page, is the worst case. At roughly 10%
  transparency the panel's text starts picking up ghost text from behind, while the window
  behind is still barely legible.
- **Recommendation: split the two needs in space and in time.**
  1. **Space, always on:** give the capture panel the same **Liquid Glass shell** the Ref Panel
     already ships (`NSGlassEffectView`). Keep every line of text on the frosted material
     *wells* it already uses (editor, agenda, completion, preview). The window behind shows
     through the chrome, margins, and gaps as color and shape; text never sits on raw
     backdrop. The panel stops reading as a gray slab and starts reading as a pane of glass
     over your work.
  2. **Time, on demand:** add **Peek**. Hold **⌥ Option** by itself and after about 300 ms
     the whole panel fades to a faint ghost (alpha ≈ 0.12), so you can actually *read* the
     page behind. Release Option, or just start typing, and it snaps back. A quasimode like
     this can't get stuck: every exit path returns to the readable state, and every show
     starts there.
- **Accessibility is honored by construction:** Reduce Transparency gives an opaque panel
  through the app's existing `GlassPanelHost` fallback pattern; the system's Liquid Glass
  *Clear/Tinted* setting and Increase Contrast carry through automatically. A Settings kill
  switch, **Translucent background**, gives Bryan a per-app escape hatch.
- **Cost and risk:** this is a Mac-only presentation change. bob-cli, the JSON contract, and
  every keystroke lane are untouched. The main technical risk is the panel's content-sized
  window contract: install the glass *behind* the SwiftUI root, never by re-parenting
  `contentView`. Spend half a day on a spike on the real 13-inch Mac before landing.

---

## 1. What exists today (verified in code)

| Fact | Evidence |
| --- | --- |
| The capture panel is a **titled, non-activating `NSPanel`** with a transparent titlebar and full-size content. It is **opaque**: no `isOpaque`/`backgroundColor` override, so it paints `windowBackgroundColor`. | `bob-mac-capture` `Sources/BobMacCapture/CapturePanelController.swift` `makePanel()` (~L1209) |
| Its content **already sits on material wells**: the editor on `.regularMaterial` (r = 8), the idle agenda pane on `.thinMaterial` (r = 8), and the completion list on `.regularMaterial` with a 12 pt shadow. Footer, title, and section gaps sit directly on the window background. | `CapturePanelView.swift` ~L2375, ~L4348; `CaptureAgendaView.swift` ~L91 |
| **The Ref Panel already is Liquid Glass:** borderless clear panel → `NSGlassEffectView` (r = 20) → content well on `.regularMaterial` (r = 12) with a 0.5 pt `.primary.opacity(0.08)` stroke, 8 pt outer padding. Its spec says: "Glass on every row would hurt legibility." | `Refs/RefsPanel.swift` ~L400; `Refs/RefsPanelView.swift` ~L44–105; `research:202610/highlights_quick_open_refs_panel/highlights_quick_open_refs_panel__final.md` §7.6 |
| HUDs (snooze wake, Refs copy toast) use a shared **`GlassPanelHost`** with an explicit **Reduce Transparency → opaque `windowBackgroundColor`** fallback. | `GlassPanelHost.swift` `install(…reduceTransparency:)` |
| Glass can't be snapshot-tested: "`.glassEffect` blanks `ImageRenderer` snapshots", so render fixtures paint an opaque base. | `RefsPanelView.swift` body comment |
| An existing **modifier-hold quasimode**: holding Control alone for 400 ms reveals the Open chip's destination capsule. Modifier changes already reach the model via a local `.flagsChanged` monitor. | `CapturePanelModel.noteModifierFlagsChanged` (~L4660); `CapturePanelController.installKeyMonitorIfNeeded` (~L3422); `docs/capture-panel.md` "Open chip" |
| The panel **does not hide when it loses key**: `hidesOnDeactivate = false`, and `windowDidResignKey` only flushes state. | `CapturePanelController.swift` ~L760, ~L1231 |
| Bryan's Mac: **macOS 26.5**, M1 / 8 GB, 13-inch Retina at **1440 × 900 pt**, light mode, Reduce Transparency off. | `ssh mac sw_vers` and `system_profiler` (2026-12-21) |
| Panel width starts at **760 pt** (minimum 620) — **53% of that screen's width**. Height follows content up to the visible frame minus 24 pt, and the idle agenda shows exactly when the draft is empty, the moment you summon the panel over something you're reading. | `CapturePanelView.swift` `CapturePanelLayout` L17–18, L140; `docs/capture-panel.md` "Panel" |

**Takeaway:** the occlusion problem is real on this screen. The app also already has the
design language for the fix. The capture panel is the last big Bob surface still painted as an
opaque slab, and Ctrl+Tab flips between it and the glass Ref Panel, so today the two siblings
look like they come from different apps.

## 2. Critique: is this a good idea?

### 2.1 The goal: yes

Capture is an interruption tool. You summon it *over* the thing you're thinking about, and the
less of that thing it erases, the cheaper the interruption. On a 1440-pt-wide screen, a 760-pt
opaque panel with an idle agenda erases the middle of whatever page you were reading. Reducing
that cost is worth doing.

### 2.2 The literal mechanism ("slightly transparent"): no

The obvious implementation is `panel.alphaValue = 0.9`, or a 90%-alpha background. That gives
the worst of both worlds:

- **Uniform alpha mixes high-frequency detail from both layers.** Glyph edges from the page
  behind print straight into the panel's own text, and colored capture spans (blue routes, teal
  diamonds, pink Pomodoro fills) shift hue depending on what's underneath.
- **The research is blunt about text over text.** Harrison & Kurtenbach (UIST '95) ran a tool
  palette at 0/50/75/90% transparency over text, wireframe, and solid-image backgrounds.
  *"Text backgrounds showed significant differences for all transparent levels"*: every
  transparent level they tried was measurably slower than opaque. Solid images tolerated up to
  75%, and 90% was unusable everywhere. Bryan's backdrops (Obsidian, a browser) are the text
  case.
- **The readable bands barely overlap.** In Harrison, Ishii, Vicente & Buxton (CHI '95, levels
  0/5/10/20/50/100%), interference with the foreground task appeared *above 10%* and peaked at
  50%. Reading the *background* needed about 10–20% before it leveled off, and that was with
  big single Stroop words, not 13-pt prose. "Levels of 5% or less do not seem usable." So
  "slightly transparent" sits right at ~10%, where the panel is already a bit worse to read
  and the page behind is still barely readable.
- **The same authors' recommendation is dynamic transparency.** They suggest making it
  user-adjustable and task-dependent (focused vs. divided attention), and changing it on
  demand, for example when the cursor moves. Later work goes further. *Multiblending*
  (Baudisch & Gutwin, CHI '04) replaces the single alpha with per-feature blending, for example
  blurring the background's text edges. *Free-space transparency* (Ishak & Feiner, UIST '04)
  makes only a window's empty regions see-through. Both are formal versions of the "frosted
  chrome, opaque text wells" idea below.
- **Apple's guidance says the same.** The HIG's regular Liquid Glass "blurs and adjusts the
  luminosity of background content to maintain legibility". Use it for components with
  significant text. The *clear* variant needs a dimming layer (~35% dark over bright content)
  to stay legible.

### 2.3 What I'd do instead

Treat the two halves of the goal as two different moments:

| Moment | What you need | Mechanism |
| --- | --- | --- |
| **Writing** (95% of the time) | Panel text maximally readable; a sense of *where you are* (which app, what's roughly behind) | **Frosted glass shell + material wells**: free-space transparency. The backdrop shows as color and shape, blurred so no letters show through. |
| **Glancing** (copying a title, checking a date, re-reading a sentence) | The window behind *readable* | **Peek quasimode**: the whole panel briefly becomes a ghost. |

This keeps both promises: the panel is always highly readable when you look at it, and the
window behind is readable when you ask for it.

## 3. Options considered

Scores are 1–5, higher is better. "See behind" means *reading* the window behind, not just
sensing it.

| # | Option | Panel readability | See behind | Beautiful | Reliable | Cost | Verdict |
| - | --- | :-: | :-: | :-: | :-: | :-: | --- |
| A | Uniform `alphaValue` 0.85–0.9 | 2 | 2 | 2 | 5 | 5 | **Reject.** Text over text interferes at every level; it looks cheap, and the shadow fades too. |
| B | Clear window + 85% solid tint (no blur) | 3 | 2 | 2 | 4 | 4 | **Reject.** Unblurred glyphs still bleed through; same evidence as A. |
| C | `NSVisualEffectView` behind-window material (`.popover`/`.hudWindow`), `state = .active` | 5 | 1 | 4 | 5 | 3 | **Fallback.** The mature pre-Tahoe frosted look; honors Reduce Transparency itself. Use it if glass misbehaves (§6). |
| D | **Liquid Glass shell (`NSGlassEffectView`, regular) + existing material wells** | 5 | 1 | 5 | 4 | 3 | **Recommend (look).** Matches the Ref Panel and macOS 26; HIG-sanctioned for text-heavy surfaces. |
| E | Clear glass + ~35% dimming scrim | 3 | 2 | 4 | 3 | 3 | **Reject.** HIG reserves clear glass for media-rich backdrops; the scrim just re-creates B. |
| F | **Peek quasimode** (hold ⌥ → ghost) | 5 (when not peeking) | 5 | 4 | 5 | 3 | **Recommend (function).** The only option that makes the window behind truly readable without costing readability. |
| G | Reduce footprint (remember a dragged position, collapse the agenda, narrower default) | 5 | 3 | 3 | 3 | 2–4 | **Defer.** Conflicts with the fixed eye-line contract and the idle-agenda decisions; revisit only if D + F fall short. |
| H | User opacity slider | 2–5 | 2–4 | 2 | 4 | 4 | **Reject.** It invites the A/B failure mode, and the system already owns the dial (Clear/Tinted, Reduce Transparency). |

## 4. Adjusted requirements (called out)

These change or add to the task as written. Each is deliberate.

- **R1 — Reframed (changed).** Not "slightly transparent" but **"frosted by default,
  see-through on demand"**. The literal uniform translucency (options A/B) is explicitly out.
- **R2 — Readability floor (added).** No text in the capture panel ever sits on raw or lightly
  blurred backdrop. Every text-bearing region sits on a material well at least as opaque as
  today's `.regularMaterial`. Text contrast must not drop below today's opaque panel in any
  backdrop, light or dark.
- **R3 — "See behind" is a gesture (added).** Reading the window behind is served by Peek, a
  self-reverting quasimode. There is no latched "transparent mode" that could be left on by
  accident.
- **R4 — The system owns the dial (added).** Reduce Transparency → opaque panel. Liquid Glass
  Clear/Tinted and Increase Contrast apply through the system. There is no custom opacity
  slider; there is one per-app kill switch.
- **R5 — Family resemblance (added).** The capture panel's chrome matches the Ref Panel's glass
  shell + material well language, so Ctrl+Tab between them feels like one object changing
  content.
- **R6 — Zero lane cost (added, from `decisions:capture-keystrokes-have-latency-budgets`).** No
  keystroke lane changes. The hotkey-to-panel p95 (≤ 60 ms) is benched before and after, and
  the result is stated.
- **R7 — Scope (narrowed).** This covers the capture panel and every mode hosted inside it (Go
  To, event notes, meeting notes). Peek for the Ref Panel is a follow-up. Footprint changes
  (option G) are out.

## 5. Recommended design

### 5.1 The look: a glass shell with frosted wells

**Structure** (outside → in):

1. **Window:** keep today's titled, non-activating, resizable panel, but set
   `isOpaque = false` and `backgroundColor = .clear` while translucency is on.
2. **Shell:** a regular-style `NSGlassEffectView` *behind* the SwiftUI root. It fills the whole
   content rect including the titlebar band (`.ignoresSafeArea()`), so the traffic lights and
   the `CLI … APP …` title float on glass.
3. **Wells:** keep the existing wells, adjusted to the Ref Panel's tokens:
   - Editor stays `.regularMaterial`, r = 8.
   - **Idle agenda pane: `.thinMaterial` → `.regularMaterial`.** Thin material over glass over
     a busy page is the one place R2 could fail. Keep thin only if it passes acceptance (§5.6).
   - Completion, picker, and preview cards keep `.regularMaterial` and their shadow.
   - Add the Ref Panel's 0.5 pt hairline (`.primary.opacity(0.08)`, stronger under Increase
     Contrast) to wells that sit directly on glass, so structure survives on bright backdrops.
4. **Directly on glass:** only the title, the footer buttons (already system-styled, which on
   macOS 26 means glass-native), and spacing. Audit low-opacity fills drawn straight onto the
   shell, such as `.secondary.opacity(0.1)` capsules, and move them into a well or raise their
   opacity.

**What it feels like:** in light mode over a white article, the panel reads as a bright, airy
sheet, and the article's layout (headline band, images, sidebar color) shows softly through the
18-pt margins, the 12-pt section gaps, and the title band. Over a dark Obsidian theme, the same
regions take on a smoky tint. In both cases the editor and agenda text sit on a stable frosted
surface. Every show keeps the fixed eye line, so muscle memory is unchanged.

**System settings carry through:**

- **Reduce Transparency** paints opaque `windowBackgroundColor`, the same fallback as
  `GlassPanelHost` and the Ref Panel. Read it from SwiftUI's
  `@Environment(\.accessibilityReduceTransparency)` so it switches live, without a relaunch.
- **Liquid Glass Tinted** (System Settings › Appearance, macOS 26.1+) "increases opacity and
  adds more contrast" for Liquid Glass in apps. The panel gets it for free.
- **Increase Contrast** strengthens the well hairlines (the existing
  `colorSchemeContrast == .increased` pattern).

### 5.2 The function: Peek

| Aspect | Spec |
| --- | --- |
| Trigger | **Hold ⌥ Option alone**: no other modifier, no key. The same "held alone" shape as the Open chip's Control hold, on a different modifier. |
| Arm delay | **≈ 300 ms**, tuned on device. That is long enough that quick ⌥ chords (⌥-Return newline, ⌥-typed characters) never flicker the panel, and shorter than the Control hold's 400 ms because Peek is a glance. |
| Effect | `panel.animator().alphaValue` → **≈ 0.12** over **~140 ms ease-out**. The whole window fades uniformly: shell, wells, text, shadow. At 0.12 the panel is a ghost that marks where it is while the page behind reads cleanly. Harrison's 90%-transparency data says the foreground becomes illegible there, which is what we want during a glance. |
| Exit | **Option released** → alpha 1 over **~90 ms** (returning should feel snappier than leaving). **Any keyDown** → restore instantly *and deliver the key normally*: never swallow it, so you can release and keep typing in one motion. Adding another modifier, a click, **resign key**, **hide**, **Ctrl+Tab**, or **submit** → restore instantly. |
| Invariants | **Every show starts at alpha 1.** Peek state is never persisted. Restoring is idempotent and also runs in `windowDidResignKey` and the hide/show paths, because the local event monitor stops seeing modifier changes once the panel isn't key. |
| Reduce Motion | Same fades. A fade isn't motion, so this follows the Ref Panel's "everything into cross-fades" rule. |
| Reduce Transparency | Peek stays available. It's user-initiated, momentary, and the opposite of ambient translucency. |
| Accessibility | Purely visual. VoiceOver focus and announcements are unchanged. |
| Discoverability | `docs/keyboard.md` and `docs/capture-panel.md`. No permanent footer hint: the footer is already full. The existing Typing Tips are contextual shift-sigil lessons, so they're the wrong vehicle; Bryan is the author and primary user, so the docs are enough. |
| Lane cost | None. `alphaValue` is a WindowServer compositing property, and no subprocess or model analysis is triggered. |

```mermaid
---
title: "How does Peek always return to a readable panel?"
accTitle: "Proposed Peek quasimode for the capture panel"
accDescr: "Holding Option alone arms Peek; after about 300 ms the panel fades to a ghost. Releasing Option, pressing any key, losing key focus, or hiding returns it to the readable glass panel. Every show starts readable."
config:
  state:
    useMaxWidth: false
---
stateDiagram-v2
  direction TB
  state "Readable glass panel<br/>alpha 1, text on frosted wells" as READABLE
  state "Armed<br/>Option held alone, timer running" as ARMED
  state "Peeking<br/>panel fades to a ghost, alpha about 0.12" as PEEKING
  [*] --> READABLE: every show starts here
  READABLE --> ARMED: Option pressed with no other key
  ARMED --> PEEKING: about 300 ms pass
  ARMED --> READABLE: Option up, any key, or click
  PEEKING --> READABLE: Option up or any key
  PEEKING --> READABLE: panel loses key, hides, or Ctrl+Tab
```

*Figure — Proposed Peek quasimode. Every path out of Armed or Peeking lands on the readable
panel, and every show starts there, so transparency cannot get stuck on. (Rendered with
mermaid-cli 12.0.0: 786 × 800 px, 83% PDF fit.)*

**Why a hold, not a toggle:** a quasimode (Raskin's term) keeps the mode alive only while your
finger is down, so you never wonder "why is my panel see-through?" A toggle needs a visible
mode indicator, persistence rules, and recovery paths. Peek needs none of that. Option is also
the Mac's "alternate view" modifier: it reveals alternate menu items and alternate actions. "⌥
shows what's behind" fits that meaning.

**Optional, phase 3 — scroll-through:** while peeking, set `ignoresMouseEvents = true` so a
two-finger scroll reaches the page under the pointer ("hold ⌥, scroll the article, release, keep
typing"). The catch: clicks pass through too. A click activates the other app, the panel loses
key, Peek restores, and the panel ends up floating non-key over that app. That is today's
behavior for any outside click, but it is still a surprise. Ship it only if a week of using
plain Peek shows you keep wanting to scroll.

### 5.3 Settings

Add a small **Appearance** section to Settings (and `docs/settings.md`):

| Control | Default | Notes |
| --- | --- | --- |
| Translucent background | On | Off restores today's opaque panel. Shows "Off while Reduce Transparency is on" when the system setting wins. |
| Hold Option to peek | On | Off ignores Option holds. |

There's deliberately no opacity slider (R4, option H).

### 5.4 Implementation notes (where it can go wrong)

1. **Don't re-parent `contentView`.** The Ref Panel and HUDs put the hosting view *inside* an
   `NSGlassEffectView` that becomes `panel.contentView`. **Don't copy that here.** The capture
   panel depends on `panel.contentView` *being* the `NSHostingView`:
   - `hostingView.sizingOptions = [.minSize, .maxSize]` drives its content-owned height.
   - `contentView.safeAreaInsets` feeds the eye-line math (`updateTitlebarSafeAreaInset`).
   - 30+ `panel.contentView` lookups in the controller (for example `findDraftEditor(in:)`) find the editor.

   Wrapping would silently break any of those. Install the glass as a **SwiftUI background
   representable** at the root of `CapturePanelView` instead:
   `.background { CapturePanelBackdrop().ignoresSafeArea() }`. The app already does exactly
   this for the Highlights link-hint capsule (`HighlightsLinkHintsGlassCapsuleBackground`).
   The backdrop view picks one of: glass, opaque `windowBackgroundColor` (Reduce Transparency,
   or the setting is off), or an opaque fixture base (`previewMode`, because `ImageRenderer`
   can't draw glass).
2. **Corners.** A titled window clips content to its own rounded frame. Start with glass
   `cornerRadius = 0` and let the frame clip it. If the glass rim looks cut at the corners,
   match the window's corner radius instead. Decide on device.
3. **Shadow.** A non-opaque window's shadow follows its content alpha. Call `invalidateShadow()`
   once per *applied* content-height change; the controller already funnels these through one
   place.
4. **Window activeness.** On macOS 26, non-key glass panels render the foggy "inactive" style
   (Apple Developer Forums thread 818901). The capture panel is key whenever you type, so this
   only shows after an outside click. That's acceptable, and arguably correct.
5. **macOS 26.2 glass-cache report.** One developer reports `NSGlassEffectView` in a
   borderless floating window "stays cached" and doesn't refresh when windows move beneath it
   (thread 810314, no resolution posted). The Ref Panel already ships this view on 26.5, but
   **verify it in the spike** with a playing video and an auto-updating page under the panel.
   If it reproduces, switch the backdrop representable to option C (`NSVisualEffectView`,
   `.behindWindow`, `state = .active`). Only that one view changes.
6. **Peek wiring.** Model the arm/peek/restore logic as a **pure policy in `CaptureCore`**
   (inputs: flags, keyDown, key/resign/hide/show events, clock; outputs: target alpha). That
   makes it testable under `just portable-check` on Linux. The controller only applies the
   output: alpha, and later `ignoresMouseEvents`. Extend the existing `.flagsChanged` branch;
   the Control-alone and Option-alone checks are mutually exclusive by construction.
7. **Option holds elsewhere.** If Bryan's Hammerspoon or Karabiner config uses a bare Option
   hold, Peek would also fire. That's an open question (§8).

### 5.5 What doesn't change

- No bob-cli change, no JSON or protocol change, no release-train interaction. This is pure
  presentation, which `decisions:mac-capture-is-a-thin-client` assigns to the app.
- The fixed eye line, content-owned height, idle agenda, and Ctrl+Tab exclusivity with the Ref
  Panel all stay.
- Render fixtures stay deterministic (opaque base), as with the Ref Panel today.

### 5.6 Verification

- **Unit (Linux + CI):** the Peek policy truth table: arm, cancel on key, cancel on second
  modifier, restore on resign/hide/show, idempotent restore, show-starts-opaque. Panel
  configuration tests assert `isOpaque`/`backgroundColor` for translucent on, translucent off,
  and Reduce Transparency.
- **Design fixtures (CI):** re-render the existing capture fixtures, light, dark, and
  increased-contrast, to catch well and hairline changes on the opaque base.
- **Bench:** `Scripts/capture-perf-report` hotkey-to-panel p95 before and after; it must stay
  ≤ 60 ms (R6).
- **Manual acceptance on the Mac** (the beauty call can't be made in CI because glass doesn't
  render in snapshots):

  | Backdrop | Light | Dark | Tinted | Reduce Transparency | Increase Contrast |
  | --- | :-: | :-: | :-: | :-: | :-: |
  | White web article (Safari/Chrome) | ✓ | ✓ | ✓ | ✓ | ✓ |
  | Obsidian (Bryan's theme), dense note | ✓ | ✓ | ✓ | ✓ | ✓ |
  | Colorful page / photo / playing video | ✓ | ✓ | — | — | — |
  | Desktop wallpaper only | ✓ | ✓ | — | — | — |

  For each cell, check: the editor's colored spans are as legible as today, the agenda (day
  ribbon, Pomodoro cards) is legible, there is no ghost text in wells, and Peek makes 13-pt
  body text behind the panel readable.
- **Gates:** `Scripts/macos-ci-check` before landing, then watch the exact-SHA macOS run to
  green, per the repo's `AGENTS.md`.

## 6. Phasing

| Phase | Scope | Size | Exit |
| --- | --- | --- | --- |
| **0 — Spike (not landed)** | On the Mac, a scratch build with a temporary backdrop switch: opaque (today), C (`NSVisualEffectView` `.popover`), D (glass regular), and E (glass clear + scrim) for comparison. Check the 26.2 cache report and corner clipping. | ½ day | Bryan picks C or D by eye; the cache bug is confirmed or ruled out. |
| **1 — Glass shell** | §5.1, the backdrop representable, Reduce Transparency fallback, the Settings toggle, well token alignment, docs (`capture-panel.md`, `settings.md`). | S–M | Acceptance matrix passes; bench unchanged. |
| **2 — Peek** | §5.2 policy + wiring, Settings toggle, `keyboard.md`, tests. | S–M | Policy tests green; one week of daily use. |
| **3 — Optional** | Scroll-through while peeking; Peek parity in the Ref Panel. | S | Only if phase 2 usage asks for it. |

Phases 1 and 2 are independent and could ship in either order. If the real itch is "I need to
read the page behind," ship Peek first: it delivers that outcome alone, even on an opaque panel.

When phase 1 lands, record a decision (via `/sase_memory_write`): **"The capture panel is
frosted; see-through is a quasimode."** Applies to Bob Mac Capture panel chrome. It should
cover the claim (R1–R4), why (§2 evidence), what it costs (no opacity slider, glass can't be
snapshot-tested), and what would reopen it (Apple deprecating the glass API, or Peek going
unused while Bryan still asks for ambient see-through).

## 7. Things I would *not* do

- **Uniform alpha, at any level.** See §2.2. It's the trap the task title points at.
- **An opacity slider.** It moves the A/B failure into a preference, and the system already
  provides Clear/Tinted and Reduce Transparency.
- **Clear glass for the whole panel.** Apple reserves it for media backdrops; for a text-heavy
  panel it needs a scrim that undoes the point.
- **Glass on every row or card.** The Ref Panel spec already rejected it: "Glass on every row
  would hurt legibility."
- **Auto-fade on idle or pointer-out.** That's tempting (Harrison suggests cursor-driven
  transparency), but the capture panel is keyboard-first. An automatic fade would trigger while
  you're thinking mid-draft, and then the readability promise would depend on where the mouse
  happens to rest.
- **Moving the panel or remembering positions.** The fixed eye line is a deliberate,
  test-backed contract. Revisit only with a separate decision.

## 8. Open questions for Bryan

1. **What does "see the window behind it" mean most often:** *reading* it (copying a title,
   checking a date) or just *sensing* it (keeping your place)? Reading → ship Peek first;
   sensing → glass first.
2. **Is a bare ⌥ hold free** in your Hammerspoon/Karabiner setup? If not, the fallback is a
   bare ⌘ hold. That's riskier, because ⌘ is the "I'm about to type a chord" key.
3. **Should Peek also come to the Ref Panel** right away, for symmetry, or wait?

## 9. Recommended solution

Build **"frosted by default, see-through on demand"**:

1. **Give the capture panel the Ref Panel's Liquid Glass shell.** Use a regular-style
   `NSGlassEffectView` installed as a SwiftUI background behind the root (never by re-parenting
   `contentView`). Keep all text on the existing frosted wells, with the agenda moved to
   `.regularMaterial` and Ref Panel hairlines. Fall back to opaque under Reduce Transparency
   and the new **Translucent background** toggle. This makes the panel lighter, more beautiful,
   and one family with the Ref Panel, without giving up any readability.
2. **Add Peek.** Hold ⌥ alone ~300 ms → the panel fades to a ~12% ghost so the window behind is
   fully readable. Release or type → instantly back. It's built as a pure, unit-tested policy
   whose every exit path, and every show, returns to the readable state.
3. **Prove it on the real Mac.** A half-day spike picks glass vs. `NSVisualEffectView` and rules
   the 26.2 glass-cache report in or out. An acceptance matrix covers light/dark, Tinted,
   Reduce Transparency, and Increase Contrast over real Obsidian and browser backdrops. The
   hotkey-to-panel bench is stated before and after.

This meets the task's *goal* ("hide as little of the user's screen while keeping contents
highly readable") better than its *title*: you get a lighter panel all the time, and a fully
readable window behind it whenever you ask, without trading one for the other.

## Sources

**Code and project evidence** (bob-mac-capture at `a4b7b2e0`):

- `Sources/BobMacCapture/CapturePanelController.swift` — `makePanel()`, key monitor,
  `windowDidResignKey`.
- `Sources/BobMacCapture/CapturePanelView.swift` — `CapturePanelLayout`, editor and completion
  wells.
- `Sources/BobMacCapture/CaptureAgendaView.swift` — the agenda pane material.
- `Sources/BobMacCapture/GlassPanelHost.swift`, `Refs/RefsPanel.swift`,
  `Refs/RefsPanelView.swift`, `Refs/RefsVisualTokens.swift`,
  `Refs/HighlightsLinkHintsPanel.swift`.
- `Sources/BobMacCapture/CapturePanelModel.swift` — `noteModifierFlagsChanged`, the Open-hint
  hold.
- `docs/capture-panel.md`, `docs/settings.md`, `docs/keyboard.md`.
- `research:202610/highlights_quick_open_refs_panel/highlights_quick_open_refs_panel__final.md`
  §7.6.
- Decisions: `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets`, `decisions:idle-capture-shows-day-ribbon`.

**HCI research:**

- Harrison, Ishii, Vicente & Buxton, "Transparent Layered User Interfaces: An Evaluation of a
  Display Design Space to Enhance Focused and Divided Attention," CHI '95 —
  <https://www.billbuxton.com/transparency.html>
- Harrison & Kurtenbach, "An Experimental Evaluation of Transparent User Interface Tools and
  Information Content," UIST '95 —
  <https://research.autodesk.com/app/uploads/2023/03/an-experimental-evaluation-of.pdf_recnlGNHgFB63p2GI.pdf>
- Baudisch & Gutwin, "Multiblending: Displaying Overlapping Windows Simultaneously without the
  Drawbacks of Alpha Blending," CHI '04 —
  <https://hci.rwth-aachen.de/materials/conferences/CHI2004/1p367.pdf>
- Ishak & Feiner, "Interacting with Hidden Content Using Content-Aware Free-Space
  Transparency," UIST '04 — <https://www.sciweavers.org/node/129807>

**Apple platform:**

- HIG, Materials (Liquid Glass regular vs. clear, dimming layer) —
  <https://developer.apple.com/design/human-interface-guidelines/materials>
- SwiftUI `Glass.clear` (dimming-layer guidance) —
  <https://developer.apple.com/documentation/swiftui/glass/clear>
- WWDC25 session 219 (Liquid Glass) — <https://developer.apple.com/videos/play/wwdc2025/219/>
- `NSVisualEffectView` (blending mode, state) —
  <https://developer.apple.com/documentation/appkit/nsvisualeffectview>
- SwiftUI materials don't blend behind the window on macOS —
  <https://developer.apple.com/forums/thread/806416>
- NSGlassEffectView cache report on 26.2 — <https://developer.apple.com/forums/thread/810314>
- Non-key NSPanel glass renders inactive on macOS 26 —
  <https://developer.apple.com/forums/thread/818901>
- macOS 26.1 Liquid Glass Clear/Tinted:
  - <https://www.macrumors.com/2025/11/03/apple-releases-macos-tahoe-26-1/>
  - <https://eclecticlight.co/2025/11/05/appearance-revisited-get-tahoe-26-1-looking-in-better-shape/>
  - <https://sixcolors.com/?p=37413>

**Comparable apps:**

- Alfred themes (background opacity + blur) — <https://www.alfredapp.com/help/appearance>
- Warp (opacity, blur) — <https://docs.warp.dev/appearance/size-opacity-blurring>
- Raycast's Tahoe redesign — <https://raycast.com/blog/the-new-raycast>
