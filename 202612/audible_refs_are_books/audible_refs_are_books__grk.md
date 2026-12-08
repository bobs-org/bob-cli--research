# Audible refs are books

Independent research by **grk** · 2026-12-08

No vault, application, or plugin files were changed. No peer reports or peer findings from this swarm were consulted.

## Recommendation in brief

File *Four Thousand Weeks* as an ordinary modern **book**. Keep the audio in Audible. Give Bob a quiet catalog PDF, a `books` reference note, and one reading task under `gtd`. That is the whole first listen.

Special Audible support is necessary in exactly one product sense: an `audible.com/pd/…` paste must not become a blog clip. Everything else people reach for — library sync, DRM audio, clip import, progress percent, an `audiobooks` type, chapter tasks, timestamp grammar — is a trap. Spotify already proved the shape that works: Bob owns a dossier PDF and a reading task; the commercial app owns the bytes (`audio: none`; `%l` ignored).

Start listening **today** with tools that already exist. Grow a small URL route and a Listen chip that opens `source_url` when there is no local file. Do that work after the book is filed, so the first listen does not wait on a release train.

## Question

How should Bob support Audible books so the first listen in a while — Oliver Burkeman's *Four Thousand Weeks*, bought with a credit — is easy, intuitive, useful, and beautiful? The live vault task is `bob.md#^audible-ref` ("Add excellent support for Audible ref notes!") with a subtask to add "Four Thousand Miles". Is special Audible support even necessary? Which features, if any, should Bob grow? Is the plan a good idea?

## Method

1. Read the live vault objects: `bob.md#^audible-ref`, `gtd.md#^find-new-productivity-book`, `books.md`, `book_ideas.md`, `ideas.md#^z-250903-0n`, `subscriptions/audible.md`, and the existing `ref_type: books` inventory.
2. Read the reference-library contract and the Spotify analog: `docs/concepts/reference-library.md`, `docs/highlights-create.md` (targets, Listen, podcast dossier), `docs/ref.md`, `docs/guides/save-link-to-reading-queue.md`, `docs/reference/plugins/ref-card.md`, `src/native/url_routing/intent.rs`.
3. Read governing decisions (`decisions:references-are-ingested-at-birth`, `decisions:reference-sources-are-preserved-write-once`, `decisions:reference-ids-follow-file-stems`, `decisions:reference-parent-is-projected-eagerly`, `decisions:mac-capture-is-a-thin-client`) and glossary terms (Reference Note, Reference Task, Ref Card, Capture, Task Type, Note Bullet, Pomodoro).
4. Fetch the US Audible product page for *Four Thousand Weeks* (`https://www.audible.com/pd/1250834384`) and compare it with the Spotify dossier already in the vault.
5. Consult unrelated prior research on companion audio (`research:202610/highlights_listen_intake/highlights_listen_intake__final.md`) and the live recommendation that this credit was bought to honor (`research:202612/next_productivity_book/next_productivity_book.md`).

## Critique of the plan

The instinct behind `^audible-ref` is right: a bought audiobook that never becomes a library object will vanish, the way *The Compound Effect* and *The Way of the Superior Man* already did (`book_ideas.md` notes "I just downloaded this book on Audible!" with no `ref/` row). *The War of Art* even has a bank line for its Audible edition (`2025/20250326_habit.md`) while its vault object is still a zorg-era PDF ref. Audible purchases happen. Filing does not.

The written plan is the wrong size.

"Add excellent support for Audible ref notes" invites a platform: a player, a library sync, clip import, progress, a new type. Bob is a PDF-centric library with a reading task (`glossary:Reference Note`, `glossary:Reference Task`). Audible is a DRM store. Crossing those without a public API produces unofficial extractors, ToS risk, and a second workflow. Bryan already recorded the temptation (`ideas.md#^z-250903-0n`: "Jailbreak audible books somehow?"). Bob should not grow in that direction.

The subtask title is also wrong. The credit bought **Four Thousand Weeks** (Burkeman, 2021), the book the productivity-book swarm ranked first. "Miles" is a slip. Filing the wrong title would mint a stem and a `^ref-…` block ID that rename can move but should never have to.

A better plan is smaller and stricter: treat the title as a book, keep audio in Audible, and add only the routing that stops a product URL from becoming a blog. That is the Spotify lesson already in production.

## What already exists

Bob already has a complete reading loop for anything that can be a PDF plus a task.

| Piece | Contract | Consequence for Audible |
| --- | --- | --- |
| Source / note / task stay distinct | `docs/concepts/reference-library.md` | The audio file is not the source Bob needs. The catalog object is. |
| Ingest at birth | `decisions:references-are-ingested-at-birth` | `bob ref create` files the note on the creating host. |
| URL dedupe, stem id, stable `^ref-…` | `decisions:reference-ids-follow-file-stems` | Identity is the title stem plus `source_url`, never an Audible SKU as the filename. |
| Parent follows the reading task | `decisions:reference-parent-is-projected-eagerly` | File under `gtd`, the area the book serves. |
| Write-once source store | `decisions:reference-sources-are-preserved-write-once` | Catalog Markdown is preserved exactly; the PDF is the reading surface. |
| Capture is one grammar | `glossary:Capture`, `decisions:mac-capture-is-a-thin-client` | Paste a URL, or file notes onto an existing `^ref-…` with `@gtd:ref-four-thousand-weeks` plus child bullets (`docs/capture.md`). |
| Listening of *Bob-owned* text | `-L` / `%l` → `sase listen render` → local `audio:` MP3 | That path narrates articles and papers. It is the wrong tool for a commercial audiobook. |
| Spotify episodes | Dossier PDF, `ref_type: podcasts`, `audio: none`, `%l` ignored | This is the working analog. |
| Reading is a type | `plan.reading_type` default `READ` | A listening session is a READ Pomodoro. Do not add LISTEN. |
| Ref Card | PDF chip opens Highlights; Listen chip opens `audio:` | Listen currently does nothing for Spotify or Audible, because neither has a local file. |
| `bob ref today` | Links the v2 reading task under today's Pomodoro | Already the "read this now" gesture. |

URL routing today has four hints: Arxiv, Pdf, Article, Podcast (`src/native/url_routing/intent.rs`). Anything else, including `audible.com/pd/1250834384`, is an **article**, default `-t blogs`. A paste of the product URL would clip a marketing page into `ref/blogs/`.

Markdown create defaults to `-t chat`. There is **no** `ref/books/` directory. `bob ref list -t books -R all` returns eleven notes, every one `LEGACY` under `ref/zorg/`. *Four Thousand Weeks* would be the first modern book in the PDF library. Design it as book intake, with Audible as one URL family.

## Why a product-page clip is the failure mode

The US product page (`https://www.audible.com/pd/1250834384`) is a storefront: cart-capacity errors, membership offers, "Listeners also enjoyed", related titles, social share chrome, then the useful facts (title, subtitle, author, narrator, Macmillan Audio blurb). Clipping that page with the web-article engine would produce an ugly, ad-heavy PDF that Highlights would treat as the work. That is the opposite of beautiful, and it would train the wrong highlighting habit: marking a blurb as if it were the book.

Spotify already refused that path. An episode becomes a dossier printed from public metadata — title, show, duration, cover, show notes — with `audio: none` in the create report (`docs/highlights-create.md`). The player stays Spotify. Bob's object is something you are willing to look at.

A book catalog card is the same object with different fields.

## Which Audible capabilities should Bob grow?

**Reader question:** Which Audible capabilities should Bob grow?

**Answer:** Keep DRM audio and in-app clips out of Bob. File the title as a book and add product-URL intake so a paste does not become a blog clip.

![Decision tree: keep audio in Audible, skip clip import, file as a book and add URL intake](audible_refs_are_books__grk_assets/what_to_build.png)

**Caption.** Need the file? Keep it in Audible. Want clip import? Skip it. The work that remains is filing the title as a book and teaching URL intake to stop a product page from becoming a blog.

Rendered size: 573.781 × 586 px; fit scale: 100.0%. Mermaid CLI 12.0.0.

```mermaid
---
title: "Which Audible capabilities should Bob grow?"
accTitle: "Audible support decisions"
accDescr: "Keep DRM audio and in-app clips out of Bob. File the title as a book and add product-URL intake so a paste does not become a blog clip."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 12
    wrappingWidth: 170
---
flowchart TD
  Q1{{"`**Need the audio file?**`"}}
  Q2{{"`**Import Audible clips?**`"}}
  KEEP["`**Keep audio in Audible**`"]
  SKIP["`**Skip clip import**`"]
  BUILD["`**File as a book**<br/>Add URL intake`"]
  Q1 -->|Yes| KEEP
  Q1 -->|No| Q2
  Q2 -->|Yes| SKIP
  Q2 -->|No| BUILD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2 decision
  class KEEP,SKIP risk
  class BUILD outcome
```

## Features I am confident Bob should add

Only these. Each one has a live analog or a live bug.

### 1. File Audible titles as `ref_type: books`

One work, one reference note, one reading task. The medium is a byline fact (Audiobook · narrated by the author · 6 h 13 min), not a type. A new `audiobooks` directory would split *Four Thousand Weeks* from a later hardcover or Kindle of the same work, and it would leave `ref/books/` empty forever. Zorg already used `ref_type: books` for *Outlive*, *War of Art*, *A System for Writing*. Keep that word.

### 2. A catalog-card PDF, never a storefront clip

Bob's library is PDF-centric: scan, Highlights, Ref Card PDF chip, ingest-at-birth all assume a stamped PDF (`decisions:references-are-ingested-at-birth`). The PDF for an Audible book is a **catalog card**: cover, title, subtitle, author, narrator, publisher, date, runtime, canonical URL, short blurb, optional public contents. Quiet page, wide margins, no ads, no "Buy with 1 credit", no related titles.

That card is a cousin of the Spotify dossier already on disk (`ref/podcasts/trump_voters_explain_why_they_like_democrats_now.md` plus its write-once `source.md`: title, show, duration, URL, show notes). It is also the object you are willing to open in Highlights. Highlighting the blurb as if it were the book is a trap; the card exists so Return has somewhere to go and so the library stays uniform.

Phase 0 can author this card as Markdown and pass `-t books`. Pandoc already renders Markdown ragged-right (`docs/highlights-create.md`). Default type for Markdown is `chat`, so **`-t books` is mandatory** or the first modern book lands in `ref/chat/`.

### 3. Audible product-URL intake

Detect `audible.com/pd/…` and `audible.co.uk/pd/…` (slug optional; the trailing product id is the identity). Classify them as books, default `-t books`. Never `RouteHint::Article`.

Canonical `source_url` is storefront-specific, query-stripped:

- US: `https://www.audible.com/pd/1250834384`
- UK Vintage edition (`B092336LZY`, 5 h 54 min) is a **different product**. Bryan's subscription is US (`subscriptions/audible.md`, $17.05/month). File the US Macmillan edition he bought.

Title-first stem: `four_thousand_weeks`. Do not name the file `1250834384`. URL identity is for dedupe; the stem is for humans (`decisions:reference-ids-follow-file-stems`). Amazon `/dp/` pages stay out of v1: they mix hardcover, Kindle, kitchen gadgets.

Fetch public metadata the way Spotify does (page / JSON-LD / og tags), render the catalog card, fail closed if the title is missing. A thin fetch must **refuse**, not fall through to the article clipper. A refused paste can still be filed from authored Markdown.

`%l` on an Audible URL is ignored with a Spotify-shaped hint:

`Audible titles are already audio · %l ignored · to bind your own audio run: bob ref create <url> --audio FILE`

Companion TTS of a catalog card would charge Gemini tokens to narrate a blurb Bryan is about to hear the author read.

### 4. Listen chip opens `source_url` when there is no local `audio:`

Today the chip "opens a declared companion `audio:` file through Obsidian" (`docs/reference/plugins/ref-card.md`). Spotify and Audible therefore have a PDF chip and no Listen chip. Generalize:

1. Local `audio:` → open the file (unchanged).
2. Else an audio-primary `source_url` (Audible product, Spotify episode) → open that URL.
3. Else hide Listen.

This is the beautiful gesture: PDF is the catalog object, Listen is the player. One chip, one job. It repairs Spotify at the same time. Neither action builds a shell command from frontmatter (keep that rule). Mac Capture stays a thin client (`decisions:mac-capture-is-a-thin-client`); the chip is presentation.

### 5. Listening is reading

`plan.reading_type` already types reading tasks `READ`. `bob ref today four_thousand_weeks` already puts the task under today's Pomodoro. Capture already files fleeting notes onto an existing task:

```text
@gtd:ref-four-thousand-weeks
- 1:12 — the day will never arrive when you have everything under control
- finitude is the design constraint, not a morale problem
```

Process those later onto the reference note as literature notes, the way *War of Art* and *A System for Writing* already work. Timestamp prefixes are a **convention**, not a capture sigil. Do not grow `%l`-style grammar for `1:12` until a real week of listening proves the convention is painful.

## Where the book lives while Bryan listens

**Reader question:** Where does an Audible book live while Bryan listens?

**Answer:** Audible keeps the audio and the playhead. Bob owns a catalog PDF, a books reference note, and a reading task that joins Today under a READ Pomodoro.

![Audible keeps audio; Bob owns catalog PDF, reference note, and reading task](audible_refs_are_books__grk_assets/listening_loop.png)

**Caption.** Listen opens the Audible app. Product URL intake stamps a catalog PDF that the scan files as a books note with one reading task. `bob ref today` and capture notes both talk to that task.

Rendered size: 819.133 × 788 px; fit scale: 79.7%. Mermaid CLI 12.0.0.

```mermaid
---
title: "Where does an Audible book live while Bryan listens?"
accTitle: "Audible book objects in Bob"
accDescr: "Audible keeps the audio. Bob owns a catalog PDF, a books reference note, and a reading task that joins Today under a READ pomodoro."
config:
  flowchart:
    rankSpacing: 10
    nodeSpacing: 12
    wrappingWidth: 180
---
flowchart TB
  subgraph APP["Audible app"]
    AUDIO["`**Audio and position**`"]
  end
  subgraph LIB["Bob library"]
    PDF["`**Catalog PDF**`"]
    NOTE["`**Reference note**`"]
    TASK["`**Reading task**`"]
    PDF -->|"scan files"| NOTE
    NOTE -->|"embed"| TASK
    TASK -->|"projects parent"| NOTE
  end
  URL["`**Product URL**`"] ==> PDF
  CHIP["`**Listen chip**`"] -.-> AUDIO
  TODAY["`**bob ref today**`"] -->|"READ pomodoro"| TASK
  CAP["`**Capture notes**`"] -->|"fleeting bullets"| TASK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class URL,CHIP,TODAY,CAP focus
  class PDF,NOTE,TASK outcome
  class AUDIO muted
  style APP fill:none,stroke:#6B7280
  style LIB fill:none,stroke:#2E7D4F
```

## The first book

| Field | Value |
| --- | --- |
| Title | *Four Thousand Weeks: Time Management for Mortals* |
| Author / narrator | Oliver Burkeman (author-narrated) |
| US product | `https://www.audible.com/pd/1250834384` (slug form also works) |
| Publisher | Macmillan Audio, from Farrar, Straus and Giroux |
| Runtime | ~6 h 13 min (US); UK Vintage is 5 h 54 min — do not file that SKU |
| Stem / id | `four_thousand_weeks` |
| Reading task | `^ref-four-thousand-weeks` in `gtd.md` |
| Parent | `gtd` (area under `root`, `task_type: PLAN`; reading type still `READ`) |
| Not the parent | `books.md` (zorg hub, `parent: [[ref]]`, not a task residence) |

`gtd.md#^find-new-productivity-book` inspired the purchase. Residence follows the reading task (`decisions:reference-parent-is-projected-eagerly`), so the book lives where the work lives.

Catalog-card Markdown (phase 0 specimen; cover image optional):

```markdown
# Four Thousand Weeks

## Time Management for Mortals

Oliver Burkeman · narrated by the author

Audiobook · Macmillan Audio · 10 August 2021 · 6 h 13 min

<https://www.audible.com/pd/1250834384>

## About

The average human lifespan is absurdly, insultingly brief. Assuming you
live to be eighty, you have just over four thousand weeks.

Rejecting the futile modern fixation on getting everything done,
*Four Thousand Weeks* is a guide to constructing a meaningful life by
embracing finitude.
```

Then:

```bash
bob ref create four_thousand_weeks.md -t books -T "Four Thousand Weeks" \
  -A "Oliver Burkeman" -N four_thousand_weeks -P gtd
```

Set `source_url` in the Ref Card's Source row if create does not take it from the Markdown link. Then `bob ref today four_thousand_weeks`, open Audible, listen.

## Beautiful, defined

Beautiful here is subtraction.

- **One object in Bob, one object in Audible.** The Ref Card already knows how to look like a book. Give it a Listen chip that actually plays.
- **The PDF is a card, not a scrape.** Cover, title, byline, runtime, one paragraph. White space. No storefront chrome. Spotify dossiers already aim at this; match them.
- **The notes look like Bob notes.** Fleeting bullets wear the dot under the reading task (`glossary:Note Bullet`, `decisions:task-block-anatomy`). Literature notes land on the ref note later. No fake transcript, no imported clip dump.
- **Today is the ledger.** A READ Pomodoro plus `bob ref today` is the listening session. Progress in Bob is the checkbox (`[/]` while in progress, `[x]` when finished). Playhead stays in Audible.
- **Identity is a title.** `four_thousand_weeks`, not a SKU. The URL is on the byline as the host chip.

## Requirement adjustments

Call-outs. These change the written task.

1. **Rename the subtask.** "Four Thousand Miles" → "Four Thousand Weeks". The credit bought Burkeman 2021. Filing the typo would mint the wrong stem and `^ref-…` id.
2. **Do not block the first listen on product work.** Phase 0 is vault work with `bob ref create` Markdown `-t books`. The first listen can happen this week. URL routing rides the daily train later.
3. **Shrink `^audible-ref`.** Replace "excellent support for Audible ref notes" with two outcomes: (a) file this book, (b) product-URL intake plus Listen-opens-`source_url`. Drop "Audible platform" language.
4. **No `audiobooks` type.** Medium is provenance. Type is `books`.
5. **No DRM, jailbreak, or unofficial library APIs.** Out of scope even as a "local only" option. The `ideas.md` BookPlayer/jailbreak note is a rejected alternative, not a backlog item.
6. **No clip import, no progress sync.** Audible clips stay in Audible. A quote that matters is typed as a note. Percent-complete in the store is not a Bob field; annotation counts on the Ref Card are Highlights scans, "never reading progress".
7. **Parent is `gtd`, not `books.md`.** `books.md` is a zorg catalog hub. Task residence is an area or project.
8. **Listening is reading.** No LISTEN type, no extra Pomodoro name component required. `READ` is the type.
9. **Catalog PDF is not the work.** Do not highlight it as if it were the book. Literature notes are typed or processed, not scraped from a blurb.
10. **Refuse `%l`.** Same policy as Spotify. Do not narrate the catalog card.
11. **US storefront only for this title.** Canonical URL `https://www.audible.com/pd/1250834384`. Do not also file the UK Vintage SKU.
12. **Generalize Listen for audio-primary `source_url`.** Ship it as a Ref Card / library rule that also helps Spotify, not as an Audible-only exception.

## What not to build (and why)

| Tempting feature | Why it looks useful | Why it loses |
| --- | --- | --- |
| Audible library sync | "Show everything I own" | No public API; unofficial clients; identity is SKU/ASIN/storefront soup; Bob's library is opted-in filing |
| Download / jailbreak / BookPlayer | Offline, highlightable audio | DRM, ToS, and a second player Bob would then have to support |
| Clip / bookmark import | "My quotes, automatically" | No export contract; timestamps in Audible do not join Bob's note anatomy; typing the quote is the literature-note step |
| Progress / WhisperSync | One playhead across devices | Audible already syncs playhead across its own apps; Kindle highlights are a later *Kindle* import, not an Audible feature |
| `audiobooks` type | Feels specific | Splits one work across types; empty `ref/books/` stays empty |
| Chapter tasks | *Outlive* zorg had chapter rows | One reading task per work; chapters belong in literature notes |
| Timestamp capture sigil | Feels precise | Convention (`1:12 — …`) is enough; new `%` grammar costs a Mac-thin-client round trip |
| Article-clip the product page | Zero new code | The page is a storefront; the PDF would be ads |

## Phased solution

### Phase 0 — this week, no bob-cli change

1. Author the catalog card Markdown above.
2. `bob ref create … -t books -N four_thousand_weeks -P gtd`.
3. Set `source_url` to `https://www.audible.com/pd/1250834384`.
4. `bob ref today four_thousand_weeks`.
5. Listen in Audible. Capture fleeting notes onto `@gtd:ref-four-thousand-weeks`.
6. Fix the subtask title to *Four Thousand Weeks*.

This already makes the first listen easy and useful. Beauty here is the card and the Ref Card, not new chrome.

### Phase 1 — small product change, after the book is filed

1. `RouteHint` member (or equivalent) for Audible `/pd/` URLs; default `-t books`.
2. Dossier builder from public metadata; fail closed when thin; write-once source store; ingest at birth.
3. `%l` ignored with the Spotify-shaped hint.
4. Ref Card Listen chip: local `audio:`, else audio-primary `source_url`.
5. Docs: save-link guide, highlights-create targets table, capture `%l` note, ref-card Listen sentence. CLI help stays sorted; new flags get short aliases (`cli_rules.md`). No `bob capture` subcommand.

Mac Capture decodes whatever bob already returns. No Swift grammar.

### Phase 2 — only if phase 0 listening hurts

- Kindle/WhisperSync as **Kindle** highlight import, if Bryan also owns the ebook.
- Amazon book-product URLs as a second catalog-card family (only after a rule that does not ingest toasters).
- Timestamp convention written into a short guide if the notes actually use `h:mm`.

Do not schedule phase 2 now.

## Recommended solution

Take a different approach from "excellent Audible support".

Bob should not become an Audible client. Bob should become able to **file a book whose source is Audible**, the way it already files a podcast whose source is Spotify.

For the live credit:

1. File *Four Thousand Weeks* now as `ref/books/four_thousand_weeks.md`, parent `gtd`, `source_url` the US product page, catalog PDF authored from Markdown.
2. Listen in Audible. Use `bob ref today` and capture notes onto the reading task. Treat listening as `READ`.
3. Afterwards, add Audible `/pd/` URL intake (books, not blogs) and a Listen chip that opens `source_url` when there is no local file. Refuse `%l`. Fail closed rather than clip the storefront.

That is the design I would implement: intuitive (paste a book URL, get a book), reliable (no DRM, fail closed, identity is the title), and beautiful (a quiet catalog card, a Ref Card whose Listen chip finally means listen).
