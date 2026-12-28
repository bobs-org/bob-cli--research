# Should a "closed after" link close a task when another task closes?

*2026-12-28 · answers `bob-cli-194` (`bob.md#^closed-after`) · research only, nothing is built yet*

**Build it, with four changes to the request.** It fills a real gap: today your only choice is to
close the first task early with `implemented by`, and 16 of the 364 tasks you closed with that label
or `verified by` were waiting on work that was later cancelled.

The best way to build it is small. Bob already closes a task's embedded subtasks along with it, even
across notes. A "closed after" link should be a second way to join that same group, not a new kind of
close.

## What you would see

You link a report's reading task to the agent task, and pick `closed after`:

```text
closed after    ✓ completes later
It is finished when the other task is, and closes with it.
────────────────────────────────────────────────────────
✓ Completes “Read the report” when “Build it” is done · stays open until then
```

Nothing happens yet. Later you close the agent task the way you always do, and Bob reports both:

```text
✓ completed [ ] → [x] Build it  impl.md ^t
    [ ] → [x] Read the report  refs.md ^s · closed after “Build it”
```

If Bob leaves the task open, the same line says why:

```text
    [ ] stays open  Read the report  refs.md ^s · still waits for “Ship it”
```

## Is it a good idea?

Yes. I read every `LINKS` line in the vault on 2026-12-28 (671 links, 4,259 tasks with block IDs).
The script is [`link_census.py`](link_census.py).

| Finding | Number | What it means |
| --- | ---: | --- |
| `implemented by` links that sit on a `#ref` reading task | 339 of 344 | This is really a feature for reading tasks |
| Median time those tasks were marked Done before the other task closed | 22 hours (81 pairs with exact times) | You close them early because nothing can close them later |
| Tasks marked Done by `implemented by` or `verified by` whose other task was then cancelled | 16 of 364 | These are wrongly Done today |
| Of those 16, cancelled because another task replaced it | 8 | Following the replacement matters |
| Closes since December 23 made through Bob's own gestures | 216 of 217 | Acting at the moment of the close is reliable |

The exact times only exist since December 15, and the last row covers five days.

**When not to use it.** If the first task is just a piece of the second, make it a requirement; it then
closes with its task by definition. If the first task's own work is finished, `implemented by` is still
right.

**The cost.** A waiting task stays open, so it stays in your lanes, your `]s` walk, and task decay. If
every `implemented by` link since December 17 had been `closed after`, about 9 tasks would have been
waiting at a time, 20 at most. To hide one, also make it depend on the other task: it goes to Blocked,
and still closes when the other task does.

## Changes to the request

| You asked for | I recommend | Why |
| --- | --- | --- |
| Close the first task when the other is **closed** | Close it when the other is **done**. If the other is cancelled, leave it open and say so | A cancelled task finished nothing. Marking the first task Done would repeat the 16 wrong closes. **This is your call**, and the plan asks |
| — | If the other task was replaced (`superseded by`, `merged into`, and so on), wait for the replacement | Half of those 16 were replaced. Agents that wait on a task already follow replacements this way |
| — | With several `closed after` links, wait for all of them | The first one to finish says nothing about the rest |
| — | Never close a task quietly when closing it by hand would have needed you | See the list below |

Bob leaves the first task open, with the reason, when it:

- still depends on another open task;
- repeats, because a repeating task needs its next occurrence planned;
- is an email task or a question, because those ask you something first;
- has an agent that is queued, running, or requested;
- is a project with open tasks.

## How it should work

1. **It fires when you finish the other task,** through any of Bob's own gestures: `Ctrl+Enter`, capture
   `!`, a Pomodoro close, or accepting an agent's work.
2. **The first task joins the same close.** It gets the same minute, its requirements appear on the same
   card, its Pomodoro link is struck, and tasks waiting on it are unblocked and offered in the same picker.
3. **Chains work.** If A closes after B and B closes after C, finishing C closes all three.
4. **It never fires twice.** Reopen the first task and it stays open.
5. **Linking to a task that is already done closes the first task at once,** and the label row says so
   before you press Return. Otherwise the link could never do anything.
6. **Undo works.** If you reopen the other task in the same Obsidian session, Bob reopens what that close
   took with it, unless you have edited it since.

A checkbox clicked without Bob, or a calendar event that Bob settles later, does not fire it. The first
task then shows that the other one is done, and you close it yourself.

## Alternatives

| Option | Verdict |
| --- | --- |
| **Embed the first task under the other** (`![[note#^id]]`) | Works today; I tested it in a throwaway vault. But you must edit the other task's note by hand, the task is drawn in full there, and Blocked tasks are skipped. Good for trying the behaviour now |
| **Background check** that closes any open task whose other task is done | Rejected. It would close a task again each time you reopen it, and preventing that means storing which links have fired. It would only have helped with 1 of the last 217 closes |
| **A timing option on `complete_labels`** | Rejected. Those labels act when you add the link. One list that acts at two different times is harder to read and to explain |
| **Ask each time, as `starts after` does** | Rejected. You already answered when you chose the label |
| **A separate Bob command that Obsidian calls** | Rejected. Obsidian already closes groups of tasks itself, and undo is easier there |

## Recommended solution

Add `relations.close_after_labels` to Bob's config, empty by default, and set it to `closed after` in your
chezmoi repo. On the other task the link reads `closes`, so you can see what will close with it.

| Repo | Work |
| --- | --- |
| **bob-cli** | The rule, its shared test cases, and the docs. Then capture, Pomodoro closes, agent accept, and the label's messages |
| **bob-plugins** | The same rule in Obsidian's close, the label row, the link chips, and undo |
| **bob-mac-capture** | One badge. Bob sends all the wording |
| **chezmoi** | Two lines, added last, so nothing can fire before every app can show it |

An older Bob ignores the new setting, so the pieces can land in any order before the config does.

The main seams, for whoever builds it:

- Rust closes groups in `complete_task_tree` and `complete_embedded_trees`
  (`src/native/task_complete/tree.rs`). Agent accept uses the first (`src/native/agents/accept.rs`).
- `starts after` already finds the tasks linked to a finished one
  (`src/native/task_complete/relation_successors/classify.rs`), and `src/native/agents/waits.rs` already
  follows replacements.
- In Obsidian every Bob close ends in `finalizeClosedTasks` (`plugins/task-status-cycler`), which already
  takes a list of tasks.
