# YouTube ref notes

**Question.** `bob#^youtube-ref-notes` asks for a YouTube reference that appears on its own when a capture or a Google Keep share contains a YouTube URL, plus special behavior that makes those notes worth keeping. The two shorts already filed as tasks should move into that library.

**Answer.** Yes. Build it as a sibling of the Spotify episode route: one video id, one designed dossier PDF, one reading task. Leave every other YouTube link as a task. Do not clip the watch page as an article, do not download the video, and do not sweep the vault.

The task now lives on `bob.md` (routed out of `gkeep_inbox.md` on 2026-12-18). Its text is: "Add support for YouTube ref notes that are added automatically when a YouTube URL is detected in a capture." The notes under it say the share-to-Keep path must work, the two earlier Keep videos must be migrated, and the ref itself needs special behavior.

## Verdict

The idea is sound because Bob already turns one public work into a library note with a parent, a reading task, a Highlights PDF, and a ref card. A YouTube video is that kind of work. The plan as written is too wide in one place and too thin in another. "Any detected YouTube URL" would swallow citations and errands. "A ref note" with no dossier would be a bare link wearing a library badge.

File a video only when the link names one video and the capture or Keep note is that share. Print a poster dossier from official oEmbed data. Enrich duration and description only when a Data API key is configured. Adopt the Goku task as the reading task. Keep the Kelly errand, and give that video its own reading task.

## What happens today

Bare public links become references. `bob capture` of a bare URL queues an offline job (`docs/capture.md`, "Saving links to your reading queue"). `bob gkeep pull` clips a URL-only note during the pull (`docs/gkeep.md`). Extra words, a child line, a second link, or a capture marker keep the item a task. Submit does not touch the network. Bob Mac Capture only renders what `bob capture` returns (`decisions:mac-capture-is-a-thin-client`).

`youtube.com` and `youtu.be` are default exclude hosts, grouped with Google, GitHub, and X as "reminders, tools, or login-walled pages" (`src/native/url_routing/policy.rs`). Subdomains follow the host, so `m.youtube.com` and `music.youtube.com` are excluded too. `tests` in `src/native/capture_language/tests/ref_grammar.rs` lock this: a watch URL stays a task under the default policy. The same test shows that emptying the exclude list makes that URL a reference item. The classifier has no YouTube hint, so the only remaining hint is `article` (`src/native/url_routing/intent.rs`). An article clip of a watch page is a player shell, a consent wall, or a login wall. That is the wrong patch.

Spotify and Audible are the pattern to copy. `policy.admits` takes an episode or a book and refuses the rest of those sites. Episodes print a dossier (`podcast_episode` payload: cover, show, duration, notes, chapters, optional transcript) through an offline render, then stamp and ingest it. Missing cover art is a warning, not a failure. `highlights.podcasts.enrich` defaults to `auto` and gives up at 45 seconds. `%l` on an episode is ignored because the episode is already audio.

Keep's URL-only rule is also narrow (`url_only_intent` in `src/native/gkeep/plan.rs`). The note must be plain text, unshared, and free of attachments. The body must be the URL, optional `%l`, and optional trailing `@route`. A non-empty title qualifies only when it is the URL or it matches Keep's WebLink title after whitespace is collapsed and case is folded. The fixture `"excluded" / https://www.youtube.com/watch?v=x` is required to stay a task. A note titled "My take" stays a task. A note with one image stays a task.

A filed reference is PDF-backed. The ref card reads `title`, `author`, `source_url`, `published`, and a positive `duration_minutes` (`docs/reference/plugins/ref-card.md`). The Listen chip opens companion audio, or `source_url` when the note has a narrator or a Spotify episode URL. There is no Watch chip. `duration_minutes` cannot show a short under one minute. The creating host files the note under the sync and scan locks (`decisions:references-are-ingested-at-birth`). The render input is write-once under `.bob/ref-sources/` (`decisions:reference-sources-are-preserved-write-once`). The reading task's note is the reference's parent (`decisions:reference-parent-is-projected-eagerly`). The id follows the file stem (`decisions:reference-ids-follow-file-stems`).

`youtube-nocookie.com` is not in the exclude list. An embed URL on that host can already be classified as an article.

## The two shares

Both notes were YouTube-to-Keep shares. Both bodies are one shorts URL plus an `is=` tracker. Both titles are the creator titles, not captions Bryan wrote. oEmbed on 2026-12-19 returned the same titles for the watch URL, the shorts URL, and `youtu.be`.

| | Goku short | Grim-reaper short |
| --- | --- | --- |
| Video id | `CikQoscoTsQ` | `zASe_52Wtfw` |
| Open task | `bob#^goku-vs-satima`, blocked on this feature | `kelly#^grim-reaper-video` |
| Earlier task | none | `kelly#^video-hit-me`, canceled, merged into the errand |
| oEmbed title | `Credits to Gasisa AI #shorts #shortvideo  #goku  #saitama` | `This video hit me so hard 🥲` |
| Vault title | same words, single spaces | the canceled task used this title; the open task is now "Show grim reaper video to Kelly!" |
| Channel | DaGr8Vi (`@dagr8vireactz`) | Alan’s TV (`@AlansTV-19`), trailing space in oEmbed |
| oEmbed thumb | `hqdefault.jpg`, 480×360, about 10 KB | `hqdefault.jpg`, 480×360, about 12 KB |
| Sharper frame | `maxresdefault.jpg` 1280×720; `oar2.jpg` 720×1280 | `maxresdefault.jpg` 404; `oar2.jpg` 566×602 |

`fold_title` would treat the Goku vault title and the oEmbed title as the same string. The grim canceled title matches oEmbed exactly. Bryan rewrote that task after the pull. The open sentence is newer intent.

The logged-out watch HTML (YouTube web client `2.20261217.11.00`) contains `ytInitialPlayerResponse` and does not contain `lengthSeconds`, `shortDescription`, or `captionTracks`. A parser aimed at the old player-response shape would miss duration, description, and captions. oEmbed has title, channel, channel URL, and a thumbnail. It has no duration, description, or publish date.

Neither filed task has a copied Keep image. A later share still might. One image is enough, under today's rule, to force the whole note to stay a task.

## Is this a good idea?

Yes. The share path is the same shape Bob already files for essays and episodes: one work, one link, a title Keep copied from the page. These two titles are the proof. The library then gives Bryan a parent, a reading task, dedupe, a ref card, and a Highlights page. A raw URL under a task does none of that, which is why the Goku note is blocked on this feature.

The valuable special behavior is identity and a poster, not a player inside the vault. Shorts are short. Their title and frame are the note. A transcript can wait. A 15-second auto-caption is a poor thing to highlight, and the watch page no longer exposes caption tracks in the sample above.

I would not take a different product approach. I would narrow the trigger and reuse the episode dossier instead of inventing a second library.

## Requirement adjustments

These change the task's wording. Each one is deliberate.

1. **Only one video, and only a bare share, files a reference.** "Detected in a capture" should mean the existing bare-URL capture item, plus the Keep share shape below. A sentence, a child bullet, a citation, a playlist, a channel, a search URL, or a clip id stays a task. No background ref is created beside that task. The extra-words rule is what keeps "Show grim reaper video to Kelly" from becoming only a library row.

2. **Admit videos the way episodes are admitted.** Remove `youtube.com` and `youtu.be` from the default exclude list and accept a URL only when it names one video id. Channels, search, feeds, and playlists without a video id stay tasks. Deleting the exclude entry and doing nothing else files watch pages as articles. `youtube-nocookie.com` embeds should be claimed by the same parser so they stop falling through to the article clipper.

3. **Widen the Keep rule for this host only.** A title other than the URL still qualifies when the body is one video URL. One image attachment does not disqualify it. Two images, a list, a shared note, or any other body text still stay tasks. If the folded title differs from the oEmbed title, keep the Keep title as a note on the reading task. If it matches, drop it. That preserves a real caption and drops the duplicate creator title.

4. **Migrate two tasks, not the vault.** `videos.md`, `nvim_ref.md`, `dart.md`, and the YouTube search template in `goog.md` stay where they are. One ref per video id. Adopt `bob#^goku-vs-satima` as the reading task and drop its dependency on `^youtube-ref-notes` once the ref exists. Leave `kelly#^grim-reaper-video` as the errand, create the grim reading task from the oEmbed title, and link the errand to the ref. The canceled `^video-hit-me` must not create a second ref.

5. **Do not download the video or make chapters into a book.** `%l` is ignored with a fixed sentence, same as a Spotify episode. Chapter timestamps, when enrichment has them, are lines on the poster that open YouTube at that time. `decisions:books-are-read-chapter-by-chapter` stays about books. Its reopen condition is a request for chapters on another reference type. This design does not make that request. A video is one watch, not a project of chapter tasks.

6. **oEmbed is enough to file.** Duration, description, publish date, and transcript are enrichment. A missing frame is a warning and a typographic panel. A missing title from oEmbed is a failure and uses today's permanent-failure task. No API key is required for the share to work.

7. **The library type is `videos`.** Do not revive `videos.md` or zorg `type::video` rows. YouTube is the source, the way Spotify is the source of `podcasts`.

8. **Shorts need a seconds field.** The ref card should render `duration_seconds` as `m:ss` or `h:mm:ss` when it is present, and keep today's `duration_minutes` wording for everything that already has it. Writing `duration_minutes: 0` would show nothing useful. Until a duration is known, the card omits it.

## Rejected approaches

- **Drop `youtube.com` from the exclude list and use the article clipper.** The open-policy capture test already turns that URL into a reference, and the hint would be `article`. The watch page is not an article.
- **Scan every task body and auto-file any YouTube URL found there.** That fights the extra-words rule and would touch incidental links the next time those notes were rewritten. The Kelly errand is the case this would get wrong.
- **A Markdown note with an embedded player, and no PDF.** The ref card, the scan, the source store, and the Refs panel page-1 thumbnail are built around a PDF. A second, PDF-less library would not show up there.
- **Download the file with yt-dlp into the vault.** The vault would sync a media library. The podcast route already proved a dossier is the durable object.
- **Require yt-dlp, or scrape `ytInitialPlayerResponse`, for the basic note.** The 2026-12-19 watch HTML does not carry `lengthSeconds` or `shortDescription` in the player blob. The basic note would depend on a shape YouTube has already left.
- **A `videos` album of record notes.** Records are right for a channel Bryan follows. They are the wrong grain for one watch with a reading task and highlights. A channel record can be a later idea. It is not this task.
- **Book-style chapter tasks.** Cited above. Podcast chapters already show the lighter pattern: times on the dossier, links back to the source.

## Recommended solution

```mermaid
---
title: "Which YouTube links should become references?"
accTitle: "Recommended YouTube routing"
accDescr: "A YouTube link becomes a video reference only when it names one video and the capture or Keep note is a bare share. Converging arrows mean any: a non-video link or a video link inside a larger item stays a task."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**One video id?**`"}}
  Q2{{"`**Bare share?**`"}}
  TASK["`**Stays a task**<br/>Channel, sentence, citation`"]
  REF["`**Video reference**<br/>Dossier and reading task`"]
  Q1 -->|No| TASK
  Q1 -->|Yes| Q2
  Q2 -->|No| TASK
  Q2 -->|Yes| REF
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2 decision
  class TASK muted
  class REF outcome
  class REF proposed
```

*A YouTube link becomes a video reference only when it names one video and the item is a bare share: the URL, an optional title, an optional route, and at most one preview image. Converging arrows mean any. A channel, a playlist, a search, a clip id, or a video link inside a sentence stays a task.*

Rendered with Mermaid CLI 12.0.0 at 538.7 × 538 px, fit 100%.

### Identity

Accept an 11-character id (`A–Z`, `a–z`, `0–9`, `_`, `-`) from:

- `youtu.be/<id>`
- `youtube.com/watch?v=<id>`, including `m.` and `music.`
- `youtube.com/shorts/<id>`
- `youtube.com/embed/<id>` and `youtube.com/v/<id>`
- `youtube.com/live/<id>`
- the same paths on `youtube-nocookie.com`

Canonical URL and dedupe key: `https://www.youtube.com/watch?v=<id>`. Shorts, `youtu.be`, mobile, music, and nocookie embeds are one reference. Drop `si`, `is`, `feature`, `pp`, `ab_channel`, and `utm_*`. `list` and `index` do not create another reference and are not part of the key. `t=` or `start=` is a shared moment, stored beside the key the way a Spotify episode stores `?t=`, and the canonical key ignores it.

`form` is `short` for a `/shorts/` path, `live` for a `/live/` path, and `video` otherwise. The form comes from the URL, offline, so a short can wear a SHORT kicker before any duration is known.

Refuse, and leave the item a task, with a short hint where it helps:

- playlist, channel, `@handle`, `/c/`, `/user/`, `/feed`, `/results`, search
- `/clip/<id>` in this version: "copy the video link, not the clip"
- anything that does not parse as one video

### Capture and Keep

A bare video URL is a `kind: "ref"` item with `route_hint: "video"`. Parent rules stay as they are, including `ref_parent_required` when a new URL has no home. `@route`, `@@route`, `-r`, and `@mac_inbox` behave as they do for essays. Display form is the canonical watch URL with the tracker query removed. Both sample URLs fit in the 60-character display budget.

`%l` plans no listen job. Human and JSON output say: `YouTube videos play on YouTube · %l ignored`. Mac already turns an unknown `route_hint` into a capitalized chip (`CaptureRefPresentation.routeHintChip`), so `"video"` renders as "Video" without a decoder change. The preview sentence can keep "reading task lands in …". That sentence is still true.

Keep uses the same admit rule inside `url_only_intent`, with the widening in adjustment 3. Parent selection is unchanged: note `@route`, then `-P`, then the prompt, then `gkeep_inbox`. Pull still clips inline and does not queue a background job. Retryable oEmbed failures (network, 408, 429, 5xx) leave the note in Keep. Permanent failures (401, 403, 404, and other definitively bad replies) write the warning task and the `bob ref create` retry line, then archive, matching the current matrix.

Capture of a larger item does not grow a side-effect job. Preview stays something Bob can explain in one line.

### Dossier

Add a YouTube route beside `create/podcast_route.rs`. Default ref type `videos` (`lib/videos/<stem>.pdf`, `ref/videos/<stem>.md`). The stem comes from the collapsed title, with the video id as the fallback when the title is empty. Rename stays on `bob ref rename`.

Metadata ladder:

1. **oEmbed** `https://www.youtube.com/oembed?format=json&url=<canonical>`. Fail closed without a title. Title, `author_name`, and `author_url` are the note's title, author, and channel link. Collapse whitespace. Trim the channel name. This step is what makes the Goku and grim titles resolve, and it worked for watch, shorts, and `youtu.be` on 2026-12-19.
2. **Poster frame**, fail open. HEAD `i.ytimg.com` and take the first 200. Shorts: `oar2.jpg`, then `sddefault.jpg`, then the oEmbed thumbnail. Other videos: `maxresdefault.jpg`, then `sddefault.jpg`, then the oEmbed thumbnail. Do not prefer oEmbed's `hqdefault.jpg` when a larger frame exists. Both samples' oEmbed thumbs are 480×360 letterboxes. Place the chosen file at its real pixel ratio. Grim's `oar2.jpg` is 566×602, not a tall 9:16 frame. Goku's is 720×1280. Do not crop.
3. **Optional Data API**, silent unless configured. `highlights.youtube.api_key` plus `highlights.youtube.enrich: auto|off`. Default is off, and off with no key prints nothing. `auto` calls `videos.list` for `snippet` and `contentDetails` (one quota unit). Fill `duration_seconds` from the ISO-8601 duration, `published`, and the description. On failure, one `warning:` line, and the ref still files. Parse chapters only from description lines that start with a timestamp. Cap the chapter list. Do not import comments, view counts, or related videos. Those rot or crowd the page.

No transcript in this version. The payload should leave a null transcript slot in the same spirit as the podcast dossier, so a later enrich can add timestamped paragraphs without a new note type. When that exists, label automatic captions as automatic.

The page is one poster, printed through the same offline render path as an episode dossier, so Highlights and the Refs panel page-1 thumbnail keep working (`docs/refs-inspector.md` already treats a podcast's page 1 as its dossier card).

Top to bottom:

- The frame, centered, hairline border. Shorts are capped near half the text height. Watch frames use the text width. A missing frame becomes a flat panel with the channel's initial.
- On the frame, a SHORT or LIVE kicker when `form` says so. A duration pill only when `duration_seconds` is known (`0:18`, `12:04`, `1:02:13`).
- The title.
- The channel byline, linked to `author_url`.
- One line, "Watch on YouTube", to the canonical URL. With a shared moment, the link includes `t=` and the line reads "Starts at m:ss".
- The description, only when enrichment returned one. A trailing hashtag run moves to one muted line. The Goku title itself stays intact, hashtags included, because that is the creator's title.
- Chapters, only when present, as time plus title. Each time links to YouTube. They are not tasks.

Provenance and warnings stay on the CLI `warning:` lines and in the write-once source store. They are not a paragraph on the page.

The Obsidian note is an ordinary reference note: frontmatter, the reading-task embed, an empty Highlights region. It does not embed the poster. The card and the PDF own the image. Frontmatter carries `title`, `author`, `source_url`, `ref_type: videos`, `form`, `video_id`, `duration_seconds` when known, `published` when known, and `source_markdown`. Ingest status defaults to ready, matching the other URL routes, so the new note shows up in the reading queue. Birth, parent projection, source store, and id rules stay on the decisions already cited.

### Card and panels

In bob-plugins, a `videos` note gets a play glyph and the kind label Video. `form: short` adds a Short pill. It does not become a second ref type. The byline keeps the channel as author. Add a Watch chip that opens `source_url` for a `videos` note. Keep the PDF chip on the dossier. Do not reuse Listen, and do not set `narrator` to force the audio chip. Render `duration_seconds` when present. Leave `duration_minutes` behavior alone for books and podcasts.

In Bob Mac Capture, add `RefKind.video` with label Video and symbol `play.rectangle`. Scope stays unset, same as books and podcasts, so the row lives under All until there is a reason for a Videos lane. The capture chip needs no new decoder. This is a three-repo change (bob-cli, bob-plugins, bob-mac-capture) and an additive `route_hint` / gkeep `route` value `"video"`. Old Mac builds already print that hint as "Video". I would not mark a JSON break for it.

### Migration of the two shares

Run this once, after create works. Do not scan the vault for other YouTube URLs.

1. Create `https://www.youtube.com/watch?v=CikQoscoTsQ` with parent `bob`. The folded task title matches the oEmbed title, so adopt `^goku-vs-satima` as the reading task instead of inserting a second copy. Remove `dependsOn: bob__youtube-ref-notes`. That dependency only waited for this feature.
2. Create `https://www.youtube.com/watch?v=zASe_52Wtfw` with parent `kelly`. The open task text does not match the oEmbed title, so the reading task is "This video hit me so hard 🥲" and `^grim-reaper-video` stays the errand. Link the errand to the reference. Dedupe against the URL on the canceled `^video-hit-me` so only one ref is born.
3. Both tracker queries (`?is=…`) collapse to the canonical key.

### Tests that lock the design

- Default policy admits the three URL shapes for both sample ids, and admits `music.youtube.com` and `youtube-nocookie.com` embeds. It refuses a channel, a results URL, a playlist with no video id, and a clip URL.
- Shorts, `youtu.be`, and watch URLs share one dedupe key. `t=` changes the stored moment and not the key. `is=` and `si=` disappear.
- Bare capture is `kind: "ref"`, `route_hint: "video"`. Extra words stay a task. `%l` sets the ignore hint and does not plan audio.
- Keep: each sample title plus its URL becomes `create_ref`. A different title plus a video URL becomes `create_ref` and keeps the title as a reading-task note when it does not match oEmbed. One image on that shape still creates a ref. Two images, or a sentence in the body, stay tasks. The old `"excluded"` watch-URL fixture changes with the policy.
- Dossier fixture: oEmbed title and channel, `oar2.jpg` chosen for a short when it returns 200, typographic panel when every frame 404s, file still written. Enrichment off makes no Data API call.
- Article classification no longer claims a video URL, including a nocookie embed.

## What I would leave out

A transcript enrich, a channel record, a Videos scope in the Refs panel, clip-id resolution, playlist import, view counts, and any vault-wide rewrite. The share works without them. The poster still looks like a video because the frame, the kicker, and the Watch line come from the URL and oEmbed.

## Decisions

- `decisions:mac-capture-is-a-thin-client` — the new hint and preview lines come from bob. Mac adds a kind icon and keeps rendering bob's chip.
- `decisions:references-are-ingested-at-birth` — the creating host files the dossier.
- `decisions:reference-sources-are-preserved-write-once` — oEmbed JSON and the description, when fetched, go in the source store.
- `decisions:reference-parent-is-projected-eagerly` — the reading task's note is the parent, including the adopted Goku task and the new grim reading task.
- `decisions:reference-ids-follow-file-stems` — the stem is the title stem, and rename re-keys the id.
- `decisions:books-are-read-chapter-by-chapter` — not extended. Video chapters stay on the poster.

## Evidence limits

I did not re-pull the Keep notes, so I did not see whether those two notes carried a WebLink annotation or a preview image at pull time. The vault tasks show a title, one URL, and no copied image. oEmbed, thumbnail HEAD/GET, and one logged-out watch page were fetched on 2026-12-19. Duration for these two shorts is unknown. I did not read the other researchers' reports.
