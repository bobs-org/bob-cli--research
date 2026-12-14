# Prose note snapshots: editions on the card, original bytes in the store

- **Researcher:** grk
- **Date:** 2026-12-13
- **Swarm suffix:** `__grk`
- **Question:** How should Bob implement `^prose-note-snapshots` so it is intuitive, reliable, and beautiful? Is the plan a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `bob#^prose-note-snapshots` (created 2026-12-13; in progress; mentions `^zettel-albums`); cancelled parent `^better-prose-notes` (snapshots + agent proofreading); live spine `sase_blog_contents.md`; filed editions `ref/notes/sase_blog_contents_261212.md`, `_261213.md`, `_261213__v2.md`; draft parent `sase_blog_v1_draft.md`; `docs/prose.md`; `docs/highlights-create.md`; `docs/reference/plugins/prose-card.md`; `docs/reference/plugins/cabinets.md`; `docs/reference/plugins/bob-articles.md`; `src/native/highlights_ref/note_snapshot/classify.rs`; `src/native/highlights_ref/create.rs` (`EarlierSnapshot`); glossary Prose Note, Prose Card, Property Card, Cabinet, Ref Card, Capture; decisions `prose-notes-are-owned-prose`, `cabinets-absorb-catalogs-at-render-time`, `reference-sources-are-preserved-write-once`, `reference-parent-is-projected-eagerly`, `card-editors-cover-authored-type-fields`, `open-pdf-writes-are-coordinated`, `code-copy-reads-render-time-catalog`, `tree-notes-walk-sibling-rings`, `mac-capture-is-a-thin-client`; `cli_rules.md`; prior research `research:202612/album_reading_editions/album_reading_editions.md`, `research:202612/zettel_albums/zettel_albums.md`. Literature: Scrivener snapshots (take, compare, roll back with a safety snapshot); Google Docs named versions versus automatic history.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Today versus proposed | 674.875 × 510 px | 96.7% |
| Snapshot kind | 589.299 × 538 px | 100.0% |

## Bottom line

**Build it. The pipeline already exists; the missing product is the Prose Card.** Do not invent a second snapshot system. `bob ref create <prose-note>` already files dated vault-note editions (`<stem>_<YYMMDD>`, same-day `__vN` via `-f reread`), a Highlights PDF, a v2 reading task, and write-once projected Markdown. Bryan used that path three times in two days on `sase_blog_contents`, left 27 Highlights comments, and already has a follow-up task to apply them. The task is right to put the gesture on the Prose Card and to list previous editions in a cabinet.

The mechanism as written needs four corrections so it stays intuitive, reliable, and beautiful:

1. **The Snapshots cabinet must be derived**, like Outline and child Prose. Bob must write zero catalogs into the prose note (`decisions:prose-notes-are-owned-prose`, `decisions:cabinets-absorb-catalogs-at-render-time`).
2. **The markdown copy cannot be today's `source.md`.** That file is the *projected* pandoc input (`bob-snapshot: true`, escaped punctuation, cue arrows flattened). Restore needs the verbatim note bytes, stored write-once beside it as `original.md`.
3. **“No ref task” must not mint an open v2 reference without a reading task.** That state is `open_ref_without_task`, a scan error (`decisions:reference-parent-is-projected-eagerly`). The honest opt-out is an edition whose reading task is born done.
4. **`=` stays the Prose species editor.** Snapshot is an action *inside* that editor, plus a measure-row chip next to `§`. Replacing title-focus with a one-shot snapshot command would break `decisions:card-editors-cover-authored-type-fields`.

**Recommended solution in one paragraph:** Add `bob prose snapshot NOTE`, a thin, prose-only wrapper around `bob ref create` that auto-passes `-f reread` on a same-day hit, stores verbatim `original.md` in the existing write-once store, defaults `-P` to the latest edition's parent, and offers `--no-review` (task born `[x]`). Extend `bob prose outline -f json` additively with `editions[]`. Bob Prose caches that list; the Prose Card paints a derived **Snapshots** cabinet and a camera chip. Restore previews a diff against `original.md` and takes a safety snapshot first. Cue `→ [[…]]` lines stay in the live note and drop out of the PDF as workbench chrome.

## The goal is a good idea

The cancelled `^better-prose-notes` already asked for versioned files linked from a cabinet. `^zettel-albums` research then *deferred* “prose snapshots/versioning” as a separate filing. This task is that filing, and the vault has already started the work by hand.

The live loop on 2026-12-12 and 2026-12-13:

1. Write in `sase_blog_contents.md` (1,507 words, `type: "[[prose]]"`, parent `[[sase_blog]]`).
2. `bob ref create sase_blog_contents -P sase_blog_v1_draft` (and `-f` the same afternoon).
3. Read the PDF in Highlights. Leave editorial comments.
4. Close the reading task the same day. File `^sase-blog-contents-261213-fixes` to apply the comments.

That is Scrivener's snapshot-before-revise *plus* a proof PDF. It is also Google Docs “name this version before you ask for feedback.” It is a good idea because the reading object, the annotation follow-ups, listen, and code-copy catalog all ride the existing reference pipeline (`research:202612/album_reading_editions`). A parallel “snapshot directory” that is not a reference would lose that loop.

The vault has **two** real prose notes (`sase_blog_contents`, plus `word_of_day` which already moved into an album). Design for a manuscript edition, then keep the same gesture for every future prose note.

## Live measurements (2026-12-13)

| Fact | Value | Design consequence |
| --- | --- | --- |
| Real prose notes | 2 (`sase_blog_contents`, `word_of_day`) plus `_templates/new_prose.md` | v1 can be manuscript-shaped; do not over-generalize into a VCS product. |
| Spine words | 1,507 | XeLaTeX of this note is cheap; PDF editions stay the default. |
| Filed editions of the spine | 3 in 2 days: `261212` (16 highlights), `261213` (9), `261213__v2` (2) | Same-day reread is the common path, not an edge. Auto `-f`. |
| Reading tasks | All three born on `sase_blog_v1_draft`, all `[x]` the same day | Default *with* a review task matches behavior. Parent is sticky, not the `parent:` walk (`sase_blog`). |
| Follow-up | `^sase-blog-contents-261213-fixes` still open | Highlights comments *are* the agent-proofread path. Do not add a second one. |
| `source.md` of `261213` | Projected (`bob-kicker: NOTE`, escaped `I\'ve`, cue arrows as run-on `→ [title](obsidian://…)` ) | Projected bytes cannot restore the note. |
| Git history of the spine | 15 recent vault-sync commits | Git is the automatic history (Google Docs unnamed versions). Named editions are the cabinet. |
| Refs with `source_note:` | 621 | The join the cabinet needs already exists. `create.rs` already lists `EarlierSnapshot` by route. |
| `NoteKind` | Ordinary / Area / Project / Album / Record / Track — **no Prose** | Prose editions currently kick as `NOTE` and print workbench arrows. |
| `api.prose` v1 | Cached outline; `snapshot(path)` never starts Bob | Piggyback `editions[]` on that cache so the cabinet stays passive. |

![Today a terminal bob ref create files a PDF, a reference, and a reading task with no cabinet; the proposal starts from the Prose Card, stores original bytes, and lists editions in a derived Snapshots cabinet.](prose_note_snapshots__grk_assets/today_vs_proposed.png)

*Today (blue) the edition is a terminal `bob ref create` whose markdown copy is projected `source.md`. The proposal (green) starts from the Prose Card, keeps original bytes, and surfaces the family in a Snapshots cabinet. Column titles name the two designs.*

## Critique of the task as written

The task asks for:

- A new ability on prose card editors, triggered with `=`.
- `bob ref create` (with `-f reread` if necessary) plus a markdown copy in a snapshot directory.
- Previous snapshots in a new **Snapshots** cabinet.
- An easy, non-default option to snapshot without creating a new ref task.
- Parallel work with `bob-cli-x5` / `^zettel-albums`.

That is the right *shape*. These pieces fight the system Bob already has.

**1. `=` is the species editor, not a shutter.** On a Prose Card today, `=` focuses `title` (Add mode if missing). `+` is the generic Property Editor. `§` toggles section numbers. `decisions:card-editors-cover-authored-type-fields` requires authored type keys (`title`, `summary`, `section_numbers`) to stay in `=`. A snapshot *command* that consumes `=` would leave those keys YAML-only. Put Snapshot as an action row in a small Prose editor that `=` already opens, and put the beautiful one-tap shutter on the measure row next to `§`.

**2. A stored `[!snapshots]` callout is forbidden.** Cabinets that absorb catalogs require bob-owned callouts in the note (`decisions:cabinets-absorb-catalogs-at-render-time`). Prose notes are author-owned; bob may format layout and numbers and **never adds structure** (`decisions:prose-notes-are-owned-prose`, `docs/prose.md`). Outline and child Prose already prove the alternative: derived cabinets that stand in for no callout. Snapshots must be that kind. Fail-open is empty (nothing to show), never a generated `## Snapshots` section.

**3. `source.md` is not a snapshot of the note.** `decisions:reference-sources-are-preserved-write-once` preserves the *pandoc input*. The filed `261213` store begins `bob-snapshot: true` / `bob-kicker: NOTE` and has already rewritten the lede. Rolling that file back onto `sase_blog_contents.md` would destroy the manuscript. The task's “snapshot directory” is right to want original bytes; it is wrong to treat the existing source store as those bytes.

**4. An open reference with no reading task is a defect.** v2 identity is the reading task's residence (`decisions:reference-parent-is-projected-eagerly`). Scan reports `open_ref_without_task` and will not invent a replacement. “Snapshot without a new ref task” as a missing task would fight that decision every later scan. Birth the task done (`[x]`, status `read`) so the edition stays a first-class reference and stays off the walk.

**5. Same-day force must be invisible.** `docs/highlights-create.md` refuses a second snapshot of the same note on the same NY day unless `-f` rereads it as `<dated-root>__vN`. Bryan already hit this today (`261213__v2`). The card should detect the hit and pass `-f reread`. Teaching `-f` in the modal is a leak of create's dedupe grammar.

**6. A user-visible `snapshots/` folder next to the note is the wrong directory.** It would be walked, linked, synced as ordinary Markdown, and would duplicate git. Keep original bytes in `.bob/` (already excluded from note walkers) in the same write-once directory as `source.md`.

**7. `bob-cli-x5` is the wrong parallel.** `bob-cli-x5` is “Bob Refs ⌘P picker: preselect the selected reference's home.” The task's *intent* is parallel with `^zettel-albums` (and the sibling draft task names `bob-cli-xs`). Both features want a Prose Card cabinet. They compose if Snapshots is derived history and the zettel workbench is derived beats. They collide if either writes into the spine.

**8. Agent proofreading is already in production.** 27 Highlights comments plus `^sase-blog-contents-261213-fixes`. The cancelled parent offered “or just use PRs.” Keep both out of this epic. The edition *is* the proof object.

## Adjustments to the requirements

| Task requirement | Disposition | Replacement |
| --- | --- | --- |
| Ability on prose card editors via `=` | **Keep, narrow** | `=` opens the Prose editor (Title, Summary, Section numbers, **Snapshot** action). A measure-row camera chip runs the same action. |
| Run `bob ref create`, `-f reread` if necessary | **Keep, wrap** | `bob prose snapshot NOTE` calls create, auto `-f reread` on a same-day hit, never shows `--force` in the UI. |
| Copy current markdown to a snapshot directory | **Adjust** | Write-once `original.md` (verbatim vault bytes) beside `source.md` (projected pandoc input) under `.bob/ref-sources/notes/<stem>--<hash12>/`. No folder next to the prose note. |
| Snapshots cabinet on the Prose Card | **Keep, derived** | Render-time cabinet from `editions[]`. No stored callout. Closed header: `N snapshots · latest HH:MM` plus an unread chip. |
| Option to skip the new ref task (not default) | **Adjust** | `--no-review`: still files PDF + ref + `original.md`; reading task born `[x]`. Do not mint a taskless open v2 ref. |
| Parallel with zettel albums | **Keep** | Independent CLI; reserved cabinet order. Omit spine `→ [[zettel]]` lines from the PDF now (they already leak as run-on text in `source.md`). |
| Parallel with `bob-cli-x5` | **Ignore as a dependency** | Different surface. Do not wait. |
| Version names `v1`, `v2` (from cancelled parent) | **Replace** | Keep dated stems plus `__vN` for same-day, matching album editions and the three files already in `ref/notes/`. |

## Recommended design

### What a snapshot *is*

A **prose snapshot** is a named vault-note *edition* of one prose note: a Highlights-ready PDF, a `ref_type: notes` reference with `source_note: "[[stem]]"`, write-once projected `source.md`, write-once verbatim `original.md`, and a reading task. Git remains the unnamed history. The cabinet shows named editions only, the way Google Docs “Only show named versions” hides the keystroke stream.

Do not autosnapshot on save. Scrivener's optional on-save snapshots exist because Scrivener is not git. This vault already is. Explicit shutter, like Cmd+5.

![Proofreading takes an edition with a live reading task; a PDF without review files the edition with the task born done; a rollback-only freeze is a later, dashed option.](prose_note_snapshots__grk_assets/snapshot_kind.png)

*Default (Enter): edition with a live reading task, which is the loop Bryan already runs. The non-default opt-out the task asked for is an edition whose task is born done. Freeze-only (original bytes, no PDF) is a dashed follow-up, not v1.*

### CLI (`cli_rules.md`)

Nest under the existing `prose` noun. Canonical path `bob prose snapshot NOTE`. Hidden aliases none unless a short verb is added later. Options alphabetical, each with a short flag:

| Flag | Meaning |
| --- | --- |
| `-n, --no-review` | Birth the reading task done. Default off. |
| `-P, --parent` | Override parent. Default: latest edition's parent, else the existing vault-note walk. |
| `-w, --write` | Write. Preview is default, matching `extract` / `inline`. |
| `-f json` | Contract. Human is default. |

The wrapper refuses non-prose (`not-prose`), unsaved-buffer mismatch if the plugin passed a fingerprint (`plan-changed`), and empty notes. It never formats the live note. It calls the existing create/intake path so coordinated PDF writes, dedupe, and reread lineage stay one implementation (`decisions:open-pdf-writes-are-coordinated`).

`bob prose restore NOTE --from STEM` previews a unified diff of live bytes versus that edition's `original.md`, takes a safety snapshot of the live note, then writes through `vault_rewrite`. Inverse is the safety edition.

`bob prose outline -f json` grows additively:

```json
"editions": [
  {
    "stem": "sase_blog_contents_261213__v2",
    "captured": "2026-12-13T14:55-0500",
    "words": 1507,
    "delta_words": 12,
    "highlights": 2,
    "reading": "read",
    "review_open": false,
    "ref": "ref/notes/sase_blog_contents_261213__v2.md",
    "pdf": "lib/notes/sase_blog_contents_261213__v2.pdf"
  }
]
```

Unknown keys stay ignorable. No `!`. `schema_version` stays 1. Bob Prose caches `editions` next to `outline` on the same spawn, so painting still never starts Bob.

### Prose Card

**Measure row.** Keep words, reading time, sections, `to write`, `§`. Add a camera chip: `3 snapshots` when any exist, else a quiet `＋ Snapshot`. Click / Enter runs the same modal as the editor action. Unread ready editions (0 highlights) tint the chip; they already have a create-time hint (`hint: earlier snapshot <stem> is still unread`).

**`=` Prose editor.** Rows in order: Title, Summary, Section numbers, then a **Snapshot** action (not a YAML key). Preview the dry-run (title, parent, same-day `__vN`, word delta, unread siblings). Primary button: Snapshot (review on). Secondary: Snapshot without review. Esc cancels. Save the buffer first; create reads disk.

**Snapshots cabinet.** Derived. Stack, top to bottom, with Properties last:

| Rung | Cabinet | On |
| --- | --- | --- |
| (future) | Beats / Compose | Prose notes bound to a prose album |
| | Prose | Child prose notes, as today |
| | Outline | Sections, as today |
| | **Snapshots** | Named editions of *this* note |
| 0 | Properties | Always |

History sits under the living outline. Closed by default (`cabinets.prose.snapshots`, threshold allowed). Newest first. Each row: date and time, `__vN` when same-day, word count and delta, highlight count, reading state. Actions: open PDF, open ref, compare (diff vs live `original.md`), restore (previewed). Compare uses original bytes, never PDF text (`decisions:code-copy-reads-render-time-catalog` is the same lesson).

Painting stays passive. Open/closed is session-only. No vault write, no bob spawn (`docs/reference/plugins/cabinets.md` Reliability §5).

### Projection (`NoteKind::Prose`)

Classify `type: "[[prose]]"` / legacy `[[article]]` as Prose, not Ordinary.

- Kicker `PROSE`, identity title from `title:` then aliases then stem, dek from `summary:` (the card already does this).
- Drop top-level `→ [[…]]` cue lines from the PDF, counted on the dry-run (`omitted: N cue lines`). They are workbench chrome; 71 of them already flatten into run-on `obsidian://` links in `source.md`. Keep them in `original.md` and in the live note.
- Leave section numbers as written. Do not reflow prose (`docs/prose.md` word invariant).

This improvement lands even if the cabinet slips, and it makes the next proof of `sase_blog_contents` readable.

### Parent and identity

Sticky parent: latest edition of this `source_note`, else the current vault-note walk. The three live editions all sit under `sase_blog_v1_draft` even though the spine's `parent:` is `sase_blog`. The modal shows the parent and lets `=` change it. Identity stays `<stem>_<YYMMDD>` and `<stem>_<YYMMDD>__vN`. Title keeps `Why I built SASE · 2026-12-13`. Do not mint a parallel `v1`/`v2` scheme.

### Beauty

A folio, not a log.

- Camera chip beside `§`, same quiet type as the rest of the measure row.
- Closed cabinet that still tells the truth: count, latest stamp, unread chip.
- Open tray of dated folio rows, no inner scroll (Outline's rule: the card grows).
- Modal copy in Bryan's words: “Snapshot for proofreading” / “Snapshot without a reading task.” Never “`--force=reread`.”
- Restore always offers a new snapshot of the live note first (Scrivener's roll-back prompt).

### Parallel with zettel albums

Independent. Snapshots never writes the spine. The future Beats cabinet never writes edition files. Cue-line omission in the PDF is the one shared win and can ship in the snapshot epic. Cabinet keys stay disjoint: `cabinets.prose.snapshots` versus whatever Beats uses.

## What I would not do

| Approach | Why it loses |
| --- | --- |
| New snapshot type / `bob snapshots` noun | `cli_rules.md`: nest under a noun with a membership rule. `prose` already is that noun. |
| User-visible `sase_blog_contents/snapshots/` | Walked, linked, duplicates git, fights excluded-directory policy. |
| Restore from `source.md` | Projected bytes; would smash the manuscript. |
| Taskless open v2 ref | `open_ref_without_task` forever. |
| Absorb a stored catalog | Adds structure to owned prose. |
| Autosnapshot on save | Git already does unnamed history; named editions would flood `ref/notes/`. |
| One ref overwritten every time | Destroys Highlights on the previous proof (annotated overwrite is Mac-only). Dated editions are the honest object. |
| Freeze-only as v1 default | Bryan's three editions were *read*. PDF+task is the product. |
| Agent PRs / inline suggestions in this epic | Highlights comments already file follow-ups. |

## Phasing

Each phase is independently useful and rides the daily train. No `!`.

| Phase | Repo | Contents | Standalone value |
| --- | --- | --- | --- |
| **1. Prose kind + original bytes + wrapper** | bob-cli | `NoteKind::Prose`; cue-line omit; `original.md` on vault-note create; `bob prose snapshot` / `restore`; additive `editions[]` | Tomorrow's CLI snapshot is a real restore point and a clean PDF. |
| **2. Card** | bob-plugins | Camera chip, `=` action, derived Snapshots cabinet, `cabinets.prose.snapshots` | The shutter lives on the note. |
| **3. Compare** | both | Cabinet compare vs live from `original.md` | Scrivener's Compare, without touching Highlights. |

Phase 1 does not wait on plugins. Phase 2 degrades on an old bob: no `editions[]`, no cabinet, chip hidden. Phase 3 can slip.

## Decisions to write at planning time

- **Prose snapshots are named vault-note editions.** Derived Snapshots cabinets list them; bob writes zero bytes into the prose note. Complements `prose-notes-are-owned-prose` and `cabinets-absorb-catalogs-at-render-time`.
- **`--no-review` births a done reading task.** It does not reopen `reference-parent-is-projected-eagerly`.
- **Original note bytes live write-once beside projected `source.md`.** Extends `reference-sources-are-preserved-write-once` rather than replacing it.
- **Glossary:** Prose Snapshot (alias: prose edition). Point at vault-note snapshot in `docs/highlights-create.md`.

## Open questions

Each has a recommended default.

1. **Cabinet noun “Snapshots” versus “Editions”.** **Default: Snapshots.** That is the task language, the Scrivener word, and the create-time `earlier snapshot` hint. “Edition” stays the glossary gloss (same object as an album edition).
2. **Freeze-only (no PDF) in v1?** **Default: no.** File a follow-up if XeLaTeX latency ever bothers a longer note. The 1,507-word spine does not need it.
3. **`--no-review` spelling.** **Default: `--no-review` / `-n`.** “No task” is the wrong promise.
4. **Sticky parent.** **Default: yes**, latest edition's parent, shown in the modal.
5. **Cue-line omit.** **Default: yes** for `NoteKind::Prose`, counted, restorable later with a flag if a note authors `→` as prose.
6. **Safety snapshot on restore.** **Default: yes**, matching Scrivener.

## Out of scope

Agent-proposed patches and PR-based proofreading (cancelled with `^better-prose-notes`; Highlights already does this). Autosave snapshots. Splitting the manuscript into section files (rejected by zettel-albums research). Publishing/export. Changing album-edition create. Mobile cards. Rewriting `sase_blog_contents.md`.

## Governing decisions

Cited in full via `sase memory read`: `prose-notes-are-owned-prose`, `cabinets-absorb-catalogs-at-render-time`, `reference-sources-are-preserved-write-once`, `reference-parent-is-projected-eagerly`, `card-editors-cover-authored-type-fields`, `open-pdf-writes-are-coordinated`, `code-copy-reads-render-time-catalog`, `tree-notes-walk-sibling-rings`, `mac-capture-is-a-thin-client`. Release train: `bob-cli-releases-ride-a-daily-train` (additive JSON, no version/changelog edits).

## Report provenance

Independent swarm report · researcher grk · 2026-12-13 · covers `bob.md#^prose-note-snapshots`.

Did not read peer `__cdx` / `__cld` / `__mus` / `__gem` reports.

Verification this turn: live vault frontmatter of the three `sase_blog_contents_*` refs; `sase_blog_v1_draft.md` reading tasks and `^sase-blog-contents-261213-fixes`; `sase_blog_contents.md` type/parent/word count; `.bob/ref-sources/notes/sase_blog_contents_261213--7a780b1a1ec1/source.md` projection; `classify.rs` `NoteKind`; `create.rs` `EarlierSnapshot`; `api.prose` in `docs/reference/plugins/bob-articles.md`; cabinets kind table; `bob query` of `type` containing `prose`/`article`; `bob ref find` on the spine name; git log of the spine; 621 `source_note` refs under `ref/`.
