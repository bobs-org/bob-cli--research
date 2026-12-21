# Quotes becomes a root album, and `mind` becomes an area

> **Research query:** What is the best way to implement the `^quotes-album` task in `~/bob/bob.md`, and is the plan a good idea at all? Critique it, say whether a different approach would be better, call out any justified adjustments to its requirements, and end with a recommended solution.

![Infographic summarizing the plan to turn quote.md into a Quotes root album and promote mind to a top-level area](quotes_album_and_mind_area_infographic.png)

## Bottom line

**Verdict: BUILD.** All four researchers and this consolidation say **build it**, with two conditions the
task does not state but that make the migration good instead of literal-but-bad:

1. **Promote `mind.md` to a top-level area first.** A root album requires a required
   scalar `area` on every record (`decisions:root-albums-hang-from-vault-root`), and a
   majority of the 37 quotes (19–27 depending on filing philosophy; 21 in the default
   [table below](#migration-map)) have no honest home among `body`/`cash`/`dev`/`gtd`/`job`/`love`.
   Without `mind`, the root album forces dishonest area values and should not be built —
   a non-root album under `mind` would then be the fallback. All four reports
   independently reached "add `mind`"; this is [the sub-task's answer](#the-area-question) made concrete.
2. **Give the quote text a schema home and the collection a reading surface.** The quote
   words go in a [required `quote` Text field](#recommended-album-design) (featured as `> [!quote]` callouts on
   stored track pages), and a small `theme` Choices field gives `bob albums sync`
   thematic commonplace-book chapters to compile
   (`decisions:album-tracks-are-stored-projections`; root albums mint no area tracks, so
   without a Choices field there are no reading pages at all).

**No bob-cli, bob-plugins, or bob-mac-capture code changes are needed.** Every construct
(root parent, `values: area`, choice/field descriptions, tracks, index facets, bulk
capture with explicit stems) is already live and proven by `question.md` (created
2026-12-18) and `podcasts.md`. The one bug found during research — title-derived record
stems are not length-capped and fail with a raw `File name too long (os error 36)` — is
already filed as bead `bob-cli-11w` and is routed around by using explicit stems.

## The task and the research inputs

*Lead consolidation · 2026-12-21 · task `bob.md#^quotes-album` (type CLEAN)*

> **Task:** "Migrate the `~/bob/quote.md` file to a new root album!"
> **Sub-task:** "Think hard about whether or not a new area note is justified (I've been
> thinking that I may be missing one or two for a while now) and add one or two if you
> are confident in them."

Four independent reports (cdx, cld, grk, gem) fed this consolidation, and every
load-bearing fact in this report was re-verified against the live vault on 2026-12-21.

## Adjustments to the literal task requirements

1. **Added: promote `mind` to a top-level area first.** [The sub-task](#the-area-question) made concrete; the
   root album is wrong without it.
2. **Deferred: the `home` area** becomes its own follow-up task with the misfiled-task
   evidence attached, rather than a second area in this change (swarm confidence split
   2–2; it drags a task-rehoming review into a quotes migration).
3. **Changed: new `quotes.md` + `quote.md` pointer stub**, not a literal in-place
   conversion (flagged as [the top open question](#open-questions-with-recommended-defaults) — in-place is acceptable if Bryan
   prefers `@quote/`).
4. **Added: `theme` Choices field and a required `quote` Text field** — neither is named
   by the task, but without them the migration trades one readable page for a pile of
   files with no reading surface and no capture validation.
5. **Dropped: the `![[quote#^id]]` embed contract** as a goal ([zero users in two years](#what-exists-today);
   links now go to `[[quotes/<stem>]]`), and no frozen appendix of the old callouts
   (git history preserves the original bytes).
6. **Narrowed: `books-are-useful` is not migrated** — it becomes a task, because the
   required `quote` field must not hold invented or placeholder words.
7. **Expanded slightly: `me.md` reparents to `[[mind]]`, `funny.md` folds in**, and the
   zorg `quote_links` snapshot reparents — all strays the album or its stub would
   otherwise orphan or lint.

## What exists today

Re-verified against the live vault on 2026-12-21:

- **`quote.md`** is a 37-callout commonplace book, `parent: "[[mind]]"`, each entry a
  `> [!quote]` callout followed by a hand-made block ID (`^drown-in-river` …
  `^dirt-flowers-garden`). 36 entries carry real quote text; `^books-are-useful` is a
  placeholder ("Quote about why books are useful (too lazy to find it in the podcast)").
  No entry is multi-paragraph quote text — every extra line is attribution, source URL,
  or commentary. The two newest entries arrived 2026-12-21 by hand-editing (one saved
  broken and was fixed a minute later), and the task was filed ~35 minutes after — the
  capture friction is real and current.
- **The promised embed contract is unused.** The intro says other notes pull quotes in
  with `![[quote#^<block-id>]]`. Verified: **zero** such embeds or `[[quote#^…]]` block
  links exist anywhere outside `quote.md`'s own instruction line. This also reverses the
  2026-11 `record_type_capture` research, which kept quotes out of records *because of*
  that embed story: the embeds never happened, and albums have since gained tracks,
  featured-field callouts, root-album slices, index facets, and choice rules.
- **134 files link `[[quote]]`**, but as zorg-era *type markers* in literature/ref notes
  (`[[quote]] from [[podcasts/gtd_podcast]]: "…"`), not links to the collection. They
  are annotations of sources and are **not** migrated.
- **`mind.md`** is a zorg Horizon-2 role note ("Investment into mental capital"),
  `parent: [[h2_role]]`, so `quote.md` and its siblings (`lit_notes`, `12qs`, `phd`,
  `break`, `now_mind`) are stranded outside the area tree. Its body is three zorg
  bullets; one block, `^z-250802-0j` (the Pareto principle), has exactly **two** live
  inbound links (`work_ref.md:368`, `ref/zorg/work_ref/decision_frameworks.md:53`) that
  must be retargeted if the body moves.
- **Live precedents:** two root albums exist — `podcasts` (hand-picked `area` per
  record) and `question` (a `topic` choice with `always_sets: [area]`). The
  `legacy_<area>` notebook convention has 13 precedents (`legacy_body`, `legacy_cash`, …,
  dated summaries like "Zorg-era body notes, moved here from body.md on 2026-11-10").
  The `word_of_day.md` → `word_of_the_day.md` pointer-stub precedent exists verbatim.
- **Related strays:** `me.md` (`parent: [[quote]]`, three of Bryan's own observations —
  thoughts, not quotes) and `funny.md` (`parent: [[fun]]`, exactly one quote: "Moister
  than an oyster." from `tv/the_studio`).

## The area question

**Add `mind` now; file `home` as follow-up; nothing else.**

**`mind` — add it in this change (all four reports agree).** Promote the existing
`mind.md` in place so its ~28 inbound `[[mind]]` links keep resolving
(`decisions:areas-hang-from-the-vault-root`):

```yaml
---
parent: "[[root]]"
type: "[[area]]"
color: violet
summary: "Reading, learning, and ideas: books beyond work, lit notes, quotes, and questions worth thinking about."
---
```

- `violet` is unused by any top-level area (live top-level hues: green, magenta, blue,
  grey, aqua, yellow; `violet`, `orange`, `red` free).
- Move the three zorg body bullets into a `legacy_mind` notebook ("Zorg-era mind notes,
  moved here from mind.md on <date>"), following the 13-precedent convention — **and
  retarget the two `[[mind#^z-250802-0j|pareto_principle]]` links** (`work_ref.md:368`,
  `ref/zorg/work_ref/decision_frameworks.md:53`) to the bullet's new home in the same
  change. (cdx and grk preferred leaving the body in place to avoid this; the
  convention is strong and the retarget is two one-line edits, so follow the
  convention.)
- Existing children (`lit_notes`, `12qs`, `phd`, `break`, `now_mind`) keep
  `parent: [[mind]]` and are filed automatically; converting them to notebooks is
  optional later cleanup. Do not convert `now_mind.md`'s zorg `o P0` lines into live
  tasks here.
- Leave `task_type` unset (quotes and reflection tasks are not uniformly `READ`).
- Run `bob areas sync` (root catalog gains one row) and `bob areas check`.
- Boundary: software → `dev`; the GTD practice and productivity books → `gtd`; job
  search → `job`; everything else about reading, learning, ideas, and reflection →
  `mind`. `mind` also absorbs zorg's near-empty `#soul` (one book note, no live
  practice) — no separate `soul` area.

[The mind link-targets diagram](#figure-mind-link-targets) separates the two kinds of inbound links: the ~28 note links keep pointing at `mind.md`, and only the two Pareto links follow the bullet into `legacy_mind`.

<div id="figure-mind-link-targets">

```mermaid
---
title: "Which links change if mind becomes an area?"
accTitle: "Link targets before and after the proposed move"
accDescr: "Both link types currently point into mind.md. Only the two Pareto links would follow the old bullets into the legacy_mind notebook."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 12
---
flowchart TB
  subgraph PLAN["Proposed"]
    direction TB
    NN["`**Note links**<br/>Keep target`"]
    BB["`**Pareto links**<br/>Retarget both`"]
    MM["`**mind.md**<br/>Top-level area`"]
    LL["`**legacy_mind**<br/>Three old bullets`"]
    NN -.->|open note| MM
    BB -.->|open bullet| LL
  end
  subgraph TODAY["Today"]
    direction TB
    B["`**Pareto links**<br/>Two references`"]
    N["`**Note links**<br/>About 28`"]
    M["`**mind.md**<br/>Role with three bullets`"]
    B -->|open bullet| M
    N -->|open note| M
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class N,B,M focus
  class NN,BB,MM,LL outcome
  class NN,BB,MM,LL proposed
  style TODAY fill:none,stroke:#3B78C2
  style PLAN fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Keep note links pointed at `mind.md` and retarget the two Pareto links to the moved bullet in `legacy_mind`._

</div>

**`home` — justified but not in this change.** Two reports (cld, gem) found genuine
evidence: roughly 8 household/belongings tasks misfiled in `cash.md` and `body.md`
("Clean out book bag", "Replace watch batteries", "#home BUY new dryer!", "Put all
clothes away!", a blown-tire task in the gkeep dump), plus the stranded zorg `own`
subtree (`home.md` with the electrician and mortgage date, `car`, `grand_sanitation`,
`home_ticks`). Two reports (cdx, grk) were not confident. The sub-task's bar is "add …
if you are confident," and the swarm is split 2–2 — and landing `home` means a reviewed
task-move list and reparenting pass that has nothing to do with quotes. **Default: do
not add `home` in this change; file it as its own follow-up task** carrying the evidence
list (candidate color `orange`, candidate `task_type: CHORE`, boundary "the thing goes
where it lives: `home` owns the house/car/belongings, `cash` keeps money flows").

**Rejected area candidates** (consistent across reports): `soul`/spirituality (one book
note, no live practice — folds into `mind`), `world`/`politics` (quotes only, zero
tasks — a hideout), `writing` (all live writing is dev work), `quotes`/`wisdom` as areas
(a format and a subject, not responsibilities), promoting `fun` to top level (churn,
out of scope).

## Recommended album design

### Scaffold and schema

Create with the canonical scaffold, then author the schema
(`decisions:album-fields-carry-descriptions` and
`decisions:album-choices-carry-descriptions` require every field and choice sentence):

```sh
bob albums create root quotes -n quote -t Quotes -e '💬' \
  -s 'Memorable quotes, sayings, and lines worth keeping, from any area of life.'
```

```yaml
---
parent: "[[root]]"
type: "[[album]]"
title: Quotes
summary: Memorable quotes, sayings, and lines worth keeping, from any area of life.
emoji: 💬
index_group_by: theme
index_facets:
  - quote
  - by
record:
  noun: quote
  label: Quote
  dated_notes: true
  fields:
    theme:
      label: Theme
      description: The main lens of the quote; pick Wit when the laugh is why it was saved.
      required: true
      values:
        wisdom:
          label: 🦉 Wisdom
          description: How to live, endure, and think — character, perspective, and life lessons; the fallback when nothing else fits.
        craft:
          label: 🛠️ Craft
          description: Doing work well — writing, habits, decisions, focus, and skilled execution.
        power:
          label: ⚖️ Power
          description: Politics, justice, incentives, secrecy, and how groups of people behave.
        wit:
          label: 😄 Wit
          description: Jokes, puns, and one-liners kept mainly because they made me laugh.
    area:
      label: Area
      description: The life area where I would want to find or use this line again; mind for general wisdom and ideas.
      values: area
      required: true
    quote:
      label: Quote
      description: The exact words, verbatim, without surrounding quotation marks or the attribution.
      required: true
    by:
      label: By
      description: Who said or wrote it — a person or character, in the short form I would say out loud; leave empty when unknown.
      suggest: true
    source:
      label: Source
      description: The work or place it comes from (book, show, podcast, whiteboard), as plain text without wikilinks.
      suggest: true
    url:
      label: URL
      description: A link to the original passage or the page where I found it.
      values: url
---

Keep quotes with `Short handle @quotes/`; browse every record in [[quotes.base]].

## Records
```

### Design rationale

Design rationale, condensed from what the researchers verified in scratch vaults:

- **`quote` is the only non-suggest scalar Text field**, so once any value crosses 80
  characters (several do), it becomes the album's *featured field*: track pages and
  printed editions render it as a native `> [!quote] Quote` callout — the exact look of
  today's file, regenerated per theme chapter. With `index_facets: [quote, by]` the
  album note itself still reads as one scannable list of full quote texts (facets render
  untruncated; verified).
- **`walk_by` omitted** → the root-album default walks by `area` in outline order
  (`walk_by_origin: "root_default"`), giving a second, orthogonal browse axis to the
  theme-grouped index and tracks. `tracks:` left unset → four theme chapters.
- **Old block IDs become explicit record stems** (`quotes/drown-in-river.md`), passed as
  `-S <id>` or `@quotes/^<id>`. Explicit stems keep hyphens and fit the block-ID
  alphabet (verified); title-derived stems would underscore them — and unstemmed long
  titles hit `bob-cli-11w`. Identity carries over; titles become short human handles.
- **Fields hold plain text; wikilinks go in note bullets.** Verified: a wikilink inside
  a Text field renders escaped (`\[\[…\]\]`) on generated track pages. Live links
  (`[[podcasts/twit|TWiT]]`, the fixed `[[eat/hop_hing|Hop Hing]]`, Inspired-by block
  links) belong in `## Notes`, where they render and count as backlinks.
- **`dated_notes: true`** for future reactions ("used this in a toast"). For *migrated*
  commentary, avoid false agent signatures: either write pre-formed unsigned leads
  (`- *2024-04-10 00:00* — …` is kept verbatim; a plain `- date: …` lead gets
  agent-signed — both verified) or run the migration writes with
  `env -u SASE_AGENT_NAME -u AI_AGENT`. Default: unsigned pre-formed leads only where a
  note carries real commentary.
- **No `status`, no rating, no `via` field** (YAGNI). A quote has no lifecycle. Where
  "heard on twit" is the only provenance, `source: TWiT` is honest enough; nuance
  ("I think I heard this in a twit episode?") stays in a note bullet with the doubt
  preserved. cld's `via` field is the first candidate if source-vs-encountered starts to
  chafe.
- **`quotes.base`** modeled on `question.base`: filter `file.folder == "quotes"` and
  `note.type == link("record")`, linked-title formula, views grouped by theme, by area,
  and by `by`.

[The theme-and-area diagram](#figure-theme-and-area) shows the two independent picks: theme groups the index and selects a chapter, while area groups the default walk and places the quote on its Area Card.

<div id="figure-theme-and-area">

```mermaid
---
title: "How would readers browse the proposed Quotes album?"
accTitle: "Proposed theme and area navigation"
accDescr: "Choose both fields independently. Theme groups the index and reading chapters. Area determines the default walk and the matching Area Card row."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 16
---
flowchart TB
  REC["`**Quote record**<br/>Exact words`"]
  THEME["`**Theme**<br/>Four choices`"]
  AREA["`**Area**<br/>Chosen by hand`"]
  IDX["`**Album index**<br/>Full quote text`"]
  CHAP["`**Chapter**<br/>Quote callout`"]
  WALK["`**Default walk**<br/>Outline order`"]
  CARD["`**Area Card**<br/>Album slice`"]
  REC -.->|choose by content| THEME
  REC -.->|choose by use| AREA
  THEME -.->|groups| IDX
  THEME -.->|selects| CHAP
  AREA -.->|groups| WALK
  AREA -.->|selects| CARD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class REC,THEME,AREA focus
  class REC,THEME,AREA proposed
  class IDX,CHAP,WALK,CARD outcome
  class IDX,CHAP,WALK,CARD proposed
```

_Choose a theme for reading and an area for finding the quote where you would use it._

</div>

## How the four reports differed and the resolutions

| Question | cdx | cld | grk | gem | Resolution |
| --- | --- | --- | --- | --- | --- |
| Album stem | `quote` in place | `quote` in place | new `quotes` + stub | new `quotes` + stub | **`quotes` + stub** (see below) |
| Quote text lives in | body `## Quote` section | required `text` field | required `words` field | required `quote` field | **required `quote` field** (3–1; 0 embeds exist to justify a body section, and the field buys track callouts, index facets, validation, Record Card editing) |
| Choices field | none (frozen appendix instead) | `topic` ×6 with `always_sets: [area]` | `shelf` ×3 (form) | `theme` ×4 (content) | **`theme` ×4, orthogonal to a hand-picked `area`** |
| New areas | `mind` only | `mind` now, `home` separately | `mind` only | `mind` + `home` now | **`mind` now; `home` as a separate follow-up task** |
| `books-are-useful` | migrate as a "Lead" record | task, not a record | migrate verbatim | task, not a record | **task in `mind.md`, not a record** |

**Stem (`quotes` + stub over in-place `quote`).** Researchers split 2–2 and the
technical stakes are modest either way, so this stays [the top open question](#open-questions-with-recommended-defaults) for Bryan —
but the default is a new `quotes.md` with `quote.md` retired to a pointer stub, because:
(a) `bob albums create root quotes` scaffolds cleanly, while in-place conversion
requires hand-authoring frontmatter or a temp-move dance around the command's
existing-file refusal; (b) the album's backlinks pane and graph stay meaningful instead
of absorbing 134 zorg marker files whose links mean "this bullet is a quotation," not
"see the collection"; (c) the `word_of_day` → `word_of_the_day` stub precedent is exact;
(d) the task's own anchor is `^quotes-album`, and plural matches `podcasts`, `movies`,
`adventures`, `subscriptions`. The in-place camp's strongest points — singular matches
`question`, and a `@quote/` muscle-memory typo under a plural album silently falls
through to a `mac_inbox` task — are real but symmetric (under a singular album,
`@quotes/` misroutes identically). No links dangle either way: the stub keeps all 134
marker links resolving.

**Theme stays orthogonal to area (no `always_sets`).** cld's derived-area design
(`topic` sets `area`, zero capture tax, live precedent in `question`) was seriously
considered and rejected: on `question`, a topic is a concrete project that
deterministically implies one area; quote themes genuinely cross-cut areas (a joke can
be a dev joke, a family saying, or pure fun). Under `always_sets`, the topic taxonomy
must secretly partition area space, which turns "topic" into a euphemism for "area" and
locks refiling behind `record_rule_locked`. The cost of orthogonality is one extra
picker per capture — the same cost `podcasts` already carries — and once `mind` exists
the area question has an easy default answer rather than being meaningless.
`decisions:album-choice-field-rules` permits either; `podcasts` is the matching
precedent.

**`theme` (content) over `shelf` (form).** grk's line/passage/joke split is honest but a
weak browse axis; a commonplace book reads by subject. gem's four themes are tight, each
with a one-sentence boundary, and produce four readable track chapters.

**No frozen appendix of the original callouts.** cdx proposed keeping all 37 original
callouts (and their `^id` anchors) under the album index as a dated, frozen edition.
Rejected: the anchors have zero external consumers (verified), the original bytes stay
permanently recoverable in git (`git show <sha>:quote.md`), and the appendix costs ~7 KB
of duplicate text and duplicate search hits forever. With the stub approach the old file
history is untouched anyway.

## Migration map

*Default filing — a proposal for Bryan to veto, not facts.*

36 records from `quote.md` (37 minus the placeholder) plus 1 from `funny.md` = **37
records**. Default slice counts: `mind` 21 · `gtd` 6 · `fun` 6 · `dev` 2 · `love` 1 ·
`family` 1. Theme counts: wisdom 14 · power 8 · craft 7 · wit 8. Rows marked ⚑ had real
researcher disagreement — change the cell, not the schema. Area means "where I would use
or want to find this again," not "where I heard it."

| Stem | Theme | Area | by / source | Notes & hygiene |
| --- | --- | --- | --- | --- |
| `drown-in-river` | wisdom | mind | — / Extraction (2020) | |
| `living-is-hard` | wisdom | mind | — / Loudermilk, S01E10 | |
| `injustice-anywhere` | power | mind | Martin Luther King Jr. / — | expand "MLK" |
| `politicians-and-diapers` ⚑ | wit | fun | Mark Twain / — | gem filed power/mind |
| `genius-enthusiasm` | wisdom | mind | — / a fortune cookie | fix dead `[[eat#hop]]` → note links `[[eat/hop_hing\|Hop Hing]]` |
| `books-are-useful` | — | — | — | **not migrated**: becomes a `mind` task "Find Bob Nystrom's books quote (Flutter Podcast ep. 41) and add it with `@quotes/`" — the new area's first task |
| `rage-and-serenity` | wisdom | mind | Charles Xavier / X-Men: First Class | |
| `hatred-ended-by-love` | wisdom | mind | Buddha / — | |
| `honesty-blunt-instrument` | power | mind | Robert Greene / The 48 Laws of Power | 476-char passage; fine as one field value |
| `trump-lost-2020` | power | mind | Associated Press / — | kept (evidence clipping); Readwise `url`; context sentence → note |
| `two-hard-problems` ⚑ | wit | dev | — / Talk Python | note: "Episode 404 at ~21:00" linking `[[podcasts/talk_python]]` |
| `love-is-like-a-fart` ⚑ | wit | fun | — / — | keep the doubt in a note ("I think I heard this in a twit episode?"); don't assert the source |
| `skate-to-the-puck` ⚑ | craft | gtd | Wayne Gretzky / — | cld and gem filed mind |
| `thinking-without-writing` ⚑ | craft | dev | Leslie Lamport / — | cdx and grk filed mind |
| `make-the-iron-hot` | craft | gtd | W. B. Yeats / — | expand `%yeats`; keep the sigil in a note if wanted |
| `quantity-is-quality` | power | mind | — / — | Business Insider `url` |
| `questions-without-answers` | wisdom | mind | Richard Feynman / — | expand `%feynman` |
| `pobodys-perfect` | wit | fun | Eleanor / The Good Place | |
| `deck-chairs-on-titanic` ⚑ | craft | gtd | — / TWiT | fix "titantic" → "Titanic" (transcription typo of a spoken phrase); gloss paragraph + Quora `url` → notes |
| `diplomacy-barrel-of-gun` | power | mind | — / TWiT | |
| `satisficing` | craft | gtd | — / The Organized Mind | 295-char passage |
| `follow-the-masses` ⚑ | wit | fun | Josh / his whiteboard | `%joshuai` display name to confirm; cdx and gem filed mind |
| `clever-vs-wise` | wisdom | mind | Albert Einstein / — | note: seen via `fortune.nvim`, link `[[nvim_plugins#^z-250418-0v]]` |
| `dekoi` | wit | fun | Josh / his whiteboard | |
| `powerful-habits` | craft | gtd | — / The One Thing | note links `[[old_ref#^one_thing]]` |
| `indecision-vs-wrong-decision` | craft | gtd | Tony Soprano / The Sopranos | note: "Inspired by: `[[work_ref#^z-250721-0v]]`" |
| `founders-vs-followers` | power | mind | — / — | drop literal "UNKNOWN" (empty `by`); note: "Inspired by: `[[bobdoto_ref#^z-250319-0f]]`" |
| `starving-man-eats-from-floor` | wisdom | mind | — / TWiT | |
| `risks-in-barbed-wire` ⚑ | wisdom | mind | — / Black-ish | cdx filed gtd |
| `exercise-discipline-affection` ⚑ | wisdom | love | — / a YouTube comment | fix "Excercise" → "Exercise"; dog-care formula (dogs live under `love`); note links `[[goog#^z-241024-0l]]` |
| `small-minds-great-minds` | wisdom | mind | Blaise Pascal / — | |
| `secret-between-three` | power | mind | Benjamin Franklin / Poor Richard's Almanack | note: "Via `[[podcasts/ai_daily_brief]]`" |
| `wabi-sabi` | wisdom | mind | — / TWiT | a definition, kept so nothing is lost; optional later candidate for the `define` album (`love#^define-album`) |
| `bitter-batter` ⚑ | wisdom | mind | — / TWiT | cdx and grk filed fun |
| `woo-hoo-mountain-dew` | wit | family | Nona / — | |
| `tyranny-dressed-as-safety` | power | mind | Erik Voorhees / The AI Daily Brief | x.com `url`; Beehiiv link + both dates → note |
| `dirt-flowers-garden` ⚑ | wisdom | mind | Barbara Howard / Abbott Elementary | note: "played by Sheryl Lee Ralph"; grk filed fun |
| *(from `funny.md`)* `moister-than-an-oyster` | wit | fun | — / The Studio | fold in; retire `funny.md` to a stub |

Hygiene principles: preserve the words and the uncertainty verbatim (no silent
"verification" of quotations, no invented dates, no invented text); the only wording
edits are the two transcription typos above, each flagged for veto. Do not migrate the
134 `[[quote]]` literature-note markers, `lit_notes`, or `12qs`.

## Order of work

1. **Promote `mind`.** Create `legacy_mind` from `mind.md`'s zorg body; retype `mind.md`
   per [the frontmatter above](#the-area-question); retarget the two `[[mind#^z-250802-0j]]` links;
   `bob areas sync` + `bob areas check`. If Bryan rejects `mind`, **stop** — fall back
   to a non-root album under an agreed parent rather than filing philosophy quotes under
   stand-in areas.
2. **Create the album.** `bob albums create root quotes …` (dry-run first), author the
   schema, adapt `quotes.base` from `question.base`. Gate: `bob albums check` zero
   findings.
3. **Pilot, then one bulk capture.** Dry-run a pilot covering the hard cases (the
   540-char clipping, the `~21:00` note, a two-URL item, a passage with newlines) —
   capture's grammar rejected some literal note strings in rehearsals (an episode
   timestamp, a trailing `^id`-like token), so tricky commentary goes through
   `bob records update <noun> <stem> -n '…'` after creation instead. Then build the full
   draft (blank line between items, `Title @quotes/^<old-id>` per item with `theme::`,
   `area::`, `quote::`, optional `by::`/`source::`/`url::`), preview with
   `bob capture -d`, and run it. Bulk capture is one transaction — a failure anywhere
   writes nothing; follow-up `records update` notes are separate writes.
4. **Tidy the strays.** Reparent `me.md` to `[[mind]]` (his three observations stay a
   personal note, not records). Retire `quote.md` to a pointer stub on the `word_of_day`
   model (`parent: "[[mind]]"`, summary "Moved: the collection now lives in the quotes
   root album.", body "Quotes now live in [[quotes]]."). Fold in `funny.md`'s one quote
   and retire it to a stub. Reparent the zorg snapshot
   `_generated/queries/zoq/links/quote_links.md` to `[[legacy_mind]]`. File the
   `books-are-useful` task and the `home`-area follow-up task.
5. **Sync and gate.** `bob albums sync` (builds index, walk lines, four theme tracks).
   Require: `bob areas check`, `bob albums check`, `bob records check quotes` all at 0
   errors / 0 warnings; `bob albums list -f json` shows `slices[]` for
   mind/gtd/fun/dev/love/family matching the table; Obsidian Excluded files contains the
   tracks pattern (`/^[^/]+\/tracks\//`).
6. **Verify in Obsidian.** Root Card Branches lists Quotes; occupied Area Cards paint
   `🌳 ROOT` slice rows; one theme track renders each quote once as a `[!quote]` callout
   (not twice — never duplicate the field text into the body); the longest record and
   the Base render; a fresh `Name @quotes/` capture previews correctly.
7. **Publish as one reviewed change** (vault commit scope: `mind.md`, `legacy_mind.md`,
   the two link retargets, `root.md` catalog, `quotes.md`, `quotes.base`, 37 files under
   `quotes/`, stubs for `quote.md` and `funny.md`, `me.md`, the two new tasks). Verify
   sync on a second client; if rollback is needed, preserve any new records first, then
   revert only the scoped migration.

[The migration-rollback diagram](#figure-quote-migration-rollback) traces the write order: records land in one bulk-capture transaction, tricky commentary follows as separate updates, and a post-publication rollback preserves new records first.

<div id="figure-quote-migration-rollback">

```mermaid
---
title: "What if the proposed quote migration fails?"
accTitle: "Bulk capture failure and rollback after publication"
accDescr: "A failed bulk capture writes nothing. Tricky commentary is added separately after creation. If a published migration needs rollback, save any new records first."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 24
    wrappingWidth: 260
---
flowchart TD
  CAP{{"`**Did bulk capture succeed?**`"}}
  FAIL["`**Batch failed**<br/>Nothing written`"]
  SAVE["`**Records created**<br/>One transaction`"]
  NOTE["`**Tricky commentary**<br/>Separate note updates`"]
  PUB["`**Publish**<br/>One reviewed change`"]
  KEEP["`**Save new records first**<br/>Revert only the migration`"]
  CAP -.->|No| FAIL
  CAP -.->|Yes| SAVE
  SAVE -.->|after creation| NOTE
  NOTE -.->|after checks| PUB
  PUB -.->|if rollback is needed| KEEP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef proposed stroke-dasharray:5 3
  class CAP decision
  class CAP proposed
  class FAIL,KEEP risk
  class FAIL,KEEP proposed
  class SAVE,NOTE,PUB focus
  class SAVE,NOTE,PUB proposed
```

_A failed batch writes nothing, while rolling back a published migration requires saving any new records first._

</div>

## Open questions with recommended defaults

1. **Stem: new `quotes` + stub, or convert `quote.md` in place?** — **Default:
   `quotes` + stub.** Genuinely contested (2–2); decides the capture route Bryan types
   for years (`@quotes/` vs `@quote/`).
2. **Add `home` now or as a follow-up task?** — **Default: follow-up task** with the
   ~8-task move list for review.
3. **Theme taxonomy and the ⚑ filings** (notably `politicians-and-diapers`,
   `love-is-like-a-fart`, `skate-to-the-puck`, `thinking-without-writing`,
   `bitter-batter`, `dirt-flowers-garden`). — **Default: [the table above](#migration-map)**; any veto
   changes a cell, never the schema.
4. **Fix the two spelling slips ("titantic", "Excercise")?** — **Default: fix both.**
   "titantic" transcribes a phrase heard on a podcast, so the typo is Bryan's, not the
   quote's; "Excercise" quotes a written YouTube comment whose original spelling is
   unknowable, and the line's value is not its spelling — but this one is the weaker
   call, so flag it in the migration preview. Everything else stays verbatim, including
   doubts and "UNKNOWN"-style gaps (as empty fields).
5. **`%joshuai` display name?** — **Default: "Josh"** pending Bryan's spelling.
6. **Backdate provenance notes with the zorg capture dates** (recoverable from
   `git show 1d354ed4d^:quote.md`)? — **Default: no** — keep the migration lean; git
   retains the history, and the option stays open per-record later.
7. **`me.md`: records or a note?** — **Default: reparent to `[[mind]]` unchanged**; his
   three entries read as personal observations, not quotes.
8. **Fold in `funny.md`?** — **Default: yes** (one record; a parallel "funny quotes"
   note next to a quotes album with a Wit theme is pure duplication).

## Governing decisions and evidence

`decisions:root-albums-hang-from-vault-root` (root parent ⟺ required scalar `area`, no
default; omitted `walk_by` walks by area; `tracks:` Choices-only; render-time slices),
`decisions:areas-hang-from-the-vault-root` (top-level areas parent `root.md`),
`decisions:vault-root-is-path-canonical`, `decisions:album-choice-field-rules`
(`always_sets` considered and deliberately not used),
`decisions:album-tracks-are-stored-projections` (sync is the only track writer; byte
duplication is the accepted cost), `decisions:album-fields-carry-descriptions`,
`decisions:album-choices-carry-descriptions`, `decisions:notebook-routes-write-notes`
(`legacy_mind` holds only note bullets).

Key verifications behind this report: the four researchers' scratch-vault rehearsals
(cld and cdx each ran full 37-item dry-run migrations end-to-end with 0-finding checks;
cld verified featured-field `> [!quote]` track rendering, facet behavior, rule-driven
area fill, agent-signing of backdated leads, and the `bob-cli-11w` filename failure;
cdx verified explicit-stem capture, note-grammar rejections, and area/album sync
previews), plus this consolidation's direct re-checks of `quote.md`'s 37 entries, the
0-embed and 134-marker-file counts, the two `mind#^z-250802-0j` inbound links, `me.md`,
`funny.md`, `home.md`, the 18-area forest, the 9 live albums and both root albums'
schemas, the 13 `legacy_*` notebooks, the `word_of_day` stub, and bead `bob-cli-11w`.
Prior research reversed with cause: `202611/record_type_capture` (quotes-as-records
rejected for an embed contract that never materialized) and
`202611/bob_notebooks` Q1 (the `mind`/`home` question this task now answers).
