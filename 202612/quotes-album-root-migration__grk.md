# Migrate quote.md to a root album

**Recommendation.** Add one top-level area, `mind`, then make a root album `quotes` (noun `quote`) whose records are the 37 entries in `quote.md`. Keep `quote.md` itself. File each quote with an explicit stem equal to today's block id, a required `words` field, and a three-way `shelf` (line, passage, joke) so the album still has a chapter to read. Do not add `soul`. Do not add a household area in this same change. Do not change bob-cli.

This is a good idea. `quote.md` is already a collection of one durable thing, repeated. It is the same move as the question album (18 Dec 2026) and the word-of-the-day album (4 Dec 2026). A literal reading of the task — delete the file, one record per callout, area required, no other fields — would be a bad migration. The adjustments below are what make it a good one.

## What the task is

`bob.md` `^quotes-album` says: migrate `~/bob/quote.md` to a new root album. The only child says to decide whether a new area note is justified, and to add one or two if that is confident. There is no schema, no stem, and no instruction about the links that already point at `quote.md`.

## What quote.md actually is

The note is a commonplace book, parent `[[mind]]`, 37 callouts, 37 unique block ids (`^drown-in-river` and the rest). Each entry is a `> [!quote]` callout, sometimes a second paragraph of source or commentary, then the block id. The intro says other notes should transclude with `![[quote#^<block-id>]]`.

That embed contract is unused. A vault search finds 695 `[[quote]]` / `[[quote#` / `[[quote|` wikilinks in 134 files, and one `![[quote` hit, which is the instruction line inside `quote.md` itself. The live links are type markers in literature notes (`[[quote]] from pg::203`), not jumps to a block. `quote.md`, `quotes.md` as an album, `quote/`, and `quotes/` do not otherwise exist. Stems `quotes` and the noun `quote` are free. Explicit record stems may contain hyphens (`[A-Za-z0-9-]`), so today's block ids are legal filenames when passed with `-S`.

`mind` is not an area. It is a legacy zorg role note (`parent: [[h2_role]]`) whose children are `quote.md`, `lit_notes.md`, `phd.md`, `break.md`, `12qs.md`, and `now_mind.md`. The old role list in `h2_role.md` defines `#mind` as "Investment into mental capital" (reading blogs and books, plus items that have since become their own areas: GTD, meds, software learning). `#soul` is a heading with no children. `#own` is house, car, bike, cash, and machines, of which cash and the computers already have homes.

The literature-note `[[quote]]` markers are a different object: a quotation anchored to a page of a book. This migration does not import them. `12qs.md` is a cousin of the question album, and it stays put too.

## What the album model already decides

Governing decisions:

- `decisions:root-albums-hang-from-vault-root` — `parent: "[[root]]"` is allowed only with a required scalar `area` field (`values: area`, no default). Inbox notes are not areas. Omitted `walk_by` walks by area without writing that key. Root albums do not mint `tracks/area/` pages. Slices paint on Area Cards at render time. `root.md` stores no albums catalog.
- `decisions:album-tracks-are-stored-projections` — `bob albums sync` is the only track writer. Tracks are how a collection becomes one readable chapter.
- `decisions:album-fields-carry-descriptions` and `decisions:album-choices-carry-descriptions` — every new field and choice needs one sentence, or an explicit `null`.
- `decisions:album-choice-field-rules` — `set` / `require` / `always_sets` exist, and they do not fit this album. Shelf does not determine area.
- `decisions:areas-hang-from-the-vault-root` — top-level areas parent `root.md`. The "six" areas are the current vault, not a closed enum in the software.
- `decisions:vault-root-is-path-canonical` — `root.md` is the hub. The album parents that hub. It does not become a seventh kind of root.

Live albums today: nine. Two are already root albums. `podcasts` (15 shows) walks by area because a show belongs to a life area and you do not read the album as a book. `question` (1 record, created 18 Dec 2026) is the closer twin: short texts worth keeping, an explicit `walk_by` that is not area, and `area` still required. `word_of_the_day` shows the other half of the pattern (a short text field, `suggest` on the credit, `dated_notes: true`) but it correctly hangs under `love`, because every word is for that one household.

Track pages render the first eligible featured field as a quote callout. Eligible means a scalar Text field without `suggest`, once the longest value in the album is at least 80 characters. The renderer writes `> [!quote] <field label>` and then the field's lines. Several passages in `quote.md` are well over 80 characters, so a `words` field turns the shelf tracks back into the callout list this file already is. The record body is appended after that callout. Putting the same words in the body would show them twice.

`bob records new` writes fields via `-s`, note bullets via `-n`, and the walk line. With `dated_notes: true`, a `-n` bullet is stamped with the write minute. There is no flag for free leading prose. That is why the quote text belongs in `words`, which capture and `records new` already know how to set. Text values may contain newlines; the writer stores them as one JSON-quoted YAML scalar. Commentary that is not the quote stays in the body, inserted after the walk line, so the migration minute is not painted onto old notes.

`## Source` plus a single fence is stripped from tracks as a legacy dump. Do not use that shape for commentary.

`bob albums create root <stem>` scaffolds the locked `area` field, the note, and the `.base`. Further fields go through `bob albums update`. `bob albums sync` rewrites walk lines, the index, and tracks.

## Critique

The task is right about the destination and thin about the shape.

A root album is the right owner. The 37 quotes are not one life area: software, family, shows, decisions, and politics are all in the file. `decisions:root-albums-hang-from-vault-root` exists for that case. Parenting the album under `fun` or under a new `mind` would hide the other slices, which is the alternative that decision rejected. One album per area would split the capture route and the walk, which the same decision rejected.

The file's real virtue is that it is one page you can read. An album index of 37 titles is a table of contents, not that page. Root albums deliberately do not build area tracks. Without some other Choices field, sync has nothing to assemble, and the migration trades a readable note for a pile of files. `shelf` is the field that gives the chapter back. It is not a decoration.

The stem must not be `quote`. Those 695 links open `quote.md` as a marker in the middle of a sentence. An album at that stem would make every literature-note click land on the collection index. Keeping the file, and putting the collection at `quotes`, separates the marker from the book. The unused block-id embed can be replaced, in the stub, by `[[quotes/<stem>]]`. Nothing in the vault has to be rewritten for that, because nothing transcludes the blocks today.

I would not make this a prose album. A prose album feeds one authored note. These quotes are not beats of one essay. I would not make each quote its own prose note either: that drops the schema, the capture route, and the area slices. I would not extend field kinds, relax `values: area`, or mint area tracks. The reopen conditions on the root-album decision are not met. I would not backdate `created`. The file has no per-quote date, and today's `created` meaning is "when Bob filed the record." I would not correct wording on the way in. "Excercise", "titantic", and the unfinished Bob Nystrom entry ("too lazy to find it") are the record. I would not pull literature-note quotations into the album. They are annotations of a source, and they are why `quote.md` has to survive.

`bob records new` cannot set a timeless body paragraph. That is a real writer gap. The schema below routes around it. I am not treating it as work to build before this migration.

## The area question

Add `mind`. Do not add a second area in this task.

`mind` is the missing sphere, and this migration is what makes the gap concrete. About 21 of the 37 quotes are ideas about ethics, politics, learning, or how the world works. They are not health, money, software, the GTD practice, the job search, or family. The required `area` field will paint those counts on an Area Card. Filing MLK under `fun` or `gtd` to satisfy the field would make the slice a lie. The vault already named this sphere: `h2_role.md` `#mind`, the note `mind.md`, and `quote.md`'s own parent. `now_mind.md` still holds old reading actions (`o P0` zorg lines, not `#task` checkboxes), including books that are not dev work.

Promote `mind.md` in place so `[[mind]]` keeps resolving. Set `parent: "[[root]]"`, `type: "[[area]]"`, and a one-line summary: "Reading and reflection that is not a project: books, ideas, and commonplace quotes." Leave the existing body, including the zorg provenance keys. Do not convert `now_mind.md` into Bob tasks here. An area is allowed to start task-poor. The quotes are its first honest residents. GTD stays its own area. Software learning stays in `dev`. Meds and caffeine stay in `body`. The old role bundled those; the current areas already peeled them off.

`soul` should not be added. The role heading has no breakdown, `soul.md` is a book link, and `now_soul.md` is an empty "Next Actions" title. A spiritual area with nothing to hold would exist to answer "one or two" with a second name.

`home` / `own` is the other historical hole, and I am not confident enough to add it here. The old `#own` charter is operational (laundry, trash, mail, the car, the bike, the house). `cash` took the money, `dev` took the machines, and `home.md` still has household notes under `own`. `now_home.md` does not exist, and this pass did not find a live `#task` stream that is homeless. Adding it would be a task-rehome project, not a side effect of quotes. If a second area still feels missing after `mind` exists, look at household upkeep next.

That is the adjustment to the child task: add the one area the quotes need, and leave the second alone.

## Adjustments to the requirements

These are changes to what `^quotes-album` literally says. Each one is load-bearing.

1. **Stem `quotes`, noun `quote`, title Quotes.** `quote.md` stays as the literature-note marker. Its body becomes a short pointer at `[[quotes]]` and the new link form `[[quotes/<stem>]]`. Parent stays `[[mind]]` once that note is an area.
2. **Add `mind` first**, by promoting `mind.md`, then `bob areas sync`. The album does not parent `mind`. It parents `root`, and `mind` is one area value among others. If `mind` is rejected, stop. Do not file the philosophical quotes under stand-in areas.
3. **Add `shelf`**, a required single-value Choices field, even though the task did not name it. Set `walk_by: shelf` and `index_group_by: shelf`. The root default would walk by area, which is the right walk for podcasts and the wrong walk for an anthology. Area slices still paint on the Area Cards.
4. **The quote text lives in a required text field `words`**, not in the body and not in the title. No `suggest`, so tracks render it as `> [!quote] Quote` once the long passages cross 80 characters. The title is a short name. The stem is the old block id, passed explicitly, because title normalization turns hyphens into underscores.
5. **Attribution is an optional suggested text field.** It is the index facet. Source URLs and "inspired by" links stay in the body when they are real links, not a second copy of `words`. No `url` field: some entries have two links, some have a wikilink, most have neither.
6. **Do not stamp migrated commentary.** `dated_notes: true` is for later reactions ("heard this again"). Historical commentary is body prose after the walk line. Do not pass it as `-n`.
7. **Preserve the words**, including the unfinished Nystrom entry and the typos. Do not invent `created` dates.
8. **Out of scope:** literature-note quotes, `12qs.md`, `now_mind.md` task conversion, a `soul` area, a `home` area, and any bob-cli change.

## Recommended schema

Create with:

```sh
bob albums create root quotes -n quote \
  -t Quotes -e '💬' \
  -s 'Lines, passages, and jokes worth keeping, one quote per record.'
```

Then one `bob albums update quotes` envelope. `area` is already there; `field.set` only replaces its description. Add the other fields, then set the walk and the index. Choice and field descriptions are the sentences below, not `null`.

| Field | Kind | Required | Role |
| --- | --- | --- | --- |
| `shelf` | choices, `list: false` | yes | Chapter outline and walk. |
| `area` | `values: area` | yes | Life area where the line is useful. Locked because the parent is root. |
| `words` | text, not `suggest` | yes | The quote. Featured on tracks as a quote callout. |
| `attribution` | text, `suggest: true` | no | Short credit. Index facet. Empty when nobody is credited. |

Shelves, in this order:

- **line** — 💬 Line. A sentence kept for its wording, including a line from a show when the sentence is the point.
- **passage** — 📄 Passage. A paragraph, definition, or clipping kept for the argument, not a sentence you would repeat alone.
- **joke** — 😄 Joke. Kept to retell for the laugh. A funny line that also makes a point still lands here when the laugh is why it was saved.

Field descriptions:

- shelf: "Pick why it was saved: a line to repeat, a passage to reread, or a joke to retell."
- area: "The life area where this quote is useful, not the place you heard it."
- words: "The quote itself, in the wording worth keeping, without the attribution or your commentary."
- attribution: "The person or work to credit, in the short form you would say out loud. Leave empty when nobody is credited."

Also set `dated_notes: true`, `walk_by: shelf`, `index_group_by: shelf`, and `index_facets: [attribution]`. Leave `tracks` unset so every shelf gets a page. Do not set `always_sets`. Do not add a status field. A quote does not have a to-try / done lifecycle.

No `default` on `area`. Capture completes it against live areas, and `mind` has to exist before the first record or the philosophical rows cannot be filed.

A one-line record, after a dry-run of this exact shape:

```sh
bob records new quote "Injustice anywhere" -S injustice-anywhere -d \
  -s shelf=line \
  -s 'area=[[mind]]' \
  -s 'attribution=MLK' \
  -s 'words=Injustice anywhere is a threat to justice everywhere.'
```

The stored note is frontmatter plus the walk line. Tracks then show the words as the callout, and the index row is `Injustice anywhere — MLK`. Passages go in `words` with real newlines in the `-s` argument. Commentary, when there is any, is inserted under the walk line as ordinary paragraphs (wikilinks left as they are, including `%yeats`, `%feynman`, and `%joshuai`). Then `bob albums sync`, `bob albums check`, and `bob records check quote`.

`quote.md` after the records exist:

```markdown
---
parent: "[[mind]]"
---

# Quotes

The collection lives in [[quotes]]. Each quote is a record: `[[quotes/<stem>]]`, where `<stem>` is the old block id (`[[quotes/drown-in-river]]`).

This note is the `[[quote]]` marker literature notes use. It is not the collection.
```

Do not retarget the 695 marker links.

## Filing proposal

Area means "where it is useful," not "where I heard it." Shelf follows the three descriptions above. This table is a proposal to edit, not a fact. Change a cell rather than the schema. Counts at this proposal: mind 21, gtd 7, fun 7, dev 1, love 1. Passage is 4 records (Greene, the 2020 clipping, satisficing, wabi-sabi). Joke is 6. The other 27 are lines.

| Stem | Title | Shelf | Area | Attribution | Body besides the words |
| --- | --- | --- | --- | --- | --- |
| `drown-in-river` | Drown in the river | line | mind | Extraction | |
| `living-is-hard` | Living is hard | line | mind | Loudermilk | |
| `injustice-anywhere` | Injustice anywhere | line | mind | MLK | |
| `politicians-and-diapers` | Politicians and diapers | joke | fun | Mark Twain | |
| `genius-enthusiasm` | Genius and enthusiasm | line | mind | a fortune cookie | link to `eat#hop` |
| `books-are-useful` | Books are useful | line | mind | Bob Nystrom | keep the "too lazy to find it" sentence in `words`; it is the record |
| `rage-and-serenity` | Rage and serenity | line | mind | Charles Xavier | "From the movie *X-Men: First Class*." |
| `hatred-ended-by-love` | Hatred ended by love | line | mind | Buddha | |
| `honesty-blunt-instrument` | Honesty is a blunt instrument | passage | mind | Robert Greene | book title can sit in the body; the paragraph is `words` |
| `trump-lost-2020` | Trump lost 2020 | passage | mind | | the clipping is `words`; the Readwise URL goes in the body |
| `two-hard-problems` | Two hard problems | line | dev | Talk Python | episode pointer to `podcasts/talk_python` |
| `love-is-like-a-fart` | Love is like a fart | joke | fun | | "maybe twit" note, linking `podcasts/twit` |
| `skate-to-the-puck` | Skate to the puck | line | gtd | Wayne Gretzky | |
| `thinking-without-writing` | Thinking without writing | line | mind | Leslie Lamport | |
| `make-the-iron-hot` | Make the iron hot | line | gtd | Yeats | keep `%yeats` in the body |
| `quantity-is-quality` | Quantity is quality | line | mind | | the article URL in the body |
| `questions-without-answers` | Questions without answers | line | mind | Richard Feynman | keep `%feynman` in the body |
| `pobodys-perfect` | Pobody's perfect | joke | fun | The Good Place | |
| `deck-chairs-on-titanic` | Deck chairs on the Titanic | line | gtd | twit | the glossary paragraph and the Quora URL; preserve "titantic" |
| `diplomacy-barrel-of-gun` | Diplomacy and the gun | line | mind | twit | |
| `satisficing` | Satisficing | passage | gtd | The Organized Mind | the paragraph is `words` |
| `follow-the-masses` | Follow the masses | line | fun | Josh | keep `%joshuai` |
| `clever-vs-wise` | Clever versus wise | line | gtd | Albert Einstein | the `fortune.nvim` / dashboard note |
| `dekoi` | Dekoi | joke | fun | Josh | keep `%joshuai` |
| `powerful-habits` | Powerful habits | line | gtd | The One Thing | the `old_ref` link |
| `indecision-vs-wrong-decision` | Indecision versus wrong decision | line | gtd | Tony Soprano | the decision-frameworks link |
| `founders-vs-followers` | Founders versus followers | line | mind | | "UNKNOWN" stays empty attribution; the bobdoto link goes in the body |
| `starving-man-eats-from-floor` | Starving man | line | mind | twit | |
| `risks-in-barbed-wire` | Risks in barbed wire | line | mind | Blackish | |
| `exercise-discipline-affection` | Exercise, discipline, affection | line | mind | a YouTube comment | preserve "Excercise"; the `goog` link in the body |
| `small-minds-great-minds` | Small minds, great minds | line | mind | Blaise Pascal | |
| `secret-between-three` | A secret between three | line | mind | Benjamin Franklin | the podcast link |
| `wabi-sabi` | Wabi-sabi | passage | mind | twit | the definition is `words` |
| `bitter-batter` | Bitter batter | joke | fun | twit | |
| `woo-hoo-mountain-dew` | Woo-hoo Mountain Dew | joke | love | Nona | |
| `tyranny-dressed-as-safety` | Tyranny dressed as safety | line | mind | Erik Voorhees | the tweet and newsletter links in the body |
| `dirt-flowers-garden` | Dirt, flowers, garden | line | fun | Barbara Howard | |

Two judgments that are easy to flip, and should be flipped in the table rather than by adding a field: movie lines whose content is an idea (`drown-in-river`, `living-is-hard`, `rage-and-serenity`) are `mind`, not `fun`, because the area is usefulness. `deck-chairs-on-titanic` is `gtd` because he uses it for futile work. `clever-vs-wise` and `powerful-habits` are `gtd` because they are about how to act. `two-hard-problems` is the only `dev` row. `woo-hoo-mountain-dew` is the only `love` row.

## Order of work

1. Promote `mind.md` and run `bob areas sync`. Confirm `bob areas list` shows `mind` under `root.md` and that inbox notes are still the only areas excluded from `values: area`.
2. Dry-run `bob albums create`, then create `quotes`.
3. Apply the update envelope. Read the new schema back with `bob records show quote` before any record exists.
4. Dry-run one short record and one passage (Greene or the 2020 clipping) and read the planned Markdown. Confirm `area` is `"[[mind]]"`, the stem kept its hyphens, and `words` round-trips newlines.
5. Create the 37 records. Insert body prose only where the table's last column is non-empty. Leave the walk line as the first body line.
6. `bob albums sync`, then `bob albums check` and `bob records check quote`. Open `quotes/tracks/shelf/line.md` and confirm the callout is the quote, once, and that a passage is readable there.
7. Replace the body of `quote.md` with the stub. Search once more for `![[quote#^` and expect only whatever the stub itself documents.

Done looks like this. Root Card's Branches cabinet lists Quotes. The mind, gtd, fun, dev, and love Area Cards show a root slice whose count matches the table. The album index groups by shelf, with attribution after the title. `[[quote]]` in a literature note still opens the marker. A new quote is `Name @quotes/` plus `shelf`, `area`, `words`, and an optional `attribution`.

## What I would not do instead

Keep the single file, and add a Dataview table. The track decision already rejected a query layer as the projection. The capture route and the area slice are the point of moving.

Parent the album under `mind` and skip the root. That hides the dev, gtd, fun, and love quotes from those areas, which is the case the root-album decision was written to avoid.

Steal the stem `quote` so today's marker clicks open the album. That preserves an accident. The marker and the book want different notes now that the book is no longer the file those sentences point at.

Store `words` in the body as a hand-built callout and leave the field out. New captures would not match the migrated notes, and a text field is what the track renderer already turns into `> [!quote]`.

## Risks

- Promoting `mind.md` puts a seventh top-level area on the root catalog and gives it a hue from the usual fallback (no configured color yet). The note's old zorg bullets are not `#task` lines, so the walk should not gain a pile of tasks. Check that after sync rather than assuming it.
- A root album's slice is render-time. It will not appear as a stored row in `mind`'s `## Albums` callout. That is the decision, not a missed sync.
- `words` for the Greene passage and the 2020 clipping are long JSON-quoted YAML lines. They read well on the track and awkwardly in source mode. That trade is accepted so capture can file the next quote without a body edit.
- Featured-field status is album-wide. One long passage turns the callout on for every shelf, including the short jokes. That is what we want.
- The filing table will be wrong in places. The schema does not depend on my area column. The migration does depend on `mind` existing, or on an explicit decision to stop.
