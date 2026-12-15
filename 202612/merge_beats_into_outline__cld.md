# Merging Beats into the Outline cabinet (`^merge-beats-outline`)

_Researcher: cld · 2026-12-14 · bob `0.9.0+24.g2f5437d` · bob-plugins `22e43ec8`_

## Verdict

**Build it, with three changes.** Merging the two cabinets is clearly right. In Bryan's
screenshot the Prose Card paints the same 14-section skeleton twice, about 30 rows, under
two `-N` rungs, and the two lists use "to write" for two different things. One outline with
beats folded under each section is the "one outline" that the album design already
promises (`decisions:album-subtracks-nest-by-choice-parent`).

The **"sync" button needs a firmer design than the task gives it.** As worded, it collides
with an accepted decision: `decisions:prose-albums-bind-one-authored-note` says Bob "writes
zero bytes" into the bound post and lists *headings generated from section choices* as a
rejected alternative. My recommendation is an explicit, previewed **Align** gesture with one
direction rule: **the post leads.** Words, order, and nesting go from the post's headings to
the album's section choices. Bob writes into the post only to insert an **empty heading**
for a section the album has and the post lacks, and only on a row Bryan applies. It never
renames, moves, or deletes a heading he wrote. That needs a new decision record that partly
supersedes the old one. Bryan has to accept it; I can't infer it.

The three changes, called out in detail under [Requirement adjustments](#requirement-adjustments):

1. Call it **Align**, not sync, and make it post-led with insert-only writes to the post.
2. Sync **sections**, not records. A heading pairs with a section *choice*; beats are the
   records inside it.
3. Let **bob** compute the alignment and the merged order, and let the plugin paint it. The
   same model also drives the new CLI command.

---

## 1. The task as written

From `~/bob/bob.md:40`, status `[*]`, created 2026-12-14:

> **Merge beats into outline cabinet!**
>
> - Add a button to this cabinet, a corresponding keymap (`gB`?), and a corresponding CLI
>   command that syncs/matches the section headers in the prose note with records in the
>   album! It should be incredibly easy … excellent support for keyboard-only users … very
>   few keypresses.
> - Add link to album note next to "Outline" cabinet title! … make this connection clearer
>   from both ends … This link should work with the `<ctrl+l>` keymap!
> - Notes: It should be clear which sections have a corresponding record note, which have a
>   corresponding section in the prose note, and which have both. (screenshot
>   `img/20261214_184110.png`)

The screenshot shows `sase_blog_contents` with **Beats** (box 1: Intro, 1–6 with 3.1–3.8,
`placed/active` per section, "Parked · 2 seeds · 3 cut") directly above **Snapshots** and
**Outline** (box 2: the same 1–6 / 3.1–3.8 rows with `to write` or `≈ N words`).

Context: earlier the same day Bryan filed `^ref-prose-album-headings`, "Do I have to type the
section headings in a prose album's note?" The answer was "Yes, you type them. Bob never adds
a heading to your post." That question plus this task tell me the real friction is the
manual heading-typing step.

## 2. What exists today (verified)

### Two cabinets, two data sources

| | **Outline** | **Beats** |
| --- | --- | --- |
| What it is | The Prose Card's own fold, rung `1` (`249p-plugin-prose-note-card-outline.js`) | A cabinet provider, kind `beats`, rank 47 (`241tn-plugin-cabinet-beats.js`, `240wa-plugin-cabinet-model.js:10`) |
| Data | Bob Prose's `api.prose` snapshot from `bob prose format --stdin … -f json` on the live buffer | The cached album report `albums[].prose` (`prose_albums_v1`) from `bob albums list -f json` |
| Rows | Every heading in post order: number, title, section summary, `≈ words` or `to write` | Every section **choice** in album outline pre-order, with `placed/active`, then anchors and folds |
| Opening (preamble) | Not shown as a row (CLI `bob prose outline` does show `¶ Preamble 210 w`) | Shown when a choice maps to `preamble` (`🪝 Intro`) |
| Writes | Never | Record status gestures via guarded `bob records update` |

Both are derived and stand in for no callout (`decisions:cabinets-absorb-catalogs-at-render-time`
doesn't constrain them beyond that).

### How bob pairs headings with sections

`match_sections` in `src/native/albums/prose_plan.rs` (about line 952) compares each choice's
label with the post's headings **by words only**. Section numbers, emoji, punctuation, and
case are ignored. `prose.sections` can map a choice to `preamble` or to another heading's
words. Each section ends up `matched`, `preamble`, or `missing`. Per `docs/records.md`
("Heading alignment"): **"Extra headings are never reported."** The matcher also ignores
heading level and order.

Live state of the pilot, from `bob prose cues sase_blog_contents -f json`: all 15 choices are
`matched` or `preamble`, and `attention` is empty. Today the pilot is fully aligned, so the
first Align run on it should say "nothing to do".

### What bob reports for each side (throwaway vault experiment)

I built a scratch vault with album `bread` (sections `intro` → preamble, `🥣 Mixing`,
`✋ Shaping`, and one beat in Shaping) bound to a post with headings `## 1. Mixing` and
`## 2. The Oven`:

- `bob albums check` reported `album_prose_heading_missing/info … no heading for “✋ Shaping”`.
- `bob prose cues` printed `✋ Shaping · no heading yet 0/1`.
- **"The Oven" appeared nowhere**: not in check, cues, or the JSON.

So of the three states the task wants visible ("has both", "album only", "post only"), the
**post-only state isn't modeled at all today**. Any merged view needs bob to report it, or
the plugin has to infer it.

### Write paths that already exist

- **Album side.** Every fix Align needs is already a typed, guarded, invertible op on
  `bob albums update`: `choice.add` (with `parent`, `position`, and a required `description`
  or explicit `null`), `choice.set` (label and parent), `choice.move`, `choice.remove` (only
  at count 0 with no children), and `prose.set` (`sections` exceptions). One envelope, one
  `expect` guard, and one set of `inverse_ops` (`docs/records.md`, op table).
- **Post side.** Bob Prose already applies bob-computed edits to the live buffer as one
  CodeMirror transaction (`bob-articles/src/030-plugin.js`, `articleFormatView` →
  `articleDispatchChanges`). It runs `bob prose <action> --stdin PATH -f json`, checks the
  buffer is unchanged, and applies `plan.edits`, so Vim `u` undoes it. `plan.inbound`
  already carries edits to *other* files. Heading insertion can reuse this path exactly.
- **Precedent for joining.** `bob prose outline -f json` already joins snapshot history
  into the prose outline (`snapshots` key), so the prose seam already aggregates more than
  formatting.

### Keys, links, and timing

- `~/bob/obsidian_vimrc.md:96-102`: `gb` → `bob-ledger-tools:open-beats` (Beats sheet),
  `gs` → Snapshot sheet. **`gB` is unbound**, and stock Vim has no `gB` either.
- Ctrl+L is `mrj-jump-to-link` 0.6.2, which collects `querySelectorAll('a, .metadata-link-inner')`.
  Any `<a>` the card paints becomes a hint target. That's why Outline rows are already
  `<a role="link">` (`proseNoteCardBindJump`).
- The cabinet header's noun is **inside** the toggle `<button>`
  (`240wk-plugin-cabinet-chrome.js`, `propertyCardCabinetBuildHead`). A link "next to the
  title" therefore has to go in the header trail (`spec.extras`), not in the noun. Nesting
  an `<a>` in a `<button>` is invalid and would break both.
- Timings on the live vault: `bob albums list -f json` 0.29 s, `bob prose cues` 0.21 s,
  `bob prose format --stdin` 0.10 s. The album report regenerates after any markdown
  `modify` (`albumHandleVaultEvent` → `apiAlbumInvalidate`). Album facts in a merged view
  lag a saved heading edit by well under a second, plus Obsidian's autosave delay.

### Governing decisions

| Decision | What it means here |
| --- | --- |
| `prose-albums-bind-one-authored-note` | **In conflict.** "Writes zero bytes into it: no headings…"; rejected "headings generated from section choices" because "the post's headings had already outgrown the labels". Reopens only past about 20,000 words. |
| `prose-notes-are-owned-prose` (+ `glossary:prose-note`) | "bob may format its layout and section numbers, but never changes a word or adds structure." Inserting a heading adds structure, so this wording needs updating. |
| `placement-facts-live-on-the-record` | Align never moves beats between sections, so `order`, `host`, and `role` stay untouched. |
| `album-subtracks-nest-by-choice-parent` | Section parents are the one outline. Reparenting **moves track files and breaks hand-written links**, so Align's preview has to say so. |
| `album-tracks-are-stored-projections` | Tracks catch up at the next `bob albums sync`. Align doesn't write tracks itself. |
| `album-choices-carry-descriptions` | A new choice needs a description or an explicit `null`. |
| `album-editor-reorders-stay-among-siblings-structure-changes-are-explicit` | Reparenting must be its own visible row, never a side effect. |
| `q-and-ctrl-bracket-mirror-esc` | The Align sheet closes on Esc, `q`, and Ctrl+[. |
| `cabinets-absorb-catalogs-at-render-time` | The merged cabinet stays derived and hides nothing. |

The original research (`research:202612/zettel_albums/zettel_albums__final.md`, point 4 and
"Prose-side behavior") rejected **continuous** generation of headings. It explicitly
endorsed a **one-shot, previewed `bob prose scaffold`** for blank notes, and the plan kept
`bob prose scaffold` as a follow-up (`plan:202612/prose_albums.md`, "Follow-ups"). An
explicit, insert-only Align generalizes that endorsed scaffold. It doesn't revive the
rejected design.

## 3. Critique: is this a good idea?

### Merging the cabinets: yes

- **Duplication.** Every bound post shows the same skeleton twice. Bryan has to scan two
  lists to answer one question: "what's in §3.2, and is it written?"
- **One outline.** Each section row naturally carries both facts: prose state (`≈ words` or
  `to write`) and beat state (`0/5`).
- **Fewer rungs.** Beats, Snapshots, and Outline become Snapshots and Outline, so `--`
  ladders get shorter.
- **The right direction.** Outline exists for every prose note and Beats only for bound
  ones, so Beats should fold into Outline, not the reverse. The task already says this.

Risks to design around:

1. **"To write" means two things.** The Outline's `to write` is an empty section body. A
   beat's `✍️ To write` is a triaged beat not yet placed. On one merged row both can show.
   Show beats as a bare `placed/active` count (`0/10`, `✓ 3/3`) with a tooltip, and keep
   "to write" for prose only.
2. **Hint clutter.** Ctrl+L labels every `<a>`. Fourteen rows plus expanded beat links
   pushes hints to two letters. Only section titles, the album link, and record links
   should be anchors. Toggles and counts stay buttons.
3. **Two caches.** Rows mix the live-buffer prose snapshot with the saved-file album
   report. This is fine if bob owns the join and the plugin only looks up measures by
   heading words. It's fragile if the plugin pairs by line numbers.
4. **Old bob.** Without the new capability the card should fall back to today's two
   cabinets rather than half-merge.

### The "sync" button: yes, but not as a two-way mirror

"Sync the headers with the records" suggests one side gets rewritten to match the other.
Each direction fails on its own:

- **Album → post (generate headings).** This was rejected for good reasons that still hold.
  Headings are live prose, their wording evolves (`Turn, Session, …` became
  `Turn < Session < …`), and real sections split (`close` became §6 and §7). A generator
  would fight every heading edit.
- **Post → album, automatically (derive choices on save).** Choice keys are record
  identity, labels carry Bryan's emoji and descriptions, and planning a section *before*
  writing it would become impossible. Auto-edits on save would also churn tracks and walk
  lines (reparenting moves files) on every half-typed heading.
- **A per-row choice with sensible defaults works.** The post leads for anything that
  exists in both. A section only the album has can become a heading, but only by explicit
  request.

The task also says "sync" in a vault where "sync" already means *regenerate a Bob-owned
projection with no choices* (`bob albums sync`, the cabinet header Sync action). Alignment
does involve choices, so it needs its own word. **Align** matches the existing doc term,
"Heading alignment".

### "Records" vs "sections"

A heading pairs with a **section choice**, not a record. A section holds zero or more beats
(records), and a heading doesn't correspond to any one of them. I read "which sections have
a corresponding record note" as "which sections the album has (with N beats)". The merged
view should also show the fourth case the note doesn't name: **in both, but no beats yet**
(today's "3. SASE's Abstractions", whose own count is 0).

## 4. Requirement adjustments

| # | Task says | I recommend | Why |
| --- | --- | --- | --- |
| A1 | "syncs/matches the section headers … with records" | **Align headings with section choices**, post-led. Bob may *insert* empty headings for album-only sections on rows Bryan applies. It never renames, moves, or removes authored headings. | Keeps the post author-owned while removing the heading-typing chore. Needs a new decision record (§7). |
| A2 | Button + `gB` + CLI | Keep all three. Name the gesture **Align** (`⇄ Align N` button, `gB`, `bob prose align NOTE`). | "Sync" already means "regenerate a projection". Align asks per row. |
| A3 | "which have a record note / a prose section / both" | Four visible states: **both**, **both but no beats**, **album only** ("no heading yet"), **post only** ("not in album"). Text labels, not color alone. | The empty-but-matched state is real today (§3). |
| A4 | (implicit) the opening | For bound notes, show the opening as a `¶` row when a choice maps to `preamble`. | Beats shows `🪝 Intro` today and Outline drops it. The merged view must not lose it. |
| A5 | (implicit) the Beats cabinet | **Retire** the Beats cabinet on hosts with the new capability. Keep the `📇 N/M placed` pill and `gb` as the sheet entry points. | Otherwise the duplication stays. |
| A6 | "make the connection clearer from both ends" | Add render-time links on the album side (Album Card, Record Card, Track Card, §6.5). **No** stored back-pointer in the post, and no heading links baked into tracks. | `prose-albums-bind-one-authored-note` keeps the binding one-way. Heading anchors like `#3.2 Memory` break on every renumber. |
| A7 | (implicit) every mismatch is a problem | Mismatches are **info**, not attention. The header shows `⇄ Align N` without a warning hue, and `bob albums check` stays quiet about post-only headings. | Planning a section before writing it, and short-lived headings, are legitimate states. |

## 5. Options considered

### Where the merged order and the alignment are computed

| Option | Pros | Cons | Verdict |
| --- | --- | --- | --- |
| **A. Plugin join**: Outline rows from the prose snapshot, beats attached by heading words, album-only rows placed after their previous pre-order sibling | No bob change, ships fastest | Reimplements the matcher and placement in JS. The plugin layer's rule is "bob owns order, nesting, counts, and problems". The CLI would disagree with the card. | Viable stopgap only |
| **B. bob computes alignment in the album report** (`albums[].prose.outline[]`, `align`), and the plugin paints | One implementation shared by the card, `bob prose align`, and `bob prose cues`. Additive JSON under a new capability. ~0.29 s report, already refreshed on modify. | Needs a bob release (daily train). Album facts reflect *saved* text. | **Recommended** |
| C. bob adds album data to `bob prose format --stdin` (the live-buffer snapshot) | Freshest data | Adds about 0.1–0.2 s of album scanning to every save-time format. Couples the formatter to albums. | Rejected |

### How the post gets its inserted headings

| Option | Verdict |
| --- | --- |
| bob writes the file directly while the note is open | Rejected for the plugin path, because it races unsaved buffer text and format-on-save. Fine for the CLI `--write`. |
| **bob returns `edits`, and Bob Prose applies them to the buffer in one transaction**, through the same per-note request queue as format | **Recommended.** Same mechanism as format. Undoable with `u`. No save race. |
| The plugin inserts text with its own heuristics | Rejected: it duplicates placement logic. |

### Where the CLI lives

`bob prose align NOTE` rather than `bob albums align ALBUM`. It takes the note like
`bob prose cues NOTE`, and `bob prose` commands "read or rewrite prose notes"
(`sase/memory/cli_rules.md`: nest only under a noun with a stated membership rule). It
previews unless `--write`, like `bob prose adopt` and `bob prose snapshot`.

## 6. Recommended solution

### 6.1 The alignment model (bob-cli)

Extend the matcher in `prose_plan.rs`, keeping today's word-only matching and exceptions,
and add:

- **Post-only headings**: every heading no choice matched, with its level and line.
- **Structural drift** for matched pairs: a choice whose parent differs from the heading
  nesting gives a **reparent** row. A sibling order that differs from the post gives
  **move** rows (use a longest-increasing-subsequence pass so the fewest choices move).
- **Rename pairs**: within one parent, between the same two aligned neighbours, if there is
  exactly **one** album-only section and **one** post-only heading, treat them as a likely
  rename.
- **Insertion points** for album-only sections: right after the subtree of the previous
  pre-order sibling that the post has. With none, after the parent's heading, before its
  first child; at top level, after the opening. The level is the sibling's heading level,
  or the parent's plus one. Insert ancestors before descendants. A depth past H6 refuses
  that row.

Each difference becomes an item with a **default action** and its alternatives:

```mermaid
---
title: "What does Align do with each outline difference?"
accTitle: "Default resolution for each heading or section difference"
accDescr: "A section in both the post and the album follows the post's order and nesting; a lone renamed pair relabels the album section; a post-only heading adds an album section; an album-only section inserts an empty heading into the post, the one post write."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**In post and album?**`"}}
  Q3{{"`**Lone pair in a slot?**`"}}
  Q4{{"`**Which side has it?**`"}}
  MOVE["`**Album follows post**<br/>move or reparent if needed`"]
  RELABEL["`**Relabel album section**<br/>likely a rename`"]
  ADDSEC["`**Add album section**<br/>where the heading sits`"]
  ADDHEAD["`**Insert empty heading**<br/>the one post write`"]
  Q1 -->|yes| MOVE
  Q1 -->|no| Q3
  Q3 -->|yes| RELABEL
  Q3 -->|no| Q4
  Q4 -->|post only| ADDSEC
  Q4 -.->|"album only<br/>(proposed)"| ADDHEAD
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class Q1,Q3,Q4 decision
  class MOVE,RELABEL,ADDSEC outcome
  class ADDHEAD risk
  class ADDHEAD proposed
```

_Figure 1. Every default sends post facts to the album. The only write to the post is an
empty heading for a section the album planned and the post doesn't have yet._

| Item | Default | Alternatives |
| --- | --- | --- |
| In both, different parent or order | `choice.set parent` / `choice.move` (the preview warns that reparenting moves track pages) | Leave |
| Lone pair in one slot (likely rename) | `choice.set label` ← heading words (emoji kept), and drop any now-useless `prose.sections` exception | Treat as two: add the section and insert the heading |
| Post only | `choice.add` at the heading's place. Label from the heading, number stripped. Description from the section's `> [!summary]` callout if present, else explicit `null`. | Match to an album-only section in the same parent (relabel it); Leave |
| Album only | Insert `## <label words>` (emoji stripped) at the computed point, with an empty body | Match to a post-only heading; Map to the opening; Remove (only with 0 beats and no children); Leave |
| Word-equal but differently cased or punctuated | **Not an item.** It already matches. | — |

"Leave" isn't stored anywhere. A left row stays a quiet info state in the merged view. No
new album key is needed, so `decisions:card-editors-cover-authored-type-fields` isn't
triggered.

The model has two outputs:

1. **The report** (`bob albums list -f json`, new capability, e.g. `prose_align_v1`):
   `albums[].prose.outline[]` in post order. Each entry has `state`
   (`both|album_only|post_only|opening`), `section` (value or null), `heading`
   (`{text, line, level}` or null), and counts. Album-only entries sit at their computed
   insertion point. It also adds `albums[].prose.align: {count}`. `sections[]` stays as it
   is.
2. **The command** `bob prose align NOTE`:

```text
bob prose align NOTE              Preview each difference and what Align would do
bob prose align NOTE -w           Apply the defaults
bob prose align NOTE -w -s 3      Skip item 3 (repeatable)
bob prose align NOTE -w -u 2=leave   Use another action for item 2
bob prose align NOTE -f json      Items, album envelope, and post edits for clients
```

Flag spellings are illustrative; the plan should settle them under `cli_rules`: every long
option gets a short alias, options sorted, help with examples. `--stdin` is the internal
buffer channel Bob Prose already uses. JSON shape:

```json
{
  "note": "bread_post.md",
  "album": { "stem": "bread", "path": "bread.md", "expect": "sha256:…" },
  "items": [
    { "id": 1, "kind": "album_only", "section": "shaping", "beats": 1,
      "action": "add_heading", "alternatives": ["match", "opening", "leave"],
      "insert": { "line": 13, "text": "## Shaping" } },
    { "id": 2, "kind": "post_only", "heading": { "text": "2. The Oven", "line": 13, "level": 2 },
      "action": "add_section", "alternatives": ["match", "leave"] }
  ],
  "ops": [ { "op": "choice.add", "field": "section", "label": "The Oven", "description": null, "position": 3 } ],
  "edits": [ { "line": 13, "delete": 0, "insert": ["## Shaping", ""] } ]
}
```

`edits` uses the shape `bob prose format` already returns (`{line, delete, insert[]}`, checked
against `notes[].edits` from `bob prose format --stdin -f json`), so Bob Prose's existing
`articleApplyEditsToText` / `articleBuildChanges` path can apply it unchanged.

**Write order**: album first, as one guarded envelope (a refusal changes nothing), then post
edits. With `--write`, bob writes both files. With `--stdin` (the plugin), bob writes the
album and returns `edits` and `inverse_ops`. Bob Prose applies the edits only if the buffer
still equals the text it sent. Otherwise it re-asks, which is safe because heading
insertion is idempotent once the album side has landed. Bob Prose's next format-on-save
renumbers, and its existing `inbound` path fixes links to renumbered headings.

**Idempotence test**: `align → align` yields zero items, and the post's bytes differ only by
inserted heading lines. Add this as a proptest beside the existing alignment tests.

### 6.2 The merged Outline cabinet (bob-plugins)

On a bound note with `prose_align_v1`, the Outline fold paints from `prose.outline[]`. Each
row looks up its prose measures (`≈ words`, `to write`, section summary) in the Bob Prose
snapshot **by heading words**, the way `beatsHeadingWords` already does. The beats under a
section reuse `beatsBuildSection` and the row actions, overlay, undo, and refusal handling
from `241tm`/`241tn`. An unbound note paints exactly as today.

The pilot today (everything aligned):

```text
▾ Outline · 14 sections · 5 of 71 placed      📇 SASE Blog Zettel ↗            1
   ¶   🪝 Intro · opening                       ≈ 210 words        0/2 ▸
   1.  What is SASE?                            to write           0/10 ▸
   2.  How I use SASE                           to write           0/9 ▸
   3.  SASE's Abstractions                      to write           no beats
       3.1 Prompt language (macros)             to write           0/5 ▸
       …
   5.  What's left for Software Engineers?      ≈ 600 words        ✓ 3/3
   6.  Conclusion                               ≈ 230 words        ✓ 2/2
   Parked · 🌱 2 seeds · ✂️ 3 cut
```

The scratch-vault case (one of each mismatch):

```text
▾ Outline · 2 sections · 0 of 1 placed        📇 Bread ↗     ⇄ Align 2          1
   ¶   Intro · opening                          ≈ 10 words         no beats
   1.  Mixing                                   ≈ 10 words         no beats
   ◌   ✋ Shaping · no heading yet                                  0/1 ▸
   2.  The Oven · not in album                  ≈ 10 words         —
```

- **States in words**: "no heading yet" (italic, `◌` ghost gutter), "not in album" (dim),
  "no beats", and `placed/active`. Color only reinforces them.
- **Rows**: the title jumps to its heading (album-only rows jump to where the heading would
  go). The count or chevron opens that section's beats. Opening the cabinet expands only
  the caret's section, as Beats does today.
- **Strips**: "Needs a fix" (beat attention) at the top when present. Parked, unsectioned,
  and the Undo notice at the bottom. Outline findings stay last.
- **Closed header**: `Outline · 14 sections · 5 of 71 placed`, so it still says what it
  holds.

### 6.3 The album link (requirement 2)

Put a real `<a class="internal-link" data-href="<album path>">📇 <album title></a>` in the
header **trail**, right after the toggle, so it sits next to the title without being inside
the button. It's visible whether the cabinet is open or closed. Jump-to-link picks it up
(`a` selector), click and Ctrl/Cmd-click follow the existing `propertyCardCabinetBindBodyLinks`
pattern, and hover uses the existing page-preview helper. The e2e should confirm the Ctrl+L
hint in Live Preview, the same way Outline rows are already covered.

### 6.4 The Align button, `gB`, and the sheet (requirement 1)

- **Entry points**: the header's `⇄ Align N` button (shown when N > 0, Tab-reachable),
  `gB` (`exmap bob_align obcommand bob-ledger-tools:align-prose`; `nnoremap gB :bob_align<CR>`)
  from the post, its album, or any of its records (the same resolution as `gb`), the
  palette, and Command Mode.
- **Nothing to align**: `gB` shows a toast, "Outline and album agree ✓", and no sheet.
- **Something to align**: a keyboard-first sheet lists the items with their defaults
  already chosen. **Enter applies everything.** The common case is `g` `B` `Enter`, three
  keys.
- **Sheet keys**: `j`/`k` move, Space skips or unskips a row, Tab cycles the row's
  alternatives, `m` opens the match picker, `u` undoes the last apply (album
  `inverse_ops` plus reverting the buffer transaction while the buffer is unchanged),
  `?` lists keys, and Esc, `q`, or Ctrl+[ close. Reparent rows carry a ⚠ explaining that
  track pages move.
- **Effect**: the album updates first, then the inserted headings appear in the buffer as
  one undoable edit. Bob Prose's next format numbers them, and the merged rows settle on
  the next report.

### 6.5 Making the connection clear from both ends

Prose side: the header album link (§6.3), the pill tooltip (which already names the album),
and in an expanded section a quiet `track ↗` link to `<album>/tracks/section/<value>.md`
(that section's beats as one chapter page).

Album side, all at render time with no stored bytes:

1. **Album Card**: a `feeds ✎ Why I built SASE ↗ · 5/71 placed` line on the card itself.
   Today the link sits only in the Schema cabinet's Prose row.
2. **Record Card**: a `§ 3.2 Memory ↗` chip beside the existing `in ⚓ host` chip. It jumps
   to that heading in the post (from the plan's heading line), or to "no heading yet" for
   album-only sections.
3. **Track Card** (section tracks): `In the post: § 3.2 Memory ↗`.
4. **CLI**: on a bound note, `bob prose outline NOTE` gains the beats column and a
   `fed by <album>` line, mirroring the merged cabinet.

Don't add a back-pointer to the post's frontmatter (the binding is deliberately one-way),
and don't put heading links into stored tracks (they break on every renumber).

### 6.6 Memory changes (need Bryan's yes, through `/sase_memory_write`)

- **New decision**, e.g. `decisions:album-heading-alignment-is-explicit-and-post-led`:
  "Album section choices and the bound post's headings are reconciled only by an explicit,
  previewed Align gesture. The post leads on words, order, and nesting. Bob writes into the
  bound note only to insert an empty heading for a section the album has and the post
  lacks, on a row Bryan applies. It never renames, moves, or removes an authored heading."
  It records that it **partly supersedes** `prose-albums-bind-one-authored-note` (the
  "zero bytes" clause). Rejected alternatives: generated headings, auto-align on save, and
  choices derived from headings.
- **Glossary**: `cabinet` and `prose-card` (Beats merges into Outline; the album link; Align),
  `prose-album` ("Bob never writes the bound note" gets qualified), and `prose-note`
  ("never adds structure" gets qualified).
- **Outdated reference**: `^ref-prose-album-headings` ("Yes, you type them") becomes
  partly outdated once Align ships. Worth a note on that task.

### 6.7 Phasing

| Phase | Repo | Delivers | Size |
| --- | --- | --- | --- |
| 1 | bob-cli | Alignment model, `prose.outline[]`/`align` in the report (`prose_align_v1`), `bob prose align`, merged human output in `bob prose cues`/`outline`, docs (`records.md` "Heading alignment", `prose.md`), proptests | M |
| 2 | bob-plugins | Merged Outline (retire Beats on capable hosts, fall back otherwise), header album link, `⇄ Align` button and sheet, `gB` + vimrc + palette + Command Mode, buffer edits through Bob Prose's queue, e2e in the `obsidian-beats-e2e.cjs` style (update its "post bytes never change" assertion to "change only by applied inserts") | M–L |
| 3 (optional) | plugins (+ CLI line) | Album Card `feeds` line, Record Card `§` chip, Track Card post link | S |
| — | memory | Decision record and glossary updates (§6.6) | S |

Phase 1 must land on every host before the plugin relies on the capability
(`decisions:bob-cli-releases-ride-a-daily-train`). The capability gate keeps older hosts on
today's two cabinets.

## 7. Open questions, with my defaults

1. **May Align ever rename a heading in the post?** Default **no** in v1. The alternative
   for a rename pair is "treat as two", not "rewrite the heading". Bryan edits the heading
   himself and the row matches.
2. **May Align reorder sections in the post** when the album order differs? **No.** Album
   order follows the post. Moving prose blocks is a writing decision.
3. **Should `bob albums check` report post-only headings?** **No.** Keep check quiet. The
   merged view and `bob prose align` show them.
4. **Descriptions and emoji for sections added from headings**: use the heading's
   `> [!summary]` callout as the description, else `null`. No emoji. Bryan can add one in
   the Schema editor.
5. **Should the inserted heading carry the choice description as a `> [!summary]`
   callout?** Default off. Those are the album's words; Bryan can opt in later if he wants
   both sides of that pair.
6. **Should Beats survive as a setting?** No. The `📇` pill and `gb` keep the full sheet one
   keystroke away.

## Sources

- Task and screenshot: `~/bob/bob.md:40-48`; `~/bob/img/20261214_184110.png`.
- `ref/chat/prose_album_headings` source (2026-12-14), "Why it works this way".
- Decisions read in full: `prose-albums-bind-one-authored-note`,
  `placement-facts-live-on-the-record`, `cabinets-absorb-catalogs-at-render-time`,
  `album-tracks-are-stored-projections`, `prose-notes-are-owned-prose`,
  `album-subtracks-nest-by-choice-parent`, `card-editors-cover-authored-type-fields`,
  `prose-snapshots-are-archive-first`. Roster scanned for the rest.
- Glossary: `cabinet`, `prose-card`, `prose-album`, `prose-note`, `property-card`,
  `record-note`, `album-note`.
- `plan:202612/prose_albums.md` ("What changes from the task as written", "Heading
  alignment (read-only)", "Follow-ups: `bob prose scaffold`").
- `research:202612/zettel_albums/zettel_albums__final.md` (point 4, "Prose-side behavior",
  evidence table).
- bob-cli `2f5437d2f`: `src/native/albums/prose_plan.rs` (`match_sections`),
  `src/native/prose/post_outline.rs`, `docs/records.md` ("Prose albums", "Heading
  alignment", "The `prose` object", album op table), `sase/memory/cli_rules.md`.
- bob-plugins `22e43ec8`: `bob-ledger-tools/src/249p-plugin-prose-note-card-outline.js`,
  `241tn-plugin-cabinet-beats.js`, `241tm-plugin-beats-rows.js`, `241tl-plugin-beats-model.js`,
  `240wk-plugin-cabinet-chrome.js`, `240wa-plugin-cabinet-model.js`,
  `241m-plugin-album-data-service.js`, `bob-articles/src/030-plugin.js`; docs
  `prose-card.md`, `beats-sheet.md`, `albums.md` ("Prose binding"), `record-card.md`.
- Vault: `~/bob/obsidian_vimrc.md:96-102`; `.obsidian/plugins/mrj-jump-to-link` 0.6.2.
- Live measurements on 2026-12-14: `bob prose cues sase_blog_contents -f json`,
  `bob prose outline sase_blog_contents -f json`, and command timings. A throwaway vault
  under `/tmp` for the album-only and post-only behavior.
