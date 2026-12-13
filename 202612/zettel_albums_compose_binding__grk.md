# Compose albums: bind records to a spine, do not generate the spine

- **Researcher:** grk
- **Date:** 2026-12-13
- **Swarm suffix:** `__grk`
- **Question:** How should Bob implement `^zettel-albums` so it is intuitive, reliable, and beautiful? Is the plan a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `bob#^zettel-albums` (created 2026-12-13; supersedes cancelled `^better-prose-notes` and `^builtin-zettel-prose-support`); live album `sase_blog_zettel.md` (75 records); spine `sase_blog_contents.md`; sample records `jobs_are_deterministic.md`, `mayor_vs_cockpit.md`; empty track `sase_blog_zettel/tracks/status/placed.md`; `docs/prose.md`; `docs/records.md`; `src/native/albums/mod.rs` (`define_album_frontmatter_keys!`, `parse_tracks_selection`); `src/native/records/schema.rs` (`FieldKind`); glossary Album Note, Album Track, Album Subtrack, Record Note, Record Card, Prose Note, Prose Card, Property Card, Track Card, Cabinet; decisions `album-tracks-are-stored-projections`, `album-subtracks-nest-by-choice-parent`, `album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`, `album-choices-carry-descriptions`, `album-fields-carry-descriptions`, `cabinets-absorb-catalogs-at-render-time`, `prose-notes-are-owned-prose`, `record-plus-names-a-sibling`, `record-section-bullets-select-record-h2s`, `tree-notes-walk-sibling-rings`, `vault-root-is-path-canonical`, `mac-capture-is-a-thin-client`, `capture-keystrokes-have-latency-budgets`, `bob-cli-releases-ride-a-daily-train`. Literature: Ahrens, *How to Take Smart Notes*, step 7; Matuschak, “Executable strategy for writing.”

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Who writes each surface | 747.9 × 759 px | 87.3% |
| Placed overlay keeps role | 517.9 × 385 px | 100% |
| Generate headings or bind | 656.0 × 562 px | 99.5% |

## Bottom line

**The goal is right. The mechanism in the task is wrong.** Keep using `sase_blog_zettel` to drive writing in `sase_blog_contents`, and generalize that binding for later posts. Do not mint a `zettel_album` type, do not generate prose headings or nested section files from the section outline, and do not treat `status: placed` as a role.

The first use-case already has an album, nested section tracks, 71 authored `→ [[zettel]]` links, and 51 fold-host notes. What it lacks is a **placement gesture** that leaves role intact: the Placed track is empty even though §6 and §7 of the spine are already written.

**Recommended solution in one paragraph:** Add an optional top-level `compose:` binding on an ordinary album. It names one prose spine, the section field, and the role field. Add an optional `host:` Link and a `placed:` date overlay so a fold still knows its anchor after dictation. Check alignment; never rewrite the spine. Paint a Compose cabinet on the Prose Card at render time (`decisions:cabinets-absorb-catalogs-at-render-time`). Place / Later / Cut call `bob records update`. An optional insert may add a `→` line; Place must never paste the claim. Product name: **compose album**. This album's noun stays `zettel`. Glossary aliases may mention “zettel album.”

## The goal is a good idea

Bryan's own note on the task is the product:

> Make it easy to continue to use (and sometimes add to or re-arrange) my [[sase_blog_zettel]] album to drive the writing of the blog post in [[sase_blog_contents]]! Generalize this functionality for potential future blog posts (or any type of long prose?).

That is a real hole, and it is worth building. Ahrens's step 7 is to **translate** notes into a coherent draft, not copy them. Matuschak's executable strategy is: outline, attach notes, concatenate, **rewrite**. The vault is in the rewrite. The album is the outline-plus-claims. The spine is the manuscript. Bob should make attaching, walking, and marking “this beat is in the draft” cheap, and should stay out of the sentences.

The cancelled parents confirm the scope. `^better-prose-notes` wanted snapshots and agent proofreading. `^builtin-zettel-prose-support` was an unbounded “write prose from zettel somehow.” `^zettel-albums` correctly narrows to one album bound to one spine. Keep that narrowing. Drop the part that tries to *author* the spine.

## Live measurements (2026-12-13)

`sase_blog_zettel` is already the composition album the task wants to migrate.

| Fact | Count |
| --- | ---: |
| Record notes | 75 |
| `status: seed` | 1 |
| `status: anchor` | 20 |
| `status: fold` | 51 |
| `status: later` | 0 |
| `status: cut` | 3 |
| `status: placed` | **0** |
| Spine `→ [[sase_blog_zettel/…]]` links | 71 |
| Unique linked records | 71 |
| Unlinked records | 4 = 3 cuts + 1 seed (`teach_to_learn_quote`) |
| Folds with a `Fold → [[host]]` note | 49 / 51 |
| Spine headings | 15 |
| Spine TODOs | 19 |
| Spine words / bytes | 1507 / 12524 |

The two folds without a `Fold →` note are the preamble pair `inspired_by_the_sase_paper` and `swes_build_the_software_factory`. They are already linked above the first heading. Every other fold names a host in a dated note, which is enough to backfill a `host:` field in one pass.

The Placed track exists and teaches `Set status: placed on a zettel`. Nobody has, because doing so would **erase** whether the zettel was an anchor or a fold. Bryan's 17:05 note on the task already sees this:

> Should we factor "anchor"/"fold" out into their own field(s) maybe since it would be nice to couple those statuses with their data and retain them once the record gets placed?

Yes. Keep role on `status`. Add `placed:` as a date overlay. Do not add a second role field unless a later album needs a different key (the binding names `role_field`).

![Today Place overwrites role with status placed; the proposal stamps a date and the zettel stays an anchor](zettel_albums_compose_binding__grk_assets/placed_overlay.png)

*Today, Place writes `status: placed` and forgets whether the zettel was an anchor or a fold. A `placed:` date overlay keeps the role, so host and beat structure survive dictation.*

## Critique: generating the spine fights the vault Bob already has

The task asks Bob to generate section headings in `zettel_prose_note` from the section choice order, generate each section's body from auto-created `<prose>/<section>.md` files, nest those files by choice parent, and let the author mark placed/cut/later from those generated files.

That design would smash this post and several accepted decisions.

**1. Owned prose forbids adding structure.** `docs/prose.md` / `decisions:prose-notes-are-owned-prose`: bob may format layout and section numbers, and **never changes a word or adds structure**. Generating headings and splicing section files is adding structure. Extract/inline is the one allowed structure change, and it is an explicit, previewed, reversible gesture (`bob prose extract` / `inline`), not a continuous projector.

**2. The authored outline already disagrees with the schema outline.** After stripping owned numbers, the spine headings are:

1. What is SASE?
2. How I use SASE
3. SASE's Abstractions
4. Prompt language (macros) … TUI and Telegram (nested)
5. Why SASE is still NOT ready?
6. Future work
7. **What's left for Software Engineers?**
8. Conclusion

The album `close` choice is labelled “Conclusion” and holds five records. Those five are split by hand: three under §6, two under §7. Intro has **no heading**; its two folds sit in the preamble. Schema label “Turn, Session, Clan, Tribe” is written “Turn < Session < Clan < Tribe”. “Agent Workbench” is “Agent workbench”. “Future Work” is “Future work”. Pedagogical `→` order inside §1 is not the track's member order. A generator that trusted choice order would either flatten §6 into Conclusion, invent an Intro heading Bryan did not write, or reorder beats he already sequenced.

![When the spine already exists, bind and check; generating headings from section choices is rejected](zettel_albums_compose_binding__grk_assets/generate_or_bind.png)

*A missing spine may get a one-shot stub of headings, then generation stops. An existing spine is bound and checked. Continuous generation from section choices is rejected, because this post's pedagogical order and extra §6 already differ from the album outline.*

**3. Nested `<prose>/<section>.md` collides with album identity and with extract.** Albums are vault-root files; identity is the stem; that stem is the record folder (`eat.md` owns `eat/`; `docs/records.md`). `sase_blog_contents.md` already sits at the vault root beside `eat.md` and `sase_blog_zettel.md`. Creating `sase_blog_contents/` for section files would look like a ninth album folder. `bob prose extract` already names children `<owner>_<slug>` **in the owner's folder** (`docs/prose.md` X1), not as nested `<parent>/<section>.md`. Subtrack nesting already lives at `<album>/tracks/<field>/<ancestors…>/<key>.md` (`decisions:album-subtracks-nest-by-choice-parent`). A third tree of nested prose files would duplicate tracks *and* extract.

**4. Concatenating record bodies into the manuscript copies instead of translating.** Ahrens: do not copy notes into a draft; translate them into a coherent argument. The claim field is the dispute-ready sentence; the spine paragraph is the beat. Place must not paste `claim:` under the heading. The `→` link is the attachment. Dictation rewrites.

**5. Auto-adding a read-only `status` field would freeze triage.** The first album already has `status` with seed/anchor/fold/placed/later/cut. Showing it read-only would block the only workflow that fills the album. Eat, TV, movies, and the other six albums must not grow a status field they do not want. Compose is opt-in frontmatter, not a new note type.

**6. `placement_description` is a second copy of host + claim.** Bryan's 17:16 note already suspects this (“maybe obsoleted by explicit anchor/fold support”). 49 of 51 folds already name a host. The claim is already required. A third required string at triage is busywork.

## Naming

Do not mint `type: "[[zettel_album]]"`. Type stays `[[album]]` / `[[record]]`. The product name is **compose album**: an ordinary album with a `compose:` binding.

- **Compose album** — album whose `compose:` names a prose spine.
- **Compose binding** — that `compose:` mapping.
- **Spine** — the bound prose (or legacy article) note.
- **Role** — seed / anchor / fold / later / cut. Stored on the field `compose.role_field` names (default `status`).
- **Host** — the anchor a fold belongs inside. Link field.
- **Placed** — ISO date the beat was dictated. Overlay, not a role.

This album's `record.noun` remains `zettel`. Glossary may add **compose album** and **compose binding**, with **zettel album** / **zettel record** as aliases that point at this noun plus the binding. A new type named after Luhmann would overclaim: these records are claim-sized beats for one post, not a lifetime slip-box.

## Requirement adjustments

Each item changes the prompt as written. The goal (drive the spine from the album; generalize) is preserved.

**ADJ-1 — Opt-in `compose:` on an ordinary album; no `zettel_album` type.** Migration of `sase_blog_zettel` is adding the binding, `host:`, and `placed:`, and dropping unused `status: placed`. Eat and TV stay untouched.

**ADJ-2 — One album, one spine.** `compose.prose` must resolve to a note typed `[[prose]]` or legacy `[[article]]`. Two albums pointing at the same spine refuse. One album pointing at two spines is out of v1.

**ADJ-3 — Do not auto-insert `status`, and do not make it read-only.** Presence of `compose:` requires that `role_field` (default `status`) is a required Choices field whose keys include `{seed, anchor, fold, later, cut}`. If it is missing, hold the album with a finding. Schema Card may offer “Add compose role field” as an explicit action. Values stay editable. Schema Card locks *deletion* of keys the binding requires (`decisions:album-fields-carry-descriptions` still applies to any field bob adds).

**ADJ-4 — Role stays; `placed:` is a Date overlay.** Remove the unused `placed` choice (zero records). `placed:` accepts `YYYY-MM-DD` / `today` / `yesterday` like every other Date field (`docs/records.md`). Place writes the date and leaves `status` alone. Unplace clears the date.

**ADJ-5 — Reject `placement_description`.** Require `host:` when role is `fold` (Link kind already exists: complete `[[wikilink]]` or bare note name, written as a quoted wikilink). Host must resolve to a record in the same album whose role is `anchor` (or a placed anchor). Anchors do not take a host. Backfill from existing `Fold → [[…]]` notes.

**ADJ-6 — `section_field` defaults to `section` and must be a single-value Choices field.** Nested parents already define the outline (`decisions:album-subtracks-nest-by-choice-parent`). Do not add `zettel_section_field` as a separate top-level key; it lives under `compose:`.

**ADJ-7 — Never generate headings or section files as an ongoing writer.** Check alignment (NFC, strip owned numbers, strip a leading emoji-plus-space from the schema label, casefold). Extra authored headings are allowed. Missing schema headings warn. Wording mismatches warn (`Turn <` vs `Turn,`). Bob does not rewrite the heading.

**ADJ-8 — Reject `<prose>/<section>.md` and `<prose>/<parent>/<section>.md`.** If a section outgrows the spine, `bob prose extract` already produces `<owner>_<slug>` in the owner's folder. Section tracks remain the reading surface for the outline (`decisions:album-tracks-are-stored-projections`).

**ADJ-9 — One-shot stub headings are optional and terminal.** Only when the spine has no ATX/Setext headings, an explicit command may insert one heading per root choice (and nested headings for parents), then stop. The first use-case must not run it: the spine exists.

**ADJ-10 — Placement gestures update records, not tracks.** Track files stay bob-owned; `bob albums sync` remains their only writer. Place / Later / Cut / set-host go through `bob records update` (and capture commit). A Compose cabinet paints; it writes nothing of its own (`decisions:cabinets-absorb-catalogs-at-render-time`).

**ADJ-11 — Place may insert a `→ [[album/stem|Title]]` line and must not insert claim prose.** If the spine already links the record, Place only stamps `placed:`. Painting 📌/⚓/📎 onto existing `→` links is render-time, zero bytes.

**ADJ-12 — Compose checks run at commit and `bob records check` / `bob albums check`, never per capture keystroke.** (`decisions:capture-keystrokes-have-latency-budgets`, `decisions:mac-capture-is-a-thin-client`). New folds without `host:` refuse at commit (`compose_fold_missing_host`). Existing folds warn until backfilled.

**ADJ-13 — Glossary: compose album / compose binding.** “Zettel album” and “zettel record” are aliases, not types.

## Recommended architecture

### Binding (bob-cli)

`tracks:` is the precedent for a new top-level album key (`define_album_frontmatter_keys!` in `src/native/albums/mod.rs`; span-parsed like `parse_tracks_selection`). `record:` is the precedent for a nested mapping. Add `Compose => "compose"`:

```yaml
compose:
  prose: "[[sase_blog_contents]]"
  section_field: section   # default
  role_field: status       # default
```

On `sase_blog_zettel` records, add:

```yaml
    host:
      description: "The anchor this fold belongs inside; required when status is fold."
      # FieldKind::Link — already implemented
    placed:
      description: "Date this zettel's beat was dictated into the spine; status stays the role."
      # FieldKind::Date
```

Drop `placed:` from the `status.values` mapping (unused). Keep seed / anchor / fold / later / cut.

`bob albums list -f json` grows an additive `compose` object (`prose`, fields, alignment findings). Mark a CLI `!` only if a client already rejects unknown album-report keys; otherwise this is additive (`decisions:bob-cli-releases-ride-a-daily-train`).

Alignment findings (warnings, album still loads):

- `compose_heading_missing` — a section choice has no matching spine heading (Intro today).
- `compose_heading_mismatch` — a close match exists after stripping numbers/emoji (`Turn <` vs `Turn,`).
- Extra spine headings are silent (What's left for Software Engineers?).
- `compose_fold_missing_host` — warning on existing records, error on new writes.
- `compose_unlinked` — an unplaced anchor/fold is not mentioned in the spine (the seed today; cuts are exempt).

### Who writes what

![Record notes and the spine stay authored; tracks and the index stay bob-owned; the Compose cabinet paints and calls records update](zettel_albums_compose_binding__grk_assets/who_writes.png)

*Record notes and the prose spine stay authored. Section tracks and the album index remain stored projections whose only writer is `bob albums sync`. The proposed Compose cabinet paints at render time; Place updates the record, and may insert a `→` line in the spine.*

### Placement surface (bob-plugins, after the binding)

A **Compose** cabinet on the Prose Card, stacked with the rest of the property-card cabinets. It does not replace `[!records]` and does not hide without a working cabinet.

Suggested layout, grouped by spine heading (preamble first, then each ATX heading, then an “Unsectioned” bucket for records whose choice has no heading):

- Unplaced **anchors** with Place, Later, Cut.
- Unplaced **folds** under their host, with Place, Later, Cut, and a host chip.
- **In the draft** (placed date set), dimmed, with Unplace.
- Later / Cut in a folded strip.

The same Place control belongs on Track Card record strips when the album has `compose:`. Record Card later gets a host picker (Link kind); v1 can accept `+stem` in a note plus `--set host=mayor_vs_cockpit`.

Beauty is restraint: one cabinet, role glyphs already on the album, `→` lines that gain a painted pin when `placed:` is set, no generated chapter files competing with the manuscript.

### Capture

`Title @sase_blog_zettel/ - status:: fold - host:: mayor_vs_cockpit` (or a Link picker after settle). Dry-run and commit share the missing-host refusal. Mac Capture renders that refusal; it does not grow a second grammar.

## Phasing

Small enough to ship on the daily train. This album has already been through triage, rec-note, and drafting research; another round of schema invention would be productive procrastination.

| Phase | Where | Unlocks |
| --- | --- | --- |
| **1. Binding + fields + checks** | bob-cli | `compose:` parse; `host:` / `placed:`; drop unused `status: placed`; backfill 49 hosts; `bob records update … --set placed=today` for the already-written §6–§7 beats |
| **2. Compose cabinet + Place** | bob-plugins | Prose Card cabinet; Place/Later/Cut; optional `→` insert; painted pins |
| **3. Host picker** | bob-plugins Record Card | Link field UI; capture settle picker |
| **4. Optional seed-headings** | bob-cli | Empty-spine one-shot only; not run on `sase_blog_contents` |

Phase 1 is the whole of a first PR if we are honest about the goal. Bryan can mark `swes_only_build_factories_now`, `monorepo_tools_are_trending`, `recursive_sase_improvement`, `tree_shaker_not_a_jelly_maker`, and `out_of_tokens` placed **this week** without generating a single heading.

## Would I take a different approach?

I would not build a zettel-album type, a generated outline, or nested section notes. I would also not wait for a perfect role ontology.

I would take the binding-plus-overlay path above. The only tempting alternative I would still reject: **derive placed from “is this stem linked from the spine.”** 71 records are already linked, including folds that have not been dictated. Linked ≠ placed. The date overlay is the honest signal, and it matches the Placed track's own teaching line: “Covered by prose in the article spine, **not just linked**; edit the article from now on.”

A second alternative, “stringify claims under each heading as a first draft,” is Matuschak's concatenate step. Bryan is past it. Running it now would duplicate 71 claims on top of 71 `→` links and 1507 words of authored prose.

## What would reopen this

- Bryan wants Bob to own heading *order* in the spine (then we need an explicit, previewed rewrite, not a silent generator).
- A later post wants several spines per album, or several albums per spine.
- Link-kind UX on Record Card ships first and we fold host picking into it instead of a dedicated phase 3.
- Fold-without-host should be legal for preamble folds (today's two Intro folds). If so, make host required-when-fold **except** when `section` is a configured exception, rather than loosening all folds.

## Recommended solution

Ship a **compose binding** on ordinary albums.

1. Add `compose: {prose, section_field, role_field}` next to `tracks:`.
2. Keep `status` as role; add `host:` (Link) and `placed:` (Date); delete the unused `placed` choice.
3. Check heading alignment and fold hosts; do not generate headings, section files, or claim paste.
4. Paint a Compose cabinet on the Prose Card; Place updates the record and may insert a `→` line.
5. Name it compose album. Leave this collection's noun as zettel. Glossary aliases are enough.

That is the intuitive design (one binding, one cabinet, one Place), the reliable design (one track writer, authored spine, commit-time checks), and the beautiful one (pins on lines Bryan already wrote, no second outline fighting the manuscript).
