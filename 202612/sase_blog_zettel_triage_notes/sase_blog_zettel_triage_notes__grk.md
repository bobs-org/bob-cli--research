# Agent triage notes on every SASE blog zettel

> **Research query:** What is the best way to add one agent note to every
> `sase_blog_zettel` record recommending a status change, with justification,
> evidence, and how the record fits the post? Critique the plan, call out
> justified requirement changes, and end with a recommended solution.
> Lean on `research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md`.

![How a zettel triage verdict should land: review in one capture draft if needed, then one bob capture writes status, section, and a nested triage note; bob albums sync refreshes tracks once; future #hide on #triage is optional](triage_verdict_landing.png)

*Review the verdicts in the capture draft. One capture writes status, section, and a nested `#triage` note onto each record. `bob albums sync` refreshes the status tracks once. `#hide` on those bullets is future work. Source: `triage_verdict_landing.mmd`, Mermaid CLI 12.0.0, Highlights PDF config, 375 × 764 px, fit 100%.*

## Bottom line

Adding a durable note to every zettel is a good idea **only as the triage
write itself**, not as a standing "please change this later" queue.

The album schema already requires that: Fold means "name that host in a dated
note at triage," and the consolidated triage report already says to set the
host note and any `section:` move in the same `bob records update` /
capture as the status change. A recommendation note that leaves every record
at `seed` fights that contract. It also fills `tracks/status/seed.md` — and,
after a later status pass, `tracks/status/anchor.md`, the page the triage
report uses as the whole-essay test — with agent commentary. Tracks project
non-empty `## Notes` by design (`decisions:album-tracks-are-stored-projections`;
empty Notes are stripped, authored Notes are kept).

**Do this instead:** author one bulk capture draft from the triage verdict
sheet, dry-run it, edit the draft if a verdict is wrong, then **one**
`bob capture` that for each record sets `status` (and `section` when the host
lives elsewhere) and appends **one** nested, dated `#triage` note. Sync
tracks once. Do not wait for `#hide`. Do not add a schema field, a JSON
envelope op, or 73 separate `bob records update` calls.

Live vault on 2026-12-07: **73** records, **all still `seed`**, **28** already
have `## Notes`. The extra record since the 72-record triage is
`the_auto_directive` (created 2026-12-07 10:46). The worked-example anchor
the triage report asked for still does not exist.

## Critique: is this a good idea?

The impulse is right. Fold records need a host note. Anchor, Later, and Cut
records need a one-sitting reason so dictation does not re-litigate the
swarm. Evidence and placement belong next to the claim, not only in a
research PDF Bryan will not have open while walking `]n`. Future `#hide` on
note bullets is a sensible cleanup hatch.

The plan as stated — *recommend* a status on every record, apply later — is
the weaker shape.

1. **It splits a job the schema says to do once.** Status description:
   "Triage each seed once into Anchor, Fold, Later, or Cut, taking Fold when
   torn." Fold description: "name that host in a dated note at triage."
   Two writes produce a window where the note says "become fold" and the
   field still says `seed`. The second write has to rewrite or contradict
   the first note.
2. **Tracks will show the notes.** `docs/records.md` projects each record
   body onto its track pages, stripping the walk line, empty `## Notes`, and
   legacy `## Source`. I verified `tracks/status/seed.md` already inlines
   current notes (the wip-vs-waiting embed under Glossary, the SWE-journey
   ladder under Research Swarms, the slop categories under AI Slop, the
   `%auto` pointer, and so on) as `### Notes`. Album and track PDF editions
   print the same projected body (`docs/highlights-create.md`). That is
   intended — `research:202612/album_track_notes/album_track_notes.md` asked
   for "claims and notes together" on the zettel tracks. Short host /
   dictation notes on Fold / Later / Cut tracks are useful inventory. A
   73-row "recommend seed → X" dump on `seed.md`, then the same dump on
   `anchor.md`, is not.
3. **Recommendation notes are the wrong tense.** After Bryan accepts a
   verdict, the useful sentence is "Fold into [[host]] because …", which is
   also the schema's host note. "An agent recommends you change this to
   fold" is scaffolding. Put scaffolding in the capture draft, not in the
   vault.
4. **Equal notes on every record waste the pre-picks.** Nine anchors are
   already Bryan's. Six Dec 6 annotations already settle disputes. Those
   records need the dictation constraint (rewrite, scarcity sentence, TUI
   cost), not a paragraph arguing they should be anchors.
5. **Capture freeze already slipped.** The triage report said a new idea is
   a dated note on an existing record, never a 73rd seed. `the_auto_directive`
   is that 73rd seed, captured today. A note-only pass that does not also
   fold or park it repeats the slip.
6. **The November album guide is stale.** `research:202611/sase_blog_zettel_album_guide.md`
   still describes Seed → Draft → Ready → Placed, a `part` field, and shipping
   from `## Draft`. The live album is Seed → Anchor / Fold / Placed / Later /
   Cut, with `section` as an outlined Choices field and drafting-in-zettels
   retired. Do not put these notes in a new `## Draft` or `## Triage`
   heading.

Would I take a different approach? Yes: **review in the draft, commit the
verdict in one capture, keep the note as the justification of the status
that is now on the record.** That is the triage report's step 2, with a
sharper note contract so `#hide` can find the bullets later.

## What the writers actually do

Facts checked against bob-cli docs and code plus the live album.

| Surface | What it can write | What it cannot |
| --- | --- | --- |
| `bob capture` update (`@sase_blog_zettel/<stem>`) | Fields via `key:: value`; parent text or first-level bullets as notes; **nested children**; whole-bold containers as `##` sections; many records in **one all-or-nothing batch**; one write-minute stamp for the whole draft (`dated_notes: true`) | Tasks, checkboxes, or `#TYPE` on a record item |
| `bob records update TYPE STEM -n` | Flat first-level notes (`RecordNoteInput::bullet` only); `-s` fields; one record per invocation | Nested children, named sections, a JSON notes op |
| `bob records update -i FILE` | `field.set` / `field.unset` against an `expect` fingerprint (`src/native/records/protocol.rs`) | Any note append (flags conflict with `-i`) |
| Direct Markdown edit | Anything | Guarded album index, stamp grammar, all-or-nothing batch |

Capture already has the nested shape this job needs. From
`capture_language/tests/record.rs`:

```text
@eat/ninja_sushi
- status:: liked
- Still great
  - Kelly agrees
```

Route-only parent (no extra first note), field bullets, one first-level
note, unstamped nested children. `dated_notes: true` stamps only the
first-level ordinary bullet as `- *YYYY-MM-DD HH:MM* — body`. Named-section
children are **not** dated, so a bold `## Triage` container would miss the
schema's "dated note at triage" rule.

`bob records update` writes through the same staged installer as capture
but **one record at a time**, rebuilding the album index each call. It does
not git-commit; `bob vault-sync` commits whatever is dirty. A 73-iteration
loop can be one vault commit if sync runs once at the end, and notes-only
updates do not change index bytes — but a mixed status+notes loop that dies
midway leaves a torn album. Capture plans the whole batch against in-memory
postimages and rolls back on any item failure.

`bob records show` JSON has no notes array. After the write, confirm notes
by opening the record or by the capture dry-run Markdown, not by `show`.

`bob records tidy` restamps date-colon leads and deletes **empty** `## Notes`.
A `#triage` bullet keeps the section.

## Requirement adjustments

Called out as changes to the request, with why.

1. **Record the verdict; do not recommend a later change.** The note's first
   line is the status that is being written (`**anchor**`, `**fold** →
   [[host]]`, `**later**`, `**cut**`), not "you should change this." The
   field and the note agree when the capture returns.
2. **One nested note per record, not four sibling bullets.** Why, evidence,
   and placement are children of the `#triage` line. Four first-level dated
   notes × 73 records is 292 stamps in `## Notes` and on every track.
3. **Apply `status` and `section` in the same item as the note.** This is
   the triage report's "host note + `section:` move in one command." Folds
   share the host's section.
4. **Tag the first-level bullet `#triage` now.** When note-bullet `#hide`
   ships, a sweep can add `#hide` to those lines. Do not wait, and do not
   invent a hide implementation here.
5. **Evidence must resolve in the vault.** Host wikilink, task link
   (`[[bob#^ref-wip-vs-waiting]]`), screenshot embed, or commit SHA. Do not
   paste `research:202612/…` onto all 73 records; cite the triage report
   once from the capture draft or the album note. Record-specific proof
   belongs on the record.
6. **Skip boilerplate on Bryan's nine pre-picks.** Write the dictation
   constraint from the triage punch list and the Dec 6 annotations, not
   "recommend anchor because five researchers agreed."
7. **Keep the note short enough that `tracks/status/anchor.md` still reads
   as an essay.** Target: one stamped line plus at most three children
   (Why / Evidence / Placement). Punch-list rewrites may add a fourth
   child with the replacement claim, optionally as a `copy:` chip.
8. **Include the two album deltas in the same batch.** Create the
   worked-example anchor in `how_i_use_sase`. Fold or park
   `the_auto_directive` (not in the triage sheet). Freeze capture for real
   after that write.
9. **Do not add a `host` field, a `triage` field, or a `note.append`
   envelope op for this pass.** The dated note is already the host
   contract. Envelope notes would be a CLI contract bump (`!`) for a
   one-sitting edit. Revisit envelope notes only if scripted,
   fingerprint-guarded note appends become a recurring agent pattern.

## Alternatives considered

| Approach | Keep | Drop |
| --- | --- | --- |
| **Bulk capture, status + nested `#triage` note (recommended)** | Atomic; nested; dated; matches schema and triage step 2; dry-run is the review UI | Needs a carefully authored draft |
| Notes now, status later | Separates review from mutation | Two writes; seed track fills with advice; second write stale-ifies the notes |
| 73× `bob records update -n` | Simple loop; flat dated notes work | No nesting; not atomic if status is included; index rebuilt 73 times |
| Sidecar notebook or research file only | Excellent **review** surface | Fold host note still has to land on the record; double write |
| YAML / new schema field | Visible on the Record Card, not in the body | Schema change for one post; featured-claim and meta-line noise; contradicts "dated note" |
| `## Triage` bold section | Easy to delete later | Children are not dated; still projected onto tracks; extra heading next to retired `## Draft` |
| Wait for `#hide` | Cleaner tracks later | Blocks tonight's triage; hide does not exist on record notes yet |
| JSON envelope extension | Fingerprint-guarded, script-friendly | v1 ops are fields only; a notes op is a contract break the daily train would have to carry; capture already batches |

A notebook (or this research file's verdict table) is a fine **place to
edit** the draft. It is a poor **home of record** for the fold-host note.

## Recommended solution

### 1. Note contract

One first-level bullet, appended under existing `## Notes` (28 records
already have one; append, never replace). Nested children unstamped.

```text
- *YYYY-MM-DD HH:MM* — #triage **fold** → [[sase_blog_zettel/sase_is_too_complex]]
  - Why: Breadth-first exploration is the cause of the unused-surface census, not a second taxonomy.
  - Evidence: [[sase_blog_zettel/sase_is_too_complex]] · 824/3732 surfaces used
  - Placement: 1–3 sentences in the complexity beat, after the census number
```

Lead tokens:

- `#triage **anchor**` — plus which folds it hosts and which sitting
  dictates it
- `#triage **fold** → [[sase_blog_zettel/<host>]]` — this **is** the schema
  host note
- `#triage **later**` — name the future post
- `#triage **cut**` — one reason; salvage onto a host first if the triage
  sheet says so (Nadella quote → `sase_is_a_meta_harness`)

Copy the verdict sheet; do not re-swarm. Torn records default to Fold.
Conditional `host_owned_completion` stays an anchor only if the claim is
rewritten in the same sitting; otherwise fold it into `agents_are_single_turn`
and say that in the note.

For the ~15 punch-list rewrites, a fourth child may hold the replacement
claim. A labeled copy chip is optional there (`copy[claim]:…`) so dictation
can paste the sentence. Do not chip Why/Evidence/Placement.

### 2. Writer: one bulk capture

Author a draft of 73 (or 74, with the worked example) blank-line-separated
items. Dry-run with `--no-clip`. Edit the draft. Capture once.

```text
@sase_blog_zettel/breadth_and_depth
- status:: fold
- section:: not_ready
- #triage **fold** → [[sase_blog_zettel/sase_is_too_complex]]
  - Why: Breadth-first exploration is the cause of the unused-surface census, not a second taxonomy.
  - Evidence: [[sase_blog_zettel/sase_is_too_complex]] · 824/3732 surfaces used
  - Placement: 1–3 sentences in the complexity beat, after the census number
```

Route-only parent so the parent line does not become a second dated note.
`status::` / `section::` are field inputs. The `#triage` line is the only
ordinary note.

Create the missing worked example in the same draft:

```text
Project cancel is the worked example @sase_blog_zettel/^project_cancel_worked_example
- status:: anchor
- section:: how_i_use_sase
- claim:: The factory unblocked the post that describes it: research swarm to plan with a decisions block to a two-provider epic to bob projects cancel taking 35 stale tasks.
- #triage **anchor**. Only new record this pass. Hosts the project-cancel chain; close ^one-bob-e2e-feature.
  - Why: The centerpiece has to be a real completed Bob change.
  - Evidence: bob-cli 55c2f49f trailers; bob projects cancel --dry-run (35 tasks)
  - Placement: How I use SASE sitting, before or beside research_swarms
```

`the_auto_directive`: **fold** into `agent_control_flow` (macros beat),
present tense, with the two `ref/chat/auto_directive_*` notes as evidence.
It is a shipped-control-flow clause, not a new Future Work seed. If Bryan
wants a dedicated autonomy-policy post, mark it **later** instead — but do
not leave it `seed`.

Do not use `%t` here. The Why/Evidence/Placement strings are not regular
enough to be template columns without a mess of quoted fields.

After a successful capture: `bob albums sync` once, then read
`tracks/status/anchor.md` top to bottom. That is still the whole-essay
test. If the `#triage` lines drown the claims, the notes are too long;
shorten them, do not invent a track-omit-notes flag for this sitting.

### 3. What not to build in bob-cli

- No `note.append` envelope op
- No album `tracks_omit_notes` / `project_notes` key
- No `host` field on the zettel schema
- No `#hide` implementation on record note bullets

Those can be follow-ups if Bryan starts running this pattern on other
albums, or if `#hide` is already scheduled. They are not prerequisites.

### 4. Order relative to the triage report

Keep the triage report's ranked order, with this write as step 2:

1. `bob projects cancel sase_blog_drafts` (worked-example completion).
2. **This capture** (status + section + `#triage` note + worked-example
   create + `%auto` fold). Fix claims in place on surviving records in the
   same sitting when the punch list names them.
3. Sync once; read `tracks/status/anchor.md`.
4. Rewire `sase_blog_contents.md` after verdicts, not before.
5. Dictate; flip covered cards to `placed`.

## Governing decisions and glossary

- `decisions:album-tracks-are-stored-projections` — tracks are bob-owned
  projections of record bodies; authored Notes show up there.
- `decisions:album-subtracks-nest-by-choice-parent` — `section` outline is
  why a fold must move `section:` onto the host's section.
- `decisions:album-fields-carry-descriptions` /
  `decisions:album-choices-carry-descriptions` — status and section already
  tell filers what Fold and a section move mean; a new field is unnecessary.
- `decisions:notebook-routes-write-notes` — a notebook is a free-form
  outline, a record is one-entity with a schema; do not move zettel triage
  into a notebook as the source of truth.
- `decisions:capture-sigils-say-where-what-how` — `@sase_blog_zettel/<stem>`
  is the where; field bullets and notes are the what.
- `decisions:decision-rules-are-read-at-planning-time` — roster consulted
  before this recommendation.
- Glossary: Record Note, Note Bullet, Album Note, Album Track, Copy Chip.

## Sources

- `research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md`
  (audited read; verdict sheet, punch list, ranked next steps).
- `research:202611/sase_blog_zettel_album_guide.md` (audited read; stale
  relative to the live schema).
- `research:202612/album_track_notes/album_track_notes.md` (audited read;
  notes-on-tracks is a goal, empty Notes stripped).
- Live album `~/bob/sase_blog_zettel.md` and 73 records, 2026-12-07:
  `bob records list` / `bob records show zettel`;
  `tracks/status/seed.md` note projection; sample bodies
  (`research_swarms`, `ai_slop`, `glossary_and_decisions_memory_webs`,
  `the_auto_directive`, …).
- bob-cli `docs/records.md`, `docs/capture.md` (record notes, multi-item
  capture), `docs/reference/cli/records.md`, `docs/highlights-create.md`
  (album/track editions), `docs/vault-git-sync.md`.
- `src/native/records/{render,cli,protocol,note_stamp}.rs`;
  `src/native/capture_language/tests/record.rs`.
