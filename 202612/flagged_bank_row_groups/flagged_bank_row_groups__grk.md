# Flagged bank-row groups

**Question.** What is the most intuitive, reliable, and beautiful way to flag one or more bank rows so a single follow-up task shows up in the morning GTD review?

**Answer.** Keep the two-beat gesture Bryan asked for, and make the first beat a session basket rather than a vault write. `gm` toggles the cursor row into that basket. `gF` opens a small confirm card and, on Enter, `bob bank flag` writes one Ready task at the top of `cash.md`, with no freshness stamp and no schedule. Each chosen row gains an `inquiry` link back to that task, and a `⚑` if it did not already have one. An unstamped Ready task on the cash area is already the NEW tier, so the next `]s` walk brings it up, and the next morning is the latest that happens. Closing or cancelling the task removes the link and removes only a flag this command added.

This is a good idea. It is the missing join between a mark that already means "look into this" and a review that only sees tasks. The adjustments below keep that join from fighting the bank hub, the row grammar, and the review walk.

## What Bryan asked for

The open task `^flagged-bank-row-groups` on `bob.md` (created 2026-12-18, status in progress) says:

- Flag one or more bank-row transactions.
- Use a keymap to mark them first, then trigger the flag.
- Triggering the flag adds a new "Bankroll flag task" and associates it with the group.
- The point is a built-in way to put suspicious charges on the radar, so the task is in the next morning GTD review at the latest, in time to ask Kelly or the bank.

"Bankroll" names this feature only. A search of the vault and the bob-cli tree finds no Bankroll project, tag, type, theme, or command. The money home that already exists is the cash area.

## What already exists

A bank row is one posted amount under a day heading in a bank month note, for example `- [x] $13.71 Smashburger [cat:: dining] … ⚑ — note ^bank-id`. `[ ]` is waiting, `[x]` is acknowledged, and `#task` on the row is a `bank_row_task` error. `⚑` and `!!` are the same flag. The guide *Acknowledge bank transactions* says they mark "anything to look into." `bob bank check` reports each one as info `bank_flagged`. `bob bank report` counts them. The Live Preview painter replaces the glyph with a flag chip. None of that creates a task, a group, or a review row.

The bank hub is a separate constraint. `decisions:bank-hub-is-path-canonical-never-area` says `bank.md` is untyped and taskless, `@bank` refuses task capture, and money tasks go to `@cash`. The hub's own prose repeats it: money tasks live in `[[cash]]`.

The morning walk will not invent a place for a glyph. `decisions:review-walk-is-tiered`, as amended by `decisions:recurring-occurrences-walk-when-due`, and the live evaluator in `docs/freshness.md` §4, share one queue. A Ready task with no `[fresh::]` has state NEW. NEW is a commitment tier and is never capped. The same evaluator drops a task out of that tier when any of these is true: it lives in a canonical daily note, it is planned today, it carries `#hide`, it is dependency-blocked, it is scheduled after today, or it is not the Ready checkbox `[ ]`. A stamp dated today makes state FRESH, so the task leaves the walk until its interval (the Ready default is seven days). Review state is the stamp, not a tag (`decisions:ready-is-freshness-gated`).

So the radar Bryan described is not a new queue. It is one unstamped Ready task on `cash.md`.

He already builds that task by hand. Older cash notes hold single tasks such as "Figure out weird bank charges," "Dispute bank transactions," and "Check wellsfargo.com for multiple Roma charges." The live copy is on `cash.md`: the blocked task `^subscriptions-cancel` has a requirement `Cancel NYTimes (see [[2026-12#^bank-13106a60]])!`, and that block id is the NYTimes row in `bank/2026-12.md`. The association he wants is a link between a cash task and a `^bank-` id. The hand-written link uses the short name `2026-12`, which resolves only while no other note has that stem.

A scan of `~/bob/bank/*.md` on 2026-12-19 found 143 amount rows. Every row already has a `^bank-` id. None is flagged. At least 14 payees repeat, led by Amazon retail (18 rows) and Track 5 Coffee (15). Suspicious charges show up as a handful of lines that belong in one conversation, often under one payee, often already acknowledged. The filing key must not untick them. Ctrl+Enter on a ticked row only unticks it; the Category card is a different command.

`decisions:task-block-anatomy` closes the ways a task may remember those lines. A requirement is met or moot with its owner (`decisions:task-reqs-are-met-with-their-task`). A `🪢 LINKS:` line points at tasks, and a bank row is not a task. A new managed row needs a registry entry, shared vectors, and a mark before any writer emits it. Note bullets and a named drawer are already legal. The charge list should be notes inside a drawer, not requirements and not a new role.

After import, bob's ownership rule in `docs/bank.md` allows only two further machine edits to a row: `ack` ticks the box, and a match appends `^bank-<hex>` while leaving checkbox, wording, fields, links, notes, and child bullets byte-identical. The Category card's category and note are Bryan's own editor edits. A group flag that touches several month notes plus `cash.md` is a third edit class. It has to be named in that contract, and it has to leave the trailing bank id, the amount, the payee, the category, the account, the checkbox, and the note text alone.

The bank footer already has the slots this gesture needs. While the `b` walk is active it shows scope (`WAITING` or `ALL`), day arms, the cursor row's money, a hint, and an account meter that never claims health it was not told. The review footer already puts a quiet dot on the `s` letter when `]s` has something due and another family is showing. Marks can reuse that hint slot and that dot.

`obsidian_vimrc.md` already spends `]b` / `[b` on the bank walk and `gb`, `gs`, and `gy` on Bob commands. `gm` (Vim's "middle of the screen line") and `gF` are not mapped. Ctrl+Enter stays the filing key. Space stays the Task Card key on real tasks.

## Is this a good idea?

Yes. The weekly chore already produces the moment of suspicion: a row looks wrong while he is filing or rereading a month. The flag glyph records that suspicion inside the statement, and the morning review never reads statements. A task is the only object the walk is built to surface, and a group is the shape of the conversation ("these three charges," not three rotting tasks). The vault's own history is that shape.

The sketch is right about the two beats. It is wrong if the first beat writes the vault, and it is wrong if "Bankroll flag task" becomes a new type, a new review tier, or a task on `bank.md`. Those three moves each miss the radar they are trying to hit. The design below keeps the two beats and changes the storage.

I would not replace this with a standing "bank questions" checklist. An always-open checklist is due on mornings when there is nothing to ask, and it fights the reason the walk exists. I would not add a flagged-row tier to `]s`. The tier order is structural, bank rows are not tasks, and a tier still would not hold "asked Kelly; it was Friday's order." Ephemeral cash tasks, born when a group is committed and settled when the conversation is done, match the goal with the machinery he already trusts.

## Adjustments to the requirements

These are deliberate changes to the sketch. Each one is load-bearing.

1. **The task lives on `cash.md`, as an ordinary `#task`.** It does not live on the bank row, on `bank.md`, or on a daily note. There is no Bankroll type, tag, or theme. The title describes the charges. A type such as CHORE would spend plan budget on a question that may never become a Pomodoro.

2. **The mark is a session basket. The flag is the commit.** `gm` does not write `⚑`. Hand-typed `⚑` and `!!` stay personal annotations: `bank check` still lists them, and they do not create tasks. There are zero flagged rows today, so nothing is waiting to be swept. Auto-gathering every bare flag would turn a margin note into a commitment without a confirm.

3. **A confirm card sits between the basket and the task.** Enter commits. Esc writes nothing and keeps the marks. One mis-marked coffee should not become tomorrow's NEW row.

4. **A single row is the same command.** `gF` on an unmarked row with an empty basket marks that row and opens the card. A group is `gm` on each row, then `gF`.

5. **The writer must not "help" the review.** No `[fresh::]`, no `[scheduled::]`, no `#hide`, no `[?]` / `[*]` / `[/]`, no daily-note home, no Today link. Any of those misses the next morning. Sooner is allowed: if he walks `]s` again the same day, NEW is already due. That matches "at the latest."

6. **Flagging does not change the checkbox.** Suspicion usually lands on a row he has already filed.

7. **A row already in an open inquiry does not join a second one.** `gm` names the existing task and does not mark it. The card can add the basket to that open task instead of creating a sibling.

8. **Adding charges to a Ready inquiry makes it NEW again.** If he already reviewed "two DoorDash charges" and then adds a third, the question changed. The append removes `[fresh::]` and `[keeps::]` only while the task is still Ready and unscheduled. A Next or Pending inquiry keeps its lane and its stamp; the toast says the charges were added to that lane.

9. **Close clears the inquiry, not his handwriting.** Done or cancel removes this task's link from each row. It removes `⚑` only when this command added that `⚑`. A prior `!!` or `⚑`, and the row's `— note`, stay. Reopen puts the link back, and puts the added flag back. The charge list on the task stays as the record of what he asked about.

10. **Rows without a `^bank-` id are refused.** The command will not mint a bank id, because an id with no journal row is reported as imported. None of the 143 current rows lacks an id. A typed row from today waits until import, or he flags it after the match appends the id.

11. **Membership is the wikilink on the row, not a task relation and not a requirement.** The task's charge list is the reading copy. If the two drift, the row links win for decoration.

## Rejected alternatives

| Approach | Why it loses |
| --- | --- |
| One task per row | The historical asks are groups. Fourteen payees already repeat. Three tasks about one coffee shop rot separately. |
| Write `⚑` on the first keypress | The glyph already means "look into," and check already reports it. Using it as the selection loses the confirm step and will one day sweep a note he typed by hand. |
| Session marks as the only memory | A reload before Enter drops the basket. That is acceptable for a one-minute selection. It is not acceptable as the association he needs the next morning. |
| `🪢 LINKS:` from the task to the row | Relation targets are tasks. A bank row must not become one. |
| Requirements, one per charge | A requirement is completed with its owner. This is one conversation, not a checklist of charges to tick. The NYTimes line shows the hand habit; the new writer should not copy the role. |
| A new `[inquiry::]` field | Unknown bank fields warn as `bank_field_unknown`. A wikilink is already legal, clickable, and painted. |
| Child bullets under the row | Legal free notes, and import preserves them, but they sit below the statement line he actually reads. The link belongs in the tail, beside the subscription link. |
| An album or a record per group | A record does not enter NEW. He would still need the cash task, which is two objects for one radar blip. |
| Schedule the task for tomorrow | A future schedule is Blocked, then a tickler. It skips NEW and can miss a same-day `]s`. |
| Stamp `[fresh:: today]` at birth | A stamp dated today leaves the walk. The next morning would not show it. |
| A new `]s` tier of flagged rows | The tier order is structural. Non-tasks do not belong in it, and the tier would not store the conversation. |
| Put the task on `bank.md` | The hub is taskless by `decisions:bank-hub-is-path-canonical-never-area`. |
| Capture grammar, including on the Mac | `decisions:mac-capture-is-a-thin-client` keeps capture parsing in bob. This gesture is an Obsidian keymap over a bank command, not a draft. Mac Capture does not need a change. |

## Recommended solution

### The gesture

On a parsed bank row:

- `gm` toggles that `^bank-` id in an in-memory basket. The basket survives scrolling and switching month notes. It does not survive a plugin reload. A second `gm` removes it. Off a bank row, the command notices `Not a bank row`.
- `gF` opens the inquiry card. With an empty basket it first marks the cursor row, so one charge is one key. Esc returns to the editor with the basket intact.

Both are palette commands (`Bank: mark this row`, `Bank: ask about marked rows`) mapped from `obsidian_vimrc.md` the same way `]b` is mapped. This vault already spends g-keys on Bob. The cost, called out here, is that `gm` no longer means "middle of the screen line." Rebinding the commands is a one-line vimrc edit.

The Category card and this card share one busy flag. `]b` already no-ops while the Category card is open; `gm` and `gF` do the same.

```mermaid
---
title: "How does one charge become a question?"
accTitle: "Lifecycle of a flagged bank row"
accDescr: "gm toggles a session mark. gF commits the basket into an open inquiry. Closing or cancelling that cash task removes the inquiry link."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
---
stateDiagram-v2
  state "Unmarked row" as Plain
  state "Session mark" as Marked
  state "Open inquiry" as Asked
  Plain --> Marked: gm marks
  Marked --> Plain: gm clears
  Marked --> Asked: gF commits
  Asked --> Plain: task closed
```

*Caption.* `gm` only marks the row in the session. `gF` commits the basket into one cash task, and closing or cancelling that task removes the inquiry link. A flag Bryan typed himself stays on the row.

Rendered with Mermaid CLI 12.0.0. The SVG is 398×398 px and fits the research page at 100%. The PNG matches that source.

### The card

The card uses the Category card's shell: one job, a keyboard path, Esc that writes nothing.

- The header is the count and the money, tabulated, with signs kept. Three outflows read `3 charges · $61.20 out`. A mix reads `2 rows · $40.00 out · $12.00 in`. The card never nets them. A dispute is about the lines.
- The body is one line per marked row: short date, amount, payee, category chip when the row has one. Marks are listed oldest first, which is the bank walk's own order.
- The title is selected and editable. Generated forms are `Look into $8.64 Track 5 Coffee`, `Look into 3 Track 5 Coffee charges · $25.92`, and `Look into 4 charges · $186.40`.
- A reason line is optional. Enter on an empty reason is legal. The reason becomes one note bullet.
- The footer reads `↵ ask in review · Esc keep marks`.
- When an inquiry is already open, the top of the card offers `Add to “Look into …”` and `New question`. One open inquiry highlights Add. Several highlight New and list the rest. Enter commits the highlighted choice.

A row whose text changed since the card opened drops out of the commit with a named refusal, and nothing is written. A row that already points at a different open inquiry does the same.

### The bytes

`bob bank flag` is the only writer. The plugin gathers ids, shows the card, and runs bob. The command plans every file, then writes `cash.md` and each touched month note in one guarded transaction. `-d` prints the diffs and writes nothing. A refusal writes nothing.

The new task is inserted at the top of the open Tasks section on `cash.md`:

```markdown
- [ ] #task Look into 3 Track 5 Coffee charges · $25.92 [created_at:: 2026-12-19T09:10] [created::2026-12-19] ^look-into-track-5
	- Ask Kelly whether Friday was ours
	- **Charges**
		- [[bank/2026-12#^bank-e69df5fe]] · Thu Dec 17 · $8.64 Track 5 Coffee · ☕ Coffee
		- [[bank/2026-12#^bank-4ea08ef7]] · Fri Dec 18 · $8.64 Track 5 Coffee · ☕ Coffee
		- [[bank/2026-11#^bank-c9bf7f89]] · Sat Nov 14 · $8.64 Track 5 Coffee · ☕ Coffee
```

The charge lines are note bullets inside a `**Charges**` drawer. That drawer is an existing role, so this needs no new anatomy glyph. The bullets are not checkboxes. The reason, written in the same minute as the task, carries no log stamp. The block links use `bank/YYYY-MM`, not the short stem the NYTimes requirement used. Birth fields come from the ordinary task inserter, because this command witnesses the minute.

On each row the command inserts one wikilink in the existing link cluster, before any flag, note, or bank id:

```text
- [x] $8.64 Track 5 Coffee [cat:: coffee] [[cash#^look-into-track-5|inquiry+]] ⚑ ^bank-e69df5fe
```

The alias is the memory of who added the flag. `inquiry+` means this command inserted `⚑`. `inquiry` means the row was already `⚑` or `!!`, and that spelling is left byte for byte. The painter draws both aliases as the same chip, text `inquiry`, warning ink, click opening the task. The flag chip stays beside it. Words carry the meaning; the ink only reinforces it.

Appending recomputes the generated title only when the current title still equals the previous generated title. A title he rewrote to "Ask Kelly about the coffee" stays. New charge bullets are added. The row edits follow the same link rule.

### Why the next morning sees it

```mermaid
---
title: "When does a bank inquiry reach morning review?"
accTitle: "Review eligibility for a bank inquiry task"
accDescr: "Only an unstamped Ready task on the cash area enters the NEW tier. The bank hub, a daily note, a freshness stamp, and a future schedule all miss the walk."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 220
---
flowchart TD
  Q1{{"`**Where does the task live?**`"}}
  Q2{{"`**Ready, with no stamp?**`"}}
  BANK["`**Bank hub**<br/>Taskless, refused`"]
  DAILY["`**Daily note**<br/>Out of the walk`"]
  LATER["`**Stamped or scheduled**<br/>Due on a later day`"]
  NEW["`**NEW on cash**<br/>Next morning review`"]
  Q1 -->|bank.md| BANK
  Q1 -->|daily note| DAILY
  Q1 -->|cash.md| Q2
  Q2 -->|No| LATER
  Q2 -->|Yes| NEW
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class NEW outcome
  class BANK,DAILY,LATER risk
```

*Caption.* The inquiry reaches the morning review only as an unstamped Ready task on `cash.md`. The bank hub cannot hold it, a daily note is outside the walk, and a stamp or a future schedule postpones it. A stamp dated today waits out the Ready interval; a future schedule stays blocked until that day.

Rendered with Mermaid CLI 12.0.0. The SVG is 791×562 px and fits at 82.5%. The PNG matches that source.

`cash.md` is an area note, not a daily note. A new `[ ] #task` there with no stamp, no schedule, no `#hide`, and no dependency is in scope, state NEW, tier `new`. NEW sorts by path then line, and a note's rows stay together. Placing the task first in the Tasks section makes it cash's leading NEW row. Cash's other open tasks are scheduled, so they are not sitting in NEW ahead of it.

The morning after a commit, `]s` reaches it in the commitment half of the walk, before ROTTEN and POST. He asks Kelly or the bank, then Ctrl+Enter completes it, or he keeps it like any other NEW task. Nothing in this feature stamps on his behalf.

### Close, reopen, and undo

Membership is the wikilink whose target is the task's block id. On a managed done or cancel, bob scans the bank month notes for that id, removes the link, and removes a `⚑` only when the alias was `inquiry+`. `!!`, an older `⚑`, categories, notes, and the checkbox stay. The Charges drawer stays on the closed task.

Reopen restores each link from the charge bullets and restores `⚑` where the bullet's row had been `inquiry+`.

Esc is the undo that matters. After commit, Obsidian's Ctrl+Z cannot span `cash.md` and two month notes. Cancelling the new task is the undo of the decorations. The command is all-or-nothing, so a failed month write does not leave a task with half its links.

### How it should look

While the basket is non-empty and the `b` footer is showing, the hint slot becomes `3 marked · $25.92 · gF ask`. The scope word, the day arms, and the account meter stay. When another walk family is showing, the `b` letter gets the same quiet dot the `s` letter uses for a non-empty review, in warning ink, with the count in the tooltip.

A marked row grows a 2px amber bar in the gutter. The bar is a decoration, not a character, and it stays visible on the cursor line. Bank amount chips already hide while the cursor is on the row so the source can be edited; the basket bar must not hide, or a mark disappears under the caret.

After commit the row reads as it does today, plus two chips: the existing flag chip and an `inquiry` chip. The toast is `Asked · Look into 3 Track 5 Coffee charges · $25.92 · review will bring it up`. An append toast names the existing task. A lane append toast names the lane.

Empty and error states are one line each: `Not a bank row`, `Already in “Look into Track 5 Coffee”`, `No bank id yet — import this row first`, `That row changed — marks kept`. No modal for those.

### The command

`bob bank flag` sits alphabetically between `ensure` and `import`. It is a write, so bare `bob bank` stays the read-only list. It does not belong under `bob task`, which rewrites task lines across the vault, and `cli_rules.md` forbids a new `bob capture` subcommand. One bank command owns both sides because the task and the row links are one transaction.

Every public long option gets a short alias. The set to plan:

- positional `^bank-` ids
- `-d` / `--dry-run`
- `-f` / `--format`
- `-i` / `--into <task-block-id>` for an append
- `-n` / `--note` for the reason
- `-t` / `--title` when the card edited the generated title

Human output is one colored summary: title, count, total, the cash block id, and `review: NEW`. JSON carries the same facts plus the per-row diff status (`linked`, `flag-added`, `flag-kept`, `refused`). Help text leads with the gesture, not the storage alias.

`docs/bank.md` Ownership gains this third edit and states what it may touch. The row grammar does not change: links and `⚑` are already legal, and the canonical tail order is links, then flag, then note, then id.

### Tests that lock the guarantee

- A group of one, and a group whose rows sit in two month notes, produce one cash task and one link each.
- The task has no `[fresh::]` and no `[scheduled::]`, and `bob freshness` reports it as tier `new`.
- The checkbox, amount, payee, category, account, note, and `^bank-` id are byte-identical except for the inserted link and, when the row was bare, one `⚑`.
- A row that already says `!!` keeps `!!` and uses the alias `inquiry`.
- A bare row gains `⚑` and the alias `inquiry+`.
- Done and cancel strip the link; only `inquiry+` also strips `⚑`. Reopen restores both.
- A second open inquiry, a missing id, a stale row hash, and `-d` each write nothing.
- Append on a Ready stamped task clears `[fresh::]` and `[keeps::]`. Append on a Next task does not.
- A hand-edited title survives an append. A still-generated title updates its count and total.

## What to leave alone

The Category card, `]b` / `[b`, waiting-first scope, ack, import matching, subscription chips, and the account meter stay as they are. Hand-typed flags stay annotations. The review tier list does not grow. `bank.md` does not gain tasks. Capture grammar does not change, so Bob Mac Capture does not change.

The first version also does not need a "gather every bare ⚑" command, a merge of two inquiries, or a Command Mode form. The keymap and `bob bank flag` cover the Monday chore. Command Mode can call the same command later without a new design.

## Walkthrough

Tuesday's statement shows three Track 5 Coffee rows, already filed under coffee. He presses `gm` on each. The footer reads `3 marked · $25.92 · gF ask`, and each row has an amber gutter bar. `gF` opens the card with the title `Look into 3 Track 5 Coffee charges · $25.92`. He types `Ask Kelly whether Friday was ours` and presses Enter.

`cash.md` gains one Ready task. Each row gains an inquiry chip and a flag chip. The toast names the review. Wednesday morning, `]s` lands on that task in NEW, with the three charges under the Charges drawer. He asks Kelly. Ctrl+Enter completes the task, the inquiry chips disappear, and the flags this command added disappear with them. The closed task still lists the three rows.

If Friday's import brings a fourth coffee he wants in the same question, `gm` then `gF` offers `Add to “Look into 3 Track 5 Coffee charges”`. Enter rewrites the title to four charges, because he had not renamed it, and clears the stamp so Thursday's review shows the updated question.
