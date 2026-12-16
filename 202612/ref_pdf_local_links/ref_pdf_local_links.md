# Local links in `bob ref create` PDFs: land or print as text

> **Research query:** What is the best way to implement the `^fix-ref-pdf-links` task
> in `~/bob/bob.md` so the feature is intuitive, reliable, and beautiful? Critique the
> plan (is it a good idea, and would a different approach be better?), clearly call
> out any justified requirement adjustments, and end with a recommended solution.

![Fixing broken PDF links infographic: 241 of 981 PDFs had at least one dead link; the proposed fix resolves links while the files still exist, prints unresolved links as plain text, and checks the finished PDF before filing](ref_pdf_local_links_infographic.png)

## Bottom line

**Build it.** All three researchers independently reached the same core verdict, and I
agree: this is a real, structural product bug, not a one-off. The recommended shape is
a **render-time [link-resolution ladder](#the-resolution-ladder) plus a post-render
[link gate](#the-link-gate)**, with a small `obsidian://bob-ref`
[handler](#reference-links) in bob-plugins, a content-addressed
[carry store](#carried-files) under `_generated/ref-files/`, and a separately-approved
[backfill](#backfill) for the existing library.
The honest restatement of "all links always work" is: **every clickable link in a
bob-rendered PDF opens something useful; anything bob cannot make open is printed as
plain text, never a dead click.**

## The diagnosis

All three reports agree; key facts re-verified.

The task's screen recording (`vid/20261216_141606.mp4`) shows Highlights on
`lib/chat/claude_reset_support_request.pdf`. A click on the blue phrase **cropped
screenshot** raises the macOS dialog *"The application can't be opened. -50"* — Launch
Services' `paramErr` for an unusable URL. The PDF contains eight `/URI` annotations:
four working `https` links and four scheme-less relative paths
(`…__evidence.png`, `…__timeline.svg`, `…__support_route.svg`,
`claude_weekly_reset_expiry.md`). A scheme-less `/URI` has no base to resolve against
(RFC 3986 §5.1), so it can never open — from any folder, on any host.

Why the pipeline ships it (verified in bob-cli at `26d8d2db`):

- The Markdown route passes every non-`#` link through unchanged.
  `docs/highlights-create.md:699` says so explicitly: "Non-`#` links | Untouched."
  `return_links.lua` resolves only `#` fragments (and already renders dead `#` targets
  as plain-text Spans — the exact policy this design extends to paths).
- `code_catalog.lua` records only targets with a scheme (`is_uri_target`), so the four
  broken links are also invisible to `bob ref code`, `bob ref links`, and the Copy
  card.
- Pandoc/hyperref happily emits relative targets as `/URI`, and also turns bare
  `file:line` text into false autolinks and directory targets into garbage `/GoToR`
  actions.
- The render origin is an ephemeral SASE workspace. cld measured that 91% of the 706
  saved source stores were born in research-sidecar checkouts and 307 of those origin
  paths are already gone. **Render time is the only reliable moment to resolve a
  local link.**

[The screenshot-link catalog diagram](#figure-screenshot-in-the-catalog) contrasts
today's relative screenshot path, which skips the catalog but reaches the PDF, with a
proposed pre-catalog rewrite giving the Copy card and PDF one Obsidian link.

<div id="figure-screenshot-in-the-catalog">

```mermaid
---
title: "Why does the catalog miss the broken PNG link?"
accDescr: "Today a relative PNG path skips the catalog but reaches the PDF. The proposed rewrite would give the catalog and the PDF the same Obsidian link."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 18
    wrappingWidth: 240
---
flowchart TD
  subgraph NEXT["Proposed"]
    direction TB
    P2["`**Screenshot link**<br/>Link to the saved PNG`"]
    C2["`**Catalog**<br/>Records the Obsidian link`"]
    PDF2["`**PDF**<br/>Uses the same link`"]
    P2 -.->|"Catalog the links"| C2
    C2 -.->|"Render the PDF"| PDF2
  end
  subgraph NOW["Today"]
    direction TB
    P["`**Screenshot link**<br/>Keep the relative path`"]
    C["`**Catalog**<br/>Skips paths without a scheme`"]
    PDF["`**PDF**<br/>Click gives error −50`"]
    P -->|"Catalog the links"| C
    C -->|"Render the PDF"| PDF
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class P,P2 focus
  class C,PDF risk
  class C2,PDF2 outcome
  class P2,C2,PDF2 proposed
  style NOW fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Rewriting the screenshot link before cataloging would let the Copy card and PDF point to the same saved PNG._

</div>

**Scale.** cld scanned all 981 library PDFs: **241 PDFs (25%) carry at least one link
that cannot work** — 1,279 relative-path links, 10 false `file:line` autolinks, 13
garbage `GoToR` actions. The dominant class is links from a swarm synthesis to its
sibling reports (903 links in 182 PDFs); 284 more links point at files that are
**already captured references**. cdx's independent sample (368 agent-report PDFs,
measured with different tools and cohort rules) agrees on shape: ~1 in 6 affected,
with Markdown targets 87% of the broken rows. The two clean classes matter too: 794
baked `obsidian://open` links from the note-snapshot route have **zero** drift, and
8,447 `https` links work. The fix is largely *parity*: give the Markdown route the
same render-time resolution and the same "unresolved means plain text" rule the
snapshot route and the `#` filter already follow.

## Critique of the plan

The task is a good idea and more important than its one line suggests: a quarter of
the library pops an OS error dialog on click, which teaches the reader that blue text
in a bob PDF is untrustworthy — undercutting return pills, the code catalog, and
copy-equals-click. But the literal wording over-promises. The following adjustments
are **explicit requirement changes**, each argued in at least one report and adopted
here:

| # | Adjustment | Source |
| --- | --- | --- |
| R1 | Restate the guarantee: every remaining click opens something; unresolvable targets print as plain text plus a create-time warning. Third-party web link rot is out of scope. | all three |
| R2 | Scope is every **bob-rendered** route (plain `.md`, `-M`, projected note snapshots). PDFs stamped as-is (papers, arXiv, URL-PDFs) are excluded — bob does not author their links. | cld, grk |
| R3 | Treat links as **bob-authored output, not author passthrough**: the author wrote them for a git checkout; bob translates into a medium with no directory context, so bob owns every target it bakes. | cld |
| R4 | Include the false-link family: bare `file:line` autolinks become links only for known schemes; directory targets are demoted. | cld, grk |
| R5 | Rewrites happen in the pandoc AST only. `source.md` stays byte-identical (write-once store), and no raw string-replace over Markdown or PDF bytes. | all three |
| R6 | Add a **post-render link gate** so "always" cannot rot when a filter or raw LaTeX slips a bad action through. | all three (cdx "check the actual actions", cld "link gate", grk "safety net") |
| R7 | The existing library needs a separately-approved **backfill**; new renders alone leave 1,279 dead links in place. Audit first, writes only with Bryan's approval. | cld (cdx and grk urge caution; see [Tests and acceptance](#tests-and-acceptance)) |
| R8 | No opt-out may preserve a scheme-less URI. A frontmatter `bob-local-links: false` may disable rewriting/carrying, but then paths print as text — never as broken clicks. | grk (reconciled with cld's opt-out) |

Follow-up seen in the same clip, out of scope here: Highlights' sidebar shows
`(null):` above bob's marker note because the marker `/Text` annotation carries no
`/T` author. Cosmetic; needs its own check against sidecar parsing (cld).

## The consolidated design

Principles, merged from the three reports:

- **Intuitive** — a link opens the thing its words name: a file link opens that file,
  a link to a report that became a reference opens that reference's PDF in the same
  reading app, a vault path opens the live note. No surprise destinations.
- **Reliable** — resolve while the files still exist (render time), carry what can
  vanish, key cross-document links by an identity renames cannot move, and prove the
  result with a gate over the actual PDF annotations.
- **Beautiful** — no new chrome. Links keep the one ink (`#2F5E96`); nothing on the
  page says which app opens what; a link that cannot land loses its color and reads as
  ordinary prose, exactly like dead `#` links today. The work is invisible until the
  click, and then it just works.

### The resolution ladder

Resolve every link in document order; first matching rung wins; fragments are kept
where the destination supports them.

![Four decisions route each rendered link to today's behavior, an obsidian:// landing, a carried copy, or plain text.](ref_pdf_local_links__final_assets/figure.png)

**Caption:** A click in a bob-rendered PDF is either today's proven behavior (a `#`
return-link pair or a real URL), an `obsidian://` landing on the live file or on a
reference's PDF, a carried copy of a file that would otherwise vanish, or plain text —
never a dead click. Dashed nodes are new behavior. (Rendered with mermaid-cli 12.0.0
under the Highlights PDF config; 808.8 × 1058 px, fit 80.7%.)

| # | Target | Result in the PDF |
| --- | --- | --- |
| 0 | `#anchor` | Internal jump via the existing return-links filter, unchanged (pills, dead-`#`-to-text, `bob-return-links` opt-out all preserved). |
| 1 | Scheme `http`, `https`, `mailto`, `tel`, `obsidian` | Kept as written, byte-exact including query and fragment. |
| 2 | Any other scheme (incl. bare `file:line` autolinks) | Plain text; explicit unknown-scheme links also get a warning. |
| 3 | Path resolving **inside the vault** (not a dot directory) | `obsidian://open?vault=bob&file=<path>[#frag]` — the live file. A `.pdf` under `lib/` falls through to rung 4. |
| 4 | Path that is **a bob reference's source**: (a) file sha256 matches a `.bob/ref-sources/*/*--<hash12>/source.md`; (b) repo-relative path matches a stored `code.json` `source.origin`; or (c) unique reference id equals the file stem **and** the file's H1 equals that reference's title | `obsidian://bob-ref?src=<hash12>&id=<ref id>` — opens the reference's PDF in Highlights ([Reference links](#reference-links)). Covers 284 links today, including the clip's `claude_weekly_reset_expiry.md`. |
| 5 | Existing file outside the vault of a **carriable** type (`md`, `png`, `jpg`, `jpeg`, `gif`, `webp`, `svg`, `pdf`, audio, video) | Copy into `_generated/ref-files/…` ([Carried files](#carried-files)), then `obsidian://open` on the copy. Covers the 903 sibling-report links and 49 image links. |
| 6 | Anything else: missing file, directory, code/data type, over size caps, git-ignored, or path-containment failure | Plain text + one `warning:` line per distinct target with occurrence counts. |

Matching is conservative (cdx's rules): normalize against the original source
directory, split query/fragment first, percent-decode well-formed segments once,
reject encoded separators, control characters, symlink escapes, and paths that leave
the source's git toplevel. No fuzzy matching: rung 4(c) requires stem **and** title to
agree so `README.md` never lands on an unrelated reference — the same "nothing is
fuzzed" stance as the `#` resolver.

### Carried files

`_generated/ref-files/<ref_type>/<stem>--<hash12>/<repo-relative path>`, where
`hash12` is the digest that already keys the source store. I verified all four
properties cld claimed make `_generated/` the only folder that needs zero changes:
Obsidian can open files there (not a dot directory); bob walkers skip it
(`src/native.rs:8`); Obsidian search/graph skip it (`.obsidian/app.json`
`userIgnoreFilters`); and the vault `.gitignore` allowlist syncs every carriable type
(`!*.md`, `!*.png`, `!*.svg`, `!*.pdf`, `!*.mp3`, `!*.m4a`, `!*.mp4`).

- Files keep their path relative to the source's git toplevel, so links **between**
  carried siblings keep resolving inside Obsidian, and tab titles show the names the
  author wrote.
- Carry the document's link targets plus **one hop of embedded images** per carried
  `.md` (a sibling report renders with its figures); no deeper chase. Bound at ~200
  files; reuse the attachment guards (warn ≥ 50 MiB, refuse ≥ 95 MiB —
  `docs/attachments.md:37-39`) and `git check-ignore` on every destination. A refused
  file drops to rung 6.
- **Write-once**: matching bytes are reused; a mismatch refuses replacement; renames
  and retypes never move carried files — that is the point: baked links keep working.
  Matches `decisions:reference-sources-are-preserved-write-once` and
  `decisions:note-snapshots-freeze-the-print-source-set`.
- Manifest: an additive `files` array in `code.json` v1 (one record per resolved
  local target: `target`, `kind` ∈ `vault`/`reference`/`carried`/`unlinked`, landing
  `path`, `sha256`, `bytes`, `reason` for unlinked), plus `source.repo`
  (`remote`, `path`, `commit`) so rung 4(b) and the backfill can match exactly.
  Carried paths join the same scoped intake commit as the PDF, note, and task
  (`decisions:references-are-ingested-at-birth`); queued creates leave them for
  `bob ref scan -i`, like audio companions.
- cdx's privacy caution is folded in as guards rather than as its heavier
  producer-manifest machinery: carry only files the rendered document itself links
  (plus the one image hop), under the containment rules above, into a private,
  Bryan-only vault. If reports ever carry third-party-sensitive material, revisit
  with cdx's explicit producer-approved bundle design.

### Reference links

**Via `obsidian://bob-ref`.** Baking `obsidian://open?file=ref/chat/<stem>.md` would
work today but break on `bob ref rename`/retype, and a baked PDF cannot be rewritten.
Instead, add a third read-only protocol handler beside `bob-goto-task` and
`bob-open-notes` (both verified in bob-navigation-hotkeys
`src/490-plugin-lifecycle.js:564-569`):

```text
obsidian://bob-ref?src=<hash12>&id=<ref id>[&page=<n>]
```

At click time it finds the reference whose `source_markdown` contains `--<hash12>/`
(the hash12 segment survives renames), falls back to frontmatter `id`, then shows a
"reference not found" notice. Landing reuses `openReferencePdfPath(path, options)`
(verified at `src/677-plugin-ref-pdf-open.js:455`), which already opens the PDF in
Highlights, jumps pages via Hammerspoon, and falls back to the note when there is no
PDF or no macOS. Roughly 80 lines plus tests, almost all reused.
[The rename-survival diagram](#figure-reference-after-rename) traces the proposed
handler's lookup order: source hash first, then reference ID, with either match
reaching the PDF or note and two misses ending in a notice.

<div id="figure-reference-after-rename">

```mermaid
---
title: "How would a reference link survive a rename?"
accDescr: "The proposed handler checks the stable source hash first and the reference ID second. Either match opens the PDF in Highlights on macOS or falls back to the note."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 250
---
flowchart TD
  LINK["`**Proposed reference link**<br/>Stable hash and fallback ID`"]
  HASH{{"`**Source hash matches?**`"}}
  ID{{"`**Reference ID matches?**`"}}
  MAC{{"`**PDF and macOS available?**`"}}
  MISS["`**Show notice**<br/>Reference not found`"]
  READ["`**Open PDF**<br/>In Highlights`"]
  NOTE["`**Open note**<br/>In Obsidian`"]
  LINK -.->|"On click"| HASH
  HASH -.->|"No"| ID
  HASH -.->|"Yes"| MAC
  ID -.->|"No"| MISS
  ID -.->|"Yes"| MAC
  MAC -.->|"Yes"| READ
  MAC -.->|"No"| NOTE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class HASH,ID,MAC decision
  class LINK,READ,NOTE outcome
  class MISS risk
  class LINK,HASH,ID,MAC,MISS,READ,NOTE proposed
```

_A stable source hash would survive renames, and either match would open the PDF in Highlights or fall back to the note._

</div>

Why not grk's `highlights://<id>` directly? It needs no plugin work, but it is
rename-fragile (stem changes orphan it), its syntax is documented only by third
parties, bob-plugins already avoids it for page addressing
(`677b-ref-pdf-target-resolver.js` routes page jumps through
`hammerspoon://bob-highlights-page`), and a `highlights://` URI fired from a PDF click
is unproven — whereas `obsidian://` from PDF clicks is proven by 794 baked links with
zero drift. Keep `highlights://` as the recorded fallback if Mac acceptance surprises.

### The link gate

After XeLaTeX and before filing/stamping, walk the fresh PDF's annotations
(`pdf_links.rs` already does this for the catalog; `pdf_dests.rs` for destinations)
and assert: `/URI` uses only rung-1 schemes plus `obsidian`; every
`obsidian://open` path exists or is in this render's carry plan; every `bob-ref`
names a resolvable reference; every `/GoTo` destination exists in the name tree; no
`/GoToR`, no `/Launch`, no scheme-less URI. A violation means a filter bug or raw
LaTeX `\href`; the PDF is not yet filed or annotated, so bob strips the offending
action with lopdf and warns (`warning: removed a link that could not open: <uri>
(p. N)`). In tests, any gate finding is a failure; in production it is a warning so a
hyperref edge cannot block filing. An empty error count achieved by flattening every
link is a regression — tests must also assert the *positive* outcomes (cdx).
[The link-gate checks diagram](#figure-pdf-link-checks) separates the two proposed
paths: production strips a bad action and warns, while tests fail on a bad action or
on missing expected links.

<div id="figure-pdf-link-checks">

```mermaid
---
title: "What would fail the proposed PDF link checks?"
accDescr: "In production, bob would strip a bad PDF action and warn before filing. In tests, either a bad action or the loss of expected links would cause failure."
config:
  flowchart:
    rankSpacing: 32
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  BAD["`**Bad PDF action**<br/>A relative URL survives`"]
  LOST["`**Expected links missing**<br/>Even if all actions are gone`"]
  STRIP["`**Remove the bad action**<br/>Warn and continue filing`"]
  FAIL["`**Test fails**<br/>Either finding is enough`"]
  BAD -.->|"In production"| STRIP
  BAD -.->|"In tests"| FAIL
  LOST -.->|"In tests"| FAIL
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class BAD,LOST,FAIL risk
  class STRIP focus
  class BAD,LOST,STRIP,FAIL proposed
```

_A bad action would trigger a warning before filing, and tests would also catch a PDF that lost its expected links._

</div>

### Pipeline placement

Verified current filter order in `create.rs` (`render_temp_pdf_from`, ~line 7584):
callouts → table_layout → **code_catalog** → diagrams swap → image_guard →
code_break → return_links → code_catalog_report → glyph fallback.

Follow the collect → resolve-in-Rust → swap pattern the Mermaid diagrams already use
(`decisions:code-copy-reads-render-time-catalog`: no second Markdown parser):

1. A collect pass (sharing the diagrams prepass where possible) records every `Link`
   and bare autolink with target and autolink flag.
2. Rust resolves each target through the ladder: hashes files, queries the reference
   library, plans the carry, applies guards.
3. A `local_links.lua` swap filter rewrites targets in the main render. Because this
   design generates **no figure jumps** ([Image links](#image-links)), the swap does
   not depend on diagram or image-guard outcomes, so it can run **before
   `code_catalog`** — the catalog and Copy card then record final URIs with no
   reconciliation pass. (If the figure-jump alternative is ever adopted, the filter
   must instead run after `image_guard` with a final URI walk in
   `code_catalog_report.lua`, as grk and cdx detail.)

### What the user sees

- One new create-output line after `links:`, only when local links exist:
  `files: 3 carried (412.6 KiB) · 1 reference · 1 unlinked`, plus per-target
  `warning:` lines with short readable reasons.
- `--dry-run` prints the same plan without copying (and stays render-free).
- `bob ref links` (which **exists** — `ref_library::cli::links_command()`; grk's
  report was wrong to say otherwise) keeps its contract: existing URI ordinals and
  raw-byte output stay stable; resolved local-link records are additive (`files`
  array; absent = unrecorded, empty = checked-and-none). No new subcommand and no new
  flag — consult `cli_rules.md` before any CLI surface change.
- Frontmatter `bob-local-links: false` disables rewriting and carrying; paths then
  print as plain text (never as raw relative URIs — [R8](#critique-of-the-plan)).
- Docs: update the "Local links and return pills" table in
  `docs/highlights-create.md` (two sentences there become false), add a "Local file
  links" eligibility table in the same style, `just docs-gen` for help-text changes.

## Resolved disagreements

These are the lead calls.

### Image links

**Open the file, not a figure jump.** grk and cdx both rewrite
`[cropped screenshot](…evidence.png)` into an in-document jump to the printed figure
(with a return pill); cld opens the original file. **I side with cld, for the
incident's own reason:** the sentence under the click says *attach* the cropped
screenshot. A jump to Figure 2 — already visible a page away — leaves the user unable
to complete that task (Highlights image selection re-encodes pixels and needs Pro; it
cannot yield the original bytes, as cdx itself documents). Opening the carried PNG in
Obsidian puts the actual file one drag away. It also honors labels honestly
(`Timeline SVG` opens the SVG, not a PNG printed from it), keeps **one** predictable
rule ("a link opens the thing its words name"), leaves the return-links contract
untouched, and simplifies pipeline placement
([Pipeline placement](#pipeline-placement)). The figure-jump alternative is
well-specified in the grk and cdx reports (including cdx's page-float experiment
showing the anchor Div must sit *inside* the Figure content) should Bryan prefer it —
but then the "obtain the original" need still requires the carry store or cdx's Bob
Refs export row anyway. Default: **file-open.**

### Reference landing

**`obsidian://bob-ref`, not `highlights://`.** Rationale in
[Reference links](#reference-links). Default: **the handler**, shipped in bob-plugins
before bob-cli starts baking such links. Within the handler, a reference click opens
the **PDF in Highlights** (reading stays in one app), not the reference note — cld's
open question, decided here; the handler could honor a `&note=1` variant later if
Bryan wants hub landings.

### Sibling reports

**Carry them, don't drop or re-capture them.** grk demotes non-reference siblings to
text; cdx defers carrying to a second release behind producer-approved bundles; cld
carries at render time. The sibling class is **70% of all broken links** and exactly
the click a careful reader wants ("cdx found X" → read cdx's reasoning), so dropping it
fails the task's spirit; auto-capturing four extra references per swarm would clutter
the library; and cdx's own render-time experiments show the files must be grabbed
while they exist. **Carry wins**, with cdx's containment guards folded in
([Carried files](#carried-files)).

### Backfill

**Audit in-scope, writes separately approved.** cld's survey proves at least 823 of
1,279 dead targets (64%) are recoverable (511 still at origin, 312 in
research-checkout git history); grk and cdx both warn against bulk rewrites of
possibly-annotated PDFs. Consolidated: a read-only `bob ref doctor` link audit
(reusing the gate classifier) ships with this work; the `/URI`-string-only relink
runs later, dry-run by default, through coordinated `.forMerging` writes
(`decisions:open-pdf-writes-are-coordinated`), one scoped commit, **only after Bryan
reads the audit and approves**. Unrecoverable targets and false autolinks lose their
`/A` and become inert text.
[The backfill-approval diagram](#figure-existing-pdf-repairs) shows how the audit and
the default dry run would leave PDFs unchanged, while an approved coordinated write
would replace recoverable addresses and remove unusable actions.

<div id="figure-existing-pdf-repairs">

```mermaid
---
title: "When could an existing PDF change?"
accDescr: "The proposed audit is read-only. Even after approval, relinking defaults to a dry run. Only a coordinated write can repair a destination or remove a bad action."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  AUDIT["`**Proposed audit**<br/>Read-only PDF check`"]
  OK{{"`**Did Bryan approve?**`"}}
  MODE{{"`**Dry run?**<br/>Default for relinking`"}}
  HOLD["`**PDFs unchanged**<br/>No writes`"]
  TARGET{{"`**Recoverable link?**`"}}
  FIX["`**Relink**<br/>Change only the address`"]
  DROP["`**Remove action**<br/>Leave the text in place`"]
  AUDIT -.->|"After review"| OK
  OK -.->|"No"| HOLD
  OK -.->|"Yes"| MODE
  MODE -.->|"Yes"| HOLD
  MODE -.->|"No, coordinated write"| TARGET
  TARGET -.->|"Yes"| FIX
  TARGET -.->|"No, or false autolink"| DROP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class OK,MODE,TARGET decision
  class AUDIT,HOLD focus
  class FIX,DROP outcome
  class AUDIT,OK,MODE,HOLD,TARGET,FIX,DROP proposed
```

_Only an approved write would change existing PDFs, repairing recoverable links and leaving unrecoverable targets and false autolinks as plain text._

</div>

## Phasing

| Phase | Repo | Scope | Size |
| --- | --- | --- | --- |
| 1 | bob-plugins | `obsidian://bob-ref` handler + docs beside `open-notes-uri.md` + unit tests; `bob plugins sync` | S |
| 2 | bob-cli | Ladder (collect/resolve/swap), carry store, autolink + directory fixes, link gate, `files:` line, `code.json` `files` + `source.repo`, scoped-commit intake, docs | L |
| 3 | bob-cli | `bob ref doctor` link audit (read-only) | S |
| 4 | bob-cli | Coordinated relink backfill, approval-gated | M |
| 5 (optional) | bob-cli / bob-mac-capture | Heading→page anchors for `bob-ref&page=`; Bob Refs "Originals" export row (byte-exact file export from the Copy card, cdx's design); GitHub-permalink fallback for non-carriable code/data (26 links today) | M |

Ship phase 1 before phase 2 bakes its first `bob-ref` link. bob-cli rides the daily
release train (`decisions:bob-cli-releases-ride-a-daily-train`): no version edits,
additive `code.json` contract, `!` only if a contract must break (none should).

## Tests and acceptance

CI (fixture shaped like the incident PDF — four broken URIs, three figures, one
sibling reference — plus cdx's hostile fixture: duplicate basenames, UTF-8, encoded
separators, missing files, symlink escapes, wrapped links, `bob-return-links:
false`):

1. Zero scheme-less URI annotations after render (regex `^[A-Za-z][A-Za-z0-9+.-]*:`);
   no `/GoToR`, no `/Launch`.
2. The sibling-reference link is exactly `obsidian://bob-ref?src=…&id=…`; carried
   links point at existing `_generated/ref-files/` paths; bytes match recorded
   sha256.
3. `https` links stay byte-identical, including query and fragment.
4. Dead path → no annotation, body ink, `warning:` on stderr, counted on the summary
   line.
5. `file:line` bare text never becomes a link; directory links are demoted.
6. `source.md` digest unchanged across `-f overwrite`; carried store write-once
   (changed bytes refuse replacement).
7. `code.json` `links[]` holds post-rewrite URIs (catalog = PDF truth); `files[]`
   records every outcome; older-client JSON stays parseable.
8. Marker stamp preserves the new annotations (extend existing lopdf stamp tests);
   return-link pairing counts unchanged on `#` fixtures.
9. Gate findings are test failures; positive outcomes (counts of carried, reference,
   kept links) are asserted so flatten-everything cannot pass.

Mac acceptance, once, by hand: click one carried `.md`, one carried `.png`, one
`bob-ref` link with Obsidian closed and one with it open, one vault `obsidian://open`
link, one `https` link; confirm no -50 dialog; save annotations in Highlights, sync,
reopen, re-click. Verify Obsidian actually renders a carried `.svg` acceptably (else
drop `svg` from the carriable list and let it hit rung 6).

## Risks and open questions

Each comes with a recommended default.

1. **Image-link behavior** — file-open vs figure-jump ([Image links](#image-links)).
   *Default: file-open.*
2. **Reference click landing** — PDF in Highlights vs note in Obsidian. *Default:
   PDF in Highlights.*
3. **`obsidian://open` on non-Markdown files** (PNG/SVG) from a PDF click — expected
   to open Obsidian's file view; unproven from Highlights. *Default: keep; verify in
   Mac acceptance; fallback is carrying only `.md` and demoting images to rung 6.*
4. **Obsidian indexes carried `.md`** (Dataview/Tasks still see `_generated/`).
   Research reports rarely carry `#task`. *Default: accept; doctor reports
   hand-edited carried files (sha mismatch) rather than fighting them.*
5. **Vault growth** — ~4 siblings × 50 KB per synthesis plus images; tens of MB over
   the library's life, under attachment guards. *Default: accept with the
   [carried-files](#carried-files) caps.*
6. **PDFKit regressions** (Apple forum thread 844399 shows PDFKit can mangle
   runtime-created GoTo arrays in a beta). bob's annotations are xelatex-written; the
   gate plus a doctor re-run after OS upgrades covers drift. *Default: accept.*
7. **Backfill writes touch ~241 possibly-annotated PDFs.** *Default: audit ships;
   writes wait for Bryan's explicit go after reading the audit
   ([Backfill](#backfill)).*
8. **Missing gem report.** One quarter of the swarm's perspective is absent
   ([Inputs and provenance](#inputs-and-provenance)). *Default: proceed; three
   independent reports converged on the same architecture, which is strong agreement
   evidence.*

## Decisions consulted and a new record proposed

Consulted: `reference-sources-are-preserved-write-once` (write-once carry, no `lib/`
placement, no PDF embedding), `code-copy-reads-render-time-catalog` (resolve inside
the pandoc render; catalog = PDF truth), `references-are-ingested-at-birth` (carried
paths join the scoped intake commit), `open-pdf-writes-are-coordinated` (the only
path for the backfill; marker stamp preserved annotations in the incident PDF),
`note-snapshots-freeze-the-print-source-set` (freeze what a print read),
`reference-renames-keep-identity` + `reference-ids-follow-file-stems` (why baked
paths are the wrong key and hash12 is the right one), `mac-capture-is-a-thin-client`
(no resolution logic in Swift; Bob Refs only renders what bob serves),
`bob-cli-releases-ride-a-daily-train` (additive contract, no version edits).

Once accepted, this deserves its own decision record — e.g. **"Links in bob PDFs land
or print as text"** — covering the ladder, the carry location, the `bob-ref` key, and
the gate invariant.

## Inputs and provenance

*Consolidated report · lead researcher · 2026-12-16 · Task: `bob#^fix-ref-pdf-links`
("Fix `bob ref create` PDFs so all links always work!")*

**Inputs.** Three independent researcher reports, filed beside this one as
`ref_pdf_local_links__cdx.md`, `ref_pdf_local_links__cld.md`, and
`ref_pdf_local_links__grk.md`, plus my own verification of every contested claim
against bob-cli `26d8d2db`, the bob-plugins checkout, the vault, and the decisions
roster. A fourth researcher (`research.9j.gem`) was dispatched but produced no
report — its artifact directory holds only run metadata, and no `__gem.md` exists in
its workspace — so this consolidation covers three reports, not four.

**Provenance.** cdx contributed the PDF-byte forensics, the page-float experiment
proving where a figure anchor must live, the conservative matching rules, the privacy
framing, and the release-evidence bar. cld contributed the full-library survey, the
recoverability analysis, the `_generated/` carry design, the `obsidian://bob-ref`
handler, and the backfill plan. grk contributed the Launch Services -50 root-cause
analysis, the option matrix against `file://`/Base-URI/`GoToR` dead ends, the
autolink and directory false-link fixes, the no-opt-out rule, and the test list. I
verified: the task line; the filter order and `is_uri_target`/`is_local` gating;
`bob ref links`' existence; `_generated/` exclusions in `src/native.rs`,
`.obsidian/app.json`, and the vault `.gitignore`; the attachment guard thresholds; the
bob-plugins protocol handlers and `openReferencePdfPath`; the incident source store
and sibling reference PDF in the vault; and the decisions roster. Figure rendered with
mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans,
`securityLevel: strict`).
