# Capture Panel See-Through: Frost Always, Peek On Demand

> **Research query:** What is the best way to implement the `^transparent-capture-panel` task in `~/bob/bob.md` so the feature is intuitive, reliable, and beautiful? Critique the plan in general: is it a good idea, or would a different approach be better? Clearly call out any justified adjustments to the requirements, and end with a recommended solution.

![Infographic: Frost for writing, Peek for reading. On the left, a frosted capture panel keeps the draft "Book the ferry" sharp while color shows through its edges; on the right, holding Option alone for about 300 ms fades the panel to a ghost so "Last ferry at 6 pm" on the page behind is readable. Reduce Transparency keeps the resting panel opaque while Peek still works, and contrast, live scrolling, and typing speed are checked on a Mac before shipping.](capture_panel_see_through_infographic.png)

## Bottom line

**Verdict: build — but build the goal, not the title.** The occlusion pain is real: on the Mac's 1440 × 900 pt display, the capture panel
is a centered, opaque, 760 pt-wide slab (53% of screen width) that grows to 400–600+ pt tall
with the idle agenda, parked over exactly the thing that triggered the thought. It is also the
last opaque floating surface in the app — Refs, the snooze HUD, the copy toast, and the
link-hint chips are already Liquid Glass, and Ctrl+Tab flips between the opaque capture slab
and the glass Ref Panel as if they came from different apps.

**Do not build the literal title.** All four researchers independently converged on [the same
critique](#why-slightly-transparent-fails-on-its-own-terms): one static "slightly transparent" surface cannot deliver both halves of the [goal
sentence](#task-and-inputs). The consolidated recommendation splits the two needs:

1. **Frost, always on (phase 1).** A native behind-window [frosted backdrop](#shell-primitive) replaces the opaque
   window background. The page behind shows through as color, shape, and motion; every line of
   capture text stays on the material wells it already sits on. This is what makes the panel
   *feel* like it hides less and look beautiful.
2. **Peek, on demand (phase 2).** [Hold ⌥ Option alone](#peek-on-demand) ~300 ms and the whole panel fades to a
   ~12% ghost so the page behind is *actually readable*; release, or type, and it snaps back.
   A self-reverting quasimode — it cannot be left on.
3. **Prove it on the Mac first (phase 0).** A [half-day spike](#recommended-phasing) picks the backdrop primitive by
   eye and rules platform regressions in or out. CI cannot see behind a window; the beauty
   call is made on real hardware.

Everything lands in bob-mac-capture only. No bob-cli change, no JSON contract change, no
release-train interaction (`decisions:mac-capture-is-a-thin-client`: transparency is pixels,
and pixels belong to the app).

## Task and inputs

Lead-researcher consolidation · 2026-12-21 · task `bob.md#^transparent-capture-panel`

> **Task (verbatim):** "Make the capture panel slightly transparent, so I can see the window
> behind it!" — child bullet: *"The goal is to make it so the capture panel hides as little of
> the user's screen (they could be browsing Obsidian or their web browser, for example) while
> keeping the capture panel's contents highly readable."*

Inputs: four independent reports (`__cdx`, `__cld`, `__grk`, `__gem` in this directory) plus my
own verification pass over bob-mac-capture at `a830ce43`, the decisions web, Bryan's dotfiles,
and the Apple developer forums. Code references below are to bob-mac-capture
`Sources/BobMacCapture/` unless stated otherwise.

## Why slightly transparent fails on its own terms

The evidence from all four reports, mutually corroborating:

- **Uniform window alpha attenuates everything.** `panel.alphaValue = 0.9` dims glyphs, the
  caret, the 20+ semantic syntax hues, the 16% washes, and the already-dimmed hold states
  (agenda holds at 0.35, preview at 0.55 — `Sources/CaptureCore/Capture{Agenda,Preview}Hold.swift`,
  verified) right along with the chrome. cdx's sRGB compositing model on the checked-in
  fixtures shows the agenda's unresolved-link blue falling from 4.70∶1 toward the 4.5∶1 WCAG
  floor at 96% window opacity and through it (4.01∶1) at 90%.
- **The readable bands barely overlap.** Harrison, Ishii, Vicente & Buxton (CHI '95) found
  foreground interference beginning above ~10% transparency while reading the *background*
  needed ~10–20% — and that was with large single words, not 13 pt prose. Harrison &
  Kurtenbach (UIST '95) found **every** transparency level they tested (50/75/90%) measurably
  worse than opaque over text backgrounds. A capture draft over Obsidian or a browser is
  precisely the text-over-text worst case, and the cross-polarity case (dark panel over a
  white page, or the reverse) collapses first.
- **The literature's own answer is the one we're proposing.** Ishak & Feiner's free-space
  transparency (UIST '04) — make the empty regions see-through, keep content solid — is the
  frosted-shell-plus-wells design. Harrison's recommendation of *dynamic, on-demand*
  transparency is Peek.
- **Apple's materials guidance says the same.** Regular Liquid Glass "blurs and adjusts the
  luminosity of background content to maintain legibility"; clear glass is reserved for
  media-rich backdrops and needs a dimming scrim that would undo the point.

One honest limitation, stated so nobody oversells the frost: **blur destroys sentence-level
detail by design.** The frosted panel tells you where you are (which app, what color, what
layout, whether video is playing); it will never let you read the paragraph under the editor.
That job belongs to [Peek](#peek-on-demand).

## Requirement adjustments

Called out, per the task's request:

1. **Reframed:** "slightly transparent" means *frosted by default, see-through on demand* —
   a behind-window frost at full window alpha, plus a momentary ⌥-hold ghost. Static uniform
   translucency is explicitly rejected on [HCI and contrast evidence](#why-slightly-transparent-fails-on-its-own-terms).
2. **Readability floor (added):** no capture text ever sits on raw backdrop; composited text
   must not read worse than today's opaque panel in any polarity pairing. Under Reduce
   Transparency the panel is exactly as opaque as today.
3. **"See behind" is a gesture (added):** reading the page is [Peek's job](#peek-on-demand); it is self-reverting
   and never persisted.
4. **The system owns the ambient dial (added):** no opacity slider, ever. [Two app toggles](#settings) only.
5. **Interaction otherwise identical (kept, per cdx):** same geometry, eye line, hotkeys,
   focus behavior, footer; no show fade; no click-through; no [drag-anywhere](#drag-anywhere).
6. **Scope (narrowed):** capture panel and the modes hosted inside it. Refs, HUDs, bob-cli
   untouched. Smaller-footprint ideas (compact idle, moved eye line) are a different task that
   would fight `decisions:idle-capture-shows-ledger-agenda` — the agenda is tall because it is
   useful; frost makes that height polite.

## What the panel is today

Verified at `a830ce43`:

- `CapturePanelController.makePanel()` builds a pre-warmed, non-activating, floating
  `NSPanel` — `.nonactivatingPanel`, `.titled`, `.fullSizeContentView`, `.resizable`,
  transparent titlebar, `hidesOnDeactivate = false` — and never touches `isOpaque` or
  `backgroundColor`, so AppKit paints an opaque `windowBackgroundColor` slab.
- The SwiftUI content already sits on materials that would frost beautifully if the window let
  anything through: the editor well is `.regularMaterial` (r = 8), the idle agenda pane and
  live preview are `.thinMaterial`, and pickers/cards/choice views use `.regularMaterial`
  (18+ sites, verified by grep). Today they blur only the opaque window background.
- `hostingView.sizingOptions = [.minSize, .maxSize]` with `created.contentView = hostingView`
  is **load-bearing**: the in-code comment records that `[]` centers oversized content and
  loses the editor and footer. The controller reads `contentView.safeAreaInsets` for the
  eye-line and title math and holds **33** `panel.contentView` references (verified count);
  several hosted tests swap `panel.contentView` directly.
- A modifier-hold quasimode already exists: Control held alone for 400 ms reveals the Open
  chip's destination (`CapturePanelModel.isControlHeldAlone`, `noteModifierFlagsChanged`), fed
  by the existing local event monitor
  (`installKeyMonitorIfNeeded`, `.keyDown`/`.flagsChanged`/mouse-down, controller ~3428).
- The Refs panel, both HUDs, and the Highlights link-hint chips are already glass with an
  opaque `windowBackgroundColor` fallback under Reduce Transparency. Two install patterns
  exist: `GlassPanelHost`/`RefsPanel` wrap the hosting view inside an `NSGlassEffectView`
  content view, and `HighlightsLinkHintsGlassCapsuleBackground` hosts a live
  `NSGlassEffectView` through an `NSViewRepresentable` inside the SwiftUI tree of a clear,
  non-opaque window (`HighlightsLinkHintsPanel.swift:433`, window set `isOpaque = false`,
  `backgroundColor = .clear`).
- Render fixtures are deterministic on purpose: SwiftUI `.glassEffect` blanks `ImageRenderer`
  snapshots (`RefsPanelView.swift` comment), so `RenderFixtureWriter` composites everything on
  an opaque base.
- Bryan's Mac (cld, via `ssh mac`): macOS 26.5, M1, 8 GB, 13-inch Retina at 1440 × 900 pt,
  light mode, Reduce Transparency off.

## Where the four reports agree

Treat as settled:

1. Reject uniform window `alphaValue` as the resting state, and reject an opacity slider.
2. Adopt a native behind-window frosted backdrop as the resting look; keep every line of text
   on material wells, never on raw backdrop.
3. Keep the titled, resizable window, the traffic-light/title alignment, the fixed eye line,
   and the content-owned height contract exactly as they are. No show fade — the panel appears
   at once, within the 60 ms hotkey-to-panel budget.
4. Reduce Transparency restores an opaque `windowBackgroundColor` panel, observed live
   (`NSWorkspace.accessibilityDisplayOptionsDidChangeNotification` plus a prewarm-time read).
   Increase Contrast strengthens separation rather than opening a second opacity scale.
5. Render fixtures stay on the opaque base; the behind-window effect lives in AppKit views,
   never SwiftUI `.glassEffect`, and gets a `previewMode`/test override like Refs.
6. Mac-only presentation change; plan cites `decisions:mac-capture-is-a-thin-client`,
   `decisions:capture-keystrokes-have-latency-budgets` (state the lane cost; bench
   hotkey-to-panel before/after), `decisions:idle-capture-shows-ledger-agenda`,
   `decisions:idle-capture-shows-day-ribbon`, `decisions:idle-capture-mirrors-walk-attention`.
7. Final visual acceptance happens on the real Mac; CI cannot render behind-window sampling.

## Where the reports disagree and the resolutions

### Shell primitive

`NSGlassEffectView` (cld, grk) vs `NSVisualEffectView` (cdx, gem).

**Resolution: make it a one-view swap and decide on-device; default to `NSVisualEffectView`
(`.behindWindow`, `state = .active`, start `.popover`) if the spike is ambiguous.**

The glass camp's argument is family resemblance: Refs and the HUDs are `NSGlassEffectView`,
and capture should feel like the same product. The frost camp's arguments are specific to
*this* window, and I verified their factual premises:

- Capture is titled and resizable and re-frames on nearly every typing burst; Refs is
  borderless and fixed-size while open (`RefsPanel` computes its frame once,
  `sizingOptions = []`). Tahoe glass does dynamic refraction work under live `setFrame`; the
  8 GB M1 and the keystroke budgets leave no appetite for compositor surprises.
- Capture deliberately stays visible when it is not key (`hidesOnDeactivate = false`, resign
  only flushes state); Refs hides on resign. Apple forums report non-key panels render the
  foggy "inactive" glass style on macOS 26
  ([thread 818901](https://developer.apple.com/forums/thread/818901)) — a state Refs never
  shows and capture would show constantly. `NSVisualEffectView` can pin `state = .active`.
- A real, unresolved regression report: on macOS 26.2 an `NSGlassEffectView` in a borderless
  floating window keeps a **cached** backdrop that does not refresh when windows move beneath
  it ([thread 810314](https://developer.apple.com/forums/thread/810314), confirmed live this
  week, no posted fix). Bryan is on 26.5; the [spike](#recommended-phasing) must check this with a playing video and a
  scrolling page under the panel. A frosted panel showing a *stale* copy of the page behind it
  would be worse than the opaque slab.
- Apple's HIG keeps refractive glass for chrome and controls, not behind dense text editing;
  ~85% of the capture panel's area is monospaced editing, agenda rows, and diff cards. Even
  `RefsPanelView` shields its content in a `.regularMaterial` well ("glass on every row would
  hurt legibility").

Family resemblance survives either way — both primitives read as "translucent Bob panel," and
the cards keep the shared material/hairline language. Build the backdrop behind a ~30-line
`CapturePanelBackdropView` abstraction so swapping primitives after the spike (or after a
macOS regression) touches one file.

### Install site

Wrap `panel.contentView` (grk) vs SwiftUI background representable (cdx, cld, gem).

**Resolution: never re-parent. Keep `panel.contentView == NSHostingView` and install the
backdrop as a SwiftUI background representable at the root of `CapturePanelView`:**
`.background { CapturePanelBackdrop().ignoresSafeArea() }`, attached to the outer content so
event-note and meeting-note modes inherit it.
[The backdrop-placement diagram](#figure-backdrop-placement) sets the proposed layers against today's:
the backdrop goes behind the text wells while `NSHostingView` remains the content view that sizes
the panel.

<div id="figure-backdrop-placement">

```mermaid
---
title: "Where does Frost fit in the capture panel?"
accTitle: "Current and proposed capture panel layers"
accDescr: "Both windows use NSHostingView directly as their content view. The proposed clear window adds a SwiftUI background at the root behind the same text wells."
config:
  layout: dagre
  flowchart:
    rankSpacing: 32
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TB
  subgraph NEXT["Proposed Frost"]
    direction TB
    W2["`**NSPanel**<br/>Clear background`"]
    H2["`**NSHostingView**<br/>Sizes to content`"]
    V2["`**CapturePanelView**<br/>SwiftUI root`"]
    C2["`**Material wells**<br/>Hold the text`"]
    B["`**Backdrop**<br/>Blurs the page`"]
    W2 -.->|contentView| H2
    H2 -.->|hosts| V2
    V2 -.->|content| C2
    V2 -.->|background| B
  end
  subgraph NOW["Today"]
    direction TB
    W["`**NSPanel**<br/>Opaque background`"]
    H["`**NSHostingView**<br/>Sizes to content`"]
    V["`**CapturePanelView**<br/>SwiftUI root`"]
    C["`**Material wells**<br/>Hold the text`"]
    W -->|contentView| H
    H -->|hosts| V
    V -->|content| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class W,V,V2,C,C2 muted
  class H,H2 focus
  class W2,B outcome
  class W2,H2,V2,C2,B proposed
  style NOW fill:none,stroke:#6B7280
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Adding Frost behind the SwiftUI content keeps the hosting view in charge of sizing and preserves the editor’s position._

</div>

This is settled by code, not taste: the sizing contract (`[.minSize, .maxSize]`) carries a
warning comment about exactly the failure wrapping invites; the eye-line and title math read
the content view's safe areas; the controller holds 33 `panel.contentView` references; hosted
tests assign `panel.contentView` directly. And the representable pattern is already proven in
this app in a clear window — the Highlights link-hint capsules
(`HighlightsLinkHintsGlassCapsuleBackground`). The window itself flips `isOpaque = false`,
`backgroundColor = .clear` while translucency is effective; clear the hosting view's own layer
background so AppKit does not paint an opaque fill behind SwiftUI (silent no-op risk cld
flagged). Call `invalidateShadow()` on applied content-height changes — capture resizes on
almost every preview settle, so the shadow must follow `applyContentMetrics`, not only
order-front.

Non-opaque windows also lose subpixel text antialiasing; the editor already draws on material
wells, so the spike should simply confirm text renders as crisply as Refs' content well does.

### Peek on demand

Ship it (cld, gem) vs keep interaction identical (cdx, grk).

**Resolution: ship Peek, as its own phase after the frost lands.** This is the one genuine
judgment call, so the dissent deserves a fair statement: cdx would keep the interaction
identical (no new gesture, no pointer pass-through, no fades) and reroute "read the covered
sentence" to the existing Escape-hide-then-reopen flow; grk's design simply omits any
see-through gesture. Points for that position: smaller surface, nothing new to learn, no new
failure modes.

I side with cld and gem because the task's own first sentence — "so I can see the window
behind it" — is a *reading* wish as much as an awareness wish, and frost alone structurally
cannot deliver reading (see [the HCI evidence](#why-slightly-transparent-fails-on-its-own-terms); cdx's own report concedes transparency is the
wrong tool for reading and recommends hide-and-resume instead). Escape-hide works but is
strictly worse: it loses visual continuity, requires a re-summon, and Escape is overloaded —
in nested prompts it backs out of pickers first (and `q`/`Ctrl+[` mirror it,
`decisions:q-and-ctrl-bracket-mirror-esc`). Peek is a glance, not a round trip.

The risk profile is small and the repo has precedent:

- Same shape as the existing Control-alone 400 ms Open-chip reveal; wiring extends the
  existing local monitor's `.flagsChanged` branch. Control-alone and Option-alone predicates
  are mutually exclusive by construction.
- **Bare ⌥ is free on Bryan's machines** — my check of the chezmoi dotfiles (Hammerspoon
  configs; no Karabiner) found Option bound only inside chords (⌘⌥⌃V, ⌃⌥⇧S) or read within
  already-active modal overlays. This answers cld's open question: no conflict, no fallback
  modifier needed. ⌥ is also the Mac's "alternate view" modifier — the right semantics.
- All real Option chords (⌥↩ newline, ⌥-arrow word motion, ⌥⌫, dead keys) press their second
  key well before 300 ms; a chord-suppressed state keeps key-repeat sequences from flickering
  the panel between repeats.
- Zero lane cost: `alphaValue` is WindowServer compositing; no subprocess, no model
  publication, no per-keystroke work.
- Reliability is provable: model the policy as a pure state machine in `CaptureCore`
  (testable under `just portable-check` on Linux, like `CaptureTypeAheadHold`); the controller
  only applies the output alpha.

Interaction contract (consolidated from cld and gem):

| Aspect | Spec |
| --- | --- |
| Trigger | ⌥ held **alone** (no other modifier, no IME marked text), panel visible and key |
| Arm delay | ~300 ms (tuned on device; shorter than the Control hold because Peek is a glance) |
| Effect | `panel.animator().alphaValue` → ~0.12 over ~140 ms ease-out; whole window fades uniformly |
| Why 0.12, not 0 | The ghost still marks where the panel is and that the draft is alive; the page behind reads cleanly |
| Exit | ⌥ up → alpha 1 over ~90 ms (return feels snappier). Any keyDown → restore instantly **and deliver the key**. Second modifier, click, resign key, hide, Ctrl+Tab, submit → restore instantly |
| Invariants | Every show starts at alpha 1; restore is idempotent and also runs in resign/hide paths (the local monitor goes blind when the panel is not key); state is never persisted |
| Reduce Motion | Durations drop to 0 (instant switch) |
| Reduce Transparency | Peek stays available — it is user-initiated and momentary, the opposite of ambient translucency |
| Pointer | `ignoresMouseEvents` stays false in v1 (no scroll-through; accidental click-through into the page is the failure mode) |
| Discoverability | `docs/keyboard.md` + `docs/capture-panel.md`; no footer pixels |

```mermaid
---
title: "How does Peek always return to a readable panel?"
accTitle: "Hold-Option Peek state machine"
accDescr: "Holding Option alone for about 300 ms fades the capture panel to a faint ghost. Any key press, another modifier, a click, losing key focus, or hiding restores full opacity; key chords suppress re-arming until all modifiers lift. Every show starts readable."
config:
  state:
    useMaxWidth: false
---
stateDiagram-v2
  direction TB
  state "Readable — alpha 1.0<br/>text on frosted wells" as READABLE
  state "Armed — Option held alone<br/>300 ms timer running" as ARMED
  state "Peeking — alpha 0.12<br/>page behind is readable" as PEEKING
  state "Chord suppressed — alpha 1.0<br/>until all modifiers lift" as SUPPRESSED
  [*] --> READABLE: every show starts here
  READABLE --> ARMED: Option pressed alone
  ARMED --> PEEKING: 300 ms elapse
  ARMED --> READABLE: Option up or another modifier
  ARMED --> SUPPRESSED: key down or click
  PEEKING --> SUPPRESSED: key down restores instantly, key is delivered
  PEEKING --> READABLE: Option up, resign key, hide, or Ctrl+Tab
  SUPPRESSED --> READABLE: all modifiers released
```

*Figure — Hold-Option Peek state machine. Every path out of Armed or Peeking lands back on the
readable panel (directly, or through chord suppression once all modifiers lift), and every
show starts readable, so transparency can never get stuck on. (Rendered with mermaid-cli
12.0.0 under the PDF config: 666.5 × 1088 px, fit 82.1%.)*

### Settings

None (cdx, grk) vs toggle(s) (cld) vs 3-preset picker (gem).

**Resolution: two Toggles, no picker, no slider.** Add a small Appearance group to Settings:
**Translucent background** (default on; caption notes when macOS Reduce Transparency wins) and
**Hold Option to peek** (default on). `SettingsView.swift` is already a page of opinionated
Toggles and Pickers, so two more match house style; both persist in the app's `UserDefaults`
(no bob-cli config keys). Reject gem's Frosted/Lighter/Opaque picker: "Lighter" triples the
acceptance matrix for a stop nobody asked for, and the system already owns the ambient dial
(Reduce Transparency, Tahoe's Clear/Tinted appearance). The translucency toggle is the cheap
insurance cdx's no-settings stance lacks — if a backdrop case ever fails in daily use, Bryan
flips a switch instead of waiting for a revert.
[The Frost-and-Peek controls diagram](#figure-peek-without-frost) traces how either resting
background allows the Option gesture when Peek is enabled, with Reduce Motion determining whether
the change is instant.

<div id="figure-peek-without-frost">

```mermaid
---
title: "Does the proposed Peek gesture require Frost?"
accTitle: "Proposed independent controls for Frost and Peek"
accDescr: "Disabling translucency or enabling Reduce Transparency gives an opaque panel. Either background supports Hold Option to peek. Reduce Motion removes the fade."
config:
  layout: dagre
  flowchart:
    rankSpacing: 42
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  T{{"`**Translucent background enabled?**`"}}
  RT{{"`**Reduce Transparency on?**`"}}
  O["`**Opaque**<br/>Solid background`"]
  F["`**Frost**<br/>Blurred page`"]
  P{{"`**Peek enabled?**`"}}
  D["`**Peek off**<br/>Panel stays readable`"]
  RM{{"`**Reduce Motion on?**`"}}
  I["`**Peek**<br/>Instant switch`"]
  A["`**Peek**<br/>Short fade`"]
  T -.->|No| O
  T -.->|Yes| RT
  RT -.->|Yes| O
  RT -.->|No| F
  O -.->|Option held alone| P
  F -.->|Option held alone| P
  P -.->|No| D
  P -.->|Yes| RM
  RM -.->|Yes| I
  RM -.->|No| A
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class T,RT,P,RM decision
  class I,A outcome
  class O,F,D muted
  class T,RT,P,RM,F,I,A,O,D proposed
```

_Reduce Transparency keeps the resting panel opaque, while Reduce Motion makes an enabled Peek gesture switch instantly._

</div>

### Card materials

Step thin→regular (cld, grk) vs keep + hairlines (gem) vs keep and watch (cdx).

**Resolution: decide on-device with a pre-agreed ladder, and adopt the hairlines.** On the
opaque window today, `.thinMaterial` is a frost; on a see-through window it becomes a HUD with
the day ribbon and preview text sitting in it — that is cld/grk's legitimate worry, but
whether it actually fails depends on the shell primitive and cannot be judged from Linux. The
ladder, agreed in advance so the Mac pass changes one variable at a time: (1) keep today's
materials; (2) if agenda/preview text competes with the backdrop, step both panes
`.thinMaterial` → `.regularMaterial` together (they are a documented pair in
`docs/idle-agenda.md`); (3) if the editor looks milky over two blurs, step it
`.regularMaterial` → `.thickMaterial`. Stop there — a custom opacity veil is the next design,
not a drive-by constant. Independently, add the Refs-family 0.5 pt hairline
(`.primary.opacity(0.08)`, ~0.25 under Increase Contrast) to wells that sit directly on the
backdrop; it is cheap, survives bright pages, and unifies the two panels' visual grammar. Keep
the existing hold-dim cues (0.35 agenda / 0.55 preview) untouched — a global fade would
compound them, which is one more reason the resting state never touches window alpha.

### Drag-anywhere

`isMovableByWindowBackground = true` — gem only.

**Resolution: drop it from this task.** Both `RefsPanel` and `GlassPanelHost` explicitly set
it false; no other report wants it; it changes click semantics across the whole panel for a
need Peek already serves, and the titlebar drag strip exists. File it as a possible follow-up
if a week of Peek still leaves a "read while continuously typing" itch — gem's own framing.
The same goes for gem's phase-3 scroll-through peek and cld's Ref-Panel Peek parity: real-use
follow-ups, not v1 scope.

## Recommended phasing

| Phase | Scope | Exit |
| --- | --- | --- |
| **0 — Spike (½ day, on the Mac, not landed)** | Scratch toggle cycling: opaque (control) / `NSVisualEffectView .popover` / `NSVisualEffectView .hudWindow` / `NSGlassEffectView .regular`. Over dense light/dark Obsidian, a white article, a saturated page, playing video. Check: the 26.x stale-backdrop report (810314) with windows moving beneath; non-key appearance after clicking the page (818901); corner clipping of the titled frame (start backdrop radius 0, match the window corner only if fringes appear); text crispness; live-resize smoothness while typing into agenda→preview→picker. | Bryan picks the shell primitive and materials-ladder step by eye; platform regressions ruled in/out. |
| **1 — Frost** | `isOpaque = false` / `backgroundColor = .clear` behind a settings-and-accessibility gate; `CapturePanelBackdropView` representable at the SwiftUI root (`.ignoresSafeArea()`), non-interactive, accessibility-hidden; live Reduce Transparency observer + prewarm-time read; hairlines; `invalidateShadow()` on applied height changes; **Translucent background** toggle; docs (`capture-panel.md`, `idle-agenda.md` if materials step, `settings.md`); tests below; bench. | Acceptance matrix passes on the Mac; hotkey-to-panel p95 ≤ 60 ms stated before/after; fixtures unchanged except intended hairlines. |
| **2 — Peek** | Pure `CapturePeekStateMachine` in `CaptureCore` (arm/cancel/suppress/restore truth table, Linux-testable); controller wiring on the existing monitor; Reduce Motion durations; **Hold Option to peek** toggle; `keyboard.md`. | Policy tests green; a week of daily use. |
| **3 — Only on demonstrated need** | Scroll-through while peeking; Ref-Panel Peek parity; drag-anywhere. | Not scheduled. |

Phases 1 and 2 are independent; if the dominant itch turns out to be *reading*, Peek even
works on today's opaque panel. Ship frost first anyway — it is the half that changes how the
panel feels every single time it opens.

### Tests

Consolidated: hosted window-config assertions (non-opaque + clear + backdrop
installed when translucent; opaque `windowBackgroundColor` when Reduce Transparency or the
toggle says so; `alphaValue == 1`; `ignoresMouseEvents == false`); grk's reliability gate — a
metrics test that the backdrop changes neither `titlebarSafeAreaInset` nor the eye-line top
for a fixed compact height (a backdrop that insets the host silently moves the caret); keep
`CapturePanelTitleLayoutTests`, `CapturePanelEyeLineTests`, agenda-layout and publish suites
green; Peek truth-table unit tests; fixtures stay on the opaque base with a note in the panel
doc explaining *why* (so nobody "fixes" them by photographing a blank blur).

### Acceptance on the Mac

Light and dark, each over: white article, dark page, Obsidian in
the opposite theme, saturated image, playing video. Check: editor syntax spans and washes as legible
as today; agenda title, day ribbon, walk marks, de-emphasized rows legible; no ghost text in
any well; typed preview grows with eye line fixed and shadow tracking; width resize keeps the
title line; event-note and meeting-note modes get one glance each; Reduce Transparency and
Increase Contrast toggled live while visible; full-screen app behind; hotkey show feels
immediate; Peek makes 13 pt body text behind the panel readable and every exit restores. Add
cdx's two sharpest probes: the left/right colored-block discrimination test (if you cannot
tell which side of the page a wide colored block is on through the frost, the effect is
decorative and should not ship) and a no-new-wrong-selection typing pass over dense backdrops.
[The Frost release-checks diagram](#figure-frost-release-checks) shows that Frost can stay within
both performance limits and still fail Mac acceptance, through a lost colored block or new
selection errors.

<div id="figure-frost-release-checks">

```mermaid
---
title: "Which failures could block the proposed Frost design?"
accTitle: "Four independent reasons to withhold Frost"
accDescr: "The Mac acceptance tests must preserve color location and selection accuracy. Opening the panel must also meet the 60 millisecond budget at the 95th percentile, and benchmark regression must stay at or below 20 percent."
config:
  flowchart:
    rankSpacing: 42
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  B["`**Colored block**<br/>Behind Frost`"]
  S["`**Typing**<br/>Dense pages`"]
  T["`**Hotkey to panel**<br/>95th percentile`"]
  R["`**Benchmark**<br/>Before and after`"]
  V["`**Mac acceptance**<br/>Failed visual or typing test`"]
  P["`**Performance**<br/>Exceeded a limit`"]
  H["`**Do not ship Frost**<br/>One failed check is enough`"]
  B -.->|"Cannot tell<br/>left from right"| V
  S -.->|"New selection<br/>errors"| V
  T -.->|"Over 60 ms"| P
  R -.->|"Regression<br/>over 20%"| P
  V -.-> H
  P -.-> H
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class B,S,T,R focus
  class V,P,H risk
  class B,S,T,R,V,P,H proposed
```

_A lost color cue, new selection errors, slow opening, or a benchmark regression over 20% would each block Frost._

</div>

### Landing gates

From the repo `AGENTS.md`: never land uncompiled Swift — scratch-typecheck on the Mac (or
state it was offline); `Scripts/macos-ci-check` before landing; watch the exact-SHA macOS run
to green after pushing; `just docs-check` for the docs tree; `Scripts/capture-perf-report`
bench stated before/after per `decisions:capture-keystrokes-have-latency-budgets` (a budget
miss or >20% bench regression blocks landing).

### Decision record

**Afterwards, record the decision** (via `/sase_memory_write`): *the capture panel is frosted;
see-through is a quasimode* — claim (frost + Peek + no slider + accessibility fallbacks), why
([the HCI and contrast evidence](#why-slightly-transparent-fails-on-its-own-terms) above), costs (glass cannot be snapshot-tested; no ambient
read-through), reopens-when (Apple deprecates/fixes the relevant APIs, or Peek goes unused
while Bryan still asks for ambient see-through). No existing decision records panel opacity;
this fills that gap rather than editing anything in place.

## Open questions with recommended defaults

| # | Question | Recommended default |
| --- | --- | --- |
| 1 | Shell primitive | Spike decides; if ambiguous **or** the stale-backdrop report reproduces on 26.5, `NSVisualEffectView` (`.behindWindow`, `state = .active`) |
| 2 | `NSVisualEffectView` material | Start `.popover`; tune on device (`.hudWindow` is the darker fallback, poor fit for a light-mode editor) |
| 3 | Agenda/preview material step | Keep `.thinMaterial` unless the Mac pass fails it; then both panes → `.regularMaterial`; editor → `.thickMaterial` only if still milky |
| 4 | Ship Peek? | Yes, as phase 2 (cdx/grk dissent noted; the toggle makes it reversible) |
| 5 | Peek modifier and delay | ⌥ alone, 300 ms (bare ⌥ verified free in Hammerspoon; no Karabiner present) |
| 6 | Peek alpha and durations | 0.12; ~140 ms out, ~90 ms back; 0 under Reduce Motion |
| 7 | Scroll-through while peeking | No in v1 (click-through risk); revisit on demonstrated need |
| 8 | `isMovableByWindowBackground` | No; follow-up task only if Peek leaves a typing-while-reading itch |
| 9 | Settings surface | Two Toggles (Translucent background, Hold Option to peek), both default on; no picker, no slider |
| 10 | Backdrop corner radius | 0 and let the titled frame clip; match the window corner only if clear fringes appear (do not copy Refs' 20 — that is a borderless panel's silhouette) |
| 11 | Peek on the Ref Panel | Defer |
| 12 | New decision record | Yes, after phase 1 lands, worded as above |

## Sources

**Swarm reports:** `capture_panel_see_through__{cdx,cld,grk,gem}.md` (this directory).

**Code (verified this pass, bob-mac-capture `a830ce43`):**
`CapturePanelController.swift` (`makePanel` ~1209, `makePanelIfNeeded` ~1083–1130 with the
sizing-contract comment, 33 `panel.contentView` refs, local monitor ~3428),
`CapturePanelModel.swift` (`isControlHeldAlone` ~4655), `CapturePanelView.swift` /
`CaptureAgendaView.swift` (material sites), `Refs/RefsPanel.swift` (`sizingOptions = []`,
`isMovableByWindowBackground = false`), `GlassPanelHost.swift`,
`Refs/HighlightsLinkHintsPanel.swift` (clear window + glass representable, ~200–240, ~433),
`Sources/CaptureCore/Capture{Agenda,Preview}Hold.swift` (0.35/0.55), `SettingsView.swift`,
`Tests/BobMacCaptureTests/RenderFixtureWriter.swift`, repo `AGENTS.md`.

**Dotfiles (verified this pass):** chezmoi `home/dot_hammerspoon/*.lua` — no bare-Option
binding; no Karabiner config.

**Decisions:** `decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets` (budget table + blocking rule),
`decisions:idle-capture-shows-ledger-agenda`, `decisions:idle-capture-shows-day-ribbon`,
`decisions:idle-capture-mirrors-walk-attention`, `decisions:q-and-ctrl-bracket-mirror-esc`.

**HCI:** Harrison, Ishii, Vicente & Buxton, CHI '95 (<https://www.billbuxton.com/transparency.html>);
Harrison & Kurtenbach, UIST '95
(<https://research.autodesk.com/app/uploads/2023/03/an-experimental-evaluation-of.pdf_recnlGNHgFB63p2GI.pdf>);
Baudisch & Gutwin, Multiblending, CHI '04; Ishak & Feiner, free-space transparency, UIST '04.

**Apple:** HIG Materials (Liquid Glass regular vs clear); `NSVisualEffectView`
blending/state/material docs; `NSGlassEffectView` (macOS 26); WWDC25 219 / WWDC24 10148;
forum threads [810314](https://developer.apple.com/forums/thread/810314) (stale glass backdrop
on 26.2, unresolved) and [818901](https://developer.apple.com/forums/thread/818901) (non-key
glass renders inactive), both re-verified 2026-12-21.

**Mac environment:** macOS 26.5, M1, 8 GB, 1440 × 900 pt (cld, via `ssh mac sw_vers` /
`system_profiler`, 2026-12-21).
