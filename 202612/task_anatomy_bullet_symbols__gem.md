# Task Anatomy Bullet Symbols: Reserve the Dot for Note Bullets

> **Research query:** Build upon Obsidian's custom bullet icons for task reqs and drawers so that the **only** task sub-bullets wearing Obsidian's default bullet dot (`•`) are **note bullets** (bullets that can go in a drawer, top-level only when a task has no reqs). Design an intuitive, reliable, and beautiful visual system for all other task sub-bullets, critique the plan and call out any justified adjustments, draft a new `note bullet` glossary term, and craft a comprehensive `decisions` memory strand capturing the most important decisions ever made about a task's anatomy.

---

## 1. Bottom Line

**Yes — this is an excellent, high-leverage design move.** It finishes the visual shape grammar Bob already started (`docs/task-requirements.md` §4: *"a square for a task, a ring for a Task Link, a diamond for a requirement, a tray for a drawer, a dot for a note"*), turns the left margin of every task block into an instant pre-attentive map of the task's anatomy, and directly fixes visible rendering bugs in the current screenshot (`~/tmp/screenshots/20261201_101300.png`).

**Recommended solution in one paragraph:** Keep stored Markdown **100% unchanged** (display-only; zero migration, zero capture grammar break). Introduce a unified, vector-tested **Task Anatomy Marks** layer (`bob-task-anatomy-marks`) in `bob-ledger-tools` backed by one shared pure document forest (`bob-cli` contract + copied JSON conformance vectors). Promote every non-note task sub-bullet's identity into its **bullet-marker slot** (`0.95em`, `16×16` monochrome stroke SVGs at `~0.10em` rendered stroke weight matching the requirement diamond and drawer tray) while suppressing redundant inline source emojis (`⛓️`, `🧱`, `🪢`, `🧩`, `❌`, `🗓️`, `🛠️`, `🥀`, `📬`) on non-active lines, and mark every **log entry** with a whisper-quiet **vertical timeline commit-node (`╵◦╷`)** (`╰` for nested log continuation bullets). Fix the Live Preview `.bob-relation-row.is-labelled` wrap bug that strands an orphan `•` above `🪢 linked from`, close the verified `📬 **REOPEN LOG**` registry omission in Rust and the four plugin twins, ship the new `glossary:note-bullet` and `decisions:task-block-anatomy` strands, and treat Bob Mac Capture parity as a decoupled phase 2.

### Summary of Justified Adjustments to the Requirements

Five adjustments are justified by codebase evidence and visual design analysis (detailed in [§3](#3-critique-of-the-plan-and-justified-adjustments)):

1. **Requirement child notes and split stubs MUST remain note bullets (`•`).** Your own screenshot shows a note bullet nested under a requirement (`WIP task ranks should be optional…`). Under `docs/task-requirements.md` §1/§3/§6, a note attached to a req is a legitimate note bullet (nested under the req, not top-level), and a `bob task split` stub (`- [[#^id|Alias]]`) lives in a note/drawer slot and keeps `•` plus its inline Task Link status ring (`◯`). Conversely, a **direct link-only Gmail wire bullet** (`- [[mail/…]]`) *cannot* move into a drawer without breaking Gmail watch (`src/native/gmail/sync/scan.rs:465-469`), so it is a structural link/wire bullet and gets a subtle mail-envelope icon instead of `•`.
2. **Promote the symbol *into* the bullet slot and suppress the redundant leading emoji at rest — do not double-up icons.** Naively putting an icon in the bullet slot beside `🗓 SCHEDULE LOG`, `🥀 ROTTEN LOG`, or `🪢 linked from` would produce double signifiers. Replacing `•` with a calm monochrome SVG in Bob's existing `16×16` stroke language and hiding the source emoji on non-active lines yields one unified visual hierarchy while keeping raw Markdown bytes (and caret-line / plugin-off / GitHub views) completely intact.
3. **Fix the Live Preview relation-row line-break bug in the same pass.** In `20261201_101300.png`, `•` floats alone on an empty line above `🪢 linked from` because `278-plugin-relation-model.js:294-298` leaves `.cm-formatting-list` outside `Decoration.replace` while `.bob-relation-row.is-labelled` forces `flex-basis: 100%` (`styles.css:1564-1566`). Swapping the bullet icon without fixing the widget width would leave an orphan icon floating above `linked from`.
4. **Close the verified `REOPEN LOG` registry gap (and protect Gmail wire bullets from `bob task tidy`) alongside the display work.** Code inspection revealed that `📬 **REOPEN LOG**` (`src/native/gmail/sync/reopen_plan.rs:41`) is currently **missing** from `ManagedTaskLogKind`, `ManagedLogKind`, `reserved_drawer_keys()`, `is_structural_container()`, and all four plugin twins — meaning `bob task tidy` / first-req scoop currently classifies `REOPEN LOG` as `TaskChildKind::Authored` and would file it inside `- **Notes**`.
5. **Preserve `•` on transient `NoteOutsideNotes` layout drift during active editing and explicitly note the `^prj` exception.** On a req-owning task, a freshly hand-typed top-level note bullet is semantically a misplaced note bullet waiting for `bob task tidy` (`--settle 10m`), not a non-note type; keeping `•` honors the contract that zone order is a writer/tidy rule, never a typing-time validity nag. On a `^prj` task, notes *always* belong in the project note's `## Notes` H2 section (`src/native/task_block_layout.rs:465-471`), even with zero reqs.

---

## 2. Verified Diagnosis: What Ships Today

Inspecting `~/tmp/screenshots/20261201_101300.png` alongside `bob-cli` (`125ba7fc`), `bob-plugins` (`d507182a`), and `bob-mac-capture` reveals four concrete visual problems and three underlying codebase facts.

### 2.1 Visual Audit of `20261201_101300.png`

In the screenshot, a single task block mixes **five** distinct sub-bullet roles, yet Obsidian's default gray dot (`•`) appears on **four** of them:

```text
[ ] # Rank each task link with a number starting at 1! ◔ 2d · + Nov 20 ▮▮▮▮ ^ranked-task-links
  •                                                        ← BUG 1: orphaned dot above labelled relation widget
    🪢 linked from
    SUPERSEDES  × Add support for "current intentions"! ↗ bob_done
    SUPERSEDES  × Add "forever checklist" to bob-capture-a... ↗ bob_done
    +
  ◇ Every next task should be required to have a rank too?! ← OK: teal diamond (bob-task-tag-marks)
    • WIP task ranks should be optional (only when rolled)… ← OK: req child note bullet
  ⊟ Notes                                                  ← OK: outline tray (bob-task-drawer-marks)
    • This should work well with ⊖ bob#^numbered-capture-refs! ← OK: drawer note bullet
  • 🗓 SCHEDULE LOG                                        ← BUG 2: double marker (dot + loud color emoji)
    • 2026-11-26 → 2026-11-21 — 🍅 pulled into today's…    ← BUG 3: log entry wears same dot as note bullets
    • 2026-11-26 — 🎲 P0 → P1 · in 6 (3–8) days
  • 🥀 ROTTEN LOG                                          ← BUG 2: double marker (dot + loud color emoji)
    • 2026-11-29 10:11 — 🤷 no reason given · kept 1× at P1 ← BUG 3: log entry wears same dot as note bullets
    • 2026-11-26 — 🍂 Next → Ready · after 2 keeps
    • 2026-11-25 — 🤷 no reason given · kept 2× in Next
    • 2026-11-23 — 🤷 no reason given · kept 1× in Next
```

Four defects stand out immediately:

1. **Orphaned dot above `🪢 linked from` (Live Preview layout bug).** In `bob-ledger-tools/src/278-plugin-relation-model.js:294-298` (and identically in `270-plugin-dependency-model.js:426-431` and `272-plugin-blocks-model.js:240-246`), `Decoration.replace` replaces from `line.from + marker[0].length` to `line.to`, leaving Obsidian's `.cm-formatting-list` (`•`) on the line. Because `.bob-relation-row` is `display: inline-flex` and `.bob-relation-row.is-labelled .bob-relation-entry` sets `flex-basis: 100%` (`styles.css:1304, 1564-1566`), the widget's intrinsic width equals 100% of the line, forcing the entire widget to wrap onto a second line below a lone `•`.
2. **Double markers and inverted visual hierarchy on logs and links.** The task line, requirements (`◇`), and drawers (`⊟`) all speak Bob's calm, monochrome `16×16` stroke SVG language (`styles.css:2312, 2537-2541, 8298-8301, 8483-8484`). Below them, managed links and logs revert to gray dots paired with bright multicolor system emojis (`🪢`, `⛓️`, `🧱`, `🗓️`, `🥀`, `🛠️`, `❌`, `📬`). Archival logs visually shout *louder* than the task's live requirements and notes.
3. **Log entries are visually identical to note bullets on the left rail.** Scanning down from `Notes` into `SCHEDULE LOG` and `ROTTEN LOG`, every child line starts with the exact same `•`. The reader has to parse prose vs. italic timestamps to tell where human notes stop and machine history begins.
4. **Reading View loses managed-link row labels while keeping native dots.** In `280-plugin-dependency-render.js:97-109`, `281-plugin-blocks-render.js:167-171`, and `282-plugin-relation-render.js:326-394`, Reading View hides `<strong>` and blanks the emoji text node while leaving `li::marker` / `.list-bullet` intact — so Reading View shows a bare `•` beside bare chips with no row icon or label.

### 2.2 Verified Codebase Findings Across All Three Repos

- **Bob Mac Capture already proved the instinct.** In `bob-mac-capture/Sources/BobMacCapture/CaptureAgendaView.swift:780-799, 1045-1056`, the idle agenda *already* paints `•` **only** on `.childLine` and `.sessionNote`, gives `.logHeader` and `.logEntry` quieter `.footnote` typography and `.tertiaryLabelColor`, and draws `RequirementMark` for reqs. In `BlockDiffCard.swift:256-301`, drawers already render as an outline `tray` plus verbatim semibold title. Obsidian is the surface that fell behind on links and logs.
- **Verified Registry Bug #1 — `📬 **REOPEN LOG**` is missing from task-child classification and drawer reservation.**
  - `src/native/gmail/sync/reopen_plan.rs:41` writes `- 📬 **REOPEN LOG**`, `docs/reference/vault-format.md:166` lists it in the closed managed-child registry, and `decisions:task-log-entries-are-stamped-at-write` governs it.
  - However, `ManagedTaskLogKind` (`src/native/capture/sub_bullet.rs:501`), `ManagedLogKind` (`src/native/task_children.rs:26`), `reserved_drawer_keys()` (`src/native/capture_drawers.rs:145`), `is_structural_container()` (`src/native/task_reqs.rs:318`), `log_history/parse.rs:82`, `capture_pomodoros_agenda.rs:1891`, and all four plugin twins (`138a-task-drawers-twin.js`, `164a`, `693a`, `193a`, `139-task-reqs.js`) omit `REOPEN LOG`.
  - **Impact:** Today, `task_children::classify_task_child` classifies `- 📬 **REOPEN LOG**` as `TaskChildKind::Authored`. If a reopened Gmail Task gains a requirement, the first-req scoop or `bob task tidy` will scoop `📬 **REOPEN LOG**` into `- **Notes**` as if it were an authored note!
- **Verified Registry Gap #2 — Direct link-only Gmail wire child bullets (`- [[mail/…]]`).**
  - `glossary:Gmail Task` and `src/native/gmail/sync/scan.rs:465-469` wire a task to a Gmail thread if the mail-note wikilink sits on the task line *or* on a **direct link-only child bullet**. A link nested inside a drawer does **not** watch (`"A task that merely mentions a thread in a nested note bullet is not a Gmail Task and does not watch"`).
  - Yet `src/native/task_children.rs:147` classifies a direct link-only mail bullet as `TaskChildKind::Authored`, meaning `scoop_loose_notes` / `bob task tidy` on a req-owning Gmail Task would move the wire bullet into `- **Notes**` and silently stop watching the thread.
- **Existing `bob-ledger-tools` bullet-replacement pattern is battle-tested.**
  - `264-plugin-task-drawer-marks.js` + `styles.css:8529-8648` + `scripts/obsidian-task-drawers-look-e2e.cjs` already solve Live Preview (`Decoration.line` + `.cm-formatting-list .list-bullet { opacity: 0 }` + `.cm-formatting-list::before` SVG mask + `:is(.cm-active, .cm-activeLine)` source reveal), Reading View (`registerMarkdownPostProcessor` + `li[data-line]` mapping + `li::marker` suppression + `li::before` mask + checked-owner strike-through shielding), popout window sync, and high-contrast `forced-colors: active`.
  - Note one Reading View hardening detail: modern Obsidian renders `<div class="list-bullet">` inside `ul.has-list-bullet > li` in addition to `::marker` (verified in `scripts/test-ledger-tools-cabinets-reading-paint.cjs:164-169`). Suppressing **both** `li::marker` and `li > .list-bullet` guarantees zero stray dots across all Obsidian versions and themes.

---

## 3. Critique of the Plan and Justified Adjustments

### 3.1 Is This a Good Idea?

**Strongly yes.** Three independent reasons make it worth doing now:

1. **Pre-attentive scannability at zero authoring cost.** Bryan interacts with task blocks hundreds of times a day during morning review (`]s`), Pomodoro planning, and active work. Turning the left gutter into a strict 1-to-1 grammar where **`•` = note bullet and nothing else** eliminates cognitive friction: your eye jumps straight to active requirements (`◇`), human notes (`•`) and their drawers (`⊟`), structural graph wiring (links), or archival history (logs) without reading a word.
2. **Low risk, zero migration.** Because the stored Markdown syntax for managed links, reqs, drawers, logs, and notes is already unambiguous and vector-tested, the entire visual upgrade is **display-only**. Nothing in the vault changes bytes; plugins-off, mobile, raw source mode, and GitHub stay clean and honest.
3. **Natural moment to consolidate Bob's scattered task-anatomy contract.** Over October–November 2026, Bob shipped Dependencies (`bob-cli-3n`), Relations (`bob-cli-a2`), Rotten Log, Stamped Logs (`bob-cli-rv`), Requirements (`bob-cli-on`), True-Case Drawers (`bob-cli-ph`), and Dependent Moves (`a831177c`). Those features now form a cohesive whole — yet the architecture lives across a dozen separate decision records and docs, and `REOPEN LOG` slipped through the cracks precisely because there wasn't one unified anatomy model. Adding `glossary:note-bullet` and `decisions:task-block-anatomy` locks in the whole picture before any more child kinds are added.

### 3.2 Where a Naive Implementation Would Go Wrong (and How to Adjust)

| # | Naive pitfall | Justified adjustment | Rationale |
| --- | --- | --- | --- |
| **A1** | Treating "only bullets that can go in a drawer" too narrowly and replacing `•` on **requirement child notes** or **split stubs** — or forgetting the **`^prj` exception** and **Gmail wire bullets**. | Define **note bullet** precisely: any authored non-checkbox, non-managed, non-drawer-header bullet that holds task prose/detail — inside a drawer, under a req, nested under another note, or top-level on a zero-req non-`^prj` task (including `bob task split` stubs in note/drawer slots). Exclude **direct link-only Gmail wire bullets** (`- [[mail/…]]`), which *cannot* move into a drawer without breaking watch. Document the `^prj` exception (notes always live in `## Notes`). | Matches `20261201_101300.png` (where `• WIP task ranks…` sits naturally under `◇`), matches `docs/task-requirements.md` §1/§3/§6, and keeps split stubs (`• ◯ Alias`) cleanly inside drawers. |
| **A2** | Replacing `•` with a custom icon while **keeping the inline emoji** (`[icon] 🗓 SCHEDULE LOG`, `[icon] 🪢 linked from`), or conversely hiding `•` and relying solely on the color emojis. | **Promote monochrome 16×16 stroke SVGs into the bullet slot and suppress the redundant leading source emoji on non-active lines** (keeping raw Markdown bytes untouched on disk). | Eliminates double-markers, fixes visual hierarchy (archival logs recede behind active reqs and drawers), handles emoji-less legacy headers (`- **SCHEDULE LOG**`), and matches Bob's existing `~0.10em` stroke language across all marks. (Full comparison with the promoted-emoji alternative in [§5.2](#52-monochrome-svg-glyphs-vs-promoted-source-emojis).) |
| **A3** | Only styling `.cm-formatting-list` on managed links without fixing the `.bob-relation-row.is-labelled` CSS wrap bug. | **Fix `.bob-relation-row.is-labelled` inline width/vertical alignment** in the same pass, wrap widget label emojis in `.bob-link-label-emoji` (hidden under `body.bob-task-anatomy-marks`), and restore quiet text labels in Reading View. | Without this fix, the screenshot's exact bug (an orphan marker floating above `linked from`) persists with a prettier icon. |
| **A4** | Treating `REOPEN LOG` as an afterthought (only matching it in CSS/JS while Rust `task_children.rs` still classifies it as `Authored`). | **Fix `REOPEN LOG` in `bob-cli`'s shared registry first** (`ManagedTaskLogKind`, `ManagedLogKind`, `reserved_drawer_keys`, `task_reqs`, `capture_pomodoros_agenda`, and all 4 JS twins), and guard direct link-only Gmail wire bullets from `scoop_loose_notes` (or log as a linked follow-up). | Prevents `bob task tidy` / first-req scoop from filing `📬 **REOPEN LOG**` into `- **Notes**` and keeps one source of truth across Rust and JS. |
| **A5** | Putting a warning icon or red marker on a hand-typed loose note under a req-owning task during the 10-minute settle window before `bob task tidy`, or touching Pomodoro Task Links. | **Keep transient `NoteOutsideNotes` drift as `•`** (calm, non-disruptive during typing; `bob task tidy` handles canonicalization after `--settle 10m`). **Explicitly exclude `## Pomodoros` bullets** (Pomodoro children are not `#task` sub-bullets). | Honors `docs/task-requirements.md:143,158` (*"Order is a writer rule plus `bob task tidy`… it is never a validity rule"*) and `docs/task-link-marks.md` §5. |

### 3.3 Would a Different Approach Be Better?

Two alternative philosophies are worth stress-testing before committing:

1. **Alternative 1: Structural callouts / card boxes around zones (e.g., collapsible log cards, boxed req sections).**
   - *Verdict: Reject.* Prior Bob research (`task_reqs_display_redesign`) already rejected boxed containers for the exact right reasons: they fight Obsidian's outliner, break keyboard editing and Live Preview cursor reveal, inflate vertical height, and make a lightweight Markdown outline feel like a heavy form. Gutter icons keep 100% native outliner speed and Vim ergonomics.
2. **Alternative 2: Hide `•` completely on links/logs and let the existing Markdown emojis (`🗓️`, `🥀`, `🛠️`, `❌`, `📬`, `⛓️`, `🧱`, `🪢`) act as the bullets (no custom SVGs).**
   - *Verdict: Viable fallback, but inferior to monochrome SVGs.* It is cheaper in CSS (~50 lines less) and requires zero new SVG paths, *but* it leaves three real flaws: (a) emoji-less tolerated headers (`- **SCHEDULE LOG**`, `- **Work log:**`) lose their bullet entirely and float with nothing in the gutter; (b) log **entries** have no leading emoji, so you *still* have to design a custom SVG mark for them anyway; and (c) multicolor Apple emojis (`❌`, `🥀`, `🧱`, `🪢`) visually overpower the calm monochrome diamond (`◇`) and outline tray (`⊟`), breaking Bob's cohesive visual identity. Monochrome SVGs in the bullet slot with raw emojis preserved on caret/source/plugin-off give the best of both worlds.

---

## 4. Exhaustive Task Sub-Bullet Taxonomy

Every Markdown list item that can legally or transiently appear inside a `#task` block (outside frontmatter, fenced code blocks, and blockquotes) falls into exactly one row of this table.

| Zone | Sub-bullet kind | Example Markdown | Can it go in a drawer? | Note bullet? | Bullet-slot rendering |
| --- | --- | --- | --- | --- | --- |
| **0 (Boundary)** | Nested `#task` subtask | `- [ ] #task Child task` | No (own ownership boundary) | No | Native/Bob **task checkbox square** (unchanged) |
| **1 (Cancel Log)** | Cancel Log header (direct child of `#task` **or** of a dropped `[-]` req) | `- ❌ **CANCEL LOG**` | No | No | **Circle-slash SVG** (`⊘`, muted) + suppress `❌ ` at rest |
| **1 / 6 (Logs)** | Managed Log header: Schedule / Work / Rotten / Reopen | `- 🗓️ **SCHEDULE LOG**`, `- 🛠️ **WORK LOG**`, `- 🥀 **ROTTEN LOG**`, `- 📬 **REOPEN LOG**` | No | No | **Per-kind monochrome SVG** (calendar / wrench / wilted-leaf / reopen-loop) + suppress leading emoji at rest |
| **1 / 6 (Logs)** | Direct Log entry (child of any of the 5 managed logs) | `- *2026-11-29 10:11* — 🤷 no reason given · kept 1× at P1` | No | No | **Vertical timeline commit-node SVG (`╵◦╷`)**, quiet `--text-faint` |
| **1 / 6 (Logs)** | Nested continuation bullet inside a log entry (depth ≥ 2 under log header) | `  - extra context line under a work log entry` | No | No | **Curved sub-branch elbow SVG (`╰`)**, quiet `--text-faint` |
| **2 (Managed Links)** | `DEPENDS ON` row | `- ⛓️ **DEPENDS ON:** [[#^a]]` | No | No | **Chain-link SVG** + hide `⛓ ` inside chip label |
| **2 (Managed Links)** | `BLOCKS` row (open or frozen `was blocking`) | `- 🧱 **BLOCKS:** [[#^b]]` | No | No | **Bricks/wall SVG** + hide `🧱 ` inside chip label |
| **2 (Managed Links)** | Frozen `MOVED` row | `- 🧱 **MOVED:** [[#^d]] → [[#^t]]` | No | No | **Reroute arrow SVG** (`↪`) + hide `🧱 ` inside chip label |
| **2 (Managed Links)** | `LINKS` row (outgoing relations) | `- 🪢 **LINKS:** follow-up of [[#^x]]` | No | No | **Outgoing link-arrow SVG** + hide `🪢 ` inside chip label |
| **2 (Managed Links)** | `LINKED FROM` row (incoming relations + `💬 mentions`) | `- 🪢 **LINKED FROM:** [[#^y]] (supersedes)` | No | No | **Incoming link-arrow SVG** + hide `🪢 ` inside chip label + **fix wrap bug** |
| **2 (Managed Links)** | Legacy `SUB-PROJECTS` row (retired, still in archives) | `- 🧩 **Sub-projects:** [[proj#^prj]]` | No | No | **Sub-tree branch SVG** + suppress `🧩 ` at rest |
| **2/4 (Wire)** | Direct link-only Gmail wire child bullet | `- [[mail/aabbccdd]]` (direct child of `#task`, target has mail frontmatter) | **No** (moving breaks Gmail watch) | No | **Outline envelope SVG** (muted); link keeps `bob-mail` badges |
| **3 (Reqs)** | Task Requirement (depth 1–16, any state) | `- [ ] Req`, `- [-] Dropped`, `- [>] [[#^id\|Alias]]` | No (`req_in_drawer`) | No | **Diamond SVG** (`◇`/`◆`/slashed/`→`) — **already shipped** |
| **3 (Reqs)** | Child note bullet under a requirement (depth ≥ 2) | `- [ ] Req` → `  - WIP task ranks should be optional` | Yes (moves to `Notes` if branch carried with sub-reqs) | **Yes** | **Default Obsidian dot `•`** |
| **4 (Authored)** | Loose direct note bullet on a **zero-req, non-`^prj`** `#task` | `- Remember to check timeout` | Yes (implicit `Notes` drawer) | **Yes** | **Default Obsidian dot `•`** |
| **4 (Authored)** | Loose direct note bullet on a **req-owning** `#task` (transient drift before `bob task tidy`) | `- Quick thought` (while task has `- [ ] Req`) | Belongs in `Notes` (`NoteOutsideNotes`) | **Yes** (misplaced) | **Default Obsidian dot `•`** (repaired by `bob task tidy` after settle) |
| **4 (Authored)** | Event Task Google-owned description / buffer-reason bullets | `- ↤ *30m before* · Drive`, `- Join Zoom…` | Yes (plain authored/copied prose) | **Yes** | **Default Obsidian dot `•`** (`↤`/`↦` already distinguish buffer reasons inline) |
| **5 (Drawers)** | Task Drawer header (occupied or empty) | `- **Notes**`, `- **Future Work**` | No (it *is* the drawer) | No | **Outline tray SVG** (solid/dashed) — **already shipped** |
| **5 (Drawers)** | Drawer entry bullet (including inline links & `bob task split` stubs) | `- **Notes**` → `  - Works with [[bob#^x]]`, `  - [[#^split\|Alias]]` | Yes (already in a drawer) | **Yes** | **Default Obsidian dot `•`** (inline task links keep `◯` rings) |
| **Any note/drawer** | Nested sub-bullet under a note bullet | `- Main point` → `  - Sub-detail` | Yes (travels with note) | **Yes** | **Default Obsidian dot `•`** |
| **Any note/drawer** | Pasted plain checklist (`- [ ] …`) or ordered list (`1. …`) inside a drawer or under a note | `- **Notes**` → `  - [ ] Pasted step` / `  1. First` | Yes (note content, never a req) | Checkbox / Ordered | Native Obsidian checkbox / `1.` number (never `•`, untouched) |
| **Excluded** | Fenced code blocks, blockquotes, frontmatter, `## Pomodoros` bullets | ```` - ```md\n- foo\n``` ```` / `- [[bob#^x]]` under Pomodoro | N/A | N/A | **Untouched** |

**The invariant holds cleanly across the entire table:** **Every `•` inside a `#task` block is a note bullet, and every non-note structural bullet replaces `•` with a purpose-built icon.**

---

## 5. Visual & Interaction Design Specification

### 5.1 Design Principles (Extending Bob's Existing Craft)

1. **One stroke language.** Every mark in `bob-ledger-tools/styles.css` (`#task` hash, book, sunrise, flag, bullseye, task-link rings, requirement diamonds, drawer tray) uses a monochrome `16×16` SVG mask (`viewBox="0 0 16 16"`, `fill="none"`, `stroke="black"`, `stroke-width="1.75"`–`1.9"`, round caps and joins) producing a `~0.10em` rendered stroke width (`scripts/obsidian-task-drawers-look-e2e.cjs:89` pins the drawer tray within 5% of the diamond's stroke!). Every new link and log glyph must obey the exact same geometry so the whole task block looks drawn by one hand.
2. **Visual hierarchy matches actionability (loudest → quietest).**
   - **Level 1 — Task Headline:** Full status checkbox color, type-hue `#task` mark, badges.
   - **Level 2 — Requirements (`◇`):** Owner's full type hue (`0.9` opacity), crisp normal text. Live scope you must satisfy.
   - **Level 3 — Drawers (`⊟`) & Note Bullets (`•`):** Owner's type hue mixed 55% toward `--text-muted` on the tray; semibold verbatim title; normal body text and native `•` on note bullets. Active human context.
   - **Level 4 — Managed Links & Wire Bullets:** Neutral `--text-muted` gutter icon (`0.85` opacity, `0.68` on frozen `was blocking` / `moved`); status colors live *only* on the target task chips (preserving `styles.css:1543`: *"colour carries status, never direction"*).
   - **Level 5 — Managed Logs:** Quiet `--text-muted` gutter icon + quiet `--text-muted` semibold small-caps/label header (`font-size: 0.88em; letter-spacing: 0.03em`) + `--text-faint` timeline nodes (`╵◦╷`) + slightly softer log-entry register (`color: color-mix(in srgb, var(--text-normal) 78%, var(--text-muted))` with `--text-muted` italic timestamps). History stays instantly readable on demand without competing with active work.
3. **Identity by shape — color is never the only signal.** Every component is legible in grayscale and under `@media (forced-colors: active)`.
4. **Honest Markdown underneath.** Caret/active lines in Live Preview, source mode, GitHub, mobile, and plugin-off views always show the true Markdown bytes (`- 🗓️ **SCHEDULE LOG**`, `- 🪢 **LINKED FROM:** …`, `- *2026-11-29 10:11* — …`). Nothing is ever hidden from editing.

### 5.2 Monochrome SVG Glyphs vs. Promoted Source Emojis

| Criterion | **Option A: Monochrome 16×16 Stroke SVGs + suppress source emoji at rest (Recommended)** | **Option B: Hide `•` and promote raw emojis (`🗓️`, `🥀`, `🪢`, …) into the bullet slot** |
| --- | --- | --- |
| Visual cohesion with `◇` (req) and `⊟` (drawer) | **Seamless.** Identical `~0.10em` stroke weight, `0.95em` slot, consistent baseline and alignment across macOS/Linux. | **Jarring.** Multicolor Apple emojis vary in size/baseline and shout brighter than active reqs and drawers. |
| Visual hierarchy (active vs. archival) | **Right-side up.** Logs recede quietly behind reqs and notes. | **Upside down.** Bright red `❌`, `🥀`, `🧱` draw the eye straight to logs and metadata. |
| Emoji-less tolerated headers (`- **SCHEDULE LOG**`, `- **DEPENDS ON:** …`) | **Always works.** The gutter SVG draws from semantic classification regardless of whether source emoji is present. | **Breaks.** Hiding `•` leaves an empty blank gutter with no symbol at all. |
| Distinguishing `LINKS` vs. `LINKED FROM` | **Clear by shape.** Outgoing arrow-link (`↗`) vs. incoming arrow-link (`↙`) tell direction before reading text. | **Ambiguous.** Both use the exact same `🪢` knot emoji. |
| Log entries (`- *2026-11-29 10:11* — …`) | **Unified.** Still needs a custom SVG (`╵◦╷`), which pairs naturally with monochrome log header SVGs. | **Mixed.** Still requires a custom SVG for entries, creating two clashing styles inside the same log. |
| Light / Dark / High-Contrast (`forced-colors`) | **Perfect.** CSS `mask` + `background-color` adapts natively to every theme and `CanvasText`/`GrayText`. | **Poor.** Color bitmaps cannot adapt to dark mode contrast or `forced-colors`. |
| Implementation effort | Moderate (~10 SVG CSS variables + emoji-hide range/span). | Slightly smaller, still needs log-entry SVGs and relation wrap fix. |

**Recommendation:** **Option A** decisively wins on beauty, hierarchy, reliability, and accessibility.

### 5.3 Choosing the Log-Entry Bullet Symbol

Because a task can easily carry 4–12 log entries, the log-entry mark is the highest-frequency new glyph in the design. Evaluating the six serious candidates against Bob's existing symbols:

| Candidate | Example | Verdict | Why |
| --- | --- | --- | --- |
| **Vertical timeline commit-node** (`╵◦╷`) | `╵◦╷ 2026-11-29 10:11 — …` | **Recommended** | Universally understood as a chronological event / commit on a timeline; zero collision with `•` (note), `◦` (depth-2 bullet / large `◯` task-link ring), `◇` (req), `⊟` (drawer), `□` (task), `-` (raw hyphen), `›` (Obsidian fold caret), or `\|` (text cursor). Self-contained in a `0.95em` slot, so it looks great for 1 entry, 10 entries, and soft-wrapped multi-line entries alike. |
| Curved elbow (`╰`) | `╰ 2026-11-29 10:11 — …` | **Use for nested log sub-entries (depth ≥ 2)** | Clean for nested continuation lines under a log entry, but less distinctly "chronological history" than `╵◦╷` on primary timestamped rows. |
| Tree-branch (`├` / `└`) | `├─ 2026-11-29 …` | Rejected for primary | Promises vertical continuity across rows that breaks visually across soft-wrapped lines and `1.5` line-height gaps. |
| Horizontal dash (`–`) | `– 2026-11-29 …` | Rejected | Looks like an unrendered raw Markdown `-` list marker in Live Preview! |
| Small hollow circle (`◦`) | `◦ 2026-11-29 …` | Rejected | Standard Markdown depth-2 bullet glyph AND collides with Task Link status rings (`◯`). |
| Chevron (`›`) or vertical bar (`\|`) | `› …` / `\| …` | Rejected | `›` collides with Obsidian's folded-list chevron right beside it; `\|` mimics an editor text cursor in Live Preview. |

### 5.4 Complete Icon Specification (`16×16` Stroke SVG Library)

Every path below uses `viewBox="0 0 16 16"`, `fill="none"`, `stroke="black"`, `stroke-width="1.75"` (or `1.65` on the finer timeline node), `stroke-linecap="round"`, `stroke-linejoin="round"`, rendered in a `0.95em × 0.95em` bullet slot (keeping rendered stroke at `~0.10em`, matching the requirement diamond and drawer tray):

| Role | `data-bob-anatomy` / `-kind` | Glyph concept | Exact `16×16` SVG path |
| --- | --- | --- | --- |
| **DEPENDS ON** | `link` / `depends-on` | Interlocking diagonal chain link | `M6.5 9.5 9.5 6.5 M5.2 7.2 3.4 9a2.8 2.8 0 0 0 4 4l1.8-1.8 M10.8 8.8 12.6 7a2.8 2.8 0 0 0-4-4L6.8 4.8` |
| **BLOCKS** | `link` / `blocks` | Two-course brick wall | `M2 4h12v8H2Z M2 8h12 M6 4v4 M10 8v4` |
| **MOVED** | `link` / `moved` | Reroute bent arrow (`↪`) | `M3 11.5V8a3 3 0 0 1 3-3h7 M10.2 2.3 13 5l-2.8 2.7` |
| **LINKS (out)** | `link` / `links` | Outgoing link-arrow (`↗` from frame) | `M9.2 2.5h4.3v4.3 M13.5 2.5 7.5 8.5 M11.5 9.5v2.7a1.3 1.3 0 0 1-1.3 1.3H3.8a1.3 1.3 0 0 1-1.3-1.3V5.8A1.3 1.3 0 0 1 3.8 4.5h2.7` |
| **LINKED FROM (in)** | `link` / `linked-from` | Incoming link-arrow (`↙` into frame) | `M13.5 2.5 7.5 8.5 M7.5 4.5v4h4 M11.5 10.5v1.7a1.3 1.3 0 0 1-1.3 1.3H3.8a1.3 1.3 0 0 1-1.3-1.3V5.8A1.3 1.3 0 0 1 3.8 4.5h1.7` |
| **SUB-PROJECTS** (legacy) | `link` / `subprojects` | Two-branch sub-tree fork | `M4 3v10 M4 6.5h4.5 M4 11.5h4.5 M11.5 6.5a1.5 1.5 0 1 0 0 .01 M11.5 11.5a1.5 1.5 0 1 0 0 .01` |
| **Gmail Wire** | `mail-wire` | Clean outline envelope | `M2 4h12v8H2Z M2.3 4.3 8 8.7l5.7-4.4` |
| **CANCEL LOG** | `log-header` / `cancel` | Circle-slash (`⊘`, matches `--bob-date-glyph-cancelled`) | `<circle cx="8" cy="8" r="5.9"/><path d="M3.83 3.83l8.34 8.34"/>` |
| **SCHEDULE LOG** | `log-header` / `schedule` | Outline calendar grid | `M2.5 4.2h11v9.3h-11Z M2.5 7.3h11 M5.3 2.2v3 M10.7 2.2v3` |
| **WORK LOG** | `log-header` / `work` | Minimal wrench / tool | `M10.8 2.4a3.4 3.4 0 0 0-3.9 4.5L3 10.8a1.5 1.5 0 1 0 2.1 2.1l3.9-3.9a3.4 3.4 0 0 0 4.5-3.9l-2 2-1.8-1.8Z` |
| **ROTTEN LOG** | `log-header` / `rotten` | Drooping leaf / decay stem | `M8 13.8V7.2 M8 7.2C8 4.2 10.5 2.4 13.5 2.4c0 3.2-2.1 5.6-5.5 5.6 M8 8.8C5.4 8.8 3.2 7.2 2.5 4.8c2.4 0 4.5 1.2 5.5 4` |
| **REOPEN LOG** | `log-header` / `reopen` | Counter-clockwise reopen loop (`↺`) | `M3.2 5.5A5.6 5.6 0 1 1 2.7 9.8 M3.2 2.3v3.4h3.4` |
| **Log Entry** | `log-entry` | Vertical timeline commit-node (`╵◦╷`, `stroke-width="1.65"`) | `<path d="M8 1.6v3.4M8 11v3.4"/><circle cx="8" cy="8" r="2.6"/>` |
| **Log Sub-Entry** | `log-subentry` | Curved sub-branch elbow (`╰`, `stroke-width="1.6"`) | `M5 2.5v4a2.5 2.5 0 0 0 2.5 2.5h4.2` |

### 5.5 Before & After Mockup of `20261201_101300.png`

```text
BEFORE (today — 4 different concepts wear `•`, orphan dot above linked from):
────────────────────────────────────────────────────────────────────────────────
[ ] # Rank each task link with a number starting at 1! ◔ 2d · + Nov 20 ▮▮▮▮ ^ranked-task-links
  •
    🪢 linked from
    SUPERSEDES  × Add support for "current intentions"! ↗ bob_done
    SUPERSEDES  × Add "forever checklist" to bob-capture-a... ↗ bob_done
    +
  ◇ Every next task should be required to have a rank too?!
    • WIP task ranks should be optional (only when rolled) and removed when refreshed!
  ⊟ Notes
    • This should work well with ⊖ bob#^numbered-capture-refs!
  • 🗓 SCHEDULE LOG
    • 2026-11-26 → 2026-11-21 — 🍅 pulled into today's Pomodoro
    • 2026-11-26 — 🎲 P0 → P1 · in 6 (3–8) days
  • 🥀 ROTTEN LOG
    • 2026-11-29 10:11 — 🤷 no reason given · kept 1× at P1
    • 2026-11-26 — 🍂 Next → Ready · after 2 keeps
    • 2026-11-25 — 🤷 no reason given · kept 2× in Next
    • 2026-11-23 — 🤷 no reason given · kept 1× in Next

AFTER (proposed — ONLY note bullets wear `•`; zero Markdown bytes changed):
────────────────────────────────────────────────────────────────────────────────
[ ] # Rank each task link with a number starting at 1! ◔ 2d · + Nov 20 ▮▮▮▮ ^ranked-task-links
  ↙ linked from                                     (no orphan line; icon aligns with label)
    SUPERSEDES  × Add support for "current intentions"! ↗ bob_done
    SUPERSEDES  × Add "forever checklist" to bob-capture-a... ↗ bob_done
    +
  ◇ Every next task should be required to have a rank too?!
    • WIP task ranks should be optional (only when rolled) and removed when refreshed!
  ⊟ Notes
    • This should work well with ⊖ bob#^numbered-capture-refs!
  ▦ SCHEDULE LOG                                    (muted header; folds to `SCHEDULE LOG · 2`)
    ╵◦╷ 2026-11-26 → 2026-11-21 — 🍅 pulled into today's Pomodoro
    ╵◦╷ 2026-11-26 — 🎲 P0 → P1 · in 6 (3–8) days
  ⚘ ROTTEN LOG                                      (muted header; folds to `ROTTEN LOG · 4`)
    ╵◦╷ 2026-11-29 10:11 — 🤷 no reason given · kept 1× at P1
    ╵◦╷ 2026-11-26 — 🍂 Next → Ready · after 2 keeps
    ╵◦╷ 2026-11-25 — 🤷 no reason given · kept 2× in Next
    ╵◦╷ 2026-11-23 — 🤷 no reason given · kept 1× in Next
```

Notice how **quietly scannable** the "After" block becomes:
- Your eye immediately splits the block into its exact anatomical zones: **Links** (`↙`) → **Reqs** (`◇`) → **Drawers & Notes** (`⊟` / `•`) → **Logs** (`▦` / `⚘` + `╵◦╷`).
- **Folded log counts (`· n`)**: Just like folded drawers (`styles.css:8576-8583`), collapsed log headers append `· 2` / `· 4` in tabular numerals via `attr(data-bob-log-count)`, making folded logs informative at zero expanded cost.
- **Closed owners (`[x]` / `[-]`)**: Apply the same Reading View strikethrough shield used for drawers (`styles.css:8612-8635`) so log headers and link rows under completed tasks stay desaturated and crisp rather than doubly struck through their icons.
- **Hover tooltips & accessibility**: Every `[data-bob-anatomy]` row sets concise `aria-label` (never raw `::`, no OS `title` colliding with prose unless intentional), e.g., `Schedule log · 2 entries · in Rank each task link…` or `Schedule log entry`.

---

## 6. Technical Architecture & Implementation Plan

### 6.1 Fixing the Live Preview Relation Wrap Bug Cleanly

In `bob-ledger-tools/styles.css`, `.cm-line` MUST stay `display: block` (changing `.cm-line` to `flex` breaks CodeMirror 6's cursor geometry and indent guides). The clean fix has two parts:

1. **Wrap the chip widget's leading emoji in a toggleable span** in `150-dependency-element.js:84`, `141-blocks-model.js:728`, and `146-relation-chip-model.js:629`:
   ```html
   <span class="bob-dep-label"><span class="bob-link-label-emoji">🪢 </span>linked from</span>
   ```
   Under `body.bob-task-anatomy-marks .bob-link-label-emoji { display: none; }`, toggling anatomy marks off cleanly restores the inline emoji inside the chip widget with zero JS coupling between `bob-dep-chips` and `bob-task-anatomy-marks`!
2. **Bound the inline-flex widget width on `.cm-line[data-bob-anatomy="link"]`:**
   ```css
   body.bob-task-anatomy-marks .cm-line[data-bob-anatomy="link"] .bob-dep-row {
     vertical-align: top;
     max-width: calc(100% - 1.5em);
   }
   body.bob-task-anatomy-marks .cm-line[data-bob-anatomy="link"] .bob-relation-row.is-labelled {
     width: calc(100% - 1.5em);
   }
   ```
   Because `.bob-relation-row.is-labelled` now fits beside `.cm-formatting-list` (`~1.2em`), it stays on **line 1** right next to the `↙` bullet-slot icon, while `.bob-relation-entry { flex-basis: 100%; }` still stacks `SUPERSEDES` entries cleanly underneath `linked from`!
3. **Reading View label parity:** In `280-plugin-dependency-render.js`, `281-plugin-blocks-render.js`, and `282-plugin-relation-render.js`, prepend a quiet `<span class="bob-dep-label">…</span>` (matching Live Preview) when decorating the `<li>` so Reading View matches Live Preview rather than hiding the label completely.

### 6.2 Unified Task Anatomy Forest Model (Single-Pass, Vector-Tested)

Instead of adding separate CM6 `ViewPlugin`s for links, logs, and Gmail wire bullets (which would re-scan the document on every edit), add one pure, memoized model fragment in `bob-ledger-tools`:

- **`src/138b-task-anatomy-model.js` (pure JS twin of Rust `task_children` + `task_block_layout`):**
  - Input: document text + optional `isMailNote(linkpath)` resolver (for direct link-only Gmail wire bullets).
  - Single top-to-bottom pass tracking frontmatter, fenced code blocks (including list-nested fences, reusing `taskDrawerFencedLines`), blockquotes, and a parent stack of active `#task` owners (so nested `#task` subtasks start their own ownership boundary and `❌ **CANCEL LOG**` under a dropped `[-]` req is recognized automatically!).
  - Outputs a flat list of annotated non-note rows `{ lineIndex, role, kind, ownerLineIndex, ownerState, ownerName, emojiSpan, entryCount }`, cached in `WeakMap(doc -> rows)` (identical to `TASK_DRAWER_DOC_MODELS` in `264-plugin-task-drawer-model.js:5` and `TASK_REQ_DOC_FORESTS` in `264-plugin-task-reqs.js:6`).
  - Backed by shared JSON conformance vectors (`tests/fixtures/task_anatomy/vectors.json` in `bob-cli`, copied into `bob-plugins`).
- **`src/264b-plugin-task-anatomy-marks.js` (Live Preview + Reading View mixin):**
  - Persisted toggle: **`Toggle task anatomy marks`** (`body.bob-task-anatomy-marks`, default `true`, stored via `saveLedgerToolsPluginDataPatch({ taskAnatomyMarks })`, synced to popouts via `registerMarkGatePopoutSync`).
  - **Live Preview (`Prec.highest(ViewPlugin)`):**
    - Adds `Decoration.line({ attributes: { "data-bob-anatomy": …, "data-bob-anatomy-kind": …, "data-bob-anatomy-owner-state": …, "data-bob-log-count": … } })` for visible lines in the forest.
    - When cursor/selection does **not** touch the line, adds `Decoration.replace({})` over `row.emojiSpan` on log headers (and on un-chipped managed link rows, e.g., legacy `SUB-PROJECTS`, empty/malformed link rows, or when `bob-dep-chips` is off).
    - Rebuilds on `docChanged`, `viewportChanged`, `selectionSet` (only rebuilding emoji-replace ranges when active line changes, or fast-pathing via cached `WeakMap(doc)`), `editorLivePreviewField`, `editorInfoField`, or refresh `StateEffect`.
  - **Reading View (`registerMarkdownPostProcessor`, priority `53`):**
    - Maps `li[data-line]` elements against the section's `taskAnatomyForest(info.text)` (matching `renderTaskDrawersIn`), applies `data-bob-anatomy*` attributes, wraps leading emoji text nodes on log headers in `<span class="bob-anatomy-source-emoji">`, and records originals in a `WeakMap` for clean toggle/unload restoration.
- **CSS (`plugins/bob-ledger-tools/styles.css`):**
  - Shared marker-replacement rule for all `[data-bob-anatomy]` rows:
    - Live Preview: hide `.cm-formatting-list` color + `.cm-formatting-list .list-bullet`, draw `::before` SVG mask; restore native source marker on `:is(.cm-active, .cm-activeLine)`.
    - Reading View: hide `li::marker` AND `li > .list-bullet`, draw `li::before` SVG mask, hide `.bob-anatomy-source-emoji`.
    - Folded log count: `.cm-line[data-bob-anatomy="log-header"]:has(.cm-fold-indicator.is-collapsed)::after` and `li[data-bob-anatomy="log-header"].is-collapsed::after`.
    - `@media (forced-colors: active)` and `@media (prefers-reduced-motion: reduce)` parity.

### 6.3 Phased Rollout Plan

1. **Phase 1 — `bob-cli` Contract, Registry Fix, Vectors, & Memory:**
   - Add `Reopen` to `ManagedTaskLogKind` (`src/native/capture/sub_bullet.rs`), `ManagedLogKind` (`src/native/task_children.rs`), `capture_pomodoros_agenda.rs`, and `log_history/parse.rs` (deciding whether Reopen entries are skipped by recall as machine-written); `reserved_drawer_keys` and `task_reqs::is_structural_container` inherit it automatically.
   - Protect direct link-only Gmail wire child bullets from `scoop_loose_notes` / `bob task tidy` (or record as a dedicated follow-up bead if scoped separately).
   - Add `tests/fixtures/task_anatomy/vectors.json` + Rust verification tests covering every row in [§4](#4-exhaustive-task-sub-bullet-taxonomy).
   - Add `sase/memory/glossary/note-bullet.md` and `sase/memory/decisions/task-block-anatomy.md` (drafts in [§7](#7-draft-glossary-term-note-bullet) and [§8](#8-draft-decisions-memory-strand-task-anatomy)), run `sase memory init`.
   - Write `docs/task-anatomy-marks.md` and update `docs/reference/vault-format.md`, `docs/task-dependencies.md` §2.4, `docs/task-drawers.md`, and `docs/task-requirements.md`.
2. **Phase 2 — `bob-plugins` Twins, Unified Anatomy Marks, & Relation Wrap Fix:**
   - Sync `REOPEN LOG` into all 4 `task-drawers-twin.js` copies (`bob-ledger-tools`, `block-id-prompt`, `bob-navigation-hotkeys`, `task-status-cycler`) and `139-task-reqs.js`.
   - Implement `138b-task-anatomy-model.js`, `264b-plugin-task-anatomy-marks.js`, widget emoji-span handoff in `150`/`141`/`146`, Reading View label parity in `280`/`281`/`282`, and `styles.css`.
   - Run `npm run build`, `npm test`, `npm run docs:check`, and add an E2E visual test modeled on `scripts/obsidian-task-drawers-look-e2e.cjs` asserting:
     - light/dark × Live Preview/Reading View screenshots;
     - stroke-width parity within 5% of the requirement diamond (`~0.10em`);
     - zero visible `.list-bullet` / `::marker` dots on every non-note row;
     - `.bob-relation-row.is-labelled` bounding-box `top` matches its `.cm-formatting-list` `top` (no orphaned bullet line!);
     - caret-line raw Markdown reveal on links, log headers, and log entries;
     - toggle off restores native markers and inline emojis cleanly.
   - Deploy with `bob plugins sync`.
3. **Phase 3 (Optional, Decoupled) — `bob-mac-capture` Polish:**
   - Decode `cancel` and `reopen` in `CaptureAgendaLog`, add drawer tray rendering in `CaptureAgendaView`, and optionally replace the emoji prefixes on `.logHeader` (`CaptureAgendaPresentation.swift:1441-1464`) with SF Symbols plus subtle timeline markers on `.logEntry` so Mac Capture and Obsidian speak the exact same visual language.

---

## 7. Draft Glossary Term: `Note Bullet`

Ready to author at `sase/memory/glossary/note-bullet.md` (followed by `sase memory init`):

```markdown
---
title: Note Bullet
description: >-
  An authored prose sub-bullet of a task (or notebook) that belongs in a drawer, under a
  requirement, or at top level on a zero-req non-^prj task — the only task sub-bullet
  that wears Obsidian's default bullet dot.
metadata:
  aliases:
    - note bullet
    - task note
    - loose note
    - drawer note
    - drawer entry
---

An authored, non-checkbox, non-managed Markdown list item that holds prose, detail, or
context for a task — i.e., any bullet that can live inside a [[task-drawer]] — or any
bullet in a [[notebook]].

**Where a note bullet lives under a `#task`.** A note bullet may appear in four valid
positions:

1. **Inside a [[task-drawer]]** (such as `- **Notes**` or `- **Future Work**`), at
   depth 1 inside the drawer or nested beneath another note bullet.
2. **Under a [[task-requirement]]**, as a note attached to that specific requirement
   (interleaved with nested requirements in authored order; a requirement never gets its
   own `Notes` drawer).
3. **Nested beneath another note bullet**, traveling with its parent bullet as one
   subtree through splits, merges, moves, and tidies.
4. **Top-level (direct child of a `#task`) ONLY when a non-`^prj` task owns no
   requirements.** These loose direct note bullets are implicit members of the task's
   `Notes` drawer. Once a task gains its first requirement, the first-req scoop (and
   `bob task tidy` for later hand-edited drift) files loose direct note bullets into
   `- **Notes**`. A [[project-task]] (`^prj`) never keeps loose task-child note bullets:
   its notes always live in the project note's `## Notes` H2 section.

**Visual identity.** Inside a `#task` block, a note bullet is the **only** sub-bullet
that keeps Obsidian's default round bullet dot (`•`). Every other task sub-bullet wears
a distinct shape in its marker slot — a square checkbox for a nested `#task`, a diamond
(`◇`/`◆`) for a [[task-requirement]], an outline tray for a [[task-drawer]] header, a
link/wire icon for managed link lines and direct Gmail wire bullets, and a log icon plus
timeline node (`╵◦╷`) for managed log headers and entries — so human notes stand apart
from structure and history at a glance.

**Operations and edge cases.** [[task-split]] promotes a splittable note bullet into a
new task and leaves a live link stub (`- [[#^id|Alias]]`) in its note/drawer slot; that
stub stays a note bullet (wearing `•` plus its inline [[task-link]] status ring). A note
bullet may contain inline wikilinks, task links, or Event Task buffer-reason prose
(`↤`/`↦`). `Ctrl+]` converts a note bullet to or from a [[task-requirement]]. Checkboxes
nested inside a drawer or under a note bullet remain ordinary checklists, never
requirements. [[task-merge]] copies note bullets into a target task, requirement, or
drawer, and project-note promotion merges loose note bullets and `Notes` into `## Notes`.

**Not a note bullet:** a [[task-requirement]], a nested `#task` subtask, a
[[task-drawer]] header (`- **Title**`), a managed link line (`DEPENDS ON`, `BLOCKS`,
`MOVED`, `LINKS`, `LINKED FROM`, legacy `Sub-projects`), a direct link-only
[[gmail-task]] wire bullet (`- [[mail/…]]`, which cannot move into a drawer without
unwiring watch), a managed log header or log entry (`CANCEL LOG`, `SCHEDULE LOG`,
`WORK LOG`, `ROTTEN LOG`, `REOPEN LOG`), or a [[pomodoro]] [[task-link]]. See
[[decisions:task-block-anatomy]], `docs/task-requirements.md`, and `docs/task-drawers.md`.
```

---

## 8. Draft Decisions Memory Strand: Task Anatomy

Ready to author at `sase/memory/decisions/task-block-anatomy.md` (followed by `sase memory init`).

> **Design note on this strand:** Per SASE decision-record rules, this strand is immutable once accepted, states **Applies to / Claim / Why / Cost / Reopens when / Evidence**, cites only checkable evidence verified in the repo, and synthesizes **the entire task anatomy architecture** — the task headline, the six canonical child zones, ownership & containment boundaries, capture/importer safety, and the display-only shape grammar — while linking every deep-dive decision record rather than duplicating their mechanics.

```markdown
---
title: A Task Block Has Six Zones And One Shape Grammar
description: >-
  Canonical anatomy of a Bob #task block: headline fields and lanes, six ordered child
  zones, closed managed-line registries, the NOTES-drawer rule, and a display-only shape
  grammar where only note bullets wear the default dot.
metadata:
  aliases:
    - task-block-anatomy
    - task anatomy
    - task block anatomy
    - dot means note
---

**Applies to.** bob-cli, bob-plugins, Bob Mac Capture, and the Bob vault.

**Claim.** Every Bob task is one self-contained Markdown outline block governed by four
structural invariants:

1. **The task headline (line 0) owns identity, lane, and fields — never Today or review
   state.** A task is a list item with a checkbox and exact whole-token `#task` outside
   fences and quotes; a nested `#task` child starts its own independent task boundary.
   The checkbox encodes lane: `[ ]` Ready, `[*]` Next (sticky), `[/]` In Progress /
   Pending (sticky), `[?]` Blocked (derived from open Depends-On targets, future
   `[scheduled::]`, or a blocked project's `^prj`), `[x]` Done, and `[-]` Cancelled
   ([[decisions:task-lanes-are-sticky]], [[decisions:projects-block-from-prj-line]]).
   Today membership is computed from today's open Pomodoro ledger and never written to
   the task line ([[decisions:today-is-read-from-the-ledger]]). Inline fields follow
   canonical order: `[type::]` / `[root::]` before freshness
   (`[fresh::] [refresh::] [keeps::] [unblocked::]`), before the Tasks suffix
   (`[scheduled::] [created::] [id::] [dependsOn::]`), with trailing `^block-id` last.
   `[id::]` and `[dependsOn::]` are derived projections of the Depends-On line
   ([[decisions:task-deps-are-depends-on-links]]); Gmail holds reuse `#awaiting_reply`
   plus `[scheduled::]` rather than a wait checkbox or wait field
   ([[decisions:gmail-reply-wait-is-a-tagged-hold]]); review tiers never add tags or
   change lanes ([[decisions:ready-is-freshness-gated]]).

2. **Direct task children occupy six canonical zones, enforced by writers and
   `bob task tidy` (never by typing-time rejection):**
   1. **Cancel Log** (`❌ **CANCEL LOG**`) — first direct child whenever present (also
      permitted as first child of a dropped `[-]` requirement).
   2. **Managed Links** (closed registry, single-line chip rows) — `⛓️ **DEPENDS ON:**`
      (dependency source of truth), `🧱 **BLOCKS:**` (generated reverse mirror), frozen
      `🧱 **MOVED:**` (retargeted dependents on moving close), `🪢 **LINKS:**` (authored
      relations), `🪢 **LINKED FROM:**` (generated inverse relations and `💬 mentions`),
      plus legacy retired `🧩 **Sub-projects:**`.
   3. **Requirements** — non-`#task` checkbox children (`- [ ]`) nested up to depth 16
      under the task or another requirement. Completion is derived from the owner
      (Met/Moot) and never written; only Drop (`[-]`), Restore (`[ ]`), and Carry
      (`[>]` stub) mutate them ([[decisions:task-reqs-are-met-with-their-task]]). A
      requirement may carry its own child note bullets and a Cancel Log when dropped,
      never drawers or task fields.
   4. **Authored Children** — loose [[glossary:note-bullet]]s (only on a zero-req,
      non-`^prj` task, as implicit members of `Notes`), direct link-only
      [[glossary:gmail-task]] wire bullets (`- [[mail/…]]`), Event Task description /
      buffer-reason bullets ([[decisions:buffer-reasons-ride-description-bullets]]), and
      nested `#task` subtasks.
   5. **Drawers** — whole-bold verbatim direct children (`- **Title**`, identity by
      case-folded `drawer_key`; ALL-CAPS recognition is retired;
      [[decisions:drawers-keep-their-names]]). Drawers hold only note bullets (never
      requirements or managed lines), are nonempty on capture creation, and map
      losslessly to/from project-note `## Title` headings. Whenever a task owns any
      requirement, all of the task's own note bullets live in `- **Notes**` (created
      first among drawers only when a note lands, `notes_drawer_birth = with_first_note`;
      the first-req scoop and `bob task tidy` file loose direct notes there). On a
      `^prj` [[glossary:project-task]], the project note's `## Notes` H2 section is
      always the notes home, even with zero requirements.
   6. **Managed Logs** (closed registry, append-only newest-first history) —
      `🗓️ **SCHEDULE LOG**`, `🛠️ **WORK LOG**`, `🥀 **ROTTEN LOG**`
      ([[decisions:rotten-keeps-are-logged]]), and `📬 **REOPEN LOG**`. Every new log
      entry (across all five logs including Cancel Log) leads with a local
      `YYYY-MM-DD HH:MM` write stamp while legacy date-only entries remain valid
      ([[decisions:task-log-entries-are-stamped-at-write]]).

   Order inside a zone is authored order; zero-req non-`^prj` tasks keep loose notes and
   drawers interleaved as authored; `bob task tidy` (and `bob tick --settle 10m`) repairs
   only open tasks so closed tasks and `done/` archives remain immutable history.

3. **Capture mirrors the block, managed registries isolate syntax, and outside text is
   escaped.** Capture's authored child syntax mirrors the on-disk task block
   ([[decisions:capture-bullets-mirror-the-task-block]],
   [[decisions:existing-task-links-carry-notes]]). Managed link and log lines form a
   closed registry checked before drawer, requirement, and note recognition; fenced code
   blocks and blockquotes are always inert; checkboxes inside drawers or under notes
   stay ordinary checklists. Outside importers (gcal, gkeep, gmail, highlights) escape
   checkbox and drawer lookalikes so imported prose never manufactures structure.

4. **Display uses one shape grammar, and only note bullets wear the default dot (`•`).**
   Without altering stored CommonMark bytes, Obsidian (and Bob Mac Capture as surfaces
   align) maps every structural role to a distinct marker shape in Bob's monochrome
   stroke grammar, with state carried by fill and status color carried on chips/rings:
   **square** = `#task`, **ring** = [[glossary:task-link]], **diamond** =
   [[glossary:task-requirement]], **tray** = [[glossary:task-drawer]] header, **link/wire
   icon** = managed link row or direct Gmail wire bullet (with redundant inline source
   emojis suppressed at rest), **log icon + timeline commit-node (`╵◦╷`)** = managed log
   header and log entries, and **default dot (`•`)** = [[glossary:note-bullet]] **only**
   (in a drawer, under a req, or top-level on a zero-req non-`^prj` task). Caret lines
   in Live Preview, source mode, GitHub, mobile, and plugin-off views reveal the raw
   Markdown bytes honestly.

**Why.** A task block carries five fundamentally different kinds of data — graph edges,
completion criteria, human notes, containers, and append-only audit logs — inside plain
Markdown lists. Grouping them into explicit, non-overlapping zones with closed managed
registries prevents features from colliding (e.g., pasted checklists turning into reqs,
shouted prose turning into drawers, links counting as Pomodoro items, or history being
rewritten on archive), while reserving `•` exclusively for note bullets makes the whole
anatomy scannable in milliseconds without adding syntax noise or breaking plain-Markdown
portability.

Rejected alternatives (accumulated across the anatomy decisions):

- **Boxed cards / callout containers for task zones.** Fights the Obsidian outliner,
  breaks Vim editing and Live Preview cursor reveal, and inflates vertical height.
- **ALL-CAPS headers or `#tag` markers for drawers.** Overloaded capitalization with
  structure, broke lossless `## Title` project round-trips, and polluted the global tag
  index ([[decisions:drawers-keep-their-names]]).
- **Subtasks (`#task`), `[req::]` fields, or a `REQUIREMENTS` drawer for criteria.**
  Conflated lightweight criteria with full lane/freshness/ID tasks or broke the rule
  that drawers hold notes ([[decisions:task-reqs-are-met-with-their-task]]).
- **One bullet per dependency, inline-field-only deps, or inferred transclusions.**
  Bloated task blocks, lost whole-vault picker/editability, or promoted quoted embeds
  ([[decisions:task-deps-are-depends-on-links]]).
- **Storing Today, review tiers, or Gmail waits as extra checkboxes/tags/fields.**
  Duplicated derived state and created multi-writer drift
  ([[decisions:today-is-read-from-the-ledger]],
  [[decisions:gmail-reply-wait-is-a-tagged-hold]],
  [[decisions:ready-is-freshness-gated]]).
- **Leaving default `•` bullets on links and logs (or doubling custom icons beside
  emojis).** Made archival log entries visually indistinguishable from live notes and
  let multicolor emojis overpower active requirements and drawers.
- **Mutating on-disk Markdown bytes to carry display icons.** Breaks plain-Markdown
  portability in GitHub, mobile, and raw source mode.

**Cost.** Every task-block parser across `bob-cli` and the four plugin twins must stay
synchronized through shared conformance vectors whenever the closed managed-link or
managed-log registry grows (forgetting `REOPEN LOG` in `task_children.rs` proved this
coupling). Display-only rendering means raw GitHub/source views still show `[ ]` under
done tasks and emoji-prefixed managed bullets, and transient hand-typed drift on
req-owning tasks persists until `bob task tidy` runs after the 10-minute settle window.

**Reopens when.** A new structural child zone is added to tasks, managed links/logs
leave plain Markdown lists for a sidecar store, or Bryan wants a different visual marker
grammar for links or logs.

**Evidence.** `docs/reference/vault-format.md`; `docs/task-dependencies.md` §2.4;
`docs/task-requirements.md` §§1–4; `docs/task-drawers.md`; `docs/task-split.md`;
`src/native/task_block_layout.rs`; `src/native/task_children.rs`;
`src/native/task_reqs.rs`; `src/native/capture_drawers.rs`;
`src/native/task_log_stamp.rs`; bob-cli commits `2d4d508` (deps), `a0961435` (reqs),
`af3ba67a` (tick tidy), `8025ab3c` (bold true-case drawers), `08165ed9` (stamped logs),
`a831177c` (frozen MOVED); `research:202611/task_reqs_display_redesign/task_reqs_display_redesign.md`;
`research:202611/true_case_drawers/true_case_drawers.md`; and this report. See also
[[glossary:note-bullet]], [[glossary:task-requirement]], [[glossary:task-drawer]],
[[glossary:task-dependency-link]], [[glossary:task-relation]], [[glossary:work-log]],
[[glossary:schedule-log]], [[glossary:rotten-log]], [[glossary:gmail-task]], and
[[glossary:project-task]].
```

---

## 9. Recommended Solution

Proceed with the plan with the five adjustments in [§3.2](#32-where-a-naive-implementation-would-go-wrong-and-how-to-adjust):

1. **Adopt the "Dot-Means-Note" display-only shape grammar** in Obsidian (`bob-ledger-tools`) using Bob's existing `16×16` monochrome stroke SVG language (`~0.10em` stroke weight) in the bullet slot, suppressing redundant leading source emojis at rest while preserving 100% honest Markdown on disk, on caret lines, and when toggled off.
2. **Use the vertical timeline commit-node (`╵◦╷`)** for all managed log entries (`╰` for nested log continuation bullets), **per-kind quiet stroke icons + folded `· n` counts** for all five log headers (`CANCEL`, `SCHEDULE`, `WORK`, `ROTTEN`, `REOPEN`), **directional link-arrow icons (`↗` / `↙`)** for `LINKS` / `LINKED FROM` alongside distinct icons for `DEPENDS ON`, `BLOCKS`, `MOVED`, legacy `SUB-PROJECTS`, and direct **Gmail wire** bullets (`- [[mail/…]]`).
3. **Fix the `.bob-relation-row.is-labelled` Live Preview line-wrap bug** and restore quiet Reading View row labels in the same pass so `20261201_101300.png`'s orphaned `•` disappears completely.
4. **Build one shared, vector-tested `taskAnatomyForest` model** (pinned by `bob-cli` `tests/fixtures/task_anatomy/vectors.json`) and close the verified `📬 **REOPEN LOG**` registry gap across Rust and all four plugin twins first.
5. **Ship `sase/memory/glossary/note-bullet.md` and `sase/memory/decisions/task-block-anatomy.md`** via `sase memory init`, update the task-format docs, verify with a light/dark × live/reading Obsidian E2E look test modeled on `obsidian-task-drawers-look-e2e.cjs`, and follow up with optional Bob Mac Capture icon polish in a decoupled phase.
