# Same-album record links: fast authoring, ordinary links, useful context

Independent research by **cdx**, 2026-12-09. This report evaluates the requested design; it does not implement it. No other report, chat, or findings from this research swarm were consulted.

**Recommendation:** build this feature. Make `#` a context-sensitive record-reference shorthand in record observations, with `/` as its typing alias. Completion should replace the shorthand with an ordinary, fully qualified wikilink. Add a derived **Links** cabinet that separates **Links to** from **Linked from**, includes a small source excerpt, and defaults open for 1–10 displayed rows. Preserve the existing meaning of `#hide`, exclude generated navigation and track copies, and never choose a fuzzy match at submission.

The value is the combination: one easy writing gesture creates a connection, and the cabinet makes that connection useful when returning to either record. A directory of unexplained links would deliver much less value.

## 1. What the existing system actually does

I inspected these checkouts independently:

| Repository | Examined revision | Relevant surface |
| --- | --- | --- |
| bob-cli | `a77f43fa1fef55372d5ef517af610af34a50a7ae` | Capture grammar, record creation/update, completion, aliases, album walks, performance contracts |
| bob-plugins | `0d01a73872f355928191ef30a54914fb21b6fd09` | Record identity/card, cabinet framework, native link index, prose-field completion |
| bob-mac-capture | `481b3fd3cc8efc04e89e2e38584806a01296d023` | Completion contexts, record assistance, acceptance routing |

Several findings materially change the requirements:

1. **“`#type` is invalid here” is only partly true.** Record capture refuses task-type markers outside field values, but exact `#hide` is already permitted on note bullets. Type-marker recognition is edge-based: an interior hash token may currently be ordinary prose. The new feature therefore changes some accepted input, not just previously invalid input. [B1, B2]
2. **New-record titles and observations are different regions.** A create parent line supplies the title; an update parent line becomes an appended observation. Child bullets, including nested details, supply observations in both cases. Field values are intentionally opaque to capture sigils. A whole-draft “record mode” switch is insufficient. [B1, B3]
3. **There is already a useful completion foundation.** Record-target completion supplies titles, stems, optional status, and a small selection of suggested field values. It uses the album route and record catalog. Ordinary `[[` completion already produces explicit edits and supports aliases. Neither currently provides this same-album reference picker. [B4, B5]
4. **Every normal record can contain generated sibling links.** Album sync maintains a first-body walk line with previous/next record links and an album link. A naive backlink scan would make records appear related merely because they are adjacent in the walk. Track pages also copy record content and must not multiply references. [B6]
5. **The cabinet framework already supports the proposed fold rule.** `open_up_to` opens a cabinet for a known count from 1 through its threshold. The decision is latched; later count changes do not fold the cabinet under the reader. Explicit session choices win. Properties remains last, and the walk rail remains the card’s floor. [P1, P2]
6. **A derived cabinet need not create a stored callout.** The Prose cabinet already derives rows from metadata and has no absorption claim, no note writes, and no subprocess on toggle. Links fits that pattern. The catalog-absorption decision still applies whenever a cabinet replaces stored content; here there is nothing to replace. [P3]
7. **Native Mac support is real work.** The Mac has an explicit completion-context enum and special handling of record completions. A new context will not automatically acquire the right row presentation or Tab/Return behavior. [M1]

### A small behavior probe

I ran `capture-parse` and `capture --dry-run -f json` against a temporary synthetic vault, with its own config, album, and records. The temporary vault was removed afterward; no live vault was read or modified for the probe. The installed executable reported `bob 0.8.0`; I did not establish that its build SHA equals the inspected checkout. Its results agree with the inspected lexer and tests.

Each observation below followed `@eat/ New place`:

| Observation | Current dry-run result |
| --- | --- |
| `- Better than #nagi` | Exit 2, `record_marker_unsupported` |
| `- Better than #nagi today` | Exit 0; the hash text remains literal in Notes |
| `- Good broth #hide` | Exit 0; `#hide` remains in Notes |
| `- Literal #on` (also `#off`, `#offclock`, `#off-clock`, `#untracked`) | Exit 0 for all five reserved clock spellings |
| `- Better than [[eat/nagi\|Ramen Nagi]]` | Exit 0; ordinary wikilink remains in Notes |

The successful output also contained the generated previous/album/next walk line. This directly demonstrates both the compatibility concern and the need to remove navigation occurrences from the new cabinet. `capture-parse` can return transport-level `ok: true` while reporting an error diagnostic; acceptance checks must inspect the diagnostics or the strict dry run.

## 2. Is this a good idea? Which approach should win?

Yes. Albums provide a particularly strong scope for reference suggestions: the user is already thinking about one collection, and the current record supplies the context. Limiting suggestions to sibling records reduces irrelevant choices and makes comparisons, exceptions, continuations, and examples easier to write.

The overload of `#` is its main weakness. It usually suggests a tag, while Bob already uses it for types, headings, names, and drawers in different contexts. That is tolerable only if the UI clearly says **Link a record · in Eat**, and the accepted result visibly becomes a link. A persisted `#record` that merely looks like a tag would be a poor choice.

| Approach | Advantages | Costs / conclusion |
| --- | --- | --- |
| Only improve `[[` completion | Familiar, already interoperable, minimal grammar change | A credible small version, but does not deliver the requested easy `/` gesture. Keep `[[` available as the universal escape hatch. |
| Make `#` an editor-only picker | Small semantic surface; accepting inserts a normal link | Typed or pasted shorthand would not mean the same thing when submitted directly. Unaccepted mid-sentence text can silently remain prose under current rules. Viable if the shorthand is explicitly sold only as a picker. |
| **Contextual capture shorthand plus ordinary-link insertion** | Fast UI, deterministic direct capture, native links afterward | Requires careful region ownership and an intentional grammar compatibility change. **Recommended.** |
| Store `#record_name` and resolve at render time | Compact source text | Breaks native backlinks, creates rename ambiguity, requires a second link language everywhere. Reject. |
| Store `links:`/`backlinks:` or mirrored relation lists | Easy to query | Duplicates the observation’s meaning; removal, sync, and rename can drift. Reject for untyped references. |
| Add typed relations or a graph canvas now | More expressive | Premature schema and UI. The sentence around the link already explains the relationship. Defer. |

Obsidian supports both wikilinks and Markdown internal links, including explicit folder paths and subpaths. Its alias completion stores the actual note destination with alternate display text. Those are good precedents for making the shorthand disappear after acceptance. [Internal links](https://obsidian.md/help/links), [Aliases](https://obsidian.md/help/aliases).

## 3. Explicit changes and clarifications to the requested requirements

These are design recommendations, not claims about shipped behavior:

| Original idea | Recommended refinement | Why |
| --- | --- | --- |
| `#<record_note_name>` in record create/edit | Enable in **observation text**: child note bullets/details and update parent-line prose. Exclude create titles, section labels, and field values in v1. | Titles, schema fields, and prose have different meanings. Prevent a record title from unexpectedly becoming a link. |
| Type `#` or `/` after a space | Also support tabs and the start of a parsed note bullet’s text. `/` stays a keystroke alias, not a second persisted or pasted syntax. | `- #…` should work naturally; existing alias rules distinguish typing from paste. |
| All links between records | All **authored** references between canonical same-album records; exclude generated walk links, track copies, identity metadata, and recursive embed contents. Respect hidden-note projection rules. | Otherwise the cabinet measures generated structure rather than intentional connections. |
| Default open except above “10?” | Open for **1–10 displayed rows**, closed above 10, decided once per session; explicit settings and toggles win. | Makes the threshold about actual reading height, with no fold jitter. Ten is a reasonable initial tuning value, not a research-proven optimum. |
| Links cabinet | Two named direction groups, one row per other record per direction, with a short occurrence excerpt and a source jump. | Direction alone says where; an excerpt says why. |
| Reuse `#` because it is invalid here | Preserve `#hide`; retain literal escapes and protected Markdown regions; mark the new capture semantics as a compatibility change. | Some hash text is valid today, as the probe shows. |
| “Links” in the UI | Scope the cabinet with the album name. Change the **record-specific** existing `n` footer label from `Links 3/104` to `Walk 3/104`, retaining its keys and behavior. | Avoid two unrelated features called Links on the same record. |

No migration of existing note bodies is needed. Previously saved `#text` remains text; only new capture input is interpreted by the new shorthand. Existing ordinary links should populate the cabinet immediately.

## 4. Proposed authoring contract

### The normal interaction

```text
@eat/ramen_nagi
- Cleaner finish than #pho
```

The menu says **Link a record · in Eat** and offers **Pho House**, with its stem and a useful disambiguator underneath. Accepting produces:

```text
@eat/ramen_nagi
- Cleaner finish than [[eat/pho_house|Pho House]]
```

The capture preview shows the linked display title. One acceptance inserts text; it never submits the draft. A subsequent deliberate submit captures it.

Creation works the same way below the title:

```text
@eat/ New restaurant
- Try this after #pho_house
```

Updating on one line also works:

```text
@eat/ramen_nagi Cleaner finish than #pho_house
```

This distinction is essential: `@eat/ New restaurant` names a new record, whereas the text beside `@eat/ramen_nagi` is a new observation, not a title edit. Existing capture updates append observations; this proposal does not add an editor for rewriting old Notes bullets. [B3]

### Exact submission syntax

Use a deliberately small deterministic contract:

| Input in eligible observation text | Meaning |
| --- | --- |
| `#pho_house` | Exact existing stem in this item’s album; case-insensitive lookup follows the catalog’s existing collision policy. |
| `#"Pho House"` | Exact whole display title in this album; quoting permits spaces and punctuation. Compare after NFC normalization and Unicode case folding; never remove accents or punctuation to make a commit match. |
| `#pho` while editing | Search query; completion may propose partial/fuzzy matches. Submission succeeds only if `pho` is an exact stem. |
| `#hide` | Existing hide tag, never a record shorthand. To reference a record whose stem is `hide`, select a normal wikilink or use an unambiguous quoted title. |
| `#on`, `#off`, `#offclock`, `#off-clock`, `#untracked` | Preserve the shared lexer's existing literal clock-tag spellings and case/boundary rules. These also succeed in record dry runs today; do not silently repurpose them. Use a selected wikilink or quoted title for colliding record names. |
| `\#tag` | Literal hash text; follow the existing escape handling. |
| `[[elsewhere/item\|Display]]` | Ordinary explicit link; existing syntax remains available for any destination. |
| Typed `/` at an eligible caret | Existing rewrite lane changes it to `#` and opens the same picker. |
| Pasted `/pho_house` | Literal slash text, consistent with other capture aliases. |

For quoted input, an exact title shared by two records is ambiguous even if one is ranked first. Show both with stems; require an explicit selection. Aliases can improve search, but do not introduce a third submit-time identity namespace in v1. The picker resolves an alias match to an explicit path.

Unknown, ambiguous, incomplete, out-of-album, and self-targeting shorthand should give a local diagnostic and leave the draft intact. No “closest match” at commit, no automatic record creation, no hidden fallback to a task type. Good copy: **No record named “pho” in Eat. Choose a match, or escape `#` for literal text.** A lone `#` is an incomplete query, not an invalid task-type lecture.

Punctuation must remain outside the reference: `#pho_house,` and `#"Pho House".` preserve their comma and period. Unicode byte ranges must be shared by parse, completion, rewrite, and preview. An invalid token containing a slash is not silently truncated to a shorter valid stem; existing namespace-like tags such as `#health/x` should stay literal. `##` headings, `C#`, URL fragments, code, comments, autolinks, existing wikilinks, and Markdown link destinations are protected.

**Matching scope is item-local.** A mixed draft may contain two albums and an ordinary task. Each record observation uses its own album, and the ordinary task keeps its normal `#type` behavior. A globally remembered “last album” is not a resolver. When an album route is missing, ambiguous, or broken, suppress this picker and explain the route problem rather than offering a vault-wide guess.

### Why expand to a full wikilink?

Store `[[eat/pho_house|Pho House]]`, not `[[Pho House]]` or `#pho_house`. The path identifies the record; the label provides readable prose. Duplicate titles become harmless after selection. A title change can leave the old display label without changing the destination. Preserve user-authored display aliases, heading links, and block links; do not rewrite historical prose just to refresh a title.

Use the existing link serializer, with a safe fallback to a path-only wikilink when a title cannot be represented safely as a display alias. Never insert an unescaped pipe or bracket that changes the target.

This is path identity, not a new immutable UUID system. Obsidian can update internal links when a file is renamed, according to its link-update setting; an external rename or an unsaved capture draft is not guaranteed to be repaired. Recognize and display missing targets rather than claiming that standard links solve every rename case. [Internal links](https://obsidian.md/help/links).

### What should not trigger

Do not activate record-reference shorthand in the new record’s title, a record field’s opaque `key:: value`, section headings, a route token such as `@eat/`, an existing link’s heading suffix, pasted slash paths, or ordinary task capture. Existing `[[` remains available in text/link schema fields and the Record Card editor, which already has a LINK band. [B1, P4]

Do not reinterpret saved Markdown in Source or Live Preview as capture syntax. The durable representation is already a normal link, so editing old observations continues to work in ordinary Obsidian editors. A later same-album suggestion bias for native `[[` can be evaluated independently.

## 5. What excellent completion means here

The menu should open on the eligible `#` itself, before a query exists. Show the album scope prominently but quietly. Rows lead with the human title, then the stem and at most one useful existing field or group breadcrumb. Show an alias match as “matches …” when it would otherwise be surprising. Duplicate titles must be distinguishable without opening either record.

Rank exact stem/title matches above title/alias prefixes, then word matches, then conservative fuzzy matches; resolve ties deterministically by title and path. Fuzzy search should be forgiving without becoming submit-time inference. Do not boost graph popularity: it would disadvantage the obscure records this feature helps recover. For an empty query, start with a stable title order in v1; personalized ranking can wait for evidence.

Unquoted queries end at whitespace or token punctuation. `#"...` gives a predictable multiword query range without swallowing the rest of the sentence. Acceptance replaces the full marker/query, preserves following punctuation and text, and puts the caret immediately after the inserted link. Mid-sentence replacement and editing back into an existing query must work.

Use the established keyboard language: arrows and Ctrl+N/P navigate; Tab and Enter explicitly accept a visible selected row. Escape closes the menu before it hides the capture panel. A held Enter cannot accept and then capture. No-match Enter should not fall through to an accidental capture. Preserve one-step native Undo for the insertion and for the slash rewrite; retain the existing second-slash/literal escape behavior. IME composition must not cause premature completion or submission.

A stale response must never edit a newer draft. Match responses to the exact draft revision, cursor range, item route, and album snapshot. If the route changes after a **canonical link has been inserted**, leave the selected destination alone: it is now an explicit ordinary link, possibly outside the new album. Raw shorthand instead resolves against the current item route. This distinction prevents a selection from silently retargeting.

Use platform-native accessibility semantics on the Mac. For web-based Obsidian controls, retain text focus while exposing the expanded list, active option, result count, and acceptance behavior. The APG combobox pattern provides the relevant interaction model; it does not justify intercepting normal text-editing keys. [W3C combobox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/).

## 6. The Links cabinet

![Concept showing the capture picker, the directional Links cabinet, and a dense collapsed state](same_album_record_linking_design__cdx_concept.svg)

*Illustrative design, not a running implementation. The companion SVG is part of this report. Its two directions deliberately include Kizuki twice to show a reciprocal connection. Durable companion snapshot: `file:explicit:a4d280accb440e4722b80cd7`.*

### Reading structure

```text
⌄ Links                 2 to · 2 from       in Eat    -1

  ↗ LINKS TO · 2
    Pho House
    “Cleaner finish than Pho House.”
    Kizuki
    “Try Kizuki for a lighter broth.”

  ↙ LINKED FROM · 2
    Kizuki
    “Similar richness to Ramen Nagi.”
    Menya
    “Less heat than Ramen Nagi.”

▸ Properties · 7
‹ previous                Eat · 3 of 104                next ›
```

Place Links above Properties and keep the existing walk rail at the bottom. Use the same cabinet borders, spacing, type sizes, root accent, disclosure, and keycap language. Avoid a new brightly colored panel or a forest of chips. Titles are the primary action; excerpts are muted secondary text. Direction is carried by words and icon shape, never color alone.

A record linked three times gets one row in that direction and a quiet **3 mentions** affordance. The first source occurrence supplies the compact excerpt; expanding mentions exposes all occurrences in source order. A mutual connection appears once in each direction, with the appropriate source excerpt. Do not collapse it into an unexplained two-headed arrow.

Click the title to open the other record, with native modifier/middle-click and hover-preview behavior. Click an excerpt to reveal the occurrence in its **source**: an outgoing excerpt points into this record, an incoming excerpt into the other one. Revalidate cached locations before jumping. Use an existing heading/block anchor when present; otherwise use a current line location and nearby text to recover from edits. Do not insert block IDs merely to make the cabinet work. If recovery fails, open the source note with a brief explanation instead of landing on unrelated text.

Within each direction, sort by current display title and then path. This yields a stable reading surface. Broken destinations appear separately as **Unresolved**, with a visible path and source action; they must not open a new empty note on click. Only explicit paths under the album folder qualify for this local unresolved section—do not guess that any unresolved bare name used to be a sibling.

### Count and fold semantics

Define:

- `outgoing_count`: distinct target record paths after filtering.
- `incoming_count`: distinct source record paths after filtering.
- `row_count`: outgoing rows + incoming rows + displayed unresolved rows.

Repeated mentions do not increase `row_count`; a mutual pair contributes one row in each direction. The header reports the directional counts, not a misleading sum labeled “records.” Use `row_count` for the threshold because it reflects the body’s height.

Use the existing defaults mechanism, extended with the new `links` kind and a count provider:

```yaml
cabinets:
  record:
    links: { open_up_to: 10 }
```

Treat this as the recommended configured default, not a hard-coded override of an explicit user rule. A fresh-install default can express the same policy. No actual configuration was changed in this research.

Zero links: omit the empty cabinet, following existing content-cabinet conventions. If there are unresolved targets or hidden references, keep a compact informative header. An unknown/loading count is not zero; do not latch a false empty state. When data first becomes ready, apply the threshold once. Preserve explicit session state across repaints and panes. A live count change from 10 to 11 must not close an already open cabinet.

Above ten rows, start closed with counts still visible. On expansion, use ordinary document scrolling. Do not introduce a nested scrolling box. A small local filter can be useful for large lists, but is not necessary for the first version. Keep all rows reachable.

Use the existing cabinet numbering rather than hard-code a new shortcut; with only Links above Properties it will be `-1`, with Properties at `-0`. Adding a content cabinet changes how the existing `--` stack ladder behaves on that record; test and document this rather than accidentally bypassing the ladder. [P1]

The disclosure is a real keyboard-operable control with an accurate expanded state and stable focus. On narrow windows, collapse metadata before truncating the title; wrap direction labels and keep source actions usable. Verify light/dark themes and reduced motion. [W3C disclosure pattern](https://www.w3.org/WAI/ARIA/apg/patterns/disclosure/).

## 7. Exactly what counts as a link

A directed edge exists when authored content in canonical record A explicitly references canonical record B and both resolve to the same album. Canonical membership means the existing record type, resolved album parent, and expected direct-child folder relationship, not merely two files sharing a directory prefix. The plugin already has a local identity model for this. [P5]

Include ordinary wikilinks, Markdown internal links, heading/block links to the same target record, and explicit record embeds. An embed is one authored reference; do not recursively count links inside the embedded note. Include authored link-bearing properties as well as Notes/body text, and label property occurrences accordingly. Exclude identity/managed properties such as `parent` and `type` using existing ownership knowledge, not an ad hoc regex over YAML.

Exclude:

- Generated previous/next walk occurrences, including recognizable stale walk lines.
- Album indexes, generated tracks, and copied record bodies in tracks as sources.
- Self-links from these same-album “other record” lists.
- Code examples, escaped links, comments, URLs, and ordinary unlinked name mentions.
- Cross-album destinations from this cabinet; they remain normal working links elsewhere.

A body link to the same neighbor named in the walk **does count**. Filter by occurrence provenance, not by subtracting two destinations or removing all links to adjacent records. For damaged navigation lines, do not invent ownership: suppress only confidently recognized generated/navigation spans and expose an incomplete/diagnostic state if classification is uncertain. The existing walk classifier reports current, stale, missing, and damaged states, but does not expose all occurrence spans for every damaged case; this needs explicit implementation attention. [B6, P6]

Native Obsidian backlinks distinguish linked mentions from unlinked text matches and can display context. Reuse that conceptual model, but restrict it to authored same-album links and make both directions visible together. Do not call unlinked name matches actual links. [Backlinks](https://obsidian.md/help/plugins/backlinks).

### `#hide` deserves an explicit policy

Bob already excludes `#hide` note roots and their descendants from record-derived projections and reports omitted counts. A new cabinet should not unexpectedly republish those excerpts on another record. [B7]

**Recommended adjustment:** exclude hidden occurrences by default, show a quiet hidden-note count when relevant, and offer an explicit session-only **Show hidden** action. Do not expose the hidden excerpt or its peer title before that action. If the same pair also has a visible occurrence, its visible row remains. Count hidden note roots, not individual hash tokens or descendant links. This is presentation behavior consistent with Bob’s projections; native vault links and the source note still exist.

This means “all links” is subject to the user’s existing hide intent. It is a justified exception worth stating, not silently deciding during implementation.

## 8. Reliability and architecture

### Keep Bob responsible for capture meaning

The governing decisions are `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:capture-sigils-say-where-what-how`, `decisions:capture-reserves-clock-tags`, `decisions:cabinets-absorb-catalogs-at-render-time`, and `decisions:album-tracks-are-stored-projections`.

The free-`#` record-reference meaning is an explicit extension to the current sigil decision. The request motivates that extension, but it should not be mistaken for behavior that the current decision already defines. `/` should continue to flow through Bob’s `capture-rewrite`, and Swift should not detect record scope or synthesize references itself.

The natural source seams are:

| Responsibility | Existing seam | Required design work |
| --- | --- | --- |
| Eligible observation spans | `capture_language/record.rs`, shared protected-range/quote handling | Distinguish create title from update observation; collect candidate references before generic type refusal discards the record intent. Keep strict/editor ownership aligned. |
| Candidate search | `capture_complete/records.rs`, `records/catalog.rs` | New `record_link` context using album candidates; reuse title/stem ranking infrastructure, add alias discovery and safe link insertion. |
| Slash alias | `capture_language/rewrite.rs` | Prove that the same record-link context owns the caret; preserve route/path, doubled-slash, field, and quoted-literal exclusions. |
| Preview and write | `capture_record.rs`, `capture/record_note.rs` | One reference resolver before note inputs reach the existing create/update planners; dry run and commit use identical resolved text. |
| Mac presentation | CaptureCore completion models and `CaptureRecordCompletionSurface`, panel acceptance routing | Decode the context and safe optional metadata, render the record rows, and let Tab accept a link rather than unexpectedly jump to a missing field. |
| Cabinet | Cabinet kind/provider/default machinery, record shared foot | Add a passive derived provider with counts, directional rows, session state, and occurrence navigation. |
| Graph facts | Obsidian metadata + existing record identity/walk logic | Album-scoped adjacency and reverse adjacency, occurrence provenance, hidden ranges, incremental invalidation. |

These are implementation boundaries, not a formal SASE execution plan.

### Avoid a second stored graph

Authoritative state is the ordinary authored Markdown. Backlinks are derived; never write reciprocal bullets or `backlinks:` metadata into the target. Deleting the source link removes the derived backlink automatically. Editing a title updates the cabinet label independently from historical link display text. Native backlinks continue working without Bob’s cabinet.

The plugin can derive the reading view from Obsidian’s metadata and source snapshots, consistent with its existing local card identity and native link index. The Mac continues to receive all capture semantics from Bob. This is not permission to port the capture grammar into JavaScript or Swift. Use shared fixtures to keep membership and occurrence rules aligned across Rust and the plugin.

Do not rely on aggregate `metadataCache.resolvedLinks` counts alone: they cannot distinguish a walk occurrence from an authored sentence or provide the needed excerpt. Use occurrence metadata and resolved destinations, with the recognized generated/hidden spans removed. Build reverse adjacency from those filtered occurrences.

Maintain an index for active/recent albums, keyed by record and membership fingerprints. Patch changed source entries on metadata changes and vault create/rename/delete events; remove the old edges before adding the new ones. A membership or parent change invalidates both the old and new album. Keep the last valid rows while refreshing and never mislabel cache unavailability as “no links.” Source excerpts can be populated lazily from the relevant records; a card repaint or fold must not synchronously reread every album body.

The record title and authored document should continue to render if link indexing fails. A derived Links cabinet has no content-absorption claim and hides no Markdown, so it can fail visibly without removing the user’s notes.

### Submission and stale targets

Resolve raw shorthand against one current album snapshot before writing. Missing/ambiguous targets fail the capture batch without partial observation writes. Revalidate read dependencies at the transaction boundary using the existing guarded planner patterns. Do not retarget a selected reference because a newer fuzzy candidate ranks higher.

After a picker insertion has become an ordinary wikilink, preserve ordinary-link semantics. If its target later disappears, the preview should warn and the cabinet should show a missing target; do not create a replacement record automatically. Do not claim that selected links carry a hidden permanent identity. Blocking all ordinary dangling wikilinks would be a separate behavior change, and is not required here.

For v1, offer existing saved records as targets. Do not offer hypothetical records from other unfinished capture items. Cross-item forward shorthand would require explicit two-pass identity planning, collision handling, and preview parity; it is not necessary for this feature. Existing fully written wikilinks remain the explicit escape hatch.

### Performance is a shipping constraint

The current record catalog is lazy **per invocation** and reads immediate record frontmatter. Calling it afresh for every filter keystroke can still be O(album size) file opens. Reusing the class alone is not proof of good performance. [B4]

Use an album candidate snapshot built on demand and refreshed incrementally through the established cache/snapshot machinery. A plain task draft should pay no record-index cost. Record link completion does not need the backlink graph, every record body, or a whole-vault scan. Bound result payloads; fetch/search a fresh query or a supported full candidate snapshot so truncating the initial list does not make the remaining records undiscoverable.

The existing decision sets Mac p95 budgets: menu keystrokes ≤50 ms; first picker open ≤100 ms, with a warm-snapshot goal of ≤16 ms; local filtering ≤16 ms; settled preview ≤150 ms; at most one process per lane per keystroke, latest wins. Benchmark the new parse/complete/rewrite/preview paths before and after, and test N versus 4N records with file-open counters. A budget miss or regression above 20% needs explicit treatment under that decision. CLI timing floors measured on athena are not Mac UI acceptance. No performance improvement is claimed by this report. [B8]

### Compatibility and rollout

Grow JSON fields additively where possible, but remember the Mac’s context decoder has a closed switch. Add a negotiated record-link assistance capability/version to the existing assistance contract; newer clients should leave this feature unavailable against older Bob rather than infer support. Exercise both skew directions.

The raw hash interpretation is a capture grammar change, including previously literal interior tokens. Use the release train’s breaking-change marking (`!`) and the appropriate grammar revision; do not hand-edit package versions or the changelog. Update syntax/help and all three client contracts together when implementation is authorized. The cabinet itself reads ordinary links and can work independently of shorthand rollout.

## 9. Extra functionality worth including—and what to defer

**Include with the first version:** source excerpts and occurrence jumps; hover previews/new-tab navigation; duplicate-title disambiguation; no accidental creation on missing targets; native Undo; hidden-note handling; immediate recognition of already-authored links; and a small **Link a record…** entry point on a record that opens an existing-record capture draft with a note bullet and the picker ready. That action should create an observation only after the user writes/submits it, not manufacture a context-free relation.

The card action should use the existing integration for opening capture when available. A fully functional completion menu already supplies the core feature, so a missing cross-app launch integration is not a reason to build an unrelated launcher subsystem.

**Defer:** relationship types, reverse-link writes, auto-linking unlinked names, automatic record creation, cross-album shorthand, graph visualization, UUID migration, ranking based on popularity, a new Notes editor, and cross-item forward references. Do not add a second “Links” section to the Markdown just to support the cabinet. These additions increase maintenance faster than they improve the immediate writing/reading loop.

A useful follow-on, after actual use, is a filtered list of **possible unlinked mentions**, with explicit user acceptance. It must remain separate from real links and should not consume keystroke-lane budget.

## 10. Acceptance evidence needed before shipping

Research did not implement or run these new-feature tests. These are the meaningful checks the design requires:

| Area | Acceptance cases |
| --- | --- |
| Capture ownership | Create child note, update parent observation, nested note, two different albums in one draft, ordinary task alongside record, trailing route, unresolved/invalid album. |
| Literal compatibility | `#hide`, `\#`, `#health/x`, `C#`, `##`, URL fragments, code/comments, field values, create titles, quoted names, pasted slash paths, `@eat/`, existing link headings. |
| Selection/resolution | Duplicate titles and aliases; Unicode and punctuation; exact stem versus fuzzy match; no-match/ambiguous refusal; self-link exclusion; literal escape; all-or-nothing failed batch. |
| Editor behavior | Mid-sentence replacement; UTF-8/Swift index conversion; route/caret changes during a request; held Enter; no-match Enter; Tab versus missing-field navigation; Undo; Escape; IME; mouse selection; old/new client versions. |
| Graph correctness | Authored neighbor reference plus generated walk; stale and damaged walks; repeated mentions; reciprocity; Markdown links; anchors; embeds without recursion; authored properties; generated tracks; cross-album and noncanonical files. |
| Lifecycle | Source edit/removal, target rename/delete, title change, parent change, album move, missing cache, source-position drift, reload, multiple panes, hidden-root descendants and explicit reveal. |
| Cabinet state | Zero, 1, 10, and 11 rows; duplicates do not inflate counts; user toggle survives updates; no fold writes or subprocess; Properties last; rail at floor; cabinet ladder and record footer copy. |
| Presentation | Reading and Live Preview, narrow window, light/dark theme, visible focus, keyboard-only use, VoiceOver/screen-reader labels, reduced motion, no nested scroller. |
| Performance | Cold and warm open, repeated filtering, large album, many unrelated vault files, cache patch after capture, bounded payload, no album-body reads on ordinary task keystrokes. |

Use the existing Rust capture integration suites, CaptureCore tests, hosted Mac UI tests, and isolated Obsidian cabinet/record-card acceptance harnesses. Mac-only target changes need compiled macOS evidence and the required exact-SHA CI gate; a portable check is not a substitute. A new feature of this scope needs both correctness tests and visual review—unit tests alone cannot validate the acceptance-key interaction or cabinet density.

I would ship only when a short realistic task works smoothly: create a record with two references, find it from an incoming reference, open the exact sentence, edit/delete one occurrence, rename a target, and confirm that both the cabinet and native links remain understandable.

## 11. Evidence and limits

The source links below identify the inspected revisions, not moving branch heads. They are citations to files read in authorized local checkouts. Project decisions were read through `sase memory read`. No peer research reports were read. I reviewed an existing record-card acceptance screenshot for visual vocabulary; the new SVG is a concept, not evidence of working code.

- **B1:** [Record grammar and marker refusal](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_language/record.rs), especially `classify_record_item`, `refuse_record_markers`, and `record_note_line_contains`.
- **B2:** [Type-marker edge recognition](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_language/type_marker.rs), [reserved clock spellings](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/clock_tags.rs), and [record grammar tests](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_language/tests/record.rs).
- **B3:** [Record capture adapter](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_record.rs), `record_note_inputs_with_clip_rows`; [transactional record planner](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture/record_note.rs).
- **B4:** [Record completion](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_complete/records.rs), and [per-invocation record catalog](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/records/catalog.rs).
- **B5:** [Wikilink completion and cached facts](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_links.rs), [completion dispatch](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_complete/engine.rs), and [sigil rewrite](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/capture_language/rewrite.rs).
- **B6:** [Album walk writer/classifier](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/src/native/albums/walk.rs), [record and track documentation](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/docs/records.md).
- **B7:** [Hidden-note contract](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/docs/records.md#hidden-notes).
- **B8:** [Capture performance budgets and evidence](https://github.com/bobs-org/bob-cli/blob/a77f43fa1fef55372d5ef517af610af34a50a7ae/docs/develop/capture-performance.md).
- **P1:** [Cabinet contract](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/docs/cabinets.md), [kind/order model](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/plugins/bob-ledger-tools/src/240wa-plugin-cabinet-model.js), and [default resolver](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/plugins/bob-ledger-tools/src/240wn-plugin-cabinet-defaults.js).
- **P2:** [Record shared-foot assembly](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/plugins/bob-ledger-tools/src/242kc-plugin-record-sheet-foot.js).
- **P3:** [Derived Prose cabinet](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/plugins/bob-ledger-tools/src/241tc-plugin-cabinet-prose.js).
- **P4:** [Record Card and LINK-band behavior](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/docs/record-card.md), [native metadata link index](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/plugins/bob-navigation-hotkeys/src/188-link-index.js).
- **P5:** [Canonical record identity](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/plugins/bob-ledger-tools/src/242ia-plugin-record-sheet-identity.js).
- **P6:** [Record walk classification](https://github.com/bobs-org/bob-plugins/blob/0d01a73872f355928191ef30a54914fb21b6fd09/plugins/bob-ledger-tools/src/242t-plugin-record-walk-model.js).
- **M1:** [Mac completion-context decoding](https://github.com/bobs-org/bob-mac-capture/blob/481b3fd3cc8efc04e89e2e38584806a01296d023/Sources/CaptureCore/CompletionRowContent.swift), and [record completion surface policy](https://github.com/bobs-org/bob-mac-capture/blob/481b3fd3cc8efc04e89e2e38584806a01296d023/Sources/CaptureCore/CaptureRecordPresentation.swift).

No live album-size distribution, user usability test, Mac latency measurement, or prototype integration was performed. Consequently, ten rows, the exact ranking weights, excerpt density, and cold-load behavior remain validation questions. The graph-cache and new shorthand designs are recommendations inferred from the inspected architecture, not existing APIs or measured implementations.

## 12. Recommended solution

**Proceed with a small authoring-and-reading feature built on normal links.** In record observations, let `#` and the existing `/` typing alias open a clearly album-scoped picker. Search by title, stem, and alias; accept explicitly into `[[album/stem|Title]]`. Allow exact stem/quoted-title shorthand at submission, with clear refusal for unresolved or ambiguous targets. Preserve `#hide` and protected literal contexts.

Add a passive **Links** cabinet above Properties, with **Links to** and **Linked from**, deduplicated rows, a short source excerpt, and a jump to each occurrence. Count only authored references between canonical sibling records; suppress generated navigation, track duplication, and hidden occurrences by default. Open for 1–10 displayed rows using the existing session-latched cabinet mechanism. Keep the walk rail and distinguish its footer label as **Walk**.

Prioritize accurate ownership, ordinary-link portability, explicit acceptance, incremental data, and readable context. Those deliver the intuitive, reliable, and beautiful experience sought here; a new relationship database or graph interface does not improve this first version enough to justify its cost.
