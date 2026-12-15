# Merge beats into the Outline cabinet, and align the album to the post

- **Researcher:** grk
- **Date:** 2026-12-14
- **Swarm suffix:** `__grk`
- **Question:** How should Bob implement `^merge-beats-outline` so it is keyboard-first and honest about match state? Is the task a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `bob#^merge-beats-outline` and screenshot `img/20261214_184110.png`; sibling task `bob#^ref-prose-album-headings`; live notes `sase_blog_contents.md` and `sase_blog_zettel.md`; glossary Cabinet, Prose Album, Prose Card, Prose Note, Album Note, Album Track, Property Card, Command Mode; decisions `prose-albums-bind-one-authored-note`, `placement-facts-live-on-the-record`, `cabinets-absorb-catalogs-at-render-time`, `prose-notes-are-owned-prose`, `album-tracks-are-stored-projections`, `album-subtracks-nest-by-choice-parent`, `album-choices-carry-descriptions`, `album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`; `docs/records.md` (Prose albums, Heading alignment, The `prose` object); `docs/prose.md` (Beats from an album); `docs/reference/plugins/prose-card.md`, `beats-sheet.md`, `cabinets.md`, `albums.md`; bob-cli `src/native/albums/prose_plan.rs`, `prose_report.rs`, `update/protocol.rs`; bob-plugins Beats cabinet, Outline fold, Schema Prose row, Jump to link; vault `obsidian_vimrc.md`; prior research `research:202612/prose_album_headings/prose_album_headings.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Two cabinets versus one Outline | 548.719 × 622 px | 100.0% |
| Where the heading sync may write | 657.056 × 538 px | 99.4% |

## Bottom line

**The goal is right. Two of the three requirements need a sharper grain.** Keep one Outline cabinet on a bound prose note, show match state on every row, and add a one-gesture align that writes the **album**. Keep typing headings in the post. Keep working individual beats in the Beats sheet (`gb`).

Live `sase_blog_contents` already has 14 headings that match 14 album section choices, plus a preamble Intro with no heading. The Beats cabinet and the Outline cabinet currently paint that same tree twice: placed counts in one, word counts in the other. Merging the cabinets is the product fix. Generating headings into the post, or creating one beat record per heading, would fight accepted decisions and the 71-beat album.

**Recommended solution in one paragraph:** Retire the Beats cabinet on the Prose Card. Paint a union Outline whose rows are post headings plus album section choices, each marked both / post-only / album-only, with word counts and `placed/active`. Put an `a.internal-link` to the album in the Outline header trail so Ctrl+L can jump it. Add `bob prose align NOTE` (dry-run default, `-w` writes) that emits a guarded `bob albums update` envelope of `choice.add` / `prose.set` heading maps. Bind that command to a Sync header action and `gB`, preview-then-Enter, same shape as `gs`. Never write the bound note. Never mint a beat per heading. Report extra headings in the `prose` object so the three-way mark is possible.

## The task is a good idea

The task in `~/bob/bob.md`:

> Merge beats into outline cabinet!
>
> - Add a button to this cabinet, a corresponding keymap (`gB`?), and a corresponding CLI command that syncs/matches the section headers in the prose note with records in the album!
> - Add link to album note next to "Outline” cabinet title!
> - It should be clear which sections have a corresponding record note, which have a corresponding section in the prose note, and which have both.

The screenshot on the task shows why. On `sase_blog_contents`, cabinet **Beats** lists Intro plus the numbered sections with `0/10`, `3/3`, parked seeds and cuts. Cabinet **Outline** lists the same numbered titles with `to write` or `≈ 600 words`. Bryan has to merge those two lists in his head.

That duplication is accidental. The Prose Card glossary already says Beats sits above Outline, closed by default, and Outline lists every section in place. Both trees come from the same story: the album's section-field outline matched against the post's headings (`docs/records.md` "Heading alignment"; `src/native/albums/prose_plan.rs` `match_sections`).

The second subtask is also right. The album already points at the post (`prose.note: "[[sase_blog_contents]]"`). The Schema cabinet's Prose row already links the other way (`241yo-plugin-album-schema-prose.js` paints `a.internal-link` with `data-href` set to the note). The post's Outline header has no reverse link, so the bound pair is obvious from the album and quiet from the manuscript.

The "incredibly easy, keyboard-only, few keypresses" bar matches how this card already works: `gb` opens the Beats sheet, `gs` opens Snapshot, `-` / `--` walk cabinets, Ctrl+L hints every visible `<a>`.

## Live measurements (2026-12-14)

`bob prose outline sase_blog_contents` and `bob albums list -f json` on the bound album:

| Fact | Value |
| --- | --- |
| Post words / sections / TODO leaves | 1120 / 14 / 12 |
| Album section choices | 15 (Intro preamble + 14 numbered) |
| Heading match | 14 `matched`, Intro `preamble`, 0 `missing` |
| Active beats / placed | 71 / 5 |
| Parked | 2 seed, 3 cut, 0 later |
| `attention` | empty |
| Extra headings in the `prose` object | none reported (the contract has no field for them) |

Every numbered heading currently matches a section choice by words (`🧱 What is SASE?` matches `## 1. What is SASE?`; `🔁 Turn, Session, Clan, Tribe, Tab` matches `### 3.3 Turn < Session < Clan < Tribe < Tab`). The cabinets look the same because, today, they *are* the same outline with different numbers on the right.

The pain to design for is **drift**, plus the wasted stack space of two cabinets when they agree.

## Critique of the written plan

### 1. "Sync section headers with records" names the wrong unit

The album holds **section choices** (15) and **beat records** (71+parked). Headings correspond to choices. Records live *under* a choice (`section: macros`, never a path). A 1:1 heading-to-record sync would invent 14 new zettels for a post that already has 71 beats, and would still miss folds.

The notes on the task ("corresponding record note" vs "corresponding section in the prose note" vs "both") read as a three-way **section** match:

| Row | Post heading | Album section choice |
| --- | --- | --- |
| Both | yes | yes |
| Post-only | yes | no |
| Album-only | no | yes (including `preamble`) |

That is the mark the Outline needs. "Record note" here is the album-side section (and, in the header, the album note itself). Individual beats stay a nested fact: `placed/active` on the row, full list in the Beats sheet.

### 2. A sync that writes the post reopens a closed decision

`decisions:prose-albums-bind-one-authored-note`: Bob reads the note to match section choices with headings, and **writes zero bytes into it**. Heading drift is reported, not fixed. Generated headings were considered and rejected because this post's titles had already outgrown the labels.

Same ruling, same day, in `research:202612/prose_album_headings/prose_album_headings.md`: you type the heading; Bob numbers it; adding a section to the album leaves the post byte-for-byte unchanged.

`decisions:prose-notes-are-owned-prose` already forbids in-place structure changes except explicit extract/inline.

If "syncs/matches the section headers in the prose note with records in the album" means inserting `##` lines into `sase_blog_contents`, the task asks to reopen those two records. The cheaper, already-accepted direction is the reverse: the post's headings are authority for *which sections exist*; the album grows to follow them.

![Today each source paints its own cabinet; the proposal feeds both sources into Outline](merge_beats_into_outline__grk_assets/two_cabinets_vs_one.png)

*Figure 1. Today the post feeds Outline and the album feeds Beats. After the merge, both sources paint one Outline cabinet; Beats as a cabinet goes away. Source: `two_cabinets_vs_one.mmd`, mermaid-cli 12.0.0 (SVG 548.719 × 622 px, fit 100%).*

![A sync that writes the bound post is refused; matching one beat per heading is refused; writing album section choices is accepted](merge_beats_into_outline__grk_assets/where_sync_writes.png)

*Figure 2. The heading sync writes album choices and heading maps. Source: `where_sync_writes.mmd`, mermaid-cli 12.0.0 (SVG 657.056 × 538 px, fit 99.4%).*

### 3. Extra headings are invisible today

`docs/records.md` "Heading alignment":

> Extra headings are never reported.

`match_sections` walks album choices and looks them up in a `heading_words` map. It never walks leftover headings. Findings cover `album_prose_heading_missing` and `album_prose_heading_duplicate` only (`prose_report.rs`). The three-way mark the task wants is impossible until extra headings become data.

That is a justified contract addition, not a plugin-only trick.

### 4. Dumping 71 beats into Outline would make the card huge

Beats already nests anchors and folds, opens only the caret's section, and offers place / later / cut on the row. Outline lists every heading with no inner scroll. Pasting the Beats body into Outline would grow the card by tens of rows whenever the cabinet is open.

The screenshot's Beats body is already mostly a **section** list (`0/10`, `0/9`, …), with parked counts at the bottom. That is the grain that belongs in Outline. The Beats sheet (`gb`) is the work surface for one beat.

### 5. `bob albums update` cannot be the user-facing command

The catalog excludes `albums update` from Command Mode because it is a JSON envelope owned by the Schema Card (`src/native/catalog/table.rs`). A keymap and a cabinet button need a named, previewable command, the way `bob prose cues` and `bob prose snapshot` already are.

The writer can still *be* `albums update`. The user-facing verb should be `bob prose align NOTE`.

### 6. `gB` is a good keymap

Vault `obsidian_vimrc.md` already maps `gb` (Beats sheet), `gs` (Snapshot), `gy` (copy chip), `g:`. `gB` is free. Capital B sits next to `gb` the way a write-y sibling should: `gb` works beats, `gB` aligns the outline those beats hang from. Keep `gb`.

## Justified requirement adjustments

These change the task's wording. Each is named so a later plan can accept or reject it.

1. **Sync writes the album.** Original: "syncs/matches the section headers in the prose note with records in the album." Adjusted: the command updates section choices and `prose.sections` maps on the bound album. The post's bytes stay untouched, including after `-w`.
2. **Match grain is section choices.** Original: "records in the album." Adjusted: a heading matches a section-field choice (and, for the opening, `preamble`). Beat records are counted on the row (`placed/active`) and edited in the Beats sheet.
3. **Do not create a beat per heading.** Align may add a *choice*. Minting an anchor/seed record is a later, explicit gesture (`c` in the sheet, or capture).
4. **Report extra headings.** Original notes want post-only rows. Adjusted requirement on bob-cli: the `prose` object grows an `unmatched_headings[]` (line, text, depth), and `bob albums check` gains `album_prose_heading_extra` at info severity. Additive under `prose_albums_v1` / `schema_version: 1`.
5. **Keep beats in the sheet.** Original: "merge beats into outline cabinet." Adjusted: merge the *section* view and retire the Beats cabinet. Nested beat rows, place/later/cut, and Undo stay on `gb`. Optional expand-in-place is a follow-up.
6. **Preview, then one confirm.** Original: "very few keypresses." Adjusted: `gB` / Sync opens an Align sheet. Enter writes. Esc / `q` / Ctrl+`[` closes. Zero-diff still opens the sheet and says the outline already matches, so the key is never dead.
7. **Do not delete populated sections.** Align adds missing choices and can set heading exceptions. Removing a choice that still has records stays a Schema Card / `choice.remove` job, which already refuses `choice_has_children` and usage.
8. **Preamble is an Outline row.** Original Outline starts at heading 1. Adjusted: when bound, Intro/`preamble` appears first as album-only (or both, if mapped), so the two trees stop disagreeing on the opening.
9. **Default choice description.** `decisions:album-choices-carry-descriptions` requires a sentence or explicit null on `choice.add`. Align writes one sentence from the heading ("Beats that belong in this section of the bound post.") so the gesture stays one confirm.
10. **Parent from heading depth.** New choices nest with `choice.add.parent` inferred from the previous heading's matched section and the new heading's depth, matching `decisions:album-subtracks-nest-by-choice-parent`. Sibling order follows the post. Align does not reparent or reorder *existing* choices in v1 (`decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`).

## Recommended solution

### A. One Outline cabinet on a bound prose note

When `prose_albums_v1` reports a ready binding for this note:

- Stop mounting the Beats cabinet (`rank: 47`). Outline (`rank: 60`) stays rung `1`. Snapshots, if present, stay above it. Unbound prose notes keep today's Outline and no Beats.
- Header summary, closed or open: `5 of 71 placed · 12 to write`, plus `⚠ N to match` when any row is post-only or album-only. Problems still never auto-open the cabinet (`docs/reference/plugins/cabinets.md`).
- Header trail extras, in order: album `a.internal-link` (title of the album, `data-href` the album path), **Sync** (opens Align), **Open sheet** (existing Beats sheet). Clicks on the trail must not toggle the drawer (`240wk-plugin-cabinet-chrome.js` already keeps actions off the fold button).
- Body rows: the union of Bob Prose's outline snapshot and the album plan, in post order, with preamble first when present.

| Mark | Meaning | Right-hand meta |
| --- | --- | --- |
| Both (plain / ✓ when placed==active) | heading words match a choice | `≈ words` or `to write`, then `placed/active` |
| Post-only (e.g. `＋`) | heading with no choice | `to write` / words; Sync will add a choice |
| Album-only (e.g. `○`) | choice with no heading, or preamble | `placed/active`; map or type a heading |

Jump: a both or post-only row stays `<a role="link">` without `href` / `internal-link`, same as today's Outline rows, so Ctrl+L hints an in-note jump (`249p-plugin-prose-note-card-outline.js`). An album-only row with no heading is not a jump. Parked counts stay a footer line.

Keep the measure-row `📇 5/71 placed` pill. It already names the album in the tooltip and opens the sheet. Its job is progress; the header link's job is navigation.

Painting still reads cached `api.prose` and the album report. It still never spawns bob (`glossary:prose-card`, `decisions:cabinets-absorb-catalogs-at-render-time`).

### B. Album link that Ctrl+L can hit

Ctrl+L is `mrj-jump-to-link:activate-jump-to-link` (`~/bob/.obsidian/hotkeys.json`). In preview it queries `a, .metadata-link-inner` inside `div.markdown-preview-view` and treats `internal-link` plus `data-href` as a vault jump (`mrj-jump-to-link/main.js`).

Copy the Schema Prose-row pattern: `class="internal-link"`, `href` and `data-href` set to `sase_blog_zettel.md`, visible text the album title. Put it in the **closed** header so the link is hintable without opening Outline.

Verify in Live Preview and Reading view. Outline jump rows already prove card `<a>` nodes are in the scan; this link is the same card, with `internal-link` so the hint opens the album rather than scrolling the post.

Other honest connections, worth doing in the same change because they are cheap:

- Outline summary can include the album title as that link, so a closed cabinet still reads `Outline · 5 of 71 placed · 📇 SASE Blog Zettel`.
- The 📇 pill stays a button to the sheet.
- The album Schema Prose row already links here; leave it.

### C. `bob prose align NOTE`

A first-class `bob prose` subcommand, catalog-visible, Command Mode included.

| Flag | Role |
| --- | --- |
| (default) | Print the plan: adds, maps, leftovers. Exit 0 when already aligned or when a preview printed. |
| `-w, --write` | Apply one guarded `albums update` envelope. Confirm in Command Mode like other writers. |
| `-f, --format` | `human` (default) or `json`. |
| `-b, --bob-dir` | Vault root. |
| `-s, --section` | Optional, same identities as `bob prose cues -s`, to align one branch. |

Planner inputs: bound album declaration, section-field `ChoiceOutline`, post `PostOutline` (already used by `plan_album`). Planner outputs existing ops only:

- `choice.add` on the section field: label = de-numbered heading text, `parent` from depth, `position` among new siblings, `description` the default sentence.
- `prose.set` with the same `note` and an updated `sections` map when the user (or a unique words match against an exception) maps a missing choice to `preamble` or to heading words.
- Inverse ops from the existing writer, so Align-sheet Undo is free.

v1 does not: write the post, add records, remove choices, reparent existing choices, reorder existing choices, or invent emoji.

Gate the plugin button on a new capability `prose_align_v1`. The extra-heading field can ride along on the existing `prose` object without a schema_version bump (`docs/reference/json-outputs.md`: the contract grows).

Help lives under `docs/prose.md` next to `cues`, with a cross-link from `docs/records.md` "Heading alignment". `just docs-gen` owns the CLI page. Plugin docs: `prose-card.md`, `cabinets.md`, `beats-sheet.md`. Glossary Cabinet / Prose Card need a later memory decision in the implementing plan.

### D. Align sheet (`gB`) and the Sync button

Mirror Snapshot (`gs`) and the Schema bind stage, not a new editor family.

- Resolve the album from the active prose note, else from the active record's album, else from the album note, same as `gb`.
- Rows: post-only (will add), album-only (Leave unmatched / opening / pick a heading — reuse `schemaProseHeadingOptions` in `241yo-plugin-album-schema-prose.js`), already matched (dim).
- Footer: `Add N sections · map M` then Enter. Dry-run first; the sheet shows bob's op list the way Schema bind already shows "what bob will add."
- After write: refresh the album report, keep the post fingerprint unchanged (the existing Beats e2e already asserts byte preservation of the bound note; extend it).

Vimrc:

```vim
exmap bob_prose_align obcommand bob-ledger-tools:align-prose-outline
nnoremap gB :bob_prose_align<CR>
```

Palette / Command Mode: **Align outline**. Command chip `run: bob prose align NOTE -w` stays valid for notes that want a visible button in the body; the cabinet button is the default.

### E. What this answers on the sibling task

`bob#^ref-prose-album-headings` asks whether section headings in a prose album's note are typed or generated. Align is the missing half of that answer: you still type the heading; `gB` then creates the album choice. Capture still should not invent a heading (`research:202612/prose_album_headings` already documents that `@post#Cooling` with no Cooling heading files at the top). A later tale can warn on that capture path; it is out of this task.

### F. Suggested implementation split

One epic, two repos, three phases:

1. **bob-cli, small.** `unmatched_headings` + `album_prose_heading_extra`; pure align planner; `bob prose align` dry-run and `-w`; tests around `match_sections`, extra headings, parent inference, and "post bytes unchanged."
2. **bob-plugins, medium.** Retire Beats cabinet when bound; union Outline; header link + Sync + Open sheet; Align sheet; `gB`; Ctrl+L proof in LP and Reading; unit tests next to `test-ledger-tools-album-schema-prose.cjs` and the Beats e2e.
3. **Docs / glossary.** Reference pages and the Cabinet / Prose Card glossary. Memory edits wait on the implementing plan's memory decisions.

Release train: no `Cargo.toml` version bump. Mark a JSON contract break with `!` only if a client would have to reject unknown keys — extra headings are additive, so keep `schema_version: 1`.

## Alternatives considered

| Approach | Why it loses |
| --- | --- |
| Generate headings from choices | Reopens `prose-albums-bind-one-authored-note`. This post's labels already include emoji and shorter words than the headings. |
| Keep both cabinets, add match marks only | Still two copies of one tree. The screenshot is the bug. |
| Merge by nesting all beats in Outline | 71 rows on an open cabinet. The sheet already does this job. |
| `bob albums update` as the keymap target | Excluded from Command Mode; JSON envelope is not "few keypresses." |
| Silent `-w` on cabinet open | Too easy to add choices while reading. Snapshot and bind both preview. |
| New `zettel_album` species | Already rejected when prose albums shipped. This task is UI on that binding. |
| Track Card Outline as the model | Track Outline is a stored projection of records (`decisions:album-tracks-are-stored-projections`). Prose Outline is the author-owned heading list. Share chrome, not the body contract. |

## Risks

- **Ctrl+L in Live Preview.** Jump to link's preview path scans `a` tags; LP widgets may sit on a different path. Outline rows are the canary. If header links are missed, put a duplicate `internal-link` on the first Outline body row as well, still in the trail when closed.
- **Choice keys vs labels.** A heading "What's left for Software Engineers?" already maps to key `whats_left_for_software_engineers`. New keys must go through `normalize_stem` and the path-safe track-key check, or `choice.add` will refuse.
- **Bind locks.** Align adds choices on the locked section field. Adding is allowed today; removing is not. Stay on add/map.
- **Cabinet rung churn.** Removing Beats changes `--` memory for this card. Outline stays `1`, which is the remembered rung people already use to open the outline.

## Tests that would prove it

- CLI: extra heading in the post appears in JSON and check; align dry-run proposes `choice.add` with the right parent; `-w` leaves the post hash identical; a second align is a no-op.
- Plugin: bound card mounts Outline and not Beats; unbound card unchanged; header contains `a.internal-link[data-href='sase_blog_zettel.md']`; `gB` then Esc writes nothing; `gB` then Enter matches the CLI envelope.
- e2e: extend `scripts/obsidian-beats-e2e.cjs` with an extra heading, run align, assert the new choice and unchanged post bytes.

## Sources

- Vault: `bob.md` `^merge-beats-outline`, `img/20261214_184110.png`, `sase_blog_zettel.md` `prose:` block, `obsidian_vimrc.md`, `.obsidian/hotkeys.json`, `mrj-jump-to-link`.
- Decisions: `prose-albums-bind-one-authored-note`, `placement-facts-live-on-the-record`, `cabinets-absorb-catalogs-at-render-time`, `prose-notes-are-owned-prose`, `album-tracks-are-stored-projections`, `album-subtracks-nest-by-choice-parent`, `album-choices-carry-descriptions`, `album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`.
- Docs: `docs/records.md` (Prose albums, Heading alignment, The `prose` object), `docs/prose.md`, `docs/reference/plugins/{prose-card,beats-sheet,cabinets,albums}.md`, `docs/reference/cli/albums.md`, `docs/reference/json-outputs.md`.
- Code: `src/native/albums/prose_plan.rs` (`match_sections`), `prose_report.rs`, `update/protocol.rs` (`ChoiceAdd`, `ProseSet`), `src/native/prose/sections.rs` (`heading_words`), `src/native/catalog/table.rs` (excluded `albums update`); bob-plugins `241tn-plugin-cabinet-beats.js`, `249p-plugin-prose-note-card-outline.js`, `240wk-plugin-cabinet-chrome.js`, `240wa-plugin-cabinet-model.js`, `241yo-plugin-album-schema-prose.js`.
- Prior research: `research:202612/prose_album_headings/prose_album_headings.md`.
- Live CLI: `bob prose outline sase_blog_contents`, `bob prose cues sase_blog_contents`, `bob albums list -f json`.
