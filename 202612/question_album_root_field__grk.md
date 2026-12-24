# Question records should store the task's root parent

**Verdict.** Do this. Drop the question album's `topic` choices, and file each answer under the task's root parent. Keep `podcasts` and `quotes` on their `area` field. The root-album rule has to grow a second identity kind, `values: root`, because a vault-root album today is legal only when it has a required scalar `area` field.

This is a good idea. The topic list is a hand-kept copy of the note tree, which is the design root albums already refused, and it is the cost `decisions:questions-file-before-done` named on the day question tasks shipped. The part to adjust is the claim that a topic is almost always that root parent. In the four records filed so far, one matches.

## What Bryan asked for

Bead `bob-cli-15o`, vault task `bob.md#^q-area-to-root` (created 2026-12-23, depends on done `bob-cli-13r`):

1. Remove the question album's `topic` field.
2. Replace that album's `area` field with `root`.
3. When a question task is filed on close, set `root` from the root area or project note of that task.

The note on the task says this will require changes to how root albums work. The goal is to close an agent-answered question without picking or creating a topic first.

Agents still must not file or close. That rule stays.

## What the vault does today

`question` is one of three root albums (`parent: "[[root]]"`). The others are `podcasts` (15 records) and `quotes` (37). `bob albums list` on 2026-12-24 reports 10 albums and 359 records.

A root album is legal only with a required, scalar, no-default field keyed `area` and kind `values: area`. The check is `album_root_needs_area`. The same kind on any other album is `album_area_needs_root`. Removing that field, making it optional, or making it a list is `root_album_area_locked`. An omitted `walk_by` groups by `area`. Area Cards paint `🌳 ROOT` slices from `slices[]` at render time. This is `decisions:root-albums-hang-from-vault-root`.

The question album adds a required choices field, `topic`, with `always_sets: [area]`, and an authored `walk_by: topic`. Each choice carries a `rules.set.area` link. Filing (`bob questions file`, capture `topic::`, the Obsidian Answer Card, and the Mac close draft) requires a topic. A new topic needs one sentence and is refused when the task sits in an inbox (`no_new_topic`). The topic's rule writes `area`. The four live choices all set `[[dev]]`:

| Topic | Records | What the description says |
| --- | ---: | --- |
| `bob` | 2 | Bob itself: bob-cli, plugins, Mac Capture, the vault |
| `fleet` | 1 | Machines (mac, apollo, athena) |
| `paperclip` | 1 | Paperclip interview prep |
| `sase` | 0 | SASE agents, macros, plans, memory |

`ask` and `answer` are ordinary text. Filing still requires an answer even though `answer` is optional in the schema. That split can stay.

Close still means: the answer bullet must already link a record in `questions.album`. Cancel, merge, and duplicate file nothing. `decisions:questions-file-before-done` says the cost of that rule is "every question needs a topic to close," and that the topic is the first thing to drop if the records are not earning their keep.

## The four records do not support "topic equals root parent"

Root parent is the first root note on the task's home walk, honoring `[root::]` when it is present. A root note is any area (inboxes included) or a project that reports for itself: `root: true`, a top-level project, or an orphan project. Leaf projects are not root notes. Stats already exposes this as `root_parent` on `Home` in `src/native/pomodoro_homes/resolve.rs`.

| Record | Topic | Linked task | Root parent of that task |
| --- | --- | --- | --- |
| Gateway on the MacBook | `bob` | `sase_bob.md#^q-sase-gateway-on-mac` | `sase_bob` (top-level project under `dev`) |
| Canceling a Gmail task | `bob` | `bob.md#^q-gmail-task-cancel-archive` | `bob` |
| Athena root disk | `fleet` | `dev.md#^disk-athena-failure-predict` | `dev` (the area) |
| Legends | `paperclip` | No task link in the record's lists or outlinks | None. Current `area` is `[[dev]]` |

One of the four matches. The other three use the topic as a subject label:

- The gateway question is about Bob and was filed from `sase_bob`, a sibling of `bob` and of `sase`. Both `sase.md` and `sase_bob.md` are top-level projects under `dev`. `sase_blog` is `root: true` under `sase`, so a question that lived there would report as `sase_blog`, not as `sase`.
- `fleet` and `paperclip` are not notes. There is nothing for a `root` wikilink to point at if the goal is to preserve those labels.
- The unused `sase` choice was created ahead of the questions. The two open questions, both answered and neither filed, both live in `sase_bob.md` (`^critique-sase-recipes`, `^q-question-task-edits`). A mechanical root parent files them under `[[sase_bob]]`, not under the `sase` topic.

`bob questions check` reports no problems. All four records slice to `dev` today, because every topic sets `[[dev]]`. After a root-parent migration they still slice to `dev`. The walk groups change, from `paperclip` / `bob` / `fleet` to `bob` / `sase_bob` / `dev`.

That sample is one day old. It is enough to stop treating the equivalence as a fact, and not enough to reject the change. The friction Bryan named is already the live one: two answered questions cannot close until someone picks or invents a topic.

## Critique

The change is the right product move.

A topic choice with `always_sets: [area]` is a second copy of "where this belongs." Root albums exist so a cross-area collection does not keep the area tree as a choices field (`decisions:root-albums-hang-from-vault-root`, rejected alternative "a hand-kept copy of the area tree"). The question album then grew a four-entry copy of projects and subjects, each hard-wired to `dev`. Closing requires the user to maintain that copy. Agents are forbidden to pick the topic, so an agent-answered question always stops on Bryan for a classification step that the note tree already made.

Replacing that copy with the task's root parent makes the close match the way time is already grouped. The Answer Card can be: the answer is filled in, Enter files. That is the goal sentence.

The weak spot is subject versus home. Someone can ask a Bob question from a SASE task, or ask about the fleet from `dev.md`, where no fleet project exists. Automatic root parent records where the task lives. It does not record an arbitrary subject. For a question album, where the task lives is the better default, because the task was created in the project the question is for almost every time, and the counterexamples are why an override exists (below). Building a subject taxonomy that can diverge from the note tree recreates the topic field.

Two boundaries that should not move:

- The question album stays a root album. Parenting it under `dev` would hide job, cash, and life questions from those Area Cards. Every record so far happens to be `dev`. That will not stay true.
- Podcasts and quotes keep `area`. Their area is an authored life-area classification, not a task's root parent. Quotes already use sub-areas (`family`, `mind`, `fun`) plus a `theme` choice. Rewriting those 52 records to "whatever project a task would have had" has no task to read.

`decisions:questions-file-before-done` says to reopen the topic requirement after a month of not returning to the records, or when Bryan cancels questions he has answers for. Neither trigger has fired. The reason to drop the topic now is the cost sentence in that same decision, showing up immediately, not a failed month. A new decision should say that, and mark the "needs a topic to close" cost superseded. Decisions are immutable. The old claim stays. The new record carries `metadata.status` and `superseded_by` on the old one.

## Approaches that lose

**Auto-create a topic named after the root parent.** Close becomes automatic, and the schema kind does not change. The choices still duplicate the note tree, drift when a project is renamed, and keep the Answer Card, the Mac `topic::` draft, and `always_sets` machinery. This is the rejected "hand-kept copy," generated instead of typed.

**Rename `area` to `root` on every root album.** `values: area` means "a live non-inbox area note." A root parent is an area or a root project. Podcasts and quotes are classifications a person picks. The question album is the only album whose group is a property of a task.

**Store the root parent only at read time.** The record would follow a moved task with no write, and Dataview, `.base`, and the raw note would lie or reimplement `HomeResolver`. Choice-field rules already rejected read-time fills for that reason. The link is a fact about the filing. The area slice can stay a live function of that link, because Area Cards already project slices at render time and a reparented project should move slices without a rewrite of every question.

**Hang the album under one area and use a plain link field.** Filing gets simpler and the root-album rule stays put. Questions stop spanning areas. The album was made a root album for that span.

**Make `topic` optional and default it.** The picker remains, and so does the list to curate.

## Adjustments to the requirements

These are changes to the written requirement. Each one is deliberate.

1. **Question album only.** Replace `topic` and `area` there. Leave `podcasts` and `quotes` on `values: area`. The root-album change is a second legal identity, not a global rename.
2. **New kind, fixed key.** The field is keyed `root`, kind `values: root`, required, scalar, no default. It is not a renamed `area` field and not a generic `values: link`. Legal targets are live root notes that are not inboxes: any non-inbox area, and any project that is a root note. A leaf project is refused with the root parent it reports under. `root.md`, albums, records, and daily notes are refused. Inboxes and `@unfiled` are refused. Same resolver as stats: `Home.root_parent`, including a valid `[root::]` on the task.
3. **Silent default, explicit override.** Create and re-file write the task's current root parent. `bob questions file --root` and a draft bullet `root:: note` override it. The Answer Card and the Mac banner do not offer a picker when that default is a legal root note. One Enter files. The picker appears only when the default is missing or illegal (inbox, unfiled, leaf, no note). The written requirement says "automatically use," which still holds for the common path. The override is how a gateway-style question can be stored under `bob` while the task remains in `sase_bob`. Drop the override only if divergence from the task home should be impossible.
4. **Refresh on every filing.** A later file with no `--root` rewrites `root` from the task's root parent at that moment. A hand edit of the record sticks until the next file. Moving the question onto the right project and closing again fixes the record. Write-once would freeze the gateway mismatch forever.
5. **Do not also store `area` on question records.** Slices for a `values: root` album bucket by the area of the stored root note: the note itself when it is an area, otherwise the nearest area on its parent walk. `needs_root` counts dead links the way `needs_area` counts dead area links. Dataview filters that read `area` on question records have to follow the link. Fifty-two other records are unaffected.
6. **Migration is by the linked task, with a review table.** Suggested writes: gateway → `[[sase_bob]]` (topic was `bob`), Gmail → `[[bob]]`, disk → `[[dev]]` (`fleet` has no note), legends → `[[dev]]` from its current area because it has no task link. Print that table in the vault-edit dry run. Topic sentences are dropped with the choices. Four descriptions are the whole loss.
7. **Same schema write clears `walk_by: topic`.** The album walks by `root`. An omitted `walk_by` on a root-identity album walks by `root`, in area-outline order, projects placed under their area. `walk_by: false` still opts out. Track pages stay choices-only. There is no `question/tracks/root/` tree.
8. **Ship readers before the vault edit.** Old bob rejects `values: root` as an unknown `values` kind (`InvalidFieldKind`: the allowed scalars are date, link, url, number, area, or a choice map). Old Answer Card `answerCardReportIsWhole` requires `form.topics` and `form.new_topic`, and otherwise says the form is unreadable. Mac's `CaptureQuestionForm.Missing` still has `topic` and `topicDescription`. Its decoder is lossy, so an old Mac will not crash, and it will still talk about topics. The vault flip waits on a host-currency probe: new bob capability (suggested id `album_root_field_v1`), the ledger-tools marker, and a Mac build that files questions. One commit swaps the album. `field.remove` on `area` is locked today, so the swap is a new album-update operation or one reviewed vault commit, not two edits.
9. **The form break is a `!` contract change** when `topics` / `new_topic` / `-t` / `--topic-description` disappear. Dual-emit those keys only until the probe is green. After the flip, omit them. Do not keep an empty `topics: []` to pacify an old card. An old card would still send `--topic` and fail.

Unchanged on purpose: agents answer and never file or close. One question, one record, links both ways, including a reopened question updating its record. Cancel and merge file nothing. The album's parent stays `[[root]]`. `ask` and `answer` stay. The protected question type stays.

## Recommended solution

Add `values: root` as a sibling of `values: area`. A vault-root album has exactly one identity field:

- keyed `area`, kind `values: area`, as today, or
- keyed `root`, kind `values: root`, as specified above.

Both, or neither, is an error. `values: root` on a non-root album is an error, parallel to `album_area_needs_root`. `bob albums create root` keeps scaffolding `area`. The question album is the first `root` identity. Nothing else migrates.

Filing an answer:

- Resolve the task with the existing home resolver.
- If the album's identity is `root` and the caller passed no override, store that root parent when it is a legal root note.
- If it is not legal, the form's `missing` contains `root` and lists legal root notes. No default is invented.
- If the caller passed `--root` or `root::`, store that note when it is legal.
- Write `root: "[[stem]]"`. Do not write `area`. Do not write `topic`.
- On update, the same rule runs again.

The close card, when the answer is already on the task and the root parent is legal, has nothing to ask. Enter files and the existing close rule can then mark the task Done. Capture drafts lose `topic::`. They gain optional `root::`. The generated draft edit stops inserting a topic bullet.

Area Cards keep painting a root slice. For this album the slice key is the area that contains the root note, computed when `bob albums list` builds `slices[]`. A question stored as `[[bob]]` or `[[sase_bob]]` appears on `dev`. A question stored as `[[dev]]` appears on `dev`. A later question in `job` appears on `job` without a topic choice.

```mermaid
---
title: "Where does a filed question's group come from?"
accTitle: "Question filing stores a root note"
accDescr: "A valid root parent is stored on the record. An invalid one asks for a root note. Either path writes the link. Area Cards slice by that note's area. Podcasts and quotes keep their area field and are not on this path."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  TASK["`**Question task**<br/>home note of the row`"]
  HOME{{"`**Root parent valid?**`"}}
  STORE["`**Record root**<br/>stored wikilink`"]
  ASK["`**Ask once**<br/>pick a root note`"]
  SLICE["`**Area Card slice**<br/>area of that note`"]
  KEEP["`**Podcasts and quotes**<br/>keep the area field`"]
  TASK ==> HOME
  HOME -->|yes| STORE
  HOME -->|no| ASK
  ASK -->|chosen note| STORE
  STORE ==> SLICE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class TASK,STORE focus
  class HOME decision
  class SLICE,ASK outcome
  class KEEP muted
```

![Where a filed question's group comes from](question_album_root_field__grk.png)

**Caption.** Either the task's root parent or one chosen root note is stored on the record. The Area Card slice is the area of that note. The grey box is off this path: podcasts and quotes keep `area`.

Rendered with mermaid-cli 12.0.0. Measured SVG 503.951×740 px, fit 100%. The PNG was checked against that layout. The two arrows into **Record root** are alternatives. One of them writes the link.

### Work the epic has to touch

bob-cli:

- `FieldKind` and the `values` parser in `src/native/records/schema.rs`.
- Identity checks in `src/native/records/area.rs` and `src/native/albums/registry.rs` (`has_identity_area`, `album_root_needs_area`).
- Slice and walk selection in `src/native/albums/report.rs` (`compute_area_slices` returns no slices when the `area` field is absent) and `src/native/albums/walk.rs`.
- Question filing: `src/native/questions/album.rs`, `file/record.rs`, `draft.rs`, capture `topic::` in `src/native/capture_language/question_answer.rs` and `src/native/capture_complete/question_answer.rs`.
- Record capture candidates, which today special-case `values: area` with hue and breadcrumb. `values: root` needs the root-note list the same way, or a later edit of the record can store a leaf project that `bob records check` then rejects.
- Docs that are the contract: `docs/questions.md`, `docs/records.md` (root albums), `docs/guides/ask-a-question.md`, `docs/reference/cli/questions.md`. Read `sase/memory/docs.md` and `sase/memory/cli_rules.md` before those edits. Mark the JSON and flag removal with `!`. Do not edit `Cargo.toml` or `CHANGELOG.md`.
- A new decision, via the memory-write path, that supersedes in part `decisions:root-albums-hang-from-vault-root` (identity is no longer only `area`) and the topic cost in `decisions:questions-file-before-done`. Update `glossary:root-album` the same way. Do not rewrite the old claim in place.

bob-plugins, Answer Card only, in the ledger-tools fragments that already speak `bob questions file` (`249zi` model through `249zl` API, plus `docs/question-tasks.md`). The card files when `form.root` is present and legal. It asks for a root note only when `missing` contains `root`.

bob-mac-capture, question-close types and banners: `Sources/CaptureCore/CaptureQuestionClose.swift`, `CaptureQuestionPresentation.swift`, `CaptureQuestionPreviewViews.swift`, and the panel tests that fixture `topic::` and `missing: [.topic]`. Mac is a thin client of capture grammar and still special-cases this form. Swift changes go through that repo's macOS CI check. An offline Mac does not waive it.

Vault, after the probe is green, one commit: `question.md` schema, four record frontmatters, regenerated index and walk lines. No other album. Agents do not edit the vault as a side effect of the code change.

### How Bryan checks it

1. On an updated machine, close `sase_bob.md#^critique-sase-recipes` from the Answer Card. The answer is already there. The card does not ask for a topic. Enter files a record whose frontmatter has `root: "[[sase_bob]]"` and has neither `topic` nor `area`. The task's answer links that record, and the record links the task.
2. `dev`'s Area Card still shows a ROOT slice for the question album, count increased by one.
3. A question left in an inbox does not file until it is moved or an explicit legal `root::` is given.
4. `bob albums list` still shows `podcasts` and `quotes` walking by `area`, with their schemas unchanged.
5. `bob questions file --help` no longer offers `--topic`.

## Governing decisions

- `decisions:questions-file-before-done` — file before Done. Agents do not file. The topic cost is what this change removes.
- `decisions:root-albums-hang-from-vault-root` — the area-identity biconditional this change extends.
- `decisions:album-choice-field-rules` — why topic could set area, and why a stored link beats a read-time value.
- `decisions:areas-hang-from-the-vault-root` and `decisions:vault-root-is-path-canonical` — `root.md` is the album parent and is not a legal `root` value.
- `decisions:mac-capture-is-a-thin-client` — Mac renders bob's form, and this form still has Mac-side types that must move with it.
- `decisions:bob-cli-releases-ride-a-daily-train` — the `!` break rides the train. No version or changelog edit in the implementation.

Glossary used as written: `glossary:question-task`, `glossary:root-album`, `glossary:root-parent`, `glossary:root-note`, `glossary:top-level-project`, `glossary:album-note`, `glossary:record-note`, `glossary:area-note`.
