# Unique-prefix type completion in the capture panel

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** How should the capture panel's task-type completion (triggered by `#`, and likewise `=` / `x=`) start expanding after the minimal unique prefix of a configured task type? Should custom Pomodoro names be disallowed? Critique the plan, adjust requirements where justified, and recommend a solution.
- **Vault task:** `^type-cmpl-in-one-key` in `~/bob/bob.md` — *Make `#<type>` capture panel expansion happen after a single key press.* Notes: typing `#f` should expand to `#fix `; Backspace should reverse the expansion to `#` and re-open type completion.
- **Evidence:** bob-cli `src/native/capture_complete/{task_types,engine,pomodoros,theme_menu,model,shell}.rs`; `src/native/capture_language/type_marker.rs`; `src/native/pomodoro_themes/rank.rs`; `docs/capture.md` (typing tasks, named start); `docs/reference/cli/capture-complete.md`; `docs/reference/mac-capture/capture-panel.md`; Bob Mac Capture `CapturePanelModel.acceptSelectedCompletion` / `applyTaskTypeLeadReplacement` / `consumeTypeLeadBackspace` (debounce 50 ms); `CaptureModels.CaptureCompletionResponse`; live `bob capture-complete` against the vault; `~/.config/bob/config.yml` `types:` and `capture.type_leads`; glossary Capture, Capture Panel, Capture Alias, Task Type, Pomodoro, Merged Pomodoro; `decisions:mac-capture-is-a-thin-client`, `decisions:capture-sigils-say-where-what-how`, `decisions:capture-reserves-clock-tags`, `decisions:open-pomodoro-names-follow-task-links`, `decisions:pomodoro-theme-is-one-component`; prior research `research:202611/capture_type_lead_words/capture_type_lead_words.md`, `research:202611/pomodoro_names_follow_task_types/pomodoro_names_follow_task_types.md`; `cli_rules.md`; `docs.md`.
- **Date of evidence:** 2026-12-01 (bob-cli `a1668b17`, Bob Mac Capture `759689b4`, capture grammar revision 40, capture-complete `schema_version` 1).
- **Peer reports:** not consulted (per swarm instructions).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Unique-apply rule | 572.889 × 998 px | 89.5% |
| Today versus proposed `#f` | 502.906 × 824 px | 100.0% |

## Bottom line

**Yes — unique-apply the type token after the shortest unique prefix.** Do it as editor completion that writes the full slug, then let commit keep today's exact-name rule. The Mac stays a thin client of an additive `auto_apply` object on `bob capture-complete`.

The vault example is already the right happy path for this config. The seven configured types — BUILD, CHORE, FIX, MEET, PLAN, READ, WRITE — have unique first letters, so `#f` can become `#fix ` from one key. `=` and `x=` should do the same thing with the **existing no-space replacements** (`=f` → `=fix`, `=3f` → `=3fix`, `=f3` → `=fix3`).

Three constraints make the feature reliable:

1. **Uniqueness ignores menu noise.** Today's `#f` menu is two rows (FIX plus a refused typed `F`). Candidate-count uniqueness never fires unless refused/create/substring/running-utility rows stay out of the uniqueness domain.
2. **Unique-apply writes the type token only.** Type leads stay a Tab gesture. Auto-inserting `Fix ` would break the vault's Backspace contract (`#fix ` → `#`).
3. **Commit matching stays exact.** `type_marker.rs` says prefixes never match at resolve; `decisions:capture-sigils-say-where-what-how` reopens if prefix matching returns at commit. Unique-apply is allowed because the editor writes the full slug before Return.

Closing unquoted create of novel Pomodoro names is a **justified follow-up**, not a prerequisite of unique-apply. Unique-apply already has to ignore the `#"F"` create row. The product change is still worth doing: custom names have been unused since 2026-10-19, and quoted `=#"LABEL"` remains the escape hatch.

## Critique of the plan

The plan as stated: expand `#<type>` after the minimal unique prefix; do the same for `=` and `x=` without inserting a space after the type name; consider disallowing custom Pomodoro names.

**The idea is good.** It is the missing half of type-lead words. Type leads already make Tab on `#f` write `#fix Fix `; unique-apply makes the type token itself cost one key, which is what `^type-cmpl-in-one-key` asked for. The configured vocabulary is small, stable, and already first-letter unique. The splice machinery already exists: each `task_type` candidate carries `replacement` plus `cursor_after`, and a leading marker already grows a trailing space (`task_types.rs`, `if leading && !next_is_whitespace { replacement.push(' '); }`).

**The framing should stay editor-only.** Unique-apply is a completion accept the panel performs for you. It is not a grammar change, not a rewrite-lane alias, and not a Mac-side guess about candidate counts. Bob already owns uniqueness-shaped facts (`match_rank` 0/1/2, configured vs typed origin, `creates_pomodoro`, `requires_name`, leads). Adding `auto_apply` next to `initial_selection` and `lead` is the same additive JSON pattern Mac already decodes with `decodeIfPresent`.

**Do not chain the type lead into unique-apply.** Prior type-lead research rejected auto-rewrite of `#fix` plus Space: the lead is a consented Tab/Return on a visible row. Unique-apply completes a closed vocabulary token; the lead is still optional title text. Composition:

| Gesture | Draft |
| --- | --- |
| `#` then `f` | `#fix ` (unique-apply) |
| then Tab | `#fix Fix ` (existing lead) |
| then Backspace | `#fix ` (existing lead peel) |
| Backspace on `#fix ` | `#` (new unique-apply peel) |

Lead path: same keys as today (`f` then Tab). No-lead path: one fewer key. Vault Backspace on `#fix ` peels to `#` and re-opens the type menu.

**`=` / `x=` are the same feature with a larger uniqueness domain.** Named-start commit already matches open entries by whole slug, else prefix (`docs/capture.md`). Unique-apply still helps because the editor currently leaves `=f` as an incomplete name plus a menu. Reuse today's replacements (never a trailing space). Include today's selectable names in uniqueness so `=b` will not steal BUILD when BOB is also a prefix match. Exclude the create-unconfigured row and the running-session utility row that `theme_menu::compose` always appends.

## Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — Unique-apply the type token only; Tab still inserts the lead.** The vault note shows `#f` → `#fix ` and Backspace → `#`. A chained lead would produce `#fix Fix `, and one Backspace would peel only `Fix ` (the existing type-lead peel), leaving `#fix ` instead of `#`.

**ADJ-2 — Uniqueness is prefix-only (rank 0 or 1), never substring (rank 2).** Live `#o` already returns CHORE because `chore` contains `o`, plus a refused typed `O`. Unique-applying CHORE from `#o` would be a trap. Live `=f` returns FIX, a create `#"F"`, and running CHORE; uniqueness must keep FIX and drop the other two.

**ADJ-3 — Ignore refused, typed, and create-unconfigured rows.** With `types:` configured, every nonempty `#` query that is not an exact configured name appends a refused `origin: "typed"` row (`type_not_configured`). Every nonempty `=` / `x=` query that is not an exact Today/Recent match appends `creates_pomodoro` with a quoted `#"F"` replacement. Counting those rows makes unique-apply impossible. They stay in the menu when uniqueness fails; they never block uniqueness.

**ADJ-4 — Require a configured `types:` vocabulary.** Without one, the catalog is historical (dozens of names) and unique-apply would fire on accidents. Empty query never unique-applies (bare `#` already sends `initial_selection: "none"`).

**ADJ-5 — Conservative unique-prefix, including exact names that prefix another name.** If FIX and FIXES both exist, `#fix` still matches both, so the menu stays. Unique-apply waits until the query prefixes exactly one name in the domain (`#fixe` → FIXES). An "exact-wins even when it prefixes another" hybrid would steal FIXES from a fast `fixes`. Today's vocabulary has no nested names, so the conservative rule costs nothing now and stays correct when FOCUS or FIXES is added.

**ADJ-6 — Quoted literals, clock tags, and empty queries never unique-apply.** `#"f` is already a `task_type` field with query `f`; unique-apply would smash the quote. Edge `#off` / `#on` / `#offclock` / `#off-clock` / `#untracked` are clock tags (`decisions:capture-reserves-clock-tags`). Bare `=` is an action, not a name field (live `=` at cursor 1 returns empty; `=#` opens the seven-name menu).

**ADJ-7 — Uniqueness uses the decoded name query; replacements stay today's.** `=3f` replaces only the `f` with `fix`. `=f3` folds trailing timing into `fix3`. Unique-apply must key off the name query `f` and reuse those replacements, including hashed names that cannot be spelled bare (`=#2fa`).

**ADJ-8 — Close unquoted create of novel names when `types:` is configured; keep quoted literals and history.** This is a justified product change (`feat(capture)!`), shippable after unique-apply. Unique-apply itself works while create rows still exist, because ADJ-3 ignores them. Quoted `=#"BOB"` / `#"DEEP WORK"` stay the way to mint a label. Inventory labels (LATER, MISC, NEW FEATURES) and today's existing names stay selectable. Ledger history is never deleted. Again-rows for a completed custom name still start that name again.

**ADJ-9 — Generation-tagged apply; do not hold later keys in v1.** Capture-complete already debounces 50 ms. Apply `auto_apply` only when the response's draft and cursor still match. A stale `#f` result must not overtype `#fi` / `#fo`. Sigil-alias hold-later-keys exist because those keys change meaning; unique-apply is a completion result, so holding title letters would stall ordinary typing after a one-letter type.

**ADJ-10 — Out of scope: drawers, sections, wikilinks, shell.** Those menus already have their own prefix/create rules. zsh completion shares `task_types::build_for_shell` and must omit `auto_apply` the same way it omits leads. `/` as a capture alias becomes `#` first (`glossary:Capture Alias`); unique-apply then sees a normal `#` field.

## What happens today

Live `bob capture-complete` on 2026-12-01, configured types BUILD / CHORE / FIX / MEET / PLAN / READ / WRITE, type leads on BUILD / FIX / PLAN / READ / WRITE. CHORE is the running session.

| Draft | Context | Rows | Replacement of the first configured match |
| --- | --- | --- | --- |
| `#` | `task_type`, `initial_selection: none` | 7 configured names | — |
| `#f` | `task_type` query `f` | FIX (`#fix ` + lead `Fix `) · refused typed F | leading space |
| `Fix it #f` | `task_type` query `f` | FIX (`#fix`) · refused typed F | no space |
| `#o` | `task_type` query `o` | **CHORE substring** · refused typed O | would be `#chore ` if accepted |
| `#fi` | `task_type` query `fi` | FIX + refused FI | `#fix ` + lead |
| `#"f` | `task_type` query `f` | FIX + refused F, range covers `#"f` | would smash the quote |
| `=#` | `pomodoro_start_name` | FIX, READ, WRITE, MEET, BUILD, PLAN, CHORE | name only |
| `=f` | `pomodoro_start_name` | FIX (`fix`) · create `#"F"` · running CHORE | no space |
| `=b` | `pomodoro_start_name` | BUILD again (`build`) · create `#"B"` · running CHORE | no space |
| `=3f` | `pomodoro_start_name`, range on `f` | FIX (`fix`) · create · CHORE | `=3fix` |
| `=f3` | `pomodoro_start_name`, range on `f3` | FIX (`fix3`) · create `3#"F"` · CHORE | `=fix3` |
| `x=f` | `pomodoro_past_name` | FIX (`fix`) · create `#"F"` | running session omitted |
| `x=` | `pomodoro_past_name` | 6 names: FIX, READ, WRITE, MEET, BUILD, PLAN (running CHORE omitted) | — |
| `=` | (none) | empty — bare `=` is an action | — |

`match_rank` in `task_types.rs` is exact (0), prefix (1), substring (2). Configured rows come from `types:` order; a typed refused row is appended when the query is nonempty and not an exact configured name. Type resolve at commit is exact: "Prefixes never match" (`type_marker.rs`).

`theme_menu::compose` for `=` / `x=` is Today matches, then Recent prefix, then an optional create row, then substring, then utilities. The running timed session is a utility row, which is why CHORE appears on `=f` even though `chore` does not prefix `f`.

Type-lead accept on Mac is two native undo groups (marker, then lead) with an armed peel (`applyTaskTypeLeadReplacement` / `consumeTypeLeadBackspace`). Unique-apply should reuse the marker half of that path (`includeLead: false`) and arm a sibling peel back to the sigil.

![Today the #f menu waits for Tab to write the type plus the lead; proposed unique-apply writes #fix space, then Tab still adds the lead and Backspace peels to hash.](today_vs_proposed.png)

**Caption.** Today (lower box) `#f` opens FIX plus a refused typed F, and Tab/Return writes `#fix Fix `. Proposed unique-apply (upper box) writes `#fix ` from the unique prefix; Tab still adds the lead; Backspace peels to `#` and re-opens type completion.

## When unique-apply fires

![A configured vocabulary, an unquoted nonempty prefix, exactly one prefix match, and no =/x= today-name clash are required before Bob auto-applies a type token.](unique_apply_rule.png)

**Caption.** Unique-apply writes the type token only after four yeses: configured `types:`, a nonempty unquoted non-clock query, an exact name or unique prefix in the uniqueness domain, and no second `=` / `x=` today-name prefix match. Otherwise the menu stays.

### Uniqueness domain

For `task_type` (`#`): configured type names whose slug or key is an exact or prefix match of the decoded query. Hidden configured types join only on exact match, matching today's menu. Clock-tag spellings are already filtered out of type rows.

For `pomodoro_start_name` (`=`) and `pomodoro_past_name` (`x=`): the union of

- Today selectable names that prefix-match (open named placeholders, again-rows, hashed names that need `#`);
- configured type names that prefix-match and are not already represented by a Today row;

excluding create-unconfigured rows, `requires_name` utilities, running-session utility rows that do not themselves prefix-match, and substring matches.

`x=` already omits the running session from selectable rows; uniqueness should do the same.

### Worked examples against this vault

| Typed | Unique-apply | Why |
| --- | --- | --- |
| `#f` | `#fix ` | FIX is the only configured prefix; refused F is ignored; lead stays off |
| `#b` / `#c` / `#m` / `#p` / `#r` / `#w` | BUILD / CHORE / MEET / PLAN / READ / WRITE | first letters are unique |
| `#o` | menu stays | CHORE is substring-only |
| `#` | menu stays | empty query |
| `#"f` | menu stays | quoted |
| `Fix it #f` | `Fix it #fix` | trailing marker, no space |
| `=f` | `=fix` | FIX prefixes; create F and running CHORE ignored |
| `=b` | `=build` | BUILD again-row prefixes; create B and CHORE ignored |
| `=3f` | `=3fix` | name query `f`, existing replacement |
| `=f3` | `=fix3` | name query `f`, timing folded |
| `x=f` | `x=fix` | same as `=f` without a space |
| Adding FOCUS | `#f` menu stays; `#fi` → FIX; `#fo` → FOCUS | conservative unique-prefix |

## Custom Pomodoro names

`decisions:open-pomodoro-names-follow-task-links` already treats the task as the durable fact and the daily name as agreement with live Task Links. Labels (inventory names, `BOB + FIX` extras, quoted literals) stay. Prior research `research:202611/pomodoro_names_follow_task_types/pomodoro_names_follow_task_types.md` measured **zero non-vocabulary components in November** (0 of 94 entries); the last custom component was `BUGS` on 2026-10-19.

Unique-apply does **not** require deleting that history. It requires ignoring the create-unconfigured completion row so `=f` can unique-apply FIX.

Closing unquoted create when `types:` is configured is still the right product move, on its own `feat(capture)!` because `=novel` today creates NOVEL and would start refusing:

- Unquoted `=xyz` / `x=xyz` / `=#xyz` with no Today/configured prefix match refuses with a teaching error (add the type, or quote a label).
- Quoted `=#"LABEL"` still creates a label, including `=#"BOB"` next to an open `BOB BUILD` (today's documented exact-literal behavior).
- Again-rows for a completed historical name still start that name.
- `plan.inventory_labels` remain storage names, not types.

Keep this as phase 2. Unique-apply is useful the day it lands even if create rows still appear in the menu (they simply never auto-apply).

## Architecture

**Bob owns uniqueness.** `decisions:mac-capture-is-a-thin-client`: the app may filter or rank what bob returned; it never decides syntax. Computing "is this prefix unique?" from the visible menu would bake ADJ-2/3/4 into Swift and drift the moment the menu grows a utility row.

**Additive JSON, `schema_version` 1, grammar 40.** Unique-apply does not change parse. Follow `initial_selection` / `lead` / `override`: omit the key when there is nothing to apply; Mac `decodeIfPresent` so an older bob stays calm.

Recommended shape, parallel to a `task_type` candidate:

```json
"auto_apply": {
  "index": 0,
  "include_lead": false,
  "peel": { "text": "#", "cursor_after": 1 }
}
```

`index` points at an existing candidate whose `replacement` / `cursor_after` / optional `lead` the Mac already knows how to splice. `include_lead` is always false for unique-apply. `peel` is the restored marker (`#`, `=`, `=3`, `x=`, `=#`) so Backspace does not re-lex. For a lead-eligible unique-apply, the candidate still carries `lead`; Mac arms it as a pending Tab, the same object Tab uses today.

Shell completion omits `auto_apply` (and already omits leads via `build_for_shell`).

**Do not put this on `capture-rewrite`.** Rewrite is the sigil-alias lane (`.` → `@`, `/` → `#`). Unique-apply is "the completion menu has exactly one real answer." Mixing them would hold later keys and fight generation.

**Do not change commit matching.** After unique-apply the draft contains `#fix` / `=fix`. `resolve_exact_type_name` and named-start whole-slug match see a complete token. Grammar stays 40.

## Mac apply and peel

On a completion response whose `auto_apply` is present, the current draft matches the request generation, and the caret is still in the replacement range:

1. Apply candidate `index` with `includeLead: false` (today's marker-only path).
2. Dismiss the menu.
3. Arm `UniqueApplyPeel` from `peel` (draft, caret, restored text), sibling of `typeLeadPeel`.
4. If that candidate has a `lead`, arm it as pending-Tab rather than inserting it.

Backspace on an untouched unique-apply restores `peel.text` and re-requests completion (vault: `#fix ` → `#` with the type menu open). Any edit, caret move, or further typing disarms the peel, matching type-lead disarm.

Tab after unique-apply inserts the pending lead through `applyTaskTypeLeadReplacement`. ⌘Z is one undo group for the unique-apply marker. Accept-and-capture on `#fix ` still hits "needs a task," which type-lead research required.

Stale responses drop on generation mismatch. v1 does not hold later keys.

## Alternatives considered

| Alternative | Why skip it |
| --- | --- |
| Mac unique-prefix heuristic on visible rows | Violates `decisions:mac-capture-is-a-thin-client`; `#f` has two visible rows; `=f` has three |
| Grammar prefix match for `#fix`-from-`#f` at commit | Reopens `decisions:capture-sigils-say-where-what-how`; `type_marker.rs` forbids it |
| `capture-rewrite` rule | Wrong lane; aliases hold later keys |
| Unique-apply type plus lead | Breaks vault Backspace; repeats the auto-rewrite rejected in type-lead research |
| Unique-apply on substring rank | `#o` would become `#chore ` |
| Unique-apply when any single visible row remains | Refused typed F / create `#"F"` / running CHORE block it forever |
| Exact-wins hybrid (FIX wins over FIXES at `#fix`) | Steals the longer name from a fast typist |
| Hold later keys like sigil aliases | Stalls title text after a one-letter type |
| Unique-apply without configured `types:` | Historical catalog is too large |
| Disallowing quoted labels too | Removes the documented `=#"BOB"` / `#"DEEP WORK"` hatch |
| Deleting custom-name history | Agreement research already keeps labels; November usage is already zero |

## Implementation sketch

**Phase 1 — unique-apply (`feat(capture)`, additive JSON).** bob-cli first, then Mac.

- Compute `auto_apply` at the end of `task_types::build`, `pomodoro_start_name`, and `pomodoro_past_name` using the uniqueness domain above.
- Tests in `tests/cli/capture/complete_task_types.rs` and `capture_complete/tests/pomodoros.rs` for every row in the worked-examples table, plus FIX+FOCUS, no-`types:` config, quoted, empty, clock-tag, shell omission, `=3f` / `=f3` timing fold, hashed `=#2fa`.
- Docs: `docs/capture.md` typing-tasks and named-start; `just docs-gen` for `capture-complete`; Mac `docs/capture-panel.md` / `docs/keyboard.md` (Backspace peel, Tab lead).
- Mac: decode `auto_apply`, apply on generation match, arm peel, pending-Tab lead. Portable-check plus macOS CI (`decisions:mac-capture-is-a-thin-client` cost).

**Phase 2 — close unquoted create (`feat(capture)!`).** When `types:` is configured, drop the create-unconfigured row from `=` / `x=` / `#` menus and refuse unquoted novel names at commit with teaching copy that points at `types:` or `=#"LABEL"`. Keep quoted literals, inventory labels, again-rows, and history. This can ride a later daily train.

No new `bob capture-*` subcommand (`cli_rules.md`: those names are frozen siblings that grow additively). Help stays generated.

## Risks

- **Fast extra letters after 50 ms.** Generation-tagged apply handles `#f` then `i` for FIX. Conservative uniqueness handles a future FIXES. The remaining miss is typing a refused `#fo` during the debounce of `#f` and landing on `#fix o`; Backspace peel is the escape.
- **Adding a colliding type.** FOCUS stops one-key `#f`. That is the feature working. Document it next to `types:` in `docs/reference/configuration.md`.
- **Today-name clash on `=`.** A morning BOB session blocks one-key `=b` for BUILD. The menu is the correct fallback.
- **Older Mac / older bob.** Additive omit keeps both directions calm: new Mac + old bob shows today's menu; old Mac + new bob ignores `auto_apply`.

## Recommended solution

Ship **unique-apply** as Bob-authored, generation-tagged, lead-free auto-accept of the existing completion replacement once the decoded query is a unique prefix in the domain above. Cover `#`, `=`, and `x=` in one additive `auto_apply` field. Arm Backspace to restore the sigil (or the timing-preserving empty name field) and re-open completion. Leave type leads on Tab. Leave commit exact. Leave grammar 40 and `schema_version` 1.

Follow with **closing unquoted create** of novel Pomodoro names while `types:` is configured, keeping quoted labels. That is the clean end-state the request gestured at with "disallowing custom pomodoro names," without erasing history or inventory labels.

This matches `^type-cmpl-in-one-key`, stays inside `decisions:mac-capture-is-a-thin-client` and `decisions:capture-sigils-say-where-what-how`, and composes with the type-lead words already on the wire.

## Sources

- Vault task `^type-cmpl-in-one-key` (`~/bob/bob.md`).
- Live `bob capture-complete` on 2026-12-01 against `~/.config/bob/config.yml` (`types:` BUILD, CHORE, FIX, MEET, PLAN, READ, WRITE; `capture.type_leads` BUILD/FIX/PLAN/READ/WRITE; `plan.inventory_labels` LATER, MISC, NEW FEATURES).
- bob-cli `a1668b17`: `src/native/capture_complete/task_types.rs` (`match_rank`, leading space, typed refused row, `attach_leads`); `engine.rs` `initial_selection`; `theme_menu.rs` `compose`; `pomodoros.rs` `apply_bare_start_name_replacements` / `creation_candidate`; `src/native/capture_language/type_marker.rs` (`prefixes never match`); `docs/capture.md` typing tasks and named start; `docs/reference/cli/capture-complete.md`.
- Bob Mac Capture `759689b4`: `CapturePanelModel` debounce `50_000_000` ns, `acceptSelectedCompletion(includeLead:)`, `applyTaskTypeLeadReplacement`, `consumeTypeLeadBackspace`; `CaptureModels.CaptureCompletionResponse` additive `decodeIfPresent` fields.
- Decisions: `mac-capture-is-a-thin-client`, `capture-sigils-say-where-what-how`, `capture-reserves-clock-tags`, `open-pomodoro-names-follow-task-links`, `pomodoro-theme-is-one-component`.
- Prior research: `research:202611/capture_type_lead_words/capture_type_lead_words.md` (lead is consented Tab; auto-rewrite of `#fix`+Space rejected); `research:202611/pomodoro_names_follow_task_types/pomodoro_names_follow_task_types.md` (last custom name 2026-10-19; November 0/94).
