---
title: "Question album: replace topic and area with root"
task: "bob.md ^q-area-to-root"
bead: bob-cli-15o
researcher: cld
date: 2026-12-24
---

# Question album: replace `topic` and `area` with `root`

> **Task (`bob.md#^q-area-to-root`):** drop the question album's `topic` field, replace its
> `area` field with `root`, and fill `root` from the question task when it closes. The goal is
> to close agent-answered questions without picking a topic.

## TL;DR

1. **Do it, and do it now.** Bob already knows a task's root parent, so filing needs no
   choice. The album holds only 4 records, so the migration will never be cheaper.
2. **The reason given is weaker than stated.** Of the 3 questions filed from tasks, only 1 has
   a topic equal to its task's root parent. The better reason is that the root is free, always
   up to date, and precise enough.
3. **Removing the topic does not reach the goal by itself.** In capture, a bare
   `!sase_bob:pair` on an answered question would still be refused, now with nothing left to
   fill in. The plan needs one extra rule: a complete form files itself on that close.
4. **The hidden cost is grouping.** The album's index can only group by a choices field. With
   `topic` gone it becomes one flat list unless the index learns to group by `root`.
5. **Recommendation:** add a field kind, `values: root`, and let a root album carry either
   `area` or `root`. Leave `podcasts` and `quotes` on `area`.

## 1. Is the premise true?

These are all five question tasks in the vault today:

| Question task | Root parent | Topic picked | Match |
| --- | --- | --- | --- |
| `bob#^q-gmail-task-cancel-archive` | `bob` | `bob` | Exact |
| `sase_bob#^q-sase-gateway-on-mac` | `sase_bob` | `bob` | Different project, both under `dev` |
| `dev#^disk-athena-failure-predict` | `dev` | `fleet` | Root is broader |
| `sase_bob#^q-question-task-edits` | `sase_bob` | Answered, not filed | |
| `sase_bob#^critique-sase-recipes` | `sase_bob` | Answered, not filed | |

The fourth record, `legends` (topic `paperclip`), was captured directly and has no task.

Three filed questions is a tiny sample, but it does not show "almost always equivalent". It
shows that the root is a **reasonable, sometimes broader** place to file. That is enough:

- **Area alone is not enough.** All four records have the area `dev`. Grouped by area they form
  one pile; grouped by root, the five tasks above form three groups.
- **This will keep mattering.** Of the 411 open-note tasks created in November and December,
  301 (73%) sit under `dev`, split across `bob`, `sase`, `sase_blog`, `sase_bob`, and `dev`
  itself. (Archived tasks are not counted.)
- **A finer group is still possible.** To get `fleet` back, make it a root project and put
  `[root:: fleet]` on the task. Bob already honours that field.

## 2. Critique

**For the change**

- Topics are a hand-kept copy of the project tree. The vault has about 23 open root notes, not
  counting inboxes, and each would eventually need its own topic, label, sentence, and area rule.
- Today's suggested topic is a guess. The Answer Card preselects the most recently used topic in
  the question's area. All four topics are under `dev`, so a `bob` question can open with `fleet`
  already chosen, and one `Enter` files it there.
- `decisions:questions-file-before-done` already names the required topic as the first thing to
  drop if the album does not earn its cost.
- `root: "[[bob]]"` is a real link, so a project's backlinks show its questions. `topic: bob`
  is only a word.
- The name fits. A task's `[root:: NOTE]` field already means "the note Bob reports this under".

**Against it, or missing from the task**

- **"Replace `area`" is the expensive half.** Dropping `topic` mostly touches question code.
  Dropping `area` breaks the rule that every root album has an `area` field
  (`decisions:root-albums-hang-from-vault-root`), which the walk, Area Card rows, schema
  editor, and record checks all rely on.
- **Inbox questions have no useful root.** `mac_inbox` is technically its own root parent, but
  filing an answer there is worthless. Something must still ask in that case.
- **Some things are lost:** topic labels and emoji, the four `question/tracks/topic/` reading
  pages (track pages exist only for choices fields), and subjects finer than a project.

## 3. What the code does today

| Finding | Where | Consequence |
| --- | --- | --- |
| Bob resolves a task's root parent, including `[root::]` and archived tasks | `HomeResolver::home_for_task`, `src/native/pomodoro_homes/resolve.rs` | Reuse it. Do not write a second root rule |
| Filing uses the *nearest area* and ignores `[root::]` | `questions/lookup.rs`, `nearest_area` | This is the call to replace |
| A new record always needs a named topic; the default is only a suggestion | `choose_topic` in `questions/file.rs` | This is the friction to remove |
| A bare `!note:id` never plans a filing; it skips items without answer bullets | `capture/question_answer.rs`, `DraftQuestions::file` | A complete form would still be refused |
| The suggested draft edit is empty when nothing is missing | `DraftEdit::new` in `questions/draft.rs` (`slots.first()?`) | Mac Capture would show no **Fill In** action, only Bob's error |
| The walk can group by area; the index cannot (`allow_area: false`) | `albums/mod.rs` | Needs work, or the index goes flat |
| `area` is locked on root albums, and a filled field cannot be removed or change kind | `albums/update/ops.rs`, `docs/records.md` | `bob albums update` cannot do this migration |
| Every reader of a note's `root:` key that I found reacts only to `true` | `pomodoro_homes/facts.rs`; three readers in bob-ledger-tools, one in task-status-cycler | A link value on a record is safe beside `root: true` on a project |

I tested two schema shapes with the installed `bob` in a scratch vault:

- **`values: root` on today's `bob`:** `album_schema_invalid`, three errors, index left
  unchanged. An old host stops safely instead of rewriting anything.
- **`topic` removed, `area` kept:** valid, but `group_field` is null and all four records land
  in one walk group, `dev`.

## 4. Options

| | Option | Reaches the goal | Cost | Verdict |
| --- | --- | --- | --- | --- |
| A | **Automatic topic.** Keep the schema. With no topic named, use or create one from the root note | Yes, with the bare-close rule | Lowest: filing code only, no migration | Best fallback. Keeps the duplicate project list and fills it with empty descriptions |
| B | **Drop `topic`, keep `area`** | Yes, with the bare-close rule | Low | No. One `dev` pile |
| C | **Keep `area`, add `root` as an ordinary link** | Yes, with the bare-close rule | Low to medium. This schema already validates | No. Two stored facts that can disagree, and still no grouping by root |
| D | **New kind `values: root`, replacing both** | Yes, with the bare-close rule | Medium: three repositories and a migration | **Recommended** |
| E | **Let `values: area` accept projects** | Yes, with the bare-close rule | Medium | No. A field called `area` would hold `[[bob]]`, and the other two albums would loosen too |

**Why D over A.** A is a fair choice if you want this in one small change. But A keeps the field
you asked to remove, and every question filed under it adds migration work later.

**Size of D.** `FieldKind::Area` appears 38 times in 16 bob-cli source files (tests included),
and most of those need a matching `root` case. The question code mentions `topic` on 273 source
lines and 93 test lines; much of that is deleted, not rewritten.

## 5. Changes to the requirements

These are my adjustments. Items 1 to 4 are needed for the goal; 5 to 7 limit the scope.

1. **CHANGED: "root area/project note" means the task's root parent.** It honours
   `[root:: NOTE]`. A question in the sub-project `bob_git` files under `[[bob]]`. The record's
   `Answers [[…]]` link still shows the exact task.
2. **ADDED: a bare close files the answer.** When one question has an answer and nothing is
   missing, `!note:id` writes the record and the Done mark together.
3. **ADDED: inbox and unfiled questions still ask.** Bob lists open root notes and preselects
   none. Setting `[root::]` on the task, or moving it, also works.
4. **ADDED: the index groups by `root`.** Otherwise `question.md` loses its headings.
5. **ADDED: the root can be overridden** when closing, and a record keeps the root it has when
   it is filed again.
6. **NARROWED: only the question album changes.** `podcasts` and `quotes` have no task to take a
   root from, and an area suits them.
7. **NOT CHANGED: several questions at once still refuse.** Closing a whole Pomodoro should not
   file agent answers you have not read. Agents still cannot file.

## 6. Recommended solution

### The field

```yaml
root:
  label: Root
  description: The area or root project this question belongs to.
  values: root
  required: true
```

| Rule | Behaviour |
| --- | --- |
| Accepted | A non-inbox area, or a project that is its own root parent, open or closed |
| Offered in menus | Open ones only |
| Refused on write | Inboxes, `root.md`, and sub-projects; the message names the right root |
| Project later moved under another | The record stays valid, with a **warning**. Restructuring projects must not break old answers |
| Root album rule | Exactly one of `area: {values: area}` or `root: {values: root}`, required and single |
| Walk and index order | Areas in outline order, each followed by its root projects. `root` is the default grouping |
| Area Card rows | Count each record under the nearest area of its root, worked out when read. No stored `area` |

### Filing

- `bob questions file LOCATOR` works with no other option. `-r/--root NOTE` overrides;
  `-t/--topic` and `-D/--topic-description` go away.
- In a draft, `- root:: sase` replaces `- topic:: sase`.
- In the form, `root` and `roots[]` replace `topic`, `topics[]`, and `new_topic`. `missing[]` gets
  `root` in place of `topic` and `topic_description`. `root` should say where it came from:
  `task`, `note`, `input`, or `record`.
- These break the CLI and JSON contracts, so the commit needs `!`.

### What you would see

| Surface | Close of an agent-answered question |
| --- | --- |
| Obsidian | `Ctrl+Enter` opens the Answer Card already complete, showing `files under bob`. `Enter` files and closes |
| Capture | `!sase_bob:pair` previews the record. `Return` files and closes |
| `bob agents accept` in a terminal | Still asks you to file first, but the printed command now works as is, with no `TOPIC` to fill in |

Keep the Answer Card even when nothing is missing. It costs one `Enter`, and it is the moment
you accept the agent's text.

### Order of work

1. **bob-cli, albums:** the `root` kind, the either-or root album rule, walk and index grouping,
   Area Card rows, and a new capability flag for clients.
2. **bob-cli, questions:** root from the task, the new form, the bare close, and docs.
3. **Clients:** the Answer, Record, and Schema Cards in bob-plugins; the question form and Record
   Card in Mac Capture.
4. **Switch over** once every host and plugin is current. `scripts/dev/bob-host-currency` can
   check this.
5. **Memory:** a decision record that partly supersedes `questions-file-before-done` and
   `root-albums-hang-from-vault-root`, plus the Root Album glossary entry.

Do not support both schemas at once. Between steps 2 and 4 a close would refuse with
`question_album_invalid`, and an old Answer Card would ask for an update. Both leave the question
open and write nothing, so keep steps 2 to 4 close together.

### The migration

It is small enough to edit by hand in one vault commit. Agents may not edit the vault under this
bead, so it needs you or an approval gate.

| Record | New `root` |
| --- | --- |
| Does canceling a gmail task… | `[[bob]]` |
| Do I need the sase gateway… | `[[sase_bob]]` |
| How much longer… root disk on athena | `[[dev]]` |
| Legends | **Your call.** `[[job_2026]]`, the root of `job_2026_paperclip`, or `[[sase]]` |

In the same commit, remove `topic`, `area`, and `walk_by: topic` from `question.md`, and regroup
the three views in `question.base` by `root`. Then `bob albums sync` rebuilds the index and walk
lines and deletes the old topic pages it wrote.

## 7. Open questions, with defaults

| Question | Default |
| --- | --- |
| Should Obsidian skip the card when nothing is missing? | **No.** Revisit if you never edit anything on it |
| Should closing a whole Pomodoro file its answered questions? | **No.** Those answers may be unread |
| Should Project Cards list their questions, as Area Cards do? | **Later.** Backlinks cover it for now |
| Should there be an optional `topic` for finer subjects? | **No.** Use a root project, or search |

**What would change my mind:** if grouping by `root` proves much larger than the 38 call sites
suggest, ship option A first. It delivers the goal without touching albums, at the price of a
later migration.

## 8. How this was checked

- **Read in the vault:** all question tasks, all four records, `question.md`, `question.base`,
  and the other root albums. My script worked out root parents and task counts from the notes'
  frontmatter; `bob`'s own root menu confirmed `bob` and `sase_bob`.
- **Ran in a scratch vault:** `bob albums check` and `bob albums list` on the schema shapes in §3.
- **Read in source, not run:** the bare-close refusal and the empty draft edit. Filing refuses
  agents, so I could not run it. An implementer should start with a failing test for this.
- **From the docs, not run:** that the index goes flat, and that sync deletes the old topic pages.
- **Not checked:** the `sase-bob` repository, how the cards look, and whether Obsidian's built-in
  Properties view objects to `root` being a checkbox on `sase_blog` and a link on records.
