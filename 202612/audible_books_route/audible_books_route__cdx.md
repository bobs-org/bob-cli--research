# Audible in Bob: a book reference with an external source

Independent research by **cdx**, 2026-12-08, for `bob.md#^audible-ref`.

**Recommendation:** add a small, complete path for an audiobook reference whose source lives in Audible. Reuse Books, reference notes, reading tasks, and the existing Ref Card. Make adding the book, opening its source, and retaining personal notes excellent. Leave playback and exact listening position with Audible. Do not make automatic account sync, transcription, or exporting Audible clips prerequisites for listening to the first book.

This report is independent: no other report, transcript, or findings from this research swarm were consulted. This is research and design advice, not an implementation or a formal SASE plan. No vault notes, tasks, application code, or account settings were changed.

## 1. What the task actually asks for

A read-only `bob query` confirmed the `audible-ref` block in `bob.md`:

> Add excellent support for Audible ref notes!
> - Add “Four Thousand Miles” ref note (bought Audible book with credit)!
>   - Inspired by `[[gtd#^find-new-productivity-book]]`!

The book name may be a slip for Oliver Burkeman's *Four Thousand Weeks*, but that is an inference, not a fact about the purchase. Audible has a US listing for *Four Thousand Weeks: Time Management for Mortals*, narrated by its author, with product identifier `1250834384`. Use the actual purchased title's share/product URL before creating the note; do not silently correct the task or select an edition from a title search. [Audible product listing](https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/1250834384).

I checked both title spellings and that URL in one `bob ref find` call. All three returned `not_found` in the indexed reference library; intake was not checked. That says nothing about whether Bryan has read the book or whether it exists elsewhere in his notes.

The underlying jobs are modest:

1. Put the book in the same place as other things worth reading.
2. Find it and return to Audible without hunting for the title.
3. Save an idea with enough context to understand and revisit it later.
4. Finish or drop the reading through ordinary Bob task gestures.

“Support Audible” is useful only insofar as it improves these jobs. It should not become a second audiobook application.

## 2. What Bob already provides, and the real gap

Inspected bob-cli at `dd6c0f4a1321eda89deee8507b3e90ba70ab5483`, and bob-plugins at `461e8c1e95430e34b5e2e8ab4519c0bc446771fd`. Paths below are relative to those repositories.

| Observed behavior | Evidence | Design implication |
| --- | --- | --- |
| Reference notes store learning; reading tasks hold task state. Queued/started/finished/dropped are derived. | `docs/concepts/reference-library.md`; `docs/ref.md` | An audiobook needs no new status machine. |
| `ref_type: books` already has a Book label, book icon, and board vocabulary. | bob-plugins `plugins/bob-ledger-tools/src/240v-plugin-ref-card-vocabulary.js` | Keep the book in Books; add an audiobook medium, not an Audible library silo. |
| The read index permits absent `source_pdf` and absent `audio`. | `src/native/ref_library/row.rs`; `src/native/ref_library/mod.rs` | Reading a PDF-free note is already partly possible. This is not the same as supported creation and maintenance. |
| Birth metadata and the current producer/scanner are built around a PDF and its hash. | `src/native/highlights_ref/model.rs` (`PipelineMetadata`); `create.rs`; `reading_plan.rs` | A metadata-only source needs an explicit birth path. A fake cover-sheet PDF would conceal the problem. |
| Capture's URL classifier has article/PDF/arXiv/podcast routes; Audible has no special route. | `src/native/url_routing/intent.rs` | A product page currently enters the article path. |
| Capture's library verdict calls matching reference notes without PDFs `Legacy`; notes with PDFs are `InLibrary`. | `src/native/url_routing/verdict.rs`, `decide_one` | Merely creating a Markdown book note does not complete reliable duplicate handling. |
| A note without a PDF can be superseded automatically by a PDF-backed note with the same identity. | `src/native/ref_library/mod.rs`, `apply_supersession` | A later clip of the Audible sales page must not hide the real audiobook note. |
| Existing Listen opens a vault-local `audio:` companion. The card's readout area is reserved only when PDF/audio is declared. | `docs/reference/plugins/ref-card.md` | An external audiobook needs a separate source action and a valid reading-state display. Do not put a URL into the local-file `audio` field. |
| Reference rename explicitly checks PDF pairing in its normal path. | `src/native/highlights_ref/rename/plan.rs` | Audit rename, reparent, and lifecycle operations; do not stop after capture renders a pretty card. |
| User notes are exposed by `bob ref show`; a note without a managed Highlights region currently returns its whole body as own notes. | `src/native/ref_library/show.rs`; `src/native/highlights_ref/region.rs`, `split_note_body` | Preserve authored Markdown and ensure the new shape reads cleanly without duplicating title/task chrome. |
| Capture documents `Title @dir/stem` as reserved/refused, and existing task-note gestures attach notes to tasks. | `docs/capture.md` | Do not advertise an invented “append to any reference note” capture syntax as existing functionality. |

A read-only live check reinforced the route finding:

```text
bob capture --dry-run 'https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/1250834384'
[dry-run] ok would queue … → mac_inbox
  new to your library · reading task lands in mac_inbox.md · file it later
```

No job was queued. Source inspection identifies the route as Article; I did not run an actual import or claim to have observed its eventual PDF output.

**The important engineering distinction:** Bob can index notes without PDFs, but several writers and identity rules still use “has a PDF” as a proxy for a fully supported reference. The feature should repair that distinction for explicit external references, while preserving the old behavior for genuine legacy notes.

## 3. Audible capabilities and limitations

### Features Bob should leave with Audible

Audible's current player already supports chapters, narration speed, timers, listening history and configurable progress display. Its documentation says listening position syncs across devices. These are reasons to retain the existing player, not promises that Bob can read that state. [Audible: Listen in the app](https://help.audible.in/s/article/listen-in-the-app?language=en_IN).

The app offers clips with notes and bookmarks. Current official help describes a default 30-second clip, editable to 5–44 seconds, and a bookmark saved with an audiobook clip. The web player can manage bookmarks, but creating/managing clips is app-only. Its interface wording has changed over time, so document the actual tested device/version during acceptance rather than copying an old “bookmark button” tutorial. [Audible: Manage clips & notes](https://help.audible.in/s/article/manage-clips-bookmarks?language=en_IN).

Some titles include a companion PDF, available from the app or desktop library. Treat that as supplementary material, not proof that an audiobook has a book-text PDF, and not something every title should acquire. [Audible: View accompanying PDF](https://help.audible.co.uk/s/article/view-accompanying-pdf?language=en_GB).

Audible's Read & Listen, formerly Whispersync for Voice, provides synchronized use of supported audiobook/Kindle pairs; immersion reading requires both editions. It is an optional route to text highlighting if Bryan already wants the ebook. Buying another edition solely to work around Bob's architecture is a poor default. [Audible: Read & Listen](https://help.audible.com/s/article/listen-with-whispersync-for-voice?ipRedirectOverride=true&language=en_US&overrideBaseCountry=true).

### Import is possible in principle, but not a safe product dependency yet

Avoid both overstatements: “Audible offers no integrations” and “Audible notes cannot be exported.”

- Audible has an official Claude connector for recommendations and previews, introduced April 23, 2026. The documented `Recommend` tool needs no sign-in; the announcement provides no personal bookmark, progress, or library-sync contract. It does not solve this task. [Audible announcement](https://www.audible.com/about/newsroom/connect-claude-and-audible-to-find-your-next-perfect-listen).
- Readwise Highlights says it cannot extract Audible clips/bookmarks through its cloud integration. That is evidence about that integration, not a proof of technical impossibility. [Readwise Highlights: Other sources](https://docs.readwise.io/highlights/docs/importing-highlights/other-sources).
- Readwise **Books**, a distinct surface, now documents importing an Audible library after selecting a country and signing in. It also says listening in Audible's app does not create a Books reading session. Do not infer bookmark export or native-app activity tracking from the existence of library import. [Readwise Books: Imports & Integrations](https://docs.readwise.io/books/docs/faqs/imports-integrations).
- The community Python `audible` documentation calls its interface non-public and describes Amazon/Audible authentication plus virtual-device registration. Its endpoint reference includes a sidecar endpoint for clips/notes/bookmarks and a last-position endpoint. That makes a later read-only importer a plausible experiment, with authentication and maintenance costs. I did not authenticate or test either endpoint against Bryan's account. [Community API getting started](https://audible.readthedocs.io/en/stable/intro/getting_started.html), [endpoint reference](https://audible.readthedocs.io/en/latest/misc/external_api.html).

I found no verified, supported contract that lets Bob open the owned recording at an arbitrary timestamp across Bryan's devices. An older community report describes web-player timestamp parameters failing to seek; that is a reason to test, not a current compatibility verdict. [Timestamp-link discussion](https://www.reddit.com/r/audible/comments/sra22e).

Therefore the initial label must be **Open in Audible**, not **Resume at 01:23:45** or **Play clip**, unless the narrower behavior has actually been demonstrated. Use the captured HTTPS product URL as the reliable navigational fallback. Browser login, regional availability, and whether an app intercepts the URL remain Audible/platform behavior.

US help pages often redirected to shells without article bodies during research; indexed official regional help supplied readable text. The facts above are documented capabilities, not hands-on observations of Bryan's current app.

## 4. Critique and explicit requirement adjustments

This is a good idea as a small reference feature. It is a poor idea as a prerequisite to enjoying the first book if “excellent” expands into library synchronization, playback, quote extraction, or a listening dashboard.

I would adjust the requirements explicitly:

| Original direction or tempting inference | Recommended adjustment | Reason |
| --- | --- | --- |
| “Audible ref notes” | Books with `medium: audiobook`, an external source, and an Audible adapter | The durable concept is a book edition; Audible is where this one is accessed. |
| Everything must be ready before listening | Complete one useful path; use the first sessions to evaluate capture friction | Hypothetical features can delay the experience they are meant to serve. |
| Reference means archived source content | Explicitly support references with external content | Owning notes about a book does not require Bob to hold the recording or full text. |
| Automatic bookmarks/notes import | Start with authored notes and Audible clips; consider one-way import only after observed friction | A robust manual path is useful immediately and survives API changes. |
| Mirrored progress and completion | Audible owns position; the existing Bob task owns reading state | Avoid ambiguous completion and stale progress displays. |
| Add Audible as a new task type/lane | Keep existing reading/task organization | The service is not a productivity category. |
| Audio highlights should act like PDF highlights | Retain optional edition-aware location text; do not fabricate quotation text | A timestamp is a locator, not a transcript. |

The weakest part of a manual design is copying clip notes later. That is real, and should be measured. The answer is not to pretend the inconvenience disappears, nor to build an importer before knowing its frequency. If Bryan accumulates many valuable notes in Audible and regularly avoids transferring them, import becomes a high-value second step.

## 5. Recommended experience

### Add the purchased book

Paste its actual Audible title URL through the usual reference capture path and choose its parent using the existing route picker. Preview says **Audiobook · Audible** and shows the existing-library result. Saving creates one reference note under `ref/books/` and one ordinary reading task in the chosen parent, with the normal managed embed.

Public title/author/narrator metadata is useful enrichment, not a required account connection. The public product page is sufficient evidence that these fields can be displayed, but its HTML is not a stable metadata API. Use bounded extraction with fixtures and a manual fallback. If metadata is unavailable, retain the link, show an honest provisional title such as “Audible book · 1250834384,” and offer the existing title editor. Never make up title, narrator, duration, or a purchase claim. User edits outrank later enrichment.

For a short/share URL, resolve through the existing background-job approach, with bounded redirects. Keep network work out of parsing, completion, and settled local previews. Ambiguous/non-title Audible links need a helpful result rather than a PDF of a search or login page. Recognize exact allowed hosts and title-link forms; a hostname merely containing “audible” is insufficient.

**Do not overload the current `-L`/listen option:** that asks Bob to generate companion narration. For a purchased audiobook, silently narrating the sales page would be particularly misleading. Give an explicit explanation when that combination is requested.

### A quiet Ref Card

Illustrative layout, using the existing card vocabulary and parent color:

```text
[book icon]  BOOK · AUDIOBOOK                         gtd

Four Thousand Weeks
Oliver Burkeman
Narrated by Oliver Burkeman · Audible

[ Open in Audible ↗ ]     [ Add note ]

Reading task: Next                                  [Open]

Notes
Ch. 3 · 12:40 into chapter
A thought I want to return to…
```

The title is illustrative until the purchased book is confirmed. The thought is invented UI copy, not a quotation from the book.

Keep the existing hierarchy, typography, compact mode, Properties cabinet, and keyboard conventions. A restrained headphone glyph may identify the medium beside Book; no separate orange brand panel is needed. Show optional duration only when known, and label it as recording duration. Omit absent metadata without empty slots. A small cover is optional enrichment, not a fetch required to show the card; the existing icon is a complete fallback.

The primary action opens the source. **Add note** goes to the existing editable note body at `## Notes`; it need not introduce a modal, a new note database, or a general capture language. The normal reading-task embed remains the editable status control. Show neither a waveform nor a percentage bar without real data. The card should work with plugins disabled as readable Markdown plus links.

Opening Audible must not mark the task started or complete. Finishing the task must not require writing a final summary. Any later display wording such as “Listening” must remain a presentation of the existing reading state, not another stored state.

### Take notes with minimal interruption

On a phone, stay in Audible and use its clip/note gesture when convenient. After a listening session, transfer only thoughts worth retaining into Bob. On a desktop, Add note opens the book's note directly. An untimed thought is valid; do not make timestamp entry a toll booth.

Use simple authored Markdown initially:

```markdown
## Notes

- Ch. 3 · 12:40 into chapter — My interpretation of this passage. ^audio-note-1
- 01:23:45 elapsed in book — Another thought to revisit. ^audio-note-2
- A general reflection with no location.
```

These are proposed conventions, not newly implemented parser syntax. Stable block IDs are useful for links, but need not be manually typed for every note. Keep actions arising from notes as ordinary tasks linked back to the reference, using existing workflows.

There are three distinct kinds of time: recording position, actual wall-clock listening time, and note creation time. Never conflate them. A location entered as `12:40` is ambiguous until identified as chapter-relative or book-relative. Preserve chapter label plus offset if that is what the app displays. Do not convert it to an absolute offset without an edition-specific chapter table. Playback speed does not make recorded position equivalent to time spent; never synthesize Pomodoros from a percentage or position delta.

A note from memory is a paraphrase unless checked against the recording/text. Do not put generated quotation marks around it or imply a full transcript exists. A location chip can copy its text; it should become a seek link only when that behavior is proven.

## 6. Small data model, clear ownership

Suggested fields below are a design proposal, not an existing accepted schema:

```yaml
type: ref
ref_type: books
medium: audiobook
source_kind: external
source_provider: audible
source_url: https://www.audible.com/pd/Four-Thousand-Weeks-Audiobook/1250834384
audible_asin: '1250834384'
audible_marketplace: audible.com
title: Four Thousand Weeks
author: Oliver Burkeman
narrator: Oliver Burkeman
parent: '[[gtd]]'
```

The writer also supplies Bob's normal identity, creation, reading-task, and embed fields. `gtd` here is illustrative and must pass the existing parent resolver. Store provider metadata flat initially because the current reference frontmatter reader accepts scalars/lists and ignores nested mappings. Keep optional fields absent rather than fake defaults. Reconcile naming with the existing property schema during implementation.

`source_kind: external` is the important distinction: absence of a PDF must no longer mean legacy/incomplete. The medium describes the book; the provider describes access. `audio:` retains its existing vault-local file meaning. Do not create `source_pdf`, a PDF digest, a Highlights snapshot, a saved source Markdown pointer, or a local audio path for content Bob does not possess.

Use an edition identity derived from **provider + marketplace + ASIN**, alongside the cleaned source URL. Keep Bob's recorded `id` tied to its filename stem; do not replace it with ASIN. Preserve the stable reading-task block ID. Normalize URL aliases for the same product within a marketplace, while retaining the captured marketplace. Never merge on title alone, and do not automatically equate ISBNs, Kindle ASINs, abridged/unabridged editions, or regional recordings.

Why the conservatism matters: Audible listings of *Four Thousand Weeks* include recordings with different durations, including 6h13 and 5h54. A title match does not establish equivalent timestamp coordinates. [Audible US time-management listing](https://www.audible.com/charts/gestion-del-tiempo-audiolibros/18574813011), [Audible Allen Lane listings](https://www.audible.com/search?searchProvider=Allen+Lane).

For now, related print/Kindle editions can be ordinary links. Do not introduce a universal work/edition graph to support one audiobook. A companion PDF can also be linked as a supplement using existing attachment behavior; making it the primary `source_pdf` just to unlock UI would recreate the original modeling error.

Ownership is straightforward:

| Information | Owner |
| --- | --- |
| Playback, speed, downloads, exact resume position | Audible |
| Queued/started/finished/dropped; parent residence | Existing Bob reading task and reference rules |
| Personal reflections, links, action ideas | Authored Markdown in the reference note |
| Catalog metadata | Captured snapshot with user-edit precedence |
| Optional later imported clips | Separate managed region with explicit provenance |

Loss of access, a changed URL, or a failed fetch must not delete notes or change task state.

## 7. Implementation boundaries and governing decisions

This is more than one icon, but it should remain one vertical feature slice.

1. **Introduce explicit external-reference semantics.** Extend the shared reference model/birth writer enough to create the normal note/task/embed transaction without rendering a PDF. Adjust capture verdicts and supersession so an external reference is complete and cannot be silently displaced by a sales-page PDF. Preserve genuine legacy/PDF behavior. Keep existing supported renames and reparenting valid for the new shape, or provide a precise capability refusal until the corresponding operation is implemented; basic external-note rename belongs in the completed slice.
2. **Add the Audible title adapter.** Shared parsing/canonicalization, worker resolution and optional enrichment, bounded failure, repeat-capture deduplication, manual metadata correction. Reuse `bob ref create` and usual capture entry points; avoid a parallel `bob audible` command family. Add only the metadata that first-book use needs.
3. **Complete the surfaces.** Ref Card, Reading Board, CLI list/show, and Bob Refs in Mac Capture must agree about kind, source availability, and reading state. Plain Markdown source link and note body are the fallback. Reuse existing property writes for title/source editing where possible; extend their contract deliberately for audiobook-specific fields.
4. **Try the first book before adding automation.** Evaluate capture interruptions, note retrieval, source opening, duplicate handling, and whether any desired thought failed to reach Bob. Add richer capture or import only for an observed problem.

Applicable decisions read during this research:

- `decisions:references-are-ingested-at-birth`: preserve immediate filing on the creating host, lock ordering and coherent scoped writes. External birth needs no PDF intake, but must not recreate the delayed-note problem.
- `decisions:reference-parent-is-projected-eagerly`: reading task residence, embed, and `parent` agree after every Bob move; use the existing reparent flow.
- `decisions:reference-ids-follow-file-stems`: Bob's id follows the stem; task block identity remains stable. Provider identity is separate.
- `decisions:reference-sources-are-preserved-write-once`: continue that rule for actual render-input Markdown. A reference to a remotely held recording does not justify inventing archived book text.
- `decisions:mac-capture-is-a-thin-client`: parsing, canonicalization, preview semantics, and mutation belong in bob-cli; Mac Capture renders the versioned contract.
- `decisions:capture-keystrokes-have-latency-budgets`: no catalog/network requests in keystroke lanes; benchmark affected capture lanes before and after.

Implementation should not begin by broadly replacing the PDF pipeline or migrating every historical reference. Add an explicit external case and route shared reading-task behavior through it. Review cache/schema compatibility: new optional metadata can be additive, but new route enum values still require checking client decoders. Preserve old clients' readable link fallback and normal PDF behavior.

## 8. Acceptance evidence that would justify shipping

No production code changed, so I did not run build/test suites. These are proposed implementation acceptance checks, not claimed passing tests:

- A real purchased Audible URL produces one ordinary Books reference and one reading task, with zero synthetic PDFs and zero Audible-account credential requirement.
- Repeating canonical, tracking, locale-prefix, and supported share-link variants returns the same edition; different marketplaces/recordings do not merge on title.
- Capturing while metadata is unavailable keeps the URL and notes recoverable, exposes provisional metadata honestly, and never falls through to clipping a login/store page.
- Creating a later PDF clip of the same sales URL cannot supersede the external audiobook reference.
- Reading state, Today links, close/drop/reopen, reparent, and external-note rename preserve the same identity and authored notes. Repeat scans remain harmless.
- `bob ref show` exposes personal notes cleanly; no absent-source error or fake Highlights count appears merely because this reference intentionally lacks a PDF.
- Source opening is tested on Bryan's actual listening phone and Mac/browser. The UI labels only the behavior demonstrated; app launch and timestamp seeking are separate tests.
- The card is usable in light/dark themes, narrow windows, keyboard-only navigation, and plain Markdown without plugins. Unknown metadata collapses cleanly. No render operation writes or fetches.
- An optional timestamp is visibly distinguishable as chapter-relative or whole-book-relative. A note without one is first-class. Nothing changes progress based on note creation.
- Existing PDF references and local narration still pass their normal checks; Audible handling does not change Spotify audiobook refusals or claim support for other services.

For the pilot, success means Bryan can find the book, retain a thought, and later understand/revisit it with little friction. A percentage chart is not an acceptance criterion.

## 9. What would justify a second phase

If copying Audible notes proves burdensome, investigate a **read-only, explicitly requested import** of one chosen title. First validate a redacted sample against the actual account, marketplace, app version, and an existing edited clip. Imported data needs provider/edition identity, source item ID when present, position basis/units, captured timestamps, and honest missing-field handling.

A safe import is idempotent, preserves raw input for debugging, and writes only a separate managed region. Same-timestamp clips are not necessarily duplicates. An edited remote note is not permission to overwrite local authored reflections. Deletion or absence in a later remote response must not silently delete retained notes. Keep credentials in the host's secret storage, outside vault-synced Markdown. Never write remote listening positions, completion flags, or clips merely to make local links work.

A local-file export importer, if an actual export is available, could avoid storing an Amazon session in Bob. A private API importer could avoid audio download entirely. Neither requires creating a new player, downloading a recording, removing DRM, or transcribing an entire book. Those projects are outside the first-book need.

Unknowns to settle during implementation or the pilot: the exact purchased title/edition/marketplace, the listening device and app version, actual shared-URL forms, public metadata reliability, and how often Bryan wants notes. None prevents choosing the architecture; they do prevent promising automatic playback/seek/import behavior.

## Recommended solution

**Ship external audiobook references inside the existing Books workflow, with a small Audible adapter.** The complete first version should add the purchased title from its URL, avoid all fake-PDF assumptions, open the Audible source, preserve optional edition-aware location notes in ordinary Markdown, and use the existing reading task for status. Match the current Ref Card's visual language and keep its actions sparse.

Before creating the first reference, resolve “Four Thousand Miles” against the actual purchased title. Then listen. Use the first sessions to decide whether a one-way note importer earns its complexity. This gives Bob durable learning and useful organization immediately while leaving a familiar, capable player in charge of the listening experience.
