# Numbered sections on album track pages

*Research report · researcher `cld` · 2026-12-06*

**Question.** Bryan wants the sections of generated album track and subtrack pages
numbered the way prose notes number theirs (`1.`, `3.4`, …), and wants the feature
to be intuitive, reliable, and beautiful. This report checks whether that is a good
idea, compares ways to build it, changes the requirements where the evidence supports
it (each change is labelled **ADJUSTMENT**), and ends with a recommended design.

---

## 0. TL;DR

- **Yes, for outline fields. No as a rule for every track page.** The request is
  right for the one field whose choices really are a document outline: the
  `sase_blog_zettel` `section` field, a nested chapter/section tree whose order
  already matches the blog-post spine in `sase_blog_contents`. It is wrong as a
  blanket rule. **56 of the vault's 71 track pages** belong to unordered
  categorical fields (`status`, `category`, `slot`, `setting`, `verdict`,
  `cadence`). On those, "3. 💚 Liked" claims an order that does not exist.
- **Number sections, not records.** In bob's own docs, the *sections* of a track
  page are its subtrack sections ("Section at depth k ≥ 1 | H(1 + k)"). Records
  sort by title, so numbering them would only number the alphabet. Each new record
  would also renumber every later record on the leaf page and on every ancestor
  chapter.
- **Numbers are outline addresses, not page-local counters.** A choice keeps one
  number everywhere: on its own page, as a section of its parent chapter, in the
  cabinets, and later in the index and PDF. The number depends **only on the
  schema** (declaration order and `parent`), never on records. Adding, editing, or
  emptying records never renumbers anything.
- **Opt in per field** with `numbered: true`. A choice can opt out with
  `numbered: false`, the way LaTeX `\section*` or mdBook prefix chapters do, so
  `🪝 Intro` stays the unnumbered lede the spine already treats it as. With that
  one opt-out, the album's numbers match the prose spine **exactly** today
  (`1. What is SASE?`, `1.1 Prompt language (macros)` … `5. Conclusion`). Without
  it, every number is off by one.
- **bob writes the digits into the stored bytes. The plugin adds the look.** This
  is the prose split: bob owns `## 1.1 📜 Prompt language (macros)` and a
  `track_number: "1.1"` frontmatter key. The Track Card styles the numbers like Bob
  Prose: muted, tabular, and hanging in the left margin in wide Reading view.
  Source mode, mobile, GitHub, and `-M` plain PDFs show correct numbers without
  any plugin.
- **Reliability gotchas.**
  - Do **not** bump `TRACK_VERSION`: a version mismatch classifies every existing
    page `Edited`, so it would never be rewritten.
  - Put the opt-in on the *field*, not the album. Old bob rejects unknown field
    keys (fail closed), but silently ignores unknown album keys. With an album
    key, two hosts would rewrite the same pages back and forth every night.
  - Unnumbered fields must render byte-identical to today.

---

## 1. What exists today

### 1.1 How prose notes number sections

- bob-cli owns the numbers, and they are **stored in the Markdown**. The formatter
  writes heading lines as `#…# NUMBER TITLE` (rules N1–N9 in `docs/prose.md`).
  Depth 1 is `1.`, deeper levels are `1.1`, `1.1.1`. The token grammar (N6) is
  `^\d{1,3}\.` or `^\d{1,3}(\.\d{1,3})+\.?`. `section_numbers: false` strips the
  numbers. Numbers are **page-local**: every heading in the note counts, in
  document order.
- The number formatter is `format_number` (`src/native/prose/sections.rs:315`), and
  the token stripper is `strip_section_number` (`sections.rs:24`).
- The Bob Prose plugin (`bob-articles`) handles only the look. It wraps bob's token
  in `.bob-secno`, styled muted, normal weight, with `tabular-nums`. In Reading view
  with a container at least 46rem wide, the number **hangs in the left margin**
  (`position: absolute; right: 100%`; `plugins/bob-articles/styles.css:72–108`).
  Print falls back to inline. Bob Prose also shows a `§ 1.1` status-bar model and
  underlines numbers that will change on save (stale hints).
- The governing decision, `decisions:prose-notes-are-owned-prose`, confines prose
  formatting to the prose note type. Tracks are not prose. Track numbering must
  come from the track writer, not from running `bob prose format` over a generated
  page. That would refuse anyway (`not-article`).

### 1.2 How a track page is built

`bob albums sync` is the only writer (`decisions:album-tracks-are-stored-projections`).
`render_track_with_cache` (`src/native/albums/track_render.rs`) emits these parts:

1. Frontmatter: `parent`, `type`, `album`, `track_field`, `track_value`,
   `track_parent`, `title`, `summary`, `aliases`.
2. The walk line and the `[!track]` callout header. The Track Card hides these in
   Live Preview and Reading view after a strict recognizer accepts them.
3. Own records first, then each child choice as a **section**, recursively
   (`decisions:album-subtracks-nest-by-choice-parent`). The heading levels are
   fixed by `docs/records.md`:

   | Element | Level |
   | --- | --- |
   | Section at depth k ≥ 1 | H(1 + k) |
   | Record heading | H(2 + k) |
   | Record body heading L | H(max(L, 2) + 1 + k) |

4. A trailer, `<!-- bob:track v1 sha256:… -->`, over a link-blind digest.

Three facts from the code drive the design:

- **`TRACK_VERSION` is a trap.** `classify_track`
  (`track_render.rs:1096–1118`) classifies an existing page as `Stale`, and so
  rewritable, **only** when the trailer version equals `TRACK_VERSION` and the
  digest verifies. Any other version is `Edited`, which is left intact forever.
  The constant's own comment says it stays at 1 for exactly this reason. Adding
  numbers changes the rendered bytes. Valid old pages then classify `Stale` and
  are rewritten on the next sync. That is correct, but only if the version is
  **not** bumped.
- **Unknown field keys are rejected.** `FIELD_KEYS` (`src/native/records/schema.rs:36`)
  feeds `reject_unknown_keys`. Choice keys are limited to `label | parent |
  description` (`schema.rs:1560`). Album-level keys such as `walk_by` are read
  selectively (`albums/mod.rs:217`), and unknown album keys are ignored. Section 6
  explains why this decides where the opt-in goes.
- **`yaml_string_scalar` quotes numbers.** It quotes strings that parse as typed
  values, so `"1."` and `"1.1"` are written quoted. That matters: YAML would read a
  bare `1.10` as the float `1.1`.

### 1.3 Plugin consumers of track headings

- The Records cabinet (`trackCardMemberRows`,
  `plugins/bob-ledger-tools/src/249ze-track-card-model.js:892`) lists headings from
  Obsidian's metadata cache. It classifies each heading as a **section** when the
  first link under it is a `↓` subtrack link, and as a record otherwise. Row titles
  are the raw heading text.
- *Open track record at this section* and the edit guard
  (`trackCardOpenRecordTarget`, `249zg-track-card-ux.js:37`) match **record** and
  record-body headings to the source record. They skip section headings.
- The Track Card title comes from frontmatter `title:` and is cross-checked
  against the path and the stored header. "The tally, member noun, album link,
  field label, and choice label must agree with the page's frontmatter."

### 1.4 The real use case: the zettel album and its prose spine

`sase_blog_zettel.md` declares `section` as a nested outline (15 choices). The
prose spine `sase_blog_contents.md` is hand-numbered by Bob Prose. They line up as
follows:

| Album choice (declared order) | Prose spine heading |
| --- | --- |
| 🪝 Intro | *(unnumbered lede before the first heading)* |
| 🧱 What is SASE? | `## 1. What is SASE?` |
| ↳ 📜 Prompt language (macros) | `### 1.1 Prompt language (macros)` |
| ↳ 🤖 Agent CLIs | `### 1.2 Agent CLIs` |
| ↳ 🧠 Memory | `### 1.3 Memory` |
| ↳ 🔁 Turn < Session < Clan < Tribe | `### 1.4 Turn < Session < Clan < Tribe` |
| ↳ 🚦 Gates | `### 1.5 Gates` |
| ↳ 🎨 Artifacts | `### 1.6 Artifacts` |
| ↳ 🧰 Agent Workbench | `### 1.7 Agent Workbench` |
| ↳ ⚙️ Config, Plugins, and Services | `### 1.8 Config, Plugins, and Services` |
| ↳ 🎮 TUI and Telegram | *(not in the spine yet)* |
| 🔍 How I use SASE | `## 2. How I use SASE` |
| 🛑 Why SASE is still NOT ready? | `## 3. Why SASE is still NOT ready?` |
| 🔮 Future Work | `## 4. Future Work` |
| 🏁 Conclusion | `## 5. Conclusion` |

The album outline *is* the post's table of contents. Numbers on the track pages are
valuable mainly because they give both views **one set of coordinates**: "1.4" means
the same thing in the spine, on the `what` chapter page, on the `turn` page, and in
conversation. That only works if the numbering skips Intro, as the spine does
(prose rule N2: the preamble is an unnumbered lede).

### 1.5 Vault inventory

| Album | Track pages | Fields | Is any field an ordered outline? |
| --- | --- | --- | --- |
| adventures | 21 | category, setting, slot, status | no |
| eat | 12 | category, status | no |
| movies | 6 | status, verdict | no |
| podcasts | 3 | status | no |
| subscriptions | 8 | cadence, status | no |
| sase_blog_zettel | 21 | **section (15)**, status (6) | **section only** |

The `what` chapter page is 491 lines with 76 headings: 9 sections, 49 records, and
18 record-body headings (`Notes`, `Draft`). No note in the vault links into a
track heading (`[[…/tracks/…#…]]` finds nothing), so changing section heading text
breaks no existing links.

---

## 2. Critique: is this a good idea?

**Mostly yes. The value is real but narrow, and three hidden ambiguities decide
whether it turns out beautiful or noisy.**

What numbering buys:

1. **Shared coordinates with the spine.** The zettel album exists to feed a
   numbered prose post. Matching numbers let Bryan move between "1.4 in the post"
   and "1.4 in the tracks" without translating.
2. **Wayfinding on long chapters.** The `what` page is 49 records long. Numbered
   section headings turn the Obsidian Outline pane, the Records cabinet, and the
   scrollbar into a table of contents.
3. **Talking about structure.** "Move *Finalizers* from 1.4 to 1.5" is precise,
   short, and survives label edits.

Where the request as stated would go wrong:

- **"Number the sections" is ambiguous on a track page.** A page has three heading
  species: subtrack sections, records, and record-body headings. Prose numbers
  *every* heading. Copying that literally onto `what.md` gives `1.`–`6.` for the
  own records and `7.`–`15.` for the subtracks. The page would show 18 numbered
  `x.y Notes` headings and four-part numbers like `7.3.1 Notes`. *Prompt language*
  would be §7 on the chapter page while the spine calls it §1.1. That is
  prose-identical and wrong.
- **Page-local numbers disagree across pages.** The same subtrack appears on its
  own page and inside every ancestor chapter. With page-local counters, it gets a
  different number on each, and the numbers stop meaning anything.
- **Most fields are not outlines.** Numbering status or category tracks implies an
  order that isn't there. It also renumbers pages whenever someone inserts a
  choice into what is really a set.
- **Records are not ordered by the author.** Within a choice, records sort by
  title (`docs/records.md`: "album walk order … title order"). Record numbers
  would encode alphabetical rank and churn on every new record. Every churn is a
  rewrite of the leaf page **and** every ancestor chapter, because the bytes are
  stored.
- **A wrong number is worse than no number.** If the tracks say *What is SASE?* is
  §2 while the spine says §1, the feature fails at its main job. Hence the lede
  rule.

---

## 3. Requirement adjustments (explicit)

| # | **ADJUSTMENT** | Why |
| --- | --- | --- |
| A1 | **Number sections (choices), never records or record-body headings.** | Records sort by title, so their order carries no meaning and numbering them causes churn. Body headings (`Notes`, `Draft`) would be noise. In the spine, records are the → beats inside a section, not sections. This also matches bob's own vocabulary, where "section" means a subtrack section. |
| A2 | **Numbers are global outline addresses, not page-local counters.** | One choice, one number, on every surface. It depends only on the schema, so records never renumber anything. This is the Sphinx `:numbered:` / mdBook model: numbers come from the outline, not from each page's headings. |
| A3 | **Opt in per field (`numbered: true`). Off by default.** | Only outline-shaped fields benefit (15 of 71 pages today). Explicit beats a heuristic like "number any nested field": adding one `parent` shouldn't silently number a whole field, and a nested taxonomy is not an order. A field key also rolls out fail-closed (§6). |
| A4 | **Allow unnumbered choices (`numbered: false` on a choice).** | Needed so Intro can be the unnumbered lede and the numbers match the spine. It works like LaTeX `\section*`, Pandoc `{.unnumbered}`, and mdBook prefix/suffix chapters. |
| A5 | **Leaf pages show their number in the title, not in their body.** | A leaf subtrack page has no sections, only records (A1). Its number is its identity, so it belongs with the title (frontmatter plus Track Card), not on its record headings. |
| A6 | **Identity texts stay unnumbered:** frontmatter `title:`, `aliases`, the walk line, the `[!track]` header, capture completions, record meta lines, and Record Card chips. | Numbers belong where the outline is shown. Identity and capture surfaces use keys and labels, and the Track Card's header recognizer and title checks depend on these bytes staying put. |
| A7 | **"Looks like prose" means the same token grammar and the same visual treatment, not the same counting rules.** | The written form (`1.` / `1.1`) and the hanging, muted, tabular style are shared. The counting differs, because a track page is an outline projection, not an authored document. |

---

## 4. Design options compared

| Option | What it does | Intuitive | Reliable | Beautiful | Verdict |
| --- | --- | --- | --- | --- | --- |
| **O1. Run prose N1–N9 on the generated page** | Page-local numbering of every heading | ✗ Numbers differ per page and from the spine | ~ Stable bytes, but churn on every record | ✗ 18× "x.y Notes", 4-part numbers | Reject |
| **O2. Render-only numbering** (CSS counters or plugin decorations) | No stored change | ~ | ✗ Invisible in Source, mobile, GitHub, and `-M` PDFs. CSS counters break under Obsidian's lazily rendered Reading view and can't produce outline addresses like `1.4`. Screen readers don't reliably read `::before`. | ~ | Reject for the **digits**. Adopt for the **look**. |
| **O3. Hand-number the choice labels** (`label: "1.1 📜 Prompt language"`) | No code at all | ✗ Numbers drift on every reorder | ✗ Numbers leak into capture completions, meta lines, record chips, and indexes | ✗ | Reject. It's the baseline Bryan could use today, which is why it's worth naming. |
| **O4. Auto-number any field with nesting** | Heuristic, no new key | ✗ Adding one `parent` silently numbers a whole field | ✗ Rolls out to every host without consent | ~ | Reject |
| **O5. Number records as well** (`1.4.3`, or `¶3`) | Every beat gets an address | ✗ Alphabetical rank shown as an order | ✗ Every new record renumbers its page and all ancestors | ✗ | Reject for v1. Revisit if records gain an authored order. |
| **O6. Outline addresses on choice sections, opt-in per field, unnumbered choices allowed** | §5 | ✓ One number per choice, matching the spine | ✓ Schema-derived, byte-identical when off, fail-closed rollout | ✓ Prose's hanging numbers with records left quiet | **Recommend** |

Precedents (general knowledge, not re-verified this session):

- **Sphinx** `toctree :numbered:` assigns section numbers from the toctree outline,
  across documents.
- **mdBook** numbers chapters from `SUMMARY.md` and leaves prefix and suffix
  chapters unnumbered.
- **Pandoc** has `--number-sections`, and `{.unnumbered}` / `{-}` opt one heading
  out.
- **LaTeX** uses `\section*` for an unnumbered section.
- The Obsidian community plugin **Number Headings** writes numbers into the heading
  text rather than using CSS, for the same portability reasons as O2.

O6 is the Sphinx/mdBook model, combined with prose's token grammar and look.

---

## 5. Recommended design

### 5.1 Schema

```yaml
record:
  fields:
    section:
      numbered: true                # NEW: this field's declared order is a reading order
      values:
        intro:
          label: 🪝 Intro
          numbered: false           # NEW: unnumbered lede (no number, takes no count)
          description: "…"
        what:
          label: 🧱 What is SASE?
        macros:
          label: 📜 Prompt language (macros)
          parent: what
        …
```

- `numbered` on a **field** is a bool, default `false`. It is valid on any Choices
  field, scalar or list (a list field cannot nest, so it numbers flat as `1.`,
  `2.`, …). On any other field kind it is `invalid field option`.
- `numbered` on a **choice** is a bool, default `true`, and only `false` is
  meaningful. Setting it on a choice of an unnumbered field warns
  `album_choice_numbered_ignored` and does nothing else.
- **Why the name `numbered`, not `section_numbers`?** Prose's key is a note-level
  toggle that defaults to **on**. This is a field property that defaults to
  **off**, so a different name avoids implying the same default. One word at two
  levels with one meaning ("is this numbered?") is also easy to remember.

### 5.2 Numbering rules (T-rules, mirroring prose's N-rules)

| Rule | Behavior |
| --- | --- |
| **T1 Source** | Numbers are a pure function of the field's choice outline (`ChoiceOutline`): declaration order, `parent`, and `numbered` flags. Records, counts, titles, emptiness, and `tracks:` selection never affect them. |
| **T2 Address** | A numbered choice's number is its parent's number plus its 1-based position among its **numbered** siblings. Root choices start at 1. |
| **T3 Unnumbered** | A choice with `numbered: false` gets no number and takes no count, so its numbered siblings close the gap. Its descendants are unnumbered too. |
| **T4 Written form** | Same as prose N5. Depth 1 is `1.` and deeper levels are `1.1`, `1.1.1`. There is no depth cap, and the H6 bold-paragraph fallback still applies to the heading. |
| **T5 Gaps are honest** | An empty choice keeps its number. Chapters already render empty children as stubs, which become numbered placeholders. A PDF edition that omits empty subtrees shows the gap, and the gap means "this section has nothing yet". |
| **T6 Ownership** | On a numbered page, the leading token of a **section** heading belongs to bob. Sections are identified structurally by their `↓ <Field>` caption line, never by the shape of a token. Record titles are never rewritten: a record named `1.5 Million Users` stays as written. |
| **T7 Off is today** | An unnumbered field renders **byte-identical** to today. That covers all 56 categorical pages. |
| **T8 Labels** | On a numbered field, `bob albums check` warns `album_choice_label_numbered` when a choice label already starts with an N6-shaped token ("numbering is on; drop the hand-written number"). |

On the zettel album with `intro` unnumbered, the rules give exactly the spine's
numbers: `1.` What is SASE?, `1.1`–`1.9` for its children, then `2.` through `5.`.

### 5.3 What bob writes into a track page

Only two kinds of bytes change, and only on numbered fields:

1. **The page's own number in frontmatter.** Add `track_number` after
   `track_value` / `track_parent` and before `title`. Write it with
   `yaml_string_scalar`, which quotes `"1."` and `"1.1"` because they parse as
   floats. Omit the key when the choice is unnumbered.
2. **Section headings in chapters.** Write them as `## 1.1 📜 Prompt language
   (macros)`: number, one space, then the sanitized label (`render_section`,
   `track_render.rs:523`).

Everything else stays byte-for-byte the same: the walk line, the `[!track]` header
(so the Track Card's header recognizer is untouched), `title:`, `aliases`, record
headings, record bodies, meta lines, the trailer format, and `TRACK_VERSION = 1`.

Before and after, `sase_blog_zettel/tracks/section/what.md` in Source mode:

```diff
 track_field: section
 track_value: what
+track_number: "1."
 title: 🧱 What is SASE?
@@
 ## Why a TUI?
 …
-## 📜 Prompt language (macros)
+## 1.1 📜 Prompt language (macros)

 [[sase_blog_zettel/tracks/section/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed

 *Prompts as a language: macros, alternations, waits, and deterministic control flow.*

 ### Agent Control Flow
@@
-## 🤖 Agent CLIs
+## 1.2 🤖 Agent CLIs
```

The leaf page `…/what/macros.md` gains only `track_number: "1.1"`. Its body is
unchanged.

### 5.4 JSON and capability

- `bob albums list|check` → `tracks.fields[].numbered: bool` and
  `tracks.items[].number: string|null`, in the written form.
- The new capability `album_track_numbers_v1` sits beside `album_tracks_v1` and
  `album_subtracks_v1`.
- These are additive fields, so the change is not a contract break and gets no
  `!` (`decisions:bob-cli-releases-ride-a-daily-train`).

### 5.5 How it looks in the plugin

The Track Card in bob-ledger-tools owns the look, the same way Bob Prose does for
prose. It is local-first and render-time, and it never changes the bytes
(`decisions:cabinets-absorb-catalogs-at-render-time`).

1. **Title.** Read `track_number` from the page's own frontmatter (local-first, no
   report needed) and set it before the title in the `.bob-secno` treatment:
   muted, normal weight, `tabular-nums`, with a thin gap. The emoji stays in the
   divider tile. The result reads **`1.1  Prompt language (macros)`**. The kicker
   stays clean, because the number already encodes the ancestry.
2. **Section headings.** On headings that `trackCardMemberRows` classifies as
   sections, wrap the leading N6 token in `.bob-secno`.
   - In Reading view with a container at least 46rem wide, the number **hangs in
     the left margin** (reuse Bob Prose's container-query CSS, scoped to the track
     view).
   - In narrow panes, Live Preview, and print, it sits inline.
   - Record headings keep their hairline and get **no** number.

   The result is a margin column of signposts (`1.1`, `1.2`, …) beside a calm
   column of records. It is the prose look with records left quiet.
3. **Records cabinet.** Section rows get a right-aligned tabular number column,
   like a table of contents. Record rows stay as they are.
4. **Tracks cabinet** (Album and Track Cards). Choice trees show the same number
   column for numbered fields, from the report's `items[].number` when it is
   current or from each page's `track_number`. Show nothing rather than guess
   (the "omitted, never zeroed" rule).
5. **Properties cabinet.** Add `track_number` to the locked managed keys, making
   ten.

Mock-up of Reading view on a wide pane:

```
 ┌───────────────────────────────────────────────────────────────┐
 │ [🧱]  TRACK · SASE Blog Zettel · Section                      │
 │       1.  What is SASE?                                        │
 │       SASE as a whole: a meta-harness of many abstractions…   │
 │       49 zettels · 6 here · 43 in subtracks …   ◇ Generated    │
 └───────────────────────────────────────────────────────────────┘
        ──────────────────────────────────────────────
        Breadth and Depth
        ↗ Zettel · 🌱 Seed · Added 2026-12-03
        …
  1.1   📜 Prompt language (macros)
        ↓ Section · 6 zettels · 🌱 6 seed
        Prompts as a language: macros, alternations, …
        ──────────────────────────────────────────────
        Agent Control Flow
        …
  1.2   🤖 Agent CLIs
```

### 5.6 Surfaces matrix

| Surface | Shows the number? | Phase |
| --- | --- | --- |
| Track page section headings (stored) | ✓ | 1 |
| Track page `track_number` (stored) | ✓ | 1 |
| `bob albums list/check` JSON | ✓ | 1 |
| Track Card title, section heading style, Records cabinet | ✓ | 2 |
| Tracks cabinet (Album and Track Card) | ✓ | 2 |
| Album `[!records]` index group labels (when the group field is numbered) | ✓ | 3 |
| PDF track and album editions: headings, Contents, bookmarks | ✓ | 3 |
| `bob albums update` ops and the Schema Card "Numbered" toggle, with a renumber preview | ✓ | 3 |
| Walk line, `[!track]` header, `title:`, aliases | ✗ (identity text, A6) | — |
| Record headings and bodies, meta lines, Record Card, capture completions | ✗ (A1, A6) | — |

PDF editions read source records, never stored page bytes (`docs/highlights-create.md`,
Track editions). They must call the **same** numbering function, or the PDF and the
page will disagree. One shared `ChoiceOutline` numbering function feeds every bob
surface.

---

## 6. Reliability and rollout

- **The version trap.** Keep `TRACK_VERSION = 1`. Turning numbering on changes the
  rendered bytes of the 15 `section` pages. Their valid v1 trailers classify them
  `Stale`, so one guarded sync rewrites them. Bumping the version would classify
  all 71 pages `Edited`, and bob would never rewrite them.
- **Version skew across hosts (athena, apollo, mac).** Every host runs nightly
  `bob albums sync`.
  - **Field-level key (recommended).** An old bob rejects the unknown
    `numbered` field or choice key, marks the album invalid, and holds its track
    writes. The failure is closed: no fight between hosts. The cost is that this
    album's records and capture refuse on any un-upgraded host. The rule is the
    same as the subtrack rollout: upgrade every host until it reports
    `album_track_numbers_v1`, then set `numbered: true`.
  - **Album-level key (rejected).** An old bob ignores it and renders unnumbered
    pages. New and old hosts would rewrite each other's pages every night.
- **Plugin skew.** An old Bob Ledger Tools still works:
  - the stored numbers read correctly as plain text;
  - the header recognizer sees an unchanged header;
  - *Open track record* and the edit guard match record headings, which are
    unchanged (a nice side effect of A1);
  - Records cabinet rows show the number in the title text.

  The upgrade is polish only.
- **Churn is bounded and intentional.** Numbers change only when the outline
  changes: a reorder, an insert, a reparent, or a `numbered` toggle. Those edits
  already rewrite the affected walk lines and pages. Inserting a choice in the
  middle renumbers its later siblings' pages and their parent chapters, exactly
  as inserting a section renumbers a prose note. The Schema Card's quiet path for
  sibling reorders (the subtrack outline editing research, A7) should then say
  "renumbers 1.4–1.9" instead of staying silent.
- **Tests to add.**
  - A property test that numbers are invariant under any record add, edit, or
    delete.
  - Numbers are unique per field, and every child number extends its parent's.
  - Unnumbered fields render byte-identical (golden test).
  - Old v1 pages classify `Stale`, not `Edited`.
  - A `numbered: false` lede shifts its siblings.
  - `track_number` round-trips as a string through YAML, including `"1.10"`
    versus `"1.1"`.
  - Plugin e2e (`floor` and `acceptance`): hanging numbers in both themes, a
    narrow pane, 200% zoom, and no horizontal overflow.

---

## 7. Implementation sketch

**Phase 1: bob-cli (core, small).**

1. Lift prose's `format_number` into a shared section-number helper so prose and
   tracks share one token grammar.
2. Parse `numbered` in `FIELD_KEYS` and the choice keys, with the validation and
   warnings in T1–T8.
3. Add `ChoiceOutline::numbers() -> HashMap<key, Option<String>>`, built from
   `preorder()` and `siblings()` (`choice_outline.rs:293`, `:364`).
4. In `track_render.rs`, write `track_number` and prefix the section headings.
5. Add the JSON fields and the capability.
6. Update the docs (`docs/records.md` album tracks and subtracks, schema).

**Phase 2: bob-plugins.** The Track Card title, `.bob-secno` on section headings
(lift Bob Prose's CSS into a shared rule), the number columns in the Records and
Tracks cabinets, and the locked-key list. Then run `bob plugins sync`.

**Phase 3: polish.**

- Number the index groups and the PDF editions (headings, Contents, bookmarks).
- Add `bob albums update` ops `field.set {numbered}` and `choice.set {numbered}`.
- Add a "Numbered" toggle to the Schema Card, with an honest renumber preview.
- Possibly add a `§ 1.4` status-bar readout on track pages, matching Bob Prose.

**Memory follow-ups for the implementer** (through `/sase_memory_write`):

- A new decision record, roughly *"Track section numbers are outline addresses"*.
  - **Applies to:** bob-cli tracks, indexes, and PDF editions; bob-plugins cards.
  - **Claim:** a numbered field's choices carry schema-derived addresses; records
    are never numbered.
  - **Rejected:** O1–O5.
  - **Reopens when:** records gain an authored order, or Bryan wants numbering on
    by default.
- Update the glossary strands for Album Track, Album Subtrack, and Track Card.

---

## 8. Governing decisions consulted

- `decisions:album-tracks-are-stored-projections`: numbers belong in the stored
  bytes, because render-time hydration was rejected and the page must read
  cleanly in Source mode, GitHub, and PDF. The track writer remains the single
  writer.
- `decisions:album-subtracks-nest-by-choice-parent`: the outline is the one
  structure shared by tracks, record order, indexes, and PDF editions, so
  numbering must come from the same outline. Additive schema keys need every host
  upgraded before use.
- `decisions:prose-notes-are-owned-prose`: prose formatting stays confined to
  prose notes. Tracks share prose's token grammar and look, not its formatter.
- `decisions:cabinets-absorb-catalogs-at-render-time`: the plugin styles the
  numbers but never moves or rewrites stored bytes.
- `decisions:album-choices-carry-descriptions`: the precedent for additive
  per-choice keys, rolled out with warnings rather than hard failures for legacy
  data.
- `decisions:bob-cli-releases-ride-a-daily-train`: the JSON additions are not a
  contract break, so no `!`. Agents don't edit versions or the changelog.

---

## 9. Open questions for Bryan

1. **Intro as the lede.** Do you want `🪝 Intro` unnumbered, as the spine has it?
   This report assumes yes, because otherwise every number is off by one from the
   spine.
2. **The `status` field.** Should it stay unnumbered? It's an ordered funnel
   (seed → anchor → fold → placed), but numbering a workflow state reads oddly.
   This report assumes it stays unnumbered.
3. **Phase 3 index numbering.** Should the album page's `[!records]` index
   (grouped by `section`) also show `1.`, `1.1`, …? It makes the album page itself
   a numbered table of contents. This report recommends yes, after the pages and
   cards land.

---

## 10. Recommended solution

Make section numbering an **opt-in property of an album Choices field**
(`numbered: true`). Let individual choices opt out with `numbered: false`, so a
lede or appendix stays unnumbered. bob derives each numbered choice's **outline
address** from the schema alone, in prose's written form (`1.`, `1.1`, `1.1.1`).
`bob albums sync` writes that address into the stored track page in exactly two
places: a `track_number` frontmatter key, and the heading of every chapter section
(`## 1.1 📜 Prompt language (macros)`). Records, record bodies, the header, and all
identity text stay unnumbered and byte-identical. Unnumbered fields render exactly
as today. `TRACK_VERSION` stays 1, so existing pages refresh as `Stale`. The same
numbering function later feeds the JSON report, the album index, and PDF editions,
so every surface agrees. The Track Card adds the look: Bob Prose's muted, tabular,
margin-hanging numbers on section headings, the number before the title, and
number columns in the Records and Tracks cabinets.

For the zettel album, set `section.numbered: true` and `intro.numbered: false`.
Every track page then carries the same numbers as the blog spine, `1. What is
SASE?` through `5. Conclusion`. None of the other 56 track pages in the vault
changes.
