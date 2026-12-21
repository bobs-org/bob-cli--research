# Quotes as a root album, and the areas Bob is missing (`^quotes-album`)

*Researcher: cld · 2026-12-21 · task `[[bob#^quotes-album]]` (type CLEAN)*

> **Task:** "Migrate the `~/bob/quote.md` file to a new root album!"
> **Sub-requirement:** "Think hard about whether or not a new area note is justified (I've
> been thinking that I may be missing one or two for a while now) and add one or two if you
> are confident in them."

## TL;DR

- **Yes, migrate. But the root album only makes sense if each quote's `area` is derived,
  not typed.** A root album requires a required `area` on every record
  (`decisions:root-albums-hang-from-vault-root`). For quotes, "which life area is this?"
  is usually a meaningless question. Copy the `question` album's pattern instead: a
  required **`topic`** choice field with `always_sets: [area]`, so picking a topic fills
  the area. Capture then costs a handle, the words, and a topic, and you never type an
  area.
- **Add a `mind` area. This is needed, not optional.** Without it, about 23 of the 36 real
  quotes have no honest area among `body`/`cash`/`dev`/`gtd`/`job`/`love`. With it, they
  land there and the other 13 spread across `dev`, `gtd`, `love`, and `fun`. `mind.md`
  already exists as the zorg-era Horizon-2 hub "Investment into mental capital". It is
  quote.md's current parent, and it is stranded off the area tree. Retype it in place.
- **A second area, `home`, is justified but separate.** Seven of `cash`'s 21 open tasks
  are household or possessions tasks (dryer, paper towels, watch batteries, a chair, …),
  and the zorg `own › home/car` notes are stranded. I'm confident it's real, but it isn't
  needed for the quotes album. Land it as its own commit with a reviewed task-move list.
- **Keep the stem `quote` (don't rename to `quotes`).** 694 `[[quote]]` links in 134
  files keep resolving, and the capture route becomes `@quote/`.
- **Make each record a short handle title plus a verbatim `text` field.** Don't use the
  whole quote as the title. I verified that a long quote as a title breaks: bob fails with
  a raw `File name too long (os error 36)`. I filed this as **`bob-cli-11w`**. A quote
  title would also blow up walk lines and track headings. The existing block IDs become
  the explicit record stems (`quote/drown-in-river.md`), so identity carries over.
- **Prototyped end to end in a scratch vault on the live `bob`.** The schema below passes
  `bob albums check` and `bob records check` with zero findings. The topic rule fills
  `area`. One bulk capture creates many records in one transaction. Area slices appear
  for mind/dev/love/fun. The topic tracks render each quote as a `> [!quote]` callout,
  close to how `quote.md` looks today.

## 1. What exists today

### 1.1 `quote.md`

- **Shape:** 37 `> [!quote]` callouts, each followed by a hand-made block ID
  (`^drown-in-river`, `^two-hard-problems`, …). There's an H1, an intro, and a "Related
  notes" list (`[[me]]`, `[[lit_notes]]`).
- **Parent:** `[[mind]]`, which is not an area. The chain runs `quote → mind → h2_role →
  horizon → legacy_org → root`, so the note is effectively unfiled.
- **Content:** 36 real quotes, plus one placeholder that isn't a quote: `^books-are-useful`
  ("Quote about why books are useful (too lazy to find it in the podcast)"). Two entries
  are a fact-check passage (`^trump-lost-2020`) and a definition (`^wabi-sabi`), not
  aphorisms.
- **How quotes get added:** by hand-editing the file. The two newest arrived this morning
  from Kelly's MacBook in two edits. The first left a dangling `— ` attribution that the
  second edit finished. Nothing gives structure, completion, or a capture route.
- **History:** git history keeps the zorg-era version (`git show 1d354ed4d^:quote.md`).
  Its IDs encode the original capture dates, e.g. `240410#CP` = 2024-04-10. The
  2026-08-06 "Modernize" commit replaced them with block IDs, so `git blame` shows
  2026-08-06 for 32 of the 37 quotes.

### 1.2 What points at it

| Inbound | Count | Meaning |
| --- | --- | --- |
| `![[quote#^…]]` embeds | **0** | The intro says the block IDs exist "so other notes can pull a quote in", but nothing does. |
| `[[quote]]` links | **694 in 134 files** | Zorg-era "this is a quote from the source" markers in ref and lit notes (`org_mode_ref`, `neorg_ref`, `books`, …). They aren't album content and shouldn't be harvested. |
| Children with `parent: [[quote]]` | 2 | `me.md` (3 of Bryan's own aphorisms, "My personal thoughts / quotes about life") and `_generated/queries/zoq/links/quote_links.md` (a zorg query snapshot). After migration, `bob albums check` reports both as `album_child_reparent/info` (verified). |
| Code and dotfiles | 0 | Nothing in bob-cli, bob-plugins, or chezmoi reads `quote.md`. |

Broken or legacy links inside the note: `[[eat#hop]]` points at a heading that no longer
exists; the target is now the record `eat/hop_hing`. `[[twit]]` (×2) is bare and resolves
only through Obsidian's shortest-path match to `podcasts/twit`. `%yeats`, `%feynman`, and
`%joshuai` are zorg person sigils. `people.md` resolves the first two (W. B. Yeats,
Richard Feynman); `%joshuai` isn't in `people.md`.

### 1.3 The album machinery this would use

- **Root albums** (`parent: "[[root]]"`) require a required, scalar `area` field
  (`values: area`) that resolves to a live, non-inbox area. The Root Card lists them under
  Branches, and Area Cards paint `🌳 ROOT` slice rows from `bob albums list -f json`
  `slices[]` (`docs/records.md` "Root albums"; `decisions:root-albums-hang-from-vault-root`).
- **Precedents:** `podcasts` (area typed per record) and `question` (a `topic` choice with
  `always_sets: [area]` and `rules.set.area`).
  - In `question`, every construct this design needs already runs on the live vault:
    `rules`, `always_sets`, `values: area`, choice descriptions, and the root parent. Bead
    `bob-cli-111` ("adopt choice-field rules and root albums on live vault notes after
    host currency passes") is closed. **No new bob release or host gate is needed.**
- **Album tracks:** stored chapter pages, one per Choices value. A scalar Text field
  without `suggest` whose longest value is ≥ 80 characters is "featured". Each track
  renders it under the record's H2 as a quote callout (`docs/records.md` "Album tracks").
  In practice, a `topic` field gives you themed reading chapters of quotes for free, and
  they print through `bob ref create`.
- **Index facets** render full field text in the `[!records]` index, with no truncation
  (`src/native/albums/index.rs` `row_facets`). With `index_facets: [text, by]`, the album
  note still reads as one list of quotes.

### 1.4 Prior research I'm reversing

`research:202611/record_type_capture/record_type_capture__cld.md` said quotes "should not
become record kinds … the single note is deliberate," because the block IDs were for
embedding. Two things changed:

1. The embedding use never happened (0 embeds).
2. Albums have since gained tracks with featured-quote callouts, root albums with area
   slices, choice rules, index facets, Record Cards, and Mac capture.

The 2026-11 objection no longer holds. `research:202611/bob_notebooks/bob_notebooks__cld.md`
Q1 also asked, still unanswered: "Should there be a `home` area …? Should `quote` go under
`fun`, `love`, or a new `mind` area?" This task is the natural place to answer it.

## 2. Critique: is this a good idea?

**Yes, with one condition (derived area) and a few scope adjustments.**

What the album buys:

1. **A real capture route.** `@quote/` works from `bob capture`, Bob Mac Capture, and
   Obsidian capture, with field completion and `suggest` values for `by`, `source`, and
   `via`. That replaces hand-editing a growing note, which already produced a
   half-finished entry today.
2. **Structure without losing readability.** The album index lists every quote's words
   and author on one page. That's verified; see §6.
3. **Themed chapters.** Topic tracks are generated pages of quotes rendered as callouts,
   so they read and print well.
4. **A per-quote home for context.** Each quote can collect notes over time ("used this
   in a toast", "found the original passage") in `## Notes`, with dated leads, Record
   Links, and backlinks.
5. **Cross-area visibility.** A craft quote shows up as a ROOT slice on the `dev` Area
   Card, and a family saying on `love`.
6. **The vault-root collection shelf.** Quotes join `podcasts` and `question` in the Root
   Card's Branches.

What it costs:

1. About 37 record files plus 6 stored track pages instead of one note. Tracks duplicate
   bytes, which is the accepted cost in `decisions:album-tracks-are-stored-projections`.
2. Each capture needs three things: a handle, the words, and a topic. Today it's one
   callout line. The handle isn't new work: Bryan already invents one for every quote as
   its block ID.
3. Wikilinks inside Text fields render escaped on generated surfaces (verified: a
   `source` of `[[podcasts/talk_python|Talk Python]] episode 404` prints as
   `\[\[podcasts/talk_python\|Talk Python\]\] episode 404` on the track page). So links
   belong in note bullets, not in field values.

**The real risk is the required `area`.** If each quote needs a hand-picked area, the
album taxes every capture with a question that has no good answer ("which life area is
*Pobody's perfect*?"). It would also leave about two-thirds of the collection forced into
an unrelated area. If you don't adopt the topic→area rules below, prefer a non-root album
owned by `mind` (§8, option C). As specified, the root album is right only with derived
area.

## 3. Are areas missing? Yes: `mind` for sure, `home` probably

An area is "an ongoing sphere of responsibility with no end state"
(`glossary:area-note`). The test I used: is there a recurring kind of note, task, or
record that today lands in the wrong area or in no area at all?

### 3.1 `mind`: high confidence, do it in this task

Evidence:

- **The quotes themselves.** Of the 36 real quotes, 23 are about wisdom/character or
  society/politics (§4.3). None of `body`, `cash`, `dev`, `gtd`, `job`, or `love` fits
  them.
- **Stranded legacy subtree.** `mind.md` is the zorg Horizon-2 role "Investment into
  mental capital" (reading, books, learning). Its subtree (`lit_notes` with about 25 lit
  notes, `12qs` (Feynman-style favorite problems), `phd`, `break`, `now_mind`) still hangs
  off `h2_role`, outside the area tree. The 2026-11 notebook research counted it at
  "11 notes, 447 lines" in the top level alone.
- **Root albums are already bending.** `podcasts/ted_radio_hour` (category *ideas*) was
  forced into `fun`. `question` will need a home for non-dev questions.
- **Sparse areas are normal here.** `fun` has 1 open task, and `family` and `vacation`
  have 0. An area that mostly hosts albums and notebooks is consistent with how the
  vault already works.

Proposed boundary: if it's about software, it goes in `dev`. If it's about the GTD
practice or productivity books, `gtd`. If it's about the job search, `job`. Everything
else about reading, learning, ideas, and thinking goes in `mind`.

Proposed frontmatter. This retypes the existing `mind.md`, so its 28 inbound `[[mind]]`
links keep resolving:

```yaml
---
parent: "[[root]]"
type: "[[area]]"
summary: "Reading, learning, and ideas: books beyond work, lit notes, quotes, and questions worth thinking about."
color: violet
---
```

`violet` is one of the 8 area palette hues (`src/native/pomodoro_homes/palette.rs`). The
live areas already use green, magenta, blue, aqua, and yellow, leaving `violet`,
`orange`, and `red` free.

Move the zorg body into a `legacy_mind` notebook ("Zorg-era mind notes, moved here from
mind.md on 2026-12-21"), the same pattern as `legacy_body` and `legacy_cash` on
2026-11-10. Then run `bob areas sync` so `root.md`'s Areas catalog gains the row. The
existing children (`lit_notes`, `12qs`, `phd`, `break`, `now_mind`) can keep
`parent: [[mind]]` and are filed automatically. Turning them into notebooks is optional
later cleanup.

The new area gets its first real task from this migration: finding the missing Bob
Nystrom quote (§5.3).

### 3.2 `home`: medium-high confidence, land it separately

Evidence:

- **Household tasks parked in `cash`.** Seven of `cash.md`'s 21 open tasks are about the
  house or our possessions, not money: "Clean out book bag", "Replace watch batteries!",
  "Put Fantasy Island cards somewhere safe!", "Buy Kirkland paper towels once I have a
  job!", "Sync watches with app on phone!", "Buy a portable chair or stool!", and
  "#home BUY new dryer!". `body.md` has "Put all clothes away!". The `cash` summary
  ("Money, purchases, and paperwork") invites this, because anything you buy looks like
  cash.
- **Stranded `own` subtree.** zorg's `own` role (house upkeep, car, bike, phone) is
  stranded: `home.md` (contractor contacts, the mortgage date, a renovation idea),
  `grand_sanitation`, `home_ticks`, `car`, `honda`.
- **The tag already exists.** `#home` is still used on live tasks.

Proposed boundary: `home` owns the house, the car, and the things we own: upkeep,
repairs, supplies, and organizing. `cash` keeps money flows: accounts, bills,
subscriptions, disputes, taxes. A purchase goes where the thing lives.

Retype the existing `home.md` in place (49 inbound `[[home]]` links, `color: orange`).
Move its zorg body into `legacy_home`, reparent `car`, `grand_sanitation`, and
`home_ticks` to `[[home]]`, then move the eight tasks above with Ctrl+Shift+M or
`bob task move` after Bryan approves the list.

I'd call this confident enough to do, but it shouldn't block or bloat the quotes commit.

### 3.3 Considered and rejected

| Candidate | Why not |
| --- | --- |
| `soul` (zorg spirituality) | 1 legacy note (`lit/what_buddha_taught`). Belongs in `mind`. |
| `car` as its own area | Too little volume; it's part of `home`, as it was in zorg `own`. |
| `social` / `friends` | The few such tasks ("Send some beers over to KCs") sit fine in `love`. |
| Sub-area `mind` under `gtd` or `fun` | `gtd` is the GTD practice itself; `fun` is leisure. Neither is "learning and ideas". |

## 4. Design

### 4.1 Schema (verified: 0 errors, 0 warnings on `bob albums check` and `bob records check`)

```yaml
---
parent: "[[root]]"
type: "[[album]]"
title: Quotes
summary: Lines worth keeping, with who said them and where I found them.
emoji: 💬
created: <now>
walk_by: topic
index_facets:
  - text
  - by
record:
  noun: quote
  label: Quote
  dated_notes: true
  fields:
    topic:
      label: Topic
      description: What the quote is mostly about; pick the closest fit, and it sets the area.
      required: true
      always_sets: [area]
      values:
        wisdom:
          label: 🦉 Wisdom
          description: Life lessons, character, and how to think; the fallback when nothing else fits.
          rules: {set: {area: "[[mind]]"}}
        society:
          label: 🏛️ Society
          description: Politics, power, justice, war, and religion — how groups of people behave.
          rules: {set: {area: "[[mind]]"}}
        craft:
          label: 🛠️ Craft
          description: Software, engineering, and writing — doing skilled work well.
          rules: {set: {area: "[[dev]]"}}
        habits:
          label: ⏱️ Habits
          description: Productivity, decisions, discipline, and getting things done.
          rules: {set: {area: "[[gtd]]"}}
        family:
          label: ❤️ Family
          description: Kelly, Abby, relatives, and the dogs, including family sayings.
          rules: {set: {area: "[[love]]"}}
        funny:
          label: 😂 Funny
          description: Jokes and puns kept mainly because they made me laugh.
          rules: {set: {area: "[[fun]]"}}
    area:
      label: Area
      description: The life area this quote speaks to; its topic sets it.
      values: area
      required: true
    text:
      label: Quote
      description: The exact words, verbatim, without quotation marks or the attribution.
      required: true
    by:
      label: By
      description: Who said or wrote it — a full name or character; Unknown when unsure.
      suggest: true
    source:
      label: Source
      description: The work it comes from (book, film, show, episode, or speech), as plain text.
      suggest: true
    via:
      label: Via
      description: Where I ran into it when that is not the source itself — a podcast, person, or app.
      suggest: true
    url:
      label: URL
      values: url
      description: A link to the original passage, or to the page where I found it.
---

Keep quotes with `Short handle @quote/`; browse every record in [[quote.base]].

## Records
```

(The prototype wrote the `rules:` in block style; flow style is equivalent YAML.)

### 4.2 Why these choices

- **Stem `quote`, noun `quote`.** Same as `question`/`question`. The 694 `[[quote]]`
  markers keep resolving, now to the Quotes album, which matches what they mean. Renaming
  to `quotes` would either rewrite 134 files through Obsidian's link updater or leave 694
  dangling links.
- **Title is a short handle, and `text` holds the verbatim quote.** This matches the
  `question` album (title "Legends", `ask` = the full question). I rejected the whole
  quote as the title for three reasons:
  - A long quote gives an unwritable filename unless you remember `^stem`. I verified it:
    `bob records new quote "<450 chars>"` fails with
    `File name too long (os error 36)`, now bead **`bob-cli-11w`**.
  - Every neighbour's walk line would embed the neighbour's whole quote.
  - Track H2s and Record Card titles would be paragraphs.
- **Block IDs become explicit stems.** Use `-S drown-in-river` or `@quote/^drown-in-river`;
  explicit stems use the block-ID alphabet, so they fit. Each quote keeps the identity
  Bryan gave it, and titles can be humanized handles.
- **`text` is a scalar Text field without `suggest`.** That makes it the featured field,
  so track pages render it as `> [!quote] Quote` (verified). With `index_facets: [text, by]`,
  the album index reads like today's note:
  `- [[quote/drown-in-river|Drown in the river]] — You drown not by falling into the river, but by staying submerged in it.`
  (verified).
- **`by` / `source` / `via` are plain Text with `suggest`.** This follows
  `word_of_the_day.inspired_by`. Plain text gives completion and avoids dangling links
  for works that have no note ("Extraction (2020)" would become `[[Extraction (2020)]]`
  under `values: link`). Live wikilinks, such as `[[podcasts/twit|TWiT]]` or
  `[[eat/hop_hing|Hop Hing]]`, go in a note bullet, where they render and count as
  backlinks.
- **`topic` sets `area` (`always_sets`).** This reuses the live `question` pattern.
  Capture fills `area` automatically; I verified that `topic:: wisdom` writes
  `area: "[[mind]]"`. The rule locks `area` while the topic is active
  (`record_rule_locked`), which is the price of zero-effort capture. You file a quote
  differently by changing its topic.
- **`walk_by: topic`.** A root album with no `walk_by` walks by area. Topic is finer,
  and it matches the tracks.
- **No `status` and no rating field (YAGNI).** Nothing in the collection needs a
  lifecycle. A `favorite` flag can come later through the Schema Card.
- **`dated_notes: true`.** Later notes ("quoted this at X") benefit from dates, and
  migrated provenance can carry its original zorg date (§5.2).
- **Tracks.** With `tracks:` omitted, all Choices fields get pages: 6 topic pages. `area`
  isn't a Choices field and root albums mint no area tracks.
- **`quote.base`.** Model it on `question.base`: a table grouped by a `topic_label`
  formula with name, `text`, `by`, `source`, and `area` columns, plus a second view
  grouped by `area`.

### 4.3 Topic assignment for the existing quotes (draft for Bryan to veto)

| Topic → area | Quotes (stems) | n |
| --- | --- | --- |
| 🦉 wisdom → mind | drown-in-river, living-is-hard, genius-enthusiasm, rage-and-serenity, hatred-ended-by-love, skate-to-the-puck, questions-without-answers, deck-chairs-on-titanic, clever-vs-wise, starving-man-eats-from-floor, risks-in-barbed-wire, small-minds-great-minds, wabi-sabi, bitter-batter, dirt-flowers-garden | 15 |
| 🏛️ society → mind | injustice-anywhere, honesty-blunt-instrument, trump-lost-2020, quantity-is-quality, diplomacy-barrel-of-gun, founders-vs-followers, secret-between-three, tyranny-dressed-as-safety | 8 |
| 🛠️ craft → dev | two-hard-problems, thinking-without-writing (+2 from `me.md`) | 2 (+2) |
| ⏱️ habits → gtd | make-the-iron-hot, satisficing, powerful-habits, indecision-vs-wrong-decision (+1 from `me.md`) | 4 (+1) |
| ❤️ family → love | exercise-discipline-affection (the dog-training formula), woo-hoo-mountain-dew (Nona) | 2 |
| 😂 funny → fun | politicians-and-diapers, love-is-like-a-fart, pobodys-perfect, follow-the-masses, dekoi | 5 |
| *(not migrated as a record)* | books-are-useful, a placeholder with no quote text | 1 |

So `mind` would get 23 of 36 quotes (64%). The unclear assignments are `bitter-batter`,
`secret-between-three`, and `pobodys-perfect`; I put them where they read best, and any
of them could move.

Field mapping for the migration, taken from what each callout already says:

| Old text | New field or note |
| --- | --- |
| `— MLK`, `— Mark Twain`, `— Robert Greene, _The 48 Laws of Power_` | `by` (full names: "Martin Luther King Jr.", "W. B. Yeats" for `%yeats`, "Richard Feynman" for `%feynman`) plus `source` |
| `— Extraction (2020)`, `— Loudermilk, S01E10`, `— _Blackish_`, `— Eleanor, _The Good Place_` | `source` (plus `by` when a character is named) |
| `— heard on [[podcasts/twit\|twit]]`, `-- [[twit]]` | `via: TWiT`, plus a note bullet linking `[[podcasts/twit\|TWiT]]` |
| `— a fortune cookie at [[eat#hop]]` | `via: A fortune cookie`, plus a note linking `[[eat/hop_hing\|Hop Hing]]` (this also fixes the broken link) |
| `— %joshuai whiteboard` | `via: Josh's whiteboard` (display name to confirm) |
| bare URLs (Readwise, Business Insider, Quora, x.com) | `url` (the first link). Explanations such as the deck-chairs gloss become note bullets. |
| `**Inspired by:** [[work_ref#^z-250721-0v\|decision_frameworks]]` and similar | a note bullet, keeping the link live |

## 5. Migration plan

### 5.1 Order of operations

Each step is one guarded write or one reviewed commit. Areas come first, because the
album's rules refuse a `set` target that doesn't resolve (`album_rule_area_missing`).

1. **Area `mind`.** Create `legacy_mind` from `mind.md`'s zorg body. Retype `mind.md`
   (§3.1). Run `bob areas sync`, then `bob areas check`.
2. **The album shell.** Two options:
   - Write the §4.1 frontmatter into `quote.md` directly. This is what I verified.
   - Move `quote.md` out of the vault (git keeps the old bytes), run
     `bob albums create root quote -n quote -s '…' -e 💬 -t Quotes` for the canonical
     scaffold and starter `quote.base`, then paste the `record:` block. `bob albums create`
     refuses an existing destination, so it can't run over the live `quote.md`.

   Either way, gate on `bob albums check` showing zero findings.
3. **Records: one bulk capture, generated by a short script from the old callouts.**
   Items are separated by blank lines. A shape check found that items without a blank
   line between them refuse with "takes first-level `-` bullets below the title".

   ```text
   Drown in the river @quote/^drown-in-river
   - topic:: wisdom
   - text:: You drown not by falling into the river, but by staying submerged in it.
   - source:: Extraction (2020)
   - *2024-04-10 00:00* — First kept in zorg as 240410#CP.

   Genius and enthusiasm @quote/^genius-enthusiasm
   - topic:: wisdom
   - text:: Every production of genius must be a production of enthusiasm.
   - via:: A fortune cookie
   - *2024-05-01 00:00* — From a fortune cookie at [[eat/hop_hing|Hop Hing]].
   ```

   Run it with `bob capture --dry-run` first, then for real. Capture plans every record,
   the index, and the walk lines in one transaction, and a failure anywhere writes
   nothing.
4. **`me.md`.** Migrate its three aphorisms as records with `by: Me`, then delete
   `me.md`. Its only inbound link is in quote.md's old "Related notes". If Bryan prefers
   to keep his own thoughts separate, reparent it to `[[mind]]` instead.
5. **`_generated/queries/zoq/links/quote_links.md`.** Reparent it to `[[legacy_mind]]`.
   It's a frozen zorg snapshot.
6. **Album body.** Keep the intro line from §4.1 and a "See also: [[lit_notes]]" line.
   Drop the H1; `title:` owns the title.
7. **`bob albums sync`.** This builds the index, the walks, and the 6 topic tracks.
8. **Verify:**
   - `bob albums check` and `bob records check` both show 0 errors and 0 warnings.
   - `bob albums list -f json` shows `slices[]` for mind/dev/gtd/love/fun.
   - In Obsidian: Quotes appears in the Root Card's Branches; a ROOT slice row appears on
     each of those Area Cards; one track page opens.
   - **Excluded files** contains `/^[^/]+\/tracks\//`.
9. **Area `home`.** A separate commit (§3.2), after Bryan approves the task-move list.

### 5.2 Notes and dates

- **Don't backdate `created`.** It records when the record note was made. The
  `word_of_the_day` migration kept `created` at migration time and used a field for the
  historical date.
- **Do carry each quote's original zorg capture date in its provenance note.** Write it
  with a pre-formed unsigned italic lead (`- *2024-04-10 00:00* — …`). Bob keeps a valid
  existing lead verbatim (`docs/records.md` "Agent-signed notes"), so the migrated notes
  stay Bryan's unsigned words instead of gaining a `🤖 HOST.agent` signature. The
  plain-lead alternative `- 2024-04-10: …` also backdates, but on an agent run it gets
  signed; I verified that this prototype's run signed it.

  Read the dates from `git show 1d354ed4d^:quote.md`. Quotes added after the
  modernization (wabi-sabi 2026-08-22, bitter-batter 2026-09-01, woo-hoo 2026-12-17,
  tyranny and dirt-flowers 2026-12-21) take their dates from `git log`.

  This step is optional. It costs one line per quote and keeps history the 2026-08-06
  rewrite dropped.

### 5.3 Edge cases

- **`books-are-useful`** has no quote text, and `text` is required. Don't invent the
  words. File a `mind` task instead: "Find Bob Nystrom's 'why books are useful' quote
  (Flutter Podcast ep. 41) and add it with `@quote/`". That also gives the new area its
  first task.
- **`trump-lost-2020`** is an AP passage kept as evidence; migrate it with
  `by: Associated Press` and the Readwise `url`. **`wabi-sabi`** is a definition; migrate
  it, and optionally note it as a candidate for `word_of_the_day`.
- **`love-is-like-a-fart`** has unsure provenance ("I think I heard this … in a twit
  episode?"). Keep the doubt in a note; don't assert `via: TWiT`.
- **Multi-paragraph quotes:** none exist. Every quote is one paragraph, so a single-line
  YAML string is fine.
- **The 694 `[[quote]]` markers:** leave them alone. They're excerpt markers in
  reference notes, not curated quotes.

## 6. What I verified (scratch vault, live `bob`, 2026-12-21)

| Check | Result |
| --- | --- |
| §4.1 schema with `[[mind]]`, `[[dev]]`, `[[gtd]]`, `[[love]]`, `[[fun]]` areas | `✓ 1 albums, 0 records — 0 errors` (then only the expected index/track-stale warnings before the first sync) |
| Capture `Drown in the river @quote/^drown-in-river` + `topic:: wisdom` | Wrote `quote/drown-in-river.md` with `area: "[[mind]]"` filled by the rule |
| `bob records new … -S <stem> -s … -n …` | Works; explicit stems kept |
| Bulk capture of 3 items in one draft | One transaction; created all three plus index and walk updates |
| Backdated note lead | `- 2024-04-10: …` became `- *2024-04-10 00:00 · 🤖 apollo.…* — …` (agent-signed). A pre-formed `- *2024-06-01 00:00* — …` was kept verbatim and unsigned. |
| `bob albums sync` | Created 6 topic tracks; index grouped by topic with the `text · by` facets |
| Track page | `## Two hard problems` → meta line → `> [!quote] Quote` / the words → `### Notes` |
| Text-field wikilink | Rendered escaped (`\[\[…\]\]`) on the track meta line, so links go in notes |
| `bob albums list -f json` slices | `dev 1 · love 1 · fun 2 · mind 4` |
| Final `bob albums check` / `bob records check` | `0 errors, 0 warnings` / `✓ 5 quotes — 0 errors, 0 warnings` |
| `me.md` with `parent: [[quote]]` | `album_child_reparent/info` |
| 450-character title, no explicit stem | **`File name too long (os error 36)`**, filed as **`bob-cli-11w`** (bug, small, ready) |

## 7. Adjustments to the requirements (called out)

1. **Added:** create a `mind` area. This is the sub-requirement made concrete, and the
   album depends on it.
2. **Added but decoupled:** create a `home` area in a separate commit with a reviewed
   task-move list. It answers "one or two" honestly without bloating a CLEAN migration.
3. **Changed:** "root album" now means "root album whose `area` is derived from a
   required `topic`". Without that, I'd recommend a non-root album under `mind` instead.
4. **Kept the stem `quote`.** Don't rename to `quotes`.
5. **Dropped:** block-ID embedding (`![[quote#^id]]`) as a goal. It had no users. Links
   go to `[[quote/<stem>]]` records now.
6. **Expanded scope:** migrate `me.md`'s three aphorisms (or reparent `me.md`), and
   reparent the zorg `quote_links` snapshot. Both are children of `quote` that the album
   would otherwise lint.
7. **Not migrated:** the placeholder `books-are-useful`. It becomes a `mind` task instead
   of a record with invented text.
8. **Optional:** carry the zorg capture dates as unsigned, backdated provenance notes.

## 8. Alternatives considered

| Option | Verdict |
| --- | --- |
| A. Keep the single note (status quo; 2026-11 advice) | No capture route, no structure, hand-edit errors. The embed rationale proved unused. Rejected. |
| B. Retype `quote.md` as a notebook under `mind` (`@quote` writes note bullets) | The cheapest structured option, with one-line capture. But it has no fields, no tracks, no slices, and callouts become bullets. A credible fallback if the album feels heavy. |
| C. Non-root album owned by `mind` | Simpler schema with no `area`. Craft and family quotes wouldn't surface on `dev` or `love`. **The best fallback if you don't want topic→area rules.** |
| D. Root album, `area` hand-picked per quote | The most flexible, but taxes every capture with a meaningless choice. Rejected. |
| **E. Root album, `topic` sets `area`** | **Recommended.** Zero capture tax, themed tracks, real area slices, and a precedent already running in `question`. |
| F. Title = the verbatim quote | Breaks filenames past ~250 bytes (`bob-cli-11w`), bloats walk lines, H2s, and card titles. Rejected. |
| G. Rename to `quotes` | Rewrites or orphans 694 links in 134 files. Rejected. |

## 9. Open questions for Bryan

1. Do the six topics and their areas work, and the borderline assignments in §4.3
   (`bitter-batter`, `secret-between-three`, `pobodys-perfect`)?
2. What display name should `%joshuai` get?
3. `me.md`: migrate your three aphorisms as `by: Me` quotes, or keep them as a separate
   note under `mind`?
4. `home`: land it now with the eight-task move list in §3.2, or as a follow-up?
5. Should migrated provenance notes be unsigned (your words, recommended) or signed by
   the migrating agent?

## 10. Recommended solution

1. **Add the `mind` area** by retyping the existing `mind.md`: `parent: "[[root]]"`,
   `type: "[[area]]"`, `color: violet`, and a "reading, learning, and ideas" summary. Move
   its zorg body into a `legacy_mind` notebook, then run `bob areas sync`.
2. **Turn `quote.md` into the root album `quote`** using the verified §4.1 schema:
   - a handle title plus a verbatim `text` field (featured, faceted);
   - plain-text `by`, `source`, and `via` with suggestions, plus an optional `url`;
   - a required `topic` with six choices that set `area` (`always_sets: [area]`,
     following `question`);
   - `walk_by: topic`, `index_facets: [text, by]`, and default tracks.

   Add a `quote.base` modeled on `question.base`.
3. **Migrate the 36 real quotes with one bulk capture.** Use the existing block IDs as
   explicit stems. Map attributions to `by`/`source`/`via`/`url`, and put explanations
   and live wikilinks (including the fixed `[[eat/hop_hing|Hop Hing]]`) in unsigned note
   bullets backdated to the zorg capture dates. Migrate or reparent `me.md`, reparent the
   zorg `quote_links` snapshot, and turn the `books-are-useful` placeholder into a `mind`
   task.
4. **Sync and gate.** Run `bob albums sync`. Require 0 findings from `bob albums check`
   and `bob records check`, `slices[]` for mind/dev/gtd/love/fun, and Root Card and Area
   Card checks in Obsidian.
5. **Then, as a separate commit, add the `home` area.** Retype `home.md` (`color: orange`),
   reparent the zorg `own` household notes, and move the eight household tasks out of
   `cash` and `body` after Bryan approves the list.
6. **Follow-up already filed:** `bob-cli-11w`, to cap title-derived record stems or
   refuse them cleanly. It matters for any album whose titles are sentences.

No bob-cli or bob-plugins code changes are required. Every construct above already runs
on the live vault in `question.md`.
