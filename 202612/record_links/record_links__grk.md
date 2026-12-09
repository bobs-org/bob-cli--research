# Same-album record-to-record linking

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should Bob make it easy to mention another record in the same album while leaving a note on a record (especially from the capture panel)? Is `#<record_note_name>` the right syntax, with `/` as its alias, plus a Links cabinet on the record card? Critique the plan, adjust requirements where justified, and recommend a solution.
- **Evidence:** glossary Record Note, Record Card, Album Note, Capture, Capture Alias, Capture Panel, Cabinet, Property Card, Task Mention, Task Relation; `decisions:mac-capture-is-a-thin-client`, `decisions:capture-sigils-say-where-what-how`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:capture-reserves-clock-tags`, `decisions:capture-expands-unique-type-prefixes`, `decisions:similar-tasks-are-a-settled-heads-up`, `decisions:unblocked-tasks-are-offered`, `decisions:album-tracks-are-stored-projections`, `decisions:card-editors-cover-authored-type-fields`; `docs/records.md`, `docs/capture.md` (Record notes, `#<type>`), `docs/reference/capture-syntax.md`, `docs/reference/cli/capture-complete.md`, `docs/reference/plugins/{record-card,cabinets}.md`, `docs/reference/mac-capture/{wikilink-completion,typing-tips,capture-previews}.md`, `docs/guides/see-task-mentions.md`; bob-cli `src/native/capture_language/{record.rs,type_marker.rs,rewrite.rs}`, `src/native/capture_complete/{model.rs,render.rs,tests/records.rs}`; bob-plugins `plugins/bob-ledger-tools/src/{240wa-plugin-cabinet-model.js,240wn-plugin-cabinet-defaults.js}`; live `bob capture-parse` / `capture-complete` / `capture-rewrite` / `capture-related` / `albums list` against `~/bob`; Bryan's `~/.config/bob/config.yml` `cabinets:` block.
- **Date of evidence:** 2026-12-09 (bob-cli `a77f43fa`, bob-plugins `0d01a738`, capture grammar 43, capture-complete `schema_version` 1).
- **Peer reports:** not consulted (per swarm instructions).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Hash routing | 688.83 × 934 px | 94.8% |
| Today versus proposed | 669.734 × 505 px | 97.5% |
| Links cabinet | 426.875 × 614 px | 100.0% |

## Bottom line

**Yes — this is a good idea, and I would ship it.** Same-album record mentions are a real gap. The vault already wants them: 66 of 74 `sase_blog_zettel` notes already hand-write `[[sase_blog_zettel/stem|Title]]` in `## Notes`, and eat/podcasts already say “better than X” / “inspired by Y” the same way. Capture already has the muscle memory (`#` after a space, `/` as its alias) and the album index (`record_target`). The record card already has a cabinet stack waiting for a first extra.

**Do not store `#<record_note_name>`.** Treat `#` / `/` as a picker trigger that inserts a canonical titled wikilink, then let a render-time Links cabinet read those wikilinks. That is the reliable, beautiful version of the request.

Three constraints make it intuitive:

1. **The shortcut is album-scoped; the bytes are ordinary Obsidian.** `#mayor` on a zettel opens only sibling records. Accepting writes `[[sase_blog_zettel/mayor_vs_cockpit|Mayor vs Cockpit]]`. Hover, graph, rename, tracks, and editions then work for free.
2. **Inbound is derived, never written.** No `LINKS` / `LINKED FROM` writer on record notes. The cabinet paints from the metadata cache, the way cabinets already absorb catalogs at render time.
3. **Today’s type menu on a record item is a trap.** Live `Better than # @eat/ani_ramen_house` opens `task_type` (ARCH, BUILD, CHORE, FIX, …). Picking `#fix` then dies with `record_marker_unsupported`. Reclaiming that slot is a fix, not a new sigil.

Closing a schema `related:` link field, unique-apply on first letters, or auto-backlinks is **not** a prerequisite. The unused `related` / `companions` link-field fixture in capture-complete tests shows the structured-field path already exists and Bryan’s live albums do not use it.

## Critique of the plan

The plan as stated: reuse `#<type>` on record create/update as `#<record_note_name>`; trigger excellent completion when `#` or `/` is typed after a space; add a Links cabinet of inbound/outbound same-album record links, default open unless there are many (>10).

**The idea is good.** Records are durable entities that naturally point at each other. Capture is already the place notes get left (`@eat/ani_ramen_house` parent text is the first note; other first-level bullets are notes). The type marker is invalid in that context, so the `#` key is free *on record items*. `/` is already the `hash_menu` alias (`glossary:Capture Alias`, `decisions:mac-capture-is-a-thin-client`). Cabinets already have `{ open_up_to: N }` (`docs/reference/plugins/cabinets.md`; Bryan’s config uses 5 for catalog cabinets).

**The stored form is the wrong half of the idea.** Record titles have spaces (`Amy's Omelette House`, `Mayor vs Cockpit`). A hashtag cannot spell them. `#hide` is already a whole-token tag on record note bullets. Obsidian tags would pollute the tag pane. Track projections and reading editions would show raw hashes instead of links. Inbound would need a custom scanner instead of `metadataCache.resolvedLinks`.

The analog that already works is task wikilinks: `((` is a picker; the draft stores `[[note#^id]]`. `:` is a picker; the draft stores `@route:block-id`. `#` on a record note should be the same kind of picker.

**`[[` is not a substitute.** Live `[[pho` on an eat update completes `phone.md` and Google Photos notes — zero restaurants. Vault-wide wikilink ranking cannot prefer 107 restaurants over the rest of the vault. The value of `#` is the *scope*, not a new on-disk language.

**A Links cabinet is the right surface.** The record card today has only Properties plus the details fold (`docs/reference/plugins/record-card.md`). Walk already occupies the rail (`‹ Ani Ramen House · 🍽️ Eat · 3 of 104 · … ›`). Mentions belong in a numbered extra above Properties, not in YAML and not on the rail.

**Do not copy task relations.** `~` / `~~`, labelled LINKS lines, and reconcile-minted LINKED FROM chips are a task-block writer (`docs/guides/link-related-tasks.md`, `glossary:Task Relation`). Record notes have no managed relation line; adding one would churn every touched record, fight byte-preserving updates, and spawn bob on paint. Mentions (`glossary:Task Mention`) are the closer analog: the sentence is the context, inbound is reported, you edit the source to remove it. For records, report inbound in a cabinet instead of writing it back.

## Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — `#` / `/` is a picker; the stored mention is a titled wikilink.** Accepting `#pho` (or `/pho` after the existing alias) replaces the token with `[[<album>/<stem>|<title>]]`. The draft never keeps `#pho`. Preview equals capture because dry-run already sees the wikilink (`wikilink_target` spans already fire on record updates).

**ADJ-2 — Fire after whitespace in note text, including mid-sentence.** Type markers today are *item-edge only* (`type_marker.rs` leading/trailing transparent runs, with routes treated as transparent). That is why `Better than # @eat/ani_ramen_house` opens `task_type`, while `Better than #pho House @eat/ani_ramen_house` is silent prose. Restricting mentions to the type-marker slot would only allow a link at the start or end of a note. Zettel notes need `Fold → #mayor` in the middle of a bullet. Trigger: `#` or `/` after a space or tab, outside code, wikilinks, and field values.

**ADJ-3 — Note regions only; never the create title, never field values.** Create parent text is the title (`docs/records.md`). Update parent text is the first note. Field values are already opaque and own `#` (`docs/reference/cli/capture-complete.md`). Mention completion follows that split.

**ADJ-4 — Exact `#hide` on a note bullet stays the hide tag.** Live `@eat/ani_ramen_house` plus `- leftover #hide` parses as `record_update` with no `record_marker_unsupported`. Parent-line `#hide` currently *does* refuse; leave that quirk alone unless a later pass wants parent notes to hide too. Completion may list a record titled Hide; accepting inserts a wikilink. Submitting the whole token `#hide` without accepting keeps the tag.

**ADJ-5 — Unaccepted `#query` is prose, not a refusal.** Today `#fix` at a record edge refuses the whole capture. After this change, leftover `#spicy` writes as note text. Bare `#` at a mention site stays incomplete (add a name, pick a row, or `\#`). Reliability comes from completion, not from treating every hash as a required identifier.

**ADJ-6 — `/` needs no extra grammar.** Live `capture-rewrite` already maps `Better than / @eat/ani_ramen_house` to `Better than # …` with alias `hash_menu`. Whole-draft `/` stays Go To Tasks. `/` glued to `@eat` stays the record route. Implement mention completion on `#`; the alias falls out.

**ADJ-7 — Count unique neighboring records, default `open_up_to: 10`.** Four zettel hubs already have 11–15 inbound mentions (`plan_mode_is_a_gate` 15, `agents_are_single_turn` 15, `sase_is_a_meta_harness` 14, `research_swarms` 11). Eat’s real sibling outs are 0–1. Ten is the right “busy hub, start closed” line. Count undirected unique records so a both-ways pair is one neighbor. Zero neighbors: omit the cabinet (empty catalogs already get none).

**ADJ-8 — Name the cabinet Links; rename the walk footer to Walk.** The `n` footer today reads `Links 3/104` (`docs/reference/plugins/record-card.md`). A Links cabinet plus a Links footer is a collision. The rail already is the walk. Cabinet noun **Links**; footer **Walk 3/104**. Built-in default `cabinets.record.links: { open_up_to: 10 }` so it works before Bryan adds a config line. `all.records` is the album/track Records cabinet and must not steal this key.

**ADJ-9 — Exclude walk-line ‹ › ↑, `parent` / `type`, self-links, and tracks.** Every record already has two sibling wikilinks on the walk line; counting them would open the cabinet on every note and drown real mentions. GKeep-imported eat notes often self-link (`[[eat/clark_bagels|clark_bagels]]` on `clark_bagels.md`); drop those. Schema Link fields that point at a sibling *do* count (the test album already has `related:` / `companions:` as `values: link`; live albums do not, yet).

**ADJ-10 — No unique-apply in v1.** Eat has 107 titles; only 5 of 25 first letters are unique. Type unique-apply (`decisions:capture-expands-unique-type-prefixes`) is for a seven-name vocabulary. Record mention menus stay a list. Tab/Return inserts the selected row. A later pass may unique-apply only when the query is a unique prefix of one sibling.

**ADJ-11 — No bob spawn on cabinet paint.** `decisions:cabinets-absorb-catalogs-at-render-time` and the record card rule: opening, folding, or collapsing never requests a new report. The plugin reads `metadataCache.resolvedLinks` / backlinks, filtered to the album folder. Completion reuses the lazy album index `record_target` already uses (`decisions:capture-keystrokes-have-latency-budgets`: nothing per keystroke scales with the vault; never open record bodies to build the menu). Empty `@eat/` is 32 KB / 107 rows today; a mention menu of the same index fits the type-menu 50 ms budget.

**ADJ-12 — Out of scope for v1:** cross-album mentions, labelled record relations (`~`), writing inbound into the target note, creating a record from an unmatched query, a Links cabinet on Track Cards, unique-apply, an album-level graph, and `bob records links`. `[[` remains the vault-wide escape.

## What happens today

Live on 2026-12-09, grammar 43, vault `~/bob`, 8 albums / 311 records.

### Capture

| Draft | Result |
| --- | --- |
| `Better than # @eat/ani_ramen_house` (caret after `#`) | `capture-complete` context `task_type`, 9 type rows, `initial_selection: none` |
| `Better than #p @eat/ani_ramen_house` | `task_type` rows PLAN plus refused typed `P` |
| `Better than the other spot #fix @eat/ani_ramen_house` | `record_marker_unsupported`: `` `#fix` is a task marker, and record notes take none outside field values `` |
| `Ramen Nagi @eat/` + `- Better than #pho` | same refusal on the note bullet |
| `Ramen Nagi #fix @eat/` | same refusal on the create title |
| `Better than #pho House @eat/ani_ramen_house` | `record_update`, no diagnostic — mid-line hash is prose |
| `Better than / @eat/ani_ramen_house` | `capture-rewrite` `expand_sigil_alias` → `Better than # …`, alias `hash_menu` |
| `/ @eat/ani_ramen_house` at byte 1 | no alias (whole-draft Go To) |
| `@eat/ani_ramen_house` + `- leftover #hide` | `record_update`, `#hide` kept |
| `Better than [[pho @eat/ani_ramen_house` | `wikilink_note`: `phone.md`, Photos notes — no restaurants |
| `@eat/` | `record_target`, 107 rows, 32 KB (`andgrain` · Liked · …) |
| `@eat/ani` | 1 row, `Ani Ramen House` |
| `Ramen Nagi @eat/` through `capture-related` | `mode: record_note`, `matches: []` — similar-records is a duplicate heads-up, not a mention tool |

Record items are claimed before type parsing (`capture_language/record.rs`). Complete `#TYPE` markers outside field values refuse, with a `#hide` exception on note bullets. Completion does not know that: it still serves `task_type` on a record edge.

Mac Capture is a thin client: rewrite, complete, preview, and submit all go to bob (`decisions:mac-capture-is-a-thin-client`). Typing tips already teach `/` → `#` after a word, “or in a notebook section bullet (`/` after an album route stays `@eat/`)”.

### Record card and cabinets

The record card paints title, schema fields, a Properties cabinet (`-0`), and a walk rail as the floor. There is no extra content cabinet. `PROPERTY_CARD_CABINET_KINDS` has no `links` key. Bryan’s config opens catalog cabinets with `open_up_to: 5` and album Schema `open`. Record cards ignore those keys because they do not show Areas/Records/etc.

The Record Card editor already completes `[[` / `((` in Text/Suggest/Link stages via the shared LINK band. Notes live in the Markdown body, not in that editor. Capture is still the place a dated note is born.

### Vault census (walk line stripped)

| Album | Records | Notes with any wikilink | Files with a real same-album record link | Same-album outs | Max unique outs | Task-like `[[…#^id]]` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| adventures | 29 | 14 | 0 | 0 | 0 | 30 |
| eat | 107 | 17 | 14 | 14 | 1 | 103 |
| movies | 13 | 2 | 0 | 0 | 0 | 0 |
| podcasts | 15 | 2 | 2 | 2 | 1 | 2 |
| sase_blog_zettel | 74 | 74 | 66 | 161 | 6 | 5 |
| subscriptions | 29 | 0 | 0 | 0 | 0 | 0 |
| tv | 23 | 0 | 0 | 0 | 0 | 0 |
| word_of_the_day | 21 | 0 | 0 | 0 | 0 | 0 |

Zettel is the product case: `Fold → [[sase_blog_zettel/mayor_vs_cockpit|Mayor vs Cockpit]]` and `Alt host: [[sase_blog_zettel/sase_is_a_meta_harness|SASE Is a Meta-Harness]]` already sit in dated notes, next to `#hide` rec bullets. Eat’s real links are “better than [[eat/salad_house|saladho]]” and a handful of GKeep self-links. Podcasts use an **Inspired by** line pointing at another show. Most albums barely link because the typed path is long and `[[pho` does not find the restaurant.

None of the eight live albums declares a schema Link field. The capture-complete test album does (`related`, `companions`). Structured related fields are available and unused; in-note mentions are how linking actually happens.

## Recommended solution

Ship **album-scoped mention completion** plus a **render-time Links cabinet**. Keep `#` / `/` as the gesture. Keep wikilinks as the bytes.

### 1. Capture: `record_mention`

On a claimed record item, in note text (update parent, first-level note bullets, nested notes, section notes), a `#query` token after whitespace opens a new `capture-complete` context `record_mention`.

- **Candidates** come from the same lazy album index as `record_target`: grammar-addressable sibling stems, title, status, up to two `suggest` fields. Exclude the update’s own stem. Include earlier items in the same draft that create a sibling (staged overlay), so a bulk create-then-annotate can mention the new record.
- **Rank:** exact / prefix on title or stem, then fuzzy title, then the rest in `record_target` order. Boost siblings that share the current record’s `walk_by` choice when that field is set (eat category, zettel section). Do not unique-apply.
- **Replacement** covers the `#query` token (sigil included) and inserts `[[<album>/<stem>|<title>]]`. `cursor_after` lands after the closing `]]`. No trailing space unless the type-marker leading case already would have added one and the next byte is not whitespace.
- **Empty `#`:** full sibling list, `initial_selection: "none"` (same as bare type `#`).
- **Row chrome:** reuse `record_target` (`Ninja Sushi — Liked · Sushi · Clark`). Mac already paints that list (`docs/reference/mac-capture/capture-previews.md`).
- **`[[` still wins** inside a wikilink. Field values still own `#`. Create titles still refuse task markers and do not open mentions.
- **Commit** does not resolve leftover hashes. The wikilink is already in the draft if the user accepted a row.
- **Grammar:** this is a capture behavior change (`feat(capture)!` if `#TYPE` on a record item stops refusing). Bump `grammar` when parse spans for mention tokens exist; keep `schema_version: 1` and add the context additively (`cli_rules.md`: `capture-*` siblings grow additively).
- **Latency:** name the lane `complete-hash` on record items. Bench before/after against empty `#` on an eat update and on a zettel update (`decisions:capture-keystrokes-have-latency-budgets`). Hold, never blank; latest-wins.

`/` stays an alias. After rewrite, completion sees `#`. No second context.

### 2. Record card: Links cabinet

Add `links` to `PROPERTY_CARD_CABINET_KINDS` as a content cabinet, ranked just above Properties so a record card numbers it `-1`. Noun **Links**. Role content. Only on record cards.

**Look.** Drawer front plus tray, same as every cabinet (`docs/reference/plugins/cabinets.md`). Header summary still tells the truth when closed: `3 out · 2 in`, or `4` when every neighbor is both-ways. Attention chips are for problems, not for “you have links”.

**Body, top to bottom:**

1. **Both ways ⇄** — records that mention this one and are mentioned by it. One row each, title as the album card would show it, status chip, one-line excerpt from *this* note’s outbound bullet (the sentence you wrote).
2. **Out →** — remaining outbound. Title, chip, excerpt from this note.
3. **In ←** — remaining inbound. Title, chip, excerpt from *their* mentioning bullet. Click jumps to that bullet in the other record (same navigation commands as walk arms). Hover preview on the title.

Direction is in the group label, the arrow, and the excerpt source. Color can follow the card hue for both-ways, a slightly stronger fill for out, a cooler fill for in — labels still carry the meaning (`decisions` palette rule for figures applies equally to UI: do not rely on hue alone).

**Default open** when unique neighbors are 1–10, closed at 0 (cabinet omitted) and at 11+. Latch the first-paint result for the session; an explicit `-1` always wins. Config:

```yaml
cabinets:
  record:
    links: { open_up_to: 10 }
```

Built-in when the block is absent. `all.links` is valid and harmless on cards that have no Links cabinet.

**Data.** Plugin-side: for path `eat/ani_ramen_house.md`, take resolved outbound wikilinks whose target is another `type: [[record]]` in `eat/`, plus inbound from that folder via backlinks. Drop the first-body walk line (already parsed for the rail). Drop `parent` / `type`. Drop self. Keep heading/block suffixes as the parent record. Keep schema Link-field values. Do not spawn bob. Do not write frontmatter. Session open/close only.

**Walk footer.** Change `Links 3/104` to `Walk 3/104` so the cabinet owns the word Links. The rail copy stays.

**Collapsed card.** If neighbors exist, a quiet `N links` chip may sit with the choice chips; it is not required for v1.

### 3. Extra functionality that earns its keep

These are part of the recommended v1, not later wishlist:

- **Same-group boost** in the mention menu when `walk_by` is set. Cheap, and it matches how Bryan walks eat (by category) and zettels (by section).
- **Excerpt on cabinet rows.** A link without the sentence is a graph; the sentence is why you linked (“better than Salad House”, “Fold → Mayor vs Cockpit”).
- **Jump to the mentioning bullet** on inbound rows. Task mention chips already do this (`docs/guides/see-task-mentions.md`).
- **Draft-local creates** in the picker. Bulk capture is real (`glossary:Bulk Capture`).
- **Preview spans** for inserted wikilinks (already `wikilink_target`) so the capture preview shows the link before Return.
- **Include schema Link fields** in the cabinet so a future `related:` field and in-note mentions share one map.

### 4. What I would not add

- **Storing `#name` in the note.** Spaces, `#hide`, tags, tracks, inbound scan.
- **Auto-inserting a backlink bullet on the target.** Noisy, undated-wrong, fights `unblocked-tasks-are-offered` / `similar-tasks-are-a-settled-heads-up` (explicit selection, no silent linking).
- **A required `related:` field.** Live albums do not have one. The note is the relation.
- **Reusing `~`.** Still a refused task marker on records; it means labelled task relations everywhere else.
- **Vault-wide `#`.** That is `#<type>` on tasks. Scope is the product.
- **Opening the cabinet because there is a problem.** Cabinets already refuse that.
- **Nested scrollers** inside the cabinet (`decisions:cabinets-absorb-catalogs-at-render-time` rejected them).

## How the figures read

**Reader question:** When should `#` on a record draft open sibling completion?

**Caption:** A typed hash opens sibling completion only on a record item, in note text, after whitespace, and when it is not the exact `#hide` tag. Titles, fields, and task items keep today’s rules.

![Hash routing](same_album_record_linking__grk_assets/hash-routing.svg)

Rendered size: 688.83 × 934 px; fit scale: 94.8%.

**Reader question:** What should `#pho` write on a restaurant note?

**Caption:** Today the same keystroke opens task types and the capture is refused. The proposal opens same-album siblings, stores a titled wikilink, and lets the Links cabinet read it.

![Today versus proposed](same_album_record_linking__grk_assets/today-vs-proposed.svg)

Rendered size: 669.734 × 505 px; fit scale: 97.5%.

**Reader question:** How should the Links cabinet show direction?

**Caption:** The header counts unique neighbors and starts open at 1–10. Both-ways rows sit first, then outbound with this note’s excerpt, then inbound with theirs. Walk-line ‹ › neighbors stay on the rail.

![Links cabinet](same_album_record_linking__grk_assets/links-cabinet.svg)

Rendered size: 426.875 × 614 px; fit scale: 100.0%.

## Implementation sketch

Three repos, bob-cli first (`decisions:mac-capture-is-a-thin-client`, `cli_rules.md`, `docs.md`).

1. **bob-cli grammar + complete.** Stop classifying note-region `#` on record items as `task_type` / `record_marker_unsupported` (except `#hide`). Add `CompletionContext::RecordMention`. Reuse `RecordTargetCandidate` fields; change `replacement` to the wikilink. Tests next to `capture_complete/tests/records.rs` and `capture_language` record marker tests. Docs: `docs/capture.md` Record notes, `docs/reference/capture-syntax.md`, `just docs-gen` for `capture-complete`. Mark the grammar bump with `!` if refusals change.
2. **Bob Mac Capture.** Decode `record_mention` with the existing `record_target` row painter. Alias `/` already produces `#`; no Swift grammar. Typing tip `hash_menu` stays. Bench `complete-hash` on a record update.
3. **bob-plugins.** `links` cabinet kind, record-card mount, metadataCache scan, Walk footer copy, config key, `-1` numbering. No vault write. No bob spawn on toggle. Cabinet tests next to `374k-exports-cabinets.js`.
4. **Decision record** at plan time: mention picker vs stored hashtag vs schema field; cabinet vs written LINKS line; `open_up_to: 10` unique neighbors.

## Risks

- **Habit collision.** `#fix` on a task types it; `#fix` on a record is a mention query. The item’s record card in the capture panel already shows which mode you are in. The current trap (type menu, then refusal) is worse.
- **`#hide`.** Keep the whole-token exception; never auto-apply a record named Hide.
- **Hub density.** Zettel hubs already exceed 10 inbound. Starting those cabinets closed is the point of ADJ-7, not a bug.
- **Self-links and walk lines.** Filter them or the cabinet is noise on every eat note.
- **Rename.** Canonical `album/stem` paths follow Obsidian rename; title aliases can drift if a title changes without a rename. Acceptable; stem is identity (`docs/records.md` filename rule).
- **Mac CI.** Capture JSON is a contract the app must decode. Land bob-cli first; old app keeps showing `task_type` until it knows `record_mention` — so ship the grammar so unknown contexts return a list the old app already renders, or gate the context behind a version the app checks. Prefer additive JSON with `record_target`-shaped rows so an older app that ignores unknown `context` still inserts `replacement`.

## Recommendation

Implement album-scoped `#` / `/` mention completion that inserts `[[album/stem|Title]]`, plus a record-card Links cabinet of unique same-album neighbors, default open at 1–10, with Out / In / Both ways, walk neighbors excluded, inbound derived at paint time.

That is the plan, with the stored hashtag, the item-edge-only trigger, written backlinks, and the walk-footer name collision removed.
