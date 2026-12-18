# Choice rules and root albums

**Verdict.** Build both features, in that order, as one design. A choice rule is a small contract on one choice: selecting it assigns another field, clears it, or makes it required. A root album is an album whose parent is the vault root and whose every record carries a required link to one area. Questions is the proof that the two belong together. The SASE zettel album is the proof of the clear rule, and it should not gain a blanket "a fold requires a host" rule.

This is a good idea. Podcasts parented at Dev is already a lie (comedy, TED, and two GTD shows are in that album), and the questions album, created today with zero records, has seven topic choices that are copies of life areas. Paperclip does not fit that copy. One album with a per-record area, plus a rule that fills the area from the topic, is the collection Bryan actually described.

```mermaid
---
title: "What does one choice do to another field?"
accTitle: "Fate of a dependent field"
accDescr: "Three questions decide whether a selected choice assigns, clears, or requires another field, or leaves it alone."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Does it assign?**`"}}
  Q2{{"`**Does it clear?**`"}}
  Q3{{"`**Does it require?**`"}}
  ASSIGN["`**Write the value**<br/>lock the row`"]
  CLEAR["`**Empty the field**<br/>hide the row`"]
  NEED["`**Star the field**<br/>ask if empty`"]
  LEAVE["`**Leave it**<br/>no prompt`"]
  Q1 -->|Yes| ASSIGN
  Q1 -->|No| Q2
  Q2 -->|Yes| CLEAR
  Q2 -->|No| Q3
  Q3 -->|Yes| NEED
  Q3 -->|No| LEAVE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2,Q3 decision
  class ASSIGN,CLEAR,NEED,LEAVE outcome
```

*Picking a choice writes, empties, or asks for another field. Assign and clear finish the field. Require asks only when it is still empty.*

## What the two tasks ask for

`bob#^choice-field-rules` (open, blocks `^root-albums`):

- Plan the interaction so filing takes as little typing as possible.
- A rule runs from one choice value of one choice field to another field of the same album.
- Selecting a value can force another field to a specific value.
- Selecting a value can make a normally optional field required.
- First live use: the most appropriate rule or rules on `sase_blog_zettel`.

`bob#^root-albums` (blocked on the above):

- A glossary strand for the term root album.
- An album may parent the vault root if and only if it has a special required `area` record field.
- That field's type completes only to existing area notes.
- A root album appears in the Albums cabinet of each area it links to, with a clear per-area record count and a mark that it is a root album.
- If the album does not configure a walk group, the walk groups by `area`.
- Migrate the questions and podcasts albums.
- Questions: every topic assigns an area. Topics stop standing in for areas. First topic is Paperclip, and that rule sets `area` to `[[dev]]`.

## What is true today

Albums are vault-root notes, `type: "[[album]]"`, parented at one area or project. `docs/records.md` and `src/native/albums/create.rs` refuse anything else (`album_parent_unsupported`, and `album_parent_invalid` when the parent would gain no catalog row). Catalog hosts in `src/native/albums/catalog.rs` are areas and projects only. The Root Card's cabinets are Areas, Branches, and Properties (`docs/reference/plugins/root-card.md`). It has no Albums cabinet, and `decisions:vault-root-is-path-canonical` keeps vault-wide rollups off that hub.

Record fields are text, choices, date, link, URL, or number. A link accepts any note. `walk_by` and `index_group_by` accept only a single-value choices field. Without `walk_by`, the `]n` ring is flat title order. The index groups by `status` when that choices field exists. Counts on an album row are painted from `bob albums list`; the stored `[!albums]` row is emoji, title, and summary (`decisions:cabinets-absorb-catalogs-at-render-time`). Record capture and `bob records` do not rewrite owner notes.

Choice metadata already lives on the choice: `label`, `parent`, `description` (`decisions:album-choices-carry-descriptions`, `decisions:album-subtracks-nest-by-choice-parent`). The Schema Card edits a choice by a dry-run of `bob albums update`, then one Enter. The Record Card saves a choice with one digit when the field has fewer than ten choices, and it already opens on the first missing required field.

`sase_blog_zettel` (76 records, parent `sase_blog`, `walk_by: section`) is a prose album. Role `fold` means the beat lives in a host anchor; role `anchor` means it does not. The prose planner already warns, and it already has an exception: a fold with no host is legal when its section has no active anchor (`docs/records.md`, "Beat fields"; `prose_plan.rs` `HostRequired` only when `active_anchors[section]`). The intro section is that case. Of the 76 records: 50 folds have a host, 3 intro folds do not (`inspired_by_the_sase_paper`, `swes_build_the_software_factory`, `teach_to_learn_quote`), 20 anchors have no host, and no anchor has a host. Those three hostless folds are valid.

`question.md` (stem `question`, noun `question`, parent `[[dev]]`, `walk_by: topic`) has the fields `topic` (required choices), `ask` (required text), and `answer` (optional text). The topic choices are `dev`, `job`, `gtd`, `cash`, `body`, `love`, and `ideas`. The index says "No questions yet." `bob albums sync` has already written seven empty track pages at `question/tracks/topic/{body,cash,dev,gtd,ideas,job,love}.md`, each marked `bob:track v1`. The `ideas` choice is the escape hatch "when no single life area fits." There is no `ideas` area. The life areas on `root.md` are body, cash, dev, gtd, job, and love, with nested areas under cash, gtd, and love (`fun` is under love).

`podcasts.md` (15 records, parent `[[dev]]`) has required `status` choices, a suggested text `category`, and a URL. There is no `walk_by`. The index groups by subscribed / unsubscribed. Categories in the index: ai, programming, python, and tech on the software shows; productivity on Getting Things Done and ProductivityCast; ideas on TED Radio Hour; comedy on The Pete and Sebastian Show.

Governing records: `decisions:album-fields-carry-descriptions`, `decisions:album-choices-carry-descriptions`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-tracks-are-stored-projections`, `decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:areas-hang-from-the-vault-root`, `decisions:vault-root-is-path-canonical`, `decisions:prose-albums-bind-one-authored-note`, `decisions:mac-capture-is-a-thin-client`, `decisions:bob-cli-releases-ride-a-daily-train`. Glossary to revise when the strand lands: Album Note's sentence that `parent` names an area or project, and that parent walks pass through to that area or project.

## Critique

The product goal is right for three reasons.

1. **The dependency is real.** Paperclip is a topic that should set an area. That sentence cannot be implemented with today's schema. Topic-named-as-area was the workaround, and the task correctly retires it.
2. **One collection, many areas.** Splitting questions or podcasts into one album per area would copy the schema, break the single `]n` ring, and make "all my questions" a search. A field on the record is the smaller cut.
3. **The filing gesture should be one choice.** Digit-to-choice already exists. A rule that fills the next field is the difference between one key and a second picker. That matches the typing budget in `^choice-field-rules`.

I would not build the general version the notes can be read as. "Another field must have some specific value" can grow into a formula language (same section, host is an anchor, area is an ancestor of the topic). The prose planner already shows what that language costs: one exception for intro folds, then host-in-album, host-not-self, host-is-anchor, host-same-section, host-not-parked. Those checks compare two records. A choice rule compares one selected key with one other field. Keep it there.

| Approach | Where it loses |
| --- | --- |
| Area as a choices field whose choices are copied from area notes | The copy drifts. `decisions:album-tracks-are-stored-projections` would also emit a track page per area, including inboxes. `walk_by` would work, and that is the wrong reason to take the copy. |
| Soft defaults the filer may override | The task's "must have" and "auto-sets" are an invariant. An override leaves two writers and a stale Dev after the topic changes. |
| `require: [host]` on every fold | False for the three intro folds. The prose planner already implements the real condition, including the exception. |
| Stored `[!albums]` rows on every area a root album touches | Row presence changes when the first or last record moves, and record writes are forbidden from rewriting owner notes. Area notes would churn or sit stale. |
| An Albums cabinet on the Root Card | A hub rollup. The Root Card contract and `decisions:vault-root-is-path-canonical` already refused that shape. |
| Ancestor cabinets (Love also lists Fun's podcasts) | The count stops meaning "records whose area link is this note." |

## Adjustments

These change the written tasks. Each one is load-bearing.

**A1. Three effects, on the choice, and they do not stack on one field.** The keys are `assign`, `clear`, and `require`. `assign` writes one typed value and is the whole answer for that field. `clear` writes absence and is the "specific value is empty" case. `require` adds a star and does not write. A choice may `require` a field it does not `assign` or `clear`. It may not `assign` and `clear` the same field, or `require` a field it `assign`s or `clear`s (the write already settled it). Rules do not inherit from a choice parent. List choice fields cannot carry rules (`rule_on_list_field`): two selected values could assign two areas.

**A2. Completeness inside one choice field.** If any choice of a field `assign`s or `clear`s a target, every choice of that field must `assign`, `clear`, or `keep` that target. Silence is not "leave whatever was there," because a later topic change would keep Paperclip's Dev. `keep` is the explicit opt-out and leaves the current value for the filer. `require` is not part of this completeness check; it is per choice.

**A3. One writer per target.** Only one choice field in the album may `assign` or `clear` a given target. Two fields assigning `area` is `rule_writer_conflict` and holds the album. Rules change bytes, so a broken rule holds the album the way a broken choice parent holds that field's tracks. A missing description still only warns (`decisions:album-fields-carry-descriptions`).

**A4. The zettel rule is `clear`, not `require`.** On `role.anchor`, `clear: [host]`. On `role.fold`, `keep: [host]`. Do not `require` host. The prose planner keeps host-is-anchor, same-section, and the intro exception. After this schema change, zero zettel records need a byte change: no anchor has a host. The three intro folds stay hostless and stay legal.

**A5. `area` is a new scalar kind, and the key is `area`.** Written `values: area`, stored as a quoted wikilink, the same spelling as `values: link`. The target must resolve to exactly one note of kind area. Projects, the vault root, albums, records, and ordinary notes refuse with a teaching line (`bob is a project — pick an area`). The kind is legal only on a root album, the field is required, and `list` is refused. It does not create tracks. Older bob will not understand `values: area`; ship it the way `numbered` shipped, with every host upgraded before the vault albums change (`decisions:bob-cli-releases-ride-a-daily-train`).

**A6. Walk grouping learns this one non-choices field.** A root album with no `walk_by` walks as if grouped by `area`: groups follow the `## Areas` forest order on `root.md`, empty areas are skipped, and a missing or non-area value trails under `⚠️ Needs an area`. An explicit `walk_by` still wins, which is why questions stay on `topic`. Write `walk_by: area` on podcasts anyway, so the album note shows the group instead of relying on the default. `index_group_by` stays choices-only. Podcasts' index stays a status shelf.

**A7. Area cabinets paint a slice. They do not store one.** `bob albums list` grows `root_album`, `area_field`, and `slices[]` (`area`, path, count, latest created date). The Albums cabinet on an area card appends one row per slice whose area is that note, after the owned rows. A cold or failed report omits slice rows and leaves owned rows alone, the same omission rule the Root Card uses for LIFE. Zero records in that area omits the row. The stored `[!albums]` callout on the area does not gain a line, and `root.md` does not gain an Albums cabinet or a catalog. The album's `parent: "[[root]]"` is the stored truth. `bob albums create root …` must stop treating "no catalog row" as `album_parent_invalid`.

**A8. The mark is a `root` pill and the count is `N of M`.** The album emoji stays the identity. A second emoji fights ❓ and 🎙️ and the LIFE hue pips. The closed header reads `N albums · K root` when K is at least one, otherwise today's `N albums · K nested`. Slice rows count toward the cabinet's `open_up_to` total.

**A9. Questions drop the seven area-shaped topics.** The album is empty, so nothing is re-keyed. Remove `dev`, `job`, `gtd`, `cash`, `body`, `love`, and `ideas`. Add only `paperclip`, with `assign: {area: "[[dev]]"}`. The seven `bob:track` pages disappear on the next `bob albums sync` because `decisions:album-tracks-are-stored-projections` already deletes Bob-written pages whose choices are gone. Do not rename the stem `question` to `questions`; the route `@question/` and the folder exist.

**A10. Podcast areas are backfilled in the migration, from category.** Dev for ai, programming, python, and tech (11 shows). Gtd for the two productivity shows. Fun for TED Radio Hour and The Pete and Sebastian Show. Fun is the leisure area under Love; Love itself is the broader family area, and the link should name the closer one. There is no topic field on podcasts, so no assign rule. The filer picks `area` with the completion in the next section. This map is a judgment; the 15 titles are listed under Migration so a wrong row is easy to correct before the commit.

**A11. Add the glossary strand, and a Choice Rule strand the task did not name.** Album Note's parent sentence has to change in the same memory edit, or the new strand contradicts the old one. Choice Rule is the name the Schema Card and the docs will use; leaving it undefined repeats the "root" overload `decisions:vault-root-is-path-canonical` already warns about.

**A12. Clients render Bob's preview.** `decisions:mac-capture-is-a-thin-client` already forbids the Mac from parsing rules. The Record Card and capture prompt consume `applied_rules` from the dry run. They do not re-derive assign, clear, or require.

## Choice rules

### Schema

On the choice mapping, beside `label`, `parent`, and `description`:

```yaml
role:
  values:
    anchor:
      label: ⚓ Anchor
      description: Earns its own 100–300 word beat because the piece or its folds lean on it.
      clear: [host]
    fold:
      label: 📎 Fold
      description: Earns 1–3 sentences inside its host anchor's beat.
      keep: [host]
topic:
  values:
    paperclip:
      label: 📎 Paperclip
      description: Questions to take into the Paperclip interview.
      assign:
        area: "[[dev]]"
```

`assign` values are field-typed: a choice key, a quoted wikilink, a date, a number, or text, under the same writer as a record value. `clear`, `require`, and `keep` are lists of field keys. `choice.set` grows these four keys so undo stays the inverse the album editor already returns. A new choice that assigns a target the field did not previously assign is one op; the completeness check runs on the whole field after the batch, so adding Paperclip's rule and the field's first topic is one save.

Refusals, all holding the album: `rule_on_list_field`, `rule_unknown_field`, `rule_self_target`, `rule_bad_value`, `rule_effect_conflict` (assign plus clear, or require plus either), `rule_writer_conflict`, `rule_incomplete` (a sibling choice never says assign, clear, or keep). `rule_target_missing` is a warning when an assign wikilink later fails to resolve; capture then asks for the field instead of writing a broken link.

Hand-edited records that drift are warnings on the record, `record_rule_drift` and `record_rule_required`. The next `bob records update` of that note re-applies assign and clear. The album stays usable. New captures and Record Card saves apply the rules before the write, so new bytes match the schema.

### Filing

The dry run applies assign and clear in the same transaction as the choice, then checks require. The preview shows the paired change. Enter saves both. One undo restores both. A value the filer typed that contradicts assign is replaced, and the status line says where the value came from (`Area set to Dev from Paperclip`). There is no confirm step.

On the Record Card the assigned row stays in schema order, shows the value, and adds a muted second line `from Paperclip`. Enter on that row jumps to the choice that wrote it and says why. It does not open an editor. A cleared field leaves the list; All actions keeps one disabled line, `Host is unused for Anchor`, so the absence has a sentence. A required field keeps today's star and, when empty after the choice save, opens its stage immediately.

Capture uses the same preview. Assigned fields are not prompted. A conditionally required field uses that field's ordinary picker and blocks the commit until it is filled. An area picker is the area stage below, not the vault-wide link band.

### Authoring

On the Schema Card choice stage, three rows sit under the description: Assign…, Clear…, Require…. Each opens the album's other fields by the same digit-or-filter pattern the Record Card uses for choices. Assign then opens that field's own value stage (area completion, choice digits, text). The chip cloud gains one muted line under the choice label: `→ Dev`, `clears Host`, or `needs Host`. A save that leaves a sibling incomplete names those choices in the status rule and does not enable Enter. Reordering stays among siblings (`decisions:album-editor-reorders-stay-among-siblings-structure-changes-are-explicit`); a rule moves with its choice because it is part of the choice mapping.

The first schema save on the zettel album is the anchor clear plus the fold keep. No record rewrite follows from it.

## Root albums

### The gate

`parent: "[[root]]"` is valid only when `record.fields.area` exists, is required, is scalar, and is `values: area`. Any other parent with that field is `album_area_needs_root`. Parent root without that field is `album_root_needs_area`. `bob albums create root STEM …` writes both the parent and the starter area field, with a description, so the new album parses. Create against an area or project is unchanged and does not add the field.

The area field description, within the one-sentence rule:

> The life area this record belongs to; pick that area, and leave projects and inboxes alone.

Completion ranks, and stops:

1. Areas already used by this album, with their counts, in forest order.
2. The six top-level areas, in the `root.md` catalog order: body, cash, dev, gtd, job, love. Six is fewer than ten, so one digit saves, matching choice digits on the Record Card.
3. Nested areas (fun, family, kelly, abby, vacation, recur, the inboxes, gtd_daily) by typing. They stay legal because they are area notes. They sit under an Also group so the life areas remain one key.

Each row is a hue pip from the area's color, the title, and the summary clamped to one line. That is the LIFE chip, reused as a picker. The field description sits where choice-field descriptions already sit (`bob-record-card-field-rule`).

### Where a record shows

```mermaid
---
title: "Where does a root-album record show?"
accTitle: "Root album surfaces"
accDescr: "A record stays in its album and also paints a counted slice on the one area it links to. The vault root card does not list the album."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 230
---
flowchart LR
  REC["`**Record**<br/>area link`"]
  ALB["`**Album note**<br/>parent is root`"]
  SLICE["`**Area cabinet**<br/>N of M, root pill`"]
  HUB["`**Root card**<br/>no album row`"]
  REC --> ALB
  REC ==> SLICE
  REC -.-> HUB
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class REC focus
  class ALB,SLICE outcome
  class HUB muted
```

*The thick arrow is the painted slice on the linked area. The record also stays in the album. The dashed arrow is the root card, which does not gain a row.*

An open slice row:

> 🎙️ **Podcasts** `root` · 11 of 15
> Podcasts to try, subscriptions, and notes from listening.

`11 of 15` is this area's records over the album total. The pill is the word `root`, the same quiet register as the existing `WALK` pill. The row opens the album note. A filtered index can wait; the walk group is the way through that area's records.

Breadcrumbs on the album card read Root › Questions. The album is not an area, and parent walks that used to land on Dev now land on the vault root. Records are not tasks, so this does not move a task home. `bob albums list -r root` is how the CLI lists them; `-r dev` does not, because Dev is no longer the owner. The slice list is the per-area answer.

### Walk

Group label is the area title, hue pip included in the Record Card rail and omitted from the stored walk line (the stored line stays the existing `‹ · ↑ · ›` bytes). Order inside a group stays title order. Questions keep `walk_by: topic`, so their ring stays topical and the area is only the cabinet slice. Podcasts set `walk_by: area`, so `]n` tours body, then cash, then dev, and so on, skipping empty groups. Status remains the index headings and the title tally.

## Migration

Do this after bob-cli and bob-plugins on apollo, athena, and the Mac all advertise `root_albums_v1` and `album_choice_rules_v1`. Then one vault change per album, and `bob albums sync` for the question tracks.

**Zettel, with the rules feature, before root albums exist.** `role.anchor` clears `host`. `role.fold` keeps `host`. Record bodies stay as they are. The prose warnings for the three intro folds stay silent, because those sections have no active anchor.

**Questions.** Parent becomes `[[root]]`. Add the required `area` field. Replace the topic map with Paperclip assigning `[[dev]]`. Keep `walk_by: topic`, `ask`, and `answer`. Sync deletes the seven empty topic tracks. No record backfill.

**Podcasts.** Parent becomes `[[root]]`. Add required `area`. Set `walk_by: area`. Keep status, category, and URL. Backfill:

| Record | Category | Area |
| --- | --- | --- |
| Practical AI, Programming Throwdown, Python Bytes, Talk Python to Me, Techmeme Ride Home, The AI Daily Brief, This Week in Tech, Core.py, Java Pub House, The Changelog, The Stack Overflow Podcast | ai, programming, python, or tech | `[[dev]]` |
| Getting Things Done, ProductivityCast | productivity | `[[gtd]]` |
| TED Radio Hour, The Pete and Sebastian Show | ideas, comedy | `[[fun]]` |

Dev's stored album catalog loses the podcasts row on sync, because Dev is no longer the owner. Dev's cabinet then paints `11 of 15`. Gtd paints `2 of 15`. Fun paints `2 of 15`. Love does not paint a row.

Job's summary is interview prep, and Paperclip is an interview. The task still says the topic assigns Dev. One topic has one area. A later topic is how a process question assigns Job without bending Paperclip.

## Glossary strand

Proposed `glossary:root-album` body:

> A root album is an album note whose `parent` is the vault root (`root.md`) and whose record schema has a required scalar `area` field of kind area. Every record links to exactly one existing area note. The album appears in an area's Albums cabinet only as a painted slice of the records that link to that area, with the count `N of M` and a `root` pill. It is not a Root Parent, not an area, and not `root: true` on a project. Parent and type walks pass through it to the vault root. See Album Note, Area Note, Root Card, and Cabinet.

In the same edit, Album Note's parent sentence gains the root-album exception, and a short Choice Rule strand names the three effects and the completeness rule.

## What to leave alone

- Prose host checks beyond clear-on-anchor. They need other records and the intro exception.
- Index grouping for root albums. Status and topic already head those indexes.
- Making `area` optional, or allowing a project target.
- Renaming `question` or inventing topics Bryan did not name.
- A second emoji, a root-card Albums cabinet, and stored per-area catalog lines.
- Compound rules (`when topic and status`). One choice value is the trigger the task described.

## Recommended solution

Ship choice rules first, then root albums, then the two vault migrations.

1. **Rules on the choice.** `assign`, `clear`, `require`, and the completeness key `keep`. One choice field writes a given target. Bob applies assign and clear in the choice's own save, shows the pair in the dry run, and undoes both at once. Require only stars and prompts. The Mac and the Record Card render that preview.
2. **Zettel uses clear.** Anchor clears host. Fold keeps host. The prose planner keeps the rest. No record rewrite.
3. **Root albums parent `[[root]]` if and only if they have a required `area` field** of kind `values: area`. Completion is the six life areas on one digit, hue pip and summary on the row, nested areas by typing.
4. **Cabinets paint slices from `slices[]`.** The row is the album emoji, the title, a `root` pill, and `N of M`. The closed header adds `· K root`. Nothing is written into area notes or `root.md`.
5. **Walk by area only when `walk_by` is absent or names `area`.** Questions keep topic. Podcasts set `walk_by: area` and keep the status index.
6. **Migrate after both hosts are current.** Questions become Paperclip → Dev, and sync drops the seven empty tracks. Podcasts backfill 11 Dev, 2 Gtd, and 2 Fun.

That is the whole feature. The filer picks Paperclip with one digit and never types Dev. The filer picks a podcast's area with one digit from the same six areas already on the LIFE row. Each area cabinet shows the slice, counted, marked, and quiet.

Figures rendered with `@mermaid-js/mermaid-cli` 12.0.0. The choice-rule figure is 623×736 px and the root-album figure is 369×366 px, both at a 100% fit in the research PDF text box.
