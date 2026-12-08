# Audible Book Support for Bob Reference Notes

*Independent design research (`gem`) · 2026-12-08 · bob-cli workspace checkout · Bob vault, `bob-plugins`, and `bob-mac-capture` as of 2026-12-08 · target task: `~/bob/bob.md#^audible-ref` (prompted by Oliver Burkeman's **Four Thousand Weeks**, listed as "Four Thousand Miles" in the task req, from `ref/chat/next_productivity_book.md`).*

---

## Executive Summary & Verdict

**Yes — targeted, browserless Audible support is worth building, and it is smaller, cleaner, and far higher-leverage than it first appears.**

Two opposite traps loom here, and avoiding both is the whole design:

1. **The "do nothing" trap fails badly.** Live dry-runs of today's `bob ref create` against *Four Thousand Weeks* on Audible prove that pasting an Audible URL today silently produces a broken reference: it **hallucinates `published: 2027-01-03`** (scraped from Audible's *"Offer ends January 3, 2027"* free-trial banner instead of `2021-08-10`), drops the author (`Oliver Burkeman`), drops the book cover, files the book under `ref/blogs/`, prints 819–1,059 words of storefront reviews and trial chrome via a 13-second headless Chromium launch, fails to deduplicate across desktop/mobile/Cloud Player URL spellings, and lets `-L`/`%l` try to TTS-narrate the storefront page. Hand-authoring a PDF-less Markdown note is not a clean fallback either: `Bob Refs` (`Cmd+]`) hides every note without `source_pdf`, `bob ref rename` refuses it, and `url_routing` treats it as `legacy` rather than `in_library`.
2. **The "heavy Audible integration" trap is equally wrong.** Audible has no official API for user clips, bookmarks, or playback progress; reverse-engineered clients (`audible-cli`/`audible-rs`) require Amazon login, virtual device registration, and 2FA/CAPTCHA handling, and still cannot cleanly export mobile-only audio clips. Downloading DRM-locked AAX audio (170 MB–1.3 GB per book) also collides directly with GitHub's 100 MB limit on the Git-synced vault.

**The winning middle path:** Reframe `^audible-ref` from *"build an Audible sync integration"* to **"make an Audible audiobook a first-class, beautiful `books` reference with a browserless Book Dossier PDF, fail-open chapter outline, and cross-surface book polish."**

Bob already has 80% of this pipeline from the recent Spotify podcast route (`spotify.rs`, `podcast/`, `podcast_route.rs`, `web_clip_render.py`). Live HTTP probes confirm that:
- Audible's public catalog API (`api.audible.<tld>/1.0/catalog/products/<UPPER_ASIN>`) works **unauthenticated** (9/9 real books across 4 marketplaces) and serves full metadata + 1024 px cover art.
- Audible's product pages (`www.audible.<tld>/pd/<UPPER_ASIN>`) serve clean **Schema.org `Audiobook` JSON-LD** to `User-Agent: bob-cli/1.0` with no CAPTCHA and no browser — a built-in Tier 2 fallback.
- The keyless **Audnexus API** (`api.audnex.us/books/<UPPER_ASIN>/chapters?region=<region>`) returned complete chapter titles, millisecond start offsets, and chapter durations on **9/9 probed books (100%)** — making it an ideal fail-open Tier 3 enrichment.

Ship in **two focused phases** (plus small optional follow-ups):
- **Phase 1 (`bob-cli`):** `audible.rs` + `audible/` dossier builder + `audible_route.rs` + `web_clip_render.py` `audiobook` dossier template → files under `ref/books/<stem>.md` and `lib/books/<stem>.pdf` with cover art, narrator, runtime, series, sanitized overview, and a full timestamped Chapter Table that doubles as a Highlights annotation scaffold.
- **Phase 2 (`bob-cli`, `bob-plugins`, `bob-mac-capture`, vault):** Surface polish so books look native everywhere — page-1 cover thumbnail, `.orange` tint, and `book`/`audible` search words in Bob Refs; `narrator` + `duration_minutes` in Ref Card bylines (benefiting podcasts too) plus a safe `🎧 Audible ↗` access link; `books` in Reading Board and `refs.base`.

---

## 1. Current State & Empirical Evidence

### 1.1 What exists in Bryan's vault today

Scanning `~/bob/ref/` (1,481 Markdown files across 9 subdirectories) and legacy book notes establishes how books sit in Bob today:

- **Zero modern `ref/books/` notes.** Current directories under `~/bob/ref/` are `chat` (806), `zorg` (322), `ai` (282), `blogs` (29), `papers` (19), `docs` (11), `notes` (8), `meetings` (2), and `podcasts` (2). All 11 `ref_type: "books"` notes live under `ref/zorg/` as migrated read-only legacy records.
- **Historical Audible habit.** Legacy notes (`ref/zorg/books/think_and_grow_rich.md`, `ref/zorg/books/the_superior_man.md`, `book_ideas.md`) show Bryan previously tagged audiobooks `file:: AUDIBLE` with Amazon URLs and collected short quotes/terms tagged by chapter (e.g. `lit/feel_good_productivity.md` uses `[[quote]] from C2:`, `from C7:`, plus a small `## CHAPTERS` index; `lit/before_they_are_hanged.md` collects favorite quotes under `## [[quote]]`).
- **Modern `ref/` conventions.** Across all modern PDF-backed notes, Bryan relies on Highlights annotations synced into `<!-- highlights:begin --> ... <!-- highlights:end -->` and `#task` follow-ups filed into parent notes (`annotation_task_relation: inspired by` in `~/.config/bob/config.yml`). Only 1 modern note (`ref/docs/obsidian_bases.md`) carries prose outside Highlights, though `src/native/highlights_ref/region.rs` (`split_note_body`) and `src/native/ref_library/show.rs` (`own_notes`) already preserve and display user-authored prose written outside the managed region.
- **The immediate book:** `~/bob/bob.md:62-64` tracks `^audible-ref` (*"Add excellent support for Audible ref notes!"*) with child requirement *"Add 'Four Thousand Miles' ref note (bought Audible book with credit)!"* linking to `gtd.md#^find-new-productivity-book`. `ref/chat/next_productivity_book.md` confirms the consensus #1 recommendation is Oliver Burkeman's ***Four Thousand Weeks: Time Management for Mortals*** (US Audible ASIN `1250834384`, 6 h 13 min, author-narrated, Macmillan Audio, released `2021-08-10`).

### 1.2 What happens if you do nothing today (reproduced live)

Running `bob ref create --dry-run` on two real URL spellings for *Four Thousand Weeks* exposes seven concrete defects in the current article pipeline:

```bash
bob ref create "https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/1250834384?source_code=ASSGB149080119000H&share_location=pdp" -d -P gtd
bob ref create "https://www.audible.com/pd/1250834384?source_code=ASSGB149080119000H" -d -P gtd
```

| # | Observed defect (live dry-run, 2026-12-08) | Root cause in `bob-cli` |
|---|---|---|
| 1 | **`published: 2027-01-03 (visible-date)`** — future date hallucinated instead of `2021-08-10` | `readJsonLd` ignores `@type: Audiobook`; visible-date fallback scraped Audible's *"Offer ends January 3, 2027"* free-trial banner |
| 2 | **No `author` field at all** | Schema.org `Audiobook` JSON-LD is unrecognized by the article extractor |
| 3 | **Wrong shelf: `ref/blogs/` and `lib/blogs/`** | `DEFAULT_ARTICLE_REF_TYPE` (`create.rs`) and `INGEST_ARTICLE_REF_TYPE` (`ingest.rs`) default to `blogs` |
| 4 | **Broken deduplication & dirty `source_url`** | `TRACKING_PARAMS` (`clip_url.rs:17`) strips only `fbclid`/`gclid`/`mc_*`/`ref_src`/`utm_*`; `source_code`, `share_location`, `qid`, `sr`, `pf_rd_*` stay, and `/pd/<slug>/<ASIN>` vs `/pd/<ASIN>` vs `/ac/...` vs `/webplayer?asin=...` yield distinct dedupe keys |
| 5 | **Storefront junk PDF & dropped cover art** | 12–13 s headless Chromium launch produces `fidelity: warn (1059/1251 words, 0/0 images)` — drops the cover (`page showed 1 large images below the title; extraction kept 0`) and scrapes customer reviews and upsell chrome |
| 6 | **`-L` / `%l` footgun** | Treats the book as an article, so `-L` would invoke `sase listen render` to TTS-narrate the Audible store page |
| 7 | **Hand-authored PDF-less workaround breaks Bob surfaces** | `RefsModel.swift:393` (`Bob Refs`) drops rows with `source_pdf == nil`; `rename/plan.rs:443` refuses PDF-less notes; `url_routing/verdict.rs:131` classifies PDF-less ref notes as `legacy` instead of `in_library` |

### 1.3 Live external probes: what Audible actually exposes (2026-12-08)

All probes below were executed live over plain HTTPS using `User-Agent: bob-cli/1.0` with no authentication, cookies, or browser.

#### Probe A — Audible Public Catalog API (`api.audible.<tld>/1.0/catalog/products/<ASIN>`)
Querying `?response_groups=contributors,media,product_attrs,product_desc,product_extended_attrs,product_plans,rating,series,category_ladders,relationships&image_sizes=500,1024`:
- **Works unauthenticated** across all tested marketplaces (`api.audible.com`, `api.audible.co.uk`, `api.audible.ca`, `api.audible.com.au`).
- Returns complete structured JSON: `title`, `subtitle`, `authors[]`, `narrators[]`, `publisher_name`, `release_date`/`issue_date`, `runtime_length_min`, `format_type` (`unabridged`/`abridged`), `language`, `publisher_summary` (clean HTML), `product_images` (`500` and **`1024`** px URLs on `m.media-amazon.com`), `series[]` (`title`, `sequence`, `asin`), `category_ladders[]`, `rating` (`display_average_rating`, `num_ratings`, `num_reviews`), and `content_delivery_type` (`SinglePartBook`, `MultiPartBook`, `BookSeries`, `PodcastParent`).
- **Critical gotcha #1 — ASIN case sensitivity:** `api.audible.com/1.0/catalog/products/b0cb94y4sz` returned HTTP 200 with an **empty stub** (`asset_details: []`, no `title`), whereas `B0CB94Y4SZ` returned full metadata. **ASINs must be uppercased** before any API call or dedupe key (opposite of Spotify's case-preserving base62 IDs).
- **Critical gotcha #2 — Numeric ASINs are common:** 3 of 9 probed books use 10-digit ISBN-10 ASINs (`1250834384` *Four Thousand Weeks* US, `1473564956` UK, `1524779261` *Atomic Habits*), not `B0...`. Parsers must accept `[0-9A-Za-z]{10}` (specifically `B0[A-Z0-9]{8}` or `[0-9]{9}[0-9X]`, normalized uppercase).
- **Critical gotcha #3 — `/pd/` is not only books:** Audible serves series pages (`/pd/The-Stormlight-Archive-Audiobook/B006K1RP8I`, `content_delivery_type: "BookSeries"`) and podcasts (`content_delivery_type: "PodcastParent"`) under `/pd/`. Checking `content_delivery_type` prevents filing a series or podcast show as a book.
- **Critical gotcha #4 — Marketplace-scoped ASINs:** *Four Thousand Weeks* is `1250834384` on US (`audible.com`, 373 min, Macmillan Audio) and `1473564956` on UK (`audible.co.uk`, 354 min, Vintage Digital). Canonical identity must include the marketplace host.

#### Probe B — Audible Product Pages (`www.audible.<tld>/pd/<ASIN>` & `/ac/` & `/webplayer`)
- `www.audible.com/pd/1250834384` and `www.audible.com/ac/Four-Thousand-Weeks-Audiobook/1250834384` both returned **HTTP 200** (redirecting cleanly to `/pd/Four-Thousand-Weeks-Audiobook/1250834384`), no CAPTCHA, with full Schema.org `@type: "Audiobook"` JSON-LD (`name`, `description`, `image`, `abridged`, `author`, `readBy`, `publisher`, `datePublished`, `inLanguage`, `duration: "PT6H13M"`, `aggregateRating`).
- `www.audible.com/webplayer?asin=1250834384` returned HTTP 200 (`Audible Cloud Player`).
- `m.audible.com/pd/1250834384` timed out — confirming that incoming `m.audible.<tld>` links must be canonicalized to `www.audible.<tld>` before fetching.

#### Probe C — Audnexus Chapters (`api.audnex.us/books/<ASIN>/chapters?region=<region>`)
Tested across 9 diverse books (nonfiction, productivity, classics, epic fantasy; US + UK):

| Book | ASIN | Runtime | Narrator(s) | Audnexus chapters | Sample chapters |
|---|---|---:|---|---:|---|
| *Four Thousand Weeks* (US) | `1250834384` | 6 h 13 m | Oliver Burkeman | 20 | `Introduction: In the Long Run…`, `Part I: Choosing to Choose`, `1. The Limit-Embracing Life` |
| *Four Thousand Weeks* (UK) | `1473564956` | 5 h 54 m | Oliver Burkeman | 21 | `Quotations`, `PART I - Choosing to Choose`, `Chapter 1: The Limit-Embracing Life` |
| *Slow Productivity* | `B0CB94Y4SZ` | 6 h 17 m | Cal Newport | 12 | `Opening Credits`, `Introduction`, `Part 1: Foundations` |
| *Outlive* | `B0B6444XS3` | 17 h 07 m | Peter Attia MD | 28 | `Opening Credits`, `Disclaimer`, `Author's Note` |
| *Atomic Habits* | `1524779261` | 5 h 35 m | James Clear | 34 | `Introduction: My Story\t` *(note trailing tab!)*, `1: The Surprising Power…` |
| *Deep Work* | `B0189PX1RQ` | 7 h 44 m | Jeff Bottoms | 13 | `Introduction`, `Part 1: The Idea`, `Chapter 1: Deep Work Is Valuable` |
| *The Way of Kings* | `B003ZWFO7E` | 45 h 30 m | Michael Kramer, Kate Reading | 100 | `Prelude to the Stormlight Archive`, `Prologue: To Kill` |
| *Meditations for Mortals* | `B0CW4ST43L` | 4 h 04 m | Oliver Burkeman | 38 | `Epigraphs`, `Introduction: The imperfect life`, `Week One: Being Finite` |
| *The War of Art* | `B07PQ9GLDV` | 2 h 29 m | Steven Pressfield | 98 | `Foreword`, `The Unlived Life`, `What I Know` |
| *Thinking, Fast and Slow* | `B005TKKCWC` | 20 h 02 m | Patrick Egan | 46 | `Part I. Two Systems`, `1. The Characters of the Story` |

**Result:** 10/10 lookups (9 titles + UK edition) returned accurate chapters with millisecond `startOffsetMs` and `lengthMs`. Two hygiene lessons surfaced immediately: chapter titles can contain trailing tabs (`Introduction: My Story\t`), and books range from 12 to 100 chapters (requiring responsive column layout in the PDF). Because `api.audnex.us` is a community third-party service, chapter enrichment must remain strictly **fail-open** with a short timeout and one clear warning on miss.

#### Probe D — Amazon URLs vs. Audible ASINs
Testing 5 Audible ASINs (`1250834384`, `B0CB94Y4SZ`, `B0B6444XS3`, `B0CW4ST43L`, `1524779261`) on `www.amazon.com/dp/<ASIN>` returned **HTTP 404 on 5/5**. Conversely, testing 3 historical Amazon book ASINs from Bryan's vault (`B005P1YCNK`, `B01NA993PI`, `B07Q44TKTD` — including an "Audible Audio Edition" listing) against `api.audible.com` returned **empty stubs (`title: null`) on 3/3**. Amazon retail ASINs and Audible catalog ASINs are separate namespaces, and Amazon product pages emit ~1.2 MB HTML with zero JSON-LD. **Conclusion:** do not hijack `amazon.com/dp/` URLs into the Audible route.

#### Probe E — Audible Deep Links & Clips Export
- **No public timestamp deep links:** Neither `audible://` (which only launches the app) nor `audible.com/webplayer?asin=<ASIN>` honors public timestamp/chapter query parameters — Cloud Player overrides URL parameters with the account's cloud playback position. Chapter rows in the PDF should display crisp timestamps and durations as plain tabular metadata, never broken deep links.
- **No official Clips & Bookmarks export:** Audible clips (5–45 s audio snippets + optional text notes) live in mobile app storage with no official export or Readwise sync. Third-party extractors require Amazon account auth and break frequently on 2FA/CAPTCHA changes.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

### Is this a good idea?

**Yes — with a clear scope boundary.** Comparing Audible books against Bob's two other reference media explains both why support matters and where to stop:

| Dimension | Web Article / Paper | Spotify Podcast Episode | Audible Audiobook |
|---|---|---|---|
| Consumption span | 5–45 min | 20–90 min | **4–45+ hours across days/weeks** |
| Full text available? | Yes (HTML / PDF) | Often yes (publisher RSS VTT) | **No** (DRM audio, no public transcript) |
| Primary listening surface | Highlights on Mac | Spotify app + Highlights transcript | **Audible mobile app** (walks/commutes) + Cloud Player |
| Deep-linkable timestamps? | Page anchors | Yes (`?t=<sec>`) | **No** |
| Structural anchor for notes | Headings / pages | Show notes + chapters | **Chapters (timestamps + durations) + narrator + overview** |

Because an audiobook has no verbatim transcript and is listened to over days away from the desk, **two things matter most**: (1) capturing the book into Bob must be effortless, fast, accurate, and visually gorgeous across every Bob surface; and (2) taking notes while or after listening must fit naturally into Bob's existing Highlights + Obsidian + Capture workflows without inventing parallel plumbing.

### Justified adjustments to the implied requirements

1. **File under `ref_type: books`, not `audiobooks` or `audible`.** `books` is already wired into `docs/highlights-ref-sync.md`, `bob-plugins`'s `REF_CARD_KIND_VOCABULARY` (`📕 Book`, Lucide `book`), `bob-mac-capture`'s `RefKind.book` (`books.vertical`), and 11 migrated zorg book notes. A book's shelf is `books`; format provenance (`audible.com`, `narrator`, `duration_minutes`, `AUDIOBOOK` PDF masthead) distinguishes audiobooks without splitting a small books collection by vendor. (`-t` remains an explicit override.)
2. **Keep the PDF-backed architecture via a Book Dossier PDF.** Making PDF-less notes first-class would force invasive changes across `RefsModel.swift` (`Bob Refs`), `rename/plan.rs`, `url_routing/verdict.rs`, `sources.rs`, and `ingest.rs`, while losing Highlights chapter annotation, `#task` extraction, and Bob Refs cover thumbnails. A ~100 KB 2–3 page Book Dossier PDF takes <1 s to render and inherits every Bob invariant (`references-are-ingested-at-birth`, `reference-parent-is-projected-eagerly`, `reference-ids-follow-file-stems`, `reference-renames-keep-identity`, `reference-sources-are-preserved-write-once`) for free.
3. **Scope input strictly to Audible URLs (not Amazon `/dp/` or title search).** Live probes showed `amazon.com/dp/` uses a separate ASIN namespace, and title-search CLI capture (`bob ref create --audible "Four Thousand Weeks"`) is dangerous because Audible's catalog is full of "$2.99 Summary of …" knockoffs and regional editions with different narrators. URL-first guarantees the exact edition Bryan bought, adds zero new CLI subcommands or flags (`cli_rules.md`), and fails closed on non-book Audible paths (series, podcasts, author pages, search, library).
4. **Never add chapter checkboxes or playback-progress tracking to the Reference Note.** Per `glossary:Reference Note`, a reference note holds no open tasks — chapter checkboxes would break `ref_tasks` invariants and duplicate what the Audible app already tracks to the second. Track book-level status (`ready` → `next` → `wip` → `read`/`abandoned`) via the single `^ref-<stem>` reading task.
5. **Do not seed an empty `## Notes` heading in the note body at birth.** Reading `src/native/highlights_ref/region.rs:405-452` reveals a subtle trap: `split_note_body` treats any text outside H1, managed embed, `## Highlights`, managed region, and `## Tasks` as `own_notes`. Seeding an empty `## Notes` heading would make `own_notes` non-empty for every untouched book, causing `bob ref show` to print a blank `### Notes / ## Notes` section. Keep birth-generated note bodies identical to every other v2 reference note; Bryan writes `## Notes` only when he actually takes Obsidian notes (or annotates chapters directly in Highlights).
6. **No Audible account auth, clip scraping, or audio mirroring.** Explicitly out of scope for the same reliability, ToS, and Git-size reasons established in `research:202611/spotify_episode_capture_route/spotify_episode_capture_route__final.md`.

---

## 3. Feature Assessment: What Bob Should (and Should Not) Build

| Feature | Recommendation | Confidence | Why |
|---|---|---|---|
| Browserless Audible URL route (`audible.rs` + `audible/` + `audible_route.rs`) | **Build (Phase 1)** | Very High | Eliminates all 7 live defects; 10–20× faster than Chromium; works in CLI, Capture, and Keep |
| Canonical identity `https://www.audible.<tld>/pd/<UPPER_ASIN>` | **Build (Phase 1)** | Very High | Deduplicates desktop, mobile share, `/ac/`, and Cloud Player URLs; prevents lowercase API stub bug |
| Two-tier metadata ladder (Catalog API → page JSON-LD) | **Build (Phase 1)** | Very High | Zero OAuth, zero browser; automatic resilience if catalog API `response_groups` ever shift |
| Fail-open Audnexus chapter table (`highlights.audible.chapters: auto\|off`) | **Build (Phase 1)** | High | 10/10 live hit rate; turns a thin blurb card into a genuinely useful chapter map & Highlights annotation surface |
| Book Dossier PDF (`kind: "audiobook"` in `web_clip_render.py`) + write-once `source.md` | **Build (Phase 1)** | Very High | Museum-grade page-1 cover plate, chapter durations, sanitized overview; `bob ref code` exposes chapters to agents |
| `summary:` populated from concise Audible `subtitle` (≤120 chars) | **Build (Phase 1)** | High | Already in `MARKER_EXTRA_ORDER`; gives Ref Card an instant dek (*"Time Management for Mortals"*) editable via `=` |
| Refuse `-L`/`%l`, `-H`, multi-URL collections, series, podcasts | **Build (Phase 1)** | Very High | Matches Spotify route discipline; prevents TTS-narrating a store page or filing a series as one book |
| `bob-mac-capture` Bob Refs polish (`.book` thumbnail, `.orange` tint, `book`/`audible` search words) | **Build (Phase 2)** | Very High | Tiny, surgical Swift edits (~15 lines) that immediately make books look first-class in `Cmd+]` |
| Optional `narrator` & `duration_minutes` provenance fields + Ref Card byline & `🎧 Audible ↗` chip | **Build (Phase 2)** | High | Follows `meetings`'s `highlights_marker_fields` + `props/roles.rs` pattern; `duration_minutes` helps podcasts too |
| `books` in `READING_BOARD_KIND_MAP` and vault `~/bob/refs.base` | **Build (Phase 2)** | Very High | Fixes `🔖 Ref` fallback in `refs.base` and aligns Reading Board with `REF_CARD_KIND_VOCABULARY` |
| `a.co` short-link redirect resolution to Audible in `create` / `ingest` | **Optional (Phase 3)** | Medium | Useful if Bryan shares `a.co` links from the Audible mobile app; must pass through or refuse non-Audible `a.co` targets safely |
| Audible mobile Share-to-Keep boilerplate unwrapping in `gkeep/plan.rs` | **Optional (Phase 3)** | Medium | Audible mobile share prepends *"Listen to … on Audible."* before the URL; only unwrap exact stock boilerplate so user prose is never dropped |
| `bob ref note <REF> <TEXT>` CLI append helper | **Defer** | Low | Wait until Bryan uses Obsidian + Highlights + `@gtd+ref-...` on 2–3 books before adding CLI surface |
| Audible OAuth / `audible-cli` clip sync / AAX audio download / chapter checkboxes / Amazon `/dp/` route | **Reject** | Very High | Fragile, ToS/DRM-encumbered, Git-hostile, or breaks Bob's reference-note invariants |

---

## 4. Recommended Design

### 4.1 Architecture overview

```mermaid
---
title: "What does an Audible URL become?"
accTitle: "Audible link routing and metadata fallback ladder"
accDescr: "Audible product URLs normalize to marketplace host plus uppercase ASIN, fetch metadata via catalog API or page JSON-LD, enrich fail-open with Audnexus chapters, and render a Book Dossier PDF under books/."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  IN["`**Audible URL**<br/>/pd, /ac, or /webplayer`"]
  Q1{{"`**Valid book URL?**`"}}
  REF1["`**Refuse, exit 2**<br/>author, search, library, -L`"]
  CANON["`**Canonical identity**<br/>host + uppercase ASIN`"]
  META["`**Metadata ladder**<br/>Catalog API, then JSON-LD`"]
  Q2{{"`**Title and book?**`"}}
  REF2["`**Fail closed**<br/>series, podcast, or 404`"]
  Q3{{"`**Audnexus chapters?**`"}}
  NOCH["`**Book Dossier PDF**<br/>overview only + 1 warning`"]
  FULL["`**Book Dossier PDF**<br/>cover, chapters, overview`"]
  IN --> Q1
  Q1 -->|No| REF1
  Q1 -->|Yes| CANON
  CANON --> META
  META --> Q2
  Q2 -->|No| REF2
  Q2 -->|Yes| Q3
  Q3 -.->|"missing or timeout"| NOCH
  Q3 ==>|"chapters matched"| FULL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class IN,CANON,META focus
  class Q1,Q2,Q3 decision
  class REF1,REF2,NOCH,FULL outcome
```

*Every Audible book URL canonicalizes to its marketplace host plus uppercase ASIN, climbs a browserless Catalog API → JSON-LD ladder, attaches Audnexus chapters fail-open with one warning on miss, and prints a Book Dossier PDF under `books/`; non-book paths, series, podcasts, and `-L` fail closed with hints.* *(Rendered 800.6 × 1072 px, fit 81.5%, Mermaid CLI 12.0.0.)*

```mermaid
---
title: "Where do playback, tracking, and notes live?"
accTitle: "Ownership boundaries across Audible and Bob surfaces"
accDescr: "Audible owns DRM audio playback while Bob owns the Book Dossier PDF, the Obsidian Reference Note and reading task, and quick access in Bob Refs and the Reading Board."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 20
    wrappingWidth: 250
---
flowchart TD
  PLAY["`**Audible App & Cloud Player**<br/>owns DRM audio & playback position`"]
  subgraph BOB["Bob Vault (durable notes & GTD state)"]
    direction TB
    PDF["`**Book Dossier PDF**<br/>lib/books/stem.pdf in Highlights`"]
    NOTE["`**Reference Note & Ref Card**<br/>ref/books/stem.md in Obsidian`"]
    TASK["`**Reading Task**<br/>parent note ^ref-stem`"]
    REFS["`**Bob Refs & Reading Board**<br/>cover thumbnail, queue, Cmd+]`"]
    PDF -->|"bob ref scan syncs<br/>highlights & #tasks"| NOTE
    NOTE <-->|"eager parent projection<br/>and status mirror"| TASK
    PDF -->|"page-1 cover<br/>& metadata"| REFS
    TASK -->|"reading lane<br/>& Today pill"| REFS
  end
  PLAY -.->|"metadata & links only<br/>no audio mirrored"| PDF
  PLAY -.->|"notes via Keep,<br/>Capture, or Obsidian"| NOTE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class PLAY muted
  class PDF,NOTE,TASK focus
  class REFS outcome
  style BOB fill:none,stroke:#3B78C2
```

*Audible owns DRM audio playback and playback position while Bob owns identity, the reading task, and durable notes across three synchronized surfaces: Highlights, Obsidian, and Bob Refs.* *(Rendered 461.4 × 1111 px, fit 80.4%, Mermaid CLI 12.0.0.)*

---

### 4.2 Phase 1 — Audible identity, browserless metadata, and Book Dossier PDF (`bob-cli`)

Modeled directly on `src/native/highlights_ref/spotify.rs`, `podcast/`, and `create/podcast_route.rs`:

#### 1. Pure URL grammar & identity (`src/native/highlights_ref/audible.rs`)
- **Marketplace allowlist** (exact host match after optional `www.` or `m.` prefix; never `*.audible.com` so `help.audible.com` stays a normal web article):

  | Storefront host | Catalog API host | Audnexus `region` |
  |---|---|---|
  | `audible.com` | `api.audible.com` | `us` |
  | `audible.co.uk` | `api.audible.co.uk` | `uk` |
  | `audible.ca` | `api.audible.ca` | `ca` |
  | `audible.com.au` | `api.audible.com.au` | `au` |
  | `audible.de` | `api.audible.de` | `de` |
  | `audible.fr` | `api.audible.fr` | `fr` |
  | `audible.co.jp` | `api.audible.co.jp` | `jp` |
  | `audible.it` | `api.audible.it` | `it` |
  | `audible.es` | `api.audible.es` | `es` |
  | `audible.in` | `api.audible.in` | `in` |
  | `audible.com.br` | `api.audible.com.br` | `br` |

- **Accepted paths:**
  - `/pd/<slug>/<ASIN>` and `/pd/<ASIN>` (optional trailing slash)
  - `/ac/<slug>/<ASIN>` and `/ac/<ASIN>`
  - `/webplayer` with query `asin=<ASIN>`
- **ASIN grammar:** 10 ASCII alphanumeric characters (`[0-9A-Za-z]{10}`) containing at least one digit (matches both `B0[A-Z0-9]{8}` and 10-digit ISBN-10 ASINs like `1250834384`), **normalized to uppercase**.
- **Canonical URL & dedupe key:** `https://www.<host>/pd/<UPPER_ASIN>` (e.g. `https://www.audible.com/pd/1250834384`). All query parameters (`source_code`, `share_location`, `qid`, `sr`, `ref`, `pf_rd_*`, `plink`) and fragments are dropped from identity. Wire into `clip_url::validate_and_clean`, `clip_url::dedupe_key_for`, and `ref_library/identity.rs` (add optional `asin` field or key `audible:<region>:<ASIN>` alongside the canonical URL key so `bob ref find` matches any Audible URL spelling).
- **Routing & refusals:**
  - Add `RouteHint::Audiobook` (`"audiobook"`) in `url_routing/intent.rs`. `Bob Mac Capture`'s `CaptureRefPresentation.swift:261` automatically renders `"Audiobook"` via `capitalizedWord(hint)`.
  - `url_routing/policy.rs` admits only parsed Audible book URLs (non-book Audible paths like `/author/`, `/series/`, `/search`, `/library`, `/wl` stay ordinary items in Capture/Keep and refuse with exit 2 + hint in `bob ref create`).
  - Refuse `-L`/`--listen` (`--listen does not apply to Audible audiobooks: the book is already audio; drop -L or pass --audio FILE`), `-H`/`--html`, and multi-URL collections; in Capture/Keep, `%l` plans without listen and attaches a `listen_hint` (matching `SpotifyEpisode::listen_ignored_hint`).
- **Filing defaults:**
  - `DEFAULT_BOOK_REF_TYPE = "books"` (`default_ref_type_for_kind("audiobook", ...)` and `INGEST_BOOK_REF_TYPE = "books"`).
  - Stem = `-N`, else `title_stem(&dossier.title)` from the book **title alone** (never title + subtitle — so *Four Thousand Weeks* becomes `four_thousand_weeks`, never `four_thousand_weeks_time_management_for_mortals`), else `audible_<lowercased_asin>`.

#### 2. Metadata ladder & chapter enrichment (`src/native/highlights_ref/audible/`)
Every network hop uses `fetch.rs` (SSRF-guarded, pinned redirects, `User-Agent: bob-cli/1.0`, bounded timeouts):

1. **Tier 1 — Audible Public Catalog API** (15 s cap):
   `GET https://api.<host>/1.0/catalog/products/<UPPER_ASIN>?response_groups=contributors,media,product_attrs,product_desc,product_extended_attrs,rating,series,category_ladders&image_sizes=500,1024`
   - Validate `product.title` is non-empty.
   - Check `content_delivery_type`: refuse `BookSeries` (*"Audible series pages are not single books; capture one audiobook from the series instead"*) and `PodcastParent` (*"Audible podcast shows are not single references"*) with exit 2.
   - Extract: `title`, `subtitle`, `authors` (formatted via `collection_name::author_display` — `"Peter Attia MD and Bill Gifford"`), `narrators` (same formatter), `publisher_name`, `release_date` (fallback `issue_date`, validated `YYYY-MM-DD`), `runtime_length_min`, `format_type`, `language`, `publisher_summary`, `product_images["1024"]` (fallback `"500"`), primary `series` (`title` + `sequence`), leaf categories from `category_ladders` (deduped, max 3), and `rating` (`display_average_rating` + `num_ratings`).
2. **Tier 2 — Public Audible Product Page JSON-LD** (20 s cap; runs only if Tier 1 fails or returns an empty stub):
   `GET https://www.<host>/pd/<UPPER_ASIN>`
   - Parse `<script type="application/ld+json">` blocks defensively for `@type: "Audiobook"` (`name`, `author`, `readBy`, `publisher`, `datePublished`, `duration` ISO-8601 `PT…`, `abridged`, `inLanguage`, `description`, `image`, `aggregateRating`).
   - **Fail closed** if neither Tier 1 nor Tier 2 yields a real title (naming the marketplace in the hint in case a UK/CA ASIN was opened on `.com`).
3. **Cover Art** (reusing `podcast::cover::fetch_cover` — 5 MiB cap, magic-byte JPEG/PNG/WebP sniff, fail-open with one warning).
4. **Tier 3 — Audnexus Chapters** (`highlights.audible.chapters: auto | off`, default `auto`; 10 s cap; skipped in dry-run only? Better: check in dry-run too so dry-run reports `chapters: 20 (api.audnex.us)` just like podcast dry-run reports `feed:`!):
   `GET https://api.audnex.us/books/<UPPER_ASIN>/chapters?region=<region>`
   - Normalize each chapter title with `clean_line` (strips `\t`, `\r`, `\n`, and invisible chars — caught on *Atomic Habits*).
   - Detect structural **Part dividers** (very short entries ≤15 s matching `^(Part|Book|Volume|Act|Section)\b` case-insensitively) and **front/back credits** (`Opening Credits`, `End Credits`, `Closing Credits`, `Copyright`) for clean typographic hierarchy without deleting any chapter.
   - Strictly **fail-open**: any HTTP error, timeout, invalid JSON, or empty chapter list emits exactly one warning (`chapters unavailable: …`) and prints the dossier without chapters.

#### 3. Designing the Book Dossier PDF (`scripts/web_clip/web_clip_render.py` + `reader.css`)
Add `BOOK_DOSSIER_KIND = "audiobook"` alongside `PODCAST_EPISODE_KIND = "podcast_episode"` in `web_clip_render.py`, sharing Bob's print typography (Source Serif 4 Text, Inter, JetBrains Mono), Pillow image normalization, and HTML sanitizer (`clean_dossier_html`):

- **Page 1 — The Book Plate (looks crisp at both full Highlights scale and 300 × 388 px Bob Refs thumbnail scale):**
  - **Two-column masthead (`.book-card`):**
    - Left: Square cover art (`1.55 in × 1.55 in`, 1px hairline border `#d6d3cd`, 3px radius, unmodified artwork).
    - Right:
      - **Kicker:** `AUDIOBOOK · MACMILLAN AUDIO` (or `AUDIOBOOK · THE STORMLIGHT ARCHIVE · BOOK 1` when `series` has a sequence).
      - **Title** (Source Serif 4 Bold): `Four Thousand Weeks`
      - **Subtitle** (Source Serif 4 Italic, muted): `Time Management for Mortals`
      - **Byline:** `By Oliver Burkeman · Read by the author` (when `narrators == authors`), else `By Cal Newport · Narrated by Jeff Bottoms`.
      - **Meta line:** `Unabridged · 6 h 13 min · Aug 10, 2021 · 4.7 ★ (6,589)` (only non-empty fields; never invented zeros).
      - **Action pills** (Bob ink palette, inline SVG glyphs, zero emoji font variance):
        - Primary: `▶ Cloud Player` (`https://www.<host>/webplayer?asin=<ASIN>`)
        - Secondary: `Audible page ↗` (`https://www.<host>/pd/<ASIN>`)
      - **Canonical URL** (quiet monospace): `audible.com/pd/1250834384`
  - **Genre tags** (subtle quiet hairline pills below the masthead, max 3 leaf genres: `Time Management` · `Personal Success` · `Philosophy`).
- **Chapters Table (`.book-chapters` — the functional centerpiece):**
  - Section heading: `Chapters` with quiet right-aligned summary (`20 chapters · 6 h 13 min`).
  - Each row shows: **start timestamp** (`0:18:48`, tabular monospace), **chapter title** (cleanly selectable text for Highlights annotations!), and **chapter duration** (`30 min`, right-aligned muted tabular monospace — lets Bryan pick a chapter that fits a 25-minute walk).
  - Part dividers (`Part I: Choosing to Choose`) render as full-width subtle uppercase sub-headers; `Opening Credits` / `End Credits` render at muted opacity so timestamps stay exact without clutter.
  - **Responsive columns:** Single-column spacious layout for ≤24 chapters (so *Four Thousand Weeks* is effortless to read and highlight on pages 1–2); balanced two-column compact layout for >24 chapters (so *The Way of Kings*'s 100 chapters stay compact at ~3 pages).
- **Publisher Overview:**
  - Cleanly sanitized `publisher_summary` HTML (`<br><br>` normalized to `<p>`, `<img>` and empty anchors stripped, bold/italics/lists preserved).
- **Provenance Footer:**
  - `Metadata: Audible public catalog (US) · Chapters: Audnexus (20 chapters) · ASIN 1250834384 · Captured Dec 8, 2026`
- **Write-once source store (`.bob/ref-sources/books/<stem>--<hash>/source.md`):**
  - Saved via `persist_article_store` in both `create/audible_route.rs` and `ingest.rs`, preserving the complete Markdown representation (metadata, chapter table with timestamps + durations, and publisher overview) so `bob ref code <stem>` and SASE agents can read the chapter outline offline.
- **Full recapture parity:** Support `-f reread` and `-f overwrite` in `audible_route.rs` (mirroring `podcast_route.rs`), plus dry-run preview showing field origins (`(audible catalog)` vs `(audible page)` vs `(override)`), chapter count, cover status, and marker preview.

#### 4. Frontmatter & marker fields (clean, minimal, contract-safe)
Every Audible book stamps the standard marker fields:
- `status`, `parent`, `title` (book title only), `id` (stem), `source_url` (`https://www.audible.<tld>/pd/<UPPER_ASIN>`), `author`, `published` (`YYYY-MM-DD`), `summary` (concise `subtitle` when present and ≤120 chars), `captured`.
- Plus **two clean audio-reference provenance fields** (Phase 2, synced via `highlights_marker_fields`, matching `meet_route.rs`):
  - `narrator`: formatted narrator string (e.g., `"Oliver Burkeman"`, `"Jeff Bottoms"`, `"Michael Kramer and Kate Reading"`).
  - `duration_minutes`: integer runtime in minutes (e.g., `373` — machine-sortable in Dataview/`refs.base` and cleanly formatted as `6h 13m` in UI surfaces; reusable by `podcasts` too!).
- Register `narrator` and `duration_minutes` as `owned_derived` in `src/native/props/roles.rs` (under `NoteKind::Reference`, alongside `meeting_start`/`notes_producer`) so `bob props` protects them and the Ref Card folds them cleanly under **Managed** in Properties.
- Keep `asin` **derived** from `source_url` in `ref_library/identity.rs` (exactly like `arxiv` and `doi`) rather than duplicating it as another frontmatter key.

---

### 4.3 Phase 2 — Cross-surface polish (`bob-mac-capture`, `bob-plugins`, vault)

Small, surgical updates that make books look and feel native across every Bob surface:

1. **`bob-mac-capture` (Bob Refs, `Cmd+]`):**
   - `Sources/BobMacCapture/Refs/RefsInspectorView.swift:564`: add `item == .book` to `showsThumbnailSlot(for:)` so the page-1 Book Cover Dossier thumbnail renders in the inspector.
   - `Sources/BobMacCapture/Refs/RefsVisualTokens.swift:246`: give `.book` its own `.orange` tint (currently unused; `.book` falls through to gray `.secondary`).
   - `Sources/RefsCore/RefsRanking.swift:571`: return `["book", "books", "audiobook", "audible"]` for `kindWords(.book)` so typing `book` or `audible` matches immediately.
   - *(Optional)* If `bob ref list` exposes `narrator` and `duration_minutes` additively on `RefRow` (non-breaking JSON addition), display them in the Bob Refs inspector facts row.
2. **`bob-plugins` (Ref Card & Reading Board):**
   - `242-plugin-reading-board-models.js`: add `books: refCardBoardKindEntry("books")` explicitly to `READING_BOARD_KIND_MAP` (`📕 Book`).
   - `249q-plugin-ref-note-card-model.js` & `249r-plugin-ref-note-card-dom.js`:
     - Add `narrator: true` and `duration_minutes: true` to `REF_NOTE_CARD_MANAGED_KEYS`.
     - Render narrator + formatted duration in the Ref Card byline when present (e.g., `Oliver Burkeman (read by author) · 6h 13m · audible.com ↗ · Aug 10, 2021`, or `Cal Newport · narrated by Jeff Bottoms · 7h 44m · audible.com ↗ · Mar 5, 2024`).
     - In `refNoteCardAccessRow`, when `source_url` is a validated `https://www.audible.<tld>/pd/<ASIN>` URL, render a quiet external link chip **`🎧 Cloud Player ↗`** (a standard `<a target="_blank" rel="noopener noreferrer">` anchor, matching `refNoteCardByline` — zero shell commands, passive render, safe on every OS).
3. **Vault `~/bob/refs.base`:**
   - Add `/books` (`"📕 Book"`) and `/meetings` (`"🤝 Meeting"`) branches to the `category` formula (line 7), and update `source` (line 10) to check `note.source_url` before legacy `note.url`.

---

### 4.4 The Day-to-Day Listening Workflow (How *Four Thousand Weeks* Actually Feels)

With Phase 1 + Phase 2 in place, Bryan's end-to-end experience with *Four Thousand Weeks* is effortless:

1. **Add the book (1 second):**
   ```bash
   bob ref create https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/1250834384 -P gtd
   ```
   *(Or paste the URL into Bob Mac Capture as `@gtd <URL>`, or share the URL to Google Keep → `bob gkeep pull`.)*
   Bob fetches metadata + 1024 px cover + 20 chapters in <1 s, prints `lib/books/four_thousand_weeks.pdf`, files `ref/books/four_thousand_weeks.md`, and inserts `- [ ] #task #ref [[ref/books/four_thousand_weeks|Four Thousand Weeks]] ^ref-four-thousand-weeks` into `gtd.md`.
2. **Start listening:**
   - Pull it into Today (`bob ref today four_thousand_weeks`, or `Cmd+]` → Bob Refs → Link to Today, or link it in Obsidian). Reading Board, Ref Card, and Bob Refs all show `📕 Book · Reading` with the real cover thumbnail.
   - Listen in the **Audible mobile app** on walks/commutes, or click `▶ Cloud Player` from Highlights / the Ref Card on Mac.
3. **Take notes (three frictionless paths, zero lock-in):**
   - **Chapter-anchored Highlights annotations (best for structured takeaways & follow-up tasks):** Open the Book Dossier PDF in Highlights (`Cmd+]` → `Four Thousand Weeks`), highlight a chapter row (e.g., `2. The Efficiency Trap`), and attach a comment, `# Theme` Annotation Section, or `#task` follow-up. `bob ref scan` syncs everything into `ref/books/four_thousand_weeks.md` and auto-files `#task` follow-ups into `gtd.md` linked `inspired by [[gtd#^ref-four-thousand-weeks]]`.
   - **Freeform Obsidian notes (`## Notes`):** Write quotes, concepts, and chapter thoughts directly in `ref/books/four_thousand_weeks.md` under `## Notes` (above `## Highlights`). `bob ref scan` never touches it, and `bob ref show four_thousand_weeks` prints it under `### Notes`.
   - **On-the-go capture (walks/desk):** Voice-dictate or type a quick thought into Google Keep (or capture via Bob Mac Capture onto `@gtd+ref-four-thousand-weeks`, which renders live inside the ref note's embedded task!), then fold keepers into Highlights or `## Notes`. *(Note: child bullets under `^ref-four-thousand-weeks` archive into `done/gtd_done.md` with the reading task and stay embedded, whereas `bob ref show` reads `## Highlights` and `own_notes` — so durable notes belong in Highlights or `## Notes`.)*

---

### 4.5 Testing & Verification Plan

- **Grammar & canonicalization table (`audible.rs`):** all 11 marketplaces; `www.`/`m.`/bare hosts; `/pd/<slug>/<ASIN>`, `/pd/<ASIN>`, `/ac/<slug>/<ASIN>`, `/ac/<ASIN>`, `/webplayer?asin=<ASIN>`; both `B0...` and numeric ISBN-10 ASINs (`1250834384`); lowercase ASIN uppercasing; stripping `source_code`/`share_location`/`qid`/`sr`/`pf_rd_*`; rejecting lookalike/subdomain hosts (`help.audible.com`, `evil-audible.com`), `/author/`, `/series/`, `/search`, `/library`, and `amazon.com/dp/`.
- **Deduplication:** two different URL spellings of `1250834384` (slugged with `source_code` vs bare `/pd/1250834384` vs `/webplayer?asin=1250834384`) resolve to identical dedupe keys in `create`, `ingest`, `url_routing`, and `bob ref find`; US `1250834384` and UK `1473564956` stay distinct.
- **Metadata & enrichment fixtures (fake-curl seam mirroring `podcast::test_support::FakeSpotify`):**
  - Tier 1 Catalog API success (single-author self-narrated, multi-author + distinct narrator, multi-part series book);
  - Tier 1 empty stub / 500 → Tier 2 JSON-LD fallback;
  - `BookSeries` and `PodcastParent` → exit 2 refusal;
  - Both tiers fail → fail closed, no PDF written;
  - Audnexus chapters: 20 chapters (single column), 100 chapters (two-column), trailing tab normalization, 404/timeout → fail-open with exactly one warning;
  - `highlights.audible.chapters: off` skips Audnexus completely.
- **PDF & render assertions (`web_clip_render.py` + `mutool`):** title once, subtitle once, `"Read by the author"` when narrator matches author, accurate `published` date (never trial promo date), runtime formatted (`6 h 13 min`), chapter timestamps and durations present, sanitized overview with zero storefront chrome, write-once `source_markdown` populated.
- **CLI & cross-repo parity:** dry-run golden output; `-L`/`-H`/collection refusals; ingest parity (`books/<title_stem>`); `-f reread` and `-f overwrite`; `bob props` `owned_derived` contract tests for `narrator`/`duration_minutes`; Swift unit tests in `bob-mac-capture` (`RefsModel`, `RefsRanking`, `RefsVisualTokens`); JS fixture tests in `bob-plugins` (`ref-note-card`, `reading-board`).

---

## 5. Open Questions for Bryan

1. **Mobile Share-to-Keep (`a.co` & share boilerplate):** Do you plan to add Audible books mostly from your Mac browser/CLI, or by tapping **Share → Google Keep** in the Audible mobile app? If mobile Share → Keep is a primary entry point, pulling the optional Phase 3 `a.co` redirect + stock share-prefix unwrap into Phase 1 makes mobile capture one tap.
2. **Frontmatter `narrator` & `duration_minutes`:** Prefer adding these two managed fields in Phase 2 (so the Obsidian Ref Card byline shows `Oliver Burkeman (read by author) · 6h 13m` and podcasts can share `duration_minutes`), or prefer keeping zero new frontmatter keys (like the Spotify podcast route)?
3. **PDF & Ref Card action chip target:** Should the primary Audible pill open **`https://www.audible.com/webplayer?asin=<ASIN>`** (launches Cloud Player immediately on Mac if logged in) alongside `Audible page ↗` (`/pd/<ASIN>`), or should there be a single `▶ Open on Audible` pill pointing to `/pd/<ASIN>` (which works universally on Mac and triggers iOS Universal Links)?

---

## Sources & Provenance

- **Vault & config inspection (2026-12-08):** `~/bob/bob.md#^audible-ref`, `~/bob/gtd.md#^find-new-productivity-book`, `~/bob/ref/chat/next_productivity_book.md`, `~/bob/ref/podcasts/*.md`, `~/bob/ref/meetings/*.md`, `~/bob/ref/zorg/books/*.md`, `~/bob/lit/{feel_good_productivity,build_a_2nd_brain,7_habits,before_they_are_hanged,ddia}.md`, `~/bob/refs.base`, `~/bob/dash_references.md`, `~/.config/bob/config.yml`.
- **Codebase inspection:**
  - `bob-cli`: `src/native/highlights_ref/{spotify.rs,clip_url.rs,create.rs,ingest.rs,marker.rs,note.rs,region.rs,stamp.rs}`, `src/native/highlights_ref/podcast/{mod.rs,cover.rs,dossier.rs}`, `src/native/highlights_ref/create/podcast_route.rs`, `src/native/highlights_ref/rename/plan.rs`, `src/native/url_routing/{intent.rs,policy.rs,verdict.rs}`, `src/native/gkeep/plan.rs`, `src/native/ref_library/{mod.rs,row.rs,frontmatter.rs,facts.rs,identity.rs,show.rs}`, `src/native/ref_tasks/edit.rs`, `src/native/props/roles.rs`, `scripts/web_clip/web_clip_render.py`, `scripts/web_clip/template/reader.css`.
  - `bob-plugins`: `plugins/bob-ledger-tools/src/{240v-plugin-ref-card-vocabulary.js,241-plugin-reading-board-data.js,242-plugin-reading-board-models.js,249q-plugin-ref-note-card-model.js,249r-plugin-ref-note-card-dom.js,249t-plugin-ref-note-card-foot.js}`.
  - `bob-mac-capture`: `Sources/RefsCore/{RefsModel.swift,RefsRanking.swift}`, `Sources/BobMacCapture/Refs/{RefsInspectorView.swift,RefsVisualTokens.swift}`, `Sources/CaptureCore/CaptureRefPresentation.swift`.
- **Prior research & governing decisions:** `research:202611/spotify_episode_capture_route/spotify_episode_capture_route__final.md`; `decisions:reference-parent-is-projected-eagerly`, `decisions:reference-ids-follow-file-stems`, `decisions:reference-renames-keep-identity`, `decisions:reference-sources-are-preserved-write-once`, `decisions:references-are-ingested-at-birth`, `decisions:code-copy-reads-render-time-catalog`, `decisions:mac-capture-is-a-thin-client`, `decisions:open-pdf-writes-are-coordinated`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:recurring-occurrences-walk-when-due`; `sase/memory/cli_rules.md`.
- **Live probes (2026-12-08):** `bob ref create --dry-run` on slugged and bare Audible URLs for `1250834384`; unauthenticated HTTPS probes against `api.audible.{com,co.uk,ca,com.au}`, `www.audible.com/{pd,ac,webplayer}`, `m.audible.com/pd/`, `api.audnex.us/books/<ASIN>/chapters`, and `www.amazon.com/dp/<ASIN>` across 10 audiobook lookups and 3 vault Amazon ASINs.
