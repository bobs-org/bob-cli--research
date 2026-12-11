**Agent bylines in record notes: a small, durable provenance feature**

Independent research by `research.91.cdx`, 2026-12-11. Task: `bob.md#^agent-names-in-record-notes`. This report uses the task, audited Bob memory, local source checkouts, and public documentation. No other report or researcher findings from this swarm were consulted. This is a design recommendation; it does not implement the feature or complete the vault task.

The feature is a good idea. Record notes mix personal observations with material added by agents, and a small label beside each new observation would make that distinction visible where the reader needs it. The best implementation is a generic, opt-in **agent byline on newly appended note bullets**, resolved from explicitly configured environment-variable names. Keep Bob independent of SASE, preserve existing timestamps and history, and make the Markdown itself carry the information.

I recommend this stored form:

```markdown
- *2026-12-11 10:30* — `agent: research.91.cdx` · Prefer one shared formatter.
  - Creation, preview, and update should agree.
```

It renders with a familiar italic date, a compact monospace identity, and ordinary prose:

- *2026-12-11 10:30* — `agent: research.91.cdx` · Prefer one shared formatter.
  - Creation, preview, and update should agree.

The position after the existing dash is deliberate. It preserves the exact timestamp prefix already understood by Bob's record-note writer and the Links cabinet. Putting the name inside the italic timestamp is attractive at first glance but breaks existing recognition. A tiny label should not require changing the meaning of a timestamp.

**What the task actually requests.** I read the target with `bob query`, selecting its block ID. Its three requirements are: add SASE agent names somewhere after the datetime when agents add record-note bullets; implement the feature generically without coupling Bob to SASE; consider configuring environment variables that indicate an agent is running the command. There is no separate implementation plan in the supplied request. The critique here therefore evaluates that proposal, not an unseen plan.

The environment-variable idea is sound, with one correction: Bob needs the variable's **name value**, not merely evidence that a variable exists. A boolean such as `SASE_AGENT=1` cannot identify the contributor. An explicitly configured name source can. Git provides a useful precedent for supplying identity through process environment, while keeping author and committer distinct. That distinction also cautions against treating the caller's name as proof of who originally composed pasted text. [Git environment documentation](https://git-scm.com/book/en/v2/Git-Internals-Environment-Variables)

**What the current implementation establishes.** These observations are from bob-cli commit `7c59e5dde2fb4c371d3451db3c6410ead72b6803`, bob-plugins commit `140fe104ba11a9ab6be4eaefcdb5e4b2b30df2bd`, and SASE commit `2cd570c338ad908791b1152e6acc7656731dda1a`:

| Observed behavior | Design implication |
| --- | --- |
| `records/note_stamp.rs` recognizes `*YYYY-MM-DD HH:MM* — body`, preserves canonical input verbatim, and converts valid date-colon backdates. | Extend the note decoration boundary; retain canonical preservation and backdate semantics. |
| Record creation and updates share the record planner and renderer. Capture parsing also invokes those planners, through a separate adapter from capture commit. | Carry one resolved identity through both adapters; a CLI-only patch would miss capture previews or writes. |
| Ordinary note roots receive timestamps when `dated_notes` is true. Their nested children do not. | Label the root once; avoid repeating metadata on every detail line. |
| Named-section children take a separate rendering path and deliberately remain unstamped. Tests explicitly assert this. | Handle section roots explicitly. Do not accidentally change timestamp policy while adding attribution. |
| Albums without `dated_notes` preserve note text without adding a date. | Attribution and date policy should remain separate. |
| The Links cabinet recognizes the italic timestamp followed by an em dash; it strips the date when making snippets. | Keep that prefix intact and teach snippets to omit the new byline. |
| The typed record-update envelope currently contains only `field.set` and `field.unset`. | There is no reason to extend that protocol just for this feature. Field-only updates should not consult attribution. |
| Bob's environment module supplies thread-local test overrides. | Use `native::env`, with an injectable/pure resolver; never mutate process environment in parallel unit tests. |

Source anchors for these findings are [the stamp grammar](https://github.com/bobs-org/bob-cli/blob/7c59e5dde2fb4c371d3451db3c6410ead72b6803/src/native/records/note_stamp.rs), [the renderer and its conformance tests](https://github.com/bobs-org/bob-cli/blob/7c59e5dde2fb4c371d3451db3c6410ead72b6803/src/native/records/render.rs), [the record planner](https://github.com/bobs-org/bob-cli/blob/7c59e5dde2fb4c371d3451db3c6410ead72b6803/src/native/records/plan.rs), [capture preview adaptation](https://github.com/bobs-org/bob-cli/blob/7c59e5dde2fb4c371d3451db3c6410ead72b6803/src/native/capture_record.rs), [capture write adaptation](https://github.com/bobs-org/bob-cli/blob/7c59e5dde2fb4c371d3451db3c6410ead72b6803/src/native/capture/record_note.rs), [record-update operations](https://github.com/bobs-org/bob-cli/blob/7c59e5dde2fb4c371d3451db3c6410ead72b6803/src/native/records/protocol.rs), and [environment test isolation](https://github.com/bobs-org/bob-cli/blob/7c59e5dde2fb4c371d3451db3c6410ead72b6803/src/native/env.rs).

I also ran a small read-only probe using the actual JavaScript timestamp expression from the plugin. It returned the following results; these are parser observations, not an end-to-end feature test:

| Candidate prefix | Existing Links parser finds the date? |
| --- | --- |
| `*2026-12-11 10:30* — body` | Yes |
| `*2026-12-11 10:30 · research.91.cdx* — body` | No |
| `*2026-12-11 10:30* · ` + code-formatted agent name + ` — body` | No |
| `*2026-12-11 10:30* — ` + code-formatted `agent: research.91.cdx` + ` · body` | Yes |

The relevant plugin functions are `recordLinkIndexStampDate`, `recordLinkIndexStripStampLead`, and `recordLinkIndexSnippet` in [the Record Link model](https://github.com/bobs-org/bob-plugins/blob/140fe104ba11a9ab6be4eaefcdb5e4b2b30df2bd/plugins/bob-ledger-tools/src/242ib-plugin-record-links-model.js#L313). This compatibility evidence is the main reason to choose the last spelling.

**Proposed configuration.** Add one small global block, outside individual album schemas:

```yaml
record_notes:
  agent_name_env:
    - BOB_AGENT_NAME
    - SASE_AGENT_NAME
```

This is proposed syntax, not an existing option. Bob's built-in default should be `[BOB_AGENT_NAME]`. Bryan's configuration adds `SASE_AGENT_NAME` as shown. The configured list replaces the default; an explicit empty list disables automatic bylines. No provider-specific variable belongs in Bob's built-in defaults, and no SASE library, process lookup, CLI invocation, or artifact resolver belongs in the implementation. `BOB_AGENT_NAME` is a generic integration point for other runners and an explicit one-command override when listed first.

Read sources in configured order. The first nonblank value wins. Missing or blank sources are normal and produce no label. With two valid nonblank sources, precedence is intentional and deterministic, not an ambiguity error. A malformed nonblank value in the selected source should refuse an affected new-note operation before any write; do not silently fall through to another identity. Diagnostics name the variable and validation rule without echoing its value. Invalid configuration should similarly produce a targeted diagnostic on applicable note operations, without making unrelated Bob commands depend on this feature.

Accept valid environment-variable identifiers, for example `[A-Za-z_][A-Za-z0-9_]*`; validate configuration names before lookup. Resolve a bounded list, deduplicating repeated names while preserving order. A proposed limit of 16 sources is ample and should be documented as a product choice. Never enumerate the environment, interpolate a shell expression, execute a command, or read values from unrelated variables. Configuring a source means its value is intended to appear in the vault.

For values, preserve case and punctuation; trim surrounding spaces, but reject line breaks, control characters, invalid UTF-8, and bidi override/isolate controls. Allow internal spaces and ordinary Unicode. Set an explicit maximum, proposed as 128 Unicode scalar values, and reject overlength values instead of silently truncating or hashing them. These limits are recommendations, not constraints discovered in existing code. They keep labels legible and serialization predictable without imposing SASE's naming grammar on another runner.

An example invocation after configuration would be:

```sh
BOB_AGENT_NAME=reviewer.alpha bob records update restaurant ninja_sushi \
  --note 'Check the opening hours before visiting.'
```

No additional flag or capture sigil is necessary in the first release. A caller can use an empty configured list to disable the feature, or run a command with all configured name variables unset to omit automatic attribution. Do not teach an empty first variable to silently cancel later configured sources; that would conflict with normal fallback behavior.

**SASE integration is feasible, but the label has limits.** This research process exports `SASE_AGENT_NAME=research.91.cdx`, and SASE's launch identity code explicitly sets that variable. That makes Bryan's proposed integration work without a SASE change. However, SASE also documents in-process session transitions where the exported name can remain the session base, and monitored commands deliberately lose `SASE_AGENT*` identity. Bob should store the exact supplied label and promise neither a globally unique identity nor an exact concrete-turn identity. If those guarantees become important, the launching tool should export the desired label through `BOB_AGENT_NAME`; Bob should not reconstruct it from SASE metadata. [SASE identity export](https://github.com/sase-org/sase/blob/2cd570c338ad908791b1152e6acc7656731dda1a/src/sase/axe/run_agent_directive_identity.py#L316), [session transition caveat](https://github.com/sase-org/sase/blob/2cd570c338ad908791b1152e6acc7656731dda1a/src/sase/axe/run_agent_exec_staged_settlement.py#L23), [monitor environment contract](https://github.com/sase-org/sase/blob/2cd570c338ad908791b1152e6acc7656731dda1a/docs/reference/automation/monitors.md#L449)

The label means “this contribution was filed under this agent identity.” It is neither an authenticated identity nor a claim that the agent originally authored every word. An unlabeled note means no attribution was recorded; it does not prove a human wrote it. Direct file edits bypass Bob, and subprocess/SSH boundaries can drop or inherit identity. Do not expand this small feature into policing every vault writer.

**Required behavior, including the ambiguous cases.** Apply attribution to newly created logical root note bullets through `bob records new`, `bob records update --note`, and record capture create/update, including text on an update's parent line. Use the same decision for previews and commit. The body stored in the note is authoritative; the display must not reconstruct attribution from the current process environment.

| Input or operation | Recommended result |
| --- | --- |
| Fresh ordinary bullet, dated album, identity available | Existing italic timestamp and dash, then the agent byline, then the body. |
| Fresh ordinary bullet, no identity | Today's exact output. |
| Fresh bullet in an undated album | Agent byline before body; do not invent a date. |
| Fresh root bullet under a named H2 | Agent byline before body; preserve today's unstamped section behavior. |
| Nested detail under an ordinary root | No repeated automatic byline; the parent supplies its context. |
| Valid date-colon backdate on a dated ordinary bullet | Preserve the chosen date/time, including `00:00` for date-only input; add the current agent byline. |
| Already canonical timestamped note, with or without an agent byline | Preserve verbatim. Do not claim a copied historical contribution for the current caller. |
| Already canonical undated agent byline | Preserve its identity; in a dated ordinary location, add only the usual current date prefix if one is needed. |
| Existing note body during an update, tidy, or album sync | Never backfill, replace, or infer agent names. |
| Field-only update, title, YAML property, heading, walk line, generated index | No attribution. |
| Hidden root note carrying `#hide` | Add a byline normally; keep the tag and hidden-subtree behavior intact. |
| A later item in a capture batch fails | Existing all-or-nothing behavior: nothing is installed. |

For example, an agent contribution to a named section should look like this:

```markdown
## Tradeoffs

- `agent: research.91.cdx` · Keep the source label independent of timestamp policy.
```

Preserving canonical timestamped input is a deliberate exception to “every agent insertion gets the current name.” Bob already treats that form as a completed note, and users may paste it to preserve an observation. Reattributing it would manufacture provenance. A fresh observation should be entered as fresh text; a backdated fresh observation can use the existing date-colon form. Do not try to detect copied prose with heuristics.

Recognize an existing byline only in its reserved lead position, with exact `agent: ` code-span contents, the ` · ` separator, and a nonblank body. Code elsewhere in a sentence is ordinary content. Formatting the same note twice must not duplicate the label. This is formatting idempotence, not append-request deduplication: submitting the same append command twice can still create two bullets, just as today.

**Make the design quiet and readable.** Keep the date italic, the identity monospace, and the observation in the body typeface. The literal word `agent:` makes the label understandable without a tooltip. Use the full name; `cdx` alone loses the useful task/run context. Avoid provider logos, avatars, status dots, model names, per-agent colors, and an extra metadata line. Those add visual weight without helping this task.

Ordinary inline code already gives a portable visual distinction in Markdown, Obsidian, and exports. If the theme makes it too strong, style only a positively recognized byline span; do not globally restyle every code span in record notes. Preserve raw text in Source mode and when editing in Live Preview. Keep the label selectable and noninteractive: do not make a badge look clickable when no generic destination exists. Allow wrapping in narrow panes and long names rather than clipping identity or requiring hover.

A cosmetic enhancement must preserve readable contrast. For normal-sized text, use at least 4.5:1 contrast against its actual background; “muted” must not mean faint. This is a design acceptance criterion, not a claim that existing Bob themes have been audited. [W3C contrast guidance](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html)

Store the byline as a safely serialized code span, not raw HTML or a Dataview field. A code span can contain literal Markdown punctuation, but embedded backticks require choosing a delimiter longer than every backtick run in the content, with padding when needed. Backslash-escaping a backtick inside code is not a correct substitute. Use one encoder/parser pair and fixture vectors for these cases. [CommonMark code-span grammar](https://spec.commonmark.org/0.31.2/#code-spans)

The Links cabinet should keep showing the observation as its snippet, omitting both timestamp and agent byline. Extend its lead-stripping helper narrowly; keep date extraction unchanged. Persist the complete byline in record bodies, album tracks, and printed editions. A quoted observation remains interpretable outside Obsidian. Verify the actual export path before shipping; plain Markdown compatibility alone is not evidence that every PDF layout handles long names well.

**Changes I recommend making to the requirements.** These are explicit refinements, rather than assumptions hidden in the implementation:

- Replace “detect that an agent is running” with “resolve an explicitly supplied agent display name from configured sources.” This keeps identity semantics useful and generic.
- Include newly appended root bullets in undated albums and named sections, even when there is no datetime. Preserve the existing date policy. Otherwise an agent becomes invisible simply by choosing a different section.
- Exempt already canonical timestamped notes from current-caller attribution. Preserve historical provenance and Bob's copy-preservation behavior.
- Define the name as a filing attribution, not proof of original authorship or an authenticated SASE reference.
- Require native Markdown readability, clean Links snippets, and correct preview/write behavior as part of the feature. A chip-only implementation would be incomplete.
- Exclude retroactive migration, frontmatter ownership, task logs, new search/filter UIs, hyperlinks, and a provider registry from this scope. Each needs a separate demonstrated use case.

**Alternatives and their costs.** A dedicated `BOB_AGENT_NAME` alone is the smallest possible contract, but requires SASE or a wrapper to translate its existing variable before Bryan benefits. A configurable list plus that generic default provides the same clean boundary without requiring runner changes. Hardcoding `SASE_AGENT_NAME` into Bob is easy but violates the task's strongest constraint. Automatically sniffing any `*_AGENT*` variable is unreliable and could choose unrelated data. A command that calls SASE for a canonical name adds startup work, availability dependencies, and framework semantics.

Storing one `agent` property in frontmatter is the wrong granularity: different bullets can have different contributors. Dataview-style `[agent:: name]` fields are machine-readable but introduce field semantics and visual noise without a current query requirement. HTML comments or a separate provenance database hide the answer from normal reading and complicate synchronization. Git blame is valuable forensic context but does not put attribution beside the note, and commit identity can describe the committer rather than the source. None is a better first implementation for this task.

A richer `author/actor/session/run/provider` schema could become appropriate later. There is no evidence here that its cost is justified now. Likewise, a SASE deep link could be useful, but should follow a generic link contract only when someone actually needs it. Do not invent a resolver merely to make the byline interactive.

**Implementation should remain small, with the tricky behavior made explicit.** Suggested sequence:

1. Add the global configuration parser and a resolver returning `Option<AgentName>` plus typed diagnostics. Resolve lazily once per applicable invocation, through Bob's environment abstraction, and pass the result as immutable input. Keep the formatter free of environment and filesystem access.
2. Add identity to the create/update planner inputs and renderer inputs. Thread it through the CLI, `capture_record.rs` preview adapter, and `capture/record_note.rs` write adapter. A single capture batch should reuse one resolution. Existing render methods remain responsible for deciding whether a timestamp belongs on a particular note.
3. Introduce a shared note-byline formatter/parser. Preserve canonical timestamped input first, then add a byline to fresh text, then apply the existing timestamp logic where enabled. For an already attributed undated input, preserve its label while applying only the timestamp required by the destination. Test those ordering rules explicitly.
4. Route named-section root bullets through the same byline helper in both creation and append paths. The current representation stores section children as flattened strings and may embed nested clipboard lines; modify the first rendered root line, never prefix every physical line or stamp the H2. Ordinary nested children remain untouched.
5. Update the plugin's snippet stripping and add common fixture vectors. The existing date reader can remain unchanged. Ship reader support before, or together with, the writer; an older plugin should still show dates, though its snippets may include the label until updated.
6. Document the config, preservation exception, and representative output, then enable Bryan's SASE source in the managed configuration. Make that configuration change in the chezmoi source repo, opened through `sase repo open`, rather than editing a deployed copy. Install plugin changes through the existing `bob plugins sync` workflow.

No capture token is added and no record field is added. Existing Markdown/body preview fields can carry the result without a new JSON envelope version. Verify that each consumer actually uses those fields before declaring no client change necessary. In particular, a custom Mac preview renderer might need a presentation change; that repository was not inspected in this research. Mac Capture must continue to render Bob's output rather than resolve identity or write bylines itself.

Attribution lookup is bounded environment/config work, not a vault scan or external process. Do not place it in a keystroke loop or resolve it separately for every bullet. Distinct preview and commit invocations naturally have distinct clocks and environments: promise identical bytes for identical resolved inputs, and resolve fresh at commit. Test exact equivalence with `BOB_NOW` fixed, as existing CLI fixtures already do. Never promise clock-independent equality across a minute boundary.

**Verification that would justify shipping.** The important tests are behavioral boundaries, not a large matrix of superficial snapshots:

| Test group | Evidence required |
| --- | --- |
| Identity resolution | Generic source, configured SASE source, first-source precedence, absent/blank values, disabled list, invalid configuration/value; source values are not echoed in errors. |
| Write surfaces | CLI create/update, capture create/update, update parent text, multiple items, named sections, undated records, clipboard-expanded content. |
| Preservation | Existing bytes unchanged; canonical legacy and attributed notes copied without reassignment; valid backdates retained; repeated formatting adds no duplicate byline. |
| Safety and atomicity | Delimiter-sensitive and Unicode names remain literal; injected newlines/controls refuse before writes; later-item and stale-preimage failures leave all files unchanged. |
| Rendering and projections | Links dates survive; snippets start with the observation; `#hide` behavior survives; Reading, Live Preview, Source, tracks, and PDF remain legible with a long name. |
| Isolation | Human command after an agent command has no stale identity; parallel test contexts do not leak values; field-only edits do not trigger attribution behavior. |

Extend existing record/capture CLI tests, pure formatter tests, and the plugin's Record Link tests. Unit tests should use `TestEnvGuard`; subprocess tests should set/clear their own environment explicitly. Include one real dry-run/write comparison in a disposable vault with fixed time, and one visual review in light and dark themes at a narrow width. If Mac code changes, use the project's exact-SHA macOS CI gate. Do not run a broad live-vault migration to validate this feature.

**Governing decisions and research limits.** I read the decisions roster and the relevant record section/link and timestamp decisions through audited memory reads. `decisions:record-section-bullets-select-record-h2s` governs section resolution; the new label must not change selectors or the special `#hide` root. `decisions:record-plus-names-a-sibling` governs link expansion and its preview/write agreement; attribution should decorate resolved note text without interpreting the identity as a capture token. `decisions:task-log-entries-are-stamped-at-write` provides the shared minute-stamp convention, but its scope is task logs, so it does not authorize changing record-section date policy. The roster also identifies `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, and the daily release-train rule as constraints for any affected implementation surface.

This report inspected source and ran a small parser probe. It did not run Bob's full test suite, render a modified Obsidian UI, validate new Markdown in PDF output, inspect Bryan's managed config, or change code or vault notes. The semantics and limits proposed here still need implementation tests. The SASE environment caveat is established by the checked-out source, not by reading any peer's transcript or research output.

I recommend implementing the configurable agent byline now: **`*datetime* — ` followed by a safely encoded `agent: name` code span, then ` · observation`**. Use the same byline without a timestamp where Bob already writes undated notes. Resolve the label once from explicit environment sources, preserve canonical historical notes, and make a small matching change to Links snippets. This gives Bryan useful provenance immediately, stays independent of SASE, and adds a restrained visual cue without turning record notes into an audit interface.
