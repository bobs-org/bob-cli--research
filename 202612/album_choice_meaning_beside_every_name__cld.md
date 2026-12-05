# Album choice descriptions: the meaning beside every name

_Researcher `cld` · 2026-12-05 · bob-cli `c0a0c24d`, bob-plugins `13b93e73`,
bob-mac-capture `52cc0e31`, vault `d2065ce47`_

## Summary

**Yes, build it. Change what "required" means, redesign one Mac surface, and run most of
the work beside `bob-cli-uj` rather than inside it.**

- **The meanings already exist, in places nobody looks when choosing.** Three examples:
  - `eat.md`'s body has a paragraph of category rules.
  - The zettel status ladder is in a reference PDF that Bryan highlighted.
  - The Adventures status meanings are in a research report.

  The open task `^report-field-value-descs` ("These should be surfaced in capture app
  and Obsidian!") has decayed P0 → P2 without ever being scoped. Descriptions move those
  meanings to where the choice is made.
- **"Required" should mean "born described, then flagged", never "invalid".**
  - Today any error-level album finding marks the album invalid. Its index is damaged,
    sync skips it, and capture into it refuses.
  - A missing description must therefore be a warning. Writers refuse a new choice
    without one, and the cards nag where the fix lives.
- **One display rule everywhere: name first, meaning one step quieter, directly under
  it.** This covers:
  - the Track Card subtitle;
  - a two-line picker row in Obsidian and on the Mac;
  - an italic lede on stored track pages, chapter sections, and PDF group headings.
- **The Mac capture panel needs the redesign.** Record values do not render in the
  generic completion menu. They render as a one-line, horizontally scrolling capsule
  strip inside the Record Card, which has no room for a sentence.
  - As a result, `bob-cli-uj.7`'s new breadcrumb is not visible in the live app today.
  - A vertical two-line **choice list** for Choices fields fixes both gaps and gives the
    upcoming outline tree somewhere to indent.
- **Coordination with `bob-cli-uj` is needed, but it is light.**
  - It needs sequencing gates plus one shared seam: the mapping-form choice parser and
    its writers.
  - It needs no change to that epic's plan.
  - Two lanes can start today, with zero file overlap: writing the 83 descriptions, and
    the Mac choice list.
  - Every other lane starts when the `bob-cli-uj` phase that owns its files lands.
- **I drafted all 83 descriptions** (Appendix A), grounded in Bryan's own definitions
  and the vault's records. The longest is 85 characters. They are a first draft for
  Bryan to approve, not final copy.

## 1. What exists today

### 1.1 The data model

- **Choice forms.** A choice is `key: label` or, since `bob-cli-uj.1`, the mapping
  `key: {label, parent}`.
  - The parser rejects any other mapping key as `InvalidChoice`
    (`src/native/records/schema.rs`: "has unknown key … expected label and parent").
  - Field keys are a closed set as well: `FIELD_KEYS` = `required, values, list,
    default, suggest, label, min, max`.
  - **Consequence: an old `bob` that reads a `description:` key rejects the whole album
    schema.** The album then holds, and capture into it refuses. That fact drives the
    rollout gate in §5.4.
- **`RecordChoice`** is `{value, label, parent}`. There are 42 struct literals across
  `schema.rs`, `choice_outline.rs`, `walk.rs`, `grouping.rs`, `index.rs`, `create.rs`,
  `init.rs`, and the bank registry. Adding a field touches all of them. That is the
  main textual-conflict risk with `bob-cli-uj.5`, which owns `walk.rs`, `grouping.rs`,
  and `index.rs`.
- **Album findings have two severities.** In `report.rs` (lines 476–480), any `Error`
  finding sets the index to `Damaged`, and sync skips the album.
  - `bob albums check` exits 1 on errors and 0 when there are only warnings
    (`docs/records.md`).
  - The precedent for "required but lenient" is `bob albums create -s`. Its summary is
    "required and one line, warning past 140 characters".
- **The schema fingerprint** (`album_schema_fingerprint`) hashes `[value, label]` per
  choice, or `[value, label, parent]` when a parent is set. It is the optimistic
  `expect` token for `bob albums update`.
- **Inventory.** 8 albums, 18 Choices fields, 83 choices:

  | Album            | Fields                                 | Choices |
  | ---------------- | -------------------------------------- | ------- |
  | movies           | status, verdict                        | 6       |
  | tv               | status, verdict                        | 8       |
  | adventures       | status, category, slot (list), setting | 21      |
  | eat              | status, category                       | 12      |
  | podcasts         | status                                 | 3       |
  | sase_blog_zettel | status, section                        | 21      |
  | subscriptions    | status, cadence, pricing               | 10      |
  | word_of_the_day  | status                                 | 2       |

  Tracks are enabled for 6 albums, about 71 track pages. `tv` and `word_of_the_day` set
  `tracks: false`.

### 1.2 Every surface that shows or picks a choice today

| Surface | Where | Source of choice data | Room for a sentence? |
| --- | --- | --- | --- |
| Track Card | bob-plugins `249ze`/`249zf1` | Local-first from the album YAML; report patches it | **Yes.** The title block's `subtitle` slot is passed `""` (`249zf1:444`). |
| Stored track page | `track_render.rs` | bob, at sync | Yes: the `[!track]` callout |
| Tracks cabinet chips, rail, `]N` | `241tf`, `296l` | Report | Tooltips only |
| Record Card chips and `=` picker | `242i`, `242n`, `242o` | `bob records show` JSON, then the album report | **No.** Rows are `kbd · label · count`, with no second line. |
| Schema Card (album card editor) | `241y*`, `242c` | Report via `albumHeaderChoiceModel` | **No.** The edit stage has only label and emoji inputs. |
| Album Card `[!records]` groups | `241r`/`241s` | Stored bytes | Tooltip on the hover `↗` |
| Mac Record Card (record values) | `RecordCardView.swift` `valueScroller` | `capture-complete` `record_value` rows | **No.** It is a horizontal strip of `.caption` capsules with `lineLimit(1)`, and it ignores `detail`. |
| Mac generic completion list | `CapturePanelView.swift` `CompletionRow` | `capture-complete` | Yes: the third `detailText` line wraps. It appears only as a fallback when no Record Card is up. |
| Shell completion (`bob records new --set`) | `completion/providers.rs` | Parsed schema | Yes: the zsh description column |

Two plugin traps:

- `albumHeaderChoiceModel` (`241u:148-179`) rebuilds each choice as
  `{value, label, count}`.
- The YAML normalizers `albumChoiceEntry` and `trackCardChoiceEntry` keep only
  `{label, parent}`.

A `description` that bob reports would be silently dropped before it reached the
Schema Card or the pickers. Both paths tolerate the extra key, so old plugins do not
break. They just do not show it.

### 1.3 The evidence that descriptions are wanted

- **`eat.md` body.** "Pick the one we go there for, not everything on the menu, and let
  a cuisine beat a format … ☕ Coffee & treats is for drinks and sweets; 🥗 Salads,
  bowls & juice is for healthy fast-casual. 🥂 Dinner & drinks holds sit-down places
  with no cuisine bucket, plus bars and breweries; there is no Misc."
  - Some of these are per-choice descriptions. One is a **field-level rule**.
  - None of it reaches the capture panel or the `=` picker.
- **`ref/chat/sase_blog_zettel_album_guide.md`.** Bryan highlighted the status ladder
  ("🌱 Seed: a title and a real one-sentence claim. ✍ Draft: at least 150 unedited
  words…"). The definitions are in a PDF highlight, not at the status picker.
- **The Adventures album plan** (`abby_adventures_album_plan`). It defines "`loved` =
  in the rotation, Abby asks for it · `tried` = done, no strong verdict remembered (the
  honest backfill default) …". This text is in a research report only.
- **The task `bob_better_type_descs.md#^report-field-value-descs`.** It is in progress,
  with a "2026-12-05 11:16 — apollo research" work log, so this research is that task.
  Its sibling `^theme-descs` (task-type descriptions) is scheduled for 2027-01-10. They
  should share one wire name (§5.1).
- **Agents write records.** Many `sase_blog` tasks ("Add record for Alternations to
  Prompt Macros section") are completed by apollo research agents.
  - Today an agent picks `section` from 15 bare labels.
  - With descriptions in `bob records show -f json`, it picks from definitions.
  - This is the most underrated benefit: descriptions are classification guidance for
    machines as well as people.

## 2. Is this a good idea? A critique

**What it buys.**

- **Consistent records.** Fuzzy boundaries become explicit: loved vs liked, coffee vs
  breakfast, What is SASE? vs How I use SASE, `four_weekly` vs `monthly`.
- **Better agent classification**, as described in §1.3.
- **Track pages that explain themselves.** In Obsidian, on GitHub, and in PDFs, the
  pilot's chapter page reads like a book with section intros.
- **One home for vocabulary rules that are scattered today.**

**What it costs.**

- **Frontmatter bloat.** Every choice becomes a 3-line block mapping, roughly +166
  lines across 8 album notes. Cards own the rendering of those notes, and Source mode
  stays readable because the YAML reads like a glossary. Still, it is a real cost.
- **Tautology risk.** "Monthly — charged monthly" is noise. This is the strongest
  argument against making descriptions required.
  - The answer is a writing rule, not optionality. A description states the
    **membership test and the boundary with its nearest neighbour**.
  - Under that rule even "Every 4 weeks" earns its line: "Charged every 28 days, so 13
    times a year, not monthly."
- **Friction when adding a choice.** "Required" adds one sentence to every `choice.add`.
  That is the point, but it must not block undo, hand edits, or capture.
- **An old-bob fail-closed window.** The vault cannot carry `description:` until every
  host's `bob` (apollo, athena, and the Mac's capture `bob`) understands it. On the
  daily release train that is at least a day.
- **A Mac redesign.** This is the largest single cost. It is justified independently:
  the outline tree and the breadcrumb from `bob-cli-uj` have nowhere to render in a
  one-line capsule strip either.

**Verdict.** Do it, with a stronger writing rule and a softer enforcement rule than "an
album without descriptions is invalid".

## 3. Adjustments to the requirements (called out)

1. **"Required" means _born described, then flagged_. It never holds an album.**
   - Bob's writers (`bob albums update` `choice.add`, `field.add`, and the Schema
     Card) refuse a new choice without a `description`.
   - `bob albums check`, the Album Card, and the Track Card flag every missing one.
   - A missing or invalid description is a **warning**. It is never an error, never
     makes the schema invalid, and never holds tracks or capture.
   - Reason: an error-level finding damages the index and stops capture (§1.1). That is
     a disproportionate penalty for a cosmetic gap, and it would break the rule that a
     typo never holds an album.
2. **The requirement covers Choices fields only.** `suggest: true` text fields
   (`location`, podcast `category`, `service`) are open vocabularies and get no
   descriptions.
3. **Add an optional field-level `description` (recommended).** This is the "how to
   choose" rule that belongs to no single choice. Its evidence is `eat.md`'s "pick what
   we go there for; a cuisine beats a format".
   - It is never required.
   - It shows as one header line above the choice menu, in both pickers.
   - Parse it in the same phase, so both keys share one host-upgrade gate. If Bryan
     declines, nothing else changes.
4. **Descriptions are plain text, one line, short.**
   - The target is 100 characters or fewer. The warning starts past 140, matching
     `bob albums create -s`.
   - No Markdown or links: every surface renders them inertly.
   - Whitespace is collapsed on read, so a YAML folded scalar works.
5. **Show descriptions on stored pages, not only cards.** The `[!track]` callout, each
   chapter section, and PDF group headings all get the description. This applies
   `decisions:album-tracks-are-stored-projections`: the stored page must stand on its
   own in Source mode, on GitHub, and in PDFs. The stored `[!records]` index stays
   unchanged, because it is a compact catalog. Cards add descriptions there as
   render-time tooltips only (`decisions:cabinets-absorb-catalogs-at-render-time`).
6. **The capture "completion menu" to redesign is the Mac Record Card's value strip.**
   It is not the generic completion list, because that is not where record values
   render (§1.2).
7. **The per-keystroke parse lane stays untouched.** `capture-parse` already ships every
   choice's `{value, label}` on each keystroke for record items. Descriptions ride only
   on `capture-complete` `record_value` rows, which load when a value menu opens
   (`decisions:capture-keystrokes-have-latency-budgets`).
8. **The vault backfill is approved content, written once, after the gates.**
   - I draft the descriptions and Bryan approves them, because they define his
     vocabulary.
   - They land as one `bob albums update` envelope per album, after every host reports
     the capability and after `bob-cli-uj.12`'s pilot has finished writing
     `sase_blog_zettel`.

## 4. Design

### 4.1 Principles

- **Intuitive. Name first, meaning under it, always one step quieter.**
  - The same placement appears on every surface, so a description is never hunted for.
  - The breadcrumb from `bob-cli-uj` says _where_ a choice lives, on line 1, dimmed.
    The description says _what it means_, on line 2. They never share a line or a key.
- **Reliable. A description can never break anything.**
  - It is a warning when missing, inert when rendered, and additive on every wire.
  - It is byte-identical when absent, so code lands with zero vault churn. Churn
    happens exactly once, in the backfill sync.
- **Beautiful. Quiet type, no new colour.**
  - Descriptions use muted text at the UI-small size, in the album's existing hue
    system with no new accent.
  - They clamp at 2 lines, with no layout shift on selection.
  - Missing descriptions show a faint `＋ Add description` ghost only where you can fix
    them (Track Card, Schema Card). Capture is for capturing, so it never nags.

### 4.2 Schema contract

```yaml
status:
  required: true
  description: Climb Seed → Draft → Ready → Placed as it earns it; Later and Cut are parking.   # optional field rule
  values:
    seed:
      label: 🌱 Seed
      description: A title and a real one-sentence claim; no prose yet.
    macros:
      label: 📜 Prompt language (macros)
      parent: what
      description: Prompts as a language: macros, alternations, waits, and deterministic control flow.
```

**Shape and parsing**

- **Canonical key order:** `label`, `parent`, `description`. The long line goes last.
  bob's writers emit block style, and a choice with neither `parent` nor `description`
  compacts to `key: label`.
- **On parse:** `RecordChoice.description: Option<String>`, and optionally
  `RecordField.description: Option<String>`.
  - Whitespace runs are collapsed and the result is trimmed.
  - A non-string or empty value becomes a warning and counts as missing. This mirrors
    the invalid-`parent` sentinel pattern.

**Findings (all warnings)**

| Code | When |
| --- | --- |
| `album_choice_description_missing` | One per field, naming the undescribed keys |
| `album_choice_description_long` | One per choice, past 140 characters |
| `album_choice_description_invalid` | Non-string, or a newline-bearing literal block |

- **Fingerprint.** Include the description only when present, using a tagged or
  4-tuple encoding so `[value, label, parent]` stays unambiguous. Undescribed albums
  keep byte-stable fingerprints; pin this with a test. Description edits then go
  through the Schema Card's `expect` concurrency guard like any other schema edit.

### 4.3 Writing guide (ships in `docs/records.md` and as the Schema Card placeholder)

- One sentence: what qualifies, plus the boundary with the nearest neighbour.
- Don't restate the label or emoji, and don't start with "Records that…".
- Lifecycle values state their entry condition ("Pasted into the article spine…").
  Verdicts state the bar ("We'd rewatch it…").
- Keep it under 100 characters, in plain text, ending with a period.
- The placeholder teaches the question: **"What makes a restaurant ☕ Coffee & treats?
  One sentence."** It is assembled from the album's noun and the choice label.

### 4.4 Surface by surface

**Track Card (Obsidian).** The description fills the empty title-block subtitle.

- It reuses `.bob-property-card-subtitle`, the same slot an album's `summary` uses, so
  it reads like a dictionary definition under the headword.
- It is painted local-first from the album's cached YAML and clamped to 2 lines, with
  the full text in the `title` attribute.

```text
╭──────────────────────────────────────────────────────────────────────╮
│ ▐🌱▌ TRACK · 📇 SASE Blog Zettel · Status          ＋ Zettel  ⊞ Schema │
│      Seed                                                            │
│      A title and a real one-sentence claim; no prose yet.            │
│      68 zettels · newest Dec 3                           Generated   │
│ ▸ 2 Records   ▸ 1 Tracks   ▸ 0 Properties                            │
│ ‹ ✂️ Cut · ↑ SASE Blog Zettel · Status · 1 of 6 · ✍️ Draft ›          │
╰──────────────────────────────────────────────────────────────────────╯
```

Other details on the Track Card:

- **Missing description:** the subtitle reads `＋ Add description`, which opens the
  Schema Card at this choice's edit stage with the Description input focused.
- **On a chapter page (after `bob-cli-uj.9`):** each section row in the Records cabinet
  gets its subtrack's description as a muted second line, so the cabinet becomes a
  table of contents with blurbs.
- **Tooltips** come in the form `🌱 Seed — A title and … · 68 zettels`. They appear on
  Tracks-cabinet chips, the rail's `‹ prev` / `next ›` arms (so you can peek before you
  step), Record Card choice chips, Album Card Schema chips, and `[!records]` group
  headings.

**Stored track page (bob, at sync).**

- **The callout** gains its own italic paragraph. The blank `>` line keeps it a separate
  paragraph on GitHub as well. The text goes through `inert_text`.

  ```markdown
  > [!track] 68 zettels
  > *A title and a real one-sentence claim; no prose yet.*
  >
  > Every zettel in [[sase_blog_zettel|SASE Blog Zettel]] whose Status is 🌱 Seed.
  > Generated by `bob albums sync` — edit the zettels, not this page.
  ```

- **Chapter pages** (`bob-cli-uj.4`'s section blocks) get the child's description after
  the `↓ Section` meta line:

  ```markdown
  ## 📜 Prompt language (macros)

  [[sase_blog_zettel/tracks/section/what/macros|↓ Section]] · 6 zettels · 🌱 6 seed

  *Prompts as a language: macros, alternations, waits, and deterministic control flow.*
  ```

- **PDF editions** put the same lede under each group heading.
- **Undescribed choices render byte-identically to today.**

**Mac capture: a Record Card choice list (the redesign).**

- **What it replaces.** For a **Choices** field with an open value menu, the
  horizontal capsule strip is replaced by a vertical list. Text, date, and link fields
  keep the strip.
- **Where it sits.** It spans the card's full width under the active field row. That
  width gives descriptions about 100 characters per line at the 620 pt minimum.
- **Rows.**
  - Line 1 holds the label, indented by bob's `depth`, plus a dimmed breadcrumb
    (`detail`), shown only while filtering. Indentation already shows the outline when
    unfiltered.
  - Line 2 holds the description in secondary `.caption`, clamped at 2 lines.
- **Sizing.** A measured viewport of about 5 rows uses the directive menu's
  measured-height precedent (`5a4ccdea`).
- **Unchanged.** Keyboard behaviour (↑↓, ↩, ⇥) and the accept path stay as they are.
- **Accessibility.** VoiceOver reads "label, breadcrumb, description".

```text
╭─ 📇 New zettel · SASE Blog Zettel ──────────────────────────────────────╮
│ ✓ Status    🌱 Seed                                                     │
│ ✓ Claim     Prompts are a language, so they deserve a compiler.         │
│ ● Section   ▏                                                           │
│ ┌──────────────────────────────────────────────────────────────────────┐│
│ │ 🪝 Intro                                                             ││
│ │   Why SASE exists: the software factory, the paper behind it, and…   ││
│ │ 🧱 What is SASE?                                                     ││
│ │   SASE as a whole: a meta-harness built from many abstractions, …    ││
│ │▌┊ 📜 Prompt language (macros)                                        ││
│ │ ┊   Prompts as a language: macros, alternations, waits, and          ││
│ │ ┊   deterministic control flow.                                      ││
│ │ ┊ 🤖 Agent CLIs                                                      ││
│ │ ┊   Living with the agent CLIs SASE wraps: installs, usage limits, … ││
│ └──────────────────────────────────────────────────────────────────────┘│
│ ↩ accept · ⇥ next field · ↑↓ choose                                     │
╰─────────────────────────────────────────────────────────────────────────╯
```

- **The generic fallback row** (`.recordValue` in `CompletionRowContent`) uses
  secondary = breadcrumb and third line = description. Change only the content mapping.
- **Field rule.** When the field has a description, it shows as one muted line above
  the list: "Pick what we go there for; a cuisine beats a format."

**Obsidian Record Card `=` picker (after `bob-cli-uj.11`'s tree).**

- The rows become two-line grid rows: `kbd code · label · count`, then the
  description, aligned under the label.
- They reuse the muted one-line dek pattern of `.bob-prose-note-card-outline-summary`,
  with a 2-line clamp instead of 1.
- The field rule leads the list. A filtered match keeps the dimmed breadcrumb that
  `bob-cli-uj.11` adds, on line 1.
- Optional extra: list-valued choice fields (Adventures `slot`) have no visible picker
  today. A compact two-line "add from" list under the chip editor closes that gap.

```text
 Section  ▏
 Pick the section whose argument the zettel makes, not every topic it mentions.
 01  🪝 Intro                                                            3
     Why SASE exists: the software factory, the paper behind it, and …
 02  🧱 What is SASE?                                                   45
     SASE as a whole: a meta-harness built from many abstractions, …
   ┊ 03  📜 Prompt language (macros)                                     6
   ┊     Prompts as a language: macros, alternations, waits, and …
```

**Schema Card (album card editor).**

- **Edit stage.** The choice edit stage gains a soft-line **Description** input
  (`bobSoftLineAttach`) under Label and Emoji and next to `bob-cli-uj.11`'s Parent
  picker. It carries the placeholder question, a live counter (muted to 100, amber past
  100, a warning past 140), and the two sibling choices' descriptions shown faintly
  underneath ("Nearby: ✍️ Draft — …"), so you write boundaries rather than slogans.
- **Adding.** `choice-add` and `field-add` require the description: Enter on Label moves
  to Description. The editor closes with Esc, `q` (outside text inputs), and Ctrl+`[`,
  per `decisions:q-and-ctrl-bracket-mirror-esc`.
- **Missing descriptions.**
  - Undescribed chips wear a hollow dot.
  - The Album Card's Schema cabinet header carries an attention chip, "12 undescribed".
    This is the same pattern as the Prose cabinet's missing-summary chip.
- **The field edit stage** gains the optional field-rule input.

```text
╭─ Edit 🌱 Seed ─────────────────────────────────────────────────╮
│ Label        [🌱][ Seed                                      ] │
│ Description  [ A title and a real one-sentence claim; no pr… ] │
│              What makes a zettel 🌱 Seed? One sentence.  52/140 │
│              Nearby: ✍️ Draft — At least 150 unedited words…    │
│ Parent       [ No parent                                   ▾ ] │
│ Stored value `seed` stays fixed.        Esc cancel · ↩ preview │
╰────────────────────────────────────────────────────────────────╯
```

**CLI.**

- `bob records new --set status=<TAB>` shows `🌱 Seed — A title and …` in zsh's
  description column (`providers.rs`, `record_sets`).
- `bob records show <type>` includes `description` in its schema JSON.
- `docs/records.md` gains a note for agents: "pick choices by description."

## 5. Contract and reliability

### 5.1 Wire additions (all additive; no `!`)

These follow `decisions:bob-cli-releases-ride-a-daily-train`.

| Where | Addition |
| --- | --- |
| Album reports and `bob records show` schema JSON | `fields[].choices[].description` and `fields[].description`, each only when set |
| `bob albums list\|check\|sync` | Capability `album_choice_descriptions_v1`, plus the three warning codes from §4.2 |
| `capture-complete` `record_value` rows | `description` (only when set) and `depth` (outline depth; omitted at 0). `grammar` and `schema_version` stay as they are. |
| `capture-complete` record-value responses | Optional `record.field_description` |
| `capture-parse` | **Nothing**: the keystroke lane is unchanged |
| `bob albums update` | `description` on `choice.add`, `choice.set`, and each `field.add` choice; `description` on `field.set`; refusal `choice_description_required` |

**Naming.** Use the key `description`, not `summary`.

- Bob's notes do use `summary` for "what this note holds", and directive rows reuse
  that word.
- But a choice's text is a definition, not a content summary.
- Bryan asked for "description". The sibling task-type work (`^theme-descs`) and SASE's
  macro enum inputs (`{value, label?, description?}`) use the same word.
- Each JSON key mirrors its authored key, so a reader never translates between names.

### 5.2 `bob albums update`: required, but undo-safe

- **Refusals.**
  - `choice.add` and `field.add` choices **must carry the `description` key**. When it
    is absent, the op is refused with `choice_description_required`, and the message
    teaches the writing guide.
  - An explicit `"description": null` is accepted, and the warning then stays. Undo
    needs this, because the inverse of removing an undescribed legacy choice is a
    `choice.add` with no description. It also gives a deliberate, visible opt-out
    instead of a silent one.
- **Editing.** `choice.set {description}` sets the description; `null` clears it, and a
  clear is itself an undoable edit.
- **Writing.** The span writer patches or inserts the `description:` line in place,
  preserving every untouched byte, including `parent:`. It is the same discipline
  `bob-cli-uj.2` used for `parent`.
- **Fidelity.** Inverses restore exactly. An apply followed by its inverse returns the
  original bytes.

### 5.3 Rendering safety

| Surface | How descriptions are rendered |
| --- | --- |
| Stored pages | `inert_text`, so no accidental links, tags, block ids, or headings |
| Plugins | `textContent`, never `innerHTML` |
| SwiftUI | A plain `String` `Text`, never a `LocalizedStringKey` or Markdown `AttributedString` |

The description is never part of a capture insertion. Matching stays on the key and
label, as `bob-cli-uj.7` already pins. Filtering by description words is a deliberate
non-goal, because it would make "seed" match five rows.

### 5.4 Compatibility and the rollout gate

| Component | Old version reading the new vault | New version reading the old vault |
| --- | --- | --- |
| `bob` (any host) | **Rejects the schema, holds the album, and capture into it refuses** | Pages and fingerprints are byte-identical; a warning per undescribed field |
| bob-plugins | Ignore the key (the normalizers read only label and parent) | Show `＋ Add description` ghosts |
| Bob Mac Capture | Ignores unknown JSON keys | The list renders rows without a line 2 |

**Gate.** The backfill waits until `bob albums list -f json` reports
`album_choice_descriptions_v1` on apollo, athena, and the Mac. This is the same rule as
the `bob-cli-uj` pilot. Before the backfill, every contract and page phase must show a
live-vault `bob albums sync -d` with **zero** changes.

### 5.5 Latency and size

- **Parse lane:** unchanged.
- **`capture-complete` `record_value`:** each description is already in the parsed,
  cached schema. The response grows by at most about 1.8 KB (21 choices × 85
  characters), far below the 300 KB budget.
- **Bench rule.** `decisions:capture-keystrokes-have-latency-budgets` claim 6 still
  applies: bench the `record_value` lane before and after with `scripts/dev/bench_capture`.
- **Sync cost.** The backfill rewrites about 71 track pages once, in one scoped sync
  commit. After that, a description edit restales only that choice's own page and its
  ancestor chapter pages. Ring neighbours store only labels, so they don't change.

## 6. Coordination with `bob-cli-uj`

**Is it needed? Yes, but only as sequencing plus one shared seam. `bob-cli-uj`'s plan
and beads need no change.**

Folding descriptions into the epic would add scope to seven in-flight phases. Ignoring
the epic would collide on the same files and on the same album
(`sase_blog_zettel`).

| Description lane | Files and repos it touches | Overlapping `bob-cli-uj` phase | Start |
| --- | --- | --- | --- |
| Write the 83 descriptions and field rules | None (an approved artifact) | — | **Now** |
| Mac Record Card choice list | bob-mac-capture `RecordCardView`, models, fixtures | None. `uj.7`'s Mac commit is closed, and this lane makes its breadcrumb visible. | **Now**, against fixture JSON and the frozen §5.1 field names |
| bob-cli contract: parser, findings, JSON, `capture-complete`, shell completion, docs | `schema.rs`, `RecordChoice` literals in `walk.rs`, `grouping.rs`, `index.rs` | `uj.5` (outline order owns those files) | When `uj.5` lands; or now, accepting a mechanical rebase of struct literals |
| bob-cli `albums update` description ops | `albums/update/*` | None open (`uj.2` closed) | With the contract phase |
| Stored pages: callout, chapter sections, editions | `track_render.rs`, edition renderer | `uj.4` (chapters) and `uj.6` (editions) | When both land |
| Track Card and read-only surfaces | bob-plugins `249ze`, `249zf1`, `241tf`, `241u`, `241l` | `uj.9` (Track Card outline) | When `uj.9` lands |
| Pickers and Schema Card editor | bob-plugins `242n`/`242o`/`242r`, `241y*`, `242c` | `uj.11` (choice pickers, Parent picker) | When `uj.11` and the bob-cli update ops land |
| Vault backfill | `~/bob` album notes; one sync | `uj.12` pilot (writes the same `sase_blog_zettel` schema) | After the pilot, the content approval, and the host gate |

**The one shared seam: the mapping-form choice.**

- Descriptions extend what `bob-cli-uj` built. They add a third key to `{label,
  parent}`, which touches the parser's allowed-key list, the `albums update` span
  writer, and the plugin normalizers.
- Starting each lane only after the owning `uj` phase lands means no lane edits a file
  while its `uj` owner is mid-flight.

**One finding to hand back to `bob-cli-uj`.**

- `uj.7` ("Capture breadcrumbs") rendered `detail` only in `CompletionRowContent`, the
  generic list.
- A `section:: ` value in a real record draft renders through the Record Card's
  `valueScroller`, which never reads `detail`. So the breadcrumb does not appear in the
  live app.
- The Mac choice list above fixes it. `uj.12`'s pilot acceptance should not expect
  breadcrumbs in capture before that lands, or `bob-cli-uj` should own a small fix
  first.

Lane dependencies, in short:

- The text and the Mac list need nothing.
- The contract needs `uj.5`.
- Pages need the contract, `uj.4`, and `uj.6`.
- The Track Card needs `uj.9`.
- Pickers need `uj.11` and the contract.
- The backfill needs approved text, the contract on every host, and `uj.12`.

## 7. Alternatives considered

| Alternative | Why not |
| --- | --- |
| Missing description is a schema **error** | Damages the index, skips sync, and refuses capture (§1.1). That is a hold for a cosmetic gap. |
| Optional descriptions with no nag | Gaps would never close. Bryan asked for a requirement, and a writer refusal plus visible chips enforce it without holds. |
| A sibling `descriptions:` map next to `values:` | Keeps the labels compact, but splits one concept across two places, duplicates keys, and drifts on rename. |
| One-line flow mappings (`seed: {label: …, description: …}`) | Free text full of `:` and `,` makes YAML flow style fragile. |
| `label: "🌱 Seed — A title and…"` | Parsing a separator out of the label breaks labels that contain dashes, and every reader would need the split. |
| Authoring descriptions on track pages | Tracks are bob-owned, read-only projections (`decisions:album-tracks-are-stored-projections`). |
| Keep the album-body prose (status quo) | It is invisible at the moment of choosing, and agents can't read it reliably. |
| Mac: a footer "definition line" for the selected capsule | Cheapest option, but you can't compare neighbours (the whole point). It competes with status and refusal text in the footer, and it leaves the outline tree and breadcrumb with nowhere to go. |
| Descriptions in `capture-parse` | Adds bytes to the hottest keystroke lane for no benefit. |

## 8. Recommended solution

Start one new epic now, **"Album choice descriptions: the meaning beside every name"**.
Run it beside `bob-cli-uj`, gated as in §6.

1. **`descriptions_text` (content; now; small).** Turn Appendix A into the backfill
   envelopes. Bryan approves the text through a plan decision or gate. No vault writes.
2. **`mac_choice_list` (bob-mac-capture; now; medium).**
   - Build the vertical two-line Record Card list for Choices fields, with `depth`
     indentation, a filtered breadcrumb, the description, and a field-rule line.
   - Update the fallback row mapping, and decode new keys with soft-fail
     `decodeIfPresent`.
   - Add render fixtures at 620 and 760 pt in light, dark, and increased contrast, plus
     hosted keyboard tests and height-policy tests. Update `docs/capture-previews.md`.
   - Land with `Scripts/macos-ci-check` and an exact-SHA CI watch.
3. **`description_contract` (bob-cli; after `uj.5`; medium).**
   - Implement the parser (choice and optional field `description`), whitespace
     normalization, and the three warnings.
   - Add the fingerprint change (byte-stable when absent), schema JSON, and the
     capability.
   - Add `capture-complete` `description` and `depth` (bench before and after), shell
     completion descriptions, and `docs/records.md` (Choice descriptions, the writing
     guide, and the agent note).
4. **`description_updates` (bob-cli; with phase 3; medium).** Implement the
   `albums update` ops, the explicit-null rule, the span writer, inverses, and
   round-trip tests.
5. **`described_pages` (bob-cli; after phase 3, `uj.4`, and `uj.6`; small).** Add the
   callout lede, chapter-section ledes, and edition group ledes. Pin goldens showing
   undescribed albums are byte-identical, and a live dry run with zero changes.
6. **`track_card_descriptions` (bob-plugins; after `uj.9`; medium).**
   - Normalizers and `albumHeaderChoiceModel` keep `description`.
   - Add the Track Card subtitle and `＋ Add description` ghost, Records-cabinet section
     deks, and tooltips (Tracks cabinet, rail, Record Card chips, Album Card groups).
7. **`picker_descriptions` (bob-plugins; after `uj.11` and phase 4; medium).**
   - Make the `=` picker rows two-line, add the field-rule header, and optionally the
     list-stage legend.
   - In the Schema Card, add the Description and field-rule inputs (required on add),
     the counter, placeholder, and "Nearby" context, plus the attention chips.
8. **`backfill` (vault; after phases 1, 3 on all hosts, 4, and `uj.12`; small).**
   - Write one `bob albums update` envelope per album (dogfooding the ops), then one
     `bob albums sync`.
   - Check every surface on the live vault.
   - Apply the memory decisions: a new `decisions:album-choices-carry-descriptions`
     record, and glossary touches to Album Note, Album Track, and Track Card.

**Decisions to put in that plan for Bryan:**

- Enforcement: born-described plus warnings (default), or a hard error (not
  recommended).
- Optional field-level rules: include (default) or defer.
- Mac surface: vertical choice list (default) or footer definition line.
- Stored pages carry descriptions: yes (default) or cards only.
- Approve the Appendix A text, editing in place.

**Governing decisions to cite:**

- `decisions:album-tracks-are-stored-projections`
- `decisions:cabinets-absorb-catalogs-at-render-time`
- `decisions:mac-capture-is-a-thin-client` (the Mac renders bob's `description` and
  `depth` and never reads YAML)
- `decisions:capture-keystrokes-have-latency-budgets`
- `decisions:bob-cli-releases-ride-a-daily-train`
- `decisions:q-and-ctrl-bracket-mirror-esc`
- `decisions:decision-rules-are-read-at-planning-time`

## Appendix A. Drafted descriptions (for Bryan's approval)

Every description below states a membership test or boundary, and each is at most 85
characters.

**Sources**

| Album | Grounded in |
| --- | --- |
| Zettel status | The highlighted album guide |
| Adventures status | The adventures album plan |
| Eat categories | `eat.md`'s body |
| Subscriptions | `docs/bank.md` semantics |
| Zettel sections | Each section's current zettel claims |

**Voice.** "We" is Bryan and Kelly for movies, tv, eat, word-of-the-day, and
subscriptions; "we" means Bryan and Abby in adventures; podcasts use "I". Adjust
freely.

**Optional field rules** (field-level `description`):

| Field | Rule |
| --- | --- |
| `eat.category` | Pick what we go there for, not everything on the menu; a cuisine beats a format. |
| `sase_blog_zettel.status` | Climb Seed → Draft → Ready → Placed as it earns it; Later and Cut are parking. |
| `sase_blog_zettel.section` | Pick the section whose argument the zettel makes, not every topic it mentions. |
| `adventures.status` | One status covers progress and verdict; Tried is the honest default when unsure. |
total 83 max 85
over100 []

**`movies` · `status`**

| Choice | Description |
| --- | --- |
| 🔖 To watch (`to_watch`) | On our list but not seen yet; a tip, trailer, or recommendation put it here. |
| ✅ Watched (`watched`) | We finished it; add a verdict and the watched date while it's fresh. |

**`movies` · `verdict`**

| Choice | Description |
| --- | --- |
| 😍 Loved (`loved`) | We'd happily rewatch it and recommend it without being asked. |
| 💚 Liked (`liked`) | Glad we watched it, but we won't seek it out again. |
| 😐 Meh (`meh`) | Fine while it was on, forgotten by the next day. |
| 👎 Disliked (`disliked`) | Not worth the time; we'd warn a friend off it. |

**`tv` · `status`**

| Choice | Description |
| --- | --- |
| 🔖 To watch (`to_watch`) | On our list but not started yet. |
| ▶️ Watching (`watching`) | Started and still going, whether caught up or mid-season. |
| ✅ Watched (`watched`) | Finished every season we meant to see; add a verdict. |
| 🚫 Dropped (`dropped`) | Started, then stopped on purpose; we don't plan to go back. |

**`tv` · `verdict`**

| Choice | Description |
| --- | --- |
| 😍 Loved (`loved`) | We'd rewatch it and push it on friends. |
| 💚 Liked (`liked`) | Glad we watched it, but we won't go back to it. |
| 😐 Meh (`meh`) | Watchable, but forgettable; it only filled time. |
| 👎 Disliked (`disliked`) | Not worth the time; we'd warn a friend off it. |

**`adventures` · `status`**

| Choice | Description |
| --- | --- |
| 🔖 To try (`to_try`) | An idea we haven't done with Abby yet. |
| 😍 Loved (`loved`) | In the rotation; Abby asks for it by name. |
| 💚 Liked (`liked`) | Good, and worth repeating now and then. |
| ✅ Tried (`tried`) | Done, with no strong verdict remembered; the honest default for backfilled outings. |
| ⏳ When older (`later`) | Didn't land or she's too young; retry when Abby is older. |
| 🚫 Not for us (`not_for_us`) | Researched or tried, and ruled out for good. |

**`adventures` · `category`**

| Choice | Description |
| --- | --- |
| 🛝 Parks & playgrounds (`park`) | Public parks and playgrounds, where running around outside is the point. |
| 🎪 Play, sports & classes (`play`) | Play spaces, arcades, rec fields, and scheduled classes or sports. |
| 🦁 Animals & nature (`animals`) | Zoos, farms, nature centers, and trails, where animals or nature are the draw. |
| 📚 Libraries & bookstores (`books`) | Libraries, bookstores, and storytimes. |
| 🧋 Treats & eats (`treats`) | An outing for a treat, like boba, ice cream, or a bakery stop. |
| 🛒 Store adventures (`shops`) | Exploring a store for fun, like a toy aisle or a new shop; never an errand. |
| 🚂 Trains & sights (`sights`) | Going to watch something: trains, murals, lights, and other sights. |
| 🎃 Seasonal & events (`seasonal`) | Dated or seasonal events, like holiday lights, train shows, or a festival. |
| 🏠 At home (`home`) | An adventure we set up at home, like a movie night, fort, or bath-time lab. |

**`adventures` · `slot`**

| Choice | Description |
| --- | --- |
| ☀️ Morning (`morning`) | Fits the short morning slot before the day gets going. |
| 🌙 Evening (`evening`) | Works in the 7 pm hour: open then, and fine in the dark. |
| 🌤️ Daylight (`daylight`) | Needs daytime hours or light, so weekends and longer days only. |

**`adventures` · `setting`**

| Choice | Description |
| --- | --- |
| 🏢 Indoor (`indoor`) | Fully indoors; good for rain, cold, or dark evenings. |
| 🌳 Outdoor (`outdoor`) | Fully outdoors; needs decent weather and usually daylight. |
| 🌦️ Mixed (`mixed`) | Part inside, part outside; iffy weather still works. |

**`eat` · `status`**

| Choice | Description |
| --- | --- |
| 🔖 To try (`to_try`) | Somewhere we want to eat but haven't been yet. |
| 💚 Liked (`liked`) | We've eaten here and would happily go back. |
| 🚫 Not liked (`not_liked`) | We've eaten here and wouldn't choose it again. |

**`eat` · `category`**

| Choice | Description |
| --- | --- |
| ☕ Coffee & treats (`coffee`) | Drinks and sweets: coffee shops, bakeries, ice cream, and dessert. |
| 🥞 Breakfast & brunch (`breakfast`) | Morning meals: bagels, diners, delis, and brunch spots. |
| 🥗 Salads, bowls & juice (`salad`) | Healthy fast-casual: salads, grain or acai bowls, smoothies, and juice. |
| 🥪 Subs & cheesesteaks (`sandwich`) | Subs, hoagies, and cheesesteaks we go to for a lunch sandwich. |
| 🍔 Burgers, dogs & wings (`burger`) | Burgers, hot dogs, wings, and other American fast-casual. |
| 🍕 Pizza & Italian (`pizza`) | Pizzerias and Italian of any kind, from a slice to a sit-down dinner. |
| 🌮 Mexican & Latin (`mexican`) | Tacos, burritos, and Mexican or Latin American cooking. |
| 🥢 Asian (`asian`) | Any Asian cuisine, like sushi, Chinese, Thai, or Korean, whatever the format. |
| 🥂 Dinner & drinks (`dinner`) | Sit-down dinners with no cuisine bucket, plus bars and breweries. |

**`podcasts` · `status`**

| Choice | Description |
| --- | --- |
| 🔖 To try (`to_try`) | Spotted or recommended; I haven't heard an episode yet. |
| 🎧 Subscribed (`subscribed`) | In my feed; I listen to new episodes. |
| 🚫 Unsubscribed (`unsubscribed`) | Was in my feed, and I dropped it on purpose. |

**`sase_blog_zettel` · `status`**

| Choice | Description |
| --- | --- |
| 🌱 Seed (`seed`) | A title and a real one-sentence claim; no prose yet. |
| ✍️ Draft (`draft`) | At least 150 unedited words in its Draft section; get it down before polishing. |
| ✅ Ready (`ready`) | Revised, fact-checked against current sase, and links resolved; usable, not promised. |
| 📌 Placed (`placed`) | Pasted into the article spine; from now on, edit the article, not this zettel. |
| ⏭️ Later (`later`) | Kept for a future post, not this one. |
| ✂️ Cut (`cut`) | Dropped from this post, but kept on record. |

**`sase_blog_zettel` · `section`**

| Choice | Description |
| --- | --- |
| 🪝 Intro (`intro`) | Why SASE exists: the software factory, the paper behind it, and what came before. |
| 🧱 What is SASE? (`what`) | SASE as a whole: a meta-harness built from many abstractions, before any one part. |
| 📜 Prompt language (macros) (`macros`) | Prompts as a language: macros, alternations, waits, and deterministic control flow. |
| 🤖 Agent CLIs (`the_agent_cli`) | Living with the agent CLIs SASE wraps: installs, usage limits, costs, and retries. |
| 🧠 Memory (`memory`) | How agents remember: memory webs for glossary and decisions, beyond AGENTS.md. |
| 🔁 Turn < Session < Clan < Tribe (`turn`) | SASE's units of agent work, from one provider turn up to swarms, forks, and hijacks. |
| 🚦 Gates (`gate`) | Human checkpoints that end a turn: gate anatomy, answer inputs, and plan gates. |
| 🎨 Artifacts (`plan`) | Durable agent output: plans, beads, artifact links, and audited reads. |
| 🧰 Agent Workbench (`project`) | The workbench around agents: workspaces, commit tags, tool runs, and the machine. |
| ⚙️ Config, Plugins, and Services (`automation`) | How SASE is configured and extended: YAML layers, plugins, jobs, and mentors. |
| 🔍 How I use SASE (`how_i_use_sase`) | My own workflow, from research swarms to the kinds of tokens I spend. |
| 🛑 Why SASE is still NOT ready? (`not_ready`) | Honest limits: complexity, slop, and what still keeps SASE from being ready. |
| 🗑️ What is "AI Slop"? (`slop`) | The kinds of AI slop SASE has produced, and the tools that fight each one. |
| 🔮 Future Work (`future`) | What comes next: evals, goals, remote machines, and features worth deleting. |
| 🏁 Conclusion (`close`) | Where I land: software factories, tree shaking, and an open call to steal the ideas. |

**`subscriptions` · `status`**

| Choice | Description |
| --- | --- |
| ✂️ To cancel (`to_cancel`) | Decided to cancel but not done yet; Bob flags charges that keep coming. |
| 🤔 To decide (`to_decide`) | Still charging and not yet reviewed; decide whether it earns its keep. |
| 💚 Active (`active`) | Reviewed and worth it; we keep paying on purpose. |
| 🚫 Cancelled (`cancelled`) | Cancelled; set the ended date so Bob can flag any later charge. |

**`subscriptions` · `cadence`**

| Choice | Description |
| --- | --- |
| Monthly (`monthly`) | Charged once each calendar month. |
| Every 4 weeks (`four_weekly`) | Charged every 28 days, so 13 times a year, not monthly. |
| Quarterly (`quarterly`) | Charged once every three months. |
| Yearly (`yearly`) | Charged once a year; set renews so the charge isn't a surprise. |

**`subscriptions` · `pricing`**

| Choice | Description |
| --- | --- |
| 📌 Fixed (`fixed`) | The same amount every time; a different charge counts as a price change. |
| 📈 Usage (`variable`) | Billed by usage; Bob averages the last three months and never flags price changes. |

**`word_of_the_day` · `status`**

| Choice | Description |
| --- | --- |
| 🔖 To use (`to_use`) | A candidate word we haven't used as a word of the day yet. |
| 🗣️ Used (`used`) | Already a word of the day; set the date we used it. |

## Sources

**bob-cli** (this checkout, `c0a0c24d`)

- Choice parsing, the closed key sets, and `schema_json`: `src/native/records/schema.rs`
  (`RecordChoice`, `parse_field_kind`, `FIELD_KEYS`, `album_schema_fingerprint`,
  `field_kind_semantic_json`).
- Error findings damaging the index: `src/native/albums/report.rs` (lines 476–480).
- Track page anatomy: `src/native/albums/track_render.rs` (`render_track`).
- Choice ops: `src/native/albums/update/protocol.rs` (`ChoiceDraft`, the parent op
  fields).
- The per-keystroke choices payload: `src/native/capture_parse.rs`
  (`ParseRecordChoice`).
- The `bob-cli-uj.7` commit `a36d67a6`: `src/native/capture_complete/{model,records,render}.rs`.
- Shell completion: `src/native/completion/providers.rs` (`record_sets`).
- Docs: `docs/records.md` (check exit codes, the `create -s` 140-character warning,
  Choice outlines), `docs/capture.md` (record value completion), and `docs/bank.md`
  (subscription semantics).

**The in-flight epic**

- Plan: `plan:202612/album_subtracks.md`.
- Beads: `bob-cli-uj`, `bob-cli-uj.4`, `bob-cli-uj.9`, and `bob-cli-uj.11`, read with
  `sase bead read`.

**bob-plugins** (`13b93e73`)

- Normalizers: `plugins/bob-ledger-tools/src/241l-plugin-album-data.js`.
- Header model: `241u-plugin-album-header-model.js:148-179`.
- Track Card: `249ze-track-card-model.js` and `249zf1-track-card-build.js` (subtitle
  `""` at 444).
- Record Card picker: `242n` and `242o`.
- Schema Card: `241y*` and `242c`.
- Cabinet dek and ghost patterns: `241tc` and `241td`, plus `styles.css`.

**bob-mac-capture** (`52cc0e31`)

- `Sources/BobMacCapture/RecordCardView.swift` (`valueScroller`, row and height
  constants).
- `CapturePanelView.swift` (`CompletionList` and `CompletionRow`, the 252 pt viewport).
- `CaptureCore/CompletionRowContent.swift` (the `.recordValue` mapping).
- `CaptureModels.swift` (`CaptureCompletionCandidate` decoding).

**Vault** (`~/bob`, `d2065ce47`)

- The 8 album notes' frontmatter, and record samples per choice.
- `eat.md`'s body rules.
- `ref/chat/sase_blog_zettel_album_guide.md`, with its source
  `.bob/ref-sources/chat/sase_blog_zettel_album_guide--0ac54b680d7e/source.md`.
- `.bob/ref-sources/chat/abby_adventures_album_plan--f7233c35cf61/source.md`.
- `bob_better_type_descs.md` (`^report-field-value-descs` and `^theme-descs`).

**Decisions read**

- `decisions:album-tracks-are-stored-projections`
- `decisions:mac-capture-is-a-thin-client`
- `decisions:capture-keystrokes-have-latency-budgets`
- `decisions:cabinets-absorb-catalogs-at-render-time`

The decisions roster was also read.

**Figure note.** A Mermaid figure of the lane gates was drafted and rendered twice. It
was dropped because the layout kept drawing a misleading edge, and the §6 table and list
carry the same content.
