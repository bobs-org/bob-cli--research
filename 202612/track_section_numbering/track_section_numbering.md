# Numbered sections on generated track and subtrack pages — consolidated report

> **Research query:** What is the best way to start numbering the sections in the
> track/subtrack note files we generate, so they look like the numbered sections in prose
> notes (e.g. "1.", "3.4") and the feature is intuitive, reliable, and beautiful? Is this
> a good idea, would a different approach be better, and which requirement adjustments
> are justified, ending with a recommended solution?

![Infographic summarizing the consolidated design for numbering sections on generated track and subtrack pages](track_section_numbering_infographic.png)

## Bottom line

**Verdict: build it.**

All five researchers independently reached the same top-line answer, and my own
verification confirms it: **numbering the sections of generated track/subtrack pages is
a good idea and should be built** — but not as a literal "run prose numbering over every
heading." The request as phrased hides four traps (numbering
[`Notes` headings](#record-body-headings), numbering
[88 alphabetical restaurants](#which-fields-get-numbers), breaking the
[Track Card's source-record jumps](#what-every-report-agreed-on), and mis-handling the
[signed-page trailer](#track-version-bump)). Every report found at least three of the
four. The [consolidated design below](#recommended-design-spec) numbers the **generated
outline** of a track page — subtrack section headings and member-record headings — with
prose's exact token grammar, written into the stored bytes by `bob albums sync`, opt-in
per Choices field, styled by the plugin exactly like prose's hanging muted numbers.

Where the swarm split, I verified the contested claims directly;
[every resolution below](#disagreements-and-resolutions) cites what I checked.

## Consolidated requirement adjustments

These adjustments to the request as written are explicitly called out.

| # | Adjustment to the request as written | Why |
| --- | --- | --- |
| A1 | "Sections" = the generated outline (subtrack section headings + member-record headings), never record-body headings and never every ATX heading. | [§Resolution 2](#record-body-headings). |
| A2 | Numbering is opt-in per Choices field (`numbered: true`, default off); flat catalogs stay byte-identical. | [§Resolution 4](#which-fields-get-numbers). |
| A3 | Counters are page-local and restart at `1.`; own records at a chapter's root are the unnumbered lede. | §Resolutions [3](#page-local-or-schema-global-numbers), [5](#own-records-at-a-chapter-root). |
| A4 | "Like prose notes" means the token grammar and the typography, not the prose formatter, its counting semantics, or its author-ownership rules. Literal digit-leading titles survive untouched. | Unanimous. |
| A5 | The bob-ledger-tools fragment/strip fix and a deterministic plugin gate ship with (or before) the byte change — acceptance requirements. | [§Agreed 4](#what-every-report-agreed-on). |
| A6 | No per-page toggle, no Track Card button, no write-back. The field key is the only new configuration. | Tracks are read-only projections; a page toggle is unreachable without tripping `Edited`. |

## What every report agreed on

*Adopt without reservation.*

1. **Stored bytes, one writer.** Numbers go into the Markdown that `bob albums sync`
   already writes. CSS counters or plugin-only decoration were universally rejected:
   they vanish in Source mode, GitHub, mobile, and `-M` PDF prints, and they contradict
   `decisions:album-tracks-are-stored-projections` (which explicitly rejected
   render-time hydration). The plugin adds only the look.
2. **Prose's token grammar, not the prose formatter.** Depth 1 is `1.` (trailing dot),
   deeper is `1.1` / `1.1.1` (no trailing dot), written `{hashes} {number} {title}` with
   one space. Extract `format_number`, `strip_section_number`, and the `SECTION_NUMBER`
   regex from `src/native/prose/sections.rs` (verified present at lines 12, 24, 315)
   into a small shared module (e.g. `src/native/markdown/section_number.rs`) so prose,
   tracks, and PDF editions share one grammar. Never run `bob prose format` on a track:
   it refuses non-prose types (`not-article`), and
   `decisions:prose-notes-are-owned-prose` confines prose formatting to prose notes.
   Tracks also must not gain `type: "[[prose]]"` or author-style semantics.
3. **Numbers are presentation, never identity.** Nothing numeric enters choice keys,
   file paths, aliases, walk identity, or `track_value`. Walk rings (`[n`/`]n`, `↑`)
   and record identity stay exactly as `decisions:album-subtracks-nest-by-choice-parent`
   defines them.
4. **The plugin must learn to strip the token before the bytes ship.** Three reports
   independently found that `trackCardOpenRecordTarget`
   (`bob-plugins/plugins/bob-ledger-tools/src/249zg-track-card-ux.js`, ~line 128–145)
   builds source-record jump targets as `targetPath + "#" + headingText` from the raw
   metadata-cache heading. Numbered headings would produce broken anchors
   (`record#2.1 Notes…`) and noisy Edit Guard labels. Fixing fragment construction and
   title matching in bob-ledger-tools is an **acceptance requirement**, not polish.
5. **Beauty spec: prose's `.bob-secno` treatment.** Muted color, normal weight,
   `tabular-nums`, hanging in the left margin on wide Reading panes, inline on narrow
   panes and in print; Live Preview uses a lightweight `Decoration.mark`. The number is
   quiet; the title keeps its weight; the emoji stays at the title edge
   (`## 1. 📜 Prompt language (macros)`).

## Disagreements and resolutions

### Track version bump

**Resolution 1.** Does `TRACK_VERSION` get bumped? — **No. Keep it at 1.** (settled by
code)

`mus` recommended bumping 1→2; `cld` and `gem` said keep 1; `cdx` proposed a
dual-version recognition scheme. I read `classify_track`
(`src/native/albums/track_render.rs:1096–1119`): a page is `Stale` (rewritable) **only**
when the trailer version equals `TRACK_VERSION` *and* the link-blind digest verifies
over the page's own content; any other version classifies `Edited` and is protected
forever. The constant's own comment (line 36) documents the pattern: *"Stay at 1 so
existing signed pages classify Stale and the next sync adds `parent`."* Adding numbers
changes rendered bytes, so valid v1 pages classify `Stale` and refresh in one guarded
sync — exactly what we want. A naive bump would freeze every existing page as `Edited`.
`cdx`'s dual-version machinery is unnecessary once the version simply stays 1.
`classify_orphan` (line 1122) needs no change either.
[The signed-page refresh diagram](#figure-signed-page-refresh) traces the two checks
behind keeping `TRACK_VERSION` at 1: valid v1 pages refresh as `Stale`, while a version
mismatch or failed digest leaves a page `Edited`.

<div id="figure-signed-page-refresh">

```mermaid
---
title: "Why keep TRACK_VERSION at 1?"
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 22
    wrappingWidth: 220
---
flowchart TD
  PAGE["`**Existing signed v1 page**<br/>Numbering changes expected bytes`"]
  VERSION{{"`**Trailer version matches?**`"}}
  DIGEST{{"`**Own-content digest verifies?**`"}}
  STALE["`**Stale**<br/>Safe to rewrite`"]
  EDITED["`**Edited**<br/>Protected from rewriting`"]
  PAGE -->|"check signed page"| VERSION
  VERSION -->|"Yes: keep version 1"| DIGEST
  VERSION -->|"No: bump would reject v1"| EDITED
  DIGEST -->|"Yes"| STALE
  DIGEST -->|"No"| EDITED
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class PAGE,VERSION,DIGEST decision
  class STALE outcome
  class EDITED risk
```

_For signed v1 pages needing numbering, keeping version 1 permits refresh only when the digest verifies; either failed check protects the page._

</div>

### Record-body headings

**Resolution 2.** Do record-body headings (`### Notes`) get numbered? — **Never.**
(4-of-5, strong evidence)

Only `cdx` wanted full prose fidelity (number everything, including projected body
headings). The other four refused, and the vault audit is decisive: **143 of 306 album
records carry `## Notes`** (gem's count), and the live chapter
`sase_blog_zettel/tracks/section/what.md` has 17 of them (I verified the heading
inventory directly). Numbering them produces mechanical noise (`### 3.1 Notes` on nearly
every record), corrupts quoted source bytes' meaning, and creates a semantic collision:
on the same page `7.1` would mean "record 1 of section 7" while `3.1` means "Notes of
record 3". Record bodies are chrome-stripped quotations of source records
(`demote_and_neutralize`); the projection must not editorialize them. **Adjustment
called out:** "like prose notes" is narrowed to *the generated outline*, not every ATX
heading.

### Page-local or schema-global numbers

**Resolution 3.** Page-local counters or schema-global outline addresses? —
**Page-local.** (4-of-5)

`cld` alone argued numbers should be schema-derived outline addresses (one number per
choice, everywhere, records never numbered) so track numbers match the hand-numbered
prose spine `sase_blog_contents.md` (`## 1. What is SASE?` … `## 5. Conclusion` — I
verified the spine). It is an elegant model with zero record churn, but it fails the
request in practice:

- A leaf subtrack page (most pages) would contain **zero numbered headings** — the
  number would live only in frontmatter/title. Bryan asked for numbered sections *in
  the files*, looking like `1.` and `3.4`.
- `gem` showed global addresses break on mixed parent chapters: own records have no
  valid slot between `2.` (the page) and `2.1` (its first child), and the authored
  spine disagrees with raw choice ordinals anyway (intro is an unnumbered lede there).
- Root choices never render as sections on any track page, so top-level spine numbers
  (`1.`–`5.`) have no track-file surface to appear on; the alignment `cld` optimizes
  for mostly cannot manifest in these files.

Each stored page is one document, like an extracted prose note: **its counters restart
at `1.`**. The same zettel being `1.1` on the parent chapter and `1.` on its own leaf is
correct — the number answers "where am I in this document," and durable references stay
with source records.

### Which fields get numbers

**Resolution 4.** Which fields get numbers? — **Opt-in per field (`numbered: true`),
default off.**

The split: always-on everywhere (`mus`, `cdx`), auto-on for outlined fields (`grk`),
album-level opt-in key (`gem`), field-level opt-in key (`cld`). Resolution by evidence:

- **Always-on fails the vault.** 56 of 71 live track pages belong to unordered
  categorical fields (`status`, `category`, `slot`, `verdict`, `cadence` — cld/gem both
  measured this). `## 3. 💚 Liked` claims a rank that does not exist; records sort by
  title (verified: `docs/records.md:775` — "flat title order"), so numbering
  `eat/tracks/status/liked.md` (88 records) numbers the alphabet and rewrites ~80
  heading lines when one restaurant starting with "B" gets liked. Real digit-leading
  titles exist today (`9`, `1 Walnut`, `30 Burger`, `787 Coffee`, `1950s originals`),
  so `## 1. 9` is not hypothetical.
- **Field-level beats album-level for reliability.** I verified the schema code:
  unknown **field** keys are rejected fail-closed
  (`reject_unknown_keys(field_map, FIELD_KEYS, …)`, `src/native/records/schema.rs:1408`),
  while unknown **album-level** keys are read selectively and silently ignored
  (`frontmatter_selector`, `src/native/albums/mod.rs:216`). With an album key, an
  un-upgraded host ignores it and rewrites pages unnumbered every night — cross-host
  ping-pong among athena/apollo/mac. With a field key, an old bob rejects the schema and
  holds that album's track writes until the host upgrades. Decisive precedent:
  `decisions:album-subtracks-nest-by-choice-parent` already **rejected "a top-level
  outline key (version-skew churn)"** and requires all hosts to understand additive
  schema before it is used — the identical rollout shape.
- **`grk`'s zero-config "auto-number outlined fields"** is the most intuitive default
  and hits exactly the right field today, but it numbers a field silently the moment its
  first `parent:` arrives (a nested taxonomy is not necessarily an order), and with no
  key there is nothing for old hosts to fail closed on during the upgrade window. Keep
  it as the documented fallback if the key feels like friction later; flipping the
  default is a one-line change.

[The opt-in safety diagram](#figure-field-opt-in-safety) follows an old host down both
paths: an ignored album key causes cross-host ping-pong, while a rejected field key holds
track writes until upgrade.

<div id="figure-field-opt-in-safety">

```mermaid
---
title: "How does an old host handle the opt-in?"
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 24
    wrappingWidth: 220
---
flowchart TD
  KEY{{"`**Unknown key location?**`"}}
  IGNORE["`**Ignored key**<br/>Old host reads selectively`"]
  REJECT["`**Rejected schema**<br/>Old host fails closed`"]
  REWRITE["`**Unnumbered rewrites**<br/>Old host rewrites nightly`"]
  HOLD["`**Track writes held**<br/>Until the host upgrades`"]
  CHURN["`**Cross-host ping-pong**<br/>Numbered and unnumbered pages`"]
  KEY -->|"Album level: rejected option"| IGNORE
  KEY -.->|"Field level: proposed"| REJECT
  IGNORE -->|"permits"| REWRITE
  REWRITE -->|"causes"| CHURN
  REJECT -.->|"holds track writes"| HOLD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class KEY decision
  class IGNORE,REWRITE,CHURN risk
  class REJECT,HOLD outcome
  class REJECT,HOLD proposed
```

_An unknown field key holds track writes until upgrade; an unknown album key permits cross-host numbering churn._

</div>

So: `numbered: true` on a Choices field (valid only there; default `false`), set on
`sase_blog_zettel`'s `section` field once every host reports the new capability. All
other fields render **byte-identical to today** — that byte-identity is the headline
reliability test. A per-choice `numbered: false` opt-out (`cld`'s lede idea) is **not
needed in v1** under page-local numbering and is deferred.

### Own records at a chapter root

**Resolution 5.** Own records at the root of a parent chapter — **unnumbered lede.**
(judgment call)

The one genuinely close call. On `what.md`, six own zettels (title-sorted H2s) precede
nine subtrack sections (also H2). `gem` numbers them `1.`–`6.` with sections `7.`–`15.`
(honest to the document tree, 1-to-1 with the Outline pane); `grk` makes them the
unnumbered lede with sections `1.`–`9.`; `cld` never numbers records at all. I recommend
**grk's lede model** at page root only:

- It *is* the prose rule (N2: content before the first numbered section is the
  unnumbered preamble) — the own records literally sit before the first section.
- Section numbers then derive from the choice outline alone at the top level: capturing
  a new zettel directly into `what` does not renumber all nine chapter sections.
  Under gem's model every root capture shifts every section number — far worse for
  wayfinding than record churn.
- It mirrors the authored spine's shape: numbered sections, quiet `→` zettels.

Accepted edges, stated plainly: (a) when a leaf gains its first child subtrack, its
records stop being numbered sections and become the lede — a visible, rare,
species-changing diff; (b) below page root, records and grandchild sections at the same
level share one document-order counter, so deep-level numbers can shift when records are
captured into a section. Both are inherent to decimal numbering over a reading order.

### Inbound-link migration

**Resolution 6.** Inbound-link migration — **out of scope for v1.** (settled by vault)

`cdx` designed an extensive old→new fragment-rewriting pipeline. I grepped the entire
vault for links into track-page headings (`[[…/tracks/…#…]]`): **zero exist** (cld found
the same). Track pages are generated and nobody deep-links into them. The only real
heading consumers are the plugin's own jump/reveal paths
([agreed fix above](#what-every-report-agreed-on)). Document that links into generated
headings are not durable; link to source records instead.

## Recommended design spec

### Numbering rules

| Rule | Behavior |
| --- | --- |
| N-T1 | On a field with `numbered: true`, number exactly two heading species emitted by `track_render.rs`: subtrack section headings (`render_section`) and member-record headings (`render_member`). `demote_and_neutralize` output is never numbered. |
| N-T2 | Token identical to prose N5 via the shared helper: depth 1 `1.`, deeper `1.1`, `1.1.1`; `{hashes} {number} {title}`, one space; number precedes any emoji. |
| N-T3 | Parent chapter: root own records are the unnumbered lede. Child sections number `1.`, `2.`, … in outline (declaration) order, **including empty stubs** (stable slots). Records and deeper sections under a child continue the decimal in document order (`1.1`, `1.2`, …). |
| N-T4 | Leaf page of a numbered field: each own record is a depth-1 section (`1.`, `2.`, `3.`) — this is where `3.4`-style numbers come from on chapters and plain `1.` on leaves. |
| N-T5 | Counters restart at `1.` per stored page. A child page never copies numbers out of its parent; `TrackBodyCache` keeps caching **unnumbered** bodies so one record can carry different numbers per placement. |
| N-T6 | Numbers live only on real headings H2–H6. Past-H6 bold-paragraph fallback stays unnumbered (bold lines are not outline entries; recommended default — grk dissented). |
| N-T7 | Generated pages on numbered fields additionally emit `section_numbers: true` in frontmatter (omitted otherwise) as the plugin's deterministic local-first gate. |
| N-T8 | Titles are never rewritten. A record title that itself parses as a token (`1. Introduction` — zero live hits) is escaped on write (`1\.`) so strip-once stays unambiguous; `## 2. 1.5 million users` style doubling is accepted and reversible; `30 Burger` / `2024 taxes` never match the token regex. |
| N-T9 | Idempotent and pure: numbers are a function of (choice outline, membership order, `numbered` flag). Re-sync with unchanged inputs is byte-identical. `TRACK_VERSION` stays 1. |

### Worked example on live pages

`sase_blog_zettel/tracks/section/what.md` (verified current structure — 6 own zettels,
then 9 sections):

```markdown
## Breadth and Depth              ← lede: unnumbered own record
…
## Why a TUI?
## 1. 📜 Prompt language (macros)  ← was: ## 📜 Prompt language (macros)
[[…/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed
### 1.1 Agent Control Flow
### 1.2 Alternations
### 1.3 Layers of Prompt Management
#### Notes                         ← body heading: never numbered
### 1.4 Model Alias Pools
…
## 2. 🤖 Agent CLIs
### 2.1 Auto-Retry Agent Failure
…
## 9. 🎮 TUI and Telegram          ← empty stub keeps its slot
```

Leaf `…/what/macros.md`: `## 1. Agent Control Flow` … `## 6. The Wait Directive`, with
`### Notes` untouched. Every `eat`/`adventures`/`movies`/`status` page: byte-identical.

### Implementation sketch

**bob-cli (phase 1).**

1. Extract `format_number` / `strip_section_number` / `SECTION_NUMBER` into a shared
   module; prose tests stay green.
2. Parse `numbered` in `FIELD_KEYS` (bool, Choices-only; invalid elsewhere).
3. Thread a counter vector through `render_own_records` / `render_section` /
   `render_member`; extend `heading_at(level, title)` with an optional number
   (`track_render.rs:487,511,523,564`). Emit `section_numbers: true` frontmatter on
   numbered pages.
4. Goldens: chapter fixture (`chapter-what.golden.md` becomes the specimen above), leaf,
   empty stub, digit-leading titles, and **unchanged** flat-field goldens.
5. Additive JSON: `tracks.fields[].numbered: bool` + capability
   `album_track_numbers_v1`. Additive only — **no `!`**, no version/CHANGELOG edits
   (release-train rules).
6. Docs: `docs/records.md` heading table gains a Number column + the N-T rules (consult
   `sase/memory/docs.md` first); schema docs for `numbered`.

**bob-plugins (phase 1, deploy with or before enabling).** In the linked `bob-plugins`
repo, then `bob plugins sync`:

- Strict 3-way heading classification (section / record / body) in the Track Card
  model; strip at most one leading token, only when `section_numbers: true` and the
  heading is section/record — so `## 2.0 Architecture` on an unnumbered page is never
  eaten.
- Fix `trackCardOpenRecordTarget` fragments and Edit Guard labels to use de-numbered
  titles.
- `.bob-track-secno` styling copied from `bob-articles`' `.bob-secno`: muted,
  tabular-nums, hanging gutter on wide Reading panes (start from prose's 46rem/0.85rem
  values; gem argues 54rem for tracks — validate with fresh screenshots in light/dark,
  narrow panes, 200% zoom, print), inline fallback elsewhere; Live Preview
  `Decoration.mark`; Records-cabinet number column with de-numbered titles for
  links/aria; `section_numbers` added to managed keys.

**Rollout.** Ship bob-cli through the daily train (default off → zero vault change);
ship the plugin; confirm every host reports `album_track_numbers_v1`; then set
`numbered: true` on the `section` field and run one guarded `bob albums sync` (preview
with `-d`) — the 15 section pages classify `Stale` and rewrite numbered.

**Phase 2 (deferred, same epic).** Structured track PDF editions
(`album_projection.rs` / `serialize.rs`) emit the same tokens via the shared helper and
harmonize the `Section i of n` kicker; `-M` stored-page prints already work on day 1
because the Lua filter's `has_manual_number` gate suppresses pandoc renumbering on
manually-numbered documents. Optional: `tracks.items[].number` JSON + Tracks-cabinet
number column; `§ 1.4` status-bar readout.

**After landing.** New decision record (via `/sase_memory_write`): *generated track
outline headings carry page-local prose-grammar numbers, opt-in per field; record-body
headings and flat catalogs never number* — citing this report; one-sentence glossary
updates to Album Track / Album Subtrack; `docs/track-card.md` strip rule.

### Acceptance checklist

Condensed union of all five reports:

- **Outline:** flat numbered leaf, parent with lede + sections + grandchildren, empty
  stub keeps its slot, entirely empty track, invalid outline holds the field.
- **Ownership:** old valid v1 pages classify `Stale` (never `Edited`); edited pages stay
  protected; second sync byte-identical; orphan recognition unchanged.
- **Off means off:** every non-opted field/album byte-identical (golden-enforced).
- **Titles:** digit-leading (`9`, `787 Coffee`, `1.5 million users`), token-shaped
  (escape), emoji, duplicates; strip-once recovers the exact source title.
- **Plugin:** fragment jumps and Edit Guard on numbered records and on unnumbered
  `### Notes`; no stripping on unnumbered pages; hanging-number geometry wide/narrow,
  both themes, zoom, print; clean unwrap on release.
- **Purity:** numbers invariant under record edits that don't change membership order;
  no numbered bytes leak from `TrackBodyCache` across placements.

## Open questions and recommended defaults

Each open question carries a recommended default.

1. **Chapter-root own records: lede or numbered?** Default:
   **[unnumbered lede](#own-records-at-a-chapter-root)** (N-T3). If Bryan prefers gem's
   "everything in the Outline pane is numbered" (`1.`–`6.` records, `7.`–`15.`
   sections), only N-T3 changes; everything else stands.
2. **Scope mechanism:** [field-level `numbered: true` opt-in](#which-fields-get-numbers).
   Default: **as specified**; fallback is grk's auto-on-outlined (zero config) if the
   key proves to be friction.
3. **Leaf records numbered?** Default: **yes** (N-T4). cld's "never number records"
   alternative leaves leaves bare and under-delivers the request.
4. **Frontmatter gate key name:** Default: **`section_numbers: true`** (house-consistent
   with prose; it is Bob-owned output, and hand-editing it correctly trips `Edited`).
5. **Past-H6 fallback:** Default: **unnumbered** (N-T6).
6. **Per-choice `numbered: false` and spine/index alignment:** Default: **defer**;
   revisit only if album-index or PDF book-edition numbering is wanted later.
7. **Structured PDF editions:** Default:
   **[phase 2 of the same epic](#implementation-sketch)**; `-M` covers prints meanwhile.
8. **Hanging-gutter breakpoint:** Default: **start at prose's 46rem and validate with
   screenshots**, moving to ~54rem if wide track panes clip multi-digit tokens.

## Sources and method

*Lead consolidation of five independent researcher reports (`__cdx`, `__cld`, `__grk`,
`__mus`, `__gem`, all in this directory) plus the lead's own verification against the
bob-cli checkout (`2e94f00f`), the live vault (`~/bob`), and the SASE decisions web.
2026-12-06.*

- Sibling reports in this directory (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`);
  grk's rendered figures remain in `numbered_track_sections__grk_assets/`.
- Code verified this session: `src/native/albums/track_render.rs` (lines 36–37, 487,
  511–564, 900, 1073–1127), `src/native/prose/sections.rs` (12, 24, 315),
  `src/native/records/schema.rs` (36, 1408, 2133), `src/native/albums/mod.rs` (216–219),
  `docs/records.md` (373–375, 775).
- Vault verified this session: `~/bob/sase_blog_contents.md` spine numbering;
  `~/bob/sase_blog_zettel/tracks/section/what.md` and `what/macros.md` heading
  inventories; zero `[[…/tracks/…#…]]` inbound links vault-wide.
- Decisions read this session: `decisions:album-tracks-are-stored-projections`,
  `decisions:album-subtracks-nest-by-choice-parent`,
  `decisions:prose-notes-are-owned-prose`; roster scanned for further governing records.
- Plugin claims (`trackCardOpenRecordTarget`, `trackCardMemberRows`, `.bob-secno` CSS)
  triangulated across three independent reports (cdx, cld, gem) with matching file/line
  citations in the bob-plugins repo.
