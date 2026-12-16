# Every Link in a bob PDF Should Land: Design for `^fix-ref-pdf-links`

*Researcher: cld · 2026-12-16 · Task: `bob#^fix-ref-pdf-links` ("Fix `bob ref create` PDFs so
all links always work!")*

## TL;DR

The clip shows a click on **cropped screenshot** in
`lib/chat/claude_reset_support_request.pdf`. Highlights answers with *"The application
can't be opened. -50"*. The cause is structural, not a one-off. The Markdown route of
`bob ref create` passes every non-`#` link to the PDF as written
(`docs/highlights-create.md`, *Local links and return pills*: "Non-`#` links |
Untouched"). A relative path written for a git checkout, like
`claude_reset_support_request__evidence.png`, becomes a scheme-less `/URI`. A PDF reader
has no base for it, so it can never open, from any folder, on any host.

It is common. I scanned the link annotations of all **981** library PDFs. **241 PDFs (25%)
have at least one link that cannot work**: 1,279 relative-path links (in 236 PDFs), 10
false `file:line` autolinks, and 13 garbage `GoToR` actions. The largest class is links from a swarm synthesis to its
sibling reports (`…__cdx.md`, `…__cld.md`): **903 links in 182 PDFs**. Those files never
reach the vault.

**Recommendation.** Resolve every link at render time through one ladder, and never ship
a link bob has not checked. Each link ends up as one of four things:

1. a jump inside the PDF;
2. a web, mail, or phone link, kept as written;
3. an `obsidian://` link to something that exists in the vault: the live file, the
   **reference** the file became (opened in Highlights), or a **carried copy** that bob
   saves under `_generated/ref-files/` at render time;
4. plain text with a create-time warning, which is never a dead click.

A post-render **link gate** enforces the rule. A `bob ref doctor` audit and a coordinated
**relink** backfill fix the 241 existing PDFs. The reader sees no new visual chrome: links
look the same, and every one of them opens something.

## 1. What is actually broken

### 1.1 The clip

Frames from `vid/20261216_141606.mp4`, about 5 seconds long, show Highlights with
`claude_reset_support_request.pdf`. A click on the blue **cropped screenshot** raises the
macOS dialog *"The application can't be opened. -50"*. The PDF's link annotations
(`mutool clean -d` plus a `/URI` scan) contain:

| Link text | `/URI` in the PDF | What it should open |
| --- | --- | --- |
| Anthropic's reset guide, Claude, Settings › Usage, Anthropic's support guide | `https://…` (4) | works |
| cropped screenshot | `claude_reset_support_request__evidence.png` | the PNG (Figure 2 prints it) |
| Timeline SVG | `claude_reset_support_request__timeline.svg` | the vector original of Figure 1 |
| Flowchart SVG | `claude_reset_support_request__support_route.svg` | the vector original of Figure 3 |
| the Dec 15 guide to claiming a Weekly reset | `claude_weekly_reset_expiry.md` | **already a reference**: `lib/chat/claude_weekly_reset_expiry.pdf` |

Four of the eight URI links are dead. The source is
`.bob/ref-sources/chat/claude_reset_support_request--384223d71538/source.md`. Its
`code.json` origin is an ephemeral checkout at
`…/workspaces/bbugyi200/dev/dev_10/sase/repos/research/202612/…`. The store kept the
Markdown but none of the five files it links to.

### 1.2 The library survey

I ran a scan over every PDF in `~/bob/lib`, reading each `/URI` and each action subtype:

| Link class (target) | Links | PDFs | Today |
| --- | ---: | ---: | --- |
| `http(s)` | 8,447 | 421 | works (link rot aside) |
| `obsidian://open?vault=bob&file=…` (note snapshots) | 794 | 37 | works: **0 of 794 point at a missing file** |
| `mailto:` / `tel:` | 23 | 13 | works |
| Relative `.md`: **swarm sibling report** (`__cdx`, `__cld`, `__gem`, `__grk`, `__a`, `__final`, …) | 903 | 182 | **dead** |
| Relative `.md`: stem matches an **existing reference** | 284 | 99 | **dead** |
| Relative image (`png`, `svg`, `jpg`) | 49 | 14 | **dead** |
| Relative code or data (`py`, `sh`, `csv`, `json`, `tex`, `lua`, `mmd`, `patch`, `html`) | 26 | 12 | **dead** |
| Relative `.md` elsewhere (`../brief.md`, vault-ish paths) | 17 | 9 | **dead** |
| Bare text such as `file:line` turned into a link by `autolink_bare_uris` | 10 | 7 | **false link** |
| Directory link turned into a `GoToR` to `…/.pdf` by hyperref | 13 actions | 5 | **garbage** |

The two clean rows matter as much as the broken ones. The note-snapshot route already
resolves wikilinks into `obsidian://` URIs, and those links have **not drifted**. The
Markdown route has no equivalent, so the fix is mostly **parity**: give the Markdown route
the same render-time resolution and the same "unresolved means plain text" rule that the
note route (`note_snapshot/obsidian.rs`, `links_unresolved`) and the `#` filter
(`return_links.lua`, dead links) already follow.

### 1.3 Why render time is the only reliable moment

Of 706 saved source stores, **643 (91%) came from a SASE research-sidecar checkout**, and
**307 of those origin paths no longer exist** because workspaces are recycled. Whatever
the link points at must be captured **while bob is rendering**, or it is likely gone.

The same pattern holds when I check whether the existing 1,279 dead links could still be
repaired:

| Target recoverable today? | Links |
| --- | ---: |
| File still at the recorded origin path | 511 |
| Only in a research checkout's git history | 312 |
| No origin recorded (older PDFs or attached sources) | 406 |
| Unrecoverable | 50 |

## 2. Critique: is this a good idea?

**Yes, and it is more important than the task line suggests.** A quarter of the library
carries links that pop an OS error dialog. That teaches the reader that blue text in a bob
PDF is untrustworthy, which undercuts the code catalog, return pills, and copy-equals-click
work that bob has built. The swarm-sibling links are the most valuable ones to recover: a
synthesis cites "cdx found X", and the click to cdx's reasoning is exactly the move a
careful reader wants.

What I would change in the framing:

- **Don't fix the symptom by making relative paths resolve.** Moving or copying files next
  to the PDF in `lib/` does not help. The `/URI` string has no scheme and no base, and
  macOS rejects it before any folder lookup. It would also break the `lib/` rules that
  decision `reference-sources-are-preserved-write-once` spells out: "`lib/<stem>.md`
  conflicts with Highlights annotations; other files under `lib/` are indexed and walked."
- **Treat links as bob-authored output, not author passthrough.** The author wrote those
  links for a different medium: a git checkout viewed on GitHub or in an editor. bob is
  translating into a medium with no directory context, so bob owns every target it bakes
  in.
- **Assume baked links are permanent.** Once Highlights saves annotations into a PDF,
  rewriting it requires coordinated writes (decision `open-pdf-writes-are-coordinated`).
  A link target should therefore be something that will not move: content-addressed
  carried files, or a reference resolved by a stable key when it is clicked. A vault path
  that a rename or retype changes is the wrong choice.

### 2.1 Requirement adjustments (called out)

| # | Adjustment | Why |
| --- | --- | --- |
| **R1** | Restate the goal as **"every clickable link opens something useful; anything bob can't make open is printed as plain text."** Web link rot is out of scope. | "All links always work" cannot be guaranteed for third-party URLs. The honest guarantee is that bob never ships a dead **local** click. |
| **R2** | Scope is **every route bob renders**, not only `bob ref create report.md`. The Markdown and `-M` routes get the resolver; the note-snapshot route already conforms and only adopts the gate. | The defect is in the Markdown route, and the gate keeps all routes honest. |
| **R3** | Add a **backfill** for the 241 existing PDFs: report first, then repair with explicit approval. | The task says *all* links. New renders alone leave 1,279 dead links in the library. |
| **R4** | Include the **false-link** family: `file:line` autolinks and directory links that hyperref turns into `GoToR …/.pdf`. | Same bug class: text that looks clickable but can't open anything. |
| **R5** | **Exclude** PDFs that are stamped as-is (papers, docs, arXiv). | bob does not author their links. |
| **R6** | Add a **post-render link gate** as the enforcement mechanism. | Without it, "always" rots the next time someone adds a filter or raw LaTeX. |
| **R7** | Out of scope but seen in the same clip: the Highlights sidebar shows **`(null):`** above the marker note, because bob's marker `/Text` annotation has no `/T` author. | It is a cosmetic follow-up. Fixing it may affect sidecar parsing, so it needs its own check. |

## 3. Design principles

- **Intuitive: a link opens the thing its words name.** A link to a file opens that
  file. A link to a report that became a reference opens that reference's PDF in the same
  reader. A link to a vault note opens the live note. There are no surprise destinations.
- **Reliable: verify at render, carry what can vanish, key by identity.** bob resolves
  while the files still exist. It copies what lives in ephemeral checkouts and addresses
  references by a key that renames don't change. A gate then proves the result.
- **Beautiful: no new chrome.** Links keep the one ink color (`#2F5E96`) and the existing
  raised-letter tags for internal jumps. Nothing extra is printed to say which app a link
  opens. A link that can't land is printed as ordinary text, the same as dead `#` links
  today. The work is invisible until you click, and then it just works.

## 4. Options considered

| Approach | Verdict | Reason |
| --- | --- | --- |
| Copy targets next to the PDF in `lib/` so relative paths "work" | ✗ | The scheme-less URI fails anyway (-50). It also collides with the Highlights sidecar and `lib/` walkers (decision `reference-sources-are-preserved-write-once`). |
| Absolute `file://` URLs | ✗ | Renders happen on athena or apollo (`/home/bryan`) while reading happens on the Mac. The URLs break on move and need sandbox-sensitive opening from an App Store app. |
| PDF catalog `/URI /Base` | ✗ | Host-specific, and PDFKit support is undocumented. |
| Embed targets as PDF file attachments | ✗ | Already rejected: "Embedded PDF files add a coordinated PDF write path and may not survive Highlights saves" (decision `reference-sources-are-preserved-write-once`). |
| GitHub permalinks into the research repo | ◐ fallback only | Needs a network connection, a GitHub login, and the commit already pushed at render time. Research reports are often uncommitted when the synthesis renders, and the link opens a browser. Worth keeping only for files bob can't carry (§5.5, phase 5). |
| `highlights://…#page=N` URLs | ✗ | The only documentation is third-party and uses absolute paths. bob-plugins already avoids this scheme: page jumps go through `hammerspoon://bob-highlights-page` (`677b-ref-pdf-target-resolver.js`). |
| Render each sibling as its own reference | ✗ | Four extra PDFs and four reading tasks per swarm would clutter the library. |
| Inline siblings as appendices | ✗ | Swarm reports are long, so the synthesis PDF would grow several times over. |
| Strip every local link to plain text | ◐ floor only | Always safe, but it throws away 1,187 sibling and reference links that bob can make work. |
| **Render-time ladder + carried files + reference handler + gate** | ✓ | Works offline and needs nothing outside bob and the vault. Content-addressed targets survive renames, and it reuses existing bob and plugin machinery. |

## 5. Recommended design

### 5.1 The resolution ladder

bob resolves every link in document order, the first matching row wins, and fragments
(`#heading`) are kept wherever the destination supports them:

| # | Target | Result in the PDF | Notes |
| --- | --- | --- | --- |
| 0 | `#anchor` | Internal jump (existing return-link filter, unchanged) | Return pills and dead `#` links work as they do today. |
| 1 | URI with scheme `http`, `https`, `mailto`, `tel`, or `obsidian` | Kept as written | Same as today. |
| 2 | Any other scheme, e.g. bare `file:line`, `file:function` | **Plain text** | Bare autolinks only. An explicitly written `[x](foo:bar)` with an unknown scheme also becomes text, with a warning. |
| 3 | Relative or absolute path that resolves **inside the vault** (not a dot directory) | `obsidian://open?vault=bob&file=<path>[#frag]` | Opens the **live** file. A `.pdf` under `lib/` is handled as a reference (row 4). |
| 4 | Path that is **a bob reference's source**: (a) the file's sha256 matches a `.bob/ref-sources/*/*--<hash12>/source.md`; (b) its repo-relative path matches a stored `code.json` `source.origin`; (c) a unique reference id equals the file stem **and** the file's H1 equals that reference's title. A missing file may match by (b) or (c). | `obsidian://bob-ref?src=<hash12>&id=<ref id>` | Opens the **reference PDF in Highlights** (§5.3). This covers 284 links today, including `claude_weekly_reset_expiry.md`. |
| 5 | Existing file outside the vault, type **carriable** (`md`, `png`, `jpg`, `jpeg`, `gif`, `webp`, `svg`, `pdf`, audio, video) | Copy to `_generated/ref-files/…`, then `obsidian://open?vault=bob&file=_generated/ref-files/…[#frag]` | Covers 903 sibling links and 49 image links today (§5.2). |
| 6 | Anything else: missing file, directory, code or data type, over a size limit, or a git-ignored destination | **Plain text** + one `warning:` line | Never a dead click. |

Notes on the ladder:

- **Image links open the file, not the printed figure.** I weighed rewriting
  `[cropped screenshot](…evidence.png)` into a jump to Figure 2 and rejected it. The clip
  is the counterexample: the instruction says *attach* the cropped screenshot, so the
  reader needs the **file**, and the figure is already on the page. The same goes for
  `[Timeline SVG]`, which exists to reach the vector original that the PDF only prints as
  a PNG. One rule ("a link to a file opens that file") is also easier to predict than a
  rule with a figure exception, and it leaves the return-links contract untouched.
- **Vault before reference.** A live vault note is the better landing than a frozen print
  of it. Reference matching only applies to files outside the vault, which is where
  research reports live.
- **No fuzzy matching.** Row 4(c) needs both the exact stem and the title to agree, so
  `README.md` or `brief.md` never land on an unrelated reference. This follows the
  "nothing is fuzzed" stance of the `#` link resolver.

### 5.2 Carried files

**Where.** `_generated/ref-files/<ref_type>/<stem>--<hash12>/<repo-relative path>`.
`hash12` is the same digest that keys the source store
(`.bob/ref-sources/<ref_type>/<stem>--<hash12>/`), so each render's carried set sits
beside its source identity.

`_generated/` is the one existing vault folder with all four properties this needs:

1. **Obsidian can open files in it.** It is not a dot directory, and Obsidian cannot open
   anything under `.bob/`.
2. **bob walkers skip it** (`ALWAYS_EXCLUDED_NOTE_DIRECTORY_NAMES` in `src/native.rs`,
   plus the ad-hoc skips in stats, prose, and gmail).
3. **Obsidian search, graph, and quick switcher skip it** (`userIgnoreFilters:
   ["_generated/", …]`).
4. **Vault git syncs it** for every carriable type (the `.gitignore` allowlist covers
   `*.md`, images, `*.pdf`, audio, and video).

A new top-level folder would need all four changes made by hand; reusing `_generated`
needs none.

**Layout.** Files keep their path relative to the source's **git toplevel**, or relative
to the source directory when the source isn't in a repo. Two things follow:

- Links between carried files keep resolving inside Obsidian. A sibling report links to
  the other siblings, which are carried too.
- The file name the reader sees in Obsidian's tab (`…__cdx.md`, `…__evidence.png`) is the
  one the author wrote.

A path that escapes the toplevel goes down the ladder.

**Closure.** Carry the files that the document links to, plus **one hop of embedded
images** for each carried `.md`, so a sibling report renders with its figures in
Obsidian. Further links inside a carried file are not chased. Bound the carry at about
200 files and reuse the attachment guards (`docs/attachments.md`): warn at 50 MiB, refuse
at 95 MiB, and run `git check-ignore` on every destination. A refused file drops to
ladder row 6.

**Write-once.** Matching bytes are reused, and a mismatch refuses replacement. Stores
from older renders stay as history, as with `.bob/ref-sources`.
`bob ref rename`/retype never move carried files. That is the point: links already baked
into PDFs keep working after a rename. This matches decisions
`reference-sources-are-preserved-write-once` and
`note-snapshots-freeze-the-print-source-set` (keep what the print read before
rendering).

**Manifest and commit.** Add an additive `files` array to `code.json` version 1, one
record per resolved local link target:

```json
{"n": 3, "target": "claude_reset_support_request__evidence.png", "kind": "carried",
 "path": "_generated/ref-files/chat/claude_reset_support_request--384223d71538/202612/claude_reset_support_request__evidence.png",
 "sha256": "…", "bytes": 182334}
```

`kind` is one of `vault`, `reference`, `carried`, or `unlinked`; an `unlinked` record
carries a `reason`. Create-time intake commits the carried paths in the **same scoped
commit** as the PDF, note, and task (decision `references-are-ingested-at-birth`). A
queued create leaves them for `bob ref scan -i` to commit, the same way audio companions
travel.

Also add `source.repo` (`remote`, `path`, `commit`) to `code.json`. Row 4(b) and any
later GitHub fallback can then match exactly instead of guessing from workspace paths.

### 5.3 Reference links: `obsidian://bob-ref`

Baking `obsidian://open?file=ref/chat/<stem>.md` would work today, but `bob ref rename`
and retype both move that path, and the PDF that holds the link cannot easily be
rewritten. Instead, add a third read-only handler beside `bob-goto-task` and
`bob-open-notes` in bob-navigation-hotkeys (`src/490-plugin-lifecycle.js`):

```text
obsidian://bob-ref?src=<hash12>&id=<ref id>[&page=<n>]
```

**Resolution, at click time, against the live vault:**

1. Find the reference note whose `source_markdown` contains `--<hash12>/`. Rename never
   moves a source store, so this key survives renames and retypes.
2. Otherwise, find the reference whose frontmatter `id` equals `id`.
3. Otherwise, show the notice *"Bob: reference not found — <id>"*.

**Landing.** Call the existing `openReferencePdfPath(source_pdf, {page})`
(`677-plugin-ref-pdf-open.js`). It already opens the PDF in Highlights
(`open -b net.highlightsapp.universal`), jumps pages through Hammerspoon, and announces
*"Opening <title> in Highlights"*. When the platform isn't macOS, or the reference has no
PDF yet, it opens the reference note instead.

The handler is roughly 80 lines plus tests, almost all of it reused. The cost is a brief
Obsidian focus flash before Highlights comes forward, which is acceptable for a jump
across documents. Leave `page=` empty in v1. The PDF's named destinations are
`section.N`, not heading slugs (checked in this PDF). A later phase can record
heading-to-page anchors in `code.json`, so a link like
`sase_rename_new_name_shortlist.md#critique-of-the-plan-itself` lands on the right page.

### 5.4 False links

- **Bare autolinks.** Pandoc gives them class `uri`. A bare autolink becomes a link only
  if its scheme is `http`, `https`, `mailto`, `ftp`, or `obsidian`; any other scheme
  stays text. This fixes `file:line`.
- **Directory targets** (a trailing `/` or a path that is a directory) go to row 6. This
  removes hyperref's `GoToR …/.pdf`.

### 5.5 The link gate (what makes "always" true)

After every render and before filing, read the PDF's link annotations. The `pdf_links.rs`
module already walks them for the code catalog. Then assert:

- `/URI` uses only the row-1 schemes;
- each `obsidian://open` `file=` path exists, or is planned in this render's carry set;
- each `bob-ref` names a reference that resolves;
- each `/GoTo` destination exists in the name tree;
- there are no `/GoToR`, no `/Launch`, and no scheme-less URIs.

A violation means a filter bug or raw LaTeX `\href`. At that point the fresh PDF has not
been filed or annotated, so bob may safely **remove the offending `/A`** with lopdf and
print `warning: removed a link that could not open: <uri> (p. N)`. Tests assert zero gate
findings across the fixture corpus, and the same classifier powers the doctor (§6).

### 5.6 What the user sees

`create` output gets one new line after `links:`, shown only when the document has local
links:

```text
files: 3 carried (412.6 KiB) · 1 reference · 1 unlinked
warning: link "data/derived/race_odds.csv" printed as text: bob carries only files Obsidian can open (csv)
```

- `--dry-run` prints the same plan without copying anything.
- `bob ref links <ref>` lists the resolved local links: kind, original target, and
  landing. Copy still equals click, because the swap filter runs **before** the code
  catalog records links.
- No new flags. Frontmatter `bob-local-links: false` mirrors the existing
  `bob-return-links: false` opt-out.
- Document it in `docs/highlights-create.md` with a "Local file links" table in the style
  of the return-links eligibility table.

### 5.7 Pipeline placement

Follow the **collect → resolve in Rust → swap** pattern that Mermaid diagrams already use
(`diagrams_collect.lua` → `diagrams.rs` → swap filter):

1. A collect pass, ideally sharing the diagrams collect run, writes every `Link` and
   bare autolink with its target, its context (caption or body), and the autolink flag.
   This keeps pandoc's own reading of the Markdown, which is the reason behind decision
   `code-copy-reads-render-time-catalog`: no second Markdown parser.
2. Rust resolves each target through the ladder. It hashes files, looks up references,
   plans the carry, and applies size and sync guards.
3. A `local_links.lua` swap filter rewrites the targets. It runs **before**
   `code_catalog` (so link records hold the final URL) and **before** `return_links`.

## 6. Backfill: the 241 PDFs already in the library

- **Phase A: audit (read-only).** Extend `bob ref doctor` with a link check that reuses
  the gate classifier and prints counts by class and the worst PDFs. My survey script is
  a working prototype.
- **Phase B: relink (writes, needs approval).** For each broken `/URI`, recover the
  target. Try the origin path (511 links), then the research checkout's git history
  (`git show <rev>:<path>`, 312 links), then a reference stem match (much of the 406 with
  no origin). Carry or link as in §5.1. Rewrite **only the `/URI` string** in place
  through coordinated `.forMerging` writes (decision `open-pdf-writes-are-coordinated`).
  Layout and annotations are untouched, and annotated PDFs are never re-rendered.
  Unrecoverable targets (about 50) and false autolinks lose their `/A` and become inert
  text. The command is a dry run unless `-a`, with one scoped commit. A new subcommand
  (`bob ref relink`) or `doctor --fix links` needs a pass through the CLI rules memory
  first.

Rewriting about 240 PDFs that may be annotated is a bulk write, so Bryan should approve
the actual run after reading Phase A's report.

## 7. Phasing

| Phase | Repo | Scope | Size |
| --- | --- | --- | --- |
| 1 | bob-plugins | `obsidian://bob-ref` handler, docs page beside `open-notes-uri.md`, unit tests | S |
| 2 | bob-cli | Ladder, carry store, false-link fixes, gate, `files:` line, `code.json` `files` and `source.repo`, docs | L |
| 3 | bob-cli | `bob ref doctor` link audit | S |
| 4 | bob-cli | Coordinated relink backfill | M |
| 5 (optional) | bob-cli | Heading-to-page anchors for `bob-ref&page=`; GitHub-permalink fallback or an "attached files" appendix for code and data files (26 links today) | M |

Ship phase 1 before phase 2 starts baking `bob-ref` links. Phase 2 alone fixes every new
PDF, including a re-render of the one in the clip. bob-cli ships on the daily release
train (decision `bob-cli-releases-ride-a-daily-train`), so the `code.json` additions must
stay additive at version 1.

**Mac acceptance (once, by hand):** in Highlights, click

- one carried `.md`,
- one carried `.png`,
- one `bob-ref` link with Obsidian closed and one with it open,
- one `obsidian://open` vault link.

The existing 794 `obsidian://` links suggest Highlights passes custom schemes through, but
the cold-launch `bob-ref` path is new.

## 8. Risks and open questions

- **Obsidian indexes carried `.md`.** `_generated/` is excluded from search and graph, and
  bob walkers skip it. Dataview and Tasks still see the files. Research reports rarely
  carry `#task`, which is the task filter, so the risk is low.
- **A carried file edited by hand in Obsidian** diverges from its `sha256`. Doctor should
  report it, not fight it.
- **Vault growth.** About 4 siblings × 50 KB per synthesis, plus images: tens of MB over
  the library's life, well under the attachment limits.
- **PDFKit changes.** Apple's DTS reproduced a 27-beta bug in which PDFKit serializes
  runtime-created `/GoTo` arrays wrongly ([forum thread
  844399](https://developer.apple.com/forums/thread/844399)). bob's links are written by
  xelatex, and the vault is on macOS 26.5, but this argues for the gate and for the doctor
  re-checking after OS upgrades.
- **Open question for Bryan:** should a link to a **reference** open its PDF in Highlights
  (my recommendation, to keep reading in one app) or its reference note in Obsidian (to
  land on the reference's hub)? The handler can honor either; I'd pick the PDF.

## 9. Decisions consulted

- `reference-sources-are-preserved-write-once`: why the carry is content-addressed and
  write-once, and why `lib/` placement and PDF embedding are rejected.
- `code-copy-reads-render-time-catalog`: why resolution runs inside the pandoc render
  (collect and swap), and why records extend `code.json`.
- `references-are-ingested-at-birth`: carried paths join the scoped intake commit.
- `open-pdf-writes-are-coordinated`: the only allowed path for the backfill.
- `note-snapshots-freeze-the-print-source-set`: precedent for freezing what a print read.
- `bob-cli-releases-ride-a-daily-train`: no version edits; the contract stays additive.

Once accepted, this deserves its own record, for example *"Links in bob PDFs land or
print as text"*, covering the ladder, the carry location, and the `bob-ref` key.

## 10. Recommended solution

Implement a **render-time link resolver with a post-render gate**, in this order:

1. **bob-plugins:** add the read-only `obsidian://bob-ref?src=<hash12>&id=<id>` handler.
   It reuses `openReferencePdfPath` to open the reference's PDF in Highlights.
2. **bob-cli:**
   - Give the Markdown and `-M` routes the ladder: `#` → known schemes → live vault file
     → bob reference → carried copy in `_generated/ref-files/<type>/<stem>--<hash12>/` →
     plain text.
   - Restrict bare autolinks to known schemes.
   - Record every outcome in `code.json` (`files`, `source.repo`).
   - Commit carried files with the reference.
   - Run the link gate on every PDF before filing.
3. **bob-cli:** add a `bob ref doctor` link audit, then, with Bryan's approval, a
   coordinated `/URI`-only relink of the 241 existing PDFs. At least 823 of the 1,279
   dead targets (64%) are recoverable from the origin path or git history, only 50 are
   known lost, and the 406 without a recorded origin need a reference match or become
   text.

In the clip's PDF:

- **cropped screenshot** opens the PNG Bryan needs to attach;
- **Timeline SVG** and **Flowchart SVG** open the vector originals;
- **the Dec 15 guide** opens `claude_weekly_reset_expiry.pdf` in Highlights.

Nothing new appears on the page, and none of the links raises an error.

---

*Method notes.* The video frames were extracted with ffmpeg. The link survey used
`mutool clean -d` plus `/URI` and `/S` scans of all 981 PDFs in `lib/` (scripts kept in
the session scratch, not committed). The recoverability check used `code.json` origins
and `git cat-file`/`git log` in the research checkouts. I read the code in
`src/native/highlights_ref/{create.rs, image_guard.lua, return_links.{rs,lua},
pdf_links.rs, pdf_dests.rs, diagrams.rs, note_snapshot/{resolve,obsidian}.rs}`,
`src/native.rs`, `docs/highlights-create.md`, `docs/attachments.md`, the vault
`.gitignore` and `.obsidian/app.json`, and bob-plugins'
`bob-navigation-hotkeys/src/{490-plugin-lifecycle,677-plugin-ref-pdf-open,677b-ref-pdf-target-resolver}.js`
and `docs/{open-notes-uri,goto-task-uri}.md`. External: [Protocol Launcher's Highlights
page](https://protocol-launcher.vercel.app/apps/highlights.html) (third-party `highlights://`
syntax) and [Apple Developer Forums thread 844399](https://developer.apple.com/forums/thread/844399).
