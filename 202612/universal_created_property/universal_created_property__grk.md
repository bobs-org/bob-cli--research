# One created instant, two surfaces, a conversion card

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should every note bullet and every task share a creation datetime, and how should `Ctrl+Shift+T` convert among note, requirement, and task, while staying intuitive, reliable, and beautiful? Critique `^universal-create-prop`, adjust requirements where justified, and recommend a solution.
- **Vault task:** `^universal-create-prop` in `~/bob/bob.md` — *All note bullets and tasks should use the same (`create`?) property for their creation datetime!* Sub-bullet: rework `Ctrl+Shift+T` to prompt for action (split out a task, convert to a note, or convert a note bullet to a task requirement). Links: `^revert-datetime-notes` (canceled 2026-12-14: the datetime prefix is useful for agents) • `^datetime-shorthands` (done).
- **Immediate predecessors:** `^note-bullet-datetimes` (done, epic `bob-cli-xq`, `plan:202612/note_bullet_datetimes.md`) stamps notes added to an existing task as `*YYYY-MM-DD HH:MM* — `. `^datetime-shorthands` (done, `plan:202612/datetime_shorthands.md`) shows that lead as `16:39` today and `Dec 8` later. The 2026-12-13 screenshot `~/bob/img/20261213_164038.png` is the *before*: a red box around a full `2026-12-13 16:39` on a Notes drawer line.
- **Related, out of this task:** blocked `^task-props-use-time` (put times on task date fields); blocked “Start adding create date to any captured note” except Pomodoro `%n` sub-bullets; file-level frontmatter `created:`.
- **Evidence:** vault census 2026-12-14 over 8,126 Markdown files under `~/bob`; `src/native/note_stamp.rs`; `src/native/capture/sub_bullet.rs` `stamp_note_block`; `src/native/task_split/plan.rs` (new task is `[created:: today]`); `src/native/task_block_layout/writers.rs` `toggle_note_req` (`Ctrl+]`); `src/native/notebooks/scan.rs` `latest_created_date`; `src/native/capture/notebook_create.rs` `format_note_line`; bob-plugins `plugins/bob-navigation-hotkeys/src/653-plugin-task-split.js`; contracts `docs/date-marks.md`, `docs/capture.md#task-note-stamps`, `docs/task-split.md`, `docs/task-requirements.md` §5–§6, `docs/task-anatomy.md`, `docs/reference/vault-format.md`, `docs/reference/plugins/property-editor.md` (created-to-datetime warning), `docs/reference/plugins/task-status-cycler.md` (`Ctrl+]`, `o`/`O` stamps). Glossary: note-bullet, property-card, task-split, task-requirement, task-drawer, work-log, notebook, notebook-card. Decisions: `task-block-anatomy`, `task-log-entries-are-stamped-at-write`, `capture-bullets-mirror-the-task-block`, `task-reqs-are-met-with-their-task`, `mac-capture-is-a-thin-client`, `card-editors-cover-authored-type-fields`, `fresh-confirms-at-birth`, `drawers-keep-their-names`.
- **Date of evidence:** 2026-12-14. bob-cli HEAD `48ca45adc`; bob-plugins HEAD `e0fd2b8e9`.
- **Peer reports:** not consulted (per swarm instructions).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans, Puppeteer `--no-sandbox`.

| Figure | Size | Fit |
| --- | --- | --- |
| Where creation time lives today | 840.282 × 756 px | 77.7% |
| What Ctrl+Shift+T should do | 805.31 × 498 px | 81.1% |

## Bottom line

**Yes — do the spirit of this task. Do not do the letter of “one stored property named `create`.”**

The vault already has a created instant. It wears two encodings on purpose:

| Role | Stored bytes | Display | Precision | Count today |
| --- | --- | --- | --- | --- |
| Task identity | trailing `[created::YYYY-MM-DD]` | quiet plus glyph `+ yesterday` | calendar day | **5,920** task fields, **zero** with a time |
| Proto-task / notebook note | same trailing field | same plus glyph | calendar day | **306** non-task fields (13 of them in real notebooks) |
| Later task note | leading `*YYYY-MM-DD HH:MM* — ` | `16:39` today, `Dec 8` later | minute | **1,598** note stamps |
| Work / Rotten / Schedule log | same italic lead | same shorthand | minute | **839** log stamps |
| Birth note (written with a new task) | none | inherits the task’s `+` day | — | by construction |
| File | YAML `created:` | Property Card foot | datetime | **1,237** notes |

The right design is **one semantic `created` instant, two role-appropriate surfaces, and a lossless conversion map**. Tasks keep the trailing day field. Notes keep (and, on notebooks, *adopt*) the leading minute stamp. `Ctrl+Shift+T` stays the promotion-to-task key. On a *single cursor sitting on a note*, it opens a small conversion card whose default is today’s split. `Ctrl+]` stays the instant note ↔ requirement toggle. Do not rename `created` to `create`. Do not put times on task `[created::]` in this task. Do not prompt on the counted, visual, or requirement-carry paths.

That is the design that is already beautiful on disk. The 2026-12-13 screenshot is why the shorthand exists: sixteen characters of digits in front of every thought is the thing to hide, not the thing to replace with a Dataview pill.

## Critique of the plan

The plan as stated, two bullets:

1. All note bullets and tasks use the same (`create`?) property for their creation datetime.
2. `Ctrl+Shift+T` prompts for action: split out a task, convert to a note, or convert a note bullet to a requirement.

**The idea is good.** Two days of work just gave later notes a minute and a shorthand. Canceling `^revert-datetime-notes` said the quiet part out loud: agents (and Bryan) want to see which notes are newest. Split, carry, `Ctrl+]`, and notebook capture each speak a different dialect of “when was this born,” so a thought that changes role loses its age. Unifying the *instant* so conversion cannot forget it is the real job.

**The letter over-unifies storage.** `[created::]` and the italic lead are not two names for one field. They are two display languages that date-marks already treats as different families (`docs/date-marks.md`):

- Task dates are **trailing, date-only, glyph + calendar label**. A datetime in `[created::]` is a **dashed orange repair flag**, because Tasks 8.4.0 and `api.dateMarks` v1 are dates-only. The property editor already warns that converting frontmatter `created` to datetime can strip offsets.
- Note and log leads are **leading, minute-precision, no glyph**. Today shows the time; any other day shows the day. Copy still yields the full datetime. Plugins-off still reads as a journal.

Collapsing notes onto `[created:: datetime]` would put a repair pill on every later note and move the time from the start of the sentence to a trailing chip. Collapsing tasks onto italic leads would put `*2026-12-14 08:28* — Buy milk` on every `#task` line, hide `created` from Tasks queries, and break 5,920 plus-marks. Either collapse fights `decisions:task-block-anatomy` (a task line is an identity; a note bullet is prose) and `decisions:task-log-entries-are-stamped-at-write` (logs already share the italic minute, and they must not grow a `created` field).

**The parenthetical `create?` is a bad rename.** `created` is the Tasks / Dataview / date-marks / Property Card / notebook-card key. File YAML already uses `created:`. Renaming the inline field to the verb `create` does not disambiguate the file property; it breaks every reader that already knows the participle. A vault-wide rewrite of 5,920 task lines plus 306 note fields plus the date-marks field list is cost with no new information.

**`Ctrl+Shift+T` is already a complete promotion gesture.** `docs/task-split.md` and Navigation Hotkeys `split-bullets-into-tasks` (`Ctrl+Shift+T`, with a physical-keydown fallback because core Obsidian claims `Mod+Shift+T`) split a note, carry a requirement, and open a Tab-mark picker on a task line or drawer title. Counted `N<Ctrl+Shift+T>` and visual selection split immediately. Requirement tooltips already teach `Ctrl+Shift+T own task`. A blocking prompt on that hot path would tax the gesture Bryan uses when a bullet “grew into real work.”

**Convert-to-requirement already has a key.** `Ctrl+]` is `toggle_note_req`: note → requirement (depth-1 lands at the end of the reqs zone, first req scoops loose notes into `NOTES`); requirement → note (depth-1 files into `NOTES`). Putting that choice on `Ctrl+Shift+T` as well is discoverability, not a new writer. Folding it *into* `Ctrl+Shift+T` and retiring `Ctrl+]` would slow a toggle that is currently one chord.

**Convert-to-note on a `#task` line is not a sibling of split.** Split is the inverse of merge (`docs/task-split.md`). Demoting a task with requirements, logs, and links is `bob task merge` territory, not a one-key rewrite of the headline. A leaf-task demote is conceivable; it is not what the split contract, the picker, or the requirement-carry path do today.

**Birth notes should not grow their own stamp.** Notes written in the same draft that creates their task are unstamped by contract (`docs/capture.md#task-note-stamps`). They inherit the task’s `[created::]` day. Stamping them would duplicate `+ today` as `16:39 —` on every child of a new capture, which is noise. The blocked “create date to any captured note” task is the place to argue that, and even there Pomodoro `%n`, Gap Notes, and Google-owned event description bullets stay exempt.

**Drawer glossary and note-bullet glossary already disagree, and that is a clue.** `glossary:task-drawer` says drawer entries have no `created` field. `glossary:note-bullet` says a note bullet may carry `[created::]` *and* that a later note leads with the italic stamp. The later-note rule won on disk (1,598 stamps). Drawer entries should not grow trailing `[created::]` pills.

## What I would take instead

Keep two encodings. Add one reader. Add one conversion card, and only where the action is actually ambiguous.

### 1. One semantic instant

Every Bob writer and reader that cares about age goes through one helper, conceptually:

```text
created_instant(line) ->
  { date: YYYY-MM-DD,
    time: Option<HH:MM>,   // None for date-only identity
    source: created_field | italic_lead | inherited }
```

- A canonical italic lead (signed or not) yields its date and time.
- A trailing `[created::]` yields its date, and a time only if one is already stored (today: never, on 5,920 tasks).
- A birth note under a `#task` yields the owner’s `[created::]` as `inherited`.
- Logs use the same italic parser they already share with notes (`src/native/note_stamp.rs` reuses `task_log_stamp`). They are history rows, not created-identity.

Notebook Card’s `latest_created_date` already accepts a time suffix and then throws it away (`src/native/notebooks/scan.rs`). Extend it to italic leads so a notebook that migrates to stamps still reports “newest dated note.”

### 2. Role picks the surface

**Tasks, Future Work proto-tasks, and other identity bullets** keep trailing `[created::YYYY-MM-DD]`. Date-marks keep the quiet plus. Writers still emit a calendar day. This task does not implement `^task-props-use-time`.

**Note bullets** keep the leading italic minute. Capture onto an existing task, `Ctrl+Shift+O`, finished `o`/`O`, clipboard rows, and agent-signed notes already do this. New *notebook* top-level notes should too: write `*YYYY-MM-DD HH:MM* — ` instead of `[created::{date}]` (`src/native/capture/notebook_create.rs` `format_note_line`). Leave legacy `[created::]` readable. Nested notebook detail stays unstamped, matching nested task-note children.

**Logs** stay italic minutes (`decisions:task-log-entries-are-stamped-at-write`). They never gain `[created::]`.

**Birth notes** stay unstamped.

That is the unification among *notes*: every authored note that is not born with its task reads as a journal. Tasks remain identities.

![Where creation time lives today: task lines and Future Work use a trailing created date; later notes and logs use a leading italic minute; birth notes inherit the task day.](today_encodings.png)

**Caption.** A `#task` line and a Future Work or notebook bullet store a trailing created *date*. A note added after the task exists, and a Work or Rotten log row, store a leading italic *minute*. A note written with a new task has no stamp of its own.

### 3. Conversion preserves what the destination can hold

| From → to | What travels | What is new |
| --- | --- | --- |
| Note → task (split) | Title with stamp stripped (`strip_note_stamp`, already). Children byte-for-byte. | New `#task` line with `[created:: today]` so it still enters NEW (no `fresh` stamp, `decisions:fresh-confirms-at-birth`). The thought became work *today*. |
| Requirement → task (carry) | Same as split. | `[created:: today]`. Same NEW rule. |
| Note → requirement (`Ctrl+]`, or `r` on the card) | The italic lead stays on the line. | Checkbox. Depth-1 moves to the reqs zone. |
| Requirement → note (`Ctrl+]`) | The italic lead stays. | Depth-1 files into `NOTES`. |
| Task → note | Out of this task. That is merge / demote, with logs and reqs to place. | — |
| Notebook `[created:: date]` → stamp | Date becomes `YYYY-MM-DD 00:00` (date-marks already treats `00:00` as “no time given”). | Leading shorthand. |

Split’s current `today` is correct, not a bug. NEW membership is “no `[fresh::]`”, not “created equals today.” We still write today because `+ today` on a brand-new task is the honest identity: Bryan just promoted it. Idea age remains in git and in any sibling stamps that were not the split line. Do not copy the note’s December 8 into `[created::]` or the plus-mark will claim a six-day-old task that was born this minute.

### 4. `Ctrl+Shift+T` becomes a card only on an ambiguous note

The only line where split and “make a requirement” are both legal is a **note bullet under a single cursor**. That is the prompt the vault asked for.

![Ctrl+Shift+T opens a conversion card only for a single cursor on a note; counted notes split now, requirements carry now, task lines keep the picker.](conversion_routing.png)

**Caption.** A single cursor on a note opens a conversion card whose Enter still splits. Counted or visual notes split immediately. A requirement still carries immediately. A task line or drawer still opens the Tab-mark picker. Managed and log rows still refuse.

**The card** is a successor-offer sibling, not Command Mode and not a fuzzy SuggestModal:

```text
┌ Role ─────────────────────────────────────────┐
│  16:39 — Ping Alice about the cutover         │
│                                               │
│  ▶  s   Split into its own task               │
│         becomes  ◯ Ping Alice…  + today       │
│     r   Make a requirement of this task       │
│         becomes  ◇ Ping Alice…                │
│                                               │
│  Enter splits · r req · Esc cancel            │
└───────────────────────────────────────────────┘
```

Rules that keep it beautiful and fast:

- **Enter is split.** Muscle memory from today’s `Ctrl+Shift+T` survives. The card is a heads-up, not a speed bump.
- **`r` is make-requirement**, the same writer as `Ctrl+]`. `Ctrl+]` itself stays.
- **Live “becomes” preview** uses the real marks: plus glyph on the new task, diamond on the new req, stamp shorthand on the source. No raw `[created::]` in the preview.
- **One undo step**, same as today’s split and today’s `Ctrl+]`.
- **Counted, visual, and requirement-carry stay prompt-free.** `3Ctrl+Shift+T` must not open three cards.
- **Task line / drawer title keep the Tab-mark picker.** That *is* already the prompt for “which bullets become tasks.”
- **No “convert this `#task` to a note” row.** Teaching copy can name merge if someone hits the chord on a headline with no splittable children (`split_already_task`).

Mac Capture does not gain a twin of this card. `decisions:mac-capture-is-a-thin-client`: the app never plans vault edits. Split remains an Obsidian + `bob task split` gesture.

## Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — Keep the key name `created`. Never `create`.** Tasks, Dataview, date-marks, the Property Card foot, and Notebook Card newest-date already speak `created`. A rename is a vault-wide rewrite of 5,920+ lines for a verb that reads worse.

**ADJ-2 — One semantic instant, two stored surfaces.** Do not migrate later notes onto `[created::]`. Do not migrate tasks onto italic leads. Date-marks already forbids datetimes in the identity fields (repair flag). Stamp shorthands already make the journal form quiet.

**ADJ-3 — Day for identities, minute for utterances.** A task is GTD-grained: `+ yesterday` is the right resolution. Several notes on one task in one afternoon need minutes. That split is why 5,920 task fields have times **zero** times, and why 1,598 later notes have minutes.

**ADJ-4 — Do not put times on task `[created::]` here.** That is blocked `^task-props-use-time`, and it cannot land until date-marks and Tasks query results accept datetimes. Bundling it would turn a conversion epic into a date-marks epic.

**ADJ-5 — Birth notes stay unstamped.** They inherit the task’s created day. Stamping them duplicates identity as a journal lead. The blocked “create date to any captured note” task is a follow-up, and even there `%n`, Gap Notes, and event-description bullets stay exempt.

**ADJ-6 — Split and carry still write `[created:: today]`.** Becoming a task is a new identity. NEW still works because the new line has no `[fresh::]`. Copying the note’s stamp date onto `[created::]` would make a just-promoted task look days old.

**ADJ-7 — Prompt only on a single-cursor note.** Requirement carry stays immediate. `Ctrl+]` stays the instant note ↔ req toggle. Task-line `Ctrl+Shift+T` stays the picker.

**ADJ-8 — Counted and visual selection never open the card.** They split (or carry) now, as today.

**ADJ-9 — “Convert to note” on a `#task` headline is out of scope.** That is merge/demote. The card’s “convert to note” is the existing requirement → note writer, reached from `Ctrl+]`, not from `Ctrl+Shift+T`.

**ADJ-10 — New notebook notes use the italic stamp.** That is the real “all note bullets look the same.” Dual-read legacy `[created::]` so 13 existing notebook dates and 293 Future Work proto-task dates keep working. Future Work bullets stay identity fields: they are waiting to become tasks, and `+ Jun 5` is the right chip.

**ADJ-11 — Logs are not created-identity.** They already share the stamp grammar. Do not give Work Log rows `[created::]`.

**ADJ-12 — File YAML `created:` is not this property.** The Property Card foot and `card-editors-cover-authored-type-fields` (generic keys include `created`) stay file-level. Inline task `[created::]` and note stamps do not write YAML.

**ADJ-13 — No backfill.** `docs/capture.md#task-note-stamps` and `decisions:task-log-entries-are-stamped-at-write` already refuse backfill. Older notes without a lead stay valid. The reader reports `None` and UI simply has no shorthand.

**ADJ-14 — Plugin twins copy vectors; bob-cli owns the planner.** Split already has a JS twin against `tests/fixtures/task_split`. The conversion card calls that planner plus `toggle_note_req`. Do not re-parse anatomy in the plugin. `decisions:mac-capture-is-a-thin-client` still holds.

## Recommended solution

Ship this as two small phases, then a card phase. Do not open a storage-migration epic.

### Phase A — Shared reader, conversion map, docs

1. Lift `created_instant` next to `note_stamp.rs` (or as methods on the existing classifiers). Vectors: italic lead, signed lead, `[created:: date]`, `[created:: date time]` (parse, even though writers do not emit it), inherited birth note, log row (italic, `source` distinct), malformed.
2. Teach Notebook Card / `latest_created_date` to see italic leads.
3. Contract a short “Created instant” subsection in `docs/date-marks.md` and a pointer from `docs/capture.md#task-note-stamps`: same instant, two surfaces, split writes today, `Ctrl+]` keeps the lead.
4. Glossary: note-bullet already mentions both forms; add one sentence that they are one instant. Task-drawer keeps “no `created` field.” Do not invent a `create` key.

No vault rewrite. No `feat!`.

### Phase B — Notebook notes stamp like task notes

1. `format_note_line` in `notebook_create.rs` writes the italic lead for top-level notes and clip rows (`stamp: true` today means `[created::]`). Nested detail stays plain.
2. Capture preview and JSON `task_line` show the stamped bytes, matching task-note stamps.
3. Dual-read `[created::]` forever. No migration command in this phase. Optional later: a tidy that rewrites notebook `[created:: date]` to `*date 00:00* — ` would be a separate, previewed vault rewrite; do not sneak it in.
4. Tests: a `@nb` note at 15:02 is `*2026-12-14 15:02* — …`; a date-colon backdate still works; Notebook Card newest-date still finds it.

This is the beauty win among notes: a notebook reads like the Notes drawer, `08:28 —` today and `Dec 14 —` tomorrow, instead of a trailing `+ today` on prose.

### Phase C — Conversion card on `Ctrl+Shift+T`

1. Keep command id `split-bullets-into-tasks` and the chord. Add a card only when: Markdown, Vim normal, single cursor, classifier says `note`, not counted, not visual, parent chain reaches a `#task` (or a section bullet, which only offers Split).
2. Default row Split; `s` / Enter / the highlighted row commit split through today’s `api.taskSplit`. `r` commits `toggle_note_req` in the same undo family. Esc / `q` / `Ctrl+[` close with nothing written (`decisions:q-and-ctrl-bracket-mirror-esc` already covers that family).
3. Preview bytes come from a dry-run of the same planners. Show display forms, not raw fields.
4. Requirement lines, task lines, drawers, counted, and visual: **zero behavior change**.
5. Copy: reuse split notices. Card title `Role`. Footer `Enter splits · r req · Esc cancel`.
6. Vectors for “card shown / not shown” next to the split fixtures. A plugin screenshot golden for the card in light and dark, Live Preview only.

### Out of scope (do not let them onto the bead)

- Renaming `created` → `create`
- Datetimes in `[created::]` / `^task-props-use-time`
- Backfilling old notes
- Demoting a `#task` to a note
- Stamping birth notes, `%n`, Gap Notes, event descriptions
- A Mac Capture conversion card
- Changing `bob --version`, JSON `bob_version`, or schema_version

### Why this is the beautiful one

The screenshot in `^datetime-shorthands` already picked the journal aesthetic: time at the front of a thought, muted, tabular, no icon. The date-marks contract already picked the identity aesthetic: a quiet plus at the end of a task. Forcing those through one byte form would make one of them ugly. A conversion card that *previews both languages* (`16:39 —` becoming `◯ … + today`, or `◇ …` keeping the lead) teaches the rule every time Bryan promotes a thought, without a lecture and without slowing the experts.

Reliability is the shared reader plus the existing planners. Intuition is Enter-still-splits. Beauty is leaving the two surfaces that already work, and using the card as the only new chrome.

## Risks

- **Card fatigue.** Mitigated by ADJ-7 and ADJ-8: one cursor, notes only, Enter = split.
- **`Ctrl+]` and `r` both make a req.** That is intentional teaching, like `Ctrl+Shift+P` then `b` versus `Ctrl+Shift+B`. Do not delete `Ctrl+]`.
- **Notebook stamp vs Future Work.** Future Work bullets in `bob.md` are proto-tasks with `[created::]`; they must not be rewritten as journal leads or they will look like Notes drawer rows while still sitting in a project body. Phase B is notebook *routes* (`type: [[notebook]]`), not every non-task `[created::]`.
- **Date-marks midnight rollover** already covers stamps and plus-marks. The card preview must use the same label grammar so `yesterday` on a note and `+ yesterday` on a task agree (`docs/date-marks.md` already requires that).
- **Release train.** No `feat!` if JSON grows an additive `created_instant` on split dry-run. A contract break would be renaming the field or changing `[created::]` to a datetime.

## Decision citations

- `decisions:task-block-anatomy` — notes are the remainder class; only they wear the dot; stamps do not change role.
- `decisions:task-log-entries-are-stamped-at-write` — logs already own the italic minute; do not give them `[created::]`.
- `decisions:capture-bullets-mirror-the-task-block` — a first-level capture bullet is the child it writes; later notes already stamp at that position.
- `decisions:task-reqs-are-met-with-their-task` — `Ctrl+]` / carry / close-card already convert reqs; do not invent a second req identity.
- `decisions:fresh-confirms-at-birth` — default new tasks stay unstamped so NEW remains the safety net; split’s `[created:: today]` plus no `fresh` is that rule.
- `decisions:mac-capture-is-a-thin-client` — no Mac-side conversion planner.
- `decisions:card-editors-cover-authored-type-fields` — file `created` stays on the Property Card; this task does not retarget YAML.
- `decisions:drawers-keep-their-names` — drawer entries are notes; they take italic stamps, not a `created` field on the header.
