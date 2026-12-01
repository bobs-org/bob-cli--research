# Expanding the `%c` Capture Directive Across Capture Contexts

> **Research query:** How should Bob expand the `%c` / `%c<N>` capture directive so it works
> intuitively, reliably, and beautifully in many more capture contexts (such as
> `@bob+gap-time` followed by `- [ ] Fix issue %c` in
> `~/tmp/screenshots/20261201_083916.png`)? Is this a good idea, what alternative
> approaches exist, which requirement adjustments are justified, and what implementation
> is recommended?

## Executive Summary (Bottom Line)

**Build it — by making `%c` / `%c<N>` a line-owned content directive everywhere authored
content lines live, paired with an in-place splice rule for bare `- %c` lines.**

The screenshot (`~/tmp/screenshots/20261201_083916.png`) exposes the single root cause
behind nearly every `%c` limitation today:

```text
@bob+gap-time
- [ ] Fix issue %c
```

Bob rejected that draft with:

> `capture item 1 starting on line 1: '%c' decorates a single note: put the note on the '@foo+bar' line to clip it ('@foo+bar Call Morgan %c')`

— even while Bob's own completion popover right above the error offered `%c Clip` as
enabled!

Today (`bob-cli` grammar revision 40), `%c` is modeled as **`DirectiveScope::Item`**
(`src/native/capture_language/directive.rs:45`): any `%c` on any physical line is hoisted
into a single item-wide `ParsedCaptureText.clip: Option<ClipRequest>` slot. Because an
item-wide clip cannot know *which* bullet, requirement, drawer, project task, record
section, or Work Log entry it belongs to, Bob either **refuses** the entire context
(multi-note `@route+id`, existing-task `@route:id` links, project notes, record notes,
notebook creation, Pomodoro closes) or **silently misplaces** child-line `%c` onto the
parent task (or into `**Notes**` when the task owns requirements). Worse, our audit
uncovered **three pre-existing bugs** caused by the same mismatch, including a silent
data-loss bug where `@route+id [ ] Fix issue %c` saves clipboard attachments to disk and
renders a `ClipCardView` while writing zero clipboard lines to the note.

**Recommended mental model — one universal two-line rule:**

1. **Line with text + `%c`** (`- [ ] Fix issue %c`, `Fix bug %c`, `x Fixed parser %c`):
   clipboard lines nest **one level beneath that line** (after any authored children of
   that line).
2. **Bare `%c` line** (`- %c`, `  - %c`, `@route+id %c`, `@route:id %c`, `@nb %c`,
   `%n %c`): clipboard lines **splice in place** at that line's depth with no wrapper
   bullet.

This rule aligns `%c` with `decisions:capture-bullets-mirror-the-task-block`,
`decisions:capture-task-directives-are-line-owned`,
`decisions:existing-task-links-carry-notes`, and `decisions:mac-capture-is-a-thin-client`.
Because Bob Mac Capture already authorizes live clipboard reads and pasteboard polling
from any `directive: "clip"` span (`CaptureModels.swift:458`) and renders `BlockDiffCard`
plus `ClipCardView` on every item kind (`CapturePanelView.swift:5121`), most of the
visual magic works immediately once `bob-cli` moves `%c` to line ownership — with a
small, clean additive wire extension (`rendered_lines` and `clips[]`) making new-task
previews and multi-clip items genuinely crisp and honest.

---

## 1. What Exists Today — Ground-Truth Audit (Grammar 40)

Every capture form in `src/native/capture_language/model.rs` (all 23 `CaptureKind`
variants plus templates and list headers) was audited against `bob-cli` (`GRAMMAR_REVISION = 40`, `src/native/capture_language/mod.rs:98`) and `bob-mac-capture` (`origin/master`).

### 1.1 Context-by-Context Matrix Today

| # | Context / Capture Form | Example | Today's Behavior | Root Cause in Code |
| --- | --- | --- | --- | --- |
| 1 | New task (`Task`, `TaskWithBlockId`, `Pomodoro` with text, merge-in `T < @a+x`) — parent line | `Fix export @work %c` | Works; appends clip under task (or into `**Notes**` if task owns reqs) | `DirectiveScope::Item` → `ParsedCaptureText.clip` (`plan.rs:4222`, `reqs_new.rs:324`) |
| 2 | New task — `%c` on a child bullet (note, req, or drawer entry) | `Fix export @work`<br>`- [ ] Handles CRLF %c`<br>`- [ ] Add tests` | **Misplaces:** hoists `%c` to parent task (scooped into `**Notes**`, detached from `Handles CRLF`). A second `%c` fails `duplicate_capture_marker`. | `directive.rs:45, 1409` (`DirectiveScope::Item`, max 1 per item) |
| 3 | Single-note `@route+id <note>` / `@route+id#drawer <note>` | `@bob+gap-time Call Morgan %c` | Works; clip nests under `Call Morgan` | `CaptureKind::SubBullet` single-note path (`plan.rs:4219`) |
| 4 | Same-line requirement `@route+id [ ] <req> %c` | `@bob+gap-time [ ] Fix issue %c` | **Silent data-loss bug:** reads clipboard, writes attachment/snippet files on commit, renders `ClipCardView`, writes **no clipboard lines** to note! | `plan.rs:4862` calls `render_same_line_req_block` without `clip_plan` |
| 5 | Clipboard-only note `@route+id %c` / `@route+id#drawer %c` | `@bob+gap-time %c` | Works; direct clipboard bullets under task/drawer, no wrapper | Dedicated `is_clip_note_capture` branch (`item.rs:3986`, `plan.rs:4244`) |
| 6 | Multi-note `@route+id` / `@route+id#drawer` with bullets (notes, reqs, drawers) | **Screenshot:**<br>`@bob+gap-time`<br>`- [ ] Fix issue %c` | **Refused (`multi_note_marker`):** `'%c' decorates a single note…` | `item.rs:3969`, `plan.rs:6431` reject item-wide `%c` on multi-note |
| 7 | Multi-target fanout `@a+x @b+y …` | `@a+x @b+y %c` vs<br>`@a+x @b+y\n- [ ] Fix %c` | Single-note & clip-only work; multi-note refused | Inherits `SubBullet` multi-note refusal |
| 8 | Existing-task Pomodoro link `@route:id` / `^route:id` (non-close, with or without bullets) | `@bob:gap-time %c` or<br>`@bob:gap-time\n- [ ] Fix %c` | **Refused (`invalid_pomodoro_link`):** `Pomodoro link capture cannot be combined with %c` | `item.rs:2143, 3283`, `editor_parse.rs:4262`, `plan.rs:6148` (`note_item.clip = None`) |
| 9 | Project note `@route^id@` / `@route:id@` (parent, task rows, reqs, bold sections) | `@bob^proj@ Title`<br>`- [ ] Task A %c`<br>`- **Research**\n  - %c` | **Refused (`invalid_project_note`):** `project-note capture cannot be combined with %c` | `item.rs:2170`, `editor_parse.rs:4300`, `project_note.rs:27` |
| 10 | Pomodoro close `x` & Past Pomodoro `x=` (inline or Work Log bullets) | `x Fixed bug %c` or<br>`x\n- 1 Fixed bug %c` | **Refused (`invalid_pomodoro_close` / `invalid_pomodoro_past`)** | `item.rs:2158, 2161`, `editor_parse.rs:4286`, `pomodoro_close.rs:630` |
| 11 | Task list (`@route` + bullets) / Section list (`@route#Sec` + bullets) | `@dev\n- Fix A %c\n  - detail %c` | First-level bullet works (one `CaptureItem` per bullet); nested child hoists to task; bare `- %c` refuses | `item.rs:1579`, `directive.rs:45` |
| 12 | Section bullet `@route#Section <text> %c` | `@notes#Ideas cool %c` | Parent line works; child bullet `- sub %c` hoists to parent | `CaptureKind::Bullet` |
| 13 | Pomodoro note `%n` | `remembered timeout %n %c` | Parent line with text works; child bullet hoists; bare `%n %c` refuses `missing_text` | `item.rs:686`, `plan.rs:5009` |
| 14 | Notebook note (`@nb`, `@nb#sec`, `@nb^id`, `@nb+id`) & `@nb` lists | `@nb Note %c`<br>`@nb Note\n- child %c`<br>`@nb+id %c` | Single note & list work; **2 bugs:** child bullet leaves literal `%c` in `child.body`; bodyless `@nb %c` / `@nb+id %c` writes an empty `- ` wrapper line | `notebook.rs:1245, 1876, 1900`, `notebook_note.rs:646, 828` |
| 15 | Notebook creation `@parent^id@ Summary %n` | `@dev^nvim@ Tips %n`<br>`- **Keys**\n  - %c` | **Refused (`notebook_create_unsupported`):** `notebook creation cannot be combined with %c` | `notebook.rs:2508` |
| 16 | Record Note create (`@dir/`, `@dir/^stem`) & update (`@dir/stem`) | `@eat/ Ramen`<br>`- Great broth %c`<br>`- **Photos**\n  - %c` | **Refused (`record_marker_unsupported`)** outside opaque `field:: value` (field values stay literal, `record.rs:884`) | `record.rs:1252`, `plan.rs:283-303` |
| 17 | Existing-task relationship-only (`@route+id &dep %c`) | `@body+ex &foo:bar %c` | **Refused (`relationship_needs_text`)** when bodyless | `item.rs:3535-3564`, `relate_existing.rs:464` |
| 18 | Existing-task snooze (`@route:id %z1530 %c`) | `@bob:gap-time %z1530 %c` | **Refused (`invalid_snooze`)** | `snooze.rs:173`, `item.rs:3250` |
| 19 | Templates (`%t`) | `Task {0} %c %t\n\nval` | **Refused (`template_clipboard`)** | `draft.rs:2508`, `capture_parse.rs:3095` |
| 20 | List headers (`@dev %c\n- a`) | `@dev %c\n- Task A` | **Refused (`list_header_marker`)** | `item.rs:763` |
| 21 | Pure action/control operators (`=`, `+N`, `++N`, `=/`, `=*`, `!note:id`, `@route+id!`, `@a+x > @b`, `@route:id=x`, `URL %l`, bare `@route` pull) | `= %c`, `!bob:a %c`, `@bob+a! %c`, `@a+x > @b %c` | **Refused** (note: bare `@dev %c` currently leaks into an inbox task titled literal `"@dev"` via `line.rs:113`) | `item.rs:2142-2175, 2802, 3972`, `transfer.rs:133` |

### 1.2 Three Pre-Existing `%c` Bugs Uncovered During Audit

Even before expanding `%c`, this audit found three concrete defects that should be fixed
as part of the work:

1. **Silent clipboard loss on same-line requirements (`src/native/capture/plan.rs:4843-4878`):**
   `@bob+gap-time [ ] Fix issue %c` parses without error, reads the clipboard, copies
   attachments/snippets into `img/`/`vid/`/`file/` on commit, returns `clip` in JSON, and
   shows `ClipCardView` in Mac Capture — yet `render_same_line_req_block(&parsed.body, &parsed.sub_bullets, &indent)` at `plan.rs:4862` ignores `clip_plan` completely, writing
   zero clipboard lines into the task block.
2. **Notebook child literal `%c` leak and empty wrapper bullet (`src/native/capture_language/notebook.rs:1245`, `src/native/capture/notebook_note.rs:646, 828`):**
   `notebook_sub_bullets` copies `authored.body` verbatim without stripping `%c`, so
   `@nb Note\n- child %c` both clips under `Note` *and* writes literal `%c` inside
   `child`. Separately, `notebook.rs:1900` admits bodyless `@nb %c` and `@nb+id %c`, but
   `notebook_note.rs:646` formats `-  [created::DATE]` and `notebook_note.rs:828` formats
   `\t- ` as empty wrapper lines above the clipboard lines.
3. **Completion menu unconditionally enables `%c` (`src/native/capture_complete/directives.rs:254-259`):**
   While `%n`, `%t`, `%l`, `%f`, `%s`, `%z`, `%p`, and `%o` all check `probe_refusal` /
   `task_directive_refusal`, `%c` hardcodes `"%c" => None` for every non-template draft.
   That is why the screenshot shows `%c Clip` as selectable right above the red refusal
   error, and why even `= %` or `!bob:foo %` offers `%c` as enabled.

---

## 2. Critique of the Plan & Justified Requirement Adjustments

### 2.1 Is Expanding `%c` a Good Idea?

**Yes — strongly so, provided we fix `%c`'s ownership model rather than merely
widening an item-level allowlist.**

A fair skeptical question to ask first is: *Bob Mac Capture is a native macOS text
editor — why not just press `Cmd+V` instead of expanding `%c`?*

Because `Cmd+V` cannot do six things that `%c` exists for:

1. **Vault attachment ingestion:** copying screenshots/videos/files into `img/`, `vid/`,
   and `file/` with `![[img/shot.png|400]]` embeds, SHA-256 deduplication, the attachment
   origin journal (`docs/attachments.md`), 50/95 MiB size safeguards, and `.gitignore`
   checks. Pasting a copied screenshot path with `Cmd+V` only inserts raw
   `/tmp/shot.png`.
2. **Snippet overflow protection:** long (>1,000 chars), >10-line, indented, blank-line,
   or fenced-code clipboards automatically save verbatim as
   `file/clip-YYYYMMDD-HHMMSS[-slug].md` and link cleanly. Pasting multi-line or indented
   text with `Cmd+V` violates Bob's strict 2-space capture bullet grammar
   (`invalid_child_line`).
3. **Counted clipboard history (`%c<N>`):** Alfred/Clipy history with live-clipboard
   agreement and provenance preview (`bob clipboard`).
4. **Live attachment previews:** `ClipCardView` thumbnails, video poster frames, duration
   badges, and file sizes before committing.
5. **Drawer-header defusal:** `task_text_escape::defuse_drawer_header` prevents copied
   `**Bold**` lines from turning into rogue task drawers.
6. **Headless CLI / stdin / tmux parity** (`bob capture`).

Meanwhile, Bob's capture language evolved dramatically over grammars 25–40: multi-note
`@route+id`, true-case bold drawers, nested task requirements, existing-task links
carrying notes, rich project notes, album record notes, notebooks, and Pomodoro close
Work Logs. Those are *exactly* the places where screenshots, stack traces, quotes, and
clips belong — yet `%c` stayed frozen in the old single-parent-item model.

### 2.2 Why a Shallow Expansion Would Fail

Simply removing refusal guards while keeping `DirectiveScope::Item` (`ParsedCaptureText.clip`)
would actively *degrade* intuition:

- On the screenshot (`@bob+gap-time\n- [ ] Fix issue %c`), an item-wide `%c` would file
  the clipboard as a loose note on `^gap-time` (scooped into `**Notes**`), completely
  detached from `- [ ] Fix issue`!
- On `@bob+gap-time\n- Note A %c\n- Note B`, `@bob^proj@ Title\n- [ ] Task A %c\n- [ ] Task B`,
  or `x\n- 1 Fixed A %c\n- 2 Fixed B`, an item-wide slot cannot represent which line
  owns the clipboard. That ambiguity is literally why
  `decisions:capture-bullets-mirror-the-task-block` originally rejected spreading `%c`
  over multi-note items.

Fixing ownership (moving `%c` from item-wide to **line-owned**) resolves the tension
cleanly and makes every newly unlocked context self-evident.

### 2.3 Justified Requirement Adjustments (Called Out Explicitly)

| ID | Adjustment | Rationale |
| --- | --- | --- |
| **ADJ-1** | **Move `%c` / `%c<N>` from item-owned to line-owned (`feat(capture)!`, `GRAMMAR_REVISION` 40 → 41).** | On `Fix bug\n- subnote %c`, clipboard now nests under `subnote` rather than hoisting to `Fix bug` (and on `Fix bug\n- [ ] Req %c`, it stays under `Req` instead of being scooped into `**Notes**`). This is an intentional breaking change in child-line `%c` semantics, aligned with `decisions:capture-task-directives-are-line-owned` and `decisions:capture-bullets-mirror-the-task-block`. |
| **ADJ-2** | **Add bare `- %c` / `  - %c` in-place splicing — and refuse bare `%c` in task-creating slots.** | Bare `- %c` inside drawers (`- **Screenshots**\n  - %c`), sections, req subtrees, or note lists splices clipboard lines at that bullet's exact depth with no wrapper bullet, giving full positional control. Refuse bare `- %c` where a bullet would mint a `#task` or req (`- [ ] %c`, first-level `@route^id@` project-note task slot, first-level `@route` task-list slot) and refuse nested bullets under a bare `- %c` (no single owner line). |
| **ADJ-3** | **Keep pure control operators, link-close, existing-task snooze, list headers, `%t` templates, and opaque record `field:: value` lines out of `%c`.** | "Many more contexts" should mean *every authored content-bearing context*, not control actions (`=`, `+N`, `++N`, `=/`, `=*`, `!note:id`, `@route+id!`, `@a+x > @b`, `@route:id=x`, `URL %l`) that have no text/note body, nor `%t` templates (intentional repetition guardrail) or YAML scalar record fields (opaque text, tested in `tests/cli/capture/record.rs:884`). |
| **ADJ-4** | **Allow multiple `%c` lines in one item (max 1 per physical line), sharing one `ClipSnapshot` and `ClipReservations`; defer history-slot indexing out of v1.** | Multiple bullets in one draft (e.g., `- Before %c` and `- After %c2`) work naturally with one live read, one max-count history read, and deduplicated attachment/snippet files. Per-slot indexing ("paste only history entry #2") is deliberately omitted from v1 — it is purely additive if ever wanted later, and avoids sigil collisions (`@`/`#`). |
| **ADJ-5** | **Also admit bodyless `%n %c` and `@route+id &dep %c` for symmetry.** | Completes the "bodyless `%c` splices direct notes" pattern alongside `@route+id %c`, `@route:id %c`, `@nb %c`, `@nb+id %c`, and `@eat/stem %c`. |
| **ADJ-6** | **Guard Record Notes against clipboard checkbox injection.** | `bob records check` forbids checkbox rows in record notes (`src/native/records/check.rs:444`). Clipboard lines landing in record notes should escape bullet-start checkboxes via `task_text_escape::escape_bullet_start_checkbox` (or refuse consistently like notebooks — see Open Question 1). |
| **ADJ-7** | **Extend JSON additively with `rendered_lines` and `clips[]` while keeping legacy `clip`.** | Prevents `CaptureCommandSuccess.previewBlockLines` (`CaptureModels.swift:6374`) from duplicating or mis-ordering child-line clipboard lines on uncovered new tasks, and lets `ClipCardView` show target labels (`→ Fix issue`) and deduplicated thumbnails for multi-clip items while remaining 100% backward-compatible with older Mac binaries. |

---

## 3. Architectural Alternatives Considered

| Dimension | Option A: Item-Wide Allowlist | Option B: Line-Owned `%c` + Bare `- %c` Splice **(Recommended)** | Option C: Mid-Line Inline Macro Expansion |
| --- | --- | --- | --- |
| **How it works** | Keep `DirectiveScope::Item`; remove refusals on multi-note, link, project, record, close | Promote `%c` to line-owned `Content` directive on every content line; bare `- %c` splices in place | Expand `%c` anywhere inside prose, titles, or `field:: value` |
| **Screenshot case** (`@bob+gap-time` / `- [ ] Fix issue %c`) | Misplaces clipboard into `**Notes**`, detached from `Fix issue` | Attaches clipboard directly beneath `- [ ] Fix issue` | Works for 1-line text; breaks on screenshots/multi-line/snippets |
| **Multi-bullet / drawer / project / close precision** | Cannot target a specific bullet, drawer, task row, or Work Log entry | Every line owns its own `%c`; bare `  - %c` populates any drawer/section directly | Collides with `printf "%c"`, URLs (`%c3%a9`), code, and YAML frontmatter |
| **Attachments, videos, snippets, `%c<N>`** | Full support | Full support, with shared `ClipSnapshot` & deduplicated files | Fundamentally mismatched with inline scalar positions |
| **Draft mirrors written Markdown** | Broken for multi-line items | Exact 1:1 mirror (`decisions:capture-bullets-mirror-the-task-block`) | Broken for multi-line clipboards |
| **Breaking surface** | None | Narrow, clear break (`GRAMMAR_REVISION` 40 → 41): child-line `%c` binds to its own line | Severe break across prose, URLs, and record field tests |
| **Verdict** | **Reject** — unintuitive and leaves core ambiguities | **Recommend** — intuitive, reliable, clean, and extensible | **Reject** — violates edge-sigil safety and duplicates `Cmd+V` |

---

## 4. Recommended Solution — Intuitive, Reliable, and Beautiful

### 4.1 Core Placement Model

```mermaid
---
title: "How does line-owned %c place clipboard lines?"
accTitle: "Item-wide versus line-owned percent-c placement"
accDescr: "Compares today item-wide hoisting of percent-c against proposed line-owned placement that nests under text lines and splices bare clip lines in place."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 210
---
flowchart TD
  subgraph TODAY["Today: item-wide %c"]
    direction TB
    T_Q{{"`**Single parent item?**`"}}
    T_HOIST["`**Hoisted to item slot**<br/>Child %c misplaces or drops`"]
    T_REF["`**Refused**<br/>Multi-note, link, project, record, close`"]
    T_Q -->|"Yes"| T_HOIST
    T_Q -->|"No"| T_REF
  end

  subgraph NEXT["Proposed: line-owned %c"]
    direction TB
    N_Q1{{"`**Content line?**`"}}
    N_Q2{{"`**Has line text?**`"}}
    N_NEST["`**Nest one deeper**<br/>Children of this line`"]
    N_SPLICE["`**Splice in place**<br/>No wrapper bullet`"]
    N_DIS["`**Refuse & disable**<br/>Operators, templates, bare reqs`"]
    N_Q1 -.->|"Yes"| N_Q2
    N_Q1 -.->|"No"| N_DIS
    N_Q2 -.->|"Yes"| N_NEST
    N_Q2 -.->|"Bare %c"| N_SPLICE
  end

  TODAY ~~~ NEXT

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class T_Q,N_Q1,N_Q2 decision
  class T_HOIST,T_REF,N_DIS risk
  class N_NEST,N_SPLICE outcome
  class N_Q1,N_Q2,N_NEST,N_SPLICE,N_DIS proposed

  style TODAY fill:none,stroke:#C0392B
  style NEXT fill:none,stroke:#2E7D4F
```

*Caption: Moving `%c` from item-wide hoisting to line-owned attachment replaces today's
refusals and silent child-line misplacement with one universal rule: body-bearing content
lines nest clipboard children one level deeper, while bare `%c` lines splice clipboard
lines in place with no wrapper bullet.*

**Lexical rules (unchanged edge grammar, updated scope):**
- `%c` / `%c<N>` stays an edge-only directive (`directive.rs:259`): it sits at either edge
  of any physical line (after the bullet prefix `- `/`  - ` on child lines, and after
  `[ ] ` on a same-line or child requirement? — specifically: on `- [ ] Fix issue %c`,
  `%c` is at the trailing edge; on `- %c`, `%c` is at both edges; mid-line `%c`, code
  spans, wikilinks, and `\%c` stay literal).
- **Duplicate rule:** at most **one** `%c` / `%c<N>` per physical line (`%c %c` on the
  same line refuses `duplicate_capture_marker`, label `directive (%c)`). Distinct
  physical lines in the same item may each carry `%c` / `%c<N>`.
- **Scope enum:** split `DirectiveScope` (`directive.rs:25`) into `Item` (`%n`, `%t`,
  `%l`), `Task` (`%s`, `%z`, `%p`, `%f`, `%o`), and **`Content`** (`%c`). Keep
  `%c` out of item-wide `directive::resolve` so multiple lines can carry `%c` without
  colliding, while still collecting every `%c` span and error (`%c0`, `%c01`, overflow)
  through the single lexer in `directive.rs`.
- **Child ordering:** on a body-bearing line that has *both* `%c` and authored nested
  bullets, authored children render before clipboard children (preserving
  `docs/capture.md:1278`). Users who want clipboard content *before* an authored sibling
  write a bare `- %c` bullet at the desired slot.

### 4.2 Exact Behavior Across Every Supported Context

Assuming live clipboard holds `/tmp/shot.png` (saved to `img/shot.png`) or `"trace line"`:

#### A. Multi-note `@route+id` / `@route+id#drawer` (The Screenshot Case!) & Fanout `@a+x @b+y`

```text
@bob+gap-time
- [ ] Fix issue %c
- **Screenshots**
  - %c
```

Writes under `^gap-time` in `bob.md`:

```markdown
- [ ] #task Gap time ... ^gap-time
	- [ ] Fix issue
		- ![[img/shot.png|400]]
	- **Screenshots**
		- ![[img/shot.png|400]]
```

- **Same-line requirement (`@bob+gap-time [ ] Fix issue %c`):** fixes the silent-drop bug
  in `plan.rs:4862` — writes `- [ ] Fix issue` with `\t- ![[img/shot.png|400]]` beneath it.
- **Parent-line `%c` + bullets (`@bob+gap-time %c\n- [ ] Fix issue`):** parent `%c` files
  as direct clipboard notes on `^gap-time` (routed into `**Notes**` because a req is
  present); bullets file normally.
- **Glued drawer multi-note (`@bob+gap-time#research\n- Idea A %c\n- %c2`):** `Idea A`
  files into `**Research**` with its clip nested; `- %c2` splices directly into
  `**Research**`.
- **Drawer header shorthand (`- **Screenshots** %c` / `- #screenshots %c`):** nests
  clipboard directly inside `**Screenshots**` (satisfies non-empty drawer; equivalent to
  `- **Screenshots**\n  - %c`).
- **Multi-target fanout (`@a+x @b+y\n- [ ] Fix %c`):** fans out cleanly; one clipboard
  read, shared saved attachment/snippet path across targets.
- **Existing-task relationship + clip (`@body+ex &foo:bar %c`):** adds the prerequisite
  and files clipboard notes directly under `^ex` (consistent with `@body+ex &foo:bar\n- note`).

#### B. Existing-Task Pomodoro Links (`@route:id` / `^route:id`, Non-Close)

Builds directly on `decisions:existing-task-links-carry-notes` (`plan.rs:6125`):

- `@bob:gap-time %c` (or `@bob:gap-time= %c`): links (and starts) `^gap-time` in today's
  Pomodoro, then files clipboard notes directly under `^gap-time` (into `**Notes**` if
  `^gap-time` owns reqs).
- `@bob:gap-time\n- [ ] Fix issue %c`: links `^gap-time`, then delegates child bullets
  (with their per-line clips!) to `plan_multi_note_sub_bullet_item`.
- Link-close forms (`@route:id=x %c`, `^route:id=x %c`) remain refused (aligned with
  refusing child bullets on link-close).

#### C. New Tasks, Task Lists, Section Bullets, Merge-In, and Pomodoro Notes

- **New task child bullet:**
  ```text
  Fix export @work
  - [ ] Handles CRLF %c
  - [ ] Add tests
  ```
  Writes `- [ ] Handles CRLF` with `\t\t- <clip>` inside `Handles CRLF`'s subtree —
  **not** scooped into `**Notes**`. Meanwhile `Fix export @work %c\n- [ ] Handles CRLF`
  (parent-line `%c`) keeps scooping loose clipboard notes into `**Notes**`, preserving
  `tests/cli/capture/reqs_new.rs:324`.
- **Bare `- %c` under a new task or req:** splices at that depth (`Fix export @work\n- %c\n- see ticket` puts clip *before* `see ticket`).
- **Task list (`@dev\n- Fix A %c\n  - detail %c`):** parent bullet nests clip under
  `Fix A`; nested `detail %c` nests clip under `detail`; nested `  - %c` splices directly
  under `Fix A`. Bare first-level `- %c` under `@dev` is refused (a task list creates
  `#task` rows).
- **Section list (`@notes#Ideas\n- %c`):** allowed! Splices clipboard lines directly as
  section bullets under `## Ideas`.
- **Pomodoro note (`%n`):** `remembered timeout %n %c` nests under the note; child
  bullets support `%c` / `- %c`; bare `%n %c` writes clipboard lines directly as Pomodoro
  notes with no wrapper bullet.

#### D. Project Notes (`@route^id@` and `@route:id@`)

```text
@bob^clip-everywhere@ Expand clip contexts
- [ ] Wire line-owned clips %c
- [ ] Update Mac preview
  - [ ] Deduplicate thumbnails %c2
- **Research**
  - %c
```

- **Parent line (`@bob^id@ Title %c`):** files clipboard lines into the new project
  note's `## Notes` section (created if absent, merged if `- **Notes**` was authored),
  matching `task_block_layout.rs:24` (`^prj` notes home is `## Notes`).
- **Task row (`- [ ] Wire line-owned clips %c` or `- Wire line-owned clips %c`):**
  attaches clipboard as children of that `## Tasks` row (canonicalized into that row's
  `**Notes**` drawer if the row also owns requirements, via `canonicalize_task_row`).
- **Nested req or note under a task row (`  - [ ] Sub-req %c`, `  - Context %c`,
  `  - %c`):** nests under that line or splices at that depth.
- **Bold section (`- **Research**\n  - Link %c` or `- **Research**\n  - %c` or
  `- **Research** %c`):** writes under `## Research`.
- **Refused positions inside a project note:** move bullets (`- ^a %c`, `- :a %c`,
  `- ^^ %c` → `move_bullet_marker`) and bare first-level `- %c` (refused so clipboards
  never accidentally mint `#task` rows under `## Tasks`).

#### E. Record Notes — Create (`@dir/`, `@dir/^stem`) and Update (`@dir/stem`)

```text
Ramen Nagi @eat/
- status:: liked
- category:: Ramen
- Great tonkotsu broth %c
- **Photos**
  - %c
```

and updates:

```text
@sase_blog_zettel/capture-design %c
```

- **Parent line (`Title @eat/ %c`, `@eat/ramen-nagi %c`):** appends clipboard lines as
  ordinary bullets in `## Notes` (dated if `dated_notes: true`).
- **Ordinary note bullet (`- Great broth %c`, `- %c`):** nests clipboard as children of
  `Great broth` or splices into `## Notes`.
- **Bold section (`- **Photos**\n  - %c`, `- **Photos**\n  - Caption %c`,
  `- **Photos** %c`):** writes clipboard lines under `## Photos`!
- **Field lines (`- location:: %c`):** remain **opaque literal text** (`in_field_values`
  in `record.rs:1267`), preserving `tests/cli/capture/record.rs:884` and never corrupting
  YAML frontmatter.

#### F. Notebooks (`@nb`, `@nb#sec`, `@nb^id`, `@nb+id`, `@nb` Lists, and `@parent^id@ %n`)

- **Single note / sub-note:** parent line and child bullets both support `%c` and `- %c`
  (fixing the `notebook_sub_bullets` literal-`%c` leak).
- **Bodyless `@nb %c` / `@nb#Git %c` / `@nb+id %c`:** fixes `notebook_note.rs:646, 828` so
  no empty `- ` wrapper is emitted — `@nb %c` stamps each clipboard line as a top-level
  note (`- <line> [created::DATE]`), and `@nb+id %c` writes direct unstamped sub-note
  bullets (`\t- <line>`).
- **Notebook lists (`@nb\n- %c` or `@nb\n- #Git\n  - %c`):** splices clipboard lines as
  stamped notebook notes (in top region or `## Git`).
- **Notebook creation (`@parent^id@ Summary %n`):** parent-line `%c` seeds top-level
  notes; seed bullets (`- Tip %c`, `- %c`, `- **Keys**\n  - %c`) attach/splice clipboard
  content into the brand-new notebook's body!
- Existing checkbox refusal (`notebook_holds_no_tasks`) continues to guard the rendered
  block.

#### G. Pomodoro Close (`x`) and Past Pomodoro (`x=`) Work Logs

```text
x
- 1 Wired line-owned clips %c
- 2 Fixed Mac preview
  - %c2
```

- **Inline (`x Fixed parser %c`, `x 2 Fixed parser %c`, `x * Reviewed %c`):** attaches
  clipboard lines as nested `WorkLogNode` children under the stamped Work Log entry.
- **Work Log bullets (`- 1 Fixed parser %c`, `- Fixed parser %c`, `- * Reviewed %c`):**
  attaches clipboard lines as nested `WorkLogNode` children (after any authored `  - `
  details).
- **Detail bullets (`  - benchmark %c`, `  - %c`):** nests under `benchmark`, or splices
  directly as detail bullets of the owning Work Log entry.
- **Bare close / bare bullet (`x %c`, `- 1 %c`, `- * %c`):** writes each clipboard line
  as a stamped Work Log entry on the resolved worked task(s); refuses via existing
  no-worked-task guard on `x0 %c`.
- **Session chains (`+2 x Fixed parser %c =`):** works automatically because
  `session_chain_tokens` splits the chain before item parsing.
- **Past `x=` with all-link tail (`x=3 @bob:a @bob:b`):** child Work Log bullets below
  it support `%c`; placing `%c` on the all-link tail line itself refuses with teaching
  copy (`put %c on a Work Log bullet beneath x=`).

### 4.3 Complete Refusal Matrix (Contexts That Stay Refused)

Every refused context produces the **same message** in `bob capture`, `bob capture-parse`,
and `bob capture-complete` (as a disabled row):

| Refused Context | Example | Code | Teaching Copy |
| --- | --- | --- | --- |
| Pure Pomodoro operators | `= %c`, `+2 %c`, `++2 %c`, `=/ %c`, `=* %c` | `invalid_pomodoro_*` | Existing `"Pomodoro <op> cannot be combined with %c; capture the <op> alone"` |
| Task complete / explicit toggle / link-close | `!bob:a %c`, `@bob+a! %c`, `@bob:a=x %c` | `invalid_task_complete` / `unsupported_explicit_toggle` / `invalid_pomodoro_link` | Existing single-action refusals |
| Transfer (`>`) | `@a+x > @b %c` | `transfer_extra_text` | Existing `"a > line takes one destination and nothing else…"` |
| Existing-task snooze | `@bob:a %z1530 %c` | `invalid_snooze` | Existing `"an existing-task snooze takes no `%c`…"` |
| Listen ref | `https://… %l %c` | `directive_not_applicable` | Existing `"`%l` queues companion audio for a bare URL"` |
| Templates | `Task {0} %c %t\n\nval` | `template_clipboard` | Existing `"a template can't capture the clipboard: `%c` would repeat once per row"` |
| List header | `@dev %c\n- a` | `list_header_marker` | `"put `%c` on each bullet that should clip the clipboard, not the list header"` |
| Bare task-creating bullet | `@dev\n- %c` or `@bob^id@ T\n- %c` | `empty_child_after_markers` | `"a task bullet needs its own text; add text before `%c` to attach clipboard children"` |
| Bare requirement bullet | `- [ ] %c` | `empty_child_after_markers` | `"a requirement needs its own text; add text before `%c` to attach clipboard context beneath it"` |
| Bare `- %c` with nested children | `- %c\n  - detail` | `clip_bullet_nested` | `"a bare `- %c` splices clipboard lines in place and takes no nested bullets; add bullet text (`- Note %c`) to nest children"` |
| Move bullet in project note | `@bob^id@ T\n- ^a %c` | `move_bullet_marker` | Existing move-bullet marker refusal |
| Same-line duplicate | `Fix bug %c %c2` | `duplicate_capture_marker` | Existing `"a directive (%c) may appear on only one line…"` → updated to `"may appear only once on a line"` |

### 4.4 Reliability & Transaction Safety Invariants

1. **Single batch clipboard read (`ClipSnapshot`):**
   Update `ClipSnapshot::for_batch` (`src/native/capture/plan.rs:170`) to collect the
   maximum requested count across *every* clip site in the batch: parent `clip`,
   `sub_bullets[*].clip`, `RecordNoteIntent` / `RecordNoteLine` clips, and
   `PomodoroCloseSpec.log` / detail clips. Every `%c` in the batch sees the exact same
   live clipboard; every `%c<N>` slices the first `N` entries of one agreed history read;
   drafts with only `%c` never touch clipboard history.
2. **Atomic multi-plan persistence & rollback (`commit.rs:146`):**
   Replace `PlannedCaptureItem.clip_plan: Option<ClipPlan>` with
   `clip_plans: Vec<ClipPlan>` (all built against the batch's shared `ClipReservations`).
   - Duplicate attachment or snippet content across multiple lines in one item (or across
     items/fanout targets) reserves one vault path once.
   - `save_clip_plans` saves every file in `clip_plans` and rolls back *every* newly
     created file if any save or note write fails.
   - Origin-journal appends (`src/native/attachments/journal.rs`) deduplicate by saved
     path so one physical copy logs one origin event.
3. **Never touch the pasteboard on refused parses or during completion:**
   - `bob capture` validates all items before `ClipSnapshot` performs any clipboard read.
   - `bob capture-complete` never invokes `capture_clip::read_clipboard()` or history
     providers (only config metadata if checking whether history is `off`).
   - `bob capture --dry-run --no-clip` renders `status: "not_read"` placeholders for
     every clip site; real capture with `--no-clip` refuses with `clip_not_read`.
4. **`--clip` CLI flag semantics:**
   `-c, --clip` injects `ClipRequest::Current` onto the parent line of any item that
   carries no `%c` on *any* line (never double-clipping an item whose child line already
   has `%c`), and respects the same refusal matrix as parent-line `%c`.
5. **Layout & escaping integrity:**
   - Every clipboard line continues to pass through `defuse_drawer_header` so pasted
     `**Title**` text never spawns a rogue drawer.
   - Clipboard children nested beneath a requirement stay inside that requirement's
     subtree; loose parent/top-level clipboard notes on a req-owning task route into
     `**Notes**` cleanly via `canonicalize_new_req_block` / `plan_sub_bullet_capture`.
   - Record notes protect against `bob records check` checkbox violations (see ADJ-6).

### 4.5 Beautiful Completion & Mac Capture Preview UX

1. **Honest, context-aware `%c` completion (`src/native/capture_complete/directives.rs`):**
   - Route `%c` through `probe_refusal(request, "%c")` plus a same-line duplicate check
     (`has_other_clip_on_line`), eliminating lying enabled rows on refused contexts.
   - Keep Stage-1 `%c` with `continuation: None` (like `%o`), so `Tab` accepts `%c` and
     closes the popover in one keystroke. When the user continues typing digits (`%c2`,
     `%c0`, `%c01`), validate via `classify_completion_token` so invalid counts and
     `clipboard_history: off` show their exact teaching refusal right inside the popover.
   - Replace static `"Paste clipboard content"` with zero-I/O, context-aware copy that
     teaches *exact placement*:
     - Body-bearing bullet: `Attach clipboard beneath this requirement` / `…beneath this bullet`
     - Bare `- %` / `  - %`: `Insert clipboard here` (`Splices clipboard lines at this bullet with no wrapper.`)
     - `@route+id %` / `@route:id %`: `Attach clipboard as notes on ^id`
     - `@route^id@ Title %`: `Seed ## Notes from clipboard`
     - `x … %` / Work Log bullet: `Attach clipboard to Work Log`
     - Record note bullet / bold section: `Attach clipboard to record note` / `Insert clipboard into ## Section`
   - Ensure the `\` → `%` sigil alias (`capture_language/rewrite.rs`) works at every newly
     supported bullet/Work-Log/record/project-note position so typing `- [ ] Fix issue \`
     opens the directive menu without leaving home row.
2. **Exact-placement preview + rich `ClipCardView` in Bob Mac Capture:**
   - **Live clipboard authorization & polling already work automatically** once
     `capture-parse` emits `SpanKind::Directive` (`directive: "clip"`) on the new
     positions (`CaptureModels.swift:458`, `CapturePanelModel.swift:21304, 23157`) —
     *provided* `capture-parse` suppresses `directive: "clip"` on spans covered by an
     error diagnostic so refused drafts never poll the pasteboard.
   - **Fix `previewBlockLines` honestly via additive `rendered_lines`:**
     When an uncovered item (new task, section bullet, Pomodoro note) carries child-line
     clips or req-canonicalized `**Notes**` placement, `bob` emits additive
     `rendered_lines: Vec<String>` (omitted when identical to the legacy concatenation).
     `CaptureCommandSuccess.previewBlockLines` prefers `renderedLines` when present, so
     new-task previews show clipboard lines at their exact indented home with zero
     duplication.
   - **Target-labeled `ClipCardView` via additive `clips[]`:**
     Keep legacy singular `clip: Option<ClipOutput>` (for 1 clip, byte-identical to
     today; for multiple clips, an aggregate preserving all deduplicated attachments so
     un-upgraded Mac binaries still show thumbnails). Add additive `clips: Vec<ClipTargetOutput>`:
     ```json
     {
       "target": "Fix issue",
       "placement": "child",
       "clip": { "status": "read", "mode": "attachments", "...": "..." }
     }
     ```
     In `CaptureClipPresentation.swift` & `ClipCardView.swift`:
     - When `target` is present on a single clip, render a quiet destination arrow right
       in the card header: `Clipboard · 1 image → Fix issue` (or `→ **Screenshots**`,
       `→ ## Notes`, `→ Work Log`).
     - When an item has 2+ clips, show one compact grouped card listing each target slot
       and **deduplicating image thumbnails / video posters** by `saved` path so the
       preview stays crisp and uncluttered even when two bullets reference the same
       screenshot.
   - **CLI human output (`src/native/capture/output.rs`):**
     When `rendered_lines` is present, print it once (exact indented block) instead of
     printing `sub_bullets` followed by `clip.lines` separately, then print the compact
     history provenance summary and file confirmations (`saved img/shot.png`, `reused …`).

---

## 5. Cross-Repo Implementation Blueprint & Phasing

### 5.1 Affected Modules

- **`bob-cli` (grammar & planner — source of truth):**
  - `src/native/capture_language/directive.rs`: add `DirectiveScope::Content` for `%c`; add `line_clip_request(occurrences, line_start, line_end)` with same-line duplicate check; exclude `%c` from item-wide `resolve()`.
  - `src/native/capture_language/model.rs`: add `clip: Option<ClipRequest>` to `AuthoredSubBullet`, `CloseLogEntry` (plus `CloseLogDetail`), `RecordNoteIntent`, and `RecordNoteLine`; bump `GRAMMAR_REVISION` 40 → 41 (`src/native/capture_language/mod.rs:98`).
  - `src/native/capture_language/item.rs`, `drawer_bullet.rs`, `editor_parse.rs`: bind `%c` per physical line; keep bare `- %c` as real bullets (never masked into empty placeholders); remove refusals for multi-note `SubBullet`, non-close `PomodoroLink`, `ProjectNote`, `PomodoroClose`/`PomodoroPast` Work Logs, bodyless `%n %c`, and `@route+id &dep %c`; enforce new bare-task / bare-req / nested-under-bare-clip refusals.
  - `src/native/capture_language/notebook.rs` & `src/native/capture/notebook_note.rs` & `notebook_create.rs`: strip per-line `%c` in `notebook_sub_bullets`; fix bodyless `@nb %c` / `@nb+id %c` wrapper bug; wire `clip_reservations` + `clip_snapshot` into `plan_notebook_create_item`.
  - `src/native/capture_language/record.rs` & `src/native/capture_record.rs` & `src/native/capture/record_note.rs`: allow `%c` outside opaque `field_value_ranges`; thread `clip_reservations` + `clip_snapshot` into `plan_record_create_item` and `plan_record_update_item`.
  - `src/native/capture/plan.rs`, `project_note.rs`, `capture_project_note.rs`, `pomodoro_close.rs`, `pomodoro_past.rs`, `commit.rs`, `output.rs`: scan all clip sites in `ClipSnapshot::for_batch`; switch `PlannedCaptureItem.clip_plan` to `clip_plans: Vec<ClipPlan>`; fix `render_same_line_req_block` (`plan.rs:4862`); render per-line clips in `render_authored_sub_bullets`, `render_existing_req_groups`, `render_nested_sub_bullets`, `plan_multi_note_sub_bullet_item`, `plan_link_note_bullets`, `render_project_note`, and `WorkLogNode` builders; emit additive `rendered_lines` and `clips[]`.
  - `src/native/capture_complete/directives.rs` & `src/native/capture_language/rewrite.rs`: wire `%c` into `probe_refusal`, same-line duplicate guard, `%c<N>` validation, context-aware placement copy, and `\` → `%` coverage on all admitted positions.
  - `docs/capture.md`, `docs/reference/cli/capture-parse.md`, `sase/memory/decisions/` (new record `capture-percent-c-is-line-owned`, partial-supersede backlinks on `capture-bullets-mirror-the-task-block`, `capture-sigils-say-where-what-how`, and `existing-task-links-carry-notes`).
- **`bob-mac-capture` (thin client, gated by macOS CI):**
  - `Sources/CaptureCore/CaptureModels.swift`: decode additive `rendered_lines` (preferred by `previewBlockLines`) and `clips[]` (`CaptureClipTarget`).
  - `Sources/CaptureCore/CaptureClipPresentation.swift` & `Sources/BobMacCapture/ClipCardView.swift`: render optional `→ <target>` header suffix and grouped multi-clip cards with deduplicated attachment thumbnails/posters.
  - `Tests/CaptureCoreTests/CaptureClipPresentationTests.swift` + hosted preview tests.

### 5.2 Suggested Phasing

1. **Phase 1 — Line-owned `%c` core + bug fixes (`feat(capture)!`, grammar 41):**
   `DirectiveScope::Content`, per-line `clip` on `ParsedCaptureText` and `AuthoredSubBullet`,
   `ClipSnapshot` batch scan, `Vec<ClipPlan>` atomic save/rollback, same-line req bug fix,
   multi-note `SubBullet`, non-close `PomodoroLink`, new tasks/lists/section bullets,
   bodyless `%n %c`, and `@route+id &dep %c`. *(Immediately solves the screenshot and all
   task/note workflows!)*
2. **Phase 2 — Project Notes, Record Notes, Notebooks, and Pomodoro Close/Past Work Logs:**
   Per-line `%c` in `ProjectNote`, `RecordNote`/`RecordUpdate`, `NotebookNote`/
   `NotebookSubNote`/`NotebookCreate` (plus both notebook bug fixes), and
   `PomodoroClose`/`PomodoroPast`.
3. **Phase 3 — Completion honesty, context-aware copy, `\` alias, and additive JSON:**
   `probe_refusal` for `%c`, `%c<N>` completion validation, placement-aware summaries,
   `rendered_lines` + `clips[]`, CLI human output, docs, and decision records.
4. **Phase 4 — Bob Mac Capture polish (macOS CI):**
   `renderedLines` in `previewBlockLines`, `→ target` header pill, multi-clip grouped
   `ClipCardView` with deduplicated thumbnails, and fixture/hosted tests.

*Release-train note (`decisions:bob-cli-releases-ride-a-daily-train`):* Land Phases 1–3
together (or ensure Phase 1 carries the single `!` grammar-41 break) so clients cross
one clean grammar revision boundary.

### 5.3 High-Value Verification Matrix

- Screenshot regression: `@bob+gap-time\n- [ ] Fix issue %c` (text, multi-line, image,
  video, snippet, `%c3` history, and `--dry-run --no-clip`).
- Same-line req regression: `@bob+gap-time [ ] Fix issue %c` writes clipboard lines to
  disk (proving the pre-existing silent-drop bug is fixed).
- Req canonicalization parity: `Fix bug %c\n- [ ] Req` → `**Notes**`, whereas
  `Fix bug\n- [ ] Req %c` → child of `Req` (not scooped).
- Bare `- %c` splicing in drawers (`- **Screenshots**\n  - %c`), project sections,
  record sections, notebook sections, req subtrees, and bare `%n %c`, `@nb %c`,
  `@nb+id %c` (no empty wrapper bullets).
- Multi-clip atomicity: two lines with `%c` and `%c2` in one item share one live read,
  one history read, one saved file for identical attachments, and roll back *all* created
  files if a later item fails.
- Refused-context purity: `= %c`, `!bob:a %c`, `@bob+a! %c`, `%t` template, `- [ ] %c`,
  `- %c\n  - child`, and `@dev\n- %c` never read the clipboard and appear disabled in
  `bob capture-complete` with matching copy.
- Record field opacity: `- location:: %c` stays literal text (existing `record.rs:884`).
- Work Log clips: `x Fixed bug %c`, `x\n- 1 Fixed %c\n- 2 Other %c2`, `x * Shared %c`,
  `+2 x Fixed %c =`.

---

## 6. Open Questions for Bryan

1. **Clipboard checkboxes inside Record Notes:** Should a clipboard containing `- [ ] foo`
   inside `@eat/ Ramen %c` **escape** the checkbox to `\[ ] foo` (using
   `task_text_escape::escape_bullet_start_checkbox`, so capture always succeeds and
   `bob records check` stays green) or **refuse** with a teaching error like notebooks
   (`notebook_holds_no_tasks`)? *(Recommendation: escape via
   `escape_bullet_start_checkbox` in record notes — pasting an excerpt that happens to
   start with `[ ]` shouldn't block capturing a record, whereas notebooks have an
   established explicit refusal contract.)*
2. **Drawer/section header shorthand (`- **Screenshots** %c` / `- #screenshots %c`):**
   Should `%c` on a bold drawer/section header line act as shorthand for nesting
   `- **Screenshots**\n  - %c`, or should drawer/section headers continue requiring a
   nested `  - %c` line? *(Recommendation: support `- **Screenshots** %c` as clean
   shorthand — it follows the universal "text line nests children beneath it" rule and
   mirrors `@route+id#screenshots %c`.)*
3. **Bare `x %c` (no Work Log text on the close line):** Should `x %c` log each clipboard
   line as a stamped Work Log entry on the default worked task (symmetric with
   `@route+id %c` and `%n %c`), or require explicit Work Log text / bullets (`x Fixed %c`
   or `x\n- 1 %c`) to guard against accidental clipboard dumps on close?
   *(Recommendation: allow `x %c` — you explicitly typed `%c` on `x`, and Mac Capture
   live preview shows the exact stamped Work Log diff before Return.)*
4. **History-slot indexing later (e.g., clip #2 only):** Once multiple lines in one draft
   can each carry `%c`, is putting *different* clipboard history entries on different
   bullets (`clip #1` on bullet A, `clip #2` on bullet B) a workflow you expect to want
   soon? *(Keeping it out of v1 is clean and additive; if you want it soon, we should
   reserve a clean spelling like `%c.2` now before finalizing docs.)*

---

## 7. Sources & Provenance

- **Screenshot:** `~/tmp/screenshots/20261201_083916.png` (Bob Mac Capture showing
  `@bob+gap-time` / `- [ ] Fix issue %c`, enabled `%c` completion row, and
  `multi_note_marker` preview refusal).
- **Governing SASE decisions consulted (`sase memory read`):**
  `decisions:capture-sigils-say-where-what-how`,
  `decisions:capture-bullets-mirror-the-task-block`,
  `decisions:capture-task-directives-are-line-owned`,
  `decisions:capture-percent-o-writes-off`,
  `decisions:existing-task-links-carry-notes`,
  `decisions:task-reqs-are-met-with-their-task`,
  `decisions:drawers-keep-their-names`,
  `decisions:notebook-routes-write-notes`,
  `decisions:fresh-confirms-at-birth`,
  `decisions:mac-capture-is-a-thin-client`,
  `decisions:bob-cli-releases-ride-a-daily-train`.
- **Prior research consulted (`sase artifact read`):**
  `research:202611/capture_percent_how_family/capture_percent_how_family.md`.
- **Codebase verified (`bob-cli` grammar 40):**
  `src/native/capture_language/{directive,item,line,model,drawer_bullet,record,notebook,close_log,completion,editor_parse,transfer,draft,rewrite}.rs`,
  `src/native/capture/{plan,project_note,record_note,notebook_note,notebook_create,pomodoro_close,sub_bullet,commit,output,task_blocks}.rs`,
  `src/native/capture_complete/directives.rs`, `src/native/capture_clip/{plan,render,model}.rs`,
  `src/native/task_block_layout.rs`, `src/native/task_text_escape.rs`, `docs/capture.md`,
  and tests under `tests/cli/capture/` and `src/native/capture_language/tests/`.
- **Linked repo verified (`bob-mac-capture` `origin/master`):**
  `Sources/CaptureCore/{CaptureClipPresentation,CaptureModels}.swift`,
  `Sources/BobMacCapture/{ClipCardView,BlockDiffCard,CapturePanelView,CapturePanelModel}.swift`.
- **Diagram verification:** rendered and visually inspected with `@mermaid-js/mermaid-cli@12.0.0`
  under the strict PDF-mirroring config (`664.2 × 1036 px`, fit scale `86.2%`, above the
  75% PDF legibility floor).
