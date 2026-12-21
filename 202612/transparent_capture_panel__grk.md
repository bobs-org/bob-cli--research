# Transparent capture panel

**Recommendation.** Make the capture panel a regular Liquid Glass slab, the same family the Refs panel already uses, and leave the window fully opaque to the compositor (`alphaValue` stays 1). Clear the window background, host the existing SwiftUI tree in one `NSGlassEffectView` with style `.regular`, and step the agenda and live-preview cards from `.thinMaterial` up to `.regularMaterial` so grammar, washes, and the day ribbon stay readable once the desktop shows through. Reduce Transparency puts the current opaque window background back. There is no opacity slider, no click-through, no fade-in, and no change to bob-cli or to the eye line.

That is the reading of `^transparent-capture-panel` that is intuitive (same panel, same place, same controls), reliable (one system material, one accessibility off switch, no new preference), and beautiful (one calm glass, no tint, no sheen, a shadow that keeps the slab separate from the page).

## The question

Bryan's next task on `bob` is `^transparent-capture-panel` (created 2026-12-21, status next):

> Make the capture panel slightly transparent, so I can see the window behind it!
>
> The goal is to make it so the capture panel hides as little of the user's screen (they could be browsing Obsidian or their web browser, for example) while keeping the capture panel's contents highly readable.

The design question is which kind of "see-through" satisfies both halves of that sentence on the panel Bob Mac Capture actually ships.

## What the panel is today

Bob Mac Capture is a macOS 26 menu-bar app (`Package.swift` platforms `.macOS("26.0")`). The capture window is a pre-warmed, non-activating, floating `NSPanel` (`CapturePanelWindow` / `CapturePanelController.makePanel`) with style mask `.nonactivatingPanel`, `.titled`, `.fullSizeContentView`, `.resizable`. The titlebar is transparent and the title string is hidden; a SwiftUI overlay (`CapturePanelTitleView`) shares the traffic-light line. The panel joins all spaces and full-screen spaces, hides on deactivate is off, and the app never activates itself to show it. Width starts at 760 pt and is user-resizable. Height follows content. Every show pins the top to one cached eye line (`placePanelAtEyeLine`), so the caret stays still while the agenda folds or a preview grows downward.

The window itself is opaque. `makePanel` never sets `isOpaque` or `backgroundColor`, so AppKit paints the standard window background. SwiftUI then adds materials *inside* that opaque window:

- The editor is a plain `TextEditor` with `scrollContentBackground(.hidden)` and a `.regularMaterial` well (corner radius 8).
- The idle agenda and several preview cards use `.thinMaterial`. The idle-agenda doc calls this "the same thin-material pane as the live preview."
- Footer chips, error cards, and picker rows use their own fills (`.regularMaterial`, quaternary capsules, 16% syntax washes, 26–28% when Increase Contrast is on).

Those materials blur the window's own background. They do not sample Obsidian or the browser. The panel reads as a solid slab with frosted cards on it. That is why the page behind disappears completely, including in the padding between the editor, the agenda, and the footer.

The Refs panel is the counterexample already in this app. `RefsPanel.makePanel` sets `isOpaque = false` and `backgroundColor = .clear`, and `makePanelIfNeeded` wraps the hosting view in `NSGlassEffectView` at corner radius 20. Reduce Transparency paints `NSColor.windowBackgroundColor` instead, in both `GlassPanelHost.install` and `RefsPanelView`. Design renders stay on an opaque base on purpose: `RefsPanelView` documents that SwiftUI `.glassEffect` blanks `ImageRenderer` snapshots, and `RenderFixtureWriter` composites every fixture on `windowBackgroundColor`.

`GlassPanelHost` is the wrong helper to reuse for capture. It is built for the snooze HUD and Refs toasts: `hasShadow = false`, optional click-through (`ignoresMouseEvents`), collection behavior `.transient` and `.ignoresCycle`, and a default corner radius of half the panel height (a pill). Capture is a resizable, key, shadowed, titled window. It needs its own glass install.

bob-cli does not own any of this. `decisions:mac-capture-is-a-thin-client` gives the app presentation, the hotkey, and pixels, and gives bob grammar, completion, preview, and vault writes. Transparency is a pixel change.

## Decisions that bound the design

- `decisions:mac-capture-is-a-thin-client`. The work lands in bob-mac-capture only. No `capture-*` JSON field, no grammar, no `docs/capture.md` contract, no `!` release marker.
- `decisions:idle-capture-shows-ledger-agenda`, still in force for facts, folding, and the eye line (partly superseded only for walk marks and the day ribbon). The empty draft shows today's ledger below a fixed eye line. Folds keep Now detailed. The agenda never scrolls. A transparency treatment that moves the caret, adds a scroll view, or changes fold order violates this.
- `decisions:idle-capture-shows-day-ribbon` and `decisions:start-now-shows-the-gap-it-brackets`. The day ribbon is a read-only row inside that same below-eye-line budget. It has to stay legible on the new surface. Bob still supplies the intervals.
- `decisions:capture-keystrokes-have-latency-budgets`. Hotkey-to-panel is ≤ 60 ms, and the panel holds rather than blanks. A show animation that fades `alphaValue` from 0 to 1, the way Refs does over 0.12 s, spends that budget on a fade and dims the text while it runs. Capture appears at once, at full glass.
- `decisions:hidden-walk-marks-refresh-on-show`. Unrelated to paint, cited so a window-content swap does not become an excuse to refresh lanes on every frame. Glass is installed when the panel is built and when the accessibility display options change. Keystrokes do not rebuild it.

No accepted decision specifies panel opacity, vibrancy, or window material. This report is proposing presentation behavior the decision web does not yet record. An implementation plan should cite the four decisions above and, if the glass slab becomes the house rule for capture, add a new decision rather than editing one in place.

## Is this a good idea?

Yes. The panel is a wide, centered, content-tall slab over whatever is frontmost, often an Obsidian note or a browser, and the eye line is frozen in the middle of that screen. The idle agenda is supposed to be there: it answers "what am I doing, and what's next?" Covering the page is the cost of that answer. A surface that still *carries* the page's color and large shapes, while the editor and agenda stay easy to read, is the right trade. It also makes capture look like the rest of this app. Refs, the copy toast, and the link-hint capsule are already glass. An opaque capture window is the odd one out.

The idea goes bad under the literal implementation people reach for first: `panel.alphaValue = 0.85` (or 0.9, or a slider). Window alpha multiplies every pixel, including the glyphs, the 16% syntax washes, the route blue, the directive teal, the error red, the day-ribbon beads, and the traffic lights. At a value slight enough to keep text comfortable, the page behind is a gray ghost and still cannot be read. At a value sheer enough to read the page, capture grammar falls apart, especially a monospaced draft over a high-contrast web page or a dark Obsidian theme under a light panel. Translucent windows also lose subpixel text rendering. One alpha cannot be right in light mode and dark mode, over a white page and a black page. A slider would freeze that failure in Settings and multiply the visual cases forever.

Glass does the job the sentence is actually asking for. `NSGlassEffectView` (macOS 26) and behind-window vibrancy sample what is behind the window and then put a tinted blur and a vibrancy lift under the content. You see that a browser is blue, or that Obsidian is in the dark theme, and you see motion. You do not read body text through the editor. That is "slightly transparent" plus "highly readable." Apple's own guidance for `NSVisualEffectView` is the same split: behind-window blending is how a panel stands above other apps; in-window blending is how one control shows another control inside the same window. Capture needs the first kind. The cards already use the second kind, which is why they look frosted today and still reveal nothing of the app behind.

What glass will not do, and should not be sold as doing, is let Bryan read the paragraph the panel covers. Blur destroys sentence-level detail on purpose. If the real wish later becomes "read the Obsidian line under the caret," the tool for that is a shorter panel or a different eye line. Both fight `decisions:idle-capture-shows-ledger-agenda`. I would not fold that into this task. The agenda is tall because it is useful. Glass makes that height polite. Shrinking the agenda to chase see-through text would make capture worse at the question it already answers.

## Approaches

| Approach | What you see behind | Capture text | Fit with this app | Verdict |
| --- | --- | --- | --- | --- |
| Window `alphaValue` around 0.85–0.92 | A washed copy of the page, glyphs included | Dims with the page. Syntax washes and theme hues collapse first | No other Bob panel does this | Reject |
| Opacity slider in Settings | Whatever the slider last stopped on | Untestable range. Light/dark and Increase Contrast each need every stop | A preference the task did not ask for | Reject |
| Click-through (`ignoresMouseEvents`) | The page, and clicks hit the page | The panel cannot be edited | `GlassPanelHost.passThrough` is for toasts | Reject |
| Move or shrink the panel, or scroll the agenda | Real text, by covering less | Unchanged | Moves the frozen eye line, or hides Now to show the browser | Reject for this task |
| Borderless window, Refs-shaped (radius 20, no traffic lights) | Glass, yes | Fine, if the wells stay | Throws away the titled window, standard zoom/resize, and the title overlay that is aligned to the close button | Reject |
| SwiftUI `.glassEffect` on the root view | Glass in the live app | Fine | Blanks `ImageRenderer` fixtures, which Refs already refused | Reject |
| `NSGlassEffectView` style `.clear`, or a HUD / ultra-thin material across the whole window | A lot of the page, including type | Too sheer for a 760 pt grammar editor and 16% washes | HUD glass is for small controls | Reject |
| Regular Liquid Glass window, card wells kept as system materials, alpha stays 1 | Color, motion, and large shapes of the app behind. Body text stays blurred | Editor and agenda sit on material, so ink stays stable | Same primitive as Refs, different window chrome | Adopt |

A stacked-blur failure is the risk inside the adopted row. `NSGlassEffectView` blurs the desktop, and `.regularMaterial` / `.thinMaterial` blur again inside the window. Two blurs can look milky, like a fogged window rather than a sheet of glass. The mitigation is in the recommendation: one glass view for the window, system materials only on the cards that already have them, and a single pre-agreed step if a Mac check looks muddy. No third effect, no custom 0.78 opacity constant.

`NSGlassEffectView` has no `blendingMode` knob. It samples whatever is behind it in the window. A clear window background with the glass view as `contentView` is what lets it refract the desktop and the app behind. An opaque hosting view or an opaque window background paints over that sample, and the panel looks as solid as it does today. Both have to be cleared, and the SwiftUI root must not grow a new full-window opaque fill.

Over a password field or some protected video, WindowServer substitutes a solid color for the backdrop. The panel should remain readable on that solid stand-in. That is a platform limit, not a capture bug.

## Adjustments to the requirements

These are changes to the task as written. Each one is in service of the task's own second sentence (hide less of the screen, keep the contents highly readable).

1. **"Slightly transparent" means regular Liquid Glass, with `alphaValue` left at 1.** A faded window cannot be both see-through and highly readable. Glass can. The visible result is a slab that carries the page's color and motion, with capture text drawn on top at full opacity.
2. **No Settings control.** One designed look. The only user-facing off switch is the system Reduce Transparency setting, which this app already honors for Refs and the HUDs.
3. **Agenda and live-preview cards move from `.thinMaterial` to `.regularMaterial`.** Thin material is the right frost on today's opaque window. On a clear window it becomes a HUD, and the day ribbon, requirement diamonds, and preview text sit in that HUD. Regular material is the "slight" plate. The editor is already `.regularMaterial` and stays there. The idle-agenda doc's phrase "the same thin-material pane as the live preview" should be updated so the two panes stay paired, both regular.
4. **Reduce Transparency and Increase Contrast are part of the requirement** even though the task does not name them. Reduce Transparency restores an opaque `windowBackgroundColor` slab, matching Refs. Increase Contrast keeps the existing wash bumps (16% to about 26–28%) and lets system materials draw their own higher-contrast variant. Neither setting opens a second opacity scale.
5. **Out of scope, on purpose.** bob-cli and the capture JSON contract. The Refs panel (already glass). Moving, docking, or shrinking the panel. Click-through. A show/hide fade. A tint color (a tint fights area hues, theme washes, and the warning orange in the title). Interactive glass (`effectIsInteractive`), which adds a specular response on pointer activity that a capture editor does not need and that would repaint during typing.

If a later task wants the covered paragraph to be readable, that is a layout task (compact idle, or a revisited eye line) and needs its own decision. It is not a tuning of this one.

## Recommended solution

### Window

In `CapturePanelController.makePanel`, after the existing style setup:

- `isOpaque = false`
- `backgroundColor = .clear`
- `hasShadow = true` (the default today; keep it)
- `alphaValue` remains 1 for the life of the panel
- Style mask, level, collection behavior, title visibility, `titlebarAppearsTransparent`, resizability, and `hidesOnDeactivate` stay as they are

Keep the titled window. Traffic lights, standard resize, and the title overlay's alignment to the close button are the panel's familiar frame. A borderless rewrite would spend the task on chrome.

### One glass view

In `makePanelIfNeeded`, keep the `NSHostingView` and its sizing options (`.minSize`, `.maxSize`). That sizing contract is load-bearing: the comment above it records that an oversized SwiftUI tree centered in a smaller host loses the editor and the footer. The glass view must not add padding, and it must not replace that sizing contract with a fixed frame the way Refs does.

When Reduce Transparency is off:

- Create one `NSGlassEffectView`.
- `style = .regular`.
- `tintColor = nil`.
- `effectIsInteractive = false`.
- `contentView` is the hosting view.
- The panel's `contentView` is the glass view.
- Corner radius matches the window's own corner so the glass fills the window. A radius of half the height pills the panel. A radius smaller than the window corner leaves clear fringes at the corners, which read as holes. macOS 26 already rounds windows; the glass has to meet that curve. Confirm on the Mac and pick the radius that leaves no clear fringe and does not clip the traffic lights. Do not hard-code Refs' 20 without looking: Refs is borderless, so 20 *is* its shape.

When Reduce Transparency is on:

- Do not install glass.
- The hosting view is the content view, with an opaque `windowBackgroundColor` layer, the same fallback `GlassPanelHost` uses.
- Card materials may stay. On an opaque window they look like they do today.

Observe `NSWorkspace.accessibilityDisplayOptionsDidChangeNotification` and swap glass for the opaque layer, or the reverse, without allocating a new panel, without dropping the draft, and without moving the eye line. Restore first-responder to the editor if the swap stole it. Read the flag live (`NSWorkspace.shared.accessibilityDisplayShouldReduceTransparency`), including at prewarm, so a panel built at launch honors a setting changed before the first show.

Clear the hosting view's own background. `NSHostingView` will otherwise paint an opaque fill over the glass and the feature silently no-ops. The SwiftUI root (`CapturePanelView.content`) already has no full-window background; leave it that way. Do not add `.glassEffect` in SwiftUI.

After every content-height change, `invalidateShadow()` so the shadow tracks the slab. Refs does this on show. Capture resizes on almost every preview, so the shadow has to follow `applyContentMetrics`, not only the first order-front.

### Cards

- Editor well: keep `.regularMaterial`, hidden scroll background, corner radius 8.
- Idle agenda pane and the live-preview pane that the docs pair with it: `.thinMaterial` becomes `.regularMaterial`. Same corner radius, same padding, same fold ladder.
- Leave footer, picker, error, and chip fills alone unless a Mac pass shows a specific one failing. They already sit on stronger fills.
- Syntax washes stay at their current fractions. They were tuned against a stable material. The regular plate is what keeps that tuning meaningful.

If the Mac pass looks muddy (two blurs, milky type, washes that disappear into the page), the one allowed correction is to move the editor well from `.regularMaterial` to `.thickMaterial`, and to move the agenda and preview with it only if they failed too. Stop there. A custom opacity veil is the next design, not a drive-by constant.

### What the person sees

Open capture over a browser or over Obsidian. The slab is the same size, in the same place, with the same traffic lights and the same footer. The page's color and large shapes show through the glass, strongest in the padding around the cards. The editor and the agenda are a quieter, milkier plate on that glass: easy to read, obviously one surface, not a hole punched in the screen. Typing does not flicker the glass. Escape still hides and keeps the draft. Reduce Transparency looks like capture looks today. Dark mode and light mode both come from the system glass, so the panel matches the menu bar and Refs without a second palette.

### Docs and tests

- `docs/capture-panel.md`, Panel section: the window is non-opaque regular glass; alpha stays 1; Reduce Transparency is opaque `windowBackgroundColor`; the eye line, height, and width rules are unchanged. One short paragraph. The mounted docs site picks this up through the existing docs tree.
- `docs/idle-agenda.md`: the pane is regular material, still paired with the live preview.
- Hosted tests, next to the Refs geometry tests that already assert `isOpaque == false`: capture's panel is non-opaque, its background is clear, its content view is `NSGlassEffectView` when the reduce-transparency probe is false, and it is the bare hosting view with an opaque window-background layer when the probe is true. Assert `alphaValue == 1` and `ignoresMouseEvents == false`.
- A metrics test that the glass wrapper does not change `titlebarSafeAreaInset` or the eye-line top for a fixed compact height. The inset is derived from the content view's safe area. A glass view that insets the host will silently move the caret. That test is the reliability gate.
- Render fixtures stay on the opaque `windowBackgroundColor` base in `RenderFixtureWriter`. Behind-window sampling cannot be golden-tested offscreen, and `.glassEffect` must not enter views that `ImageRenderer` draws. Say so in the panel doc so the next person does not "fix" the fixtures by photographing a blank blur.

### Mac acceptance, because CI cannot see the page behind

On a real display, light and dark:

- Over a light web page, a dark web page, and Obsidian in the theme opposite the panel.
- Editor: route color, directive teal, a 16% type wash, an error card, placeholder "Type to capture…".
- Empty draft: agenda title, day ribbon, one task row, walk marks.
- A typed preview that grows downward: eye line stays, shadow follows, footer stays on screen.
- Resize the width. Traffic lights and the version title stay on one line and stay readable.
- Event-note mode and meeting-note mode, which are siblings in the same window (`CapturePanelView`'s `ZStack`). They inherit the glass and need one glance each.
- Reduce Transparency on and off while the panel is visible.
- Increase Contrast on, long enough to see a type wash and a requirement diamond.
- Full-screen app behind the panel (`fullScreenAuxiliary` is already set).
- Hotkey show feels immediate. No fade.

This host cannot compile the macOS targets. The implementation still has to typecheck on the Mac (or say the Mac was offline) and watch the exact-SHA macOS run, per bob-mac-capture `AGENTS.md`. That is an implementation constraint, not a design fork.

## Why this and not a smaller panel

I would not lead with a different layout. The task asks for a surface. The decisions already spent a lot of design on *where* the surface sits and *what* fills it. Glass is the change that touches paint and leaves that structure alone. It is also the change that makes capture and Refs feel like one product.

A smaller idle panel would hide less screen in the literal sense, and it would do so by hiding the agenda that the empty draft exists to show. I would only reopen that if glass ships and the remaining complaint is "I still cannot read the sentence underneath." At that point the honest answer is a compact mode, chosen explicitly, with a new decision about the eye line. It is a poor substitute for glass, and glass is a poor substitute for it. They solve different sentences.

## Sources

- Vault task `~/bob/bob.md`, Tasks, Next & In Progress, `^transparent-capture-panel` (2026-12-21). Also linked from `~/bob/2026/20261221.md` under the open BUILD session.
- bob-mac-capture `Sources/BobMacCapture/CapturePanelController.swift` (`makePanel`, `makePanelIfNeeded`, `placePanelAtEyeLine`), `CapturePanelView.swift` (root stack, editor `.regularMaterial`, `scrollContentBackground(.hidden)`), `CaptureAgendaView.swift` (`.thinMaterial` pane), `CapturePanelTitleView.swift`, `GlassPanelHost.swift`, `Refs/RefsPanel.swift`, `Refs/RefsPanelView.swift`, `Tests/BobMacCaptureTests/RenderFixtureWriter.swift`.
- bob-mac-capture docs: `docs/capture-panel.md`, `docs/idle-agenda.md`, `docs/refs.md` (glass panel, radius 20, Reduce Transparency, 0.12 s fade), `README.md` (macOS 26).
- Decisions: `mac-capture-is-a-thin-client`, `idle-capture-shows-ledger-agenda`, `idle-capture-shows-day-ribbon`, `start-now-shows-the-gap-it-brackets`, `capture-keystrokes-have-latency-budgets`, `hidden-walk-marks-refresh-on-show`.
- Apple: `NSGlassEffectView` (macOS 26; `contentView`, `cornerRadius`, `style`, `tintColor`, `effectIsInteractive`); `NSVisualEffectView` behind-window versus in-window blending. WWDC25 session 310 notes: Liquid Glass for custom views via `NSGlassEffectView`, windows already have a larger corner radius, sidebars no longer need a private `NSVisualEffectView`.
