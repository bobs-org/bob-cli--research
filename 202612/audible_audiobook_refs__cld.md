# Audible Audiobook References: Should Bob Have Them, and What Should They Look Like?

> **Date:** 2026-12-08
> **Researcher:** cld (one of five independent swarm reports)
> **Request:** work `bob.md#^audible-ref` ("Add excellent support for Audible ref notes!")
> ahead of the first Audible book in a while; decide which Audible-specific features
> (if any) Bob should have, critique the plan, adjust the requirements where justified,
> and recommend a solution that is intuitive, reliable, and beautiful.

## Short answer

**Yes, Bob needs Audible-specific support, but less of it than the task title suggests.
Build two things and refuse the rest.**

1. **Phase 1 — a real audiobook route in `bob ref create` (no Audible login).** Today an
   Audible link is filed as a *Blog* with the wrong date and no author, narrator, cover,
   or chapters (dry run below). Audible's public catalog returns all of that, plus an
   exact chapter list with timestamps, **without any login** (verified live today). Bob
   should file an Audible link or ASIN as a new `audiobooks` reference: canonical
   identity (`audible:<ASIN>`), honest metadata, a "liner notes" dossier PDF with the
   cover and a chapter track list, a 🎧 Ref Card, and the usual reading task.
2. **Phase 2 — a read-only `bob audible sync` that pulls the clips and notes you make
   in the Audible app into the reference note, grouped by chapter** (needs one-time
   device login through the maintained, unofficial `audible` Python package, behind an
   adapter exactly like `bob gkeep`'s). The clip notes use the *same* section-tag and
   `#task` grammar as Highlights comments, so follow-up tasks and sections work with no
   new rules to learn. Listening progress comes for free from the same call and paints
   as a chapter ribbon on the card; it never changes the reading task.

Refuse: downloading or decrypting Audible audio, transcribing clips, auto-closing the
reading task when Audible says "finished", logging listening time into the Pomodoro
ledger, and guessing audiobooks from Amazon print URLs.

**Do not wait for any of it to start listening.** Audible stores clips and notes on its
servers, so everything you clip from today will flow into the note when Phase 2 lands.
Make a clip with a note (dictated is fine) whenever something is worth keeping; end it
with `#task …` for a follow-up or a trailing `@bob`-style tag to group it.

One correction for the subtask: it says *Four **Thousand Miles***, but the book the
productivity research recommended and you bought is presumably Oliver Burkeman's
***Four Thousand Weeks*** (Audible ASIN `1250834384`, 6 h 13 min, read by the author).

## 1. What happens today (evidence)

### 1.1 An Audible link is mis-filed as a blog post

`bob capture --dry-run 'https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/1250834384'`:

```text
[dry-run] ok would queue  audible.com/pd/Four-Thousand-Weeks-Audiobook/1250834384 → mac_inbox
```

`bob ref create <same URL> -d -P gtd` (dry run, nothing written):

```text
[dry-run] ok would create Highlights-ready web PDF
pdf: /home/bryan/bob/xlib/blogs/four_thousand_weeks.pdf
title: Four Thousand Weeks (h1)
published: 2027-01-03 (visible-date)
fidelity: warn (1059/1330 words, 0/0 images, 0/0 code blocks)
warning: page showed 1 large images below the title; extraction kept 0
```

So the generic web-article engine would file the store page under `ref/blogs/`
(📰 Blog on the Ref Card and Reading Board), with a **wrong publication date** (2027;
the book is from 2021-08-10), **no author or narrator**, **the cover dropped**, ~1,000
words of store-page copy and reviews, and **no chapters**. This alone justifies an
Audible route.

The productivity-book report's "proposed captures" are worse: they pass Amazon
*hardcover* URLs with `-L`, which would clip an Amazon product page and then narrate
that page with `sase listen`. **Do not run those commands.**

### 1.2 Amazon ASINs are not Audible ASINs

Your legacy Audible books carry Amazon URLs (`books.md`: *Think and Grow Rich*
`…-audiobook/dp/B07Q44TKTD`, *Yield* `dp/B0FHL3NVWK`, *The Way of the Superior Man*
`dp/1889762105`). None of them resolves in Audible's catalog (empty product), while
Audible's own ASINs do (*Think and Grow Rich* `B002V5D950`, *Project Hail Mary*
`B08G9PRS1K`, *Four Thousand Weeks* `1250834384`). Note that Audible ASINs are not
always `B0…`: *Four Thousand Weeks* is the ISBN-shaped `1250834384`. **An audiobook's
identity must come from Audible, not from Amazon.**

### 1.3 Your Audible history lives outside the system, unfinished

- `books.md` (zorg era) marks three books `file:: AUDIBLE` + `status:: UNREAD`
  (*Think and Grow Rich*, *The Way of the Superior Man*, *Yield*); they were migrated to
  `ref/zorg/books/` as frozen legacy notes. `book_ideas.md` records two more
  "@ACCEPTED: I just downloaded this book on Audible!" with no follow-through.
- You have kept a recurring "Cancel Audible?" check since 2024 (`prj_tick.md`,
  `tick_month_12.md`), and `subscriptions/audible` shows $17.05/month billed through
  Google Play.
- `ideas.md` (2025-09): "Use bookplayer app for audio books? Jailbreak audible books
  somehow?"

The pattern is not missing tooling for *storing* an audiobook; it is that audiobooks
never entered the reading lanes, so nothing walked them, and listening notes had
nowhere to go.

### 1.4 Audio does not get annotated in PDFs

Bob's only existing audio kind, `ref/podcasts/`, has two references and **zero**
highlights between them (one read, one abandoned). Your literature notes from earlier
books (for example `lit/feel_good_productivity.md`) are short quotes, `[[term]]`
definitions, and ideas, each tagged with a chapter ("from C7"). That is exactly the
shape of an Audible clip with a note, and nothing like PDF annotation done later at a
desk.

### 1.5 Where you listen

Pixel 7 (Audible billed through Google Play), a Cranford–NYC commute, and AntennaPod
for `sase listen` narration. Listening happens away from the Mac, phone in hand, which
means **the Audible app is the capture surface**, not Obsidian and not Highlights.

## 2. Is this a good idea? (critique)

**Yes, in a narrow form.** The evidence above shows two real gaps: audiobooks can't
enter the library correctly, and listening notes have no path into the vault. Both are
cheap to close relative to their value, and the second is the one thing no other tool
does for you (Readwise explicitly cannot import Audible clips; see §4).

**What I would push back on:**

- **"Excellent Audible support" invites over-building.** A full Audible integration
  (library mirroring, progress automation, listening-time stats, audio download,
  transcription) would take longer to build than the 6-hour book takes to hear. The
  book you are about to listen to is literally about the efficiency trap. Build what
  makes listening *produce notes*; skip what makes it *produce dashboards*.
- **The unit is an audiobook, not "an Audible ref".** Audible is the source adapter
  (like Spotify is for podcasts). Naming the kind `audiobooks` leaves room for a later
  Spotify or Libby audiobook route without renaming anything.
- **Don't block the first listen on the feature.** Clips persist on Audible's servers;
  Phase 2 backfills.
- **Don't force audio into the PDF-annotation ritual.** The PDF stays (every modern
  route is PDF-backed, the Refs panel lists PDF-backed references, and a chapter map is
  genuinely useful), but it is a *liner-notes dossier*, not the annotation surface.

## 3. Requirement adjustments (explicitly called out)

| # | Original framing | Adjusted requirement | Why |
| --- | --- | --- | --- |
| R1 | "Audible ref notes" | **Audiobook references, Audible as the first source.** New `ref_type: audiobooks` (🎧 Audiobook). | Kind names the thing; source is an adapter. Keeps the listening queue filterable (`bob ref list -t audiobooks`). |
| R2 | (implicit) notes like any ref | **Listening notes are captured in the Audible app as clips/notes** and synced into a bob-owned `## Clips` region; the PDF is not the annotation surface. | §1.4–1.5: audio gets no PDF annotations; the phone is where ideas happen. |
| R3 | One feature | **Two phases split on the login boundary.** Phase 1 needs no Audible account access; Phase 2 is opt-in, read-only, and behind `bob audible login`. | Phase 1 is low-risk and covers creation; Phase 2 carries the unofficial-API and account risk. |
| R4 | "make everything useful" | **Explicit non-goals:** no audio download/decryption, no clip transcription, no auto-closing tasks, no listening-time ledger, no Amazon-URL guessing. | Legal/ToS risk, consent-based lanes, and scope. See §8. |
| R5 | Do this before listening | **Start listening now; nothing is lost.** | Audible keeps clips server-side; sync backfills. |
| R6 | Subtask: "Four Thousand Miles" | Presumably ***Four Thousand Weeks*** (ASIN `1250834384`). | Matches `gtd#^find-new-productivity-book` and the productivity research. |

## 4. What Audible actually exposes (verified 2026-12-08)

| Capability | Status | Evidence |
| --- | --- | --- |
| Product metadata by ASIN: title, subtitle, authors, narrators, runtime, release date, publisher, publisher summary, cover (500 / 1215 px), rating, categories, delivery type | **Works without login** | `GET https://api.audible.com/1.0/catalog/products/1250834384?response_groups=contributors,product_desc,product_attrs,product_extended_attrs,media,series,rating,category_ladders` → 200 with all fields |
| Catalog search by keywords | **Works without login** | `GET /1.0/catalog/products?keywords=four thousand weeks burkeman` → 3 candidates with ASIN, narrators, runtime |
| Chapter list with offsets | **Works without login** (for this title) | `GET /1.0/content/1250834384/metadata?response_groups=chapter_info` → 22 entries with `start_offset_ms`, `length_ms`, `title`, `is_accurate: true`, `runtime_length_ms: 22425263` |
| Canonical web URL | `https://www.audible.com/pd/<ASIN>` 301-redirects to the slugged URL | curl, today |
| Clips, notes, bookmarks | **Needs a registered device** (not tested live; it would need your account) | `audible-cli` 0.6.0 (2026-09-01) calls `https://cde-ta-g7g.amazon.com/FionaCDEServiceEngine/sidecar?type=AUDI&key=<ASIN>` and hardened its retries in Aug 2026 (`01029ba`); `ncli` reads records typed `audible.clip` / `audible.note` with `startPosition`, `endPosition`, `creationTime`, `lastModificationTime`, `text` / `metadata.note` |
| Progress (`last_position_heard`, `percent_complete`, `is_finished`, `listening_status`) | **Needs a registered device** | `audible-cli` library and content-metadata response groups |
| Maintained client library | `audible` 0.13.1 (2026-10-24), `audible-cli` 0.6.0 (2026-09-01); both **AGPL-3.0-only**, Python ≥ 3.11 | PyPI JSON |
| Clips & notes UX on phones | Redesigned **2025-10-27**: custom-length clips, add/edit notes, browse by chapter name and timestamp, edit clips and notes on one screen | Audible newsroom |
| Third-party import | **Readwise cannot import Audible clips** ("Audible doesn't make it possible to extract bookmarks or clips through the cloud") | Readwise docs |

The *Four Thousand Weeks* chapter list, as returned (note the publisher's own typo
"Apendix", which Bob should show verbatim):

```text
0:00:00  0:00:23  Opening Credits
0:00:23  0:18:20  Introduction: In the Long Run, We're All Dead
0:18:44  0:00:04  Part I: Choosing to Choose
0:18:48  0:30:27  1. The Limit-Embracing Life
0:49:15  0:29:41  2. The Efficiency Trap
1:18:57  0:20:38  3. Facing Finitude
1:39:36  0:27:33  4. Becoming a Better Procrastinator
2:07:09  0:17:11  5. The Watermelon Problem
2:24:20  0:13:10  6. The Intimate Interrupter
2:37:30  0:00:04  Part II: Beyond Control
2:37:34  0:16:55  7. We Never Really Have Time
  … 8–14 …
5:29:56  0:08:33  Afterword: Beyond Hope
5:38:30  0:14:55  Apendix
5:53:25  0:19:31  Excerpt
6:12:56  0:00:48  End Credits
```

Two shapes matter for rendering: **Part dividers are 4-second chapters** (render them as
part headings, not chapters), and **credits and publisher excerpts** are front/back
matter (render them muted and exclude them from "chapters left" counts).

## 5. Design

```mermaid
---
title: "How do an audiobook and its listening notes reach the vault?"
accTitle: "Audiobook reference data flow"
accDescr: "Phase 1 files the book from a share link through Audible's public catalog; phase 2 brings clips made in the Audible app into the same note through a read-only sync."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 40
    wrappingWidth: 260
---
flowchart TB
  subgraph P1["Phase 1: file the book, no login"]
    direction TB
    SHARE["`**Share link or ASIN**<br/>Keep, capture, or CLI`"]
    CREATE["`**bob ref create**<br/>new audiobook route`"]
    NOTE["`**Audiobook ref note**<br/>dossier PDF + reading task`"]
    SHARE -->|"routes to"| CREATE
    CREATE ==>|"public catalog:<br/>metadata + chapters"| NOTE
  end
  subgraph P2["Phase 2: bring in clips, device login"]
    direction TB
    CLIP["`**Clip + note**<br/>made in the Audible app`"]
    SYNC["`**bob audible sync**<br/>read-only, scheduled`"]
    CLIPS["`**Clips region in that note**<br/>by chapter, with follow-up tasks`"]
    CLIP -.->|"stored by Audible,<br/>read later"| SYNC
    SYNC -.->|"rewrites"| CLIPS
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class SHARE,CLIP muted
  class CREATE focus
  class SYNC focus
  class SYNC proposed
  class NOTE outcome
  class CLIPS outcome
  class CLIPS proposed
  style P1 fill:none,stroke:#3B78C2
  style P2 fill:none,stroke:#2E7D4F
```

*Figure 1. Both phases are proposals. Phase 1 files the book once from public data;
Phase 2 (dashed) later reads the clips you made in the Audible app and rewrites one
bob-owned region of the same note, so nothing in Phase 1 waits on a login.*
(Rendered with mermaid-cli 12.0.0 under the research PDF config: 689 × 529 px, 94.8%
fit.)

### 5.1 Principles

1. **Capture where you are.** The phone's Audible player already records the exact
   position, chapter, and your note. Bob's job is to bring that home, not to invent a
   second capture habit.
2. **One annotation grammar.** A clip note obeys the same rules as a Highlights
   comment: `#task …` lines create follow-up tasks with a 🔖 backlink, `# Name`
   declares a section, and a trailing `@name` / `#name` joins it.
3. **Public first, login optional.** Everything that can be done from public data is
   (Phase 1). Account access is opt-in, read-only, and scoped (Phase 2).
4. **Bob-owned regions, author-owned prose.** Sync rewrites only `<!-- audible:begin -->`
   … `<!-- audible:end -->`; your own `## Notes` stays yours (the Highlights contract).
5. **Consent-based lanes.** Audible's "finished" flag is shown, never acted on.
6. **Fail closed at birth, fail open at sync.** A capture with no metadata writes
   nothing; a sync that can't reach Audible leaves the note intact and says so once.

### 5.2 Data model

**Kind.** `ref_type: audiobooks`, files under `ref/audiobooks/` and `lib/audiobooks/`.
Ref Card / Reading Board vocabulary entry:
`audiobooks: { word: "Audiobook", emoji: "🎧", icon: "headphones" }` (the vocabulary
lives in `bob-plugins` `240v-plugin-ref-card-vocabulary.js`; an unknown kind would
otherwise fall back to "Audiobooks" with the 🔖 bookmark).

**Identity.** Dedupe key `audible:<ASIN>` (like `arxiv:` and `doi:`). `source_url` is
the canonical `https://www.audible.com/pd/<ASIN>` (slugs change; the ASIN doesn't).
`bob ref find` accepts the URL, `audible:<ASIN>`, or the bare ASIN. Rereads follow the
existing `<root>__vN` family rule.

**Frontmatter** (new keys are ordinary citation fields; marker-held keys follow the
existing pipeline):

```yaml
---
status: next
parent: "[[gtd]]"
type: "[[ref]]"
ref_type: audiobooks
title: "Four Thousand Weeks"
subtitle: "Time Management for Mortals"
id: four_thousand_weeks
source_url: "https://www.audible.com/pd/1250834384"
asin: "1250834384"
author: "Oliver Burkeman"
narrator: "Oliver Burkeman"
runtime_min: 373
published: 2021-08-10
publisher: "Macmillan Audio"
captured: "2026-12-08T…"
source_markdown: .bob/ref-sources/audiobooks/four_thousand_weeks--<hash>/source.md
source_pdf: lib/audiobooks/four_thousand_weeks.pdf
# …existing highlights_* / pipeline_version bookkeeping
---
```

**Write-once snapshot.** Next to the dossier's `source.md`, the source store keeps the
raw catalog + `chapter_info` JSON captured at birth (`audible.json`). Readers (`bob ref
show`, the card's report, Phase 2's chapter placement) use the snapshot and never need
the network. This is the existing *reference sources are preserved write-once* rule.

### 5.3 Phase 1 — the audiobook route

**Inputs** (`bob ref create`, capture jobs, and Keep URL-only notes share one
classifier, like Spotify):

| Input | Result |
| --- | --- |
| `audible.<tld>/pd/[slug/]<ASIN>` (any query string) | Audiobook route; marketplace from the TLD (`com` → `api.audible.com`; config default `us`) |
| `audible:<ASIN>` target | Audiobook route |
| Amazon `…/dp/<ASIN>` | Audiobook route **only** if the ASIN is a listenable Audible product; otherwise refuse: `Amazon ASIN <x> is not an Audible audiobook` · hint `share the title from the Audible app, or run: bob audible search "<title>"` |
| Audible podcast parent/episode (`content_delivery_type` Podcast…) | Refuse like Spotify shows: `Audible podcasts are not audiobook references` |
| Unknown / unavailable ASIN | Fail closed, write nothing: `Audible has no public product <asin>` |
| `-L` | Refuse: `--listen does not apply to audiobooks: the book is already audio` |
| `-H`, or the audiobook among several URLs | Refuse, as for Spotify |
| Catalog reachable but `chapter_info` unavailable | File anyway with exactly one `warning:` line; dossier says "Chapter list unavailable" |

**Dry-run output** (target shape):

```text
[dry-run] ok would create Highlights-ready audiobook PDF
source: https://www.audible.com/pd/1250834384 (Audible audiobook)
title: Four Thousand Weeks — Time Management for Mortals (audible catalog)
author: Oliver Burkeman · narrator: Oliver Burkeman (read by the author)
published: 2021-08-10 · publisher: Macmillan Audio
length: 6 h 13 min · chapters: 17 (+2 parts, 3 front/back matter) · cover: yes
pdf: ~/bob/xlib/audiobooks/four_thousand_weeks.pdf
intake: would ingest into lib/audiobooks/… → ref/audiobooks/four_thousand_weeks.md
writes: none
```

**The dossier PDF ("liner notes").** Rendered through the same offline render path as
the Spotify episode dossier, and designed like an album's back cover:

- **Page 1 — Cover.** The 1215 px cover large and centered; title, subtitle; "Oliver
  Burkeman · *Read by the author*" (the phrase replaces the narrator line when narrator
  = author); a quiet facts row: 6 h 13 min · 2021 · Macmillan Audio · ★ 4.7
  (6,590 ratings); category chips (*Personal Success*, *Time Management*).
- **Page 2 — About this listen.** The publisher summary, HTML converted to clean prose
  (no "INSTANT BESTSELLER" shouting caps; keep the blurb quotes as pull quotes).
- **Page 3+ — Track list.** Part dividers as small-caps rules ("PART I · CHOOSING TO
  CHOOSE"); each chapter as a row: number, title, start time, length, and a hairline bar
  whose width is the chapter's share of the runtime, so long chapters are visible at a
  glance. Credits and the publisher's *Excerpt* are muted and set apart. A footer reads
  "Total 6:13:45 · ASIN 1250834384 · audible.com".

It is small (3–4 pages), useful on the commute as a map ("how long is chapter 9?"), and
it gives the Refs panel and Highlights a first-class row without pretending audio is a
document. The Highlights region stays available should you ever annotate the dossier.

**The note body** at birth:

```md
# Four Thousand Weeks

![[gtd#^ref-four-thousand-weeks]]

## Clips

<!-- audible:begin -->
<!-- audible:end -->

## Highlights

<!-- highlights:begin -->
<!-- highlights:end -->
```

**The Ref Card** (bob-plugins), painted from frontmatter and the `bob ref list` report:

```text
┌───────────────────────────────────────────────────────────────────────┐
│ 🎧  REF · Audiobook · GTD                                              │
│     Four Thousand Weeks                                               │
│     Time Management for Mortals                                       │
│     Oliver Burkeman · read by the author · audible.com ↗ · 2021       │
│     [PDF] [Audible ↗]                     6 h 13 min · 17 chapters     │
│     ▓▓▓▓▓▓▓▓▓▓▓░░░░░░░░░░░░░░░░░░░░░░░░░░░  Next                       │
│     ▲ chapter ribbon: one segment per chapter, sized by length         │
└───────────────────────────────────────────────────────────────────────┘
```

- Byline gains `narrator:` (collapsing to "read by the author" when equal).
- An **Audible ↗** access chip opens `https://www.audible.com/pd/<ASIN>` (on Android the
  Audible app may claim the link; on the Mac it opens the store page with *Listen now*).
  No position deep link exists, so none is faked.
- The **chapter ribbon** is a thin bar of segments proportional to chapter lengths. In
  Phase 1 it is a static map with clip ticks once clips exist; in Phase 2 it fills to
  the current position.
- Optional polish (display only): lane words read **Listening / Listened** for
  audiobooks instead of Reading / Read; JSON lane keys stay unchanged.

**A small search helper.** `bob audible search <WORDS>…` (read-only, no login, `-f
json`) prints candidates (ASIN, title, author, narrator, length, year, rating) and a
ready-to-run `bob ref create audible:<ASIN> -P <parent>` line. This is what agents (like
the productivity-book swarm) should have used instead of Amazon URLs, and it is how you
file a book from the Mac without the phone.

**Phone path.** Audible app → Share → Keep, add `@gtd` → `bob gkeep pull` files it,
or paste the link into the capture panel. **Unverified:** whether Audible's Android share
text is a bare URL or "prose + URL"; Keep's URL-only rule keeps prose+URL notes as tasks.
Test one share on the Pixel before relying on it; if it is prose + URL, the classifier
should accept Audible's exact share-text shape.

### 5.4 Phase 2 — `bob audible sync`

**Command group** (Integrations section; membership rule: "commands that talk to
Audible"; bare `bob audible` = read-only `status`):

```text
bob audible doctor      # config, auth, adapter, reachability, marketplace
bob audible login       # one-time, Bryan only: registers a device, stores tokens via token_store_command
bob audible logout      # deregisters the device and deletes the tokens
bob audible search …    # (Phase 1) public catalog search
bob audible status      # last sync, refs tracked, clips seen, errors
bob audible sync [-d|--dry-run] [-f|--format human|json] [REF]...
```

**Adapter.** `scripts/audible_adapter.py` run with `uv run --script`, pinned `audible`
0.13.x, speaking a small JSON protocol over stdin/stdout (the `gkeep_adapter.py`
pattern, including a `BOB_AUDIBLE_ADAPTER` fake for tests so tests never touch live
Audible). AGPL-3.0 stays in that separate, unvendored process; bob-cli remains MIT.
**Endpoints allow-list:** `library` (ASIN, `is_finished`, `percent_complete`),
`content/<asin>/metadata?response_groups=last_position_heard`, and the CDE sidecar. Never
`licenserequest`, download, or activation-bytes calls.

**Scope per run.** Only audiobook references with an open reading task, or closed within
the last 30 days (so late clips still land). One library call plus one sidecar and one
position call per tracked book; hourly from `bob tick` on the host that already runs
`bob gkeep pull`, plus on demand.

**The `## Clips` region.** Bob owns it; sync rewrites it idempotently. Records are
grouped like Highlights: declared sections first, then *Other clips* by chapter, each
clip with a stable `^a-<12 hex>` block ID:

```md
## Clips

<!-- audible:begin -->

### Bob ideas

> [!summary|section] @bob · 2 clips · Ch 2, Ch 5
> Ideas worth stealing for bob's lanes.

^s-bob-ideas

#### 2 · The Efficiency Trap

> [!clip|0:52:41] 🎧 0:52:41 · 39 s
> Getting faster at clearing tasks only pulls more in. Lane caps as hard gates?

^a-3f9c1e20b7d4

### Other clips

#### Introduction: In the Long Run, We're All Dead

> [!clip|0:07:12] 🔖 0:07:12

^a-9e01b2c4d5f6

<!-- audible:end -->
```

- **Placement.** A clip's chapter is derived from its `startPosition` against the birth
  snapshot's chapter offsets (position minus `brandIntroDurationMs` if the offsets prove
  to need it; verify against a real clip).
- **Kinds.** Clip with note → `[!clip]` callout with the note as body; bare bookmark →
  one compact 🔖 line; a note and a clip at the same start position merge into one
  annotation (the `ncli` merge rule).
- **IDs.** Prefer an Audible record id if the sidecar provides one; otherwise hash
  (ASIN, `creationTime`, `startPosition`), with a re-match on `creationTime` alone when
  you re-trim a clip, so edits update in place.
- **Grammar reuse.** Section declarations, positional tags, and `#task` lines are parsed
  by the same code as Highlights comments; follow-up tasks land in the reading task's
  parent with a `🔖` link to `[[ref/audiobooks/<stem>#^a-…]]`, honouring
  `highlights.annotation_task_relation`. One idempotency hash per task line, as today.
- **Deletion.** A clip deleted in Audible moves to a folded *Removed clips* group (never
  vanishes), so task backlinks stay valid. Same as *Removed highlights*.
- **Quotes.** Audible gives positions, not words. If you want a verbatim quote, dictate
  it into the note. Bob never transcribes audio (§8).

**Progress overlay.** Sync writes one bob-owned, vault-synced file
(`.bob/audible/progress.json`: ASIN → position, chapter index, percent, finished,
synced_at), committed only when something changed. `bob ref list/show` expose a
`listening` object; the card's ribbon fills to the position and the foot reads "Ch 5 ·
The Watermelon Problem · 2:24 of 6:13 · 39% · synced 08:10". When Audible reports finished while the reading
task is still open, `bob ref list` adds an `audible_finished_task_open` diagnostic and
the card shows a quiet "Finished in Audible" stamp. **You** close the task, with your
normal gesture.

### 5.5 The listening ritual (the intuitive part)

1. **File it once.** `bob ref create audible:1250834384 -P gtd` (or share → Keep
   `@gtd`). Press `[*]`/`[/]` as usual; it now appears in the Reading Board as 🎧.
2. **While listening:** something lands → tap **Clip** → *Add note* → dictate. Three
   optional endings: `#task Try a hard 3-slot active list in bob` (follow-up task),
   `@bob` (group into *Bob ideas*), or nothing. Tap the bookmark for "come back here".
   One note per book at 0:00 can declare sections, e.g. `# Bob ideas @bob`.
3. **Later, at the desk:** the reference note already holds your clips by chapter, your
   follow-up tasks are in GTD's `## Tasks`, and the card shows where you are. Write your
   own synthesis under `## Notes`.
4. **Finish:** close the reading task. The card says *Listened*.

No new app, no transcription step, and no second capture habit.

### 5.6 Phase 3 (optional; revisit after the first book)

`bob audible library` — owned titles against the vault (filed / unfiled / finished in
Audible / zorg-legacy match by title), offering `bob ref create audible:<ASIN>` for
unfiled ones. It would retire the `file:: AUDIBLE` legacy records and give the
"Cancel Audible?" check real numbers (credits used vs. books finished). Useful, not
urgent.

## 6. Alternatives considered

| Option | Verdict | Reason |
| --- | --- | --- |
| A. Do nothing; let the web-article engine clip Audible pages | **Reject** | Dry run: Blog kind, wrong date, no author/narrator/cover/chapters. |
| B. Hand-written note template, no code | Stopgap only | No identity, chapters, or card; solves neither gap. |
| C. Phase 1 only (catalog route + card) | **Minimum** | Fixes creation; listening notes still stranded in Audible. |
| D. Phase 1 + Phase 2 clip sync | **Recommend** | Closes both gaps; Phase 2 reuses Highlights grammar and the gkeep adapter pattern. |
| E. Download audio, decrypt (activation bytes / AAXC voucher), Whisper-transcribe clips for verbatim quotes | **Reject** | Breaking Audible's DRM is circumvention under 17 U.S.C. §1201 and violates Audible's terms; it also adds a heavy media pipeline for words you can dictate. (Your 2025 "jailbreak audible?" idea lands here.) |
| F. Capture listening notes through Keep/voice instead of Audible clips | Reject as primary | Loses position and chapter; forces an app switch mid-listen. |
| G. `books` kind + `format: audiobook` facet instead of an `audiobooks` kind | Credible alternative | More "correct" ontology; costs per-format icon logic in the card and board, and the board groups by kind. I prefer the kind because "what am I listening to?" is its own queue. |
| H. Use an existing exporter (`ncli`) | Reject | Unmaintained since 2024-12-24; `audible`/`audible-cli` are maintained (Oct/Sep 2026) and fit bob's adapter pattern. |
| I. Auto-mark read when Audible says finished | Reject | Lanes are consent-based in Bob; show the signal, don't act on it. |
| J. Log listening minutes into the Pomodoro ledger | Reject | Commute listening is not work; off-clock rows exist for deliberate sessions, and `bob ref today` still works if you want one. |

## 7. Risks and mitigations

| Risk | Mitigation |
| --- | --- |
| Public catalog endpoints change or start requiring auth | Fail closed at create with a precise message; `-T/-A/-p` overrides remain; the birth snapshot means existing refs never depend on the network. |
| `chapter_info` unavailable for some titles | File with one warning; dossier and ribbon degrade to "no chapter map". |
| Sidecar endpoint breaks (undocumented) | Sync fails open: note untouched, `bob audible doctor` and `status` explain; clips stay safe in Audible. Fake adapter tests pin bob's side. |
| Account risk from device registration | Read-only allow-list; hourly at most, tracked books only; `logout` deregisters; Bryan runs `login` himself (as with `bob gkeep login`). |
| AGPL dependency | Separate `uv run --script` process, unvendored; bob-cli stays MIT; personal use. |
| Clip IDs churn when re-trimmed | Prefer Audible's record id; fall back to `creationTime` re-match; removed clips stay folded so links never dangle. |
| Over-building before listening | Phase 1 is small; Phase 2 can land after you start; Phase 3 waits for evidence. |

## 8. Governing decisions

- `decisions:references-are-ingested-at-birth` — the audiobook route files PDF, note, and
  reading task inline under the same locks; nothing new.
- `decisions:reference-parent-is-projected-eagerly` — the reading task owns `parent:`;
  sync never writes `parent:`.
- `decisions:reference-sources-are-preserved-write-once` — the dossier source and the
  catalog/chapter snapshot are write-once.
- `decisions:reference-ids-follow-file-stems` — stem from the title (`four_thousand_weeks`).
- `decisions:mac-capture-is-a-thin-client` — the Refs panel and capture panel only show
  what `bob ref list/show` report (including `listening`).
- `decisions:open-pdf-writes-are-coordinated` — unchanged; sync writes notes, never PDFs.
- `decisions:off-clock-follows-tag-then-note-default` — why listening time stays out of
  the ledger unless you link it deliberately.

## 9. Open questions for Bryan

1. **Kind:** `audiobooks` (recommended) or `books` with a format facet?
2. **Lane words:** should audiobooks read *Listening / Listened* on the card and board?
3. **Sync cadence:** hourly automatic on the tick host, or manual until you trust it?
4. **Reading parent for *Four Thousand Weeks*:** `gtd` (where the find-a-book task
   lives) seems right.
5. **Pixel share test:** please share one title from the Audible app into Keep so the
   implementer can see the exact share text.

## 10. Recommended solution

1. **Today:** start *Four Thousand Weeks*. Clip + note anything worth keeping; use
   `#task …` and a trailing `@bob` (or any section tag) in the notes. Don't run the
   Amazon `-L` commands from the productivity report.
2. **Phase 1 (bob-cli + bob-plugins, no Audible login):** an Audible audiobook route in
   `bob ref create` / capture / Keep (`audible.com/pd/<ASIN>`, `audible:<ASIN>`,
   verified Amazon ASINs only), `audible:<ASIN>` identity, `ref_type: audiobooks`, the
   liner-notes dossier PDF with cover and chapter track list, the write-once catalog
   snapshot, `bob audible search`, and the 🎧 Ref Card with narrator byline, Audible chip,
   runtime, and chapter ribbon. Then file the book with
   `bob ref create audible:1250834384 -P gtd`.
3. **Phase 2 (opt-in, read-only):** `bob audible login|logout|doctor|status|sync` over a
   pinned `audible` adapter; a bob-owned `## Clips` region grouped by section and
   chapter with stable `^a-` IDs, the Highlights section/`#task` grammar, Removed-clip
   folding, and a progress overlay that paints the ribbon and flags "finished in
   Audible" without touching the task. This backfills everything you clipped in step 1.
4. **Never:** audio download/decryption, transcription, auto-closing, listening-time
   ledger, Amazon-URL guessing.
5. **Revisit after the book:** Phase 3 library reconciliation, only if the first listen
   proved the loop.

## Sources

**Vault and bob (local evidence)**

- `~/bob/bob.md#^audible-ref`, `~/bob/gtd.md#^find-new-productivity-book`
- `~/bob/books.md`, `~/bob/book_ideas.md`, `~/bob/ideas.md` (`^z-250903-0n`),
  `~/bob/subscriptions/audible.md`, `~/bob/phone.md`, `~/bob/ref/zorg/books/`,
  `~/bob/ref/podcasts/`, `~/bob/lit/feel_good_productivity.md`
- bob-cli `docs/ref.md` (reading state, identity, URL routing), `docs/highlights-create.md`
  (targets, Spotify episode dossier), `docs/highlights-ref-sync.md` (sections, annotation
  tasks, listen companions), `docs/gkeep.md` (adapter pattern, URL-only notes),
  `docs/reference/plugins/ref-card.md`, `src/native/highlights_ref/spotify.rs`
- bob-plugins `plugins/bob-ledger-tools/src/240v-plugin-ref-card-vocabulary.js`
- Live dry runs on 2026-12-08: `bob capture --dry-run '<audible URL>'`,
  `bob ref create '<audible URL>' -d -P gtd`
- Research: `research:202612/next_productivity_book/next_productivity_book__final.md`

**External**

- Audible catalog and content-metadata endpoints, probed directly on 2026-12-08:
  `api.audible.com/1.0/catalog/products/1250834384`, `/1.0/catalog/products?keywords=…`,
  `/1.0/content/1250834384/metadata?response_groups=chapter_info`
- [mkb79/audible-cli](https://github.com/mkb79/audible-cli) (read from a local checkout:
  `src/audible_cli/models.py` `get_annotations`, `tests/test_cde_retry.py`,
  `cmd_library.py`; release 0.6.0, 2026-09-01)
- [audible on PyPI](https://pypi.org/project/audible/) (0.13.1, 2026-10-24,
  AGPL-3.0-only) and [audible-cli on PyPI](https://pypi.org/project/audible-cli/)
- [stevenwjy/ncli](https://github.com/stevenwjy/ncli) (sidecar record shape; last commit
  2024-12-24)
- [Readwise: add highlights from Audible](https://docs.readwise.io/readwise/docs/importing-highlights/other-sources#add-highlights-from-audible)
- [Audible newsroom: clips and notes redesign (2025-10-27)](https://origin-www.audible.com.br/about/newsroom/these-features-transform-how-customers-discover-and-engage-with-new-listens)
- [Audible help: manage clips & notes](https://help.audible.com/s/article/manage-clips-bookmarks)
- [audible.readthedocs.io external API notes](https://audible.readthedocs.io/en/latest/misc/external_api.html)
  (community documentation of `/1.0/catalog/products/{asin}`)
