# Migrate `org.md` to a path-canonical Root Card on `root.md`

**Researcher:** grk · **Date:** 2026-12-02 · **Swarm suffix:** `__grk`
**Question:** How should Bob migrate the vault-tree terminus from `org.md` to `root.md`, modernize that note, and add a Root Card — including cabinets, extra surfaces, and a glossary term — so the result is intuitive, reliable, and beautiful? Is the plan a good idea, and what should change?
**Peer reports:** not consulted (per swarm instructions).
**Input material:** live vault `~/bob/org.md` (not `~/org/org.md`); better area notes `cash.md`, `job.md`, `gtd.md`, `love.md`, `dev.md`; type notes `area.md`, `type.md`; period note `all_time.md`; `bob.md#^migrate-org-root`; glossary Area Card, Area Note, Bank Card, Cabinet, Property Card, Period Note, Root Parent, Project Card, Notebook Card; decisions `bank-hub-is-path-canonical-never-area`, `tree-notes-walk-sibling-rings`, `theme-hue-is-config-pin-exempt-area-hash`, `notebook-routes-write-notes`; `docs/areas.md`, `docs/periods.md`, `docs/reference/vault-format.md`, `docs/reference/plugins/area-and-project-cards.md`, `docs/reference/plugins/cabinets.md`; bob-cli `src/native/areas/{graph,catalog,sync}.rs`, `src/native/periods/{report,scaffold,labels}.rs`; bob-ledger-tools `240t-plugin-property-card-note-species.js`, `249b-plugin-home-card-model.js`, `248c-plugin-bank-setup-hosts.js`; `bob areas list -f json` on 2026-12-02.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

## Bottom line

**Yes — rename `org.md` to `root.md` and give it a new property-card species. Do not make it an Area note.**

`org.md` is a zorg fossil: conversion frontmatter, a commented 2010s index, no `type`, no `summary`, no property card. The live vault file is `~/bob/org.md`. `~/org/org.md` does not exist (`~/org` is the retired zorg tree).

The rename is the easy part. The design that makes the note *worth opening* is this: **`root.md` becomes the path-canonical vault hub**, in the same family as `bank.md` (`decisions:bank-hub-is-path-canonical-never-area`). It is untyped, taskless, and identified by path. It is the area-graph sentinel (`HostKind::Root` already exists in `src/native/areas/catalog.rs`) and the period-tree parent of `all_time.md`. A new **Root Card** owns the title slot.

**Recommended solution:** one epic that (1) renames `org.md` → `root.md` with `aliases: [org]`, (2) retargets the six top-level areas from `parent: "[[area]]"` to `parent: "[[root]]"` and points the area-graph sentinel at `root.md`, (3) ships a Bank-shaped Root Card whose only extra cabinet is **Areas**, default open, plus Now chips for the current day, week, and all-time notes. Add glossary `Root Card`. Write a new decision `vault-root-is-path-canonical`. Do not give this note Projects, Notebooks, Albums, Prose, Setup, or Tasks.

## Critique of the plan

The plan as stated: migrate `~/org/org.md` to `~/org/root.md`; modernize the note to look like a better area note; add an excellent property card; think about cabinets and extra functionality; add a glossary term "root card"; lead a design that is intuitive, reliable, and beautiful.

**The idea is good.** The vault's tree terminus is real, it is currently embarrassing, and Bob already has the kit to dress a unique hub: title slot, cabinet stack, fail-open native Properties, paint-never-writes. `bob.md#^migrate-org-root` already tracks this, created 2026-12-02.

**The framing should split two jobs that `area.md` currently moonlights as one.** `docs/areas.md` says the area-graph root is "the note that the bare `[[area]]` link resolves to" and "Today's vault uses untyped `area.md`." That note is also the *type definition* for `type: "[[area]]"`, with `parent: "[[type]]"`. Top-level areas therefore parent at a type note. Periods parent at `org.md`. Literal parent walks of areas continue `area.md → type.md → org.md`. The user asked for one terminus. Today there are two, and the useful map (the nested `[!areas]` catalog) lives on the type note, which has **no property card** because `area.md` is excluded as a type note (`HOME_CARD_TYPE_NOTES` in `249b-plugin-home-card-model.js`).

Making `root.md` "look like a better area note" would repeat the bank-hub mistake: a unique hub wearing Area Settings, Ready caps, `offclock`, and a capture route. `decisions:bank-hub-is-path-canonical-never-area` already rejected that shape.

A rename-only Root Card that leaves `area.md` as the sentinel is a ceremonial period parent: `all_time.md` plus leftover zorg indexes. Nobody would open it. The Areas catalog is the reason to open the vault map.

### Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — The file is `~/bob/org.md`.** Obsidian memory and `BOB_DIR` agree: the vault is `~/bob`. `~/org` is retired zorg. Implement against `~/bob/org.md` → `~/bob/root.md`.

**ADJ-2 — Path-canonical untyped hub, never an Area.** Identity is the stem `root.md`, like `bank.md`. No `type: "[[area]]"`. No Area Settings. No Ready cap. No `offclock`. No `^prj`. `@root` refuses task capture with a bank-style hint toward `@` + an area route. `+` still opens the generic Property Editor.

**ADJ-3 — Retarget the area-graph sentinel from `area.md` to `root.md`.** This is the design that makes the card excellent. Top-level areas (six notes today: `body`, `cash`, `dev`, `gtd`, `job`, `love`) change `parent: "[[area]]"` to `parent: "[[root]]"`. `bob areas` resolves `[[root]]` / exact `root.md` as the terminal sentinel. `area.md` stays the type note (`parent: "[[type]]"`). `bob areas sync` already plans a `HostKind::Root` catalog on the sentinel; after the retarget it writes the vault-wide `[!areas]` callout on `root.md` and *removes* it from `area.md` (cleanup of a former host). `type:` stays `[[area]]`. `parent:` answers tree position.

**ADJ-4 — Terminus, not star topology.** "Every other note's parent chain should link to it at the end of the chain" means the walk ends at `root.md`. It does not mean every note's *immediate* parent is `root.md`. Projects stay under areas. Notebooks stay under their owner. `bank.md` keeps `parent: "[[cash]]"` as display affinity. Daily notes still climb the period tree to `all_time.md`, then to `root.md`.

**ADJ-5 — Cabinets: Areas plus Properties only.** Do not copy the Area Card stack. Projects, Notebooks, Albums, and Prose belong on area and project notes. Setup belongs on Bank. A Periods cabinet would duplicate the Day and Period Card. Current time is **Now chips** in the identity block, not a cabinet.

**ADJ-6 — Name the collision with Root Parent in the first glossary sentence.** Bob already uses "root" for `[root::]`, `root: true` on projects, the area-graph `HostKind::Root`, the filesystem vault root, and glossary Root Parent (reporting). The card is **Root Card**; the note is `root.md`; Root Parent stays the Stats dimension. Do not rename the card to Vault Card: Bank Card is named after `bank.md`, Area Card after the type, Root Card after `root.md`.

**ADJ-7 — Keep `aliases: [org]` and rewrite period chrome to `↑ root`.** About twenty vault wikilinks point at `[[org]]`, plus Templater defaults in `_templates/new_note.md` and `_templates/new_prose.md`. Periods hardcode `org.md` in `src/native/periods/{report,scaffold,labels}.rs` and `docs/periods.md`. That is a JSON contract break (`links.parent` on `all_time`); mark the commit `!`. Do not leave the all-time nav reading `↑ org`.

**ADJ-8 — Leave leftover zorg children as a follow-up.** `horizon.md`, `maybe.md`, `howto.md`, `term.md`, `z_key.md`, `tick.md`, `ticktock.md`, `projects.md`, `template.md`, `fake_zo_data.md`, `math.md`, `query.md`, `nozo.md`, `log.md`, and `Untitled 3.md` parent at `org` with no type. Rehoming them is real work and would bury the card. After the rename they parent at `root`. A later pass moves GTD horizons under `gtd`, drops junk, and quotes remaining `parent:` values.

**ADJ-9 — No new `bob root` CLI.** Paint from the cached `bob areas list` report and, for Now chips, the existing periods subject. `cli_rules.md` does not want a noun without a membership rule. Bank did not invent `bob bank-card`.

**ADJ-10 — Default-open the Areas cabinet on this card type.** Eighteen nested areas is the map. `open_up_to: 5` would leave it closed. Built-in `cabinets.root.areas: open`, overridable. Session state still wins after first paint.

**ADJ-11 — Do not use `bob.md` or `home.md` as the hub.** A June maybe on `bob.md` asked "Start using [[bob]] as root note instead of [[org]]?!" `bob.md` is the software project (`type: "[[project]]"`, parent `dev`). `home.md` is the physical house under `own`. The hub stem is `root.md`.

**ADJ-12 — Top-level area rails gain `↑ Root`.** `decisions:tree-notes-walk-sibling-rings` currently omits `↑` on a top-level sentinel because today's sentinel is a type note nobody visits. After this change the sentinel is a place. `]n` on `root.md` walks the six top-level areas in catalog order and wraps. On a top-level area, `↑` opens `root.md`.

**ADJ-13 — Species precedence: `root.md` immediately after `bank.md`.** `propertyCardNoteSpecies` today: bank path; exclusions; album; record; area/project; temporal; notebook; prose; ref. Insert the root path next to bank so an accidental `type: "[[area]]"` cannot steal the title slot. Add `root.md` to the type-note exclusion list for every *other* species.

**ADJ-14 — Do not preserve the zorg comment index as the body.** The current `# Master / Root Structure Note` plus the `0 = [[horizon]]` table is the opposite of a modern card. Replace it with an H1, a one-line summary, a short Bryan-owned dek, and the generated Areas catalog.

## What exists today

### The note itself

`~/bob/org.md` is 28 lines. Frontmatter is only zorg conversion keys. The body is an HTML-comment-style index of leftover structure notes. No `summary`, no `created`, no catalogs, no tasks, no card.

`bob.md#^migrate-org-root` is in progress (`[/]`), with a work log "apollo research" at 2026-12-02 15:10.

### Two trees, two termini

`bob areas list -f json` on this vault:

| Field | Value |
| --- | --- |
| `root.path` | `area.md` |
| `root.state` | `found` |
| `counts.areas` | 18 |
| `counts.top_level` | 6 |
| `counts.catalogs.current` | 5 |
| findings | none |

The six top-level areas all parent at `"[[area]]"`: `body`, `cash`, `dev`, `gtd`, `job`, `love`. Each is a modern area note: quoted parent, `type: "[[area]]"`, `summary`, `color`, machine-owned `[!areas]` / `[!projects]` / `[!notebooks]` / `[!albums]` catalogs, grouped `## Tasks`. That is the look to steal for *identity chrome*, not for *species*.

`area.md` is untyped, `parent: "[[type]]"`, and hosts the vault-wide nested Areas catalog. It is the type definition *and* the graph sentinel. It has no Area Card.

`all_time.md` is `type: "[[day]]"`, `parent: "[[org]]"`, with `[[org|↑ org]]` as its nav line. Periods are the only bob-cli production path that still hardcodes `org.md` (`report.rs` fallback `{ "id": "org", "path": "org.md", "label": "↑ org" }`, `labels.rs`, `scaffold.rs`, `docs/periods.md`, `docs/reference/vault-format.md`).

Literal parent walks already reach `org.md` for areas (`job → area.md → type.md → org.md`) and for periods (`day → week → quarter → year → all_time → org`). The area *graph* stops at `area.md` and never follows that note's `parent:`. The user's "end of the chain" is already almost true as a literal walk and false as a product walk.

![Where a parent walk ends today, and where it should end after the rename](vault_root_card__grk_assets/topology.png)

**Caption:** Today a typed area walks through `area.md` and `type.md` to `org.md`, while `all_time.md` parents at `org.md` directly. The proposal makes path-canonical `root.md` the shared terminus; `area.md` remains the type note under `type.md`.

Rendered size: 509 × 750 px; fit scale: 100.0%.

### Inbound `[[org]]` surface

Twenty Markdown files still wikilink `org`, outside `.bob/` and `_conflicts/`:

- Period: `all_time.md`
- Type catalog: `type.md`
- Zorg leftovers listed in ADJ-8
- Templates: `_templates/new_note.md` (default parent `[[org]]`), `_templates/new_prose.md`
- Tasks: `bob.md` (`Migrate [[org]] to [[root]]!`, plus an older jumper-keymap mention)

That is a small, closed rewrite. It is not a vault-wide parent-chain rewrite.

### Property-card kit the Root Card must join

Glossary Property Card already lists album, record, day, period, area, project, bank, notebook, prose, and ref. Every member:

- Mounts in the title slot in desktop Live Preview and Reading
- Fails open (Source, embeds, hover, canvas, print, mobile, damaged evidence)
- Paints from cache and confirmed bytes; never spawns bob; never writes
- Ends in a Properties cabinet (`-0`); `-` arms the pick; `--` is the ladder
- Uses `=` for the species editor and `+` for the generic Property Editor

Bank Card is the template for a unique hub: path predicate, `props_v1` only, no Area Settings, capture refusal, single extra cabinet (Setup). Root Card is the same shape with Areas instead of Setup.

Area Card is the template for *look*: species tile and kicker, H1 title, summary dek, hue pip on top-level rows, report-backed live parts that omit rather than zero, cabinet absorption of a stored `[!areas]` callout.

`docs/areas.md`: "Bob never creates the root file. `type.md` and other type notes never host." After ADJ-3, `area.md` is a type note and stops hosting. `root.md` is the root file Bryan creates by renaming.

## Cabinets and extra surfaces

![Which cabinets belong on the Root Card](vault_root_card__grk_assets/cabinets.png)

**Caption:** Keep the Areas cabinet (default open) and the Properties foot. Put current day, week, and all-time on Now chips in the identity block. Skip Projects, Notebooks, Albums, Prose, and Setup.

Rendered size: 660.227 × 760 px; fit scale: 98.9%.

| Candidate | Verdict | Why |
| --- | --- | --- |
| Areas | **Yes, default open** | This *is* the vault map. `bob areas sync` already knows how to write it on `HostKind::Root`. Absorption hides the stored `[!areas]` section while the cabinet is mounted, same as area cards. |
| Properties | **Yes, always last** | Kit foot. `created`, `summary`, `aliases`. Fold zorg conversion keys under Managed if any survive the rewrite, then delete them. |
| Now chips | **Yes, not a cabinet** | Links to today's daily note, the current ISO week, and `all_time.md`. Omit any chip whose note is missing; never invent a zero. Optional quiet Stats chip to `dash_stats.md`. Temporal accent, like period cards. |
| Projects | **No** | Eighteen areas of projects is dash-and-area work. Area cards already show local projects. |
| Notebooks, Albums, Prose | **No** | Same. Vault-wide lists are huge and steal from owners. |
| Records, Outline, Schema | **No** | Wrong species. |
| Setup | **No** | Bob's config lives in `~/.config/bob/config.yml`. Do not invent a `root:` mapping. |
| Periods / Types cabinets | **No in v1** | `all_time.md` already has a period card. `type.md` already catalogs types. A chip or related link is enough. |
| Tasks | **No** | Taskless hub. Inbox lives under `gtd`. Dash lives at `dash.md`. |

### Special functionality that *does* belong

1. **Identity.** Lucide map (or compass) tile, `ROOT` kicker, title from the first body H1 (`# Root`), summary dek wrapping two lines. No parent crumbs (terminus). Distinct accent: kit fallback, not an area hue and not cash magenta.
2. **Live counts, omit-never-zero.** `6 areas · 18 nested` from the areas report. Catalog findings as a foot lint chip. No Ready total, no Today total, no WIP — those are dash.
3. **Child walk.** `]n` / `[n` on `root.md` walks top-level areas in catalog order, wrapping. Rail is the card floor, below cabinets, per `decisions:tree-notes-walk-sibling-rings`.
4. **`=` focuses `summary`.** There is no Setup contract. Notebook Card already does this. `+` is the Property Editor.
5. **Capture refusal.** `@root` is not a task route. Mirror `@bank`: name the hub, point at an area. Mac Capture stays a thin client of that refusal.
6. **Hue walk skip.** `docs/pomodoro-homes.md` R8 already ignores `area.md` on the color walk. Ignore `root.md` the same way. Top-level area stems still supply `hue_source: area` for matching theme keys; the parent spelling in `decisions:theme-hue-is-config-pin-exempt-area-hash` changes from `[[area]]` to `[[root]]` via a new decision, not an in-place edit.

### Functionality that would make it worse

- Embedding `dash.md` or `dash_stats.md` in the body (three homes: map, lanes, minutes).
- A vault-wide Ready number (Area Card explicitly refuses subtree counts; putting one on Root would re-teach the wrong lesson).
- A `root:` YAML block (no config belongs on this note).
- Startup-homepage plugin work (out of scope; Bryan can star the note).
- Auto-creating `root.md` (`docs/areas.md`: Bob never creates the root file).

## The card, as it should look

```text
┌──────────────────────────────────────────────────────────┐
│  [map]  ROOT                                             │
│  Root                                                    │
│  The vault map. Every area, period, and type hangs       │
│  from this note.                                         │
│                                                          │
│  [2 Dec]  [W49]  [All time]  [Stats]                     │
│  6 areas · 18 nested                                     │
│                                                          │
│  ▾ Areas · 6 areas · 12 nested                      -1   │
│      body — Health and self-care…                        │
│      cash — Money, purchases, and paperwork…             │
│        recur — Chores that repeat on a fixed schedule…   │
│      dev — My software projects (bob, SASE)…             │
│      gtd — Running my GTD practice…                      │
│      job — My job search…                                │
│      love — Family and relationships…                    │
│                                                          │
│  ▸ Properties · created · aliases                   -0   │
│  ‹ love · body · cash ›                                  │
└──────────────────────────────────────────────────────────┘
```

Intuitive: opening the note shows the map. The kicker says ROOT. `-` / `--` / `-0` / `-1` are the same grammar as every other property card.

Reliable: path predicate; fail-open; paint never writes; catalogs stay bob-owned bytes in the note; Source mode still shows the `[!areas]` callout.

Beautiful: one species tile, one dek, one open map, one quiet Now row, hue pips on top-level area rows (reuse the area-catalog row renderer), no second dashboard.

### Recommended note bytes after the rewrite

```markdown
---
summary: "The vault map. Every area, period, and type hangs from this note."
aliases:
  - org
created: 2026-12-02
---
# Root

Bryan's Bob vault. Areas, periods, and types parent here at the end of their chain.

## Areas

> [!areas]
>
> - **[[body]]** — Health and self-care: doctors, meds, scans, dental, fitness, grooming, and food.
> - **[[cash]]** — Money, purchases, and paperwork: accounts, benefits, subscriptions, disputes, and taxes.
>   - **[[recur]]** — Chores that repeat on a fixed schedule: balance snapshots, Kelly's salary, and med refills.
> - **[[dev]]** — My software projects (bob, SASE), dev tooling, and upkeep of athena, my Mac, and the home network.
> - **[[gtd]]** — Running my GTD practice: planning, reviews, Pomodoros, and inbox-clearing habits.
>   …
```

No `parent:`. No `type:`. No `## Tasks`. The Areas body is whatever `bob areas sync` already emits from `area.md` today; the epic moves the host, it does not redesign the catalog grammar.

## Glossary term

New strand `glossary:Root Card` (keyword `Root Card`; no alias that says "home card" — that is the internal area/project CSS family `bob-home-card`).

Draft body, in the house voice of Bank Card and Area Card:

> A [[property-card]] for the path-canonical vault-root note `root.md`. It is the tree terminus and the area-graph sentinel: untyped, taskless, and identified by path. It is not an [[area-note]], not a [[root-parent]], and not a task home. Its ROOT tile and kicker name the species; the title comes from the eligible H1, first alias, or the stem; there are no parent crumbs. An authored `summary` is the subtitle. Now chips link the current day, the current ISO week, and `all_time` when those notes exist. One extra [[cabinet]], Areas, shows the vault-wide nested catalog `bob areas sync` writes on this host and starts open. Properties is the foot. `-` arms the cabinet pick; `-0` toggles Properties; `-1` toggles Areas; `--` is the one-rung ladder. `=` focuses `summary`; `+` opens the generic Property Editor. Painting reads local metadata, confirmed source, and the cached areas report; it never writes the vault or spawns bob. Native Properties return on uncertain evidence, Source, embeds, hover, canvas, print, and mobile. `@root` refuses task capture. See `docs/reference/plugins/root-card.md`.

Update, in the same change, these existing strands (plan memory decisions, do not silently rewrite):

- **Area Note** — top-level `parent` is `"[[root]]"`; `type` remains `"[[area]]"`; the root area catalog lives on `root.md`.
- **Area Card** — crumbs omit the `root.md` sentinel (they already omit `area.md`).
- **Cabinet** — Areas also mounts on the Root Card; card-type key `root`.
- **Property Card** — family includes Root Card; `root.md` is path-canonical like `bank.md`.
- **Period Note** — `all_time` parent is `root`.
- **Root Parent** — first-sentence distinction: reporting dimension, not the Root Card.

`docs/reference/glossary.md` is generated (`just docs-gen`).

## Decision to write

New accepted record, parallel to `decisions:bank-hub-is-path-canonical-never-area`:

**The Vault Root Is Path-Canonical `root.md`** (`vault-root-is-path-canonical`)

- **Applies to.** bob-cli, bob-plugins, the Bob vault. Mac Capture renders Bob's `@root` refusal.
- **Claim.** `root.md` is the untyped, taskless vault hub, identified by canonical path. It is the area-graph sentinel and the period parent of `all_time`. Top-level areas parent at `"[[root]]"`. Its one owner is the Root Card, gated by `props_v1`, with no Area Settings. `@root` refuses tasks. `area.md` is only the area type note.
- **Why.** Unique hubs that also wear a type import a second owner (the bank-hub close reason). Using `area.md` as sentinel conflates type with tree. Using `bob.md` conflates the software project with the vault. A `root` type note would need a type definition that is not the hub itself. Path identity is enough.
- **Rejected.** Typed Area hub; `bob.md` as root; `home.md` as root; keep `org.md`; sentinel stays `area.md` with a thin period parent on `root.md`; star topology (every note parents at root).
- **Cost.** `bob areas` JSON `root.path` and period `links.parent` change spelling (`!`). Six top-level area parents rewrite. Theme-hue "top-level" means parent `[[root]]`. Top-level rails gain `↑`. Tests that seed `area.md` as sentinel need `root.md`.
- **Reopens when.** Bryan wants tasks on the hub, or wants the type note to remain the graph sentinel.

Do not edit `decisions:bank-hub-is-path-canonical-never-area` or `decisions:theme-hue-is-config-pin-exempt-area-hash` in place. Link them.

## Implementation map

Three phases in one epic. Contract-breaking JSON (`areas` root path, period parent link) lands with `!` in the subject. Do not touch `Cargo.toml` versions or `CHANGELOG.md`.

### Phase A — Rename and period chrome

- Rename `org.md` → `root.md`; set `aliases: [org]`; write the modern frontmatter and H1; strip zorg conversion keys.
- Rewrite inbound `[[org]]` that should track the hub, including `type.md`, `all_time.md`, leftover children, and Templater defaults.
- Periods: scaffold, labels, report fallback, fixtures, `docs/periods.md`, `docs/reference/vault-format.md`. Nav becomes `[[root|↑ root]]`.
- `bob periods ensure` is create-only for existing bodies: rewrite `all_time.md` in the same transaction.

### Phase B — Sentinel retarget

- `src/native/areas/graph.rs`: resolve `root` / `root.md` instead of `area`. Keep excluding stem `area` from the regular graph so the type note cannot become a row.
- `docs/areas.md` "The root" section. Findings: `area_root_missing` can stay as a code or become `vault_root_missing`; prefer a new code with the old spelling as a hidden alias if anything parses it.
- Rewrite the six top-level `parent:` values. Quote them.
- Theme-hue top-level parent spelling.
- Tests under `tests/cli/areas.rs` and every fixture that seeded untyped `area.md` as sentinel. Keep `area.md` in fixtures that need a *type* note.
- `homeCardIsAreaSentinel`, nav-group exclusions, `docs/pomodoro-homes.md` R8, `docs/reference/plugins/bob-navigation-hotkeys.md` ("area.md, project.md, and bank.md never walk" gains `root.md` as a visitable sentinel with a child ring).
- `bob areas sync` moves the root catalog. Dry-run first.

### Phase C — Root Card

- bob-ledger-tools: Bank-shaped host (`createPropertyCardHost`, `kind: "root"`, title ownership, foot, cabinet stack). New fragments, not an Area Card flag.
- `propertyCardNoteSpecies`: root path after bank.
- Cabinets config key `root` with built-in Areas `open`.
- Absorb `[!areas]` on this host only.
- Now chips from the periods subject helper already used by intention cards.
- Plugin doc `docs/root-card.md` (mounted like `area-and-project-cards.md`). Update `cabinets.md` card-type table, architecture species list, validation scripts.
- Glossary + decision as above. `just docs-gen`.
- `=` dispatcher extension: focus `summary`.
- Capture-targets: treat `root.md` like `bank.md` (present so `@root` completes, refuse writes).

Plugin work is in the `bob-plugins` linked repo; deploy with `bob plugins sync`. Vault bytes move with `bob vault-sync` after the CLI that understands `root.md` is on every host.

### Out of scope (file as follow-ups, not this epic)

- Rehome leftover zorg indexes.
- Dash / Stats chips beyond a single Now-row link.
- Obsidian "open on startup".
- A Types cabinet.
- Using the Root Card as a command-mode jump target (nice later).

## Risks

| Risk | Mitigation |
| --- | --- |
| "Root" collides with Root Parent in talk and docs | Glossary first sentence; UI kicker is `ROOT` on the card and `root parent` stays on Stats. |
| Accidental `type: [[area]]` on `root.md` | Path wins in species precedence; `bob areas check` warns `vault_root_area_type` like `bank_hub_area_type`. |
| Test fixtures named `root.md` as a generic parent | Grep fixtures; use `hub.md` / `work.md` for generic parents; reserve `root.md` for the sentinel. |
| `]n` on root tours only six notes, `]N` currently can tour a whole type | v1 is the sibling ring of top-level areas. Do not invent a new `]N` meaning here. |
| Theme-hue top-level detection misses a missed parent rewrite | Phase B rewrites all six in one transaction; `bob areas check` fails on `area_parent_kind` if any still point at `area.md` after the sentinel moves. |
| Alias `org` keeps the old name alive forever | That is the point for old wikilinks. New chrome says `root`. |
| JSON consumers of `root.path == "area.md"` | Contract `!`; areas report schema already has `root.stem`. |

## Recommended solution

Ship **one epic** with the three phases above, in that order, so the vault is never in a state where `root.md` exists but the Areas catalog still lives on `area.md` without a card.

Product rules to freeze in the plan:

1. The hub file is `~/bob/root.md`, alias `org`, no parent, no type, no tasks.
2. The card is a new property-card species, Bank-shaped, named Root Card.
3. The area-graph sentinel is this file. Top-level areas parent at `[[root]]`. `area.md` is the type note.
4. Cabinets: Areas (default open) and Properties. Now chips in the identity block.
5. Glossary `Root Card` plus the listed strand updates. Decision `vault-root-is-path-canonical`.
6. `@root` refuses capture. Paint never writes. Fail open.

That is the design I would implement. A rename without the sentinel retarget is a missed chance; an Area-typed `root.md` is a regression against a decision Bob already paid for.

```mermaid
---
title: "Where does a parent walk end?"
config:
  flowchart:
    rankSpacing: 8
    nodeSpacing: 10
    wrappingWidth: 160
---
flowchart TB
  T_JOB["`**job.md**`"]
  T_AREA["`**area.md**`"]
  T_TYPE["`**type.md**`"]
  T_ORG["`**org.md**`"]
  T_ALL["`**all_time.md**`"]
  T_JOB -->|today| T_AREA
  T_AREA --> T_TYPE
  T_TYPE --> T_ORG
  T_ALL --> T_ORG
  T_ORG -.->|rename| P_ROOT
  P_JOB["`**job.md**`"]
  P_ALL["`**all_time.md**`"]
  P_AREA["`**area.md**`"]
  P_TYPE["`**type.md**`"]
  P_ROOT["`**root.md**`"]
  T_ORG -.-> P_JOB
  T_ORG -.-> P_ALL
  T_ORG -.-> P_AREA
  P_JOB --> P_ROOT
  P_ALL --> P_ROOT
  P_AREA --> P_TYPE
  P_TYPE --> P_ROOT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class T_JOB,T_ALL,P_JOB,P_ALL,P_AREA,P_TYPE focus
  class T_AREA,T_TYPE,T_ORG muted
  class P_ROOT outcome
```

```mermaid
---
title: "Which cabinets belong on the Root Card?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  Q1{{"`**Is it the area map?**`"}}
  Q2{{"`**Is it Properties?**`"}}
  Q3{{"`**Is it current time?**`"}}
  AREAS["`**Areas cabinet**<br/>default open`"]
  PROPS["`**Properties foot**<br/>always last`"]
  NOW["`**Now chips**<br/>not a cabinet`"]
  SKIP["`**Skip**<br/>Projects, Notebooks,<br/>Albums, Prose, Setup`"]
  Q1 -->|Yes| AREAS
  Q1 -->|No| Q2
  Q2 -->|Yes| PROPS
  Q2 -->|No| Q3
  Q3 -->|Yes| NOW
  Q3 -->|No| SKIP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class Q1,Q2,Q3 decision
  class AREAS,PROPS,NOW outcome
  class SKIP muted
```
