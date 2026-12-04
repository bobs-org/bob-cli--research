# Track Cards: a compact reading header, built on the existing card system

Independent research by **cdx**, 2026-12-04. This report does not consult any other report, chat, or findings from the current research swarm.

## Decision in brief

**Yes: replace the fragmented track header with one compact Property Card. Evolve the existing Track Card implementation rather than introduce another renderer.** Give it one clear title, album/field context, a concise tally, a persistent Generated cue, a collapsed Records contents list, read-only Properties, and the familiar navigation rail at its floor. Keep the record bodies as the stored Markdown document.

The most important discovery is that this is not a blank-slate feature. Current source already contains a substantial Track Card: model, host, Records cabinet, navigation, edit notices, lazy refresh, and recovery. The supplied screenshot shows native Properties and the old generated header instead. The implementation should begin by explaining that discrepancy on the actual affected client. A new visual design alone will not fix an unmet mount prerequisite or an outdated deployment.

I recommend a small visual refinement plus focused correctness work. The card should make the page easier to read, understand, and navigate; it should not become another album editor, a faceted-query interface, or a second record database.

## What was examined, and what remains uncertain

The task at `bob.md#^track-cards` asks to replace the current album-track header with a new Property Card and add a separate Track Card glossary term. Its screenshot is `img/20261204_051042.png`. I read the task through `bob query`, then opened the vault through `sase repo open` and inspected that image and representative stored track Markdown.

The image shows `sase_blog_zettel/tracks/section/turn.md`: a filename title, six native Properties rows, a separate walk line, and a large orange `[!track]` callout before the first record. The human title, **Turn < Session < Clan < Tribe**, is buried in the `title` property. This is a hierarchy and duplication problem, not a lack of information. The screenshot is evidence of the user-visible problem at capture time; it does not establish which plugin or CLI revision was deployed on that Mac.

Source snapshots inspected:

| Repository | Revision | Material |
| --- | --- | --- |
| bob-cli | `771d37119d3c624985153aaa610f84bced329f68` | Track generation, report schema, ownership classification, documented contract |
| bob-plugins | `902161c0e8a35004b8857fdcaa2a3271c74d3265` | Existing Track Card, shared card integration, Records cabinet, source navigation, recovery, CSS, tests |
| Bob vault | `8b3019847995db58e07351924bee235f13edb8de` | Task, screenshot, representative track bytes |

A read-only `bob albums list -f json` against the live default vault returned **7 albums, 6 with tracks, 72 track pages, 15 empty tracks, a largest track of 88 records, and a largest field of 16 choices**. Every reported track was current at that moment. Those are a dated observation, not a permanent product limit. The empty states and long lists are real cases, not speculative edge cases.

I inspected an existing Album Card acceptance image to ground the family resemblance. I did not run the Obsidian application, reproduce the missing mount on the Mac, run the full plugin suite, or measure rendering latency. Small isolated Node VM checks exercised the actual pure helper source for state labels and navigation; their results are distinguished below from static review and recommendations.

## Existing contracts worth preserving

The governing decision is `decisions:album-tracks-are-stored-projections`: tracks are stored, Bob-owned, read-only projections, and **`bob albums sync` is their sole generator**. This intentionally preserves readable documents outside the plugin. Render-time body hydration, native embeds, and Dataview/Bases as the projection engine were considered and rejected in that decision.

`decisions:cabinets-absorb-catalogs-at-render-time` supplies the appropriate presentation rule: stored machine-owned content remains intact, and no native content disappears without a functioning replacement. `decisions:tree-notes-walk-sibling-rings` governs other note families; its card-floor convention is consistent with the existing track rail, but its tree traversal algorithm should not be transplanted into tracks. Tracks already have their own declared-choice and declared-field navigation.

The current track format provides almost everything needed:

- Canonical path `<album>/tracks/<field>/<key>.md`, with root album stem and choice keys independent of display labels.
- Generated identity in `type`, `album`, `track_field`, `track_value`, `title`, and `aliases`; no `parent` field.
- A stored walk line and `[!track]` callout containing tally, selection explanation, and generated-page guidance.
- One H2 per record, a source-record link under it, and nested record content below H2.
- A deterministic ownership trailer; edited pages are protected from normal overwrite.
- Album-report `tracks.items[]` in schema/choice order, carrying paths, counts, labels, and current/missing/stale/edited states.

The existing plugin already integrates `249ze-track-card-model.js`, `249zf-track-card-host.js`, `249zg-track-card-ux.js`, and `241te-plugin-cabinet-track-records.js`. The shared framework handles title adoption and native-Properties ownership. The documented eligibility requires the shared `props_v1` evidence and `album_tracks_v1`. These are distinct capabilities from distinct supporting paths; do not assume both must appear in the album report itself.

Sources: bob-cli `docs/records.md`, `src/native/albums/{tracks,track_render,tracks_sync}.rs`; bob-plugins `docs/track-card.md`, the four source fragments above, and `glossary:property-card` / `glossary:album-track` read through audited memory commands.

## Critique: when this is a good idea

A track is a reading collection. A card is useful if it immediately answers:

1. **What collection am I reading?** The choice title, with its album and field.
2. **What is here?** The records represented in this stored page.
3. **Where can I go?** Another track, the album, a section, or a source record.
4. **Where do changes belong?** In source records; regeneration updates this projection.

The requested card is a good idea because the screenshot makes all four questions harder than necessary. A compact header would also align tracks with the rest of Bob's note vocabulary.

The risk is replacing a verbose callout with a much larger control panel. Rendering every field choice, every record, a full schema, and warning details by default would consume the space recovered from Properties. In particular, 16 choices should not become 16 permanently visible chips, and 88 records should not become an expanded list above the document.

A second risk is making a generated document look editable. Removing the current explanatory callout also removes its most useful guidance. A quiet Generated cue and excellent source links are essential parts of the replacement, even for a fully current page.

A third risk is mistaking cached freshness for activity. A state label must tell the truth about what is happening, including when nothing is happening. A permanently animating “Refreshing…” label is worse than a modest “Needs refresh” label with a working action.

### Alternatives

| Approach | Strength | Limitation | Judgment |
| --- | --- | --- | --- |
| Restyle the existing callout only | Smallest change; native Markdown remains obvious | Leaves duplicate title, large Properties block, and detached navigation | Insufficient for the screenshot |
| Extend the existing Property Card species | Consistent ownership, keyboard behavior, and fallback; most plumbing exists | Requires careful mount and snapshot lifecycle | **Recommended** |
| New custom Track view or web app | Full visual control | Duplicates note navigation, editing modes, and accessibility behavior | Too much machinery |
| Runtime query/embeds for record bodies | Can appear immediately fresh | Reopens the accepted stored-projection decision and changes portability/performance | Reject for this task |
| Editable track with write-back | Direct manipulation | Record mapping, transforms, conflict resolution, and ownership become a different product | Explicitly out of scope |

## Proposed visual and interaction design

### One header, with the document immediately beneath it

The card occupies the existing shared title slot. On successful ownership it replaces the filename inline title, in-document native Properties, recognized generated walk line, and `[!track]` callout **visually**. Their stored bytes remain. The OS/tab title and file breadcrumb are outside this scope.

Use the human choice label as the sole large title. Split its leading emoji into the familiar species tile. The kicker reads `TRACK · SASE Blog Zettel · Section`, with the album as a normal link. A quiet `Generated` cue has an accessible explanation: “This page is assembled from records. Open a source record to make changes.” Keep the CLI command out of the normal reading header; technical details can live in Properties/help and the stored fallback.

A schematic using the screenshot's actual identity:

```text
┌──────────────────────────────────────────────────────────────────────┐
│  🔁   TRACK · SASE Blog Zettel · Section                   Generated │
│       Turn < Session < Clan < Tribe                                 │
│       6 zettels · 🌱 6 Seed                                         │
│                                                                    │
│  ▸ Records · 6                                                -1   │
│  ▸ Properties · 6                                             -0   │
│  ────────────────────────────────────────────────────────────────  │
│  ‹ Memory                 ↑ SASE Blog Zettel               Gates › │
│                 Section · 6 of 16 · change field                    │
└──────────────────────────────────────────────────────────────────────┘

Agents Are Single-Turn
↗ Open zettel · 🌱 Seed · Added Dec 3

[the stored record content begins here]
```

**Figure: intended hierarchy, not a pixel-perfect rendering.** The card consolidates identity and navigation while leaving the first record near the top. The existing rail supplies the previous/next field controls; “change field” denotes that affordance rather than a required new picker.

Keep the family's existing 8px rounding, restrained album tint, thin border, species tile, and normal Obsidian text fonts. One album accent should connect tile and rail; avoid assigning a competing colour to every status in the header. Use typography and spacing for emphasis. No cover image, large gradient, new icon library, or permanent animation is justified.

Use shared spacing tokens, approximately 12–16px internal padding at normal desktop size. A reasonable initial design target is a collapsed header around 200–250 CSS pixels tall at a 700px content width, subject to the shared framework and text settings. This is a proposed target, not a measured result. Long titles must wrap naturally; the screenshot's full title must remain readable at narrow widths. The existing title block should determine the exact typography.

At a 320–400px pane width, move secondary controls onto another row, allow the kicker and title to wrap, and abbreviate rail labels only through the established rail rules with full accessible names. Do not impose horizontal scrolling on the entire card or shrink the title to preserve a fixed height. Test 200% zoom and enlarged text. The card should scroll with the note, not become a sticky overlay.

### Tally and Records cabinet

The subtitle summarizes the **stored page being read**. It may include Bob's existing nonempty status breakdown, but must continue omitting a redundant breakdown when the track itself is that status. Do not introduce progress bars: many track fields are categories, not stages toward completion.

Records is a table of contents. Start collapsed and use the shared cabinet preference mechanism thereafter. Expanding it lists H2 members in document order. A primary row action jumps within the page; source-record opening is a separate, explicitly named link. Do not make one row perform different kinds of navigation depending on incidental focus.

The existing source link beneath each H2 is already an excellent edit route. Retain it and use a clear accessible label such as `Open source zettel: Agents Are Single-Turn`. No per-record widget or heading click handler is needed to deliver that behavior.

For 88 records, begin with a plain list rendered when expanded, using the document's main scroll. Do not preemptively add virtualization or a nested scroll region. If actual use shows the list is hard to navigate, add a small title filter inside the open cabinet later. That filter would filter the contents list only, not change track membership.

### Navigation and keys

Preserve `[n` / `]n` for the previous/next choice within the field, in declared order with wrap; `[N` / `]N` go to the first choice of the previous/next tracked field. Keep the album link and the rail at the card floor, below both cabinets. Clarify that “6 of 16” means choice position, not record position.

Keep `-1` for Records, `-0` for Properties, and the family's `--` behavior. Keep `=` opening the parent album's Schema Card at the track field, but describe this as **Album field settings** wherever surfaced. It does not edit this generated page. The ordinary generated keys remain read-only through the card and generic Property Editor.

Remove the always-visible, ambiguous `↗ Record` action from the header. Preserve the existing palette command for opening the source record at the editor cursor, after correcting its resolution path. In Reading view, use explicit source links in sections and contents rows. Do not infer the current record from whichever section happens to intersect the viewport unless that behavior is separately designed and tested.

### Empty pages and unavailable information

A current empty track is a valid page. Show the same identity and navigation, then a short visible explanation such as:

> No zettels in this section yet. Assign **Section → Tools + Compute** on a zettel in **SASE Blog Zettel**.

Link to the album. Do not imply that refreshing will populate an intentionally empty track. If a record-creation action is later added, prefill a draft through existing capture/record creation, never write a record merely by opening a track.

Unknown data is not zero. When metadata or capability evidence is unavailable, preserve the native document. If a previously validated card remains visible while revalidating, identify that state without inventing a current count or a functioning refresh.

### Accessibility as part of the visual design

Use real links for destinations and buttons for operations; make cabinets proper disclosure controls with `aria-expanded`, optional `aria-controls`, and Enter/Space support. This follows the [WAI disclosure pattern](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/).

Keep focus visible and stable across card refreshes. Small rail controls should meet a 24×24 CSS-pixel target or the applicable spacing alternative; this is the WCAG 2.2 AA minimum, not a demand that every inline text link be a 44px button. See [Focus Visible](https://www.w3.org/WAI/WCAG22/Understanding/focus-visible.html) and [Target Size (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).

Use text labels alongside hue/icon state. Normal informative text, including muted text, should meet 4.5:1 contrast, with the standard large-text exception. See [Contrast (Minimum)](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html). Announce meaningful refresh outcomes through a small polite status region, not by making the whole card a live region; [MDN's status-role reference](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Roles/status_role) explains its polite, atomic semantics. Preserve the existing reduced-motion and forced-colour support.

## Reliability findings that should shape the implementation

### 1. The existing card is not necessarily the displayed card

The source has a full Track Card, while the task screenshot has none. **Cause unknown.** First inspect the affected client's installed plugin revision, active view/mode, track species classification, confirmed Properties evidence, cached album report/capabilities, source/cache agreement, and mount outcome. Use the shared ownership framework's existing diagnostics or add a development-only rejection reason.

Do not “fix” this by globally hiding `.metadata-container` or matching every path containing `tracks`. Failure should restore the readable native header. The successful outcome must be demonstrated in both desktop Reading and Live Preview, including a cold open before report data settles.

Obsidian explicitly distinguishes Reading, Live Preview, and Source; Live Preview reveals raw syntax around the cursor. Preserve that interaction instead of fighting it with unconditional CSS. See [Obsidian's views and editing-mode documentation](https://obsidian.md/help/edit-and-read).

### 2. Stale and running are currently conflated — reproduced

`trackCardStatePill('stale')` returns `Refreshing…` without any running-operation input; `missing` similarly returns `Missing — syncing…`. `unknown` produces no pill. The Records cabinet also labels stale report attention `syncing`. Existing tests assert some of these labels, so a passing suite alone would preserve the semantic defect.

Separate two independent inputs: **content state** from Bob and **operation state** from the existing report/sync coordinator. Keep the coordinator, single-flight behavior, and per-generation deduplication; do not create another scheduler inside paint.

| Situation | Visible state | Available action |
| --- | --- | --- |
| Current, no operation | Quiet Generated cue | Normal navigation |
| Known stale, idle | Needs refresh | Refresh |
| Queued | Refresh queued | Normal navigation; no duplicate request |
| Actual sync running | Refreshing… | Continue reading the previous snapshot |
| Refresh failed | Couldn't refresh | Retry; details on demand |
| Planned page missing | Preparing track, only after a request is accepted | Open once created; otherwise show failure |
| Hand-edited | Local edits · refresh paused | Open sources; explicit recovery option |
| Album/schema held | Refresh paused | Album field settings / explanation |
| Unknown or invalid evidence | Native fallback, or clearly unverified retained state | No invented zero/current claim |

A missing canonical track must not fall through to Obsidian's empty-note creation. During refresh keep the previous document and card coherent; do not blank the reader. On failure, keep the content and provide an explicit retry, even when automatic deduplication suppresses another open-triggered attempt.

### 3. Header counts and section contents can come from different generations — static review

The title subtitle can come from the stored callout, `model.count` from the latest report, and Records rows from the metadata-cache H2s. The cabinet constructs its own model without the stored source text. After a source change, these can describe different snapshots.

Treat this as a design invariant: **the primary tally and contents list describe the same stored document**. Validate the parsed generated header, H2 positions, and source fingerprint together; show new desired membership only as refresh information. H2s are members only while the generated document shape is trusted. If the page is edited, report it as locally edited and avoid treating arbitrary new H2s as authoritative album membership.

A small immutable view model should carry canonical path, source fingerprint, validated section identities/positions, displayed count/tally, report generation, content state, and operation state. Reuse the current model; add the minimum fields needed. Do not serialize UI state or timestamps into generated Markdown, and do not add a new report capability solely for a visual change.

### 4. Duplicate titles can jump to the wrong record — reproduced

`trackRecordsScrollReading` searches H2s by case-insensitive title and returns the first match, ignoring the row's line. An isolated check with two `Repeat` headings selected the first when the requested row represented the second.

Use the existing source position plus occurrence identity to map contents rows to rendered sections. Keep this identity tied to the source fingerprint and refresh it after regeneration. No new persisted UUID scheme is necessary for v1. If reliable mapping is unavailable, leave the source links available instead of silently jumping to the wrong record.

### 5. The header Record action is misleading — code path traced and helper behavior reproduced

The card advertises “Open the record under the cursor,” but `trackCardOpenRecordFromCard` calls `trackCardOpenTargetFor(sourcePath, null)`. That function initializes line zero unless given an integer position. The resolver deliberately maps a location before the first section to the first record. An isolated helper check confirmed that line-zero path, while an explicit later line resolves the later record.

This is a concrete reason to remove the context-ambiguous top action, not merely a visual preference. Keep and fix the explicit cursor command. Source-record mapping also deserves tests for repeated titles, title-only records without a matching source H1, transformed heading levels, stale metadata, and missing or renamed source files. The current resolver picks the first link in a record section; validate the generated meta-line source link rather than accidentally following a body link in damaged content. Do not create a missing source note as an implicit recovery action.

### 6. Empty guidance currently recommends a futile sync — static confirmation

The Records cabinet emits `No record sections yet — sync the album to fill this track.` whenever it has no rows. With 15 valid empty tracks, that is materially misleading. Distinguish a current zero-member page from missing/stale data and from unknown metadata. Preserve the useful membership teaching currently present in the stored callout when absorbing it.

### 7. Restore can remove the visible file before regeneration succeeds — static confirmation

`trackCardRestoreEdited` validates the report, trashes the file, schedules sync, and waits up to 20 seconds for the path. It explicitly handles the failure case “Track was removed, but could not be regenerated.” The confirmation dialog initially focuses the destructive confirmation.

Do not make Restore a prominent routine control. Keep recovery explicit and name the consequence, with Cancel as the initial safe focus. Before promoting a one-click recovery experience, require a recoverable copy of the exact edited bytes and a checked regeneration operation with failure recovery. A CLI-owned guarded operation would be the cleanest eventual implementation, but it is additional writer scope, not a prerequisite to shipping the normal reading header. For the first visual pass, retain the existing advanced recovery route and disclose its behavior; do not add another delete/restore path.

### 8. Several existing strengths should stay

The source already caches species for the non-track editor path, avoids per-H2 widgets, keeps styling scoped, has reduced-motion handling, deduplicates open refreshes, skips IME composition in the edit notice, and preserves the generated document. These are valuable foundations. Keep expensive work out of typing, scrolling, and paint. Scope invalidation to relevant track/album/record events where feasible; compute section mappings once per source revision, not once per frame.

## Explicit adjustments to the requested requirements

These are recommendations, not requirements silently attributed to the user:

1. **Refine and repair an existing species.** The wording “new card” should not lead to a parallel implementation. First resolve why the shipped view in the screenshot differs from available source.
2. **Replace the complete in-document header presentation.** Consolidate title, native Properties, walk line, and callout under one ownership boundary, rather than restyle only the red-boxed callout.
3. **Keep a permanent, low-emphasis Generated cue.** Removing the callout must not remove the edit model.
4. **Drop the ambiguous header Record action.** Prefer explicit source links and a reliable cursor command.
5. **Make state accuracy, empty guidance, and snapshot coherence release criteria.** They are needed for a trustworthy card, even though the task describes appearance.
6. **Keep desktop scope and native fallback for v1.** Mobile, embeds, hover previews, and Source should remain readable through the stored document unless the shared card framework already explicitly supports those contexts. Do not expand this task into a platform rewrite.
7. **Defer compound filters, progress dashboards, cover art, inline record editing, and automatic record creation.** None is necessary to solve the observed problem.
8. **Separate the glossary concepts.** Change the documentation vocabulary, without changing track paths or the vault's `[[track]]` type.

## Proposed glossary correction

The current Album Track strand lists `Track Card` as an alias, while its body and the Property Card strand already describe a panel. The request correctly identifies a type distinction.

Recommended standalone definition:

> **Track Card** — The Property Card at the top of an Album Track in supported Obsidian reading and editing views. It presents the track's choice title, album and field context, record tally, generated-page state, Records contents cabinet, read-only Properties, and track navigation rail. It is a view of the stored track, not the track file or a record editor. Opening and painting the card do not themselves generate track content; refresh requests use Bob's existing album-sync writer.

Remove `Track Card` from the Album Track aliases, retain `track` and `track file`, and cross-link the two terms. Update the Property Card family entry to link to the new term. The definitive implementation should settle details such as state labels before the glossary encodes them. This research turn proposes the wording; it does not publish a definition for an unapproved design.

## Implementation scope and acceptance evidence

A sensible sequence is:

1. **Explain and reproduce the missing mount.** Compare the affected desktop's deployed versions to source and inspect the shared card's prerequisites. Capture a successful mount and a deliberate fallback with the same track.
2. **Refine the existing model and host.** Add the quiet generated cue, simplify actions, preserve the title-slot and rail ownership, and retain native document bytes.
3. **Correct the trust failures.** Derive activity from the sync coordinator, align count/contents snapshots, fix duplicate-title jumps and source resolution, and give valid empty pages meaningful guidance.
4. **Validate on representative content.** Use the screenshot's long title, an empty track, the 88-record track, a no-emoji choice, a single-choice field, and duplicate titles. Then update docs/glossary and deploy through the established plugin workflow.

The expected center of work is bob-plugins, especially the existing model/host/UX/cabinet fragments, shared card hooks, and scoped CSS. Bob CLI changes are unnecessary for the normal header unless a proven identity or recovery limitation requires an additive contract. Generated `main.js` must come from fragments. Implementation work should follow the repo's build/test/deploy instructions; this research has not altered or deployed those plugins.

The acceptance matrix should be focused and behavioral:

| Area | Required observation |
| --- | --- |
| Header ownership | One human title and one header in Reading/Live Preview; native presentation returns after failed mount, unload, or Source switch |
| No writes from presentation | Open, fold, select, scroll, and navigate current tracks leave vault bytes unchanged; explicit refresh uses the existing writer |
| Identity and navigation | Exact canonical target; long/Unicode labels safe; duplicate titles jump to distinct sections; singleton and wrap behavior correct |
| State truth | Stale-idle differs from running; failed refresh has retry; held/unknown never masquerade as current; zero-member current page does not instruct futile sync |
| Snapshot consistency | Delayed report/cache events cannot display a new tally over old contents without explanation; two panes stay independently mounted and focused |
| Source editing | Section links and cursor command open the right source without creating notes; raw editing remains governed by existing generated-page protection |
| Layout | Light/dark, narrow/wide, 200% zoom, long title, 0/1/88 records, reduced motion, forced colours, keyboard-only operation |
| Lifecycle/performance | No subprocess from paint; no vault scan on keystroke/scroll; no repeated full-body parsing on unrelated edits; refresh preserves reading position where the member survives |

Use focused model and lifecycle tests plus real Obsidian screenshots. Existing Track Card tests already encode the stale/running conflation, so revise the assertions to the intended behavior rather than treating their current success as sufficient. A visual mock alone cannot validate source ownership or client deployment. Measure latency before assigning a numerical performance claim; the important initial constraints are no new hot-path work and no regression on the largest real track.

For release, follow `decisions:bob-cli-releases-ride-a-daily-train` if CLI work is required: do not manually edit versions or changelog, and mark any actual CLI/JSON contract break. No contract break is needed for the proposed first pass.

## Evidence index

The following paths are relative to the revisions identified above, so they can be independently rechecked without relying on this report's workspace.

- **User intent and visual baseline:** Bob vault `bob.md#^track-cards`, `img/20261204_051042.png`; representative `sase_blog_zettel/tracks/section/intro.md` and the screenshot's `section/turn.md`.
- **Portable projection and ownership:** bob-cli `src/native/albums/track_render.rs` (`render_track`, `classify_track`), `tracks.rs`, `tracks_sync.rs` (`TrackItemReport`, `AlbumTracksReport`), `docs/records.md`.
- **Existing UI and state labels:** bob-plugins `plugins/bob-ledger-tools/src/249ze-track-card-model.js` (`trackCardModel`, `trackCardStatePill`, `trackCardDekFromSource`), `249zf-track-card-host.js` (`trackCardBuildEl`, `trackCardModelFor`, `trackCardOwnMounted`).
- **Contents identity, mixed inputs, and empty guidance:** `241te-plugin-cabinet-track-records.js` (`trackRecordsAppliesFor`, `trackRecordsScrollReading`, `trackRecordsBuildBody`).
- **Source action, refresh, and recovery:** `249zg-track-card-ux.js` (`trackCardOpenRecordFromCard`, `trackCardOpenTargetFor`, `trackCardOpenRecordTarget`, `trackCardRequestSync`, `trackCardRestoreEdited`).
- **Visual conventions and tests:** `plugins/bob-ledger-tools/styles.css` Track Card block; `docs/track-card.md`; `scripts/test-ledger-tools-track-card.cjs`, `test-ledger-tools-track-card-ux.cjs`, `test-ledger-tools-track-card-ux-performance.cjs`; existing Album Card acceptance image `.acceptance/shots/frontmatter-takeover-run-seven/album-reading-light-wide.png`.
- **Independent checks performed:** read-only live album report; image inspection; isolated execution of source helpers confirming stale → “Refreshing…”, unknown → no pill, line-zero source resolution → first record, and duplicate Reading-title lookup → first matching H2. These were not full application tests.
- **Audited governing memory:** `decisions:album-tracks-are-stored-projections`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`; `glossary:album-track`, `glossary:album-card`, `glossary:album-note`, `glossary:property-card`, `glossary:record-card`.

## Recommended solution

**Ship a compact Track Card by improving the existing Property Card species, with reliable mounting and truthful state as part of the feature.** Its default view should show the human choice title, album/field context, stored-page tally, quiet Generated cue, collapsed Records and Properties cabinets, and the established navigation rail. Source-record links should make editing obvious; the document body should remain the portable stored projection.

First explain the screenshot/source mismatch. Then fix stale-versus-running labels, valid-empty guidance, duplicate-title navigation, the misleading header Record action, and mixed-generation counts. Publish Track Card as its own glossary term. This gives the user a coherent, beautiful reading surface with a manageable implementation scope and preserves the architecture that already makes album tracks useful.
