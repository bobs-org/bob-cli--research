# `org.md` → `root.md`: the vault root and its Root Card

> **Research query:** Should the root of Bryan's Bob Obsidian vault tree, `~/org/org.md`
> (the note at the end of every other note's parent chain), migrate to `~/org/root.md`,
> and what is the best way to implement it? The change should modernize the note to look
> like his better area notes, give it an excellent new property card rendered at the top
> of the file (thinking hard about which cabinets, if any, and what other contents or
> special functionality it should have), and add a new "root card" glossary term, all
> designed to be intuitive, reliable, and beautiful. Critique the plan, clearly call out
> any justified requirement adjustments, and end with a recommended solution.

![Infographic summarizing the org.md to root.md vault-root migration and the Root Card design](root_card_infographic.png)

## Bottom line

**Do the migration — all five researchers and the lead agree.** `org.md` is a zorg
fossil: converter-stamped frontmatter, a body of `#`-commented jumper lines that render
as a stack of H1s, no `summary`, no card. Rename `~/bob/org.md` (not `~/org/org.md`,
which does not exist) to `~/bob/root.md`, rewrite it as an
[**untyped, parentless, taskless, path-canonical hub**](#the-root-note-after-the-rewrite)
on the `bank.md` precedent, quarantine the 14 zorg-era hub notes behind one new
`legacy_org.md`, and ship a new [**Root Card**](#the-root-card) property-card species: a
calm map of the vault, not a second dashboard. Add one glossary term
([**Root Card**](#glossary-draft-for-the-root-card)) and one decision record
(`vault-root-is-path-canonical`).

The one genuine design fork is whether the six top-level areas should re-parent from
`area.md` to `root.md` (the "Areas re-root"). The swarm split 2–3 on it. The lead's
resolution: **ship the rename and card without it, and put the re-root to Bryan as a
separately gated Phase D with a lean toward yes**
([the Areas re-root disagreement](#the-one-real-disagreement-over-the-areas-re-root)).

## Critique of the request and explicit requirement adjustments

The idea is good: the most-traversed terminus in the vault is its ugliest note, the
blast radius is small and closed, and the property-card kit already supplies everything
an excellent card needs. The risk is not the rename but scope creep — the temptation to
make the root a dashboard, an Area, or a settings surface. Adjustments to the request
as written, all called out explicitly:

| # | Adjustment | Source |
| --- | --- | --- |
| A1 | The file is `~/bob/org.md → ~/bob/root.md`; `~/org/org.md` does not exist. | all 5, ✓ |
| A2 | "Look like my better area notes" means **visual and editorial parity** (H1, summary dek, calm card, catalogs), never `type: "[[area]]"` or any Area semantics. | all 5 |
| A3 | "Every other note's parent chain ends at it" means the **walk terminates** at `root.md`, not star topology; and it is already true for the active tree via `type.md` and `all_time.md`. A whole-vault guarantee is a separate, scoped Phase E contract, never an incidental claim of this rename. | all 5 |
| A4 | Quarantine the 14 zorg hubs under `legacy_org.md` (`parent: "[[root]]"`), preserving the old jumper table and the zorg provenance keys inside it. Root's direct children become `type`, `all_time`, `legacy_org` (plus any genuine strays). | gem, cld; convention ✓ |
| A5 | Cabinets: far fewer than an Area Card. v1 ships **Branches + Properties**; the Areas cabinet arrives only with the Phase D re-root ([the Areas re-root disagreement](#the-one-real-disagreement-over-the-areas-re-root), [the Root Card design](#the-root-card)). No vault-wide Projects/Notebooks/Albums/Prose. | 4 of 5 |
| A6 | Disambiguate **Root Card** from Root Parent, `root: true`/ROOT pill, `[root::]`, the Areas report's `kind:"root"`, and `data-root-hue` in the glossary's first sentence; use `vaultRoot*` identifiers in code. | all 5 |
| A7 | Ship bob-cli first on the train; the problems check accepts `[[org]]` **or** `[[root]]` for one train to absorb host skew; then the vault commit; plugins any time (the card gates on `props_v1` alone). | cld, grk, gem |
| A8 | Remove `org.zo` from the converter's `selected_sources.txt` in the migration commit. | lead, [lead correction 1](#lead-corrections-to-individual-reports) |
| A9 | No new `bob root` CLI noun: paint from cached report state and local metadata. A focused migration/audit tool may be justified; a command family is not. | mus, grk, cdx |

## Verified consensus

Every claim below appears in at least three reports and was re-verified by the lead
where marked ✓.

- **Path correction (all 5, ✓).** The live vault is `~/bob/`; `~/org/` is the retired
  zorg tree and holds `org.zo`, not `org.md` (✓ `ls`). The migration is
  `~/bob/org.md → ~/bob/root.md`. The vault task `bob.md#^migrate-org-root` already
  tracks this.
- **Identity: path-canonical, untyped, taskless (all 5).** Follow
  `decisions:bank-hub-is-path-canonical-never-area`: identity is the exact vault-root
  path `root.md`, never a `type:`. No `type: "[[root]]"` (the root would be its own
  type note), no `type: "[[area]]"` (two card owners, Area Settings, Ready caps, and
  capture routes on a note that must have none), no `root: true` (that flag means a
  reporting-root project), no `parent:` (it is the chain's end). Exact-path matching
  matters: `_generated/tag_pages/topic/root.md` already exists, and bob's shared
  `NoteIndex` falls back to unique basenames — a basename match while the canonical
  file is absent would select the tag page (cdx; ✓ file exists).
- **bob-cli surface is four production sites, all in `periods/` (all 5, ✓).**
  `src/native/periods/problems.rs:168` (expected-parent fallback `[[org]]`),
  `scaffold.rs:55,205` (all_time frontmatter and `[[org|↑ org]]` nav),
  `labels.rs:144–149,230` (`↑ org` and its test), `report.rs:759` (JSON fallback
  `{"id":"org","path":"org.md","label":"↑ org"}`). The JSON change is a contract break:
  mark the commit `!` and ride the daily train
  (`decisions:bob-cli-releases-ride-a-daily-train`); never touch `Cargo.toml` versions
  or `CHANGELOG.md`.
- **Vault surface is small and closed (all 5, ✓).** 17 notes carry a `parent` pointing
  at `org` (✓ `rg`): `all_time.md`, `type.md`, `Untitled 3.md`, and 14 zorg hubs
  (`fake_zo_data`, `horizon`, `howto`, `log`, `math`, `maybe`, `nozo`, `projects`,
  `query`, `template`, `term`, `tick`, `ticktock`, `z_key` — the hubs use *unquoted*
  `parent: [[org]]`, which parses as a YAML nested list and should be canonicalized to
  quoted form). Two Templater templates default to `'[[org]]'`
  (`_templates/new_note.md`, `_templates/new_prose.md` ✓). `bob.md` mentions `org` on
  three lines. Leave `.bob/ref-sources/**` (write-once), `_conflicts/**`, and
  `_meta/migration/reports/**` untouched.
- **bob-plugins and bob-mac-capture have zero runtime references to `org.md`** (cld,
  gem). Plugins never special-case it; the period-note adoption gate is `all_time.md`,
  not `org.md`, so the rename cannot switch period cards off. The Mac renders bob's
  capture refusals under its thin-client contract; only an inert test fixture mentions
  the old task text.
- **Card architecture (all 5).** A new `root` species built on the existing
  property-card kit, classified by exact path *before* every exclusion (beside the
  `bank.md` check), gated on `props_v1` plus confirmed source/cache evidence and
  working editor routing. Fail-open everywhere: Source, embeds, hover, canvas, print,
  mobile, damaged evidence → native Properties and the H1 return. Painting never
  writes the vault and never spawns bob; missing data is absent, never zero. An
  accidental `type:` on `root.md` must not steal the card (path wins; surface the
  conflict, don't rewrite metadata).
- **No operational readouts (all 5).** No Today/Ready/lane/inbox counts, no vault note
  count, no stats strip. `dash.md`, the day strip, and `all_time.md` own those. The
  root shows structure, not operations.
- **`@root` refuses task capture** with a one-line teaching refusal mirroring `@bank`
  ("root holds no tasks — capture to an area, project, or the inbox"); 4 of 5 explicit,
  none opposed.
- **`aliases: [org]`** for Quick Switcher muscle memory and `[[org` autocomplete (4 of
  5; gem neutral). **No persistent `org.md` stub and no symlink** (unanimous where
  discussed): a stub bifurcates link resolution and masks missed rewrites.
- **Keys.** `-` arms the cabinet pick, `--` ladders, `-0` Properties — the family
  grammar unchanged. `=` focuses-or-adds `summary` via the shared dispatcher (4 of 5;
  Notebook Card precedent; the root has no species settings surface). `+` opens the
  generic Property Editor.
- **No `=X` zorg jumpers** (cld, grk implicitly, cdx/mus/gem by omission): `=` is the
  species-editor key on card notes and Vim's reindent elsewhere. The pending
  `bob.md#^ch-jumper-keymaps` task should be closed as superseded or re-scoped (a
  later Command-Mode `g`+letter idea). Instead add an **Open vault root** command in
  bob-navigation-hotkeys (suggested `Ctrl+Alt+-`, "climbs all the way" — check for
  binding conflicts first), and make `Ctrl+-` at the root say "Already at the vault
  root" instead of "No parent link found".
- **Glossary and memory (all 5).** One new strand `glossary:root-card` with explicit
  *Not* clauses ("root" is the most overloaded word in Bob), edits to a handful of
  existing strands, a new decision record, and regenerated docs — all via
  `/sase_memory_write`; `docs/reference/glossary.md` is generated, never hand-edited.

## Lead corrections to individual reports

1. **The zorg-converter resurrection guard is `selected_sources.txt`, not
   `skipped_sources.txt`.** Re-running `_meta/migration/tools/convert_zorg_core.py`
   would faithfully re-create `org.md` beside the new root (cld's hazard is real), but
   the converter reads `selected_sources.txt` as its input manifest
   (`convert_zorg_core.py:23,140,760` ✓), and `org.zo` is on line 3886 of it (✓).
   `skipped_sources.txt` is an *output report*. The migration commit must remove (or
   re-classify) the `org.zo` line in `selected_sources.txt`; editing
   `skipped_sources.txt` alone would do nothing.
2. **The quarantine hub should be named `legacy_org.md`, not `zorg_legacy.md`.** The
   vault already has twelve `legacy_*` notes (`legacy_cash`, `legacy_dev`,
   `legacy_gtd`, `legacy_inbox`, … ✓ `ls`). gem's name follows the convention; cld's
   inverts it.
3. **gem's five vault-wide derived cabinets are decision-legal but design-wrong.**
   `decisions:cabinets-absorb-catalogs-at-render-time` rejected "report-JSON bodies"
   as a *replacement* for stored bytes; a derived cabinet that stands in for no callout
   and hides nothing (the Prose cabinet precedent) does not violate it. The objection
   is instead the one cdx/cld/grk/mus all land on: vault-wide Projects/Notebooks/
   Albums/Prose rollups duplicate the owners' catalogs, explode first paint, and turn
   the root into a second dashboard. Rejected on design grounds
   ([the Root Card](#the-root-card)).
4. **The theme-hue cost of the Areas re-root is real and specific.**
   `decisions:theme-hue-is-config-pin-exempt-area-hash` literally defines the area hue
   source as "a key equal to a top-level area note's stem (**parent `[[area]]`**)" (✓
   full decision read). A re-root therefore requires a superseding/companion decision
   and a bob-cli hue-resolution touch, not just six parent rewrites. gem's "it breaks
   the decision" and grk's "change it via a new decision" are the same fact with
   different framing.
5. **Census numbers differ by scope, not by error.** cld counted 5,041 of 6,684
   Markdown stems reaching `org` (≈1,600 misses, mostly `_generated/`, `lib/`, legacy
   2023–2024 logs); gem counted 4,465 active-tree notes with near-total coverage and
   2,700+ out-of-scope historical files. Both support the same conclusion: "every note
   reaches root" is an aspiration needing a scoped contract (Phase E), not a fact the
   rename makes true.

## The recommended design

### The root note after the rewrite

`root.md` after the rewrite:

```markdown
---
summary: Every note's parent chain ends here — life in areas, time in periods, kinds in types.
aliases:
  - org
---

# Root

The root of the Bob vault. Every note's `parent:` chain ends here: areas under
[[area]], time under [[all_time]], the kinds of notes under [[type]], and the
zorg-era hubs under [[legacy_org]].
```

- **Title `# Root`** (4 of 5; cld's "Bugyi's Obsidian" is Bryan's alternative). One
  word, matches the stem, resolves cleanly through the family's H1 → alias → stem rule.
- **No `type:`, no `parent:`, no policy keys, no `## Tasks`, ever.** Every absent key
  is load-bearing: no type keeps it out of every classifier; no parent keeps it out of
  every chain; no policy keys keep inheritance walks passing *through* it untouched.
- **No zorg provenance keys on `root.md`** — move them with the jumper table into
  `legacy_org.md`, which keeps the history without making the converter's note the
  vault's front door (resolves cdx's preserve-provenance concern against cld/gem/mus's
  drop-them).
- **`created:`** — recommend omitting (the note predates the vault; don't invent a
  date) and adding `root` to the card kit's silent-missing-created list beside area,
  notebook, prose, and ref. grk/gem would stamp today instead; Bryan's call, low
  stakes.
- The body stays short, authored, and fully navigable with plugins off, on mobile, and
  in Source mode. After Phase D, `bob areas sync` writes the machine-owned `## Areas`
  catalog here (and removes it from `area.md`). cdx's Markdown-absorbing "Start here"
  adapter is dropped as disproportionate: the card's rows are derived from bob-owned
  data, and the authored prose above keeps the plain-Markdown fallback useful.

### The Root Card

```text
┌──────────────────────────────────────────────────────────┐
│  (◉)  ROOT                                               │
│       Root                                               │
│       Every note's parent chain ends here — life in      │
│       areas, time in periods, kinds in types.            │
│                                                          │
│  LIFE   ● body  ● cash  ● dev  ● gtd  ● job  ● love      │
│  TIME   Wed 2 Dec › W49 › Q4 › 2026 › All time           │
│                                                          │
│  ▸ Branches   · 2 notes                             -1   │
│  ▸ Properties · 2 keys                              -0   │
└──────────────────────────────────────────────────────────┘
```

| Part | Design | Provenance |
| --- | --- | --- |
| Species | `root`, word `Root`, matched by exact vault-root path before every exclusion, beside the bank check. The only species that never repeats. | all 5 |
| Tile | **Medallion** — the family's only circular tile (`border-radius: 999px`), instantly recognizable in light, dark, grayscale, and `forced-colors`. Icon: Lucide `compass` (3 of 5; `tree-deciduous` the alternative). | cld + gem converged |
| Hue | Neutral paper; the root never wears one area's hue and never invents a ninth ("hue says where, form says what; a species never gets a hue of its own"). **Optional signature:** a thin conic ring around the medallion, one arc per top-level area in its hue — meaningful (the root holds every hue), degrading to a neutral ring when the areas report is cold and an outline under `forced-colors`. cdx counsels plain restraint; Bryan picks ([open questions](#open-questions-for-bryan)). | cld (ring), gem (double ring), cdx (restraint) |
| Kicker | `ROOT`; accessible name "Root". No crumbs, no sibling rail — the absence is itself the "you are at the top" cue (`decisions:tree-notes-walk-sibling-rings`: untyped notes have no ring). | all 5 |
| Dek | Authored `summary:`, up to two lines; `＋ Add summary` ghost opening the Property Editor when missing. | all 5 |
| LIFE row | One hue-dot chip per top-level area from `areasReportState()`'s root catalog — works before and after Phase D, because it reads the report's root whatever note the sentinel is. Row **absent** (never empty, never zero) when the report is cold. | cld; grk's count line; gem's portal chips reduced |
| TIME row | `Today › week › quarter › year › All time` from the local period-path helpers and metadata-cache existence; today wears the temporal accent; a missing note renders as a dashed, muted chip that opens nothing (the card never creates notes). | cld, grk ("Now chips"), gem ("Today/All time portals") |
| Branches cabinet (`-1`) | Derived (Prose-cabinet pattern): every direct child of the root not already shown in LIFE or TIME — after A4 that is `type`, `legacy_org`, and any strays. Rows: link, summary or `＋ Add summary` ghost; header count plus a quiet `⚠ no summary +N` chip. **The exactly-once invariant:** every direct child of the root appears on the card exactly once (areas in LIFE, `all_time` in TIME, everything else in Branches), so a template-default stray can never hide. Opens notes; never reparents, never prunes. | cld's invariant; cdx's Branches; gem's stray-child guard folded in |
| Properties (`-0`) | Shared family foot, last, with unknown keys visible. | all 5 |
| Areas cabinet | **Phase D only**: the absorbed, stored `[!areas]` forest via the existing Areas cabinet provider widened to the root species; suggest `cabinets: root: { areas: open }` in Bryan's config (his `all: { open_up_to: 5 }` would leave 18 rows closed). Until Phase D there is nothing stored on the root to absorb, and a derived vault-wide mirror is rejected (two surfaces for one catalog). | cld, grk vs gem resolved |
| Rejected cabinets | Projects, Notebooks, Albums, Prose (vault-wide rollups duplicate owners and dash/Bases), Types, Periods, Inbox, Tasks, Setup, Health-as-cabinet. | 4 of 5 each |
| Keys | Family grammar unchanged; `=` focus-or-add `summary`; `+` Property Editor; no new keyboard grammar. | all 5 |
| Reliability | Bank-grade gates: path + `props_v1` + source/cache agreement + editor routing, else native rendering. Paint never writes, never spawns bob, never scans the vault per paint; derived data comes from the shared warmed indexes and report subscriptions; a cold index shows no Branches rather than "0 children". | all 5 |

### Deliberately absent

No Today/Ready/lane counts, no vault note count, no stats, no search box or
recent-notes list (Obsidian owns those), no `root:` config block, no startup-homepage
wiring, no auto-creation of `root.md` (bob never creates the root file), no "fix all
parents" button, and no live tree-health percentage until [Phase E](#migration-plan)
gives the number a contract (a permanently red chip on day one teaches Bryan to ignore
it).

## The one real disagreement over the Areas re-root

Should the six top-level areas (`body`, `cash`, `dev`, `gtd`, `job`, `love`) change
`parent: "[[area]]"` to `parent: "[[root]]"`, making `root.md` the area-graph sentinel
and the host of the vault-wide `[!areas]` catalog?

**For (cld, grk).** `area.md` currently moonlights as two things: the type definition
for `type: "[[area]]"` *and* the graph sentinel hosting the area forest — conflating
*what a note is* with *where it lives*. Re-rooting gives the Root Card its real map
(the absorbed, bob-owned `[!areas]` catalog, rendered by the existing Areas cabinet
machinery), shortens chains (`dev → root`), and makes `Ctrl+-` from a top-level area
land on a place instead of a type note. Nothing in the decisions roster pins `area.md`
as the Areas root; prior research chose it only because areas already pointed there.
Without the re-root, grk argues, the card is "a ceremonial period parent" — the Areas
catalog is the reason to open a vault map.

**Against (cdx, mus, gem).** The Area graph is healthy today (18 areas, 6 top-level,
zero findings ✓ via the reports' `bob areas list`). The re-root touches `bob areas`
root resolution (`areas/graph.rs:31`), `notebooks/snapshot.rs`, the theme-hue decision
([lead correction 4](#lead-corrections-to-individual-reports)), pomodoro-home
exclusions, plugin sentinels (`241ag`, `241al`, `296h`, `249b`), crumbs, and a pile of
fixtures — real contract surface for a cosmetic-looking change. Mirroring the catalog
onto the root *without* re-rooting would instead create a second surface for one
catalog, which everyone rejects.

**Lead resolution.** Both sides are right about different things: the end-state
argument favors the re-root (the type/place conflation is real, and the decisions
roster leaves the sentinel unpinned), while the risk argument favors not bundling it
into the rename. So: **decouple**. Phases A–C (rename, note rewrite, card) are
shippable and valuable alone — the card still shows the top-level areas, because the
LIFE row reads the cached areas report's root catalog regardless of which note the
sentinel is ([the Root Card](#the-root-card)). Phase D (the re-root) is a separately
gated decision that needs Bryan's explicit yes, its own decision record
(`areas-hang-from-the-vault-root`), and a companion update to the theme-hue decision's
top-level definition. The lead leans **yes, eventually**: it is the version where the
vault tree reads cleanly as *root → life (areas), time (periods), kinds (types)* and
the Areas cabinet becomes an absorbed, stored catalog rather than a mirror. But nothing
in v1 depends on it.

![Parent-walk topology before and after](root_card__final_assets/topology.png)

**Caption:** Today every chain ends at `org.md`, with areas detouring through two type
notes. Phases A–C keep that shape but end the walk at `root.md` and move the 14 zorg
hubs behind a new `legacy_org.md`. The dashed Phase-D option re-parents top-level areas
directly at `root.md`, leaving `area.md` a pure type note; it needs Bryan's explicit
yes. Rendered size: 717 × 1026 px; fit scale: 87.0% (mermaid-cli 12.0.0, PDF config;
source in `root_card__final_assets/topology.mmd`).

## Migration plan

**Phase A — bob-cli (small, ships first on the train).** One
`VAULT_ROOT_STEM = "root"` constant replacing the four `periods/` sites; `problems.rs`
accepts `[[org]]` or `[[root]]` for one train, then root only; fixtures, labels test,
`docs/periods.md`, `docs/reference/vault-format.md`. Additive, same train or next:
`NoteKind::Root` in `props/roles.rs` (path-matched beside `bank.md`, `parent` locked as
identity) and the `@root` capture refusal mirroring `@bank`. Commit
`feat(periods)!: …` for the JSON label/path break.

**Phase B — vault (one commit, one host, after the train lands everywhere).**
`git mv org.md root.md`; rewrite the body
([the rewritten root note](#the-root-note-after-the-rewrite)); create `legacy_org.md`
(`parent: "[[root]]"`, zorg provenance keys, the old jumper table as a plain list);
canonicalize quoted `parent: "[[root]]"` on `type.md` and `all_time.md` (plus its
`[[root|↑ root]]` nav line) and `"[[legacy_org]]"` on the 14 hubs; retarget the two
Templater defaults; fix the three `bob.md` lines (the `^migrate-org-root` task text
must be edited manually — Obsidian's auto-rename would produce "Migrate [[root]] to
[[root]]"); delete or reparent `Untitled 3.md` per Bryan; **remove `org.zo` from
`_meta/migration/selected_sources.txt`**; leave write-once sources, conflicts, and
migration reports untouched. Verify: `rg '\[\[org(\]\]|\||#)'` hits only excluded
paths; `bob periods list -p` clean; `bob areas check` unchanged; no unresolved links in
Obsidian; a second migration pass is a no-op. Sync via the vault git-sync runbook.
[The rollout-dependencies diagram](#figure-rollout-dependencies) maps what waits on
what: the vault commit follows the train to every host, the card ships independently,
and Phase D awaits Bryan's explicit yes.

<div id="figure-rollout-dependencies">

```mermaid
---
title: "Proposed rollout: what must wait?"
accTitle: "Root Card rollout dependencies"
accDescr: "The vault migration follows the CLI release on every host. The plugin card may ship independently. The optional Areas re-root requires Bryan's explicit approval and is not required for v1."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 220
---
flowchart LR
  subgraph OPTIONAL["Optional D — v1 does not depend on it"]
    direction TB
    Q{{"`**Bryan approves re-root?**`"}}
    D["`**D · Areas re-root**<br/>Move six area parents`"]
    HOLD["`**Defer Phase D**<br/>Keep current area parents`"]
    Q -.->|"Explicit yes"| D
    Q -.->|"No approval"| HOLD
  end
  subgraph INDEPENDENT["Independent plugin delivery"]
    C["`**C · Root Card**<br/>May ship any time`"]
  end
  subgraph CORE["Core rollout — release before migration"]
    direction LR
    A["`**A · CLI release**<br/>Temporarily accept org or root`"]
    B["`**B · Vault migration**<br/>Rename and rewrite`"]
    A -.->|"Only after release<br/>reaches every host"| B
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,B,C focus
  class A,B,C proposed
  class Q decision
  class D,HOLD outcome
  class D,HOLD proposed
  style CORE fill:none,stroke:#3B78C2
  style INDEPENDENT fill:none,stroke:#3B78C2
  style OPTIONAL fill:none,stroke:#C77C02
```

_The command-line release must reach every host before vault migration; plugin delivery is independent, and the Areas re-root requires explicit approval._

</div>

**Phase C — bob-plugins (medium, any time; gates on `props_v1` alone).** Species
registration (`240f`, path predicate in `240t` beside bank, exclusions in `249b`/
`296h`, registries `240p/240q/240c/240wn/240m`, Property Editor mapping `298*`);
Bank-shaped host in new fragments (≤1000 lines each); medallion CSS with ring fallback;
LIFE/TIME rows from `areasReportState()` and the period helpers; Branches as a new
derived cabinet kind ranked above Areas' slot; `=` dispatcher entry; `open-vault-root`
command and the `Ctrl+-` root notice in bob-navigation-hotkeys; tests
(species precedence incl. the nested `topic/root.md` namesake with the canonical file
present *and* absent, fail-open, absent-not-zero, exactly-once accounting, ring
fallback); `docs/root-card.md` plus `cabinets.md` and architecture updates;
`npm run build && npm test && npm run docs:check`; deploy with `bob plugins sync`.

**Phase D — Areas re-root (gated on Bryan's explicit yes).** Six parent rewrites in one
transaction; `areas/graph.rs` resolves the root stem; `notebooks/snapshot.rs` follows;
soft `area_parent_legacy_root` teaching finding for one train; `bob areas sync` moves
the `## Areas` catalog onto `root.md` (hand-delete the orphaned section on `area.md` —
bob never touches callouts on untyped non-sentinel notes); plugin touch-points
(`241ag` reads the root path from the report, `241al` widens Areas-cabinet
eligibility, `296h` gives top-level areas a real `↑ root` stop, `249b` keeps dropping
the sentinel from crumbs); decision record `areas-hang-from-the-vault-root` plus the
theme-hue top-level-definition companion; docs and fixtures.

**Phase E — reach (follow-up bead, not this epic).** A bob-owned, scoped
"every note reaches root" report (`tree_parent_missing/unresolved/ambiguous/cycle/
detached` findings; explicit exclusions for `_generated/`, `_meta/`, `_templates/`,
`_conflicts/`, `.bob/`, `lib/`; a deliberate call on 2023–2024 zorg logs and root-level
agent files), run nightly, surfaced as one quiet chip on the card — the only readout
the root ever carries, because it checks the invariant the root exists for.

**Memory (with Phases B/C).** Via `/sase_memory_write`: new `glossary:root-card`
([draft below](#glossary-draft-for-the-root-card)); edits to Property Card (family
member; path-canonical like bank), Cabinet (Branches kind; `root` card type), Period
Note (`all_time`'s parent is `root`), Root Parent (first-sentence "not the Root Card"
clause); Area Note and Area Card edits only with Phase D. New decision
`vault-root-is-path-canonical` (claim: untyped, taskless, path-canonical terminus with
one owner; rejected: a `root` type, an Area type, `bob.md`/`home.md` as root, `=X`
jumpers, star topology, a persistent stub; cost: the "root" overload; reopens: a second
vault or a configurable root). Regenerate the glossary page with `just docs-gen`; cite
every governing decision in the plan.

### Glossary draft for the Root Card

**Root Card** (aka *vault root card*; strand `glossary:root-card`):

> The [[property-card]] for the vault's one root note, `root.md` at the vault root
> (formerly `org.md`): the note where every `parent:` chain ends. Like the
> [[bank-card]]'s hub, the root note is identified by its canonical path, never by a
> `type:` — it is untyped, taskless, and parentless, and an accidental `type:` never
> makes another card eligible. Its medallion tile and `ROOT` kicker name the species;
> the title comes from the eligible H1, first alias, or the stem; there are no parent
> crumbs and no walk rail. An authored `summary:` is the dek. The LIFE row shows the
> top-level areas as hue chips from the cached areas report; the TIME row walks today,
> this week, this quarter, this year, and `all_time`, opening only notes that exist —
> missing data stays absent, never zero. Above the Properties [[cabinet]] foot sits
> Branches, a derived list of every other direct child, so each direct child of the
> root appears on the card exactly once. The card shows no Today, Ready, or lane
> counts: the dashboard owns operations. `-` arms the cabinet pick, `=` focuses
> `summary`, `+` opens the Property Editor. Painting reads local metadata, confirmed
> source, and cached reports; it never writes the vault or spawns bob, and uncertain
> evidence restores native Properties. `@root` refuses task capture. Not a
> [[root-parent]], a `root: true` project or its ROOT pill, a `[root:: NOTE]` field,
> the `area.md` type note, or `dash.md`. See `docs/root-card.md` and
> [[decisions:vault-root-is-path-canonical]].

(Until Phase D lands, the entry says nothing about a stored `## Areas` catalog; until
Phase E, nothing about reach.)

## Risks

| Risk | Mitigation |
| --- | --- |
| Host skew during the rename (old bob on one host) | Phase A's accept-either parent rule for one train; vault commit only after the train lands. |
| Converter resurrects `org.md` | Remove `org.zo` from `selected_sources.txt` in the migration commit ([lead correction 1](#lead-corrections-to-individual-reports)). |
| Basename fallback selects `_generated/tag_pages/topic/root.md` | Exact-path identity everywhere; test with the canonical file present and absent. |
| "Root" overload in code and docs | Glossary *Not* clauses; `vaultRoot*` identifiers; never reuse the Areas report's `kind:"root"`. |
| Test fixtures using `root.md` as a generic parent | Grep fixtures; reserve `root.md` for the sentinel, use `hub.md` for generic parents. |
| Scope creep into a dashboard | Hard rule: structure only; operations stay on `dash.md`; Phase E's single chip is the only readout, ever. |
| Branches noise from strays | Intentional — the exactly-once invariant plus the attention chip is the nudge to file them. |
| Mac Capture | Zero runtime references; thin client renders bob's refusal; a one-line `rg` in Phase A confirms; exact-SHA macOS CI gate only if Swift changes (none expected). |

## Open questions for Bryan

1. **Phase D:** may the six top-level areas re-parent to `root.md`, retiring `area.md`
   to a pure type note? The one real model change; lead leans yes, as a separate
   gated phase. (cld, grk for; cdx, mus, gem against.)
2. **`legacy_org.md` quarantine** for the 14 zorg hubs — confirm, and confirm deleting
   the empty `Untitled 3.md`.
3. **Title:** `# Root` (majority) or "Bugyi's Obsidian" (cld)?
4. **Medallion ring:** area-hue conic ring (cld/gem) or plain neutral medallion (cdx)?
5. **`^ch-jumper-keymaps`:** close as superseded by the Root Card, or re-scope to a
   later Command-Mode `g`+letter idea?
6. **`created:`** stamp today's date (grk/gem) or omit and silence the missing-created
   lint (cdx/cld; lead recommendation)?

## Recommended solution

Ship one epic in three phases plus two gated follow-ups:

1. **A (bob-cli):** one root-stem constant across the four period sites, skew-tolerant
   problems check, `NoteKind::Root` + `@root` refusal, `!`-marked commit on the daily
   train.
2. **B (vault, one commit):** `git mv org.md root.md`; the
   [rewritten root note](#the-root-note-after-the-rewrite); `legacy_org.md` quarantine
   with provenance and jumper table; quoted `[[root]]` parents; template retargets;
   converter-manifest fix; verified zero dangling `[[org]]`.
3. **C (bob-plugins):** the [Root Card](#the-root-card) — path-canonical `root` species
   on the Bank pattern; medallion tile; LIFE and TIME rows, absent-not-zero; derived
   Branches with the exactly-once invariant; Properties foot; `=` summary;
   Open-vault-root command; full fail-open; `docs/root-card.md`.
4. **D (gated on Bryan):** the
   [Areas re-root](#the-one-real-disagreement-over-the-areas-re-root) — six parents,
   sentinel retarget, absorbed Areas cabinet default-open, `↑ root` on top-level rails,
   two memory records.
5. **E (follow-up bead):** the scoped reach report and its single quiet chip.

Plus the `glossary:root-card` strand, the strand edits, and
`decisions:vault-root-is-path-canonical`.

The result is intuitive (one map — life, time, kinds — with every direct child visible
exactly once and one command to get there), reliable (exact-path identity, bob-owned
data, passive paint, bank-grade fail-open, skew-tolerant rollout, a resurrection-proof
converter manifest), and beautiful (one calm medallion-tiled card whose only color is
the vault's own hues, on a note finally worth being the top of everything).

## Appendix: evidence

Consolidated report, 2026-12-02. Lead researcher merging five independent swarm reports
(`root_card__cdx.md`, `root_card__cld.md`, `root_card__grk.md`, `root_card__mus.md`,
`root_card__gem.md`, all in this directory) plus the lead's own verification against the
live vault (`~/bob/`), the zorg source tree (`~/org/`), this bob-cli checkout, and
audited SASE memory (decisions roster, four governing decisions, and the property-card
glossary family).

- **Swarm reports:** the five sibling files in this directory; disagreements and
  per-report corrections in
  [the lead corrections](#lead-corrections-to-individual-reports) and
  [the Areas re-root disagreement](#the-one-real-disagreement-over-the-areas-re-root).
- **Lead verification (2026-12-02):** `rg` over `src/native/periods/` in the bob-cli
  checkout (four sites + test); `rg -l 'parent:.*\[\[org\]\]'` over `~/bob` (17 notes +
  2 templates + 1 write-once ref-source); `ls ~/bob/legacy_*` (12 notes);
  `ls ~/org/` (`org.zo` present, no `org.md`); `~/bob/org.md` head (zorg stamp and
  jumper table); `~/bob/area.md` head (type note + `[!areas]` host, `parent: "[[type]]"`);
  six top-level `parent: "[[area]]"` lines; `_meta/migration/tools/convert_zorg_core.py`
  (reads `selected_sources.txt`, line 3886 selects `org.zo`).
- **Audited memory:** `roster:decisions`; full reads of
  `decisions:bank-hub-is-path-canonical-never-area`,
  `decisions:cabinets-absorb-catalogs-at-render-time`,
  `decisions:tree-notes-walk-sibling-rings`,
  `decisions:theme-hue-is-config-pin-exempt-area-hash`; glossary strands
  `property-card`, `cabinet`, `area-card`, `area-note`, `bank-card`, `root-parent`.
- **Figure:** `root_card__final_assets/topology.{mmd,svg,png}`, mermaid-cli 12.0.0
  under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`); 717 × 1026 px,
  fit 87.0%.

```mermaid
---
title: "Where does a parent walk end?"
accTitle: "Parent-walk terminus before and after the migration"
accDescr: "Today every chain ends at org.md. After the rename the same chains end at root.md, zorg hubs sit behind legacy_org.md, and an optional re-root parents top-level areas directly at root.md."
config:
  layout: dagre
  flowchart:
    rankSpacing: 14
    nodeSpacing: 24
    wrappingWidth: 170
---
flowchart LR
  subgraph AFTER["After phases A to C"]
    direction TB
    P_JOB["`**job.md**<br/>top-level area`"]
    P_AREA["`**area.md**<br/>type note`"]
    P_TYPE["`**type.md**`"]
    P_ALL["`**all_time.md**`"]
    P_HUBS["`**14 zorg hubs**`"]
    P_LEG["`**legacy_org.md**<br/>new quarantine hub`"]
    P_ROOT["`**root.md**<br/>Root Card`"]
    P_JOB --> P_AREA
    P_AREA --> P_TYPE
    P_TYPE --> P_ROOT
    P_ALL --> P_ROOT
    P_HUBS --> P_LEG
    P_LEG --> P_ROOT
    P_JOB -.->|"phase D option:<br/>replaces the area edge"| P_ROOT
  end
  subgraph TODAY["Today"]
    direction TB
    T_JOB["`**job.md**<br/>top-level area`"]
    T_AREA["`**area.md**<br/>type note and sentinel`"]
    T_TYPE["`**type.md**`"]
    T_ALL["`**all_time.md**`"]
    T_HUBS["`**14 zorg hubs**`"]
    T_ORG["`**org.md**<br/>zorg fossil`"]
    T_JOB --> T_AREA
    T_AREA --> T_TYPE
    T_TYPE --> T_ORG
    T_ALL --> T_ORG
    T_HUBS --> T_ORG
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class T_JOB,T_AREA,T_TYPE,T_ALL,P_JOB,P_AREA,P_TYPE,P_ALL focus
  class T_ORG,T_HUBS,P_HUBS muted
  class P_LEG muted
  class P_LEG proposed
  class P_ROOT outcome
  style TODAY fill:none,stroke:#6B7280
  style AFTER fill:none,stroke:#2E7D4F
```
