# A tag menu for Bob Capture

**Design research · `bob.md#^o-tag-directive` · cdx · 15 December 2026**

**Yes, with one safeguard.** Make `%o:` mean “put this tag on the new task.” Show the literal tag and its consequence side by side. Let a unique word prefix finish the draft immediately. **Only a complete configured name can write a tag through `%o:`.** This matters because one choice can request an agent and another changes how Bob accounts for time.

The biggest gain is discoverability. Today `#plan` assigns the PLAN task type, `#agent_plan` requests a planning agent, and `%a` requests an ordinary agent. The menu can teach the difference at the moment of choice. It costs a few keys for the common agent case. I would accept that trade, keep the fast off-clock gesture and preserve every existing raw tag.

## What the task asks for and what I would change

I read the task, its three requirements and the timestamped expansion note with a read-only `bob query` against `"bob.md"`, block `o-tag-directive`.

| Request | Design decision |
| --- | --- |
| Generalize `%o:<tag>` | Allow one directive per tag, repeatable on the same new-task line. **Scope adjustment** — “supported” means the configured capture vocabulary. Keep structural and workflow-owned tags out of it. |
| Migrate `%a` to `%o:agent` | Retire the menu row and give the old token a one-edit migration diagnostic. **Preserve bare `%o`** as the existing shortcut for `#off`. This was unspecified and protects existing drafts. |
| Configure the tags in chezmoi | Ship an explicit ordered list of five canonical choices in the existing Bob config. Personal labels can be added there without a code change. This report proposes the change. No settings were deployed. |
| Show every choice on `%o:` or `%o;` | Both open the same list while typing. **Interpretation** — semicolon is an editor shortcut. Pasted text, shell arguments and saved templates use the colon grammar. |
| Expand as soon as unique | **Refinement** — match the start of a name or a word within it. Expand only a live keystroke after Bob proves the edit safe. A short query alone cannot submit. |

## The experience

In **CAPTURE AS**, put `%o:` **Obsidian tag…** in the Task group beside `%o` **Off-clock**. Selecting the former inserts `%o:` without a space and continues into the tag list. Typing `%o` keeps Off-clock available and shows the tag choice below. Never expand `%o` on its own or open the tag list before its separator.

Here is the proposed Mac panel while entering an ordinary new task. The cursor stays on the same line throughout.

```text
  Check the export %o:▏

  OBSIDIAN TAG                                      5 choices
  #off                 Mark this task off-clock
  #on                  Override an off-clock default

  #agent               Request an agent
  #agent_plan          Request a plan
  #agent_research      Request research

  ⇥ Take first       ⌃N / ⌃P Move       Esc Dismiss
```

```text
  Check the export %o:a▏

  OBSIDIAN TAG                                      3 choices
  #agent               Request an agent
  #agent_plan          Request a plan
  #agent_research      Request research

  ⇥ Use #agent       ⌃N / ⌃P Move       Esc Dismiss
```

```text
  Check the export %o:agent_research▏

  PREVIEW
  ☐  Check the export  #agent_research
```

The last frame follows typing `r` straight after `%o:`, or continuing the second frame through `agent_r`. It illustrates the relevant part of the normal dry-run preview. A request tag records intent. Eligibility and launch happen later, so the UI should never promise “Agent started.” See the request and bind contract in `docs/agents.md:198–285`.

- **Make the result the label** by aligning the actual `#tag` in a medium-weight monospaced column with a short sentence in secondary ink. Keep a narrow gap between the clock and agent families, a single quiet selection background, and the existing teal directive tint in the editor. Use muted ink for `#off` with a readable explanation. Skip repeated percent glyphs, a second filter field and per-tag colors. This follows [Apple’s guidance on menu labels, grouping and restrained icons](https://developer.apple.com/design/human-interface-guidelines/menus).
- **Show the shortest useful input** by underlining just `p` in `#agent_plan`, `r` in `#agent_research` and `of` in `#off`. No underline when no unique completion shortens the spelling. VoiceOver should read the tag, effect, shortcut if present and any refusal. Use native dynamic colors, an outline or selection fill in increased contrast, and no movement of the editor when the list contracts.
- **Keep everything reachable** by preserving configured order within equal matches. Rank exact name, then full-name prefix, then word prefix. Open unselected. Tab takes row one, arrows or Ctrl-N/P move, and Return accepts an explicitly selected row. A disabled row consumes acceptance with its reason. With no selection, Return follows ordinary capture as typed. An empty or partial name holds the draft open. A long catalog scrolls within the available space. Never truncate the matching domain.
- **Explain failure in place** when a tag is unfinished. For `%o:ag`, show the three choices while editing. On submit, say “Finish the tag or press Tab to use #agent.” For `%o:agn`, show “No tag begins with ‘agn’. Backspace to see matches.” Keep the preview from reporting success while unresolved. Offer a literal escape such as `\%o:agn` when appropriate. With `#on` already present, leave `#off` visible with “Already on the clock with #on.” Do not jump to the next enabled row.

For a configured personal label, here is the expected stored result at a fixed minute. I verified the target bytes using today's escaped-tag form, `Review #fix \#team/sync @work^id`.

```text
Today       Review #fix \#team/sync @work^id
Proposed    Review #fix %o:team/sync @work^id
Stored      - [ ] #task Review [type:: FIX] [created_at:: 2026-12-15T10:05] #team/sync [created::2026-12-15] ^id
```

The Mac already opens directive menus unselected, exposes disabled reasons and lets Escape dismiss a menu. Preserve the existing Escape/Space restore behavior for an untouched alias opener. A restored literal `%o;` must never collapse to `%o`. See `bob-mac-capture/docs/capture-panel.md:159–204` and `Sources/CaptureCore/CaptureCompletionMenu.swift`.

## Why these five tags

I counted tags on open task lines in top-level vault notes using the query below. Of 625 `#task` occurrences, other frequent tags included `#prj_is_blocked` (78), `#prj` (47), `#hide` (47), `#ref` (37), `#gtd` (21) and `#chapter` (16). These counts overlap and measure a snapshot. They cannot tell us how often anyone uses each tag during capture. In particular, binding an agent consumes its request tag. A menu built from frequency would promote internal state and could hide exactly the action Bryan asked for.

```dataview
TABLE WITHOUT ID Tag, length(rows) AS Count
WHERE length(file.tasks) > 0 AND !contains(file.path, "/")
FLATTEN file.tasks AS t
WHERE contains(t.tags, "#task") AND contains([" ", "*", "/", "?"], t.status)
FLATTEN t.tags AS tok
GROUP BY tok AS Tag
SORT length(rows) DESC
LIMIT 42
```

Add this key **inside the existing** `capture` mapping in `chezmoi/home/dot_config/bob/config.yml:231–279`, next to `type_leads`, `type_accelerators` and `route_scopes`. Quote the clock names for YAML readers that interpret bare on/off as booleans.

```yaml
capture:
  obsidian_tags:
    - "off"
    - "on"
    - agent
    - agent_plan
    - agent_research
```

- Missing key uses the same five entries. An explicit sequence replaces the list. An empty list disables the named menu and the named directive. Bare `%o` and the raw reserved tags remain independent. The list governs this entry method only. A present but invalid section, including a null value, is a configuration error. Removing a row cannot disable an existing vault behavior.
- Accept canonical lowercase names without `#`. For v1, use letters a–z, digits, underscores and hyphens, with optional nonempty slash-separated segments, and at least one letter overall. Reject whitespace, fields, markup, empty segments, leading hashes, duplicate normalized names and nonstrings. Match typed names ASCII case-insensitively and write exactly the configured spelling. **This deliberate subset** keeps matching and offsets simple. [Obsidian accepts broader Unicode, supports nested tags and ignores case](https://obsidian.md/help/tags). Test broader support separately against Bob's tag readers before promising parity.
- A new value like `garden` or `team/sync` is a plain label. A configured task type can share a name with a plain label because the sigils disambiguate them. The config never defines a replacement string, command, authority or family. Bob derives the two special families from `clock_tags.rs` and `agent_tags.rs`. Use their constants for outputs. Deprecated spellings `offclock`, `off-clock` and `untracked` stay readable as raw tags. Offer only `off` as the canonical off-clock choice.
- Explicitly reserve the task, project, reference, chapter, checklist, review, Gmail and event controls. Start with `task`, `prj`, `prj_is_blocked`, `ref`, `chapter`, `gtd`, `pre`, `post`, `hide`, `now`, `awaiting_reply` and `unacked`. Audit the consuming predicates for prefix and nested forms. For example, the current checklist visibility check searches for `#hide` within a tag, so exclude `hide…` too. Adding support for a behavioral tag deserves an explicit policy and tests. See `docs/reference/vault-format.md`, `src/native/freshness/scan.rs:386–405` and `src/native/freshness/fresh_policy.rs:99–127`.
- Validate the section as a unit. A broken list must never shrink an ambiguous set into a unique agent request. Give a key/index-specific error, suppress automatic application and refuse the named directive until fixed. Leave unrelated capture settings and ordinary drafts usable. Revalidate the full name on submission if config changed after preview.

## How to expand quickly without guessing

I tested the five names with two matching rules in a small independent string experiment. For each name I enumerated its nonempty prefixes, then repeated with prefixes of its words too. A match counts once per distinct name. This produces the following earliest unique inputs after `%o:`.

| Output | Full-name prefixes only | Add word prefixes | What the user does |
| --- | --- | --- | --- |
| `#off` | `of` | `of` | Type `of` to finish, or keep using bare `%o` |
| `#on` | `on` | `on` | The typed name is already complete |
| `#agent` | None | None | Type `a` and Tab, or spell `agent` |
| `#agent_plan` | `agent_p` | `p` | One letter instead of seven |
| `#agent_research` | `agent_r` | `r` | One letter instead of seven |

The direct request now costs five keys (`%o:a` plus Tab) versus two for `%a`, counting characters and Tab, excluding modifiers. Someone who lives on that shortcut has a real reason to dislike the migration. The existing trailing `#agent` remains valid. I would resist granting `a` to that row automatically. It would complete the parent while someone is still typing either longer name.

**Matching rule** — Split words at `_`, `-` and `/`. Count a full-name prefix or a word prefix across the entire configured list, including disabled entries. Empty input, substrings, fuzzy scores, visible row count and ordering confer no authority. If `personal`, `reading`, `garden` and `work/repair` are added, my experiment changes the two agent shortcuts to `pl` and `res`. At `r` the list must show all three matches. If a plain `plan` is added, the exact `%o:plan` is valid as that plain tag, and `p` no longer expands. `#plan` still sets the type.

1. Bob proposes a replacement only at token end on an eligible unescaped edge. Require one distinct matching name, a visible enabled row and a real text change. Reparse the edited item with the same configuration. Check the same owning line, route, mode, task text, other markers and no new diagnostics, and prove the tag is present exactly once. Permit the specific pending-name error to clear. Never treat an incomplete title as a complete task.
2. Return the ordinary candidate's whole-token replacement, caret and `auto_apply` with index, `peel` and `overtype`. For `Review %o:r` the UTF-8 replacement range is `[7,11)`, text `%o:agent_research`, resulting caret 24, peel `%o:` with caret 10, overtype `esearch`. Preserve adjacent text. Keep the caret at the end of the completed token until Space. This makes it safe to absorb a continued spelling without eating the first letter of a following title. Space ends absorption.
3. The Mac applies one undoable edit only on a live, single-character insertion with matching process, generation, draft, and collapsed caret. Skip paste, selection replacement, marked text, template editing, deletion, restore, rewrite and undo. A pending Return waits for the response. If the alias request is still in flight, queue subsequent input against that edit or preserve the literal draft and show a repair. Never drop the following letter. Reuse the lead-free 350 ms grace for Return variants and Tab consumption. Expansion never submits. Backspace peels the last typed character and reopens the menu, ⌘Z restores the exact query. Neither re-expands.
4. Submission always resolves an exact canonical name. `%o:agent` can submit even though it prefixes two other entries. `%o:r` in stdin, a stale reply, a pasted draft or an unapplied completion cannot mean research. For empty input, show choices immediately even if the catalog has just one name.

This extends the project’s existing word-boundary matching precedent, `decisions:route-scopes-expand-unique-word-boundary-matches`, with slash boundaries for nested tags. Keep the safety rules from `decisions:capture-expands-unique-type-prefixes`. Type leads and one-letter type overrides stay confined to their existing contexts.

## What the current implementation actually does

I inspected bob-cli `c1cbd7b82`, bob-mac-capture `41d71db89`, chezmoi `28fb931d8` and bob-plugins `1b03da715`. The installed binary identified itself as `0.9.1+17.g2a10fd6`, grammar 49. The grammar, completion, tag policy and capture splice files relevant to these probes have no diff from that revision to the inspected CLI head. I used `capture-parse`, `capture-complete`, `capture-rewrite` and `capture --dry-run --no-clip` with temporary fixture notes, FIX/PLAN/READ types and the configured agent identity checks. The following are observations, separate from the proposed behavior.

| Probe | Observed result | Consequence |
| --- | --- | --- |
| `Review %o:agent`, `Review %o:`, `Review %o;` | `off_clock` span, `unknown_directive`, suggested fix `%o`. Completion already owns the full range. `%o;` has no rewrite today. | Split on the separator **before** the broad `%o` suffix handler. A tag error must never suggest off-clock. |
| `Review #fix #garden` vs `Review #fix \#garden` | Two type markers fail. Escaping the second yields `[type:: FIX]` and a real `#garden` tag. | Appending a raw tag to a draft and reparsing it as input is unsafe. Append to the resolved task body. |
| `Review %o` and `Review #off` | Same task line, including placement of `[created_at:: …]` before `#off`. | Reuse the existing writer and compare full bytes. |
| `Review #on %o` vs `Review %o #on` | First conflicts. Second would store literal `%o` followed by `#on`. `Review %o:agent #off` likewise leaves the directive in prose. | Handle mixed tag order explicitly. |
| `Review \#preview %f` and `Review \#hideaway %f` | The first hits the PRE/POST refusal, the second the hidden-task refusal. | Run freshness eligibility on the proposed final body. Current substring checks also catch longer words. |
| `Review %a` under the agent identity | Completion offers an enabled row. Dry run returns `agent_request_refused`. | Improve feedback by disabling all three request choices early. Keep the final writer check. |
| `Review %o:agent today`, escaped `\%o:agent` and inline code | Prose survives. | Keep literal text, code and link protections. |

### Mixed-order adjustment

A reserved raw tag stays in task text and can interrupt the run of edge markers. See `directive.rs:308–364`, `dependencies.rs:527` and `type_marker.rs:195` in `src/native/capture_language/`. If a tag directive would turn into prose solely because raw reserved tags intervene between it and the edge, refuse with a ranged correction. For example, “Put the tag directive last — `Review #off %o:agent`.” For opposite clocks, teach “Keep one clock tag.” Cover the mirrored leading case too. Limit this guard to the tag-directive run, including legacy forms. Changing the shared transparency predicate could activate unrelated directives, and silently accepting the formerly literal example could create a request. Ordinary words on both sides, escaped directives and code remain prose.

## Implementation boundary

Use one pure resolver shared by parse, completion, dry run and commit. The Rust paths below are relative to `bob-cli/src/native/`.

| Area | Change |
| --- | --- |
| `config/capture.rs`, `capture_language/model.rs` | Load the validated ordered catalog once per request. Pass it to the strict and editor paths, including completion probes and template expansion, alongside existing route-scope options. Keep I/O outside the lexer. |
| `capture_language/directive.rs`, `line.rs`, `item.rs`, `editor_parse.rs` | Recognize `%o:` as its own incomplete or named occurrence before `classify_offclock`. Preserve offsets and raw spelling. Carry ordered tag intents with spans through `TerminalMarkers` and `ParsedCaptureText`. Lower bare `%o` to the same off intent. Replace per-kind duplicate booleans in `SeenMarkers` with one family/name check. Audit `clip_placement.rs`, `drawer_bullet.rs` and early-return handlers for the old flags. |
| `capture_shape.rs`, `offclock_policy.rs`, `agent_request_policy.rs` | Use the existing `NewTask` classification before appending any directive-generated tags. A tag alone cannot supply task text or transform an existing-task selector into a new task. Collect line-local raw tags using the existing clock and request readers plus a boundary-aware plain-tag reader that skips code and Markdown links. |
| `capture/plan.rs:3399–3503`, `capture/mod.rs:522–536` | Replace the two separate suffix splices with one validated projection. Evaluate body-dependent freshness checks against that projection in completion and planning. Let the existing field, ID, timestamp, ledger and batch writers finish. Retain the final before/after `agent_tags::refuse_added_for_agent` check for dry run and actual writes. |
| `capture_language/rewrite.rs:828–885`, `alias_tip.rs` | Extend the semicolon-to-colon probe only where the substituted token is exactly an eligible `%o:` opener, at its end. Give it its own alias ID and Mac lesson. Test rapid `%o;r`, Undo, double tap and timeout. Preserve `@route;`, lone `;`, spaced `;`, project Move and protected ranges. Pasted `%o;agent` at an edge teaches `%o:agent` without automatic application. |
| `capture_language/completion.rs:148–177`, `capture_complete/{directives,engine,model,auto_apply,shell}.rs` | Keep `context: "directive"`, the existing full-token range and `query` (e.g. `o:r`). Add optional `tag_menu` metadata with the name query, title and help, plus per-row `accelerator`. Use existing token, name, summary, disabled reason and replacement fields. Add a dedicated expansion branch alongside scoped routes, independent of the configured-type gate. The opener has a continuation, final rows have none. Reuse shell completion’s enabled-row filter and no-space continuation. |

### Writer invariants

- One new ordinary task per owning physical line. Allow explicit IDs, task-bearing Pomodoro forms and independent list items. Refuse existing-task edits, projects, transfers, notes, drawer children, requirements, references, records and session commands. Validate template output row by row. Failure anywhere leaves the entire batch unwritten.
- Allow at most one explicit clock and one request mode, plus distinct plain tags. Reject duplicate names regardless of case. Check conflicts with already-authored live tags, including deprecated off spellings. Reject `%o %o:off`, `#on %o:off`, `#agent %o:agent_plan` and `%o:agent %o:agent_research`. Raw-only historical behavior stays intact. Bob reports the first request mode and bind consumes the family, so a last-one-wins policy would lose information (`agents/requests.rs:883`, `docs/agents.md:214`).
- Preserve existing body bytes. Append the generated clock first, the request second, then personal tags in the order typed. This preserves `#off #agent` order for the old pair. With a frozen clock, `Review #fix %o:off %o:agent @work^id` must produce the same line as the existing human-authored `Review #fix #off #agent @work^id`. No tag becomes a type field. No inherited clock default is copied onto the task. A session with both on-clock and off-clock tasks still counts as worked.
- Reuse `agent_signature::resolve_agent_for_request` and `agent_present` for request eligibility, including malformed signer names. Use `agent_request_refused` consistently. Config cannot turn an agent tag into a plain tag. Existing requests may still be consumed or edited around. No new dispatcher or Obsidian plugin is needed. For example, `bob-plugins/plugins/bob-ledger-tools/src/035-meet-event-run.js:244–246` already knows the clock spellings.

### Mac changes

In `bob-mac-capture/Sources/CaptureCore`, decode optional menu metadata in `CaptureModels.swift`, add a feature check in `CaptureGrammarGate.swift` and admit only Bob-marked tag menus to `CaptureTypeExpansion.swift`, including suffix absorption. In `Sources/BobMacCapture/CapturePanelModel.swift`, update completion triggers, the prior-response debounce check, and the pending Return path. The span allowlist near line 28179 currently includes `off_clock` and `directive` but lacks `agent_request`. Use a generic `directive` span for the new spelling with optional tag information and a `directive` need for incomplete input so older clients can still ask for candidates. The Mac must never split `o:r` itself. Add the compact rendering in `CompletionRowContent.swift` and `CapturePanelView.swift`. The existing eager directive stack assumes at most nine rows (line 4273) and estimates 60 pt per row. Give this configurable list its own bounded, scrollable layout and first-frame estimate. Test 5, 20 and 100 entries with long names.

## Migration and proof before release

1. **Land the CLI contract first.** Use the next free capture grammar revision (50 at this checkout), JSON schema 1 with additive fields. Remove `%a` from suggestions. An unescaped old edge token must refuse with a proposed `retired_agent_marker` diagnostic and explicit `DiagnosticRewrite` to `%o:agent` when configured. If disabled, explain the missing setting. Never convert lookalikes such as `%agent` into a request automatically. Keep malformed `%off`, `%on`, `%ox` and uppercase directive behavior separate. Mark retirement as a breaking `feat(capture)!` on the release train. This follows Bob’s prior task-marker migration. The old directive entered this checkout on 14 December (`8e9839b5f`). The local read-only template list had one entry and no standalone `%a`. Other hosts, stashes and private scripts remain unknown. Offer repair on use and leave vault history untouched.
2. **Test shared fixtures across all surfaces.** Extend `tests/cli/capture/{agent_tags,offclock,complete_directives}.rs`. Add UTF-8 offsets after emoji, CRLF list items, nested tags, raw and escaped markers, malformed config, aliases, multiple tags, clock inheritance, signing, missing title, existing-task shortcuts, mixed order, template rollback and clip placement. Freeze the minute and compare dry-run text, complete task line, actual fixture file and request mode. Assert zero changes on every failure. Use exact old-versus-new paired examples including `%a %o`. Ensure the fixture checks the retirement error separately from the expected human output.
3. **Measure and ship the Mac affordance.** Old Mac with new Bob should get ordinary selectable directive rows through existing fields. New Mac with old Bob must gate tag-specific features and retain the draft. Grammar 49 can propose the wrong `%o` fix, so update Bob on all hosts before advertising the shortcut. Verify the mixed-version cases, slow and stale responses, rapid typing through the alias, caret movement, IME, paste, Tab, Backspace, ⌘Z and immediate Return variants. Run portable checks, compile and test on macOS, gate before landing and watch exact-SHA macOS CI. Check light/dark, VoiceOver and narrow panels. Update the CLI syntax, compatibility and help references plus Mac keyboard and panel docs.
4. **Keep keystrokes cheap.** In 40 interleaved warm subprocess measurements after four warmups on this Linux host, the current fixture's p95 was 8.2 ms for `Review %`, 6.5 ms for `Review %o`, 6.4 ms for the rejected `Review %o:` and 10.0 ms for dry-running `Review %o`. These are baseline process timings, including Python spawn and JSON decode. The proposed feature and Mac paint times are unmeasured. Parse the owning item once, derive row eligibility from shared facts and prove at most the one proposed edit with a reparse. No vault enumeration or per-row subprocess. Repeat before/after on the warm real Mac vault with `docs/develop/capture-performance.md:63–85`. Use the analogous type-menu p95 target of 50 ms to paint and 150 ms for settled preview. Test that growth in vault size adds no tag-specific reads.
5. **Apply the chezmoi list last.** Confirm each host reports the new grammar, then install the explicit five-name list. Verify `%o;` and `%o:` produce the same menu, `a` stays open, `r` expands, and `#plan` alongside `%o:agent_plan` yields both independent meanings. A human can verify the last case in preview without dispatching anything.

The key project constraints are `decisions:capture-sigils-say-where-what-how`, `decisions:capture-task-directives-are-line-owned`, `decisions:capture-percent-o-writes-off`, `decisions:capture-reserves-clock-tags`, `decisions:off-clock-follows-tag-then-note-default`, `decisions:fresh-confirms-at-birth`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets` and `decisions:bob-cli-releases-ride-a-daily-train`. Record the added expansion context and the narrow mixed-order refusal when the design is accepted.

## Recommended solution

Ship **one configurable `%o:` menu** with the five names above. Keep bare `%o`, teach the `%a` migration, and let typed `%o;` open the same list. Use word-prefix expansion for speed, actual tag spelling for confirmation and exact-name validation for every write. The decisive interaction is **`%o:a` waits, `%o:a` + Tab chooses the ordinary agent, and `%o:r` visibly becomes `%o:agent_research`**. Nothing launches on selection.

I would decline vault-wide discovery, a new meaning for free `#`, and one shortcut per tag. Discovery favors managed state, changing `#` makes existing drafts depend on config, and separate shortcuts keep spending letters without teaching the available choices. A short menu with clear consequences solves the original problem and leaves room for personal tags.
