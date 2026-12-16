---
title: "Ctrl+Enter closes that record the past Pomodoro"
task: "bob#^ctrl-enter-creates-past-poms"
researcher: cld
date: 2026-12-16
repos: [bob-cli, bob-plugins, bob-mac-capture]
---

# Ctrl+Enter closes that record the past Pomodoro

> Research for `bob#^ctrl-enter-creates-past-poms` ("Closing tasks with task links
> should create past pomodoros!"). Researcher `cld` of a three-researcher swarm.
> Written 2026-12-16 against bob 0.9.1+61, task-status-cycler 1.67.1, and the live
> vault.

## Bottom line

**Build it. It fixes a real ledger bug, and it automates something Bryan already does
by hand about once a day.** I would change how it is built in six ways (§5). The core
design:

1. **Ask first, write last.** Ctrl+Enter on an eligible task opens a small **Took
   card** ("How long did it take?") before anything is written. `1`–`9` records that
   many 5-minute blocks **ending now** and closes the task in one keystroke. Enter
   accepts the default of `1` (5 minutes). `~` cycles the time slot, `0` closes the
   task without a session, and Esc/`q`/Ctrl+[ cancels with nothing written.
2. **bob is the only writer for the past Pomodoro.** `bob capture '!note:id'` gets a
   new answer flag, `-T, --took <E[s]|0>`. Its value is the `x=` duration-and-placement
   grammar (`1`, `3~`, `2~1130`, `fix2`), and it runs through the same `x=` past
   planner. Dry runs report an additive `past_record` offer, so both clients draw the
   same choices, windows, and refusals without computing anything themselves.
3. **The record holds only the closed task's link.** It does *not* reuse the
   placeholder the way `x=NAME` does; that reuse would credit every sibling link. In
   62% of the real cases below, the placeholder held other links.
4. **Same contract on both surfaces.** In Mac capture, Return on `!note:id` opens an
   in-panel Took step before the successor-offer step. Obsidian keeps its whole existing
   close pipeline (Tasks, `closed_at`, successor picker, walk advance, Mail Close Card)
   and calls `bob capture -T` afterwards, as a ledger-only settle of the now-done task.

## 1. The request, restated

From `~/bob/bob.md`:

- Closing a task with Ctrl+Enter should prompt for a duration and a Pomodoro time slot
  **iff** the task has an open Task Link in today's daily file.
- Closing from the capture panel should prompt for a duration too.
- It should use the same machinery as the `x=` capture syntax.
- Quick selection with as few keypresses as possible, and good defaults ("1" = a
  5-minute Pomodoro).

## 2. What happens today

### 2.1 The fallback dumps the link into whatever closed last

When a task closes while its link sits in an untimed placeholder `- [ ] () — NAME`,
both close paths end in the same retirement rule: `bob task reconcile` after an Obsidian
Ctrl+Enter, and capture `!` in its own step 5 (`docs/task-status-hooks.md` § Pomodoro
Marker; `docs/capture.md` § Completing tasks with '!', step 5):

1. Move the link to the single open timed Pomodoro (the running one).
2. Otherwise move it to the **last completed Pomodoro in document order**, struck, as
   `🍅 ~~[[…]]~~`.
3. Otherwise strike it in place.

Rule 2 is the bug this task is really about. **It happened live while I was writing
this.** Around 14:46 Bryan closed `dev#^ref-claude-reset-support-request`, a READ task
planned under `- [ ] () — READ`. Reconcile moved its link into the closed **FIX**
session from 13:45–13:55, which had ended 51 minutes earlier:

```markdown
- [x] (**1345-1355** [t:: 10m]) — FIX
	- ~~[[sase#^fix-stranded-escalate]]~~
		- Agent is fixing the configuration on Apollo now.
	- 🍅 ~~[[dev#^ref-claude-reset-support-request]]~~     ← a READ task, in FIX, 51 min late
```

Mac capture previews the same outcome on `!` completions as "Moves its Task Link READ →
FIX, struck" (`docs/reference/mac-capture/capture-previews.md` § Completing tasks with
`!`).

### 2.2 `x=` can do the right thing, but only by position

I ran these dry runs against today's real ledger (`bob capture -d`, nothing written):

| Draft | Result |
| --- | --- |
| `x=build1=!2` | ✅ BUILD 1450–1455 with link 2 completed; link 1 deferred into a new BUILD placeholder. **Correct, but it only works if you know the link is #2.** |
| `x=build1 @bob:ctrl-enter-creates-past-poms` | ❌ Records the *whole* BUILD placeholder: `ctrl-shift-p-to-space` is credited as worked too, and the target goes `[*] → [/]`, not done. |
| `x=1 @bob:ctrl-enter-creates-past-poms` | ❌ Reuses the first unnamed placeholder (CHORE) and records **CHORE + BUILD**, crediting an unrelated task. |
| `x=build1~=!2` | `~` starts at the tail (13:55), not "just now". |

So `x=` has the planner this feature needs: placement, the overlap guard, `!` trims,
clock stamping, chronological insert, and gap offers. What it lacks is a way to select
by **task identity**. Its named-placeholder reuse
(`decisions:named-clock-pins-record-their-placeholder`) is the wrong default for a
close.

### 2.3 Obsidian has no native past-record writer

The Obsidian Gap Note card's fill chip only **copies** `x=~HHMM` to the clipboard so it
can be pasted into Mac capture (`bob-ledger-tools/src/249y-plugin-gap-note-card-modal.js`).
Plugins already call bob with a dry-run-then-commit pattern (`task merge --dry-run` /
`-o`, `projects cancel -d`, `gaps offer`), so a bob subprocess call is an established
pattern. This would be Ctrl+Enter's first use of it.

## 3. What the vault says (git census)

Method: I walked `~/bob` git history (one commit per sync, so roughly per write). For
each commit that touched that day's own daily note, I parsed the `## Pomodoros` section
before and after the commit. A "past record" is a new closed timed row that did not
come from closing the running row. MEET rows are excluded (calendar settles). The script
is summarized in the appendix. These are heuristics, but the signal is strong.

**All past records, 2026-10-15 → 2026-12-16 (480 non-MEET rows, ~7.6/day; December
alone 152 rows, ~9.5/day):**

| Duration | All 480 | December 152 | **The exact flow, 80** |
| --- | --- | --- | --- |
| 5m (`1`) | 265 (55%) | 104 (68%) | **42 (53%)** |
| 10m (`2`) | 125 (26%) | 35 (23%) | **25 (31%)** |
| 15m (`3`) | 50 (10%) | — | **8 (10%)** |
| 20–25m | 34 (7%) | — | 4 (5%) |
| ≥30m | 5 (1%) | — | 0 |

"The exact flow" means a past record that completed a link pulled out of an untimed
placeholder in the same write. That is this feature, done by hand with
`x=NAME…=!K`: 80 times in 63 days (~1.3/day).

Other findings:

- **84% (405/480) of past records end within 5 minutes of when they were written**, and
  83% (66/80) of the exact flow do. So "ending now" is the right default slot.
- **1–3 blocks cover 92% of all records and 94% of the exact flow.** Single-key digits
  cover practically everything; `1` is the right default.
- **62% (50/80) of the exact flow came from a placeholder holding other links**, which
  is why selection must be by identity rather than by placeholder name.
- **Fallback dumps (§2.1) are rare but nearly always wrong:** 8 non-MEET dumps, 7 into a
  different type, landing a median of 39 minutes after the destination session ended.
  Bryan mostly avoids the fallback by typing `x=` himself, which is the toil this
  removes.
- **Recording while another session runs is the minority case:** 62/480 (13%). I saw
  zero relocations into a running row since 2026-11-16.

## 4. Is this a good idea?

**Yes.** It turns a weekly-visible data bug (wrong-type attribution) and a daily
keyboard chore (`x=read1=!2`, after counting link positions) into one keystroke at a
moment Bryan is already pressing a key. The ledger becomes more truthful (time and
type) with less effort. That is the best kind of Bob change.

**Risks worth designing against:**

- **Ctrl+Enter is the hottest key in Bob.** It answers the `]s` review walk, runs
  rapid PRE chores (82 of 219 PRE answers come ≤2 s apart, per
  `decisions:ctrl-enter-leaves-pre`), closes Pomodoros, and toggles links. A modal on
  the wrong rows would be hated within a day, so eligibility must be narrow and exact.
- **Card fatigue.** One close can already show the Mail Close Card, the successor
  picker, and the Gap Note card. Adding a fourth card needs strict ordering and
  one-key answers.
- **Two surfaces and one contract.** If Obsidian and Mac compute windows separately,
  they will drift. bob must compute; clients render
  (`decisions:mac-capture-is-a-thin-client`, `decisions:start-now-shows-the-gap-it-brackets`).
- **Closing yesterday's work during morning review.** A NEXT row finished last night
  still has a placeholder link today. `0` (no session) must be one key.
- **Grammar sprawl.** `docs/capture.md` is about 13,000 lines. v1 should add zero
  grammar.

## 5. Requirement adjustments (called out)

| # | Adjustment | Why |
| --- | --- | --- |
| **A** | **Ask only when the link is in an *untimed* placeholder and nothing is running.** With an open timed row, keep today's behavior: the link joins the running session, which becomes a merged Pomodoro. | The running session *is* the time container. Recording while running is 13% of records, and I saw no running-row relocations. Asking there adds friction for little value. |
| **B** | **Exempt PRE/POST checklist rows, Event Tasks, recurring tasks, other days' notes, and mobile.** | PRE answers are rapid-fire. Event Tasks close by the meeting clock (`decisions:event-task-links-close-by-the-clock`). Recurring closes belong to Tasks and `!` refuses them. `x=` records today only. Mobile cannot run bob. |
| **C** | **Esc/`q`/Ctrl+[ cancel the close entirely.** `0` is the explicit "done, no session". | Matches the Mail Close Card ("any other key keeps the task open") and `decisions:q-and-ctrl-bracket-mirror-esc`. A cancel that half-writes is the worst outcome. |
| **D** | **`0` removes the link from today's plan.** It does not use the old last-closed-row fallback. | 7 of 8 fallback dumps were the wrong type. Removal follows `decisions:consumption-keeps-notes-and-recorded-time` (notes kept as clean text, only emptied placeholders removed). |
| **E** | **"Same machinery as `x=`" means the same planner and the same answer grammar (`E[s]`), selected by task identity.** It does not mean `x=NAME` placeholder reuse. | Reuse credits siblings (§2.2). In 62% of real cases the placeholder had siblings. |
| **F** | **Default slot is *ending now*; `~` cycles to *after the last session* and then to gaps (newest first).** | 84% of records end within 5 minutes of writing. `~` is already the `x=` placement sigil. |
| **G** | **Digits commit immediately.** If a digit would trim a neighbouring row, the first press explains and the second press commits with `!`. | One keystroke in the common case, and `!` keeps its `x=` meaning ("I mean to take time from that row"). |
| **H** | **Same-day reopen takes the record back.** If the recorded row is untouched, Ctrl+Enter on the task again removes it and restores the link. | Instant commit needs a cheap undo. This mirrors the successor take-back receipts Ctrl+Enter already uses. |
| **I** | **The capture panel asks with an in-panel step, not new grammar.** A typed-ahead spelling is optional follow-up work. | Matches the existing in-panel answer steps (successor offers, Mail Close, inbox routing, Gap Note) and adds no grammar risk. |
| **J** | **Plain `bob capture` never prompts.** Without `-T`, `!` behaves exactly as today. | Keeps scripts and older Mac builds working. Additive JSON and a new flag mean no `!` contract break (`decisions:bob-cli-releases-ride-a-daily-train`). |

## 6. Approaches considered

| Approach | Verdict |
| --- | --- |
| **Plugin builds an `x=` draft (`x=read1=!2`) and shells to `bob capture`** | ❌ Positional index can go stale between preview and commit. `x=NAME` reuse credits siblings unless every one is deferred. An `x=` completion writes no `[closed_at::]` minute. Two writers touch the gesture. |
| **JavaScript twin of the `x=` past planner in the plugins** | ❌ The `x=` planner (placement, guard, trims, clock pins, insert, gap offers) is large and Rust-only. A twin would need a lockstep vector suite forever. |
| **bob performs the whole Obsidian close (`bob capture -T 1 '!id'` with the task still open)** | ❌ for Obsidian. It bypasses Tasks recurrence, the plugin's successor picker and take-back receipts, walk-advance bookkeeping, and `closed_at` follow-ups, and successor recovery would run twice. ✅ for Mac, where bob already does the whole close. |
| **Auto-record 5 minutes with no prompt, plus an undo toast** | ❌ A hidden write on the hottest key. Digits typed while the toast is live collide with Vim counts. 32–48% of real records are not 5 minutes. Bryan asked for a prompt. |
| **Ask *after* the close (post-hoc card)** | ❌ Esc becomes ambiguous because the task is already closed. Successor picks land in the predecessor's placeholder slot, so the record must come after them while the question comes before. |
| **Only fix reconcile's fallback (strike in place instead of dumping)** | ⚠️ Cheap and worthwhile on its own (§10, follow-up), but it records no time, which is the main value. |
| **Recommended: ask first in a card, keep Obsidian's close pipeline, then one bob ledger write keyed by identity (`-T`)** | ✅ One planner, one writer per file per gesture, retry-safe, and the same contract on both surfaces. |

## 7. Recommended design

### 7.1 Eligibility

```mermaid
---
title: "When does Ctrl+Enter ask how long it took?"
accTitle: "Took card eligibility"
accDescr: "Four checks decide whether a close opens the Took card, joins the running session, or keeps today's close."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Linked in a placeholder?**`"}}
  Q2{{"`**A session running?**`"}}
  Q3{{"`**Exempt row?**`"}}
  PLAIN["`**Plain close**<br/>unchanged; no ledger link today`"]
  JOIN["`**Join running session**<br/>today's relocation, no card`"]
  KEEP["`**Today's close**<br/>PRE/POST, Event Task, recurring`"]
  ASK["`**Took card**<br/>record a past Pomodoro`"]
  Q1 -->|"No"| PLAIN
  Q1 -->|"Yes, under today's ()"| Q2
  Q2 -->|"Yes: open timed row"| JOIN
  Q2 -->|"No"| Q3
  Q3 -->|"Yes"| KEEP
  Q3 -->|"No"| ASK
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class Q1,Q2,Q3 decision
  class PLAIN,JOIN,KEEP muted
  class ASK outcome
  class ASK proposed
```

*Only a task planned in today's untimed placeholder, closed while nothing runs, and not
on an exempt row opens the Took card (dashed = proposed). Every other close keeps
today's behavior.*

Precisely: the gesture completes (open → Done) a non-recurring `#task` that is not an
Event Task and not a PRE/POST checklist row. Today's canonical daily note has at least
one **live dedicated** Task Link to it (the same definition as `isToday`) under an open
**untimed** `()` row. The same note has **no open timed row**. The client is desktop.
Gestures covered are Ctrl+Enter on the task line, on its Task Link in the placeholder,
and on a transclusion of it, plus `!note:id` in capture. Counted or multi-task closes
are v1.1 (one card, one shared session; §10).

Obsidian decides eligibility from ledger-tools' synchronous Today cache, so the card
opens with **no subprocess wait**. bob re-checks at commit and is authoritative. One
shared fixture (`tests/fixtures/took/eligibility.json`) keeps the Rust and JavaScript
predicates in lockstep, as `event_task_close/vectors.json` does today.

### 7.2 The answer is `x=`'s `E[s]`

The answer string is exactly the part of `x=E[s][!]` that comes before the second `=`.
The task outcome is fixed: it completes.

| Answer | Records |
| --- | --- |
| `1` (default) | 5 minutes ending at the next 5-minute mark: **14:50–14:55** at 14:54 |
| `3` | 15 minutes ending now |
| `2~` | 10 minutes starting where the last session ended (13:55–14:05) |
| `2~1245` | 10 minutes in the 12:45 gap |
| `3!` | 15 minutes ending now, trimming the neighbour's edge (`x=`'s `!` rules) |
| `fix2` | 10 minutes named FIX instead of the task's type (configured types only, `decisions:pomodoro-names-are-configured-types`) |
| `0` | No session: the task's placeholder links leave today's plan |

**Name:** the task's effective type (the `settle_closed` rule for one worked type),
falling back to the placeholder's name. It is automatic placement, so the name gate does
not apply. **Clock:** the counted-links rule; an off-clock task records `[off:: 5m]`.
**Placement and guard:** the `x=` planner, unchanged. **Row content:** the task's link
bullet moves out of its placeholder with its child notes, completed form
`~~[[…]]~~`. Siblings stay put. The placeholder is removed only if this emptied it;
otherwise `agree_entry` may rename it (`decisions:open-pomodoro-names-follow-task-links`).

### 7.3 The Obsidian Took card

```text
╭───────────────────────────────────────────────────────────────────────╮
│  ✓ DONE   Read Claude reset support request                  ● READ  │
│           How long did it take?                                       │
│                                                                       │
│   12:45 ┄┄┄ gap ┄┄┄ 13:45 ▐▌ FIX ▐▌ 13:55 ┄┄┄┄┄┄┄ 55m ┄┄┄┄┄┄┄ ▐█▌ 14:55  │
│                                                       ╰ 14:50–14:55   │
│                                                                       │
│   ①  5m    ②  10m    ③  15m    ④  20m    ⑤  25m    ⑥–⑨              │
│   ~  ending now   ·   after FIX 13:55   ·   gap 12:45                 │
│                                                                       │
│   x=read1                     0 no session  ·  = edit  ·  esc keep open│
╰───────────────────────────────────────────────────────────────────────╯
```

| Key | Action |
| --- | --- |
| `1`–`9` | Record N blocks (5N min) in the selected slot and close: **one keystroke** |
| Enter | Record the highlighted duration (starts on `1`) |
| `h`/`l`, ←/→ | Move the duration highlight; the ribbon's ghost block grows and shrinks live, and nothing commits |
| `~` / Tab (Shift-Tab back) | Cycle the slot: ending now → after last session → gaps (newest first) |
| `0` | Close with no session |
| `=` | Edit the `x=` token in place (any count, name, or slot); Enter commits; bob's teaching errors show inline |
| Esc / `q` / Ctrl+[ | Cancel: nothing written, task stays open |
| A digit that would trim a row | The first press shows "takes 5m from FIX · `3` again to trim (`x=read3!`) or `2` to fit"; the second press commits |

States:

- **Opening:** paints instantly from the Today cache and ledger-tools' day-ribbon model.
- **Offer arrives** (~0.13–0.25 s warm, 1.3 s cold, measured): slot labels and per-digit
  verdicts fill in, and digits that would refuse dim with bob's reason. A digit pressed
  before the offer arrives still commits; bob validates and a refusal reopens inline.
- **Committing:** the hint reads "recording…"; keys are swallowed (the existing gesture
  lock).
- **Refused at commit** (race, stale note): bob's message inline and the card stays. Esc
  still means "keep open" if the task is not closed yet (see ordering).

**What makes it beautiful:** it is the *same* mini-ribbon the Gap Note card, Day strip,
and Mac idle agenda already draw. The ghost block wears the theme hue bob reports
(`decisions:theme-hue-is-config-pin-exempt-area-hash`) and animates its width over
about 120 ms (respecting reduced motion). The keycaps reuse the Task Card's hollow
teaching digits. Times are monospaced. The live `x=read1` token sits bottom-left, so the
card *teaches the grammar* and shows it is the same machinery. The receipt is one line:
`✓ Done · READ 14:50–14:55 · 5m`, followed by the usual walk-landing tail inside a
review walk.

### 7.4 Gesture order: ask first, write last

```mermaid
---
title: "One Ctrl+Enter close: ask first, write last"
accTitle: "Took card gesture sequence"
accDescr: "The card opens from local state, the task closes through the existing pipeline, and bob writes the past Pomodoro last."
config:
  sequence:
    actorMargin: 24
    width: 110
    boxMargin: 6
    messageMargin: 24
---
sequenceDiagram
  autonumber
  actor B as Bryan
  participant C as Cycler
  participant K as Took card
  participant X as bob
  B->>C: Ctrl+Enter
  C->>K: open from today cache
  K-->>X: dry run (slot table)
  X-->>K: past_record offer
  B->>K: 1 (Esc = keep open)
  K->>C: took "1"
  C->>C: close, successors
  C->>X: capture -T 1 '!id'
  X->>C: row + gap offer
  C->>B: toast, walk, gap card
```

*The question comes before any write, so Esc is a clean cancel. bob writes the past
Pomodoro last, after successor picks have used the predecessor's placeholder slot.
Dashed arrows are the asynchronous preview.*

Full order for an eligible Obsidian close:

1. **Guards:** Mail Close Card for a Gmail Task (only `y` continues).
2. **Took card:** captures the answer. Nothing has been written yet.
3. **Existing close pipeline, unchanged:** Tasks set-status, the `[closed_at::]`
   follow-up, transclusion closes, then `finalizeClosedTasks` (recovery and the
   successor picker), with the plugin's own strike-in-place **skipped** for identities
   handed to bob.
4. **Save the daily note if it is open in an editor, then run
   `bob capture -T <answer> -f json -- '!<path>:<id>'`.** bob sees the task already
   Done and performs a **ledger-only settle**: no recovery, no offers (the plugin did
   those). It writes atomically with bob's usual changed-on-disk abort.
5. **Hand-offs:** the receipt toast, walk advance (`decisions:answering-advances-the-walk`;
   a Ctrl+J pin still parks per `decisions:successor-jump-parks-the-walk`), then the Gap
   Note card if bob's result carries `gap_note.offer`. A record ending now is an
   "unplaced tail record", so bob offers the stretch before it, exactly as `x=` does
   today.

**Why successors come before the record:** picked successors are linked *into the
predecessor's slot* ("Picked successor links are placed before retirement runs", capture
step 6). If the record ran first, it could empty and remove that placeholder.

**Failure modes:**

| Failure | Result |
| --- | --- |
| Esc on the Took card | Nothing written; the walk stays (no write → no advance) |
| bob refuses or fails at step 4 | The task stays closed. The plugin strikes the link in place (today's behavior) and shows bob's message plus a copy chip with the exact `x=` draft to record by hand (the Gap Note card's fill-chip pattern). Re-running `-T` is safe (below). |
| Eligibility changed since the card opened (a session started, the link moved) | bob refuses with `took_not_applicable`; same fallback as above |
| Daily note edited since the save | bob's existing changed-on-disk abort; the plugin retries once after re-saving, then falls back |
| Mobile, or bob missing | No card; today's close |

**Take-back (H).** The plugin keeps an in-memory receipt: daily-note path plus its bytes
just before and just after bob's write. A same-day Ctrl+Enter reopen of that task
restores the "before" bytes **only if** the note still equals "after" (a
preimage-checked write). That removes the recorded row and puts the link back in its
placeholder. Otherwise the reopen proceeds normally and a notice says
`READ 14:50–14:55 stays recorded (edited since)`.

### 7.5 bob-cli contract

`bob capture -T, --took <E[s][!]|0>`. Short alias `-T` is free; the name can be
bikeshedded.

- Applies to `!note:id` items. A draft with more than one eligible `!` item refuses
  `took_ambiguous` in v1.
- **Task open** (Mac): close exactly as `!` does today (`[closed_at::]` = capture minute,
  recovery, offers via `-p`/`-x`/`-X`). Retirement step 5 then records the past row
  *instead of* the fallback move.
- **Task already Done** (Obsidian): ledger-only settle. This extends today's
  idempotent `already_done` no-op, which makes Obsidian's call retry-safe.
- `0`: consume the task's live placeholder links; record nothing.
- Not eligible: refuse `took_not_applicable` (exit 1, nothing written), with the reason
  (`running_session`, `no_placeholder_link`, `event_task`, `recurring`, `not_today`).
- **Without `-T`: byte-identical to today.** When the item is eligible, dry runs and real
  runs add the offer below, so clients know to ask.

The additive `past_record` offer is precomputed by bob, the way `day_span.start_now` is:
a table the client selects from and never computes.

```json
"past_record": {
  "task": {"note": "dev", "block_id": "ref-claude-reset-support-request",
           "title": "Read Claude reset support request", "type": "READ"},
  "source": {"line": 73, "name": "READ", "siblings": 1},
  "name": "READ", "clock": "t", "hue": "…",
  "default": {"answer": "1", "slot": "now"},
  "slots": [
    {"key": "now", "label": "ending now", "suffix": "",
     "blocks": [{"n": 1, "start": "1450", "end": "1455", "verdict": "ok", "answer": "1"},
                {"n": 9, "start": "1410", "end": "1455", "verdict": "ok", "answer": "9"}]},
    {"key": "~", "label": "after FIX 13:55", "suffix": "~", "blocks": ["…"]},
    {"key": "~1245", "label": "gap 12:45–13:45 · 1h", "suffix": "~1245",
     "blocks": [{"n": 1, "start": "1245", "end": "1250", "verdict": "ok", "answer": "1~1245"}]}
  ],
  "ribbon": {"…": "the gap_note offer's neighbour beads"},
  "draft": "x=read1"
}
```

Each slot carries `n = 1…9` entries with `verdict` ∈ `ok | trim | refuse`, the exact
`answer` string to send back, and bob's teaching copy for refusals. When a window would
overlap a closed row, an entry looks like `{"n": 3, "verdict": "trim", "answer": "3!",
"trims": {"name": "FIX", "from": "1345-1355", "to": "1345-1350"}}`. The cost is a few
dozen `x=` resolver calls over already-parsed rows. On the Mac preview lane it applies
only to complete `!note:id` items, but
`decisions:capture-keystrokes-have-latency-budgets` still requires a benchmark before
and after.

### 7.6 Mac capture panel

- **Preview** (live dry run of `!dev:ref-claude…`): the completion card's ledger row
  "Moves its Task Link READ → FIX" becomes **"Asks how long it took · READ planned"**,
  with the default window drawn faintly.
- **Return** opens the **Took step** in the panel: the same ribbon, keycaps, and keys as
  Obsidian (`1`–`9`, Enter, `~`/Tab, `0`, `=`, Esc backs out to the draft). Then the
  existing successor-offer step runs if there are offers. Finally **one** `bob capture
  -T <answer> [-p …] -- '!note:id'` call, then the existing Gap Note card.
- Capability-gated on bob reporting `past_record`; older bob keeps today's behavior.
  macOS CI is the only gate there (watch the exact-SHA run with `/sase_monitor`).

### 7.7 The ledger afterwards

Today's dump (§2.1) becomes:

```markdown
- [x] (**1345-1355** [t:: 10m]) — FIX
	- ~~[[sase#^fix-stranded-escalate]]~~
		- Agent is fixing the configuration on Apollo now.
- [x] (**1450-1455** [t:: 5m]) — READ
	- ~~[[dev#^ref-claude-reset-support-request]]~~
- [ ] () — READ
	- [[job#^ref-paperclip-founding-engineer]]
```

Worked time, per-type stats, Gap Time, and Gap Notes all become correct without anyone
typing `x=`. Reconcile's existing same-type coalescing can merge back-to-back READ
records if Bryan closes two READ tasks in a row.

## 8. Governing decisions

| Decision | How it applies |
| --- | --- |
| `decisions:mac-capture-is-a-thin-client` | The Mac renders bob's `past_record`; one `bob capture` call per draft |
| `decisions:start-now-shows-the-gap-it-brackets` | Precedent: bob precomputes a step table and clients select by key, never compute |
| `decisions:answering-advances-the-walk` | The walk advances after the whole gesture; Esc = no write = stay |
| `decisions:ctrl-enter-leaves-pre` | PRE/POST rows are exempt; the rapid-fire guard is untouched |
| `decisions:successor-jump-parks-the-walk`, `decisions:unblocked-tasks-are-offered` | Successor picker stays and runs before the record; Ctrl+J still parks |
| `decisions:named-clock-pins-record-their-placeholder` | **Deliberately not followed** for closes: identity scope, no placeholder reuse (new decision below) |
| `decisions:consumption-keeps-notes-and-recorded-time` | `0` and link moves keep notes and remove only emptied placeholders |
| `decisions:open-pomodoro-names-follow-task-links` | The source placeholder's name re-agrees after its link leaves |
| `decisions:pomodoro-names-are-configured-types` | Derived names are automatic placement; typed `-T fix2` is gated |
| `decisions:event-task-links-close-by-the-clock` | Event Tasks are exempt; they close by the meeting clock |
| `decisions:off-clock-follows-tag-then-note-default` | The record's `[t::]` / `[off::]` uses the counted-links rule |
| `decisions:task-lines-carry-birth-and-close-minutes` | Close minutes are witnessed: Tasks' follow-up in Obsidian, the capture minute on the Mac |
| `decisions:q-and-ctrl-bracket-mirror-esc` | `q` and Ctrl+[ cancel the card like Esc |
| `decisions:capture-keystrokes-have-latency-budgets` | `past_record` on the preview lane must state and benchmark its cost |
| `decisions:bob-cli-releases-ride-a-daily-train` | Additive JSON plus a new flag: no `!`, ships on the train |

**New decision records to write once Bryan accepts** (through `/sase_memory_write`):

1. *Closing a planned task asks how long it took*: eligibility, ask-first and write-last
   ordering, Esc cancels, `0` = no session, digit = instant commit, take-back.
2. *A took record carries only the closed task's links*: identity scope instead of
   `x=NAME` placeholder reuse, with the 62%-siblings evidence.

## 9. Phasing

1. **bob-cli:** an identity-scoped mode in the `x=` past planner (fresh row, named by
   type, retirement's relocation planner moving the task's bullets into it); `-T/--took`;
   `already_done` ledger-only settle; the `past_record` offer; `took_*` refusals; shared
   eligibility fixture; docs (`docs/capture.md` § Completing tasks with '!',
   `docs/reference/json-outputs.md`, CLI help with the alias per CLI rules); benchmarks.
2. **bob-plugins:** ledger-tools `api.took` v1 (card, ribbon, keys); task-status-cycler
   eligibility check, ordering, skipping its own strike for handed-off identities,
   receipt take-back, Gap Note chaining; docs; `bob plugins sync`.
3. **bob-mac-capture:** preview row, in-panel Took step before successor offers,
   capability gate.
4. **Follow-ups:** see §10.

## 10. Open questions and follow-ups

1. **While a session runs**, should Ctrl+Enter also ask, defaulting to "joins BUILD"
   with the gap before it as the alternative? *Recommend: not in v1.*
2. **`0` semantics:** remove the link (recommended) or keep today's fallback?
3. **Batch closes** (`N<Ctrl+Enter>`, counted ranges): one card and one shared
   merged-type session. *Recommend v1.1.*
4. **Typed-ahead spelling:** extend `x=`'s link tail with `!note:id` (`x=2 !dev:foo` =
   "record 10 minutes and complete foo"). This would also cover *unplanned* quick tasks.
   *Recommend later, only if the step feels slow.*
5. **Reconcile's last-completed fallback:** fix it independently for every other close
   surface (checkbox clicks, agents accept, mobile), e.g. strike in place or consume when
   the destination's type differs. File it as its own task bead if Bryan agrees.

## 11. Recommended solution

Ship a **Took card / Took step**:

- **When:** a planned task closes (Ctrl+Enter in Obsidian, `!note:id` + Return in Mac
  capture) while its link sits in today's untimed placeholder and nothing is running.
  PRE/POST rows, Event Tasks, recurring tasks, other days, and mobile are exempt.
- **What it asks:** "How long did it take?" Digits `1`–`9` = 5-minute blocks, committed
  instantly. Enter = 5 minutes. The default slot is *ending now*, with `~` cycling to
  *after the last session* and the gaps. `0` = no session; Esc/`q`/Ctrl+[ = keep the
  task open.
- **How it writes:** one bob planner, the `x=` past planner in an identity-scoped mode,
  reached through `bob capture -T <E[s]|0> -- '!note:id'`. It records a fresh row named
  for the task's type, holding only that task's link, completed and clock-stamped, with
  sibling links left where they were.
- **Obsidian:** asks first, closes through its existing pipeline, then runs a ledger-only
  `-T` settle last. Same-day reopen takes an untouched record back.
- **Mac:** preview row → Took step → successor offers → one `bob capture` call → Gap
  Note card.
- **Shape of the work:** additive JSON plus a new flag (no breaking change). Two new
  decision records. The same ribbon, hue, and keycaps on every surface.

This covers 94% of what Bryan records today in one keystroke, removes the wrong-type
dumps, and keeps `x=` as the single source of truth for placing time.

## Appendix: evidence

- **Live dump:** vault commit at 2026-12-16 14:46 moved
  `dev#^ref-claude-reset-support-request` from `() — READ` into closed `1345-1355 — FIX`.
- **Dry runs** (2026-12-16 ~14:54 EST, `bob capture -d`): §2.2 table; timings 1.34 s
  cold, then 0.13–0.23 s.
- **Census scripts** (scratch only, not committed): parse `## Pomodoros` before and after
  each single-parent vault commit touching that day's own daily note
  (`git -C ~/bob log --since=2026-10-15 -- 2026/`). A past record is a new closed timed
  non-MEET row whose start was not an open timed row before. A fallback dump is a live
  link in an untimed placeholder that reappears struck under a closed row that already
  existed. The exact flow is a past record that strikes a link that was live in an
  untimed placeholder.
- **Docs read:** `docs/capture.md` (§ Recording a past Pomodoro, § Completing tasks
  with '!', § Confirming email-task closes), `docs/task-status-hooks.md` (§ Pomodoro
  Marker), `docs/gap-notes.md` (§ Offer rule, § Capture),
  `docs/reference/mac-capture/{capture-previews,keyboard,gap-notes,capture-panel}.md`;
  bob-plugins `docs/task-status-cycler.md`, `docs/bob-ledger-tools.md`,
  `docs/bob-navigation-hotkeys.md`; `task-status-cycler/src/130-plugin-references.js`;
  `bob-ledger-tools/src/249y-plugin-gap-note-card-modal.js`.
- **Decisions read:** listed in §8.
