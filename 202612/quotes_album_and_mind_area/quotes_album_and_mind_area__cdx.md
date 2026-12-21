# A root album for quotes, with a home for independent learning

Independent research by cdx · 21 December 2026 · `bob.md:93–94` · `^quotes-album`

**I would convert `quote.md` in place, keep the route singular, and promote the existing `mind.md` to one top-level area.** Use one record per saved item. Make the passage easy to embed without the rest of the record. Keep the existing block addresses working. The migration fits Bob today, including bulk creation, area navigation and a browsable Base.

The best reason to do this is retrieval. A line heard on a technology podcast may be most useful when thinking about relationships. The podcast can stay in Dev while the line turns up in Love. The current note is already excellent for reading straight through and costs almost nothing to maintain. If reading it end to end were the only goal, I would keep the single file. The album earns its extra files and filing decisions through direct links, retrieval by use, and the ability to add context to one passage over time.

## What is actually in the vault

I checked the task and its only child against vault revision `cee7f6234`, matching the local sync status at inspection. The task asks for a root album and makes one or two new areas conditional on confidence. It prescribes no schema, name, external enrichment or bulk cleanup. I used Bob `0.10.0+116.g12682e3` and bob-cli `12682e39a`. All migration writes described as tests went to disposable fixtures. I left the live vault and application code unchanged.

| Observation | Consequence |
| --- | --- |
| `quote.md:1–15` is an untyped child of `mind`, links to `me` and `lit_notes`, and explicitly promises stable block embeds. | Keep the path, links and historical anchors. A filename based on a block ID alone cannot satisfy an old block embed. |
| The 7,099-byte file has 37 callouts and 37 IDs that remain distinct when lowercased. All fit Bob’s explicit-stem alphabet. The last ID ends at EOF without a final newline. | Use the ID verbatim for the record filename. Read through EOF. The last item, `dirt-flowers-garden`, was added in vault commit `401aa69e8` on the day of the task. Recheck before applying. |
| Of the 37 first lines, 28 use a spaced em dash, three use ` -- `, and six have neither. Twelve callouts continue below the first line. Fourteen contain wikilinks. Four contain five web URLs in total. | The extraction boundary is the standalone ID. Review the credit and context of every row. Splitting exclusively on a dash loses data. |
| `books-are-useful` at lines 37–39 is a reminder to find a passage in a particular episode. The election item is an excerpt, `wabi-sabi` reads like a definition, and `love-is-like-a-fart` explicitly doubts its source. | Count 37 saved items, including one lead. Preserve the text and uncertainty. There is no basis for calling the collection 37 verified quotations. |
| Exact `[[quote]]` occurs 694 times in 133 tracked Markdown files, including 33 generated files, 42 under `lit/` and 25 under `ref/`. The only `quote#` wikilink I found was the literal placeholder in the instructions on line 8. | Almost all the value of link compatibility comes from keeping the note path. Preserve the old IDs too because the original promises them and private or external consumers are invisible to this scan. |
| The live checks gave 18 areas, six top-level, nine albums, 319 records, zero album or record warnings or errors. The two root albums are `podcasts` and `question`. | Reuse a working convention. `question.md` demonstrates a singular route and `question.base` a direct-folder filter. `podcasts.md` demonstrates cross-area filing. The conversions landed in `95b96fbe4` and `56b87d64d`. |

The native Dataview query counted 134 inbound files including the self-example. Its page links are deduplicated, so I checked occurrences separately with targeted Git searches for literal and qualified links, embeds, and fragments in the opened vault. In `lit_notes.md:27–41` and `lit/7_habits.md:13–16`, `[[quote]]` often labels a passage already stored elsewhere. Replacing every such link with a new record would silently expand the project and could change its meaning.

## Which responsibility is missing?

**Promote Mind.** The decisive evidence predates this album. `h2_role.md#^z-240410-9x` explicitly names investment in mental capital. `12qs.md#^z-240603-0w` asks how to keep reading high-quality material every year. `mind.md` already links the collection with literature notes, podcasts, questions and study. Six root-level notes currently name Mind as parent, including `lit_notes`, `12qs`, and this collection. These historical signals describe the intended use of the area. The present area descriptions in `root.md` leave general learning, reflection and forming judgments without a clear home. The proposed filing below gives that activity 19 of 37 items even after assigning specific uses elsewhere.

Use the ongoing test from `area.md`. If the album disappeared tomorrow, *choose what to read, learn from it, and revisit how I think* would still be work worth tending. A useful summary is “Reading, independent learning and reflection.” Put `parent: "[[root]]"` and `type: "[[area]]"` on `mind.md`, replace its old parent, retain import provenance and the existing body and IDs, and give it a normal `## Tasks` home. Preserve the old `h2_role` connection as a related link if wanted. Leave the old tick/tock history inert. Do not infer a clock policy, default task type or new project from the conversion.

Two current links, `work_ref.md:368` and `ref/zorg/work_ref/decision_frameworks.md:53`, target `mind#^z-250802-0j`. Moving that body to a legacy notebook would require a separate link migration. There is also a generated `_generated/tag_pages/topic/mind.md`. Bob resolved the top-level note in my fixture with both present. Check the same in Obsidian. In the current vault Bob rejects `area=mind` as an ordinary note. Typing just the parent link on the album would leave that problem in place.

**Stop at one area.** I considered these alternatives against the same test.

- **Soul or a separate philosophy area.** `h2_role.md#^z-241209-0e` names spirituality, but `soul.md` points to one reading and an old action list, `now_soul.md` has no actual actions, and the present meditation task is in `body.md#^meditate`. An ethical insight or a religious speaker alone says little about a standing spiritual practice. Reconsider if a sustained practice, community or set of commitments needs its own review.
- **Home or Own.** This is the stronger independent second candidate. `h2_role.md#^z-240410-9c` and `home.md` describe maintenance. The current task query surfaced a dryer purchase in `cash.md:203` and a tire repair in `gkeep_gdocs_inbox_dump.md:18`. Some work may indeed be split awkwardly. No quote in this set makes a good test of that boundary. Decide separately when there is a recurring group of upkeep tasks that neither purchases nor existing responsibilities serve well.
- **Writing, Wisdom or Quotes.** Writing for a particular project already has an owner. A general writing practice can start in Mind. Wisdom describes subject matter and Quotes describes a format. Neither gives a useful new rule for filing tasks.

Mind should not absorb everything someone learned from a book. Keep applied planning in GTD, software craft in Dev, health in Body, personal relationships in Love, and entertainment in Fun. Leave existing books, questions and podcasts where they are. No parent changes to reading tasks or unrelated records are needed.

## Proposed filing for all 37 items

Ask **“Where would I want to find this again?”** Choose one live area by use. The table is a reviewed starting judgment, not metadata inferred from the author or medium. The names are the existing IDs without carets.

| Area | Count | Stems |
| --- | ---: | --- |
| Mind | 19 | `drown-in-river`, `living-is-hard`, `injustice-anywhere`, `genius-enthusiasm`, `books-are-useful`, `rage-and-serenity`, `trump-lost-2020`, `thinking-without-writing`, `quantity-is-quality`, `questions-without-answers`, `diplomacy-barrel-of-gun`, `follow-the-masses`, `clever-vs-wise`, `founders-vs-followers`, `starving-man-eats-from-floor`, `small-minds-great-minds`, `wabi-sabi`, `tyranny-dressed-as-safety`, `dirt-flowers-garden` |
| GTD | 7 | `skate-to-the-puck`, `make-the-iron-hot`, `deck-chairs-on-titanic`, `satisficing`, `powerful-habits`, `indecision-vs-wrong-decision`, `risks-in-barbed-wire` |
| Love | 4 | `hatred-ended-by-love`, `honesty-blunt-instrument`, `love-is-like-a-fart`, `secret-between-three` |
| Fun | 4 | `politicians-and-diapers`, `pobodys-perfect`, `dekoi`, `bitter-batter` |
| Dev | 1 | `two-hard-problems` |
| Body | 1 | `exercise-discipline-affection` |
| Family | 1 | `woo-hoo-mountain-dew` |

Review Body first if the intended application was caring for a dog, which belongs in Love under the current summary. Family assumes the point of the line is remembering Nona. The sports and risk sayings are in GTD for planning use. If they are mainly general reflections, Mind is more natural. None of these decisions needs to change the filename or embed.

## What I would build

### Keep one familiar name and one way to file

Use `quote.md`, `quote.base`, `quote/<old-id>.md`, noun `quote`, title **Quotes** and route `@quote/`. A new plural `quotes.md` with the singular page as a historical pointer is the strongest alternative. Its scaffold passes `bob albums create root quotes -n quote -s 'Lines worth revisiting.' -d`. It avoids converting a document in place. But the 133 existing linking files still land on the old page. More importantly, capture keys on the **folder**. In a plural fixture, a draft ending in `@quote/` without an explicit ID previewed a task in `mac_inbox.md`. That is an expensive typo. A single singular route matches `question.md`.

The singular creation command in the real vault correctly refuses the existing note. Do not move the file out of the way to make that command happy. Prepare a reviewed in-place conversion in an isolated working copy. Use the create dry run against an empty destination there as a shape reference. Preserve the introductory links, keep a related link to Mind when changing the parent, make the capture example current, and let Bob insert `## Records` above the first authored H2. A minimal target header follows. Retain the actual creation timestamp supplied by the scaffold if using one.

```yaml
---
parent: "[[root]]"
type: "[[album]]"
title: Quotes
summary: Lines worth revisiting, filed by where I use them.
index_facets: [area, credit]
record:
  noun: quote
  label: Quote
  fields:
    area:
      label: Area
      description: Choose the life area where you would want to use or revisit this line.
      required: true
      values: area
    credit:
      label: Credit
      description: Give a short speaker, work or source label as saved and omit it if unknown.
---
```

The required scalar `area` has no default. Inbox notes, the root and projects are invalid. Omit `walk_by` for area outline order and title within each area. The stored index is independently flat here. `index_group_by: area` needs a Choices field and would be invalid. The display facets give context without a second taxonomy. There is no status, forced author directory, topic rule, or area track. The root gains only the Mind row in its Areas catalog. Album membership appears in Branches and occupied Area Cards at render time.

Customize `quote.base`. The starter still groups by `status` even for an album without it (`src/native/records/init.rs:17–67`). Adapt `question.base` to filter on `file.folder == "quote"` and `note.type == link("record")`. Keep its linked title formula. Group the table on area, show title, credit and area, and sort titles ascending. An optional second view can group by credit. Avoid a chronology view until there is meaningful history. Bob’s record creation time is the import time here. The 32 IDs introduced together by `1d354ed4d` on August 6 reflect an earlier conversion. The original discovery dates are a separate question.

### Preserve the experience of quoting

Use a short memorable title. Keep the actual words in one bullet under `## Quote`. Only the words belong in that section. A first-level section selector and a two-space nested bullet produce it with current capture.

```text
Thinking without writing @quote/^thinking-without-writing
- area:: mind
- credit:: Leslie Lamport
- #Quote
  - If you're thinking without writing, you only think you're thinking.
```

Use `@quote/` without a caret when a new automatically derived stem is fine. Link the whole record with `[[quote/thinking-without-writing]]`. Use `![[quote/thinking-without-writing#Quote]]` for the passage and cite the source alongside it when needed. This includes the section’s Markdown structure and omits the credit field. [Obsidian’s link guidance](https://obsidian.md/help/links) and [embed documentation](https://obsidian.md/help/embeds) distinguish a heading target from an individual block. Keep the heading stable and put commentary elsewhere.

Put provenance and commentary in ordinary `## Notes` through Bob. A record may have an episode, a rough timestamp, two source URLs, and a separate “inspired by” link. Those facts answer different questions. A compact credit need not swallow them. For example, this literal update preserves the timestamp which the capture grammar rejects as a marker.

```sh
bob records update quote two-hard-problems -d \
  -n 'From Episode 404 of [[podcasts/talk_python|talk_python]] at ~21:00.'
```

Preview with `-d` and remove it only for an approved write in the implementation copy. For the two below-the-line credits (`honesty-blunt-instrument`, `satisficing`), lift a short label and keep the complete credit with the source context. Keep the two dated links for `tyranny-dressed-as-safety` together. Preserve uncertain language, `%yeats`, `%feynman`, `%joshuai`, spelling, and literal `UNKNOWN` in source context if omitted from the short label. Do not silently “verify” quotations. `[[eat#hop]]` is already suspect. There is no matching heading in `eat.md`. `eat/hop_hing.md` has `lid: "hop"` and `legacy_eat.md:181` records an old ID collision. Preserve the raw citation and offer the direct record link as a separately reviewed clarification.

**Compatibility choice.** Keep the original 37 callouts with their separate `^id` lines, in order under `## Quotes` after the index. Label this section once as a frozen edition, giving the migration date and the rule that edits and additions go to the records. Keep `[[me]]` and `[[lit_notes]]` in the introduction. This costs about 7 KB of duplicate history and duplicate search hits. It preserves the original scroll and exact embed contents without a new projection writer. New quotes will appear in the index and records only. Old embeds keep the historical wording. If live updates to old embeds become essential, test a migration to direct section embeds in real consumer notes before removing any anchors. A link stub cannot transclude the original passage.

### Why I chose body text over a required field

I also tested a required scalar `passage` with `index_facets: [area, credit, passage]`. It gives stronger validation, a table with the actual words, and one-page scanning that includes future quotes. It is the better choice **if those are the main goals**. It puts entire passages, including a 540-character lead, into the generated index, and a field has no native passage block to embed. [Obsidian properties](https://obsidian.md/help/properties) store single-line text without Markdown formatting. The existing note specifically teaches reuse by embedding. That tips the decision toward a section. Avoid maintaining both a live field and a live body.

The cost is real. Bob accepts a title and area with no passage. Give the album a copyable example and check content explicitly at import. A saved template could reduce repeated typing. Revisit enforcement if empty records actually recur. No new CLI, schema extension, capture sigil, plugin, Mac client work or recurring generator is justified for this set.

## Rehearsal and a safe cutover

I used a temporary vault with the real callouts, area metadata, root catalog, selected legacy notes and one candidate album. It included the same-named generated Mind note. I stripped unrelated owned album catalogs from the fixture. I did not run a live sync or test the Obsidian UI.

- In separate probes, `bob records new -S <id> -n '… ^q'` preserved a literal bullet ID. Ordinary capture rejected that suffix as a task marker. A bulk draft containing the episode timestamp in a note also failed. Keeping the quotation in a section and attaching context through `records update -n` avoided both issues.
- In the final run I started without a Records section. All 37 items passed one `bob capture -d` preview and one bulk capture. I then supplied context to 22 records via the update command. The new files contained all original lead texts, credits or their retained source forms, continuation content, wikilinks and URLs. I compared these as extracted content, with original callout formatting checked separately in the preserved appendix. All 37 original callouts survived there. The new bodies had 36 Quote sections and one Lead.
- Following the stored forward links visited 37 distinct records before returning to the start. Reverse links agreed. `bob albums list -a mind` showed 19 of 37. Seven nonempty slices matched the table. `bob areas sync -d` proposed a single new row under Root. After applying that preview to the fixture, area and album sync previews were clean. Area, album and record checks passed with no errors or warnings.
- `me.md` produced one informational `album_child_reparent` finding because its parent is `[[quote]]` and it lives outside the folder. The existing podcasts album has similar findings. Leave `me.md` alone for this task. Do not turn personal reflections into records to silence an informational hint. Revisit its parent separately. Missing area, inbox area and a duplicate explicit stem were rejected as intended.

**Implementation sequence**

1. Re-read the task, sync status, Git status, source and existing destinations. The tested SHA-256 of `quote.md` was `d73e2c07b06566439e78bb9437075e81806ea65fc1039410be44b06d04daf32c`. If it has changed, rebuild the inventory against the new file. Reject duplicate IDs, unconsumed content, name or folder collisions, and extra unreviewed rows. Save a manifest of ID, title, area, short credit, section, passage and source notes for comparison.
2. In isolation promote Mind and preview the Areas catalog. Prepare the album and Base in place. Keep the authored appendix outside Bob’s generated callout. Run a small pilot with the lead, the long excerpt, the timestamp and the two-URL item. Build the full batch from the clean pre-import state with one blank line between records. Use `@quote/^<id>` explicitly. Create records via Bob and supply each note once. The capture batch is atomic. Subsequent updates are separate writes. Rebuild a failed staging copy or compare prior results before resuming to avoid duplicate notes.
3. Compare the manifest and original blocks, then run `bob areas check`, `bob albums check`, `bob records check quote`, `bob records check`, `bob albums list -f json`, `bob areas sync -d` and `bob albums sync -d`. Apply only reviewed catalog repairs through their Bob writers. Confirm `root_default`, 37 paths and index links, one complete walk, no new warnings, and no unrelated repairs. Against this unchanged baseline expect 19 areas, 10 albums and 356 records.
4. In Obsidian open a bare backlink, an original block embed, a new section embed, the longest record and the Base. Confirm the Root and Area Cards, the seven slices, Mind’s Pareto link and a new capture preview. Inspect the legacy section for duplicate text or confusing placement. The headless checks cannot certify those rendering details.
5. Publish only the reviewed vault changes together after rechecking the originals. Expected paths are `mind.md`, the generated catalog in `root.md`, `quote.md`, `quote.base` and 37 direct children of `quote/`. Assemble and verify the migration away from the syncing vault, then publish the reviewed result as a single change. Bob’s live catalog commands can commit and sync, so check their target and remote before using them. Verify sync and recheck on another client. If rollback is needed, preserve any new records or edits first, then revert the scoped migration and check catalogs and anchors. Never reset unrelated vault work.

The relevant contracts are `decisions:root-albums-hang-from-vault-root`, `decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`, `decisions:album-fields-carry-descriptions`, `decisions:record-section-bullets-select-record-h2s` and `decisions:album-tracks-are-stored-projections`. Implementation references are `docs/records.md` (Root albums, Record walk, Capture), `docs/areas.md` (Root album slices), `src/native/albums/index.rs:74–115`, `src/native/albums/registry.rs:808–850`, `src/native/records/area.rs:78–116,255–300`, `tests/cli/albums_sync.rs:1706` and `tests/cli/capture/record.rs:290`.

## Requirement adjustments

- **Preserve compatibility explicitly.** Keep all old anchors and the historical wording. Use live section embeds for new work. The archival copy is a deliberate, bounded duplication.
- **Migrate the collection, including the unresolved lead.** Give `books-are-useful` a title such as “Lead — Books are useful” and `## Lead` until the actual words are available. Do not create a fabricated quotation, a task checkbox or a status system for it.
- **Limit the area change to promoting Mind.** No new second area, no broad reassignment of reading projects, and no mass ingestion of backlinks. The table is a recommendation to review, especially the personal cases.
- **Make passage completeness a migration check.** A green schema check alone misses an empty body. Require exactly one nonempty Quote or Lead section per imported item and verify its text against the manifest.

## Recommended solution

Convert `quote.md` into the root album **Quotes**, preserve the dated original collection beneath the index, and create the 37 ID-named records through Bob. Promote `mind.md` in place. File by where a line will be useful, keep credit short, and put the reusable words under `## Quote`. This gives Bryan one capture route, one editable home per passage and a way to return to the exact collection he already saved.
