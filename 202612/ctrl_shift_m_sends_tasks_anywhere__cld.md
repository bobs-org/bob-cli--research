# Let Ctrl+Shift+M send a task anywhere `>` can

**Design research for bob-cli-16l (`bob.md#^better-ctrl-shift-m`), 25 December 2026. Researcher: cld.**

## Verdict

**Build it. Most of the work is a picker, because the engine already exists.** `bob task merge`
reached every `>` destination yesterday (bob-cli-152). Obsidian just has no way to name them.

> **The picker's filter box is the right-hand side of `>`.** Type `dev` to move the task. Type
> `dev#ideas` to file it as a note under that H2, which is created if it is missing.

Three things to know before planning:

1. **Repairs come first.** I found three defects in `bob task merge` and one in the plugin's
   Undo. Bob also can't merge a task with no block ID, and 262 of your 704 open tasks (37%)
   have none.
2. **Creating the H2 is the normal case.** 22 of your 50 open projects have no H2 besides
   `## Tasks`.
3. **Filing takes about 1.7 s; moving stays instant.** The design has to show that honestly.

## The design

### One key, one box

| You press or type | Result |
| --- | --- |
| `Ctrl+Shift+M`, `sase`, Enter | Moves the task to `sase`, exactly as today |
| `dev#`, or Tab on the `dev` row | Lists dev's sections |
| `dev#fut`, Enter | Files it under `## Future Work` |
| `dev#ideas`, Enter | Creates `## Ideas` and files it there |
| `#fut`, Enter | Files it under a section of **this note** |
| `lab`, Enter | Adds a note to that notebook (`lab#…` for a section) |
| `question/disk`, Enter | Adds a note to that record |
| `db+upg`, Enter | Merges it into that task (`db+upgrade#…` for a drawer) |

Enter does what the highlighted row says. Tab goes one level deeper. Backspace comes back.
Esc, and Ctrl+[ with it, closes. A bare `#` means "this note", as it does in an Obsidian
`[[#heading]]` link; it is the only spelling here that capture doesn't share.

### What you see

```text
┌──────────────────────────────────────────────────────────────┐
│ →  Send task to…                                             │
│    “Try the noodle place” · 2 notes                          │
│ 🔍 dev                                                       │
├──────────────────────────────────────────────────────────────┤
│  STAYS A TASK                                                │
│ ▌ 🛠  dev_plex_hack_patch            WIP            ↪ move ⏎ │
│  BECOMES A NOTE                                              │
│   🏠  dev · this note                           pick section ›│
│   📓  dev_ideas     Dev ideas                        ⤵ note  │
│   📓  dev_tools     Developer tools                  ⤵ note  │
├──────────────────────────────────────────────────────────────┤
│  ⏎ move   ⇥ sections   # this note   esc close               │
└──────────────────────────────────────────────────────────────┘
```

After `dev#`:

```text
│ 🔍 dev#                                                      │
├──────────────────────────────────────────────────────────────┤
│ ▌ ##  Future Work                                    ⤵ note  │
│   ＋  Notes                                   creates section │
├──────────────────────────────────────────────────────────────┤
│  ⤵ Becomes a note in dev › Future Work · 2 notes copied      │
│     The task is cancelled here · leaves BUILD                │
```

- **The verb is on every row, and rows are grouped by it.** Whether the task survives is the one
  thing you must never have to guess.
- **Today's rows stay first.** I tested 155 name prefixes against your vault. Mixing notebooks,
  albums and prose in alphabetically changes the top match for 13. Listing them after today's
  rows changes none, so your habits keep working.
- **Create is a visible row** showing the exact heading. An existing match always ranks above it.
  Text you type with a capital is kept as typed; all-lowercase text becomes Title Case.
- **An empty section list suggests names you already use.** `Future Work` is in 19 of 50 open
  projects and `Notes` in 13.
- **The strip previews the real plan.** It comes from a dry run, so a refusal shows its reason
  before you press Enter. Typing never waits for it.

### After Enter

| | Move | Becomes a note |
| --- | --- | --- |
| Speed | Instant | Shows `Filing…`, then closes; stays open if refused |
| Original | Leaves the note | Cancelled in place, with a link to its new home |
| Cursor | Follows the task | Follows to the new bullet |
| `]s` walk | Parks | Parks |
| Way back | `Ctrl+O` | `Ctrl+O`, plus an **Undo** button |

Following and parking are what `decisions:task-move-never-advances-the-walk` already says this
key does. A count such as `3 Ctrl+Shift+M` sends all four tasks or none. A reading task sent to a
note is linked and stays open, as with `>`.

## Is this a good idea?

**Yes, for sections.** You decide where a task belongs while looking at it, and that is in
Obsidian. Today that means switching to capture and retyping its address.

**My doubt is about breadth.** Your notes hold about 31 merges into tasks. I found two section
entries, and the previous report traced those to a copied old report. Drawers show none. Sections
earn their place because you asked for them by name. The rest are worth having only because one
shared list makes them nearly free. If any destination needs its own code, cut it.

## Changes I made to the request

| # | Change | Why |
| --- | --- | --- |
| 1 | **Match destinations, not syntax.** Sources are the task under the cursor plus a count. | Gathering tasks from several notes is what capture is for. |
| 2 | **`<` is out.** | It creates a new task, which isn't sending one. |
| 3 | **"Another file" means areas, projects, notebooks, prose and records.** | Bob refuses reference, daily and untyped notes. About 700 of your 704 open tasks sit in an area or project, so "the same file" nearly always works. |
| 4 | **No block ID prompt.** Bob adds one in the same write. | Naming a task you are about to retire is wasted effort. |
| 5 | **Moves keep today's code.** | `decisions:reference-parent-is-projected-eagerly` rejected calling bob for moves, to protect speed, unsaved text and one-step undo. |
| 6 | **The title becomes "Send task to…".** | "Move" is no longer always true. |

Change 3 is the one most worth your veto.

## What must be fixed first

I reproduced the first three in scratch vaults with bob `0.10.0+253.g5284715`.

| Problem | Evidence | Fix |
| --- | --- | --- |
| **A task sent to a section or notebook keeps its Today link.** | Into a task: 1 link pruned. Into a section or notebook: 0, and `bob task reconcile` then wants to remove it. The contract says links are pruned and reconcile is a no-op. | The non-task path marks the source cancelled first, so the shared cancel step sees "already closed" and skips the ledger. Prune there too. |
| **The reported landing line is wrong when the write shifts the note.** | Same-note merges reported lines 18 and 22; the bullets were at 25 and 28. | Compute it from the final text. Report one for a notebook's top level too, which has none today. |
| **An exact title can't be created in an area or project.** | `-s '"Future"'` writes the heading `## "Future"`, quotes included. `-s 'ideas for iOS'` becomes `Ideas For Ios`, though the docs say "as typed". | Honour the quotes, as records and notebooks already do. |
| **Undo can miss files.** | From reading the Links-stage code: it saves only the source and target notes, so a pruned Today link would not come back. | Have the dry run list every path it will write, and save those. |

Two additions are also needed:

- **Sources without an ID.** Accept the `note@hex8` key that `bob agents` already uses, and mint
  the ID when writing. The plugins already compute this key.
- **Bob's own headline in the JSON,** so Obsidian and the Mac app use the same words.

## How it fits together

| Part | Source | Measured on apollo |
| --- | --- | --- |
| Note rows | Obsidian's own index, as today | not timed; no `bob` call |
| Section, record and in-note task rows | `bob capture-complete` | 0.01–0.02 s |
| Vault-wide `+task` rows | the same command, after a pause in typing | 0.28–0.35 s |
| Preview | `bob task merge --dry-run` | 0.87–1.11 s |
| Commit | `bob task merge -o` | 1.6–1.7 s on a scratch copy |

Bob's own note list takes about 0.45 s, which is too slow per keystroke, so note rows stay local.
Section rows come from bob because it knows which headings are reserved, and that avoids a second
copy of the rules.

**Reliability rules**

- Save the open notes involved before each preview and commit.
- Pass `-r 10`. The plugin stops waiting after 20 s, but bob waits up to 60 s for a sync to
  finish, so the plugin could kill bob partway through.
- Enter pressed before the preview arrives waits for it, then commits only if it is clean.
- On mobile, or with an older bob, moves still work and note rows are dimmed with the reason.

About 109 of 700 open top-level tasks (16%) would be refused for a section: recurring tasks,
`^prj` tasks, and tasks others wait on. That is a rough text count. The refusals are right, but
they are common enough that the strip must explain them well.

## Alternatives I rejected

| Option | Why not |
| --- | --- |
| A second hotkey for "file as note" | You would have to choose the verb before the place. The place already decides it. |
| Rewrite merging in JavaScript | Instant, but a second engine for a dozen refusals, dated records and notebook stamps. |
| Send moves through bob as well | One engine, but an instant gesture becomes a 1.7 s one. |
| Open Mac Capture with the draft filled in | Leaves Obsidian, works only on the Mac, and I found no link scheme to open it with. |
| One flat list of every section and record | Hundreds of rows, and it breaks today's top matches. |

## Recommended solution

**1. Repair bob (bob-cli).** The four fixes and two additions above, each with a test vector. Fix
the pruning bug even if you build nothing else.

**2. Ship the picker (bob-plugins).** Grouped rows, `#` and Tab, the create row, the preview
strip, follow, park and Undo. Cover sections, notebooks, prose and records.

**3. Add `+task` and `#drawer`.** Same list, same commit. Skip this step if it needs special
cases; the Task Card's Links stage already merges into tasks.

**4. Record the decision:** moves stay in the plugin, everything else goes through
`bob task merge`, and new destinations always rank after move rows.

### Done when

- For every prefix that matches today, the first row and what Enter does are unchanged.
- `#`, a new name, Enter creates the H2 in the same note and leaves the cursor on the new bullet.
- A task with no block ID files with no prompt.
- A Today-linked task leaves today's ledger, and `bob task reconcile` then finds nothing to do.
- Undo restores every touched file byte for byte, or refuses and names the file that changed.
- A refused task leaves the picker open, shows why, and writes nothing.

## Questions for you

| Question | My default |
| --- | --- |
| Should reference, daily or untyped notes be allowed? | **No.** Allowing them later is mostly a bob change. |
| Should the cursor follow a task that became a note? | **Yes**, so the key always behaves one way. |
| Is 1.7 s acceptable for filing? | **Yes.** If it grates, speed up bob; don't fork the engine. |

## Limits

- Times are from apollo (Linux), not your Mac. The commit time is from a copy of the vault's
  Markdown with fresh git history, so real commits may be slower.
- I did not run Obsidian. Plugin behaviour, including the Undo gap, is from reading the source.
- The cause of the pruning bug is from reading the code; the behaviour is reproduced.
- I never wrote to the live vault: only dry runs, completions and text scans. The scratch copies
  are deleted.

**Read for this:** `docs/task-merge.md`, `docs/task-move.md`, `docs/capture.md` (the `>`
section); in bob-navigation-hotkeys `200-filtered-picker-modals.js`,
`640-plugin-notes-and-task-move.js`, `650-plugin-move-commit.js`,
`429a-relation-merge-commit.js`; in bob-ledger-tools `174-plugin-task-merge-api.js`; in bob-cli
`src/native/task_merge/retirement.rs` and `containers.rs`; and
`research:202612/transfer_tasks_into_notes/transfer_tasks_into_notes__final.md`.

**Governing decisions:** `decisions:task-move-never-advances-the-walk`,
`decisions:reference-parent-is-projected-eagerly`, `decisions:notebook-routes-write-notes`,
`decisions:record-section-bullets-select-record-h2s`, `decisions:q-and-ctrl-bracket-mirror-esc`,
`decisions:bob-cli-releases-ride-a-daily-train`.
