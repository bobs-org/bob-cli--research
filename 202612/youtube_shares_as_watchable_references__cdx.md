# Save the video, keep the reason

**Design research for `^youtube-ref-notes` · 19 December 2026 · cdx**

**Yes, build it.** A share should become one reference you can recognize, open in a single gesture and put next to the work it serves. Give it an ordinary Bob reading task and a small, annotatable video sheet in Highlights. Lead with **Watch on YouTube** everywhere the user comes to watch. The hardest part is recognizing the phone share without losing someone's own words.

Two findings change the implementation. **Neither of the two Keep notes exposed a link preview to Bob.** And **one of the two tasks has already been merged** into an instruction to show someone a video. A change to the host exclusions plus two calls to `bob ref create` would miss the original phone workflow and risk duplicating the work.

## What the task means in the live vault

I found the requested block at `[[bob#^youtube-ref-notes]]` at inspection time. Its Keep inbox address is stale. It asks for automatic capture, reliable YouTube → Keep → Bob sync, migration of both previous shares, and consideration of video-specific features. I followed the task links, children and Keep provenance with read-only `bob query` and `bob gkeep list -a -s keep`. The rows below are a snapshot, not selectors to run blindly later.

| Video | Evidence and intended home | What would be lost by creating a fresh task |
| --- | --- | --- |
| [CikQoscoTsQ](https://www.youtube.com/shorts/CikQoscoTsQ) · Keep REF `6b7420e` | “Credits to Gasisa AI …” in `[[bob#^goku-vs-satima]]`, `[?]`. Depends on `[[#^youtube-ref-notes]]`. The spelling **satima** is the real anchor. | Existing blocker, reciprocal Blocks projection, tags, Keep link and dependency identity `bob__goku-vs-satima`. |
| [zASe_52Wtfw](https://www.youtube.com/shorts/zASe_52Wtfw) · Keep REF `8317c68` | “This video hit me so hard 🥲” is the cancelled source `[[kelly#^video-hit-me]]`. Its live copy is a requirement under `[[kelly#^grim-reaper-video]]`, `[*]` “Show grim reaper video to Kelly!” | The purpose is showing it to Kelly. Counting the cancelled source as abandoned would be wrong. Counting its copy as a third capture would also be wrong. |

Both were created December 18 in Bob's local day. Both Keep originals are archived. I inspected only the relevant fields of their read-only adapter snapshot. Each is a personal text note with a nonempty title, one `https://youtube.com/shorts/<ID>?is=…` body line, no list items, attachments or labels, and **`links: []`**. Their Keep creation and edit instants match. Use that as evidence about these samples only. Equal timestamps do not prove that a title was generated.

A batched `bob ref find -i - -f json` on both original URLs plus both clean Shorts and both canonical watch forms returned six `not_found` verdicts with intake checked. This covers this host and those spellings. Other spellings still need the proposed ID-based inventory. I did not modify the vault, pull or archive Keep notes, or create references.

## Why the obvious patch fails

I replayed the two shapes with substitute share tokens, new note IDs and archive flags cleared, using a temporary vault, fake protocol-1 adapter and `bob gkeep list -s keep -f json`. The table records whether Bob planned a clip. The fixture performed no rendering.

| Body and title | Defaults | With `exclude_hosts: []` | Proposed |
| --- | --- | --- | --- |
| Single Short, blank title | Task | Clip | Video |
| Single Short, matching WebLink URL and title | Task | Clip | Video |
| Each of the real titled shapes, no WebLink | Task | **Task** | Check title → video for both tested examples |
| “Show this to Sam” as title, URL only, no WebLink | Task | Task | Check title → ordinary task on mismatch |
| Body contains URL and “tomorrow” | Task | Task | Ordinary task |

The first Short with `@bob` changed from `task` to `ref` in `bob capture-parse` when I emptied the exclusions. That alone would send it toward the article path. Three independent gates matter.

1. `src/native/url_routing/policy.rs` excludes `youtube.com`, `youtu.be` and subdomains by default. A user list replaces those defaults.
2. `src/native/gkeep/plan.rs::url_only_intent` and `link_title_matches` require blank, identical URL or matching preview evidence. `scripts/gkeep_adapter.py::shared_links` only exposes previews that exist. A YouTube share to the owner's Keep is different from a collaborator-shared Keep note (`shared: true`).
3. `src/native/highlights_ref/clip_url.rs` has special identities for other providers. Today a Shorts path, a watch query and a short URL can yield three keys for one video. Both explicit create and background ingest need a real video branch before generic fetch.

**Evidence boundary.** Code references use bob-cli `771b8610`, bob-plugins `6564c6bc` and bob-mac-capture `9c696cfa`. CLI probes used installed Bob `0.10.0+55.ge4fcad5`. The probes establish current behavior. The proposed flow still needs end-to-end testing. Both samples are Shorts. Other phone apps, locales and long-form videos still need live checks.

## The experience to design for

**On the phone**, use YouTube's normal Share → Keep → Save. No title editing or magic suffix. After the next successful Bob pull, the usual inbox shows one actionable row with a recognizable title. Moving that row to an area moves the reference's parent with it. Someone can still write “Show this to Sam” as the Keep title and keep an ordinary action.

**On desktop**, paste the link with the usual parent, e.g. `https://youtu.be/abcdefghijk?t=83 @work`. Preview says `Video · 1:23 → work`. Submission says `Queued video → work`. Use `Filed` only once a note exists. An exact repeat of a filed share says `Already in Work · Open note`, with the real residence, even if the new route differs. Reuse the existing parent picker/error for a new unrouted capture. Do not silently change direct capture's filing policy.

**On return**, the card should answer three questions at a glance. What is it? Why did I keep it? Where do I press play?

```text
  ▷   REF · VIDEO                                Kelly

      This video hit me so hard 🥲
      Alan’s TV  ·  YouTube Short  ↗

      [ ▶ Watch on YouTube ]     [ PDF ]         Next
  ────────────────────────────────────────────────────
  [*] Show grim reaper video to Kelly!
       ◇ This video hit me so hard 🥲          Keep ↗
```

This is the compact desktop design. The last two lines are the existing task embed and its requirement. The title and channel belong to the source. The imperative belongs to the user. For a timestamped talk, substitute the following controls and an example of user-authored Markdown.

```text
  [ ▶ Watch from 1:23 ]   From start ↗      PDF

  Moments
   1:23   The demo breaks when the connection drops.
   4:07   Compare this retry rule with ours.
```

- Reuse the Ref Card's ribbon, root hue, spacing, type scale, reading lane and stable slots. Use a small play icon and a filled accent action, quiet outlined PDF, tabular digits for times. A narrow card wraps actions below the title. Keep a visible focus ring and a text label, including “opens YouTube” for assistive technology. No giant red panel, animated poster, empty metadata rows, counter badges or fabricated duration.
- Paint from local fields. Use the same Video vocabulary in the Reading Board, keep its normal open-note gesture, and offer Watch directly. Keep Return in Bob Refs opening Highlights. Add an explicit Watch action for YouTube. Give the PDF a large clickable Watch link as well. A regular Markdown link immediately **after** the managed task embed still works on mobile and without plugins. On enhanced surfaces avoid showing duplicate primary buttons by styling that same link or suppressing only a verified generated copy while the card is present.
- Preserve Bob's lane language and normal completion gestures. A click never implies watching, progress, completion or a new Pomodoro. Watching is particularly weak evidence that the Kelly action is done.

### The special feature worth shipping

**A saved moment is a link you can explain.** [YouTube supports sharing a timestamp from mobile](https://support.google.com/youtube/blog/425735532/updating-how-you-share-video-moments?hl=en). [Reader's clickable, synchronized highlights](https://docs.readwise.io/reader/docs/faqs/videos) demonstrate the value of getting back to the right sentence. Bob can deliver the useful part with durable Markdown and no player state.

Keep the first shared offset as a start link. Add a small **Copy moment** action accepting `1:23`, `1:02:03` or a timestamped URL for the same ID. Preview the time and copy `[1:23](https://www.youtube.com/watch?v=abcdefghijk&t=83s)` for pasting next to a thought. Reject a different video, invalid components and overflow. Offer the original shared time as the initial value. Never pretend to know the current playhead. A user can put these links under `## Moments`, in a task note or anywhere else. Don't create an empty section or scan prose for clock-like numbers. Later, consider an explicit insert action if users actually keep pasting into the same place.

## Architecture choice

| Choice | Benefit | Cost and verdict |
| --- | --- | --- |
| Link in a task | Smallest change, works for authored reminders | No library identity, reference board, source card or annotation home. Keep as the escape hatch. |
| Standalone Markdown video reference | Fastest, no renderer, good long-term option for media | Would introduce another kind of first-class reference across dedupe, intake, status convergence, job results and Mac. Worth revisiting if media becomes a large library class. |
| Existing reference plus compact video PDF | Uses the same lifecycle as podcast dossiers, gives Highlights a real annotation target and a stable entry in Bob Refs | Costs an offline render, binary storage and sync. **Choose this for v1**, conditional on the sheet being useful and cheap. |
| Full player, transcript and generated summary | Potentially rich study surface | More permissions, brittle availability, noise for Shorts and substantial UI work. Defer. |

I created a synthetic `ref/videos/goku.md` in a disposable fixture with a matching parent task and no PDF. `bob ref list -R all` indexed it as modern and correctly reported the blocked row. Changing the fixture task to `[x]` produced `finished` with `status_sync: pending` against `status: ready`. The usual PDF scan would have no PDF to settle. `highlights_ref/sources.rs::legacy_hits` and `url_routing/verdict.rs` treat a PDF-less hit as legacy for ingestion. `Sources/RefsCore/RefsModel.swift::RefItem.make` drops rows without a safe PDF path. A fake `source_pdf` would break navigation.

**Make the sheet earn the click.** Print one bounded, text-selectable page using the offline dossier renderer. Top line shows YouTube and the channel when known. A prominent title and Watch link follow, then the optional shared time, a human-readable canonical URL and enough open space for a sticky note or pencil annotation. When there is no artwork, use a simple play glyph and typography. Keep it beautiful without network images. Preserve the existing Highlights marker and return links. Test a real click in Highlights and a round trip of one sticky note. Never print the entire YouTube site, comments or a fabricated synopsis. If a long title or font fallback overflows, collapse decorative whitespace before trimming display text. Preserve the full title in the reference.

## Implementation contract

### One source identity, several ways to open it

Introduce a pure parser adjacent to `highlights_ref/spotify.rs`. Classify a link as **other provider**, **unsupported YouTube target**, or **video** with case-preserved ID, input presentation and optional start seconds. Keep unsupported YouTube out of the generic article path. The following is a proposed acceptance policy, not a claim that all future YouTube URLs have this grammar.

| Input | Treatment |
| --- | --- |
| `youtube.com/watch?v=ID`, `www.` or `m.` variants, `youtu.be/ID` | Single video |
| `/shorts/ID`, `/live/ID`, `/embed/ID` on those YouTube hosts, `www.youtube-nocookie.com/embed/ID` | Same identity. Remember a Shorts share as a display/open preference. A live address is a link, with no claim that it is live now. |
| Watch with `list`, `index`, `si`, `is`, `feature`, `utm_*` or a timestamp | Identify the video alone. Drop playlist and tracking context. Parse timing from the original before cleaning. |
| Channel, handle, search, playlist only, clip, redirect, Music, unsupported subdomain, malformed or conflicting IDs | Stay an ordinary item in automatic capture. Explicit create explains that Bob needs a single video. |
| Credentials, nonstandard ports, ambiguous escaped separators, extra path segments, non-HTTP(S), deceptive suffixes | Never grant video behavior. Retain existing validation for unrelated hosts. |

- Start with ASCII `[A-Za-z0-9_-]{11}` as a conservative admission check. Parse URL components, require a single unambiguous ID and allow at most one trailing slash. Test conflicting query/path IDs, repeated `v`, case changes, lookalikes and private-host inputs. Match hosts exactly after safe normalization. A video ID is case-sensitive even when a filesystem is not.
- Canonical `source_url` and dedupe key are `https://www.youtube.com/watch?v=<ID>`. Keep the original host for exclusion checks **before** aliases collapse. Normalize historical stored URLs and queries using the same parser in both `validate_and_clean` and `dedupe_key_for`. Verify `ref find`, library verdicts, queued PDF markers, pending jobs, in-draft repeats, create and intake all agree. Use the existing global stem allocator, a readable title stem and collision handling. The reference `id` follows its stem. The case-sensitive video ID lives in the URL.
- Accept `t=83`, `t=83s`, `t=1m23s`, `start=83` and `#t=1m23s` using checked integers. Zero means the beginning. On ambiguous or bad times, retain the video, show a warning and omit the offset. For positive time use a **watch** link with `&t=83s`. A plain Short can open as `/shorts/ID`. Offset support in external clients is best effort. Always offer From start for a timed link.
- Carry a normalized optional `youtube_open_url` through the marker to frontmatter only when it differs from `source_url`. Validate that both name the same video before linking. Treat it as a read-only capture fact, register it with the marker field list and property ownership rules, and include it in round-trip tests. Avoid additional mutable playback fields. If Source changes, invalidate any mismatched open link. Keep the birth Markdown link in the user's body outside the managed Highlights span, and update only a proven untouched generated link on an explicit source edit.
- **First capture owns the default.** Repeats never move, reopen or overwrite it. For a repeat with a distinct time, return the ready-to-copy moment link even on an existing or queued result. On unattended Keep, never archive away a distinct time as a plain duplicate. For v1, preserve it in the normal Keep task path with the timestamped URL and existing ref link when known. Report `Saved a new moment as a task`. This deliberately spends an ordinary task on new context and avoids background edits to authored notes. Collapse exact replays using the Keep journal. Revisit an append-only Moments action if repeat sharing proves frequent.

### Recognize titled Keep shares without swallowing instructions

This is the design decision most likely to determine whether Bryan trusts the feature. **A URL-only body with a title and no WebLink is a candidate.** Keep the title until the source can be checked. The local parser cannot distinguish two identical note structures by intent.

1. Preserve current planning order for archive, selection, pinned/shared state, attachments, lists, existing task evidence, revision and journal recovery. Preserve the ordinary single-URL grammar including optional `%l` and trailing `@route`. Admit the new candidate only for a single recognized video, no extra prose, no conflicting link evidence and one single-line title without another URL. Allow emoji and hashtags. Never apply this exception to arbitrary sites. Multi-item direct drafts retain their current item boundaries.
2. A blank title, identical URL or matching WebLink remains conclusive offline. For a titled candidate, `list` and `pull -d` should show **Check video title → gkeep_inbox · otherwise task**. Expose uncertainty in an additive preview field. No YouTube calls on parse, list, dry run, redraw or per-keystroke paths. Keep list still obtains its usual Keep snapshot.
3. At actual pull, before consuming a duplicate or choosing the final clip set, compare the title with the same video's trustworthy provider title. Use one bounded lookup per identity per pull, shared with rendering. Fold whitespace and case as `link_title_matches` does, preserve emoji, punctuation and hashtags. Require equality. A mismatch becomes the original task with its full body and Keep link. Do not classify by hashtag density, language, imperative verbs or creation time. **Run this check even on a library hit** so an instruction attached to a known video survives.
4. When title verification alone is inconclusive from a transient failure, leave the note in Keep with an actionable retry result. For a definitive unavailable response, preserve the ordinary task and explain the fallback. Support `bob gkeep pull -R -i <REF>` for immediate task capture. Once it is an unambiguous share, loss of optional metadata need not prevent filing. A title change, localization or continually unavailable provider can reduce automatic filing. Even exact equality is only a heuristic. Preserve the title as the source title and retain the Keep backlink. Do not silently drop unmatched labels or other user context. For video candidates, route labeled notes through ordinary task handling until lossless support exists.
5. Reuse `gkeep/pull.rs` parent choice, clip processing and archive guard. A valid route wins, then explicit parent, interactive choice or `gkeep_inbox`. Keep's selected task parent must not drift to `mac_inbox` due to a lost route. Preserve existing Keep provenance in the journal. For new tasks, pass the validated Keep backlink through immediate birth or a durable local intake record keyed by PDF digest. On repeated shares retain journal evidence without rewriting an existing task. Avoid putting a private Keep URL on the rendered page.

### Metadata and network policy

A direct public [YouTube oEmbed](https://oembed.com/) probe with each canonical watch URL returned HTTP 200. It returned **DaGr8Vi** and **Alan’s TV** as `author_name`, and titles matching both archived Keep titles including the emoji and the repeated spaces in the first. A third probe using the specification's example video also succeeded. None returned duration, upload date, chapters or a transcript. The endpoint worked for these samples and can still fail for other videos or hosts.

Use a fixed HTTPS endpoint with a generated watch URL, JSON only, no cookies, bounded response size and a short total deadline (start with 3 seconds and 64 KiB). Use Bob's guarded fetch path and refuse cross-host redirects. Accept only the expected video/provider shape and safe text. Ignore returned HTML, scripts, player attributes and arbitrary asset URLs. Escape independently for YAML, the PDF marker, Markdown, task aliases, links and rendered HTML. Test line breaks, `#task`, `[[links]]`, `^`, pipes and emoji. Do not leak hashtags into newly generated task tags. Preserve original migration tags.

Prefer explicit title and author overrides, then provider values, then a confirmed share title, finally `YouTube · <ID>`. Show one quiet metadata warning when degraded. A denial can have several causes. Say “Metadata unavailable” instead of diagnosing deletion. Never bypass access controls or mark the video as watched. Keep unlisted links within the private vault and the provider request, and keep share tokens out of new permanent URLs and diagnostics.

[YouTube's videos resource](https://developers.google.com/youtube/data/reference/rest/v3/videos) can add duration and description if demand justifies credentials and a review of [API data retention and display rules](https://developers.google.com/youtube/terms/developer-policies/). Avoid making those fields a requirement for a permanent PDF. Review provider terms for the actual integration before storing provider data or imagery. [Caption download requires edit permission](https://developers.google.com/youtube/data/reference/rest/v3/captions/download), and [embedded playback can fail for disabled embeds or missing client identification](https://developers.google.com/youtube/iframe_api_reference#onError). Skip transcript scraping, audiovisual downloads, cookies, automatic summaries and the always-on iframe. Later, user-provided timed text could power a linked transcript without blocking birth.

## Where the change belongs

Paths in this table are relative to `src/native/` unless marked otherwise.

| Seam | Change and constraint |
| --- | --- |
| `url_routing/{intent,policy,verdict}.rs`, `highlights_ref/{clip_url,sources}.rs`, `ref_library/identity.rs` | Introduce `video` as route hint and `videos` as the default reference type. Remove YouTube only from the built-in blanket exclusion and reject nonvideo targets explicitly, even with an empty exclusion list. Honor both toggles, explicit host overrides, invalid-config fallback and `-R`. Show effective policy in doctor. Test exclusions against the input host and canonical target so aliasing cannot undo an opt-out. |
| `capture/plan.rs`, `ref_jobs/worker.rs`, `gkeep/{plan,pull,model}.rs` | Preserve the original input separately from identity through the spool, fallback and retry. Include the offset in fallback links. Decide titled candidates before final parent prompts and archival. Report the final route in JSON. Ignore `%l` with a single video-specific hint before any listen configuration check, including unchanged hits. |
| `highlights_ref/create.rs` and `highlights_ref/ingest.rs` | Explicit create does **not** call `ingest_url`. Share one typed video builder and use it from both paths, as for `create/podcast_route.rs` and `podcast/dossier.rs`. Branch before article fetch. Reject incompatible `-L`, HTML replay and mixed collections early with a useful message. Support normal parent, title, author, date and stem options. Refuse unsupported replacement modes before mutation. |
| `scripts/web_clip/web_clip_render.py` and `highlights_ref/{stamp,intake,reading_plan,sync}.rs` | Render a dedicated offline payload. Use the existing link gate, PDF marker, source preservation, collision checks and typed intake outcome. Persist exact render inputs as the existing source-store contract requires. Use `v2_birth_body` for the ordinary H1, blank, embedded parent task, then Watch and the existing Highlights region. Preserve authored text and annotations on subsequent scans. |
| bob-plugins `bob-ledger-tools/src/240v-*`, `249q-*`, `249r-*`, `242-*` through `244-*` | Add the Video word and icon to the shared vocabulary. Model Watch alongside the existing PDF and Listen accessors. Reject unsafe or mismatched URLs. Render in Live Preview, Reading and the board. No new hover fetch or subprocess. |
| bob-mac-capture `Sources/CaptureCore/CaptureRefPresentation.swift` and `Sources/RefsCore/` | The route hint already decodes as a String and the default chip capitalizes unfamiliar hints. Verify Video, destination and ignored-listen copy against real JSON. Add a Video label and explicit Watch affordance on a safe source URL. Keep Swift a thin client. Test fallback with older Bob. |

Keep the machine ingest lock and under-lock dedupe recheck. Add an identity recheck after pre-sync under `bob_sync.lock → scan.lock`, including at queued drain. If another host already filed the ID, reuse the winner and report any context conflict. Local locks cannot exclude two simultaneous offline hosts. Detect colliding identities after sync, keep both sets of user notes safe and surface a repair diagnostic. Never silently pick a winner by title. Track legacy-only hits and queued marker hits through the existing respective policies.

Follow `docs/ref-jobs.md` and `docs/gkeep.md` for recovery. Direct capture queues a worker and falls back to a URL task with retry information on failure. Keep clips inline. Its successful created, known or safely queued outcomes journal `ref_created` for the exact Keep ID and fingerprint before guarded archive. Respect `--no-archive`. Keep retryable failures upstream. Permanent failures go through verified task fallback. If ingest stopped between moving a PDF and creating a note, report **Incomplete** and surface full-scan recovery. Never claim a note exists because a PDF was staged. A replay of a journaled outcome must not create a second task. An edited Keep note must pass through revision handling.

## Migrate the two real shares

**Run a two-entry, dry-run-first adoption after the product changes land.** Use a separate guarded migration, never a global sweep, an unarchive/re-pull or a pair of blind creates. Build a fresh map from Keep identity, video ID and task structure. Show a diff and count the active owners. Re-resolve relocated and archived tasks. Stop a row on ambiguous targets, edited intent, missing evidence, a dirty destination, an unexpected pre-existing bundle or a new merge. Ask for a choice only on a real conflict.

### One subtlety to fix before moving these rows

The existing birth machinery can adopt a unique external task. `ref_tasks/walk.rs` even indexes a full `[[ref/videos/stem|…]]` target before its note exists. `highlights_ref/reading_plan.rs::select_birth_task` can choose an existing task instead of inserting one. **Adoption alone does not ensure future moves work.** Both original IDs lack the usual `ref-` prefix.

I checked two otherwise identical blocked scratch tasks with a full reference link and matching managed embed.

| Probe | `^goku-vs-satima` | `^ref-goku` |
| --- | --- | --- |
| `bob ref list -R all` | Selected, blocked | Selected, blocked |
| `bob ref reparent goku dest -d -f json` | Plans new parent and embed | Plans new parent and embed |
| `bob task move bob dest -b ID -d -f json` | Repairs link but **`ref_parents: []`** | Plans one reference parent change |

This is visible in `task_move/plan.rs` around 1210, `ref_residence.rs::parse_reading_task_line`, and the plugin twin `bob-navigation-hotkeys/src/251-task-move-residence.js`. Keep the old block IDs for these adopted rows. Extend the two movers together to accept a nonstandard ID **only** with exact `#ref`, a first full reference link, a unique live binding and a matching managed embed in the preimage. Preserve the existing fast path for generated `^ref-…` IDs. Add positive and negative cases to the shared residence vectors and exercise link rewrites, archive, restore, reparent, reopen and undo. Keep arbitrary loose links inert. This is a real compatibility cost for preserving old links. If that proof cannot be made reliably, pause adoption and preview a complete ID remap with inbound links and dependency fields accounted for.

### Per-row behavior

- **Bob.** Upgrade the existing root in place with `#ref` and a title alias to the video note as first wikilink. Retain `^goku-vs-satima`, Keep evidence, original URL, tags, dates, inline fields, child order and Depends-On line. Preserve `[?]` while the prerequisite is open, with an open reference status such as `ready`. Let normal reconciliation resolve the blocker when the feature task closes. If the prerequisite already closed, preserve the fresh live state.
- **Kelly.** Adopt **`^grim-reaper-video`**, preserving the words “Show grim reaper video to Kelly!” as the task's visible link alias and preserving `[*]` / `next` if still current. Title the reference with the video title. Keep the live requirement, nested URL, Keep backlink and merge relation intact. Leave the cancelled `^video-hit-me` byte-for-byte alone. Do not mark the requirement done. In this choice the task tracks the intended use of the video. Completing it will count as finishing that reference. If independent viewing history is essential, the alternative is a separate watch task plus a plain backlink, at the cost of another open item. I favor one existing action.

Stage each sheet outside automatically drained intake until the adoption can be applied. Inside ordinary intake locks and after pre-sync, verify the entire expected task block, note preimage and exact source identity. Follow the guarded edit precedent of `highlights_ref/intake.rs::EventRootEdit`, with a distinct typed task edit. Plan against the proposed task text and final note path. Require **adopted**, the original block ID, matching parent and correct open status. Refuse fresh-insert fallback. Publish the parent edit, note, PDF and source together in one scoped commit per video. On refusal, keep the original task intact and do not leave a free-running PDF that a later drain could turn into a second owner. On interruption, recover from recorded preimages and observed outputs before retrying.

Verify exactly two canonical references, two already-existing owners, zero additional open tasks, no new merge links and no edited Keep history. Repeat the migration preview for zero changes and run a scan preview for zero repairs. Save scoped preimages and commit IDs. Roll back by a guarded scoped revert only while the written files still match. If annotations, links or subsequent user edits have landed, preserve them and reconcile explicitly.

## Evidence and acceptance

Relevant repository contracts are `docs/ref.md` (identity and routing), `docs/gkeep.md` (URL-only rule and receipts), `docs/ref-jobs.md`, `docs/highlights-create.md` (Spotify and sources), `docs/highlights-ref-sync.md`, `docs/reference/plugins/ref-card.md`, `docs/task-merge.md` and `tests/fixtures/ref_residence/vectors.json`. Preserve the governing choices in `decisions:references-are-ingested-at-birth`, `decisions:reference-sources-are-preserved-write-once`, `decisions:reference-ids-follow-file-stems`, `decisions:reference-renames-keep-identity`, `decisions:reference-parent-is-projected-eagerly`, `decisions:open-pdf-writes-are-coordinated`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:card-editors-cover-authored-type-fields`, `decisions:task-lanes-are-sticky`, `decisions:task-deps-are-depends-on-links` and `decisions:task-reqs-are-met-with-their-task`.

I would ship in this order, with the default route enabled only after the first three checks pass.

1. **Identity and sheet.** Shared vectors across parser, jobs, create, find, dedupe and intake. Compare canonical, shortened, timestamped and Shorts URLs. Include malformed IDs, exclusions, playlists, tracking tokens, private hosts, case-only differences, duplicate pending items, unsupported flags and ordinary article/Spotify/Audible regressions. Check first and repeat render, marker round trip, source digest, PDF size, one-page fit, offline readability and link targets.
2. **Keep and crash recovery.** Replay the two real shapes with sanitized test IDs. Include changed titles, absent or conflicting previews, duplicate plus custom instruction, labels, shared notes, attachments, pins, route, `-R`, `%l`, 403, 429, timeouts, malformed JSON, offline renderer failure, changed-during-archive, crash after staging, crash after journal, queued drain and a second host. Assert exact task, reference, receipt and archive counts. Use recorded fixtures for CI. Before release, make one fresh end-to-end phone share of a Short and one timestamped long video on the actual device.
3. **Interaction.** Check a narrow mobile note, desktop light/dark, keyboard only, missing plugin, slow report, empty metadata, long hashtag title, emoji, screen-reader labels, Watch from time and From start. Verify no network work during typing or card paint. Measure capture lanes before and after with `scripts/dev/bench_capture` and `Scripts/capture-perf-report`, retaining the 150 ms settled-preview p95 budget. Verify Mac decoding, build and test on macOS if Swift changes. Test one annotation through Highlights and confirm opening the player changes no task state.
4. **Migration.** Pass the two-owner dry run, move parity, fault injection, rollback and zero-change rerun before applying to live data. Review the first dozen real shares for unwanted task conversion, duplicate rows, metadata misses and whether anyone actually opens the sheet. If nobody uses it and print overhead dominates, revisit a native media reference across all clients.

## Changes to the request

- Narrow “a YouTube URL is detected” to **one video as the capture item**. Prose with a URL remains a task. The special Keep title check covers the phone workflow while protecting personal instructions.
- Treat Shorts and full videos as one source class. Route by ID, preserve first playback context, and surface meaningful repeat timestamps without another reference.
- Migrate the two **live uses**. Preserve the cancelled merge record, avoid an extra watch queue and never infer completion.
- Spend the first release on one-click Watch, shared times, copyable moment links and a compact, annotatable sheet. Defer automatic transcripts, summaries, channels, playlist import, embedded players, downloads and progress tracking.

## Recommended solution

Build **Video** as a normal Bob reference with a YouTube-specific parser and small offline-rendered sheet. Put **Watch** first, keep the reason visible in the existing task, and make a timestamp as easy to reuse as a Markdown link. Verify ambiguous Keep titles only at import. Prove the route with the two no-preview Shorts, then adopt their actual owners under guarded intake. The success test is simple. After sharing from the phone, Bryan should find one useful action where he expects it, open the right moment in one gesture and still know why he saved it.
