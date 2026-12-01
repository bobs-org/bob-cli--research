# One-key task type completion in the capture panel (`#`, `=`, `x=`)

*Researcher: cld · 2026-12-01 · Task: `bob.md ^type-cmpl-in-one-key`*

## TL;DR

- **Yes, build it.** Your seven configured types (BUILD, CHORE, FIX, MEET, PLAN, READ,
  WRITE) all have different first letters, so one letter always picks the type. Auto-accept
  turns `#f⇥` into `#f` and `=f⏎⏎` into `=f⏎`. That saves one key per use and, more
  importantly, removes the "check the menu, then accept" step. It also matches the panel's
  existing alias culture (`.`→`@`, `/`→`#`, `xx`→`x!`).
- **bob decides; the Mac applies.** Add an additive `auto_accept` object (plus a
  per-row `accelerator`) to `bob capture-complete`. The Mac panel applies it with a
  new editor "arm", following the same pattern as the existing lead-peel and
  overtype arms. Do **not** make the Mac infer uniqueness from the rows. Today
  `#o` returns exactly one usable row, CHORE (a *substring* match), so that
  heuristic would wrongly turn `#o` into `#chore`.
- **`#` needs no vocabulary change.** The `#type` marker already refuses
  unconfigured names. **`=` and `x=` do need one.** Under today's open-name rule,
  `=f` has two valid meanings: start FIX, or create a Pomodoro named `F`. The probe
  shows that create row, so bob cannot honestly prove `f` is unique. Close
  **creation** of Pomodoro names to the configured types. The data says this costs
  nothing: **0 of 670** named sessions since Oct 20 used a non-type name.
- **Adjusted requirements** (details in [Requirement adjustments](#requirement-adjustments-called-out)):
  - Backspace reverts to the *longest ambiguous prefix*, which is `#` today.
  - The rest of the name is absorbed if you keep typing it.
  - Auto-accept inserts the marker only. Tab adds the type lead, so `#f⇥` still gives
    exactly `#fix Fix ▌`.
  - A short Return grace window covers the transition.
  - The vocabulary closure covers new names only and never rewrites history.

## What was asked

1. In the capture panel's `#` type menu, auto-accept as soon as the typed characters
   identify exactly one configured type: `#f` → `#fix ` (with a trailing space).
2. A Backspace right after that reverses the expansion to `#` and reopens the type menu.
3. Do the same for `=` (named start) and `x=` (past session), without a trailing space.
4. If needed, retire custom (non-type) Pomodoro names.

## Evidence

### Current behavior (probed live on apollo, bob 0.6.0, grammar 40)

| Draft (caret at end) | Context | Rows bob returns today |
| --- | --- | --- |
| `#` | `task_type` | 7 configured types, `initial_selection: none` |
| `#f` | `task_type` | `#fix ` (with `lead` Fix), refused `#f ` (`type_not_configured`) |
| `#o` | `task_type` | **`#chore `** (substring match on "o"), refused `#o ` |
| `Fix it #m` | `task_type` | `#meet` (**no** trailing space at the trailing edge), refused `#m` |
| `=` | none | none (a bare `=` is a complete "start next" action) |
| `=f` | `pomodoro_start_name` | `fix` (open placeholder, next up), **create row `#"F"`** |
| `=b` / `=3b` | `pomodoro_start_name` | `build` ("again" row), **create row `#"B"`** |
| `x=` / `x=2` | `pomodoro_past_name` | 7 type rows |
| `x=f` | `pomodoro_past_name` | `fix`, **create row `#"F"`** |
| `x=s` | `pomodoro_past_name` | `s`: today `x=s` parses as a Pomodoro named `S` |

Commit-time facts from `bob capture --dry-run`:

- `=f` already starts the open FIX placeholder, because start resolution matches
  "whole slug, else prefix" against today's ledger.
- `=b` creates BUILD through the completed BUILD "again" row.
- A letter with no ledger match would create a one-letter Pomodoro (for example
  `W` on a day without WRITE).
- `#f Test task` refuses with `type_not_configured`.

Interactively, the open menu catches the first Return: `=f⏎` accepts the FIX row, and
a second ⏎ submits.

Latency: `bob capture-complete` takes 10–40 ms for these drafts on apollo. That is
usually faster than the gap between keystrokes, but not always, so the design must
handle stale responses and fast typing.

### Your vocabulary and usage

- `~/.config/bob/config.yml` `types:` lists BUILD, CHORE, FIX, MEET, PLAN, READ,
  WRITE. Their first letters (b, c, f, m, p, r, w) are all different, so one letter
  identifies each type.
- `plan.inventory_labels` lists LATER, MISC, and NEW FEATURES. Note that **MISC
  would share `m` with MEET**.
- `capture.type_leads` sets leads for BUILD, FIX, PLAN, READ, and WRITE.
- Named Pomodoro rows across daily notes, grouped by whether any `+` component is
  not a configured type:

  | Month | Named rows | Rows with a non-type component |
  | --- | --- | --- |
  | 2026-08 | 48 | 41 |
  | 2026-09 | 242 | 174 |
  | 2026-10 | 452 | 68 (none after Oct 19) |
  | 2026-11 | 655 | **0** |
  | 2026-12 (so far) | 15 | **0** |

  `bob types list -a` agrees: the most recent non-type names (MEMORY, BUGS, PUBLIC)
  were last used Oct 19. Custom names are already behaviorally retired; only the code
  path remains.
- Explicit `[type::]` fields on tasks created in November:

  | Type | Count |
  | --- | --- |
  | FIX | 203 |
  | PLAN | 20 |
  | CHORE | 11 |
  | READ / BUILD / WRITE / MEET | 6 combined |

  A `#type` marker that matches the inherited type writes no field, so these counts
  understate how often markers are typed. `#f` is the main beneficiary, at roughly 7
  or more per day. Named sessions run about 22 per day.
- About 51% of November FIX titles start with "Fix", and about 65% in the last week,
  after leads shipped. The FIX lead is earning its keep. This matters for the
  [lead design](#leads-marker-only-auto-accept-tab-adds-the-lead).

### Code anatomy

**bob-cli**

- `src/native/capture_complete/task_types.rs`:
  - `rows_in_empty_order` lists configured types, drops reserved clock tags, and
    shows hidden rows only on an exact match.
  - `match_rank` ranks exact (0), prefix (1), then **substring (2)** matches.
  - `candidate` adds a trailing space only at the *leading* edge.
  - A refused "typed" row is appended whenever there is no exact match.
  - `attach_leads` runs only for a new subject at the leading edge.
- `src/native/capture_complete/pomodoros.rs` `pomodoro_candidates_inner` calls
  `theme_menu::compose`, the PT7 menu. Group C is the create row "when the query is
  creatable and no A or B row is an exact match" (`docs/task-types.md` PT7). That row
  *is* the custom-name feature.
- `docs/task-types.md` PT12 says of the vocabulary: "Warnings never block anything;
  there is no strict mode." The `#<type>` marker is the one stated exception.
- `bob capture-rewrite` is documented as lexical and config-free, apart from two
  bounded route-policy reads. It runs only on specific trigger keys.

**bob-mac-capture**

- `CapturePanelModel.swift`:
  - The text-change handler starts the **rewrite** lane only for specific keystrokes:
    requirement-marker space, drawer star, hash/equals probes, separator toggles and
    sigil aliases, and bare `@@`.
  - The **completion** lane (`scheduleAnalysis`) runs on every edit. That lane can
    carry auto-accept without extra subprocesses.
  - Precedent "arms" to copy:
    - `TypeLeadPeel`: one Backspace removes an untouched lead.
    - `requirementMarkerOvertypeArm` and `drawerMarkerOvertypeArm`: absorb overtyped
      `]` and `*`.
    - `hashItemStartRestoreArm`: Space or Escape restores `\`.
    - `meaningChangingRewriteHold`: holds input and Return until bob answers.
  - `applyTaskTypeLeadReplacement` already applies a two-undo-group accept (marker,
    then lead) as native rewrite edits.
- `docs/keyboard.md`: with a completion menu open, Tab accepts the selected row and
  Return does the same. With no selected row, Return captures. So today's muscle
  memory is `#f⇥`, `#f⏎`, and `=f⏎⏎`.

**bob-plugins.** Obsidian pickers that can *create* a named entry from a typed name:

- the block-id-prompt Pomodoro link picker (`row.kind === "new"`/`"split"` in
  `122-plugin-pomodoro-link-picker.js`);
- the navigation-hotkeys bullet move ("into a new named one below");
- the themes manager.

**Prior research.** `research:202611/capture_type_lead_words/capture_type_lead_words.md`:

- It rejected a *keystroke auto-rewrite* for leads because it "fires without the
  offer-accept consent gesture".
- It showed that one-key rejection is what makes an auto-insertion pay
  (break-even *p = E/(L+E)*). Both points shape the lead and Backspace rules below.

### Governing decisions consulted

| Decision | Bearing on this design |
| --- | --- |
| `decisions:mac-capture-is-a-thin-client` | bob must decide uniqueness. The Mac "may filter or rank … never decides syntax". |
| `decisions:capture-sigils-say-where-what-how` | Commit matching is exact, and "prefix assistance never decides what exists". Editor auto-accept writes the full name into the draft, so commit stays exact. Commit-time abbreviations would reopen this decision. |
| `decisions:capture-reserves-clock-tags` | `#off`, `#on`, `#offclock`, `#off-clock`, and `#untracked` must count as competitors at item edges. |
| `decisions:theme-hide-is-recent-only` | "Typing the name stays unchanged", so hidden configured types still compete for prefixes. |
| `decisions:pomodoro-theme-is-one-component` | Identity is by component key. The closure checks each `+` component. |
| `decisions:open-pomodoro-names-follow-task-links` | Its label and container guards become legacy-only once creation is closed. |
| `decisions:relation-equals-alias-and-flips` | Precedent for a 350 ms fast-key window. |
| `decisions:bob-cli-releases-ride-a-daily-train` | The closure is a CLI behavior break and needs `!`. Auto-accept is additive. |

## Is this a good idea? (critique)

**For it**

- The vocabulary is small, closed, deliberately curated, and stable. That is exactly
  where "type a letter, get the thing" works well.
- Every letter is already unique, so the common case is one key.
- The panel already has a dense layer of keystroke assists that bob proves and the Mac
  applies. This feature fits that architecture instead of inventing a new one.
- Muscle memory transfers if the arm absorbs overtyped letters and gives Tab its old
  meaning.

**Against it, and the mitigations**

1. **The gain is modest.** It saves about one key per use, or one key plus one Return
   for `=`. The deeper win is feel: types become one-key commands. Worth it at about
   30 uses a day, but only if the guardrails below keep the failure modes cheap.
2. **Text changes without a confirmation.**
   - Mitigation: Backspace undoes the auto-accept in one key.
   - Mitigation: overtyped letters are absorbed.
   - Mitigation: auto-accept fires only on a typed key, never on paste, deletion,
     caret moves, or restored drafts.
3. **Vocabulary drift silently changes prefixes.** Adding REVIEW would make `r`
   ambiguous with READ.
   - This fails safe: an ambiguous prefix never expands, it just shows the menu.
   - It does break muscle memory. Mitigation: show each row's accelerator (the
     minimal unique prefix) in the menu and in `bob types list`, so you can see the
     change.
   - If collisions ever become common, add explicit per-type keys then. Don't build
     that now.
4. **Accept keys change meaning during the transition.**
   - Today `=f⏎⏎` means "accept, then submit".
   - After the change, the first ⏎ submits.
   - The Mac ignores Returns while submitting (`guard !isSubmitting`). Once the panel
     hides, though, a stray second ⏎ goes to the frontmost app. This is plausible but
     unmeasured.
   - Mitigation: a short Return grace window.
5. **Retiring custom names spans three repos and touches several write paths.**
   - Mitigation: scope it to *creating* names, keep every read path (history, Stats,
     hues, rename and split) tolerant, and leave any dead-code removal to a later,
     optional cleanup.

**Alternatives I would not take**

- **Space accepts a unique match.** `#f␣` costs the same three keys as today's `#f⇥`,
  so it is not an improvement.
- **Commit-time abbreviations** (`#f` captured as FIX). This makes CLI and paste
  input ambiguous whenever the vocabulary changes, and it reopens
  `capture-sigils-say-where-what-how`.
- **Explicit per-type keys in `types:`.** Extra config, and older bobs drop the whole
  `types:` block when a value is a mapping (the prior lead research checked this). Keep
  it as the fallback if collisions appear.
- **Doing it in `capture-rewrite`.** That lane is not triggered by letters and is
  documented as config-free.

Verdict: good idea, with the adjustments below.

## Design analysis

### Where the decision lives

| Option | What it is | Verdict |
| --- | --- | --- |
| A. Mac heuristic | Auto-accept when the response has one non-refused row | **Reject.** Breaks the thin-client rule. Concretely wrong: `#o` has exactly one usable row (CHORE, a substring match). `=f` has two rows (FIX plus a create row), so the Mac would need to know what a create row means. |
| B. `capture-complete` `auto_accept` (**recommended**) | bob proves uniqueness for the field at the caret and returns which row to apply, what Backspace restores, and what may be overtyped | **Adopt.** It rides the completion lane that already runs on every edit, so there are no extra spawns. Additive JSON: older Macs ignore it and older bobs omit it, so the repos need not ship together. bob owns every grammar edge case. |
| C. `capture-rewrite` rule | New `expand_type_prefix` rule | Reject. The Mac would have to start the rewrite lane on every letter. It would break the lane's config-free contract and duplicate completion's field detection. |
| D. Commit-time abbreviations | Grammar accepts `#f` as FIX | Reject. Saved drafts and templates change meaning when the vocabulary changes, and it reopens a decision. |
| E. Configured per-type keys | `FIX: {color: red, key: f}` | Defer. More stable, but extra config, and older bobs drop the whole `types:` block on mapping values. Revisit if prefixes start colliding. |

### What "uniquely identifies" must mean

bob returns `auto_accept` only when **all** of these hold:

1. **The vocabulary is closed for the field.**
   - `#` (`task_type`): always, because `types:` is configured.
   - `=` and `x=`: only once Pomodoro-name creation is closed (see the next section).
   - Without a configured `types:`, bob never auto-accepts.
2. **The field is one of `task_type`, `pomodoro_start_name`, or `pomodoro_past_name`.**
   - Never drawers, sections, notebook sections, wikilink headings, or routes. Those
     are open vocabularies.
   - Link-suffix names (`@route:id#f`), `=*`, and `=/` can come later through the same
     mechanism.
3. **The query is a bare spelling, typed at the very end of the token.**
   - The query is non-empty.
   - It is not a `#"…"` literal and not a `=#…`/`x=#…` form. Literals are the
     explicit-spelling path and are never rewritten today.
   - The caret is at the end of the field and nothing is glued after it.
4. **Exactly one competitor matches, by prefix only.**
   - "Matches" means it starts with the query, compared case-insensitively on slug or
     key.
   - Substring matches never count: `#x` must not become FIX.
   - Competitors are:
     - every configured type, *including hidden ones*;
     - for `#`, the reserved clock-tag spellings. A future type `OPS` must not swallow
       `#o`, because `#off` and `#on` need it.
5. **The query is a strict prefix of the matched name.**
   - If you typed the whole name yourself, nothing auto-happens.
   - This also handles FIX vs FIXES: `#fix` is then a prefix of two names, so it never
     auto-accepts.
6. **The matched row is visible and not refused.**
   - The subject is valid (no note-heading or project-note refusal).
   - The draft is not a template.
   - The config kill switch is not off.
7. **The result checks out on re-parse.** bob parses the accepted draft again and
   confirms it yields the same field kind naming that type. This is the same "prove it
   by running it" discipline the sigil-alias tips use. Grammar-reserved spellings such
   as `=x…` (close-shaped) are then handled by construction.

**Accelerators.** For each configured type, bob can also report its minimal unique
prefix, for example `accelerator: "f"` on FIX. It is omitted when the type is a prefix
of another. The Mac can underline that part of the row label. This teaches the
one-key path and makes vocabulary drift visible.

### Do we need to retire custom Pomodoro names?

- **For `#`: no.** The marker already refuses unconfigured types.
- **For `=` and `x=`: yes, at least for bare spellings.** Under open names, every
  prefix is also a legal new name: `=f` can mean "start FIX" or "create F". There are
  three ways to close it:

| Option | Effect | Assessment |
| --- | --- | --- |
| Keep open names | No `=`/`x=` auto-accept possible | Fails the request |
| Close only *bare* spellings; custom names via `=#"…"` | `=lunch` still works (no type starts with `l`) but `=bets` is hijacked by BUILD | Inconsistent and surprising. Keeps all the label and container machinery alive for a feature unused since Oct 19. |
| **Close creation: new names must consist of configured types** (**recommended**) | `=`, `x=`, link names, and Name-it create only type names, single (`BUILD`) or merged (`BUILD + FIX`). Unnamed entries stay valid. Selecting a legacy non-type entry that already exists today stays valid. | Matches what `#type` already does and what the data shows. The refusal teaches "add it under `types:`", the same path `type_not_configured` teaches. |

Closure rules I would adopt:

- It applies only when `types:` is configured and valid. Without a vocabulary, nothing
  changes. That keeps test fixtures and other setups stable.
- **Only writes change.**
  - Old daily notes keep their names.
  - Stats, `bob types list -a`, the hue rules, and `bob types rename`/`split` keep
    working on historical names.
  - Hand edits in Obsidian cannot be prevented. `bob plan`'s existing
    `theme_not_configured` lint keeps flagging them.
- New refusal `pomodoro_name_not_configured`, mirroring `type_not_configured`. It
  offers "did you mean", explains how to add the name under `types:`, and puts no
  escape hatch in the copy.
- Completion drops non-type create rows. A query that matches nothing gets one refused
  row explaining why, as `task_type` does today.
- **Inventory labels** (LATER, MISC, NEW FEATURES) were last used Sep 29. Recommend
  dropping them from the *creatable* set. If you keep them, they compete for
  prefixes, and MISC costs MEET its one-key `m`.
- Mark the commit `feat(capture)!:` (CLI behavior break) and record a new decision:
  "Pomodoro names come from the configured types." That decision partly retires PT12's
  "no strict mode" sentence and the creation side of labels and containers.
- Removing the label, container, and no-vocabulary code is a **separate, optional**
  cleanup. Don't couple it to this feature.

### Editor behavior after an auto-accept (the Mac arm)

```mermaid
---
title: "What does each key do right after an auto-accept?"
accTitle: "Auto-accept arm lifecycle in the capture panel"
accDescr: "A typed key that makes a type prefix unique auto-accepts the type and arms overtype, Backspace revert, and Tab lead handling until any other edit disarms it."
config:
  state:
    nodeSpacing: 30
    rankSpacing: 30
---
stateDiagram-v2
  direction TB
  state "Menu open: prefix ambiguous<br/>(#, #f with FIX and FILM, x=)" as TYPING
  state "Auto-accepted and armed<br/>(#fix ▌, =fix▌, x=fix▌)" as ARMED
  state "Lead typed<br/>(#fix Fix ▌)" as LEAD
  state "Ordinary editing<br/>(arm gone)" as PLAIN
  TYPING --> ARMED: typed key makes prefix unique (bob sends auto_accept)
  ARMED --> ARMED: next letter of the name, or the inserted space (absorbed)
  ARMED --> TYPING: Backspace (revert to longest ambiguous prefix, menu reopens)
  ARMED --> TYPING: Command-Z (typed text back, no re-accept)
  ARMED --> LEAD: Tab, or Return within 350 ms (type the lead if one applies)
  ARMED --> PLAIN: any other key, caret move, paste, or late Return
  LEAD --> PLAIN: Backspace peels the lead (existing behavior)
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class ARMED focus
  class LEAD outcome
  class TYPING,PLAIN muted
```

*Figure: once bob auto-accepts a type, the panel stays armed until the next edit.
Letters of the name are absorbed, Backspace undoes the choice, Tab types the lead, and
anything else returns to ordinary editing. FILM is a hypothetical second F-type used
to show a multi-letter prefix.*

**When to apply.** Apply bob's `auto_accept` only if all of these hold:

- the completion was triggered by **one character typed at a collapsed caret**;
- the response's draft and cursor still match the editor;
- no IME composition (marked text) is active;
- no picker or prompt is open.

Never apply it after a deletion, paste, caret move, stash restore, template insertion,
or undo. Apply it as a native rewrite edit in its own undo group, as
`applyTaskTypeLeadReplacement` already does for the marker.

**Backspace: revert to the longest ambiguous prefix.**

- The revert target is the longest prefix of what you typed that is still ambiguous,
  or empty if none is.
  - Today every initial is unique, so this is always `#`, `=`, or `x=`, exactly as
    in your example.
  - With FIX and FILM, `#fi` → `#fix `, and Backspace returns to `#f` with both rows
    visible.
- By construction the revert state can never auto-accept again, so no suppression
  flags are needed.
- bob computes the target and sends it, so the Mac does no prefix math.

**Overtype absorption.** While armed, a typed key that matches the next character of
the remaining name is swallowed. Matching is case-insensitive, and for `#` the
inserted space counts as part of the name.

- Without this, fast typists and old muscle memory corrupt the draft: `#fix` becomes
  `#fix ix`.
- It mirrors the existing `]` and `*` overtype arms.
- The first key that doesn't match ends the arm and is typed normally.

**Tab and Return.**

- Tab while armed does the rest of the old accept: it types the lead if one applies,
  and otherwise does nothing.
- Return within 350 ms of the auto-accept does the same as Tab. A later Return captures
  as usual.
- With this rule, the old `#f⇥`, `#f⏎`, and `=f⏎⏎` reflexes produce exactly today's
  results. A deliberate `=f`, pause, ⏎ still submits in one Return. A too-fast `=f⏎`
  fails safe: nothing is lost, you press ⏎ again.
- The window reuses the existing 350 ms escape constant. It can be dropped after a few
  weeks if it never fires.

**⌘Z** goes back to the literal typed text (`#f`, menu open) and suppresses
auto-accept for that exact draft and caret once. This keeps the convention that Undo
restores the typed key, and leaves an escape hatch to the old menu.

### Leads: marker-only auto-accept; Tab adds the lead

Your example says `#f` → `#fix `, but you have `FIX: Fix` configured. There are two
consistent rules:

| Rule | Expected keys after `#f` | Fit |
| --- | --- | --- |
| **Marker only; Tab adds the lead** (**recommended**) | FIX: 0.65 (Tab when wanted). PLAN: 0.19. BUILD/READ/WRITE: about 0. | Matches your literal spec and keeps the explicit consent the lead research required. `#f⇥` still gives exactly `#fix Fix ▌`. Backspace needs one layer. |
| Auto-accept also types the lead | FIX: 0.35 (Backspace when unwanted). PLAN: 0.81. BUILD/READ/WRITE: about 1. | About 0.3 key cheaper on FIX, worse on every other type. Inserts title text you never asked for, and Backspace needs two layers. |

The difference is under a third of a key on FIX, and the recommended rule wins
everywhere else.

### Space or no space

- **`#`: always end with a separating space on auto-accept, at either edge.** Insert
  it only when the next byte isn't already whitespace.
  - Today a trailing-edge accept inserts no space (`Fix it #m` → `#meet`). After an
    auto-accept you are still typing, so the next letter would glue onto the marker
    (`#meete`).
  - The overtype arm absorbs your own space, so muscle memory is safe.
  - Tab-accept replacements stay as they are.
- **`=` / `x=`: no space, as you said.** The name is followed by glued timing and
  suffixes (`=fix2`, `x=fix~`, `x=2fix=*`), and the `-`/`.`→`~` aliases keep
  working after the expansion.

### The bare `=` after Backspace

- `x=` is already a name field, so Backspace from `x=fix` lands on `x=` with the menu
  open.
- A bare `=` is a complete action (start next, 25 min), so today it opens no menu.
  Backspace from `=fix` should still land on `=`.
- To "re-trigger completion" as you asked, bob would have to start returning the
  start-name menu for a bare whole-item `=` with `initial_selection: "none"`. Return
  would then still capture `=` as typed, and the accelerators become discoverable on
  the first keystroke.
- I recommend this, but it changes the idle `=` view, so check it next to the start and
  override preview card.

## Requirement adjustments (called out)

| # | Adjustment | Why |
| --- | --- | --- |
| A1 | "Uniquely identifies" means a **strict prefix** of exactly one **configured** type. Reserved clock tags and hidden types count as competitors. Bare spellings only. Prefix, never substring. | Avoids `#o`→CHORE and `#x`→FIX; keeps `#off`/`#on` typeable; literals stay the explicit path |
| A2 | Backspace reverts to the **longest ambiguous prefix**, which is `#`/`=`/`x=` today | Generalizes your `#f`→`#` example; the revert state can never re-expand |
| A3 | **Overtype absorption** of the rest of the name (and the `#` space) | Fast typing and old muscle memory would otherwise corrupt the draft |
| A4 | Auto-accept types the **marker only**; Tab (or a Return within 350 ms) types the lead | Matches your spec and keeps lead consent; old `#f⇥` stays byte-identical |
| A5 | `#` auto-accept **always** leaves a separating space, at either edge | Keeps further typing from gluing onto the marker |
| A6 | Retiring custom names covers **creating** new names only (when `types:` is set); history stays readable; no escape hatch; inventory labels leave the creatable set | Minimal blast radius; the data shows zero use since Oct 19 |
| A7 | Bare `=` (optionally) opens the start-name menu unselected, so the revert re-shows choices | Your "re-trigger completion" for `=` is otherwise impossible |
| A8 | Config kill switch `capture.auto_accept_types: false` (bob stops emitting `auto_accept`) | Rollback without waiting for the release train |
| A9 | Never on paste, delete, caret move, IME composition, undo, templates, or restored drafts | Matches the existing rule that aliases exist only while typing |
| A10 | Out of scope for v1: drawers, sections, and other open vocabularies; link-suffix names (`@route:id#f`), `=*`, and `=/` come later via the same field | Keeps the first cut small; bob can add contexts without Mac changes |

## Recommended solution

### 1. Wire contract (bob-cli, additive, `schema_version` 1)

`bob capture-complete` adds:

- a per-candidate `accelerator` (string) on configured-type rows;
- a top-level `auto_accept` object whenever the [uniqueness conditions](#what-uniquely-identifies-must-mean)
  hold.

Example for `#f` in an empty panel:

```json
{
  "context": "task_type",
  "replacement": {"start": 0, "end": 2},
  "query": "f",
  "candidates": [
    {"replacement": "#fix ", "cursor_after": 5, "name": "FIX", "accelerator": "f",
     "lead": {"text": "Fix", "insert_at": 5, "insertion": "Fix ", "cursor_after": 9}},
    {"replacement": "#f ", "name": "F", "refused": "type_not_configured"}
  ],
  "auto_accept": {
    "candidate": 0,
    "replacement": "#fix ",
    "cursor_after": 5,
    "overtype": "ix ",
    "revert": {"replacement": "#", "cursor_after": 1}
  }
}
```

The same shape for `=b` (after the closure) and for `Fix it #f`:

| Field | `=b` | `Fix it #f` |
| --- | --- | --- |
| `replacement` | `"build"` | `"#fix "` (space added) |
| `cursor_after` | `6` | `12` |
| `overtype` | `"uild"` | `"ix "` |
| `revert` | `{"replacement": "", "cursor_after": 1}` → `=` | `{"replacement": "#", "cursor_after": 8}` |

How the client uses it:

- `auto_accept.replacement` is applied over the top-level `replacement` range.
- `revert.replacement` replaces `[replacement.start, auto_accept.cursor_after)` in the
  accepted draft.
- Candidates' own `replacement` values do not change, so Tab-accept stays byte-identical.

Implementation sketch:

- A pure function `prove_auto_accept(field, competitors, accepted_names)` returns the
  object, or `None` when any condition fails.
- Competitors per context:
  - `task_type`: configured types plus the reserved clock tags.
  - `pomodoro_start_name` / `pomodoro_past_name`: configured types, once the closure
    has landed.
- `revert` is the longest prefix of the query that two or more competitors share, or
  the empty prefix.
- The re-parse check runs `capture_language` on the accepted draft and confirms the same
  field and type.
- Shell completion (`build_for_shell`) never emits either field.

### 2. Mac presentation (bob-mac-capture)

Add an `AutoAcceptArm` next to `TypeLeadPeel`:

- It stores the pre- and post-accept drafts, the caret, the overtype cursor, the
  revert edit, the candidate's lead, and a timestamp.
- Its behavior is the state machine above.
- It is generic over context: it reads only bob's fields, so `=`/`x=` support later
  needs no Mac change beyond decoding.

Also:

- Decode `accelerator` and underline that prefix in type and Pomodoro-name rows.
- Docs: add the arm keys to `keyboard.md` (Backspace, Tab, Return rows), and add the
  feature to `capture-panel.md` (inline completion and lead bullet).
- Tests:
  - apply only on a typed key;
  - discard stale responses;
  - absorb overtyped letters;
  - Backspace reverts and reopens the menu;
  - Tab and a fast Return type the lead;
  - ⌘Z suppresses re-accept;
  - paste and IME never auto-accept.
- macOS CI is the only gate: watch the exact-SHA run.

### 3. Close Pomodoro-name creation (bob-cli, `feat(capture)!:`)

- Write paths: `=name`, `x=name`, link `#name` and `=name` suffixes, project-note
  `#name` positions, and `bob capture-pomodoro-name`.
  - A *new* name must split into configured types (`normalize_component` keys).
  - Otherwise refuse with `pomodoro_name_not_configured`.
- Unnamed entries stay valid.
- Selecting an existing legacy entry stays valid.
- `theme_menu::compose` drops non-type create rows.
- Docs: `capture.md` named-start and past-session sections, and `task-types.md` PT7
  and PT12.
- Write a new decision record (via `/sase_memory_write`) citing this report and the
  census above.

### 4. Extend auto-accept to `=` and `x=` (bob-cli)

- Turn on the `pomodoro_start_name` and `pomodoro_past_name` competitors once step 3
  has landed.
- Optionally return the bare-`=` start-name menu unselected (A7).

### 5. Obsidian pickers (bob-plugins)

- Restrict "new" and "split" rows in the link picker and the "new named one below"
  move to configured types.
- Deploy with `bob plugins sync`.
- Picker accelerators are a possible follow-up, not part of this work.

### Sequencing

- Steps 1 and 3 are independent bob-cli phases and can ride the train in either order.
- Step 2 can land before or after step 1, because the JSON is additive.
- Step 4 needs steps 1 and 3.
- Step 5 needs step 3's decision.

After two weeks, check:

- how often the arm reverts (a Mac diagnostics counter);
- whether the 350 ms Return grace ever fires;
- any `pomodoro_name_not_configured` refusals.

Remove the grace window if it is idle.

### Test vectors to pin (bob-cli)

- `#f`, `#F`, `#b`, `#p`: auto-accept.
- `#fi` (typed fast): auto-accept with `overtype: "x "`.
- `#fix` (whole name typed): none.
- `#o` (substring CHORE): none.
- `#x`: none.
- `#"f`: none.
- `@route+id #f` (existing subject): accept, no lead.
- `- #f` (drawer): none.
- `  - #f` (nested): accept.
- Template drafts and refused subjects: none.
- Without `types:`: none.
- Kill switch off: none.
- A fixture vocabulary with FIX and FILM:
  - `#f`: none;
  - `#fi`: none;
  - `#fil`: accept, with revert `#fi`.
- A fixture type `OPS`:
  - `#o`, `#of`, and `#on` never expand (`#o` is shared with `#off`/`#on`, and the
    other two match only reserved tags);
  - `#op` accepts OPS.
- After the closure:
  - `=f`, `=3f`, `x=f`, `x=2f`: accept, no space, `revert` = `=`, `=3`, `x=`, `x=2`.
  - `=x`: none (close-shaped).
  - `=#f`: none.

## Open questions for Bryan

1. **Leads.** Marker-only auto-accept with Tab typing the lead (recommended), or
   auto-accept that also types the lead?
2. **Return grace.** Keep the 350 ms window for a transition period (recommended), or
   let the first Return submit right away?
3. **Inventory labels.** Drop LATER, MISC, and NEW FEATURES from what new names may use
   (recommended)?
4. **Bare `=`.** Should it open the start-name menu unselected, so Backspace from
   `=fix` shows the choices again?
5. **Link-suffix names.** Extend to `@route:id#f` and `@route:id=f` in the same
   release, or later?
6. **Escape hatch.** Is there any case where you want a one-off non-type name? I
   recommend none: add the type to `types:` instead.

*Coordination note:* the task's Work Log already has a `2026-12-01 13:23 athena agent`
entry, so check for in-flight work before planning.

## Appendix: how the evidence was gathered

- Completion probes:
  `bob capture-complete -c <n> -f json -- '<draft>'` for each row of the probe table.
- Commit behavior:
  `bob capture --dry-run -- '=f'`, `'=b'`, and `'#f Test task'`.
- Name census: a Python scan of `~/bob/2026/2026*.md` `## Pomodoros` rows. It splits
  each ` — NAME` tail on `+` and compares components to the configured `types:` keys.
- Type census: `grep` of `[type:: X] … [created:: 2026-11-*]` across the vault, plus
  the first title word of FIX tasks.
- Latency: `/usr/bin/time bob capture-complete --all-tasks` on apollo.
- Code: bob-cli at `a1668b17`; bob-mac-capture at `6f8df668`; bob-plugins (linked
  checkout). File paths are cited inline.
