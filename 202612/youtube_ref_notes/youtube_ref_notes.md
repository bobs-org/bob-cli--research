# YouTube Video References (`^youtube-ref-notes`) — Consolidated Architecture, Critique, and Design

> **Research query:** How should the `^youtube-ref-notes` task from `~/bob/gkeep_inbox.md` be designed and implemented so the feature is intuitive, reliable, and beautiful? Critique the plan in general — whether it is a good idea and whether a different approach makes more sense — clearly call out any justified requirement adjustments, and end with a recommended solution.

![Infographic summarizing the YouTube video references design proposal: saving single video links as references while keeping reminders with links as ordinary tasks, generating a one-page Short poster or chapter-linked long-form dossier PDF, and returning to saved timestamps with Watch, From start, and Copy moment controls](youtube_ref_notes_infographic.png)

## Bottom line

**Verdict: BUILD** (with [six explicit scope adjustments](#explicit-adjustments-to-the-task-requirements)). Add YouTube single-video support as a first-class, PDF-backed **`ref_type: videos`** (`lib/videos/<stem>.pdf`, `ref/videos/<stem>.md`) media dossier route inside Bob's existing reference library, modeled directly on the shipped Spotify (`podcast_route.rs`) and Audible (`audiobook_route.rs`) dossier routes.

YouTube is the largest external medium missing from `ref/` (`papers`, `blogs`, `podcasts`, `books`, `meetings`, `notes`, `chat`). Because `youtube.com` and `youtu.be` currently sit in `DEFAULT_EXCLUDE_HOSTS`, sharing a video from Android YouTube to Google Keep or pasting a YouTube URL into Bob Mac Capture drops raw tracking links (`?is=`, `?si=`) and hashtag-polluted titles (`#shorts #shortvideo #goku #saitama`) into plain task lines — with no deduplication across `youtu.be` / `/shorts/` / `/watch?v=`, no channel or sub-minute duration metadata, no clickable chapter index, no Ref Card, and no presence in Bob Refs or the Reading Board.

However, cross-checking all three independent investigations against live codebase seams (`bob-cli`, `bob-plugins`, `bob-mac-capture`), the Bob vault, and empirical YouTube endpoint probes reveals **five traps that break naive designs**:

1. **Removing `youtube.com` from `DEFAULT_EXCLUDE_HOSTS` is both insufficient and broken on its own.** Without a dedicated [`YouTubeLink` parser](#video-identity-and-url-grammar) and dossier route, bare YouTube links fall through to `RouteHint::Article` (`blogs`), scraping YouTube's empty JS shell (`youtube-nocookie.com/embed/...` can already fall through today). Even worse, **neither of Bryan's [two real Android YouTube → Google Keep shares](#live-vault-reality-check) carried a Keep `WebLink` preview (`links: []`)**, so `gkeep/plan.rs::url_only_intent` still rejects both titled Keep notes as ordinary tasks even when `exclude_hosts` is empty.
2. **Literal "when a YouTube URL is detected in a capture" would hijack prose errands.** Auto-extracting YouTube links from arbitrary sentences (`Show grim reaper video to Kelly! <url>`) violates Bob's bare-URL capture contract (`decisions:capture-sigils-say-where-what-how`) and spawns surprise reference tasks beside action tasks.
3. **PDF-less Markdown video references break four core subsystems.** Verified on `master`: notes without `source_pdf` classify as `Legacy` in `url_routing/verdict.rs` (triggering re-clip warnings), leave `status_sync: pending` in `bob ref list`, are refused by `bob ref rename` (`source_pdf.is_none()`), and are **dropped completely from Bob Refs on macOS** (`RefsModel.swift`). A [compact offline-rendered Video Dossier PDF](#frontmatter-contract-and-video-dossier-pdf) (~50–250 KB) preserves every library invariant while giving Highlights an annotation surface and Bob Refs a sharp Page-1 poster thumbnail.
4. **Unauthenticated `yt-dlp` and `ytInitialPlayerResponse` are bot-gated on Linux hosts (failed 4/4 live).** By contrast, **YouTube `oEmbed`** (39–94 ms), **watch-page `ytInitialData`** (509–630 ms, returning publish date, full description, creator chapters, and auto-chapters even while `ytInitialPlayerResponse` returns `LOGIN_REQUIRED`), and **non-redirecting `GET /shorts/<ID>`** (`HTTP 200` + exact `lengthSeconds` for Shorts; `HTTP 303` redirect for standard videos) [succeeded **4/4 with zero credentials**](#bot-gate-resilient-metadata-and-short-detection), with optional official **YouTube Data API v3** (`1` quota unit of `10,000/day` free, API key only) providing an unbreakable upgrade tier for long-form durations.
5. **In-Obsidian `<iframe>` embeds and `[!chapters]` callout reuse break in desktop Electron and `bob-plugins`.** Obsidian's `app://obsidian.md` non-HTTP origin strips `Referer` headers under Fetch rules, triggering YouTube embed **Error 153** ("Video player configuration error", alongside Error 150 on Shorts with licensed music), while `241ti-plugin-cabinet-chapters-model.js` parses `[!chapters]` strictly as Book Project `#chapter` task wikilinks (`[[book_<id>#^ch-01|...]]`). Putting [**Watch on YouTube** (`▶ Watch`) first](#obsidian-and-bob-mac-capture-surfaces), keeping chapters as clickable `?t=` deep links on the Dossier PDF (and indexed in `code.json`), and adding a lightweight **Copy moment** action delivers a fast, reliable, native experience without broken embeds.

*Consolidated research report (`final`, merging `cdx`, `grk`, `gem`, and lead verification) · 2026-12-19 · Live task `bob.md#^youtube-ref-notes` (routed from `gkeep_inbox.md` on 2026-12-18).*

---

## Live vault reality check

Bryan triaged `^youtube-ref-notes` from `gkeep_inbox.md` into `~/bob/bob.md` during evening review (`2026-12-18T20:48:22-05:00`). Its live block (`bob.md:55-63`) asks for automatic capture, seamless YouTube → Google Keep → Bob sync, migration of the two earlier Google Keep video shares, and thoughtful video-specific functionality.

Read-only inspection of the vault and archived Google Keep adapter snapshots (`bob gkeep list -a -s keep`) located both target shares plus the wider spectrum of YouTube links in `~/bob`:

| Video / Vault location | Live state & Keep payload | Live YouTube probe (2026-12-19) | Migration constraint |
|---|---|---|---|
| **`CikQoscoTsQ`** · `bob.md#^goku-vs-satima` (`Keep 1a28bf1de6a`) | `[?]` Blocked on `^youtube-ref-notes`. Keep note has `title: "Credits to Gasisa AI #shorts #shortvideo #goku #saitama"`, `text: "https://youtube.com/shorts/CikQoscoTsQ?is=…"`, `attachments: []`, **`links: []`**. Raw hashtags polluted `bob.md` with 4 Obsidian tags. Zero inbound vault links outside `^youtube-ref-notes`'s auto-derived `BLOCKS` line. | **Short** (`45 sec`, `/shorts/` `200`, `oar2.jpg` `720×1280` vertical) · Channel `DaGr8Vi` · Dec 17, 2026 · 0-char description · 0 chapters. | Needs a clean open reading task (`^ref-credits-to-gasisa-ai`) with hashtag spam stripped; supersede `^goku-vs-satima` cleanly while keeping its Keep `💡` audit trail. |
| **`zASe_52Wtfw`** · `kelly.md#^grim-reaper-video` & `^video-hit-me` (`Keep 1a28bafc01a`) | Original Keep task `^video-hit-me` (`"This video hit me so hard 🥲"`, `links: []`) is already cancelled `[-]` and merged as a requirement under `[*] #task Show grim reaper video to Kelly! ^grim-reaper-video` (also linked at `- **2200**` in `2026/20261218.md`). | **Short** (`42 sec`, `/shorts/` `200`, `oar2.jpg` `566×602`) · Channel `Alan’s TV` (trailing space in oEmbed) · Dec 17, 2026 · 0 chapters. | Bryan already watched this video; his open work is **showing it to Kelly**. Filing a second open `[ ] #ref` reading task in `kelly.md` would duplicate work. |
| Legacy & report citations (`videos.md`, `nvim_ref.md`, `now_love.md`, `.bob/ref-sources/`) | Includes 15-min tutorials (`CPLdltN7wgE`, **15 auto-chapters**), 2.5-hr interviews (`ddHQQtjIOpw`, **24 creator chapters**, `&t=8553s`), and non-video URLs (`goog.md` `/results?search_query=%s`, `/paid_memberships`). | `ytInitialData` extracts full descriptions and all 15 auto-chapters / 24 creator chapters without login; `/shorts/CPLdltN7wgE` returns `HTTP 303` to `/watch`. | Do **not** sweep legacy vault files; design the dossier for both 45-sec Shorts and 2.5-hr chaptered talks, and never convert non-video YouTube URLs. |

---

## Critique and explicit requirement adjustments

### Is this a good idea, or should we take a different approach?

**The product idea is sound, provided we reuse Bob's media-dossier architecture rather than inventing a parallel video subsystem.** Every downstream surface in Bob — reading lanes, `]s` review, eager parent projection (`decisions:reference-parent-is-projected-eagerly`), `bob ref today`, `bob ref find`, `bob ref rename`, write-once `.bob/ref-sources/` (`decisions:reference-sources-are-preserved-write-once`), the Obsidian Ref Card, the Reading Board, and Bob Refs — already treats a reference as one canonical work backed by one parented reading task and one Highlights PDF. [The video-library diagram](#figure-video-library) traces how the proposed reference note would embed its parent's reading task and use a dossier PDF for Highlights annotations and Bob Refs previews.

<div id="figure-video-library">

```mermaid
---
title: "What changes for a bare YouTube link?"
config:
  flowchart:
    nodeSpacing: 12
    rankSpacing: 18
    wrappingWidth: 184
---
flowchart TB
  subgraph PLAN["Proposed"]
    direction TB
    NEW["`**YouTube link**<br/>Single video`"]
    REF["`**Reference note**<br/>One per video ID`"]
    TASK["`**Reading task**<br/>In parent note`"]
    PDF["`**Dossier PDF**<br/>Highlights notes`"]
    REFS["`**Bob Refs**<br/>Page 1 thumbnail`"]
    NEW -.->|filed as| REF
    REF -.->|embeds| TASK
    REF -.->|backed by| PDF
    PDF -.->|preview in| REFS
  end
  subgraph NOW["Today"]
    direction TB
    OLD["`**YouTube link**<br/>Single video`"]
    PLAIN["`**Plain task**<br/>No Ref Card`"]
    OLD -->|captured as| PLAIN
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class OLD,NEW,REF focus
  class PLAIN muted
  class TASK,PDF,REFS outcome
  class NEW,REF,TASK,PDF,REFS proposed
  style NOW fill:none,stroke:#6B7280
  style PLAN fill:none,stroke:#2E7D4F
```

_Today the link becomes a plain task. The proposal pairs a reading task with a PDF readers can annotate and preview._

</div>

Where the raw request needs tightening is **trigger precision** and **medium adaptation**: Shorts and long-form talks are one library species (`ref_type: videos`), but a 45-second Short needs a crisp 1-page portrait poster card and sub-minute duration (`45 sec`), whereas a 2.5-hour technical talk needs a 16:9 editorial plate and clickable `?t=` chapters — while human-written reminders (`Show X to Kelly!`) must stay ordinary tasks.

### Explicit adjustments to the task requirements

| # | Original requirement | Adjusted requirement | Justification |
|---|---|---|---|
| **R1** | "added automatically when a YouTube URL is detected in a capture" | Route **bare single-video YouTube URLs** in `bob capture` (`<url> [@route]`, honoring `url_capture_ref_parent_requirement`) and **single-video Google Keep shares** in `bob gkeep pull`. Leave prose+URL tasks and non-video YouTube URLs (channels, playlists without a video, search, `/clip/`, `music.youtube.com`, account pages) as ordinary tasks. | Prevents hijacking tasks that merely cite a YouTube link; preserves full parity with essays, Spotify episodes, and Audible books. |
| **R2** | "YouTube ref notes" (vendor framing) | File under medium-named **`ref_type: videos`** (`lib/videos/`, `ref/videos/`) with **`RouteHint::Video` (`"video"`)**. | Matches `RouteHint::Podcast` (`"podcast"`, `podcasts/`) and `RouteHint::Audiobook` (`"audiobook"`, `books/`), and auto-renders as `"Video"` in `CaptureRefPresentation.swift` without breaking older Mac builds. |
| **R3** | "just works when I share from YouTube to Google Keep and then later sync" | Treat a Keep note with a single admitted YouTube URL body, no attachments/lists, and a non-empty title lacking a `WebLink` match as a **titled video candidate** offline, then verify `fold_title(note.title)` against YouTube `oEmbed` during `bob gkeep pull` — filing a reference on match and preserving an ordinary task on mismatch. | Real Android YouTube → Keep shares arrive with `title = <video title>` and `links: []`. Checking `oEmbed` makes phone shares effortless while protecting custom instructions (`"Show this to Kelly!"`). |
| **R4** | (Implied) Single metadata/transcript scraper | Use a **three-tier bot-gate-resilient metadata ladder** (`oEmbed` floor → zero-config watch `ytInitialData` + non-redirecting `/shorts/<ID>` probe → optional YouTube Data API v3 key) with fail-open thumbnail cascade (`oar2.jpg` first for Shorts). Defer transcripts to an opt-in follow-up phase. | `yt-dlp` and `ytInitialPlayerResponse` failed 4/4 under Linux bot-gating, whereas `oEmbed`, `ytInitialData`, and `/shorts/<ID>` succeeded 4/4 with zero auth. |
| **R5** | (Implied) Existing `duration_minutes` and raw creator titles | Strip trailing `#hashtag` spam from display titles/stems (preventing `v2_birth_body`'s `# <title>` H1 from polluting Obsidian's tag index) while keeping `original_title` in `video.json`; add optional `owned_derived` frontmatter **`duration_seconds`**, **`video_format: short`**, and **`shared_at_seconds`**. | `duration_minutes` truncates 42–45 s Shorts to `0`; raw `#shorts #goku` in an H1 heading creates unwanted vault tags. |
| **R6** | "migrate the two YouTube videos I shared to Google Keep earlier" | Migrate **only** the two 2026-12-18 Keep shares (no vault-wide sweep): file `CikQoscoTsQ` as an open `ref/videos/` reference in `bob.md` and supersede `^goku-vs-satima`; file `zASe_52Wtfw` with `-P kelly -s read` (already watched) and link it inside `kelly.md#^grim-reaper-video` so `kelly.md` keeps one open errand task. | Avoids dual-engine non-`^ref-` block-ID tech debt on `^goku-vs-satima` and avoids spawning a duplicate open watch task beside `Show grim reaper video to Kelly!`. |

---

## Recommended architecture and design

### Routing and Google Keep title verification

```mermaid
---
title: "When does a YouTube link become a video reference?"
accTitle: "YouTube capture and Google Keep routing decision tree"
accDescr: "Four checks route a YouTube link to a video reference, an ordinary task, or a Keep retry hold; converging arrows mean any branch suffices."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 14
    wrappingWidth: 190
---
flowchart TD
  Q1{{"`**Single video ID?**`"}}
  Q2{{"`**Bare URL share?**`"}}
  Q3{{"`**Untitled or WebLink?**`"}}
  Q4{{"`**Matches oEmbed title?**`"}}
  TASK["`**Ordinary task**<br/>Prose, non-video, errand`"]
  RETRY["`**Hold in Keep**<br/>Proposed transient retry`"]
  REF["`**Video reference**<br/>Proposed dossier + task`"]

  Q1 -->|No| TASK
  Q1 -->|Yes| Q2
  Q2 -->|No| TASK
  Q2 -->|Yes| Q3
  Q3 -.->|"No (Keep pull)"| Q4
  Q3 ==>|Yes| REF
  Q4 -->|Mismatch| TASK
  Q4 -.->|"Transient error"| RETRY
  Q4 -.->|Yes| REF

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3

  class Q1,Q2,Q3,Q4 decision
  class TASK,RETRY muted
  class REF outcome
  class REF proposed
  class RETRY proposed
```

**Caption.** A YouTube URL becomes a `videos` reference only when it names one unambiguous 11-character video ID and arrives as a bare share; when Google Keep carries a non-URL title without a `WebLink` preview, `bob gkeep pull` checks `oEmbed` once so creator-titled phone shares file as references while human-written instructions stay tasks. Converging arrows mean any incoming condition suffices. *(Rendered 725 × 714 px, fit 90.0%, Mermaid CLI 12.0.0 under the research PDF configuration.)*

#### Exact Keep and Capture rules

1. **Zero network on typing, parse, list, or dry run (`decisions:capture-keystrokes-have-latency-budgets`, `decisions:mac-capture-is-a-thin-client`):**
   - `bob capture`, `bob capture-parse`, `bob gkeep list`, and `bob gkeep pull -d` make **no YouTube HTTP calls**.
   - Offline `link_title_matches` (`src/native/gkeep/plan.rs`) compares canonical dedupe keys (unifying `/shorts/<ID>`, `youtu.be/<ID>`, and `/watch?v=<ID>`) and strips an optional trailing ` - YouTube` suffix from `link.title` when Keep *does* attach a `WebLink`.
   - When a Keep note is plain text, unshared, has no attachments (`attachments.is_empty()`), has no checklist items, has a single admitted YouTube video body (`URL`, `URL %l`, `URL @route`, or `URL %l @route`), and has a single-line non-URL title with no matching `WebLink`, offline planning classifies it as a **titled video candidate** (`Check video title → <parent> · otherwise task`).
2. **Online verification in `bob gkeep pull`:**
   - During `pull`'s clip pre-pass (outside the vault lock, reusing the same bounded `oEmbed` fetch used to build the dossier), compare `fold_title(note.title)` against `fold_title(raw_oembed_title)` (and without a trailing ` - YouTube` suffix).
   - **Match** → `CreateRef` (or dedupe against existing library reference; [see repeat-timestamp rule below](#video-identity-and-url-grammar)).
   - **Mismatch** → fall back to the normal Keep task path with the user's title, URL, and Keep `💡` backlink intact. **Run this title check even when the video ID is already in `ref/`** so an errand like `"Show this to Kelly!"` for an already-saved video is never silently archived as a duplicate share.
   - **Transient `oEmbed` error** (network timeout, `408`, `429`, `5xx`) → `FailedRetryable`, leaving the note unarchived in Keep. **Definitive failure** (`401`, `403`, `404`) → permanent-failure fallback task with a `bob ref create` retry hint, matching `docs/gkeep.md`. `bob gkeep pull -R` still forces immediate task capture.
3. **Narration flags (`%l` / `-L`):**
   - `%l` in `bob capture` or Keep plans no TTS audio job and emits one clear hint (`YouTube videos play on YouTube · %l ignored`). `bob ref create -L` refuses early before network work, matching Spotify and Audible.

---

### Video identity and URL grammar

Model `YouTubeLink::parse` (`src/native/highlights_ref/youtube.rs`) on `spotify.rs` and `audible.rs`: pure, synchronous, and case-preserving.

| URL shape | Classification | Notes |
|---|---|---|
| `youtube.com/watch?v=<ID>` (`www.`, `m.`), `youtu.be/<ID>` | **Routable video** | Require one unambiguous 11-char `[A-Za-z0-9_-]{11}` ID (case-preserved; reject conflicting repeated `v=` or userinfo/nonstandard ports). |
| `youtube.com/shorts/<ID>`, `/live/<ID>`, `/embed/<ID>`, `/v/<ID>`, `youtube-nocookie.com/embed/<ID>` | **Routable video** | Record input hint (`InputForm::Short` on `/shorts/`). Claiming `youtube-nocookie.com` prevents embed URLs from falling through to the `article` clipper. |
| Watch URL with `&list=`, `&index=`, `?si=`, `?is=`, `?feature=`, `?pp=`, `?ab_channel=`, `utm_*` | **Routable video** | Strip playlist and tracking parameters; identify the single video alone. |
| Watch/short/share URL with `?t=`, `&t=`, `#t=`, `&start=` (`83`, `83s`, `1m23s`, `1h2m3s`) | **Routable video + moment** | Parse `shared_at_seconds: Option<u32>` with checked integers before cleaning (`0` → `None`; malformed offset warns and drops offset without failing the video). |
| `music.youtube.com/*`, channels (`/@handle`, `/channel/*`, `/c/*`, `/user/*`), bare `/playlist?list=*`, `/results`, `/feed/*`, `/paid_memberships`, `/clip/*` | **Non-routable (`Unsupported`)** | Stay ordinary tasks in `capture` and `gkeep pull`; `bob ref create` refuses with a specific message (e.g. `"copy the video link, not the clip"` for `/clip/`). |

- **Canonical `source_url` and dedupe key:** `https://www.youtube.com/watch?v=<ID>` across `validate_and_clean`, `dedupe_key_for`, `url_routing`, pending ref jobs, queued PDF markers, and `bob ref find`. Additionally index **`youtube:<ID>`** in `src/native/ref_library/identity.rs` (alongside `arxiv:`, `doi:`, and `audible:`).
- **Exclusion policy (`src/native/url_routing/policy.rs`):** Remove `"youtube.com"` and `"youtu.be"` from `DEFAULT_EXCLUDE_HOSTS`, gate `policy.admits` with `YouTubeLink::parse(...).is_some_and(|l| !l.is_routable())`, and check `self.is_excluded` against **both the original input host** (e.g. `youtu.be`, `music.youtube.com`) **and canonical `youtube.com`** so explicit user `exclude_hosts` overrides always hold.
- **Title & stem hashtag hygiene:** `reading_plan::v2_birth_body` writes `# <title>` directly into the Markdown note body, where unescaped `#shorts #goku` tokens pollute Obsidian's global tag index. After Keep title matching, collapse repeated whitespace, trim channel/title whitespace (`"Alan’s TV "` → `"Alan’s TV"`), and strip trailing runs of `#hashtag` tokens from the display `title` and filename stem (`"Credits to Gasisa AI #shorts #shortvideo  #goku  #saitama"` → `"Credits to Gasisa AI"`, stem `credits_to_gasisa_ai`). If a title consists *only* of hashtags, strip `#shorts` / `#shortvideo` / `#ytshorts` and remove `#` sigils from the remaining words so the title is never empty. Record the untouched `original_title` in `video.json`.
- **Repeat shares with a distinct `?t=` timestamp:** First capture owns the reference (`decisions:reference-sources-are-preserved-write-once`). Interactive `capture` / `create` reports `Already in your library` and prints a ready-to-copy `[M:SS](https://www.youtube.com/watch?v=<ID>&t=<secs>s)` moment link. Unattended `bob gkeep pull` collapses exact replays via the Keep journal, but preserves a repeat share carrying a **new positive `?t=` offset** as an ordinary task linking `[[ref/videos/<stem>]]` + the timestamped URL rather than archiving away new user context.

[The repeat-share diagram](#figure-repeat-video-share) maps how interactive capture would offer a timed link while Google Keep import would check unverified titles to separate errands, new timestamps, and exact replays.

<div id="figure-repeat-video-share">

```mermaid
---
title: "How would Bob handle a repeat video share?"
config:
  flowchart:
    nodeSpacing: 14
    rankSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  VIA{{"`**Which input?**`"}}
  LINK["`**Already in library**<br/>Offer a timed link`"]
  CHECK{{"`**Matches YouTube title?**`"}}
  ERRAND["`**Ordinary task**<br/>Original title and URL`"]
  TIME{{"`**What changed?**`"}}
  SAME["`**Exact replay**<br/>Journal skips duplicate`"]
  MOMENT["`**Ordinary task**<br/>Note link + timed URL`"]
  VIA -.->|"Capture or create<br/>with new timestamp"| LINK
  VIA -.->|"Google Keep<br/>unverified title"| CHECK
  CHECK -.->|No| ERRAND
  CHECK -.->|Yes| TIME
  TIME -.->|"Nothing"| SAME
  TIME -.->|"New timestamp<br/>after 0:00"| MOMENT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class VIA,CHECK,TIME decision
  class LINK,ERRAND,MOMENT outcome
  class SAME muted
  class VIA,CHECK,TIME,LINK,ERRAND,SAME,MOMENT proposed
```

_After a successful title lookup, Keep import would skip exact replays and preserve custom instructions or a new timestamp as ordinary tasks._

</div>

---

### Bot-gate-resilient metadata and Short detection

All HTTP requests go through `src/native/highlights_ref/fetch.rs` (SSRF-guarded, no cross-host redirects on metadata endpoints, bounded timeouts/sizes, and deterministic `curl`-fake fixtures in CI). Explicit CLI overrides (`-T`, `-A`, `-p`) always win.

| Step | Endpoint & budget | Auth | What it supplies | Failure rule |
|---|---|---|---|---|
| **1. `oEmbed` floor** | `GET https://www.youtube.com/oembed?format=json&url=https://www.youtube.com/watch?v=<ID>` (3 s, 64 KiB; always pass canonical `watch?v=`, never `/embed/` which 404s) | None | Raw `title` (for Keep match + cleaned display title), `author_name` (channel), `author_url`, fallback `thumbnail_url`. | **Fail closed** on missing title or `401`/`403`/`404` (`unsupported_content`); retryable on timeout/`429`/`5xx`. |
| **2. Zero-config Short & page probe** | (a) Non-redirecting `GET https://www.youtube.com/shorts/<ID>` (5 s)<br/>(b) `GET https://www.youtube.com/watch?v=<ID>` → `ytInitialData` (`User-Agent: bob-cli/1.0`, 8 s) | None | (a) **`HTTP 200` proves `video_format = short`** (even when shared via `youtu.be/<ID>` or `watch?v=<ID>`, where `watch` oEmbed returns `200×113`!) and extracts exact `lengthSeconds` (`45`, `42`); **`HTTP 303` proves standard video** immediately.<br/>(b) `ytInitialData` supplies `publishDate` (`YYYY-MM-DD`), channel handle, full `attributedDescription`, **creator chapters (`DESCRIPTION_CHAPTERS`)**, and **auto-chapters (`AUTO_CHAPTERS`)** — verified working 4/4 even when `ytInitialPlayerResponse` is `LOGIN_REQUIRED`. | **Fail open** with one warning line; `oEmbed` floor is already enough to file the reference. |
| **3. Optional Data API v3** | `GET https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails&id=<ID>&key=<KEY>` (5 s; `1` quota unit of `10,000/day` free) | Optional `highlights.youtube.api_key` or `BOB_YOUTUBE_API_KEY` (no OAuth) | Guaranteed exact ISO-8601 `duration_seconds` (`PT2H27M18S`) for long-form videos on bot-gated hosts, exact `publishedAt`, channel title, and full description (with timestamp-line chapter fallback). | Silent when unconfigured; **fail open** with one warning when configured and errored. |
| **4. Poster frame** | `i.ytimg.com/vi/<ID>/...` (`HEAD`/`GET`, 5 s):<br/>• **Shorts:** `oar2.jpg` (native vertical frame, e.g. `720×1280`) → `sddefault.jpg` → `hqdefault.jpg` → oEmbed thumb.<br/>• **Standard:** `maxresdefault.jpg` → `sddefault.jpg` → `hqdefault.jpg` → oEmbed thumb. | None | Offline `assets/thumb.jpg` embedded into the Dossier PDF (never hotlinked at read time). | **Fail open**: render a clean typographic play plate + one warning. |

**Write-once source store (`decisions:reference-sources-are-preserved-write-once`):** Persist `.bob/ref-sources/videos/<birth-stem>--<hash12>/source.md`, `code.json` (indexing every chapter and timestamp link rendered into the PDF per `decisions:code-copy-reads-render-time-catalog`), and `video.json` (`video_id`, `original_title`, `channel_url`, `channel_handle`, `video_format`, `duration_seconds`, `shared_at_seconds`, `chapters`, `chapters_source`, `metadata_tier`).

---

### Frontmatter contract and Video Dossier PDF

#### Minimal frontmatter

Keep standard reference keys (`status`, `parent`, `type: "[[ref]]"`, `ref_type: videos`, `title`, `id`, `source_url`, `author` = channel name, `published`, `captured`, `created`, `source_markdown`, `source_pdf`, `source_pdf_sha256`, `highlights_marker_*`, `pipeline_version`). Add **at most three optional `owned_derived("reference importer", ...)` keys**, registered in `src/native/props/roles.rs`, the PDF marker whitelist (`stamp.rs`), and `REF_NOTE_CARD_MANAGED_KEYS` (`249q-plugin-ref-note-card-model.js`) so the property-card coverage parity test (`decisions:card-editors-cover-authored-type-fields`) passes without adding spurious `=` editor fields:

- **`duration_seconds`** (positive integer, omitted when unknown): formatted on the Ref Card and dossier as `45 sec` (`< 60`), `15 min`, or `2 h 27 min`, leaving `duration_minutes` untouched for books and podcasts.
- **`video_format`** (`"short"` when confirmed Short; omitted on standard videos).
- **`shared_at_seconds`** (positive integer when captured with `?t=` / `&start=`; omitted otherwise): keeps `source_url` strictly canonical (`https://www.youtube.com/watch?v=<ID>`) while letting the Ref Card and PDF offer both **`▶ Watch · 1:23`** and **`From start ↗`**.

[The saved-timestamp diagram](#figure-saved-video-time) traces how the canonical source URL would identify and open the video from Bob Refs while the saved time would set Watch and Copy moment defaults.

<div id="figure-saved-video-time">

```mermaid
---
title: "How would Bob keep the video and its timestamp separate?"
config:
  flowchart:
    nodeSpacing: 12
    rankSpacing: 26
    wrappingWidth: 178
---
flowchart TD
  SHARE["`**YouTube link**<br/>Shared at 1:23`"]
  SOURCE["`**Source URL**<br/>Video ID only`"]
  OFFSET["`**Saved time**<br/>83 seconds`"]
  KEY["`**Library entry**<br/>One per video`"]
  MAC["`**Bob Refs**<br/>W opens source`"]
  CARD["`**Ref Card**<br/>Watch · 1:23<br/>From start`"]
  COPY["`**Copy moment**<br/>Time set to 1:23`"]
  SHARE -.->|strip timestamp| SOURCE
  SHARE -.->|save timestamp| OFFSET
  SOURCE -.->|identifies| KEY
  SOURCE -.->|used by| MAC
  OFFSET -.->|sets start time| CARD
  OFFSET -.->|prefills| COPY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SHARE,SOURCE,OFFSET focus
  class KEY,MAC,CARD,COPY outcome
  class SHARE,SOURCE,OFFSET,KEY,MAC,CARD,COPY proposed
```

_A link shared at 1:23 would keep one library entry and store 83 seconds separately for Watch and Copy moment._

</div>

*(Do not store volatile counts like `views`/`likes` or redundant `video_id` in YAML frontmatter; those stay in `video.json`. Mark the `bob-cli` commit with `!` per `decisions:bob-cli-releases-ride-a-daily-train`.)*

#### Two adaptive offline Video Dossier PDF layouts

Layout template: `youtube_video` in `scripts/web_clip/web_clip_render.py`.

1. **Compact 1-Page Short Poster (`video_format == "short"`):**
   - Bounded to **one clean page**: native vertical `oar2.jpg` frame (or typographic play card if absent) paired with kicker `YOUTUBE SHORT · <CHANNEL>`, clean de-hashtagged title, quiet facts (`45 sec · Dec 17, 2026`), prominent clickable **`▶ Watch on YouTube`** link (plus `⏱ Shared at M:SS` if present), canonical URL, and generous whitespace for a Highlights sticky note. Renders a crisp Page-1 thumbnail in Bob Refs Inspector.
2. **Editorial Long-Form Video Dossier (standard videos):**
   - **Page 1 hero:** `16:9` widescreen frame (`object-fit: cover`, cleanly cropping 4:3 black letterbox bars off `sddefault`/`hqdefault` fallbacks) with subtle corner duration badge, `YOUTUBE · <CHANNEL>` kicker (linked to `author_url`), editorial title, facts line (`2 h 27 min · Jul 1, 2026 · 24 chapters`), and **`▶ Watch on YouTube`** + optional **`⏱ Shared at M:SS`** pills.
   - **Clickable Chapters table (when chapters exist):** Tabular monospace start timestamps (`00:00`, `03:47`, `13:50`) deep-linking to `https://www.youtube.com/watch?v=<ID>&t=<secs>s`, selectable chapter titles (highlight any chapter in Highlights to spawn a `#task` follow-up!), segment durations when total length is known, and honest provenance (`Chapters` vs `Auto-chapters`).
   - **Segmented Description:** Inline `MM:SS` / `H:MM:SS` timestamps converted to clickable `?t=` deep links; promo/social boilerplate quieted via `podcast/notes.rs` segmentation; zero scraped user comments.

#### Clean Obsidian Markdown note body

For the `.md` note body, use `reading_plan::v2_birth_body` unchanged (`# <Title>`, blank line, `![[<parent>#^ref-<stem>]]`, blank line, `## Highlights` managed region). Do **not** inject raw `<iframe>` HTML and do **not** write a `[!chapters]` callout (which belongs to Book Project `#chapter` task wikilinks in `241ti-plugin-cabinet-chapters-model.js`).

---

### Obsidian and Bob Mac Capture surfaces

1. **Obsidian Ref Card, Reading Board, and `refs.base` (`bob-plugins` + vault):**
   - **Kind vocabulary:** Add `videos` (`word: "Video"`, play/video icon; `SHORT` detail pill when `video_format === "short"`), add `videos` to `READING_BOARD_KIND_MAP`, and add `if(file.folder.contains("/videos"), "🎬 Video", ...)` to `~/bob/refs.base`.
   - **Primary `▶ Watch` access chip (`249r-plugin-ref-note-card-dom.js`):** Render **`▶ Watch`** (or **`▶ Watch · 1:23`** + quiet **`From start ↗`** when `shared_at_seconds > 0`) alongside `▤ Open source PDF in Highlights`, validated against safe YouTube URLs. Never fake `narrator` or reuse `♫ Listen`. Clicking `▶ Watch` never alters task status or starts a Pomodoro.
   - **Sub-minute duration formatting (`249q-plugin-ref-note-card-model.js`):** Prefer `duration_seconds` (`45 sec` below 60 s, otherwise `M min` / `H h M min`), falling back to `duration_minutes`.
   - **"Copy moment" action (`cdx`'s best video-specific workflow):** Add a lightweight `Copy video moment link` action on `videos` Ref Cards (and Bob Refs' Copy card) accepting `1:23`, `1:02:03`, or a YouTube URL for the same video ID (pre-filled with [`shared_at_seconds`](#minimal-frontmatter) when present) and copying `[1:23](https://www.youtube.com/watch?v=<ID>&t=83s)` for immediate pasting into `## Notes` or any task block. Every chapter timestamp link rendered into the PDF is also immediately copyable in Bob Refs' Copy card through `code.json` (`decisions:code-copy-reads-render-time-catalog`).
2. **Bob Mac Capture (`bob-mac-capture`):**
   - **Capture Panel:** `RouteHint::Video` (`"video"`) already renders as `"Video"` via `CaptureRefPresentation.routeHintChip`; verify preview and `%l`-ignored copy against real JSON.
   - **Bob Refs (`RefsCore` / `RefsUI`):** Add `RefKind.video` (`refType == "videos"`, label `"Video"`, SF Symbol `"play.rectangle.fill"`, `.red` tint — verified unused by existing kinds/highlights), include `.video` in `RefsInspectorView.showsThumbnailSlot` so Page 1 renders in the Inspector, add search synonyms (`video`, `videos`, `youtube`, `yt`, `short`, `shorts`) in `RefsRanking`, and bind **`W` ("Open source media")** to open `source_url` directly for videos, podcasts, and audiobooks while keeping `Return` bound to opening the PDF in Highlights.

---

## Guarded migration of the two 2026-12-18 Keep shares

Run a two-item migration **after** [Phase 1](#phased-implementation-sequence) (`bob-cli`) lands — never a vault-wide regex sweep and never an unarchive/re-pull of Google Keep:

1. **`CikQoscoTsQ` (`bob.md#^goku-vs-satima`):**
   - Run `bob ref create 'https://youtube.com/shorts/CikQoscoTsQ' -P bob` to create `ref/videos/credits_to_gasisa_ai.md` (`duration_seconds: 45`, `video_format: short`), `lib/videos/credits_to_gasisa_ai.pdf` (with `oar2.jpg`), and a clean open reading task `- [ ] #task #ref [[ref/videos/credits_to_gasisa_ai|Credits to Gasisa AI]] ^ref-credits-to-gasisa-ai`.
   - Cancel `bob.md#^goku-vs-satima` (`[-]`) with `🪢 **LINKS:** superseded by [[bob#^ref-credits-to-gasisa-ai]]`, preserving its Keep `💡` provenance link and creation timestamps in `Done & Canceled` while purging `#shorts #shortvideo #goku #saitama` from active tasks. Using a standard `^ref-` block ID guarantees future `Ctrl+Shift+M` / `bob task move` eager parent projection (`decisions:reference-parent-is-projected-eagerly`) without widening `ref_residence.rs` and its JS twin (`251-task-move-residence.js`) to support arbitrary non-`^ref-` block IDs.
2. **`zASe_52Wtfw` (`kelly.md#^grim-reaper-video` / `^video-hit-me`):**
   - Run `bob ref create 'https://youtube.com/shorts/zASe_52Wtfw' -P kelly -s read` to create `ref/videos/this_video_hit_me_so_hard.md` (`status: read`, `duration_seconds: 42`, `video_format: short`) and `lib/videos/this_video_hit_me_so_hard.pdf` with an already-completed `[x]` reading task (because Bryan already watched the clip; `reading_plan::plan_birth_task` natively maps `-s read` to `[x]`).
   - Update the requirement child under `kelly.md#^grim-reaper-video` (`[*] #task Show grim reaper video to Kelly!`) to link `[[ref/videos/this_video_hit_me_so_hard|This video hit me so hard 🥲]]` while preserving its Keep `💡` backlink, and leave the cancelled merge tombstone `^video-hit-me` untouched. `kelly.md` retains **one** open task (`Show grim reaper video to Kelly!`), now pointing directly at the filed video reference.

---

## Rejected alternatives

| Alternative | Why it was rejected |
|---|---|
| **Accept any non-empty Keep title on a YouTube URL without checking `oEmbed` (`grk`)** | Swallows user-written errands (`title: "Show grim reaper video to Kelly!"`, `body: "<url>"`) into reading tasks instead of preserving them as action tasks. |
| **Call `oEmbed` during `bob gkeep list` or `pull -d` (`gem`)** | Adds network latency and failure modes to read-only inspection/dry-run commands; keeping `list`/`pull -d` offline as titled candidates (`cdx`) is cleaner and deterministic. |
| **In-Obsidian `youtube-nocookie.com` `<iframe>` `Player` cabinet (`gem`)** | Desktop Obsidian runs under `app://obsidian.md`, stripping HTTP `Referer` headers and triggering YouTube **Error 153** (plus Error 150 on Shorts with licensed music). `▶ Watch` opens the real browser/app reliably with Premium login and playback state. |
| **Overload `[!chapters]` callouts on `videos` Markdown notes (`gem`)** | Collides with `241ti-plugin-cabinet-chapters-model.js`, which parses `[!chapters]` strictly as Book Project `#chapter` task wikilinks (`decisions:books-are-read-chapter-by-chapter`). Podcast chapters already live cleanly on the Dossier PDF + `code.json`. |
| **Widen Rust + JS `ref_residence` movers for non-`^ref-` block IDs (`cdx`)** | Adds permanent dual-engine complexity across `ref_residence.rs` and `251-task-move-residence.js` solely for a 1-day-old typo block ID (`^goku-vs-satima`) that has zero external inbound links. |
| **Download `.mp4`/`.webm` media, scrape comments, or generate LLM summaries at birth** | Bloats Git vault sync, breaks deterministic offline rendering, and mixes volatile or synthetic text with publisher provenance. |

---

## Phased implementation sequence

Implementation sequence for `research.9t.plan`:

1. **Phase 1 (`bob-cli`, commit marked `!`):** `highlights_ref/youtube.rs` + `youtube/{metadata,chapters,dossier}.rs`; `create/youtube_route.rs` + `ingest.rs`; `url_routing/{intent,policy}.rs` (`RouteHint::Video => "video"`); `ref_library/identity.rs` (`youtube:<ID>`); `props/roles.rs` + `stamp.rs` (`duration_seconds`, `video_format`, `shared_at_seconds`); `gkeep/{plan,pull}.rs` titled video candidate + `oEmbed` check; `web_clip_render.py` `youtube_video` Short Poster and Long-Form Dossier templates; offline `curl`-fake test suite (`mutool` PDF assertions, Keep replay vectors, `bench_capture`, `props` parity, `just docs-check`).
2. **Phase 2 (`bob-plugins`, `bob-mac-capture`, and two-share vault migration):** Ref Card `videos` kind, `▶ Watch` (`▶ Watch · M:SS` + `From start ↗`), `duration_seconds` + `Short` byline, `Copy moment` action, Reading Board kind map (`bob plugins sync`); Bob Refs `RefKind.video` (`play.rectangle.fill`, `.red`), Inspector Page-1 thumbnail, search synonyms, `W` watch shortcut (verified green on macOS CI via `/sase_monitor`); `~/bob/refs.base` `🎬 Video` branch + [guarded two-video migration](#guarded-migration-of-the-two-2026-12-18-keep-shares).
3. **Phase 3 (deferred opt-in follow-up, not part of initial epic):** Fail-open transcript attachment (`highlights.youtube.transcript: auto|off`, skipped for Shorts, explicit `Creator captions` vs `Auto-generated captions` provenance) once daily long-form video filing proves demand.

---

## Open questions

Every question is paired with a recommended default for `research.9t.plan`:

| # | Open question | Recommended default for `research.9t.plan` |
|---|---|---|
| **Q1** | Should YouTube Data API v3 require setup before YouTube shares work? | **No — default to zero-config (`oEmbed` + `ytInitialData` + `/shorts/<ID>`),** with optional `highlights.youtube.api_key` / `BOB_YOUTUBE_API_KEY` enabled automatically when set (`highlights.youtube.enrich: auto`). |
| **Q2** | Which parent note should own `CikQoscoTsQ` (`Credits to Gasisa AI`) during migration? | **Default to `bob`** (its current residence, keeping the migration local and reversible); Bryan can move `^ref-credits-to-gasisa-ai` anywhere in one keystroke with `Ctrl+Shift+M` afterward. |
| **Q3** | How should `zASe_52Wtfw` (`kelly.md#^grim-reaper-video`) be migrated? | **Default to `bob ref create ... -P kelly -s read` + wikilink inside `^grim-reaper-video`**, recording the video in `ref/videos/` as already watched while leaving `Show grim reaper video to Kelly!` as the sole open task in `kelly.md`. |
| **Q4** | Should `music.youtube.com` links become `videos` references? | **Default to No (keep as ordinary tasks),** matching Spotify's exclusion of music tracks/albums; only `youtube.com`, `youtu.be`, and `youtube-nocookie.com` single-video links route to `videos`. |
| **Q5** | How should `bob gkeep pull` handle a repeat Keep share of an already-filed video with a new `?t=` timestamp? | **Default to filing an ordinary task linking `[[ref/videos/<stem>]]` + the timestamped URL** (never silently archiving away a new timestamp, and never mutating authored reference notes in the background). |
| **Q6** | Should `videos` appear in unfiltered Reading Boards and Bob Refs `All`? | **Default to Yes** (wearing the `Video` / `Short` badge, filterable via `type:` on any Reading Board and scoped under `All` in Bob Refs alongside `books` and `podcasts`). |

---

## Governing decisions honored

- `decisions:references-are-ingested-at-birth` — Video Dossier PDFs ingest inline under `bob_sync.lock → scan.lock` with `xlib/` fallback.
- `decisions:reference-sources-are-preserved-write-once` — `.bob/ref-sources/videos/<stem>--<hash12>/{source.md,code.json,video.json}`.
- `decisions:code-copy-reads-render-time-catalog` — PDF chapter and timestamp links populate `code.json` at render time for instant copy.
- `decisions:reference-parent-is-projected-eagerly` — Standard `^ref-<slug>` reading tasks keep Rust + JS residence parity unchanged.
- `decisions:reference-ids-follow-file-stems` & `decisions:reference-renames-keep-identity` — Clean de-hashtagged title stems (`credits_to_gasisa_ai`), with full PDF-backed `bob ref rename` support.
- `decisions:books-are-read-chapter-by-chapter` & `decisions:cabinets-absorb-catalogs-at-render-time` — Book `#chapter` tasks and `[!chapters]` callouts stay book-only; video chapters are timestamp links on the Dossier PDF.
- `decisions:card-editors-cover-authored-type-fields` — `duration_seconds`, `video_format`, and `shared_at_seconds` register as `owned_derived` in `props/roles.rs` with parity test coverage.
- `decisions:mac-capture-is-a-thin-client` & `decisions:capture-keystrokes-have-latency-budgets` — Pure synchronous Rust URL classification; benchmark capture keystroke lanes before/after (`150 ms` settled-preview p95 budget).
- `decisions:capture-sigils-say-where-what-how`, `decisions:open-pdf-writes-are-coordinated`, & `decisions:bob-cli-releases-ride-a-daily-train` — No new sigils; coordinated PDF writes; mark CLI/marker additions with `!` and never hand-edit `Cargo.toml` version or `CHANGELOG.md`.
