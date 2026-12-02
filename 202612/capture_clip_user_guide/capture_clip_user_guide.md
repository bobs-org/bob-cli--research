# `%c` lands where you type it: a hands-on guide

> **Request:** Write a user guide for end-to-end testing and getting the most out of the
> new capture-panel `%c` behavior from epic `bob-cli-sr` ("Line-owned %c: the clipboard
> lands where you type it"). Keep it concise and easy to follow, with good visuals.

**How this was verified.** Every placement, refusal, and contract below was run against
`bob` built from bob-cli `54a01d9b` (grammar 42) in a scratch vault with a scripted
clipboard. The bundled [`clip_e2e.sh`](clip_e2e.sh) replays all of it: 26 of 27 checks
pass, and the one failure is a real bug (see [Rough edges](#8-rough-edges-found-while-testing)).

| Status on 2026-12-02 | Phases |
| --- | --- |
| ✅ **Shipped in bob-cli master** | `bob-cli-sr.1`–`.3` and `.5`–`.11`: one placement resolver, grammar-41 line ownership, existing tasks and links, notebooks, projects, Work Logs, records, `preview_rows`, `clips[]`, the stale-clipboard guard |
| ✅ **Shipped in Bob Mac Capture** (`53155504`) | `bob-cli-sr.4`: the preview draws Bob's exact rows with clip rows tinted, and a coded refusal shows once, with Copy Diagnostic and no Retry |
| ⏳ **In flight** | `bob-cli-sr.12`: the `%c` menu row names the destination, and clip rows in existing-task cards get tinted · `bob-cli-sr.13`: a grouped Clip card on the Mac, and the Mac sends the preview's digest on submit · `bob-cli-sr.14`: the decision record |

## Bottom line

- **One rule:** `%c` files the clipboard beneath the line you type it on. A bullet holding
  only `%c` is a **slot**, and the clipboard rows take its place.
- **The screenshot draft now works.** `@bob+gap-time` ⏎ `- [ ] Fix issue %c` adds the
  requirement with the evidence nested under it. That includes image paths, which are
  saved to `img/` and embedded.
- **You can use `%c` on several lines of one item.** A draft can carry `%c` on one line
  and `%c3` on another. Bob reads the clipboard once and shares that read.
- **Lines that write nothing refuse before Bob reads the clipboard.** The `%` menu row,
  `capture-parse`, the preview, and the commit all refuse with the same code.
- **Update `bob` before you test.** The `bob` on apollo predates `4cf55774` and still
  refuses the screenshot draft. Current master (`c4ae66b4`) does not compile, for an
  unrelated reason. Build `54a01d9b` for now. See [Step 0](#step-0--preflight-1-minute).

## 1. The rule in one picture

![Flowchart: a %c alone on a bullet is a slot; otherwise the clip nests under its own line if that line writes a block, and is refused before any clipboard read if it does not](where_clip_lands.png)

*Figure 1. Where a clip lands depends only on its own line. Slots replace the bullet,
and lines that write a block take the clip as children after their own typed children.
Lines that write nothing are refused before the clipboard is touched.*

The `%` family now has three scopes, one sentence each:

| Scope | Tokens | Sentence |
| --- | --- | --- |
| Item | `%n` `%t` `%l` | Shapes the whole item. |
| **Content** | **`%c` `%c<N>`** | **Lands where you type it.** |
| Task | `%f` `%s` `%z` `%p` `%o` | Configures the task its line writes. |

`%c<N>` is a **count**, not an index: `%c3` takes the live clipboard plus the two newest
history entries. You get one `%c` per line, on as many lines as you like.

## 2. What you'll see in the panel

![Schematic of the capture panel: a two-site draft whose preview shows clip rows tinted with a clipboard glyph at their real depth, and a refused list-header draft showing one coded sentence with Copy Diagnostic and no Retry](panel_preview_schematic.png)

*Figure 2. Schematic built from Bob's real dry-run output. Clip rows are tinted and sit
exactly where they will be written. A refusal appears once, with no Retry button,
because retrying a grammar refusal cannot help.*

- **New blocks** (new tasks, list and section bullets, notes) show Bob's `preview_rows`.
  Clip rows are tinted, the first row of each run has a clipboard glyph, and VoiceOver
  reads "clipboard:" before them.
- **Edits to existing tasks** (the screenshot draft) show the task's block-diff card with
  the clip row nested in place. That card does not tint clip rows yet; `bob-cli-sr.12`
  and `bob-cli-sr.13` add the tint.
- **The Clip card** still appears under each item, holding thumbnails and history
  provenance. Until `bob-cli-sr.13` lands, it repeats the lines and is not yet grouped
  per target.
- **Live refresh.** While the panel is key and the draft has a `%c`, copying something
  new refreshes the preview within about a second.

## 3. Placement cheat sheet

The clipboard in every row below was `thread panicked at src/parser.rs:42`.

| You type | The clip lands | ✓ |
| --- | --- | --- |
| `@work Fix flaky parser %c` | under the new task | ✅ |
| `@work Fix flaky parser` ⏎ `- repro steps %c` | under **repro steps**, not the task (the [one change](#4-the-one-behavior-change)) | ✅ |
| `@work Fix flaky parser` ⏎ `- context:` ⏎ `- %c` | **slot**: replaces the `- %c` bullet | ✅ |
| `@work Fix parser %c` ⏎ `- [ ] Add test` | into a Bob-made `- **Notes**` drawer (the preview shows it too) | ✅ |
| `@bob+gap-time` ⏎ `- [ ] Fix issue %c` | under the new requirement (**the screenshot draft**) | ✅ |
| `@bob+gap-time %c` ⏎ `- saw it again` | as task notes, after your typed notes | ✅ |
| `@bob+gap-time` ⏎ `- **Future Work** %c` | as the drawer's entries (a drawer holding only a clip is not empty) | ✅ |
| `@bob:gap-time %c` ⏎ `- seen in review` | links the task, then files notes on it | ✅ |
| `@work Fix flaky parser %c` ⏎ `- CI evidence %c3` | the parent gets 1 value; **CI evidence** gets 3 values from the same read | ✅ |
| `@dev_tools Rebase gotcha %c` | under the stamped notebook note | ✅ |
| `@cash^taxes@ Taxes 2026` ⏎ `- File federal return %c` | under that `## Tasks` row | ✅ |
| `@cash^taxes@ Taxes 2026` ⏎ `- **Research** %c` | under `## Research`, but **one tab too deep** | 🐞 |
| `x Fixed the parser panic %c` | under the stamped Work Log entry, on both the day note and the task | ✅ |
| `x %c` | each clip line becomes its own Work Log entry | ✅ |
| `@eat/ninja_sushi` ⏎ `- Spicy tuna was great %c` | nested under that dated record note | ✅ |
| `@eat/ninja_sushi` ⏎ `- **Photos** %c` | under `## Photos` | ✅ |
| `Ramen Nagi @eat/ %c` (plus fields) | as a dated bullet in the new record's `## Notes` | ✅ |

### Four drafts worth memorizing

**A. The screenshot draft:** put evidence under a requirement on an existing task.

```text
@bob+gap-time
- [ ] Fix issue %c
```

```markdown
- [ ] #task Track gap time [created::2026-09-20] ^gap-time
  - [ ] Fix issue
    - ![[img/Screenshot 2026-12-02 at 09.41.png|400]]   ← a copied file path becomes an embed
  - **Notes**
    - existing note                                     ← moved into Notes by requirement layout
```

**B. A slot** splices the clipboard in at a chosen spot in your list.

```text
@work Fix flaky parser
- context:
- %c
```

```markdown
- [ ] #task Fix flaky parser [created::2026-09-28]
	- context:
	- thread panicked at src/parser.rs:42
```

**C. Two sites, one read:** the parent line takes the live value, and a child takes three
values from history.

```text
@work Fix flaky parser %c
- CI evidence %c3
```

```markdown
- [ ] #task Fix flaky parser [created::2026-09-28]
	- CI evidence
		- thread panicked at src/parser.rs:42
		- RUST_BACKTRACE=1 cargo test parser
		- https://ci.example.com/runs/991
	- thread panicked at src/parser.rs:42      ← parent-line clip comes after typed children
```

**D. Evidence in the Work Log** as you close a Pomodoro:

```text
x Fixed the parser panic %c
```

```markdown
- [/] #task Add support for `x` syntax [fresh:: 2026-09-28] [created::2026-09-26] ^capture-stop
	- 🛠️ **WORK LOG**
		- *2026-09-28 09:37* — Fixed the parser panic
			- thread panicked at src/parser.rs:42
```

## 4. The one behavior change

Grammar 41 made one breaking change (`feat(capture)!`). **A `%c` on a child line now
nests under that child**, instead of jumping to the parent.

| Draft | Grammar 40 (old) | Grammar 41+ (now) |
| --- | --- | --- |
| `Fix thing` ⏎ `- child note %c` | clip under **Fix thing**, after the child | clip under **child note** |

To get the old placement, move the `%c` up one line: `Fix thing %c`. The preview always
shows the new placement before anything is written.

## 5. What still refuses, and why that's good

Each of these lines writes no block, so there is nowhere to put a clip. All of them
refuse **before any clipboard command runs**; the test script checks this with a
sentinel file.

| Draft | Code | What to type instead |
| --- | --- | --- |
| `- note %c %c` | `duplicate_capture_marker` | one `%c` per line; use `%c2` for two values |
| `@dev %c` ⏎ `- a` (list header) | `list_header_marker` | `@dev` ⏎ `- a %c` |
| `- [ ] %c` | `empty_requirement` | `- [ ] Fix issue %c` |
| `- %c` ⏎ `  - child` | `slot_with_children` | `- evidence %c` ⏎ `  - child` |
| `@cash^taxes@ Taxes 2026 %c` | `invalid_project_note` | `%c` on a `## Tasks` row or a bold section |
| `=/ %c`, `+N`, `=`, `x0`, other session operators | `invalid_pomodoro_split` and similar | capture the operator alone |
| `@bob:gap-time=x %c`, `@bob+gap-time! %c` | uncoded today (epic note #5) | `@bob+gap-time %c` ⏎⏎ then the close or toggle |
| `{0} @work %t %c` (a template row) | `template_clipboard` | templates take no clipboard; `%c` would repeat per row |
| `<url> %l %c` | uncoded today | queue the reference alone |

## 6. End-to-end test plan

### Step 0 — Preflight (1 minute)

```bash
bob capture --dry-run -- $'@<route>+<block-id>\n- [ ] Probe %c'
```

- **If it prints `would capture`** with your clipboard nested under `Probe`, your `bob`
  is current. This is a dry run, so it writes nothing.
- **If it refuses with "`%c` decorates a single note…" (`multi_note_marker`)**, your
  `bob` predates `4cf55774`. Rebuild it. Master `c4ae66b4` currently fails to compile
  (see [Rough edges](#8-rough-edges-found-while-testing)), so build `54a01d9b`
  until that is fixed.
- **On the Mac,** run the same check with the `bob` the panel uses. You also need Bob Mac
  Capture at or after `53155504` for tinted rows and the single refusal.

### Step 1 — Run the scripted walk (2 minutes, no risk to your vault)

Run it from `202612/capture_clip_user_guide/` in the research repo
(`sase repo open research`):

```bash
BOB=$(command -v bob) ./clip_e2e.sh            # summary
BOB=$(command -v bob) VERBOSE=1 ./clip_e2e.sh  # plus every vault diff
```

The script creates a throwaway vault in `/tmp` and a fake clipboard (`BOB_CLIPBOARD_CMD`
and `BOB_CLIPBOARD_HISTORY_CMD`). It runs 27 checks in three groups:

- **Placement:** every row of the cheat sheet, checked as dry run, then commit, then the
  exact bytes written.
- **Refusals:** the expected code, and proof that the clipboard was never read.
- **Contracts:** `--no-clip`, `capture-parse` anchors, the dimmed `%` menu row, and the
  stale-clipboard guard.

Expected result today: `1 failed`, the known project-section bug.

### Step 2 — Check the four surfaces by hand (one draft)

The epic promises that these four surfaces always agree. With `D=$'@bob+gap-time\n- [ ] Fix issue %c'`:

| Surface | Command | Expect |
| --- | --- | --- |
| `%` menu | `bob capture-complete -c <cursor> -f json -- "<draft ending in %>"` | `%c` row first in the Item group; `disabled_reason` is null (or the commit's exact sentence when refused) |
| Parse | `bob capture-parse -f json -- "$D"` | a clip span with `anchor: {line: 2, kind: "requirement", text: "[ ] Fix issue"}` and no clipboard read |
| Preview | `bob capture --dry-run -f json -- "$D"` | `clips[]` with one site, plus `clip_sha256` |
| Commit | `bob capture -f json --expect-clip-sha256 <hex> -- "$D"` | success; with a changed clipboard, `clip_changed` and **nothing written** |

![Sequence diagram: the panel parses without reading the clipboard, the dry run reads once and returns preview rows plus a digest, and a submit with a stale digest is refused with clip_changed and no write](preview_equals_capture.png)

*Figure 3. "The clip you previewed is the clip you capture." The CLI enforces this today
through `--expect-clip-sha256`. The Mac starts sending the digest in `bob-cli-sr.13`.
Until then, the panel relies on its once-a-second pasteboard refresh.*

### Step 3 — The live panel checklist (Mac, about 5 minutes)

| # | Do | Expect |
| --- | --- | --- |
| 1 | Copy a line of text. Type `@<route>+<id>` ⏎ `- [ ] Fix issue %` | `%` menu: **Clip** enabled, first in the Item group |
| 2 | Accept `%c` | Existing-task card: the new requirement, with your clip row nested one level under it. The Clip card is below. |
| 3 | Copy something else, keeping the panel key | Preview refreshes within ~1 s to the new clip |
| 4 | In Finder, select a screenshot and press ⌥⌘C (Copy as Pathname) | Clip card shows a thumbnail; the row reads `![[img/….png\|400]]` |
| 5 | Press Return, then open the note | Requirement and embedded image exactly as previewed; image saved under `img/` |
| 6 | New draft: `@work Fix parser %c` ⏎ `- [ ] Add test %c` | Tinted clip rows with a glyph under **Add test** and inside a bold **Notes** header |
| 7 | New draft: `@dev %c` ⏎ `- a` | **One** red refusal in the preview pane: "put `%c` on each bullet that should clip", with **Copy Diagnostic**, no Retry |
| 8 | On the header line, delete `c` so the line ends in `%` | Clip row is **dimmed**, carrying the refusal sentence |
| 9 | Copy three things, then type `- evidence %c3` under a task | Clip card shows three history entries with age and app. If you get `clipboard_history_mismatch`, run `bob clipboard`. |
| 10 | With a Pomodoro running, type `x Fixed it %c` | Close card. After commit, the clip is under the stamped entry in both the day note and the task's Work Log. |

## 7. Getting the most out of it

- **Triage straight into a requirement.** Copy the stack trace or screenshot path, then
  type `@proj+id` ⏎ `- [ ] Fix <symptom> %c`. The evidence goes where the work is
  checked off, not into a loose note.
- **Position evidence with a slot.** Write the prose bullets, then a bare `- %c` where
  the paste belongs. Use `  - %c` to indent it one level.
- **Collect a bundle with `%c<N>`.** Copy the log, the command, and the CI URL, then put
  `%c3` on one bullet. Bob reads history once, so several `%cN` lines share it.
- **Log proof while you close.** `x Fixed <thing> %c` attaches the clip to the Work Log
  entry. `x %c` turns each clipboard line into its own entry.
- **Grow a record.** `@eat/<stem>` ⏎ `- **Photos** %c` with a copied image path files
  the photo under `## Photos`.
- **Trust the preview.** Placement, tint, and refusals come from `bob`; the Mac only
  renders them (`decisions:mac-capture-is-a-thin-client`). If the preview is calm, the
  commit writes exactly those bytes.
- **Need the old placement?** Put `%c` on the parent line.

## 8. Rough edges found while testing

| # | Issue | Repro | Impact |
| --- | --- | --- | --- |
| 1 | **Master does not compile** | `cargo build` at `c4ae66b4`: `draft.rs:1685`/`1688` call `note_goto_query_token` / `task_goto_query_token` without importing them (from the backslash Go To commits, not `%c`) | Nobody can install current master |
| 2 | **Project bold-section clips are one tab too deep** | `@cash^taxes@ T` ⏎ `- **Research** %c` writes a tab-indented `- clip` directly under `## Research` with no parent bullet. `  - typed note %c` writes `\t\t-`, skipping a level. A slot `  - %c` nests under the previous bullet. Records do this correctly (`- clip`). The corpus test only checks that the text is present. | Broken Markdown nesting in new project notes |
| 3 | Human dry run hides Work Log clips | `bob capture --dry-run -- 'x Fixed it %c'` shows the entry but not its clip. The JSON `pomodoro_blocks` and the commit include it. | CLI preview only |
| 4 | `clips[].target` labels are rough | A requirement site reads `notes on bob` or `under “[ ] Add regression test”` | `bob-cli-sr.12` is replacing these labels |
| 5 | Two sentences for `list_header_marker` | The menu and parse say "`@dev` heads a list… (`- a %c`)", while the dry run and commit say "put `%c` on each bullet that should clip" | Breaks the promise of one sentence on every surface |
| 6 | Header anchor kind changes | `@bob+gap-time %c` alone reports `existing_task`; with bullets it reports `note` with empty text | Minor wire inconsistency |

## Sources

- Epic bead `bob-cli-sr`, its 14 phase beads, and notes #1–#9.
- Plan `plan:202612/capture_clip_line_owned.md`: the rule, placement matrix, refusals,
  wire contract, and decisions `bare_close_clip=entries`, `star_entry_clip=every`, and
  `record_checkbox=escape`.
- Research report `research:202612/capture_clip_line_owned/capture_clip_line_owned.md`:
  the original diagnosis.
- bob-cli `docs/capture.md`: Directives and Clipboard sections. Bob Mac Capture
  `docs/capture-previews.md` and `docs/capture-panel.md`: Preview stack, Clip card, and
  Live Preview.
- Commits: `52db8a37` (grammar 41), `4cf55774` (existing tasks and links), `ce09c9c8`
  (projects), `66835699` (notebooks), `cdb50ff8` (Work Logs), `8bfc5d21` (records),
  `a218a177` (stale-preview guard), and bob-mac-capture `53155504` (preview rows and one
  refusal).
- Hands-on runs: [`clip_e2e.sh`](clip_e2e.sh) against `bob` built at `54a01d9b`, with
  the scratch vault and scripted clipboard defined in the script.
