# When did this become a requirement?

**Design research for `bob.md#^task-req-create-times` · cdx · 15 December 2026**

**Yes, build it.** I’d give a later requirement the small trailing plus its owner already uses.
Keep the diamond in its usual place and the first word in its usual column. A reader should be able
to spot an addition while scanning the work, then get the exact minute without opening another
panel.

## The moment to design for

In the task’s linked recording (`vid/20261215_122426.mp4`), the owner already shows `+ 12:12`. At
00:00 a blank requirement is open. By 00:03, `foobar` has been typed and insert mode has ended. The
diamond is there, with no time. At 00:06.5, Ctrl+Shift+O opens a note. By 00:11 the same word
appears with `12:24 —`. At 00:15 the two rows are visible together. The recording begins **after**
the blank requirement opened, so the opening key is unknown.

**Proposed result** with the long task paraphrased and unrelated rows omitted

```text
▣  Require an explanation for skipped commits   + 12:12
    ◇ Allow opt-outs for individual phases
    ◇ Prefer fixing the issue
    ◇ foobar   + 12:24
    ▱ Notes
        • 12:24 — foobar
```

That is the feature’s first acceptance test. The plus goes **after the words**, on the same
baseline. The note keeps its existing leading time and dash. No second icon in the gutter, new
color, clock button, banner, or new keystroke. A larger branch should still read naturally.

```text
◇ Export works offline   + yesterday
    ◇ Retry interrupted downloads   + yesterday
    ◇ Preserve progress across
      restarts   + 09:08
    • 09:10 — Check the resume token
```

For a narrow pane, allow one break before the mark and keep the plus and its label together. A
wrapped row uses the hanging indent of the text. Keep each requirement self-contained when folded
or moved. The price is repeated times on batch additions. I’d test that density before introducing
any grouping rule.

## What changes, and why

| Decision | Proposed rule and trade-off |
| --- | --- |
| **Clarify “creation”** | Record the minute Bob witnessed the line become a requirement. A later edit, reorder, move, restore or close does nothing to that minute. A note made into a requirement today acquired that role today, even if its prose dates to last month. |
| **Clarify “parent”** | Compare with the owning `#task` at every depth. A nested `#task` starts its own comparison. Two requirements added together to an older task both qualify, even when one is the other’s child. |
| **Extend to unknown owner minutes** | Stamp an addition to an existing task with a missing, malformed, mismatched or otherwise invalid birth minute. We know the addition time. We cannot say how much later it was. Exempt a requirement born with its task even if that task has no minute. |
| **Adjust the visible datetime** | Today show `+ 12:24`. Tomorrow show `+ yesterday`. Then use Bob’s normal date labels, including the year when needed. Keep the full local date and time available on every day. This trades at-a-glance precision on older rows for an uncluttered outline. |
| **Limit automatic writing** | Cover deliberate Bob creation paths. Leave arbitrary edits, paste outside those paths, historical rows and sync reconstructions alone. Absence means “no separate time recorded”. It cannot prove a row was present at birth. |
| **Make one narrow storage exception** | Allow one optional requirement-only field, `req_added`. This meets the accepted requirements decision’s explicit test for reopening the storage question. No task dates, task ID requirement, independent lifecycle, priority, freshness, completion time, review entry or statistics follow. |

**Why unknown matters.** A scoped, read-only `bob query` snapshot of `bob.md` returned 90 open
`#task` rows. **85 lacked a visible `created_at` value**. Of eight owners with direct non-`#task`
checkbox children, seven lacked one. Requiring two proven times before writing would miss most
future additions to this backlog. This is a one-file estimate. The query checks field presence and
approximates direct requirements. It cannot establish whether the minutes pass Bob’s validator or
how common they are across the vault.

<details>
<summary>Reproduce the count without printing task descriptions</summary>

```dataview
TABLE WITHOUT ID t.line AS Line, t.status AS Status, t.created_at AS Birth,
  length(t.children) AS Kids,
  length(filter(t.children, (x) => contains(file.tasks.line, x.line)
    AND !contains(x.tags, "#task"))) AS DirectCheckboxes
FLATTEN file.tasks AS t
WHERE file.path = "bob.md" AND contains(t.tags, "#task")
  AND !t.completed AND t.status != "-"
```

Count rows whose birth column lacks a time, then repeat for `DirectCheckboxes > 0`. Joining
children to `file.tasks.line` matters. In a synthetic control a plain child note also had a space
for `status`.

</details>

## Why the obvious shortcuts fail

I reviewed bob-cli `5b33adc4`, bob-plugins `f898107a` and bob-mac-capture `41d71db8`. I ran dry
runs in a disposable vault with installed `bob 0.9.1+17.g2a10fd6` and
`BOB_NOW="2026-12-15 12:24:33"`. The executable predates the checkout. I checked the relevant
source diff, including the newer split cleanup for agent links. I also ran the checked-out cycler’s
pure JavaScript functions in Node. I tested existing behavior only. The proposed changes still need
live Obsidian and Mac verification.

### Baseline behavior

With a `12:12` owner, a human `@demo+ship` capture containing a requirement, nested requirement,
detail note and sibling note produced two plain requirements, an unstamped detail and a stamped
sibling. With a `12:24` owner the sibling also stayed plain.

An agent run signed the sibling. The cycler’s `planOpenLine` produced a `req` scaffold and the note
stamp planner returned `null` for it. These two independent exclusions explain why changing only
rendering or only capture would miss the recording.

### Storage experiment

I varied one line at a time, always keeping `^offline` last, and compared
`bob capture -d -f json '!sample:trial'`, the same command with `-k 1` to carry, and
`bob task split -d -f json sample:trial -n 1`. For example, the preferred candidate was tested as
hand-authored input.

```markdown
- [ ] #task Trial [created_at:: 2026-12-15T12:12] [created::2026-12-15] ^trial
    - [ ] Offline export [req_added:: 2026-12-15T12:24] ^offline
```

| Form under test | Observed behavior today | Verdict |
| --- | --- | --- |
| Plain `Offline export` | Both carries succeeded. | Good control, no provenance. |
| `*2026-12-14 14:22* — Offline export` | Direct split produced a clean title. Close-card carry failed with `split_stale_ref`. A signed lead failed too. | Reuse the note timing policy only. A note can be backdated and `00:00` can mean unknown. |
| `Offline export *+2026-12-14 14:22*` | Carry succeeded but copied the italic timestamp into both the task title and link alias. | Readable source, substantial cleanup burden. |
| `Offline export [created_at:: 2026-12-14T14:22]` | Split cleaned the title. Bob’s task instant contract rejects companions on non-task lines. | Would require exceptions to the task resolver and its repair display. Never add `[created::]` to make it work. |
| `Offline export [req_added:: 2026-12-15T12:24]` | Both carries succeeded with clean title and alias. The close card still included the field in `req.text` and its digest. The generated stub lost the field. | Best starting point. Clean readers and preserve the stub explicitly before enabling writers. |

In a separate `bob query` probe, `t.req_added` was independently readable, `t.text` was clean and
`t.created` stayed empty. This establishes Bob’s query behavior only. Obsidian’s actual Dataview
rendering still needs testing.

A side database would avoid inline bytes but would need durable identities for unanchored,
editable, duplicate and movable rows. A timestamp in Git, file metadata or the nearest work log
cannot establish when a particular requirement was added. Storing only a time of day would also
make midnight rollover and moves ambiguous.

### Fix row identity first

There is an existing path to that failure. The cycler’s `taskReqToggle` preserved a stamped note’s
lead when I converted it with the `Ctrl+]` planner. The two hashes for the unsigned control above
were **`5eb16ba1`** for the whole stamped text and **`7f8cfd60`** for `Offline export`. The close
card uses the former. Carry expects the latter.

- `src/native/task_reqs.rs` (`clean_req_text`, `req_row_key`) currently removes the anchor and
  hashes the remaining text. `task_complete/req_close.rs` and `req_writes.rs` use that text.
  `task_split/carry.rs` (`ReqCandidate::from_node`) additionally strips a note lead. The same
  distinction appears in the cycler’s `195-task-reqs-twin.js` and Navigation Hotkeys’
  `259-task-split-req-carry.js`.
- Give the recognizer separate raw source, anchor, validated added minute and semantic title. Peel
  the anchor first, then the valid new suffix, then an existing canonical note lead for the
  semantic title. Restrict removal to the exact recognized spans. Preserve all original prose and
  signature bytes in source. Use one semantic string for the row hash, matching, labels, receipts
  and landing comparisons. Keep `^offline` as the reused ID in the example. Apply it consistently
  in Rust and the JavaScript twins. Keep the extra cleanup already used for minting a task title or
  ID.
- Keep the **exact owner-block preimage** in the owner key and the sibling path in the row key
  (`docs/task-dependencies.md`, “Snapshot-bound identity”). Never weaken validation to a title
  search. I changed only `12:24` to `12:25` and submitted the old opaque key. Bob returned
  `req_close_stale`. Preserve that result even after the clean title hashes match. A stale card
  must refresh, including across a version change.

## Proposed contract

### Store one fact on the row

Write ` [req_added:: YYYY-MM-DDTHH:MM]` immediately before the optional trailing `^anchor`,
otherwise at the end of the requirement head before trailing whitespace. The leading separator
belongs to the field. Keep the block identifier last, as in
[Obsidian’s list-item link examples](https://obsidian.md/help/links). Source costs 31 extra ASCII
characters per stamped row including the separator. The raw Markdown above is the fallback with
plugins off.

- Reuse `task_fields::{format_local_minute, parse_strict_local_minute}`. Use the gesture’s existing
  local clock at minute precision. Midnight is real, seconds are truncated, and equality includes
  the calendar date. Follow the task convention for wall time, including its inability to
  distinguish a repeated clock minute during a fall-back transition. Never calculate elapsed work
  from this value.
- Classify the row first through the requirement forest. Only accept a single canonical lower-case
  bracket field in the terminal slot, with a nonempty body. Ignore code spans, fenced or quoted
  lines, link contents and escaped examples. A drawer checklist, log, subtask, plain note and a
  requirement’s own child note never acquire this field by proximity. Preserve the depth limit of
  16.
- A valid existing field survives unchanged. Leave duplicate, malformed or misplaced candidates
  visible and uninterpreted. Don’t append a second candidate or silently repair one. A reader that
  cannot map a field safely shows the source. No inference from note backdates, page fields, an
  immediate parent requirement or today’s date.
- Make the equality decision at **write time**. Moving a branch or later editing the owner’s date
  cannot erase the original evidence. An earlier-looking timestamp may be a transplant. Label it
  “Requirement added” without claiming a delay after the current owner.

```text
For each newly authored requirement head, using one gesture minute M
    if the operation cannot witness creation or the head is empty    keep source
    if there is already a field or an ambiguous candidate            keep source
    if this gesture created the owning task                          keep source
    if the owning task's valid birth minute equals M                 keep source
    otherwise                                                       append M once
```

Use `task_instants(owner_line).created?.minute` and the strict comparison already in
`src/native/note_stamp.rs`. Share the gate, leaving `stamp_task_note_text` alone. Its backdate
parser, signer exceptions and lead punctuation are note behavior. A requirement created by an agent
follows exactly the same time gate as a human one. The existing signature rules still apply to
notes. For recurring owners this records only new additions to a particular occurrence. Never stamp
template copies or infer the time of recurrence.

### Decide which actions create something

| Action | Result |
| --- | --- |
| New task, task list, new project or a later draft item targeting a task born in the same batch | No automatic stamp on the initial requirement tree. Track actual creation, including a new `^prj` without a minute. Merely moving or retyping a task does not qualify. |
| Existing task, same exact minute | No field. A one-minute difference, the same clock time yesterday or an unknown birth all get a field. No grace period. |
| Add a branch, including nested requirements and clipboard material | Stamp each newly authored requirement head once with the same minute. Leave attached notes, clips, moved notes and headers alone. Ordinary sibling notes follow their own gate. |
| Open an empty requirement then abandon it | Prune as today, including undoing an otherwise empty first-requirement rearrangement. Never let a timestamp make an empty row nonempty. |
| `Ctrl+]` note → requirement | Record when it becomes scope. Preserve any existing dated or signed note lead as provenance. Distinguish the leading note date from the trailing added mark. This rare two-date row is preferable to losing a signature or misdating the conversion. |
| `Ctrl+]` requirement → note | Remove only the valid requirement suffix in the same reversible edit. Preserve original note bytes. A later conversion begins a new period as a requirement. Undo restores the old bytes exactly. |
| Task Merge into an existing task | Date the **new wrapper** at merge time using the target owner’s gate. Preserve copied descendants, including missing dates. A drawer or section destination creates no wrapper requirement. |
| Edit, re-indent, tidy, first-requirement scoop, drop, restore, close, reopen, archive, sync | Preserve times and absences. The diamond’s state continues to derive from the owner and branch. Drop’s Cancel Log has its own time. |
| Carry into its own task | Keep the original time outside the link on the source stub (`- [>] [[#^offline\|Offline export]] [req_added:: …]`). The new task gets its own birth. Preserve descendant times on the moved branch. Test the live link ring and navigation. |
| Project or book promotion | Remove the field from the outer requirement that becomes a task, preserving its anchor. Nested requirements keep their times. With no surviving requirement stub, the old outer minute leaves the active document. This keeps each new task’s birth unambiguous. |

### Draw the mark once

Use the existing `created` plus glyph, text metrics (0.8em interface text, tabular figures, 0.22em
internal gap) and muted theme ink. Keep the plus neutral even when the diamond is teal. No active
background at rest. Preserve the diamond’s read-only behavior, state, indentation, hover
instructions and click guard. Keep the time legible on faded rows and outside the text strike on
dropped rows. Check actual light and dark colors against
[WCAG text contrast](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html) at 4.5:1
for this small label. Avoid multiplying host and child opacity.

- **Live Preview** replaces only the validated suffix range and its separator, following
  [CodeMirror’s inline decoration model](https://codemirror.net/examples/decoration/). Typing in
  the words keeps the shorthand stable. A caret, selection or tap on the field reveals exact
  source. The timestamp never toggles a checkbox.
- **Reading view** uses the mapped row’s own content, excluding nested lists. Preserve the absolute
  datetime for copy. Reuse the existing rollover, date-marks toggle, focus and touch handlers. On
  focus or hover the accessible name and tooltip read
  `Requirement added Tue, Dec 15, 2026 at 12:24`. Allow dismissal and keep it available while
  inspected, following
  [W3C’s hover and focus guidance](https://www.w3.org/WAI/WCAG22/Understanding/content-on-hover-or-focus.html).
  Test forced colors, reduced motion and zoom.
- **Older additions** may show the same day label as the owner. The presence of a plus on the
  requirement signals separately recorded scope. Inspecting it gives the minute. Avoid a
  permanently expanded time or an unverified “12 minutes later” caption.

## Implementation order

### Contract and readers

Treat `decisions:task-reqs-are-met-with-their-task` as controlling identity and lifecycle and
explicitly approve the optional metadata exception. Retain `decisions:task-block-anatomy` and
`decisions:task-lines-carry-birth-and-close-minutes`. Update `docs/task-requirements.md`,
`docs/task-instants.md` (“Never on” still protects task companions), `docs/date-marks.md`, and
`docs/capture.md` (the current stamp table explicitly exempts requirements). Extend `task_reqs.rs`
and the shared recognition vectors. Fix the identity mismatch above. Check both split paths,
`agents/requests.rs::snapshot_reqs`, `highlights_ref/overwrite/book.rs`, and all title, anchor and
alias consumers. Deploy readers before writers.
### Obsidian display

In `bob-ledger-tools/src/139-task-reqs.js` and `264-plugin-task-reqs.js` attach the suffix to the
existing cached forest, including `taskReqRefreshLineRow` on a same-line edit. Use the existing
plus, label and rollover helpers in `136-date-marks.js`, `136a-date-mark-minutes.js` and
`266-plugin-date-marks.js`, with a dedicated source range and tooltip. Handle both raw text and a
Dataview-rendered field. Require agreement with the exact source before hiding either. Avoid
widening the task companion resolver or decorating every checkbox. Scope the glyph and time to
their existing independent session toggles.

In `bob-navigation-hotkeys` update split/stub construction (`256–259`) and project seeds (`111`).
Keep the cycler, navigation and Block ID Prompt twins aligned.
### Obsidian writing

In `task-status-cycler/src/199b-open-line-plan.js` and `141-plugin-open-line.js`, capture
surroundings for `req` as well as `note`, including after a first-requirement scoop. Disarm on the
first insert-leave, blur or leaf change. Prune first. Validate the same path, prefix, suffix, owner
and surviving nonblank rows before writing. Reclassify once and stamp only witnessed rows.

Sample once on successful finish, matching the note’s clock boundary. A requirement opened at 12:24
and finished at 12:25 gets 12:25 unless it belongs to the same task-creation gesture. A missing
instant API means unknown owner time. An uncertain target means no write. Preserve the caret, skip
duplicate callbacks and use an isolated history step so Undo removes just the automatic field.
Flush before another note command replaces the pending scaffold.

Wire `199-req-toggle.js` into the conversion edit. For `199a-req-typing.js`, arm a pending stamp
only for a provably new empty item after expansion or rehoming. Cancel on Backspace or role change.
Leave raw Enter, arbitrary Markdown and untracked edits unobserved.
### Capture and merge

Honor `decisions:capture-bullets-mirror-the-task-block` and
`decisions:existing-task-links-carry-notes`. In `src/native/capture/plan.rs` derive the addition
policy once from the staged, resolved owner and the batch’s actual creation records. Use it when
producing the same-line `@route+id [ ] …` head and children, `render_existing_req_groups` and
linked-task children. Use admitted `bullet.req` facts before splicing in clips. Feed the **same
stamped rows** to insertion, human previews, `task_line`, `preview_rows` and `task_blocks`,
retaining typed `text`.

Same-line capture currently assembles preview bytes separately from `render_same_line_req_block`.
Fixing only `sub_bullet.rs::plan_insert_reqs_capture` would let them diverge. Keep
`task_block_layout::insert_reqs` clock-free. Give `task_merge/payload.rs::build_req_payloads` the
same policy for new wrapper heads only, using the merge clock
(`decisions:task-log-entries-are-stamped-at-write`).
### Mac and CLI parity

Keep `decisions:mac-capture-is-a-thin-client`. Extend `ReqLineJson` on block diff and agenda rows
and the close-row detail additively. For timed rows send an optional `added_at` and Bob-provided
display parts around the exact suffix, retaining the raw line for copy and diff. For example, split
a preview into the original prefix through the prose, a preformatted `+ 12:24` with its absolute
accessible string, and the untouched tail including any anchor. Put the clean title in `req.text`
on the close card. For human CLI output keep the raw proposed change in the diff and append the
compact plus once on a card row.

In `CaptureRequirementMark.swift`, `BlockDiffCard.swift`, `CaptureAgendaPresentation.swift` and the
Pull-In views, decode optional data and render it once. No Swift field parser or client clock at
commit.

Untimed rows keep existing bytes, older clients may show raw syntax, older Bob keeps the old
presentation. Treat opaque keys as version-specific and refresh on refusal. Keep the editable draft
as typed. No new command, flag, migration or independent completion surface.

## Release checks

| Check | Must hold |
| --- | --- |
| Reproduce the recording | The original two requirements stay plain. A third gets `+ 12:24` on exit. The note remains `12:24 — foobar`. No jump in the text column. Repeat with the caret on the owner and on a sibling. |
| Timing vectors | Same minute, +1 minute, previous day at the same clock time, midnight, invalid or absent companion, recurring owner, new date-only project, different owners in one draft, pending new task across a minute boundary. Verify human and agent cases. |
| Structural vectors | Depth 1, 2, 16 and refused 17. Nested task boundary, drawer and note checklists, fences, quotes, code, wikilinks, trailing anchors, CRLF, emoji, malformed and duplicate fields. A second pass writes nothing. |
| Writer parity | Extend RQ/RW, NS, SP and RV vectors and their JS copies. Replace `capture_keeps_requirement_blocks_plain_and_stamps_the_following_note` in `capture/tests/clip_sites.rs` with separate initial-tree and existing-owner assertions. Compare a frozen-minute dry run with committed bytes in a fixture, including first scoop, same-line, multi-item, linked, ID-less and merge cases. Preview can change if actual commit crosses a minute. |
| Integrity | Run direct split and close-card carry on plain, signed, converted, nested and repeated titles. Assert one clean key path, correct stub, new task birth, preserved descendant times, ID reuse and guarded Undo. Changing only the minute after preview must still refuse. Verify promotions and agent snapshots contain no raw suffix in titles. |
| Visual and interaction | Live Preview and Reading view, marks off/on independently, day rollover, keyboard, touch, copy, tap, click guard, undo/redo, blur plus insert-leave, abandoned scaffold, stale owner, zoom and dark mode. Test native preview/agenda/card with old and new JSON. Compare an ordinary edit on a long task against the existing cached-forest path. |

## Recommended solution

Ship the quiet trailing **`◇ foobar + 12:24`** with an optional **`[req_added::
2026-12-15T12:24]`** on witnessed additions. Exempt creation with the owner and a proven equal
minute. Keep unknown history untouched. Fix the close-card and carry disagreement before emitting
the field, then prove the recording’s flow and the full carry round trip. That gives Bryan a direct
answer to “when did this become part of the work?” without making requirements behave like
independently tracked tasks.
