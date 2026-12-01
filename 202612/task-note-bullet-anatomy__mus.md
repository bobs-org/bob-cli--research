# Task note bullets and full-bullet anatomy icons: research and recommendation

Scope: the proposal to reserve Obsidian's default `•` for "note bullets" only,
and to give every other task sub-bullet a replacement symbol, plus a new
"note bullet" glossary term and a new "task anatomy" decisions strand.
Screenshot: `~/tmp/screenshots/20261201_101300.png` (task "Rank each task
link with a number starting at 1!"). Research checkout: `sase/repos/research`
(this report lives at `202612/task-note-bullet-anatomy__mus.md`).

## 1. What the screenshot shows

The example task has, in visual order:

1. A generated `🪢 LINKED FROM:` area at top ("linked from" + two
   `SUPERSEDES` chips + `+` button). This is the relation mirror, not a
   normal bullet.
2. One req: `◇ Every next task should be required to have a rank too?!`
   (hollow diamond = pending req).
3. One req-child note: `• WIP task ranks should be optional…` (default dot
   today).
4. One drawer header: tray-glyph + `Notes` (bullet already replaced).
5. One drawer note: `• This should work well with…` (default dot).
6. One log header: `• 🗓️ SCHEDULE LOG` (default dot + emoji in title).
7. Two schedule entries: `• 2026-11-26 → …` (default dots).
8. One log header: `• 🥀 ROTTEN LOG` (default dot + emoji in title).
9. Four rotten entries: `• 2026-11-29 10:11 — …` (default dots).

So today exactly two families have replaced bullets (req checkboxes →
diamonds, drawer headers → tray). Everything else the proposal touches —
managed link lines, log headers, log entries, req-child notes vs drawer
notes — still renders the native dot. The proposal would flip the default:
`•` becomes the marked case (notes only), and everything else gets a glyph.

## 2. Current implementation (where the two existing replacements live)

### 2.1 Req diamonds

- Glossary: `Task Requirement` ("req, task req"). A non-`#task` checkbox
  child of a task or another req, any depth; met/moot derived from the
  owner; only drop (`[-]`) and carry (`[>]`) write to it. Plain-text
  fallback is `◇`. States: pending hollow `◇`, met filled `◆`, faded when
  moot/excluded, slashed when dropped, `→` when carried. Indentation shows
  depth. A checkbox inside a drawer, under a note, in a fence/quote, or on
  a managed line is never a req.
- CSS: `plugins/bob-ledger-tools/styles.css` (~lines 8295–8472). Glyph
  variables `--bob-req-glyph-pending/met/dropped/carried` (inline SVG data
  URIs); the native checkbox is `appearance: none` and the diamond is an
  `::before` mask in `--bob-req-ink` (owner type hue). Forced-colors and
  `prefers-reduced-motion` branches exist. Unicode `◇` fallback stays in
  cards/plain text.
- Attribution: `plugins/bob-ledger-tools/src/264-plugin-task-reqs.js`
  (Live Preview CM6 extension + Reading-view postprocessor, `data-bob-req`,
  `data-bob-req-depth/state/label/notice`); twins in
  `task-status-cycler/src/195-task-reqs-twin.js`,
  `bob-navigation-hotkeys/src/695-task-reqs-twin.js`,
  `block-id-prompt/src/166-task-reqs-twin.js`; recognizer shared with
  `src/native/task_reqs.rs`.
- Look tests: `scripts/obsidian-task-reqs-look-e2e.cjs` ("criterion
  diamonds"), `scripts/obsidian-task-reqs-e2e.cjs`.

### 2.2 Drawer trays

- Glossary: `Task Drawer`. A direct non-checkbox child whose whole title is
  bold (`- **Future Work**`), notes nested beneath. Title verbatim;
  identity case-folded key. Req-owning tasks keep notes in a `NOTES`
  drawer born with the first note (`notes_drawer_birth = with_first_note`).
  Drawers sit after reqs, before logs. Managed lines/logs are never
  drawers (`138a-task-drawers-twin.js` reserved list: `SCHEDULE/ WORK/
  ROTTEN/ CANCEL LOG`, `DEPENDS ON`, `BLOCKS`, `MOVED`, `LINKS`,
  `LINKED FROM`, `Sub-projects`, `TASKS`).
- CSS: `styles.css` (~lines 8474–8650+, `bob-task-drawer-render-v1`). The
  `.cm-formatting-list .list-bullet` is hidden (`color: transparent;
  opacity: 0`) and a tray SVG (`--bob-drawer-glyph`, solid; `-empty`
  dashed variant) occupies the marker slot via `::before` mask in
  `--bob-drawer-ink` (type-hue-tinted, muted for done/cancelled owners).
  Reading view uses `li[data-bob-drawer]::marker { color: transparent }`
  + positioned `::before`. Active/caret line reveals the native marker.
  Collapsed drawers append `· count`.
- Attribution: `src/264-plugin-task-drawer-marks.js` (`data-bob-drawer`,
  `-key/count/empty/owner-state`, plus type-hue attributes); Rust side
  `src/native/capture_drawers.rs` + `src/native/task_block_layout.rs`.
- Contract docs: `docs/task-drawers.md`, `docs/task-requirements.md`
  §3, `docs/reference/vault-format.md` §§ Depends-On/Relations/Logs.
- Look tests: `scripts/obsidian-task-drawers-look-e2e.cjs` (computed-style
  + screenshot acceptance: mask geometry, stroke width, tray viewBox).

### 2.3 The shared task-block model (what "anatomy" means in code)

`src/native/task_children.rs` (`TaskChildKind`) plus
`src/native/task_block_layout.rs` (writer zones) are the code truth:

- `ManagedLink`: `DependsOn` (`⛓️ **DEPENDS ON:**`), `Blocks`
  (`🧱 **BLOCKS:**`), `Moved` (frozen `🧱 **MOVED:**`), `Links`
  (`🪢 **LINKS:**`), `LinkedFrom` (generated `🪢 **LINKED FROM:**`),
  `SubProjects` (retired `🧩`).
- `ManagedLog`: `Schedule` (`🗓️ **SCHEDULE LOG**`), `Work`
  (`🛠️ **WORK LOG**`), `Rotten` (`🥀 **ROTTEN LOG**`), `Cancel`
  (`❌ **CANCEL LOG**`). Note: `📬 **REOPEN LOG**` exists in
  `gmail/sync/reopen_plan.rs` (`REOPEN_LOG_MARKER`) and
  `docs/reference/vault-format.md`'s closed registry, but is not in the
  `ManagedLogKind` enum — a gap the anatomy strand should close one way or
  the other.
- `Requirement { mark }`, `Drawer { title }`, `NestedTask { open }`,
  `Authored` (loose notes + anything unclassified).
- Writer zones (`docs/task-requirements.md` §3, pinned by
  `task_block_layout.rs` header comments): 1 Cancel Log → 2 Managed links
  → 3 Reqs (whole subtrees) → 4 Authored (loose notes + nested `#task`
  subtasks) → 5 Drawers (NOTES first, then authored order) → 6 Logs
  (Schedule/Work/Rotten existing relative order). Under a req, children
  keep authored order and interleave; a req never gets its own NOTES
  drawer. `bob task tidy` / tick repairs drift; fresh hand edits are not
  reshuffled.

## 3. Glossary and decisions context

Relevant glossary strands (read via `sase memory read`): `task-drawer`,
`task-requirement`, `task-link` (block link; on Depends-On lines =
`task-dependency-link`; LINKS entries = `task-relation`; LINKED FROM
mirrors relations or inert `task-mention`s), `task-relation`,
`task-dependency-link`, `work-log`, `schedule-log`, `rotten-log`,
`task-decay`/`keep-streak`, `task-successor`, `task-drawer` capture rules.

Relevant decisions (roster of 94; full text via strand reads):
`task-reqs-are-met-with-their-task`, `drawers-keep-their-names`,
`capture-bullets-mirror-the-task-block` (partly superseded twice),
`task-deps-are-depends-on-links`, `existing-task-links-carry-notes`,
`capture-link-drops-blocking-deps`, `consumption-keeps-notes-and-recorded-time`,
`task-log-entries-are-stamped-at-write`, `task-decay-is-one-ladder`,
`rotten-keeps-are-logged`, `drawers-keep-their-names` zone order. The new
strand must not re-litigate these; it should cite and stack on them.

## 4. Critique: is this a good idea?

Yes, with adjustments. The goal — "which kind of thing am I looking at" at
a glance — is real: today's block mixes up to six dot-led kinds (req-child
notes, drawer notes, link lines, log headers, log entries, loose notes)
that mean different things and accept different gestures. Shape-coding the
marker slot continues the two decisions users already accepted (diamonds,
trays) and extends them coherently.

Risks that must be designed against:

1. **Icon overload.** A task with Depends-On + Links + 3 drawers + 3 logs
   could show 8+ glyphs. If every family gets a loud distinct icon, blocks
   become confetti. The fix is a quiet hierarchy: notes loudest-by-default
   (`•` stays high-contrast), everything managed quieter (muted ink,
   smaller optical size, shared stroke language with the existing tray and
   diamond).
2. **Two renderers, plus Mac.** Every glyph needs three surfaces: Live
   Preview (CM6 `cm-formatting-list` override like the tray), Reading view
   (`::marker` + `::before`), and Bob Mac Capture rendering. Anything
   CSS-only in Obsidian leaves the Mac behind; the plan must name the Mac
   surface explicitly (it already renders req diamonds and drawer trays).
3. **Plain-text fallback.** Raw Markdown, GitHub, mobile without plugins,
   and copy/paste must stay legible. Managed lines already carry leading
   emoji (`⛓️ 🧱 🪢 🗓️ 🛠️ 🥀 ❌ 📬`) — that is the fallback; bullet glyphs
   must be redundant with, never instead of, those bytes.
4. **Accessibility.** Shape + ink + position must carry meaning, never
   color alone. Keep the existing forced-colors branches and add
   sufficient shape difference (tray vs diamond vs link vs log ticks).
5. **Performance and fragility.** Per-line CM6 decorations + postprocessor
   attributes over large vaults are already the hot path; each new family
   adds selector cost. Reuse the existing attribute pipeline
   (`data-bob-*`) and the shared twin recognizers rather than new parsers.
6. **Scope creep into grammar.** This must be display-only. No Markdown
   bytes change, no new writer zones, no capture grammar bump. The
   `task_children.rs` classifier is the single recognizer both Rust and
   the JS twins already share — reuse it.

A different approach worth naming and rejecting: background shading or left
borders per zone instead of glyphs. It is quieter but collides with lane
ink, type hues, and print; glyphs in the marker slot reuse a proven slot
and survive copy/paste better. A second alternative — only three glyph
families (reqs / headers / everything-managed) — is the right fallback if
per-kind log glyphs prove noisy in user testing.

## 5. Adjustments to the requirements

1. **Narrow "note bullet" to drawer-eligible plain bullets, wherever they
   nest.** The prompt's parenthetical ("not a task req, link bullet,
   drawer header bullet, or log bullet") is right; add: a note bullet is
   also never a checkbox, never a `#task` subtask, never inside a fence or
   quote, and never the managed-line row itself. Req-child notes ARE note
   bullets (same `•`), because they are drawer-eligible content that merely
   hangs under a req. This keeps exactly one "plain note" shape.
2. **Top-level rule needs a drift clause.** "Note bullets can only be
   top-level if the task has no reqs" is the steady state (first-req scoop
   + tidy enforce it), but drift exists. Specify: a top-level plain note on
   a req-owning task still renders `•` (it is a note), and tidy files it
   into NOTES. Do not invent a seventh "orphan note" glyph.
3. **Split "log bullet" into header vs entry.** They need different
   glyphs (header = family mark; entry = quiet tick). Lumping them loses
   the header/entry scan line the screenshot already shows.
4. **Split "link bullet" into managed-line vs generated-mirror.** LINKED
   FROM and MOVED are generated/frozen history; DEPENDS ON / BLOCKS /
   LINKS are live inputs. Same base glyph, different treatment (e.g.
   generated rows at lower opacity, matching how done-owner trays mute).
5. **Explicitly out of scope:** subtask rows (stay checkboxes), Pomodoro
   task links, notebook bullets, bank rows, fence/quote content, and any
   writer/grammar change. Also out of scope: changing the existing diamond
   and tray.
6. **Name the Mac surface and the fallback contract** in the plan, or the
   feature ships half-blind.

## 6. Recommended solution

### 6.1 The taxonomy (7 marker kinds, 1 unchanged)

| # | Kind | Example rows | Marker |
|---|------|--------------|--------|
| 1 | Req | `[ ]` / `[-]` / `[>]` children | existing `◇ ◆ ⊘ →` (no change) |
| 2 | Drawer header | `- **Notes**`, `- **Future Work**` | existing tray (no change) |
| 3 | Note bullet | drawer notes, req-child notes, loose notes on zero-req tasks | default Obsidian `•` (the only `•`) |
| 4 | Managed link line | DEPENDS ON, BLOCKS, LINKS (+ SUB-PROJECTS legacy) | small chain/knot glyph, muted ink |
| 5 | Generated mirror line | LINKED FROM, MOVED | same knot at lower opacity |
| 6 | Log header | SCHEDULE / WORK / ROTTEN / CANCEL / REOPEN LOG | small per-family glyph in the marker slot (calendar / hammer / rose / cross / inbox), same stroke weight as tray |
| 7 | Log entry | `*STAMP* — body` lines under any log | quiet tick/dash at ~55–65% opacity, one shape for all logs |

Why this set: it reuses the two learned shapes, gives each managed family
exactly one new shape, and keeps the loudest symbol (`•`) for the most
common content (notes). Log entries share one tick so long Rotten/Schedule
histories stay calm; their parent header carries the family identity.

### 6.2 Visual language (beautiful, not confetti)

- One stroke language: 1.75–2.06pt round caps/joins like the existing
  diamond and tray SVGs; optical size ≤ tray height (0.78em) so managed
  rows recede.
- Ink: `color-mix(in srgb, var(--text-normal) 45%, var(--text-muted))`
  baseline (tray formula), type-hue tint where the row already carries
  `data-bob-type-hue`, muted/grayscale for done/cancelled owners and
  generated mirrors. No new hue.
- Caret-line behavior inherits the tray rule: active line reveals the
  native marker so editing never hides bytes.
- Forced-colors: map to `CanvasText`/`GrayText` like reqs; reduced motion:
  no transitions on markers.
- Reading view and Live Preview pixel-match (same SVG viewBox family as
  tray/diamond; look-e2e asserts mask geometry like
  `obsidian-task-drawers-look-e2e.cjs` does).

### 6.3 Implementation sketch (display-only)

- Recognizers: reuse `classify_task_child` (`src/native/task_children.rs`)
  as the single source; extend the JS twins (`138a-task-drawers-twin.js`,
  `139-task-reqs.js`, `264-plugin-task-reqs.js`,
  `264-plugin-task-drawer-marks.js`) with `data-bob-link="depends|blocks|
  links|mirror"` and `data-bob-log="header|entry"` attributes. No new
  parser; no grammar bump.
- Styling: one new CSS section beside the req/drawer sections in
  `plugins/bob-ledger-tools/styles.css`, gated by
  `body.bob-task-anatomy-marks` (so it ships as a toggle like
  `bob-task-drawer-marks`, default on). Mirror minimal support in Mac
  Capture's renderer.
- Tests: extend the two look-e2e suites with link/log rows (computed
  `::before` mask + screenshot), plus unit vectors for the
  header/entry/mirror split. Manual pass over the screenshot task in
  both themes × Live/Reading.
- Rollout: Obsidian-only first behind the body gate; Mac parity next;
  writers/tidy untouched. If per-family log glyphs prove noisy, collapse
  kind 6 to one "log tray" before cutting scope elsewhere.

### 6.4 Proposed glossary term: note bullet

> **Note Bullet.** A plain (non-checkbox) list bullet that is eligible to
> live in a task drawer: not a requirement, not a managed link or log row,
> not a drawer header, not a nested `#task` subtask, and not inside a fence
> or quote. Drawer notes, req-child notes, and loose notes on a req-less
> task are all note bullets and all render the default Obsidian dot. A
> top-level note bullet on a task that owns reqs is drift: it still renders
> as a note bullet, and tidy files it into `NOTES`.

### 6.5 Proposed decisions strand: task anatomy

New strand (suggested slug `task-block-anatomy`), stacking on — not
replacing — `task-reqs-are-met-with-their-task`,
`drawers-keep-their-names`, `capture-bullets-mirror-the-task-block`,
`task-deps-are-depends-on-links`, `existing-task-links-carry-notes`,
`task-log-entries-are-stamped-at-write`, `task-decay-is-one-ladder`. It
should state, in one place: the six writer zones and their order; what is
(and is not) a req / drawer / managed line / log / note bullet; the
first-req scoop + NOTES-first rules; the marker contract (diamond / tray /
knot / log glyphs / tick, `•` reserved for note bullets, emoji-in-title
as plain-text fallback, display-only, caret reveal, forced-colors); and
the open gap it closes (REOPEN LOG's place in `ManagedLogKind` vs the
vault-format registry). Reopen condition: a new bullet kind or a zone
reorder.

## 7. Verdict

Build it, with the adjustments in §5 and the quiet hierarchy in §6. It is
a natural third step after diamonds and trays, it makes task anatomy
scannable without touching a byte of Markdown, and the recognizer, style
slot, and test harness all exist. Keep it display-only, ship it behind a
body gate with Mac parity named, and let user testing decide between
per-family log glyphs and a single log tray.
