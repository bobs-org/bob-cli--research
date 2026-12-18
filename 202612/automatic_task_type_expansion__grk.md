# Automatic task-type expansion in the Obsidian Type stage

**Question.** How should the Task Card Type stage turn a typed letter into a task type so the gesture is as reliable as capture's `#l` → CLEAN, still waits for Enter, and stays as calm as the stage already looks?

**Recommendation.** Keep the stage. Change what a query means. A claimed accelerator or a unique configured prefix replaces the field with the catalog spelling (`l` becomes `CLEAN`), selects that one row, and leaves Enter as the write. Backspace peels back to the letters just typed and does not expand again until the next edit. Fuzzy subsequence matching and one-letter "New type" rows leave this stage.

This is a good idea. The vocabulary is nine configured types, and capture already taught the letters. The current stage answers a different question ("which visible strings contain these characters?") and, for the letter Bryan cares about, highlights Use default.

## What Bryan asked

Vault task `^automatic-task-type-expansion` in `~/bob/bob.md` (in progress, created 2026-12-18):

> Add support for automatic task type expansion from Obsidian type selector.
> For example, `l` should expand to `#CLEAN`. The user should still need to press Enter after that.

The attached clip is `vid/20261218_095201.mp4` (11.6 seconds, keystroke stream included). The surface in the clip is the Task Card Type stage (`t` from the card), not capture, not the Mac panel, and not the Task types manager.

## What the clip shows

Keystrokes, from the clip's subtitle stream:

| Time | Key | What the stage did |
| --- | --- | --- |
| 2.4s | `t` | Opened Type. Empty field, Use default selected, then PLAN, BUILD, READ, WRITE, FIX, MEET, CHORE, CLEAN, TEST. |
| 4.4s | `l` | Field became `l`. Visible rows: Use default (still selected), PLAN, BUILD, CLEAN, and **New type L**. |
| 5.2s | Backspace | Full list again. |
| 6.2s | `c` | Field `c`. CHORE selected, CLEAN under it, **New type C** at the bottom. |
| 7.3s | Backspace | Full list. |
| 8.4s | `cl` | Field `cl`. CLEAN selected, **New type CL** under it. |
| 9.7s | Enter | Wrote the type. Notice: "Type CLEAN". |

`l` did reach the field. It was not swallowed by the card's Links hotkey. Enter on that frame would have cleared the override to the inherited BUILD, because Use default was the highlighted row. Bryan backed out, rejected `c` because it highlighted CHORE, and only committed once `cl` left CLEAN on top. The "New type" row sat under every query, offering to invent `L`, `C`, or `CL`.

## Why the stage does that

The Type stage is `buildTaskCardThemeStageModel` in `bob-navigation-hotkeys` `315-task-card-theme-stage.js`, painted by `352-picker-task-card-theme-stage.js`.

An empty query lists Use default, unknown inherited names, Today, and Recent. A nonempty query still builds that list, asks `historyRows({ query })` for Recent, and appends a New type row whenever `taskCardThemeValidateNewName` accepts the text and its key is not already listed. `l` validates as a new single-component name whose key is `l`, which is not `clean`, so "New type L" appears. `similarTo` only warns once the query is at least three characters, so these short creates get no near-duplicate hint.

`historyRows` ranks exact, then prefix, then substring (`pomodoroThemeRankHistory`). For `l` the substring group includes PLAN (`plan`), BUILD (`build`), and CLEAN (`clean`). The picker then filters again with `fuzzyMatchesText`, a subsequence scan. Use default's search text is `use default` plus the inherited detail `BUILD from dev`. Both "default" and "build" contain `l`, so Use default stays, and it stays first, so it stays selected.

`c` happens to highlight CHORE only because CHORE is the first remaining row after Use default drops out. That is list order, not the accelerator. `cl` highlights CLEAN because `clean` is the unique prefix. The create row still appears beside it.

None of this reads `capture.type_accelerators`. Bob already puts `accelerator` on `themes[]` in the types report (`ListTheme.accelerator` in `src/native/pomodoro_themes/cli.rs`). Ledger Tools keeps that report as `api.themes.snapshot()`. `historyRows` drops the field when it builds picker rows, and it also drops hidden types. The stage never sees the claim.

Live config in `~/.config/bob/config.yml`:

```yaml
types:
  BUILD: yellow
  CHORE: magenta
  CLEAN: orange
  FIX: red
  MEET: blue
  PLAN: auto
  READ: green
  TEST: aqua
  WRITE: violet
capture:
  type_accelerators:
    CHORE: c
    CLEAN: l
```

`l` is the letter inside CLEAN, not its first letter. No prefix rule, and no substring rule, can mean "l selects CLEAN and nothing else." Capture can, because `accelerator_target` in `src/native/capture_complete/auto_apply.rs` awards a one-letter query to the claim before unique-prefix matching. The config comment says the same thing: `#c` → CHORE even with CLEAN configured, and `#l` → CLEAN. `decisions:type-accelerators-claim-one-letter` is that rule. `decisions:capture-expands-unique-type-prefixes` is the unique-prefix rule it partly supersedes. Both name capture and the Mac. The card is a new surface.

## Critique

The request is the right product move. Nine types is a closed vocabulary, the card already shows hue pills, a consequence line, and an Enter footer, and capture has already spent the design budget on which letter means which type. Making the card invent a second letter map, or making people remember `cl` because `l` highlights Use default, fights that.

The part to refuse is treating the example as a literal string replace of the field with `#CLEAN`, and treating "automatic" as "the letter writes the vault."

The stage's bones should stay. The match rule is the defect. Fuzzy subsequence is the wrong tool on a nine-name catalog that includes the word "default." A create row on every unmatched keystroke is the ugly and dangerous part of the clip: Enter one row too low invents a type.

I would not open the stage and also bind `l` on the card home. `l` there is Links to. I would not auto-commit. A type write can move a live Task Link (`task-card.md`: `link moves FIX → BUILD`, `running FIX becomes BUILD`, and the partial-failure notice). The consequence line is the confirmation, and it only helps if Enter is still the write. Bryan already required that, and the clip ends on Enter.

## Adjustments to the request

These are deliberate changes to the one-line spec. Each one is justified by the clip, the live vocabulary, or an existing decision.

1. **Expand to the catalog spelling `CLEAN`, not the characters `#CLEAN`.** The hash is the capture sigil and the mark rendered on a task line (`#CLEAN` in the note behind the modal). The stage field is a type name. A literal `#CLEAN` is a different token and would fail name validation or become its own create row. The pill, the `[type:: CLEAN]` write, and the "Type CLEAN" notice stay as they are.

2. **Do not type the capture lead.** `decisions:capture-type-expansion-types-the-lead` types `Remove` after CLEAN, and `Buy` after CHORE, because an empty capture draft still needs a title. The card sets a field. Leads do not belong in it.

3. **Enter always writes, including the Enter that follows the expansion immediately.** Mac capture swallows a fast Return so it can type the lead (`decisions:capture-type-expansion-types-the-lead`). The card has no lead. A Return-grace here would eat the confirmation Bryan asked to keep.

4. **A claimed letter expands even when it is not a prefix.** `l` → CLEAN is the whole request, and CLEAN does not start with L. Unique-prefix expansion alone still makes Bryan type `cl`. The claim has to win first, and it has to beat substring hits such as PLAN and BUILD.

5. **`c` expands to CHORE for the same reason.** The clip's `c` frame is the ambiguous case the accelerator was added to solve. Expanding makes the mistake visible (the field says CHORE) and Backspace peels it. Leaving `c` as a two-row menu is the fallback only when the claim is unset.

6. **No "New type" row for a one- or two-letter query, and none while any configured name matches.** `L`, `C`, and `CL` in the clip are accidents. A create row waits until the query matches no configured name and no known recent name, and until it is at least three characters or contains a space (`Brand New`, which the stage already accepts). Short invented types are how the catalog fills with junk.

7. **Use default stops matching letters inside the word "default."** It stays the first row of an empty query, and it stays reachable by typing `default`, `clear`, or `use`, and by Ctrl+D. It does not compete with type letters.

8. **Backspace peels and does not re-expand.** After `l` becomes CLEAN, one Backspace restores `l` and the menu. That is the same peel capture uses, and it is the only way out of a claim that stole a letter. A second Backspace on an empty field still returns to the card, which the stage already does.

9. **Scope is this stage, including a batch card.** The same resolver, the existing per-target commit. The Task types manager keeps its own empty-filter keys (`r` / `c` / `h` / `o` for rename, color, hide, occurrences). Capture and the Mac stay on their decisions.

10. **Hidden configured types compete and are never the target.** That sentence is already the capture rule. A hidden type that shares the prefix blocks the expansion and stays off the list. Unconfigured recent names stay choosable by their own name. They do not own accelerators, and they do not block a claimed letter.

## Recommended solution

Resolve the trimmed query in the stage, from data the plugin already holds. Do not call `bob capture-complete`. The card is not a draft, so clock-tag blocks, title leads, and a parser reparse would be borrowed machinery with nothing to parse. `decisions:mac-capture-is-a-thin-client` is why the Mac consumes Bob's proposal. This stage can read the snapshot it already fetched.

Read `api.themes.snapshot().themes[]` for `key`, `name`, `hidden`, `configured`, and `accelerator`, and `configured_themes` for order. Do not read `historyRows(query)` for the decision. That helper drops hidden competitors and drops `accelerator`, and its substring rank is the bug.

Order, first hit wins:

1. **Claimed letter.** One ASCII letter owned by one active, non-hidden configured type. `l` → CLEAN. `c` → CHORE. A claim beats every prefix and every substring.
2. **Unique prefix.** The query is a prefix of exactly one non-hidden configured type, and no hidden configured type shares it. `cl` → CLEAN, `ch` → CHORE, `b` → BUILD, `f` → FIX, `m` → MEET, `p` → PLAN, `r` → READ, `t` → TEST, `w` → WRITE.
3. **Prefix menu.** Two or more configured prefixes. Show those rows in configured order, highlight the first, hide Use default, hide New type. Enter applies the highlight.
4. **Known name.** Exact or prefix match among Today and Recent names that are not configured. Show those rows. No create row on an exact known match.
5. **Create.** The query validates as one component, matches nothing above, and is at least three characters or contains a space. One New type row, selected. Anything shorter shows the empty state ("No matching types") instead of inventing `D`.

On this vocabulary every configured type is one key: `b c l f m p r t w`. The two claims exist so `c` does not sit between CHORE and CLEAN, and so `l` means CLEAN even though PLAN and BUILD also contain that letter.

With the current nine names, step 3 does not come up while both claims are set. It is still the behavior for a future pair that shares a prefix and has no claim. Removing `CHORE: c` from config must make `c` a menu of CHORE and CLEAN, not a silent preference for whichever row is more recent.

### What the field does

Expansion replaces the input with the catalog spelling and selects that row. The existing subtitle already follows the selection, so the consequence line moves with it (`no live link · ledger unchanged`, `link moves …`, the batch wording). The list collapses to that one row, with the same hue pill it has today. An empty list after a keystroke feels like a failure. One confirmed row feels like a choice.

Two caret shapes:

- **Claimed letter that is not a prefix** (`l` → CLEAN). Caret at the end, nothing selected. The name is finished. Enter applies. Another letter appends and the query is resolved again.
- **Unique prefix** (`cl` → CLEAN). Select the untyped tail (`EAN`) so the next letter overtypes, the way Mac `=` names absorb the rest of a slug. If the longer query is still a unique type, expand again and reselect the new tail. If it diverges, drop to the menu or the create rule.

Underline the decisive letters in the pill: the claimed letter (`L` in CLEAN, `C` in CHORE) on every row that has one, and the matched prefix while a query is active. The underline is the teacher. The empty-query list keeps today's order and chrome, and the underlines are visible before anyone types.

Backspace while expanded restores the typed query (`l`, or `cl`) and shows the menu for that query. Mark that input event as a peel so the resolver does not immediately expand again. Capture has this same "peel does not re-fire" rule, and without it `c` → CHORE can never be corrected into `cl` → CLEAN. Command-Z is not a second undo stack. This modal does not have capture's edit groups. Backspace is the peel.

Run the resolver on the input event, not on keydown, so a paste and an IME commit resolve once. The theme keydown handler already ignores composition. Keep Ctrl+D, Escape, Ctrl+[, and empty-field Backspace exactly as they are. The write path stays `commitTaskCardThemeStageItem`. No new vault writer.

### What this looks like for the clip

- `t`, then `l`. The field becomes `CLEAN`, the CLEAN pill is the only row and it is selected, the `L` is underlined, and the subtitle names CLEAN's live-link outcome. There is no Use default, no PLAN, no BUILD, no New type L. Enter writes `[type:: CLEAN]`.
- `t`, then `c`, when CHORE was wanted. The field becomes `CHORE`. Enter writes it.
- `t`, then `c`, when CLEAN was wanted. Backspace restores `c` and lists CHORE and CLEAN with no create row. `l` makes `cl`, which expands to CLEAN. Enter writes it.
- `t`, then `cl` still works. It is the unique-prefix path, with `EAN` selected.
- `t`, then `Brand New`, then Enter, still creates a type. That test already exists.

### Where it lives

A pure function beside `buildTaskCardThemeStageModel`, plus the picker's input and Backspace handling in `352-picker-task-card-theme-stage.js`. Both of today's filters have to change together: the model adds Use default and New type unconditionally, and `filterItem` / `showTaskCardThemeStage` run `fuzzyMatchesText` again. Leaving either one in place brings "default" and "New type L" back.

Other pickers keep fuzzy matching. Tags are a different gesture: `decisions:task-tags-expand-unique-matches` and the Tags stage toggle a draft on the accelerator because Enter later commits the whole set. A type is one choice. The letter selects. Enter writes. Do not copy the tag toggle.

### Tests

Extend `scripts/test-navigation-task-card-view.cjs` against a fixture catalog of the nine names plus the two claims:

- `l` yields one row, CLEAN, and Enter writes `[type:: CLEAN]` once. Use default and New type are absent.
- `c` yields CHORE, not CLEAN.
- `cl` yields CLEAN with the untyped tail selected.
- Backspace after `l` restores `l`, shows the prefix menu, and does not expand again until the text changes.
- From that peeled `c`, typing `l` expands to CLEAN.
- A hidden configured type that shares a prefix blocks expansion and is not listed.
- `Brand New` still creates. `d` and `L` do not.
- A batch card expands the same way and commits through the existing multi-target path.
- An empty query is unchanged: Use default first, Ctrl+D clears, Escape writes nothing.

### Decision record

The implementation plan should cite `decisions:type-accelerators-claim-one-letter` and `decisions:capture-expands-unique-type-prefixes` as the letter rules, and should say outright that `decisions:capture-type-expansion-types-the-lead` does not apply. Those records name capture and the Mac. The card wants a short record of its own: the Type stage expands a claimed letter or a unique configured prefix to the catalog name, Enter writes, hidden types compete and cannot be selected, a create row waits until nothing matches and the query is long enough, and Backspace peels without expanding again.

## Rejected alternatives

- **Highlight the best row and leave the field as `l`.** Smaller patch, and it still leaves a New type L row one arrow from Enter. The request says expand.
- **Auto-apply on the letter.** Faster, and it makes a link move on a typo. The consequence line never gets a look. Bryan ruled this out.
- **Unique prefix only.** `cl` works. `l` does not, which is the example in the task.
- **A synthetic `bob capture-complete` of `#l`.** Reuses Bob's proof, and also pulls title leads, clock tags, and draft grammar into a field editor. The snapshot already has the vocabulary and the letter.
- **A card-home accelerator that skips the stage.** Collides with `l` for Links to, and skips the consequence line.
- **Keep fuzzy matching and special-case `l`.** The next added type silently changes which rows `l` hits. The claim map is the special case, and it already exists.

## Figure

**Reader question.** What does a Type-stage query resolve to?

**Caption.** A claimed letter or a unique configured prefix expands to the catalog name and still waits for Enter. Several prefixes stay a menu with no create row. A new-type row is the last resort, after known recent names miss too.

![Type-stage query resolution](automatic_task_type_expansion_resolve.png)

Rendered with Mermaid CLI 12.0.0. Size 566 × 736 px, fit 100%.

```mermaid
---
title: "What does a Type-stage query resolve to?"
accTitle: "Type stage query resolution"
accDescr: "A query expands on a claimed letter or a unique configured prefix. Several prefixes stay a menu. A new type appears only when nothing configured matches. Enter always applies."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 14
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Claimed letter?**`"}}
  Q2{{"`**Unique prefix?**`"}}
  Q3{{"`**Any prefix?**`"}}
  EXPAND["`**Expand the name**<br/>Enter still applies`"]
  MENU["`**Prefix menu**<br/>No new-type row`"]
  CREATE["`**New type row**<br/>Nothing else matched`"]
  Q1 -->|Yes| EXPAND
  Q1 -->|No| Q2
  Q2 -->|Yes| EXPAND
  Q2 -->|No| Q3
  Q3 -->|Yes| MENU
  Q3 -->|No| CREATE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2,Q3 decision
  class EXPAND outcome
  class MENU focus
  class CREATE risk
```
