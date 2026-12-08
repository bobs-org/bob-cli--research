# Audible ref notes — research (`audible-ref`)

Researcher: mus · 2026-12-08 · task `bob.md#^audible-ref`

> Vague plan under review: "Add excellent support for Audible ref notes!"
> with subtask "Add 'Four Thousand Miles' ref note (bought Audible book
> with credit)! Inspired by `gtd.md#^find-new-productivity-book`."

## 0. Terminology correction (load-bearing)

There is **no book "Four Thousand Miles" on Audible**. Web search returns
only unrelated titles (1875 travelogue, fiction blurbs). Everything in the
vault points at **_Four Thousand Weeks: Time Management for Mortals_ —
Oliver Burkeman (2021), author-narrated, ~5h 54m**:

- `.bob/ref-sources/chat/next_productivity_book--05c67c0f046f/source.md`
  ranks *Four Thousand Weeks* #1 and is the deliverable of the live GTD
  task `gtd.md#^find-new-productivity-book` that the subtask cites.
- Audible/Amazon metadata corroborates: author **and** narrator Oliver
  Burkeman, Macmillan Audio (US ASIN `B08XZY5ZF7`) / Penguin Audio (UK ASIN
  `B092336LZY`), 5h 53–54m depending on store.
- `bob ref find https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/B08XZY5ZF7`
  today returns `NOT FOUND` (verified this session) — i.e. the library has
  no Audible route yet, which is exactly the gap under review.

**Adjustment A1:** retitle the subtask to *Four Thousand Weeks* (or confirm
Bryan meant a different book). Every recommendation below assumes Burkeman's
*Weeks*. If Bryan truly means another title, only the metadata values change,
not the design.

## 1. How Bob refs work today (the constraints any design must fit)

Bob's reference library is **PDF/Highlights-centric**. Verified against
`docs/ref.md`, `docs/highlights-ref-sync.md`,
`docs/concepts/reference-library.md`, `bob ref create --help`, and a live
`bob ref list` (38 open / 1479 in library):

- **Indexing:** only `ref/**/*.md` notes are indexed (`docs/ref.md`
  "Coverage"). Legacy zorg book records (`books.md`, `done_books.md`,
  `maybe_book.md`, `book_ideas.md` with `file:: AUDIBLE` markers) are **not**
  indexed until `bob ref migrate-zorg --write` copies them to `ref/zorg/`.
  Absence from `bob ref list` is never proof of not having read something.
- **Reading state is derived, never stored** (`docs/ref.md` "Reading
  state"): a modern v2 `#task #ref … ^ref-<slug>` reading task in the
  parent area/project/inbox note, mapped `[ ]`→ready, `[*]`→next,
  `[/]`→wip, `[x]`→read, `[-]`→abandoned. No usable tracker ⇒ frontmatter
  `status`. Legacy `status:: BOOK` notes stay `unknown` unless they carry
  chapter statuses.
- **Parent is projected eagerly** (`decisions:reference-parent-is-projected-eagerly`):
  the note's `parent: "[[…]]"` follows wherever the reading task lives;
  side changes go through `bob ref reparent`. Renames preserve reference +
  task identity (`decisions:reference-renames-keep-identity`,
  `decisions:reference-ids-follow-file-stems`); sources are write-once
  (`decisions:reference-sources-are-preserved-write-once`); the creating
  host files each reference (`decisions:references-are-ingested-at-birth`).
- **`bob ref create` builds a Highlights-ready PDF on every route today.**
  Defaults: vault notes→`notes`, Markdown→`chat`, PDFs/arXiv→`papers`, web
  articles→`blogs`, Spotify episodes→`podcasts` (`create.rs`
  `default_ref_type_for_kind`, `DEFAULT_*_REF_TYPE`). `~/bob/ref/` currently
  has exactly those dirs plus `ai/docs/meetings`: `ai blogs chat docs
  meetings notes papers podcasts zorg` — **no `books/` dir exists yet**,
  although `src/native/highlights_ref/tests/projection.rs` and marker tests
  already use `ref_type: books`, so the name is anticipated in code.
- **Spotify is the template precedent** (`create/podcast_route.rs`,
  `spotify.rs`, `podcast/metadata.rs`): canonical
  `https://open.spotify.com/episode/<id>` parse → browserless public-metadata
  ladder (page → embed → oEmbed, fail-closed, no title = error) → rendered
  dossier PDF + filed note + reading task + `source_url` dedupe. Other
  Spotify paths (shows, music, **audiobooks**) explicitly refuse with a typed
  hint (`SpotifyRefusal`). `--html` refuses for Spotify because metadata
  comes from the ladder, not fetched HTML.
- **Companion audio is file-based, never DRM:** `scan` late-pairs
  same-stem `.mp3/.m4a/.ogg/.opus` beside the PDF, records note-local
  `audio: "[[lib/<type>/<stem>.mp3]]"`, and the Ref Card **Listen** button
  opens that file through Obsidian
  (`docs/highlights-ref-sync.md` "Companion audio on scan",
  `docs/reference/plugins/ref-card.md`). `bob ref create --listen` narrates
  a *text* target via `sase listen render` — the reverse of what an
  audiobook needs. Synced user frontmatter is a closed list (`status`,
  `parent`, `title`, `id`, `research`, `aliases`, `topics`, `source_url`,
  `source_note`, `author`, `published`, `captured`, `return_links`); `audio`,
  `type`, `ref_type`, pipeline/provenance keys are excluded/managed.
  The card byline today shows `author:`, source host, `published:` —
  **no narrator or duration slot**.
- **Releases ride the daily train**
  (`decisions:bob-cli-releases-ride-a-daily-train`): at most one version per
  New York day after full CI on the exact SHA, no release PR; agents never
  touch `Cargo.toml` version or `CHANGELOG.md`; CLI/JSON contract breaks get
  `!`. CLI additions follow `cli_rules.md` (alpha-sorted options, short
  alias for every public long flag, no subcommand under `bob capture`);
  docs changes follow `docs.md` (`just docs-check`, contract/reference
  pages own behavior).

## 2. Audible reality (why a PDF-pipeline copy won't work)

Corroborated by web research this session:

- **URL identity is clean:** `audible.com/pd/<Slug>-Audiobook/<ASIN>`
  (+ `/ap/`, locale subdomains, `amazon.com/.../dp/<ASIN>` audible
  editions). The 10-char **ASIN** (`B08XZY5ZF7`) is the dedupe key,
  exactly parallel to Spotify's episode id. Canonicalize to
  `https://www.audible.com/pd/<ASIN>`-style form, case-preserved, query
  stripped — same treatment as `clip_url.rs` gives Spotify entities.
- **Metadata is public but scraping is licensed:** title/author/narrator/
  length/release-date/summary/cover/series render server-side (incl.
  JSON-LD), so a Spotify-style browserless ladder is *technically*
  feasible. But Audible's license (updated 2025-02-18) excludes commercial
  collection of listings/descriptions/prices and bars "data mining, robots,
  or similar" tools. A single personal fetch of a book Bryan bought is the
  lowest-risk shape, and `--html` replay (user saves the page in their own
  browser, bob replays it like the web-article `-H` path) is the most
  defensible ingestion posture if server fetch proves brittle.
- **Audio bytes are DRM-locked (AAX/AAXC tied to the account).** Legitimate
  personal-backup tools (Libation, OpenAudible, `audible-cli`) exist, but
  they decrypt with the buyer's credentials. **Bob must never strip,
  copy, or re-host Audible audio**, must not take Audible credentials, and
  must not bind a DRM file as a `lib/` companion (the Highlights player
  path assumes a playable same-stem copy; a DRM blob would silently break
  it). No public API exposes listen position; the unofficial
  `mkb79/Audible` API needs account auth — out of scope for bob.
- **There is no PDF to highlight.** An audiobook-first note has no
  Highlights region, no `source_pdf`, no `code`/`links` catalog, no page
  labels. That is fine — the index already handles PDF-less notes (all of
  `ref/zorg/` is PDF-less) — but every "excellent support" idea that
  assumes highlights, PDFs, or the web-article engine does not transfer.

## 3. What Bryan actually needs (before the first listen)

The request's own words are the spec: *easy, intuitive, useful before
starting the first Audible book in a while*. Concretely:

1. One command that files the bought book as a first-class ref note +
   reading task under the right parent — no hand-authored frontmatter,
   no `books.md` legacy archaeology.
2. A card/note that answers at a glance: what it is, who wrote **and read**
   it, how long it is, where to listen (Audible ↗), and where Bryan is
   (Ready/Next/Wip/Read lane + Today pill) — beautiful in the existing Ref
   Card language, not a second UI.
3. Follow-up capture while listening (quotes, ideas, tasks) that lands in
   the right place with zero decisions — which is just the ordinary
   reading-task + `## Tasks` flow once the note exists.
4. No new mental model: same `list/find/show/today/reparent/rename`
   verbs, same lanes, same Board.

Everything else — progress sync, transcription, library import, playback —
is want, not need, and each carries legal, credential, or scope costs that
dwarf the benefit for someone who buys roughly one Audible book at a time.

## 4. Critique of the plan as written

- **"Excellent support" is unbounded, and the unbounded half is the wrong
  half.** Read literally it invites an Audible API client, DRM handling,
  position sync, Whisper transcripts, and a library importer. Each is
  either legally delicate (DRM/ToS), credential-hungry (unofficial API),
  or a second product (transcription pipeline for 6-hour books). None is
  needed to make the *first listen* easy. The plan should say what it is
  *not* building.
- **The subtask title is wrong** (§0). Filing it verbatim would create a
  permanent `four_thousand_miles` stem/id that later needs
  `bob ref rename` to fix. Correct the title before any write.
- **Format-vs-type is undecided and it matters.** Options: (a) new
  `ref/audiobooks/` type, (b) `ref/books/` for all books with
  `format: audiobook`, (c) reuse `blogs`/`papers`. (c) is wrong — it lies
  about the source. Between (a) and (b): books are works with editions
  (print/ebook/audiobook); splitting the library by format scatters
  Burkeman across shelves and duplicates dedupe work. Code already
  anticipates `books` (§1). **Decide `books` now** (§6).
- **Audiobook notes must be allowed to have no PDF — explicitly.**
  `bob ref create` currently always renders/stamps a PDF. The Audible
  route is the first route whose correct output is *note + task, no PDF,
  no audio bytes*. If the design instead forces a "dossier PDF" to reuse
  the pipeline, it manufactures a PDF nobody highlights and confuses the
  card's PDF chip. A metadata-only birth is the honest shape; it needs an
  explicit architecture decision because it breaks the "every create makes
  a PDF" invariant.
- **Capture-routing a bare Audible URL would be a reliability downgrade.**
  Today's classifier queues bare public URLs as background ref jobs
  through the web-article engine (`docs/ref.md` "URL routing"). Audible
  pages are JS/login-walled; the clip would fail and fall back to an inbox
  task with a ⚠ bullet — worse than staying a task with a teaching hint.
  Spotify earned routing because its ladder is reliable and browserless.
  Audible has not earned it yet. Don't route in v1.
- **Narrator/length have nowhere to live.** Synced frontmatter has no
  `narrator`/`duration` keys and the Ref Card has no byline slot for them,
  yet "narrated by the author, 5h54m" is *the* Audible buying/listening
  signal (and the reason author-narrated Burkeman was picked). Any design
  that files only `author` ships a card that omits the two facts Bryan
  cares about. This is the one small schema change the feature cannot
  dodge.

## 5. Recommended solution

### Phase 0 — unblock the listen this week, no code (do this regardless)

Manually file *Four Thousand Weeks* as a `ref/books/` note with a v2
reading task (do not wait for the release train):

```yaml
---
status: ready
parent: "[[<area-or-project>]]"   # NOT gtd; reading task lives there per
type: "[[ref]]"                   # decisions:reference-parent-is-projected-eagerly
ref_type: books
title: "Four Thousand Weeks"
author: "Oliver Burkeman"
narrator: "Oliver Burkeman"       # new key; harmless note-local until synced
length: "5h 54m"                  # new key; see naming note below
source_url: "https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/B08XZY5ZF7"
---
```

Body: H1 + managed `![[<parent>#^ref-four-thousand-weeks]]` embed + empty
`## Highlights` scaffold omitted (no PDF). This validates the whole
downstream (list/lanes/Board/card even before the card learns the new
keys) and gives Bryan something to listen against while Phase 1 rides the
train.

### Phase 1 — the only code I confidently recommend (one train, small)

**New `bob ref create` Audible route: metadata-only birth under
`ref/books/`.** Confident because it mirrors the proven Spotify route
while deleting the parts Audible cannot have:

- **Accept:** `audible.com/pd|ap/<slug>/<ASIN>` (all locales,
  `intl-*`/share variants, query stripped) and, secondarily, Amazon
  `dp/<ASIN>` pages whose format is the Audible edition; canonical +
  dedupe key is the ASIN (`audible:<ASIN>` internally, displayed as the
  canonical Audible URL). `bob ref find <ASIN-or-URL>` resolves it;
  re-capture refuses with the standard `already captured` / `-f` reread
  (`__vN`) / `-f overwrite` semantics. `-A`/`-p` override author/published
  on every route per existing contract; add `-N`/`-T`/`-P`/`-s` with
  today's meanings. Refuse `--listen` (the book *is* audio; re-narrating
  its landing page is nonsense — print the Spotify-style typed refusal),
  refuse `--html` only if the ladder proves reliable, else *accept* `-H`
  replay as the ToS-friendly fallback (inverse of Spotify; decide during
  implementation after one headed-fetch probe).
- **Fetch:** one browserless ladder against the public product page
  (JSON-LD → meta/visible fallback, fail-closed: no title = error, never
  a stub; 429/5xx = retryable). Record tier-per-field like
  `podcast/metadata.rs` does. If Audible's bot-wall makes server fetch
  flaky in practice, cut over to `-H`-replay-first rather than building a
  headed-browser path — the headed Xvfb/off-screen machinery exists for
  articles, but audiobook metadata does not justify keeping a browser
  warm.
- **Write:** note + reading task + frontmatter only. **No PDF, no
  `lib/` bytes, no `audio:` companion, no `.bob/ref-sources` store
  unless the implementer wants the fetched JSON for audit** (podcasts
  persist a store because they render a PDF from it; with no render
  there is nothing to preserve — say so in the plan). `ref_type: books`;
  marker concept does not apply (no PDF to stamp); `source_pdf*` and
  `highlights_*` keys absent, exactly like migrated zorg notes. Status
  (`-s ready|next|…`), parent (`-P`, required when no eligible default),
  reread (`__vN`), and `overwrite` (keep note/stem/id/task, freeze
  authored prose to `ref_history/` when present) follow the existing
  family semantics so `rename`/`reparent`/`today`/`list`/`show` work
  unchanged.
- **Schema (the one contract break — mark `!`):** promote `narrator:` and
  a duration key to synced user fields alongside `author`/`published`.
  Name the duration key `length:` ("Length: 5 hrs and 54 mins" is
  Audible's own label; `duration` collides with the podcast
  dossier-internal `duration_ms`). Store the human string (`5h 54m`);
  no seconds-precision machine field in v1. Both survive
  scan/sync round-trips and appear in `list`/`show -f json|markdown`.
- **Card (bob-plugins, same train, coordinated — not silent):**
  extend the Ref Card byline with `Narrated by … · 5h 54m` when present
  and keep the Audible ↗ source chip; **no Listen chip without
  `audio:`** (already the rule — "reserves the readout area only when the
  note declares PDF or audio"). The book then reads as a book, not as a
  broken podcast. Mac Capture needs no change (rows come from
  `bob ref list`; the inspector already tolerates missing PDF).
- **Docs + help in the same diff** (per `docs.md` gate): `docs/ref.md`
  (new route under "URL routing"/create targets, explicit "no PDF, no
  audio bytes, no progress sync" non-goals), `docs/concepts/reference-library.md`
  (one paragraph: works have editions; `books` holds all of them),
  `just docs-gen` for the touched flags, `just docs-check` green.
- **Deliberately out of Phase 1:** capture/Keep auto-routing for Audible
  URLs (leave as tasks; optionally a one-line teaching hint in
  `capture-parse` — additive-only per `cli_rules.md`), `books/` Board
  lane or filter chips, Goodreads/Amazon enrichment, series/volumes,
  chapter breakdowns, lending/whispersync, and anything that touches
  credentials or DRM.

Why this shape is reliable and beautiful: one memorable command
(`bob ref create <audible-link> -P <parent>`) files a note that looks
like every other book on the shelf; the card shows the two Audible facts
that matter (who reads it, how long it is) and hides the buttons that
would lie (PDF, Listen); every later verb is the verb Bryan already
knows. No new workflow, no second task system — consistent with the
library concept doc (§1).

### Phase 2 — only if repeat use proves it (do not pre-build)

- `capture-parse` teaching hint for bare Audible URLs
  ("`bob ref create <url> -P <parent>` files it as a book — not queued
  like articles"), still no background job.
- `bob ref list --format audiobook`-style filter or a Board "Audiobooks"
  chip, if `books/` grows mixed print/audio shelves.
- Revisit `-H`-first vs ladder-first from Phase 1 field data.

### Confident non-goals (say no in the plan, with reasons)

| Asked-for-sounding idea | Verdict | Why |
|---|---|---|
| Copy/bind the `.aax` as companion audio | **No** | DRM; breaks the playable-companion contract; legal exposure for zero in-note value (Bryan listens in Audible, not Obsidian). |
| Audible progress / position sync | **No** | No public API; unofficial API needs account auth bob must never hold; derived lane already answers "where am I" from the reading task. |
| Whisper-transcribe the book into highlights | **No** | 6h transcription pipeline + copyright-sensitive full-text store for a book Bryan can already annotate by chapter; chapter notes in the ref note cover it. |
| Full library import (`sync my Audible shelf`) | **No** | Bulk ToS scraping + credential handling; Bryan buys ~1 book at a time — per-book `create` dominates. |
| Audible audiobook playback in Bob/Mac app | **No** | Thin-client rule (`decisions:mac-capture-is-a-thin-client`); playback belongs to Audible. |
| Spotify-style dossier PDF for books | **No** | Manufactured PDF nobody highlights; the card's PDF chip would mislead. Metadata-only birth is the honest shape. |

## 6. Requirements adjustments (explicit)

- **R1 (title):** "Four Thousand Miles" → *Four Thousand Weeks* (§0).
  File the corrected stem `four_thousand_weeks` (dedupe: ASIN
  `B08XZY5ZF7`); never file the misheard stem.
- **R2 (scope word "excellent"):** redefine as Phase 1 above + named
  non-goals. "Excellent" = one-command filing, correct card, zero new
  concepts — not pipeline parity with PDFs.
- **R3 (type):** `ref/books/` for all books; audiobook-ness is
  frontmatter (`narrator`/`length`/Audible `source_url`), not a separate
  `audiobooks/` shelf. (If the lead prefers `audiobooks/`, say so in the
  plan — but pick one; the code's `books` anticipation breaks the tie.)
- **R4 (no-PDF births):** accept the architecture exception explicitly —
  first `create` route with no PDF render/stamp/install and no
  `.bob/ref-sources` render store — and document it in
  `docs/highlights-ref-sync.md` scope ("what it does" currently assumes a
  PDF per reference).
- **R5 (no capture routing change):** bare Audible URLs stay tasks in v1;
  the plan must not promise "paste a link, get a note" until the ladder
  proves as reliable as Spotify's.
- **R6 (releases):** land behind the daily train with `!` on the
  contract change (new synced keys + new accepted URL class);
  no version/CHANGELOG edits by the implementing agent.

## 7. Answer to the meta-questions

- **Is this a good idea?** The *narrow* version is: yes — Bryan is about
  to listen to his first Audible book in a while, the book was chosen by
  his own productivity-book research, and today filing it means either
  hand-rolled frontmatter or mis-shelving it as a `blog`/`paper`. A small
  metadata-only route removes that papercut permanently. The *broad*
  version (Audible platform support) is not: it trades a one-command
  filing win for credentials, DRM, and ToS surface Bob should not own.
- **Would I take a different approach?** Yes — lead with the manual Phase
  0 note (10 minutes, unblocks tonight's listen), then build Phase 1 as a
  *book* route that happens to debut with Audible, not an *Audible*
  subsystem. If Bryan's next three books are print/ebook, the same
  `books/` shelf and `narrator`-less card serve them; if they're all
  Audible, Phase 2 filters earn their keep. Either way no rework.
- **Beautiful?** The beauty is restraint: in the Reading Board the book
  sits with the papers and dossiers it deserves to sit with; its card
  says *Oliver Burkeman · Narrated by the author · 5h 54m · Audible ↗*
  with no dead PDF/Listen buttons; `]s` walks it like any other reading
  task. Nothing to learn, nothing that lies.

## Sources consulted

- Vault: `bob.md#^audible-ref`, `gtd.md#^find-new-productivity-book`,
  `book_ideas.md`, `books.md`, `done_books.md`, `maybe_book.md`,
  `how_to_read_a_book.md`, `.bob/ref-sources/chat/next_productivity_book--*/source.md`,
  live `~/bob/ref/{blogs,chat,papers,podcasts,notes}/` samples.
- Repo: `docs/ref.md` (Coverage, Reading state, Moving, URL routing,
  `ref show/code`), `docs/highlights-ref-sync.md` (Listen cards,
  Companion audio, Synced Properties), `docs/concepts/reference-library.md`,
  `docs/reference/plugins/ref-card.md`, `src/native/highlights_ref/`
  (`create.rs` `default_ref_type_for_kind`, `create/podcast_route.rs`,
  `spotify.rs`, `podcast/metadata.rs`, `clip_url.rs`, `stamp.rs`
  `validate_ref_type`/`compose_marker`), `bob ref create --help`,
  `bob ref list` / `bob ref find` runs.
- Memory: `decisions` roster (ref-parent projection, renames, ids,
  write-once sources, ingest-at-birth, daily train); `cli_rules.md`;
  `docs.md`; glossary `reference-note`, `ref-card`, `ref-panel`,
  `reference-task`, `project-note-capture`.
- Web: Audible/Amazon *Four Thousand Weeks* editions (ASINs, narrator,
  length); Audible `/pd/` URL + ASIN identity notes; Audible License
  Agreement 2025-02-18 scraping/data-mining limits; AAX/AAXC DRM +
  Libation/OpenAudible personal-backup posture; unofficial Audible API
  auth requirements. No peer swarm report was opened or read.
