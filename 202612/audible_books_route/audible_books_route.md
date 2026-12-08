# Audible books route: consolidated research

> **Research query:** How should Bob handle the `^audible-ref` task in `~/bob/bob.md`:
> is special support for Audible books even necessary, and which Audible-specific
> features (if any) should Bob add so listening to the first Audible book in a while is
> easy, intuitive, reliable, useful, and beautiful? Critique the plan, call out any
> justified requirement adjustments, and end with a recommended solution.

![Infographic for the Audible books route: build a focused book-reference route that files an Audible title as a book with a dossier PDF, one reading task, and Audible access, while audio, playback, and listening position stay in Audible](audible_books_route_infographic.png)

## Bottom line

**Verdict: build. Build it — as a browserless "book whose source is Audible"
route inside the existing reference library, not as an Audible platform
integration.** All five researchers independently reached the same shape: Bob
should file an Audible audiobook as a first-class book reference with
[a small, beautiful dossier PDF](#the-book-dossier-pdf), one reading task, and
an access chip that opens Audible — and should
[refuse everything that touches DRM audio, Audible credentials, or progress automation](#explicit-requirement-adjustments).

The "do nothing" option measurably fails. Live dry runs (cld, gem, reproduced
independently) show that pasting the Audible URL for *Four Thousand Weeks* today
files the storefront page as a **Blog** with a hallucinated future publication
date (`published: 2027-01-03`, scraped from Audible's *"Offer ends January 3,
2027"* trial banner instead of `2021-08-10`), no author, no narrator, a dropped
cover, ~1,000 words of store reviews and upsell chrome via a 13-second headless
Chromium launch, broken deduplication across URL spellings, and a live `-L`/`%l`
footgun that would TTS-narrate the sales page. The "heavy integration" option
also fails: Audible has no official API for clips, bookmarks, or progress;
unofficial clients need Amazon device registration; audio is DRM-locked
(AAX/AAXC); and Readwise itself documents that it cannot extract Audible clips.

## Critique of the plan as written

The instinct is right and the evidence for it is personal: Audible purchases
have historically vanished — `books.md` carries three `file:: AUDIBLE` +
`status:: UNREAD` legacy rows, `book_ideas.md` records two "I just downloaded
this on Audible!" with no follow-through, and a recurring "Cancel Audible?"
check has run since 2024 against a $17.05/month subscription (cld, grk). The
real gap is that audiobooks never entered the reading lanes, so nothing walked
them and listening notes had nowhere to go.

But "excellent support for Audible ref notes" is the wrong size in both
directions. Read literally it invites a platform (library sync, DRM handling,
clip import, transcription, progress dashboards) that would take longer to
build than the 6-hour book takes to hear — and the book is literally about the
efficiency trap (cld). Read minimally it leaves today's broken behavior, where
the paste you are most likely to make produces a blog clip with a hallucinated
2027 date. The right size is [the route described below](#what-the-route-is):
Bob becomes able to **file a book whose source is Audible**, the way it already
files a podcast whose source is Spotify.

### Explicit requirement adjustments

1. **Retitle the subtask**: "Four Thousand Miles" → *Four Thousand Weeks*
   ([the book](#the-book)). Never file the misheard stem.
2. **Reframe `^audible-ref`**: from "excellent Audible support" to (a) file
   this book, (b) Audible product-URL route + dossier + surface polish. The
   durable concept is a book edition; Audible is where this one is accessed.
3. **Do not block the first listen on the release train**:
   [Phase 0](#phase-0) files the book this week with existing tools.
4. **`ref_type: books`**, not `audiobooks`/`audible`
   ([resolved disagreements](#resolved-disagreements-between-the-five-reports)).
5. **Named non-goals** (every report, in writing): no DRM download or
   decryption or jailbreak (the `ideas.md` "jailbreak audible?" note is a
   rejected alternative), no Audible credentials in Bob, no clip/progress
   sync now, no transcription, no auto-closing tasks from Audible's
   "finished" flag, no listening-time ledger entries, no Amazon-URL guessing,
   no new LISTEN task type, no chapter checkboxes.
6. **US storefront only for this title**; the UK SKU is a different product.

## The book

_Load-bearing correction, unanimous._

There is **no Audible book "Four Thousand Miles"** (mus verified by search). The
credit bought Oliver Burkeman's ***Four Thousand Weeks: Time Management for
Mortals*** — the #1 pick of Bryan's own productivity-book research
(`gtd.md#^find-new-productivity-book`,
`research:202612/next_productivity_book/next_productivity_book__final.md`).

One factual conflict between reports was settled by a live probe this session:

- `api.audible.com/1.0/catalog/products/1250834384` → **full metadata** (Oliver
  Burkeman, Macmillan Audio, AAX codecs, 373 min). This is the US edition ASIN,
  as cld and gem found.
- `api.audible.com/1.0/catalog/products/B08XZY5ZF7` (mus's claimed ASIN) → an
  **empty stub** (`asset_details: []`, no title). That is an Amazon-side ASIN,
  not an Audible catalog ASIN. mus's 5 h 54 m runtime is the **UK** Vintage
  edition (`1473564956`); the US edition is **6 h 13 min**.

**Defaults:** file the US edition, canonical
`https://www.audible.com/pd/1250834384`, stem `four_thousand_weeks`, parent
`gtd`. Fix the subtask title before any write — filing the typo would mint a
wrong stem and `^ref-…` block ID that rename should never have to repair.

## What the route is

_Consolidated design._

**Reader question:** What does an Audible URL become?

**Answer:** It canonicalizes to marketplace host plus uppercase ASIN, climbs a
browserless catalog-API→JSON-LD ladder, attaches first-party chapters fail-open,
and renders a Book Dossier PDF that ingest files as a `books` reference with one
reading task; non-book paths, series, podcasts, and `-L` fail closed.

```mermaid
---
title: "What does an Audible URL become?"
accTitle: "Audible link routing and metadata ladder"
accDescr: "Audible product URLs normalize to marketplace host plus uppercase ASIN, fetch metadata from the public catalog API with page JSON-LD as fallback, attach first-party chapters fail-open, and render a book dossier PDF ingested as a books reference with one reading task."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  IN["`**Audible URL**<br/>/pd, /ac, or /webplayer`"]
  Q1{{"`**Valid book URL?**`"}}
  REF1["`**Refuse with hint**<br/>author, series, search, -L`"]
  CANON["`**Canonical identity**<br/>host + uppercase ASIN`"]
  META["`**Metadata ladder**<br/>catalog API, then page JSON-LD`"]
  Q2{{"`**Real single book?**`"}}
  REF2["`**Fail closed, write nothing**<br/>series, podcast, no title`"]
  Q3{{"`**Chapters returned?**`"}}
  NOCH["`**Dossier PDF, no chapters**<br/>exactly one warning`"]
  FULL["`**Dossier PDF**<br/>cover, chapters, overview`"]
  IN --> Q1
  Q1 -->|No| REF1
  Q1 -->|Yes| CANON
  CANON --> META
  META --> Q2
  Q2 -->|No| REF2
  Q2 -->|Yes| Q3
  Q3 -.->|"missing or timeout"| NOCH
  Q3 ==>|Yes| FULL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class IN,CANON,META focus
  class Q1,Q2,Q3 decision
  class REF1,REF2,NOCH,FULL outcome
```

**Caption.** A valid Audible book URL becomes a canonical identity, climbs the
two-tier metadata ladder, gains first-party chapters when available (dashed =
fail-open), and renders a Book Dossier PDF that ingest files under `ref/books/`
with one reading task; everything else refuses or fails closed without writing.
(Rendered 808.854 × 1072 px, fit 80.7%, Mermaid CLI 12.0.0 under the research
PDF config.)

### Identity and URL grammar

_gem's probes, corroborated by cld/mus._

- **Marketplace allowlist**, exact host match after optional `www.`/`m.`
  (canonicalize `m.` → `www.`; `m.audible.com` times out): `audible.com`,
  `audible.co.uk`, `audible.ca`, `audible.com.au`, `audible.de`, `audible.fr`,
  `audible.co.jp`, `audible.it`, `audible.es`, `audible.in`, `audible.com.br`.
  Never wildcard — `help.audible.com` stays an ordinary article.
- **Accepted paths:** `/pd/<slug>/<ASIN>`, `/pd/<ASIN>`, `/ac/…`, and
  `/webplayer?asin=<ASIN>`.
- **ASIN grammar:** 10 alphanumerics with at least one digit — both
  `B0[A-Z0-9]{8}` and 10-digit ISBN-10 shapes (`1250834384`) — **normalized to
  uppercase** (gem verified a lowercase ASIN returns an HTTP 200 *empty stub*,
  a silent failure).
- **Canonical URL and dedupe key:** `https://www.<host>/pd/<UPPER_ASIN>`; all
  query params (`source_code`, `share_location`, `qid`, `pf_rd_*`, …) and
  fragments dropped. Identity key `audible:<marketplace>:<ASIN>` alongside the
  canonical URL so `bob ref find` matches every spelling. Marketplace is part
  of identity: US `1250834384` (6 h 13 m) and UK `1473564956` (5 h 54 m) are
  different recordings with different timestamp coordinates (cdx, gem).
- **Stem is the title**, never the SKU: `four_thousand_weeks`
  (`decisions:reference-ids-follow-file-stems`). Title alone, not
  title+subtitle.
- **`RouteHint::Audiobook`** in `url_routing/intent.rs`; Mac Capture renders
  the hint word with zero Swift grammar changes
  (`decisions:mac-capture-is-a-thin-client`). No network in keystroke lanes
  (`decisions:capture-keystrokes-have-latency-budgets`).

### Metadata ladder

_Browserless, no login — verified live by cld, gem, and lead._

1. **Tier 1 — public catalog API**:
   `GET https://api.<host>/1.0/catalog/products/<UPPER_ASIN>?response_groups=contributors,media,product_attrs,product_desc,product_extended_attrs,rating,series,category_ladders&image_sizes=500,1024`.
   Title, subtitle, authors, narrators, publisher, release date,
   `runtime_length_min`, format, language, publisher summary, 500/1024 px
   cover, series, categories, rating. Check `content_delivery_type`: refuse
   `BookSeries` and `PodcastParent` with typed hints (gem found both live
   under `/pd/`).
2. **Tier 2 — product-page Schema.org `Audiobook` JSON-LD** (only if Tier 1
   fails or stubs): `name`, `author`, `readBy`, `datePublished`,
   `duration: PT6H13M`, etc. Served to `User-Agent: bob-cli/1.0` with no
   CAPTCHA (gem). **Fail closed** if neither tier yields a real title — never
   fall through to the article clipper (every report).
3. **Tier 3 — first-party chapters, fail-open**:
   `GET https://api.<host>/1.0/content/<UPPER_ASIN>/metadata?response_groups=chapter_info`
   (lead-verified unauthenticated). Hygiene from cld/gem's probes: part
   dividers are ~4-second entries (render as part headings), opening/end
   credits and publisher excerpts are front/back matter (mute them, exclude
   from chapter counts), chapter titles can carry trailing tabs (clean), and
   books range 12–100 chapters (responsive one/two-column layout). Config
   `highlights.audible.chapters: auto|off`. Any failure → exactly one warning,
   dossier without chapters.
4. **Write-once snapshot**: persist the dossier `source.md` plus the raw
   catalog+chapter JSON at birth
   (`decisions:reference-sources-are-preserved-write-once`); readers and
   `bob ref code` never need the network again.

All fetches go through the existing SSRF-guarded `fetch.rs` with bounded
timeouts. ToS posture (mus): a single personal fetch of a purchased title's
public page/API is the lowest-risk shape; no scraping at scale, no credentials,
no account endpoints.

### The Book Dossier PDF

_cld's "liner notes" + gem's book plate + grk's restraint._

A 2–4 page catalog card rendered through the existing offline
`web_clip_render.py` path (new `audiobook` dossier kind beside
`podcast_episode`), designed like an album back cover, never a storefront
scrape:

- **Page 1 — book plate.** Square cover (hairline border), kicker
  `AUDIOBOOK · MACMILLAN AUDIO` (or series + sequence), title, italic
  subtitle, byline `By Oliver Burkeman · Read by the author` (collapse when
  narrator = author), quiet facts row
  `Unabridged · 6 h 13 min · Aug 10, 2021 · ★ 4.7 (6,589)` with absent fields
  omitted (never invented), access pills to the Audible page, canonical URL in
  quiet monospace, ≤3 leaf-genre chips.
- **Chapters table — the functional centerpiece.** Start timestamp (tabular
  monospace), chapter title (selectable → a Highlights annotation scaffold),
  right-aligned duration ("pick a chapter that fits a 25-minute walk"), part
  dividers as small-caps rules, credits muted. Single column ≤24 chapters, two
  columns above.
- **Publisher overview**, sanitized (no "INSTANT BESTSELLER" shouting, no
  reviews, no upsell).
- **Provenance footer**: metadata source, chapter source, ASIN, capture date.

The PDF is honest: it is a document Bob authored from public metadata, the
object you are willing to open in Highlights, and the thing that gives Bob
Refs a real cover thumbnail. It is not the work — highlighting the blurb as if
it were the book is a named trap (grk); literature notes are typed or
processed, not scraped.

### Frontmatter and schema

_One deliberate contract addition._

Standard marker fields (`status`, `parent`, `title`, `id`, `source_url`,
`author`, `published`, `captured`, `summary` from a concise subtitle) plus two
new provenance fields, following the meetings-route
`highlights_marker_fields` pattern:

- `narrator`: formatted string ("Oliver Burkeman", "Michael Kramer and Kate
  Reading").
- `duration_minutes`: integer (`373`).

Register both as `owned_derived` in `props/roles.rs`; mark the contract
addition `!` per the release-train rule. `asin` stays **derived** from
`source_url` (like `arxiv`/`doi`), not duplicated in frontmatter. No `audio:`
key — that means a local playable file and must never hold a URL or DRM blob
(cdx, mus). Do not seed an empty `## Notes` heading at birth — gem traced
`region.rs` `split_note_body` to show it would make `own_notes` non-empty for
every untouched book.

### Refusals

_Unanimous._

- `-L`/`--listen` and `%l`: refuse/ignore with a typed, Spotify-shaped hint —
  "the book is already audio"; narrating the catalog card would charge TTS
  tokens to re-read a blurb the author narrates.
- `-H`/`--html`, multi-URL collections: refuse like the Spotify route.
- Audible series, podcast, author, search, library, wishlist paths: refuse
  with hints; never file a series as one book.
- Amazon `/dp/`: refuse with "share the title from the Audible app" hint.
- Thin or failed metadata: fail closed, write nothing; a refused paste can
  still be filed from authored Markdown.

### Cross-surface polish

_[Phase 2](#phase-2) — gem's surgical list + grk's Listen rule._

- **bob-plugins Ref Card**: byline gains
  `Oliver Burkeman (read by the author) · 6 h 13 m` when fields present; a
  quiet access chip opens the canonical Audible page (passive anchor, no shell
  commands). **Generalize the Listen gesture** (grk): local `audio:` file →
  open it (unchanged); else audio-primary `source_url` (Audible book, Spotify
  episode) → open that URL; else hide. One chip, one meaning — and it repairs
  Spotify at the same time.
- **Reading Board**: explicit `books` entry in `READING_BOARD_KIND_MAP`.
- **Bob Mac Capture (Bob Refs)**: show the cover thumbnail for `.book`
  (`RefsInspectorView.swift` `showsThumbnailSlot`), give `.book` its `.orange`
  tint (`RefsVisualTokens.swift`), add `book`/`books`/`audiobook`/`audible`
  to `kindWords(.book)` (`RefsRanking.swift`). ~15 lines of Swift; macOS CI
  gates apply.
- **Vault `refs.base`**: add `/books` (📕 Book) branch.

No progress bars, no percent-complete, no chapter checkboxes: a reference note
holds no open tasks (`glossary:Reference Note`), the single `^ref-<stem>`
reading task owns state, and opening Audible never changes it. Audible owns
playback and position; Bob owns the catalog object, the reading task, and the
notes. Listening is reading: a deliberate session is an ordinary READ Pomodoro
via `bob ref today`; commute listening stays off the ledger
(`decisions:off-clock-follows-tag-then-note-default`).

### The listening ritual

_How it feels._

1. **File once**: `bob ref create https://www.audible.com/pd/1250834384 -P gtd`
   (or paste into capture / share to Keep). One second, one note, one task.
2. **Listen in Audible** (phone on walks/commutes, Cloud Player on Mac). Pull
   the task into Today with `bob ref today four_thousand_weeks` for a
   deliberate session.
3. **Capture thoughts with zero new habits**: clip+note in the Audible app
   when convenient (clips persist server-side — nothing is lost), or capture
   fleeting bullets onto the reading task
   (`@gtd:ref-four-thousand-weeks` + child bullets), or annotate chapter rows
   in the dossier via Highlights (`#task` follow-ups file into `gtd.md` as
   today). Timestamp prefixes (`1:12 — …`) are a convention, not new grammar
   (grk); an untimed thought is first-class (cdx).
4. **Process later**: durable synthesis under `## Notes` in the ref note;
   close the task with the normal gesture when done.

## Resolved disagreements between the five reports

| Question | Positions | Resolution and deciding evidence |
| --- | --- | --- |
| `ref_type`: `books` or new `audiobooks`? | cdx/grk/mus/gem: `books`; cld: `audiobooks` | **`books`.** A book is one work; audiobook-ness is provenance (`narrator`, runtime, Audible `source_url`), not a shelf. `ref_type: books` is already anticipated in bob-cli tests (`tests/projection.rs:392,417`, verified), in `REF_CARD_KIND_VOCABULARY` (📕 Book), in Mac Capture's `RefKind.book`, and in 11 migrated zorg notes. A vendor/format shelf would split one work across types and leave `ref/books/` empty forever. |
| Dossier PDF or PDF-less "external reference" birth? | cld/grk/gem: dossier PDF; mus/cdx: metadata-only birth with explicit external-source semantics | **Dossier PDF.** Verified in code this session: PDF-less ref notes are second-class in at least three surfaces — `url_routing/verdict.rs:173` classifies them `Legacy` instead of `InLibrary`, `rename/plan.rs:443` skips rows with `source_pdf.is_none()`, and Bob Refs drops them entirely (`RefsModel.swift:393` guards on a usable `sourcePDF`). cdx also found `apply_supersession` lets a later PDF-backed capture displace a PDF-less note. Repairing all of that (mus/cdx's path) is a cross-repo architecture project; a ~100 KB dossier PDF rendered in <1 s inherits every invariant for free and matches the shipped Spotify-episode precedent (`create/podcast_route.rs`, verified present). cdx's honesty concern is answered by what the PDF *is*: a quiet catalog card Bob renders and owns — never a storefront scrape — exactly like the Spotify dossier. |
| Chapter list source | cld: Audible's first-party content endpoint; gem: third-party Audnexus (10/10 hit rate) | **First-party.** Verified live this session: `GET api.audible.com/1.0/content/1250834384/metadata?response_groups=chapter_info` returns the full 22-entry chapter list with `start_offset_ms`/`length_ms` titles, **unauthenticated**. Audnexus returns the same data but is a community service; prefer the first-party endpoint and keep Audnexus out of the dependency set. Chapter fetch stays strictly fail-open (one warning, dossier without chapters). |
| Route Audible URLs in capture? | mus: not in v1 (reliability); cld/gem/grk: yes | **Yes.** mus's objection assumed the only path was the flaky article engine. With a dedicated browserless route that fails closed, a routed capture is strictly better than today's broken blog clip; a failed fetch falls back to the existing inbox-task-with-⚠ behavior, never a storefront PDF. |
| Clip/notes sync from the Audible app (cld's Phase 2) | cld: build it (read-only, gkeep-style adapter); grk/mus/gem: reject; cdx: only after observed friction | **Defer — do not schedule it.** It requires Amazon device registration through an unofficial AGPL client against an undocumented sidecar endpoint; Readwise cannot do it either. Deferral is **free**: Audible stores clips/notes server-side, so anything Bryan clips during the first book can be imported later if a sync is ever built. Revisit trigger: after finishing the first book, manually transferring clip notes proved genuinely painful. cld's design (bob-owned `## Clips` region, Highlights grammar reuse, gkeep adapter pattern, endpoint allow-list) is the blueprint *if* that day comes. |
| Amazon `/dp/` URLs | mus/cld: accept conditionally; gem: refuse | **Refuse always, with a hint.** gem's probe: 5/5 Audible ASINs 404 on `amazon.com/dp/`, and 3/3 vault Amazon ASINs return empty Audible stubs — separate namespaces. cld's data agrees (`books.md` Amazon URLs all resolve to empty Audible products). A conditional check would nearly always refuse anyway; make it unconditional and teach the fix ("share the title from the Audible app"). |
| Duration field name | mus: `length:` human string; gem: `duration_minutes` integer | **`duration_minutes` integer** (e.g. `373`): machine-sortable in Dataview/`refs.base`, formatted as "6 h 13 min" in UI, and reusable by podcasts. Avoids colliding with podcast-internal `duration_ms`. |
| Lane words "Listening / Listened" | cld: yes (display only); grk: "listening is reading" | **Skip.** A listening session is a READ Pomodoro; extra vocabulary diverges card and board language for no decision-relevant gain. Reconsider only if Bryan asks. |
| Phase 0 manual filing before code | grk/mus: yes; gem: Phase 1 is fast enough | **Yes.** bob-cli ships only on the daily release train (`decisions:bob-cli-releases-ride-a-daily-train`); the first listen should not wait on it. The Markdown route with `-t books` works today. |

## Phased plan for the implementer

### Phase 0

_This week, no code (do regardless)._

Author the catalog-card Markdown (title, subtitle, byline, runtime, canonical
URL, short blurb — grk §"The first book" has a ready specimen), then:

```bash
bob ref create four_thousand_weeks.md -t books -T "Four Thousand Weeks" \
  -A "Oliver Burkeman" -N four_thousand_weeks -P gtd
```

`-t books` is mandatory (Markdown defaults to `chat`). Set `source_url` to
`https://www.audible.com/pd/1250834384`, run
`bob ref today four_thousand_weeks`, open Audible, listen. Fix the subtask
title. When the Phase 1 route lands, recapturing the real URL follows the
existing `-f overwrite` family semantics.

### Phase 1

_bob-cli, one train._

`audible.rs` URL grammar/identity + `audible/` metadata ladder +
`audible_route.rs` + `audiobook` dossier kind in `web_clip_render.py`,
modeled file-for-file on the Spotify podcast route. Includes: canonicalization
and dedupe wiring (`clip_url`, `ref_library/identity.rs`),
`RouteHint::Audiobook`, [refusals](#refusals), dry-run parity with field
origins and chapter count, `-f reread`/`-f overwrite`,
`narrator`/`duration_minutes` stamping (marked `!`), write-once snapshot,
fixture-based tests with a fake HTTP seam (no live Audible in CI), docs in the
same diff (`docs/ref.md` route + non-goals, `docs/highlights-create.md`
targets, `docs/concepts/reference-library.md` "works have editions" paragraph,
`just docs-check` green), alpha-sorted flags with short aliases per
`cli_rules.md`. Optional small helper: `bob audible search <words>` (public
catalog, no login) printing ASIN candidates and a ready-to-run create line —
decide during planning whether it earns a command family this early.

### Phase 2

_bob-plugins, bob-mac-capture, vault (separate small trains)._

Surface polish per [Cross-surface polish](#cross-surface-polish). Coordinate
the Mac Capture change across repos per its CI rules; everything paints from
`bob ref list/show` fields (`decisions:mac-capture-is-a-thin-client`).

### Explicitly deferred

_With revisit triggers._

- **Clip/notes import** (cld's full design is the blueprint): revisit only if,
  after finishing the first book, manually transferring Audible clip notes
  proved painful. Clips persist server-side, so deferral loses nothing.
- **Keep share-text unwrap / `a.co` resolution**: test one real share from the
  Pixel first; the share text's exact shape is unverified (cld, gem).
- **Library reconciliation** (`bob audible library`): only if the first loop
  proves out and the "Cancel Audible?" check wants real numbers.
- **Kindle/Whispersync highlights**: a *Kindle* import, and only if Bryan buys
  the ebook edition for his own reasons (cdx).

## Open questions

_Each with a recommended default._

1. **Is the purchased edition the US *Four Thousand Weeks*?** Default: yes —
   ASIN `1250834384`. If Bryan actually bought a different title/edition, only
   metadata values change, not the design (mus).
2. **Parent for the reading task?** Default: `gtd` (where
   `^find-new-productivity-book` lives; residence follows the reading task per
   `decisions:reference-parent-is-projected-eagerly`). Not `books.md`, a zorg
   hub that is not a task residence.
3. **Access chip target?** Default: one chip to the canonical `/pd/` page — it
   works universally on Mac and triggers app universal links on phones; no
   fake deep links (no public timestamp seek exists; Cloud Player overrides
   URL params with the account's cloud position, gem Probe E).
4. **`bob audible search` in Phase 1?** Default: yes, as a read-only
   convenience (it is also what agents should use instead of Amazon URLs),
   but cut it first if Phase 1 needs slimming.
5. **Chapter config key** (`highlights.audible.chapters: auto|off`)? Default:
   ship with `auto` and the key; it is the fail-open switch if the endpoint
   sours.
6. **Lane words "Listening / Listened"?** Default: no
   ([resolved disagreements](#resolved-disagreements-between-the-five-reports)).
7. **[Phase 0](#phase-0) before Phase 1?** Default: yes — file the book and
   start listening this week.

## Governing decisions

`decisions:references-are-ingested-at-birth` (route files PDF, note, task
inline under the same locks); `decisions:reference-parent-is-projected-eagerly`
(parent follows the reading task; use `bob ref reparent`);
`decisions:reference-ids-follow-file-stems` (title stem, never SKU);
`decisions:reference-sources-are-preserved-write-once` (dossier source +
catalog snapshot); `decisions:reference-renames-keep-identity`;
`decisions:mac-capture-is-a-thin-client`;
`decisions:capture-keystrokes-have-latency-budgets` (no network in keystroke
lanes; bench before/after); `decisions:bob-cli-releases-ride-a-daily-train`
(no version/CHANGELOG edits; `!` on contract changes);
`decisions:open-pdf-writes-are-coordinated`;
`decisions:off-clock-follows-tag-then-note-default` (listening time stays off
the ledger); `glossary:Reference Note` / `glossary:Reference Task` (no open
tasks in the note; derived reading state).

## Provenance

Lead consolidation · 2026-12-08 · task `bob.md#^audible-ref` ("Add excellent support
for Audible ref notes!")

Merges five independent swarm reports — `audible_books_route__cdx.md`,
`__cld.md`, `__grk.md`, `__mus.md`, `__gem.md` — plus the lead's own verification
probes and code checks. Where the reports disagreed, this report states
[the resolution and the evidence that decided it](#resolved-disagreements-between-the-five-reports).

- **Component reports** (moved beside this file): `audible_books_route__cdx.md`
  (external-source semantics, supersession risk, edition-identity caution,
  three-kinds-of-time analysis), `__cld.md` (first-party catalog + chapter
  endpoint verification, vault history of unfinished Audible books, clip-sync
  blueprint, part-divider/front-matter rendering rules), `__grk.md` (Spotify
  dossier analog, Phase 0 recipe, generalized Listen rule, "beauty is
  subtraction" requirement cuts), `__mus.md` (no-"Miles"-book verification,
  ToS/DRM posture, schema gap for narrator/length, release-train and docs-gate
  constraints), `__gem.md` (live defect table for the do-nothing path, 10-book
  endpoint probe matrix, ASIN case/namespace gotchas, PDF-less second-class
  evidence, cross-surface polish file list).
- **Lead verification this session (2026-12-08)**: `api.audible.com` catalog
  probes for `1250834384` (full) vs `B08XZY5ZF7` (empty stub — mus's ASIN
  disproved); first-party `content/<asin>/metadata?response_groups=chapter_info`
  unauthenticated chapter list (22 entries) vs Audnexus (equivalent data,
  third-party); bob-cli code checks `url_routing/verdict.rs:171-176` (PDF-less
  → `Legacy`), `rename/plan.rs:440-446` (skips `source_pdf.is_none()`),
  `create/{podcast_route.rs,meet_route.rs}` (route precedents),
  `tests/projection.rs:392,417` (`ref_type: books` anticipated);
  bob-mac-capture `Sources/RefsCore/RefsModel.swift:393` (guard on usable
  `sourcePDF`); decisions roster; live vault task `bob.md#^audible-ref`.
- **Figure**: adapted from gem's routing figure (Audnexus tier replaced with
  the first-party chapter endpoint); re-rendered and measured under the
  research PDF config (Mermaid CLI 12.0.0, 808.854 × 1072 px, fit 80.7%).
  grk's original rendered figures remain with its report in
  `audible_refs_are_books__grk_assets/`.
