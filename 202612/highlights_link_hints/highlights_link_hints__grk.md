# Link hints in Highlights

*Researcher `research.9o.grk` · 2026-12-18 · Task: `bob#^high-link-hints` ("Add support for link hints to the Highlights app!")*

**Verdict.** Build it. `f` and `F` belong in the Hammerspoon key layer that already gives Highlights its vim page keys. They paint Jump-to-link letters on the PDF links that are actually on screen. `f` follows a link the way a click does. `F` is the one new behavior: an `http` or `https` link opens as a tab in the already-running Chrome window, Highlights stays front, and a small quiet pill confirms the host. Dead PDF targets explain themselves and never raise the macOS "-50" dialog.

This is a good idea. The reading already happens in Highlights, and the missing verb is the one vim readers expect next to `gg` and `G`. The adjustments below are the difference between that verb feeling reliable and a hint overlay that misses, steals focus, or vanishes into the yellow highlighter.

## What the task and the recording show

The task, under Next & In Progress in `bob.md`, asks for three things:

- `f` triggers the hints.
- `F` does the same, then opens the chosen link as a browser tab that does not focus Google Chrome.
- A good, silent toast confirms that background open.
- The interaction should feel like Obsidian's `Ctrl+L` (Jump to link, `mrj-jump-to-link:activate-jump-to-link`).

The attached clip `vid/20261217_194448.mp4` is 8.07 seconds at 2560×1546. Its only keystroke cue is `FF`, from 0.827 s to 3.203 s. Highlights is front on `paperclip_readme.pdf`, page 5 of 17, with several blue link phrases ("agents produce", "teams", "Agent Chat") and the usual yellow highlight ink. No hint chips appear. By 4 seconds the pointer is on "files and documents agents produce", and by 5 seconds Chrome is front, loading `docs.paperclip.ing/guides/day-to-day/artifacts/`. Pointer clicks are absent from the keystroke stream, so the clip does not prove whether a click or `F` itself caused the navigation. It does prove the gap the task names: `F` produced no hints, and the open that followed took Chrome's focus.

## Why this shape, and why here

Highlights (`net.highlightsapp.universal`) is a closed Mac PDF app. Bob cannot add a shortcut inside it. Two owners already touch it:

- **Hammerspoon** owns bare keys while Highlights is front. A `\` leader closes tabs. `gg`, `G`, counts, `Ctrl+O` / `Ctrl+I`, and `Ctrl+D` / `Ctrl+U` / `Ctrl+E` / `Ctrl+Y` move through the PDF. The tap starts only while that bundle is front, passes keys through in `AXTextField`, `AXTextArea`, and `AXComboBox`, and passes them through when Bob Refs or another app holds focus. The chezmoi README records why this lives here: a bare-key leader needs an event tap, and a Hammerspoon apply restarts immediately, while Bob Mac Capture would need a signed rebuild.
- **Bob Mac Capture** owns modifier chords in Highlights (Command-O, Command-T, Command-Y, Command-B, Command-L, Control-Return) through Carbon hotkeys. Command-L there is **copy link**. Carbon hotkeys require a modifier, so bare `f` cannot join that registry. Its Accessibility use reads tabs and watches Command-S without consuming the key (`decisions:mac-capture-is-a-thin-client` keeps capture semantics in bob-cli; this chord set is the same split for Highlights).

`f` and `F` match the page keys, not the Carbon chords. `G` is already "last page". `F` is free. `f` does not collide with `g` / `gg`. Obsidian's `Ctrl+L` stays the Jump to link chord. Bob's "Toggle Highlights hints" command is a different thing: it shows or hides the `⌘↵ Highlights` cue in Obsidian.

`decisions:open-pdf-writes-are-coordinated` is the constraint on *how* a chosen link may fire. That decision forbids bob from pressing keys into Highlights, granting itself Accessibility, or falling back to an uncoordinated PDF write. Link hints are not a write. They still should not be implemented by synthesizing a click or a keystroke. A posted click moves the pointer, hits the wrong layer when the notes sidebar is open, and can land on yellow ink instead of the link.

`decisions:code-copy-reads-render-time-catalog` explains why `bob ref links` is the wrong source. That command lists recorded URI strings for one reference id. It has no rectangle, no GoTo, and no answer for a third-party PDF such as `paperclip_readme.pdf`. Screen position is a different fact.

## Requirement adjustments

These are deliberate changes to the task as written. Each one is called out so a later plan can accept or reject it on purpose.

| # | Adjustment | Why |
| --- | --- | --- |
| R1 | `f` always shows chips, including when the page has one link. | The task says `f` triggers the hints. Jump to link's `jumpToLinkIfOneLinkOnly` (on, in the installed 0.6.4 settings) jumps immediately. `f` sits next to `g` and is easy to brush. The chips are the confirmation. |
| R2 | Hints cover every PDF link whose rectangle intersects the visible scroll area, on every `AXPage` in that intersection. | The window title's "Page N of M" is one page. Continuous scroll shows the neighbor too. A hint on the off-screen part of a page is noise. |
| R3 | `F` changes only `http` and `https`, and only when Chrome is already running with a window. A cold Chrome launch may come forward, and the toast says so. | Chrome does not honor "stay in the background" reliably. `open -g` and `make new tab` both activate it often enough that the honest contract is: restore Highlights after creating the tab, and admit a cold start. The recording is the already-running case. |
| R4 | `mailto:`, `tel:`, `obsidian://`, and `highlights://` follow as a click would, in either mode. The toast names the app. They are never handed to Chrome. | Stuffing a vault link into a browser tab is a surprise. `F` should still do something useful. |
| R5 | In-PDF GoTo links use the existing page-jump runner, in either mode. | That runner already scrolls, checks the landing, and records `Ctrl+O` history. A second jump implementation would drift. |
| R6 | Scheme-less URIs, `GoToR`, `Launch`, `javascript:`, and unknown actions show the loud alert and open nothing. | A quarter of the library's bob-rendered PDFs still contain targets that raise "The application can't be opened. -50" on click (`research:202612/ref_pdf_local_links/ref_pdf_local_links__final.md`). Hints must not reproduce that dialog. The link gate in `link_gate.rs` already classifies these. |
| R7 | Chips use Jump to link's letters and placement, and a different paint. | The installed plugin draws an amber gradient (`.jl.popover` in `styles.css`). Page 5 of the recording is covered in yellow highlight ink. Amber chips disappear into it. |
| R8 | A non-hint key cancels hint mode and is not replayed. Scroll, resize, page change, a sheet, or leaving Highlights also cancels. | Replaying `g` would jump to the first page. Updating chips live while the scroll bar moves is a second geometry problem. Press `f` again. |
| R9 | No new public bob command in the first version. | `bob ref links` is the wrong noun. A `bob pdf` group for one Hammerspoon caller fights the CLI membership rule. Parse in-process from the accessibility tree when it can see the links. Add a Rust helper beside `pdf_links.rs` only if that probe fails. |
| R10 | v1 hints PDF link annotations in the page view only. | The notes sidebar repeats annotation text. It is not the blue link the recording clicked. Toolbar and tab titles stay out. |

## Recommended interaction

Same arming gate as the page keys: Highlights is front, the focused role is not a text field or combo box, focus belongs to Highlights (so Bob Refs and Capture keep their keys), and the window has a document. When that gate fails, `f` and `F` type normally.

`f` with no Shift enters **follow** mode. `F` (Shift held, and not Command or Option) enters **behind** mode. Autorepeat is ignored, as it is for `G`. A count that was waiting for `g` is dropped by the page-key machine, and this same `f` / `F` then opens hints, because the page machine does not swallow a key it does not own.

On an empty visible set, swallow the key and show the quiet pill `No links on this page`. That is better than a key that appears dead.

While chips are up:

- A one-word mode pill sits at the top center of the PDF scroll area: `follow` or `behind`. Shift is visible before the first letter.
- Letters are the Jump to link alphabet `sadfjklewcmpgh`, shown in uppercase, assigned with that plugin's prefix algorithm (`getLinkHintLetters` in the installed `main.js`). Reading order is top to bottom, then left to right, so the first links get the short letters.
- Typing is case-insensitive. A unique prefix follows immediately. Backspace peels one character. Escape cancels. Any other key cancels without being typed into Highlights.
- One chip per link annotation. Wrapped pieces of the same action collapse to the first visible piece, using the same "same URI, next piece sits below and to the left" idea as `continuation` in `pdf_links.rs`. Two distant copies of one URL stay two chips.
- Activating removes the overlay before the open, so a focused Chrome or Obsidian never shows leftover chips.

```mermaid
---
title: "Where does f or F go?"
accTitle: Highlights link hint routing
accDescr: f and F show hints on visible PDF links. Typed letters then follow, open Chrome behind Highlights, jump inside the PDF, or alert.
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**PDF view ready?**`"}}
  PASS["`**Pass the key**<br/>text field or other app`"]
  HINT["`**Hint chips**<br/>visible PDF links`"]
  Q3{{"`**What does it open?**`"}}
  CLICK["`**Follow**<br/>same as a click`"]
  BEHIND["`**Chrome behind**<br/>quiet toast`"]
  JUMP["`**Page jump**<br/>existing runner`"]
  LOUD["`**Loud alert**<br/>nothing opens`"]
  Q1 -->|No| PASS
  Q1 -->|Yes, f or F| HINT
  HINT -->|unique letters| Q3
  Q3 -->|"http, f"| CLICK
  Q3 -->|"http, F"| BEHIND
  Q3 -->|in-PDF page| JUMP
  Q3 -->|vault or mail| CLICK
  Q3 -->|dead target| LOUD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q3 decision
  class HINT,CLICK,BEHIND,JUMP focus
  class PASS,LOUD muted
```

*Where does `f` or `F` go?* Both keys paint chips when the PDF view is ready. The letters then follow, open Chrome behind Highlights, jump inside the PDF, or alert. Arrows that meet mean any one of those conditions, not all of them. Rendered with Mermaid CLI 12.0.0 at 799×734 px, fit 81.7%.

## What "follow" and "behind" do

| Link | `f` (follow) | `F` (behind) |
| --- | --- | --- |
| `http` / `https` | The system open, in front, the way the recording's click focused Chrome. If the accessibility probe finds a real link element with `AXPress`, use that, because it is Highlights' own click. | New tab at the end of Chrome's front window, previous active tab restored, then activate `net.highlightsapp.universal`. Quiet pill `Behind you · paperclip.ing` (host only; do not fetch the page). |
| GoTo / named destination | Existing page-jump runner, so `Ctrl+O` can return. | Same jump. The pill says `Page 12`. |
| `obsidian://`, `highlights://`, `mailto:`, `tel:` | `open` the URI. | Same open. The pill names the app (`Obsidian`, `Mail`). |
| Scheme-less URI, `GoToR`, `Launch`, `javascript:`, unknown | Loud center alert, nothing opened. | Same. |

Chrome details that have to be tested on the Mac, because public write-ups disagree and Chrome has ignored `-g` for years:

- Prefer AppleScript `make new tab` on the front window, then put the previous active-tab index back, then activate Highlights. Do this only when Chrome is already running and has a window.
- When Chrome is not running, open it plainly and let the pill say `Opened in Chrome`. Pretending that launch stayed behind would be a lie the first time it fails.
- The tab joins whichever profile owns Chrome's front window. A profile picker is a different product.

The quiet pill is an `hs.canvas` on the PDF scroll area, bottom center, about 8 points up, same type as the chips, 1.6 seconds, 120 ms fade. It plays no sound and takes no focus. `prefers-reduced-motion` skips the fade. Failure uses the center `hs.alert` the page keys already use (`Couldn't open that link`), for 1.5 seconds. Success must not use that alert. It is the loud voice.

## How the chips should look

Jump to link's *behavior* is the reference. Its *paint* is wrong on a highlighted PDF.

- One canvas over the PDF scroll area only, above Highlights, ignoring mouse events. The toolbar, tabs, and notes sidebar stay clean.
- Chip: Menlo or SF Mono, 12 px, semibold, padding 1×4, corner radius 3 (the plugin's radius, so the shape is familiar). Fill `#1c1917` at 94% opacity, text `#fafaf9`, shadow `0 1px 2px rgba(0,0,0,.35)`. The typed prefix turns `#f5c16c`. Untyped letters stay white.
- Anchor at the top-left of the link's visible intersection, inset 1 px, clamped inside that intersection so a chip never sits on the toolbar or the next page.
- A 1.5 px `#f5c16c` stroke around the link rectangle. No filled box. The yellow highlighter remains readable underneath.
- Overlapping chips step down 2 px, at most three steps.
- The mode pill uses the same chip, centered on the top edge of the scroll area.

That is enough contrast on white paper, on yellow ink, and on the dark notes sidebar if a chip ever sits near the boundary. It is also quiet enough to live on a page of prose.

## Where the rectangles come from

The current accessibility walk already finds the right container. `find_pdf_view` in `highlights_tab_keys.lua` stops at an `AXScrollArea` whose child is an `AXSharedDocumentContainer` of `AXPage` elements, with `AXPageIndex` and `AXFrame`. Page jumps scroll by those frames today. Nobody has recorded what lives *under* an `AXPage`.

**First implementation hour, on the Mac, before any overlay code:** dump the children of the visible `AXPage` on `paperclip_readme.pdf` page 5. Record role, frame, URL attributes (`AXURL`, `AXLinkURL`, `AXDescription`, `AXValue`), and actions (`AXPress`). Also record the focused role when the page is key, when the notes sidebar is key, and when Find is key. Confirm the Highlights menus do not already bind bare `f`.

Two outcomes, one overlay:

1. **The page exposes link elements with a frame and a URL.** Chips use those frames, clipped to the scroll area. `f` uses `AXPress` when it exists. `F` reads the URL and does not press. No PDF parse, no zoom math, rotation and crop come for free. This is the path to build if the dump shows it.
2. **The page is opaque.** Hammerspoon asks a small Rust helper, tested beside `pdf_links.rs`, for the visible pages only. That helper returns action kind, URI or destination page, and the full `Rect` (the file today stores only `left` and `bottom`, and only for `/URI`). Hammerspoon maps the crop box through `/Rotate` onto the `AXPage` frame it already trusts for scrolling. Cache by path, mtime, and size. Skip a link whose visible width or height is under 8 points.

`link_gate.rs` already classifies URI, GoTo, GoToR, Launch, and unknown actions, and it knows which GoTo names exist. The helper should reuse that classification so R6 stays one list. It should not shell out through `bob ref links`.

A public command waits until a second client needs the same JSON. The CLI rule is that a new noun needs a membership story. One Hammerspoon caller is not that story.

## What I would not build

| Approach | Why it loses |
| --- | --- |
| A Carbon hotkey in Bob Mac Capture | Bare `f` cannot register there. Command-L is already copy-link. A second consuming tap would sit beside Hammerspoon's. |
| Homerow, Shortcat, or Vimac as the product | They can label some accessibility elements. They do not share this alphabet, the page-jump runner, the dead-link list, or "`F` means Chrome behind me." OCR hints on yellow ink look worse than a rectangle we already know. |
| Hints only in the Obsidian ref note | `Ctrl+L` already works there. The recording is a person reading in Highlights. |
| Always-visible chips | They compete with the text. Hint mode is the quiet default. |
| Digits 1–9 | They fall over on a link-heavy page and do not feel like `Ctrl+L`. |
| A Chrome extension | `chrome.tabs.create({active:false})` is the reliable background API, and it is a new install, a new permission, and a new updater for one shortcut. |
| Synthesized click at the chip | Moves the pointer and misses. Forbidden in spirit by the coordinated-write decision even though this feature is not a write. |
| Live chips that track scrolling | Pretty, and late. Cancel and press `f` again. |

## Acceptance

On the Mac, with Highlights front on `paperclip_readme.pdf` page 5:

1. `f` shows uppercase chips on the visible blue links, a `follow` pill, and no chip on the yellow highlight that is not a link. Escape removes them. Typing in the find field and in a sticky note still inserts `f`.
2. The letters for "agents produce" open that URL in the browser and bring it forward.
3. `F`, then those letters, leaves Highlights front, adds a tab in the already-open Chrome window, and shows `Behind you · docs.paperclip.ing` without a sound. The previous Chrome tab stays selected.
4. With Chrome quit, the same `F` sequence may focus Chrome, and the pill says `Opened in Chrome`.
5. A GoTo link jumps with the page-key runner, and `Ctrl+O` returns.
6. A scheme-less URI alerts in the center and does not show the "-50" dialog.
7. `gg`, `G`, `\`, and Command-L behave as they do today. A page with no visible links shows `No links on this page`.

The Lua state machine should be pure and hs-free, in the same style as `highlights_pages.lua`, with the tap and the canvas in the glue module. Geometry math, if the probe forces it, is Rust tests against a rotated page, a cropped page, and two wrapped pieces of one URI.

## Recommendation

Put `f` and `F` next to `gg` and `G`. Paint Jump-to-link letters in near-black chips so they survive yellow ink. Follow clicks faithfully, send only web URLs to a background Chrome tab, and let dead targets explain themselves. Spend the first hour on an accessibility dump of one real page. If that dump shows link frames, the rest of the geometry work should never be written.
