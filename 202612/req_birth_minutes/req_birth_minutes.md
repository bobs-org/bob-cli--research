# Requirement birth minutes — consolidated design research

> **Research query:** How should the `^task-req-create-times` task in `~/bob/bob.md` be
> designed and implemented so the feature is intuitive, reliable, and beautiful? Critique
> the plan — is it a good idea, or would a different approach be better? — call out any
> justified adjustments to its requirements, and end with a recommended solution.

![Infographic: a requirement added after its task gets a quiet trailing + time mark with an Added tooltip, while the original checklist stays plain; vault history shows about 30% of requirement additions land on existing tasks and about 98% happen in Obsidian](req_birth_minutes_infographic.png)

## Bottom line

**Verdict: build.** All five researchers independently said **build**, and the lead
concurs. A requirement is an acceptance criterion: a task born Dec 1 whose scope grew on
Dec 15 looks identical today to one fully scoped at birth. Notes and logs already say
when they arrived (`12:24 — foobar`); requirements are the one authored child that
cannot. [The attached video](#what-was-asked-and-what-the-video-shows) demonstrates
exactly this asymmetry, and [two independent vault git replays](#merged-usage-evidence)
(cld, gem) agree that **roughly 30% of requirement additions land on already-existing
tasks** — real, recurring signal, not a corner case.

**Recommended solution in one paragraph.** Store one optional trailing
**`[created_at:: YYYY-MM-DDTHH:MM]`** on a requirement line (directly before any
trailing `^anchor`, never paired with `[created::]`), [written only when Bob
witnesses](#write-gate) a new requirement created outside its owner's creation session
and whose minute differs from its structural parent's effective birth minute (strict
minute, no grace, no backfill — the same witness discipline as
`decisions:task-lines-carry-birth-and-close-minutes`). [Render it in
Obsidian](#display-in-obsidian) as the exact task-created date mark — **`◇ foobar + 12:24`**
today, `+ yesterday` / `+ Dec 12` later — in quiet muted ink, with tooltip
`Added Tue, Dec 15 at 12:24 · today` plus `12m after the task`. [Writers](#writer-matrix)
are capture's existing-task req inserts and Obsidian's `o`/`O` req scaffold and `- [`
typing assist; `Ctrl+]` translates an existing note stamp to and from the field but
never mints a time. [Ship readers before writers](#rollout), [fix the pre-existing req
row-identity mismatch first](#prerequisite-fix-for-req-row-identity), and record the
whole thing in a new decision record — this feature is the explicit reopen trigger
("reqs need their own fields") of `decisions:task-reqs-are-met-with-their-task`.

## What was asked and what the video shows

**Subject:** `~/bob/bob.md#^task-req-create-times` — *"Start adding creation timestamp
to task reqs when it differs from the parent task's creation time!"*, with two
sub-notes (*"The approprate `+<create_datetime>` text should be rendered next to the
task req"*; *"We already do something similar to this for note bullets"*) and an
attached screencast (`~/bob/vid/20261215_122426.mp4`).

Live bytes (`~/bob/bob.md:37-40`, status `[/]`, born `2026-12-15T12:27`):

> Start adding creation timestamp to task reqs when it differs from the parent task's
> creation time!
> - The approprate `+<create_datetime>` text should be rendered next to the task req.
> - We already do something similar to this for note bullets.
> - `![[vid/20261215_122426.mp4|400]]`

The 17-second screencast (keystrokes `foobar ⌃[ ⌃⇧K ⌃⇧O foobar ⌃[`, reconstructed
independently by four researchers) shows `sase.md#^coders-must-commit-or-var`, a task
whose headline renders `+ 12:12`. Bryan types a new req (`◇ foobar`) and leaves Insert
mode — nothing happens. He then opens a note with the note scaffold, types `foobar`,
leaves Insert mode — it instantly stamps and renders `12:24 — foobar`. He ends by
hovering **the trailing end of the req row, directly below the task's `+ 12:12`** (gem,
frame-by-frame) — pointing at where `+ 12:24` should have appeared.

Two readings matter for the design:

- The **condition** ("when it differs from the parent task's creation time") is the
  note birth-minute rule transplanted to reqs: born with the task → silent; added later
  → say when.
- The **display** (`+<create_datetime>`) names the plus date-mark grammar the task line
  itself wears, in the trailing position the video's cursor indicates — not the note's
  leading stamp shorthand.

## Merged usage evidence

Two researchers replayed vault git history with different windows and methods; their
headline numbers agree:

| Measure | cld (since 2026-10-25, exact-text matching) | gem (since 2026-11-20, 5,327 commits) |
| --- | --- | --- |
| Req additions to already-existing tasks | 33% added >30 min after task birth; 40% of matched owners gained a late req | 142 of 478 req additions (~30%) |
| Reqs born with their task | 48% same commit | 336 of 478 (~70% incl. near-birth) |
| Noisy 1–30 min band | ~8% | — |
| Authoring surface | — | **~98% of req additions happen in Obsidian** (2 via `bob task`, 6 via merges) |

Absolute live-req counts differ (cld: 215 reqs under 111 owners; gem: 42 open reqs
under 22 open req-owning tasks) — cld's census evidently includes closed/archived
owners while gem counted open tasks only. The shared conclusions stand regardless:

1. **The feature has real signal** — about a third of criteria are later additions,
   invisible today.
2. **Obsidian is the primary writer surface**, not capture. A capture-only
   implementation would miss ~98% of the volume; the Obsidian `o`/`O`/`- [` writers
   are the heart of the feature, with capture kept in parity.
3. **Rollout starts on a clean slate**: zero live reqs carry any stamp, inline field,
   or (per gem, open set) anchors that would collide. No migration, no legacy
   ambiguity.
4. **A strict-minute gate is cheap**: only ~8% of reqs fall in the ambiguous
   1–30-minute window, and the creation-session exemption ([write gate](#write-gate))
   absorbs most of it.

## Requirement adjustments

Explicitly called out:

| # | As filed | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 | "creation timestamp" (storage unstated) | One trailing `[created_at:: YYYY-MM-DDTHH:MM]`, no `[created::]` partner, new decision record | The filed task is unimplementable without a storage decision (mus); [storage resolution](#storage-as-a-trailing-field) |
| R2 | "differs from the parent task's creation time" | Structural parent's **effective** birth minute (parent req's field, else owner's `created_at`); strict minute; unknown → stamp | Identical to the ask for ~96% of reqs; prevents duplicate marks on nested additions; fail-open matches the note gate |
| R3 | (implicit "when added") | **Witnessed writes only** + creation-session exemption; no backfill; raw edits unstamped | Witness rule parity; kills the false `+1 min` noise gem proved in the live vault |
| R4 | "`+<create_datetime>` rendered next to the req" | The task date-mark **label grammar** (`+ 12:24` → `+ yesterday` → `+ Dec 12`), not a full datetime; tooltip carries the exact instant + lead | Full datetimes bloat wrapped rows and break parity with the mark one row above |
| R5 | "similar to note bullets" | Mirror the note **gate and mechanics**, not its leading storage/display | [Display](#display-as-a-trailing-plus-mark) and [storage](#storage-as-a-trailing-field) resolutions: checklists keep their left edge; the `+` is in the ask |
| R6 | (silent) | `Ctrl+]` translates; carry stub keeps the field; promotion strips from new titles; recurring owners unstamped; tooltip verb *Added* | [Smaller splits](#smaller-splits) |
| R7 | (silent) | Fix the close-card/carry row-identity mismatch first | Pre-existing bug, verified in code ([prerequisite fix](#prerequisite-fix-for-req-row-identity)); becomes user-visible the day any stamped req exists |

## The recommended contract

### Storage grammar and validity

```markdown
- [ ] #task Owner task [created_at:: 2026-12-15T12:12] [created::2026-12-15] ^owner
	- [ ] Born with the task
	- [ ] Added later [created_at:: 2026-12-15T12:24]
	- [ ] Added later, anchored [created_at:: 2026-12-15T12:24] ^anchored
		- [ ] Written with its parent: no field
```

A req's `created_at` is **valid** iff (gem's contract, adopted):

1. the line is a req by the anatomy classifier (outside frontmatter, fences, quotes);
2. after code masking, the key matches exactly once (prose and code-span examples never
   interfere);
3. the field is canonical: lowercase key touching `::`, bracket form, strict 16-byte
   local minute via `parse_strict_local_minute` (`T00:00` is real midnight);
4. it sits in the trailing slot — nothing after it but whitespace and at most one
   trailing `^anchor` (misplaced → repair pill; repaired on open tasks by `bob task
   tidy`);
5. no `created::` partner on the line (conflict → field refused, one `+` mark max);
6. no `closed_at` — a req is still met/moot with its owner; close minutes stay invalid
   on reqs.

Invalid candidates are shown raw and never silently repaired or doubled. Semantics:
**the minute Bob witnessed this line become a requirement of this task** — moves,
re-indents, owner edits, closes, reopens, and syncs never touch it; absence never
*claims* anything (legacy reqs mean "unknown", not "born with the task").

### Write gate

One rule for every writer:

```text
For each newly created requirement head, with gesture minute M:
  if the write cannot witness creation (paste, raw edit, sync, template)  → no field
  if the line already carries any created_at candidate                    → keep bytes
  if written in its owner's creation session (same capture draft,
     or the unbroken Obsidian O → ⌃[ → o chain)                           → no field
  resolve R = structural parent's effective birth minute
     (parent req's valid created_at, else owner's valid created_at)
  if R is known and M == R (exact minute, same calendar day)              → no field
  otherwise                                                               → append [created_at:: M] once
Children written in the same gesture inherit the new head and stay plain.
```

Unknown owner minute (legacy/date-only/`^prj` owners — the common case today, per cdx's
85-of-90 bob.md scan and gem's 19-of-22 census) **stamps**, failing open exactly as the
note gate does. No grace minute. No backfill from git, mtime, logs, or Work Log —
unanimous, and already a rejected alternative in
`decisions:task-lines-carry-birth-and-close-minutes`.

### Writer matrix

| Gesture | Behavior |
| --- | --- |
| Capture: new task / project / list with req bullets | Same gesture → no fields anywhere in the initial tree |
| Capture onto an existing task (`@route+id` req groups, same-line `@route+id [ ] …`, link-plus-bullets) | Gate each inserted req **root** with the draft's single clock in `plan_insert_reqs_capture` → `insert_reqs`; nested authored children stay plain; same-batch task creation (`task_was_created`) exempts. Keep preview and commit fed from the **same stamped rows** (cdx: same-line capture assembles preview bytes separately — fix both paths or they diverge) |
| Obsidian `o`/`O` req scaffold | Arm surroundings for `kind: "req"` as notes do; prune empties first; on insert-leave/blur/leaf-change, gate each surviving new req root top-down (newly stamped parents propagate to same-session children); sample the flush minute; isolated history step so one `u` undoes only the stamp |
| Obsidian `- [` typing assist (incl. depth-1 rehoming) | Upgrade/arm a req scaffold so this path stamps too — without it the most common vault gesture silently bypasses the feature (gem, grk A8) |
| `Ctrl+]` note ↔ req | Translate only ([smaller splits](#smaller-splits)); never mint |
| Drop `[-]` / restore | Preserve bytes; the Cancel Log carries its own time |
| Carry (close card / `Ctrl+Shift+T`) | New task born at carry minute, title cleaned (already true); descendants keep their fields; the `[>]` stub keeps the field ([smaller splits](#smaller-splits)) |
| Promotion (project/book) | The promoted outer req's field is stripped from the new `## Tasks` row title; nested reqs keep theirs. **Fix the latent gap gem found:** `111-project-seed-reqs.js:64-83` appends `[created:: today]` without stripping a pre-existing `created_at` — it must strip explicitly even when `bob-ledger-tools` is absent |
| Merge / move / tidy scoop | Bytes move unchanged; a *new* merge wrapper head gates at the merge clock ([smaller splits](#smaller-splits)) |
| `bob task tidy` | Open owners only: re-place a misplaced valid field, drop duplicates/malformed/`closed_at`; closed tasks and `done/` untouched |
| Paste, raw typing outside scaffolds, agents editing files directly | No field — same witness gap notes have today; a follow-up "insert-session witness" (cld §7) could close it for notes and reqs together |

Agent-written reqs get a plain minute — the field never carries a signer; agent
provenance stays in note leads and work logs (cld Q3, mus A4, unanimous in effect).

### Display in Obsidian

```text
▣ Start requiring that certain agents … commits!  + 12:12  ^coders-must-commit-or-var
  ◇ Agents should be given the ability to opt-out …
  ◇ foobar  + 12:24          ← hover: Added Tue, Dec 15 at 12:24 · today
                                       12m after the task
  ▱ Notes
     • 12:24 — foobar
```

- **Exact sibling of the task `+` mark:** same `span.bob-date-mark` plus glyph, 0.8em
  interface text, `tabular-nums`, muted ink at rest, hover capsule; tagged
  `data-field="created"` + `data-subject="req"`. No new glyph, icon, color, or
  keystroke; the diamond keeps the marker slot
  (`decisions:task-block-anatomy`).
- **Label grammar:** `+ 12:24` today, `+ yesterday`, `+ Dec 12`, `+ Dec 12, 2025`;
  midnight rollover relabels in place via the existing machinery.
- **Tooltip / aria:** line 1 `Added Tue, Dec 15 at 12:24 · today` (verb **Added**,
  consensus — distinct from a task's *Created*); line 2, when the owner has a valid
  earlier minute, reuses `dateMarkLeadText`: `12m after the task` / `3d 2h after the
  task`. Keyboard and touch inspection inherit the existing date-mark handlers.
- **State-aware resting:** met/moot/excluded/dropped reqs keep `data-task=" "` — key
  the resting ink off `[data-bob-req-state]` so the mark quiets with the row and is
  **never struck** on dropped rows (gem's CSS detail).
- **Caret/copy/toggles:** caret on the mark reveals the raw field; copy is byte-exact;
  the existing date-marks session toggle governs it; source mode and plugins-off show
  a plain Dataview field; the repair flag exempts *valid* req companions and still
  flags invalid ones.
- **Reading view:** resolve through the row's own source line (section info), same
  carrier/fold pattern as task companions.

### Prerequisite fix for req row identity

**Pre-existing bug, verified.** cdx discovered and the lead verified in code: the close
card hashes the req's raw clean text (`task_complete/req_close.rs:438,496` pass
`&node.text` to `req_row_key`) while carry hashes the stamp-stripped text
(`task_split/carry.rs:57`, `key_text: strip_note_stamp(&node.text)`). A stamped req —
reachable today via `Ctrl+]` on a stamped note — gets two different row keys, and
close-card carry fails with `split_stale_ref` (cdx reproduced it live). Any storage
choice makes this hot. **Fix before any writer ships:** give the recognizer one semantic
clean-text path — peel the trailing `^anchor`, then a valid `created_at` field, then a
canonical note lead — and use that single string for row hashes, matching, labels,
receipts, and landing comparisons, consistently in Rust and the four JS twins. Keep the
exact owner-block preimage in the owner key (stale cards must still refuse: cdx verified
`req_close_stale` fires on a one-minute edit and that must survive). [The carry row-key
diagram](#figure-carry-row-keys) contrasts today's split hashing — the close card keeps
the note stamp, carry strips it — with the proposed fix's shared clean text.

<div id="figure-carry-row-keys">

```mermaid
---
title: "Why can carrying a stamped requirement fail?"
accTitle: "Row identity today and under the proposed fix"
accDescr: "Today the close card includes a note stamp while carry strips it. Together these hashes disagree. The proposed fix shares clean text between both operations while retaining an exact owner check."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 240
---
flowchart TB
  subgraph FIX["Proposed fix"]
    direction TB
    ROW2["`**Stamped requirement**<br/>Converted from a note`"]
    CLEAN["`**Shared text**<br/>Strip anchor, valid time,<br/>then note stamp`"]
    CLOSE2["`**Close card**<br/>Same key`"]
    CARRY2["`**Carry**<br/>Same key`"]
    ROW2 -.->|Extract text| CLEAN
    CLEAN -.->|Hash| CLOSE2
    CLEAN -.->|Hash| CARRY2
  end
  subgraph TODAY["Today"]
    direction TB
    ROW["`**Stamped requirement**<br/>Converted from a note`"]
    CLOSE["`**Close card**<br/>Keeps stamp`"]
    CARRY["`**Carry**<br/>Strips stamp`"]
    FAIL["`**Row keys differ**<br/>Carry fails`"]
    ROW -->|Read by| CARRY
    ROW -->|Read by| CLOSE
    CARRY -->|Hashes| FAIL
    CLOSE -->|Hashes| FAIL
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class ROW,ROW2,CLOSE,CARRY focus
  class FAIL risk
  class CLEAN,CLOSE2,CARRY2 outcome
  class ROW2,CLEAN,CLOSE2,CARRY2 proposed
  style TODAY fill:none,stroke:#3B78C2
  style FIX fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Hashing the same clean text would fix carry into a new task while the exact owner check would still reject stale cards._

</div>

### JSON, CLI, and Mac (all additive)

- `ReqLineJson`, agenda req annotations, close-card/successor req rows, and
  `SnapshotReq` gain optional `created_at` (`skip_serializing_if = none`). `req.text`
  and clean titles exclude the field everywhere (close card digest, agenda
  `AgendaLine.text`, agent snapshots — all currently pass raw text and would leak
  bytes; gem's audit, cdx's close-card observation).
- Human CLI cards print `◇ Handles CRLF + Dec 18`; capture dry-run diffs show the raw
  proposed bytes.
- Mac stays a thin client: v1 ships nothing (it already strips/ignores unknown
  fields once the readers above are clean); an optional later phase decodes the
  additive JSON and draws a quiet trailing badge. No Swift parser, no client clock
  (`decisions:mac-capture-is-a-thin-client`).
- **No `!` expected:** JSON is additive; the change to written vault bytes for later
  req roots is the same contract class as note stamps (grk). Capture `sub_bullets`
  stay authored text while `task_line`/`task_blocks` carry the stamp, mirroring the
  documented note split. No new subcommand or flag (`cli_rules`). Confirm in planning;
  rides the daily release train with no version edits.

## Where the swarm split and how each conflict resolves

The five reports agreed on the verdict, the witness rule, no backfill, strict minute,
readers-before-writers, the new decision record, and the thin Mac client. They split on
five design points. Resolutions, with reasoning:

### Display as a trailing plus mark

**Trailing `+` mark (4–1).** cdx, cld, mus, and gem all land on a trailing `+ 12:24`
reusing the task-created date mark. grk alone argued for the note's leading stamp
shorthand (`12:24 — foobar`), reading `+<create_datetime>` as informal. **Resolved:
trailing `+` mark.** The task text literally writes the `+`; the video cursor hovers the
trailing slot below the owner's `+ 12:12`; and a leading time pushes every later
criterion's text right, breaking the checklist's aligned left edge and making
commitments read like log entries (cld, mus — mus reached the trailing display even
while preferring stamp-lead storage). grk's genuine insight survives in the tooltip verb
and gate mechanics: this is the "added later" family of facts, so the tooltip says
**Added**, never *Created*, and the gate is the note gate.

### Storage as a trailing field

**Trailing `[created_at::]` field (resolves 2–1–2).** Three positions: trailing
`[created_at::]` (cld, gem), a new trailing key `[req_added::]` (cdx), and the
note-stamp italic lead as storage (grk; mus stored the lead but displayed it as a
trailing `+`). **Resolved: trailing `[created_at:: YYYY-MM-DDTHH:MM]`, no `[created::]`
partner.**

- **Against lead storage with trailing display (mus's hybrid):** grk's own argument is
  decisive — caret reveal would unfold bytes at the *start* of the line while the
  widget sits at the *end*. Date marks teach that position says what the label is;
  storage and display must share a position. Since display is trailing
  ([display resolution](#display-as-a-trailing-plus-mark)), storage is trailing.
- **Against lead storage with leading display (grk):** falls with [the display
  resolution](#display-as-a-trailing-plus-mark). Also, grk's strongest card — prior
  research `202611/task_reqs_design` ruled "never a new inline field" — is governed by
  the decision record built from it, and that record names "reqs need their own fields"
  as its reopen trigger (verified this pass in
  `decisions:task-reqs-are-met-with-their-task`). Reopening through a new decision
  record is the sanctioned path, not a violation.
- **`created_at` vs a new key (`req_added`):** one vocabulary wins. The fact is
  identical ("the minute Bob witnessed this line arrive"), the value grammar is
  identical (strict 16-byte local minute, `T00:00` real midnight), and the glyph is
  identical. Dataview/`bob query` keep one clean type rule vault-wide (`created` =
  Date, `created_at` = DateTime); gem verified the Live Preview repair-flag CSS
  already keys on `created_at`. cdx's empirical objection — today's task-instants
  contract rejects companions on non-task lines — is a sequencing fact, not a design
  fact: every report already requires readers to ship before writers, and the resolver
  gains a narrow *req mode* (no partner required, req-line context, same strictness).
  cdx's `req_added` remains the named fallback if Bryan wants the task-instants
  resolver untouched, but it buys a second key for the same concept.

Standalone `created_at` on a req is safe from Obsidian Tasks (reqs lack `#task`, the
global filter) and costs ~32 bytes on roughly a third of future reqs — the same cost
class the task line already pays.

### Gate reference

**Structural parent, with the session exemption (resolves 3-way).** "Parent task's
creation time" was read three ways: always the owner task (grk, mus, cdx), the nearest
ancestor recording a minute (cld, gem), and cdx's variant that stamps *every* newly
authored head in a batch. **Resolved: structural-parent effective birth minute** — a
req's reference is its parent req's valid `created_at`, walking up to the owner task's
`created_at`, else unknown. For depth-1 reqs (~96% of the vault) this *is* the owner
rule, and it generalizes correctly: adding a nested subtree later stamps only the
subtree's **root** (children written with it inherit it, exactly as capture's "bullets
nested under a note belong to that note"), while a genuinely later child under a
stamped req compares against that req, not the long-dead owner minute. cdx's
stamp-every-head variant was rejected by its own admission ("the price is repeated
times on batch additions"). [The nested-requirement diagram](#figure-nested-requirements)
traces which minute a separately added child would compare against: the nearest valid
requirement minute, else the owner task's.

<div id="figure-nested-requirements">

```mermaid
---
title: "When would a nested requirement get a time?"
accTitle: "Proposed minute rule for a new nested requirement"
accDescr: "Outside the creation session, children written with a parent stay plain. For a separate addition, use the nearest valid requirement minute or fall back to the task. A different or unknown minute means record the addition."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  CHILD{{"`**Written with its parent?**`"}}
  INHERIT["`**Plain child**<br/>Inherits parent time`"]
  ANCESTOR{{"`**Any ancestor requirement<br/>with a valid time?**`"}}
  PARENT["`**Nearest such ancestor**<br/>Use its valid minute`"]
  TASK["`**Owner task**<br/>Use its minute if valid`"]
  SAME{{"`**Same date and minute?**`"}}
  PLAIN["`**Leave plain**<br/>The minutes match`"]
  WRITE["`**Record once**<br/>Save the addition time`"]
  CHILD -.->|Yes| INHERIT
  CHILD -.->|No| ANCESTOR
  ANCESTOR -.->|Yes| PARENT
  ANCESTOR -.->|No| TASK
  PARENT -.->|Compare to addition| SAME
  TASK -.->|Compare to addition| SAME
  SAME -.->|Yes| PLAIN
  SAME -.->|No or unknown| WRITE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class CHILD,ANCESTOR,SAME decision
  class INHERIT,PLAIN,PARENT,TASK muted
  class WRITE outcome
  class CHILD,ANCESTOR,SAME,INHERIT,PLAIN,PARENT,TASK,WRITE proposed
```

_Children written with their parent would stay plain, while separate witnessed additions would get a timestamp if the reference minute differs or is unknown._

</div>

### The Obsidian minute-rollover trap

**gem's find, adopted.** gem alone caught the largest UX risk and backed it with
same-day vault evidence (`sase.md#^bob`: task born 09:26, first reqs committed
09:27–09:28): typing `O` (task), `⌃[`, then `o` for 2–3 initial reqs routinely crosses
a minute boundary, and a naive strict gate would spray false `+ 09:27` marks on every
freshly authored task — inverting the feature into noise. **Resolved: adopt the
creation-session exemption.** This is not a new mechanism: the shipped note gate
already exempts "Obsidian's note scaffold opened right after `O` opened the task … even
across a minute rollover" (verified at `docs/capture.md:8363-8365`). The req version
extends the same idea to an unbroken `O → ⌃[ → o` chain: after `O` settles a new task,
consecutive req scaffolds on that task are creation reqs (unstamped); the session
clears on blur, leaf/file switch, leaving the task block, any non-creation command, or
~2 minutes idle (default; [OQ3](#open-questions-with-recommended-defaults)). The
*byte-level* gate stays strictly exact-minute with no grace, preserving
`decisions:task-lines-carry-birth-and-close-minutes`. [The creation-session
diagram](#figure-creation-session) traces how consecutive req scaffolds on a new task
would stay exempt across a minute change until an interruption restores the
exact-minute rule.

<div id="figure-creation-session">

```mermaid
---
title: "What would end an Obsidian creation session?"
accTitle: "Proposed Obsidian creation session"
accDescr: "After a task settles, consecutive requirement scaffolds on that task stay exempt even across a minute boundary. Any listed interruption ends the session, so subsequent additions face the exact-minute test."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 12
    wrappingWidth: 260
---
flowchart TD
  TASK["`**New task**<br/>Open with O`"]
  OPEN["`**Proposed session**<br/>Initial requirements stay plain`"]
  MORE["`**Next requirement**<br/>Press o on this task`"]
  CLEAR["`**Session ends**<br/>Any interruption listed`"]
  LATER["`**Later additions**<br/>Apply the exact-minute rule`"]
  TASK -.->|"Settle with Ctrl+["| OPEN
  OPEN -.->|Continue| MORE
  MORE -.->|"Still plain if the<br/>minute changes"| OPEN
  OPEN -.->|"Lose focus, switch<br/>pane or file, or<br/>leave the task block"| CLEAR
  OPEN -.->|"Non-creation<br/>command or about<br/>two minutes idle"| CLEAR
  CLEAR -.->|Next requirement| LATER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class TASK,OPEN,MORE focus
  class CLEAR muted
  class LATER outcome
  class TASK,OPEN,MORE,CLEAR,LATER proposed
```

_Leaving the task block would end the exemption immediately, while the proposed two-minute limit would apply only to idle time._

</div>

### Smaller splits

| Point | Positions | Resolution |
| --- | --- | --- |
| **`Ctrl+]` note ↔ req** | translate time both ways (cld, gem) · keep bytes (grk) · record conversion minute (cdx) | **Translate, never mint.** A plain, unsigned `*YYYY-MM-DD HH:MM* —` lead with time ≠ 00:00 becomes the trailing field (then passes the gate); req → note reverses it. Signed, backdated (`00:00`/date-colon), or absent leads keep bytes verbatim — never invent time, never lose an agent signature. A toggle is a role change, not a birth (grk), so no new minute is ever recorded. This also retires today's quirk where a stamped note toggled to a req wears a note lead on a diamond row. |
| **Carry stub** | stub keeps the field (cdx, cld) · stub stays clean (gem) | **Keep it** (majority): `- [>] [[#^id\|Alias]] [created_at:: …]` preserves the owner's scope timeline after the criterion leaves for its own task. The stub is still a req row (carried state), so the renderer covers it. The new task is born at the carry minute and `clean_split_title` strips the field from its title (both already true). OQ5 if Bryan prefers clean stubs. |
| **Echo suppression** | show the mark only when its label differs from the reference's (cld) · always show (others) | **Always show in v1.** The mark's *presence* is the signal ("separately recorded scope" — cdx); labels that vanish at midnight are surprising and the machinery (reference-label comparison at render time) is real complexity. cld's data (34 of 74 later-day additions would echo the owner's day label) makes suppression a worthy *follow-up toggle*, not a v1 behavior. OQ2. |
| **Recurring `[repeat::]` owners** | never stamp (cld) · stamp (mus, cdx-ish) | **Never stamp in v1** (conservative default; OQ4). Mirrors the companions' "never on `[repeat::]` lines" rule; verify during planning whether Tasks recurrence copies req children at all before enabling. |
| **Task Merge** | stamp the new wrapper head at merge minute via the target's gate (cdx) · pure byte moves (cld, gem) | **Both are right at different grains:** moved/merged descendant req lines travel byte-for-byte, never restamped; but if the merge *creates a new wrapper req head* on the target, that head is a newly created req and passes the ordinary gate at the merge clock (`decisions:task-log-entries-are-stamped-at-write`). |

## Rollout

Readers before writers:

1. **Contract + vectors + Rust readers (bob-cli).** New decision record (e.g.
   *Requirements carry their birth minute only when it is news*) — a new record citing
   and partly superseding the never-on clauses of
   `decisions:task-lines-carry-birth-and-close-minutes` and reopening
   `decisions:task-reqs-are-met-with-their-task` through its named trigger; never
   edited in place; routed with `/sase_memory_write`, as are the Task Requirement and
   Note Bullet glossary updates. Docs: `docs/task-instants.md` (Never-on shrinks by
   exactly one role), `docs/task-requirements.md` §1 may-have list,
   `docs/date-marks.md` (req marks), `docs/capture.md` (the "never stamped" sentence
   at line 1505 and the stamps table). Code: req-mode resolver/placer/gate beside
   `task_instants.rs` sharing `in_birth_minute`; the
   [identity fix](#prerequisite-fix-for-req-row-identity);
   `clean_req_text` → `ReqNode.created_at`; reader cleanups (agenda, snapshots, close
   card); additive JSON; tidy repair. Shared vector suite (validity, masking, anchor,
   structural-parent inheritance, session exemption, `Ctrl+]` translation, carry/
   promotion round trips) — extend, don't replace, the NS/SP families; invert
   `capture_keeps_requirement_blocks_plain_and_stamps_the_following_note` into
   separate initial-tree and existing-owner assertions.
2. **Obsidian renderer (bob-plugins).** Twin the resolver and vectors; the req `+`
   mark in Live Preview and Reading view with rollover, tooltip, state-aware resting
   CSS, repair-flag exemption; `bob plugins sync` **before any writer emits a field**
   (both cld and gem warn new fields render as orange repair pills until then).
3. **Writers.** Rust capture gating (both same-line preview and `insert_reqs` paths);
   Obsidian `o`/`O` req flush, `- [` assist upgrade, `Ctrl+]` translation, promotion
   strip fix; JS twins kept aligned (cycler, navigation-hotkeys, Block ID Prompt).
4. **Optional follow-ups:** Mac agenda badge (exact-SHA macOS CI watch); echo
   suppression toggle; nearest-ancestor gate for child *notes* under stamped reqs;
   insert-session witness for raw-typed notes and reqs.

Release checks worth pinning (cdx's list, abridged): reproduce the video (two original
reqs stay plain, a third gets `+ 12:24`, the note keeps `12:24 — foobar`, no text-column
jump); `O` at 12:12:50 + `⌃[` + two `o` reqs finishing 12:13 stay plain, a third req at
12:20 stamps; nested-subtree root-only stamping; carry and close-card round trips on
plain, stamped, converted, nested, and duplicate-titled reqs with one clean key path;
depth 16/17 boundary, CRLF, fences, emoji, malformed/duplicate fields idempotent on a
second pass; promotions and agent snapshots leak no raw field bytes.

## Open questions with recommended defaults

1. **Storage key** — `created_at` (default) or a req-only `req_added`? Default:
   `created_at`; one vocabulary, one grammar, verified CSS/typing synergies. Fall back
   to `req_added` only if Bryan wants the task-instants resolver contract untouched.
2. **Echo suppression** (hide a mark whose label matches its reference's label on
   later days)? Default: **no in v1** — always show; revisit as a toggle follow-up
   with cld's data in hand.
3. **Creation-session idle cap** in Obsidian? Default: **~2 minutes**, cleared
   immediately on blur/leaf-change/leaving the block; the byte gate stays
   exact-minute.
4. **Reqs under `[repeat::]` owners?** Default: **never stamp in v1**; verify
   recurrence's treatment of req children before enabling.
5. **Carry stub keeps the field?** Default: **yes** (scope timeline survives the
   carry); drop only if Bryan prefers minimal stubs.
6. **Child notes under a stamped req: nearest-ancestor gate?** Default: **yes as a
   follow-up, not v1** — it changes the shipped note gate
   (`docs/capture.md`: "A note under a requirement reads its task's `created_at`") and
   deserves its own small change.
7. **Mac agenda badge?** Default: **follow-up phase**; day-one Mac is clean because
   the readers strip the field from every JSON text surface.
8. **Tooltip verb** — default **Added** (`Added Tue, Dec 15 at 12:24 · today` +
   `12m after the task`).

## Provenance

**Date:** 2026-12-15 · **Lead:** consolidation of five independent swarm reports
(`req_birth_minutes__{cdx,cld,grk,mus,gem}.md` in this directory) plus the lead's own
verification pass against bob-cli `5b33adc4`, the live vault, and the decisions web.

- **Swarm reports** (this directory): `req_birth_minutes__cdx.md` (storage
  experiments, row-identity bug, release checks), `__cld.md` (git replay, echo
  suppression, Ctrl+] translation, rollout), `__grk.md` (note-gate precedent, decision
  hygiene, what-not-to-do; figures in `task_req_create_times__grk_assets/`), `__mus.md`
  (prior-art timeline, suffix-display rationale, contract-break analysis), `__gem.md`
  (video frame analysis, minute-rollover trap, validity contract, downstream leak
  audit, CSS detail).
- **Lead verification this pass** (bob-cli `5b33adc4`): `~/bob/bob.md:37-40` (task
  bytes); `docs/task-instants.md:288-294` (Never on); `docs/capture.md:1505,8350-8380`
  (req no-stamp rule; note gate rules 1–4 incl. the `O`-session rollover exemption);
  `src/native/task_reqs.rs:344-355,417-427` (`clean_req_text`, `req_row_key`);
  `src/native/task_complete/req_close.rs:438,496` vs `src/native/task_split/carry.rs:57`
  (row-identity mismatch confirmed).
- **Memory** (audited reads): `roster:decisions`;
  `decisions:task-reqs-are-met-with-their-task` (reopen trigger: "reqs need their own
  fields"); `decisions:task-lines-carry-birth-and-close-minutes` (witness rule, strict
  gate, rejected alternatives incl. backfill and grace); glossary `Task Requirement`,
  `Note Bullet`. Also governing per the swarm: `decisions:task-block-anatomy`,
  `decisions:capture-bullets-mirror-the-task-block`,
  `decisions:task-log-entries-are-stamped-at-write`,
  `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets`,
  `decisions:existing-task-links-carry-notes`,
  `decisions:bob-cli-releases-ride-a-daily-train`.
- **Prior research:** `research:202611/task_reqs_design/task_reqs_design.md`;
  `research:202612/task_birth_close_minutes/task_birth_close_minutes__final.md`;
  `research:202612/universal_created_property/universal_created_property.md`.
