# Zettel albums: let the album plan the post, let section notes hold the prose

Researcher `cld`, 2026-12-13. Covers `bob.md#^zettel-albums`.

**Question.** What is the best way to tie a zettel album to a prose note, so that
`sase_blog_zettel` drives the writing of `sase_blog_contents`? Is the plan in the task
a good one?

## Bottom line

**Yes, build it, with five changes.** The core idea is right: plan in the album, write
in one small file per section, and let bob assemble the whole. The data model in the
task is the weak part.

1. **Split `status` in two.** Anchor/fold is a *role* and placed/later/cut is a
   *state*. Your 17:05 note on the task is correct, and it should win over the
   requirements above it.
2. **Replace `placement_description` with `host` and `job`.** "Which anchor does this
   fold into?" is a link, not a sentence.
3. **Every section note is authored, including parents.** Only one page is generated:
   the assembled whole.
4. **Generate heading *order* from the schema, never heading *text*.**
5. **Call it a manuscript, not a zettel album.** One `manuscript:` key turns it on.

Ship it in three slices. The first makes your existing section tracks read in writing
order, and it helps this post even if the rest slips.

The biggest risk is timing, not design. Your draft notes target 2027-01-12 for the
launch, and 13 of the post's 16 sections are still stubs. Set a cutoff (I suggest
2026-12-20). If slice 3 is not on all three hosts by then, finish this post in the
single file and use the assembled manuscript for the next one.

## What the vault shows today

I measured the live album and prose note, and tested changes only on a copy in `/tmp`.

| Finding | Evidence | What it means |
| --- | --- | --- |
| Placement is already structured data, kept by hand in three places | 49 of 51 folds name an anchor as host. Each fact appears in the fold's verdict note, the anchor's `Carries:` note, and the arrow list in `sase_blog_contents`. All 20 anchors match the arrow list in both membership and order. | Store it once, as a field. |
| The other two folds join the intro itself | Both say "intro frame of `[[sase_blog_contents]]`". | A fold's host may be the manuscript, not only an anchor. |
| Every fold already says what it does | 51 of 51 verdict notes carry a "to do…" phrase or a `Job:` line. | A one-line `job` field matches real practice. |
| Folds never leave their host's section | 0 of 49 differ. | Bob can enforce this rule safely. |
| `placed` is not being used | 0 records are placed, but 5 belong to the two closing sections that are already written. | Marking must happen where you write. |
| Marking a record placed would erase its role | `status` holds one value. | This is the strongest reason to split the field. |
| You write one section at a time | 221 of 280 commits touch at most one section; since 12-11 it is 80 of 96. | Section files fit how you work. |
| Headings are live prose | 63 of 280 commits changed a heading. Section 3.3 reads "Turn < Session < Clan < Tribe" but its album label is "Turn, Session, Clan, Tribe". | Do not generate heading text from labels. |
| The album and the post have already drifted | "6. What's left for Software Engineers?" has no album section. Its 3 zettels sit under `close`. | Migration needs one new section choice. |
| Section tracks read in the wrong order for writing | The Conclusion track puts a fold first, before its host. It lists "Out of Tokens" second, though it is the post's last word. | Writing order is worth having on its own. |
| Planning marks leak into proofs | The 12-13 PDF prints arrow links as run-on text, and prints `TODO`. | Keep planning data out of the prose body. |
| Splitting is safe for this note | A prototype split the note into 16 sections and rejoined them. The result matched the original exactly, apart from the arrow lines and collapsed blank runs. No footnote crosses a section. | The migration can be proven lossless before it writes. |
| Generality is unproven | The vault has one album of this kind and one real prose note. | Do not build for imagined cases. |

Commit counts include autosaves, so read them as a measure of where edits land, not of
how much was written.

## Critique of the plan

### What is right

- **Section files.** They match the editing pattern above. They also limit conflict
  damage: when a Markdown conflict cannot be merged safely, vault-sync keeps the remote
  copy and quarantines the whole local file. Three hosts committed to this one file
  between 12-11 and 12-13.
- **An assembled whole.** You proofread full PDFs, so the whole post needs a real page.
- **Placing records from the section note.** That is the moment you know the answer.
- **Starting with the real album** instead of a toy.

### What I would change

**It makes an author-owned note generated.** `decisions:prose-notes-are-owned-prose`
says bob never changes a word or adds structure in a prose note. A generated
`sase_blog_contents` breaks that rule if it stays `type: "[[prose]]"`. It needs its own
type.

**It leaves parent openers homeless.** If `abstractions.md` is generated from its
children, there is nowhere to write the paragraph under "3. SASE's Abstractions".
Quarto handles the same case by letting a book part name a file as its landing page.

**It treats anchor and fold as states.** They describe how a zettel enters the post.
That stays true after it is placed.

**It asks for the wrong text.** A free-text description of a fold's placement cannot be
sorted, checked, or drawn as a tree.

**"Assumed" fields are invisible to other readers.** The `.base` view, Dataview, git
diffs, and older bob versions read the YAML. A field that exists only in bob's head is
missing from all of them.

**It reverses an earlier recommendation, knowingly.** The November report
(`research:202611/sase_blog_drafting_in_records/sase_blog_drafting_in_records__final.md`)
said the article should be the only authority for order, with no order field in the
album. That was sound when the outline was unstable and the album was empty. The album
is now triaged, and the post's outline mirrors it. Its other warning still holds:
arranging zettels does not replace writing transitions.

## Requirement adjustments

| # | The task says | I recommend | Why |
| --- | --- | --- | --- |
| A1 | Name it "zettel album" | **Manuscript album**: an album with a `manuscript:` key | "Zettel" is only this album's record noun. What is new is the manuscript. |
| A2 | `zettel_prose_note`, `zettel_section_field` | One `manuscript:` block with `note` and `section_field` | One switch, no repeated prefix. It mirrors the existing `record:` block. |
| A3 | `status` is assumed and read-only | Bob **writes** the fields into the schema and locks their keys. Labels, emoji, and descriptions stay editable. | Every reader sees the same schema. |
| A4 | Status includes anchor and fold | `status`: seed, planned, placed, later, cut. `role`: anchor, fold. | Placing a zettel keeps its role, and undoing it loses nothing. |
| A5 | `placement_description`, required for anchor and fold | `host` (link) and `job` (one line). Both required for folds; `job` optional for anchors. | An anchor's claim usually is its job. |
| A6 | Headings generated from the section field | **Order** from the schema. **Text** from each section note's `title:`, seeded once from the label without its emoji. | Headings change often and already differ. |
| A7 | Parent prose notes are generated | Parents are authored openers. Only the whole is generated. | Gives the opener a home and removes a mixed page type. |
| A8 | `<prose>/<parent>/<section>.md` | Flat: `<prose>/<section>.md` | Choice keys are already unique in the field. Nesting a section would otherwise move a file you wrote and break links to it. |
| A9 | Anchors and folds are "linked somehow" in the section file | A live **Beats** cabinet. Nothing is stored in the section body. | Bob never writes into a file you are typing in. |
| A10 | (not covered) | An explicit **Pull edits back** action for changes made in the assembled page | This is the usual weak spot of compile-style tools. |
| A11 | Glossary: "zettel album", "zettel record" | Manuscript, Manuscript Album, Section Note, Beat | A record in a manuscript album is still just a record. |

A8 departs from the path shape in `decisions:album-subtracks-nest-by-choice-parent`.
That record lists broken links as its cost and flat paths as the fallback. The cost is
higher here because these files are authored, not generated.

## Recommended design

### The idea in one line

**The album plans, section notes hold the prose, and the manuscript is the print.**

Each fact has exactly one home:

| Fact | Home | Who writes it |
| --- | --- | --- |
| Claim, section, role, host, job, status, position | The record's frontmatter | You or an agent, through bob |
| Section order and nesting | The album's section choices | Schema Card |
| Heading text and prose | The section note | You; bob creates the file and then leaves it alone |
| Title, slug, and summary of the post | The manuscript's frontmatter | You |
| The assembled body | The manuscript's body | `bob albums sync` only |

### Album schema

```yaml
type: "[[album]]"
manuscript:
  note: "[[sase_blog_contents]]"
  section_field: section        # optional; this is the default
tracks: [section, status]
record:
  noun: zettel
  fields:
    status:                     # keys locked by manuscript:
      required: true
      values:
        seed:    {label: 🌱 Seed}
        planned: {label: 🧭 Planned}
        placed:  {label: 📌 Placed}
        later:   {label: ⏭️ Later}
        cut:     {label: ✂️ Cut}
    role:
      values:
        anchor:  {label: ⚓ Anchor}
        fold:    {label: 📎 Fold}
    host: {values: link}        # an anchor, or the manuscript itself
    job: {}                     # one line
    position: {values: number}  # bob-managed
```

Descriptions are left out here for space. Real fields and choices need them
(`decisions:album-fields-carry-descriptions`).

I applied this schema to a copy of the album and migrated all 71 anchors and folds. My
prototype called the position field `beat`; only the name differs. The installed bob
0.8.0 accepted it: 75 zettels, 0 errors, 0 warnings. It ignored the unknown top-level
`manuscript:` key, so older hosts keep working. New keys *inside* `record:` would be
rejected and would hold the album, so this design adds none.

### Rules bob enforces

- A planned or placed zettel has a section and a role.
- A fold has a job and a host. The host is an anchor in the same section, or the
  manuscript itself, meaning "the section's own opening".
- Folding is one level deep. A fold cannot host another fold.
- Moving an anchor to another section takes its folds along, in one previewed change.
- An anchor with folds cannot be cut or set aside until each fold has a new host or is
  cut too.
- Role, host, and job survive every status change.

These are fixed manuscript rules. Do not build a general "required when" language for
schemas until a second album needs one.

### Why position lives on the record

I considered three homes for order:

| Home | Problem |
| --- | --- |
| A list in the section note | Bob must keep writing to a file you are editing. Vault-sync will not auto-merge frontmatter conflicts, or changes to existing lines. |
| A list in the album note | Every reorder on any host edits the same few lines. |
| **A gapped number on each record (10, 20, 30)** | It is an ugly number, so the interface hides it. |

With the third option, a normal move changes one record file. Two hosts moving
different zettels do not collide. Equal numbers fall back to title order, so the result
is always the same. No list can point at a record that has left the section.

### What you see: the section note

A section note stays `type: "[[prose]]"`, so the Prose Card, outline, and formatter all
keep working. Its card gains one cabinet. This is what it should look like for
section 6 as it stands today:

```text
 W   PROSE · Why I built SASE · section 6 of 7
     What's left for Software Engineers?
     Where the job of a Software Engineer goes once agents write the code.
     599 words · 3 min · 0 of 3 placed

 ▾ Beats   ⚓ 1 · 📎 2 · 3 to place                                    -1

   ⚓  SWEs Only Build Factories Now                          🧭 Planned
       Building the software factory is the ONLY job left for us.
       ├ 📎 Monorepo Tools are Trending                       🧭 Planned
       │    give the thesis its cost with first-person proof
       └ 📎 Recursive SASE Improvement                        🧭 Planned
            one aphorism that closes the thesis

 ▸ Properties                                                          -0
```

Design choices that make it work:

- **Anchors show the claim; folds show the job.** That is what you need while writing.
- **Placed rows shrink** to one dim line with 📌. The list gets quieter as you write,
  so finishing a section is visible.
- **One line of truth in the header.** "3 to place" turns into "✓ all placed".
- **Nothing is hidden silently.** Later and cut zettels sit behind a count at the bottom.
- **Empty state teaches:** "No beats yet. Press `a` to add a zettel to this section."

Proposed row keys while the list has focus, to be checked against existing cabinet keys:

| Key | Action |
| --- | --- |
| `Enter` | Open the zettel |
| `p` | Toggle placed and planned |
| `l` / `x` | Later / cut |
| `J` / `K` | Move down / up; an anchor carries its folds |
| `h` | Choose a new host |
| `a` | Add or triage a zettel here |
| `u` | Undo the last change |

On mobile, in git, and for agents, the same list is already stored: it is the section's
track page. Slice 1 puts that page in beat order, so the cabinet needs no second stored
copy. This follows the Links cabinet, which also stands in for no callout.

### What you see: the manuscript

`sase_blog_contents.md` keeps its path, links, title, slug, and summary. Its type
becomes `[[manuscript]]`, and its body becomes a stored projection like an album track
(`decisions:album-tracks-are-stored-projections`).

- **Assembly.** Section order comes from the album outline, numbers from the manuscript,
  and deeper headings shift down to fit. The intro has no heading, set by
  `manuscript_heading: false` on that section note.
- **Unwritten sections** show their heading and one quiet line, such as
  "Not written yet · ⚓ 1 · 📎 4". Proof PDFs may keep that line; published output must not.
- **Reading, not typing.** The page opens locked. `Enter` on any paragraph opens the
  section note at that same line. Track pages have no such lock today, so this is new
  work.
- **Printing always uses the sources,** as track editions do, so a stale page cannot
  produce a stale PDF.

**Hand edits are never lost.** You and your agents are used to editing this file, so it
will happen. A trailer hash detects the edit and sync leaves the page alone. The card
then offers **Pull edits back**, which shows a diff per section and writes the changes
into the section notes. If headings were added, removed, or renamed, it refuses and says
which.

Other tools show why this matters. Scrivener's multi-document view writes edits back to
the original documents, while compiled output is one-way; a forum user describes
re-entering about 200 proofreading corrections by hand. Longform keeps scene order in
one index file and warns that editing it directly can easily "mess things up".

### Commands

`bob albums sync` stays the only writer of generated pages. A new `bob manuscript` group
covers reading and arranging. Its membership rule: commands that read or change one
album's manuscript.

| Command | Purpose |
| --- | --- |
| `bob manuscript show` (default) | Sections, word counts, and beats, in order |
| `bob manuscript check` | What blocks publishing: unwritten sections, unplaced zettels, `TODO` footnotes |
| `bob manuscript bind` | Turn an existing album and prose note into a manuscript; previews first |
| `bob manuscript move` | Reorder or rehost |
| `bob manuscript pull` | Bring hand edits back to section notes |

Capturing a fold should accept `host:: +mayor_vs_cockpit`. Today
`decisions:record-plus-names-a-sibling` keeps field values opaque, so this needs a new
decision record that extends it.

## Alternatives considered

| Option | For | Against | Verdict |
| --- | --- | --- | --- |
| **A. Section notes, assembled manuscript** | Fits one-section-at-a-time writing, small conflicts, agents can work in parallel, body stays pure prose | The whole is read-only; more to build | **Recommended** |
| **B. Keep one prose note; bob adds a beats block under each heading** | Least change; whole-document editing | Bob writes into owned prose, the conflict unit stays the whole post, and planning text must be stripped on export | **Fallback** for this post if time runs out |
| **C. Section notes embedded with `![[…]]`** | No generated bytes | The November report rejected it because prose tools read one note, so outline and numbering miss embedded text | Reject |
| **D. The task as written** | Closest to the request | Loses the role on placement, no home for parent openers, breaks the prose ownership rule | Adjust as above |
| **E. Do nothing; place by hand** | Free | Five covered zettels are already unmarked, and three copies must agree | Reject beyond this post |

Option B is the honest runner-up. If you find that you mostly revise across sections
rather than inside them, B is the better tool. Your history so far says otherwise, but
only three sections have real prose, so this is the assumption to watch.

## Delivery plan

**Slice 1: placement data and writing order.**
Add `manuscript:` and its locked fields. Migrate the 71 records from their verdict
notes, with a preview. Order section tracks by beat, with folds nested under hosts.
Add role, host, and job to the Record Card editor, as
`decisions:card-editors-cover-authored-type-fields` requires.
*Done when* the Conclusion track ends with "Out of Tokens", and the new data reproduces
today's arrow list exactly.

**Slice 2: section notes and the Beats cabinet.**
Create section notes, show beats, and place, cut, move, and rehost from the list. Make
`[n` / `]n` follow the outline instead of the ordinary sibling ring
(`decisions:tree-notes-walk-sibling-rings`).
*Done when* you can write a section and place its zettels without leaving the note.

**Slice 3: the assembled manuscript.**
Add the `manuscript` type, assembly, the lock, jump to source, pull, and printing. Then
split the live note.
*Done when* the split note reassembles to the same words, and a hand edit survives a
sync and can be pulled back.

Before splitting the live post:

1. Add a section choice for "What's left for Software Engineers?" and move its 3
   zettels there.
2. Confirm all three hosts run the new bob and plugins.
3. Finish or pause any agent that is editing `sase_blog_contents.md`.
4. Preview, split in one commit, and compare words automatically.
5. Mark the 5 covered zettels placed. Ask first; do not infer it.

## Risks

| Risk | Guard |
| --- | --- |
| The tool delays the post | The cutoff date, and slice 1 being useful alone |
| Agents keep editing the generated page | Trailer hash, pull, and a line in the vault's `AGENTS.md` |
| Two hosts generate different manuscripts | Deterministic output with no clock or host name. Check how vault-sync treats conflicts on generated pages before shipping. |
| `position` confuses people reading YAML | Keep it under **Managed** in Properties and never ask for it |
| A removed section strands prose | Refuse to remove a choice whose section note has prose |
| "Placed" goes stale after a rewrite | Accept this in v1. Linking a zettel to its exact paragraph can come later if it proves needed. |

## Not now

Snapshots of versions, agent change proposals, publishing to sase.sh, word targets, and
albums feeding several manuscripts. The first two come from `^better-prose-notes`, which
this task superseded, so file them separately if you still want them.

## Records to write when this is planned

- **New decision:** placement facts live on the record.
- **New decision:** manuscripts are stored projections with an explicit pull.
- **New decision:** `host` accepts `+stem`.
- **Glossary:** Manuscript, Manuscript Album, Section Note, Beat.

## Questions for Bryan

1. **Is the name "manuscript" right?** The rest of the design does not depend on it.
2. **Can you accept a read-only whole?** If not, choose option B now, before any split.
3. **Is 2026-12-20 the right cutoff** for using slice 3 on this post?

## Recommended solution

Build option A as a **manuscript album**. Give each record a `role`, `host`, `job`, and
managed `position`, and leave `status` to say only where it stands. Give every section
one authored note with a live Beats list. Generate only `sase_blog_contents.md`, lock it,
and make edits there recoverable. Start with slice 1 now. Split the live post only if
slice 3 lands by the cutoff.

## Method and limits

- **Vault evidence** comes from read-only scripts over `~/bob` and its git history on
  2026-12-13. Nothing in the vault was changed.
- **The sandbox test** covered schema parsing and record checks, with a deliberately bad
  value to confirm the check catches errors. It did not render tracks, test plugins, or
  run a sync.
- **The split test** was a throwaway script, not bob's prose engine.
- **Not verified:** that Live Preview can lock a page cleanly, that the proposed keys are
  free, and how Obsidian mobile shows the result.
- **Outside sources** were read as search summaries, except Longform, whose repository
  docs I read directly.

## Sources

Vault and code:

- `~/bob/bob.md`, `sase_blog_zettel.md`, `sase_blog_contents.md`, `sase_blog_v1_draft.md`
- bob-cli `docs/records.md`, `docs/prose.md`, `docs/vault-git-sync.md`,
  `docs/highlights-create.md`, `src/native/records/schema.rs`,
  `src/native/albums/track_render.rs`
- bob-plugins `docs/track-card.md`, `docs/prose-card.md`, `docs/cabinets.md`
- `research:202611/sase_blog_drafting_in_records/sase_blog_drafting_in_records__final.md`
- `research:202612/sase_blog_v1_project_structure/sase_blog_v1_project_structure__final.md`

Outside:

- [Longform](https://github.com/kevboh/longform): README, index file, and multiple-scene docs
- [Quarto book structure](https://quarto.org/docs/books/book-structure.html): parts with landing pages
- [Apple on Scrivener's Scrivenings view](https://apps.apple.com/us/story/id1546126635)
- [Literature & Latte forum: "How to Fix Scriv's Biggest Problem?"](https://forum.literatureandlatte.com/t/how-to-fix-scrivs-biggest-problem/37352)
