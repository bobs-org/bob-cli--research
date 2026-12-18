# A safer two-key choice for the Task Card’s Type selector

**Decision study · 18 December 2026 · cdx**

Bob task `bob.md#^automatic-task-type-expansion` · [Try the keyboard demo](obsidian-task-type-expansion__cdx.html)

**Build it.** Open Type with `t`, type `l`, see `→ #CLEAN` and the CLEAN row light up together, then press Enter. Keep the filter editable. Someone who already types `cl` should see CHORE on the first letter and CLEAN on the second, at any speed. That second gesture is the best test of this design.

The gain is predictability. From the open selector, `l ↵` saves only one key over `cl ↵`. The valuable part is knowing exactly what Enter will do, even after a type has moved up into Today. The current picker can turn a search into a request to remove an override.

## What actually happens

I read the task with `bob query`, verified its attachment via `bob attachments origin` and inspected the frames and keystroke track of `vid/20261218_095201.mp4`. The task explicitly asks for `l` to expand to `#CLEAN` and for Enter to remain necessary. The recording identifies the precise surface as **Task Card → Type**, reached by `t`. The inherited default is BUILD from dev. There is no live link in this example.

| Time in the clip | Input | Row Enter would apply |
| --- | --- | --- |
| 2.410 s | `t` | Use default, with a blank filter |
| 4.377 s | `l` | **Use default**. PLAN, BUILD, CLEAN and a New L row follow it |
| 6.245 s | `c` after Backspace | CHORE, ahead of CLEAN |
| 8.373 s | `cl` after another Backspace | CLEAN, ahead of New CL |
| 9.712 s | Enter | The picker closes and the “Type CLEAN” notice follows |

“Use default” itself contains an L. BUILD and PLAN add matches, but changing the inherited type would still leave that first match. The default action clears the override. One other failure is easy to miss in the recording. With CLEAN in Today and CHORE still in Recent, I reproduced **`c` selecting CLEAN** against the current catalog. A familiar shortcut can choose a different type as the day progresses.

### Where the shortcuts went

The existing desktop data is sufficient. At `bob-cli@e4fcad51d36e`, `bob themes list -a -f json` (alias of `bob types list`) returned 79 history and catalog rows, 70 with `hidden: true`, and **nine** entries in `configured_themes`. Only two `themes[]` rows carried `accelerator`, CLEAN → `l` and CHORE → `c`. The separate `configured_themes[]` records carry key, name and color. Some inventory labels have `configured: true` in `themes[]`. Use membership in the nine-entry vocabulary to identify types.

| Query | Target | Reason |
| --- | --- | --- |
| `l` or `L` | CLEAN | The configured letter is inside the name |
| `c` | CHORE | The configured letter wins even with two C names |
| `cl`, `cle`, `clean` | CLEAN | A longer query is evaluated from scratch |
| `ch` | CHORE | One configured name starts with it |
| `b f m p r t w`, individually | BUILD, FIX, MEET, PLAN, READ, TEST, WRITE | Unique initials, including exempt PLAN |
| `a` | No automatic choice | Several substrings, no prefix |

`bob capture-complete -c 2 -f json -- '#l'` already chooses CLEAN. It also supplies `#clean` followed by a space and a possible title lead of `Remove`. Both belong to composing a new task. This selector edits an existing one. Copying that replacement into the picker would fail the name grammar and risk changing the task title. I checked that the production filter returns **zero rows for literal `#CLEAN`**.

At `bob-plugins@0ff2cc93d57f` the Ledger Tools report decoder drops `accelerator` on both rows. Its history projection drops extra fields again, and Today comes from a separate path. Navigation Hotkeys puts Use default first, then filters rows using fuzzy text that includes descriptions, status and keys. The shared input listener selects index zero. Fixing sort order or preserving letters on Recent rows alone leaves parts of this chain broken.

### Checks behind the recommendation

I ran the shipped JavaScript helpers in Node with the Obsidian stubs from `scripts/test-navigation-task-card-theme-edit.cjs`, the live read-only report, an inherited BUILD from dev and a synthetic WRITE override. I used the production decoder, history ranking and `taskCardThemeStageItemsForQuery`. The comparison resolver joined the original CLI metadata back to those visible rows by key. It existed only in the experiment.

| Check | Result |
| --- | --- |
| Current snapshot, nine one-key choices | Only `p` and `w` had the expected first row. Six pointed to Use default and `c` pointed to CLEAN |
| Set each of the nine types to Today or Recent independently, holding other ordering facts fixed | Across 512 assignments × 9 keys, first-row selection matched **1,152 / 4,608**. The proposed lookup matched **4,608 / 4,608** |
| Remove both claims, hide a competitor, duplicate a claim, omit a target row | Ambiguous `c`, hidden targets, duplicate ownership and absent rows gave no automatic pick. `cl` still found visible CLEAN |
| Compare all 26 lowercase letters plus every distinct nonempty name prefix with CLI `#` completion | **56 / 56** agreed on this vocabulary, including 17 queries with no proposal |

The simulation varied Today membership only. It cannot estimate user error frequency. To reproduce the comparison, look up `candidates[auto_apply.index].key` for each `#query`, passing the UTF-8 byte length as `-c`. Treat missing `auto_apply` as no choice. The 56 sequential CLI invocations took a median 51 ms and p95 77 ms wall time here, including process startup. That is a reason to use the existing local snapshot. Those timings say nothing about Mac UI latency.

## How the interaction should feel

```text
  Type                                           Back
  No live link · ledger unchanged

  ⌕  l│                                    →  #CLEAN

     Use default
     BUILD from dev
     PLAN                                     Today
     BUILD                            Today  Default
  ▌  CLEAN                                   Recent  ↵
     L                                          New

  ↵ Apply          ⌃D Use default          esc Cancel
```

[Open the offline demo](obsidian-task-type-expansion__cdx.html) in a browser. Type `l`, switch “Show CLEAN in Today” and press Enter. Reopen with `t` and try `c`, `cl`, Backspace, or an arrow. Watch the sample task field. The example buttons are outside the proposed picker. They only set up queries. The demo has one in-memory task, a fixed palette and simplified filtering. It has no vault access or ledger simulation.

- **Before typing**, underline just the shortest usable shortcut inside each existing tinted pill, including the L in CLEAN. Reuse the swatch, Today, Recent and Default treatments. The placeholder can say “Type a shortcut or filter”.
- **While typing**, show one small, noninteractive result pill at the trailing edge of the search box. Its `#` is muted and its hue is the existing CLEAN orange. Leave the caret and the literal query in the native field. Keep the row order, move the existing highlight and return glyph to the matching key, and scroll it into view. The subtitle describes that selection’s real effect. “Use default” belongs there only when that is the action.
- **Keep the filter still.** The recorded modal recenters as ten rows shrink to five, three and two. Anchor its top edge on opening Type, cap it to the available viewport and let the list shrink below. Reserve subtitle space for wrapping. Keep long names legible in the row even if the preview must truncate. No animation, extra dialog, or success toast on preview.
- **After navigation**, arrows or Ctrl+N/P take over and the automatic pill disappears. Enter applies the highlighted row through the current action. A click applies exactly the clicked row. Editing the query starts a new preview. No timeout, letter swallowing, or second Enter.

## Requirement adjustments I recommend

1. **Show the expansion beside the literal filter.** This is a deliberate interpretation of “expand to `#CLEAN`”. The user sees that exact marker and Enter acts on it. Copying or undoing the filter still operates on `l`. A destructive replacement would need special rules for typing `cl` through `#CHORE`, editing, undo and paste. A row highlight alone would make the shortcut hard to discover.
2. **Give every configured type the same interaction.** Use explicit letters first and simple, case-insensitive name prefixes second. For example, a future type OFFICE could preview on `o` here while capture blocks `#o` as a possible clock tag. This field only chooses types. Limit v1 automatic matching to ASCII letters in the whole filter. Leave punctuation, spaces, digits, pasted sigils, composites and other input available to the existing manual filter. `q` remains ordinary text in the field and never gets a one-key hint. A plain pasted `l` or an undo back to `c` can preview because the operation never modifies the text. This is a selector-specific rule. Capture’s parser, clock and agent tag exceptions, title leads, overtype and submit timing remain confined to capture.
3. **Prevent an accidental fallback action.** Keep the blank filter’s Use default selection. For a nonempty query without a proven match, keep the existing filtered choices, including New and custom names, with **no active row**. Show “Choose a row with ↑ or ↓”. Enter alone does nothing until explicit navigation or a new proven query. Down starts at the first row, Up at the last. This costs an extra navigation step for an unrecognized new name or fuzzy-only search. It prevents a missing shortcut, a metadata match or cold startup from clearing a task or creating L. Preserve the existing direct click and Ctrl+D default action. The requested Enter gate applies to expansion itself.
4. **Limit the change to the Task Card Type stage** including counted and linked targets. Keep `g` Tags, note defaults, Pomodoro naming, the type manager and Mac Capture unchanged. Existing single and batch inheritance, closed-task and link behavior stay with the current writer. A type is one component. The saved field is `[type:: CLEAN]` if required. Choosing inherited CLEAN removes the override for that task. No hashtag, new lead, status change or review stamp.

## Implementation

### Resolve once per edit from one catalog

Use the optional v1 `themes[].accelerator` already returned by Bob. Decode only a single ASCII letter found in the corresponding name, fold case, and ignore invalid data. Index the snapshot by normalized key. Use `configured_themes` for the complete domain and the corresponding `themes[]` for canonical metadata, hidden state and active claims. A confirmed hidden entry competes for prefix uniqueness even when it has no Recent row. It can remain manually usable under Today. Never promote a hidden type. If the configured list is absent, incomplete or malformed, fail back to manual selection. Check the configured count when supplied.

```text
resolve(raw, catalog, filteredRows)
  require a nonempty ASCII letter string and a usable catalog
  q = lowercase(raw)
  if q == "q" or its claim is conflicted, return no preview
  claims = active configured owners of exactly q, only for one letter
  pool = claims if present, else ALL configured names starting with q
  require exactly one distinct key in pool
  require an unhidden, valid, single-component record for that key
  require exactly one visible Today or Recent item with that themeKey
  return that item
```

Do not fall through to a different prefix when a claimant cannot be displayed. Never infer from row count or order, `searchText`, status, inherited descriptions, New, unknown defaults, or the first 100 history results. Reuse this lookup for shortcut underlines, preferring a valid claim over the shortest proving prefix. Validate that the hint really reaches an eligible row. Old Bob or Ledger Tools builds may supply no claims. In that case in this vocabulary `c` stays ambiguous, `l` has no prefix, and `cl` can still work with a complete vocabulary. No hardcoded letters, YAML reader, extra process, new CLI flag or schema bump.

### Preserve what the user saw

Keep the stage generation, exact untrimmed filter value (`getRawQuery()` trims), selection source (automatic, manual, empty default or none) and stable choice identity. The identity includes the normalized type key and the distinction between a catalog row, a new name and the default. An index is only a rendering detail.

| Event | Required outcome |
| --- | --- |
| Ordinary edit, Backspace, paste or undo | Resolve from the actual input value before painting results. `cl → c` returns to CHORE. Erasing `l` restores the blank list. Backspace on blank returns to the card |
| Composition in progress | Suppress the preview and picker commits, including Enter and Ctrl+D. Recompute on completion or cancellation. Ignore repeated Enter |
| Cold open and immediate `l ↵` | No catalog means no guess and no queued submit. The first valid response may preview an unchanged, untouched query. Require a fresh Enter |
| Repaint, link preview or catalog refresh | Preserve a manual selection by identity. Keep an automatic target if it revalidates, including Recent → Today. If it changes or disappears, clear it and ask for a new choice. Never transfer the highlight to row zero |
| Enter, click or Ctrl+D | Recheck the stage and choice against the latest available snapshot, latch once, then use the existing commit path. Enter and the displayed consequence must refer to the same item. A stale automatic choice cannot become New or default |
| Back, Escape, Ctrl+[ or close | Discard preview and pending callbacks. Keep existing `q` dismissal outside text controls. Reopening starts clean |

A warm snapshot gives immediate feedback. The current cache revalidates in the background. A change on disk can remain invisible until that fetch finishes. The guarantee here is agreement with the displayed, still-valid local choice at dispatch. Requiring a fresh subprocess on every confirmation would add latency and a new availability dependency.

Use the browser’s [input event](https://developer.mozilla.org/en-US/docs/Web/API/Element/input_event) to track native edits. Respect [keyboard composition](https://developer.mozilla.org/en-US/docs/Web/API/KeyboardEvent/isComposing) and [composition end](https://developer.mozilla.org/en-US/docs/Web/API/Element/compositionend_event). Follow the [W3C editable combobox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/) inside the modal. Keep focus in the input with `aria-autocomplete="list"`, `aria-controls`, `aria-expanded` and a valid `aria-activedescendant` on the chosen option. Clear it when unresolved. Pair the row’s `aria-selected` with the return glyph, keep the duplicate preview decorative and expose the consequence as a description. Never apply on blur.

### Source map for the implementer

Paths below are relative to the stated repository and plugin. The older internal word `theme` is intentional.

| Location | What to use or change |
| --- | --- |
| bob-cli · `src/native/pomodoro_themes/cli.rs:223–259,303–323`, `docs/task-types.md:1126` | Existing optional, visible-only letters. Keep the transport unchanged |
| bob-cli · `src/native/capture_complete/auto_apply.rs:109–156,218–263,1015–1073`, `tests/cli/capture/complete_task_types.rs:176–268` | Compare claimed-letter precedence and hidden competitors. Capture also checks the edited draft. Use as test evidence |
| bob-plugins · `bob-ledger-tools/src/279-plugin-pomodoro-theme-mirrors.js:579–622` | Preserve the optional letter in `pomodoroThemesDecodeReport`. Older consumers keep working |
| Ledger Tools · `279-plugin-pomodoro-themes.js:125–128,153–218,627–702` | Keep the existing fetch, subscription and synchronous `api.themes.snapshot()`. Join by key from that snapshot for both Today and Recent. This avoids relying on the narrower `historyRows()` return shape |
| `bob-navigation-hotkeys/src/315-task-card-theme-stage.js:305–517,533–609` | Pure row construction and per-target clear/set/no-op planning. Add a small pure selection helper here or in a sibling fragment |
| Navigation · `200-filtered-picker-modals.js:111–117,195–229,276–378` and `410-picker-filter-and-render.js:14–20,187–198` | Run a Type-only selection step after filtering and before clamping and subtitle update. The shared clamp forces a negative index to zero. Deliberately support no selection only for Type, including first arrow and Enter handling |
| Navigation · `352-picker-task-card-theme-stage.js:203–274,316–465,942–974` and `450-picker-keydown.js:55–59,245–306` | Unify refresh and normal filtering. Remove the Type subtitle’s `visible[0]` fallback when unresolved. Route through `commitTaskCardThemeStageItem` and `applyTaskCardThemeChoice`. Keep existing projection, preimage checks, commit latch, live-link planning and partial-success notices |
| Navigation · `plugins/bob-navigation-hotkeys/styles.css:2725,2854–2888` and `docs/task-card.md` in bob-plugins | Scope layout and pill styling to Type. Document preview, ambiguity and Enter. Fragment 352 is already 974 lines against a 1,000-line limit. Put controller additions in a sibling listed in `src/fragments.json` and rebuild generated entrypoints |

Relevant project decisions are `decisions:type-accelerators-claim-one-letter`, `decisions:capture-expands-unique-type-prefixes` and `decisions:capture-type-expansion-types-the-lead` for the precedent, `decisions:theme-hide-is-recent-only` for visibility, `decisions:q-and-ctrl-bracket-mirror-esc` for dismissal and `decisions:open-pomodoro-names-follow-task-links` for the write boundary. `decisions:task-card-tags-toggle-catalog` is a nearby example of staging. Its multi-select toggling would be confusing for this single choice.

## Tradeoffs and release checks

| Alternative | Why I would pass |
| --- | --- |
| Rank substrings or expand the last remaining row | `l` has several legitimate matches. Recency, labels and hidden rows change the winner |
| Use only explicit one-letter assignments | Solves `l` and `c` cheaply, but leaves the other seven familiar initials inconsistent and loses continuity through `cl` |
| Replace the input, then intercept more keys | Breaks normal continuation and adds a second text editing model. The preview already displays the full result |
| Ask `capture-complete` on every edit | Stronger capture parity, but brings in draft-specific semantics, latency and late-result races. Revisit a shared Bob-produced selector table if future vocabularies need punctuation, reserved-prefix parity or multiple clients |

The browser demo passed automated Chromium checks for all nine letters in both placements of CLEAN, `L`, `c → cl → c`, arrow override across reorder, Escape, inherited clearing, click, Ctrl+D, and synthetic composition events. I inspected light, dark and 375 px views. The first composition test caught a listener that failed to suppress a preview. Switching to explicit `addEventListener` registration fixed the demo and the rerun passed. A real input method, assistive technology and the deployed Obsidian panel still need verification.

Before deployment I would require three checks.

1. Extend `scripts/test-ledger-tools-pomodoro-themes.cjs` and `scripts/test-navigation-task-card-theme-edit.cjs` with the report join, order permutations, empty/old/invalid data, Today-only hidden competitors, duplicate claims, clipped results, inventory and reserved `q`. Include the same key changing from Recent to New. Exercise the actual modal input, refresh, arrow, click and Enter paths with a write spy. Require zero writes before confirmation, zero on cancellation or conflict, and a single commit dispatch on rapid Enter.
2. Test inherited, explicit, already-set, closed, mixed, linked and stale targets. Compare the post-image and link outcome with manually choosing the identical row. A preview for a batch must not promise the first task’s relocation for the whole set. Show the count and per-task default rule, or aggregate only verified consequences.
3. Follow the plugin repo’s source build, test, documentation and sync workflow. Replay the recorded sequence and `t l ↵` in desktop Obsidian with warm and cold data, keyboard composition and screen-reader focus. Check that no extra process runs during typing and that the caret, selected row, consequence and actual write stay in agreement.

## Recommended solution

**Ship a local preview in the Task Card’s Type selector.** Carry Bob’s existing claimed letters through Ledger Tools, resolve them before unique configured prefixes, and show `l → #CLEAN` immediately with CLEAN selected. Keep the typed filter, let `cl` win as soon as the second letter arrives, and leave uncertain choices unselected. One Enter uses the same guarded edit as a deliberate CLEAN click. This covers the recording without changing capture, task storage or the CLI.
