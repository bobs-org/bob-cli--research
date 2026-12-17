# Linking Reference Notes and PDFs to SASE Agent Sidecar Pages

> **Research query:** How should the `^link-ref-note-to-agent` task in `~/bob/bob.md` be implemented so the feature is intuitive, reliable, and beautiful? Is the proposed approach a good idea, or would a different approach work better? Identify and justify any changes to the requirements and recommend a solution.

![How a reference note and its Highlights PDF would link to the producing SASE agent’s sidecar page](ref_agent_sidecar_links_infographic.png)

## Bottom line

**Verdict: [Build it.](#recommended-solution-and-phased-rollout)** Linking a Bob reference note and its Highlights PDF directly to the producing SASE agent's hosted GitHub sidecar page closes a real, recurring provenance gap with a small, clean surface area. When Bryan reads a research report in Highlights or reviews its Ref Note in Obsidian weeks later, one click should answer *"What did I ask, what did the agent do, and where can I follow up?"*

**[Critique of the first-thought sketch](#critique-of-the-initial-proposal):** The overall seam is right — stamp producer provenance at `bob ref create` time and let the SASE `research-highlights` file hook drive it automatically (`decisions:references-are-ingested-at-birth`). However, implementing Bryan's initial sketch literally (`bob ref create -a <sase-agent-name>` plus passing the committing hook agent) hits **five sharp traps** verified against the live codebases:

1. **Invert URL resolution so `bob-cli` stays SASE-agnostic.** Passing only a bare agent name to `bob ref create` would force `bob-cli` to either duplicate SASE's remote/branch/owner/session URL logic or shell back out to `sase`, violating `sase-bob/README.md`'s hard boundary (*"bob knows nothing about SASE"*). Instead, **[SASE resolves the hosted sidecar URL locally](#end-to-end-architecture)** (via `HostedLinkResolver.agent_url`, zero network I/O) and exports `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL`; `bob ref create` accepts generic, SASE-agnostic **`-g, --agent <NAME>`** and **`-u, --agent-url <URL>`** flags.
2. **Do not steal `-a` (or `-A` or `-U`).** On `bob ref create`, `-a` is already `--audio`, `-A` is already `--author`, and `-U` is already `--show-hidden`. Under `cli_rules.md` (every public long option takes a short alias; never hard-rename), use free lowercase [**`-g, --agent <NAME>`** and **`-u, --agent-url <URL>`**](#cli-flags).
3. **Credit `.final` (the swarm lead), not `.linker`, on [linked research swarms](#hook-adapter).** Under Bryan's default `rsa` snippet (`image=true`) and any `diagrams=true`/`audio=true` swarm, `research.<id>.final` commits `<stem>__final.md` (ignored by `!20*/*/*__*.md`) and **`research.<id>.linker`** commits `<stem>.md` — firing `research-highlights`. Attributing to `.linker` opens the mechanical image/audio-linking prompt instead of the synthesis chat, mismatches all 26 existing swarm refs in `ref/chat/`, breaks 1:1 parity with `sase-1yx.8`'s bound `.final` lead, and hits a post-commit hood-sync 404 window. When `bob_research_capture` sees `research.<id>.linker` with a sibling `<stem>__final.md` beside the target report, it should resolve `research.<id>.final` via a new local-only `sase agent url <NAME> --cwd <DIR>` command and fail soft to `.linker` if lookup fails.
4. **Reuse `agent:` and add `agent_url:` (never overload `source_url:`, never invent `report_agent:`).** [Obsidian's Ref Card](#obsidian-ref-card) *already* reads `frontmatter.agent` (`249q-plugin-ref-note-card-model.js:272`) and 27 live vault notes already carry it, whereas `source_url:` is the URL deduplication and web re-clip key and coexists with `agent:` (e.g., `ref/blogs/netclode.md`). Adding `agent_url:` upgrades the existing slot cleanly, aligns 1:1 with `agents/<YYYY>/<name>.md` in `sase-1yx`, and keeps the [PDF page-1 marker](#frontmatter-and-pdf-marker) as the round-trip carrier (`COMMON_USER_FIELDS` + `MARKER_EXTRA_ORDER`, `Role::Derived`).
5. **Render a [Page-1 title-block provenance pill](#highlights-pdf) in the PDF without touching write-once `source.md` or shifting body link numbers.** Inject the link into Pandoc's Page-1 title block (`\@title` / `\maketitle`) using Bob's existing `return_links.tex` pill palette (`BobPillFill` `#EEF3FA`, `BobPillRule` `#C9D7EA`, `BobLinkInk` `#2F5E96`) and a vector TikZ robot glyph (zero emoji tofu, zero new TeX packages). Keep `source.md` byte-identical (`decisions:reference-sources-are-preserved-write-once`) and keep `code_catalog.lua` link indices strictly for authored body links so `bob ref recatalog` stays consistent.

## Critique of the initial proposal

### Is this a good idea?

**Yes — unequivocally.** A vault census on 2026-12-17 found **1,597** reference notes under `ref/` (**898** in `ref/chat/`). Only **27** notes carry `agent:` (26 in `ref/chat/` from older workflows plus 1 in `ref/blogs/netclode.md`), **673** modern `ref/chat/` captures with `source_markdown:` carry **zero** `agent:` keys, and **0** notes anywhere carry `agent_url:`. Even on the 27 older notes, `agent:` is plain unclickable text on Obsidian's Ref Card, and the rendered Highlights PDF gives zero indication of which SASE agent produced the report.

Because SASE already computes deterministic hosted GitHub blob URLs for agent sidecar pages locally (`sase/sdd/hosted_links.py:182`) and already captures `agent_name` inside `file_hooks`, wiring this provenance end-to-end delivers high daily value across Obsidian, Highlights (macOS/iPad), and Mac Bob Refs with modest, strictly additive changes.

### Explicit requirement adjustments

| # | Initial requirement / sketch | Recommended adjustment | Justification |
|---|---|---|---|
| **1** | `-a\|--agent <name>` on `bob ref create` | **`-g, --agent <NAME>` + `-u, --agent-url <URL>`** (`--agent-url` requires `--agent`; `--agent` alone is valid) | `-a` is `--audio`, `-A` is `--author`, `-U` is `--show-hidden`. `cli_rules.md` requires short aliases on every public long option and forbids hard-renames. Allowing `--agent` without `--agent-url` preserves provenance on private/unhosted projects without fabricating dead links. |
| **2** | Pass only agent name into `bob ref create` | **SASE resolves the hosted URL; Bob stores and renders explicit `(name, url)` values** | Sidecar URLs depend on 5 SASE-owned facts: remote org/host (`bobs-org/bob-cli--agents`, `sase-org/sase--agents`, etc.), sidecar branch, owner identity (`<user>.<host>` or foreign owner), solo-vs-session layout (`agents/<global>/README.md` vs `sessions/<global>.md`), and whether a hosted sidecar exists at all. Keeping URL resolution in SASE preserves *"bob knows nothing about SASE"* and avoids circular `sase → hook → bob → sase` calls. |
| **3** | Hook passes whichever agent fired `research-highlights` | **Attribute linked swarms to `.final` (verified by sibling `<stem>__final.md`), fail-soft to `.linker`** | On `image=true`/`diagrams=true`/`audio=true` swarms, `.linker` commits `<stem>.md` while `.final` wrote `<stem>__final.md`. Crediting `.final` links the actual synthesis chat/prompt (plus the `## Neighbors` table to every sibling and `.linker`), matches 100% of existing `ref/chat/` notes, aligns 1:1 with `sase-1yx.8`, and eliminates the `.linker` hood-sync race. |
| **4** | Unspecified frontmatter & sync contract | **Reuse `agent:`, add `agent_url:`; stamp in PDF marker (`COMMON_USER_FIELDS` + `MARKER_EXTRA_ORDER`), classify `Role::Derived` (`reference importer`), fold under Ref Card Managed, expose additively on `RefRow` JSON** | Avoids overloading `source_url:` (dedup/re-clip key) and avoids inventing a competing `report_agent:` key. Marker round-tripping makes queued intake (`-k`), `bob ref scan`, and `bob ref sync` work uniformly. `Role::Derived` satisfies `decisions:card-editors-cover-authored-type-fields`. |
| **5** | PDF link "somewhere" | **Centered Page-1 title-block provenance pill directly beneath the title (above `Contents`), zero `source.md` mutation** | Immediately visible on page 1 without cluttering every page footer or burying provenance at the end. Measured gap inside `\@title` is ~18.7 pt (vs. 66.1 pt detached gap with `--include-before-body`). Preserves write-once `source.md`. |
| **6** | Scoped to ref note + PDF + `sase-1yx` | **Keep v1 prospective (no mass backfill), leave `report_artifact` to `sase-1yx.8`, add Mac Bob Refs as an independent additive Phase 4 follow-up** | Backfilling 898 existing PDFs is unnecessary risk for v1. Keeping `agent:` / `agent_url:` decoupled from `sase-1yx.8`'s unfinished delegation artifact contract lets both ship independently without blocking each other. |

### Three different `agent` concepts to keep strictly separate

| Concept | Home | Example | Touched by this feature? |
|---|---|---|---|
| **Vault agent note** (`sase-1yx`) | `~/bob/agents/<YYYY>/<stem>.md` (`bob agents`) | `sase-1yx.land` | **No** (read-only passive cross-link optional later; never written or bound). |
| **Record note signature** | Record note `agent:` (`src/native/agent_signature.rs`) | `apollo.research.91.grk` | **No.** |
| **Reference producer** | Ref Note `agent:` + `agent_url:` (under `ref/`) | `research.9n.final` → GitHub blob URL | **Yes — this task.** |

*(Likewise, `bob ref list --origin agent-report` is only a folder/type classification from `ref/chat/` in `src/native/ref_library/mod.rs:612` and does not identify a producer.)*

## Visual and UX design across reading surfaces

| Provenance state | Obsidian Ref Card byline | Highlights PDF (Page 1) | Raw YAML / Mobile / Plugin-off |
|---|---|---|---|
| `agent` + valid `http(s)` `agent_url` | Clickable `[robot] <name> ↗` external link | Clickable centered soft pill `[robot] <name> ↗` under title | Native clickable `agent_url:` URL property |
| `agent` only (legacy or unhosted sidecar) | Muted plain-text `[robot] <name>` span (no `↗`) | Quiet muted non-linked badge `[robot] <name>` (no `↗`, no `/URI`) | Plain `agent:` property |
| Neither set (ordinary article/book/note) | Omitted (zero gap) | Omitted (zero vertical shift) | Omitted |

### Obsidian Ref Card

*`bob-plugins`*

```text
╭──────────────────────────────────────────────────────────────────╮
│  REF · CHAT   bob-cli                                    Ready   │
│  Linking Reference Notes and PDFs to SASE Agent Sidecar Pages    │
│  [robot] research.9n.final ↗  ·  Dec 17, 2026                    │
│  [ ▤ PDF ]  [ ♫ Listen ]                                         │
╰──────────────────────────────────────────────────────────────────╯
   ↳ Read Linking Reference Notes and PDFs to SASE Agent Sidecar Pages
```

- **Model (`249q-plugin-ref-note-card-model.js:272-278`):** Validate `frontmatter.agent_url` through the same strict `http:`/`https:` URL check as `refNoteCardSourceUrl`. Emit `{ kind: "agent", text: agent, href: agentUrl || null, host: parsedHost || "" }` (upgrading today's plain `agent report · ${agent}` text).
- **DOM & CSS (`249r-plugin-ref-note-card-dom.js:64-83`, `styles.css:15724-15807`):**
  - Reuse the existing monochrome stroke robot icon `--bob-anatomy-glyph-agent` (`styles.css:10269`) via a tiny CSS-masked `::before` pseudo-element — crisp at Retina DPI, zero emoji color clash, and saves 15 characters compared to `"agent report · "` so it pairs naturally beside `<hostname> ↗` when a note has both `source_url` and `agent` (e.g., `blog.example.com ↗ · [robot] reads.0.final ↗`).
  - When `part.href` is present, render `<a class="bob-ref-card-byline-agent" href="..." target="_blank" rel="noopener noreferrer">` with `aria-label="Open SASE agent <name> on <host>"` and `title="<name> — <href>"`.
  - Match `.bob-ref-card-byline-source` rest/hover/focus styles: muted at rest, `--text-normal` + underline on hover/focus-visible, `2px solid var(--interactive-accent)` focus ring, `LinkText` in `@media (forced-colors: active)`.
  - At narrow widths (`@container bob-property-card (max-width: 420px)`), wrap between byline facts and middle-elide long names so the identifying suffix (`.final`) and `↗` stay visible.
  - Keep everything built strictly with DOM text nodes (zero HTML parsing, zero `bob` spawning, zero shell invocation).
- **Managed drawer folding (`249q:5-19`, `249t:133-146`):** Add `agent: true` and `agent_url: true` to `REF_NOTE_CARD_MANAGED_KEYS` and `agent: "byline"`, `agent_url: "byline"` to `where` in `249t`. This keeps the 110-character GitHub URL out of the primary authored property rows while remaining accessible under **Managed** (with a `byline` placement tag) and natively clickable in Source mode / Obsidian Mobile.

### Highlights PDF

*`bob-cli` Pandoc / XeLaTeX*

```text
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

            Linking Reference Notes and PDFs to SASE Agent
                            Sidecar Pages

                 ╭──────────────────────────────────╮
                 │  [robot]  research.9n.final  ↗   │   ← clickable \href
                 ╰──────────────────────────────────╯

  Contents
  1  Bottom line ................................................. 1
  2  Critique of the initial proposal ............................ 2
```

- **Placement & measured geometry:** Inject inside the title block (`\@title` / `\maketitle` via `\AtBeginDocument` or `etoolbox` `\apptocmd`, verified on Pandoc 3.1.11.1 + XeTeX from TeX Live 2026) — **never** `--include-before-body`. Prototype measurements showed `--include-before-body` leaves a detached 66.1 pt gap that visually binds the credit to `Contents`, whereas title-block injection produces a tight **18.7 pt** gap beneath the title (~29 pt total before Contents), leaves PDF Info title metadata untouched, and generates one clean Page-1 `/Link` URI annotation.
- **Palette & vector glyph (zero new TeX dependencies):** Reuse Bob's existing `return_links.tex` colors (`BobPillFill` `#EEF3FA`, `BobPillRule` `#C9D7EA`, `BobLinkInk` `#2F5E96`, `BobMuted` `#6E7781`) and already-required packages (`tikz.sty`, `hyperref.sty`, `etoolbox.sty` in `render_tex.rs:84,134,152`). Draw the small monochrome robot icon as a 6-primitive TikZ drawing (`\BobAgentGlyph`, mirroring `\BobStOpen` in `note_snapshot/note.tex:57`) — razor-sharp at every zoom, zero emoji tofu, and invisible to `pdftotext` / Highlights text selection.
- **Overflow & LaTeX escaping safety:**
  - Prototype tests showed an unbounded long agent name overflows a 612 pt page (`x=716.9`). Middle-elide the display label in Rust (e.g., max ~44 chars, keeping the identifying suffix like `.final`) so the pill always fits on a single centered line inside `\linewidth`.
  - Never interpolate raw dynamic strings into TeX. Escape TeX metacharacters (`_`, `#`, `%`, `&`, `{`, `}`, `\`, `~`, `^`) for the displayed name, and encode/escape `\href` URLs cleanly while preserving valid percent-encoding (e.g., `%2F` in branch names).
- **`link_gate.rs`, `code_catalog.lua`, and `pdf_links.rs` interaction:**
  - `link_gate.rs:367` already accepts `http://` and `https://` as `LinkClass::OkUri`. Assert in post-gate/post-stamp tests that the Page-1 `/Link` URI action survives intact.
  - **Do NOT insert the generated pill into `code_catalog.lua` or shift body link numbers.** Because `bob ref recatalog` re-runs `code_catalog.lua` against the write-once `source.md` (which has no pill), shifting body links by `+1` at create time would break index parity on recatalog. Instead, pass the note's `agent_url` into `pdf_links::annotate_catalog_links` (used by `attach` and `recatalog`) so it skips the single Page-1 title-block occurrence of `agent_url` — preventing an identical body citation on page 4 from falsely mapping to page 1.

[The repeated URL diagram](#figure-repeated-agent-url) shows how Bob would exclude the title link from numbering and skip it once when locating the page 4 citation.

<div id="figure-repeated-agent-url">

```mermaid
---
title: "How would Bob match a repeated agent URL?"
accDescr: "In the proposed PDF, the generated title link and an authored citation have the same URL. Only the citation is numbered. Skipping the title occurrence during page matching keeps the citation on page 4."
config:
  flowchart:
    rankSpacing: 25
    nodeSpacing: 26
    wrappingWidth: 225
---
flowchart TB
  URI["`**One agent URL**<br/>Two links in the PDF`"]
  PILL["`**Page 1**<br/>Generated title link`"]
  BODY["`**Page 4**<br/>Authored citation`"]
  OUT["`**Outside the catalog**<br/>No body link number`"]
  IN["`**In the catalog**<br/>Original body link number`"]
  PASS["`**Skip once**<br/>Ignore the title occurrence`"]
  KEEP["`**Keep page 4**<br/>Match the body citation`"]
  URI -.->|"In the title"| PILL
  URI -.->|"In the body"| BODY
  PILL -.->|"Numbering"| OUT
  BODY -.->|"Numbering"| IN
  OUT -.->|"Page lookup"| PASS
  IN -.->|"Page lookup"| KEEP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class URI,PILL,BODY focus
  class OUT,PASS muted
  class IN,KEEP outcome
  class PILL,BODY,OUT,IN,PASS,KEEP proposed
```

_Bob would number only the body citation and skip the title link during lookup, keeping the citation on page 4._

</div>

### Mac Bob Refs

*`bob-mac-capture`, additive Phase 4*

Because `RefRow` exposes additive `agent` and `agent_url` and `RefsDecoding.swift` uses `decodeIfPresent`, `bob-mac-capture` can follow up cleanly with ~40 lines of Swift:

- Decode optional `agent: String?` and `agentURL: URL?` (`agent_url`) on `RefRecord`.
- Display the clickable agent link in `RefsInspectorView.swift`.
- Add **Open Agent Page** to `⌘K` (`RefsActionsMenu.swift`) below **Open Source URL**.
- Add **Agent page** (`agent_url`) and **Agent name** (`agent`) copy rows to `⌘Y` (`RefsCopy.swift` / `RefsCopyCardView.swift`).

## Verified current state and governing decisions

*Consolidated design research for `^link-ref-note-to-agent` · 2026-12-17*

Verified on 2026-12-17 across `bob-cli` (`350b046b`), `bob-plugins` (`3129831b`), `chezmoi` (`27fe06bf`), `sase` (`ac868ebc8c`), `sase-research-artifacts` (`20eb887`), `sase-bob` (`e46f9dd`), and `bob-mac-capture`.

### Governing architecture decisions

- **`decisions:references-are-ingested-at-birth`**: Stamp `agent` and `agent_url` in `bob ref create` at birth alongside identity, parent, and PDF marker so filing and queued-intake drain stay atomic.
- **`decisions:reference-sources-are-preserved-write-once`**: Never mutate saved `source.md` bytes to inject a provenance banner or frontmatter. Inject the PDF pill purely at Pandoc render time via `--metadata` and `header-includes`.
- **`decisions:card-editors-cover-authored-type-fields`**: Classify `agent` and `agent_url` as `Role::Derived` (`owner: "reference importer"`) in `src/native/props/roles.rs:192-203`, keeping them read-only in the Property Editor without adding fake `=` editor actions.
- **`decisions:reference-ids-follow-file-stems`** & **`decisions:reference-renames-keep-identity`**: Producer is provenance, never identity; `id` stays the file stem, `source_url` stays the URL dedup key, and `bob ref rename` / `bob ref reparent` preserve `agent` and `agent_url` unchanged.
- **`decisions:open-pdf-writes-are-coordinated`**: v1 writes `agent` / `agent_url` only during normal create/overwrite stamping and coordinated scans; never bulk-rewrite open Highlights PDFs.
- **`decisions:code-copy-reads-render-time-catalog`**: Keep `code_catalog.lua` strictly for authored Markdown links so create-time and `bob ref recatalog` link indices remain identical; guard `pdf_links.rs` annotation fallback so the generated Page-1 pill URI cannot steal a matching body URL's page number.
- **`decisions:cabinets-absorb-catalogs-at-render-time`** & **`decisions:snapshots-top-the-cabinet-stack`**: Do not add a body paragraph or numbered cabinet for agent provenance; render in the existing Ref Card byline and fold raw keys into the Managed section of the `-0` Properties drawer.
- **`decisions:mac-capture-is-a-thin-client`**: Expose `agent` and `agent_url` additively on `RefRow` JSON (`schema_version: 1`); `bob-mac-capture` already decodes every optional field with `decodeIfPresent` (`Sources/RefsCore/RefsDecoding.swift`).
- **`decisions:bob-cli-releases-ride-a-daily-train`**: Every CLI flag, frontmatter field, marker extra, and JSON key is strictly additive (no `!` breaking change, no manual version/changelog edits).

## End-to-end architecture

Every layer owns strictly what it already knows: SASE resolves hosted sidecar URLs locally, `chezmoi`'s `bob_research_capture` bridges hook metadata and swarm-lead attribution, and `bob-cli` plus its reading surfaces stay 100% SASE-agnostic.

```mermaid
---
title: "Who owns URL resolution, storage, and rendering across SASE and Bob?"
accTitle: "SASE and Bob ownership boundary for reference-to-agent links"
accDescr: "SASE resolves hosted sidecar URLs locally in file-hook dispatch and sase agent url, the chezmoi adapter maps linked swarms to .final and passes CLI flags, and SASE-agnostic bob-cli stores and renders them across the PDF, Ref Card, and Mac Bob Refs."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TB
  subgraph SASE["SASE · resolves hosted URLs"]
    direction LR
    HOOK["`**File-hook dispatch + runner**<br/>Resolves URL after batch ID;<br/>exports AGENT + URL env`"]
    CLI["`**sase agent url**<br/>Local HostedLinkResolver<br/>for .final lookup`"]
  end

  subgraph ADAPTER["chezmoi · hook adapter"]
    CAPTURE["`**bob_research_capture**<br/>Maps linked swarms to .final;<br/>passes -g and -u flags`"]
  end

  subgraph BOB["Bob · SASE-agnostic storage and surfaces"]
    direction TB
    CREATE["`**bob ref create**<br/>Validates inputs; writes marker, YAML, JSON`"]
    PDF["`**Highlights PDF**<br/>Page-1 title pill`"]
    CARD["`**Obsidian Ref Card**<br/>Byline link + Managed`"]
    MAC["`**Mac Bob Refs**<br/>Inspector, Cmd+K, Cmd+Y`"]
    CREATE -->|"renders"| PDF
    CREATE -->|"YAML frontmatter"| CARD
    CREATE -.->|"Phase 4 RefRow JSON"| MAC
  end

  HOOK -->|"invokes with env"| CAPTURE
  CLI -.->|"resolves .final"| CAPTURE
  CAPTURE -->|"runs create"| CREATE

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class HOOK,CLI focus
  class CAPTURE muted
  class CREATE,PDF,CARD,MAC outcome
  class HOOK,CLI,CAPTURE,CREATE,PDF,CARD,MAC proposed
  style SASE fill:none,stroke:#3B78C2
  style ADAPTER fill:none,stroke:#6B7280
  style BOB fill:none,stroke:#2E7D4F
```

*SASE resolves hosted sidecar URLs locally; `bob_research_capture` handles swarm-lead attribution and passes `-g`/`-u`; `bob-cli` and all reading surfaces remain SASE-agnostic. (Measured with `@mermaid-js/mermaid-cli@12.0.0`, PDF config: 790.1 × 1106.0 px, fit 80.7%.)*

### Key codebase findings (and subtle bugs avoided)

1. **`_batch_id` hashing trap in SASE (`sase/src/sase/file_hooks/dispatch.py:34-47`)**: `_batch_id` hashes `[asdict(event) for event in events]`. Adding `agent_url` directly onto `CapturedFileEvent` would change the batch ID whenever sidecar availability changes between initial dispatch and `reconcile_commit_file_hooks`, risking **duplicate hook dispatch for the same commit**. Keeping `CapturedFileEvent` unchanged and resolving `agent_url` in `_batch_payload` (after `_batch_id`, and only for matched runs) preserves deduplication and adds zero cost to unmatched commits.
2. **Session resolution trap (`sase/src/sase/agents_sync/links.py:36` vs. `sase/src/sase/sdd/hosted_links.py:182-245`)**: `resolve_agent_commit_tag` calls `sase_agent_ref_for_turn` (write-time turn projection), which only detects a session from a `--<role>` member suffix and classifies a bare container name like `research.9n.final` as solo even if `.final` handed off into a multi-turn session. By contrast, **`HostedLinkResolver.agent_url`** calls `sase_agent_ref_for_name`, checks `_reserved_agent_session_names`, checks `(sidecar / session_path).is_file()`, and handles foreign-owner pages (`_foreign_agent_url`). Both file-hook URL resolution and `sase agent url` MUST use `HostedLinkResolver.agent_url`, never `resolve_agent_commit_tag` and never string-replacing `.linker` → `.final` inside a URL.
3. **Two argv sites in `bob_research_capture` (`chezmoi/home/bin/executable_bob_research_capture:333,380`)**: Fresh capture and overwrite/reread construct `bob ref create` argv in two separate blocks; factor them into one helper so both forward `-g` / `-u` identically.
4. **Two marker paths in `bob-cli` (`src/native/highlights_ref/create.rs:7326,2422`)**: Fresh Markdown creation uses `compose_markdown_marker` (+ `stamp_marker_for_outcome` when paired return links exist), while `-f=overwrite` uses a separate `overwrite_markdown → stamp_overwrite_source` path with an initially empty `CreatePlan.marker`. Both paths must thread `(agent, agent_url)` into both Pandoc rendering and marker stamping.
5. **Existing monochrome robot glyph in `bob-plugins` (`styles.css:10269`)**: `--bob-anatomy-glyph-agent` is *already defined* in `bob-ledger-tools` as a crisp 16×16 stroke SVG mask, ready to reuse directly in the Ref Card byline.

[The hook batch diagram](#figure-stable-hook-batches) shows how resolving the URL after hashing would keep the batch ID stable and preserve the matched run’s URL for replay.

<div id="figure-stable-hook-batches">

```mermaid
---
title: "Why resolve the agent URL after the batch ID?"
accDescr: "If hosting availability changes before reconciliation, hashing an event with the URL could trigger a duplicate hook. The proposal keeps the event stable and saves the URL with the matched run for replay."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 24
    wrappingWidth: 245
---
flowchart TB
  subgraph RISK["Risk of hashing the URL"]
    direction TB
    WITH["`**Captured event**<br/>Includes the agent URL`"]
    DRIFT["`**Batch ID**<br/>May change for one commit`"]
    DUP["`**Reconciliation**<br/>May dispatch the hook twice`"]
    WITH -.->|"If hosting changes"| DRIFT
    DRIFT -.->|"If the ID differs"| DUP
  end
  subgraph SAFE["Proposed order"]
    direction TB
    WITHOUT["`**Captured event**<br/>Excludes the agent URL`"]
    STABLE["`**Batch ID**<br/>Stable across hosting changes`"]
    SAVED["`**Matched run**<br/>Saves resolved URL for replay`"]
    WITHOUT -.->|"Hash unchanged event"| STABLE
    STABLE -.->|"Then resolve locally"| SAVED
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class WITH,WITHOUT focus
  class DRIFT,DUP risk
  class STABLE,SAVED outcome
  class WITHOUT,STABLE,SAVED proposed
  style RISK fill:none,stroke:#C0392B
  style SAFE fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Keeping the URL out of the batch ID would prevent a change in hosting from triggering the same hook twice._

</div>

### SASE layer (`sase`)

1. **Resolve `agent_url` after `_batch_id` (`src/sase/file_hooks/dispatch.py`)**:
   - Keep `CapturedFileEvent` (`models.py`) and `_batch_id` untouched so commit deduplication never drifts.
   - Inside `_batch_payload`, for each matched run with a non-empty `captured.agent_name`, resolve `"agent_url"` locally via `hosted_link_resolver(store, project=..., primary_root=...).agent_url(captured.agent_name)` (wrapped in best-effort try/except returning `None` if no hosted `agents` sidecar, remote, branch, or owner identity exists — zero network I/O, never blocking dispatch).
   - Store `"agent_url": agent_url` on the persisted run dict alongside `"agent_name"`, so deferred or replayed batches preserve the exact resolved URL.
2. **Export cleanly in detached runner (`src/sase/file_hooks/runner.py:336-345`)**:
   - Mirror the existing `SASE_FILE_HOOK_PROJECT` pop-then-set hygiene so ambient/inherited agent env vars can never leak wrong provenance:
     ```python
     child_env.pop("SASE_FILE_HOOK_AGENT", None)
     child_env.pop("SASE_FILE_HOOK_AGENT_URL", None)
     if agent_name:
         child_env["SASE_FILE_HOOK_AGENT"] = agent_name
     if agent_url:
         child_env["SASE_FILE_HOOK_AGENT_URL"] = agent_url
     ```
   - Log `agent_url` (when present) in hook run logs and document both variables next to `SASE_FILE_HOOK_PROJECT` in `docs/reference/config/prompts-and-tools.md`.
3. **Add thin local-only CLI helper: `sase agent url <NAME> [--cwd <DIR>]`**:
   - Resolves `<NAME>` in the owning project context (derived from `--cwd` or `os.getcwd()` via `resolve_checkout_anchor`) using `HostedLinkResolver.agent_url`.
   - Prints the `https://...` URL on stdout (exit 0) or exits non-zero quietly when no hosted sidecar URL applies. Handles solo pages (`agents/<global>/README.md`), multi-turn sessions (`sessions/<global>.md`), legacy families, and foreign owners accurately with zero network calls.

### Hook adapter

*`chezmoi/home/bin/executable_bob_research_capture`*

Concrete adapter behavior:

1. Read `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL`. If agent is missing/blank, capture proceeds normally without `-g`/`-u` (hooks remain non-gating).
2. If agent matches `^(research\.[^.]+)\.linker$` **and** `(target_path.parent / f"{target_path.stem}__final.md").is_file()` confirms a linker-published swarm consolidation:
   - Run `sase agent url <clan>.final --cwd <target_path.parent>` with a 3-second timeout.
   - If it succeeds with a non-empty `https://` URL, attribute to `(<clan>.final, lead_url)`.
   - Otherwise fail soft to `(SASE_FILE_HOOK_AGENT, SASE_FILE_HOOK_AGENT_URL)` — preserving provenance without ever breaking PDF capture.
3. Factor fresh-capture (`L333`) and overwrite/reread (`L380`) `bob ref create` argv construction into one shared builder that appends `-g <agent>` and (when URL is present) `-u <agent_url>`.
4. **Rollout safety across hosts:** Either roll out the `chezmoi` update after `bob-cli` lands on the daily release train on every producing host, or guard `-g`/`-u` behind a cheap capability check on `bob ref create --help` so an older `bob` binary never fails capture.

```mermaid
---
title: "Which SASE agent gets credited when research-highlights fires?"
accTitle: "Swarm attribution routing in bob_research_capture"
accDescr: "If no hook agent is exported, capture runs unattributed. Solo and unlinked swarm commits credit the committing agent. Linked swarms with a sibling __final.md resolve the .final lead URL via sase agent url and fail soft to .linker."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  ENV["`**research-highlights fires**<br/>Reads AGENT + URL env`"]
  HAS_AGENT{{"`**Agent present?**`"}}
  IS_LINKER{{"`**Linker + __final.md?**`"}}
  LEAD_OK{{"`**.final URL resolves?**`"}}
  UNATTR["`**Capture unattributed**<br/>Omit -g and -u`"]
  DIRECT["`**Credit committer**<br/>Solo or unlinked .final`"]
  LEAD["`**Credit .final lead**<br/>Matches sase-1yx.8`"]
  FALLBACK["`**Fall back to .linker**<br/>Neighbors link .final`"]

  ENV -->|"checks"| HAS_AGENT
  HAS_AGENT -->|"No"| UNATTR
  HAS_AGENT -->|"Yes"| IS_LINKER
  IS_LINKER -->|"No"| DIRECT
  IS_LINKER -->|"Yes"| LEAD_OK
  LEAD_OK ==>|"Yes (sase agent url)"| LEAD
  LEAD_OK -.->|"No (fail-soft)"| FALLBACK

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class ENV focus
  class HAS_AGENT,IS_LINKER,LEAD_OK decision
  class UNATTR,DIRECT,LEAD,FALLBACK outcome
  class LEAD proposed
  class FALLBACK proposed
```

*Attribution routing in `bob_research_capture`: solo runs and unlinked swarms credit the committing agent directly; linked research swarms (`research.<id>.linker` with a sibling `<stem>__final.md`) credit the `.final` synthesis lead via `sase agent url`, failing soft to `.linker` so capture never breaks. (Measured with `@mermaid-js/mermaid-cli@12.0.0`, PDF config: 766.9 × 912.0 px, fit 85.1%.)*

## `bob-cli` contract (`bob ref create`, marker, sync, overwrite, JSON)

### CLI flags

*`src/native/highlights_ref/create.rs`*

```bash
bob ref create report.md -P bob --include-id -N ref_agent_sidecar_links \
  -g research.9n.final \
  -u 'https://github.com/bobs-org/bob-cli--agents/blob/main/agents/bbugyi200.apollo.research.9n.final/README.md'
```

- **`-g, --agent <NAME>`** — Producing agent name (single-line, trimmed, ≤64 chars, matching `[A-Za-z0-9][A-Za-z0-9._@+-]*` with at least one letter, rejecting control/bidi/markup characters with exit 2). Do not host-qualify so both `research.9n.final` and historical `research.5.final` stay valid.
- **`-u, --agent-url <URL>`** — Hosted sidecar page URL for that agent. Requires `--agent` (exit 2 if passed alone). Strictly validated as credential-free `https://` (or `http://` for local test fixtures if allowed; default recommend `https://` + `http://` matching `link_gate.rs` and Ref Card's `source_url` validator, rejecting `javascript:`, `file:`, credentials, whitespace, control characters, and malformed escapes with exit 2).
- **Route support:** Accepted on all `bob ref create` routes for marker + YAML storage; the visual Page-1 PDF pill renders on the Pandoc Markdown route (and `-M` plain Markdown), while pre-existing local/downloaded PDFs (`papers`) stamp only the marker and frontmatter so Bob never overlays ink onto third-party title blocks.
- **Dry-run & JSON preview (`-d`, `-j`):** Include `agent:` and `agent_url:` lines in both fresh dry-run and `overwrite/local.rs::print_dry_run_with_source` output, plus additive `agent` / `agent_url` fields in dry-run JSON.

### Frontmatter and PDF marker

*Roles and `RefRow` JSON*

```yaml
agent: research.9n.final
agent_url: https://github.com/bobs-org/bob-cli--agents/blob/main/agents/bbugyi200.apollo.research.9n.final/README.md
```

1. **`COMMON_USER_FIELDS` (`src/native/highlights_ref/mod.rs:287`) & `MARKER_EXTRA_ORDER` (`src/native/highlights_ref/stamp.rs:90`):** Add `"agent"` and `"agent_url"` directly after `"source_url"` / `FIELD_SOURCE_NOTE`. This lets `bob ref scan` and `bob ref sync` round-trip both keys cleanly from the PDF page-1 marker without needing opt-in `highlights_marker_fields: [agent, agent_url]`, while keeping older notes that already list `highlights_marker_fields: [agent]` fully compatible.
2. **Property Roles (`src/native/props/roles.rs:192-203`):** Add `"agent"` and `"agent_url"` to the `Reference` `Role::Derived` arm (`owner: "reference importer"`). Keeps `bob props audit` green and satisfies `decisions:card-editors-cover-authored-type-fields` (read-only in Property Editor, omitted from `=` Reference editor).
3. **Overwrite (`-f=overwrite`) and Reread (`-f`) semantics:**
   - **Frozen history (`overwrite.rs:1521`, `render_frozen_note`):** Copy `agent` and `agent_url` into archived `ref_history/` notes so historical snapshots record which agent produced each revision.
   - **Live overwrite with explicit `-g`:** Replace the `(agent, agent_url)` tuple as a unit (passing a new `-g` without `-u` clears any stale old `agent_url`, never pairing a new agent with an old URL).
   - **Live overwrite with neither `-g` nor `-u`:** Inherit the existing note's `(agent, agent_url)` pair into **both** the Pandoc render and the replacement marker so a manual `bob ref create report.md -f=overwrite` layout re-render (or a transient hook outage) never silently strips provenance.
   - **Reread (`-f`, `<stem>__vN`):** Earlier reading keeps its own `agent` / `agent_url`; new reading takes the new invocation's `-g` / `-u` (or inherits on manual reread without flags).
4. **`RefRow` JSON (`src/native/ref_library/row.rs:11`):** Add strictly additive `pub agent: Option<String>` and `pub agent_url: Option<String>` (keep `schema_version: 1`). Surface an `Agent:` line in human `bob ref show <ref>` output.

[The queued PDF diagram](#figure-queued-agent-credit) traces how new and overwritten reports would carry the credit into the title and the marker for later scans.

<div id="figure-queued-agent-credit">

```mermaid
---
title: "How would a queued PDF keep its agent credit?"
accDescr: "For either fresh Markdown or an overwrite, Bob would render the credit and store it in the PDF marker. A later scan reads the marker even after the hook exits."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 22
    wrappingWidth: 240
---
flowchart TD
  NEW["`**New Markdown report**<br/>Use supplied credit`"]
  OVER["`**Markdown overwrite**<br/>Replace or inherit credit`"]
  PAIR["`**Credit from either path**<br/>Name and optional URL`"]
  TITLE["`**Visible title badge**<br/>For the reader`"]
  MARK["`**Page 1 marker**<br/>For later intake`"]
  QUEUE["`**Queued PDF**<br/>Capture hook has exited`"]
  NOTE["`**Reference note**<br/>Credit in frontmatter`"]
  NEW -.-> PAIR
  OVER -.-> PAIR
  PAIR -.->|"Render in title"| TITLE
  PAIR -.->|"Store in PDF"| MARK
  MARK -.->|"If intake is delayed"| QUEUE
  QUEUE -.->|"Scan reads marker"| NOTE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class NEW,OVER,QUEUE muted
  class PAIR,MARK focus
  class TITLE,NOTE outcome
  class NEW,OVER,PAIR,TITLE,MARK,QUEUE,NOTE proposed
```

_After the capture hook exits, Bob could still read the agent credit from the queued PDF’s page 1 marker._

</div>

## Compatibility with `sase-1yx` and `sase-1yx.8`

Inspecting `sase-1yx`, `sase-1yx.8` (`IN_PROGRESS`), `plan:202612/bob_loop_umbrella.md`, `bob-cli/src/native/agents/model.rs`, and `bob-plugins/.../142n-agent-card-model.js` confirms full alignment across four points:

1. **Reverse provenance only (zero dispatch interference):** `sase-1yx` owns Bob → SASE dispatch (`#agent`, `#agent_plan`, `#agent_research`, `~/bob/agents/<YYYY>/<name>.md`, `bob agents bind`). `^link-ref-note-to-agent` is strictly the reverse arrow (library `#ref` → SASE sidecar page). It never writes `#agent*` onto reading tasks, never writes `~/bob/agents/`, and never blocks or delays `sase-1yx`.
2. **Exact `.final` parity with `sase-1yx.8`:** Phase 8 (`plan:202612/bob_loop_umbrella.md:728-734`) specifies *"Bind the swarm lead only. Its canonical report goes into the existing research-highlights / `#ref` flow."* Because `bob_research_capture` maps linked swarms from `.linker` to `.final`, the Ref Note's `agent:` matches `sase-1yx.8`'s bound Agent Note 1:1.
3. **Shared `agent_url:` key & host-attested trust boundary:** `AgentFacts` (`src/native/agents/model.rs:367`) already uses `agent:` and enforces host-attested provenance. Standardizing `agent_url:` here gives `sase-1yx` the exact key name if/when Agent Notes add a hosted sidecar link (e.g., `o Run ↗` in the umbrella plan's Agent Card mock), and guarantees the URL is always host-derived rather than LLM-authored.
4. **Separate Phase 8 finding already logged on `sase-1yx`:** Note #2 on `sase-1yx` (recorded during this research swarm) flagged that `sase-research-artifacts/xprompts/research_swarm.md:310` currently gates lead registration on `run_linker or plan`, whereas Phase 8 requires registration for every `#agent_research` delivery (and must read the immutable `file:explicit:` artifact from `.linker` when the linker runs). Keeping `report_artifact` out of `^link-ref-note-to-agent`'s v1 keeps this feature focused while leaving the schema cleanly extensible for Phase 8.

### Ready-to-post coordination note

**`sase-1yx.8`** *(for the planner/implementer to post once the design is approved, complementing Note #2 on `sase-1yx`)*:

> Coordinating `^link-ref-note-to-agent` with `sase-1yx.8` (`#agent_research`):
>
> 1. Library ref notes will store host-attested `agent:` (existing) + `agent_url:` (`Role::Derived`, never LLM-authored) via `bob ref create -g/-u`, driven by `SASE_FILE_HOOK_AGENT` / `SASE_FILE_HOOK_AGENT_URL`. Recommend `sase-1yx` reuse the same `agent_url` key name if `agents/<YYYY>/<name>.md` notes later store sidecar URLs.
> 2. `bob_research_capture` attributes linked swarms (`.linker` commits with sibling `<stem>__final.md`) to `research.<id>.final` via `sase agent url`, matching `sase-1yx.8`'s `.final` lead bind 1:1.
> 3. All `bob-cli` CLI flags, marker fields, and `RefRow` JSON additions are strictly additive (`schema_version: 1`) and leave `bob agents` / `#agent*` untouched.

## Failure modes and edge cases

| Failure mode / edge case | Handling |
|---|---|
| **Project has no hosted `agents` sidecar** (private life area, local-only repo, non-GitHub remote, detached HEAD) | `HostedLinkResolver.agent_url` returns `None`. SASE exports `SASE_FILE_HOOK_AGENT` without `_URL`. Ref Note gets `agent:` only; Ref Card renders plain-text badge; PDF renders quiet muted non-linked badge — zero fabricated 404s. |
| **Post-commit hood-sync race** (solo agent or unlinked `.final` publishes its sidecar page asynchronously right after `file_hooks`) | On linked swarms, `.final` already published minutes earlier (zero race). On solo/unlinked runs, `HostedLinkResolver.agent_url` is deterministic from local git/identity state, so the link heals as soon as hood-sync drains — no polling or blocking in the hook. |
| **Handed-off / multi-turn session agent** | `HostedLinkResolver.agent_url` resolves `sessions/<global>.md` (and legacy `families/` + foreign owners) via `sase_agent_ref_for_name` and sidecar checks — never hardcoded `agents/<name>/README.md`. |
| **Reconciliation re-dispatch** (`reconcile_commit_file_hooks`) | `agent_url` is attached to `_batch_payload` runs *after* `_batch_id` is computed from unchanged `CapturedFileEvent`s, so reconciliation never double-dispatches. |
| **Inherited env contamination** | `runner.py` explicitly pops `SASE_FILE_HOOK_AGENT` and `SASE_FILE_HOOK_AGENT_URL` before setting them from the run dict. |
| **Queued PDF / locked Highlights file (`-k`, busy-lock retry)** | `agent` and `agent_url` ride inside the Page-1 PDF marker (`MARKER_EXTRA_ORDER`), so later `bob ref scan` ingestion reproduces the exact frontmatter after the hook process is gone. |
| **Manual `-f=overwrite` without flags** | Inherits existing `(agent, agent_url)` into both Pandoc render and marker; explicit `-g` replaces the pair as a unit; `render_frozen_note` preserves old provenance on `ref_history/`. |
| **Version skew during multi-host rollout** | Land `bob-cli` first (daily train) or gate `-g`/`-u` in `bob_research_capture` on a cheap `bob ref create --help` capability check. |
| **Malformed/unsafe agent name or URL** | `bob ref create` validates names and `http(s)://` URLs before rendering (exit 2); LaTeX escapes text and URLs separately; Ref Card re-validates `http:`/`https:` before creating `<a href>`. |

## Open questions with recommended defaults (for `research.9n.plan`)

Every decision below has a clear default so the planner can proceed without blocking on Bryan:

1. **Short CLI flags on `bob ref create`:** Default to **`-g, --agent <NAME>`** and **`-u, --agent-url <URL>`** (both free across `Options` and `Vault notes`; complies with `cli_rules.md`; keeps `-a`/`-A`/`-U` untouched).
2. **PDF visual treatment (soft pill vs. plain text link):** Default to the **centered soft pill** (`BobPillFill` `#EEF3FA`, `BobPillRule` `#C9D7EA`, `BobLinkInk` `#2F5E96`, monochrome TikZ `\BobAgentGlyph`, monospace-tinted name, `↗`) because it matches `return_links.tex` visually and gives a clean touch target on iPad/macOS Highlights.
3. **Standalone `--agent-url` without `--agent`:** Default to **refuse with exit 2** (name is the durable identity if a remote/branch ever moves; `--agent` without `--agent-url` remains valid).
4. **Passive local `agents/<YYYY>/<agent>.md` cross-link chip on Ref Card:** Default to **defer to a post-`sase-1yx.8` polish** so v1 Ref Card stays clean (`[robot] <name> ↗`) and does not add speculative UI for an in-flight epic.
5. **Mac Bob Refs (`bob-mac-capture`) in the same plan or follow-up phase:** Default to **include as an [optional final phase](#mac-bob-refs)** (Phase 4b, gated by macOS CI) since `RefRow` already emits additive `agent` / `agent_url` in Phase 1 and the Swift delta is ~40 lines.
6. **Historical backfill of existing `ref/chat/` notes:** Default to **out of scope for v1** (prospective first; a future opt-in script can backfill frontmatter from `--research` git commit `SASE_AGENT` footers without mass-rewriting PDFs).
7. **Immutable `report_artifact` (`file:explicit:...`) flag:** Default to **leave to `sase-1yx.8` (`#agent_research`)** rather than bundling it into `^link-ref-note-to-agent`.

## Recommended solution and phased rollout

Ship the design in four cleanly decoupled, independently testable phases respecting `decisions:bob-cli-releases-ride-a-daily-train`:

1. **Phase 1 — `bob-cli` (`feat(ref)`):**
   - Add `-g, --agent <NAME>` and `-u, --agent-url <URL>` with validation, dry-run/JSON preview, overwrite inherit/replace semantics, and frozen-history preservation (`create.rs`, `overwrite.rs`, `overwrite/local.rs`).
   - Add `"agent"` and `"agent_url"` to `COMMON_USER_FIELDS` (`mod.rs`), `MARKER_EXTRA_ORDER` (`stamp.rs`), `Role::Derived` (`roles.rs`), and additive `RefRow` JSON (`ref_library/row.rs`) + `bob ref show` human output.
   - Render the Page-1 title-block `\BobAgentPill` / muted badge on Markdown renders via Pandoc metadata + `header-includes` (reusing `return_links.tex` colors and a vector TikZ `\BobAgentGlyph`, middle-elided display label, strict TeX/URL escaping, post-gate Page-1 `/Link` assertion, and `pdf_links.rs` Page-1 skip guard for `attach`/`recatalog`).
   - Run `just docs-gen` and update `docs/highlights-create.md` and `docs/highlights-ref-sync.md`.
2. **Phase 2 — `sase` (`feat(file-hooks)`, `feat(agent)`):**
   - Resolve `agent_url` via `HostedLinkResolver.agent_url` in `file_hooks/dispatch.py::_batch_payload` (after `_batch_id`, matched runs only) and pop-then-export `SASE_FILE_HOOK_AGENT` / `SASE_FILE_HOOK_AGENT_URL` in `file_hooks/runner.py`.
   - Add local-only `sase agent url <NAME> [--cwd <DIR>]` backed by `HostedLinkResolver.agent_url`, covering solo, session, legacy family, foreign owner, and unhosted sidecars.
   - Update `docs/reference/config/prompts-and-tools.md`.
3. **Phase 3 — `chezmoi` (`bob_research_capture`):**
   - Consolidate fresh and overwrite/reread `bob ref create` argv construction; read `SASE_FILE_HOOK_AGENT` / `_URL`; map `research.<id>.linker` + sibling `<stem>__final.md` to `research.<id>.final` via `sase agent url` (3s timeout, fail-soft to `.linker`); pass `-g` / `-u` once producing hosts run the updated `bob` (or behind a cheap `--help` probe).
4. **Phase 4 — `bob-plugins` (`feat(ref-card)`) & optional `bob-mac-capture` (`RefsCore`/`BobMacCapture`):**
   - Upgrade Ref Card (`249q`, `249r`, `249t`, `styles.css`, `docs/reference/plugins/ref-card.md`) to render the clickable `[robot] <name> ↗` byline link (with accessible label, narrow-width middle-elision, forced-colors support, and legacy plain-text degradation) and fold `agent` / `agent_url` into **Managed** (`where: "byline"`). Deploy via `bob plugins sync`.
   - *(Optional Phase 4b)* Decode `agent` / `agent_url` in `bob-mac-capture` for Inspector, `⌘K` Actions, and `⌘Y` Copy card; verify macOS CI green.
   - Post the `sase-1yx.8` [coordination note](#ready-to-post-coordination-note) once the plan is approved.

### Key verification checks before declaring done

- **End-to-end acceptance test:** A linked research swarm (`image=true` or `audio=true`) whose `.linker` publishes `<name>.md` beside `<name>__final.md` produces a Ref Note and Highlights PDF attributed to `research.<id>.final` with its exact `HostedLinkResolver.agent_url`, survives queued `-k` intake + `bob ref scan` + `bob ref rename` + `bob ref reparent` + Highlights annotation save, keeps `source.md` byte-identical, keeps `bob ref recatalog` body-link page numbers accurate even when the body cites the same URL, and opens the exact sidecar page from both Obsidian (Live Preview + Reading view) and Highlights on macOS.
- **Safety & regression tests:** `-a` stays `--audio`; `--agent-url` without `--agent` exits 2; `javascript:` / control chars / bidi overrides exit 2; long agent names middle-elide inside 612 pt page width; `%2F` and `#` in URLs/names survive LaTeX compilation; inherited `SASE_FILE_HOOK_AGENT` is popped in `runner.py`; `_batch_id` is invariant to `agent_url`; manual `-f=overwrite` preserves `(agent, agent_url)` while explicit `-g` replaces the pair as a unit and `render_frozen_note` preserves prior provenance in `ref_history/`.
