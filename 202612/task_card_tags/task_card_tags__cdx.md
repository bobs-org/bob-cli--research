# Editing configured tags on Bob’s Task Card

Independent design research by cdx · 16 December 2026 · `bob.md#^tag-task-card-opt`

**Build it. Give Tags its own `g` row beside Type.** The best reason is the edit that replaces one tag while adding a second. Bryan can see exactly which tag will disappear, what the new combination means, and then save the whole change in one undoable edit. A generic tag picker would miss the most important part of this job. Three of the six defaults can request real work from an agent.

The task asks for an Obsidian Task Card option, suggests `g` or `T`, and requires adding and removing one or more tags from the set supported by capture’s `%o`. I would keep the capture language unchanged. The main trade-off is desktop availability for the first release. The scope and ownership adjustments are listed below.

## The interaction I would ship

Open `Ctrl+Shift+P`. Keep Schedule selected and all existing actions where they are. The bottom of the ordinary card would read like this.

```text
   t    Type…                 BUILD
   g    Tags…                 Edit configured tags
   ─────────────────────────────────────────────────
   x    Cancel task…
```

Press `g`, pick that row with Enter, or click it. The same card changes in place. Imagine an open task with an explicit `#on`. Bryan wants it off the work clock and out of review. After marking `#off` and `#hide`, the card would look like this.

```text
  ‹ Back       Tags                                errands
  Pick up the prints

  Find a tag…                                          /

   □   #agent                           Agent · one at most
   □   #agent_plan
   □   #agent_research
  ─────────────────────────────────────────────────────────
   ✓   #off              Add            Clock · one at most
   □   #on               Remove
  ─────────────────────────────────────────────────────────
  ▌✓   #hide             Add

  Hide from walks, plan counts and pull-in offers.

  #on → #off    + #hide                            Reset
  ↑ ↓ Move     Space Toggle                 [ ↵ Apply ]
```

**The check means “will be present”.** The accent rail means keyboard focus. The small Add and Remove labels mean a difference from disk or the live editor. The summary above Apply shows the entire pending change, including rows outside the current filter. In the example, moving the highlight to `#agent` and pressing Enter still saves only the displayed clock swap and hide. No agent request.

- Give the task title visual priority. Keep its note and `via Task Link` provenance visible. The existing `cleanTaskDisplayText` strips structural tokens but can retain personal tags. Use a stage-only title projection from the inspector that omits editable tag spans, leaving other task titles alone.
- Stay in the existing compact modal, at most 600 px wide and 75 vh high. Use the existing 44 px row rhythm, interface font, 14% accent wash and 3 px focus edge. One narrow mark column keeps tag names aligned. Use the reported hue as a small accent, neutral ink for personal tags, and text for every state. No rainbow of filled chips or animation on every toggle.
- Keep catalog order stable. Separate adjacent families with hairlines, repeat the family hint if a custom order splits one, and never sort checks to the top. Show the focused row’s description in a reserved two-line space with expansion for longer copy. A refusal or material consequence takes priority over descriptive copy. Render configured strings as text.
- Let the options scroll between a fixed title and a footer that occupies its own space. Wrap long names and the change summary, keep Apply visible, and scroll the active row into view. On short screens the description can scroll with the options. Preserve a visible keyboard focus ring in both themes and forced colors. Respect reduced motion.

### Key contract

| Input | Result |
| --- | --- |
| `g` on the card | Open Tags. No global shortcut or Shift+T alias. `t` remains Type. |
| `↑`, `↓`, `Ctrl+P/N`, Home, End | Move focus only. Start on the first checked option, otherwise the first available option. Disabled rows explain themselves on focus. |
| `Space` on a row or a single click anywhere on it | Toggle the draft in place. Stay in Tags. Selecting another member of a group replaces its sibling in the draft. |
| Type a name from the list, or press `/` to focus Find | Narrow locally. Match ASCII case-insensitively, allow an optional leading hash and use the supplied hints, exact names, prefixes, segments and substrings in that order for ranking. Reserve `q` for close outside Find. With the default hints, `p` can find `#agent_plan` and `of` can find `#off`. Never toggle on a unique match. |
| While finding | Arrows move the active result. Space marks it and clears the filter, since tag names cannot contain spaces. No result means no toggle. Enter in Find only moves focus to a matched row and clears the query. With zero matches it stays in Find. This keeps a partial search from submitting an earlier edit. |
| Enter from the list or Apply | Save the displayed draft and close on success. Without a difference, disable Apply and show “Space to change a tag”. Merely opening the stage and pressing Enter is harmless. |
| Reset | Restore the opening state including original spellings. Stay in the stage. `Ctrl+D` never strips a task’s tags. |
| Back or Backspace with an empty search | Discard the draft, return to Tags on the main card and retain the frozen dates. |
| Esc, `q`/`Q`, `Ctrl+[` | Follow the card’s close path, discarding the draft. In Find, `q` types. `Ctrl+[` always escapes. In a nested route prompt, dismiss only that prompt first. |

Keep Tab and Shift+Tab for moving between controls inside the modal. The successor picker’s Tab-to-mark is a genuine alternative. I favor ordinary focus traversal here because a tab through the three agent modes would otherwise stage a request. Arrows may repeat. Held activation, repeated `g`, composition and duplicate pointer/keyboard dispatch must never stage twice. Stop card-level shortcuts inside the stage, particularly the recommendation, priority and cancel keys.

Implement one labelled multi-select listbox with `aria-activedescendant`, `aria-multiselectable="true"` and `aria-checked` on options. Draw the check inside the option. Put actual buttons outside it. Announce the net delta politely, keep the active ID valid after filtering, and return focus on Back or close. These choices follow the [W3C listbox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/listbox/), [modal focus guidance](https://www.w3.org/WAI/ARIA/apg/patterns/dialog-modal/) and [focus visibility guidance](https://www.w3.org/WAI/WCAG22/Understanding/focus-not-obscured-minimum.html). The custom Find and Apply keys above are product choices.

## What the evidence changed

I read the requested row and its attached note with `bob query`. I inspected bob-cli `1c0690796b6e` and bob-plugins `aa9b04214c9c` (Navigation Hotkeys 2.117.0, Ledger Tools 1.187.40). Runtime probes used installed `bob 0.9.1+61.gf029624`, grammar 50. I checked that the catalog, capture planner, tag policy, clock and agent readers, and freshness placement files examined for these probes had no diff from that binary’s revision to the checkout. No vault writes or live dispatch tests.

**Keep the main card quiet.** In a read-only Dataview snapshot I flattened `file.tasks`, kept rows with `#task` in `t.tags` outside `done/` and tallied the four ordinary open symbols. Of 632 rows, 554 were Blocked, 57 Ready, 15 Next and 6 In Progress. The 48 carrying a listed default were all `#hide` on `^prj` rows. There were 259 open rows without a block ID. This snapshot cannot establish how often Bryan changes tags. Bind consumes agent tags, and inherited clocks leave no explicit tag. The sample argues for a discoverable row with no new always-visible header band, support for Blocked tasks, and no ID requirement. It also argues against building bulk automation before trying the single-task experience.

**Choose `g`.** I exercised `resolveTaskCardKey` with a minimal card model. Plain `g` and physical Shift+T currently return no intent. `t` and a capital T event without Shift resolve to `theme` (Type). Shift+B and Shift+L already mean the opposite direction of the same relationship. A separate unmodified letter keeps those pairings coherent. The label “Tags…” makes the final consonant discoverable.

**Separate the menu from the set of valid names.** I probed `bob capture-complete -f json --cursor 9 'Probe %o:'` and `bob capture-parse` with disposable `BOB_CONFIG_FILE` fixtures.

| Fixture or probe | Observed behavior | Consequence for the card |
| --- | --- | --- |
| Live default menu | `agent`, `agent_plan`, `agent_research`, `off`, `on`, `hide` in order. The signed research environment disabled agent additions. | Show actual availability with a reason. Never infer a human’s permissions from this probe. |
| `types.code` and `tags: [Client/QA, "on", code, task, CLIENT/qa]` | Two rows, `#Client/QA` and `#on`. Three warnings for a type collision, an owned name and a duplicate. `client/qa` resolved to `Client/QA`. | Honor Bob’s validated spelling, order, warnings and exclusions. |
| Same list or `tags: []` | Omitted `off` still parsed. Omitted `hide` failed with `tag_not_configured`. The empty list gave zero menu rows. | An empty menu is valid. Five reserved names always parse. `hide` is optional. |
| Non-list `tags: bad` versus a list of three invalid items | Six defaults with a warning versus zero rows with warnings. | A client-side “empty means defaults” fallback is wrong. |
| `@bob:tag-task-card-opt %o:` | Existing-task refusals in completion. Plain completion rows lacked group identity. | Reusing the capture draft as an edit request would disable the feature. |

**The control needs Reset.** I enumerated the six defaults as four agent choices including none, three clock choices including inherit, and two hide choices. In a small in-memory model, choosing the checked tag clears its slot and choosing a sibling replaces the slot. All 24 valid states reached every other state in at most three marks, excluding navigation. Of 144 possible first marks, 52 replaced another member. Pressing that new row again clears the group in those 52 cases. It does not restore what was there. A visible Reset and an explicit `#on → #off` preview make that rule predictable without silently reviving an old request. This tests the model. Usability still needs a trial.

## Requirement changes I recommend

1. **Interpret “same set” at both levels.** Browse exactly the listed `%o:` rows. A reserved agent or clock tag omitted from configuration gets no suggestion or accelerator. If present on the task, show it in a small “Also on this task” section with a removal affordance. If typed in full in Find, show one explicit exact-name action, labelled “Reserved · outside menu”. This preserves the ability to request everything that capture accepts without repopulating a deliberately empty list. When empty, explain “No tags listed in capture.tags · type an exact reserved name”. Omitted `#hide`, former personal tags and ordinary hashtags remain untouched. Never offer free-form creation, note frontmatter tags or vault-wide suggestions.
2. **Edit one distinct open task per save initially.** Include the cursor task, a requirement’s resolved owner and a single dedicated Task Link target, including a target in another note. Show the real destination before editing. Use `[ ]`, `[*]`, `[/]` and `[?]`. Disable with a reason for closed history, unsupported bullets, unresolved or ambiguous targets and multiple distinct tasks. A count must never quietly narrow to its first row. The requested plurality is tags. Multi-task agent requests and cross-file partial failure deserve a separate decision. If added later, use per-tag unchanged/set/remove intent, mixed counts and an explicit affected-task preview, never invert each row independently.
3. **Replace peers visibly and atomically.** Capture rejects two tags in one group. In the card, checking `#on` can uncheck `#off` immediately, and checking `#agent_research` can replace `#agent_plan`. Neither intermediate state reaches the note. Each group allows none. Use the original row set plus ordered changes, so touching a row and restoring its original membership leaves the original bytes alone.
4. **Preserve ownership even when a name is valid.** Some listed options should be locked or explain a consequence on specific targets. The card owns only the requested tag edits. It never writes `[tags:: …]`, changes the checkbox, stamps freshness, mints an ID, adds a log, edits child bullets, or relocates a ledger link on its own. Keep `%o:<name>` new-task-only. A second consumer is the precise reconsideration point in `decisions:capture-percent-o-tags-tasks` and `decisions:task-tags-expand-unique-matches`. Record the new card contract separately if adopted.

### Show effects before consent

| Case | Proposed behavior |
| --- | --- |
| Agent request added or switched | Keep a persistent “Requests a research agent when eligible” line and change Apply to **Request research & save** for that mode. Use the equivalent mode-specific label for the others. For Blocked, say “Request waits while blocked”. Keep this message visible even when focus moves. Never promise launch. Do not call dispatch from the card. |
| Agent removed, already bound, or signed caller | Explain “Removes the request · running work continues”. Never edit agent links, warnings or logs. A signed caller can remove but cannot add or change to another mode. Check at open and save through Bob’s existing guard. If a bind or anchor changed the note, refuse the stale draft. Undoing a Markdown edit cannot recall work already picked up. |
| Clock | Mark explicit tags only. Removing the last override says “Use note and type defaults”. `#on` forces on-clock. `#off` alone does not make a mixed session off-clock. The next clock decision uses all counted links. Closed spans stay frozen. Never materialize inherited tags. |
| `#hide` | Explain the effect on review and plan visibility. The `#hide` on a project’s `^prj` is managed by project sync, so lock that option. When sync would strip `#hide` from an ordinary task in a scheduled project, disable adding it and allow removal. Use the effective project schedule, including due/past dates and a pending hoist. Ambiguous duplicate schedules need a repair reason. Do not blanket-ban ordinary tasks in undated projects. |
| Synced Event Task | Preserve `#unacked`, the calendar link and the badge span. A clock edit is a vault override. Follow the event-specific position before `[root::]` and verify against sync fixtures. If the planner cannot establish a safe insertion point, explain the limitation and leave the affected edit disabled. |
| Existing malformed or legacy line | Show `#offclock`, `#off-clock` or `#untracked` as actual spellings of Off. An explicit remove or swap covers those occurrences. Never mint an alias. Show duplicate counts and both sides of a conflict. Require an explicit choice to clear the group or keep one, preview exactly which occurrences go, and forbid unresolved changes within that group. Never normalize an unrelated group as a side effect. |

Evidence for the exceptions lives in `docs/agents.md` (Requests, Anchor, Bind), `src/native/agent_tags.rs`, `src/native/projects/{sync,model,edits}.rs`, `docs/gcal.md` (Off-clock events) and `docs/freshness.md`. The controlling records include `decisions:task-lanes-are-sticky`, `decisions:off-clock-follows-tag-then-note-default`, `decisions:off-clock-note-defaults-filter-by-task-type`, `decisions:private-event-notes-beat-google-per-field` and `decisions:recurring-occurrences-walk-when-due`. A tag’s configurable description can supplement a safety message but must never replace it.

## Implementation choice

| Approach | Cost and payoff | Verdict |
| --- | --- | --- |
| Hand edit or general Obsidian tag suggestions | No integration work. Still requires precise cursor placement, cleanup and knowledge of groups, ownership and side effects. | Keep hand editing as the escape hatch. |
| JavaScript reads `capture.tags` via the shared config snapshot | Fast and plugin-local. Would need to duplicate reserved entries, type collisions, exclusions, aliases, warnings and signer checks. The shared loader is XDG-aware while Rust also honors `BOB_CONFIG_FILE`. | Avoid a second authority. |
| Probe `capture-complete` with fake new text | Gets a plausible list cheaply. Omits unlisted peers and lacks existing-task spans and remove policy. | Useful as a parity test. |
| Bob writes the vault via a new mutating command | Centralizes writes but creates editor flush, reload, stale-buffer and undo problems for a single-line edit. | Reconsider for true multi-note work. |
| **Bob computes the line, Obsidian applies it** | Adds a small versioned protocol and a desktop dependency. The existing editor remains the owner of unsaved text and Undo. | **Best fit.** |

### A small read-only boundary

I propose a new **`bob task-tags -i - -f json`** interface. Keep this top-level per `cli_rules.md`. `bob task` is for vault-wide task rewriters. Capture identity when the card resolves its owner. Invalidate it on intervening editor revisions. One request accepts the selected note’s vault-relative path, exact current contents over stdin, zero-based owner line and expected raw line/ID. Accept only a single target. Bound input, avoid logging note contents, reject mismatches, and do no vault traversal or file writes. Supplying the note lets Bob use project metadata, fence context and the actual editor buffer. It also allows an ID-less row to be edited without a search.

- **Inspect at `g`.** Return `schema_version: 1`, a fingerprint of effective policy and catalog, validated entries including `listed`, canonical spelling, group, description, hue and hints, current occurrences with their original spellings, availability by action, warnings and ownership facts. Use `config::load_task_tags_config`, `TaskTagCatalog`, the existing families and the resolver’s ranking data. Keep missing/null defaults, invalid-entry diagnostics and explicit empty lists distinct. Surface config read/parse failures explicitly. A missing executable is never evidence of default settings. In the loading state, keep Back available and disable edits. Never replay early activation keys.
- **Interact locally.** Navigation owns focus, filtering and a draft keyed by canonical name. Render effects from returned data. Keep untouched entries absent from the change request. A swap from `#on` to `#off` plus hide could send `{"remove":["on"],"add":["off","hide"]}` with the snapshot and fingerprint. No filesystem reads, child processes or re-planning priority rolls per keystroke.
- **Plan on Apply.** Re-read configuration, validate the fingerprint, target, exact names, touched groups, occurrence ownership and permission again. Use `agent_tags::refuse_added_for_agent` on before/after text. Compare the actual semantic delta against what was previewed, including implicit removals. Return an unchanged result, a typed refusal or one exact replacement line. A changed policy or different result requires a fresh review. Never silently retry. Returning a whole line avoids mixing Rust UTF-8 offsets with JS UTF-16 indices.
- **Commit once.** Check stage generation and lock repeated submission before awaiting anything. Compare current path, view, note snapshot and target again immediately before writing. For links, revalidate the source link and destination. Reject stale, duplicated-ID, renamed, closed or conflicting buffers. Never find a replacement by similar title. One editor transaction with a mapped cursor for an open note. A closed destination gets a synchronous preimage check inside `Vault.process`, retaining exact line endings. No post-save rewrite of the daily source. Success closes and shows the delta. A remote file edit cannot promise undo from the source editor. See Obsidian’s [Editor](https://docs.obsidian.md/Plugins/Editor/Editor) and [Vault](https://docs.obsidian.md/Plugins/Vault) guides.

A temporary failure leaves the draft reviewable with Retry. Stale text says “Task changed · reopen Tags to review” and invalidates Apply. Back, close and unload revoke pending work before the commit boundary. After a write starts, report its actual outcome. Mobile, missing or incompatible providers get a visible, scoped explanation and normal access to every other card action. **Desktop-first is a cost of this recommendation.** Both plugins are mobile-capable. If mobile editing is essential for launch, resolve how to distribute a trusted catalog and planner there before promising parity.

As a feasibility check, 20 warm invocations of the simple `Probe %o:` completion on this host measured 9.9 ms median and 11.3 ms nearest-rank p95 (Python subprocess, one warm-up). This measures a different command, excludes Obsidian and says nothing about Mac cold starts. Measure stage-open and Apply separately on representative notes. Launch nothing extra on ordinary Task Card open.

### Where the implementation can go wrong

**Hash tokens inside prose.** Start from `src/native/clock_tags.rs` (`live_hash_tokens`, `is_tag_right_boundary`), `agent_tags::line_tag_spans` and `task_tag_policy::line_conflict`. Enumerate all occurrences. Require boundaries, ignore inline code and Markdown links, and keep closing punctuation. Preserve `#office`, `#agent/x`, `#hideaway`, `#hide/sub`, URL fragments and every out-of-catalog token. Never split and rejoin the line.

There is a difference between detecting a conflict and proving that a span is safe to delete. In actual completion probes, `Probe [[note|see #off here]] %o:` conflicted with Off, and `Probe [info:: see #hide later] %o:` with Hide. Code and an ordinary Markdown link label did not. Add protected ranges for wikilinks, embeds and inline fields. If a live reader sees a protected occurrence, refuse that tag or group with “Inside a link or field · edit the source” instead of deleting it or adding a second conflicting value. Likewise, existing visibility filters can match `#hide/sub` (`src/native/dataview/tasks/mod.rs`, `freshness/scan.rs`). Clearing the exact tag cannot promise a return to review.

**Tag placement.** `docs/capture.md` under Writing puts tags before the fresh stamp. A disposable `bob capture --dry-run` with `%f %o:off %o:client/qa` actually returned the first line below. The second illustrates the proposed swap and removal.

```markdown
- [*] #task Triage the wording [fresh:: 2026-12-16] [created_at:: 2026-12-16T10:00] #off #Client/QA [created::2026-12-16]
- [*] #task Triage the wording [fresh:: 2026-12-16] [created_at:: 2026-12-16T10:00] #on [created::2026-12-16]
```

Follow the tested bytes and correct that sentence when documenting this feature. Use `freshness/placement.rs`’s `trailing_run` and `tasks_suffix_start`, `docs/freshness.md` section 3, `tests/cli/capture/task_tag_config.rs` and `decisions:task-lines-carry-birth-and-close-minutes`. A tag itself can start the suffix. Insert after leading freshness/minute companions and the existing leading run of tags, before trailing Tasks fields and `^id`. Keep structural prefixes and agent links intact. Swap in place when safe. Remove only the token and at most one adjacent separator, preserving punctuation. Add genuinely new tags in marking order. Reparse and assert unchanged status, fields, IDs, non-target spans and task structure. Refuse unfamiliar layouts when equivalence cannot be proved.

**Integration points in bob-plugins.** Paths below are relative to each plugin’s `src/`.

| Surface | Implementation seam |
| --- | --- |
| Navigation Hotkeys card | `300-dependency-stage.js` resolves `taskCardSessionContext`. Reuse the card’s target, validate it and deduplicate true repeats. `310-task-card-previews.js` adds a nondeletable action. `314-task-card-key-model.js` needs the row order, shortcut, unmodified action and repeat guard. `320-task-card-header.js` and `330-task-card-view.js` present it before the Cancel divider. |
| Stage lifetime | `350-picker-task-card.js` dispatch, Back and close. Add a separate pure model and stage mixin, wire `450-picker-keydown.js`, `460-install-picker-mixins.js` and `fragments.json`. Reuse the existing close dispatch from every focus location per `decisions:q-and-ctrl-bracket-mirror-esc`. The Type mixin `352` is already 974 lines under a 1,000-line cap. Borrow its generation guard, leave its ledger relocation out. |
| Provider | In Ledger Tools, expose a capability-checked `api.taskTags` v1 following `177-plugin-project-lifecycle-api.js` and `170-plugin-lifecycle.js`. `236-plugin-stats-data.js` already has `bobSpawnJson` with stdin, timeouts and bounded output. Validate payloads and reject embedded line breaks. |
| Write and routing | Reuse the preimage and path protections from `180-editor-transactions.js`, `181a`/`181b` and `590-plugin-dependency-stage.js`. Check the whole supplied snapshot, since an identical line can replace an ID-less twin. Preserve mixed line endings by splicing the original string. Pass real changes through `455-picker-inbox-route-gate.js`’s `runInboxRoutedCommit`. Cancel restores the draft. Recheck destination policy for a move, particularly `#hide`, and disclose a saved edit if the subsequent route fails. |

**Review walk.** A generic card settlement is insufficient. In isolation I called `538-review-walk-identity.js`’s `reviewOutcomeResolves` with an ordinary changed row. Adding `#hide` without a fresh stamp returned false. A synthetic changed row already stamped today returned true even for `#on`. These isolated probes do not establish which combinations occur on live landings. Pass an explicit tags outcome through `350` and `536-plugin-review-advance.js`. Advance once only when a committed tag change demonstrably takes the captured landing out of review, typically a newly effective hide. Unrelated edits, unhide, stale data, no-op and cancellation stay. Let the existing route outcome own any route settlement. No synthetic stamp, extra `]s` or duplicate journal event. See `decisions:answering-advances-the-walk`.

## How I would validate and release it

1. **Prove the Rust contract first.** Run catalog fixtures against actual capture and the proposed inspector. Cover missing/null/empty/malformed config, case, slashes, claims including `q`, hidden reserved peers, type collisions and signer changes. Turn the 24-state model into table tests. Add malformed groups, duplicate tokens, legacy aliases, protected spans, quoted and numbered lines, Unicode, CRLF, ID-less twins and fields in unconventional order. Assert no-op byte equality and a safe second application or stale refusal.
2. **Exercise the real modal paths.** Extend `scripts/test-navigation-task-card-{model,view,theme-edit,review,settle}.cjs` with focused tag suites. Verify `g`/click/Enter equivalence, unchanged Schedule and Type, literal `q` in Find, no hidden selection on Enter, Reset, zero results, double submission, timeout, incompatible versions and late replies after Back. Test stale source and destination, config change, bind during preview, inbox cancel and one local Undo.
3. **Try it in a disposable vault.** In light and dark themes at 600 px and a narrow viewport, switch clocks, mark a personal tag, remove both, back out and repeat via a link. Before saving, ask the tester which tags will remain and whether an agent can be requested. A wrong prediction is a design failure. Check keyboard-only and screen-reader use, long descriptions, a 50-row catalog, zoom, and the last row above the footer. Keep dispatch disconnected.
4. **Deliver in dependency order.** Land the additive Bob protocol first, then the provider and navigation feature with capability checks. Update `docs/task-card.md` in bob-plugins and the capture cross-reference and JSON reference in bob-cli. Build from fragments, run the plugin build checks and relevant tests, deploy through `bob plugins sync` during implementation. There are no product changes in this research.

## Recommended solution

Ship **`Ctrl+Shift+P` → `g` → mark with Space or click → review the change → Enter** for one open task. Use Bob’s real catalog and a read-only line planner, with a single guarded Obsidian edit. Make the ordinary path fast, make a replacement visible, and name an agent request on the button that authorizes it. Start with this small surface. Revisit multi-task editing only after seeing which repeated changes actually cost time.
