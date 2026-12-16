# The Took card: closing a planned task records its past Pomodoro

> **Research query:** How should the `^ctrl-enter-creates-past-poms` task in `~/bob/bob.md`
> be designed and implemented so the feature is intuitive, reliable, and beautiful? Critique
> the plan (is it a good idea, and would a different approach be better?), call out any
> justified requirement adjustments, and end with a recommended solution.

![Infographic of the Took card: closing a planned task asks how long it took and records a past Pomodoro](ctrl_enter_took_card_infographic.png)

## Bottom line

**Verdict: build it.** All three researchers independently reached **build**, and the lead concurs. The
feature fixes a real, recurring ledger bug and automates a flow Bryan already performs
by hand about [1.3 times per day](#evidence). The consolidated design:

- **One "Took card", ask first, write last.** An eligible close (Obsidian Ctrl+Enter,
  or `!note:id` + Return in Mac capture) opens a [small card](#the-card) — "How long did it take?" —
  *before anything is written*. Digits `1`–`9` record that many 5-minute blocks in the
  selected slot and close the task; Enter accepts the default (5 minutes ending now);
  `~`/Tab cycles the time slot; `0` closes with no session; Esc/`q`/Ctrl+[ cancels with
  the task still open.
- **bob is the only ledger writer**, through a new identity-scoped mode of the existing
  `x=` past planner, reached by [a new answer flag](#bob-cli-contract) `bob capture -T, --took <E[s][!]|0>`
  on `!note:id` items. Dry runs grow an additive `past_record` offer table that both
  clients render and select from, never compute
  (`decisions:mac-capture-is-a-thin-client`,
  `decisions:start-now-shows-the-gap-it-brackets` precedent).
- **The record holds only the closed task's link** (plus its own child notes), in a
  fresh row named by the task's effective type. It deliberately does *not* reuse the
  placeholder the way `x=NAME` does — that reuse credits sibling links (62% of real
  cases had siblings) and drags unrelated prose notes into history (reproduced in
  [disposable-vault experiments](#why-the-existing-machinery-cannot-be-reused-as-is)).
- **Each surface keeps its close pipeline.** [Mac capture](#mac-capture) does the whole close in one
  `bob capture` call, as `!` does today. [Obsidian](#obsidian-asks-first-and-writes-last) asks first, closes through its
  existing pipeline (Tasks, `[closed_at::]`, successor picker, walk advance), then runs
  one retry-safe, ledger-only `-T` settle.

The rest of this report gives [the evidence](#evidence),
[the requirement adjustments](#requirement-adjustments-called-out) (clearly called out),
how [the three researchers' disagreements were resolved](#where-the-researchers-disagreed-and-the-resolutions),
[the recommended design](#recommended-design), [phasing](#phasing), and every
[open question with a recommended default](#open-questions-with-recommended-defaults).

## The problem and what happens today

The task asks: closing a task with Ctrl+Enter (or from the capture panel) should
prompt for a duration and Pomodoro time slot iff that task has an open Task Link in
today's daily file, using the same machinery as the `x=` capture syntax, with quick
selection and good defaults ("1" = a 5-minute Pomodoro).

Today, when a task closes while its link sits in an untimed placeholder
`- [ ] () — NAME`, both close paths end in the same retirement rule
(`docs/task-status-hooks.md` § Pomodoro Marker, verified at `26d8d2db`):

1. Move the link to the single open timed Pomodoro (the running one).
2. Otherwise move it, struck, to the **last completed Pomodoro in document order**.
3. Otherwise strike it in place.

Rule 2 is the bug this task is really about, and it fired live during the research.
At 14:46 on 2026-12-16, closing `dev#^ref-claude-reset-support-request` — a READ task
planned under `- [ ] () — READ` — moved its link into a closed **FIX** session that
had ended 51 minutes earlier:

```markdown
- [x] (**1345-1355** [t:: 10m]) — FIX
	- ~~[[sase#^fix-stranded-escalate]]~~
	- 🍅 ~~[[dev#^ref-claude-reset-support-request]]~~   ← a READ task, in FIX, 51 min late
```

Zero minutes are recorded, and the task is attributed to the wrong type and the wrong
time. The repair Bryan types by hand is `x=read1=!2` — after counting the link's
position in the lineup.

## Evidence

Two independent censuses agree on the shape of the data.

**Vault git history, 2026-10-15 → 2026-12-16** (cld; one commit per sync, `##
Pomodoros` parsed before and after each commit; 480 non-MEET past records, ~7.6/day):

| Finding | Number | Design consequence |
| --- | --- | --- |
| 5-minute records | 55% overall, 68% in December | `1` is the right default duration |
| 1–3 blocks | 92% of all records, 94% of the exact flow | single digits cover practically everything |
| Record ends within 5 min of being written | 84% (83% of the exact flow) | *ending now* is the right default slot |
| The exact flow (past record completing a link pulled from an untimed placeholder in the same write) | 80 times in 63 days (~1.3/day) | this feature, done by hand today |
| Exact-flow placeholders holding other links | 62% | selection must be by identity, not placeholder |
| Fallback dumps ([today's rule 2](#the-problem-and-what-happens-today)) | 8 total; 7 landed in a different type, median 39 min late | the fallback is rare *because* Bryan types `x=` instead; when it fires it is nearly always wrong |
| Records while another session ran | 13%; zero relocations into a running row since 2026-11-16 | running-session closes can keep today's behavior in v1 |

**Saved-ledger sample, Dec 1–15** (cdx; read-only `bob capture-pomodoros` /
`bob gaps list` under `BOB_NOW`): 287 completed rows, every endpoint on the 5-minute
grid (preserve the grid; show rounding); 5m is the mode (120/286) and 10m the median;
off-clock sessions skew longer (none at 5m, 14/34 at 15m — make 15m equally easy);
103 of 176 closed gaps carried a Gap Note (surface an existing annotation before
filling a gap); 40 rows had multiple children (protect unrelated bullets).

Both censuses are descriptions of the saved ledger; they cannot say how often a prompt
would help, only that the manual flow is frequent, short, recent, and identity-shaped.

## Why the existing machinery cannot be reused as-is

cdx ran matched dry-run/real-write experiments in 12 disposable vaults (installed
`bob 0.9.1+61`), and cld ran dry runs against the live day. Together they pin down why
every "just compose what exists" shortcut fails:

| Shortcut | What actually happens |
| --- | --- |
| Plain `!note:id` | Done at the gesture minute, but the struck link lands in the last completed row (the [live bug](#the-problem-and-what-happens-today)); no minutes |
| `x=NAME<n>=!<k>` (grk's proposal) | Correct minutes — but selection is positional (`!2` goes stale if the lineup changes between preview and commit), placeholder reuse records **sibling links as worked**, and in cdx's fixture the placeholder's unrelated prose note ("for later") **moved into history too** |
| `x=<n> @note:id` | Appends a *second* link to a fresh unnamed row; the original unstruck link remains under the placeholder |
| Unnamed `x=<n>=!<k>` | Binds the *first* untimed placeholder, which on the live day was the wrong one (CHORE/FIX, not BUILD) |
| `x=` complete + separate close | Two writers, a reconcile race, and `x=` completes write the completion **date alone, never `[closed_at::]`** (docs/capture.md lines 514, 6856 — verified) |

So `x=` has the planner this feature needs — placement, the overlap guard, `!` trims,
clock stamping, chronological insert, gap offers — but lacks a way to select by **task
identity**, and its named-placeholder reuse
(`decisions:named-clock-pins-record-their-placeholder`) is the wrong scope for a
close. That decision governs *clock pins*, where "the placement suffix says when, not
what"; a close knows exactly *what*. Deviating for closes needs a new decision record
([new records](#governing-decisions-and-new-records)).
[The shared-plan diagram](#figure-shared-plan) shows what each scope sends into history:
`x=NAME` reuse can carry siblings and prose along, while the proposed close moves only
the task's link and child notes.

<div id="figure-shared-plan">

```mermaid
---
title: "What moves from a shared plan into history?"
accTitle: "Named placeholder reuse and the proposed Took card"
accDescr: "Reusing a named placeholder can take other links and prose into a past session. The proposed close moves just the selected link with its child notes."
config:
  flowchart:
    nodeSpacing: 10
    rankSpacing: 18
    wrappingWidth: 260
---
flowchart TB
  subgraph TOOK["Proposed · Close by task ID"]
    direction TB
    D["`**Task link**<br/>To close`"]
    E["`**Siblings**<br/>Links, prose`"]
    F["`**Past session**<br/>Link + its notes`"]
    G["`**Plan**<br/>Other items`"]
    D -.->|"enters"| F
    E -.->|"stay in"| G
  end
  subgraph NOW["Today · Reuse with x=NAME"]
    direction TB
    A["`**Task link**<br/>To close`"]
    B["`**Siblings**<br/>Links, prose`"]
    C["`**Past session**<br/>Both together`"]
    A -->|"enters"| C
    B -->|"can enter"| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,D,E focus
  class C risk
  class F,G outcome
  class D,E,F,G proposed
  style NOW fill:none,stroke:#C0392B
  style TOOK fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_The proposed close gives the finished task its own session and leaves other links and notes in the plan._

</div>

## Requirement adjustments called out

Each item changes or tightens the task's four bullets. Everything else is kept.

| # | Adjustment | Why |
| --- | --- | --- |
| **R1** | **Narrow "iff an open task link in today's daily file" to: a live dedicated Task Link under an open *untimed* `()` placeholder, with no open timed row, on a non-exempt close.** Exempt: PRE/POST checklist rows, Event Tasks, recurring tasks, bank/gap/requirement rows, other days' notes, bulk multi-task closes (v1), mobile. | Today's definition (`decisions:today-is-read-from-the-ledger`) includes the running session, which already has a clock; `x=` refuses overlaps there. PRE answers are rapid-fire (82 of 219 ≤ 2 s apart, `decisions:ctrl-enter-leaves-pre`); Event Tasks close by the meeting clock; capture `!` already refuses recurring lines. |
| **R2** | **The capture panel prompts for duration *and* slot, not duration only.** Same card on both surfaces. | A duration without a slot dumps minutes at `ceil5(now)`, which can sit an hour past the last session. The slot table is one keypress away and bob already computes it. |
| **R3** | **"Same machinery as `x=`" means the same planner and answer grammar, selected by task identity — not `x=NAME` placeholder reuse, and not a client-composed positional draft.** The record is a fresh row holding only the closed task's link. | [Reuse experiments](#why-the-existing-machinery-cannot-be-reused-as-is): reuse credits siblings (62% of real cases) and drags prose notes into history; positions go stale. |
| **R4** | **Recording is opt-out per close, never automatic.** Enter records the default; `0` closes with no session in one key; Esc cancels entirely. | 32–48% of real records are not 5 minutes; a hidden write on Bob's hottest key would quietly invent work. Bryan asked for a prompt. |
| **R5** | **v1 adds zero capture grammar.** The card is a front-end to the planner; `-T` is a CLI answer flag, plain `bob capture` is byte-identical without it. | `docs/capture.md` is ~13,000 lines; CLI rules forbid subcommands under `bob capture`; additive JSON keeps older Mac builds working and rides the daily release train with no `!` break. |

## Where the researchers disagreed and the resolutions

| Question | cdx | cld | grk | Resolution |
| --- | --- | --- | --- | --- |
| Ledger write | new typed selection in the task-complete transaction; bob does everything | `-T/--took` identity flag; plugin closes, bob settles | client compiles `x=NAME<n>=!<k>` | **cld's `-T`**, with cdx's single-transaction shape on the Mac (where bob already owns the close). grk's draft is positional and inherits placeholder reuse; it would also need `x=` completes to start writing `[closed_at::]`, a semantic change the `-T` path avoids because the close still runs through `!`/Tasks, which already stamp the minute (`decisions:task-lines-carry-birth-and-close-minutes`). |
| Obsidian integration | intercept before first mutation; delegate whole close to bob | keep the plugin's close pipeline; bob runs a ledger-only settle last | bob does whole close; plugin skips `finalizeClosedTasks` | **cld's ordering** (ask first → existing pipeline → settle). Delegating the whole Obsidian close re-implements a battle-tested pipeline (Tasks recurrence, successor picker, walk bookkeeping) for no v1 gain; cdx itself gated that path behind parity tests. The plugin sequences its own subprocess calls, so the "two writers" are ordered, the settle is idempotent and retry-safe, and failure falls back to strike-in-place plus a copy chip with the exact manual `x=` draft. cdx's one-transaction delegation remains the end-state if the settle shows races in practice. |
| What Enter does | finishes with **no** new time; minutes are opt-in (`1 ↵`) | records the default 5 minutes | records the default 5 minutes | **Record 5 minutes.** Bryan's own spec names "1 → 5 minutes" as the good default; the eligible population is tasks he planned today and is finishing, where ~5m is nearly always more truthful than zero; the card is visible, `0` is one key, and take-back covers slips. cdx's dissent is honored by the 20-close trial ([open question 1](#open-questions-with-recommended-defaults)): if most prompts go unused, flip the default. |
| Digits | stage, Enter commits | **commit instantly**; a digit that would trim explains first and commits on the second press | stage, Enter commits (explicitly rejects pause-auto-submit) | **Instant commit, with the guard generalized** per cdx's "never silently jump backward": any digit whose window does not fit cleanly (trim needed, annotated gap, conflict) explains on the first press and commits only on an explicit second press. This is the only reading that honors "as few key presses as possible" — one key for 53–68% of real cases — and take-back ([below](#obsidian-asks-first-and-writes-last)) is its safety net. |
| Esc | task stays open | task stays open | skip recording but still complete | **Task stays open.** Matches the Mail Close Card precedent ("any other key keeps the task open") and `decisions:q-and-ctrl-bracket-mirror-esc` (back out one layer of a pre-write card = nothing happened). grk's concern — the chord meant Done — is answered by `0`, which is the one-key "done, no session". |
| Card while a different task's timer runs | yes, earlier slots only | no card; link joins the running session (today's behavior) | yes, bob picks next legal slot | **No card in v1** (cld). Zero running-row relocations since 2026-11-16 means the case barely exists; manual `x=` still covers it; offering earlier slots there is a clean v1.1 extension. |
| Default slot fails (occupied / annotated) | require explicit selection, show the Gap Note excerpt | dim with bob's reason | silently fall back to next legal slot | **Explicit selection** (cdx): show "5m won't fit here · choose an earlier time", surface `◦` plus the Gap Note excerpt on annotated rows, never silently move minutes backward. |
| `0` / link disposition | ordinary completion, predicted move shown | **consume** the link from today's plan; never the fallback dump | today's path (fallback dump) | **Consume** (cld): keep notes as clean text, remove only an emptied placeholder, per `decisions:consumption-keeps-notes-and-recorded-time`. 7 of 8 real dumps were wrong-type; showing a wrong move (cdx) is better than hiding it but worse than not making it. |
| Gap Note offer afterwards | keep, for qualifying records only | keep (bob's result carries `gap_note.offer`) | skip (a second card, wrong question) | **Keep parity with `x=`.** The offer rule already self-limits: an unplaced record offers only the gap it brackets, and only at ≥ `gaps.note_prompt` (default 15m) — see `202612/gap_note_prompt_missing_after_x_capture.md`, which confirms this is the contract Bryan expects after `x=`. |
| Multi-task closes / drafts | one list, all at zero | refuse `took_ambiguous` in v1 | exempt bulk drafts | **v1: single task only**; one-card batch close is v1.1. |

## Recommended design

### Eligibility

```mermaid
---
title: "When does a close open the Took card?"
accTitle: "Took card eligibility"
accDescr: "Three checks decide whether a close opens the Took card, joins the running session, or keeps today's close behavior."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Link in today's untimed ()?**`"}}
  Q2{{"`**Any timed row open?**`"}}
  Q3{{"`**Exempt row?**`"}}
  PLAIN["`**Plain close**<br/>unchanged; no plan link today`"]
  JOIN["`**Today's close**<br/>link joins the running session`"]
  KEEP["`**Today's close**<br/>PRE/POST, Event Task, recurring`"]
  ASK["`**Took card**<br/>record a past Pomodoro`"]
  Q1 -->|"No"| PLAIN
  Q1 -->|"Yes"| Q2
  Q2 -->|"Yes"| JOIN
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

*Only a non-exempt task whose live dedicated Task Link sits under one of today's open
untimed `()` placeholders, closed while no timed row is open, opens the Took card
(dashed = proposed). Every other close keeps today's behavior byte-identically.*
(Rendered with the shared PDF config, Mermaid CLI 12.0.0: 866.6 × 736 px, fit 75.3%;
source `took-eligibility.mmd`.)

Precisely: the gesture completes (open → Done) a non-recurring `#task` that is not an
Event Task and not a PRE/POST checklist row. The identity match is by resolved
vault-relative path + block ID against today's staged daily note; plain, embedded, and
aliased dedicated links qualify; struck links, mentions, prose, fences, dependency and
relation lines, and closed history do not. Gestures covered: Ctrl+Enter on the task
line, on its Task Link in the placeholder, or on a transclusion of it; and a whole-item
`!note:id` in capture. Tree/relation cascades, reopen, cancel, `x=` itself, and
unattended CLI use never ask. Obsidian decides eligibility from ledger-tools'
synchronous Today cache so the card opens with no subprocess wait; **bob re-checks at
commit and is authoritative** (a stale cache can never authorize a write). One shared
fixture (`tests/fixtures/took/eligibility.json`) keeps the Rust and JavaScript
predicates in lockstep, as `event_task_close/vectors.json` does today.

### The card

```text
╭───────────────────────────────────────────────────────────────────────╮
│  ✓ DONE   Read Claude reset support request                  ● READ  │
│           How long did it take?                                       │
│                                                                       │
│   12:45 ┄┄┄ gap ┄┄┄ 13:45 ▐▌ FIX ▐▌ 13:55 ┄┄┄┄┄┄ 55m ┄┄┄┄┄┄ ▐█▌ 14:55 │
│                                                      ╰ 14:50–14:55    │
│                                                                       │
│   ①  5m    ②  10m    ③  15m    ④  20m    ⑤  25m    ⑥–⑨               │
│   ~  ending now  ·  after FIX 13:55  ·  gap 12:45 ◦ lunch             │
│                                                                       │
│   x=read1                    0 no session · = edit · esc keep open    │
╰───────────────────────────────────────────────────────────────────────╯
```

| Key | Action |
| --- | --- |
| `1`–`9` | Record N blocks (5N minutes) in the selected slot and close — **one keystroke** when the window is clean |
| Enter | Record the highlighted duration (opens on `1` = 5m, ending now) |
| `~` / Tab (Shift-Tab back), ↑/↓ | Cycle the slot: ending now → after the last session → gaps, newest first; the ribbon's ghost block moves live; nothing commits |
| `h`/`l`, ←/→ | Move the duration highlight; the ghost block grows and shrinks; nothing commits |
| `0` | Close with no session (link consumed from today's plan, notes kept) |
| `=` | Edit the raw `x=` answer token in place (any count, name like `fix2`, slot, or `!` trim); Enter commits; bob's teaching errors show inline |
| Esc / `q` / Ctrl+[ | Cancel: nothing written anywhere, the task stays open |
| A digit whose window is dirty | First press explains — "takes 5m from FIX · press 3 again to trim (`x=read3!`) or 2 to fit" / "gap has a note: ◦ lunch" — second press commits |

**Durations stay on the 5-minute grid** (every sampled endpoint was on it); the
rounded end is displayed (`rounded +2m`), never called "now". The end-of-day midnight
boundary is allowed; a start before midnight is rejected. If a changed duration
invalidates the chosen slot, the selection clears with the reason. If no slot fits —
"No free 10m slot · try 5m or finish without time" — recording is disabled but `0` and
Esc remain. [The duration-choice diagram](#figure-duration-choice) traces where one digit
leads: a clean fit commits at once, a trim or Gap Note explains before committing, and any
other slot is picked explicitly.

<div id="figure-duration-choice">

```mermaid
---
title: "Proposed Took card · When is one digit enough?"
accTitle: "How a duration key behaves on the proposed Took card"
accDescr: "Clean slots take one press. A trim or gap note needs confirmation. If no slot fits, try less time, close without a session or cancel."
config:
  flowchart:
    nodeSpacing: 10
    rankSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  SLOT{{"`**Slot usable?**`"}}
  CLEAN{{"`**Clean fit?**`"}}
  ELSEWHERE{{"`**Fits elsewhere?**`"}}
  ONCE["`**One press**<br/>Record<br/>and close`"]
  WHY["`**First press**<br/>Show trim<br/>or gap note`"]
  AGAIN["`**Confirmed**<br/>Record<br/>and close`"]
  PICK["`**Other slots**<br/>Pick explicitly`"]
  NOFIT["`**Try less time**<br/>0 skips time<br/>Esc cancels`"]
  SLOT -.->|"Yes"| CLEAN
  SLOT -.->|"No"| ELSEWHERE
  CLEAN -.->|"Yes"| ONCE
  CLEAN -.->|"No"| WHY
  WHY -.->|"Repeat digit"| AGAIN
  ELSEWHERE -.->|"Yes"| PICK
  ELSEWHERE -.->|"No"| NOFIT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class SLOT,CLEAN,ELSEWHERE decision
  class WHY,PICK,NOFIT focus
  class ONCE,AGAIN outcome
  class SLOT,CLEAN,ELSEWHERE,WHY,PICK,NOFIT,ONCE,AGAIN proposed
```

_A clean slot takes one press. Trims and annotated gaps need confirmation. If nothing fits, shorten the session, close without time, or cancel._

</div>

**What makes it beautiful.** The mini time ribbon is the *same* ribbon the Gap Note
card, Day strip, and Mac idle agenda already draw — occupied time in the day ribbon's
muted type colours, the proposed interval as a single outlined ghost block (solid for
Worked, dashed `◌` for off-clock), wearing the theme hue bob reports
(`decisions:theme-hue-is-config-pin-exempt-area-hash`), animated ~120 ms (respecting
reduced motion). The keycaps reuse the Task Card's hollow teaching digits; times are
tabular/monospaced; the card keeps fixed height as selections change; shape, clock
label, and exact times carry the meaning without relying on colour. The live
`x=read1` token at bottom-left *teaches the grammar* and shows it is the same
machinery. The receipt is one line — `✓ Done · READ 14:50–14:55 · 5m` — followed by
the usual walk-landing tail inside a review walk. Announce selection changes together
for assistive tech ("Five minutes off clock, 09:10 to 09:15, rounded up two minutes");
full labels on every chip; normal Tab/arrow/Space radio-group behavior.

### The answer grammar and the row it writes

The answer string is the duration-and-placement part of `x=E[s][!]` — `1`, `3`, `2~`,
`2~1245`, `3!`, `fix2` — or `0`. The outcome is fixed: the task completes.

- **Name:** the task's effective type via the `settle_closed` one-worked-type rule,
  falling back to the placeholder's name; a typed name (`fix2`) stays gated to
  configured types (`decisions:pomodoro-names-are-configured-types`).
- **Clock:** the counted-links rule; an off-clock task records `[off:: 5m]`, which
  takes space but adds zero Worked minutes
  (`decisions:off-clock-note-defaults-filter-by-task-type`).
- **Placement:** the `x=` planner unchanged — same preflight, overlap guard on both
  clocks (including occupancy through now and future timed rows), `!` trim rules,
  chronological insert via the ledger placer, clock pins for gap fills
  (`decisions:gap-fill-tokens-pin-the-clock`). An older gap is accepted as a clock
  edge and absolute interval, never a row index; the rounded boundary is rechecked on
  submit and redisplayed if it moved; a day change invalidates the choice.
- **Row content:** the task's link bullet moves out of its placeholder with its own
  child notes, canonical struck form `🍅 ~~[[…]]~~` (attribution via the existing
  session-link scan). Sibling links, sibling notes, and the placeholder stay put; the
  placeholder is removed only if this operation emptied it, otherwise `agree_entry`
  may rename it (`decisions:open-pomodoro-names-follow-task-links`,
  `decisions:consumption-keeps-notes-and-recorded-time`).
- **Close stamps:** `[completion:: today]` plus `[closed_at::]` at the gesture minute,
  written by the close path that already owns it (Tasks' follow-up in Obsidian, the
  capture minute on the Mac). The recorded interval never forges the close minute,
  and the close minute never moves the recorded interval — two clocks, kept distinct.

The live bug from [the problem section](#the-problem-and-what-happens-today) becomes, after `Ctrl+Enter` `1`:

```markdown
- [x] (**1345-1355** [t:: 10m]) — FIX
	- ~~[[sase#^fix-stranded-escalate]]~~
- [x] (**1450-1455** [t:: 5m]) — READ
	- 🍅 ~~[[dev#^ref-claude-reset-support-request]]~~
- [ ] () — READ
	- [[job#^ref-paperclip-founding-engineer]]
```

Worked time, per-type stats, Gap Time, and Gap Notes all become correct without
typing `x=`. Reconcile's same-type coalescing may still merge back-to-back records.

### bob-cli contract

`bob capture -T, --took <E[s][!]|0>` (short alias per CLI rules; name bikesheddable):

- Applies to a single `!note:id` item; a draft with two or more eligible `!` items
  refuses `took_ambiguous` in v1.
- **Task open** (Mac): close exactly as `!` does today — `[closed_at::]` at the
  capture minute, dependent recovery, successor offers via the existing flags — with
  retirement's fallback move replaced by the identity-scoped past record (or, for
  `0`, by consumption).
- **Task already Done** (Obsidian's settle): ledger-only — no recovery, no offers (the
  plugin did those) — extending today's idempotent `already_done` no-op
  (docs/capture.md, `action: "already_done"`), which makes the plugin's call
  retry-safe.
- Not eligible: refuse `took_not_applicable` (exit 1, nothing written) with the
  machine-readable reason (`running_session`, `no_placeholder_link`, `event_task`,
  `recurring`, `not_today`, …).
- **Without `-T`: byte-identical to today**, including scripts and older clients.

When an item is eligible, dry runs (and real runs) add an additive `past_record`
offer: the task identity and title, source placeholder (line, name, sibling count),
derived row name, clock, hue, the default answer, and a slot table — each slot
carrying `n = 1…9` entries with `verdict ∈ ok | trim | refuse`, the exact answer
string to send back, bob's teaching copy for refusals, trim details, and any Gap Note
annotation on the slot. The client selects by key and never computes a window —
precedent: `day_span.start_now` (`decisions:start-now-shows-the-gap-it-brackets`).
The ribbon payload reuses the Gap Note offer's neighbour beads.

Implementation: extract reusable time planning and closed-row filing from
`src/native/capture/pomodoro_past.rs` (`compute_preflight`, `compute_pinned_preflight`,
`preflight_overlaps` — verified present) into an identity-scoped mode that writes a
fresh single-task row; extend `task_complete` retirement with a per-identity
destination override so the chosen occurrence (and only it) files into the new row,
rendered in canonical struck form, while other completions keep the original
destination set and can never fall back into the new row; file chronologically; run
the ordinary close once with the caller's scope (a plain-link gesture must never
acquire embedded-tree effects because the historical row now contains the link);
commit through capture's guarded batch (`src/native/capture/commit.rs`). Assert in
tests: one new session, the occurrence inside it, no remaining live copy, unchanged
unrelated minutes, no duplicate after running reconcile twice.

Cost note: the offer is a few dozen `x=` resolver calls over already-parsed rows, on
the dry-run lane only — but `decisions:capture-keystrokes-have-latency-budgets` still
requires naming the lane and benching before/after (`scripts/dev/bench_capture`,
`Scripts/capture-perf-report`; Mac p95: picker open ≤ 100 ms, local filter ≤ 16 ms,
settled preview ≤ 150 ms).

### Obsidian asks first and writes last

```mermaid
---
title: "One eligible Obsidian close: ask first, write last"
accTitle: "Took card gesture sequence"
accDescr: "The card opens from local state and asks before any write; the plugin closes the task through its existing pipeline; bob writes the past Pomodoro last."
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
  C->>K: open from Today cache
  K-->>X: dry run (slot table)
  X-->>K: past_record offer
  B->>K: 1 (Esc = keep open)
  K->>C: took "1"
  C->>C: close, successors
  C->>X: capture --took 1 '!id'
  X->>C: new row + gap offer
  C->>B: receipt, walk, gap card
```

*The question comes before any write, so Esc is a clean cancel; bob writes the past
Pomodoro last, after successor picks have used the predecessor's placeholder slot.
Dashed arrows are the asynchronous preview.* (Rendered with the shared PDF config,
Mermaid CLI 12.0.0: 861 × 655 px, fit 75.8%; source `took-sequence.mmd`.)

Order for an eligible close: **(1)** Mail Close Card for a Gmail Task (only `y`
continues); **(2)** the Took card — nothing written yet, and the card opens instantly
from the Today cache and ledger-tools' day-ribbon model, with slot labels and
per-digit verdicts filling in when the offer arrives (~0.13–0.25 s warm, 1.3 s cold,
measured; a digit pressed before the offer arrives still commits — bob validates);
**(3)** the existing close pipeline unchanged — Tasks set-status, the `[closed_at::]`
follow-up, transclusion closes, `finalizeClosedTasks` (recovery + successor picker) —
with the plugin's own strike-in-place skipped for the identity handed to bob;
**(4)** save the daily note if open in an editor, then
`bob capture -T <answer> -f json -- '!<path>:<id>'`; **(5)** receipt toast, walk
advance (`decisions:answering-advances-the-walk`; a Ctrl+J pin still parks per
`decisions:successor-jump-parks-the-walk`), then the Gap Note card iff bob's result
carries `gap_note.offer`.

Successors run before the record because picked successor links are placed into the
predecessor's placeholder slot before retirement; running the record first could
empty and remove that placeholder. A canceled Took card counts as **handled** so the
gesture cannot fall through to another Ctrl+Enter owner (e.g. closing the parent
Pomodoro); the walk lock releases on cancel; the opening keypress is swallowed until
key-up and repeats are ignored while busy; the mobile client and a missing/old bob
keep today's close untouched.

| Failure | Result |
| --- | --- |
| Esc on the card | Nothing written; walk stays (no write → no advance) |
| bob refuses or fails at step 4 | Task stays closed; the plugin strikes the link in place (today's behavior) and shows bob's message plus a copy chip with the exact manual `x=` draft (the Gap Note card's fill-chip pattern). Re-running `-T` is safe. |
| Eligibility changed since the card opened | `took_not_applicable`; same fallback |
| Daily note edited since the save | bob's changed-on-disk abort; retry once after re-saving, then fall back |
| Divergent split views / unverifiable buffers | refuse before asking |

**Take-back.** The plugin keeps an in-memory receipt (daily-note path, bytes before
and after bob's write). A same-day Ctrl+Enter reopen of that task restores the
"before" bytes only if the note still equals "after" (preimage-checked); otherwise the
reopen proceeds normally with a notice — `READ 14:50–14:55 stays recorded (edited
since)`. A later ordinary reopen always preserves recorded time. This is the cheap
undo that instant-commit digits require, mirroring the successor take-back receipts
Ctrl+Enter already uses.

### Mac capture

- **Preview** (live dry run of `!dev:ref-claude…`): the completion card's ledger row
  "Moves its Task Link READ → FIX" becomes **"Asks how long it took · READ planned"**,
  with the default window drawn faintly on the ribbon.
- **Return** opens the in-panel **Took step** — same ribbon, keycaps, and keys as the
  Obsidian card (`1`–`9`, Enter, `~`/Tab, `0`, `=`; Esc backs out to the draft, one
  layer, per `decisions:q-and-ctrl-bracket-mirror-esc`) — inserted in the existing
  `submit → choice → continueSubmit` pipeline before Pull-In and inbox routing, then
  the successor-offer step, then **one** `bob capture -T <answer> … -- '!note:id'`
  call, then the existing Gap Note card.
- **Capability-gated** on bob advertising `past_record` (decode with
  `decodeIfPresent`; never pass `-T` to an older binary; a submit with a made choice
  but lost support refuses before any writes). Draft, executable, vault, or
  generation changes invalidate the choice. Older bob or older app keeps today's
  behavior byte-identically.
- Swift renders and filters; it fetches no vault data on a digit and computes no
  windows. Bench the preview lane before and after; macOS CI is the only gate —
  watch the exact-SHA run with `/sase_monitor` after every push.

## Governing decisions and new records

Applied: `decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:start-now-shows-the-gap-it-brackets` (precomputed-table precedent),
`decisions:today-is-read-from-the-ledger` (narrowed predicate),
`decisions:answering-advances-the-walk`, `decisions:successor-jump-parks-the-walk`,
`decisions:ctrl-enter-leaves-pre`, `decisions:event-task-links-close-by-the-clock`,
`decisions:q-and-ctrl-bracket-mirror-esc`,
`decisions:consumption-keeps-notes-and-recorded-time`,
`decisions:open-pomodoro-names-follow-task-links`,
`decisions:pomodoro-names-are-configured-types`,
`decisions:off-clock-note-defaults-filter-by-task-type`,
`decisions:gap-fill-tokens-pin-the-clock`, `decisions:gap-time-is-read-from-the-ledger`,
`decisions:gap-notes-follow-their-stretch`,
`decisions:task-lines-carry-birth-and-close-minutes`,
`decisions:close-selections-list-explicitly`,
`decisions:unblocked-tasks-are-offered`,
`decisions:theme-hue-is-config-pin-exempt-area-hash`,
`decisions:bob-cli-releases-ride-a-daily-train` (additive flag + JSON; no `!`).

Deliberately deviated from: `decisions:named-clock-pins-record-their-placeholder` —
identity scope instead of placeholder reuse, for closes only.

**New decision records to write once Bryan accepts** (via `/sase_memory_write`):

1. *Closing a planned task asks how long it took* — eligibility, ask-first/write-last
   ordering, Esc cancels, `0` = no session, digit = instant commit with the
   dirty-window guard, take-back.
2. *A took record carries only the closed task's links* — identity scope, no
   placeholder reuse, with the 62%-siblings and prose-drag evidence.

## Phasing

1. **bob-cli:** identity-scoped mode of the `x=` past planner; retirement's
   per-identity destination override; `-T/--took`; `already_done` ledger-only settle;
   the `past_record` offer; `took_*` refusals; shared eligibility fixture; docs
   (`docs/capture.md` § Completing tasks with '!', `docs/reference/json-outputs.md`,
   CLI help — read `sase/memory/docs.md` and `cli_rules.md` first); benches.
2. **bob-plugins:** ledger-tools Took card (ribbon, keycaps, keys);
   task-status-cycler eligibility check, ordering, handled-cancel, skip-own-strike for
   handed-off identities, take-back receipt, Gap Note chaining; docs;
   `bob plugins sync`.
3. **bob-mac-capture:** preview row, in-panel Took step before successor offers,
   capability gate; bench; watch the exact-SHA macOS CI run.
4. **Follow-ups (separate work):** fix reconcile's last-completed fallback for every
   *other* close surface (raw checkbox clicks, agent closes, mobile) — e.g. strike in
   place or consume when the destination's type differs; batch closes; the
   while-running variant; an optional typed-ahead `x=` spelling.

Tests to pin first (merged from all three): golden identity — the card's default
answer dry-run equals the equivalent manual capture byte-for-byte; the [live-bug](#the-problem-and-what-happens-today)
fixture; shared placeholders, duplicate names, aliases, nested detail, multiple clock
policies, an overdue running row, midnight, annotated gaps, a stale choice, a failed
second file write (fault-injected), reconcile run twice; ineligible vectors (running
session, no link, recurring, PRE, Event Task, bulk draft); skip (`0`) and cancel
(Esc) vectors; walk advance/park; Mail `y`-gate; double Return; undo after another
edit; older-executable capability fallback; Worked/Gap Time/attribution recomputed
from the final ledger.

## Open questions with recommended defaults

1. **Enter records 5 minutes by default?** — **Yes** (cdx dissents). Check with a
   personal trial over ~20 eligible closes: if most prompts end in `0`/Esc, flip the
   default to "no new time" and make minutes opt-in (`1 ↵`), or move the card behind
   an explicit "finish with time" action. Any duplicate row, accidental parent close,
   or overwritten note blocks release regardless of usage.
2. **Digits commit instantly?** — **Yes**, with the dirty-window two-press guard and
   take-back. Fallback position (grk/cdx): digits stage, Enter commits — costs one key
   on every use.
3. **Card while a different task's timer runs?** — **Not in v1**; the link keeps
   joining the running session. Revisit with earlier-slots-only (cdx/grk) in v1.1.
4. **`0`'s link disposition?** — **Consume from today's plan** (notes kept, only
   emptied placeholders removed); never the last-completed dump. Alternative: strike
   in place.
5. **Gap Note offer after the record?** — **Keep `x=` parity** (it self-limits to
   noteworthy bracketed gaps, ≥ 15m by default).
6. **Should every `x=` complete write `[closed_at::]`** (grk's A8)? — **Not in v1.**
   This gesture gets its minute from the `!`/Tasks path already; changing general
   `x=` semantics is a separate decision if Bryan wants it.
7. **Flag spelling `-T, --took`?** — **Yes**; pure bikeshed, any short+long pair
   satisfying CLI rules works.
8. **Multi-item drafts / counted batch closes?** — **v1 refuses `took_ambiguous` /
   exempts batch**; v1.1 offers one card with one shared session.
9. **Ship order?** — **bob-cli → bob-plugins → Mac.** Obsidian Ctrl+Enter is the
   headline surface of the task; the Mac decodes additively whenever it lands. (cdx
   preferred Mac first; either works once bob-cli lands.)
10. **[Take-back](#obsidian-asks-first-and-writes-last) in v1?** — **Yes**; it is what makes instant-commit digits safe.

## Provenance

Consolidated research for `bob.md#^ctrl-enter-creates-past-poms` ("Closing tasks with
task links should create past pomodoros!"). Lead synthesis of three independent
reports (`__cdx`, `__cld`, `__grk`, in this directory) plus the lead's own
verification against bob-cli `26d8d2db`, the decisions roster, CLI rules, and
`docs/task-status-hooks.md` / `docs/capture.md`. Written 2026-12-16.

- `ctrl_enter_took_card__cdx.md` — disposable-vault write experiments, saved-ledger
  sample, interaction/accessibility design, Rust transaction design, Mac/Obsidian
  integration risk analysis.
- `ctrl_enter_took_card__cld.md` — vault git census, live bug capture, `-T/--took`
  architecture, Took card design, ordering and failure modes, decision mapping.
- `ctrl_enter_took_card__grk.md` — `x=` grammar analysis, requirement critique,
  Record-card sketch, `closed_at` gap, alternatives table (figures:
  `eligibility.{mmd,svg,png}`, `write-path.{mmd,svg,png}`).
- Lead verification (this report): decisions roster + 10 governing records read in
  full; `sase/memory/cli_rules.md`; `docs/task-status-hooks.md` § Pomodoro Marker
  retirement order; `docs/capture.md` `already_done` / recurring-refusal /
  date-only-`x=`-complete lines; presence of `pomodoro_past.rs` preflight functions,
  `task_complete.rs`, `commit.rs`, `plan_structural_changes`;
  `202612/gap_note_prompt_missing_after_x_capture.md` for the Gap Note offer
  contract; figures re-rendered and measured (`took-eligibility`, `took-sequence`).
