# Link Hints (`f` / `F`) and Background Chrome Tabs for Highlights

> **Research query:** How should the `^high-link-hints` task in `~/bob/bob.md` be designed and implemented so it is intuitive, reliable, and beautiful? Critique the plan—including whether it is a good idea and whether a different approach makes more sense—explicitly call out any justified requirement adjustments, and recommend a solution.

![Infographic summarizing link hints and background Chrome tabs for Highlights](highlights_link_hints_infographic.png)

## Bottom line

**Verdict: Build it** — in **`BobMacCapture`** (`Swift` / `AppKit` / `SwiftUI` / `PDFKit`), with **zero `bob-cli` changes** and **zero required `chezmoi` edits**.

Pressing `f` or `F` while reading a PDF in Highlights (`net.highlightsapp.universal`) should paint crisp, prefix-free home-row keycap badges (`S A D F J K L E W C M P G H`) over the links currently visible inside the PDF scroll viewport. Pressing `f` follows any openable visible link (`http`/`https`, `obsidian://`, `mailto:`, `tel:`, or internal PDF `GoTo` jumps with `⌃O` back-jump support). Pressing `F` filters strictly to visible `http`/`https` web links, appends an inactive tab to Google Chrome's frontmost normal window via Apple Events (restoring Chrome's active tab index so neither macOS app focus nor Chrome's selected tab changes), and confirms with a silent macOS 26 Liquid Glass toast (`RefsGlassToastController`) anchored to the bottom of the PDF viewport.

Five primary findings from live macOS 26.5 probes, direct PDF byte forensics on the recorded document (`lib/blogs/paperclip_readme.pdf`, Page 5), and a full 1,002-PDF vault census settle every architectural disagreement among the three independent reports (`cdx`, `grk`, `gem`):

1. **Neither `bob ref links` nor Accessibility-only (`AXLink`) discovery works reliably; [Hybrid `AX`-Viewport + `PDFKit`-Annotations](#hybrid-ax-viewport-and-pdfkit-coordinate-engine) is exact (`0.00 pt`) and fast (`~3–5 ms`).**
   - `bob ref links paperclip_readme` returns **0 links on Page 5** even though Page 5 has five clickable `/Subtype /Link` objects (`43 0 R`–`47 0 R`), because `source.md` encoded that feature grid in raw HTML `<a href="…">` tags inside `<td>` cells (`source.md:144–150`) and `links.json` stores no screen coordinates.
   - Live macOS 26.5 probes against Highlights `2026.1.2` (`paperclip_value.pdf`) by both `cdx` and `gem` independently proved that Apple's PDFKit `AXLink` tree drops real links (`7` of `29` missing on Page 1, including its GitHub URL; `37` of `38` returning `AXError.noValue` in `cdx`'s walk), returns `nil` frames on Pages 8 and 10, and reports raw untransformed PDF coordinates on scrolled pages (`y = 284.0` instead of screen `y = 9048.1`).
   - Reading `AXDocument`, `AXScrollArea.AXFrame`, and visible `AXPage` frames via Accessibility (`~2.4 ms`) and [projecting `PDFDocument(url:)` `Link` annotations](#figure-link-placement) through each page's `cropBox` and `rotation` (`~1 ms` warm) matched every valid `AXLink` screen rectangle to **`0.00 pt`**, works underneath yellow highlight annotations, and works on every Bob and third-party PDF.
2. **`BobMacCapture` wins cleanly over Hammerspoon (`chezmoi`) as the host — with one [mandatory first-responder fix for Hammerspoon coexistence](#hammerspoon-coexistence-with-a-non-activating-panel).**
   - `BobMacCapture` already imports `PDFKit` in-process (`RefsInspectorLoader.swift:5`), already owns Highlights companion shortcuts and state (`HighlightsTakeover.swift`, `HighlightsSaveKeyMonitor.swift`, `AXHighlightsTabsReader.swift`), already runs a non-activating key `NSPanel` over Highlights (`RefsPanel.swift:16–36`), already ships the silent Liquid Glass toast (`RefsCopyHUD.swift:56`), and aligns with `bob.md#^re-design-hammerspoon-dep` rather than deepening Lua UI dependencies.
   - **Critical coexistence catch (correcting `gem`):** In `chezmoi`'s `highlights_tab_keys.lua:257–269`, if system-wide `AXFocusedUIElement` returns `nil`, Hammerspoon falls back to Highlights' app-level `AXFocusedUIElement` (`pid == hpid`) and would still intercept `g` (inside `sadfjklewcmpgh`), `G`, `1–9`, and `\`. `HighlightsLinkHintsPanel` must therefore make a dedicated Accessibility-exposed `NSView` its `firstResponder` on show so [`AXFocusedUIElement` reports `BobMacCapture`'s PID (`pid ~= hpid`)](#figure-hint-key-focus), causing Hammerspoon's `make_can_arm()` to yield automatically.
3. **[High-contrast dark keycaps](#visual-craft-and-silent-liquid-glass-toasts) beat Obsidian's light-amber pills over Highlights' neon-yellow highlighter ink.**
   - Direct frame and PDF inspection of `vid/20261217_194448.mp4` (`paperclip_readme.pdf` Page 5) shows two of the five web links (`shared skills` and `recurring work`) covered completely by vivid yellow `/Subtype /Highlight` ink (`/C [ 1 1 .5 ]`, objects `1482 0 R` and `1483 0 R`). `mrj-jump-to-link`'s light gold-amber fill (`#FFBA85` → `#FFBA42`) blurs into yellow highlights (`~1.18:1` edge contrast). Deep high-contrast dark keycap pills (`>13:1` foreground and paper/highlight contrast) with mode-coded `1 pt` borders (warm gold for `f` external, mint-teal for `f` internal `GoTo`, sky-cobalt for `F` background Chrome tabs) stay razor-sharp over yellow highlights, white paper, and dark PDFs alike.
4. **[Chrome AppleScript (`osascript` `argv`) + Hardened Runtime `apple-events` entitlement](#dispatch-semantics-and-hardened-runtime-entitlements) delivers true background tabs without a custom Chrome extension.**
   - `open -g` / `NSWorkspace.OpenConfiguration(activates: false)` neither guarantees background focus with Chrome's `GURL` handler nor preserves Chrome's active tab.
   - `cdx`'s Manifest V3 Chrome extension + native-messaging socket host works in isolation (`29.9 ms` median round-trip) but imposes unpacked-extension setup, profile pairing, and service-worker reconnect maintenance for a single keybinding.
   - Chrome 159's `scripting.sdef` supports appending a tab to the first `mode is "normal"` window, restoring `active tab index`, and returning the new tab's ID in one atomic Apple Event without `activate`. Because `Bob Mac Capture.app` ships with Hardened Runtime (`Scripts/bundle.sh:83`, `--options runtime`), `Resources/BobMacCapture.entitlements` must declare `com.apple.security.automation.apple-events` alongside `NSAppleEventsUsageDescription` in `Resources/Info.plist`.
5. **[Cross-page internal `GoTo` jumps](#dispatch-semantics-and-hardened-runtime-entitlements) in `f` should preserve `⌃O` / `⌃I` back-jump history.**
   - `76.8%` (`35,680` of `46,471`) of link annotations across `~/bob/lib/` are internal PDF `GoTo` links (Table of Contents entries, citations, and Bob's `↩ p. N` return links). Routing cross-page `GoTo` jumps through `chezmoi`'s existing `hammerspoon://bob-highlights-page?path=…&page=N` handler (`highlights_tab_keys.lua:1230`) when Hammerspoon is running preserves `⌃O` / `⌃I` jump history with zero `chezmoi` edits, while falling back to direct `AXScrollBar` scrolling for same-page anchors or standalone operation without Hammerspoon.

---

## Critique of the initial plan

### Is this a good idea

**Yes — unequivocally.** Both the screen recording and vault-wide data confirm that link hints close a high-frequency gap in Bryan's daily reading workflow:

- **What the recording shows (`~/bob/vid/20261217_194448.mp4`):** On `paperclip_readme.pdf` (Page 5 of 17, 2560×1546, 8.07 s), five blue underlined web links are visible (`shared skills` and `recurring work` under yellow highlights; `files and documents agents produce`, `teams`, and `Agent Chat` below). At `0.827–3.203 s`, the WebVTT keystroke stream records `FF`. Nothing happens — Highlights has no bare `f` or `Shift+F` menu shortcut. Bryan is forced to reach for the mouse, click `files and documents agents produce` at `~4.0 s`, and lose his reading context at `5.0 s` as Chrome activates in the foreground (`docs.paperclip.ing/guides/day-to-day/artifacts/`) and replaces his active vertical tab.
- **Vault-wide link census (`~/bob/lib/`, 1,002 PDFs, 13,573 pages):**
  - **986 of 1,002 PDFs (`98.4%`)** contain clickable `/Subtype /Link` annotations (**46,471** total across **8,000** pages; `0` encrypted/locked).
  - **436 PDFs / 1,503 pages** carry **8,653** `http`/`https` web links — and **91.0% of those pages (`1,368 / 1,503`) have `≤ 14` web links**, meaning a single home-row key (`F` → `S`) queues a background reading tab in two keystrokes. Even the densest page in the library (`59` links) resolves cleanly inside two-letter prefix-free codes (`196` capacity).
  - **35,680 links (`76.8%`)** are internal PDF `GoTo` destinations, **808** are `obsidian://` vault deep links, **23** are `mailto:`/`tel:`, **13** are `GoToR`, and **1,294 (`2.8%`)** are legacy broken schemeless relative `.md` or `file:line` annotations (`research:202612/ref_pdf_local_links/ref_pdf_local_links.md`).
- **Clean separation from `⌘L` (Bob Refs Copy Card link picker):** `⌘L` (`RefsHighlightsLinkKey.swift`) searches and copies links across an entire Bob reference from its render-time `links.json` catalog. `f` / `F` is spatial, zero-search, viewport-scoped navigation that works on *every* PDF open in Highlights — including arXiv papers, textbooks, legacy PDFs without `source.md`, and HTML-table links that `bob ref links` misses.

[The page-five comparison diagram](#figure-page-five) contrasts the recorded click, which pulls Chrome forward, with the proposed `F`-then-`D` path that would add a background tab and restore the original selection.

<div id="figure-page-five">

```mermaid
---
title: "What changes with a normal Chrome window?"
accTitle: "The recorded click and the proposed background tab"
accDescr: "Compare the recorded attempt to open the third link with the proposed F then D gesture. The proposal keeps Highlights in front and restores Chrome’s selected tab."
config:
  layout: dagre
  flowchart:
    rankSpacing: 24
    nodeSpacing: 26
    wrappingWidth: 252
---
flowchart TD
  subgraph TODAY["Recorded on page 5"]
    direction TB
    KEY["`**Keyboard**<br/>Two F presses do nothing`"]
    LINK["`**Third link**<br/>Click the link`"]
    APP["`**Reading interrupted**<br/>Chrome in front,<br/>active tab changed`"]
    KEY -->|"switch to mouse"| LINK
    LINK -->|"opens in foreground"| APP
  end
  subgraph PLAN["Proposed on page 5"]
    direction TB
    HINT["`**Keyboard**<br/>F shows five web hints`"]
    PICK["`**Third link**<br/>Type D`"]
    KEEP["`**Reading continues**<br/>Highlights in front,<br/>original tab restored`"]
    HINT -.->|"stay on keyboard"| PICK
    PICK -.->|"adds a background tab"| KEEP
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class KEY,LINK,HINT,PICK focus
  class APP risk
  class KEEP outcome
  class HINT,PICK,KEEP proposed
  style TODAY fill:none,stroke:#C0392B
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_With a normal Chrome window open, F then D would keep Highlights in front and preserve the selected Chrome tab._

</div>

### Resolution of architectural disagreements

| Question | Options Evaluated across `cdx`, `grk`, `gem` | Consolidated Decision & Evidence |
| --- | --- | --- |
| **Where does the feature live?** | **A.** `BobMacCapture` (`gem`)<br/>**B.** Hammerspoon Lua in `chezmoi` (`cdx`, `grk`)<br/>**C.** Hammerspoon tap + Rust/Swift CLI helper (`cdx` fallback, `grk` fallback) | **Option A (`BobMacCapture`).** Native in-process `PDFKit` (`~3–5 ms`, zero subprocess spawn), native macOS 26 Liquid Glass (`NSGlassEffectView` + `RefsGlassToastController`), `100%` Linux-testable pure Swift model in `RefsCore`, and strategic alignment with `^re-design-hammerspoon-dep`. |
| **Where do link rectangles and targets come from?** | **A.** Hybrid `AX` viewport + `PDFKit` annotations (`gem`, `cdx` fallback)<br/>**B.** Pure `AXLink` walk (`cdx` primary probe, `grk` probe)<br/>**C.** `bob ref links` JSON catalog | **Option A (Hybrid `AX` + `PDFKit`).** Live probes proved `AXLink` drops `24%–97%` of URLs and mangles offscreen/scrolled coordinates, while `bob ref links` missed all 5 links on the recorded `paperclip_readme.pdf` Page 5. Hybrid `AX` + `PDFKit` achieved `0.00 pt` error in `~3.4 ms`. |
| **How does `F` open a background Chrome tab?** | **A.** Chrome AppleScript over normal windows + restore `active tab index` (`gem`, `grk`, hardened with `cdx` checks)<br/>**B.** Custom MV3 Chrome extension + Native Messaging daemon (`cdx`)<br/>**C.** `open -g` / `NSWorkspace(activates: false)` | **Option A (Chrome AppleScript + Hardened Runtime `apple-events` entitlement).** Avoids extension install/profile-pairing/service-worker overhead while returning a verified tab ID and keeping both Highlights active and Chrome's current tab selected. Keep Option B strictly as a documented fallback if [Phase 0 Mac testing](#phased-execution-order) ever uncovers a Chrome focus regression. |
| **Which links appear in `f` vs. `F`?** | **A.** `f` = all valid links; `F` = `http`/`https` only; dead links filtered (`gem`)<br/>**B.** `http`/`https` only for both (`cdx`)<br/>**C.** All links in both; dead links trigger loud error alert (`grk`) | **Option A (Mode-aware filtering, dead links suppressed).** `f` unlocks `35,680` TOC/citation/return `GoTo` jumps and `808` `obsidian://` links; filtering `F` to `http`/`https` drops TOC pages from `29–59` hints to `1–5` single-letter hints; suppressing `1,294` unopenable schemeless `.md` links prevents `-50` errors and visual clutter. |
| **How should badges look over highlighted text?** | **A.** High-contrast dark keycaps (`#18181B` / `#102A56` / `#0D332E`) with mode-tinted borders (`grk`/`cdx` contrast + `gem` mode coding)<br/>**B.** Light gold-amber gradient `#FFD37A` (`gem` / upstream `mrj-jump-to-link`) | **Option A (Dark keycaps with mode-coded rims).** Page 5 of `paperclip_readme.pdf` has electric-yellow highlights directly over two links; light amber loses its edge (`~1.18:1`), whereas dark keycaps hold `>13:1` contrast on white paper, yellow ink, and dark PDFs. |

---

## Justified requirement adjustments

Every adjustment to the literal wording in `~/bob/bob.md#^high-link-hints` is called out explicitly below:

1. **R1 — [Mode-aware target filtering](#figure-hint-routing) (`f` hints all openable links; `F` hints `http`/`https` web links only; broken targets are omitted).**
   - *Why:* Opening an internal PDF `GoTo` anchor or `obsidian://` deep link in a "background Google Chrome tab" makes no sense, while restricting `f` to web links would strand `78.6%` of clickable links in the library (`GoTo` TOCs, citations, `↩ p. N` return links, and `obsidian://` links). Filtering `F` to `http`/`https` keeps `91%` of web-bearing pages within single-letter home-row hints. Known unopenable annotations (schemeless relative paths, `Launch`, missing `GoTo` destinations, `javascript:`) are excluded from hint generation so every visible badge is a working promise.
2. **R2 — Always display the hint badge, even when only 1 link is visible (`autoJumpSingleLink` off by default).**
   - *Why:* `mrj-jump-to-link` defaults to `jumpToLinkIfOneLinkOnly: true`, which is safe behind a modifier chord (`<ctrl-l>`). In Highlights, `f` and `F` are bare keys adjacent to `g`: auto-firing a lone footer link on an accidental brush would yank focus to Chrome without warning. Painting the single `[S]` badge plus its URL/page preview in the bottom capsule (confirmable via `S` or `Return`) costs one home-row tap (`~120 ms`) and eliminates accidental launches.
3. **R3 — Stronger background-tab contract on `F`: keep Highlights frontmost AND preserve Chrome's active tab.**
   - *Why:* Merely preventing macOS app activation still switches Chrome's visible tab on a second display or vertical-tab sidebar (visible in `vid/20261217_194448.mp4` at `00:05–00:07`). Saving and restoring `active tab index` on Chrome's frontmost `mode is "normal"` window queues reading tabs silently at the end of the tab strip, matching Vimium's `F`.
4. **R4 — Route cross-page internal `GoTo` links through Hammerspoon's page runner when available so `⌃O` jumps back.**
   - *Why:* When following a citation or TOC entry from Page 5 to Page 16 via `f`, the immediate follow-up gesture is `⌃O` to return to Page 5 (`chezmoi/README.md:399–410`). Dispatching cross-page `GoTo` targets via `hammerspoon://bob-highlights-page?path=<encoded>&page=<N>` when `org.hammerspoon.Hammerspoon` is running records the departure page on Hammerspoon's `⌃O` / `⌃I` stack automatically; same-page anchors and hosts without Hammerspoon fall back seamlessly to direct `AXScrollBar` positioning.
5. **R5 — Coalesce multi-line wrapped link annotations (`934` in vault) into one hint, while keeping separate occurrences distinct.**
   - *Why:* LaTeX/Pandoc and Chromium emit one `/Subtype /Link` per wrapped line for a single phrase. Adjacent annotations on consecutive lines sharing the identical resolved target merge into one logical target (painting a subtle target wash across all of its line rects and placing one badge at the first visible segment), whereas two separate links to the same URL further down the page each keep their own badge.
6. **R6 — Replace light-amber fill with [high-contrast dark keycaps](#visual-craft-and-silent-liquid-glass-toasts), and coalesce rapid `F` toasts in place.**
   - *Why:* Dark keycap pills (`>13:1` contrast) survive Highlights' yellow highlighter ink while retaining Obsidian `<ctrl-l>`'s compact monospace badge geometry and prefix dimming. Consecutive `F` opens within `15 s` update one silent `RefsGlassToastController` capsule in place (`Opened in background · 3`) instead of stacking windows or writing to macOS Notification Center.
7. **R7 — Full [14-letter `<ctrl-l>` alphabet](#hint-alphabet-coding-and-active-overlay-keys) (`sadfjklewcmpgh`), `Esc` / `q` / `Ctrl+[` close parity, `Backspace` peel, `Tab` mode flip, and zero timeout.**
   - *Why:* Preserves exact `<ctrl-l>` muscle memory on `S A D F J K L`. `q` is absent from `sadfjklewcmpgh`, so `Esc`, `q`, and `Ctrl+[` all dismiss through one route per `decisions:q-and-ctrl-bracket-mirror-esc`. `Backspace` peels a mistyped prefix letter, `Tab` flips `f ↔ F` live without re-triggering, and there is no 1-second leader timeout while reading a dense page. Any scroll, zoom, click, resize, sheet, or focus change cancels immediately before dispatch.
8. **R8 — `Settings › References` toggle (default On) and silent, non-prompting permission handling.**
   - *Why:* Matches every existing Highlights shortcut in `BobMacCapture` (`AccessibilityTrust.swift:7–10`: bare keys never trigger a system TCC prompt; missing Chrome Automation `-1743` surfaces a quiet actionable amber glass toast).

---

## Recommended design and technical specification

### Session lifecycle and key routing

#### Focus guard

- `HighlightsLinkHintsKeyMonitor` installs an active `.cgSessionEventTap` at **`.tailAppendEventTap`** (matching `.keyDown`) *only* while Highlights (`HighlightsLocator.bundleIdentifier` or Settings override) is frontmost, Accessibility is trusted (`AXIsProcessTrusted()`), link hints are enabled in `Settings › References`, and no Bob panel (`Capture`, `Refs`, `Settings`) is visible. Appending at `.tailAppendEventTap` ensures Hammerspoon's `hs.eventtap` (head-inserted) processes keys first when idle, so typing `\` → `f`, `g` → `f`, or `12` → `f` lets Hammerspoon clear its pending leader/count state before `BobMacCapture` sees `f`.
- Auto-reenable on `.tapDisabledByTimeout` or `.tapDisabledByUserInput`.
- Intercept **only** non-repeating (`!isARepeat`) `f` (no modifiers) and `F` (`Shift` only; pass through any event carrying `Command`, `Control`, `Option`, or `Fn` so `⌘F` Find, `⌥⌘F` Replace, `⌃⌘F` / `Fn+F` Full Screen, and `⌃Fn+F` Fill remain untouched). Normalize layout-resolved characters to lowercase and inspect the `Shift` flag for mode (`f` = `.foreground`, `F` = `.backgroundTab`).
- **Fail-closed two-layer focus check** (must complete within a `0.20 s` AX messaging timeout; pass the key through untouched on any error or ambiguity):
  1. Focused window of Highlights has no `AXSheet` child and exposes a valid local `AXDocument` `file://` `.pdf` path plus the PDF `AXScrollArea` (`AXSharedDocumentContainer` containing `AXPage` children).
  2. System-wide `AXFocusedUIElement` belongs to Highlights' PID, `AXUIElementIsAttributeSettable(focused, kAXValueAttribute)` is **`false`**, its `AXRole` is not `AXTextField`, `AXSearchField`, `AXTextArea`, `AXComboBox`, or `AXWebArea`, and walking up its `AXParent` chain (up to depth 8 to the window) encounters no `AXWebArea` (Highlights' right-hand `WKWebView` Notes comment editor), `AXPopover` (sticky-note popover), or `AXSheet`.

#### Hint alphabet coding and active overlay keys

- **Exact `<ctrl-l>` prefix-free coding (`mrj-jump-to-link` `getLinkHintLetters`):**
  - Alphabet: `S A D F J K L E W C M P G H` (`14` letters, case-insensitive input).
  - Given `N` visible eligible links sorted in reading order (`pageIndex` ascending, then `8 pt`-quantized top-Y row band ascending, then `minX` ascending):
    - `prefixCount = clamp(ceil((N - 14) / 13), 0, 14)`.
    - The first `prefixCount` alphabet letters become 2-letter prefixes (`SA..SH`, `AA..AH`, …); the remaining `14 - prefixCount` letters stay 1-letter hints (`N ≤ 14` → all 1-letter; `N = 59` → `10` single-letter + `49` two-letter hints; `N > 196` caps at the first `196` in reading order and notes `"Showing first 196 links · zoom in"` in the mode capsule).
- **Active session key table** (handled natively inside `HighlightsLinkHintsPanel` while visible):

| Input | Action |
| --- | --- |
| Hint letter matching a unique target | Play `110 ms` tactile badge flash (skipped under Reduce Motion), [validate snapshot freshness](#hybrid-ax-viewport-and-pdfkit-coordinate-engine), tear down overlay, and dispatch target once. |
| Hint letter matching a 2-letter prefix | Keep surviving badges at fixed coordinates (never re-assign letters mid-gesture); hide non-matching badges; dim matched first character to `45%` warm/cool tint. |
| Unmatched letter (outside active hints) | Consume without dismissing; flash subtle `"No match · ⌫ reset"` in the bottom mode capsule for `0.9 s` so one typo on a 2-letter page does not lose the session. |
| `Backspace` / `Delete` | If a 1-letter prefix is active, peel back to full hint set; if at root prefix, keep overlay open (use `Esc` / `q` / `Ctrl+[` to close). |
| `Tab` | Toggle `.foreground` (`f`) ↔ `.backgroundTab` (`F`) live in place, re-filtering the already-captured page snapshot (`f` all valid ↔ `F` HTTP(S) only) and updating badge colors and mode pill. |
| `Return` / `Enter` | When exactly **1** candidate remains (either a 1-link viewport or narrowed), confirm and dispatch that candidate. |
| `Esc`, `q`, or `Ctrl+[` | Dismiss overlay immediately (`decisions:q-and-ctrl-bracket-mirror-esc`). |
| Any `Command`/`Control`/`Option` chord (other than `Ctrl+[`), mouse click, scroll wheel, window move/resize, tab switch, or Highlights deactivation | Dismiss overlay immediately before acting; allow external navigation/scroll/click to proceed normally (`panel.resignKey()`, global mouse/scroll monitor, and workspace deactivation observer). |

<div id="figure-hint-routing">

```mermaid
---
title: "How do f and F filter visible links and route a match?"
accTitle: "Highlights link-hint session and dispatch routing"
accDescr: "f or F checks PDF reading focus, projects visible PDFKit links filtered by mode, displays keycap hints or an empty-viewport toast, and dispatches foreground opens, internal jumps, or inactive Chrome tabs."
config:
  layout: dagre
  flowchart:
    rankSpacing: 22
    nodeSpacing: 14
    wrappingWidth: 180
---
flowchart TD
  GUARD{{"`**PDF reading focused?**`"}}
  PASS["`**Pass key through**<br/>Search, Notes, or sheet`"]
  SCAN["`**Project visible links**<br/>f: all valid · F: HTTP(S)`"]
  EMPTY["`**Silent glass toast**<br/>No links in viewport`"]
  SHOW["`**Keycap hint overlay**<br/>Tab flips · Esc/q closes`"]
  ROUTE{{"`**Matched target?**`"}}
  FG["`**Foreground open**<br/>Browser or Obsidian`"]
  GOTO["`**Internal PDF jump**<br/>Ctrl-O back stack`"]
  BG["`**Inactive Chrome tab**<br/>Liquid Glass toast`"]

  GUARD -->|No| PASS
  GUARD -->|"Yes (f / F)"| SCAN
  SCAN -->|"0 links"| EMPTY
  SCAN -->|">= 1 link"| SHOW
  SHOW ==>|"hint match"| ROUTE
  ROUTE -->|"f: web or app"| FG
  ROUTE -->|"f: GoTo"| GOTO
  ROUTE -->|"F: HTTP(S)"| BG

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class SCAN,SHOW focus
  class GUARD,ROUTE decision
  class PASS,EMPTY,FG,GOTO,BG outcome
```

*Figure 1 (rendered with Mermaid CLI 12.0.0 at 777.1 × 726 px, 84.0% PDF fit scale; arrows denote control-flow transitions, and only one branch fires per gesture): When Highlights' PDF reading container holds focus, `f` hints every openable visible link while `F` hints only HTTP(S) web links, routing the confirmed badge to a foreground open, an internal `GoTo` page jump, or an inactive Google Chrome tab with a silent Liquid Glass toast.*

</div>

### Hybrid AX-viewport and PDFKit coordinate engine

1. **Snapshot capture (`HighlightsLinkHintsReader`):**
   - Query Highlights' focused window on a dedicated serial AX queue (`0.25 s` timeout): read `AXDocument` → local `URL`, `AXScrollArea.AXFrame` (`V`, Quartz global top-left screen points), and visible `AXPage` elements from `AXSharedDocumentContainer` (preferring `AXVisibleChildren` when populated, else scanning `AXChildren` `AXPage` frames intersecting `V` — takes `~2.4 ms` for a 20-page PDF).
   - Look up `PDFDocument(url:)` in a bounded in-memory LRU cache (`16` entries) keyed by `(canonicalPath, fileSize, mtime)` so coordinated PDF marker writes (`decisions:open-pdf-writes-are-coordinated`) automatically invalidate stale entries. Prewarm `PDFKit` off the main thread at app launch so cold framework init (`~150 ms`) never hits the first `f` press; warm loads take `0.7–10.3 ms`.
2. **Exact crop-box & rotation projection (`0.00 pt` error):**
   - For each visible `AXPage` with 0-based `AXPageIndex` `i` and Quartz screen frame `P`, read `PDFPage` `i`, its `crop = page.bounds(for: .cropBox)`, and `rot = ((page.rotation % 360) + 360) % 360`.
   - Transform both `crop` and each `/Subtype /Link` annotation's `bounds` into display-oriented page space (`C` and `B`, Y-up) using `CGPDFPage.getDrawingTransform` (or exact `0° / 90° / 180° / 270°` pure math in `RefsCore`), then project onto `P` (Quartz global Y-down) **before** clipping to `V`:
     ```text
     screenX = P.minX + ((B.minX - C.minX) / C.width)  * P.width
     screenY = P.minY + ((C.maxY - B.maxY) / C.height) * P.height
     screenW = (B.width  / C.width)  * P.width
     screenH = (B.height / C.height) * P.height
     ```
   - Intersect `screenRect` with `V`. Discard clipped slivers whose visible width `< 6 pt` or visible height `< 5 pt`.
3. **Target classification & strict hygiene:**
   - **`PDFActionURL`:** Parse URL; reject embedded credentials (`user:pass@`), control characters, schemeless relative paths (e.g., `foo__cdx.md`), `javascript:`, `file:`, and malformed hosts.
     - `http` / `https` with non-empty host → eligible in **`f` and `F`**.
     - `obsidian`, `mailto`, `tel`, `highlights` → eligible in **`f` only**.
   - **`PDFActionGoTo` / `annotation.destination`:** Resolve target `PDFPage` index (`1…pageCount`) and `dest.point.y`. Reject missing/unresolved destinations. Eligible in **`f` only**.
   - **`PDFActionRemoteGoTo` (`GoToR`):** Resolve target PDF URL relative to the current PDF directory; include in **`f` only** iff the target `.pdf` file exists on disk.
   - **`PDFActionNamed` / Launch / ResetForm / unknown:** Excluded from both modes.
4. **Wrapped-link coalescing:**
   - Merge consecutive link segments on the same page that resolve to the exact same target when `next.minY - prev.maxY ∈ [-2 pt, 14 pt]` and `next.minX < prev.midX` (line wrap). Retain all segment rectangles for the subtle link target wash; anchor the single badge to the first visible segment.
5. **Stale-geometry commit guard:**
   - Record `(highlightsPID, documentPath, fileMtime, scrollAreaFrame, visiblePageFrames)` when painting hints. Immediately before dispatching a matched hint, re-read `AXDocument`, `AXScrollArea.AXFrame`, and the selected `AXPage.AXFrame` (`~1.5 ms`). If the page scrolled, zoomed, switched tabs, or reloaded by `> 2 pt`, abort navigation and show a silent warning toast: `"Page moved · press f again"`.

[The link-placement diagram](#figure-link-placement) traces how the proposed overlay would combine Accessibility frames with PDFKit link bounds, discard clipped slivers, and recheck the page before following a match.

<div id="figure-link-placement">

```mermaid
---
title: "Proposed link hints — when is a match safe?"
accTitle: "Proposed placement and final check for an eligible link"
accDescr: "Both the page frame and the rotated PDF link bounds are required. Small fragments drop out. A second geometry check can still stop a matched hint."
config:
  layout: dagre
  flowchart:
    rankSpacing: 44
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  AX["`**Accessibility**<br/>Page and viewport frames`"]
  PDF["`**PDFKit**<br/>Crop, rotation, link bounds`"]
  MAP["`**Combine both inputs**<br/>Project link and clip to view`"]
  SIZE{{"`**At least 6 × 5 pt visible?**`"}}
  DROP["`**Discard**<br/>Too little is visible`"]
  DRAW["`**Show badge**<br/>Save the current frames`"]
  MOVE{{"`**Page moved over 2 pt?**`"}}
  STOP["`**Cancel**<br/>Page moved · press f again`"]
  OPEN["`**Fresh match**<br/>Follow link once`"]
  AX -.->|"screen geometry"| MAP
  PDF -.->|"page geometry"| MAP
  MAP -.->|"visible area"| SIZE
  SIZE -.->|"No"| DROP
  SIZE -.->|"Yes"| DRAW
  DRAW -.->|"recheck on match"| MOVE
  MOVE -.->|"Yes"| STOP
  MOVE -.->|"No, still fresh"| OPEN
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class AX,PDF,MAP,DRAW,OPEN focus
  class SIZE,MOVE decision
  class DROP,STOP risk
  class AX,PDF,MAP,SIZE,DROP,DRAW,MOVE,STOP,OPEN proposed
```

_A link needs at least 6 by 5 visible points for a badge, and movement over 2 points cancels a match._

</div>

### Hammerspoon coexistence with a non-activating panel

- Configure `HighlightsLinkHintsPanel` (`NSPanel`, `styleMask: [.borderless, .nonactivatingPanel]`, `canBecomeKey = true`, `canBecomeMain = false`, `level = .floating`, `collectionBehavior = [.fullScreenAuxiliary, .transient, .ignoresCycle]`, `isOpaque = false`, `backgroundColor = .clear`, `hidesOnDeactivate = false`), framed exactly to `AXScrollArea` (converting Quartz top-left global Y to AppKit bottom-left Y once via `NSScreen.screens[0].frame.height - V.maxY` so multi-display and negative-origin coordinates stay exact).
- **Mandatory Accessibility first-responder view:** Install a zero-chrome `HighlightsHintKeyView: NSView` inside the panel with `acceptsFirstResponder == true`, `isAccessibilityElement() == true`, `accessibilityRole() == .group`, and `accessibilityLabel() == "Highlights link hints"`. Call `panel.makeKeyAndOrderFront(nil)` followed by `panel.makeFirstResponder(keyView)` (never calling `NSApp.activate`).
  - Highlights remains the frontmost active macOS application (its title bar, selection, and yellow highlights never dim or flicker).
  - System-wide `kAXFocusedUIElementAttribute` now resolves to `keyView` (owned by `BobMacCapture`'s PID rather than `nil`), so Hammerspoon's `focused_pid_and_role` (`highlights_tab_keys.lua:232–372`) sees `pid ~= hpid` and stands down on `g`, `G`, `1–9`, and `\` automatically.
  - On `panel.orderOut(nil)`, key status returns seamlessly to Highlights' PDF container.

[The focus-ownership diagram](#figure-hint-key-focus) traces how exposing the proposed panel's focused view would let Hammerspoon see Bob Mac Capture as the owner and skip its fallback to Highlights.

<div id="figure-hint-key-focus">

```mermaid
---
title: "Who gets g while Highlights stays in front?"
accTitle: "Hammerspoon focus fallback and proposed link hint responder"
accDescr: "Missing system focus makes Hammerspoon check Highlights itself. If the proposed panel exposes its focused view, Hammerspoon instead sees Bob Mac Capture and yields g."
config:
  flowchart:
    rankSpacing: 24
    nodeSpacing: 26
    wrappingWidth: 245
---
flowchart TD
  OWN{{"`**System-wide focus?**`"}}
  FALL["`**Hammerspoon fallback**<br/>Read focus from Highlights`"]
  GRAB["`**Shortcut conflict**<br/>Hammerspoon can intercept g`"]
  VIEW["`**Proposed hint panel**<br/>Accessible view has focus`"]
  BOB["`**View owner**<br/>Bob Mac Capture`"]
  YIELD["`**Hammerspoon yields**<br/>g selects the G badge`"]
  OWN -->|"No focused element"| FALL
  OWN -.->|"Panel’s first responder"| VIEW
  FALL -->|"if Highlights owns focus"| GRAB
  VIEW -.->|"check the owner"| BOB
  BOB -.->|"outside Highlights"| YIELD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class OWN,FALL,VIEW,BOB focus
  class GRAB risk
  class YIELD outcome
  class VIEW,BOB,YIELD proposed
```

_An accessible first responder would let g select its badge while Highlights stays in front._

</div>

### Visual craft and silent Liquid Glass toasts

```text
    🧠 Skills & Skill Studio
    Install or write ┏━┓shared skills, test them with saved inputs …   (under neon-yellow highlight)
                     ┗S┛
    📅 Scheduled Routines
    Run ┏━┓recurring work on a schedule or trigger it through an API … (under neon-yellow highlight)
        ┗A┛
    📎 Artifacts & Feedback
    Find the ┏━┓files and documents agents produce. Preview supported …
             ┗D┛

                ╭───────────────────────────────────────────────╮
                │  ◫  Background tab · 5 web links · ⇥ fg · esc │
                ╰───────────────────────────────────────────────╯
```

1. **High-contrast mechanical keycap badges (designed for yellow highlighter ink):**
   - Geometry: `17.5 pt` height, `minWidth: 18 pt` (1 letter) / `25 pt` (2 letters), `4.5 pt` corner radius, `SF Mono` `11.5 pt` bold uppercase (`+0.5 pt` tracking), crisp `1 pt` inner border + `0.5 pt` outer white hairline (`rgba(255,255,255,0.45)`) + elevation shadow (`0 1.5px 4px rgba(0,0,0,0.34)`).
   - **Three semantic keycap palettes (all `> 13:1` text contrast and `> 11:1` body contrast against `#FFF55A` yellow highlight ink):**
     - **`f` external / vault link:** Deep Obsidian Espresso `#1C1917` fill, `1 pt` warm-gold rim `#E5A93C`, `#FFFDF8` text (`16.8:1` contrast); spent prefix dims to `#E5A93C`; subtle `rgba(229, 169, 60, 0.14)` rounded target wash.
     - **`f` internal PDF `GoTo`:** Deep Pine Teal `#0C2E2A` fill, `1 pt` mint-teal rim `#38B2AC`, `#F0FDFA` text (`14.4:1` contrast); spent prefix `#5EEAD4`; subtle `rgba(45, 212, 191, 0.12)` target wash.
     - **`F` background Chrome tab:** Deep Royal Cobalt `#0F2650` fill, `1 pt` sky-blue rim `#60A5FA`, `#F0F7FF` text (`14.9:1` contrast); spent prefix `#93C5FD`; subtle `rgba(59, 130, 246, 0.14)` target wash.
2. **Placement & 2D collision avoidance:**
   - Anchor each badge at the leading top-left corner of its link's first visible rect (`dx = -3 pt`, `dy = -3 pt`), clamped inside the scroll viewport with a `4 pt` margin so badges never spill onto Highlights' toolbar, tab bar, or sidebars.
   - Run a deterministic greedy 2D de-overlap pass (`minGap = 2 pt`) for tight citation clusters (`[60, 69, 73]`): nudge colliding badges horizontally/vertically into adjacent whitespace and draw a subtle `1 pt` leader tick when displaced by `> 5 pt`.
3. **Bottom Liquid Glass Mode Bar & Silent Background-Tab Toast:**
   - While hints are active, render a compact `NSGlassEffectView` capsule centered `14 pt` above the bottom edge of `AXScrollArea` (flipping to top-center only if the active single target sits beneath it):
     - `f`: `↗ Open link · 12 links · ⇥ bg · esc`
     - `F`: `◫ Background tab · 5 web links · ⇥ fg · esc`
     - When narrowed to 1 candidate (or on a 1-link page), display the sanitized destination preview (`docs.paperclip.ing/guides/day-to-day/artifacts` or `→ Page 16`).
   - **Silent `F` confirmation toast (`RefsGlassToastController`):**
     - Reuse `RefsGlassToastController` (`GlassPanelHost`, `.passThrough`, `canBecomeKey = false`, `ignoresMouseEvents = true`, zero sound, zero Notification Center entry), adding a `.backgroundTab` style (`plus.square.on.square` SF Symbol in sky-blue) and `.bottomCenter(in: scrollArea, inset: 16)` placement (`0.10 s` fade-in + `6 pt` rise, `1.5 s` hold, `0.30 s` fade-out; instant under Reduce Motion; opaque fallback under Reduce Transparency):
       - **Title:** `Opened in background` (or `Opened in background · 3` when multiple `F` tabs are queued within a `15 s` rolling burst window, replacing in place without flicker).
       - **Value:** Sanitized `host` + clean path (query string and credentials stripped, middle-truncated, e.g. `docs.paperclip.ing/guides/day-to-day/artifacts`).
       - **Detail:** Extracted link text from `PDFPage.selection(for: firstRect)?.string` when short and clean (e.g., `files and documents agents produce`), omitted when empty.
     - On `f` foreground open, no success toast is needed because the target app/page visibly opens; on empty viewport, show a quiet `1.2 s` glass toast (`No web links visible · press f for 14 internal links` when `F` filtered out internal links, or `No clickable links in view`).

### Dispatch semantics and Hardened Runtime entitlements

| Action & Target | Dispatch Implementation | Error / Edge Behavior |
| --- | --- | --- |
| **`f` on `http(s)://`, `obsidian://`, `mailto:`, `tel:`** | `NSWorkspace.shared.open(url)` (standard foreground activation, identical to a native click). | Quiet warning glass toast (`Couldn't open link`) if Launch Services rejects the URL. |
| **`f` on internal PDF `GoTo`** | If `targetPage != currentPage` and `org.hammerspoon.Hammerspoon` is running: open `hammerspoon://bob-highlights-page?path=<encoded>&page=<1-based-page>` so Hammerspoon scrolls, verifies landing, and records `⌃O` / `⌃I` back history. Otherwise (same-page anchor or Hammerspoon not running): set Highlights' vertical `AXScrollBar` directly to the normalized `(targetPage, dest.point.y)` offset. | Never fails silently; if AX scroll bar is unavailable, show warning glass toast (`Couldn't jump to page N`). |
| **`f` on valid local `GoToR`** | Open resolved `.pdf` file URL in Highlights (`NSWorkspace.shared.open([fileURL], withApplicationAt: highlightsAppURL, configuration: .init())`). | Filtered out at scan time if target file is missing. |
| **`F` on `http(s)://` (Chrome running with normal window)** | Check `NSRunningApplication.runningApplications(withBundleIdentifier: "com.google.Chrome")` first. Execute `/usr/bin/osascript` via `Process` passing `[url.absoluteString]` as **`argv`** (never string interpolation!): find the first `window` whose `mode is "normal"`, record `savedIndex = active tab index`, `make new tab at end of tabs of targetWin with properties {URL:targetURL}`, restore `active tab index` to `savedIndex`, and return `"OK:" & (id of newTab)`. Show `.backgroundTab` glass toast only after `"OK:<id>"` receipt (`1.5 s` timeout). | If TCC denies Apple Events (`-1743`), show silent amber glass toast: `"Allow Chrome control in System Settings › Privacy & Security › Automation"`. |
| **`F` when Chrome has no normal window or is not running** | Open URL via `NSWorkspace.shared.open([url], withApplicationAt: chromeAppURL, configuration: nonActivatingConfig)` (`activates = false`) — falling back to default browser with `activates = false` if Chrome is not installed — and show honest glass toast `"Opened in Chrome"` (never claiming `"Opened in background"` if a cold launch had to create a window). | Never drops the user's chosen link; never silently switches apps back over a user `⌘Tab`. |

#### Hardened Runtime packaging

- Add `Resources/BobMacCapture.entitlements` (for `BobMacCapture`):
  ```xml
  <?xml version="1.0" encoding="UTF-8"?>
  <!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
  <plist version="1.0">
  <dict>
    <key>com.apple.security.automation.apple-events</key>
    <true/>
  </dict>
  </plist>
  ```
- Update `Scripts/bundle.sh` (`codesign --options runtime --entitlements "${package_root}/Resources/BobMacCapture.entitlements"`) for both binary and bundle signing steps.
- Add `NSAppleEventsUsageDescription` (`"Bob Mac Capture opens background reading tabs in Google Chrome when you use Shift+F link hints in Highlights."`) to `Resources/Info.plist`.

### System ownership and phased build plan

| Component | Repository & Module | Responsibility |
| --- | --- | --- |
| `HighlightsLinkHints.swift` | `bob-mac-capture` (`Sources/RefsCore/`) | Pure, OS-independent hint generator (`sadfjklewcmpgh`), `cropBox` + `0°/90°/180°/270°` projection math, viewport clipping, wrapped-link coalescing, scheme/target filter, reading-order sort, 2D badge collision solver, session state machine, burst-toast model. **100% tested on Linux via `just portable-check`.** |
| `HighlightsLinkHintsReader.swift` | `bob-mac-capture` (`Sources/BobMacCapture/Refs/`) | Serial-queue AX viewport & focus-guard reader + `(path, size, mtime)` `PDFDocument` LRU cache + commit-time freshness revalidator. |
| `HighlightsLinkHintsKeyMonitor.swift` | `bob-mac-capture` (`Sources/BobMacCapture/Refs/`) | Highlights-frontmost `.tailAppendEventTap` `CGEventTap` for bare `f` / `Shift+F` with timeout auto-reenable. |
| `HighlightsLinkHintsPanel.swift` | `bob-mac-capture` (`Sources/BobMacCapture/Refs/`) | Non-activating key `NSPanel`, `HighlightsHintKeyView` Accessibility first responder, SwiftUI dark keycap badges, link washes, and Liquid Glass mode capsule. |
| `HighlightsLinkHintsDispatcher.swift` | `bob-mac-capture` (`Sources/BobMacCapture/Refs/`) | Foreground `NSWorkspace` open, `bob-highlights-page` / `AXScrollBar` internal `GoTo` jump, `osascript` `argv` inactive Chrome tab creation, and `RefsGlassToastController` integration. |
| Packaging, Settings & Docs | `bob-mac-capture` (`Resources/`, `Scripts/bundle.sh`, `SettingsView.swift`, `docs/`) | Hardened Runtime `apple-events` entitlement, `Settings › References` toggle (`Link hints in Highlights (f / F)`), and updates to `docs/keyboard.md`, `docs/refs.md`, and `docs/permissions.md`. |
| `bob-cli` / `chezmoi` | **No changes required** | Zero `bob-cli` edits; zero `chezmoi` edits. |

#### Phased execution order

For `research.9o.plan`:

1. **Phase 0 — 15-Minute Mac Verification Spike (before full UI plumbing):**
   - Run a small read-only check on the Mac (macOS 26.5, Highlights 2026.1.2 on `paperclip_readme.pdf` Page 5, Chrome 159, Hammerspoon active):
     1. Confirm `HighlightsHintKeyView` as `firstResponder` inside a `.nonactivatingPanel` causes Hammerspoon's `focused_pid_and_role` to report `BobMacCapture`'s PID (`g` selects a `[G]` hint without arming `gg`).
     2. Confirm `osascript` `on run argv` over Chrome's first `normal` window appends an inactive tab, preserves `active tab index` on vertical tabs, causes zero Chrome activation or Space switch across 10 consecutive opens, and returns `"OK:<tabId>"`. (Only if Chrome 159 exhibits an unfixable focus/Space activation bug under Apple Events, swap the `F` transport module to `cdx`'s minimal MV3 native-messaging extension.)
2. **Phase 1 — Pure `RefsCore` Engine & Linux Unit Suite:**
   - Land `HighlightsLinkHints.swift` and exhaustive unit tests (all hint sizes `1…210`, `0°/90°/180°/270°` crop/rotation projection, multi-line wrap merging, dense `[60, 69, 73]` collision nudging, `Tab` mode flip, `Backspace` peel, `Esc`/`q`/`Ctrl+[` parity, burst-toast coalescing); verify with `just portable-check`.
3. **Phase 2 — `BobMacCapture` Entitlements, Reader, Tap, Overlay, Dispatcher, & Docs:**
   - Land `BobMacCapture.entitlements`, `Info.plist`, `bundle.sh`, reader, event tap, key panel, dispatcher, `RefsGlassToastController` `.backgroundTab` placement, `AppDelegate` lifecycle wiring, `SettingsView` toggle, and `docs/{keyboard,refs,permissions}.md` (`just docs-check`).
4. **Phase 3 — Mac Scratch Compile, CI Gate, & Live Acceptance:**
   - Scratch-compile on Mac (`bundle.sh` + `just typecheck-tests`), run `Scripts/macos-ci-check`, watch exact-SHA macOS GitHub Actions to green, and verify the acceptance matrix on `paperclip_readme.pdf` Page 5 (links under neon-yellow highlights, Search bar & `AXWebArea` Notes comment typing safety, two-page spread, multi-monitor coordinates, `⌃O` return after `f` on `GoTo`, and burst `F` background tabs).

---

## Open questions and recommended defaults

Every open design choice carries an explicit recommended default so `research.9o.plan` can proceed without blocking:

1. **Scope of `f` vs. `F` ([Adjustment R1](#justified-requirement-adjustments)):** Should `f` hint all openable visible links (HTTP/HTTPS, `obsidian://`, `mailto:`, `tel:`, and internal PDF `GoTo` jumps) while `F` hints strictly `http`/`https` web links?
   - **Recommended default:** **Yes** — mode-aware filtering (`f` = all valid links with teal keycaps for internal jumps; `F` = HTTP/HTTPS only).
2. **Single-link viewport behavior (Adjustment R2):** When only one eligible link is visible, should `f` / `F` still show the `[S]` badge + URL preview rather than firing immediately?
   - **Recommended default:** **Yes** — always show the badge (confirmable with `S` or `Return`) so a stray bare `f` never launches a browser unexpectedly.
3. **Chrome active-tab preservation on `F` (Adjustment R3):** Should `F` restore Chrome's `active tab index` so background tabs queue at the end of the frontmost `normal` Chrome window without switching Chrome's currently selected tab?
   - **Recommended default:** **Yes** — preserve Chrome's active tab index.
4. **Cold / windowless Chrome behavior on `F`:** When Chrome is quit or has no open normal window, should `F` open the link via non-activating `NSWorkspace` (`Opened in Chrome` toast) or refuse with `"Open a Chrome window to use ⇧F"`?
   - **Recommended default:** **Open via non-activating `NSWorkspace` with an honest `"Opened in Chrome"` toast** so a deliberate 2-key gesture never drops the user's link.
5. **Cross-page internal `GoTo` transport (Adjustment R4):** Should cross-page `GoTo` hints delegate to `hammerspoon://bob-highlights-page` when Hammerspoon is running (for `⌃O` back-jump history) and fall back to direct `AXScrollBar` positioning otherwise?
   - **Recommended default:** **Yes** — preserve `⌃O` jump history automatically while keeping zero hard runtime dependency on Hammerspoon.

---

## Governing decisions provenance and sources

### Task context

- **Task:** `~/bob/bob.md#^high-link-hints` — *"Add support for link hints to the Highlights app!"* (`f` triggers Obsidian `<ctrl-l>`-style link hints; `F` opens the chosen link in a background Google Chrome tab without focusing Chrome, confirmed by a silent toast).
- **Consolidated research report** · Lead researcher · 2026-12-18

### Governing architecture decisions consulted

- `decisions:mac-capture-is-a-thin-client` — `bob-cli` owns capture grammar and vault mutations; `BobMacCapture` owns macOS presentation, global hotkeys, and companion UI. Reading live PDF link annotations and AX frames in `BobMacCapture` touches neither capture syntax nor vault notes.
- `decisions:q-and-ctrl-bracket-mirror-esc` — Every Bob overlay that `Esc` dismisses also closes on `q` and `Ctrl+[` through the same path, and `q` is never allocated as a hint badge.
- `decisions:open-pdf-writes-are-coordinated` — Link-hint PDF inspection is strictly read-only, invalidates cached `PDFDocument` entries on `(path, fileSize, mtime)` changes after coordinated reloads, and never synthesizes fake mouse clicks into Highlights.
- `decisions:code-copy-reads-render-time-catalog` — Explains why `bob ref code` / `bob ref links` remain the render-time catalog for whole-reference copy (`⌘L`), whereas live viewport link hints require rendered PDF annotation rectangles.

### Provenance and verification

- **Independent reports consolidated (filed alongside this report in `202612/highlights_link_hints/`):**
  - `highlights_link_hints__cdx.md` (`research.9o.cdx`, `file:explicit:9af3d102f991e85dd19d481e`) — Contributed the `bob ref links paperclip_readme` Page 5 zero-link discovery, live `AXLink` `noValue` / offscreen-frame measurements, `16/16` synthetic rotation×zoom transform checks, Chrome `normal`-window / URL-hygiene / stale-generation revalidation rules, high-contrast dark keycap analysis over yellow ink, and the headless Chrome MV3 native-messaging benchmark (`29.9 ms`).
  - `highlights_link_hints__grk.md` (`research.9o.grk`, `file:explicit:82b1d5622b5ad5c5b7140d5e`) — Contributed the yellow-highlighter vs. amber-badge contrast critique, `⌃O` page-jump history preservation requirement, scheme/dead-link analysis against `link_gate.rs` and `-50` Launch Services dialogs, and Chrome Extension operational-cost critique.
  - `highlights_link_hints__gem.md` (`research.9o.gem`, `file:explicit:16709d2a4103fba53d468a8a`) — Contributed the 1,002-PDF / 46,471-link `~/bob/lib/` census, side-by-side live `AXLink` vs. `PDFKit` accuracy (`0.00 pt`) and latency (`~3.4 ms`) measurements, `BobMacCapture` ownership design reusing `RefsGlassToastController` and non-activating `NSPanel`, `AXWebArea` right-sidebar focus discovery, and the Hardened Runtime `com.apple.security.automation.apple-events` codesigning requirement.
- **Lead-researcher primary verification:**
  - Inspected `~/bob/bob.md:64–72` (`^high-link-hints`) and `:366` (`^re-design-hammerspoon-dep`), extracted `~/bob/vid/20261217_194448.mp4` WebVTT (`FF` at `0.827–3.203 s`) and high-resolution frames, and dumped `~/bob/lib/blogs/paperclip_readme.pdf` Page 5 `/Annots` (`43 0 R`–`47 0 R` `/Link` under `1482 0 R`–`1483 0 R` `/Highlight` `/C [ 1 1 .5 ]`) plus `.bob/ref-sources/blogs/paperclip_readme--d445675ead71/source.md:144–150` (proving why raw HTML `<a>` cells missed `bob ref links`).
  - Audited `bob-mac-capture` (`25a0677a`: `GlassPanelHost.swift`, `Refs/RefsCopyHUD.swift`, `Refs/RefsPanel.swift`, `Refs/RefsInspectorLoader.swift`, `Refs/AXHighlightsTabsReader.swift`, `HighlightsTakeover.swift`, `HighlightsSaveKeyMonitor.swift`, `CaptureKeycap.swift`, `AccessibilityTrust.swift`, `Scripts/bundle.sh`, `Resources/Info.plist`), `chezmoi` (`33012325`: `README.md:363–440`, `home/dot_hammerspoon/{highlights_tab_keys.lua,highlights_pages.lua,highlights_tabs.lua}` — catching the `AXFocusedUIElement == nil` app-level fallback at `highlights_tab_keys.lua:257–269` and `page_request_step` behavior at `highlights_pages.lua:235–263`), `bob-cli` (`e4fcad51`: `src/native/highlights_ref/link_gate.rs`), `bob-plugins` (`7e6e494b`), `~/bob/.obsidian/plugins/mrj-jump-to-link/{main.js,styles.css}`, `research:202611/highlights_annotation_page_jump/highlights_annotation_page_jump.md`, and `research:202612/ref_pdf_local_links/ref_pdf_local_links.md`.
