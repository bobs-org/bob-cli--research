# Record-to-record links: `#sibling` refs in capture and a Links cabinet on the record card

> **Research query:** Bryan wants record notes to reference other record notes in the
> same album with almost no effort, especially when creating or editing a record from
> the capture panel. His proposal has four parts. First, reuse `#<record_note_name>`,
> since `#<type>` is invalid in a record note. Second, offer excellent completion when
> `#` (or its `/` alias) is typed after a space. Third, add a **Links** cabinet to the
> record card that shows inbound and outbound links within the album, makes the
> direction clear, and opens by default unless there are more than about 10 links.
> Fourth, decide what else this goal needs. Lead the design so it is intuitive,
> reliable, and beautiful. Critique the plan, call out each requirement adjustment, and
> end with a recommended solution.

## Bottom line

**Build it, but ship the cabinet first, and make `#` strict.** The vault already
wants this feature. Bryan's one zettelkasten album has **161 record-to-record links**
in 66 of its 74 records. People and agents typed every one of them as a full
`[[sase_blog_zettel/<stem>|<Title>]]`. Agents also keep hand-maintained inverse
"Carries:" lists on 12 anchors and reconcile them by hand. The Links cabinet's
inbound lane makes those lists unnecessary.

The `#` proposal is sounder than its premise. **`#<type>` is only half-invalid on a
record bullet today, and the other half is a trap:**

- A trailing configured type (`- better than #fix`) refuses with
  `record_marker_unsupported`.
- Any other `#word` (`#first_watch`, `#foo`) is written **literally**, so it
  quietly becomes an Obsidian tag.
- Typing `#` on a record bullet opens the **task-type** menu. For `#fi`, bob even
  proposes an `auto_apply` expansion to `#fix`, which commit then refuses.

So giving `#` a record meaning doesn't take anything away. It fixes a broken corner.
The `/` → `#` alias already fires there, because bob reports a `#` menu at that
position.

My recommendation, in four parts:

1. **Links cabinet (bob-plugins only, ships first).** This is a derived cabinet, like
   Prose. It is computed at render time from Obsidian's metadata cache and has two
   lanes, **Links to →** and **← Linked from**, in album walk order.
   - Inbound rows carry a one-line context snippet of the sentence that links here.
   - It excludes walk lines, self-links, and track pages.
   - It needs no bob changes, so the 161 existing links appear on day one.
   - Bryan's config opens it with `cabinets.record.links: { open_up_to: 10 }`. Only
     one record in the vault has more than 10 rows today.
2. **`#stem` record refs in capture (bob-cli, then the Mac).** In any line that
   writes a record *note*, `#stem` names a sibling record in the same album.
   - Commit expands it to `[[<album>/<stem>|<Title>]]`, the same link shape the
     `[!records]` index uses.
   - Bob resolves it exactly or refuses it, with a "did you mean" rewrite and a
     "keep as text" rewrite. It never stores a tag.
   - `#hide` stays reserved and is offered in the menu.
3. **A `record_ref` completion menu.** It replaces today's wrong task-type menu on
   record items.
   - Rows show sibling records: status emoji, title, the walk group, and the
     schema's first suggested text field (for example the zettel's claim).
   - Records in the same group come first, records already linked carry a `linked`
     badge, and the current record is never offered.
   - It never auto-applies. The capture preview gains a **Links** row so you see
     `→ ⚓ Plan Mode is a Gate` before you commit.
4. **Later:** an Obsidian-side `#` suggester in record bodies, refs to records created
   in the same draft, and link *fields* for typed relations (the zettel "host").

## What I verified

All probes ran on athena on 2026-12-09, against the live vault, with bob reporting
`grammar: 43`. Every capture probe used `--dry-run`.

**The vault's link graph.** I counted same-album record links in record bodies,
excluding walk lines and track pages:

| Album | Records | Records with a sibling link | Link occurrences | Notes |
| --- | --- | --- | --- | --- |
| `sase_blog_zettel` | 74 | 66 | 161 | 112 distinct directed pairs, and 28 record pairs link both ways. 2 records have no links in either direction. |
| `eat` | 107 | 15 | 15 | 13 are legacy **self-links** (`[[eat/toast\|toast]]` inside `toast.md`). 2 are real comparisons ("even better than", "NOT as good as"). |
| `podcasts` | 15 | 2 | 2 | `**Inspired by:** [[podcasts/the_changelog\|the_changelog]]` |
| adventures, subscriptions, movies, tv, word_of_the_day | 115 | 0 | 0 | — |

What the zettel links look like:

- **51** visible verdict notes read `📎 Fold → [[sase_blog_zettel/<host>|<Host>]] — to do …`.
- **45** hidden `🤖 Rec: 📎 Fold → [[…]] … #hide` notes link the same hosts. A
  cabinet must therefore deduplicate rows by record and count mentions.
- **12** anchors carry hand-maintained `Carries: [[a]], [[b]]` lines, which agents
  "reconciled … from the folds' own 📎 Fold verdict notes". This is the clearest
  evidence that an automatic inbound lane is worth building.
- Bryan's own hand-typed link: `Builds off of [[sase_blog_zettel/a_gate_is_an_or_of_ands]]!`
  (no alias).
- Hub in-degree is high: `sase_is_a_meta_harness` ← 10, `agents_are_single_turn` ← 9,
  `plan_mode_is_a_gate` ← 8.
- Counting inbound plus outbound rows, **only 1 of 74** zettels exceeds 10
  (`sase_is_a_meta_harness`, 10 in + 6 out). Bryan's ">10" threshold opens the
  cabinet almost everywhere.

**Tags in record notes today.** `#hide` appears 73 times. Every other tag is an
accident:

- `#research_swarm` ×4, `#fork`, and `#ref` are SASE macro names that agents wrote
  into zettel notes. Each became an Obsidian tag.
- `#team` ×1 is a legacy `eat` import line.

No record note uses a tag on purpose apart from `#hide`.

**Today's `#` behavior on a record bullet** (`@eat/toast` plus one bullet):

| Draft bullet | Result today |
| --- | --- |
| `- better than #fix` | Refused: `` `#fix` is a task marker, and record notes take none outside field values … `` |
| `- #fix` | Written literally: `#fix` (a tag) |
| `- better than #first_watch and #foo, see #123 #hide` | All written literally: three accidental tags |
| `- esc \#first_watch and `` `#code` `` | Kept as typed (escape and code span) |
| `capture-complete` at `- better than #fi` | `context: task_type` plus `auto_apply` proposing `#fix` (which commit refuses) |
| `capture-rewrite` of `/` after a space, or at `- ` | `#` (`expand_sigil_alias`, alias `hash_menu`) |
| `capture-complete` at `- see [[first` | Vault-wide `wikilink_note`. The top row inserts `eat/first_watch]]` with no alias, followed by `ref/…` and `tv/…` rows |

The code paths:

- `src/native/capture_language/completion.rs` (around line 2435) sends every record
  `#` except an exact `#hide` to `CompletionContext::TaskType`.
- `refuse_record_markers` in `src/native/capture_language/record.rs` refuses only
  complete *configured-type* markers.

**Native backlinks are too noisy to do this job.** Obsidian indexes 15 files that link
`sase_blog_zettel/plan_mode_is_a_gate`:

- 8 records: fold verdicts plus hidden Recs, and the two walk-line neighbours sit
  among them.
- `sase_blog_contents`.
- The album note's `[!records]` index.
- 5 generated track pages (`tracks/section/abstractions/gate.md`, `…/abstractions.md`,
  `…/future.md`, `tracks/status/anchor.md`, `tracks/status/fold.md`).

Six of the 15 are bob's own projections. Every record also gets two walk-neighbour
backlinks, and tracks copy record bodies, so each real fold link shows up again in the
track pages. A purpose-built view has to filter all of that out.

**Machinery I can reuse:**

- `record_target` already serves existing records from the album's lazy index, with
  `route, stem, title, status, fields[]` rows (`src/native/capture_complete/records.rs`).
- `is_addressable_update_stem` already defines which stems the grammar can address.
- The `#hide` matcher (`is_exact_hide_tag`) already has Tasks-style boundaries and
  protected-markup skipping (code spans, wikilinks, escapes, comments).
- The plugin's Prose cabinet (`241tc-plugin-cabinet-prose.js`) is a *derived*
  cabinet. It never throws, writes, or spawns. It keeps a warm snapshot during
  metadata-cache rebuilds and repaints every mounted view together.
- The `cabinets:` config already supports `{ open_up_to: N }`. Bryan's config uses
  it for six cabinets.
- The vault's `.obsidian/app.json` has `alwaysUpdateLinks: true`, so Obsidian renames
  rewrite inbound record links. `bob records tidy` never renames record files.
- In the Mac app, an unknown completion context goes to the `case nil` branch of
  `CompletionRowContent.swift` and renders as a neutral row, so an older app should
  degrade to plain rows (to be confirmed on the Mac).

## Is this a good idea?

**Yes.** Five reasons:

1. **The demand is already in the data.** One album is a real zettelkasten (one claim
   per record, "fold into a host anchor"). Linking is its main verb, and today it costs
   a long typed `[[album/stem|Title]]` or an agent run.
2. **The inverse view is what's missing.** Outbound links are visible in the note.
   Inbound links ("what folds into this anchor?") exist only as hand-kept lists or in
   a backlinks pane that is about 40% noise.
3. **`#` is the right key here, and it is free.** It is one keystroke, its `/` alias
   needs no Shift, and the alias already fires at that position. Repurposing it
   removes a trap (wrong menu, a refused auto-apply, and accidental tags) instead of
   taking away a working feature.
4. **The vocabulary already exists.** Task relations say **Links to** and
   **Linked from** (Task Card, `docs/reference/plugins/task-relations.md`), and Task
   Mentions already treat "a block link in your own text" as an inert inbound entry.
   A record ref is a mention between sibling records, so the cabinet can borrow those
   words exactly.
5. **It fits the architecture.** Commit-time expansion keeps the vault plain Markdown
   (`decisions:mac-capture-is-a-thin-client`). The cabinet is computed at render time
   and stores nothing, like walk counts and the Prose cabinet.

**Concerns, and how the design answers them:**

- **`#` already means several things.** It types a task at an item edge, names a
  drawer at a task's bullet start, a notebook section at a notebook bullet start, and
  a heading when glued to a route. A fifth, item-local meaning ("in a record note,
  `#` names a sibling record") fits the
  `decisions:capture-sigils-say-where-what-how` framing that `#` "names a place". It
  also needs its own decision record, because that decision reopens "when Bryan
  changes what a glued versus free `#` means". Highlighting, the preview's Links
  row, and exact-or-refuse resolution keep the meaning visible.
- **A typo could silently become a tag.** Under this design it can't: anything
  Obsidian would read as a tag must resolve to a sibling record or refuse.
- **Links carry no type.** Context snippets carry the meaning ("Fold → …", "even
  better than …"). For the one structural relation that matters (the zettel host), a
  link *field* is the honest typed home (phase 3). It needs no label grammar.
- **The name collides.** "Links" is already the `n` links footer (`Links 3/104`) and
  the Link Walk. Keep **Links** anyway (Bryan's word, and the Task Card's), but add a
  glossary term **Record Link** that says it is not the Link Walk or a Task Link.

### Alternatives I rejected

| Alternative | Why not |
| --- | --- |
| **Just use `[[` completion** (no new grammar) | It already exists, but it is vault-wide (the `ref/` and `tv/` rows above), inserts an unaliased `[[eat/first_watch]]`, and takes three keystrokes. It also leaves the `#word` → accidental-tag trap open. Commit-time handling of `#` is needed anyway. |
| **`~stem` (the relation sigil)** | `~`/`=` mean a *labelled, LINKS-line* task relation (`decisions:relation-equals-alias-and-flips`). Record refs are inline prose mentions with no LINKS line. `~` is harder to type, and Bryan asked for `#` and `/`. |
| **Labelled refs (`#stem\|folds into`)** | This needs a label catalog, hide prefs, and flips, all to say what the surrounding sentence already says. Reopen if the same verb keeps appearing. |
| **Insert the final wikilink at accept time** (no `#stem` grammar) | A one-line editor fills with `[[sase_blog_zettel/…|…]]`, a typed but un-accepted `#word` still becomes a tag, and Backspace has to fight brackets. A compact token expanded at commit reads and edits better. |
| **Bob writes a `LINKED FROM` section into each record** (like task mirrors) | This means churn in authored, dated notes, a writer that fights Bryan's edits, and walk-line-style backfills. The cabinet gives the same view at render time. Projections (tracks, PDF editions) can render inbound later. |
| **The native Backlinks pane, or a Dataview/Bases block** | The pane is about 40% bob noise (index, tracks, walk neighbours) and sits outside the card. Queries move the contract into a separate layer, which the tracks decision already rejected for projections. |
| **Cross-album `#album/stem`** | It makes the `#` menu vault-scale (it is album-scale now) and duplicates `[[`. Same-album is the common case, and `[[` covers the rest. |
| **`#` creates missing records (forward refs)** | Records have required fields, so a dangling or stub record breaks "reliable". In one draft, create the record with `@album/` and link it (phase 3). |

## Requirement adjustments

Each one is a deliberate change or sharpening of what Bryan asked for.

- **A1. `#` is exact-or-refuse, never a tag.** In a record note, Bob reads `#…` the way
  Obsidian would read a tag.
  - If Obsidian would make it a tag, it must resolve exactly to a sibling record's
    stem (case-insensitive; the on-disk stem is written).
  - Otherwise it refuses with `record_ref_unknown`, offering up to three "did you
    mean" rewrites plus a **Keep as text** rewrite to `\#word`.
  - An all-digit `#123` is not a tag in Obsidian. It resolves if such a stem exists
    and otherwise stays literal.
  - *Why:* today's behavior silently mints tags. That is a CLI behavior change, so the
    commit is marked `!` (`decisions:bob-cli-releases-ride-a-daily-train`).
- **A2. Refs live only where note text is written.** That means note bullets
  (first-level, nested, and inside bold groups) and an update's parent text, which is
  its first note.
  - A *create* title (`Ramen Nagi #pho_house @eat/`) refuses with `record_ref_in_title`
    ("put the link on a bullet").
  - `key:: value` field values stay opaque, as today.
  - Clipped text (`%c`) stays inert.
- **A3. A bullet-start `- #` is a ref on record items.** On task items it names a
  drawer, and on notebook routes it names a section. Record groups keep their
  whole-bold `- **Group**` form. *Why:* one meaning per item kind, and
  `- #first_watch was worse` is the natural sentence.
- **A4. `#hide` stays reserved and joins the menu.** It is offered when the query is a
  prefix of `hide`, and it always wins over a record stemmed `hide`. *Why:* there are
  73 live uses, and today typing it walks through a task-type menu.
- **A5. Self-refs refuse** with `record_ref_self`, and the menu never offers the
  current record. *Why:* the 13 legacy `eat` self-links show they are pure noise.
- **A6. The stored form is `[[<album>/<stem>|<Title>]]`, written once.** The title
  alias is sanitized like `[!records]` rows. A later retitle doesn't rewrite old notes:
  dated notes are history, and the cabinet always shows current titles. Obsidian
  renames keep paths correct (`alwaysUpdateLinks: true`).
- **A7. "Default open unless >10" is config, not a hard-coded rule.**
  - Ship `cabinets.record.links: { open_up_to: 10 }` in Bryan's Bob config. The
    built-in default stays "closed", like every other cabinet.
  - The count is rows: outbound rows plus inbound rows, with a mutual pair counting
    once in each lane.
  - *Why:* one mechanism for every cabinet. The threshold latches per session, as
    documented.
- **A8. No Links cabinet when a record has no links.** This follows "empty catalogs get
  none". The `#` menu does the teaching.
- **A9. The `--` ladder changes on records that have links.** Links becomes rung `-1`,
  so `--` steps Links instead of the details fold. The fold keeps its click control
  and the **Toggle record details** command. Records with no links keep today's `--`.
  *Why:* the existing cabinet rule ("a fold is a rung only when there are no extras").
- **A10. Added: inbound rows show context snippets and jump to the mention.** Without
  the sentence ("Fold → … to do the non-blocking half…"), an inbound row is just a
  title. Clicking the snippet opens the source record at that line.
- **A11. Added: broken links surface.** An unresolved link into the album folder (a
  deleted or renamed-away record) shows as a dotted outbound row with
  `· not in <Album>`, plus an amber `⚠ N broken` header chip. Problems never open the
  cabinet.
- **A12. Added: the capture preview shows the links you are adding**, and success
  copy names them (`updated zettel … · +1 link → Plan Mode is a Gate`).
- **A13. Scope stays same-album, as asked.** An optional quiet line, "Also linked from
  3 notes outside this album", is listed as *later*: for zettels,
  `sase_blog_contents` linking a record is "placed" evidence.

## Design

### 1. Grammar: `#stem` in a record note

**Where.** Only in record items: an item claimed by `@album/` (create) or
`@album/stem` (update), and only in the note text those items write (A2).
Resolution is item-local. In a bulk draft, each record item resolves `#` against its
own album, and task items keep `#type`.

**Shape.**

- **Left boundary:** `#` preceded by the start of the line text, whitespace, `(`, `[`,
  or `{`. These are the Tasks-style boundaries `#hide` already uses.
- **Token:** the maximal Obsidian-tag run `[\p{L}\p{N}_/-]+`. A run containing `/`
  can't be a stem, so it refuses as A1 describes (`#foo/bar` would be a nested tag).
- **Right boundary:** end of line, whitespace, `]`, `)`, `}`, `:`, `.`, `,`, `;`, `!`,
  `?`, or an apostrophe. So `#ramen_ya's` keeps `'s` as prose after the link.
- **Glued `#`:** never a ref, so `C#` and `F#` stay prose. A bare `#` followed by a
  space stays literal.
- **Skipped regions:** the same ones `#hide` skips — inline code, `\#` escapes,
  `%%…%%` and `<!-- … -->` comments, `[[…]]` interiors, Markdown link destinations,
  autolinks, and bare URLs.

All 311 current stems across the eight albums match `[\p{L}\p{N}_-]+`, the longest at
56 characters.

**Resolution.** The run is matched case-insensitively against the album's addressable
sibling stems (`is_addressable_update_stem`), which `with_existing(...)` already
loads for update resolution. Stems that aren't addressable are never offered.

**What each input does:**

| Typed on a record note line | Result |
| --- | --- |
| `#plan_mode_is_a_gate` | `[[sase_blog_zettel/plan_mode_is_a_gate\|Plan Mode is a Gate]]` |
| `(see #first_watch).` | `(see [[eat/first_watch\|First Watch]]).` |
| `#first_watch's eggs` | `[[eat/first_watch\|First Watch]]'s eggs` |
| `#hide` | Kept: `#hide` (hidden note) |
| `#plan_mode_gate` | Refused `record_ref_unknown`, with rewrites to `#plan_mode_is_a_gate`, `#plan_gates_have_five_outcomes`, and **Keep as text** (`\#plan_mode_gate`) |
| `#AI` (pasted hashtag) | Refused `record_ref_unknown`, with the **Keep as text** rewrite to `\#AI` |
| `#123` | Literal `#123` (not a tag in Obsidian), unless a record is stemmed `123` |
| `` `#research_swarm` `` | Literal code span (the teaching form for macro names) |
| `#toast` inside `toast.md`'s own update | Refused `record_ref_self` |
| `Ramen Nagi #pho @eat/` (create title) | Refused `record_ref_in_title` |
| `- status:: #liked` | Field value, unchanged (schema-checked as today) |

**Planner.** The expansion runs inside capture's record planning, so `--dry-run`,
`note_files[].markdown`, and commit share the same bytes. The alias text comes from
the index-row sanitizer: drop `|[]#^`, then escape active Markdown. `bob records
new|update` envelopes are **unchanged** in v1. Agents keep writing full wikilinks,
which is safer for them.

**Wire changes (additive except for A1):**

- `capture-parse` gains `spans[]` entries
  `{kind: "record_ref", start, end, stem, path, title, state: "resolved"|"unknown"|"self"}`.
- The parse `record` object gains `links: [{stem, path, title, status, occurrences}]`.
- Dry-run and commit add `note_files[].links[]` with the same shape.
- Human success output appends ` · +N links → <Title>[, …]`.
- `grammar: 44`.

### 2. Completion: the `#` menu

**Triggers.** A `#` after a space, after `(`, at `- `, or at the start of an update's
parent text. The `/` alias needs no new rule: `bob capture-rewrite` already turns `/`
into `#` wherever bob says a `#` menu opens, and glued `/` stays literal (`and/or`,
URLs, `50/50`). The existing escapes keep working: Undo, `//`, and Space or Escape on
the still-empty menu.

**Context `record_ref`.** On record items this replaces `task_type` everywhere it opens
today, and there is **no `auto_apply`**.

**Row model.** It reuses the `record_target` row model:

- `replacement` (`#stem`), `cursor_after`, `stem`, `path`, `title`.
- `status` (display, such as `⚓ Anchor`).
- `group {key, label}`: the album's `walk_by` field, otherwise its Grouping field.
- `detail`: the first nonempty field marked `suggest`, then the first text field
  (the zettel's claim, a restaurant's category).
- `already_linked`: this record's note text already links that sibling.
- `same_group`.

The response carries an `album {stem, title, emoji, noun, plural}` header and a
`picker` descriptor whose title reads "Link a zettel". A utility row
`{kind: "hide", replacement: "#hide", detail: "Hide this note from tracks and editions"}`
appears while the query is a prefix of `hide`.

**Ranking.**

1. Empty query: the current record's group first, then every other group. Within
   each, rows follow walk order, so the list reads like the album outline.
2. Typed query, in tiers: exact stem or title-slug; stem prefix or prefix of any
   title word; alias prefix; then subsequence or substring on title and stem. Ties
   inside a tier keep same-group first, then walk order.
3. The current record never appears. `already_linked` rows stay selectable (a new
   note may cite them again) and wear a `linked` badge.
4. `initial_selection: "none"` on a bare `#`, so Space restores the alias.

**Accept.** The row replaces `#query` with `#stem` and **does not add a trailing
space**: in prose, the next key is often `,` or `.`. The menu stays closed until the
token is edited again.

**What it looks like in the Mac panel.** The app renders bob's rows. Bob owns rows,
groups, and copy; the Mac owns layout.

```text
 @sase_blog_zettel/a_gate_never_blocks_an_agent
 - complements #pla▏

 ┌ LINK A ZETTEL · 📇 SASE Blog Zettel ───────────────────────────────┐
 │ 🚦 Gates · this section                                            │
 │ ▸ ⚓ Plan Mode is a Gate                     linked   #plan_mode… │
 │      Plan mode is one instance of a deeper primitive — a durable… │
 │   📎 Plans That Scale                                  #plans_th… │
 │      SASE plans scale better than the ones that Claude Code …     │
 │   📎 Plan Gates Have Five Outcomes                     #plan_gat… │
 │ Other zettels                                                      │
 │   ⚓ Example: Bob Project Cancellation Fix · 🔍 How I use SASE     │
 └ ↩ link  ⇥ complete  esc close ─────────────────────────────────────┘
```

On the Mac side:

- A new `CaptureCompletionContext.recordRef` case reuses the `recordTarget` rendering,
  with the label "Link record" instead of "Existing record". It adds the group label,
  the `linked` badge, a dim `#stem` badge (so you learn what gets typed), and the
  `#hide` utility row.
- The `record_ref` span reuses the record-route semantic category, so a resolved ref
  reads as record grammar. Unknown and self refs get the refusal underline.

### 3. Capture preview

The Mac Record Card preview gains one display-only row under the fields:

```text
 🔗 Links   → ⚓ Plan Mode is a Gate   → ⚓ Agents Are Single-Turn
```

- It is fed by `record.links` (parse) or `note_files[].links` (dry-run).
- A ref used twice shows `×2`.
- An unknown ref turns the row amber with bob's refusal and its rewrite chips. The
  rewrites are ordinary draft edits, as in Similar records.
- A committed capture's summary names the links (A12).

### 4. The Links cabinet

**Membership: the Record Link rule.** This rule belongs in `docs/records.md` and in
the glossary. A **Record Link** is a resolved internal link from record A to record B
where all of the following hold:

- A and B are distinct, immediate Markdown children of the same album folder. The
  album note, `tracks/**`, nested files, and non-Markdown files are excluded.
- The link is a wikilink or embed in A's body, or a link-valued frontmatter property
  of A (Obsidian's `frontmatterLinks`).
- It is **not** on A's recognized walk line.

Heading and block anchors (`[[eat/subology#^z-…|23]]`) resolve to the record. Code
never contains links, as in Obsidian. Links inside `#hide` notes count, and render
muted.

A **broken** outbound link is an unresolved link whose path starts with `<album>/` and
is not under `tracks/`.

**Data source.** The plugin computes everything from Obsidian's metadata cache:

- `getFileCache(file).links`, `.embeds`, and `.frontmatterLinks`, for positions and
  property keys.
- `getFirstLinkpathDest` for resolution.
- The plugin's existing walk-line recognizer, to skip walk-line links.

The work is one pass over the album's files: about 107 files × about 10 links in the
largest album, memoized per album and invalidated on `metadataCache` `changed`,
`resolved`, `deleted`, and `vault` `rename` events for files in that folder. It never
spawns bob, never writes the vault, and absorbs no callout. Like Prose, it is
**derived**, so `decisions:cabinets-absorb-catalogs-at-render-time` has nothing to
hide.

**Layout.**

- The stack position is a content cabinet directly above Properties, so it is `-1`.
- Only lanes with rows render.
- Each lane lists records in **album walk order** (the `]n` ring order, groups in
  outline pre-order). Wherever you open a record, its links read like the album.

```text
╭─ 📇 RECORD · SASE Blog Zettel · zettel ────────────────────────────────╮
│ Plan Mode is a Gate                                                    │
│ Status ⚓ Anchor    Section 🧩 SASE's Abstractions › 🚦 Gates  WALK      │
│ Claim  Plan mode is one instance of a deeper primitive — a durable …   │
│                                                                        │
│ ▾ Links                 ← 8                                        1   │
│   LINKED FROM · 8                                                      │
│   ← 📎 A Gate Is an OR of ANDs                           ×2   Dec 8    │
│        Fold → to do the gate's anatomy in one sentence: OR names …     │
│   ← 📎 A Gate Never Blocks an Agent                      ×2   Dec 8    │
│        Fold → to do the non-blocking half of the gate story: the …     │
│   ← 📎 Bead Lifecycle                   🔮 Future Work        Dec 8    │
│        Alternative host: Plan Mode is a Gate, where the post …         │
│   ← 📎 Beads and Birds                                   ×2   Dec 8    │
│        Fold → to do the one-line opener for its plans passage.         │
│   …                                                                    │
│ ▸ Properties            11 keys                                    0   │
│ ⏮ 🧰 Agent Workbench        ▮■▮▮▮▮▮▮        🎨 Artifacts ⏭              │
╰────────────────────────────────────────────────────────────────────────╯
```

A fold that also has a mutual link:

```text
│ ▾ Links                 → 2 · ← 1                                  1   │
│   LINKS TO · 2                                                         │
│   → ⚓ Host-owned Completion    🧰 Agent Workbench   ⇄   ×2   Dec 8      │
│   → ⚓ Agents Are Single-Turn   🔁 Turn, Session …         Dec 8        │
│   LINKED FROM · 1                                                      │
│   ← ⚓ Host-owned Completion    🧰 Agent Workbench   ⇄        Dec 8      │
│        Carries: Finalizers, Commit Tags, Files Not Tracked by a VCS.   │
```

**Row anatomy.**

- **Direction glyph.** `→` is drawn in the card's accent and `←` in muted ink, and the
  lane header says it in words as well. A mutual pair shows `⇄` beside the title in
  both lanes (tooltip "Also links back").
- **Status emoji and title.** The title is an internal link with a hover preview.
  Click opens it; Mod-click opens a new tab.
- **Group chip.** Shown only when the linked record's walk group differs from this
  record's. Cross-section links are the interesting ones, and same-group chips would
  be noise.
- **`×N`.** The number of mentions, when more than one.
- **Date of the newest mention.** Taken from the italic stamp in dated albums, and
  left out otherwise.

**Snippets.**

- **Inbound rows** carry one muted line: the linking bullet's text, with the stamp
  removed, Markdown stripped, the link shown as its alias, and an ellipsis at one line.
  It prefers the newest mention that isn't in a hidden note. A mention from a hidden
  note gets a muted eye-slash.
- **Outbound rows** have no snippet. That text is already in this note's body below,
  and leaving it out halves the height. A small `↧` on an outbound row scrolls to its
  first mention in this note.
- Snippets are read lazily with `vault.cachedRead`, only for rows in an *open*
  cabinet. Their line height is reserved so filling them never shifts the layout. A
  failed read leaves the row with no snippet, never blank.

**Header (closed and open).**

- The summary is `→ 2 · ← 1`. A lane with no rows is omitted (`← 8` alone).
- The accessible name is "Links: links to 2 zettels, linked from 1".
- The broken-link chip is `⚠ 1 broken` (amber). It never opens the cabinet.

**Defaults.** Bryan's config adds:

```yaml
cabinets:
  record:
    links: { open_up_to: 10 }
```

The plugin's config validator must accept the `links` cabinet key and the `record`
card type, and the count it compares with `open_up_to` is the row count (A7). On
today's data this opens the cabinet on 71 of the 74 zettels. Two have no links, so
they show no cabinet, and one (`sase_is_a_meta_harness`, 16 rows) starts closed.

**Liveness.** After a capture commits, Obsidian's `changed` event for A repaints any
mounted card in that album whose links digest changed, B included. Inbound appears
without reopening B. The Prose cabinet's "warm snapshot" rule applies: during a cache
rebuild, a repainting card keeps the rows it last saw rather than flashing them away.

**Fail-open and accessibility.**

- Source mode, mobile, embeds, hovers, canvas, and print show nothing extra. Nothing
  was hidden, so nothing needs restoring.
- Each lane is a labelled list. Rows are focusable links in Tab order, and Enter opens
  them.
- Below 28rem, group chips and dates drop and snippets clamp to one line.
- Reduced motion and forced colors follow the cabinet conventions. Under forced
  colors, outlines replace fills and the lane words carry direction.

### 5. Other functionality, ranked

| Idea | Verdict | Why |
| --- | --- | --- |
| Inbound context snippets and jump-to-mention | **Now** (A10) | This turns a list of titles into an answer ("why does this link here?"). |
| Broken-link chip and row | **Now** (A11) | Reliability: deletions and renames done outside Obsidian don't fail silently. |
| `already_linked` badge, self excluded | **Now** | Prevents duplicates and nonsense refs without blocking a deliberate second mention. |
| Preview Links row and success copy | **Now** (A12) | You see exactly what will link before Return. |
| Replace the wrong task-type menu and auto-apply on record items | **Now** | A pre-existing bug that this feature replaces. |
| Obsidian-side `#` suggester in record bodies | **Next** | Gives parity when Bryan writes a record note directly in Live Preview. It inserts the final `[[album/stem\|Title]]` (no commit step) and includes the `#hide` row. Ask bob through `capture-complete --links-only` with a new `--record-refs` flag and `-S <record>`, so ranking has one owner. |
| Refs to records created in the same bulk draft | **Next** | A completion group "In this draft" resolved against the batch overlay that walk lines already use. It makes "create two zettels and link them" one capture. |
| Link fields as typed relations | **Next** (Bryan's call) | Value completion for link-kind fields on record items ranks siblings first. The cabinet labels field-backed rows with the field (`→ Host: Plan Mode is a Gate`, `← Host of 8`). For zettels, a `host` link field would turn the 51 "📎 Fold → [[…]]" sentences into one validated, editable value. A new album key must ship with its Schema Card control or a filed deferral (`decisions:card-editors-cover-authored-type-fields`). |
| Same-album record link marks in note bodies | **Later** | A quiet status emoji before same-album links in Live Preview (`⚓ Plan Mode is a Gate`), like the existing task and mail link marks. It is purely presentational. |
| `bob records links <album/stem> -f json` and a `record_link_broken` finding in `bob albums check` | **Later** | Agents wrote most of the zettel links and hand-kept "Carries:" lists, so they need the same inbound view. It must implement the documented Record Link rule, shared with the plugin through one fixture file. |
| In-degree badges and an orphan count on the album Records cabinet | **Later** | Useful for zettel triage ("which anchors carry the most folds", "which seeds link nothing"). |
| "Also linked from N notes outside this album" line | **Later** (A13) | Cheap from the cache, but it goes beyond what was asked. |
| "Jump to linked record…" switcher command | **Later** | Keyboard-first navigation over the cabinet rows, if the cabinet's own Tab order isn't enough. |
| Labelled refs, cross-album `#`, `#` creating records, bob-written mirrors | **No** | See the alternatives table. |

### 6. Reliability rules and edge cases

| Case | Rule |
| --- | --- |
| Typo `#plan_mode_gate` | Refuses with near-match and Keep-as-text rewrites, and writes nothing (A1). |
| Pasted text with `#AI` | Refuses the same way. Paste and stdin get the grammar, aliases are typing-only, and the escape is one rewrite away. |
| `#` inside `[[…]]`, code, a URL, or a comment | Not a ref (the protected-markup skip). |
| `#hide` | Always the hide tag, and offered in the menu (A4). |
| A record stemmed `hide` | Not addressable by `#`, since `#hide` wins. Use `[[`. |
| A title-first update (`#x was great @eat/toast`) | Refs resolve once the route claims the item. The menu opens only after the route exists, so route-first is the natural order for updates. |
| A bulk draft with records from two albums | Each record item resolves against its own album, and task items keep `#type`. |
| The linked record is retitled later | The stored alias keeps its old text, and the cabinet shows the current title (A6). |
| The linked record is renamed in Obsidian | Obsidian rewrites inbound paths (`alwaysUpdateLinks: true`), and the cabinet follows the rename event. |
| The linked record is deleted | The outbound row turns broken (dotted, `· not in <Album>`), with the header chip. |
| Legacy self-links (`eat`) | Excluded from the cabinet, and capture refuses new ones. |
| Hidden Rec plus visible verdict to the same host | One row, `×2`. The snippet prefers the visible verdict. |
| Walk-line foreign targets (`[[the_prompt_composer\|‹ …]]`) | On the walk line, so excluded. |
| An album schema is broken | `#` resolution needs only the folder's stems and titles. If discovery is incomplete, refs refuse with today's `record_discovery_incomplete` instead of guessing. |
| An older bob with a newer Mac | No `record_ref` context, so today's behavior. |
| A newer bob with an older Mac | Rows render through the neutral fallback, spans go uncolored, commit still expands, and View Markdown shows the bytes. |

### 7. Latency and compatibility

The plan must state each lane's cost and bench it before and after
(`decisions:capture-keystrokes-have-latency-budgets`).

- **`capture-complete`, `#` on record items.** Budgets: type/name menu ≤ 50 ms, picker
  first open ≤ 100 ms. It reads the album's lazy record index (already warm for
  `record_target`). An update item also needs its target record's body, for
  `already_linked`, which is already part of the update snapshot. No vault-wide scan.
- **`capture-parse`.** It looks up stems in the set `with_existing` already loads, so
  the cost is linear in the number of refs on the line.
- **`capture --dry-run`.** Titles for the aliases come from the same index.
- **Plugin.** One memoized album pass per change. Snippet reads happen only when a
  cabinet is open.
- **Contract.** The bump to `grammar: 44` and the A1 refusal are `!` changes on the
  release train. Every new JSON field is additive, so the Mac decodes them with
  `decodeIfPresent`.

### 8. Governing decisions and memory follow-ups

**Decisions that govern this work:**

- `decisions:mac-capture-is-a-thin-client`: bob owns `#` resolution, rows, and copy.
- `decisions:capture-keystrokes-have-latency-budgets`: lane costs and bench.
- `decisions:capture-sigils-say-where-what-how`: being partly superseded.
- `decisions:capture-type-expansion-types-the-lead`: no auto-apply for refs.
- `decisions:cabinets-absorb-catalogs-at-render-time`: Links is derived and absorbs
  nothing.
- `decisions:album-tracks-are-stored-projections`: tracks are excluded, and capture
  never writes them.
- `decisions:card-editors-cover-authored-type-fields`: applies to the phase-3 link
  field.
- `decisions:bob-cli-releases-ride-a-daily-train`: the `!` marking.
- `decisions:decision-rules-are-read-at-planning-time`.

**Memory changes to propose** (through `/sase_memory_write`, not done here):

- A new decision, *In A Record Note, `#` Names A Sibling Record*, which partly
  supersedes `capture-sigils-say-where-what-how`.
- A new glossary term, **Record Link**.
- Updates to the **Record Card**, **Cabinet**, and **Capture Alias** strands. The
  Capture Alias strand's "`/` → `#` wherever a `#` menu would open" now includes
  record refs.
- While touching **Record Card**: its strand says "`-1` toggles Records". The plugin
  reference says the record card has no numbered cabinets and uses its details fold
  as the single rung. One of the two is stale.

## Recommended solution

Build **record links** in three phases. The cabinet comes first because it lights up
161 existing links with zero bob changes.

### Phases

1. **Links cabinet (bob-plugins, with docs mirrored into bob-cli).**
   - A derived `links` cabinet on record cards, implementing the Record Link rule from
     the metadata cache: two lanes in walk order; dedupe with `×N`; mutual `⇄`;
     cross-group chips; inbound snippets read lazily; `↧` to outbound mentions; the
     broken chip; live repaint; warm snapshot; fail-open.
   - The config key `links` for card type `record`. The ladder change (A9) is
     documented in `cabinets.md` and `record-card.md`.
   - An e2e walkthrough in both views, plus unit fixtures for the membership rule.
     Fixtures cover the walk line, self-links, tracks, block anchors, frontmatter
     links, hidden notes, and broken links.
   - Chezmoi: `cabinets.record.links: { open_up_to: 10 }`.
2. **`#stem` refs (bob-cli first, then bob-mac-capture).**
   - **bob-cli:**
     - The `record_ref` lexer (shared boundaries and skips with `#hide`) and
       resolution with A1–A5 refusals and rewrites.
     - Planner expansion with the index-row alias sanitizer.
     - The `record_ref` completion context (replacing `task_type` on record items,
       no auto-apply), `record_ref` spans, `record.links`, `note_files[].links`, and
       success copy.
     - `grammar: 44` with `!`.
     - Docs: `capture.md` (Record notes), `reference/capture-syntax.md`,
       `records.md` (a new "Record links" section), and `json-outputs.md`.
     - Bench before and after for the complete, parse, and dry-run lanes.
   - **bob-mac-capture:** the `recordRef` row case, span category, preview Links row,
     no-trailing-space accept, and the `#hide` utility row. Watch the exact-SHA macOS
     run to green.
3. **Next.** The Obsidian `#` suggester (via
   `capture-complete --links-only --record-refs -S <record>`), refs to records created
   in the same draft, and sibling-first link-field values with field-labelled lanes.
   Then ask Bryan whether the zettel album should gain a `host` link field.

### Acceptance checklist

- [ ] On `plan_mode_is_a_gate`, Links opens by default and shows `← 8` in walk order,
      each row with a snippet. Hidden Rec duplicates collapse into `×2`.
- [ ] On `sase_is_a_meta_harness` (16 rows), Links starts closed, and its header reads
      `→ 6 · ← 10`.
- [ ] No record shows walk-line neighbours, track pages, the album index, or itself
      in Links. On `eat`, the 13 legacy self-links don't appear.
- [ ] Committing `- complements #plan_mode_is_a_gate` from the capture panel writes
      the aliased wikilink. An already-open Plan Mode card gains the inbound row
      without reopening.
- [ ] Typing `/` after a space on a record bullet opens the zettel menu. `#fi` no
      longer proposes `#fix`. `#h` offers `#hide`.
- [ ] `#plan_mode_gate` refuses with a near-match rewrite and a Keep-as-text rewrite,
      and nothing is written.
- [ ] `--` on a record with links steps Links, while `--` on a record without links
      still folds details.
- [ ] Bench numbers stay within the frozen Mac p95 table.

## Open questions for Bryan

1. **Strictness.** Should an unknown `#word` in a record note refuse with rewrites
   (my recommendation), or pass through as text with a warning (today's tag-minting
   behavior, kept quieter)?
2. **Self-refs.** Refuse (recommended), or silently drop?
3. **Hub anchors.** With `open_up_to: 10`, only `sase_is_a_meta_harness` starts
   closed. Is that the intent, or should hubs (where inbound matters most) open too,
   for example with `open_up_to: 20`?
4. **Zettel host as a field.** Would you rather record "📎 Fold → host" as a validated
   `host` link field, so the cabinet and tracks can show "Host of 8"? Or should it
   stay prose?
5. **Name.** Is "Links" fine next to the `n` footer's `Links 3/104`, or would you
   prefer "Related"?

## Provenance

- **Vault probes (athena, 2026-12-09, `--dry-run` only):**
  - `bob albums list`.
  - Link and tag counts over `~/bob/<album>/*.md`, excluding walk lines (`↑ <Album>`)
    and `tracks/`.
  - Native backlink sources for `sase_blog_zettel/plan_mode_is_a_gate`.
  - `bob capture --dry-run`, `bob capture-complete -f json`, `bob capture-rewrite -f
    json`, and `bob capture-parse -f json` on `@eat/toast` drafts.
  - `.obsidian/app.json` (`alwaysUpdateLinks`).
  - `~/.config/bob/config.yml` (`cabinets:`).
- **bob-cli:**
  - Docs: `docs/records.md` (Albums, Record walk, Capture, Hidden notes) and
    `docs/capture.md` (Record notes, Guided fields).
  - Plugin references: `docs/reference/plugins/record-card.md`, `cabinets.md`, and
    `task-relations.md`.
  - Code: `src/native/capture_language/record.rs` (`refuse_record_markers`,
    `is_exact_hide_tag`, `is_addressable_update_stem`),
    `src/native/capture_language/completion.rs` (the `#` → `TaskType` branch), and
    `src/native/capture_complete/records.rs` (`target_menu`).
- **bob-plugins:**
  - `plugins/bob-ledger-tools/src/241tc-plugin-cabinet-prose.js` (the derived-cabinet
    pattern).
  - The cabinet modules `240w*`.
  - No existing use of `resolvedLinks` or backlinks.
- **bob-mac-capture:**
  - `Sources/CaptureCore/CompletionRowContent.swift` (`recordTarget` row and the
    `case nil` fallback).
  - `docs/capture-previews.md` (Record Card).
- **Memory:** the decisions roster and the records cited above. Glossary strands:
  Record Note, Record Card, Album Note, Album Track, Album Subtrack, Capture, Capture
  Alias, Capture Panel, Cabinet, Property Card, Task Relation, Task Mention, Link
  Walk, Walker Footer, Track Card.
