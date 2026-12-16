# Fix `bob ref create` PDFs so every remaining clickable link works

- **Researcher:** grk
- **Date:** 2026-12-16
- **Swarm suffix:** `__grk`
- **Question:** How should Bob implement `bob#^fix-ref-pdf-links` so it is intuitive, reliable, and beautiful? Is the plan a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `bob#^fix-ref-pdf-links` (created 2026-12-16 14:17, type FIX, Next) with screen recording `vid/20261216_141606.mp4`; filed PDF `lib/chat/claude_reset_support_request.pdf`; write-once source `.bob/ref-sources/chat/claude_reset_support_request--384223d71538/{source.md,code.json}`; sibling ref `ref/chat/claude_weekly_reset_expiry.md`; `docs/highlights-create.md` (Local links and return pills, Code and link catalog); `src/native/highlights_ref/{create.rs,return_links.lua,code_catalog.lua,image_guard.lua,pdf_links.rs,pdf_dests.rs,note_snapshot/obsidian.rs,note_snapshot/view.rs}`; glossary Reference Note, Ref Card, Ref Panel, Copy Chip; decisions `code-copy-reads-render-time-catalog`, `reference-sources-are-preserved-write-once`, `open-pdf-writes-are-coordinated`, `mac-capture-is-a-thin-client`, `reference-renames-keep-identity`, `note-snapshots-freeze-the-print-source-set`; `cli_rules.md`; `docs.md`; prior research `research:202610/ref_create_pdf_return_links` (shipped pairing), `research:202610/highlights_tab_switcher` (`highlights://` URL scheme). Apple Community thread on Preview refusing relative local PDF hyperlinks.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Where a PDF link click should go | 750.862 × 958 px | 86.9% |

## Bottom line

**Build it. The task is right, and the video is a real product bug.** Clicking a blue “cropped screenshot” link in Highlights raises macOS dialog **“The application can’t be opened. -50”**. That is Launch Services refusing a schemeless URI. The PDF still contains four of them. Do not try to make relative file paths work as PDF hyperlinks. Convert every remaining click into something Highlights can honor, and demote the rest to plain text.

The current return-link feature (`docs/highlights-create.md`, `return_links.lua`) already does the right thing for same-document `#` fragments: pair them, and render dead targets as Span. Relative Markdown paths are explicitly **untouched** there and **omitted** from the code catalog (`is_uri_target` requires a scheme). Pandoc/hyperref still emits them as `/URI` annotations. That split is the bug.

**Recommended solution in one paragraph:** Add one render-time resolver, shared by every pandoc-born `bob ref create` route (plain `.md`, `-M`, projected snapshot). After diagrams swap and before return-link pairing, rewrite each schemeless target: an image already embedded in this PDF becomes an in-document GoTo (then gets a return pill); a stem that is already a library PDF becomes `highlights://<id>`; anything else becomes plain text plus a `warning:`. After XeLaTeX, walk annotations and strip any URI that still lacks a scheme so a filter miss cannot ship a -50 click. Do not rewrite `source.md`. Do not bulk-re-render the library. Do not add a CLI flag that preserves broken relative URIs.

## The goal is a good idea

The recording is five seconds of Highlights on `claude_reset_support_request.pdf` (Page 1 of 4, captured 2026-12-16T12:39-0500, parent `dev`). Bryan clicks the blue phrase **cropped screenshot**. macOS answers with error -50.

![Highlights shows “The application can’t be opened. -50” after a click on the blue “cropped screenshot” link.](fix_ref_pdf_links_always_work__grk_assets/highlights_error_minus50.png)

A blue, underlined, clickable lie is worse than plain text. Fixing it is a good idea because:

1. The reader is already in Highlights. A click should either jump in this PDF, open another Highlights tab, open a real `https`/`mailto`/`obsidian` URL, or do nothing visible.
2. Return pills already taught the “jump and come back” gesture for `#` links. File-to-figure jumps should reuse it.
3. The sibling note `claude_weekly_reset_expiry.md` is already a captured library PDF. That click has a native Highlights home.

## What the video PDF actually contains

Route: plain Markdown (`code.json` `"route": "markdown"`). Origin: an ephemeral SASE workspace (`…/dev_10/sase/repos/research/202612/claude_reset_support_request.md`). Renderer: pandoc 3.1.11.1 → XeLaTeX. Producer was later overwritten by Highlights’ marker write (`macOS Version 26.5 Quartz PDFContext, AppendMode 1.1`); the link annotations survived.

| Annotation | Action | Works in Highlights? |
| --- | --- | --- |
| TOC “Message to send” | `/GoTo` `section.1` | Yes |
| TOC “What the evidence shows” | `/GoTo` `section.2` | Yes |
| TOC “Following up” | `/GoTo` `section.3` | Yes |
| “Anthropic’s reset guide” | `https://support.claude.com/…` | Yes |
| “Claude” | `https://claude.ai/` | Yes |
| **“cropped screenshot”** | **`claude_reset_support_request__evidence.png`** (no scheme) | **No: -50** |
| “Timeline SVG” | `claude_reset_support_request__timeline.svg` | No: -50 |
| “Settings › Usage” | `https://claude.ai/settings/usage` | Yes |
| “Anthropic’s support guide” | `https://support.claude.com/…` | Yes |
| “Flowchart SVG” | `claude_reset_support_request__support_route.svg` | No: -50 |
| “the Dec 15 guide…” | `claude_weekly_reset_expiry.md` | No: -50 |

`code.json` recorded only the four `https` URLs. The four relative targets are invisible to `bob ref code` and to the Copy card, and they are the four that crash.

The PNG/SVG files were found at render time (`--resource-path`): the three raster figures are XObjects in the PDF (`Im0`, `Im1`, `Im2`). They were **not** copied into `.bob/ref-sources/` (only `source.md` and `code.json` live there) and they are **not** sitting next to `lib/chat/claude_reset_support_request.pdf`. A `file://` rewrite to the origin path would die with the workspace. A relative URI resolved against the PDF’s directory would look for files that were never installed.

The sibling Markdown **is** a library PDF: `lib/chat/claude_weekly_reset_expiry.pdf`, id `claude_weekly_reset_expiry`, captured the previous day.

## Critique of the plan

The task text is one line: “Fix `bob ref create` PDFs so all links always work!” That goal is right. Taken literally, it over-promises.

### What the one-liner gets right

- The failure is in the **rendered PDF**, not in Obsidian, not in the sidecar, not in Bob Refs.
- “Always” is the right reliability bar for **clicks that remain**. A remaining blue link that throws -50 is a defect.

### What it gets wrong or leaves open

1. **“All links” includes foreign PDFs.** Local PDF / arXiv / URL-PDF routes stamp bytes bob did not typeset. Rewriting those annotations is a different product, and it fights `decisions:open-pdf-writes-are-coordinated` (whole-PDF writes, hold when uncertain). Scope the FIX to **bob-rendered** PDFs: plain `.md`, `-M`, projected snapshots, and (if a schemeless URI ever appears) Chrome-print articles.

2. **“Always work” cannot mean “every authored path is openable.”** The origin of this capture is gone. SVG mermaid sources are not files in `lib/`. A relative `other.md` that was never captured has nowhere to go. The honest rule is: **no remaining clickable annotation may fail.** Unresolvable targets become ordinary text, the way dead `#` links already do.

3. **Copying assets next to the PDF is the wrong reliability strategy.** Preview/PDFKit on macOS does not honor relative local hyperlinks (Apple Community, 2024–2025: `my.pdf` and `./my.pdf` both fail; the suggested workaround is a full `file://` URL). Highlights is a PDFKit client. Installing siblings under `lib/chat/` would also pollute the Highlights library with raw PNGs.

4. **Setting a PDF Base URI** (`URI` dictionary) is the PDF-spec way to resolve relatives. PDFKit still hands the string to Launch Services. Error -50 is `paramErr` on an invalid URL. A Base URI does not make `claude_reset_support_request__evidence.png` a valid URL.

5. **The snapshot projector is not a sufficient fix.** `match_markdown_link` in `obsidian.rs` already turns `[[wikilinks]]` into `obsidian://` and `#` fragments into `LinkTarget::Internal`. Non-hash Markdown links become `LinkTarget::Url(path)` with the raw path, scheme or not. This capture never went through the projector (`route: markdown`). A projector-only patch would miss the video.

6. **There is no new CLI verb here.** `cli_rules.md` reserves new subcommands for a noun with a membership rule. This is a render contract. Extend the existing `links:` summary. Do not add `bob ref links`.

## Explicit requirement adjustments

These replace the literal task wording. Each is a change, called out as such.

1. **Reliability invariant, not “every href succeeds.”** After a successful render, every remaining `Link` annotation is one of: in-document `/GoTo`, or `/URI` whose string has a scheme Highlights/Launch Services can open (`https`, `http`, `mailto`, `obsidian`, `highlights`). Schemeless, `file:`-relative, and `/Launch` of a missing path are defects.

2. **Dead means plain text.** An unresolvable relative path is a Span, black body ink, plus one `warning:` line. It is not a blue click. This matches today’s dead `#` policy in `docs/highlights-create.md`.

3. **File-to-figure is an in-document jump.** `[cropped screenshot](foo.png)` when `![…](foo.png)` (or same-stem `.svg`/`.png` mermaid pair) is already printed becomes `#<figure-id>`, then the existing return-link filter tags it and plants `↩ p. N` on the figure. The reader stays in Highlights, at the picture they asked for, and can come back. That is the video.

4. **Sibling `.md`/`.pdf` that is already a reference becomes `highlights://<id>`.** Same spelling Bob already writes in sidecars (`highlights://stem#page=1`) and that Highlights registers (`research:202610/highlights_tab_switcher`; `open -g highlights://<stem>#page=N` is a known opener). Do not auto-capture the sibling. Do not emit `file://` as the primary action (default PDF app may be Preview).

5. **Write-once source stays byte-identical.** `decisions:reference-sources-are-preserved-write-once`. Rewrites happen in the pandoc AST, like return pills and mermaid swaps. `source.md` is not a patch target.

6. **Existing library PDFs change only on create or `-f overwrite`.** Same rule as return links. No bulk rewrite, no scan that restamps annotated PDFs.

7. **No opt-out that preserves -50.** `bob-return-links: false` may still skip pills. It must not skip the schemeless ban. A document that asks to keep broken relative URIs is asking to ship the video.

8. **Chrome-print and stamped-as-is PDFs are out of v1** except for the post-render stripper if it is cheap to run on every bob-written PDF. Do not promise to repair publisher links inside an arXiv PDF.

## Options considered

| Option | Why it loses |
| --- | --- |
| A. Copy assets next to the PDF and keep relative hrefs | PDFKit does not resolve them; `lib/` grows junk; origin assets are ephemeral |
| B. Rewrite to `file://` absolute origin paths | Origin is a numbered workspace; gone after the agent exits |
| C. PDF Base URI / hyperref `baseurl` | Still schemeless or relative; Launch Services still throws -50 |
| D. `/GoToR` to a sibling PDF in the same folder | Same Preview/PDFKit relative-file failure mode |
| E. Snapshot-projector-only rewrite | Misses the plain `.md` route that produced the video |
| F. Post-process annotations only (strip or retarget with lopdf) | Can ban -50, cannot assign figure ids or plant return pills, cannot keep catalog in sync |
| G. **AST resolver + annotation safety net** | Wins: one filter for every pandoc route, reuses return pills, catalog sees real URIs, stripper cannot ship a miss |

## Recommended solution

![Four decisions send a click to an unchanged URL, a return-link pair, an in-document jump, Highlights, or plain text.](fix_ref_pdf_links_always_work__grk_assets/figure.png)

**Caption:** A remaining click is either a real URL, a jump inside this PDF, a Highlights library open, or not a click. Relative paths never reach Launch Services.

### 1. One Lua filter, one place in the pipeline

Today’s pandoc order in `create.rs`:

1. callouts
2. table_layout
3. code_catalog (records URI links; **skips schemeless**)
4. diagrams (mermaid/SVG → raster)
5. image_guard (SVG embeds → PNG or placeholder)
6. code_break
7. **return_links** (`#` only; “Non-`#` links \| Untouched”)
8. code_catalog_report
9. glyph fallback

Insert **`file_links.lua` after image_guard and before return_links.** Diagrams and SVG-to-PNG have already produced the figures the resolver should jump to. Return-links then sees the new `#figure-id` targets and pairs them. `image_guard.lua` already has `is_local` (schemeless, not `#`, not `//`) — reuse that test.

Rust passes one metadata map, `bob-library-ids`, stem → Highlights id, built from the reference library at render time (id follows stem per `decisions:reference-ids-follow-file-stems`; for this FIX they are the same on the video pair).

### 2. Classification (the figure)

For each `Link` whose target is local:

1. **Normalize** the path: strip `<>`, query, fragment; percent-decode; take basename and stem.
2. **Embedded image?** If any `Image`/`Figure` in this document has the same path, same basename, or same stem with a raster/SVG swap (`.svg` ↔ `.png`/`.jpg`), give that figure an explicit identifier if it lacks one and rewrite the link to `#id`.
3. **Library PDF?** If the stem (`.md`/`.pdf` stripped) is in `bob-library-ids`, rewrite to `highlights://<id>` (page 1; no `#page=` unless the authored fragment named a page).
4. **Else** replace the Link with its content inlines (dead) and record `{target, text, reason}`.

Leave `https`, `http`, `mailto`, `obsidian`, `highlights`, and `#…` alone. Return-links continues to own `#`.

Worked example, this PDF:

| Authored | Becomes |
| --- | --- |
| `[cropped screenshot](…__evidence.png)` | `#fig-evidence` → tagged + `↩ p. 3` on Figure 2 |
| `[Timeline SVG](…__timeline.svg)` | `#fig-timeline` (same stem as the PNG figure) |
| `[Flowchart SVG](…__support_route.svg)` | `#fig-support-route` |
| `[the Dec 15 guide…](claude_weekly_reset_expiry.md)` | `highlights://claude_weekly_reset_expiry` |
| the four `https` links | unchanged |
| TOC `#` section links | unchanged pairing |

### 3. Catalog follows the PDF

`decisions:code-copy-reads-render-time-catalog`: the catalog is what the PDF actually contains. Today `code_catalog.lua` records links **before** diagrams and skips non-URIs, so the four crashing targets are absent and would stay absent after a late rewrite.

Have `code_catalog_report.lua` (already last in the catalog pipeline, already sees return-link edits) do a **final URI walk** of the AST and emit those as `links[]`. Rewritten `highlights://` entries appear on the Copy card. In-document `#` links stay out of the URI catalog (return-links owns them). Relative leftovers are gone, so they stay out.

### 4. Annotation safety net

`pdf_links.rs` already walks `/Annots` for `/URI`. After XeLaTeX, before the Highlights marker stamp:

- Every `/URI` whose string has no `scheme:` is stripped (annotation removed).
- Count them on the `links:` line as `· N stripped` when nonzero. Treat nonzero as a test failure; in production it is a warning, not a hard create failure, so a weird hyperref edge cannot block filing.

`create.rs` already has `goto_dest_names` in its render tests. Extend that walker. The marker stamp (`decisions:open-pdf-writes-are-coordinated`) keeps annotations today (this PDF’s URIs survived AppendMode); tests should assert they still do after the stripper runs.

### 5. `links:` summary

Extend the existing line, do not add a command. Example:

```text
links: 4 paired (3 targets) · 1 library · 4 https
```

Dead and stripped only when nonzero, same voice as `· N via GitHub-style slugs`. Snapshot and `-M` routes share the line. No new flag. `bob-return-links: false` still prints `links: off (bob-return-links: false)` for **pairing**, and still prints library/https/dead counts, and still bans schemeless URIs.

### 6. Snapshot projector

No required change for v1. The Lua filter covers projected Markdown too, including `[text](note.md)` that `match_markdown_link` currently stores as `LinkTarget::Url(path)`. A later consistency patch can resolve those earlier to `ObsidianUri` when the target is a vault note that is **not** a library PDF; it must not fork a second classifier. One table of stems, one filter.

### 7. Beauty bar

- Same `BobLinkInk` (`#2F5E96`). File-to-figure links pick up the raised letter tag and the pill row already specified for headings. A figure that is cited grows the same `↩ p. Nᵃ` row the heading would.
- Dead paths lose color. No grey “broken link” underline.
- Library opens stay in Highlights, in a tab, the way Bob Refs Return already does.
- Do not invent a second pill language for `highlights://`. External URLs stay untagged, as today.

### 8. What not to build

- A `bob ref doctor` library-wide schemeless scan is useful and should be a follow-up, not this FIX. Annotated PDFs cannot be quietly rewritten (`open-pdf-writes-are-coordinated`).
- A `bob://` URL scheme in Mac Capture. Thin client (`decisions:mac-capture-is-a-thin-client`); Highlights already has a scheme.
- Auto-ingest of dangling relative `.md` files at create time. Capture is explicit (`-P`, parent, reading task).
- Rewriting inbound `highlights://` inside old PDFs when a reference is renamed. `decisions:reference-renames-keep-identity` already says copied `obsidian://` / `highlights://` URIs cannot be updated. Same cost as bookmarks.

## Tests that prove it

Reuse the video document as a fixture (small, four broken URIs, three figures, one sibling ref).

1. **Schemeless ban.** After render, `uri_annotations` contains zero targets that fail `^[A-Za-z][A-Za-z0-9+.-]*:`.
2. **Figure jump.** The annotation over “cropped screenshot” is `/GoTo` to the evidence figure’s dest, not a URI. Return-link report counts it as paired. Clicking is a Mac acceptance check; CI asserts dest name and page.
3. **Stem match.** `[Timeline SVG](….svg)` GoTo’s the PNG figure of the same stem.
4. **Library open.** `[…](claude_weekly_reset_expiry.md)` is URI `highlights://claude_weekly_reset_expiry` (with or without `#page=1`, pick one and freeze it in the contract).
5. **Dead path.** `[missing](no-such-file.md)` is not an annotation; stderr has `warning:`; `links:` shows `· 1 dead`.
6. **https unchanged.** The four Anthropic/Claude URLs remain byte-identical.
7. **Write-once.** `source.md` digest is unchanged across `-f overwrite` of the PDF.
8. **Catalog.** `code.json` `links[]` includes the `highlights://` entry and the https entries; it still omits `#` and omits the dead path.
9. **Stamp.** Marker write leaves the new GoTo and `highlights://` annotations in place (extend the existing lopdf stamp tests).
10. **Return-links off.** `bob-return-links: false` still rewrites file-to-figure to GoTo (forward jump, no pills) and still strips schemeless leftovers.

Mac-only acceptance, same spirit as coordinated writes (key off until the click is watched):

- Click “cropped screenshot” → Figure 2, zoom preserved, pill returns.
- Click the Dec 15 guide → Highlights opens `claude_weekly_reset_expiry` (existing tab if already open, per tab-switcher research).
- Click `https://claude.ai/` → browser.
- Error -50 does not appear.

## Docs

`docs/highlights-create.md` “Local links and return pills” currently says non-`#` links are untouched and that relative paths are not catalogued. Both sentences become false. Update that table: relative paths are classified; catalog records post-rewrite URIs. `just docs-gen` for any help-text change on the `links:` line. No README change (`docs.md`).

## Risks

- **Figure id collisions.** Pandoc implicit-figures ids come from alt text. Assign explicit `bob-file-<stem>` ids in the filter when rewriting, and let return-links treat a duplicated id as it already does (forward link, no pills, warning).
- **`highlights://` from a PDF URI click.** Sidecar Markdown clicks and `open -g` are proven; PDFKit URI actions go through Launch Services the same way. The Mac acceptance test is the gate. Fallback, only if that test fails: `obsidian://open?vault={vault}&file=ref/…/{id}.md` (already emitted by snapshots, definitely registered). Do not fall back to `file://`.
- **Rename of the target PDF.** Old PDFs keep the old `highlights://` stem. Same class of staleness as copied URIs. Accept it.
- **Stripper vs. blue text.** If the filter misses and the stripper removes the annotation, hyperref may have already colored the words. That is why the filter is the beauty path and the stripper is a test-backed backstop, not the product.

## Verdict

Take the FIX. Narrow “all links always work” to **bob-rendered PDFs, no remaining clickable annotation may fail, unresolvable paths become text.** Implement it as a render-time classifier in front of the return-link filter, plus an annotation stripper. The video’s click becomes a jump to Figure 2 with a return pill. That is the intuitive, reliable, and beautiful version of the request.
