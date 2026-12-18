# Link Hints (`f` / `F`) for the Highlights PDF Reader

> **Task:** `^high-link-hints` (`~/bob/bob.md`) — Add Vimium / Obsidian `<ctrl-l>`-style link hints to Highlights (`f` to open/follow, `F` to open in a background Google Chrome tab without stealing focus, with a silent toast).
> **Researcher:** `gem` · **Date:** 2026-12-18

## Bottom Line

**Build it — in `BobMacCapture` (Swift / AppKit / SwiftUI / PDFKit), using a Hybrid Accessibility-Viewport + PDFKit-Annotations engine.**

It is a high-value, low-friction feature that directly fixes a real reading interruption shown in Bryan's screen recording (`vid/20261217_194448.mp4`). Five empirical findings from live read-only probes on Bryan's Mac (macOS 26.5, Highlights 2026.1.2, Chrome 159) and a full census of all **1,002 PDFs (13,573 pages, 46,471 link annotations)** in `~/bob/lib/` determine the design:

1. **AX-only link discovery is broken in Highlights/PDFKit.** On the live open PDF (`paperclip_value.pdf`), Apple's PDFKit Accessibility tree missed **7 of 29 links** on Page 1 (including its GitHub URL), returned `AXFrame = nil` on Page 8 and Page 10, and returned **untransformed raw PDF coordinates** instead of screen coordinates on Page 10.
2. **Hybrid AX-Viewport + PDFKit-Annotations is exact (0.00 pt error) and instant (~3–5 ms).** Reading `AXDocument`, `AXScrollArea.AXFrame`, and visible `AXPage.AXFrame` via Accessibility (~2.4 ms) and projecting `PDFDocument(url:)` `Link` annotations through each page's `cropBox` and `rotation` (~1 ms warm) matched live `AXLink` screen coordinates to **0.00 pt** across every valid link, works underneath Highlights' yellow highlight annotations, works on untagged and non-Bob PDFs, and requires **zero `bob-cli` changes**.
3. **A non-activating key `NSPanel` overlay solves Hammerspoon coexistence for free.** The Obsidian/Vimium hint alphabet (`sadfjklewcmpgh`) contains `g`, which Hammerspoon's `highlights_tab_keys.lua` intercepts for `gg`. Making `BobMacCapture`'s transparent hint overlay a non-activating key `NSPanel` (`canBecomeKey = true`, never calling `NSApp.activate`) sets `AXFocusedUIElement`'s PID to `BobMacCapture`, causing Hammerspoon's `make_can_arm()` (`pid ~= hpid`) to stand down automatically while Highlights stays frontmost with zero flicker.
4. **Background Chrome tabs (`F`) require Chrome AppleScript + Hardened Runtime entitlement.** macOS `open -g` / `NSWorkspace.OpenConfiguration(activates: false)` does not reliably prevent Google Chrome from pulling focus on `GURL` opens. Chrome's `scripting.sdef` supports `make new tab` without activating and restoring `active tab index` for true background queueing — and because `Bob Mac Capture.app` is signed with Hardened Runtime (`flags=0x10000(runtime)` under stable identity `Bob Mac Capture Local`), we must add `com.apple.security.automation.apple-events` and `NSAppleEventsUsageDescription`.
5. **Beautiful, silent feedback already exists in `BobMacCapture`.** Reusing `RefsGlassToastController` (`NSGlassEffectView`, `.nonactivatingPanel`, `ignoresMouseEvents = true`, zero sound) gives macOS 26 Liquid Glass confirmation toasts anchored to the bottom of the PDF viewport, paired with mode-coded Retina SwiftUI hint badges (amber for `f` external, soft teal for `f` internal PDF jumps, sky-cobalt for `F` background tabs).

---

## Critique of the Plan

### Is This a Good Idea?

**Yes — unequivocally.** In `vid/20261217_194448.mp4`, Bryan is reading `paperclip_readme.pdf` (Page 5 of 17) with five underlined web links visible (three of them underneath yellow highlights). He reflexively presses `F` twice expecting Vimium-style link hints; nothing happens, forcing him to reach for the mouse, click *files and documents agents produce*, and get yanked out of Highlights into Chrome.

The vault census confirms this is a daily-driver workflow, not an edge case:

- **986 of 1,002 PDFs (98.4%)** in `~/bob/lib/` contain clickable `Link` annotations (**46,471** total across **8,000** pages).
- **436 PDFs / 1,503 pages** contain **8,653** openable `http`/`https` web links — and **91.0% of those pages (1,368 of 1,503)** have **≤ 14 web links**, meaning a single home-row letter (`F` → `s`) opens a background tab in two keystrokes.
- **35,680 links (76.8%)** are internal PDF `GoTo` links (Table of Contents entries, section cross-references, citations, and Bob's own `↩ p. N` return links), plus **808** `obsidian://` deep links back into the vault.
- **Complements `⌘L` (Bob Refs Copy Card link picker) without duplicating it:** `⌘L` is a document-wide catalog browser for searching, previewing, and copying URLs or Markdown links (and only works for Bob references with preserved `source.md` + `links.json`). `f`/`F` is spatial, viewport-scoped, instant navigation that works on **every** PDF open in Highlights — including external papers, books, and internal cross-references.

### Five Real Risks a Naive Implementation Would Hit

| Risk | Ground-Truth Evidence | Mitigation in Recommended Design |
|---|---|---|
| **AX-only discovery drops links & corrupts coordinates** | Live probe on `paperclip_value.pdf` (Highlights 2026.1.2, macOS 26.5): Page 1 AX found 22 vs PDFKit 29 (dropped GitHub URL + 6 TOC links); Page 8 `AXFrame = nil`; Page 10 returned raw PDF coords `(86.1, 284.0, 76.4×11.6)` instead of screen `(307.7, 9048.1, 119.3×18.1)`. | Use AX **only** for `AXDocument`, `AXScrollArea.AXFrame`, and visible `AXPage.AXFrame`. Extract every link and rect from `PDFKit`. |
| **Bare `f`/`F` hijacking text input** | Highlights has Search (`AXSearchField`), a right-hand WKWebView Notes pane (`AXWebArea`), sticky-note popovers, and save sheets (`AXSheet`). Live probe showed idle reading focus is `AXGroup:AXSharedDocumentContainer` (`valueSettable=false`). | Strict two-layer focus guard: require Highlights PID + reject `AXTextField`/`AXTextArea`/`AXComboBox`/`AXWebArea` (or ancestor `AXWebArea`/`AXSheet`/`AXPopover`) + reject `AXValue` settable. |
| **Dual event-tap collision with Hammerspoon** | `highlights_tab_keys.lua` intercepts `g`, `G`, `1–9`, `\` while Highlights is focused; `g` is inside `sadfjklewcmpgh`. | Show hint badges inside a **non-activating key `NSPanel`**. Focus PID becomes `BobMacCapture`, so Hammerspoon's `make_can_arm()` (`pid ~= hpid`) yields automatically. |
| **`open -g` steals focus to Chrome; Hardened Runtime blocks Apple Events** | Chrome's LaunchServices `GURL` handler can still activate Chrome. Meanwhile `codesign -dvv` showed `Bob Mac Capture.app` runs with `--options runtime` and no `apple-events` entitlement yet. | Use Chrome AppleScript (`make new tab` + restore `active tab index`) when Chrome is running, add `com.apple.security.automation.apple-events` + `NSAppleEventsUsageDescription`, and handle `-1743` denial with an actionable toast. |
| **Wrapped links, broken links, and dense citation clusters** | Census found **934** wrapped multi-line link continuations, **1,284** schemeless relative `.md` links (e.g. `foo__cdx.md`), bogus `file:line` autolinks, and pages with up to **59** links (12.3 pt apart in `[60, 69, 73]`). | Coalesce adjacent wrapped segments into one hint; filter broken/unallowlisted schemes; run a 2D badge de-overlapping pass so dense badges never stack invisibly. |

---

## Empirical Evidence (Live Mac & Vault Census)

### 1. Live Highlights Accessibility vs. PDFKit Verification

Strictly read-only Swift probes run against live Highlights `2026.1.2` on macOS `26.5` (`paperclip_value.pdf`, 20 pages, zoomed to `scaleX = scaleY = 1.5613`):

- **Window & Viewport Geometry (`2.4 ms`):**
  - `AXDocument`: `file:///Users/bbugyi/bob/lib/chat/paperclip_value.pdf`
  - `AXScrollArea`: `(167.0, 118.0, 968.0 × 782.0)` (exact visible PDF clip viewport)
  - `AXSharedDocumentContainer`: 20 `AXPage` children, each exposing `AXPageIndex` (0-based) and exact live `AXFrame`
  - `AXFocusedUIElement` during PDF reading: `AXGroup:AXSharedDocumentContainer`, `AXValue` settable = `false`
- **Coordinate Projection Accuracy (`0.00 pt` error):**
  Mapping PDFKit's `annotation.bounds` through `AXPage.AXFrame` and `page.bounds(for: .cropBox)` produced exact matches to two decimal places on every link where AX reported valid screen frames (Page 1 `PDF[00]..[07]`, e.g., `(268.80, -2125.12, 126.50 × 18.27)` vs AX `(268.80, -2125.12, 126.50 × 18.27)`).
- **Highlights Menu Shortcuts Audit:**
  No bare `f` or `Shift+F` binding exists anywhere in Highlights' menu bar (`⌘F` Find, `⌥⌘F` Find & Replace, `⌃⌘F` Full Screen, `⌃Fn+F` Fill; annotation tools all require modifiers). Pressing `FF` in `vid/20261217_194448.mp4` was a complete no-op.
- **PDFKit Load & Annotation Read Latency (warm process on Mac):**
  Even on the 5 largest PDFs in `~/bob/lib/` (`3.9–19.6 MB`, up to 64 pages), `PDFDocument(url:)` opened in **0.7–10.3 ms** (`1.8 ms` for `19.6 MB` `netclode.pdf`) and `page.annotations` took **0.67–1.13 ms**. First-ever PDFKit framework initialization costs ~150 ms once per app launch and can be prewarmed off the main thread.

### 2. Full Vault PDF Link Census (`~/bob/lib/`, 1,002 PDFs)

| Metric | Count | Design Implication |
|---|---:|---|
| PDFs scanned / readable / locked | 1,002 / 1,002 / 0 | PDFKit reads 100% of the library cleanly |
| PDFs with ≥ 1 `Link` annotation | 986 (98.4%) | Feature applies to virtually every reading session |
| Total pages / pages with links | 13,573 / 8,000 | — |
| Pages with `/Rotate != 0` or `cropBox != mediaBox` | 0 / 0 | Still implement `page.transform(for: .cropBox)` for external PDFs |
| Total `Link` annotations | 46,471 | — |
| — Internal PDF `GoTo` (`PDFActionGoTo` / `PDFDestination`) | 35,680 (76.8%) | Supporting `GoTo` in `f` unlocks TOC, citations, and `↩ p. N` return links |
| — Web `https://` + `http://` | 8,463 + 190 = 8,653 (18.6%) | Primary target of both `f` and `F` |
| — App deep links (`obsidian://`, `mailto:`, `tel:`) | 808 + 18 + 5 = 831 (1.8%) | Eligible in `f` (opens Obsidian/Mail), excluded from `F` |
| — Remote PDF `GoToR` | 13 (0.03%) | Eligible in `f` when target file exists, excluded from `F` |
| — Broken / unopenable (`<none>` relative `.md`, opaque `file:line`) | 1,284 + 10 = 1,294 (2.8%) | Filter out so dead hints never clutter the page |
| Wrapped multi-line URI continuations | 934 | Must coalesce adjacent line rects into one hint |
| Pages with > 14 links (all / web-only) | 851 / 135 (of 1,503 web pages) | 14-letter alphabet handles 91% of web pages in 1 keypress; 2-letter capacity (196) easily covers max 59 |

### 3. Reference Behavior: Obsidian `<ctrl-l>` (`mrj-jump-to-link`)

Bryan runs `mrj-jump-to-link` in `~/bob/.obsidian/plugins/mrj-jump-to-link/` with default settings (no `data.json`):

- **Alphabet:** `sadfjklewcmpgh` (14 home-row-first letters, matching Vimium).
- **Prefix-free variable-length coding:** `prefixCount = ceil((N - 14) / 13)` letters from the front become 2-letter prefixes; remaining `14 - prefixCount` stay 1-letter hints (`N ≤ 14` → all 1-letter; `N = 59` → 4 prefixes × 14 = 56 two-letter + 10 one-letter = 66 slots).
- **Visual cue:** Bold uppercase dark text on a warm gold-amber gradient pill (`#FFBA85` → `#FFBA42`, `#E39D23` border), anchored top-left of each link; once the first letter of a 2-letter hint is typed, non-matching hints disappear and the matched first letter dims.
- **Note on `q`:** `q` is **not** in `sadfjklewcmpgh`, so binding `q` alongside `Esc` and `Ctrl+[` to cancel hints complies cleanly with `decisions:q-and-ctrl-bracket-mirror-esc`.

---

## Architectural Comparison

### 1. Where Should This Feature Live?

| Dimension | Option A: `BobMacCapture` (Recommended) | Option B: Hammerspoon (`chezmoi`) | Option C: Hybrid (HS tap + helper CLI) |
|---|---|---|---|
| **PDFKit access** | Native in-process `import PDFKit` (already imported in `RefsInspectorLoader.swift`), cached LRU, **~3–5 ms** | None in Lua — must spawn a Swift/Rust/mutool subprocess on every `f`/`F` | Subprocess IPC latency + extra binary to build, sign, and keep in sync |
| **Visual polish & toast** | Native SwiftUI + macOS 26 **Liquid Glass** (`NSGlassEffectView`), reuses `RefsGlassToastController`, Reduce Motion/Transparency, Dark PDF legibility, VoiceOver | `hs.canvas` manual primitives + harsh `hs.alert`; no Liquid Glass or SwiftUI typography | Split state between Lua event tap and external renderer |
| **Hammerspoon tap harmony** | Non-activating key `NSPanel` makes Hammerspoon's `make_can_arm()` auto-yield on `g`/`1–9`/`\` — zero changes in `chezmoi` | Same single tap as `gg`/`G`/`⌃O` (simplest trigger sharing) | Two-process state synchronization hazards |
| **Internal `GoTo` + `⌃O` history** | Direct AX scroll lands at exact `(page, dest.point.y)`; can optionally notify Hammerspoon or native `AXPress` for back history | Direct push onto Hammerspoon's `runtime.history.back` | Requires IPC back to Hammerspoon |
| **Permissions & signing** | Already stably signed (`Bob Mac Capture Local`) with Accessibility; needs one `apple-events` entitlement + `NSAppleEventsUsageDescription` | Already has Accessibility + `NSAppleEventsUsageDescription` | Needs permissions on both processes |
| **Strategic alignment** | Matches `BobMacCapture` owning Highlights `⌘O/⌘T/⌘Y/⌘B/⌘L/⌃↩/⌘S` and advances `^re-design-hammerspoon-dep` | Deepens Hammerspoon UI dependency | Adds complexity across 2–3 repos |
| **Testing** | Pure logic in `RefsCore` runs on Linux (`just portable-check`); macOS CI compiles & tests `BobMacCapture` | Pure Lua `busted` specs on Linux | Split test suites across repos |

**Verdict:** **Option A (`BobMacCapture`) wins decisively.** Hammerspoon's lack of native `PDFKit` and Liquid Glass SwiftUI would force either broken AX-only link detection or an awkward helper binary plus dated `hs.canvas`/`hs.alert` chrome. `BobMacCapture` already owns every other Highlights companion integration and already ships the exact silent Liquid Glass toast component (`RefsGlassToastController`) this feature calls for.

### 2. Why Not `bob ref links` (Render-Time Catalog)?

Per `decisions:code-copy-reads-render-time-catalog`, code copy must read `bob`'s render-time catalog because PDF text extraction mangles indentation and tabs. Link hints have the **opposite** requirement:

- Link hints need **exact rendered bounding rectangles** on the visible PDF page, which `links.json` does not store.
- Link hints must work on **all PDFs open in Highlights** — including arXiv papers, books, legacy PDFs without preserved `source.md`, PDFs outside `~/bob/lib/`, and **35,680 internal `GoTo` links** that `bob ref links` does not catalog.
- Reading PDF annotations + AX frames directly in `BobMacCapture` fully respects `decisions:mac-capture-is-a-thin-client`: it touches neither vault notes nor capture grammar and leaves `bob-cli` untouched. Per `decisions:open-pdf-writes-are-coordinated`, `PDFDocument(url:)` is strictly read-only and keys its in-memory cache on `(path, fileSize, mtime)` so coordinated PDF reloads immediately pick up updated links.

---

## Justified Requirement Adjustments

Calling out every deliberate adjustment to the initial task notes in `~/bob/bob.md`:

1. **A1 — Mode-aware link filtering (`f` = all valid links; `F` = `http`/`https` web links only).**
   - *Why:* 76.8% of vault PDF links are internal `GoTo` jumps and 1.8% are `obsidian://`/app links. Opening those in a "background Google Chrome tab" is nonsensical. Filtering `F` to `http`/`https` web links cuts hint density dramatically (e.g., `paperclip_value.pdf` p. 1 drops from 29 hints to 1; `from_agent_behaviour...pdf` p. 2 drops from 59 to 0 with a helpful silent toast: *"No web links visible · Press f for 59 internal links"*). Meanwhile, keeping `GoTo` and `obsidian://` in `f` makes TOC and `↩ p. N` return-link navigation effortless. Unresolvable relative `.md` links and malformed `file:line` annotations are filtered out of both modes.
2. **A2 — Do NOT auto-jump when only 1 link is visible (off by default, optional toggle).**
   - *Why:* `mrj-jump-to-link` defaults to `jumpToLinkIfOneLinkOnly: true`, which is safe behind a 2-key chord (`<ctrl-l>`). In Highlights, `f` and `F` are bare single keys: an accidental tap — or invoking `f` hoping to click an unlinked text URL when a tiny footer/return link sits off in the corner — would unexpectedly yank focus to Chrome or jump pages without showing what fired. Always showing the 1 badge (and allowing either `S` or `Return` to confirm it, with the URL/target previewed in the bottom pill) takes ~120 ms and prevents misfires.
3. **A3 — Coalesce multi-line wrapped link annotations into one hint.**
   - *Why:* Pandoc/LaTeX and Chrome emit separate `/Subtype /Link` annotations per wrapped line (934 instances in the vault, plus wrapped `GoTo` links like `paperclip_value.pdf` p. 2 `"private tasks and"` + `"projects with audited break-glassᵉ"`). Showing two hint badges for one visual link is confusing; coalescing adjacent annotations with identical targets into one logical hint highlights *all* line rects while anchoring a single badge at the first visible segment.
4. **A4 — Restore Chrome's `active tab index` on `F` (true background tab) + live burst counter on the toast.**
   - *Why:* Chrome's AppleScript `make new tab` activates the new tab inside Chrome's background window unless `active tab index` is saved and restored. Restoring it matches Vimium's `F` behavior — Bryan's active Chrome tab stays untouched while queued PDF links line up in reading order at the end of his tab strip. Rapidly pressing `F` on several links updates the same silent toast in place (`Opened in background · 3`) instead of stacking or flickering.
5. **A5 — Add `Tab` live mode flip (`f ↔ F`), `Backspace` prefix peel, and `q` / `Ctrl+[` / `Esc` parity.**
   - *Why:* `Tab` is outside the hint alphabet and lets you switch foreground ↔ background mid-hint without re-triggering if you pressed the wrong case. `Backspace` peels a mistyped first letter on dense 2-letter pages. `Esc`, `q`, and `Ctrl+[` all dismiss immediately per `decisions:q-and-ctrl-bracket-mirror-esc`.
6. **A6 — Settings › References toggle (on by default) & graceful permission states.**
   - *Why:* Matches every other Highlights integration in `BobMacCapture` (`Command-T`, `Command-Y`, `Command-B`, `Command-L`, `Control-Return`, `Command-S` scan). If Accessibility is untrusted, do not prompt from a bare `f`; if Chrome Automation is denied (`-1743`), show a clear silent amber toast pointing to *System Settings › Privacy & Security › Automation*.

---

## Visual & Interaction Design

### Session Flow

```mermaid
---
title: "How does a link-hint session trigger, narrow, and finish?"
accTitle: "Link-hint interaction and key routing flow"
accDescr: "Bare f or Shift+F passes a focus guard, projects visible PDFKit links, and shows an overlay. Hint keys narrow or match; Tab switches mode; Esc, q, Ctrl+[, click, or scroll dismiss."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 18
    wrappingWidth: 200
---
flowchart TD
  KEY["`**Press f or F**<br/>Highlights frontmost`"]
  GUARD{{"`**PDF focused?**`"}}
  PASS["`**Pass through**<br/>Search / Notes edit`"]
  FIND["`**Project visible links**<br/>f: all · F: http/https`"]
  ANY{{"`**Links > 0?**`"}}
  EMPTY["`**Silent Toast**<br/>No links visible`"]
  SHOW["`**Hint Overlay**<br/>amber · teal · blue`"]
  INPUT{{"`**Next key?**`"}}
  NARROW["`**Narrow prefix**<br/>dim 1st · Bksp peels`"]
  CANCEL["`**Dismiss**<br/>Esc / q / Ctrl-[ / click`"]
  DISPATCH["`**Flash and Dispatch**<br/>open / jump · F toast`"]

  KEY --> GUARD
  GUARD -->|No| PASS
  GUARD -->|Yes| FIND
  FIND --> ANY
  ANY -->|No| EMPTY
  ANY -->|Yes| SHOW
  SHOW --> INPUT
  INPUT -->|prefix| NARROW
  NARROW --> INPUT
  INPUT -->|"Tab f/F"| FIND
  INPUT -->|cancel| CANCEL
  INPUT ==>|match| DISPATCH

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class KEY,FIND,SHOW,NARROW focus
  class GUARD,ANY,INPUT decision
  class PASS,EMPTY,CANCEL,DISPATCH outcome
```

*Figure 1 (rendered and verified at 755.7 × 804 px, 86.4% PDF fit scale via Mermaid CLI 12.0.0): A guarded trigger verifies Highlights PDF focus, projects visible PDFKit links into prefix-free badges, and dispatches foreground opens, internal PDF jumps, or background Chrome tabs with a silent Liquid Glass toast.*

### Visual Language & Craft

The overlay aligns strictly to Highlights' PDF `AXScrollArea` (converted once from Quartz top-left global coordinates to AppKit bottom-left coordinates using `NSScreen.screens[0].frame.height` so multi-monitor setups stay exact):

1. **Link Target Halos:**
   - Every visible eligible link receives a delicate rounded wash (`cornerRadius: 3 pt`) over all of its line rects so wrapped links read as one unified target:
     - `f` external web/app: warm amber tint (`rgba(245, 166, 35, 0.13)`) with subtle bottom/border accent (`rgba(217, 130, 11, 0.35)`).
     - `f` internal `GoTo`: soft teal-mint tint (`rgba(20, 148, 130, 0.11)`), instantly separating in-PDF jumps from browser-switching links.
     - `F` background tab: crisp cobalt-blue tint (`rgba(59, 130, 246, 0.13)`).
2. **Hint Badges (Retina Keycap Pills):**
   - Compact `17 pt`-tall rounded pills (`cornerRadius: 4.5 pt`, `SF Mono` `11 pt` bold uppercase, `+0.5 pt` tracking, subtle `0 1.5px 4px rgba(0,0,0,0.22)` elevation shadow so pills pop cleanly on both light and Highlights' dark/sepia PDF backgrounds):
     - **`f` external:** Warm Obsidian/Vimium gold gradient (`#FFD37A` → `#F5B038`, `#B8750B` 1 pt border, `#1C1400` ink).
     - **`f` internal `GoTo`:** Soft mint-sage pill (`#E6F4F1` → `#C8EAE2`, `#2A7F6E` 1 pt border, `#0F3D34` ink).
     - **`F` background Chrome tab:** Sky-cobalt gradient (`#DCEEFF` → `#A8D4FF`, `#2563EB` 1 pt border, `#0B2559` ink) — unmistakable mode differentiation in peripheral vision.
   - **Matched prefix feedback:** When the first letter of a 2-letter hint is pressed, non-matching hints disappear immediately and the matched first character dims to `40%` opacity while the remaining character stays full-contrast bold.
   - **Placement & collision avoidance:** Anchored at the top-left leading edge of each link's first visible rect (`dx = -4 pt`, `dy = -2 pt`, clamped within the viewport). A greedy 2D de-overlap pass nudges colliding badges on dense pages (such as `[60, 69, 73]` citation clusters) by small vertical/horizontal offsets, drawing a crisp `1 pt` connector dot only when displaced > 4 pt.
   - **Tactile selection flash:** Matching a hint plays a `110 ms` confirmation pulse (link wash brightens briefly, badge scales `1.0 → 1.08` and fades out; instant dismiss under Reduce Motion) so you visibly confirm which link fired even when Chrome stays in the background.
3. **Floating Mode & Preview Pill (Bottom-Center of PDF Viewport):**
   - A compact `NSGlassEffectView` capsule `14 pt` above the bottom edge of `AXScrollArea`:
     - `f` mode: `↗ Link hints · 5 links · ⇥ bg · esc`
     - `F` mode: `◫ Background tab · 5 web links · ⇥ fg · esc`
     - Prefix narrowed / 1 link: displays the narrowed count or exact destination preview (e.g., `docs.paperclip.ing/guides/day-to-day/artifacts` or `→ p. 16 · $0 against Paperclip budgets`).
4. **Silent Liquid Glass Background-Tab Toast (`F`):**
   - Reuses `RefsGlassToastController` (`GlassPanelHost`, `.nonactivatingPanel`, `ignoresMouseEvents = true`, zero sound, zero Notification Center clutter), anchored `18 pt` above the bottom-center of Highlights' PDF viewport (`0.10 s` fade-in with `6 pt` gentle rise unless Reduce Motion, `1.4 s` hold, `0.30 s` fade-out):
     ```text
     ╭──────────────────────────────────────────────────────────────╮
     │  [◫]  Opened in background                                  │
     │       docs.paperclip.ing/guides/day-to-day/artifacts        │
     │       files and documents agents produce                    │
     ╰──────────────────────────────────────────────────────────────╯
     ```
   - On rapid consecutive `F` opens within 15 seconds, replaces the toast in place with a subtle burst count (`Opened in background · 3`) — never stacking multiple overlapping windows.
   - Respects Reduce Transparency (opaque `.windowBackgroundColor` fallback via `GlassPanelHost`), Increased Contrast (1 pt crisp borders), and posts a polite VoiceOver announcement.

---

## Recommended Solution & Implementation Plan

### System Ownership Matrix

| Component | Owner | Responsibility |
|---|---|---|
| Pure hint model (`HighlightsLinkHintsCore`) | `bob-mac-capture` (`Sources/RefsCore/`) | Hint alphabet (`sadfjklewcmpgh`), prefix-free generator, PDF→screen rect projection (handling `cropBox` & `rotation`), wrapped-link coalescing, scheme allowlist, 2D badge de-overlapping, session state machine, toast formatting. **100% Linux-testable.** |
| Trigger tap (`HighlightsLinkHintsKeyMonitor`) | `bob-mac-capture` (`Sources/BobMacCapture/`) | Active `.defaultTap` `CGEventTap` enabled only while Highlights is frontmost and no Bob panel is visible; intercepts bare `f` and `Shift+F` (non-repeat) after passing the two-layer focus guard; handles `.tapDisabledByTimeout` auto-reenable. |
| AX + PDFKit collector (`HighlightsLinkHintsReader`) | `bob-mac-capture` (`Sources/BobMacCapture/`) | Reads `AXDocument`, `AXScrollArea.AXFrame`, visible `AXPage` frames; maintains bounded `(path, size, mtime)` `PDFDocument` LRU cache; extracts and projects visible links in ~3–5 ms. |
| Key overlay (`HighlightsLinkHintsPanel`) | `bob-mac-capture` (`Sources/BobMacCapture/`) | Transparent borderless `.nonactivatingPanel` (`canBecomeKey = true`, `canBecomeMain = false`) framed over `AXScrollArea`; owns hint keys natively via `keyDown` (making Hammerspoon auto-yield); auto-dismisses on `resignKey`, mouse click, scroll wheel, or Highlights deactivation. |
| Dispatcher (`HighlightsLinkHintsDispatcher`) | `bob-mac-capture` (`Sources/BobMacCapture/`) | `f` external/app → `NSWorkspace.shared.open` (foreground); `f` internal `GoTo` → `AXPress` on matching `AXLink` if present with exact frame, else direct `AXScrollBar` scroll to `(page, dest.point.y)`; `F` web → Chrome background-tab AppleScript (via `/usr/bin/osascript` argv, never string interpolation!) with non-running Chrome / Safari / fallback handling + `RefsGlassToastController`. |
| Hardened Runtime & Settings | `bob-mac-capture` (`Resources/`, `Scripts/bundle.sh`, `SettingsView.swift`) | Add `Resources/BobMacCapture.entitlements` (`com.apple.security.automation.apple-events = true`), `NSAppleEventsUsageDescription` in `Resources/Info.plist`, and a **Link hints in Highlights (`f` / `F`)** toggle in Settings › References. |
| `bob-cli` / `chezmoi` | **No changes required** | Zero `bob-cli` edits; zero Hammerspoon edits (automatic PID-based yield). |

### Phased Build Order

1. **Phase 0 — Quick Mac Verification Spike (15 min before coding):**
   - Verify on macOS 26.5 / Chrome 159: (a) Chrome AppleScript `make new tab` + `set active tab index to savedIndex` keeps Highlights frontmost with zero Space switch (including when Chrome is on another Space and when Chrome is minimized or not running); (b) confirm whether `AXPressAction` on a visible Highlights `AXLink` for a `GoTo` link jumps and populates Highlights' `⌘[` Back stack (if yes, prefer `AXPressAction` when available and fall back to exact `AXScrollBar` scroll; if no, use exact `AXScrollBar` scroll directly).
2. **Phase 1 — Pure `RefsCore` Engine + Linux Unit Tests:**
   - Implement `HighlightsLinkHints.swift` (hint coding, `cropBox` + 0°/90°/180°/270° rotation projection, viewport clipping, wrapped-link coalescing, scheme filtering, reading-order sorting, 2D badge collision nudging, key state machine, toast presentation).
   - Full unit tests verified on Linux via `just portable-check`.
3. **Phase 2 — `BobMacCapture` Entitlements, Reader, Tap, Overlay, Dispatcher, Toast:**
   - Add `Resources/BobMacCapture.entitlements` + `--entitlements` in `Scripts/bundle.sh` + `NSAppleEventsUsageDescription` in `Resources/Info.plist`.
   - Implement `HighlightsLinkHintsReader` (AX viewport + cached `PDFDocument`), `HighlightsLinkHintsKeyMonitor` (guarded `CGEventTap`), `HighlightsLinkHintsPanel` + SwiftUI badge & mode-pill views, `HighlightsLinkHintsDispatcher` (Chrome AppleScript + `NSWorkspace` + internal jump), and extend `RefsGlassToastController` with `.backgroundTab` style and viewport bottom-center placement.
   - Wire into `AppDelegate` and `SettingsView` › References; update `docs/keyboard.md`, `docs/refs.md`, and `docs/permissions.md`.
4. **Phase 3 — Verification:**
   - Linux `just portable-check` + `just docs-check`.
   - Mac scratch build (`bundle.sh`, `just typecheck-tests`) + macOS CI (`Scripts/macos-ci-check`) + interactive acceptance matrix (light/dark/sepia PDFs, links under yellow highlights like `paperclip_readme.pdf` p. 5, wrapped links, 59-link dense page, two-page facing spread, search bar & right-pane Notes comment typing guard, `g` hint with Hammerspoon running, `F` background Chrome burst queueing, Automation denied recovery, multi-monitor coordinates).

### Open Questions for Bryan

1. **Scope of `f` vs. `F` (Adjustment A1):** Keep `f` covering web, `obsidian://`, and internal PDF `GoTo` links (with teal pills distinguishing internal jumps), while `F` filters strictly to `http`/`https` web links? *(Recommended: yes.)*
2. **Single-link behavior (Adjustment A2):** Keep single-link auto-jump **off** by default (showing the 1 badge + destination preview pill, confirmed with `S` or `Return`) to prevent bare-key misfires? *(Recommended: yes, with an optional toggle if desired.)*
3. **Chrome active tab on `F` (Adjustment A4):** Restore Chrome's `active tab index` so background-opened tabs queue silently at the end of the tab strip without switching Chrome's currently selected tab? *(Recommended: yes.)*

---

## Sources & Revisions Inspected

- **Task & video:** `~/bob/bob.md` (`^high-link-hints`), `~/bob/vid/20261217_194448.mp4` (frames + `Keystrokes` WebVTT track).
- **Obsidian reference:** `~/bob/.obsidian/hotkeys.json`, `~/bob/.obsidian/plugins/mrj-jump-to-link/{main.js,styles.css}`.
- **Repositories inspected:** `bob-cli` (`e4fcad51`: `src/native/highlights_ref/{pdf_links.rs,pdf_dests.rs}`), `bob-mac-capture` (`25a0677a`: `AppDelegate.swift`, `HighlightsTakeover.swift`, `HighlightsSaveKeyMonitor.swift`, `HotKeyRegistry.swift`, `GlassPanelHost.swift`, `AccessibilityTrust.swift`, `SettingsView.swift`, `Scripts/bundle.sh`, `Refs/{AXHighlightsTabsReader.swift,RefsCopyHUD.swift,RefsInspectorLoader.swift,RefsPanelModel.swift}`, `RefsCore/RefsLinks.swift`, `docs/{keyboard.md,refs.md,permissions.md}`), `chezmoi` (`33012325`: `home/dot_hammerspoon/{init.lua,highlights_tab_keys.lua,highlights_pages.lua,highlights_tabs.lua,screenshot_marks.lua,mac_notify.lua}`).
- **Governing decisions & prior research:** `decisions:mac-capture-is-a-thin-client`, `decisions:q-and-ctrl-bracket-mirror-esc`, `decisions:code-copy-reads-render-time-catalog`, `decisions:open-pdf-writes-are-coordinated`; `research:202610/highlights_tab_switcher/highlights_tab_switcher.md`, `research:202611/highlights_annotation_page_jump/highlights_annotation_page_jump.md`.
- **Live read-only Mac probes (2026-12-18):** macOS 26.5 (25F71), Highlights 2026.1.2 (`net.highlightsapp.universal`), Google Chrome 159 (`scripting.sdef`), `Bob Mac Capture.app` (`codesign -dvv`, `Info.plist`), and full PDFKit link census across all 1,002 PDFs in `~/bob/lib/`.
