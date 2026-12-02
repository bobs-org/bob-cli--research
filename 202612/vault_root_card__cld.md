# The vault root: `org.md` → `root.md`, and a Root Card (cld)

*Researcher: cld · 2026-12-02 · swarm member 5 of 5. Written independently; no peer
report was opened.*

![Root Card mockup](vault_root_card__cld_mock.png)

*Figure 1. Root Card mockup in the dark theme, at the end of Phase D. The ring around the
tile is the six top-level areas' hues. LIFE and TIME are the two compass rows. Areas is
the bob-owned `[!areas]` catalog absorbed into a cabinet, shown open. Branches lists every
other direct child of the root. The green reach chip arrives only in Phase E.*

---

## 0. TL;DR

- **Do it.** `org.md` is a zorg fossil. Its body is zorg `#` comments, so it renders as a
  stack of H1 headings. Its frontmatter says it is generated from `org.zo`, and half its
  links point at dead zorg hubs. Yet 5,041 notes route through it: every daily note via
  `all_time`, and every area, project, and notebook via `type`. The rename is cheap: about
  20 vault files, 4 bob-cli code sites (all in `periods/`), and 0 plugin source sites. The
  real win is not the new name. It is giving the tree a living root.
- **One path correction.** The note is `~/bob/org.md`, the Bob vault. `~/org/` is the old
  zorg tree and holds `org.zo`, not `org.md`. The target is `~/bob/root.md`.
- **Make the root path-canonical and untyped, like `bank.md`.** No `type: "[[root]]"`.
  Exactly one owner, the Root Card. This follows the
  `decisions:bank-hub-is-path-canonical-never-area` precedent.
- **The card is a calm map, not a second dashboard.** It has:
  - identity: a medallion tile ringed in the top-level area hues, a `ROOT` kicker, the
    title, and a `summary` dek;
  - two compass rows: **LIFE** (top-level areas) and **TIME** (today → week → quarter →
    year → all time);
  - two content cabinets above Properties: **Areas** (the whole area forest) and
    **Branches** (every other direct child of the root).
  - no Today, Ready, or lane counts; `dash.md` owns those.
- **Requirement adjustment I recommend most strongly:** move the **Areas root** from
  `area.md` (a type note) to `root.md`.
  - The six top-level areas get `parent: "[[root]]"`.
  - bob's `## Areas` forest moves onto the root, and the existing Areas cabinet absorbs
    it (`decisions:cabinets-absorb-catalogs-at-render-time`).
  - The vault tree then reads cleanly: **root → life (areas), time (`all_time`), kinds
    (`type`)**.
  - This changes a contract, so it needs a decision record and Bryan's explicit yes.
- **Do not port the zorg `=X` jumpers onto the root.**
  - On card notes, `=` is the species-editor key; elsewhere it is Vim's reindent operator.
  - Instead: add an **Open vault root** command, make the card's chips the "doors", and
    use the existing `Ctrl+=` child picker.
  - Re-scope the pending `^ch-jumper-keymaps` task accordingly.
- **Special functionality worth building next (Phase E):** a bob-owned *reach* check,
  i.e. "does every note's parent chain end at the root?". It surfaces as one quiet chip on
  the card. It is the only readout that belongs on the root, because it checks the very
  invariant the root exists for. Today it would be loud: about 1,600 Markdown files do not
  reach `org`, mostly machine-generated or legacy. So it needs a scoped contract first.
- **Glossary:** add one new term, **Root Card** (aka *root note*, *vault root*),
  following the Bank Card precedent of one term covering hub plus card. It needs explicit
  *Not* clauses, because "root" is already the most overloaded word in Bob. Five related
  terms need small edits (§8).

---

## 1. What exists today (evidence)

### 1.1 The note

`~/bob/org.md` (1.1 KB, unchanged since the vault import) is the zorg converter's
rendering of `~/org/org.zo`:

```markdown
---
generated_from_zorg: true
zorg_source: "org.zo"
...
---
# Master / Root Structure Note
#
# 0 = [[horizon]]      | Horizons of Focus
# 1 = [[template]]     | Template files
...
# U = [[tick]]         | Tickler Files (legacy)
```

- **Every line is a Markdown ATX heading.** The note renders as 17 H1s, some of them
  empty, and the Outline pane shows 17 H1s too.
- **The `0 = …` / `A = …` letters are zorg *jumper* keys.** In zorg Neovim,
  `legacy_zorg/config/nav_keymaps.lua` maps `=x` per buffer to "search `^# X = ` and
  open that link". It also maps `=X` to replace the buffer, and `=\x` / `=-x` to split.
  The pending vault task `bob.md:400` ("Add =X jumper keymaps (see [[org]])!",
  `^ch-jumper-keymaps`, scheduled 2026-12-04) wants these back in Obsidian.
- **Its zorg provenance is a live hazard.** `_meta/migration/tools/convert_zorg_core.py
  --scope full` is idempotent. If it is ever re-run, it would re-create `org.md` from
  `org.zo` beside the new `root.md`.

### 1.2 The tree today (census)

A frontmatter scan of the vault (6,684 Markdown stems) found:

- **Direct children of `org`:** 19, of three kinds:
  - **living:** `all_time` (the period tree root) and `type` (the type registry);
  - **zorg-era hubs, all `generated_from_zorg: true`, all taskless, all with an unquoted
    `parent: [[org]]`:** `horizon`, `template`, `maybe`, `z_key`, `term`, `howto`,
    `projects`, `log`, `math`, `nozo`, `query`, `ticktock`, `tick`, `fake_zo_data`;
  - **strays:** `Untitled 3.md` and the two templates.
- **Chains that end at `org`:** 5,041 of 6,684. The rest:
  - 813 `_generated/`;
  - about 511 legacy `2023/`–`2024/` zorg day, done, and habit logs;
  - 201 `lib/` bundle files;
  - 59 `prompts/`;
  - about 28 vault-root files: agent instruction files (`AGENTS.md`, `CLAUDE.md`, …),
    `Untitled*.md` drafts, and a few unparented notes.
  - By cause: 1,447 have no `parent:` and 193 have an unresolved parent (some of those are
    `[[x.md]]` spellings that Obsidian resolves but my simple scan did not).
  - **Conclusion:** "every note reaches root" is aspirational today. A reach check needs a
    scope (§7.3).
- **Today's area chains:** `dev → area → type → org`.
  - Six top-level areas use `parent: "[[area]]"`: `body` (green), `cash` (magenta), `dev`
    (blue), `gtd` (grey), `job` (aqua), `love` (yellow).
  - Eleven type notes use `parent: "[[type]]"`: `album`, `area`, `bank_month`, `day`,
    `done`, `mail`, `notebook`, `project`, `prose`, `record`, `ref`.
- **Today's period chains:** `20261202 → 2026-W49 → 2026-Q4 → 2026 → all_time → org`.

### 1.3 Everything that names `org` (the migration surface)

| Where | Sites | Notes |
| --- | --- | --- |
| Vault `parent:` lines | `type.md`, `all_time.md`, `Untitled 3.md`, and the 14 zorg hubs | The 14 hubs use unquoted `[[org]]`, which is a YAML nested list. Canonicalize to `"[[root]]"`. |
| Vault body links | `all_time.md:13` `[[org\|↑ org]]`; `bob.md` (three lines as of 2026-12-02: the `^migrate-org-root` task, the `^ch-jumper-keymaps` task, and a June note) | `^migrate-org-root` is the task for this very migration. |
| Templates | `_templates/new_note.md`, `_templates/new_prose.md` | Default `'[[org]]'` when there is no active file. This is how strays land on the root. |
| Do **not** touch | `.bob/ref-sources/**` (write-once, `decisions:reference-sources-are-preserved-write-once`), `_conflicts/**`, `_meta/migration/reports/*.tsv` | These are history and evidence. |
| bob-cli code | `src/native/periods/scaffold.rs:55,205` (all_time parent and nav line); `labels.rs:149` (`↑ org`); `report.rs:759` (JSON `{"id":"org","path":"org.md","label":"↑ org"}`); `problems.rs:168` (expected `[[org]]`) | The JSON change is a contract break, so mark the commit `!` (Gotchas). |
| bob-cli tests | `tests/fixtures/periods/scaffold-all_time.md`, `tests/cli/periods.rs` (5 fixtures), `labels.rs:230` | |
| bob-cli docs | `docs/periods.md:60,78,109-111`, `docs/reference/vault-format.md:785,835` | |
| bob-plugins source | **none** | The plugins never special-case `org`. Its untyped note simply ends crumb walks. |
| bob-plugins tests/docs | `scripts/test-navigation-parent-change.cjs:411`, `scripts/test-ledger-tools-period-notes.cjs:379,386`, `scripts/test-navigation-period-links.cjs:104,266`, `docs/bob-ledger-tools.md:631` | Fixtures use `org` only as an arbitrary untyped parent. Update them for clarity, not for correctness. |

The period-note adoption gate is `all_time.md`, not `org.md`
(`292b-plugin-period-notes.js:16`), so the rename cannot accidentally switch period
notes off.

### 1.4 The property-card kit (what a new species costs)

I had a read-only sub-agent survey bob-plugins. The Bank Card is the template for a
path-canonical species:

- **Classification.** `propertyCardNoteSpecies` (`240t:188-211`) checks the bank path
  before every exclusion, using `bankSetupIsHubPath` (`248a:29-31`, `/^bank\.md$/i`).
  A `root` species adds a sibling predicate there.
- **Registration.** `PROPERTY_CARD_KINDS` / `PROPERTY_CARD_SPECIES` (`240f:7-25`) hold
  word, tile form, and Lucide icon. The kit's rule is *"Hue says where, form says what,
  and words say both. A species never gets a hue of its own."*
- **Host.** `createPropertyCardHost({kind:"bank", titleOwnership:true, …})` (`248c:8-115`),
  title recognizer `240h:305-316`, identity model `248cb`.
- **Cabinets.** `PROPERTY_CARD_CABINET_KINDS` (`240wa:4-15`) assigns a fixed rank, and
  numbers run bottom-up with Properties as `-0`.
  - Derived cabinets have no stored callout and are registered with `derived:true`, as
    Prose is (`241tc:513-529`).
  - Absorbed cabinets (Areas, Projects, …) are gated to the area and project species
    (`241al:221-240`).
  - The `cabinets:` config card-type list lives in `240wn:8-34`.
- **Synchronous paint-time data** (never spawns bob):
  - `areasReportState()` (`241ag:23-39`): areas by path, catalogs by host, findings;
  - `projectsReportState()`;
  - `readyBudget()` and the `noteReady` snapshot;
  - the Today and plan budgets;
  - `statsCacheGet`;
  - period path helpers (`292b:80,110`, `296a:245,430`);
  - the tree index used by the Prose cabinet.
- **Areas root coupling.** The plugin keys the Areas root catalog to `area.md`
  (`241ag:181`; `kind:"root"` at `241ah:22-26,187-199`). Crumbs stop at the first parent
  that is neither an area nor a project, and drop `area` (`249b:76-82,227-284`). The
  link-walk sentinels are `area.md` and `project.md` only (`296h:13-14,588-593`).
- **Keys.**
  - On card notes, `=` fires the species editor on keydown (`248m:632-727`).
  - `-` arms the cabinet pick and `+` opens the Property Editor.
  - `Ctrl+0` opens `dash.md`'s Tasks section.
  - `Ctrl+-` opens the parent, `Ctrl+=` a child, and `Ctrl+Shift+-` changes the parent.
  - **No "go to vault root" command exists.**

In bob-cli the Areas root is a single resolution, `index.resolve_detailed(None, "area")`
in `src/native/areas/graph.rs:31`, plus `is_area_root_name` in
`src/native/notebooks/snapshot.rs:371`. Prior research chose `area.md` as the root only
because top-level areas already pointed there. That is
`research:202611/areas_catalog_design/areas_catalog_design.md` §"Root host identity",
which never considered a vault root. Nothing in the decisions roster pins `area.md` as
the Areas root.

### 1.5 Governing decisions (roster read 2026-12-02)

- `decisions:bank-hub-is-path-canonical-never-area`: path identity beats a new type for
  a fixed hub, and one note gets one card owner. **Followed.**
- `decisions:cabinets-absorb-catalogs-at-render-time`: stored callouts stay bob's bytes,
  and nothing hides without a working cabinet. **Followed** by the Areas cabinet; Branches
  is derived like Prose.
- `decisions:tree-notes-walk-sibling-rings`: the rail is the card's floor, and authored
  nav lines win. The root has no ring and therefore no rail. Phase D changes the top-level
  areas' parent, so their rails gain `↑ root`.
- `decisions:theme-hue-is-config-pin-exempt-area-hash`: the top-level area stem drives
  the hue. **Unaffected**, because the root is not an area.
- `decisions:decision-rules-are-read-at-planning-time`: the plan must cite the above and
  any new records (§9.5).
- Gotchas / `decisions:bob-cli-releases-ride-a-daily-train`: no version or CHANGELOG
  edits, and the JSON label/path change is marked `!`.

---

## 2. Critique: is this a good idea?

**Yes, and the risk is lower than it looks.**

| For | Against / risk | Mitigation |
| --- | --- | --- |
| The root is the most-traversed node in the vault (5,041 chains) and currently the ugliest note. | — | — |
| The coupling is tiny: 4 bob-cli sites, 0 plugin sites, about 20 vault files. | Ordering across three hosts (bob rides a daily train, plugins sync immediately, and the vault syncs by git). | Ship bob first, then the vault rename. The problems check may accept `[[org]]` for one train (§9.2). |
| A card makes the tree's top legible: life, time, and kinds. | **Scope creep into a dashboard.** The temptation is Today/Ready/inbox counts. | Hard rule: the root card shows structure and tree health only; `dash.md` keeps operations (§5.6). |
| `root` is the natural word for a tree's terminal node, and Bryan already has `^migrate-org-root`. | **"Root" is badly overloaded:** Root Parent, `root: true` projects with their ROOT pill, `[root:: NOTE]`, `root_hue` / `data-root-hue`, the Areas report's `kind:"root"`, and docs/areas.md's "the root". | Define it once in the glossary with explicit *Not* clauses. Use `vaultRoot*` identifiers in code. Phase D retires the competing meaning "Areas root = `area.md`". |
| The old jumper table has value: fast doors to hubs. | Porting `=X` breaks the card family's `=` grammar. | Chips plus Open vault root plus `Ctrl+=` (§7.2). |
| — | Re-running the zorg converter would resurrect `org.md`. | Add `org.zo` to `_meta/migration/skipped_sources.txt` in the same commit. |

**Would I take a different approach?** I considered three alternatives to the requested
shape. They are listed here for the record; none wins.

| Alternative | Verdict |
| --- | --- |
| `bob.md` as the root, from Bryan's own June note `bob.md:743` | Rejected. `bob.md` is the bob *project* note; it holds tasks and a `^prj`. |
| `home.md`, a Home Card | Rejected. "Home" is just as overloaded: Pomodoro homes, the plugins' internal "home cards" (`249*`), and `Ctrl+0` opens the dashboard. |
| `index.md` or `vault.md` | Weaker. It loses the tree metaphor that the parent field, crumbs, `↑`, and walks all speak. |

The one place I *would* depart from the literal request: the most valuable part of this
change is **not** the rename but the **Areas re-root** (Phase D). Without it, the root card
can show the top-level areas but cannot host the area map. The area forest would keep
hanging off a type-definition note, conflating *what a note is* with *where it lives*.

---

## 3. Requirement adjustments (explicit)

| # | Adjustment | Why | Cost |
| --- | --- | --- | --- |
| R1 | The path is `~/bob/org.md` → `~/bob/root.md`, not `~/org/…`. | `~/org` is the zorg source tree. | None. |
| R2 | `root.md` stays **untyped, taskless, parentless, path-canonical** (exact vault-root `root.md`). | Bank precedent: a `type: "[[root]]"` would be circular (the root would be its own type note) and adds classifiers for an identity already fixed by path. | bob and the plugins match the path, not a type. |
| R3 | **Re-root the Areas forest at `root.md` (Phase D).** Top-level areas get `parent: "[[root]]"`; `area.md` becomes a pure type note; bob writes `## Areas` on the root. | It gives the card its real map: the absorbed bob-owned catalog, reusing the existing Areas cabinet. Chains get shorter (`dev → root`). `Ctrl+-` from a top-level area lands on the root instead of a type note. | A contract change in bob-cli (`areas/graph.rs`, `notebooks/snapshot.rs`, docs) and the plugins (`241ag`, `249b`, `296h`), plus 6 vault lines. Needs a decision record and **Bryan's explicit yes**. |
| R4 | Re-parent the 14 zorg hubs under **one legacy hub** (suggested `zorg_legacy.md`). It keeps the old jumper table as history. | Then the root's direct children are only living structure plus genuine strays, and Branches becomes a meaningful catch-all instead of a 14-row fossil list. | 14 one-line `parent:` rewrites and one new note. Optional, but recommended. |
| R5 | **No `=X` jumpers on the root.** Add an **Open vault root** command; the chips are the doors. Re-scope `^ch-jumper-keymaps`. | `=` is the species-editor key on every card note and Vim's reindent operator elsewhere (`248m:632-727`). | A command plus a hotkey suggestion. |
| R6 | **No operational readouts** (Today, Ready vs cap, lanes, inbox count) on the root. | They already live on `dash.md` and the day strip, and a second dashboard dilutes both. | None. This removes scope. |
| R7 | The only readout is tree integrity (**reach**), and it comes in **Phase E**, after bob owns a scoped "every note reaches root" contract. | It checks the root's own invariant, but today it would report about 1,600 misses, mostly by design. | A new bob report and a decision record. |
| R8 | Glossary: **one** new term, *Root Card* (aliases *root note*, *vault root*), plus edits to five terms. | Bank Card precedent; avoids glossary sprawl. | Memory writes via `/sase_memory_write`. |
| R9 | `root.md` gets `aliases: [org]`. | Quick Switcher muscle memory, and `[[org` autocompletes to `[[root\|org]]`. | One frontmatter line. |

---

## 4. The root note itself (end state)

```markdown
---
aliases:
  - org
summary: Every note's parent chain ends here — life in areas, time in periods, kinds in types.
---

# Bugyi's Obsidian

The root of the Bob vault. Every note's `parent:` chain ends here: life in the areas
below, time in [[all_time]], and the kinds of notes in [[type]]. The zorg-era hubs
live under [[zorg_legacy]].

## Areas

> [!areas]
>
> - **[[body]]** — Health and self-care: doctors, meds, scans, dental, fitness, grooming, and food.
> - **[[cash]]** — Money, purchases, and paperwork: accounts, benefits, subscriptions, disputes, and taxes.
>   - **[[recur]]** — …
> - …
```

- **Title.** "Bugyi's Obsidian" expands *bob*; it is also the vault `AGENTS.md`'s own
  heading. It avoids the clash a bare "Bob" title would have with the `[[bob]]` project.
  This is Bryan's call; the card follows the family rule of first H1, then first alias,
  then the stem.
- **No `created:`.** The root predates the vault, and git cannot date it. Add `root` to
  the card kit's "silent about missing created" list, the same as area, notebook, prose,
  and ref (`240m:191`).
- **No zorg provenance keys.** Dropping them is what makes the note Bryan's rather than
  the converter's.
- **`## Areas` is bob-written** (Phase D). Its position is Bryan's and its content is
  bob's, as on every catalog host. Before Phase D the root note has no `## Areas` section.
- **No `## Tasks`.** The root is taskless. It is untyped, so it is never a capture route,
  a Ready lane, or a Pomodoro home. Keep it out of `walk_typed_notes`, capture targets,
  and home resolution, as the prior research required for the old Areas root.

---

## 5. The Root Card

### 5.1 Identity: what it is

| Part | Design |
| --- | --- |
| Species | `root` (word `Root`). It is the only species that never repeats, matched by exact vault-root path `/^root\.md$/i` before exclusions, next to the bank check. |
| Tile form | **`medallion`**: the family's only round tile. Every other tile is a rectangle variant (stack, sheet, leaf, plain, field, pennant, spine, folio, ribbon). |
| Icon | Lucide `tree-deciduous`, with `network` as the alternative. It reads as "the whole tree", not a growth or new-item metaphor. |
| Hue ring | A thin conic ring split into N arcs, **one per top-level area, in that area's root hue**, in catalog order. This honors the kit rule *hue says where*: the root's "where" is all of life at once. It degrades to a single neutral ink ring when the Areas report is unavailable, and to an outline under `forced-colors`. |
| Kicker | `ROOT` (CSS-uppercased word; the accessible name is "Root: Bugyi's Obsidian"). |
| Title | First eligible H1, else first alias, else `root`. It owns the inline title and hides the matching H1, like the Ref Card. |
| Dek | Authored `summary:`, up to two lines. When missing, a `＋ Add summary` ghost opens the Property Editor on `summary`. |
| Crumbs and rail | **None.** The root has no parent and no siblings, and that absence is itself the cue that you are at the top. |

### 5.2 Compass rows: the special body

Two labelled rows sit under a hairline, each with a small-caps gutter label. These rows
are what make the card a *map*.

**LIFE: the top-level areas.**

- **Content.** One chip per top-level area: hue dot plus title (family rule), with the
  area `summary` as tooltip. Order follows the Areas report's root catalog (A–Z by stem,
  bob's order). A click opens the note; Mod-click opens it in a new tab.
- **Source.** `areasReportState()`, the bob-owned forest. The client never re-derives
  the parent contract. This works before and after Phase D, because it reads the
  report's root, whatever note that is.
- **Missing data.** If the report is unavailable or stale-unavailable, **the row is
  absent**: never empty, never zero (the family rule).

**TIME: the period spine.**

- **Content.** `Wed 2 Dec › 2026-W49 › 2026-Q4 › 2026 › All time`. Today's chip wears the
  temporal accent (the family's temporal colour, never an area hue). Hovering a period
  chip shows that period's numbered `intentions`, read from local frontmatter.
- **Source.** The local period path helpers (`292b`, `296a`) plus metadata-cache
  existence. Labels follow bob's period labels.
- **Missing notes.** A missing note shows as a dashed, muted chip that opens nothing. The
  card never creates notes, consistent with the link-walk rule "derived stops open only
  existing notes".

Why rows and not cabinets:

- A cabinet is a compartment you open.
- The compass rows are the two answers you want *without* a keystroke: where life lives,
  and where today sits in time.
- Both are a single line, so they cost no vertical space worth folding.

### 5.3 Cabinets (decision in §6)

The stack, top to bottom, with bottom-up numbers:

```text
 ▸ Branches   · 3 notes   ⚠ no summary +1        2
 ▸ Areas      · 6 areas · 12 nested              1
 ▸ Properties · 3 keys                           0
```

- **Areas** (`-1`, content, absorbed). Phase D's stored `> [!areas]` forest, rendered
  by the *existing* Areas cabinet provider with its eligibility widened to the root
  species. Its header uses the existing summary shape. Before Phase D this cabinet does
  not exist, because nothing is stored on the root to absorb.
- **Branches** (`-2`, content, derived like Prose). Every direct child of the root that
  is neither an area nor `all_time`.
  - Rows use the Prose cabinet's row shape: link, then summary, with a `＋ Add summary`
    ghost when it is missing.
  - The header shows the count and a `⚠ no summary +N` attention chip.
  - It stands in for no callout and hides nothing.
  - It is ranked **above** Areas in the global order, so `--` opens Areas first.
- **Properties** (`-0`), the shared foot.

The invariant that makes the card trustworthy: **every direct child of the root appears
on the card exactly once.** Areas appear in LIFE and the Areas cabinet, `all_time` in
TIME, and everything else in Branches. A note dropped onto the root by a template default
cannot hide.

`cabinets:` config adds a `root` card type. Every cabinet starts closed, as in the family.
Bryan's current `all: areas: { open_up_to: 5 }` keeps the root's Areas cabinet closed
(18 rows). I suggest `cabinets: root: { areas: open }` in his config, because the map is
the reason to visit.

### 5.4 Keys (Live Preview Vim normal mode)

| Key | Action |
| --- | --- |
| `-` | Arm the cabinet pick (family grammar, unchanged). |
| `--` | One ladder step: opens Areas, then Branches, then drains from the top. |
| `-0` / `-1` / `-2` | Properties / Areas / Branches. |
| `=` | Species editor: **focus-or-add `summary`** in the Property Editor. There is no new editor; the root has nothing else to edit. |
| `+` | Generic Property Editor. |

### 5.5 Reliability: the same gates as the Bank Card

- The card owns the title slot only when all of these hold:
  - the path matches;
  - source and cache evidence agree;
  - `props_v1` is confirmed;
  - editor routing works.
- Otherwise native Properties and the H1 return. Source mode, embeds, hover, canvas,
  print, and mobile always show native rendering, including the stored `## Areas`
  section.
- **Painting never writes the vault and never spawns bob.** All data is already-shared
  report state, local metadata, and the tree index.
- Every report-backed part is optional:
  - with no Areas report: no LIFE row and a neutral ring;
  - with no tree index yet: no Branches until it warms, without flashing away during
    rebuilds, which is the Prose cabinet's existing behaviour.

### 5.6 What the card deliberately does **not** show

- No Today, Ready vs cap, lanes, inbox, or Pomodoro counts. `dash.md` (`Ctrl+0`) and the
  day strip own operations. A root that shows them becomes a second, weaker dashboard.
- No vault note count, because it is vanity: it counts `_generated/` too.
- No all-time stats strip or Years table. `all_time.md` owns those and is one click away
  on the TIME row.
- No Projects cabinet. Projects hang from areas, and a vault-wide project list is
  `projects.base` / dash territory.

### 5.7 Beauty notes

- **Calm.** One accent at a time: temporal on Today, area hues on LIFE, neutral
  elsewhere. Generous spacing; small-caps gutter labels; a hairline under the title
  block.
- **The medallion ring is the signature.** It is the only multi-hue object in the card
  family. It *means* something (the root holds every hue) and it changes when Bryan adds
  or recolors a top-level area.
- **Accessibility.**
  - The LIFE and TIME rows are `nav` landmarks labelled "Top-level areas" and "Periods",
    and every chip is a real link in tab order.
  - Under `prefers-reduced-motion` there are no transitions.
  - Under `forced-colors`, the ring and chip fills become outlines and the words carry
    the meaning.

---

## 6. Cabinets: which ones, and why

| Candidate | Verdict | Reasoning |
| --- | --- | --- |
| **Areas** (absorbed `[!areas]`) | **Yes (Phase D)** | It is the life map. It reuses a shipped provider and the absorption decision. It requires the re-root, because absorbing another note's callout or rendering report JSON as a body is exactly what the cabinets decision rejected. |
| **Branches** (derived direct children) | **Yes (Phase C)** | It makes "everything hanging from the root is visible" true. It catches template-default strays (`Untitled 3.md` today). It copies the Prose cabinet's derived pattern, so no new machinery is needed. |
| Properties | Yes (always) | Family foot. |
| Types (type registry with instance counts) | No | Useful once a quarter. `type` is a Branches row, and `type.md` already embeds the Bases. |
| Periods / Years | No | The TIME row plus `all_time.md`'s strip and parts table already cover it. |
| Inbox | No | Operational; dash and capture own triage. |
| Projects (vault-wide) | No | Projects live under areas; dash and Bases cover the flat list. |
| Health / Findings (aggregate of areas, projects, and periods problems) | Not as a cabinet | Problems never open cabinets and belong in a closed header's chip. Phase E's reach chip is the single health signal. Per-catalog findings stay in `bob * check`. |
| Legacy (zorg hubs) | No | R4 moves them under one hub, which then appears as one Branches row. |

The rejected "doors" idea (a cabinet of keyed jumpers) is covered in §7.2.

---

## 7. Special functionality

### 7.1 Chosen

1. **Medallion hue ring** (§5.1): identity that encodes the tree.
2. **LIFE / TIME compass rows** (§5.2): the two most common "where am I going from the
   top?" answers, with zero keystrokes.
3. **Exactly-once accounting of direct children** (§5.3): the property that makes the
   root trustworthy as the catch-all.
4. **Open vault root command.**
   - **What:** `open-vault-root` in bob-navigation-hotkeys, also exposed in the palette
     and Command Mode.
   - **Hotkey:** suggested `Ctrl+Alt+-` ("`Ctrl+-` climbs one parent; `Ctrl+Alt+-` climbs
     all the way"). I found no use of it in the plugin docs; check against the Mac's
     global bindings before claiming it.
   - **Tab reuse:** reuse an existing `root.md` tab, as `Ctrl+0` reuses `dash.md` tabs.
5. **`↑ root` on top-level area rails (Phase D).** Treat `root.md` as the "Top level"
   group for the area ring tour, but render it as a real `↑ root` stop, so `Ctrl+-` and
   the rail both climb to the root.

### 7.2 Rejected or re-scoped: `=X` jumpers

The zorg table (`0 = horizon`, …, `U = tick`) was a per-buffer jumper registry. In Bob:

- **Card notes.** `=` already opens the species editor, and fires before the next key
  arrives (`248m:632-727`).
- **Other notes.** `=X` is Vim's reindent over motion `X`.

A jumper grammar would break the card family's most consistent key. Every door the table
offered is now either a LIFE or TIME chip, a Branches row, or one `Ctrl+=` child-picker
away from the root, and `Ctrl+Alt+-` gets you to the root from anywhere.

**Recommendation:** close `^ch-jumper-keymaps` as superseded by the Root Card, or re-scope
it to "letter doors via `g`+letter in Command Mode" if Bryan still wants single-key doors.
`g`+letter is the free namespace; only `gy` and `g:` are taken. That is a separate,
later decision.

### 7.3 Phase E: reach, the root's own invariant

Bryan's definition is that every note's parent chain ends at the root. Nothing checks it
today.

- **bob owns the contract.** Add `bob tree check` (and `list`), or fold it into an
  existing Vault command, with findings:
  - `tree_parent_missing`
  - `tree_parent_unresolved`
  - `tree_parent_ambiguous`
  - `tree_cycle`
  - `tree_detached` (the chain ends at a parentless non-root note)
- **Explicit scope.** Exclude `_generated/`, `_meta/`, `_templates/`, `_conflicts/`,
  `.bob/`, and `lib/` bundle internals. Make a deliberate call on `2023/`–`2024/` zorg
  logs (parent them to their period notes, or exclude them) and on root-level agent
  instruction files (`AGENTS.md`, …).
- **Run it** in `bob nightly`, with output cached like the Areas report.
- **The card.** One chip in the title block's right slot, which holds the Ready readout
  on area cards:
  - `✓ every note reaches root` when clean (muted green);
  - `⚠ 23 strays` when not, with a tooltip by cause and a click that copies or opens the
    `bob tree check` output.
  - With no report, the chip is absent.
- **Why a separate phase.** The first honest number is about 1,600 misses, mostly by
  design. Scoping them is a contract decision, and shipping a permanently red chip on day
  one would teach Bryan to ignore it.

---

## 8. Glossary

### 8.1 New term (draft; land via `/sase_memory_write` as `glossary/root-card.md`)

> **Root Card**
>
> *aka root note, vault root*
>
> The [[property-card]] for the vault's one root note, `root.md` at the vault root
> (formerly `org.md`): the note where every `parent:` chain ends. Like the
> [[bank-card]]'s hub, the root note is identified by its canonical path, never by a
> `type:`. It is untyped, taskless, and parentless, and its only stored catalog is bob's
> `## Areas` forest of the top-level [[area-note]]s.
>
> Bob Ledger Tools paints the card in desktop Live Preview and Reading view:
>
> - **Identity.** A round medallion tile ringed in the top-level areas' hues, a `ROOT`
>   kicker, the title (first H1, else first alias, else `root`), and the one-line
>   `summary:` dek.
> - **Two compass rows.** LIFE holds the top-level areas as hue chips, from the cached
>   Areas report. TIME holds today's daily note, this week, quarter, and year, and
>   `all_time`, opening only notes that exist.
> - **Cabinets.** Above the Properties [[cabinet]] sit Areas (the absorbed `[!areas]`
>   catalog) and Branches (a derived list of every other direct child, with `＋ Add
>   summary` ghosts). Every direct child of the root therefore appears on the card
>   exactly once.
> - **No operations.** It shows no Today, Ready, or lane counts; those belong to the
>   dashboard.
> - **Keys.** `-` arms the cabinet pick, `=` focuses `summary`, and `+` opens the
>   Property Editor.
> - **Passive.** Painting never writes the vault or spawns bob, and uncertain evidence
>   restores native Properties.
>
> Not a [[root-parent]], a `root: true` project or its ROOT pill, a `[root:: NOTE]`
> field, the `area.md` type note, or `dash.md`. See `docs/reference/plugins/root-card.md`
> and [[decisions:vault-root-is-path-canonical]].

Until Phase D lands, drop the clause about `## Areas`, and Areas from the cabinet list.
Until Phase E lands, the term says nothing about reach.

### 8.2 Edits to existing terms

| Term | Edit |
| --- | --- |
| Period Note | "`all_time`'s is `org`" → "`all_time`'s is `root`". |
| Property Card | Add [[root-card]] to the family list; note that the root is path-canonical like the bank hub. |
| Cabinet | Add **Branches** (root card, derived) and the root card's Areas to the kinds list. |
| Area Note (Phase D) | "`\"[[area]]\"` for a top-level area" → "`\"[[root]]\"` for a top-level area"; "the root area note … `## Areas`" → "the root note …". |
| Root Parent | Add "Not the [[root-card]]'s root note: a walk that reaches only the root is `@unfiled`." |

---

## 9. Implementation sketch (for the planner)

### 9.1 Phase A: bob-cli root constant (small)

- One `pub(crate) const VAULT_ROOT_STEM: &str = "root";` (a new `vault_root` module, or
  in `parent_notes.rs`). Use it in `periods/scaffold.rs`, `labels.rs` (`↑ root`),
  `report.rs` (JSON id/path/label), and `problems.rs`.
- `problems.rs` accepts `[[org]]` **or** `[[root]]` for one train, then root only. This
  absorbs host skew.
- Update the fixtures and tests (§1.3), `docs/periods.md`, and
  `docs/reference/vault-format.md`.
- Commit as `feat(periods)!: …`, because the JSON label and path change.

### 9.2 Phase B: vault migration (one commit, one host, others idle)

1. `git mv org.md root.md` (keeps `git log --follow`). Rewrite the body (§4). Add `org.zo`
   to `_meta/migration/skipped_sources.txt`.
2. Canonical quoted `parent: "[[root]]"` on `type.md`, `all_time.md`, and `Untitled 3.md`.
   Set `all_time.md:13` to `[[root|↑ root]]`.
3. R4 (recommended): create `zorg_legacy.md` (`parent: "[[root]]"`, `summary:`, and the old
   jumper table as a plain list). Re-parent the 14 hubs to `"[[zorg_legacy]]"`.
4. Templates: `'[[org]]'` → `'[[root]]'` in `new_note.md` and `new_prose.md`.
5. `bob.md`: the `^migrate-org-root` line → "Migrate `org.md` to [[root]]!" (Obsidian's auto-rename would turn
   it into "[[root]] to [[root]]"). The `^ch-jumper-keymaps` line and the June note → `[[root]]`, or close them per §7.2.
6. Leave `.bob/ref-sources/**`, `_conflicts/**`, and `_meta/migration/reports/**`
   untouched.
7. Verify:
   - `rg '\[\[org(\]\]|\|)'` finds hits only in the excluded paths;
   - `bob periods list -p` is clean;
   - Obsidian shows no unresolved `[[org]]`.

Order: **A ships on the train → B → C**. Before B, `org.md` simply has no card, which
is today's behaviour, so C can ship any time.

### 9.3 Phase C: bob-plugins Root Card (medium)

1. **Species.** Add `root` to `240f` (word `Root`, tile `medallion`, icon
   `tree-deciduous`), and a `vaultRootIsHubPath` predicate in `240t`, checked beside bank
   and before exclusions.
2. **Registries.** Add `root` to `240p` (known species), `240q` (`props_v1` gate only,
   mount-source attribute, kind allowlist), `240c` (source-cache maps), `240wn` (cabinet
   card type), `240m:191` (silent-created list), `249b:8` / `296h` exclusions, and
   `298f`/`298m`/`298n` (Property Editor mapping).
3. **Host.** Copy the bank pattern: `createPropertyCardHost({kind:"root", titleOwnership:true, …})`
   in new `24xr-plugin-root-card-*.js` fragments (≤1000 lines each).
   - Title recognizer and identity model.
   - Medallion CSS: a conic-gradient from a `--root-hues` custom property; a neutral
     single ring as fallback; an outline under forced colors.
4. **Rows.**
   - LIFE from `areasReportState()` (root catalog depth-0 rows plus the hue resolver).
   - TIME from the period helpers and metadata-cache existence. Consider reusing the
     intention card's group-rail chip renderer (`296ca`).
5. **Branches.** Add a new `240wa` kind `branches` (content role, ranked above `areas`)
   and a derived provider modelled on Prose (`241tc`): direct children of `root.md` from
   the tree index, minus area-classified notes and `all_time.md`.
6. **`=` on root.** Register in `248m`: focus-or-add `summary`.
7. **Command.** Add `open-vault-root` in bob-navigation-hotkeys.
8. **Tests.** Add `scripts/test-ledger-tools-root-card.cjs` covering:
   - species precedence: `root.md` at the vault root only, not `notes/root.md`;
   - gates and fail-open;
   - LIFE/TIME absent-not-zero;
   - Branches exactly-once accounting;
   - ring fallback.
   Also update the `org` test fixtures, run `npm run build`, `npm test`, and
   `npm run docs:check`, then `bob plugins sync`.
9. **Docs.** New `docs/root-card.md`, plus entries in `docs/cabinets.md` (Branches, the
   root card type), `docs/area-and-project-cards.md` (see-also), and
   `docs/develop/architecture.md`.

### 9.4 Phase D: Areas re-root (small–medium; needs Bryan's yes)

- **bob-cli.**
  - `areas/graph.rs:31`: resolve `VAULT_ROOT_STEM` instead of `"area"`;
    `notebooks/snapshot.rs:371`: root-name retention follows.
  - Add a soft `area_parent_legacy_root` finding for `parent: "[[area]]"`, with a teaching
    message, for one train.
  - Update `docs/areas.md` §"The root" and the fixtures.
  - Verify that the stats `area` dimension, theme hue, capture targets, and root-parent
    derivation do not key on the Areas root.
- **Vault.** Set the six top-level areas to `parent: "[[root]]"`. Run `bob areas sync`,
  which writes `## Areas` on `root.md`. Delete the now-orphaned `## Areas` section from
  `area.md` by hand: bob never touches callouts on untyped non-root notes, so it would
  otherwise linger as authored content.
- **bob-plugins.**
  - `241ag:181`: read the root path from the report rather than hard-coding `area.md`.
  - `241al:226`: Areas cabinet eligible on the root species.
  - `296h`: treat `root.md` as the area tour's "Top level" group, but give top-level
    areas a real `↑ root` stop.
  - `249b`: keep dropping the sentinel from crumbs.
- **Memory.** A new decision record, `areas-hang-from-the-vault-root`, plus the Area Note
  glossary edit.

### 9.5 Decision records to write (via `/sase_memory_write`)

1. `vault-root-is-path-canonical`: `root.md` is the untyped, taskless, path-canonical
   root and the terminal of every `parent:` chain. It has one owner (the Root Card), and
   bob owns the stem constant.
   - **Rejected:** a `root` type, `bob.md` as root, `home.md`, `=X` jumpers.
   - **Cost:** the "root" overload.
   - **Reopens when:** a second vault or a configurable root is needed.
2. `areas-hang-from-the-vault-root` (Phase D):
   - **Rejected:** keeping `area.md` as the Areas root (type/place conflation), and
     absorbing another note's catalog.
3. Later, `every-note-reaches-root` (Phase E): the scope of the reach contract.

### 9.6 Risks and checks

| Risk | Check |
| --- | --- |
| Host skew (an old bob on one host during the rename) | Phase A's accept-either rule. Areas: an old bob would strip `area.md`'s callout and report errors for a day; catalogs are derived, so nothing is lost. |
| Obsidian auto-rename rewrites write-once sources | Obsidian ignores dot-folders, but do the rename by script or `git mv` with an explicit file list and verify `.bob/` is untouched. |
| The zorg converter resurrects `org.md` | `skipped_sources.txt` entry. |
| Branches noise from template strays | Intentional; the attention chip is the nudge to file them. |
| "Root" confusion in code | `vaultRoot*` identifiers; never reuse `kind:"root"` (the Areas report's term). |
| Mac Capture | Capture grammar, routes, and previews never name `org`. I did not open the bob-mac-capture repo; a one-line `rg` in Phase A confirms it. |

---

## 10. Open questions for Bryan

1. **Phase D:** may top-level areas hang directly from `root` (R3)? This is the one real
   model change.
2. **Title:** "Bugyi's Obsidian", "Bob", or "Root"?
3. **R4:** fold the 14 zorg hubs under one `zorg_legacy` note (name?), or leave them as
   Branches rows?
4. **`^ch-jumper-keymaps`:** close it as superseded, or keep it as a later `g`+letter
   Command Mode idea?
5. **Phase E scope:** should the `2023/`–`2024/` zorg logs get period parents, or be
   excluded from reach?

---

## 11. Recommended solution

Ship **one epic in four ordered phases (A–D)** and file **Phase E as a follow-up**.

1. **A (bob-cli, small).**
   - Replace the four hard-coded `org` sites in `periods/` with one `VAULT_ROOT_STEM =
     "root"` constant.
   - Accept `[[org]]` as all_time's parent for one train.
   - Mark the JSON label and path change `!`.
2. **B (vault, one commit).**
   - `git mv org.md root.md`, then rewrite it as an untyped, parentless, taskless note:
     title, `summary`, `aliases: [org]`, a short prose intro, and no zorg keys.
   - Canonicalize every live `[[org]]` parent and link to `"[[root]]"`.
   - Point the templates at `[[root]]`.
   - Fold the 14 zorg hubs under one legacy hub.
   - Add `org.zo` to the converter skip list.
   - Leave write-once sources, conflicts, and migration reports alone.
3. **C (bob-plugins, medium): the Root Card.** A path-canonical `root` species on the
   Bank Card pattern, built from:
   - a medallion tile ringed in the top-level area hues, a `ROOT` kicker, the title, and
     the `summary` dek;
   - **LIFE** (top-level area chips) and **TIME** (today → week → quarter → year → all
     time) compass rows, absent rather than zero when data is missing;
   - a derived **Branches** cabinet above the Properties foot, so every direct child of
     the root appears exactly once;
   - `=` focuses `summary` and `+` opens the Property Editor;
   - the family's gates and fail-open.
   Add **Open vault root** (`Ctrl+Alt+-`, pending a conflict check) in place of `=X`
   jumpers. The card carries no operational counts.
4. **D (cross-repo, small–medium, after Bryan's yes).**
   - Move the Areas root from `area.md` to `root.md`: six parent lines, one bob
     resolution, and three plugin touch-points.
   - The root then hosts bob's `[!areas]` forest, which the existing Areas cabinet absorbs
     as `-1`.
   - Top-level areas gain `↑ root`.
5. **Memory.**
   - The new **Root Card** glossary term (§8.1, with its *Not* clauses).
   - Edits to Period Note, Property Card, Cabinet, Area Note, and Root Parent.
   - Decision records `vault-root-is-path-canonical` and `areas-hang-from-the-vault-root`.
6. **E (follow-up bead).** A bob-owned, scoped **reach** report ("every note reaches
   root"), run nightly and shown as one quiet chip on the card, the only readout the root
   ever carries.

The result is a root that is **intuitive** (a map of life, time, and kinds, with every
child shown once and one key to get there), **reliable** (path identity, bob-owned data,
passive paint, fail-open), and **beautiful** (one calm card whose signature ring is the
vault's own colours).
