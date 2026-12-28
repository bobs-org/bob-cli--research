# Close a task when the task it follows closes

_Research · grk · 28 December 2026 · bead `bob-cli-195` · task `bob.md#^closed-after-2`_

> **Question.** Bryan cancelled `bob.md#^closed-after` (bead `bob-cli-194`) and replaced it with `^closed-after-2`: do the work that task was going to do. The cancelled task asked for a configurable relation label that closes the source task when the destination task is closed, and for chezmoi to turn that behavior on for the label `closed after`. Is that a good idea, what should change, and what is the best way to build it?

## Verdict

**Build it.** Add one new relation effect, `relations.close_after_labels`, and configure the single label `closed after`.

An edge `S closed after T` means S finishes when T closes, and S stays open until then. A confirmed close of T closes every open source that says so, in the same write, with the same kind: Done follows Done, Cancelled follows Cancelled. Parking T leaves those sources open. The link is a promise about a future close, not a status the reconciler patrols.

The label sits beside `starts after`, whose sentence is already "Best begun once the other task ends; a reminder, not a blocker." `closed after` is the other half of that sentence: nothing here is left to begin.

```yaml
relations:
  # When a confirmed close finishes T, every open S with "S closed after T"
  # closes in the same write, Done with Done and Cancelled with Cancelled.
  # Parking T leaves S open. Docs: task-relations.md §25.
  close_after_labels:
    - closed after
```

Sentence, stored with `bob relations describe` before the first link:

> It finishes when the other task closes. Nothing here is left to do afterwards.

## Is this a good idea?

Yes. The vault already speaks this language, and the missing verb is a real one.

On 28 December 2026 `bob relations list -a` shows 18 labels. The ones that do something dominate the ones that only annotate:

| Label | Links | What it does today |
| --- | ---: | --- |
| `implemented by` | 344 | Completes the source the moment the link is committed |
| `superseded by` | 81 | Cancels the source at commit, and moves dependents |
| `inspired by` | 53 | Nothing |
| `merged into` | 26 | Merges the source into the target at commit |
| `verified by` | 20 | Completes the source at commit |
| `extended by` | 9 | Completes the source at commit |
| `duplicate of` | 8 | Cancels the source at commit |
| `starts after` | 6 | Offers the source when the target is parked or done |
| `obsoleted by` | 0 | Configured cancel; unused so far |

`implemented by` is the right tool when the other task has already done the work. `starts after` is the right tool when the source should become the next piece of work. Neither is right for a task whose only remaining job is to disappear when the other one finishes: a receipt reminder beside an expense report, a tracking row beside the real task, a "tell Alex" that is moot once the decision task is closed.

A dependency is the wrong substitute. A dependency blocks the source until the target is done, then leaves the source Ready. That is "now you can start," which is the opposite of "there is nothing left to do."

So the idea is sound. The literal reading needs a few limits so it stays trustworthy next to the close paths Bob already has. Those limits are [called out below](#adjustments-to-the-request). They do not change the feature into a different one.

## What you see

Three moments. The words do the work. The mark `↪` (Mac: `arrow.turn.down.right`) only reinforces them. Colour stays what it is today: status, never direction.

**Choosing the label.** The row wears the same sentence as every other described label.

```text
closed after                         ↪ closes after
  It finishes when the other task closes. Nothing here is left to do afterwards.
```

While the target is still open, the live line under the draft is:

```text
↪ “Remind me to file the receipt” closes when “File the expense report” closes
```

Return links, and leaves the source open. If the target is already Done or already Cancelled, the line changes and Return does both, because the condition is already true and the person is looking at it:

```text
↪ “File the expense report” is already done · ↵ link & close “Remind me to file the receipt”
```

**Living with it.** On the source, an ordinary links row:

```text
🪢 links to
  closed after →  ○  File the expense report
```

On the target, the mirror reads in the target's own direction, and the hover says the consequence:

```text
🪢 linked from
  ↪ closed before   ○  Remind me to file the receipt
```

Hover: `Closing this also closes “Remind me to file the receipt”.`

**Closing the target.** The followers join the write the person is already confirming. They are not a second checklist, and they are not successor offers.

On the Took card, under the time:

```text
Also closing
  ↪ Remind me to file the receipt

↵ records the time and closes both · esc keeps both open
```

When the close would otherwise land instantly (a running Pomodoro, no card at all) and at least one follower would close, one quiet line appears first:

```text
↪ Also closing “Remind me to file the receipt”
↵ close · esc keeps both open
```

Two names are written out. A third becomes "and N more." Eight or more arm a second Return, the same shape as a cancel that would retire several tasks at once: `↪ Closing 8 tasks with this one — ↵ again to confirm`.

A follower the rule refuses stays visible, dimmed, so a silent miss is impossible:

```text
Also closing
  ↪ Remind me to file the receipt
  stays open · “Ship bob” is a project
```

## The rule

`S closed after T` is read from S's LINKS line. The generated LINKED FROM line is never an input. Matching uses `relation_label_key`. S and T are different tasks. The scan sees staged text, the way successor labels already do.

### When it fires

| What happens to T | What happens to an open S |
| --- | --- |
| A person confirms a managed Done of T | S is completed in that same write |
| A person confirms a managed Cancel of T | S is cancelled in that same write |
| The explicit relation gesture adds or relabels this edge while T is already Done or Cancelled | S closes now, with T's kind |
| T is parked, unlinked from today, reopened, renamed, or left alone | S stays as it is |

Managed Done is the set in `docs/task-dependencies.md` §12.1: Ctrl+Enter, capture close, a complete-label commit, Alt+] into Done, the walk's PRE/POST completion. Managed Cancel is Task Card Cancel, Alt+[ into Cancelled, and a cancel-label commit.

The closing set is every task that gesture itself moves from open to closed, including an embedded subtask closed with its parent, and then the transitive `closed after` sources of those tasks. Each task is closed once. A cycle closes each member once. One gesture, one clock minute, one undo.

These closes do not fire the effect, even though a task changes status:

- `bob task reconcile`, the status hooks, a raw checkbox edit, a hand edit of LINKS, `bob relations rename` (including `--reverse`), vault sync
- an unattended writer: Google Calendar sync, the project-lifecycle sweep of residents and child projects
- parking (`x*`, unlink of a Pending task)

A person who cancels a `^prj` task does close the sources that point at that `^prj` line. The residents the lifecycle then cancels do not spread the effect further.

A recurring occurrence closed from its card is a real close of that occurrence. The edge stays on the closed occurrence. The next occurrence does not inherit the edge (`decisions:bob-owns-recurring-occurrence-spawn`: relations stay on the record), and it does not close anyone.

### What one close writes

For a source the rule accepts:

1. The same status bytes as a managed Done or a managed Cancel of that source: checkbox, `[completion::]` or `[cancelled::]`, and `[closed_at::]` at the gesture's minute. Followers are not stamped In Progress. Closing them is not an `=x` of work that was just done (`decisions:task-lanes-are-sticky`).
2. The source's requirements are met with it (`decisions:task-reqs-are-met-with-their-task`).
3. The source's Task Links leave today's open Pomodoros, by the prune those closes already use. No Pomodoro session is invented for a follower. The Took card asks only about the task the person closed. Bulk closes are already exempt (`decisions:closing-a-planned-task-asks-how-long-it-took`).
4. Dependents of a completed follower recover and join the gesture's existing successor picker. Dependents of a cancelled follower recover as a cancel already recovers them. They are never moved onto T. T has just finished, so "now you wait on T" would be a lie. `dependents:` is not accepted on this list.
5. A follower is removed from every offer group of this gesture before the picker is built. The label said the follower is finished. Offering it as next work would contradict the close.
6. The mirror on T is the ordinary LINKED FROM follow-up. Reconcile stays the authority for mirrors.

There is no new log line. A source that already has a Cancel Log gains the usual prepend, `*YYYY-MM-DD HH:MM* — 🪢 closed after [[T]]`, because that is how Cancel already records a reason. A source without a Cancel Log does not grow one.

### What stays open

| Source | Band | Why |
| --- | --- | --- |
| `^prj` | `stays open · “{S}” is a project` | A project close takes its residents with it. A relation must not start that cascade. |
| Recurring | `stays open · “{S}” repeats` | Skip, stop, and done spawn different next occurrences. The card already asks. |
| Question whose answer cannot be filed | `stays open · “{S}” still needs its answer` | A question becomes Done only through its answer (`decisions:questions-file-before-done`). Cancel still cancels it. |
| Linked agent run still open, including Review | `stays open · “{S}” has an agent working` | The run is in the middle of the task. |
| Already Done or Cancelled | omitted | The edge remains as history. |

A waiting `#agent` tag with no run is closed with the task, and the launch never happens. The tag is a hold, not a worker (`decisions:agents-wait-on-their-tag`).

A skipped source does not spread the effect onward. Sources that follow the skipped task stay armed for a later close.

### Authoring

| Situation | Result |
| --- | --- |
| Add or relabel the edge, T open, S open | Link only. Verdict `armed`. |
| Add or relabel, T already Done or Cancelled, S open and acceptable | Link and close S now. Verdict `closes_now`. |
| S already closed | Link only. Verdict `already_closed`. |
| S is new, and T is already closed | Refuse, vault unchanged. A task must not be born closed. Hint: don't create it. |
| S is new, and T is open | Allowed. The new task waits. |
| Same edge, same label, again | No second close. |
| Unlink, or relabel away, before T closes | S stays open. The promise is gone. |
| Unlink or relabel away after S closed | S stays closed. Nothing reopens because of a label. |
| Type the mirror spelling `closed before` | No effect. Hint: `“closed before” is the mirror · to close “{S}” when this task closes, link it with ~~ and “closed after”.` |
| `bob relations rename` into or out of the label | Never closes. The preview says the config list needs updating. |
| Hide, or `\|\|` | Still fires. Hiding removes suggestions only. |

A card flip (`~` / `=`) recomputes this verdict for the new direction, which the relation card already does for every other effect.

One source with two `closed after` targets closes when the first of those targets closes. Each edge is its own sentence. The other edge remains on the closed source as history. A "close only when every one of them has closed" join is a different label and is not this feature.

### Confirming

The cascade is part of T's write.

- Esc that aborts T's write aborts the followers. The Took card already works this way: nothing is written.
- Esc that only declines successor offers still writes the close, followers included. Declining an offer has never undone the close.
- There is no per-row opt-out. To spare a follower, unlink it first.
- The `]s` walk advances once. Rows this gesture closed are already gone from the queue. A Ctrl+J pin whose task this gesture closes is dropped, and the walk follows the ordinary answer.

### Config

Host-wide YAML, same home as the other effect lists: chezmoi `home/dot_config/bob/config.yml`. Bob's built-in default is `[]`. The list is strings, matched like `successor_labels`. A missing key, `null`, or `[]` closes nothing. A bad entry warns and is skipped. A problem never becomes a `ConfigError`.

A key in `close_after_labels` and in any other effect list, including `agent_wait_labels`, is dropped from every list with one warning. Holding an agent until T lands and then closing S would mean the agent never runs. Successor-plus-agent-wait remains the only allowed overlap.

`dependents` on this list skips the entry. Parsing fails toward fewer closes.

The current parser reads named keys and ignores a key it does not know. An older bob that sees `close_after_labels` keeps every other list working and treats `closed after` as an ordinary label. Ship the chezmoi line with the bob that reads it. Until that bob is installed, the label annotates and does not close.

The sentence lives in the relation journal, not in `config.yml`. A sentence inside the YAML entry is the alternative `decisions:relation-labels-carry-descriptions` already rejected: an older parser would skip the entry.

Hiding does not disable the effect. A configured label with zero links appears in suggestions and in `bob relations list -a`, marked `configured`, and is not boosted.

### Words

| Where | Text |
| --- | --- |
| Relations list row | `↪ closes after source`, inverse `⇄ closed before` |
| List header | `· N close-after` when N > 0 |
| zsh completion | `N links · closes after source` |
| Capture verdict, T open | `↪ “{S}” closes when “{T}” closes` |
| Capture verdict, T already closed | `↪ “{T}” is already {done\|cancelled} · ↵ link & close “{S}”` |
| Return hint, armed | `↵ link` |
| Return hint, closes now | `↵ link & close` |
| Close band, one follower | `↪ Also closing “{S}”` |
| Close band, many | up to two names, then `and N more` |
| Eight or more | `↪ Closing N tasks with this one — ↵ again to confirm` |
| Notice after the write | `↪ also closed “{S}”` / `↪ also closed N tasks` |
| Rename warning | `“{label}” is a close-after label in config.yml — update relations.close_after_labels` |

`closed after` joins the named inverse table in `docs/task-relations.md` §10. The participle rule cannot derive it. The stored label is unchanged. Typing the inverse never closes anything.

### JSON

Every `schema_version` stays 1. New fields are omitted when no close-after label is configured, so older output stays byte-identical. This is not a `!` break.

- Relation-label rows and spans gain `closes_after_source: true`. Zero-use configured rows gain the existing `configured: true`.
- `capture-complete` gains `relation_close_after` with `source`, `target`, `verdict` (`armed`, `closes_now`, `already_closed`, `recurring`, `project`, `question_unanswered`, `agent_busy`, `new_task`), `message`, and optional `hint`. It resolves the two tasks. It does not scan the vault.
- A close preview and its commit gain `close_after[]`: `source`, `target`, `kind` (`done` or `cancelled`), `action` (`closed` or `skipped`), optional `skip_reason`, `message`.
- `relation_updates[]` gains `close_after_effect` when the relation gesture itself closed the source.
- `bob relations list` gains the row flag and top-level `close_after_labels` (a count, omitted at zero).

Bob Mac Capture decodes these and draws the band and the row mark. It does not decide who closes (`decisions:mac-capture-is-a-thin-client`).

## Adjustments to the request

The request is "a configurable relation label that causes a source task to be closed when the destination task is closed," plus "configure `closed after` in chezmoi." The design does that. These are the places I would not take the words literally.

1. **It is an event, not an invariant.** Reconcile does not hunt for open sources of closed targets and shut them. A reopened source stays open. Every shipped label effect works this way (cancel and complete fire once, at a gesture; successor events are not replayed). An invariant would re-close a task the person just reopened, and it would give the unattended reconciler the power to close tasks.
2. **Done and Cancelled both count, and the kind matches.** "Closed" in the picker is both. Completing a source because its target was cancelled would record a finish that did not happen. Parking is not a close, so `starts after` can still offer on park while `closed after` waits for a real close.
3. **The first target is enough.** Two edges on one source are two promises. A join ("only when all of them have closed") needs its own label if it is ever wanted.
4. **Some sources stay open**, with a visible reason: projects, recurring tasks, questions that cannot file an answer, and tasks with an agent run in progress. A waiting `#agent` tag is closed.
5. **Unattended closes do not spread it.** Calendar sync and the project-resident sweep do not cascade. A confirmed close of the `^prj` line itself does. The band exists so a person sees the followers; a background writer has no band.
6. **No per-row opt-out, and no second picker.** Consent was given when the label was chosen. The close shows the names. Esc that cancels the close cancels the followers. Esc that only skips offers does not. Sparing one follower is an unlink, done beforehand.
7. **One extra confirm only when the close would otherwise be instant**, and a second Return at eight or more. Folding the names into the Took card or the offer card does not add a step. Eight is the cancel-batch precedent, scaled to a fan-out that exact label keys make unlikely and still worth a pause.
8. **Dependents are freed, never moved.** There is no `dependents: move` on this list.
9. **Linking onto an already-closed target closes the source now**, because that gesture is confirmed and the line says so. Rename, reconcile, and hand edits still never replay a past close. Creating a new task against an already-closed target is refused.
10. **The chezmoi change is the YAML list only.** The sentence is a journal event, written by `bob relations describe`, once, before the first link.

## Approaches I would not take

- **A mode on `successor_labels`.** `starts after` means "offer this as next work," and it also fires on park. Overloading it with `action: close` would make one label mean two verbs and would drag the park event into a close.
- **A dependency that auto-completes when it unblocks.** That keeps the source Blocked until the target is done, hides it from today, and then retires it at the moment it becomes Ready. The status would have meant "you cannot start" for a task that was never going to start.
- **A commit-time complete label with a delayed flag.** `implemented by` already means "the other task has done this." Reusing it for a future close would make 344 existing links ambiguous.
- **A task field such as `[closes_with::]`.** It would bypass the label catalog, the sentence, the chips, rename, and the direction flip, to store one special edge.
- **Reconcile enforcement.** Covered in adjustment 1. It is the approach most at odds with "relations are history."
- **An offer group named "also close," with the rows unchecked.** That turns a promise into a fresh decision on every close, and it puts a finished task in the same picker as work to take on. The band is a receipt, not a picker.
- **Closing on park.** Pending means the work is still in progress, just off today's plan. `starts after` already covers "the hand-off happened."

## Where the work lands

This is a large change across four repos. bob-cli is the authority. The plugin twins copy its vectors. The Mac app only renders. Chezmoi only names the label.

**bob-cli**

- `LabelEffect::CloseAfter` next to Cancel, Complete, Merge, and Successor in `src/native/config/relations.rs`. `close_effect()` stays empty for it, so the commit-time cancel/complete machinery does not treat an open target as "close the source now."
- Overlap handling in `overlapping_effect_keys` grows the list. Successor plus agent-wait remains the only shared pair.
- A pure planner, called from the managed Done path and the managed Cancel path, scanning LINKS the way `classify_relation_successors` scans them. Plan the full closing set before offer classification.
- Capture parse, capture-complete, and capture commit grow the additive fields above. `bob task relate` uses the same authoring verdicts.
- `bob relations list` grows the row and the header.
- `docs/task-relations.md` gains §25 and the §10 inverse pair. `docs/reference/configuration.md` gains the key. The glossary sentences for task relation and task successor gain a line each.
- `tests/fixtures/relation_close_after/vectors.json` is the shared source: rule, config, key, copy, cascade, cycle, refusals, and the "already closed target" authoring case.

**bob-plugins**

- task-status-cycler runs the same planner on Ctrl+Enter, Alt+] into Done, Alt+[ into Cancelled, and Task Card Cancel, against the live relation index, re-reading sources. Obsidian does not send these closes through `bob capture`.
- bob-ledger-tools draws the `↪` mark and the target hover from the index. No new palette.
- bob-navigation-hotkeys shows the row mark and the verdict in the label card, and recomputes it on flip.
- The plugin copies the vector file byte-for-byte.

**bob-mac-capture**

- Decode `closes_after_source`, `relation_close_after`, and `close_after[]` with `decodeIfPresent`.
- Draw the sentence row, the `↵ link & close` hint, and the Also closing band from bob's strings.

**chezmoi**

- The `close_after_labels` list in `home/dot_config/bob/config.yml`, with the comment above.
- After that bob is the one on the machines, run `bob relations describe "closed after" "It finishes when the other task closes. Nothing here is left to do afterwards."`

Do not edit `Cargo.toml` or `CHANGELOG.md`. Unknown `relations` keys are ignored by today's parser, so the YAML is safe to land beside an older binary and simply does nothing until the new one is current.

A new decision should record the claim: a close-after label retires its source when a confirmed close retires its target, kind for kind, and never from reconcile. The plan writes that record. This report does not.

## Decisions this design follows

- `decisions:relation-labels-carry-descriptions` — one sentence, in the journal, before the first use.
- `decisions:relation-label-hide-is-suggestions-only` — hiding does not turn the effect off.
- `decisions:relation-label-prefs-live-in-per-host-journal` — the effect list is host YAML, not the journal.
- `decisions:relation-equals-alias-and-flips` — the inverse is display; a flip recomputes the verdict.
- `decisions:unblocked-tasks-are-offered` — followers are not offers; their dependents still can be.
- `decisions:questions-file-before-done` — a question is not marked Done by a side door.
- `decisions:closing-a-planned-task-asks-how-long-it-took` — the Took card asks first; Esc writes nothing; bulk closes record no session.
- `decisions:bob-owns-recurring-occurrence-spawn` — the edge stays on the closed occurrence.
- `decisions:task-reqs-are-met-with-their-task` — a follower's requirements close with it.
- `decisions:task-lanes-are-sticky` — a follower is not stamped In Progress.
- `decisions:answering-advances-the-walk` — one advance.
- `decisions:successor-jump-parks-the-walk` — a pin onto a task this gesture closes is dropped.
- `decisions:agents-wait-on-their-tag` — a waiting tag is not a running agent.
- `decisions:projects-block-from-prj-line` — a project close is a lifecycle, so a `^prj` source is refused.
- `decisions:mac-capture-is-a-thin-client` — the Mac renders bob's verdict.
- `decisions:bob-cli-releases-ride-a-daily-train` — no version bump in the change.

## How to check it

1. In chezmoi config, `close_after_labels` contains `closed after`, and `bob relations list -a` shows that label with `↪ closes after source`, the inverse `closed before`, and the sentence.
2. Link an open reminder to an open task with `closed after`. The reminder stays open. Its chip reads `closed after →` the task. The task's linked-from chip reads `↪ closed before` the reminder, and the hover names the close.
3. Close the target with Ctrl+Enter while it is planned and untimed. The Took card lists the reminder under Also closing. Enter closes both at the same minute, asks how long only for the target, and removes the reminder's link from today's open Pomodoros. Esc leaves both open.
4. Cancel the target instead. The reminder becomes Cancelled, not Done.
5. Park the target. The reminder stays open. A different task linked `starts after` is still offered.
6. Reconcile, and a raw checkbox on the target, leave the reminder open.
7. A project task, a repeating task, a question with no answer, and a task with an agent run in progress stay open, and the band says why.

## What this report leaves open

Nothing that should block the plan. A join label, a per-row opt-out, and a backstop command for hand-checked boxes can wait until the event form has been used. If the instant-close confirm feels like a stumble after a week of real closes, the reopen is "he already saw the chip on the target," and the confirm can narrow to eight-or-more only.
