# Eager parent projection for ref-task reparenting

Researcher: grk
Date: 2026-12-07
Scope: bob-cli `bob ref` / `bob task move`, bob-plugins Ref Card and Ctrl+Shift+M, Bob Mac Capture Refs panel
Governing decisions: `decisions:reference-renames-keep-identity`, `decisions:reference-ids-follow-file-stems`, `decisions:open-pdf-writes-are-coordinated`, `decisions:mac-capture-is-a-thin-client`, `decisions:task-move-never-advances-the-walk`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:vault-root-is-path-canonical`, `decisions:areas-hang-from-the-vault-root`, `decisions:recurring-occurrences-walk-when-due`
Prior research: `research:202610/ref_tasks_move_into_parent_notes/ref_tasks_move_into_parent_notes.md` (J2), `research:202610/bob_ref_rename_command/bob_ref_rename_command.md`

## Verdict

Ship `bob ref reparent`. It is the right library-facing verb. Treat it as one surface on a **shared planner**, and reuse that planner everywhere a reading task changes residence.

The planner does three things in one transaction:

1. Move the open v2 reading task through the existing task-move engine.
2. Write the reference note's frontmatter `parent:` from the new residence (eager projection).
3. Heal the managed embed if the move engine has not already rewritten it.

Ctrl+Shift+M stays an editor move. Pair it with a plugin YAML twin in the **same undoable write**, so the ref note's parent updates when the task does. Do not spawn `bob` from that keymap.

This completes the v2 promise from the 202610 migrate-tasks research (J2): the reading-task home is the source of truth, and refiling the task sets the parent. Today the refile gesture exists and the list already believes it; the note, the Ref Card crumbs, and the `parent_mismatch` diagnostic wait for the next scan.

The idea is good. The stated plan is slightly too CLI-centric. The adjustments below are the difference between a second move engine and a library verb that composes the engine you already have.

## Why the pain is real

v2 already split a reference into two objects that have to agree:

| Object | Where it lives | Who owns parent |
| --- | --- | --- |
| Reading task (`#task #ref`, `^ref-<slug>`) | area, project, or inbox | Residence is the authority |
| Reference note (`type: "[[ref]]"` under `ref/`) | library path | Frontmatter `parent:` is a projection of residence |

`bob ref list -P`, the Reading Board topic line, and Mac Refs "where it lives" already read **residence**. Scan already knows how to render `parent` from residence and excludes `parent` from stored sync hashes, so a refile is not a two-sided Highlights edit. A parent-only move never demands a PDF marker write (`docs/highlights-ref-sync.md`, "Reading Tasks In Parent Notes (v2)").

What lags is everything that still reads the YAML:

- `parent_mismatch` — "frontmatter parent {shown} ≠ residence {residence}; the next scan sets it" (`src/native/ref_library/mod.rs`).
- Ref Card crumbs — local-first from `homeCardWalkAncestry(path, frontmatter)`, so they follow YAML `parent:` until scan or a write updates it (`249q-plugin-ref-note-card-model.js`).
- Overwrite `-P` — refuses `parent_mismatch` with a hint to `bob task move` (`src/native/highlights_ref/overwrite.rs`).
- Unqualified annotation follow-ups — future ones file into the **current** residence; ones already sitting in the old parent stay there.

Ctrl+Shift+M (bob-navigation-hotkeys `move-tasks-to-note`) already moves the task, parks the `]s` walk (`decisions:task-move-never-advances-the-walk`), stamps freshness, and rewrites embeds/wikilinks including `ref/` (`250-task-move.js` `otherContents` / role `external`). It does not touch YAML `parent:`. `bob task move` is the same for parent: zero awareness of `#ref` or `parent_mismatch`. Catalog excludes `task move` ("Use Ctrl+Shift+M, which moves tasks through the editor").

The Ref Card already has a Lives under row, and it is the wrong verb for a library object: Enter opens the reading task (`249v-plugin-ref-note-card-editor-routing.js`). Area and project Lives under is already a beautiful home picker with dry-run consequence lines and undo (`docs/reference/plugins/property-editor.md`). File name already routes to `bob ref rename`. Reading state already routes to the task. Parent is the missing sibling.

Bob Refs already has Rename (⌘⇧R) and Link to Today. The ⌘K menu has no Reparent item (`RefsActionsMenu.swift`). Capture "File under" already picks a **birth** parent. After birth, the panel cannot refile.

Scan remains a correct backstop and a slow one. The product should not wait for it.

## Critique of the stated plan

The request is: add `bob ref reparent` as the core, then reuse that logic so moving a ref task (Ctrl+Shift+M, for example) auto-reparents the ref note; design the other interfaces.

That split is directionally right and names the verb correctly. `reparent` matches the `parent:` field, the Lives under label, and `bob ref create -P`. `bob ref rename` is the sibling: a library noun, a previewed write, a Mac card, a catalog row, identity preserved.

What the plan under-states:

1. **The core is a planner, and the command is one caller.** A second copy of task-move inside `ref_library` will drift on dest eligibility, link repair, freshness, blocked-project rules, and capture reuse. Compose `plan_task_move` / the shared shell; then write the projection.

2. **Ctrl+Shift+M cannot call that command.** It is editor-based so one Ctrl+Z undoes the move. Spawning `bob ref reparent` after the editor write double-moves, races scan, and breaks undo. The plugin already rewrites the managed embed. The missing twin is YAML `parent:` in the same transaction.

3. **Frontmatter is still a projection.** Making YAML the authority and then moving the task was J2's rejected alternative in the migrate-tasks research. Reparent **is** moving the open reading task, then eagerly writing the projection so crumbs and diagnostics agree now.

4. **List, Reading Board, and Mac Refs are already correct after a list refresh.** They read residence. The work is YAML, crumbs, doctor/overwrite hints, follow-ups, and a library-facing gesture that does not require jumping to the task first.

5. **PDF markers stay out of this verb.** Rename takes `scan.lock` because it rewrites marker identity (`decisions:reference-ids-follow-file-stems`). Reparent is a parent-only move. Scan already says a parent-only move never demands marker write-back; only `--write-pdf` refreshes a stale marker birth hint (`decisions:open-pdf-writes-are-coordinated`).

Those are design constraints. They keep the command.

## Requirement adjustments (explicit)

These change the request. Each is justified.

### A. Shared planner is the core; `bob ref reparent` is the library verb

**Adjustment:** Implement one planner. Call it from `bob ref reparent`, from `bob task move` / capture inbox routing when the moved root is `#ref`, from Ref Card Lives under / `setting.set parent`, from the Mac Reparent card, and from Command Mode. Ctrl+Shift+M gets an editor twin of the YAML write only.

The user asked for the command to be the core. A single engine with several faces is more reliable than a CLI that other surfaces shell out to.

### B. Parent remains a projection of residence

**Adjustment:** Reparent moves the open reading task, then writes `parent:` (and heals the embed). It never treats YAML as the source of truth. Scan keeps healing `parent_mismatch` as a backstop.

This is J2, already implemented in list and scan. Eager write is the product change.

### C. Live by default, `--dry-run/-d` to plan, one scoped commit

**Adjustment:** Match `bob ref rename` and `bob ref create`, not `migrate-tasks`. A selected-row Mac/card gesture that is dry-run until `--write` would have to hide `--write` on Return. Commit exactly the changed Markdown as `bob ref reparent <stem> -> <parent>` (heal-only: `bob ref reparent <stem>`). `--offline/-o` skips both sync cycles. Hold `bob_sync.lock`. Do not hold `scan.lock`.

Rename holds both locks because it writes PDFs. Reparent does not.

### D. Open v2 reading tasks only

**Adjustment:** Refuse v1 in-note `^ref` (hint `bob ref migrate-tasks`), `multiple_open_ref_tasks`, closed/archived tasks, nested tasks, `^prj`, notebooks, albums, `root.md`, and terminal projects. Destinations are `resolve_parent` candidates (the `-P` set: vault-root areas, non-terminal vault-root projects, inboxes) that also pass task-move dest rules.

Closed finished refs stay out of v1. A done-archive parent is the archive's bound source; restore-then-reparent is a later verb.

The task-move hook may still project parent for a `#ref` task moved into any legal task-move destination, including a note `resolve_parent` would not offer. Library `-P` stays the capture-target set so birth and refile speak the same language.

### E. Omit `-P` to heal; pass `-P` to move

**Adjustment:** `bob ref reparent <REF>` with no `-P` writes `parent:` (and embed) from the current residence. `bob ref reparent <REF> -P <PARENT>` moves then projects. `-P` equal to the current residence is the heal path.

This replaces "the next scan sets it" with a named verb, and it is the doctor/overwrite repair after a Ctrl+Shift+M that landed before the plugin twin.

### F. Stamp freshness like Ctrl+Shift+M

**Adjustment:** A human refile stamps `[fresh::]` the way `bob task move -t` and Ctrl+Shift+M do. The SOURCE DEST form of `bob task move` does not stamp; reparent should, because it is the library refile.

### G. Default-escort co-resident unqualified open follow-ups on library surfaces

**Adjustment:** On CLI, Lives under, Mac, and Command Mode, move co-resident open follow-ups that were filed unqualified into the same residence (bookmark source links to this ref). Leave explicit `@route` follow-ups, follow-ups already in a third note, and closed follow-ups. Preview always names them. `-k/--keep-follow-ups` leaves them.

Ctrl+Shift+M v1 writes YAML parent + embed only. Counted-move already lets Bryan bring siblings. Auto-escort on a generic task keymap would surprise.

### H. Never write PDF markers

**Adjustment:** No marker I/O, no `scan.lock`, no `--write-pdf`. Marker `parent` is a birth hint. The next opt-in PDF write may refresh it. Identity (`id`, `^ref-…`) is unchanged (`decisions:reference-renames-keep-identity`, `decisions:reference-ids-follow-file-stems`).

### I. Additive capability `props_ref_reparent_v1`

**Adjustment:** Keep sending Lives under as `settingRoute: reading_task` so old plugins still jump to the task. New plugins that see `props_ref_reparent_v1` open the home picker on that row. Generic `prop.set parent` stays `prop_derived`. `setting.set parent` on a covered ref invokes the planner.

Shipping `stage: parent` or `route: ref_reparent` without a capability would turn Enter into "owned elsewhere" on old plugins.

### J. Catalog-include `ref-reparent`; keep `task move` excluded

**Adjustment:** `Policy::PreviewFirst`, `effect: syncs`, invalidates `references` and `tasks`, budget ~120s, preview `--dry-run`. Command Mode should offer the library verb. The catalog already excludes `task move` in favor of Ctrl+Shift+M; that exclusion stays.

### K. v1 is one reference

**Adjustment:** One `REF` per invocation. Batch heal (`--heal-all`) and Reading Board drag-and-drop are follow-ups. The board is read-only today and already displays list parent (residence).

### L. New decision record

**Adjustment:** Accept a decision along the lines of "Reference parent is projected eagerly from reading-task residence." It does not replace the identity or PDF-write decisions. It records why YAML is written at refile time, why scan remains a backstop, and why Ctrl+Shift+M is an editor twin.

## Alternatives considered

| Approach | Why it loses |
| --- | --- |
| Wait for scan to heal YAML | List is already right; crumbs, doctor, and overwrite stay wrong for minutes. Scan is a backstop. |
| YAML-first, then move the task | Rejected as J2 in 202610 migrate-tasks research. Residence is the authority. |
| New move engine inside `ref_library` | Diverges from dest rules, link repair, freshness, and capture reuse. |
| Ctrl+Shift+M shells out to `bob ref reparent` | Double-move, lock during an editor gesture, Ctrl+Z cannot rewind bob's commit. |
| Only hook `bob task move`, no `bob ref reparent` | Leaves Mac, Command Mode, doctor, and the Ref Card without a library verb. Catalog excludes `task move`. |
| Only a Ref Card picker, no CLI | Violates thin-client and catalog rules; Mac and scripts would reimplement. |
| Finder/Obsidian move of the ref note | The note stays under `ref/`. Parent is task residence, not the library folder. |
| Recapture with `bob ref create -P` | Dedupes or `--force` overwrite; can birth a second claimant. |
| Dry-run-default migrate-style command | Wrong shape for a one-row card. |
| Reparent closed/archived refs in v1 | Done-archive parent is a restore problem. |
| Dedicated Mac chord in v1 | Rename earned ⌘⇧R because it is a text field used often. Reparent is a picker; ⌘K is enough until usage says otherwise. |

## What a refile writes today versus under the proposal

**Reader question:** What stays stale after a reading-task refile today, and what would the proposed planner write immediately?

**Caption:** Today a reading-task move updates the task and its managed embed immediately, while frontmatter parent and Ref Card crumbs wait for the next scan. The proposed planner writes the parent projection in the same transaction and escorts co-resident follow-ups on library surfaces.

![Today versus proposed writes after refiling a reading task](ref_task_reparent_eager_projection__grk/fig-today-vs-proposed.svg)

Rendered with `@mermaid-js/mermaid-cli` 12.0.0. Size: 692.68 × 1052 px; fit scale: 84.9%.

```mermaid
---
title: "What does a reading-task refile write today versus under the proposal?"
accTitle: "Today versus proposed writes after refiling a reading task"
accDescr: "Today the task and managed embed update immediately while YAML parent, Ref Card crumbs, and follow-ups wait. The proposal writes the parent projection now and escorts co-resident follow-ups on library surfaces."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart LR
  subgraph TODAY["Today after Ctrl+Shift+M"]
    direction TB
    T_TASK["`**Reading task**<br/>moves now`"]
    T_EMBED["`**Managed embed**<br/>rewrites now`"]
    T_YAML["`**YAML parent**<br/>waits for scan`"]
    T_CRUMB["`**Ref Card crumbs**<br/>stay stale`"]
    T_FOLLOW["`**Follow-up tasks**<br/>stay behind`"]
    T_TASK --> T_EMBED
    T_TASK -.->|"next scan"| T_YAML
    T_YAML --> T_CRUMB
    T_TASK -.->|"left in old note"| T_FOLLOW
  end
  subgraph PROPOSED["Proposed bob ref reparent"]
    direction TB
    P_TASK["`**Reading task**<br/>moves now`"]
    P_EMBED["`**Managed embed**<br/>rewrites now`"]
    P_YAML["`**YAML parent**<br/>writes now`"]
    P_CRUMB["`**Ref Card crumbs**<br/>match residence`"]
    P_FOLLOW["`**Co-resident follow-ups**<br/>escort on CLI`"]
    P_TASK --> P_EMBED
    P_TASK ==>|"same transaction"| P_YAML
    P_YAML --> P_CRUMB
    P_TASK -.->|"library surfaces"| P_FOLLOW
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class T_TASK,T_EMBED,P_TASK,P_EMBED focus
  class T_YAML,T_CRUMB,T_FOLLOW risk
  class P_YAML,P_CRUMB,P_FOLLOW outcome
  class P_YAML,P_CRUMB,P_FOLLOW proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F
```

## Surface routing

**Reader question:** Which surfaces share the bob planner, and which is an editor twin?

**Caption:** Library surfaces and `bob task move` call one bob planner that moves the reading task and writes the parent projection. Ctrl+Shift+M stays an editor twin so undo remains one gesture.

![Reparent surface routing](ref_task_reparent_eager_projection__grk/fig-surface-routing.svg)

Rendered with `@mermaid-js/mermaid-cli` 12.0.0. Size: 637.115 × 764 px; fit scale: 100.0%.

```mermaid
---
title: "Which surfaces share the bob planner, and which is an editor twin?"
accTitle: "Reparent surface routing"
accDescr: "Library surfaces and bob task move call one bob planner. Ctrl+Shift+M stays an editor twin that writes YAML parent in the same undoable transaction."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 240
---
flowchart TD
  Q{{"`**Where is the gesture?**`"}}
  LIB["`**Library surfaces**<br/>CLI, Lives under, Mac, Command Mode`"]
  ROW{{"`**Editor move?**`"}}
  TWIN["`**Plugin YAML twin**<br/>same undo as the move`"]
  HOOK["`**task-move hook**<br/>CLI and capture routing`"]
  PLAN["`**Shared bob planner**<br/>move task, project parent`"]
  TASK["`**Reading task**<br/>new residence`"]
  PARENT["`**Parent projection**<br/>YAML plus embed`"]
  Q -->|"library note or panel"| LIB
  Q -->|"task row"| ROW
  ROW -->|Yes| TWIN
  ROW -->|No| HOOK
  LIB ==> PLAN
  HOOK --> PLAN
  PLAN --> TASK
  PLAN --> PARENT
  TWIN --> PARENT
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class Q,ROW decision
  class LIB,HOOK,PLAN,TWIN focus
  class TASK,PARENT outcome
  class PLAN,TWIN,HOOK,PARENT proposed
```

## Recommended design

### 1. Shared planner

Inputs: a resolved reference (same locator as `bob ref show` / `rename`) and an optional parent string.

Steps:

1. Select the unique open v2 reading task. Apply the refusals in adjustment D.
2. Resolve `-P` through `resolve_parent` (`src/native/parent_notes.rs`) when present. That resolver already accepts `sase`, `sase.md`, and `[[sase]]`, prefers exact stems over aliases, and refuses terminal projects, notebooks, albums, and unknown names with `capture-targets` hints.
3. If the residence already equals the destination (or `-P` was omitted): plan a parent/embed heal only.
4. Otherwise plan `plan_task_move` from residence to dest, append placement, collision-rename as today.
5. Collect co-resident unqualified open follow-ups unless `-k`.
6. Stamp freshness on moved open roots.
7. Write reference-note `parent:` as the residence wikilink (`residence_parent_value` already used by scan).
8. Confirm the managed embed points at `<dest>#^<id>`.
9. Do not touch the PDF.

Output a rename-shaped envelope: `ok`, `dry_run`, `from` / `to` residences, `moves[]`, `follow_ups[]`, `parent`, `embed`, `commit`, `sync`, `error`. Human report is colored:

```text
bob ref reparent  ea_graph  →  sase
  task     sase.md#^ref-ea_graph  (from inbox.md)
  parent   sase  (project · sase.md)
  embed    ![[sase#^ref-ea_graph]]
  follow   2 co-resident follow-ups
  commit   <sha>  bob ref reparent ea_graph -> sase
```

Heal-only omits the arrow and says `parent healed to <residence>`. Already-matching is a successful no-op, like rename's already-renamed path.

Locks and Git: the `task_command_shell` pattern task-move already uses (maintenance lock, pre/post sync, scoped commit). `-d` plans without locking.

Concurrent scan is safe enough: scan rereads the reading line and fails that PDF with `reading task changed during sync; rerun` before marker or ref-note writes. After a successful reparent, scan sees matching residence and is a no-op on parent. Both writers project residence, so last writer still agrees.

### 2. CLI `bob ref reparent`

Nest under `ref` with membership rule: *commands that change a library reference's filing, identity, or reading join.* Rename changes identity paths; reparent changes filing; today changes the Today join.

```text
bob ref reparent [OPTIONS] <REF>
  -d, --dry-run              Print the plan without moving, writing, committing, or syncing
  -f, --format human|json    Default: human
  -h, --help
  -k, --keep-follow-ups      Leave co-resident follow-ups in the old note
  -o, --offline              Commit locally; skip vault sync before and after
  -P, --parent PARENT        Destination area, project, or inbox (resolve_parent)
```

Every public long option has a short alias (`cli_rules.md`). Help examples:

```text
bob ref reparent ea_graph -P sase -d
bob ref reparent ea_graph
bob ref reparent ref/papers/attention.md -P inbox -k
```

`REF` uses the existing reference locator (path, stem, id, URL, arXiv, DOI, exact title). `-P` uses `resolve_parent`. Excellent `-h`: dest rules, heal-when-omitted, follow-up default, "does not write PDFs", pointer to Ctrl+Shift+M for in-editor refile.

This is additive. No `!` unless a published JSON field is removed or changed in meaning. New subcommand, new catalog row, new capability.

### 3. Task-move hook (automatic reparent for CLI and capture)

After a successful `plan_task_move` apply, if a moved root is `#ref` with a resolvable library note, write that note's `parent:` from the new residence (and heal embed if needed). Capture `--inbox-route` and project-note move bullets already reuse this engine (`docs/task-move.md`), so inbox triage that files a reading task out of `mac_inbox` projects parent in the same batch.

Do not escort follow-ups on this hook unless the caller is `bob ref reparent`. A generic `bob task move inbox sase -b ref-ea_graph` still heals YAML; counted-move remains how a terminal user brings siblings.

`move_same_note` stays a refusal for a real move. Heal-only is `bob ref reparent` without `-P`.

### 4. Plugin Ctrl+Shift+M YAML twin

Keep the editor move. In the same `changes` map that already rewrites source, destination, and `otherContents` (including `ref/` embeds):

- Detect moved roots tagged `#ref` whose wikilink targets a library note.
- Set that note's frontmatter `parent:` to the destination stem/wikilink.
- One undo restores task, embed, and parent.

If the ref note cannot be resolved, skip YAML; scan remains the backstop. Do not escort follow-ups here. Do not spawn bob. Walk parking is unchanged (`decisions:task-move-never-advances-the-walk`).

Birth notes still teach "refile me with Ctrl+Shift+M" (`src/native/ref_tasks/insert.rs`). After this twin, that sentence becomes true for crumbs too.

### 5. Ref Card Lives under (primary human UI in Obsidian)

This is the beautiful surface. Reuse the area/project home picker: type to rank homes (kind and hue pips, refusal text for ineligible homes), mouse or ↑/↓, Enter applies only on a current dry-run showing bob's consequence lines, then `✓ Moved · N catalogs refreshed · u undo` — except the catalogs line becomes `✓ Reparented · reading task now in sase · u undo`.

Writer: `setting.set parent` → reparent planner. The picker moves the **reading task**. It does not move the ref note file and does not rewrite the area graph.

Capability gate: `props_ref_reparent_v1`. Old plugins keep Enter = open reading task. New plugins: Enter opens the picker; a footer or `g` still jumps to the reading task (today's route). Reading row stays jump-to-task. File name stays `bob ref rename`.

Update `docs/props.md` ("To change reading state or residence, edit or move the reading task") to name Lives under and `bob ref reparent`. Update `docs/reference/plugins/ref-card.md` and `property-editor.md`.

`REF_PARENT` in `src/native/props/contract/settings.rs` stays `stage: "read_only"` on the wire until the new plugin is current; the plugin keys off the capability rather than a breaking stage change.

### 6. Mac Refs Reparent card

Thin client (`decisions:mac-capture-is-a-thin-client`). Sibling of Rename and Link to Today.

- ⌘K item **Reparent…** in the middle section, after Rename, before Link to Today.
- No dedicated chord in v1. ⌘⇧R stays rename.
- Card: current parent as the kicker, filterable list from `bob capture-targets` / the same parent completion rename-adjacent commands already use, dry-run on selection change (`bob ref reparent <REF> -P <PARENT> -d -f json`), Return runs live, Esc back.
- Prefill the current residence. Ineligible homes show bob's refusal text.
- In-flight: skip scan on that row the way rename does.
- Decode new JSON with `decodeIfPresent`; ignore unknown fields.

Capture "File under" remains the **birth** picker. Reparent is the after-birth picker. Share chrome if it stays one component; keep the verbs distinct in copy.

Inspector already has Open Reading Task. That stays.

### 7. Command Mode

Include `ref-reparent` next to `ref-rename` in `src/native/catalog/table.rs`:

- `Policy::PreviewFirst`, preview `--dry-run`
- `effect: syncs`
- `invalidates: ["references", "tasks"]`
- budget 120s (no PDF I/O)
- slots: `REF` as `ref`; parent as `text` (or a new `parent-note` slot if the table grows one — v1 can stay `text`)

Keep `task move` excluded. Users who think in library nouns get Command Mode; users who think in task rows keep Ctrl+Shift+M.

### 8. Scan, doctor, overwrite, roles

Scan's parent render stays. Change the diagnostic copy:

```text
frontmatter parent {shown} ≠ residence {residence}; bob ref reparent <stem> sets it (scan also heals)
```

Overwrite `-P` mismatch hint: `bob ref reparent <stem> -P <parent>` (today: `bob task move`).

`bob ref doctor` lists `parent_mismatch` rows with that command.

Props role string today: "Projected from where the reading task lives; move the task." Update to name `bob ref reparent` and Lives under.

### 9. Reading Board

Leave read-only in v1. It already consumes `bob ref list` parent (residence). After reparent, a refresh shows the new topic line. Drag-and-drop filing is a later delight, not a v1 requirement.

### 10. Help, docs, decision

Docs route (`docs.md`):

| Change | Page |
| --- | --- |
| New CLI | clap help + `just docs-gen` → `docs/reference/cli/ref.md` |
| Behavior | `docs/ref.md`, `docs/highlights-ref-sync.md` (eager projection; scan still heals), `docs/task-move.md` (#ref hook), `docs/props.md` |
| Plugin | `docs/reference/plugins/ref-card.md`, `property-editor.md`, bob-navigation-hotkeys move notes |
| Mac | `bob-mac-capture/docs/refs.md` |
| Design | new `decisions:` record |

`bob ref --help` gains `reparent` in alphabetical subcommand order inside the library group.

## Implementation order

bob-cli ships on the daily train (`decisions:bob-cli-releases-ride-a-daily-train`). Companion repos trail master. Order the work so each slice is usable:

1. **Planner + CLI + tests** in bob-cli. Doctor/overwrite copy. Catalog row. Capability advertised. Docs. Decision record. This slice already gives terminal, Command Mode, and scripted repair.
2. **Task-move / capture hook** in the same bob-cli epic so inbox routing heals YAML without waiting for the plugin.
3. **Ref Card Lives under picker + Ctrl+Shift+M YAML twin** in bob-plugins, gated on the capability.
4. **Mac Reparent card**, decoding the JSON from slice 1.

Slice 1 is enough to stop telling people "the next scan sets it." Slice 3 is what makes the library note feel like it has a home. Slice 4 is what makes Highlights-frontmost refile possible.

## Risks

- **Two parent writers (planner and scan).** Both project residence. Scan already treats parent-only as non-marker. Keep it that way.
- **Plugin twin vs bob hook on the same move.** Ctrl+Shift+M is editor-only; it never calls bob. No double YAML write. Capture/CLI go through bob only.
- **Follow-up identification.** Depend on the bookmark source link to this ref plus co-residence, not on adjacency in the file. Adjacent unrelated tasks must stay.
- **Old plugins.** Capability gate; keep `reading_task` route on the wire.
- **Blocked destination `^prj`.** Reuse task-move's rule: only `[?]` tasks may enter. Ready/Next/Pending readings need Ctrl+Shift+M's interactive promotion, or the user unblocks first. CLI says so.
- **Freshness / type relocation.** Moving a reading without `[type::]` into a note with a different inherited type relocates Task Links (task-move D8). That is correct and must stay in the composed engine.
- **Mac CI.** Thin-client card is macOS-gated; land JSON first so the app can decode on a later train.

## Recommended solution

Build **eager parent projection** around a shared planner.

- **Verb:** `bob ref reparent <REF> [-P PARENT]` — live, `-d` to plan, `-f json`, `-o`, `-k` to leave follow-ups, scoped commit, `bob_sync.lock` only, no PDF writes.
- **Heal:** omit `-P` (or pass the current residence) to write YAML from where the task already lives.
- **Automatic:** hook `bob task move` and capture inbox routing so any `#ref` residence change projects parent. Plugin Ctrl+Shift+M writes YAML in the same editor transaction.
- **Beautiful faces:** Ref Card Lives under becomes the area/project home picker (capability `props_ref_reparent_v1`); Mac ⌘K **Reparent…** card, thin client of the CLI; Command Mode via catalog `ref-reparent`.
- **Leave:** Reading Board read-only; closed-ref reparent; batch heal; dedicated Mac chord; `scan.lock`; a second move engine; YAML-as-authority.

That is the intuitive path (refile the reading, the note follows), the reliable path (one planner, scan as backstop, undo preserved on the keymap), and the beautiful path (the same Lives under picker the rest of the vault already taught Bryan, with consequence preview and undo).
