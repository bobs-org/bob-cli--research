# YouTube Ref Notes (`^youtube-ref-notes`) — Architecture, Critique, and Design

*Independent research report (`gem`) · 2026-12-19 · Task `bob.md#^youtube-ref-notes` (triaged from `gkeep_inbox.md` on 2026-12-18) · Inspected `bob-cli`, `bob-plugins`, `bob-mac-capture`, and live Bob vault.*

---

## Executive Verdict: BUILD — with four targeted scope adjustments

**Build YouTube ref notes as a first-class `videos` media route inside Bob's existing reference library, modeled on the shipped Spotify podcast and Audible book dossier routes — and tailored specifically for how video works.**

The core instinct is strong: YouTube is the last major external medium missing from Bob's reference library (`papers`, `blogs`, `podcasts`, `books`, `meetings`, `notes`, `chat`), while `youtube.com` and `youtu.be` remain hardcoded in `DEFAULT_EXCLUDE_HOSTS`. As a result, sharing a video from Android YouTube to Google Keep or pasting a YouTube link into Bob Mac Capture drops raw tracking URLs (`?is=`, `?si=`) and hashtag-polluted titles (`#shorts #shortvideo #goku #saitama`) as dead bullets into inbox tasks, with no deduplication, no channel or duration metadata, no chapters, and no presence in Bob Refs or the Reading Board.

However, four concrete findings from live codebase inspection and empirical YouTube probes require adjusting the task as written before writing code:

1. **Unauthenticated `yt-dlp` and `ytInitialPlayerResponse` are bot-gated on Linux hosts (4/4 failed live).** Do not build the primary metadata fetcher on `yt-dlp` or `ytInitialPlayerResponse`. Instead, use a **three-tier bot-gate-resilient ladder**: optional official **YouTube Data API v3** (free 10,000 videos/day, API key only, zero OAuth) → **watch page `ytInitialData`** (verified 4/4 working with `User-Agent: bob-cli/1.0` even while `ytInitialPlayerResponse` returned `LOGIN_REQUIRED`, delivering title, channel, publish date, full description, and both creator and auto-chapters) → **YouTube oEmbed** (verified 39–94 ms, 4/4). Keep transcripts strictly Phase 3 / fail-open.
2. **Android YouTube Share → Google Keep hits three hidden failure modes in `bob gkeep pull`.** Removing `youtube.com` from `DEFAULT_EXCLUDE_HOSTS` is not enough: Android YouTube populates Keep's `title` with the video title and Keep's `text` with the URL, which today fails `url_only_intent` whenever Keep's asynchronous `WebLink` preview is missing, appends ` - YouTube`, or uses a different URL shape than `/shorts/`. Fix Keep's title-match rule specifically for admitted YouTube shares while keeping custom human-authored Keep titles as ordinary tasks.
3. **Keep Bob's bare-URL capture boundary; do not hijack prose captures.** "When a YouTube URL is detected in a capture" must mean bare YouTube URLs (plus `@route`, matching `url_capture_ref_parent_requirement`) and Android YouTube Keep shares — never arbitrary tasks that merely mention a YouTube link.
4. **Adapt to the Short vs. long-form spectrum, and handle `kelly.md#^grim-reaper-video` without creating a duplicate task.** A 45-second Short needs a crisp 1-page portrait card with hashtag cleanup and `duration_seconds` (not `duration_minutes`, which truncates `<60s` to `0`), while a 2.5-hour interview deserves a 16:9 editorial plate, clickable `?t=` chapters, and an Obsidian click-to-play `Player` cabinet plus `Chapters` cabinet. And because `kelly.md#^grim-reaper-video` is an actionable "Show to Kelly!" task for a video Bryan already watched, migrating it must avoid spawning a second open unwatched task beside it.

---

## 1. Reality Check: The Task, the Two Real Videos, and Why Today's Code Fails

### 1.1 Exact task context in the vault

Although the prompt refers to `~/bob/gkeep_inbox.md`, Bryan triaged the task into `~/bob/bob.md` during evening review (`2026-12-18 20:48:22`, recorded in `.bob/stats/review/2026-12.kellys-macbook-pro.jsonl`). Its live block at `~/bob/bob.md:49-54` reads:

```markdown
- [*] #task Add support for YouTube ref notes that are added automatically when a YouTube URL is detected in a capture. [💡](...) [fresh:: 2026-12-18] [created_at:: 2026-12-18T20:36] [created::2026-12-18] [id:: bob__youtube-ref-notes] ^youtube-ref-notes
	- 🧱 **BLOCKS:** [[#^goku-vs-satima]]
	- [ ] We should migrate the two YouTube videos I shared to Google Keep earlier (they already have Obsidian tasks associated with them). [created_at:: 2026-12-18T20:46]
	- **Notes**
		- Make sure this just works when I share from YouTube to Google Keep and then later sync to Obsidian using bob.
		- *2026-12-18 20:47* — think hard about what kind of special functionality would be useful for these ref nodes to support.
```

### 1.2 The two Keep-shared videos — plus the wider vault video spectrum

Vault search located **both** Keep-shared videos from `2026-12-18`, along with representative YouTube links already scattered across Bryan's vault:

| Vault location | Shape & intent | Live metadata (probed 2026-12-19) |
|---|---|---|
| `bob.md#^goku-vs-satima` (`Keep 1a28bf1de6a`) | **Short** shared from Android YouTube → Keep; currently `[?]` blocked on `^youtube-ref-notes`. Title polluted `bob.md` with four bogus Obsidian tags (`#shorts #shortvideo #goku #saitama`). | `CikQoscoTsQ` · 45 sec vertical Short (`113×200`) · `DaGr8Vi` · Dec 17, 2026 · 732K views · 0-char description · 0 chapters |
| `kelly.md#^grim-reaper-video` merged from `^video-hit-me` (`Keep 1a28bafc01a`) | **Short** shared from Android YouTube → Keep; `^video-hit-me` is already cancelled `[-]` and merged as a req under `[*] Show grim reaper video to Kelly!`. | `zASe_52Wtfw` · 42 sec vertical Short (`113×200`) · `Alan’s TV` · Dec 17, 2026 · 93K views · 0-char description · 0 chapters |
| `videos.md#^z-250217-0v` (legacy zorg) | **Tech tutorial** (`15 Lazygit Features In Under 15 Minutes`). | `CPLdltN7wgE` · landscape (`200×113`) · `Jesse Duffield` · Nov 9, 2019 · 532-char description · **15 auto-chapters** |
| `.bob/ref-sources/chat/sase_blog_conclusion_critique` | **Long-form interview** (*The Pragmatic Engineer* with Kent Beck, cited at `17:00` and `&t=8553s`). | `ddHQQtjIOpw` · landscape (`200×113`) · `The Pragmatic Engineer` · Jul 1, 2026 · 3,083-char description · **24 creator chapters** |
| `now_love.md#^z-250117-0y` (legacy zorg) | **Standup special** ("Show Kelly: Shane Gillis Live In Austin"). | `zKUpf1Vx0vs` · landscape (`200×113`) · `Gilly and Keeves` |
| `goog.md`, `subscription_audit` | **Non-video YouTube URLs** (`/results?search_query=%s`, `/paid_memberships`). | Must **never** become ref notes. |

This spectrum is revealing: Bryan saves **everything from 42-second Shorts to 2.5-hour technical interviews**, and his intent splits between **"watch/study/quote this later"** (true reference queue) and **"show this clip to someone"** (social/action task linked to a video).

### 1.3 Verified code blockers today

Every blocker below was verified in current `master`:

| # | Blocker | Verified location |
|---|---|---|
| 1 | `youtube.com` and `youtu.be` are excluded from URL routing by default. | `src/native/url_routing/policy.rs:24-25`, `docs/ref.md:1520` |
| 2 | `url_routing/intent.rs` has no `YouTube` route hint or canonicalizer; `?is=` (Android Shorts share token) and `?si=` are not stripped in `clip_url.rs:17-18`, breaking dedupe across `youtu.be`, `watch?v=`, and `/shorts/`. | `src/native/url_routing/intent.rs:17-105`, `src/native/highlights_ref/clip_url.rs:17-115` |
| 3 | `bob gkeep pull`'s `url_only_intent` (`plan.rs:381-383`, `link_title_matches:466-478`) rejects a titled Keep note unless `title` exactly case-fold-matches `note.annotations.links[i].title` with an identical `dedupe_key`. Android YouTube shares populate `title` with the video title, while Keep's async `WebLink` preview is often empty on fast pulls, suffixed with ` - YouTube`, or canonicalized differently. | `src/native/gkeep/plan.rs:328-478`, `scripts/gkeep_adapter.py:365-387` |
| 4 | Falling through to the web-article clipper (`blogs`) scrapes YouTube's JS SPA shell (`<meta description>` is generic `"Enjoy the videos and music you love..."`). | Live probe §2 |
| 5 | PDF-less ref notes are second-class across the stack: `verdict.rs:171-176` classifies them `Legacy` (triggering re-clip warnings), `rename/plan.rs:444` skips `source_pdf.is_none()`, and Bob Refs drops them completely (`RefsModel.swift:415-417`). | Verified in `bob-cli` and `bob-mac-capture` HEAD |
| 6 | Existing `duration_minutes` (`249q-plugin-ref-note-card-model.js:294-303`) requires a positive integer; 42–45 s Shorts truncate to `0` and disappear. | `bob-plugins` `249q-plugin-ref-note-card-model.js:294-315` |
| 7 | Neither `bob-plugins` (`REF_CARD_KIND_VOCABULARY`, `READING_BOARD_KIND_MAP`), `bob-mac-capture` (`RefKind`, `RefsVisualTokens`, `RefsRanking`, `RefsInspectorView`, `CaptureRefPresentation`), nor vault `refs.base` knows `videos` yet. | Verified across all three repos + `~/bob/refs.base` |

---

## 2. Empirical Live Probes: The YouTube Bot-Gate Bombshell

On 2026-12-19, live unauthenticated probes were run from this Linux host against the vault's real YouTube URLs. **This single experiment rules out the most common naive implementation (`yt-dlp` / `ytInitialPlayerResponse`).**

### 2.1 Metadata & caption endpoint results

| Endpoint / tool | `CikQoscoTsQ` (Goku Short) | `zASe_52Wtfw` (Grim Short) | `CPLdltN7wgE` (Lazygit 15m) | `ddHQQtjIOpw` (Kent Beck 2.5h) | Key takeaway |
|---|---|---|---|---|---|
| **`yt-dlp --dump-single-json`** (`2026.11.23`) | **FAIL** (1.67 s) `Sign in to confirm you're not a bot` | **FAIL** (1.48 s) `Sign in...` | **FAIL** (1.55 s) `Sign in...` | **FAIL** (1.44 s) `Sign in...` | **Unusable as primary fetcher.** Bot-gated 4/4 without cookies/PO token. |
| **Watch page `ytInitialPlayerResponse`** | `LOGIN_REQUIRED` (no `videoDetails`, no `captions`) | `LOGIN_REQUIRED` | `LOGIN_REQUIRED` | `LOGIN_REQUIRED` | **Unusable as primary fetcher** on bot-gated IPs. |
| **`youtubei/v1/get_transcript`** | No transcript panel | `has_params: false` | **FAIL** HTTP 400 | **FAIL** HTTP 400 | Fragile undocumented web API; never rely on it synchronously. |
| **YouTube `oEmbed`** (`bob-cli/1.0`) | **200 OK** (94 ms): title, `DaGr8Vi`, `hq2.jpg`, **`113×200`** | **200 OK** (62 ms): title, `Alan’s TV `, `hq2.jpg`, **`113×200`** | **200 OK** (44 ms): title, `Jesse Duffield`, `hqdefault.jpg`, **`200×113`** | **200 OK** (53 ms): title, `The Pragmatic Engineer`, `hqdefault.jpg`, **`200×113`** | **Rock-solid floor.** Zero auth, <100 ms, distinguishes portrait Shorts (`w<h`) from landscape (`w>h`) when queried on `/shorts/`. |
| **Watch page `ytInitialData`** (`bob-cli/1.0` & Chrome UA) | **200 OK** (580 ms): title, `DaGr8Vi`, `/@dagr8vireactz`, `Dec 17, 2026`, `732K views`, `21K likes`, 0-char desc | **200 OK** (528 ms): title, `Alan’s TV `, `Dec 17, 2026`, `93K views`, `15K likes` | **200 OK** (509 ms): title, `Jesse Duffield`, `Nov 9, 2019`, `278K views`, 532-char desc, **15 auto-chapters** | **200 OK** (630 ms): title, `The Pragmatic Engineer`, `Jul 1, 2026`, `237K views`, 3,083-char desc, **24 creator chapters** | **Major finding:** `ytInitialData` succeeds **4/4 even when `ytInitialPlayerResponse` is bot-gated!** Missing only total duration on non-Shorts. |
| **`/shorts/<ID>` page** (`bob-cli/1.0`) | **200 OK**: `lengthSeconds: "45"` | **200 OK**: `lengthSeconds: "42"` | 302 → `/watch?v=CPLdltN7wgE` | (watch video) | Confirms Shortness AND supplies exact `lengthSeconds` for Shorts without login! |
| **Thumbnails (`i.ytimg.com`)** | `maxres` 200 (66 KB), `sd` 200 (33 KB), `hq` 200 (11 KB) | `maxres` **404**, `sd` 200 (39 KB), `hq` 200 (12 KB) | `maxres` **404**, `sd` 200 (40 KB), `hq` 200 (26 KB) | `maxres` 200 (99 KB), `sd` 200 (45 KB), `hq` 200 (15 KB) | Must cascade `maxresdefault.jpg` → `sddefault.jpg` → `hqdefault.jpg` (never assume `maxres` exists). |

### 2.2 Edge-case URL probes on `oEmbed`

- Nonexistent video (`watch?v=AAAAAAAAAAA`) → **HTTP 404** (clean fail-closed signal).
- Playlist (`playlist?list=...`) → **HTTP 403**.
- Channel handle (`/@pragmaticengineer`) → **HTTP 404**.
- Embed URL (`/embed/CPLdltN7wgE`) → **HTTP 404** — **always pass canonical `watch?v=<ID>` (or `/shorts/<ID>`) to oEmbed, never `/embed/`!**
- `youtu.be/CPLdltN7wgE?si=abc&t=45` and `music.youtube.com/watch?v=CPLdltN7wgE` → **HTTP 200** — which proves `music.youtube.com` must be explicitly filtered by host in our URL parser (just like Spotify tracks), not left to oEmbed.

### 2.3 Why optional YouTube Data API v3 completes the ladder

YouTube's official **Data API v3** `GET https://www.googleapis.com/youtube/v3/videos?part=snippet,contentDetails,statistics&id=<ID>&key=<API_KEY>` requires **no OAuth** (just a free API key in `highlights.youtube.api_key` or `BOB_YOUTUBE_API_KEY`), costs **1 quota unit out of 10,000/day** (10,000 videos/day), is **never bot-gated on any IP** (athena, apollo, Mac), and returns exact ISO-8601 `contentDetails.duration` (`PT2H27M18S`, `PT45S`), `snippet.publishedAt`, `snippet.channelTitle`, `snippet.description` (including creator chapter timestamps), `contentDetails.caption`, `snippet.liveBroadcastContent`, and exact thumbnail URLs. Making Data API v3 **Tier 1 when configured** and `ytInitialData` + `oEmbed` **zero-config Tier 2/3** gives Bryan both **instant out-of-the-box reliability** and an **unbreakable official upgrade path** with exact durations for long-form videos.

*(Note: Data API v3's `captions.download` requires OAuth from the video's owner, not a viewer — so captions remain a separate, optional fail-open enrichment step.)*

---

## 3. Critique of the Plan & Explicit Requirement Adjustments

### 3.1 Honest critique: Is this a good idea?

**Yes — with discipline.** Bringing YouTube into Bob's reference library closes the biggest remaining media gap alongside Spotify podcasts and Audible audiobooks. Every other reference surface in Bob (reading lanes, `]s` review, `bob ref today`, `bob ref find`, Ref Card, Bob Refs, Reading Board, Highlights annotations, write-once source snapshots) is already built and ready to absorb `videos`.

**Where the idea can go wrong if built naively:**

1. **The "every YouTube Short is a reading task" trap.** Look at what actually triggered this task: two 42–45 second Shorts, one of which Bryan explicitly wanted to *show Kelly* (`Show grim reaper video to Kelly!`). If every ephemeral Short turns into a heavyweight reading-queue item with the same visual weight as a 350-page book, it will add noise to the Reading Board. The remedy is **not** refusing Shorts (Bryan explicitly wants his two Shorts migrated!), but:
   - giving them a clean `ref_type: videos` shelf (so Reading Boards can filter `type: [papers, blogs, books]` apart from `videos`, or include them deliberately),
   - adapting the dossier PDF to a **compact 1-page Short card** rather than a padded multi-page stub, and
   - keeping custom-titled Keep notes and prose captures (`Show X to Kelly! <url>`) as ordinary tasks so Bryan always controls whether a link becomes a ref note or an action task.
2. **The literal "detected in a capture" prose-hijack trap.** Auto-extracting YouTube URLs from arbitrary prose tasks (`Fix player bug on https://youtube.com/shorts/... @bob`) would create surprise ref notes, break Bob's bare-URL contract (`docs/capture.md:2298`), and spawn duplicate open tasks.
3. **The PDF-less ref note temptation.** It is tempting to argue *"YouTube is video, not a document — skip the PDF!"* We checked current `master` and confirmed the exact same finding as the Audible research: skipping the PDF breaks `verdict.rs` (`Legacy`), `bob ref rename`, `bob ref sync`, Highlights annotation sync, and **drops the note completely from Bob Refs** (`RefsModel.swift:415-417`). Rendering a ~100–250 KB Video Dossier PDF in <1 second via Bob's existing offline `web_clip_render.py` pipeline inherits every Bob invariant for free and gives Bob Refs a real video thumbnail and Highlights a real annotation surface for chapters, descriptions, and transcripts.
4. **The bot-gate / transcript trap.** Treating transcripts as mandatory (or running `yt-dlp` as Tier 1) will make `bob gkeep pull` and `bob ref jobs run` fail unpredictably on server hosts and throttled IPs. Metadata + chapters must succeed cleanly with zero `yt-dlp` dependency.
5. **The duplicate-task migration trap on `kelly.md`.** `^video-hit-me` is already merged into `kelly.md#^grim-reaper-video` (`Show grim reaper video to Kelly!`). Migrating blindly would leave two open tasks in `kelly.md` for one 42-second Short.

### 3.2 Explicit requirement adjustments

| # | Original requirement (`^youtube-ref-notes`) | Adjusted requirement | Justification |
|---|---|---|---|
| **R1** | "added automatically when a YouTube URL is detected in a capture" | Route **bare YouTube video URLs** in `bob capture` (requiring a parent per `url_capture_ref_parent_requirement`) and **Android YouTube Share → Keep** notes in `bob gkeep pull`; leave prose+URL captures and non-video YouTube URLs (channels, playlists, search, Music, billing) as ordinary tasks. | Prevents surprise ref creation from tasks that merely mention a YouTube link; matches Spotify/Audible/article parity (`decisions:capture-sigils-say-where-what-how`). |
| **R2** | "YouTube ref notes" (implies vendor shelf) | File under medium-based **`ref_type: videos`** (`lib/videos/`, `ref/videos/`), with `route_hint: youtube` / `IngestRoute::Youtube`. | Matches every existing shelf (`papers`, `blogs`, `podcasts`, `books`, `meetings`) and Bryan's legacy `videos.md` (`type::video`). |
| **R3** | "Make sure this just works when I share from YouTube to Google Keep" | Extend `gkeep/plan.rs` (`link_title_matches` + YouTube oEmbed fallback) so Android YouTube's auto-filled video title matches even when Keep's `WebLink` preview is missing, suffixed with ` - YouTube`, or uses `/watch` vs `/shorts/`. | Without this fix, Android YouTube shares silently fall back to plain tasks on fast pulls even after removing `youtube.com` from `DEFAULT_EXCLUDE_HOSTS`. |
| **R4** | (Implied) Same metadata/transcript pipeline as podcasts | Use a **bot-gate-resilient metadata ladder** (optional Data API v3 → watch `ytInitialData` → `oEmbed`) + **fail-open chapters**; defer `yt-dlp` captions/transcripts to optional Phase 3 (skipped for Shorts). | Live probes showed `yt-dlp` and `ytInitialPlayerResponse` fail 4/4 on this host (`LOGIN_REQUIRED`), while `ytInitialData` and `oEmbed` succeed 4/4. |
| **R5** | (Implied) Reuse `duration_minutes` | Add **`duration_seconds`** (positive int) and optional **`video_format: short`** as owned-derived fields (`props/roles.rs`, marked `!`), formatting `<60s` as `45 sec`. | Both Keep-shared Shorts are 42–45 seconds; `duration_minutes` truncates them to `0` and drops them from the Ref Card. |
| **R6** | "migrate the two YouTube videos I shared to Google Keep earlier" | Migrate `^goku-vs-satima` into a normal open `ref/videos/` reading task; migrate `zASe_52Wtfw` into a `ref/videos/` note linked from `kelly.md#^grim-reaper-video` (with its ref task marked `[x]` already watched, or replacing `^grim-reaper-video` cleanly) so `kelly.md` never holds two open tasks for one clip. | Preserves Bryan's real "Show to Kelly!" intent without task duplication; cleans out `#shorts #shortvideo #goku #saitama` tag pollution from `bob.md`. |

---

## 4. Proposed Design: Intuitive, Reliable, and Beautiful

### 4.1 Ownership across surfaces

```mermaid
---
title: "What lives where for a YouTube ref note?"
accTitle: "Ownership across Video Dossier PDF, Obsidian Ref Card, and Bob Refs"
accDescr: "One canonical video bundle feeds three passive surfaces: a printable Video Dossier PDF, an Obsidian Ref Card with Watch chip and passive Player and Chapters cabinets, and Bob Refs."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 220
    subGraphTitleMargin:
      top: 6
      bottom: 12
---
flowchart LR
  STORE["`**Canonical Bundle**<br/>lib/videos/stem.pdf<br/>.bob/ref-sources`"]

  subgraph PDF["Video Dossier PDF"]
    P1["`**Adaptive Plate**<br/>16:9 or 9:16 thumb`"]
    P2["`**Chapters & Notes**<br/>Deep ?t= links`"]
    P1 --> P2
  end

  subgraph OBS["Obsidian Ref Card"]
    O1["`**Identity & Access**<br/>Video kind · Watch`"]
    O2["`**Passive Cabinets**<br/>Player + Chapters`"]
    O1 --> O2
  end

  subgraph MAC["Bob Refs (Mac)"]
    M1["`**Queue & Inspector**<br/>Thumb · W watches`"]
    M2["`**Copy & Search**<br/>URL · ?t= · yt`"]
    M1 --> M2
  end

  STORE -->|"PDF"| P1
  STORE -->|"Note"| O1
  STORE -->|"JSON"| M1

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class STORE focus
  class P1,P2,O1,O2,M1,M2 outcome
  style PDF fill:none,stroke:#3B78C2
  style OBS fill:none,stroke:#2E7D4F
  style MAC fill:none,stroke:#6B7280
```

**Caption.** One canonical YouTube bundle in `bob-cli` drives all three passive surfaces — a printable Video Dossier PDF in Highlights, Obsidian's Ref Card with click-to-play `Player` and `Chapters` cabinets, and Bob Refs on macOS — with zero video-file downloads and zero duplicated grammar. *(Rendered 783.9 × 591 px, fit 83.3%, Mermaid CLI 12.0.0 under the research PDF config.)*

### 4.2 Identity, URL grammar, and title hygiene (`youtube.rs`)

Model `src/native/highlights_ref/youtube.rs` directly on `spotify.rs` and `audible.rs`:

- **Admitted hosts (exact allowlist after optional `www.`/`m.`):**
  - `youtube.com` (paths: `/watch?v=<ID>`, `/shorts/<ID>`, `/live/<ID>`, `/embed/<ID>`, `/v/<ID>`)
  - `youtu.be` (path: `/<ID>`)
  - `youtube-nocookie.com` (path: `/embed/<ID>`)
  - **Explicitly NOT admitted** (stay tasks in capture/Keep; refuse with teaching hints in `bob ref create`):
    - `music.youtube.com` ("YouTube Music links are not references")
    - Channels (`/@handle`, `/channel/UC...`, `/c/...`, `/user/...`)
    - Playlists (`/playlist?list=...` with no `v=`)
    - Clips (`/clip/Ugkx...` — no 11-char video ID in URL)
    - Site pages (`/results`, `/feed/...`, `/paid_memberships`, `/studio`, `/`)
- **Video ID validation:** Exactly 11 characters matching `[A-Za-z0-9_-]`. **Case-preserved** (base64url; lowercasing breaks the ID).
- **Canonical URL & dedupe identity:**
  - Every spelling (`youtu.be/<ID>?si=…`, `youtube.com/shorts/<ID>?is=…`, `m.youtube.com/watch?v=<ID>&list=…&index=3`, `youtube.com/live/<ID>`) normalizes to **`https://www.youtube.com/watch?v=<ID>`**.
  - `ref_library/identity.rs` additionally indexes **`youtube:<ID>`** (alongside `arxiv:<ID>`, `doi:<DOI>`, `audible:<mp>:<ASIN>`) so `bob ref find` matches any URL form or `youtube:<ID>`.
  - Why canonicalize Shorts to `/watch?v=<ID>`? It unifies dedupe across mobile Shorts shares and desktop watch links, opens in YouTube's full player (scrubber, playback speed, description, chapters — no infinite-swipe Shorts loop), and works with Obsidian's native YouTube embed syntax. Shortness is preserved as `video_format: short`, not by fracturing URL identity.
- **Shared moment (`shared_at: Option<u32>`):** Parse `?t=` / `&t=` / `#t=` / `&start=` (supporting both `95`/`95s` and `1h2m3s`/`2m15s`), strip it from `cleaned`/`dedupe_key`, and surface it on Page 1 of the dossier PDF as a clickable **`Shared at M:SS`** pill (`https://www.youtube.com/watch?v=<ID>&t=<secs>s`), mirroring Spotify's exact UX.
- **Share & playlist junk stripped:** `?is=`, `?si=`, `?feature=`, `?pp=`, `?list=`, `?index=`, `?ab_channel=`, `?utm_*`, fragments.
- **Title & stem hygiene (solving the `#shorts` pollution bug):**
  - Collapse repeated internal whitespace and trim trailing spaces (`Alan’s TV ` → `Alan’s TV`; `#shortvideo  #goku` → single space).
  - For stem derivation and display title, strip trailing runs of YouTube `#hashtag` spam (e.g. `Credits to Gasisa AI #shorts #shortvideo #goku #saitama` → display title `Credits to Gasisa AI`, stem `credits_to_gasisa_ai`). If stripping would leave an empty string (e.g. a video titled only `#shorts #goku`), strip only `#shorts`/`#shortvideo`/`#ytshorts` and strip the `#` sigil from the remaining words so titles are never empty and **raw `#hashtags` never pollute Obsidian's tag index or collide with Bob tags (`#off`, `#on`, `#hide`, `#next`, `#ref`)**. Preserve the verbatim uploaded title in `video.json` and quietly in the dossier provenance if truncated.

### 4.3 Capture & Google Keep integration (fixing the Android Share flow)

1. **`url_routing/policy.rs`**: Remove `"youtube.com"` and `"youtu.be"` from `DEFAULT_EXCLUDE_HOSTS`, and add a `YouTubeLink::parse(&intent.cleaned).is_some_and(|l| !l.is_routable())` gate right beside Spotify and Audible (`policy.rs:95-105`). That way **only single YouTube videos** are admitted; channels, playlists, search URLs (`goog.md`), billing links, and `music.youtube.com` automatically stay ordinary tasks!
2. **`bob capture` (Mac Capture + CLI)**:
   - Zero new syntax; zero network calls in keystroke lanes (`decisions:capture-keystrokes-have-latency-budgets`).
   - `https://youtu.be/CPLdltN7wgE @dev` queues a background ref job with `route_hint: "youtube"`, showing the **`YouTube`** chip in Mac Capture's live preview (`CaptureRefPresentation.swift`) and requiring an explicit parent per `url_capture_ref_parent_requirement`.
   - `%l` on a YouTube URL is ignored with a clear hint (`YouTube videos already have audio · %l ignored`), never burning TTS tokens.
3. **`bob gkeep pull` — Making Android YouTube Share → Keep "Just Work"**:
   When Bryan taps **Share → Keep** in the Android YouTube app, Android creates a Keep note with `title = <video title>` and `text = <YouTube URL>` (optionally edited by Bryan to append `@bob` or `@kelly`). Today `gkeep/plan.rs:381-383` rejects it unless `title` matches `note.annotations.links[i].title`. Fix this in two crisp steps:
   - **Offline step (in `link_title_matches`, `plan.rs:466`):** Compare canonical dedupe keys (now identical across `/shorts/`, `youtu.be/`, and `/watch?v=`) AND normalize a trailing ` - YouTube` suffix on `link.title` before `fold_title` comparison.
   - **Online fallback (during `gkeep pull` / `gkeep list` pre-pass for YouTube notes with a non-empty title):** If `note.links` is empty or has a generic `"YouTube"` title, call YouTube's 50 ms unauthenticated `oEmbed` once for the body URL. If `fold_title(note.title) == fold_title(oembed.title)` (or matches after stripping trailing ` - YouTube`), admit the note as `PlanAction::CreateRef`!
   - **Safety boundary:** If Bryan deliberately replaced the Keep title with his own words (e.g. `title: "Show grim reaper video to Kelly!"`, `text: "https://youtube.com/shorts/zASe_52Wtfw"`), `fold_title(note.title) != fold_title(oembed.title)`, so `bob gkeep pull` respects his prose and writes it as a regular task instead of discarding his custom title!

### 4.4 Bot-gate-resilient metadata & enrichment ladder

Every network call runs through `src/native/highlights_ref/fetch.rs` (SSRF-guarded, bounded deadlines, curl-fake seam for deterministic fixture tests — zero live YouTube calls in CI):

| Tier | Source | Auth / Config | Fields supplied | Behavior on failure |
|---|---|---|---|---|
| **Tier 1 (optional)** | YouTube Data API v3 `videos.list` (`snippet,contentDetails,statistics`) | Optional `highlights.youtube.api_key` or `BOB_YOUTUBE_API_KEY` (free 10k/day, no OAuth) | Exact title, channel name + ID, exact `publishedAt`, **exact ISO-8601 `duration_seconds`**, full description (for creator chapters), best thumbnail URLs, `liveBroadcastContent`, `caption` flag, views/likes | Fall through to Tier 2 with one warning (only if key configured and errored). |
| **Tier 2 (default)** | Watch page `ytInitialData` (`User-Agent: bob-cli/1.0`) + `/shorts/<ID>` when URL is `/shorts/` | None (zero-config) | Title, channel name + `/@handle` + `UC...` ID, exact `publishDate`, full `attributedDescription`, **creator chapters (`DESCRIPTION_CHAPTERS`) AND auto-chapters (`AUTO_CHAPTERS`)**, views/likes, Short `lengthSeconds` | Fall through to Tier 3 with one warning. |
| **Tier 3 (floor)** | YouTube `oEmbed` (`https://www.youtube.com/oembed?format=json&url=...`) | None (zero-config) | Title, channel name + URL, thumbnail URL, `width`/`height` (portrait Short vs landscape) | **Fail closed** — write nothing (404/401/403 → permanent `unsupported_content`; timeout/5xx → retryable). |
| **Thumbnail** | `i.ytimg.com` cascade: `maxresdefault.jpg` → `sddefault.jpg` → `hqdefault.jpg` → oEmbed `thumbnail_url` | None | Local `assets/thumb.jpg` embedded offline into PDF | Fail-open: dossier renders cleanly without thumbnail + one warning. |
| **Enrichment (Phase 3, optional)** | Local `yt-dlp --write-subs --write-auto-subs --sub-lang en --skip-download` (skipped for Shorts) | `highlights.youtube.transcript: auto\|off` (default `off` in Phase 1, opt-in or `auto` in Phase 3) + optional `yt_dlp_cookies_from_browser` | Cleaned, deduplicated timestamped transcript anchored under chapters, labeled `Creator captions` vs `Auto-generated captions` | Strictly **fail-open** under 30 s deadline; bot-gate or missing `yt-dlp` files the dossier without transcript + one warning. |

**Write-once store (`decisions:reference-sources-are-preserved-write-once`):** Save `.bob/ref-sources/videos/<stem>--<hash12>/source.md` (semantic Markdown + `code.json` link/code catalog so `bob ref links` works!) plus raw normalized `video.json` (channel handle, chapters, aspect, provenance) so clients and future re-renders never need the network again.

### 4.5 The Video Dossier PDF — two adaptive, editorial layouts

Rendered offline via a new `youtube_video` dossier kind in `scripts/web_clip/web_clip_render.py` (sharing `reader.css` typography, margins, and transcript styles with `podcast_episode` and `audiobook`):

1. **Long-form Video Plate (standard landscape videos, talks, tutorials, interviews):**
   - **Page 1 hero:** Crisp **16:9 widescreen thumbnail** (`aspect-ratio: 16/9; object-fit: cover` — automatically crops the black 4:3 letterbox bars off `sddefault.jpg`/`hqdefault.jpg`!) with subtle rounded corners and a dark corner duration badge (`2:27:18` or `14:52`).
   - **Header block:** Kicker `YOUTUBE · THE PRAGMATIC ENGINEER` (channel link) · clean editorial title · quiet facts line (`2 h 27 min · Jul 1, 2026 · 237K views · 24 chapters`, absent items omitted, never zeroed).
   - **Action pills:** **`▶ Watch on YouTube`** (`https://www.youtube.com/watch?v=<ID>`) + conditional **`⏱ Shared at 14:22`** (`&t=862s`) when captured with a timestamp.
   - **Clickable Chapters table (the centerpiece):** Tabular monospace start timestamp (`00:00`, `03:47`, `13:50`) linking straight to `https://www.youtube.com/watch?v=<ID>&t=<secs>s`, selectable chapter title (highlight a row in Highlights to create a `#task` follow-up!), right-aligned segment length when total duration is known, and honest label (`Chapters` vs `Auto-chapters`). Single column ≤ 20 chapters; two columns above.
   - **Cleaned Video Description:** Inline timestamps (`13:50`, `1:02:15`) auto-converted into clickable `?t=` deep links; links preserved cleanly; sponsor/social link dumps visually quieted (reusing `podcast/notes.rs` segmentation).
   - **Transcript (Phase 3, new page when present):** Chapter-anchored paragraphs with clickable `[13:50]` deep links and explicit caption-provenance banner (`Creator captions (en)` vs `Auto-generated captions (en)`).
   - **Provenance footer:** Metadata source, chapter source, Video ID, capture date.

2. **Compact 1-Page Short Card (`video_format: short` — detected via `/shorts/` path or oEmbed `width < height`):**
   - **Side-by-side poster layout:** Crisp **9:16 portrait thumbnail** on the left beside kicker `YOUTUBE SHORT · DAGR8VI`, clean de-hashtagged title, quiet facts (`45 sec · Dec 17, 2026 · 732K views`), and **`▶ Watch on YouTube`** pill on the right.
   - Fits comfortably on **one single clean page** — looks sharp as a thumbnail in Bob Refs Inspector and never feels over-engineered for a 45-second clip.

### 4.6 Special functionality that makes YouTube ref notes genuinely delightful

This directly answers Bryan's note: *"think hard about what kind of special functionality would be useful for these ref nodes to support."* Every capability below is **passive on render, zero vault churn, and native to Bob's existing patterns**:

1. **Obsidian Ref Card (`bob-plugins`):**
   - **First-class `videos` vocabulary:** `videos: { word: "Video", emoji: "🎬", icon: "video" }` in `REF_CARD_KIND_VOCABULARY` and `READING_BOARD_KIND_MAP` (plus `refs.base` `🎬 Video`).
   - **Generalized `▶ Watch` access chip:** Right beside `▤ Open source PDF in Highlights`, any `videos` ref (or YouTube `source_url`) renders a passive **`▶ Watch`** anchor opening `https://www.youtube.com/watch?v=<ID>` (paralleling `♫ Listen` for Spotify/Audible in `249r-plugin-ref-note-card-dom.js:158-179`).
   - **Honest sub-minute duration in byline:** `refNoteCardDurationLabel` prefers `duration_seconds` (`45 sec`, `15 min`, `2 h 27 min`) over `duration_minutes`, and shows a subtle `Short` tag in the kicker or byline when `video_format: short`.
   - **Collapsible click-to-play `Player` cabinet (passive, zero tracking on load!):**
     - Sits in the Ref Card cabinet stack (`-1` / click, closed by default or respecting `cabinets:` config — never auto-loads YouTube scripts when browsing notes with `]n`!).
     - Expanding shows a sleek aspect-matched poster facade (16:9 for videos, compact centered 9:16 for Shorts) with a Play button and `"Open on YouTube ↗"` fallback.
     - Clicking Play swaps the facade for a privacy-enhanced `https://www.youtube-nocookie.com/embed/<ID>?autoplay=1&rel=0` `<iframe>` (with `referrerpolicy="strict-origin-when-cross-origin"` to avoid Obsidian/Electron Error 153) **right inside Obsidian** so Bryan can watch a 45-second Short or jump to a tutorial section without leaving his notes!
     - Because the player is rendered purely by the Ref Card from `source_url`, **zero raw `<iframe>` HTML is ever stored in Markdown**, keeping plugins-off notes spotless.
   - **Collapsible `Chapters` cabinet (for chaptered videos only):**
     - When a video has chapters, `bob` writes a bob-owned `## Chapters` `[!chapters]` callout of clickable timestamp links (`- [03:47](https://www.youtube.com/watch?v=ddHQQtjIOpw&t=227s) Human engineers aren’t going away`) — omitted completely on Shorts and chapterless videos.
     - Works **natively on mobile Obsidian and plugins-off** (tap any chapter → jumps straight to that second in the YouTube app!).
     - On desktop, the Ref Card absorbs it into a collapsible **`Chapters` cabinet** (`decisions:cabinets-absorb-catalogs-at-render-time`), where clicking a chapter seeks the `Player` cabinet (if open) or opens YouTube at `&t=<secs>s`, and a quiet copy button copies `[03:47](https://www.youtube.com/watch?v=<ID>&t=227s)` for pasting straight into `## Notes`!
     - In `bob-cli`, extend `region.rs:430-438` (`book_chapters_span`) so bob-owned `[!chapters]` callouts on `videos` are also excluded from `own_notes` (zero false "has authored notes" on untouched videos).
2. **Bob Mac Capture — Bob Refs & Capture Panel (`bob-mac-capture`):**
   - `RefKind.video` (`refType == "videos"`), label `"Video"`, SF Symbol `"play.rectangle.fill"`, tint **`.red`** (verified unused across all kinds and highlights in `RefsVisualTokens.swift:221-251` — pink is Now-only, yellow is highlights, orange is book).
   - `RefsInspectorView.swift:564` `showsThumbnailSlot`: include `.video` so Page 1's video thumbnail renders cleanly in the Inspector.
   - `RefsRanking.swift`: search synonyms `["video", "videos", "youtube", "yt", "short", "shorts"]`.
   - **Unified `W` (or `⇧↩`) "Open source media" shortcut in Bob Refs:** While `Return` keeps its consistent muscle memory (open PDF in Highlights), pressing `W` on a Video, Podcast, or Audiobook ref opens `source_url` directly in the browser/app — one shortcut across all watch/listen media!
   - `CaptureRefPresentation.swift:254`: `case "youtube": return "YouTube"` chip in Capture Panel preview.
3. **Minimal, parity-checked frontmatter (`!` release-train contract):**
   - Keep standard fields (`status`, `parent`, `type: "[[ref]]"`, `ref_type: videos`, `title`, `id`, `source_url`, `author` = channel name, `published`, `captured`, `created`, `source_markdown`, `source_pdf`, `source_pdf_sha256`, `highlights_marker_*`, `pipeline_version`).
   - Add only two optional owned-derived fields via `highlights_marker_fields`, registered as `Role::OwnedDerived` in `src/native/props/roles.rs` (satisfying `decisions:card-editors-cover-authored-type-fields` and its coverage parity test without inventing unnecessary editor fields):
     - `duration_seconds`: positive integer (`45`, `892`, `8838`).
     - `video_format`: `"short"` (present only on Shorts; omitted on standard videos).
   - Do **not** store volatile stats (`view_count`, `likes`) or redundant IDs (`video_id`, `channel_id`) in frontmatter; they belong in the dossier snapshot (`video.json`).

### 4.7 Explicitly rejected features (and why)

| Rejected idea | Why we cut it |
|---|---|
| **Download `.mp4`/`.webm` video or `.mp3` audio into the vault** | Massive Git-repo binary bloat (500 MB–2 GB per hour), breaks multi-host vault sync, bot-gated by YouTube, and YouTube is already streamable everywhere. |
| **LLM summary at ingest time** | Breaks deterministic/offline-reproducible ingest, adds latency and token cost to `bob gkeep pull`, and mixes AI claims with publisher provenance. Agents can always read `.bob/ref-sources/videos/…/source.md` on demand. |
| **Chapter `#chapter` sub-tasks (Book Project pattern)** | `decisions:books-are-read-chapter-by-chapter` solves multi-week books; a 15-minute Lazygit video with 15 chapters is 1 Pomodoro, not 15 tasks and a `video_<id>.md` project. |
| **Scrape YouTube comments** | Noisy, rapidly stale, bloats PDFs, near-zero reference value. |
| **Sync YouTube Watch Later / Liked Videos** | Requires Google OAuth and floods the vault with uncurated passive queues, violating Bob's intentional capture discipline. |
| **Raw `<iframe>` written into note Markdown** | Pollutes `own_notes`, triggers network/tracker loads on every `]n` browse, and breaks clean Markdown portability. The passive Ref Card `Player` cabinet solves inline playback cleanly. |
| **New top-level `bob youtube` CLI command** | Unnecessary in v1; users already hold the URL when sharing/pasting, and `bob ref create/list/show/find/today/rename/reparent` cover the entire lifecycle (`cli_rules.md`). |

---

## 5. Migrating the Two Existing Keep-Shared Videos

Bryan explicitly requested migrating both videos he shared to Google Keep on `2026-12-18`. Each has a distinct vault situation and should be handled cleanly once Phase 1 lands:

1. **`bob.md#^goku-vs-satima` (`https://youtube.com/shorts/CikQoscoTsQ?is=gUeloa1EALaNKS37`)**
   - **Current state:** `[?]` Blocked task in `bob.md` waiting on `^youtube-ref-notes`, carrying bogus tags `#shorts #shortvideo #goku #saitama`.
   - **Migration:** Run `bob ref create 'https://youtube.com/shorts/CikQoscoTsQ' -P <chosen_parent>` (default `bob` if staying where it lives, or a personal/entertainment area if Bryan prefers — see Open Question #2), producing `ref/videos/credits_to_gasisa_ai.md` + `lib/videos/credits_to_gasisa_ai.pdf` + clean reading task `^ref-credits-to-gasisa-ai` with zero spam tags. Then cancel `bob.md#^goku-vs-satima` (`[-]`) with a `superseded by [[<parent>#^ref-credits-to-gasisa-ai]]` relation (preserving the Keep `💡` audit link in history and stripping the bogus `#shorts #shortvideo #goku #saitama` tags from open tasks).

2. **`kelly.md#^grim-reaper-video` / `^video-hit-me` (`https://youtube.com/shorts/zASe_52Wtfw?is=HLuvyw8BEKUPwfGN`)**
   - **Current state:** `^video-hit-me` is already cancelled `[-]` and merged into `[*] #task Show grim reaper video to Kelly! ^grim-reaper-video`, which carries `- [ ] This video hit me so hard 🥲 [💡]` and the raw `?is=` URL beneath it.
   - **Duplicate-task warning:** Bryan has already watched this Short — his remaining open work is **showing it to Kelly**, not watching it himself. Filing an open `[ ] #task #ref` reading task in `kelly.md` alongside `^grim-reaper-video` would create two open tasks for one 42-second video.
   - **Recommended migration:** Run `bob ref create 'https://youtube.com/shorts/zASe_52Wtfw' -P kelly -s read` (filing `ref/videos/this_video_hit_me_so_hard.md` as already watched, so its `^ref-this-video-hit-me-so-hard` task closes cleanly into `done/kelly_done.md` without cluttering `kelly.md`'s open lanes), and replace the raw `?is=` URL under `kelly.md#^grim-reaper-video` with a clean wikilink `[[ref/videos/this_video_hit_me_so_hard|This video hit me so hard 🥲]]`! That way `kelly.md` keeps **one** crisp open task (`Show grim reaper video to Kelly!`), clicking the link opens the beautiful YouTube Ref Card with its inline `Player` cabinet right there to play for Kelly, and the video lives permanently in `ref/videos/`!

---

## 6. Governing Decisions, Verification Plan, and Phased Roadmap

### 6.1 Governing decisions honored

- `decisions:references-are-ingested-at-birth` — Video Dossier PDFs ingest inline under `ingest.lock → bob_sync.lock → scan.lock` with `xlib/` fallback.
- `decisions:reference-parent-is-projected-eagerly` — Video ref `parent:` follows its reading task; reparent via `bob ref reparent`.
- `decisions:reference-ids-follow-file-stems` — Clean title stem (`credits_to_gasisa_ai`, `15_lazygit_features_in_under_15_minutes`), never the opaque 11-char YouTube ID.
- `decisions:reference-renames-keep-identity` — Bundle rename works out of the box because video refs are PDF-backed.
- `decisions:reference-sources-are-preserved-write-once` — `.bob/ref-sources/videos/<stem>--<hash12>/source.md` + `code.json` + `video.json`.
- `decisions:cabinets-absorb-catalogs-at-render-time` — Bob-owned `## Chapters` `[!chapters]` callout stays byte-for-byte Bob's in Markdown and is absorbed into the Ref Card `Chapters` cabinet on desktop.
- `decisions:card-editors-cover-authored-type-fields` — `duration_seconds` and `video_format` are registered as `Role::OwnedDerived` in `props/roles.rs` with parity test coverage.
- `decisions:mac-capture-is-a-thin-client` & `decisions:capture-keystrokes-have-latency-budgets` — Zero network calls in keystroke lanes; URL classification is pure Rust; bench before/after on Mac Capture.
- `decisions:capture-sigils-say-where-what-how` — No new sigils; bare URL + `@route` parity.
- `decisions:bob-cli-releases-ride-a-daily-train` — Never hand-edit `Cargo.toml` or `CHANGELOG.md`; mark the additive `duration_seconds` / `video_format` marker contract and `url_routing` default-exclusion removal with `!` on the Conventional Commit.
- `decisions:open-pdf-writes-are-coordinated` & `decisions:off-clock-follows-tag-then-note-default` — Unchanged.

### 6.2 Phased delivery

- **Phase 1 — `bob-cli` core route, Keep fix, and Video Dossier PDF (1 train, marked `!`):**
  - `src/native/highlights_ref/youtube.rs`: pure URL parser, canonicalizer, `shared_at` parser, non-video refusals, `#hashtag` title hygiene.
  - `src/native/highlights_ref/youtube/` (`metadata.rs`, `chapters.rs`, `dossier.rs`): Tier 1 optional Data API v3, Tier 2 watch `ytInitialData` + `/shorts/` duration probe, Tier 3 `oEmbed` floor, thumbnail cascade, fail-open chapter extractor.
  - `src/native/highlights_ref/create/youtube_route.rs` + `ingest.rs` + `url_routing/{intent.rs,policy.rs}` + `ref_library/identity.rs` (`youtube:<ID>` key) + `props/roles.rs` (`duration_seconds`, `video_format`) + `region.rs` (`[!chapters]` span exclusion for `videos`).
  - `src/native/gkeep/plan.rs` & `pull.rs`: Android YouTube Share title matching (` - YouTube` normalization + canonical dedupe + 50 ms `oEmbed` fallback when `WebLink` preview is absent/generic).
  - `scripts/web_clip/web_clip_render.py` & `template/reader.css`: `youtube_video` dossier kind with both **16:9 Long-form Video Plate** and **9:16 Compact Short Card** layouts.
  - Config: `highlights.youtube.api_key` (or `BOB_YOUTUBE_API_KEY`) and `highlights.youtube.chapters: auto|off` (default `auto`).
  - Tests: unit + fixture tests via the existing curl-fake seam covering all URL shapes, `?is=`/`?si=`/`?t=`/`&list=`, bot-gated `ytInitialPlayerResponse` falling back cleanly to `ytInitialData` and `oEmbed`, Keep share title match vs custom Keep title preservation, `-L`/`%l` and non-video refusals, Short vs long-form PDF text assertions (`mutool`), `props` coverage parity, `just docs-check` (`docs/ref.md`, `docs/highlights-create.md`, `docs/gkeep.md`, `docs/capture.md`, `docs/ref-jobs.md`).
  - **Migrate the two Keep-shared videos** per §5.

- **Phase 2 — `bob-plugins`, `bob-mac-capture`, and vault `refs.base` (small coordinated polish train):**
  - `bob-plugins`: `videos` entry in `REF_CARD_KIND_VOCABULARY` (`🎬 Video`, `video` icon) and `READING_BOARD_KIND_MAP`; `▶ Watch` access chip; `duration_seconds` + `Short` byline formatting; collapsible click-to-play `Player` cabinet (`youtube-nocookie.com` facade); `Chapters` cabinet absorption for video `[!chapters]` callouts with seek + timestamp copy.
  - `bob-mac-capture`: `RefKind.video` (`play.rectangle.fill`, `.red` tint), `RefsInspectorView` thumbnail slot, `RefsRanking` search synonyms (`yt`/`youtube`/`video`/`short`), `CaptureRefPresentation` `"YouTube"` chip, unified `W` open-source-media shortcut; verified green on macOS CI.
  - Vault `~/bob/refs.base`: add `/videos` (`🎬 Video`) branch.

- **Phase 3 — Optional fail-open transcript enrichment (deferred until Phases 1–2 prove out):**
  - `highlights.youtube.transcript: auto|off` (+ optional `yt_dlp_cookies_from_browser`), running local `yt-dlp` on non-Shorts under a 30 s budget, cleaning rolling VTT/JSON3 captions into chapter-anchored paragraphs via the existing podcast transcript renderer, with explicit `Creator captions` vs `Auto-generated captions` labels. Revisit once Bryan has filed 5–10 long-form YouTube talks and wants Highlights annotations on their transcripts.

### 6.3 Open questions (with recommended defaults)

1. **YouTube Data API v3 key?** *Default: support optional `highlights.youtube.api_key` / `BOB_YOUTUBE_API_KEY`, zero-config works out of the box via `ytInitialData` + `oEmbed`.* (Adding a free key later unlocks guaranteed exact durations on long-form videos even on bot-gated Linux hosts.)
2. **Parent for `CikQoscoTsQ` (`^goku-vs-satima`) during migration?** *Default: ask Bryan during migration (`bob` vs a personal/fun area note), since it only landed in `bob.md` while blocked on `^youtube-ref-notes`.*
3. **Migration shape for `kelly.md#^grim-reaper-video`?** *Default: file `ref/videos/this_video_hit_me_so_hard.md` as `-s read` (already watched) and link it inside `^grim-reaper-video` ("Show grim reaper video to Kelly!"), keeping exactly one open task in `kelly.md`.*
4. **In-Obsidian `Player` cabinet default state?** *Default: closed (click-to-play facade when expanded; zero network on note open).*
5. **Reading Board default filter for `videos`?** *Default: included in unfiltered Reading Boards (with `🎬 Video` badge) and trivially filterable via `type:` fence; revisit if Shorts ever crowd long-form reading.*

---

## Recommended Solution

Implement **Phases 1 and 2** as designed above:

1. **Unify YouTube under `ref_type: videos`** with a pure, case-preserving `youtube.rs` identity module (`https://www.youtube.com/watch?v=<ID>` + `youtube:<ID>`), admitting single videos (watch, `youtu.be`, Shorts, live VODs), preserving `?t=` as a `Shared at` pill, stripping `?is=`/`?si=`/`&list=`, sanitizing `#hashtag` title spam, and cleanly refusing non-video links and `-L`/`%l`.
2. **Make Android YouTube Share → Google Keep seamless** by updating `gkeep/plan.rs` to match canonical video IDs, tolerate ` - YouTube`, and fall back to a 50 ms `oEmbed` title match when Keep's `WebLink` preview hasn't arrived — while preserving custom human-authored Keep titles and prose captures as ordinary tasks.
3. **Build a bot-gate-resilient metadata ladder** (optional Data API v3 → watch `ytInitialData` + `/shorts/` duration → `oEmbed` floor, with thumbnail fallback and fail-open chapters) that renders **two tailored Video Dossier PDF layouts** (16:9 editorial plate with clickable `?t=` chapters for regular videos; crisp 1-page 9:16 card for Shorts) and saves write-once `.bob/ref-sources/` snapshots.
4. **Deliver genuine video-native polish across Obsidian and Bob Refs**: `🎬 Video` kind, `duration_seconds` (`45 sec` / `15 min` / `2 h 27 min`), `▶ Watch` access chip, a passive click-to-play `Player` cabinet and mobile-friendly `Chapters` cabinet in Obsidian's Ref Card, thumbnail + `.red` tint + `W` watch shortcut in Bob Refs, and clean non-duplicating migrations for both existing Keep-shared Shorts. Defer `yt-dlp` transcript enrichment to an opt-in Phase 3 once Phases 1–2 are in daily use.
