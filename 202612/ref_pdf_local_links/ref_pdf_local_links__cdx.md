# PDF links that travel with a Bob reference

Independent design research · cdx · 16 December 2026 · `bob.md#^fix-ref-pdf-links`

**Make “cropped screenshot” jump to the actual figure in Highlights. Give the reader a separate way to take the original PNG with them.** The screen recording shows a broken click. The sentence around the click asks the reader to attach a file. Solving only the click would leave half the job undone.

## What happened

I used `bob query` to read the task and inspected its silent 5.43-second recording, `vid/20261216_141606.mp4`. On page 1 of `claude_reset_support_request.pdf` the pointer moves to **cropped screenshot** at about 1 second. After the click, at about 2.5 seconds, macOS shows “The application can’t be opened.” and `-50`. Dismissing it returns to the same page. There is no evidence in the clip of a broken web link, a problem opening the PDF from Obsidian, or a request for a particular replacement app.

I compared the saved Markdown, the recorded links and the installed PDF. The producer snapshot `file:explicit:99ff31f3b1d2087e828cadc2` and Bob's saved source have the same SHA-256 (prefix `384223d71538`). The label points to a **relative PNG filename**. Later, the same file is embedded as an image. An image object and the Figure 2 caption are on physical page 3. The clickable annotation on page 1 actually contains

```text
/S /URI
/URI (claude_reset_support_request__evidence.png)
```

There is no catalog URI base. The reading copy lives under `lib/chat/`. Its original neighbors were in another project's research checkout. Even a reader resolving relative paths against the PDF directory would look in the wrong place. A [relative URI needs a base](https://www.rfc-editor.org/rfc/rfc3986.html#section-5.1). Apple's PDFKit distinguishes [a local jump](https://developer.apple.com/documentation/pdfkit/pdfactiongoto) from [a URL action](https://developer.apple.com/documentation/PDFKit/PDFActionURL). The bytes explain why the link is unreliable. The exact macOS call behind the dialog remains unverified.

**There are four relative targets in this one PDF.** Poppler lists eight URI annotations. The four HTTPS links appear in `bob ref links`. The following four do not.

| Page | Label | Source target | Treatment I would ship |
|---|---|---|---|
| 1 | cropped screenshot | `…__evidence.png` | Jump to Figure 2, with a return to the sentence. Make the original available for attachment when retained. |
| 2 | Timeline SVG | `…__timeline.svg` | Preserve the SVG identity. The displayed timeline is a PNG. Only offer the SVG if that file is verified. |
| 2 | Flowchart SVG | `…__support_route.svg` | Same rule. A diagram with similar pixels cannot fulfill an SVG download. |
| 4 | the Dec 15 guide | `claude_weekly_reset_expiry.md` | Prefer a verified related reading. Otherwise preserve the citation and explain the missing destination at creation. |

**Useful now.** The original 107,355-byte PNG still resolves through SASE. On a host with access, `sase artifact open file:default:e791cdb0f917207dbba1231f` addresses it directly. I verified resolution with an audited artifact read. Its SHA-256 begins `3bc5ed6ecf7f`. The previous guide also has a Bob reading. The full digest of `bob ref code claude_weekly_reset_expiry -s` matches the indexed snapshot `file:explicit:acd51eae1138cf98a4a0b75d` (prefix `9828f58874bf`). These are recovery options for this case. A SASE file ID by itself gives a standalone PDF reader no way to open a file.

### How common is it?

I measured published PDF actions in two non-overlapping cohorts. I selected agent reports with a saved Markdown pointer and PDF using `bob ref list -o agent-report -R all -S 2026-11-01 -n 500 -f json` and a December query, checked that neither result was truncated, then filtered by `added` and deduplicated PDF paths. All 368 selected files were under `lib/chat/`. I counted annotation rows with `pdfinfo -url` and cross-checked action types with MuPDF. This excludes the incident day and measures exposure, not failed clicks. One wrapped link can occupy several rectangles.

| Added | PDFs | With scheme-less URI | All URI rows | Scheme-less rows | Of those, Markdown | PNG or SVG |
|---|---:|---:|---:|---:|---:|---:|
| November | 224 | 45 | 1,230 | 241 | 231 | 9 |
| Dec 1–15 | 144 | 16 | 389 | 98 | 64 | 20 |
| Total | **368** | **61** | **1,619** | **339** | **295** | **29** |

About one in six sampled reports had this shape. Markdown accounts for **87%** of the scheme-less rows. The remainder includes data files and even shell scripts. I also found seven `file:` URI rows and four remote PDF actions (`/GoToR`) outside the scheme-less count. MuPDF warned on four files but returned results for all, with URI totals matching Poppler. The incident PDF separately elicited a MuPDF cross-reference repair warning. Both tools agreed on its URIs.

After collapsing exact repeats within each document there were 216 Markdown targets. Of those, 190 were simple sibling paths. **189 of 216** had no matching stem among either the reference note names or the source-store birth names in a comparison set of 1,292 dated pre-Dec-16 library rows. I compared percent-decoded target basenames without their extensions against exact stems. A stem hit is weak evidence, and a miss can be a rename or an uncaptured file. A global basename search would cover little and can send the reader to the wrong report. Solve report provenance at creation while the producer still knows which files it meant.

## Why the current pipeline lets this through

I traced bob-cli at `fe964125`. Paths in this section are relative to `src/native/highlights_ref/` unless stated otherwise.

- `create.rs` freezes the Markdown for ordinary creation, preserving the original parent as the resource path. `render_temp_pdf_from` (around lines 7555–7738) uses `markdown+autolink_bare_uris`, Pandoc and XeLaTeX. [Pandoc's resource path](https://pandoc.org/MANUAL.html#option--resource-path) helps it find images. A written link can still become a literal TeX `\href` to a filename.
- [Filter order matters](https://pandoc.org/lua-filters.html). Callouts and tables precede `code_catalog.lua`. It records targets with schemes, before the diagram swap, SVG guard and code/listen transformations. `diagrams.lua` and `image_guard.lua` act on **Image** nodes. A Markdown **Link** to the same pixels travels separately. The listen card already removes relative actions locally.
- `return_links.lua` only resolves `#…`. It already knows exact IDs, encoded IDs, GitHub-style aliases, missing targets, reading order, skip contexts, raised letters and return pills. It indexes Figures but only pairs eligible Headers, Divs and Spans. Its opt-out exits early. `docs/highlights-create.md` explicitly leaves other links untouched.
- `code_catalog.rs` maps invisible `bob-link-N` destinations to pages. That proves a locator exists. `pdf_links.rs` matches URI annotations for older catalogs. Neither checks that every clickable action is portable. `bob ref recatalog` leaves PDF bytes alone and skips already recorded arrays. It cannot repair the incident.
- Projected notes already resolve vault content and encode Obsidian links in `note_snapshot/{obsidian,resolve}.rs`. Web clipping resolves hrefs against each article in `scripts/web_clip/web_clip_render.py`. Raw PDF inputs are stamped. These routes have different authority over destinations.

## A page-break experiment that changed my recommendation

I rendered a synthetic Markdown fixture in private scratch with Pandoc 3.1.11.1 and XeTeX from TeX Live 2026. It had a linked PNG on page 1, a normal section link, an HTTPS link with query and fragment, a sibling guide, an SVG link, and a captioned PNG after enough vertical space to force it off page 2. I inspected the TeX, PDF actions, named destinations, image pages and text after two TeX passes.

| Variation | Result |
|---|---|
| Unmodified filename | `/URI (proof.png)`, reproducing the action in the recording |
| Give the Figure an ID | A local jump to `figure.1` at caption height, no paired return for this link |
| Put a target Div **around** the Figure | The pill and destination stayed on page 2. The image floated to page 3. This passed a superficial check that the destination existed. |
| Put the target Div **inside** the Figure, wrapping its content | The destination and pill floated with the image to page 3. The return pointed to page 1. |

I then tested a small scratch Lua pass between Bob's code/listen and return filters, using the actual callout, table, catalog, image guard and report filters. For this fixture it rewrote the unique image link, flattened unresolved local labels and preserved the URL. The reported pair count was two including the section. Only the HTTPS action remained in the URI list, byte-for-byte with query and fragment, with its catalog anchor on page 1. With `bob-return-links: false`, the forward jump still reached page 3 without pills. Duplicating the image suppressed the ambiguous jump. This was a renderer experiment, without a full Bob install, marker write or live Mac click.

To reproduce the placement test, put `[cropped screenshot](proof.png)` on page 1, force a new page, add a heading, `\vspace*{0.67\textheight}` and a short paragraph, then `![The screenshot.](proof.png){width=50%}` using a 1400 × 1000 PNG. Use 0.85-inch margins. Compare the two Div positions with Bob's return filter and TeX header. Inspect the results with `mutool show -g sample.pdf 'pages/*/Annots/*/A'`, `pdfinfo -dests sample.pdf` and `pdfimages -list sample.pdf`. The critical assertion is that the jump follows the image when it floats.

A separate fixture turned `child.pdf` into `/GoToR`, and even `//example.org/page` into a remote file action ending in `page.pdf` on this toolchain. **A URL-only test misses real failures.**

## The reading experience

Keep the author's sentence. In Highlights the ink on **cropped screenshot** is Bob's existing `#2F5E96`, with the existing raised letter inside the clickable phrase. The destination starts just above the picture. Leave the picture large and the caption unchanged. The small tinted return pill shares the figure's top edge. Keep one pill per inbound sentence, in reading order. The page and letter give a visible way back even after scrolling.

```text
  1   Message to send

      Paste the message below and attach the cropped screenshotᵃ.
                                                  │
                                 one click within this PDF
                                                  ↓
      ╭─────────╮
      │ ↩ p. 1ᵃ │
      ╰─────────╯
      ┌───────────────────────────────────────────────────┐
      │                  Usage screenshot                 │
      └───────────────────────────────────────────────────┘
      Figure 2. Two excerpts from Settings › Usage …
```

Use a real text label and normal focusable link annotation. The return letter and visible destination distinguish the interaction without relying on color. Keep pills out of headings, bookmarks and captions. Preserve the existing `return_links: true` marker and highlight cleanup in `return_links.rs` and `text.rs`. Give oversized figures enough vertical budget for the controls and caption. No global file appendix, repeated path badges, new reading toolbar or key legends printed permanently into a PDF.

**Taking the file.** Highlights' [image selection workflow](https://highlightsapp.net/how-to/mac/extract-image-from-pdf/) adds an annotation and requires Pro for export. A selection cannot guarantee the original file bytes. I would add one contextual **E · Export original** row to Bob Refs' existing ⌘Y Copy card. E is free in `Sources/RefsCore/RefsCopy.swift` at bob-mac-capture `f9e0fe51`. F already copies the PDF. Show the row only with verified files. Prefer the current page, counting both the referring sentence and the target figure. Preview the actual selection before any copy, even when only one file is present.

```text
  ORIGINALS                                      ● 1 ON THIS PAGE

  ▌ Cropped screenshot                              PNG   105 KiB
    Figure 2  ·  Mentioned on p. 1                         p. 3

    Return  Copy file                 ⇧ Return  Save a copy…
```

Return puts a file URL for a verified, safely named export copy on the pasteboard, using the same payload type as the PDF-file row. Never hand an editable store path to the destination app. Keep that copy alive through paste. Save a copy makes the file easy to pick from a browser upload dialog. No automatic attachment, upload or clipboard change on PDF click. A missing or changed original gives a short explanation and leaves the PDF usable. Confirm the file name, size, keyboard focus, selection contrast, accessible labels, light/dark appearance and successful paste into a real file chooser workflow on Mac. Preserve ⌘L and the existing HTTP(S)-only opener in `Sources/RefsCore/RefsLinks.swift`.

## Changes to the requirement

1. **Make every offered action defensible.** “Always works” can cover the destinations Bob generates and the files Bob retains. It cannot promise network availability, authentication, installed app handlers, or future third-party URLs. Do no link crawling at capture. Keep every authored label legible even when the action is removed.
2. **Treat viewing and obtaining as distinct actions.** I inferred the need to attach the original from the sentence in the clip. A jump is the best default on a reading surface. Byte-exact export completes the specific attachment workflow. Neither a same-stem substitution nor a screenshot of a screenshot qualifies as an original.
3. **Cover sibling documents from day one.** Count and explain every unresolved link, and handle verifiable targets. For other reports, introduce explicit producer-supplied identity. Do not ship heuristics that rely on the reader having the renderer's checkout.
4. **Apply this prospectively to Bob-authored layout.** Preserve imported PDFs, existing annotated readings and authored Markdown. The recorded reference already has one synced highlight. No fleet rewrite or silent replacement. Use a new reading from the original bundle if a corrected copy is desired. A saved `source.md` alone may lack every sibling file.

### Destination rules, in order

| Evidence | Reader outcome |
|---|---|
| Valid `#fragment` or proven self-path plus fragment | Route to the existing same-document resolver. Reject ambiguous or missing generated targets. Preserve existing authored ID behavior and decoration opt-out. |
| A relative asset with one surviving, exact figure match | Internal jump to that figure. Multiple inbound links can share it. Multiple copies of an image require an explicit target or an unambiguous identifier. |
| A verified vault note or attachment | Reuse the established [Obsidian open URI](https://obsidian.md/help/uri) builder and fragment rules where this is an app-bound reading. For portable external exports, keep the readable citation if the vault dependency cannot travel. |
| Sibling Markdown | Resolve against the source's own identity. If the producer supplies the exact snapshot digest and one eligible reading matches, offer the verified related reading. Label a note jump as such. Never map a report section to an unrelated heading in the reference note. Preserve the requested section as citation text if it cannot be addressed. |
| Local file retained but without a printed target | Keep label and a quiet file type in plain ink, available under Originals. For a producer-approved linked image with no embed, consider a short end figure only when explicitly requested. |
| Ordinary HTTP(S), mail, known app actions | Retain correctly formed targets including query, fragment and escapes. Respect configured Listen routing and existing explicit integrations. Separate a supported URI handoff from verified internal navigation. |
| Unknown scheme, unsafe file action, absolute machine path, missing, excluded, ambiguous or inaccessible target | Preserve inline formatting as ordinary text, with a safe basename if the label needs it. No clickable rectangle. Report the reason once per distinct target with occurrence count. Keep path details out of the reading surface. |

For the two SVG labels in the incident, a verified PNG preview may be offered separately as **View timeline** or **View flowchart** if the producer explicitly pairs them. Never relabel a PNG as SVG. Without proof, leave the SVG citation plain. For the previous guide, a digest match supports **Open reading note** if deliberately encoded for Bob. A note path may later change. For durable navigation, keep the digest in Bob's related-file metadata and resolve it again on demand. If stable navigation matters more than a direct app jump, show the citation and use the live lookup in Bob Refs. Do not make the PDF depend on a newly registered URL scheme.

## Implementation boundaries

### First release — reliable PDF navigation

1. **Use the render AST.** Add a small generic Markdown pass for plain Markdown and `-M`, including ordinary, listen, reread, overwrite and external output paths. Wire it through `write_render_filters`, `RenderFilters` and `render_temp_pdf_from`. Carry original image identity before `diagrams.lua` or the SVG guard changes an image. Resolve after the survival of the image is known, after the listen-card transformation and before `return_links.lua`. An SVG placeholder is ineligible. Keep this pass independent of the optional diagram prepass and the return opt-out. Preserve ordered list, table, footnote, caption, linked image and reference-style semantics. Never search-and-replace Markdown strings, code or raw PDF bytes.
2. **Match conservatively.** Normalize relative to the original source, even when rendering from frozen scratch. Split literal query and fragment first. Decode well-formed URL path segments once. Reject encoded separators, malformed escapes, controls and root escapes. Keep case, subdirectories and extensions significant. Require one provable identity. An unsupported fragment cannot silently disappear. A bare relative URL gets no inferred web host. For the first increment, matching a surviving embedded image can use its original lexical key with no new file reads. More complex cases need trusted input mapping.
3. **Anchor the rendered object.** For a qualifying single-image Figure put `pandoc.Div(figure.content, pandoc.Attr(fresh_id))` **inside** its content list. Point the referring Link at `#fresh_id`. Allocate a deterministic, collision-free namespace after indexing authored IDs. Preserve the author's Figure ID. This reuses existing tag order, skip rules and pill rendering. Treat inline-only and compound figures conservatively until their landing geometry has tests. With decoration disabled emit a plain working internal jump.
4. **Keep reference data coherent.** `code_catalog.lua` currently runs early. Keep new file records separate from URI ordinals. If translating to a supported URI or removing an unsafe URI, decide before URI recording or reconcile the final disposition by occurrence in `code_catalog_report.lua`. For an intentionally blocked authored URI preserve legacy exact-copy data where required, mark it copy-only, and never pretend its page anchor proves clickability. Keep `bob ref links REF N`, its raw bytes and existing IDs stable. Do not number file records among them. A `files` array can be additive and optional alongside `links`. Absent means unrecorded. Empty means checked and none. Cover the `no_links` plus files-only case independently.
5. **Check the actual actions.** Before paid narration or publication, reuse the loaded `lopdf` document where feasible. Extend the direct/indirect traversal in `pdf_links.rs` and `pdf_dests.rs` for Link rectangles, `/Dest`, `/A /GoTo`, `/URI`, `/GoToR` and `/Launch`. Check target existence, page bounds and expected figure page using an invisible independent locator inside the figure, analogous to `BobLinkAnchor`. Hyperref can name the actual PDF destination `section*.2`, so comparing the Markdown ID string to the PDF name is insufficient. Check return destinations and nonempty clickable regions. Group wrapped rectangles, preserving repeated links. A leaked machine-relative action or invalid generated jump is a render defect. Retry once with the affected links flattened if the occurrence is known, otherwise fail before installing a misleading PDF. Normal unresolved inputs should already have degraded gracefully.
6. **Keep diagnostics small.** Example for an input with one printed match and three unavailable siblings

```text
local files  ·  1 figure jump  ·  3 plain citations
  timeline.svg    Original unavailable. Supply the SVG or link the printed PNG.
  route.svg       Original unavailable.
  prior.md        No verified reading. Include its source identity.
```

Use short readable reasons and bounded detail, with counts on repeats. Keep existing `links:` summaries intact. Dry-run remains render-free and makes no claim about final annotations. Leave projected-note, meeting and web link resolution in their existing owners. Add fixture coverage and run the action audit in observation mode there before expanding enforcement. Keep pass-through PDFs out of the rewriting policy.

### Second release — original files and related readings

There is a privacy decision here. A link in Markdown does not authorize copying whatever it names into a synced vault. An image can contain metadata beyond what is visible on the page. Start with explicit, bounded producer-approved bundles. SASE can supply the exact assets associated with a report while creating it. The bundle needs logical target, expected digest, media type, safe display name and approved bytes or a verified reading identity. Treat any declaration inside untrusted Markdown as data. The producer or an explicit local selection supplies authority. For a report, resolve sibling names within that producer's project and captured revision. A label alone is insufficient, since I found two different explicit snapshots with the incident report's label. Match the parent Markdown digest before trusting its sibling map. Bob should work without SASE installed.

- Stage allowed bytes once and hash them before rendering. Read regular files beneath the authorized root without following symlinks out of it. Cap bytes per file and per reading, validate type and dimensions, and never follow nested links or execute an attachment. Start with PNG/JPEG and verified Markdown reading identities. Offer explicitly approved SVGs as inert file exports only after testing safe handling. Raw HTML, scripts and arbitrary paths remain citations. See [OWASP on path containment](https://owasp.org/www-community/attacks/Path_Traversal).
- Extend `source_store.rs` beside `source.md` and `code.json` with immutable digest-named blobs and a versioned manifest. The same Markdown can reference a changed screenshot. Key the file set by a digest over source identity, normalized entries and full blob digests. Bind the reading to that generation, for example by a named PDF destination carrying the file-set digest and a corresponding manifest key. Prove that the binding survives Highlights save and rename before relying on it. The existing `hash12` is derived from Markdown alone, `code.json` can refresh, IDs change on rename and annotation saves alter PDF bytes. None alone proves original-file identity. On mismatch, disable export and explain why.
- Account for actual Git tracking (`docs/vault-git-sync.md`), scoped commits, held intake, same-source overwrite, `overwrite/execute.rs` staging and recovery, immutable history and orphan detection. Test a second host after deleting the producer checkout. External `-o` has no managed store. Its internal jumps must be self-contained. A store warning must never leave a printed promise to download a file.
- Serve a typed listing and a digest-checked file selection through bob. For example, add optional file records to `bob ref links -f json` and a separate `-E/--export-file <opaque-id>` mode that writes one verified payload to stdout. Reject conflicts with a URI ordinal, JSON formatting or page filtering. Bind the selection to the requested reference and generation, revalidate at export and keep diagnostics on stderr. Swift renders the rows and handles the save panel or pasteboard. It never resolves Markdown paths. Old clients keep working and older bob versions simply omit the row.

This split follows `decisions:code-copy-reads-render-time-catalog`, `decisions:reference-sources-are-preserved-write-once`, `decisions:references-are-ingested-at-birth` and `decisions:open-pdf-writes-are-coordinated`. Consult `decisions:reference-renames-keep-identity` with its newer `decisions:reference-ids-follow-file-stems` rule, and `decisions:mac-capture-is-a-thin-client`. The proposed file-set store and export control are new design choices.

## Alternatives and release tests

| Option | Main advantage | Reason to decline as the default |
|---|---|---|
| Absolute `file:` URI, PDF base URL or sibling files in `lib/` | Small renderer change | Ties a reading to one filesystem or invents a second bundle to sync, rename and preserve. |
| Embedded PDF attachments | Original bytes could travel in one document | [PDF supports several file mechanisms](https://pdfa.org/files-inside-pdf). Reliable access and preservation through Highlights annotation saves still need proof. Reconsider if a single portable file becomes essential. |
| Custom Mac protocol or hosted redirect | One click could retrieve a verified original | Adds an app or service dependency and a new trust boundary for every click. The common figure case works offline today with a native destination. |
| Strip every local link | Removes the error fastest | Discards an exact, useful destination already on page 3. |
| Append everything recursively | Makes some reports self-contained | Expands private content, creates cycles, changes pagination and disrupts reading. |

**Release evidence I would require**

- Create a small incident-shaped fixture with two legitimate URLs, one matching image, two differently formatted source files and a sibling report. Include another with two figures sharing a name, explicit IDs, repeated and wrapped links, an SVG placeholder, a same-document self-link and `bob-return-links: false`. Cover spaces, UTF-8, escape sequences, missing files, path containment, duplicate basenames, raw actions, and a file mentioned only in code.
- Extend `create.rs::return_link_xelatex_render_pairs_pills_with_destinations` or add a sibling integration test. Run real Pandoc/XeLaTeX. Inspect both scratch and **stamped** bytes. Move the figure across a page boundary, assert that the forward target lands above the right image and that the pill returns to the originating line. Verify the catalog, exact URL payloads, original source hash, unchanged code block bytes, Listen button, marker and annotation cleanup. A missing renderer should be visible in CI.
- On the Mac, open a synced copy after the source directory is gone. Click the phrase in Highlights, return, select text across it, save, reopen and sync. Check placement at high zoom, valid external actions online, local jumps offline, no tag debris in the note, and no `-50` dialog. Repeat the basic jump in Preview and with an isolated external export. For original export, compare SHA-256 with the fixture, simulate an unavailable store and changed blob with unchanged Markdown, and check an older client. Compile and run the Mac repository's required checks before landing Swift.
- Record counts of verified jumps, explicit handoffs, retained originals and plain fallbacks by reason on representative fixtures. An empty clickable error count achieved by flattening every link is a regression. Require the positive screenshot jump, intact HTTPS links and the exact-file check separately.

The recording, read-only library measurements and local renderer tests support the design. I did not interact with a live Mac, test a Highlights save round trip, change a reading or implement product code.

## Recommended solution

**Ship the figure jump and final PDF action checks first.** A single click on “cropped screenshot” should land above Figure 2 and offer a quiet return to the sentence. Make every unresolved local citation readable, and tell the creator what was unavailable. Include verified sibling-report identity in the design from the start because most affected links lead to Markdown.

**Finish the attachment workflow with verified originals in Bob Refs.** Retain only explicitly supplied files, make the PNG available from either page and prove that the bytes survive sync. Keep the paper readable on its own and leave existing annotated copies untouched.
