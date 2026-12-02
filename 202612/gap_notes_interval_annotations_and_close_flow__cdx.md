# Gap notes: context on the day’s bare thread

Researcher: **cdx** · 2026-12-02 · Independent design research

**Recommendation:** Add optional, reusable annotations to elapsed gap intervals, stored as ordinary Markdown under a lazily created daily `## Gaps` section. Keep all time accounting ledger-derived. Use Bob’s existing recall interaction, expose notes through gap detail and subtle markers on every gap surface, and preserve the original annotated interval when the ledger changes.

This is a good feature if it answers “what was happening here?” without becoming another obligation to explain the day. The difficult parts are the timing of the prompt, the identity of something that is currently computed rather than stored, and coverage of the independent close paths. Those deserve more design attention than the text field.

This report is a design recommendation, not an implementation or approved SASE plan. I independently inspected the three product repositories and the governing memory; I did not consult another swarm researcher’s report, findings, or transcript. Repository observations below are tied to the revisions in the evidence section. External sources are limited to primary documentation for links and accessible interactions. No usability study or new runtime validation was performed.

## What Bob already does, and why it matters

**A gap is absence of recorded sessions inside a computed span.** Both Worked and Off-clock sessions occupy that span. Intervals are half-open, overlap counts once, and credit fields do not determine interval geometry. A running session occupies time through now, even after its planned end. The tail after the last ended session is an **open gap**, displayed separately and excluded from settled Gap Time until another session brackets it. If the day ends first, that tail never becomes settled Gap Time. [C1, C2]

This is binding product policy in `decisions:gap-time-is-read-from-the-ledger`. Notes must not accidentally turn a gap into an Off-Clock Pomodoro, create tracked minutes, extend the day’s envelope, or change coverage. “Lunch with Sam” can be a gap note when Bryan wants context without recording a session. An off-clock session remains the right choice when Bryan wants the time recorded and attributed.

**Closing does not have one obvious relationship to gaps.** The Rust close planner normally keeps the planned end if there are fewer than five minutes remaining; an overdue close retains the old end. An early close removes remaining time in five-minute units. A sized close can deliberately end well before the current wall clock. [C3]

For example, a running `0900-0925` row seen at 09:50 occupies 09:00–09:50 in the live reporting geometry. Closing it with its planned end exposes a 09:25–09:50 open gap. That is an excellent moment to ask for context, although it has not added 25 minutes to **settled** Gap Time. Conversely, closing at 09:25 creates no positive elapsed gap to annotate. Asking then would solicit an account of the future.

A break before a newly started session is already a settled gap while that session runs. A close-only trigger will therefore never discover every gap. This is why later annotation from a gap list is essential, not an optional follow-up feature.

**The infrastructure is unusually favorable.**

- `day_span` already supplies authoritative geometry, summaries, fill hints and shared evidence to agenda, Stats and periods. Its `GapInfo` has start/end, rank, optional display ordinal, and fill token, but no durable identity. [C2, C4]
- Clock-pinned fills such as `x=~0925` avoid unstable gap numbering. They resolve fresh at execution time, but identify a fill action, not a durable note identity. `~n`, rank and line number are unsuitable note keys. [C1, M2]
- Bob already derives reusable human phrases from Markdown and offers a mature **USED BEFORE** interaction. It normalizes Unicode and whitespace, matches exact/prefix/word-prefix/substring, pins the newest match, then ranks by decayed frequency with a seven-day half-life. It preserves the draft and never silently selects a phrase. [C5]
- Gap displays already exist in the Obsidian Day Strip, week When ribbons, Stats details, terminal agenda, period evidence, Mac idle ribbon and compact idle tokens. There are separate `top_gaps` summaries, so adding fields only to ribbon segments would leave holes. [C1, C4, P1, P3, A1]
- **Obsidian has its own close implementation.** `task-status-cycler` prepares and applies Pomodoro completion through editor operations and linked-task effects. Extending only the Rust capture planner misses this path. Mac Capture, by contrast, presents Bob’s subprocess contracts and must remain a thin client. [P2, A2, M3]

Some phase-oriented prose/comments still say surfaces will arrive later; the inspected renderer and model files demonstrate that the principal surfaces are present. The implementation inventory should follow actual code and tests rather than treating those historical phase comments as a rollout checklist.

## Critique and explicit requirement adjustments

The idea is good. It fills a real explanatory gap between “time recorded” and “I remember why the ledger looks like this.” It also keeps lightweight recollection available without forcing a task, a theme, or an off-clock session.

The risk is turning every close into paperwork. A compulsory explanation, a red marker for missing notes, an “explained time” score, or automatic inferred labels would change a neutral timeline into a judgment mechanism. I recommend none of those. Blank is a complete answer.

| Original direction | Recommended interpretation or adjustment | Reason |
| --- | --- | --- |
| Prompt whenever a close adds a gap | Prompt for newly exposed **elapsed uncovered intervals**, including a positive open tail; show whether the interval is settled or still open | A late close often exposes an open tail without increasing settled Gap Time |
| No stated duration cutoff | **Proposed change:** automatically prompt at five minutes or more; allow manual notes on every positive interval | Matches existing numbered-gap granularity and avoids prompts for rounding slivers; totals still include every minute |
| Every close | **Proposed change:** interactive, explicitly initiated closes only; automation and ordinary noninteractive capture do not block | A background reconcile or script has no user to answer; expose candidates in JSON instead |
| Previous-note completion | Reuse authored gap summaries, with the existing recall behavior; no canned category list | Personal vocabulary, predictable keys and low effort |
| Daily H2 at the bottom | Accept `## Gaps`, create it only on the first nonblank note, store only annotations | A readable source without a generated duplicate gap ledger |
| Notes accessible wherever gaps appear | Mark each individual annotated gap; show aggregate note presence/count where only totals appear; provide detail navigation | A heatmap cell or status token cannot meaningfully print every note |
| Close is the entry point | Add a direct Add/Edit note path for current and past gaps in the initial release | Starting, importing and editing sessions also change gaps |
| New glossary term | Draft supplied below; accompany it with a narrow clarification to the existing “no gap rows” rule | Stored annotations are new authored data, not persisted accounting |

The five-minute threshold is a product recommendation, not a discovered rule for notes. If Bryan wants literal every-minute prompting, make it one minute; the data model and tests should support that. I would avoid a preference screen until real use shows a need.

## Interaction: an optional note at the moment it can be truthful

When an explicit close is submitted, Bob prepares the operation and determines candidate intervals from the **final staged day**. It then asks once, only if an eligible interval exists. Do not launch a dialog while the user is merely typing a capture draft.

A late-close example:

```text
Gap note                                      optional
09:25–09:50 · 25m open

[ Coffee with Sam                           ]

USED BEFORE                               Ctrl N / P
  Coffee with Sam                          3× · yesterday
  Lunch away from desk                     8× · 3 days ago
  Walk                                     5× · last week

This open interval is outside settled Gap Time for now.

                                  [ Close Pomodoro ]
```

This is a small continuation of the existing close flow, with interval and duration as the heading’s secondary line. Do not add a generic confirmation dialog before or after it. With an empty field, the primary action closes without creating an entry. With text, it saves the note with the close. A successful completion may offer a lightweight “View note” link.

**Keyboard contract:** keep the established recall model. No initial selection; Ctrl+N/P or the host’s free Up/Down keys recall a phrase into the field; typing after recall edits that text; Enter submits exactly what is visible. One Escape during recall restores the draft; the next backs out of the close’s note stage without committing. Ctrl+[ mirrors Escape. `q` types in the text field and dismisses only outside text controls, per `decisions:q-and-ctrl-bracket-mirror-esc`. Tab retains normal focus movement: do not introduce a competing completion convention. Clicking a history row fills without submitting. IME composition must not submit. [C5, M5]

If one aggregate capture operation exposes multiple disjoint intervals, show them in a single compact stage, chronologically, with independent optional fields and one final submit. Do not open a modal for each gap, or copy one answer onto unrelated intervals. A close followed by a fill in the same draft must not ask about time the completed draft already records.

For editing, a gap detail shows the note text, its original annotated range, and **Edit**, **Open in daily note**, and the existing **Fill gap** action. An unannotated gap offers **Add note**. Keep “Fill gap” distinct: it changes the ledger; adding a note does not.

### Candidate calculation

At one explicit gesture timestamp `T`, calculate before and final-staged-after day spans with the same policy. Let `U` be the union of settled gaps and a positive elapsed open gap, clipped at `T`. Candidate newly exposed time is `U_after − U_before`. Group adjacent resulting intervals, apply the automatic-prompt threshold, and exclude portions already annotated.

This compares interval coverage rather than totals or gap counts. A close can increase uncovered time while the day’s span contracts; a new interval can appear while another is filled; overlapping sessions can continue to cover time after one session closes. Checking “gap total increased” or merely “closed_end < now” fails those cases.

Use the final aggregate post-image, not a series of intermediate previews. Ordinary on-time close, untouched earlier gaps, future placeholders, resets with no elapsed interval, and already-annotated time produce no new prompt. Suppress automatic requests when malformed/ambiguous rows prevent a trustworthy target; show existing diagnostics and leave manual annotation available after repair.

Manual annotation has no five-minute cutoff and can target a selected subrange. For the first release, manual edits, starts, imports and reconcile should expose notes through detail rather than open unsolicited dialogs. A close-only automatic trigger is intentionally incomplete as a diary, but complete as the requested close convenience.

### Freeze intent; revalidate the target

The prompt displays a concrete interval at `T`. If the user spends two minutes composing, the note must not silently acquire those two minutes. A note on an open gap ends at the displayed timestamp; it is not an open-ended instruction to annotate everything until the next session.

The prepare response should carry date, explicit interval, operation identity and a revision guard. Commit revalidates the source snapshot and operation, using the deliberate close time captured at the gesture. A changed day or target requires a fresh preview while retaining the typed answer. A day rollover cannot silently move the note into the new day. A repeated submission must not produce a duplicate note. Do not make clients invent candidate identities from array positions.

## Canonical home and durable meaning

Use plain authored Markdown at the bottom of the canonical daily file:

```markdown
## Gaps

- **0925-0950** — Coffee with Sam [noted:: 2026-12-02 09:50] ^gap-k7p4m2
- **1230-1255** — Lunch away from desk [noted:: 2026-12-02 13:20] ^gap-r8n6v3
```

This is a **proposed storage grammar**, not existing syntax. The day comes from the canonical file; clocks reuse the ledger’s wall-clock conventions. The short opaque block ID identifies the authored note, not a mutable computed gap. The `noted` timestamp is authoring time for recall, not the interval’s end or tracked credit. Never store a derived duration, rank, ordinal, “resolved” flag or gap total. Expose friendlier `09:25–09:50 · 25m` formatting in rendered views.

Use ordinary non-checkbox list items; no `#task`, `[t::]`, or `[off::]`. A note has one reusable summary and may have manually authored indented detail. Completion indexes the summary, not detail, timestamps or IDs. User input is note text: `@`, `x=`, task-looking strings and Markdown must not be executed as capture instructions. Preserve valid links and render with the normal safe Markdown rules.

Append the heading only when needed, reuse an existing exact H2, preserve other content and line endings, and never rebuild the section on a stats read. Maintain chronological order among managed annotation entries without rearranging unrelated prose. Duplicate H2 sections, duplicate IDs and malformed intervals should yield specific diagnostics; they must not trigger destructive “repair.” Deleting the last entry can leave an empty author-owned heading rather than guessing whether it is safe to remove.

An Obsidian block link such as `[[2026-12-02#^gap-k7p4m2]]` provides a stable destination; producers should return the actual canonical vault path rather than making clients assume that basename is unique. Obsidian officially supports both heading links and block references. [E1]

Why not the alternatives?

| Storage choice | Assessment |
| --- | --- |
| Child of the preceding Pomodoro | Easy to write, but ownership becomes misleading when that session moves, is deleted or is split |
| Generated row for every gap | Duplicates geometry; creates rewrite churn and identity problems; conflicts with the existing accounting decision |
| One field keyed by `~n` or gap rank | Incorrect after insertion, reordering or a changed largest-gap ranking |
| Metadata-only JSON store | Can work technically, but makes ordinary review, search and recovery much less pleasant |
| A frontmatter array | Structured but awkward for narrative text and direct navigation |
| **Authored daily `## Gaps` entries** | Best fit: local context, portable text, block links, vault search and explicit ownership |

### Ledger edits: preserve prose, derive applicability

Treat each note as a claim about its original finite interval. At read time, attach it to a current gap only where their half-open intervals intersect. Return the intersection explicitly. Never stretch or rewrite the note simply to match the latest shape of the timeline.

| Later change | Required behavior |
| --- | --- |
| Gap remains unchanged | Show note normally |
| Gap becomes longer | Keep original annotation interval; show that it describes only part of the gap |
| A fill splits the gap | Both surviving fragments can point to the same note ID, with their respective intersection ranges |
| Two gaps merge | Show both notes with their original ranges; the newly uncovered bridge inherits no invented explanation |
| Whole interval is filled | Remove its marker from current gaps; keep the authored entry, with derived “Now recorded” context in detail |
| Span shrinks away from the interval | Keep the entry under “Outside current span” in the note list; it contributes no Gap Time |
| Tail continues after note creation | Only the captured interval is annotated; the rest stays unexplained |
| Past-day tail was never bracketed | Keep the note visible in the daily section/list; no settled minutes are invented |
| Note is edited or deleted | Refresh marks and recall; do not edit the ledger |

A single annotation can apply to several surviving fragments. Count it once in daily/period note totals, not once per fragment. A gap’s “has notes” mark means context is available, not that its full duration has been explained. Detail must show ranges when coverage is partial. Avoid an annotation-coverage percentage: it invites a new metric the user did not ask for.

Editing an existing note preserves its ID. “Add note” on a gap that already has applicable notes should first show those notes and offer editing or another explicitly bounded annotation; it should not silently overwrite one chosen by rank. Full-fill and no-span states remain accessible from `## Gaps` and the list command even when the ribbon itself disappears.

## Completion that feels like Bob

Reuse the recall machinery, with a **separate Gap Notes corpus**. Work summaries, cancellation reasons and gap explanations have different intent; mixing them makes the top results less useful.

Derive candidates from canonical daily annotation entries, including preserved historical entries whose intervals are now recorded. Normalize for matching while retaining the most recent authored spelling. Deduplicate uses by `(canonical day, note ID)`, not by the number of surfaces or gap fragments. Respect canonical-note selection so conflict copies do not double the vocabulary. Removing or editing an entry must change the next refreshed catalog.

Match exact, prefix, word-prefix and substring before considering typo tolerance. Pin the most recent matching phrase, then use the existing seven-day decayed-frequency ranking and deterministic ties. Show three to five readable rows, matching spans, use count and age. Return an unbounded-input text field even when there are no candidates. Keep long notes intact while excluding overlong summaries from the compact recall catalog by a documented limit; never silently truncate authored content. [C5]

The existing per-file cache, bounded refresh for keystroke callers, shared ranking vectors and immediate post-write overlay are useful precedents. The overlay must disappear or reconcile on the next scan without creating duplicate uses. Late responses must not replace a changed draft, move keyboard focus or select a different row. A history error hides suggestions, not the note field or close action.

This is the editable-combobox case where arbitrary input is allowed and history is optional. WAI’s manual-selection pattern specifically supports retaining typed text unless a suggestion is deliberately selected. Use the existing keyboard model while supplying the corresponding accessible name, expanded state, listbox relationship and active option. [E2]

Do not add AI-generated explanations, automatic sentence rewriting, categories, or a new phrase-preference journal in the initial version. We can assess typo-tolerant search and history hiding later if actual notes reveal a need.

## A coherent visual system across surfaces

Keep the existing “sessions are beads, gaps are bare thread” visual language. Add one small **outline note/comment mark**, in the normal muted foreground, to a gap with applicable notes. Do not thicken or recolor its interval as recorded time. Do not reuse the warning diamond. In tiny ribbons, a mark above the hairline is clearer than trying to squeeze prose into the interval. Cluster colliding marks and let the detail list expose each gap; never claim all notes disappeared just because their segments are narrow.

Unannotated gaps keep their current appearance. Long gaps are not errors, and adding a note earns no green approval state. Both note presence and partial applicability have textual equivalents for assistive technology and non-color output.

| Surface | Recommended behavior |
| --- | --- |
| Daily `## Gaps` | Readable range, summary, direct block anchor; metadata quiet in enhanced rendering; plain Markdown remains usable |
| Obsidian Day Strip ribbon | Note marker; tooltip/segment speech includes summary or note count; a visible nearby **Gap notes** action opens the day detail |
| Stats selected-day gap list | Best browsing surface: range, duration, short summary or “Add note”; all applicable notes expandable with Edit/Open/Fill actions |
| Stats `top_gaps` and day span chart | Carry note count/reference through independent summary models; drill to that date and gap |
| Weekly When ribbons | Same marker on relevant segments; navigation opens the canonical daily detail |
| Month/quarter/year/all-time totals, buckets and heatmaps | Aggregate unique note count or a quiet presence mark plus drilldown; do not label a bucket with a single arbitrary note |
| Mac idle ribbon | Paint the same read-only mark and speak note presence; add a separate **Gap notes** action to open the detail/source, within the current fit budget |
| Mac close preview | Concrete interval and inline summary once answered, so the user sees what will be written |
| `capture-complete` gap candidates | Add short summary or `note` metadata without changing the executable fill token |
| Terminal agenda and period briefs | Plain-text `note`/`notes N` suffix and ranged summary in detail; omit raw IDs from normal display |
| Compact `bob pomodoro`, tmux and menu-bar totals | A terse note-presence/count affordance where space permits, backed by aggregate data; no full note text in a tiny status token |
| JSON consumers | Optional note metadata at all individual-gap projections and aggregate counts where appropriate |

Preserve the existing Obsidian gap click/Enter behavior that copies `x=~HHMM`. Do not make the same gesture sometimes copy and sometimes open a note depending on whether text exists. Put note editing in explicit detail actions. Likewise, `decisions:idle-capture-shows-day-ribbon` deliberately made the Mac ribbon read-only; a separate notes action preserves that decision. Making ribbon segments directly actionable would require an explicit new decision. [C1, M4]

Tooltips should be supplementary. Custom hover content must also work on focus, be dismissible, allow pointer movement onto it, and remain long enough to read. Notes and editing must be reachable without hover. WCAG’s hover/focus guidance supports these constraints; it does not by itself prescribe Bob’s design. [E3]

A useful compact detail looks like:

```text
09:25–09:50   25m   [note] Coffee with Sam
                    noted interval 09:25–09:40
                    Edit note   Open daily note   Fill gap
```

This clearly distinguishes the gap’s current range from a note that explains only part of it. The full-range case can omit the repeated interval.

## Implementation direction and reliability boundaries

Keep geometry pure and add annotation parsing/projection **beside** `day_span`, rather than teaching interval arithmetic to recognize prose. Parse canonical daily entries once, preserve them in the Stats daily index, and join annotations with computed settled/live gaps in Bob. Swift and JavaScript receive already-computed associations and counts; they do not calculate overlap. [C2, C4, M1, M3]

An additive contract might carry the following; field names are proposals:

```json
{
  "note_count": 1,
  "notes": [{
    "id": "gap-k7p4m2",
    "summary": "Coffee with Sam",
    "source": {"path": "2026/12/2026-12-02.md", "block_id": "gap-k7p4m2"},
    "authored_range": {"start": "09:25", "end": "09:40"},
    "applies_to": {"start": "09:25", "end": "09:40"}
  }]
}
```

The example source path is illustrative. Bob must supply the real path. Note objects should be bounded for summaries, with complete text available in detail. Aggregate counts should specify whether they refer to notes intersecting **settled** gaps or the separate live tail. Do not show preserved, fully filled notes as if current gaps still have them.

Enrich `day_span.segments`, `day_span.live`, Stats `top_gaps`, period brief projections, and capture’s gap candidate models. Audit their index/cache keys and serialization fixtures. A note-only edit must invalidate output even though `span_rows` did not change. Keep existing `day_span.version` and outer schema compatibility only if the additions are actually tolerant; test both directions. New clients should accept missing fields; old clients must still read the old geometry. [C4, A1]

For the capture path, use the staged planner and existing guarded write machinery. The prepare result advertises gap-note support and concrete candidates; the client sends structured answers, explicitly distinguishing unanswered, skipped and text. Add an internal “require gap-note choice” guard only after positive capability evidence, following existing client gates. No human-facing shell prompt in a JSON protocol. A stale target must refuse before writes and preserve the draft. A note write failure must not report successful capture while dropping the answer. [C6, A2]

I recommend a small public **`bob gaps`** group for listing derived gaps/notes, history and explicit note editing. A bare invocation should default to a flag-only read-only list. Proposed members are `list`, `history`, `set`, and `remove`; exact flags need normal CLI review. Membership is clear: daily gap intervals and their annotations. Do not add `bob capture gaps`: capture’s text grammar would swallow it. Prefer explicit date/range/ID addressing to a new punctuation sigil. Public flags need short aliases; internal structured subprocess arguments do not. These are the rules in `cli_rules.md`, not new conventions.

### Obsidian is the main integration risk

The current task-status-cycler path performs some linked-task and editor effects before applying its completed Pomodoro plan. A note prompt inserted near the end would be too late to offer cancellation honestly. [P2]

Before implementation, establish a prepare boundary ahead of those effects. Reuse its pure completion planning to form a proposed daily post-image, have Bob evaluate gap candidates and serialize the annotation against the supplied editor snapshot, then apply the close and note in the same daily-editor transaction after the answer. Validate the exact editor revision when resuming. Never read only the disk file while unsaved editor text is authoritative, and never overwrite a dirty buffer with a stale CLI file image.

This is a proposed adapter, not a claim that Bob currently has a complete editor-snapshot protocol for this operation. It can live behind `bob gaps` internal options rather than minting another `capture-*` sibling. If the adapter cannot preserve the existing close semantics, route this entry point through Bob’s close preparation instead; do not copy the new gap math into JavaScript. Identify every real close entry point during implementation, including command/hotkey and reading-view paths.

Guarantee that **the daily close text and its note** are committed together, and that declining/canceling the prompt happens before effects. Do not claim this automatically makes all legacy linked-task changes globally atomic: that needs a separate audit of the existing flow. The new feature must preserve existing task close, clock, successor and undo behavior, with integration tests proving those boundaries.

No deployment, CLI/schema break, or Swift compilation was attempted for this research. Implementation must respect the daily release train, mark actual CLI/JSON breaks with `!`, run plugin build checks and `bob plugins sync`, and compile/test Mac changes through the documented portable and exact-SHA macOS gates. A changed compact text token is a contract consideration even when its underlying geometry is unchanged.

## Focused verification before shipping

The most valuable tests check meaning and failure behavior:

1. Late close and sized close expose exactly the elapsed uncovered ranges; on-time close and future time do not prompt. Include early-close rounding and another overlapping session that still covers the interval.
2. Before/after comparison uses one timestamp and the final batch image. Close-plus-start/fill, multiple candidates, and changed gap counts without changed totals behave correctly.
3. Blank submit creates no heading or annotation. Typed submit writes once. Escape, stale target, duplicate retry and day rollover preserve both user intent and transaction boundaries.
4. Adding, editing and deleting notes leaves Worked, Off-clock, tracked union, Gap Time and coverage byte-for-byte equal in numeric evidence.
5. Split, shrink, expansion, merge, full fill and removed span preserve prose and produce correct intersections; unique note counts do not double-count splits.
6. LF/CRLF, code fences, duplicate H2s/IDs, malformed times, Unicode, links, sub-bullets and long text are preserved or diagnosed without destructive rewriting. Keep existing no-carry-in and wall-clock/DST limitations; do not invent cross-day allocation.
7. History ranking reuses shared vectors; edits/deletes refresh; cached overlays merge once; slow responses and IME do not alter the submitted text. Missing history support leaves free typing and skip intact.
8. Every gap projection carries appropriate metadata, including `top_gaps`, live gaps, aggregate views and completion candidates. A note-only edit refreshes Stats and all clients.
9. Light/dark/forced-color and narrow layouts keep note marks distinguishable from sessions/warnings. Keyboard and screen-reader use reaches the full note without hover. Keep fill actions and layout heights stable.
10. Obsidian’s native close and Mac capture are both exercised, including unsaved daily text, stale previews, linked tasks, undo, failure and older-client combinations.

Use existing `day_span` conformance vectors, log-recall vectors, capture integration tests, plugin fixtures and Swift decoder/ribbon tests as the starting points. This report does not justify a broad new test framework.

## Proposed glossary entry and decision changes

I used the memory-writing guidance for this draft. The requested new term is appropriate, but the report does not publish future behavior into current memory.

**Title:** Gap Note  
**Aliases:** gap annotation, gap explanation

> A **Gap Note** is optional context Bryan writes about a particular stretch of time with no recorded [[pomodoro]]—for example, “Coffee with Sam” or “Waiting for the plumber.” It lives as a timestamped, block-linked entry under `## Gaps` in that day’s daily note, so it can be found from the timeline, gap details, or ordinary note search.
>
> A Gap Note describes time; it does not record a session. Adding one leaves [[gap-time]], tracked time, and coverage unchanged. To record that time, use a Pomodoro, including an [[off-clock-pomodoro]] when appropriate.
>
> Bob offers an optional note when an interactive close exposes an eligible elapsed gap, and recalls previous Gap Notes as editable suggestions. Notes can also be added or edited later. A note on a live open gap describes only the interval shown when it was written; the open tail still stays outside settled Gap Time until another session brackets it.
>
> The note keeps its original interval and text when the ledger changes. If a gap is split, shortened, or filled, Bob shows where the note still applies and preserves the entry even when none of its time remains a gap. A note mark means context is available, not that the time was idle, wasted, or fully explained.

The glossary should explain the concept and distinctions, while exact syntax, threshold and keys live in the feature contract. Link the existing Gap Time term to Gap Note when implemented.

The existing accepted `decisions:gap-time-is-read-from-the-ledger` says Bob “writes no gap rows or counters.” Adopt a narrow new decision separating **derived gap accounting** from **authored interval annotations**, and mark the old record superseded in part according to the immutable-decision convention. Preserve its original body. Clarify the Gap Time glossary’s corresponding sentence so future agents do not interpret all `## Gaps` entries as forbidden. The new Gap Note term is explicitly requested; a future formal plan should enumerate the separate memory decisions for the new term, the glossary correction, and decision supersession metadata. No other architectural policy needs to be relaxed for this design.

## Evidence and traceable implementation anchors

These are repository files read locally after the required `sase repo open` calls, linked here at the inspected revisions for durability. No peer research artifacts were consulted.

- **C1 — Gap contract:** [bob-cli `docs/gap-time.md`](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/docs/gap-time.md), including Definition, Fills, Visual language and all surface descriptions.
- **C2 — Geometry:** [day-span compute](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/day_span/compute.rs), [scan adapter](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/day_span/adapter.rs), and [schema serializer](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/day_span/schema.rs). `GapInfo`, `LiveView`, union/subtraction, rank rules and shared spoken summary are the relevant boundaries.
- **C3 — Close behavior:** [close ledger planner](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/capture_pomodoro_close/ledger.rs#L187) and [capture close integration](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/capture/pomodoro_close.rs#L1950), especially `close_timing`, `sized_close_timing`, `stage_sized_pomodoro_close` and staged close summaries.
- **C4 — Independent projections:** [Stats span cache/report](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/stats/span.rs), [Stats report types](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/stats/report.rs#L575), [agenda day-span producer](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/capture_pomodoros.rs#L606), [period briefs](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/periods/brief.rs), and [gap completion](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/capture_complete/pomodoros.rs).
- **C5 — Reusable completion:** [log recall contract](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/docs/log-recall.md) and [log-history types](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/log_history/mod.rs). Existing kinds are Schedule, Work, Rotten and Cancel; Gap Notes would be a new corpus, not an already-supported kind.
- **C6 — Preparation and guards:** [capture batch planner](https://github.com/bobs-org/bob-cli/blob/0a404bec97d6d5106d5109f402161ad3ee792042/src/native/capture/batch.rs), including read guards and staged snapshots; new note answers need integration with those guarantees.
- **P1 — Obsidian ribbon:** [day ribbon renderer](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/plugins/bob-ledger-tools/src/239-plugin-day-ribbon-render.js), including one-tab-stop navigation and gap fill actions.
- **P2 — Independent Obsidian close:** [task-status-cycler close mixin](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/plugins/task-status-cycler/src/170-plugin-pomodoro.js#L280) and [pure completion plan](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/plugins/task-status-cycler/src/060-pomodoro.js#L824).
- **P3 — Obsidian details and recall:** [Stats gap panels](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/plugins/bob-ledger-tools/src/239-plugin-stats-span-panels.js) and [recall band](https://github.com/bobs-org/bob-plugins/blob/c929ef4b5859b5a6e38a694f5644a683d7a6de23/plugins/bob-navigation-hotkeys/src/184-log-recall-band.js).
- **A1 — Mac presentation:** [tolerant day-span model](https://github.com/bobs-org/bob-mac-capture/blob/1210957ed313a212c13e5e5266a33e8428f09d26/Sources/CaptureCore/CaptureAgendaDaySpan.swift) and [read-only ribbon](https://github.com/bobs-org/bob-mac-capture/blob/1210957ed313a212c13e5e5266a33e8428f09d26/Sources/BobMacCapture/CaptureAgendaDayRibbonView.swift).
- **A2 — Mac submit choreography:** [CapturePanelModel](https://github.com/bobs-org/bob-mac-capture/blob/1210957ed313a212c13e5e5266a33e8428f09d26/Sources/BobMacCapture/CapturePanelModel.swift#L5750), particularly `submit`, `continueSubmit`, capability-gated choices and dispatch.
- **M1–M5 — Governing memory:** audited reads of `decisions:gap-time-is-read-from-the-ledger`, `decisions:gap-fill-tokens-pin-the-clock`, `decisions:mac-capture-is-a-thin-client`, `decisions:idle-capture-shows-day-ribbon`, and `decisions:q-and-ctrl-bracket-mirror-esc`. Also consulted the decisions roster, `glossary:gap-time`, `glossary:pomodoro`, `glossary:off-clock-pomodoro`, CLI/documentation rules and memory-write workflow.
- **E1 — Native links:** [Obsidian internal links](https://help.obsidian.md/Linking+notes+and+files/Internal+links), supporting heading and stable block destinations.
- **E2 — Optional suggestion semantics:** [WAI-ARIA editable combobox pattern](https://www.w3.org/WAI/ARIA/apg/patterns/combobox/), especially list autocomplete with manual selection.
- **E3 — Readable supplemental content:** [WCAG 2.2 Understanding Content on Hover or Focus](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html), supporting dismissible, hoverable and persistent custom hover/focus content.

## Recommended solution

Build this feature around **authored interval annotations in daily `## Gaps`**, with one Bob-owned parser, writer, recall catalog and projection layer. Keep gap accounting completely ledger-derived. At explicit interactive closes, offer a neutral optional note for newly exposed elapsed intervals of at least five minutes, including live open tails; blank continues, and the selected interval stays fixed while the user writes. Provide later Add/Edit access from gap detail from the first release.

Reuse the existing USED BEFORE experience, put a quiet note marker and accessible text on every relevant gap display, and preserve current fill gestures. Keep notes through splits, fills and span changes without silently stretching their meaning. Include the Obsidian close adapter, Mac client contract, all summary projections, note-only cache invalidation, and the new glossary entry in the implementation scope.

I would ship these semantics before categories, inference, explanation scores or a new global dashboard. The result should feel like attaching a small, useful recollection to the day—not maintaining another ledger.
