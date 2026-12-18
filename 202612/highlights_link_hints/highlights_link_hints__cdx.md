# Follow a link without losing your place in Highlights

Independent design research · cdx · 18 December 2026 · `bob.md#^high-link-hints`

**Build this.** The strongest use case is collecting a reference mid-paragraph and
continuing to read. Give each visible web link a small letter at its leading edge.
Press `f` and the letter to go there now. Press `F` and the same letter to leave it
in Chrome for later. Keep the PDF, text selection, pointer and scroll position
exactly where they were. A small confirmation in the PDF margin is the only
interruption the second action needs.

The main decision is whether an inactive Chrome tab is worth a one-time
extension setup. I think it is, provided a short test on the recorded page first
proves we can label the links Bryan actually wants. The existing keyboard handler
can do most of the reader work. The existing link catalog misses the decisive
example.

## What the task and the recording establish

I read the block and children with `bob query`. The two bindings, absence of Chrome
focus on `F`, and a silent toast are explicit. Obsidian Ctrl-L is the interaction
reference. The task leaves target types, foreground browser, tab selection,
failure behavior and typography open.

In the attached `vid/20261217_194448.mp4` (8.07 s), Highlights shows
`paperclip_readme.pdf`, page 5 of 17. The keystroke track reads `FF` at
0.827–3.203 s. There are no hints. Around 3–4.5 s the pointer moves to the files
and documents link under **Artifacts & Feedback**. By 5.5 s Chrome is frontmost
at `docs.paperclip.ing/guides/day-to-day/artifacts/`, and the article loads. The middle PDF column has a tab
strip, yellow highlights, underlined text, a left outline and a right notes pane.
Only the clicked destination is demonstrated. Test double presses because of the keycast.
The written task calls for a single trigger.

I ran `bob ref show paperclip_readme -f json` and
`bob ref links paperclip_readme -f json`. The matching reference points to `lib/blogs/paperclip_readme.pdf`.
The saved catalog returned **34 records, zero on page 5**, and the recorded
Artifacts destination was absent. A separate `-p 5` query returned
`available` with an empty list. I did not establish that the recording and the
current library file are byte-identical. Even a perfect page list lacks live
rectangles, clipping and scroll state. Making hints depend on it would fail this
acceptance case with today's data.

Bob Mac Capture already offers `⌘L` for browsing and copying recorded links and
Shift-Return for opening a selected web link. Preserve it for searching a whole
reference. Turning `f` into another way to open that panel would make the reader
locate twice what they can already see.

## The interaction I would ship

The following sketch assumes three eligible occurrences, in reading order.
A verified link under yellow ink higher up gets its own letter too. Decorations
sit above the typeset line without changing line breaks.

```text
    Artifacts & Feedback
    Find the 〔S〕files and documents agents produce. Preview …

    Ready-Made Teams
    Preview and install 〔A〕teams with roles, skills …

    Agent Chat
    Talk to any agent in 〔D〕Agent Chat, including …

                [ ⇧F   Background tab    3   ·   esc ]
```

Press `S` (holding Shift is fine). The labels disappear together. At the same
anchor, the mode strip changes to **✓  docs.paperclip.ing  ·  Background tab**.
The next scroll keystroke works immediately. In `f` mode the strip reads
**↗  Open link** and a successful launch needs no toast.

| Situation | Behavior |
| --- | --- |
| Bare `f` or Shift-`f` with PDF focus | Latch the action once. Paint all eligible hints together. Always require the letter, even for one link. |
| Prefix typed | Leave survivors in place. Mute the consumed character, emphasize the next one and hide other badges. Never reassign labels during a gesture. Backspace restores the previous set. |
| Unmatched letter | Consume it. Keep the valid prefix and briefly show “No match · ⌫ reset”. A second fresh `f` or `F` cancels without opening. Held-key repeats do nothing. |
| Escape, `q`, Ctrl-[ | Dismiss the entire hint layer through the same path. Prefix editing belongs to Backspace. No one-second leader timeout while reading. |
| Scroll, zoom, click, app or window change, tab cycle, page jump, sheet, focus loss | Cancel before navigation. Let the original action proceed once. Never follow a label after the page moves. |
| No eligible targets after a complete scan | “No visible web links”. If some links had unreadable destinations, use “No readable web links”. A failed scan says “Can’t read links · try again”. |

### Explicit changes and assumptions

1. **Web links only in the first release.** Both keys get the same target map.
   Use the default browser for `f`, consistent with the existing picker. Reserve
   `F` for Google Chrome. Exclude PDF-internal jumps, files, app links, mail,
   phone, plain printed addresses and both sidebars. Internal navigation is a
   worthwhile later `f` feature once a destination and back behavior can be proved.
   A missing URL alone cannot identify an internal jump.
2. **Stronger background semantics.** Keep both the foreground app and Chrome's
   selected tab unchanged. Require a running Chrome window in the paired normal
   profile. With none, say “Open a Chrome window to use ⇧F”. Never cold-launch,
   redirect to another profile or silently fall back to foreground. This limits
   availability in exchange for a dependable promise.
3. **Adapt Ctrl-L.** Upstream Jump to link uses uppercase badges, screen ordering,
   prefix filtering and Shift during selection. Its default can jump automatically
   on a singleton. Here Shift on the trigger decides everything. Keeping explicit
   selection prevents a stray `f` from launching a browser. I verified upstream
   defaults only. Local plugin settings may differ.
4. **One link per invocation.** No sticky mode, clipboard mutation, history entry,
   screen capture, synchronized setting, link preview network request or new
   vault metadata. Repeating a deliberate gesture may open the same URL again.

### Visual specification

Use plum keycaps against paper. The recording already uses yellow for annotations
and blue for links. Keep those meanings intact. Leave the page at full brightness.
Use a single opaque `#33255B` fill, a 1 pt warm-white outline, 4 pt corners,
12 pt semibold system monospace and an 18 pt height. Start at 18 pt wide for
one letter, 26 for two. Measured foreground contrast against that fill is
13.27∶1 for `#FFFDF8`, 7.27∶1 for the spent prefix `#C3B8E6` and 10.52∶1 for
mint `#A1F3DC`. Keep the outline on dark paper. Reserve mint for the little
stacked-tabs glyph and success check. The mode always has words too.

Place each badge just above the leading edge, then try the trailing edge and
the line below. Score in PDF viewport points, rejecting collisions with badges,
link ink and the mode strip. Prefer white space. If displaced, use a short hairline
to the link. For packed citations, place a small ordered cluster in the adjacent
page margin with non-crossing leaders. If a layout is still ambiguous, invite a
zoom rather than overlap or silently drop a target. Keep glyphs readable at any
PDF zoom. Never scale twice on Retina.

Center the strip inside the PDF, 14 pt from its bottom, moving to the top on
collision. Use the same 28 pt high rounded surface for status. Replace it in
place, with no sound, bounce, focusable controls or notification history. Allow
about 1.6 s for success and 3 s for errors. Fade in place for 100 ms, instantly
under Reduce Motion. Show only a sanitized host, truncating from the left to
preserve the domain ending. Never display query strings or document titles.
On rapid repeated successes coalesce to “✓ 3 background tabs”. Clear prior
timers so an old receipt cannot erase new hints.

## How to find the links

### What I measured on the Mac

Read-only Swift Accessibility calls on macOS 26.5, Highlights 2026.1.2
(`net.highlightsapp.universal`), with Hammerspoon 1.1.1 and Chrome 159.0.8154.110
installed. Highlights was running **in the background** with a different 20-page
document. I didn't activate, scroll, save, click or switch anything.

| Observation | Consequence |
| --- | --- |
| The app's focused element was `AXGroup / AXSharedDocumentContainer` inside an `AXScrollArea`. `AXPage` supplied index and frame. | Require proof of focused PDF ancestry and the system focus owner when actually arming. An app can remember focus while behind another app. |
| `AXVisibleChildren` returned page indices 2 and 3. The scroll area covered y = 118…900. The second page began at y ≈ 1265. | Intersect **page first**, then the individual link, with the actual viewport and display. |
| A bounded walk of the first two pages saw 29 and 9 `AXLink` elements. Only one of those 38 returned a web URL. The others returned `AXError.noValue` (−25212). Some links advertised `AXPressAction`. | Test the value, never just presence of the attribute name. Do not press an opaque action or guess a URL from its title. These counts do not measure recall. |
| Another offscreen page had eight web URLs at depths 6–9. Its page began near y = 21287, yet some link frames were around y = 591. Another pair had zero frames. | A link frame alone can put an unrelated link on the current screen. The existing depth-three search only finds the PDF root. |
| The intersecting page had no links in this sample. | **Unverified** whether the recorded visible targets have usable AX geometry. Confirm that before building the full feature. |

[Apple describes visible children](https://developer.apple.com/documentation/applicationservices/kaxvisiblechildrenattribute)
as a subset. [Hammerspoon's AX API](https://www.hammerspoon.org/docs/hs.axuielement.html)
provides attribute reads. I also checked its installed version's source tag.
`extensions/axuielement/common.m:171` and `LuaSkin/LuaSkin/Skin.m:1308` bridge
CFURL to an absolute string. `libaxuielement.m:305` distinguishes nil without a
value from nil with an error. Preserve that difference in the new adapter.

### Implementation in chezmoi

Use the existing [Hammerspoon event tap](https://www.hammerspoon.org/docs/hs.eventtap.html)
in `home/dot_hammerspoon/highlights_tab_keys.lua`. It already owns the backslash
leader, cycling, page commands, scroll batching and app lifecycle. Keep the
selection model and placement functions pure in `highlights_link_hints.lua`.
Put the AX reader and [canvas](https://www.hammerspoon.org/docs/hs.canvas.html)
in a separate adapter. Register new Lua hashes in
`home/.chezmoiscripts/run_onchange_after_restart_hammerspoon.tmpl` so a change
actually restarts the installed handler. A second keyboard listener in Bob Mac
Capture would introduce competing owners and a signed app deployment.

1. **Arm conservatively.** In `build_key` carry `flags.fn` through. The live
   menu exposed Full Screen and Fill on modified F. Preserve Fn-F, Fn-Ctrl-F,
   ⌘F, Ctrl-F and Option-F. [Apple lists the Fill shortcut](https://support.apple.com/guide/mac-help/mchl9674d0b0/mac).
   Normalize a layout-resolved letter to lowercase and use the physical Shift
   flag for intent. Hammerspoon's `getCharacters(true)` retains Shift.
   Check frontmost bundle, focused PID, window, no sheet, PDF ancestry, and no
   editable field or foreign panel. Do not reuse `make_can_arm` unchanged. It
   permits unreadable focus. Leave keys untouched if uncertain. Reject pending
   leader/count/`g` sequences and busy jumps, scroll batches or tab operations.
2. **Keep input fast.** The tap decides ownership, suppresses repeats and
   schedules discovery. No tree scan, file read or process wait inside it.
   Give a live hint session first refusal over other unmodified letters.
   While loading, allow cancel, consume stray selection letters and never play
   them back against unseen labels. Handle a fresh second `f` as cancel
   even during discovery. Navigation keys including `g`, digits and backslash
   cancel and delegate to the existing handler. Clear the session on mouse-down or wheel without
   swallowing those events. Watch scroll geometry, window moves, reloads,
   pending URL jumps and app deactivation too. Remove canvases and timers on
   every exit, including errors and `M.stop()`.
3. **Read a bounded snapshot.** From `M.find_pdf_view` get area and container.
   Use `AXVisibleChildren` as candidates. If missing, start at the physical
   title page with `AXPageIndex` verification, expanding to intersecting
   neighbors in supported layouts. Refuse uncertain coverage. Avoid fetching
   all pages in the common path, including the current root helper's
   `AXChildren` validation on large books. Walk intersecting page descendants
   via `AXChildren`, with visited checks, short per-call timeouts and a total
   budget. Start with depth 16, 1,500 nodes and 250 ms, yielding in short
   chunks. A timer postpones work on the same thread. It cannot make a slow
   AX call asynchronous. Treat exhaustion as an incomplete scan.
4. **Build occurrences.** Accept finite, positive, clipped `AXLink` rectangles
   with actual absolute HTTP(S) URLs and a host. Reject credentials, control
   characters, backslashes and malformed destinations. Parse with
   [`hs.http.urlParts`](https://www.hammerspoon.org/docs/hs.http.html#urlParts)
   and validate again at the receiving end. Retain escaping, query order and
   fragments. Merge duplicate geometry for the same URL and fragments proven
   to belong to one link. Keep separate occurrences of the same URL. Sort by
   page position, then vertical line bands and x, with deterministic ties.
   Require a visible anchor. Ignore slivers at a clipped line edge.
5. **Paint once.** One mouse-transparent canvas per intersected display,
   cropped to the PDF, without a mouse callback. Use full-screen auxiliary
   behavior scoped to the active Space. Avoid carrying a canvas to other
   Spaces. Convert global AX points to canvas-local points exactly once.
   On prefix edits update only paint. See `keycast.lua` for retained canvas
   lifecycle and Hammerspoon `extensions/canvas/libcanvas.m:891,2730–2735`
   for pointer pass-through.
6. **Revalidate before dispatch.** Freeze a generation with PID, focused
   window and selected tab identity, document, area rect, page indices and
   frames, selected AX element, clipped rect and URL. Re-read these on commit.
   Reject a replaced element, changed URL, stale generation or shifted geometry
   with “Page changed · press f again”. Tear down and consume the selection
   exactly once before opening. A late callback may acknowledge its own
   request only. Never restore focus over a subsequent user app switch.

**Label allocation.** Start from upstream `SADFJKLEWCMPGH`, remove the trigger
and `G` for page navigation. Keep `q` reserved. With `SADJKLEWCMPH` (12 keys),
use singles through 12. Above that reserve the last
`ceil((n − 12) / 11)` letters as prefixes, use the remaining singles in
order, then emit pairs in alphabet order until full. At 13, replace the last
`H` with `HS HA`. This keeps the first eleven labels stable. Cap at 144 and
invite a zoom beyond it. I exhaustively checked all 145 sizes in Lua, 10,440
labels in total, for count, reserved keys, uniqueness and prefix freedom.

### When AX misses the recorded link

The first test is a diagnostic overlay on page 5 with both sidebars and again
at a different zoom. Compare each known web link with its actual destination.
If AX misses real links or reports bad positions, switch the discovery adapter
for affected document classes to **read-only PDFKit annotation extraction**
before shipping. Keep AX for focus and page frames. Do not silently combine
two partial target lists or trigger the fallback just because a page has zero
web links. If the Mac cannot identify reliable classes, pick one verified
provider for the supported PDF set.

Use a prebuilt helper on the exact local file from the focused window. Limit
it to the intersecting page indices. Check file identity, modification evidence
and page count before and after. Decline stale, locked, uncertain or out-of-sync
documents. Resolve only visible link annotations with
[PDFActionURL](https://developer.apple.com/documentation/pdfkit/pdfactionurl).
No OCR, text matching, inferred destinations, mouse simulation or PDF writes.

[Annotation bounds](https://developer.apple.com/documentation/pdfkit/pdfannotation/bounds)
are in page space. Apply the [Quartz drawing transform](https://developer.apple.com/documentation/coregraphics/cgpdfpage/getdrawingtransform(_:rect:rotate:preserveaspectratio:))
to both the effective crop box and the annotation rectangle. Use extra rotation
zero for intrinsic page rotation. With transformed crop `C`, transformed link
`B` and full screen-space page frame `P`, compute the following **before**
viewport clipping.

```text
x = P.minX + (B.minX − C.minX) * P.width  / C.width
y = P.minY + (C.maxY − B.maxY) * P.height / C.height
w = B.width  * P.width  / C.width
h = B.height * P.height / C.height
```

I built a four-page PDF in memory on the Mac, wrote and reopened its bytes,
and checked rotations 0/90/180/270 at 0.6×, 1×, 1.5× and 2×. The crop was
`(20,40,560,700)`, the annotation `(50,690,110,15)` and the display origin
`(−840.5,138.25)`. At 1.5× the unrotated transform centered a 560×700 box
inside 840×1050. Taking its output coordinates directly would misplace badges.
Normalizing as above matched all **16/16** expected rectangles within 0.01 pt
and preserved a URL containing `%2F`, query and fragment. This tests arithmetic.
Still verify which box Highlights displays, viewer-only rotation, wrapping,
hidden annotations and page edges on screen. Decline unexplained mismatches.

## Two open actions and an honest receipt

For `f`, send the validated URL once via
[`hs.urlevent.openURL`](https://www.hammerspoon.org/docs/hs.urlevent.html#openURL).
Report a rejected handoff quietly. Do not use the clipboard.

For `F`, the decisive distinction is between OS activation and selection inside
a browser. [Apple's launch configuration](https://developer.apple.com/documentation/appkit/nsworkspace/openconfiguration)
offers an activation option. It has no concept of an inactive Chrome tab.
[Chrome's tabs API](https://developer.chrome.com/docs/extensions/reference/api/tabs#method-create)
explicitly separates these concerns.

| Approach | Benefit | Limitation and verdict |
| --- | --- | --- |
| `open -g` or nonactivating Launch Services request | Smallest implementation | Cannot demand a fresh inactive tab or return its ID. An exit status is too little evidence for the toast. |
| AppleScript `make new tab` in an existing normal window | Short, Chrome-specific and can return an ID | Installed Chrome's `scripting.sdef` exposes mode, tab ID, URL and active tab index, with no inactive-create switch. Saving and restoring selection can flash or undo a user's click. Also involves [Automation consent](https://developer.apple.com/videos/play/wwdc2019/701/). Worth testing only if app focus alone is enough and extension setup is unacceptable. |
| Chrome extension and native messaging | Direct inactive creation with a verifiable response, no synthetic input | Requires installation in the chosen profile, a native host and reconnect handling. **Preferred** for the requested behavior. |

### A working experiment

I tested the third path in a disposable, headless **Google Chrome for Testing
156.0.8078.4 on Linux** with a temporary Manifest V3 extension requesting only
`nativeMessaging`. A short Python client sent requests over a private Unix socket
to a Chrome-launched native host. Its worker selected the last normal window,
checked the URL, and awaited `chrome.tabs.create({windowId, url, active:false})`.
I used the same reserved `.invalid` destination with name resolution disabled.
This isolated run used the test browser's no-sandbox flag because this host
lacked a usable Chromium sandbox. No personal profile or real site was involved.

- Twelve distinct requests grew the window from one to thirteen tabs. All twelve
  returned distinct inactive IDs in that window. The original selected ID stayed
  constant, and the test observed zero `tabs.onActivated` events.
- A duplicate request ID, a file URL and a URL with embedded credentials created
  no tabs. Median warm client round trip was 29.9 ms (19.1–39.7 ms, twelve
  samples including extra verification queries). Measure latency on the Mac separately.
- The test did **not** measure GUI focus, Spaces, the production Hammerspoon
  client, Mac installation or reconnect. No extension was installed on Bryan's Mac.

### Smallest version I would maintain

Keep the helper and extension beside the Hammerspoon configuration in chezmoi.
Give `F` a connection check before showing labels, so a missing bridge costs
no selection. Keep `f` independent of Chrome.
Pair one ordinary Chrome profile explicitly. Document the one-time
[local extension setup](https://developer.chrome.com/docs/extensions/get-started/tutorial/hello-world#load-unpacked)
and reload step. Use a stable extension ID, a per-user native host manifest with
that exact allowed origin, and an absolute executable path. No site access,
content scripts, browser history or broad `tabs` permission is needed.

1. **Chrome initiates the connection.** The worker calls `runtime.connectNative`
   on startup/install. Chrome starts the host, which owns a short, owner-only
   Unix socket while connected. Reconnect on disconnect with capped backoff.
   Guard against a second profile replacing a live socket. Follow Chrome's
   [native messaging protocol](https://developer.chrome.com/docs/extensions/develop/concepts/native-messaging)
   and [worker lifecycle](https://developer.chrome.com/docs/extensions/develop/concepts/service-workers/lifecycle#chrome-105).
2. **Send one bounded request.** Use [`hs.task`](https://www.hammerspoon.org/docs/hs.task.html)
   to run the same helper in client mode. Pass a version, random request ID,
   short expiry and URL through standard input. No shell interpolation,
   persistent queue or TCP listener. Restrict directory and socket access,
   check peer identity, validate size and schema, and keep raw URLs out of logs.
   A single in-flight request and short-lived ID cache suffice. Reject duplicate
   deliveries. Never retry an ambiguous open.
3. **Choose an existing window.** Request the
   [last focused normal window](https://developer.chrome.com/docs/extensions/reference/api/windows#method-getLastFocused)
   in the paired profile. Reject missing, incognito or ambiguous targets.
   Revalidate the web URL using the browser parser. Never focus, raise,
   unminimize or create a window. Require a fresh tab ID, correct window and
   `active === false` in the response. Return only ID, outcome and minimal
   receipt fields. Do not wait for the network.
4. **Tell the truth.** A confirmed creation permits the checkmark. Missing
   pairing gets “Set up Chrome background tabs”. A disconnected bridge gets
   “Chrome connection unavailable”. After a send with no receipt within
   1.5 s, say “Tab unconfirmed · check Chrome”. Watch activation events from dispatch through the receipt window. An
   unexpected Chrome activation is a failure even if the tab exists. Stop future background opens on a detected
   focus regression until rechecked. Never hide it by switching apps back.
   Use a canvas receipt, bypassing `mac_notify.lua` and Notification Center.

## Evidence and release checks

Source observations are pinned to the following checkouts.

- **chezmoi `33012325`** — `README.md:363–439`,
  `home/dot_hammerspoon/highlights_tab_keys.lua` lines 99, 232, 362, 778,
  1010 and 1405 onward, `highlights_pages.lua`, `highlights_tabs.lua` and
  `tests/hammerspoon/highlights_*_spec.lua`. I ran those three existing
  specs with Busted, **154 passed**. They cover the starting point only.
- **bob-cli `e4fcad51`** — `docs/ref.md` on recorded links,
  `src/native/ref_library/links.rs`, `src/native/highlights_ref/link_gate.rs`
  and `docs/highlights-create.md:828–842`. Bob's rendering gate accepts a
  wider set of navigation actions. Third-party PDFs can bypass that gate.
- **bob-mac-capture `25a0677a`** — `docs/refs.md:422–454`,
  `Sources/RefsCore/RefsLinks.swift`, `RefsHighlightsLinkKey.swift` and
  `Refs/AXHighlightsTabsReader.swift`. **bob-plugins `7e6e494b`** —
  `docs/prose-card.md:44,180` confirms the Ctrl-L precedent.
- **mrjackphil/obsidian-jump-to-link `5d71d4a`** — `types.ts`,
  `src/utils/common.ts`, `src/utils/preview.ts`, `src/main.ts:369–425`,
  `styles.css`. **Hammerspoon 1.1.1 `14698323`** — AX, canvas and LuaSkin
  sources cited above, plus `extensions/eventtap/libeventtap_event.m:425,517`.
- **Project decisions** — adopt `decisions:q-and-ctrl-bracket-mirror-esc`
  for this overlay. Respect `decisions:open-pdf-writes-are-coordinated` by
  keeping the entire flow read-only. Preserve the existing boundaries in
  `decisions:code-copy-reads-render-time-catalog` and
  `decisions:mac-capture-is-a-thin-client`. Neither turns a saved link list
  into a source of live screen coordinates.

| Check | Pass condition |
| --- | --- |
| Recorded page first | Artifacts link and other verified web targets are correctly anchored and resolved. Yellow marks remain readable. No toolbar or sidebar hints. Verify at two zooms and across a page break. |
| Input safety | Test search, comment editor, PDF form, save sheet, Bob panels, unknown focus, held Shift, repeat, `FF`, `gg`, counts, backslash, Ctrl-Tab, Ctrl-D, ⌘F and Fn-F. No swallowed typing, accidental open or stuck canvas. |
| Stale geometry | Move, scroll, zoom, rotate, reload and switch during discovery and after a prefix. Exercise split pages, wrapped URLs, repeated targets, two displays with different scales and negative origins. Zero stale actions. |
| Real Mac background proof | Log app activation transitions as well as before/after IDs. Try 20 consecutive opens, repeated URLs, another Space, full screen, hidden/minimized Chrome, multiple windows, no normal window, expired request and lost reply. Every success adds one inactive tab. No Chrome activation even transiently, no Space switch, selection change, sound, pointer movement, clipboard change or duplicate. |
| Responsiveness and appearance | Proposed targets on a warm Mac are p95 under 100 ms to badges and 300 ms from selection to receipt over 30 trials. Check dense pages and large books separately. Verify light/dark, Increase Contrast and Reduce Motion. Run both chezmoi Hammerspoon test targets and the restart-hook test with new model, fake AX and transport fixtures. |

## Recommended solution

**Lead with the exact PDF in the clip.** Prove visible URL and frame quality
there, and independently prove a real background open on the Mac. Then extend
the single Hammerspoon handler with stable plum letter badges, default-browser
`f` and confirmed inactive Chrome tabs on `F`. Use the small native-messaging
extension for that second action. Add PDFKit only if the visible-link test
requires it. Leave `⌘L`, Bob's catalogs and the vault alone. The acceptance
moment is simple — press `F`, choose the Artifacts link, see its domain once,
and keep reading the next sentence.
