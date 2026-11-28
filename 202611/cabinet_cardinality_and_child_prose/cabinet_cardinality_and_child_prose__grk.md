# Cardinality-gated cabinet defaults and a child-prose cabinet

> **Research query:** Extend property-card cabinet configuration so default
> expansion can depend on each cabinet's item count (for example, open
> Notebooks iff it holds ≤5 notebooks); pick reasonable chezmoi defaults; and
> add a cabinet for prose notes that are children of the current file. Critique
> the request, adjust requirements where justified, and recommend a solution.

Researcher: `grk`. Independent of the other four swarm reports. Sources are the
live cabinet kit in bob-plugins, `plan:202611/cabinets_start_closed.md`,
`plan:202611/property_card_cabinets.md`, `decisions:cabinets-absorb-catalogs-at-render-time`,
`decisions:prose-notes-are-owned-prose`, `glossary:cabinet`, Bryan's chezmoi
`config.yml`, and live vault catalog sizes from `bob notebooks|areas|projects|albums|prose list`
and `bob query`.

## Bottom line

**Yes — cardinality-gated first-load is a good idea, and it is a small extension
of the config that just shipped.** The binary `open`/`closed` block in
`cabinets:` already decides first-load; a count predicate is the missing
operator. It recovers the original "Records start open" instinct for *small*
catalogs without dumping Restaurants (106 records) onto the card. Bryan's
example threshold of 5 is the right house number.

**The child-prose cabinet is a good idea on area and project cards, and a
weaker idea as a stored catalog.** Child prose notes already have two
presences: a `parent:` frontmatter edge, and (when extracted) a stub section in
the parent's body. A third, bob-owned `## Prose` / `[!prose]` callout would
fight `decisions:cabinets-absorb-catalogs-at-render-time` (nothing to absorb
yet) and `decisions:prose-notes-are-owned-prose` (bob must not add structure to
owned prose). Mount a **report-time** cabinet, like Outline, sourced from
parent links.

**Do this as two phases in one epic, plugin-first, no bob-cli release.**

1. Extend `cabinets:` values with `<=N` (and `{ max: N }` sugar). Keep the
   built-in default **closed**. Put Bryan's policy in chezmoi.
2. Add a `prose` cabinet kind. No stored catalog. Paint from the metadata
   cache. Empty membership still omits the cabinet.

## Critique of the request

The request is aimed at the right layer. Cabinets already exist, they already
read `~/.config/bob/config.yml`, and they already start closed unless that
block says otherwise (`plan:202611/cabinets_start_closed.md`, now live in
`240wn-plugin-cabinet-defaults.js`). Asking "open this one when it is small"
is the natural next operator, and it is what the original cabinets research
called "smart per-cabinet defaults" (A9) before Records-always-open was the
only lever.

Four places the request as written would still misfire.

### 1. Independent per-cabinet `<=5` can open several cabinets at once

Cabinets are independent, not an accordion. `love` in the live vault has 5
child areas and 4 notebooks. Both would open. That is about nine catalog rows
plus two headers under the card face — usable, and exactly the case where
titles beat a closed count. `sase` has 61 child projects: those stay closed,
and its 1 notebook would open. The dangerous case is not Bryan's vault today;
it is a future note with four small catalogs. I would **not** add a stack cap
in v1. Revisit if a hub note with several `<=5` cabinets feels tall.

### 2. "Number of items" must mean the header count, including nested rows

The closed header already prints a total (`3 notebooks`, `4 areas · 2 nested`).
That is the number the user sees, so that is the number the predicate should
use. Counting only direct children would open `area.md`'s Areas cabinet on a
partial tree while the body still listed 18 rows. Nested notebook rows under
`dev` (18 notebooks to the next root) should keep that cabinet closed.

### 3. A stored Prose catalog is the wrong shape

Notebooks, albums, areas, and projects have bob-owned callouts because those
children do not already live in the parent body. Extracted prose *does*: the
host keeps a stub heading and a one-link bullet (`docs/prose.md` X4). Adding
`## Prose` / `[!prose]` would duplicate stubs, need a new `bob prose sync`,
and reopen `decisions:cabinets-absorb-catalogs-at-render-time` for a catalog
that should not exist. Outline is the precedent for a content cabinet with no
absorbed region.

### 4. Do not change the plugin's built-in default

`cabinets_start_closed` just made every kind start closed, with Bryan's
chezmoi opening only album Schema. Baking `<=5` into the plugin would surprise
any host without that config and would fight a decision that is days old. Keep
the built-in closed. Chezmoi carries Bryan's policy, which is why the config
lives in `config.yml` rather than plugin `data.json`.

## Current state

### Config and first-load

`cabinets.<type>.<cabinet>` is `open` or `closed`. Precedence, first match:
`(type, cabinet)`, then `(type, all)`, then `(all, cabinet)`, then `(all, all)`,
then built-in closed. The CLI ignores the block. A session toggle always wins.
Live config edits reach a cabinet with no session choice on the next paint.
Problems show in the closed header; they do not open the cabinet.

Chezmoi today:

```yaml
cabinets:
  album:
    schema: open
```

The parser is `240wn-plugin-cabinet-defaults.js`. `propertyCardCabinetDefaultOpen`
in `240wa-plugin-cabinet-model.js` has no count argument.
`propertyCardCabinetBuildProviderPanel` in `240wl-plugin-cabinet-stack.js`
already has the provider's `applied` object (summary, counts) *before* it asks
`propertyCardCabinetIsOpen`, so threading a count in is a one-argument change.

### Kinds and order

Fixed top-to-bottom order (`glossary:cabinet`, `docs/cabinets.md`): Areas →
Projects → Notebooks → Albums → Records → Outline → Schema → Setup →
Properties. Empty catalogs get no cabinet. Bodies mount lazily on first open,
so auto-opening a small cabinet is cheap and auto-opening a large one never
happens if the predicate keeps it closed.

### Child prose today

Host notes for extract/inline are area, project, and prose
(`docs/prose.md`). Notebooks, albums, records, and refs are not hosts.
`bob prose list` currently finds one real prose note in the vault
(`sase_blog_contents`, parent `sase_blog`, 14 outline sections of which 13 are
stubs). Dataview finds that note plus the `new_prose` template. There is no
prose catalog, no `bob prose children`, and no cabinet kind for it.

## Vault evidence for the threshold

Live reports, 2026-11-28. Empty catalogs are already omitted, so the
interesting population is hosts that *have* a cabinet.

| Cabinet | Hosts with a cabinet | ≤5 | >5 | Max | What ≤5 does |
| --- | ---: | ---: | ---: | ---: | --- |
| Notebooks | 13 | 12 | 1 (`dev` = 18) | 18 | Opens every notebook cabinet except `dev` |
| Areas (catalog rows) | 5 | 3 | 2 (`gtd` = 6, `area` = 18) | 18 | Leaves the two trees that would push work down |
| Projects per parent | 21 | 19 | 2 (`bob` = 8, `sase` = 61) | 61 | Leaves the two hubs that are the original problem |
| Albums per host | 5 | 5 | 0 | 2 | Opens every album catalog |
| Records per album | 6 | 0 | 6 | 106 | Stays closed on every album, including Movies (12) |
| Outline sections | 1 listed prose note | 0 | 1 (14) | 14 | Stays closed on `sase_blog_contents` |
| Child prose of `sase_blog` | 1 (`sase_blog_contents`) | 1 | 0 | 1 | Would open |

Five is already a Bob house number: `plan.max_ready_per_note` defaults to 5,
and chezmoi sets `stats.period_strip.top_roots: 5`. Miller's working-memory
range is 7±2 (Miller 1956); 5 sits on the conservative end. Nielsen's
progressive-disclosure split (NN/g, 2006) says the first layer must hold what
people usually need, and the path to the rest must have scent. Closed headers
already carry the count and Sync. Auto-opening at ≤5 discloses the *titles*
when there are few enough to scan, and keeps the closed header when there are
not.

A threshold of 3 would close `love`'s 4 notebooks and `inbox`'s 4 areas — those
are still glanceable. A threshold of 7 would open `gtd`'s 6 areas and still
leave `dev` (18) and `sase` (61) closed. **5 is the better default** because it
matches the request, the ready cap, and the vault's obvious split between
"small list" and "hub tree".

Records deserve a special note. The original cabinets plan (A9) opened Records
because an album whose primary content collapsed looked blank. Bryan then
asked every cabinet to start closed. Cardinality is how to have both: Movies
at 12 still stays closed at 5, which is correct — 12 record rows is a wall.
Do not raise the Records threshold to recover the old default.

## Config grammar

Keep `open` and `closed`. Add a small predicate language. Do not accept a
bare integer (`5` is not obviously a max). Do not accept arbitrary expressions.

```yaml
# Property-card cabinets (bob-ledger-tools). First-load only; a session
# toggle always wins. `<=N` opens when that cabinet's header count is at
# most N. Unknown counts stay closed. Empty catalogs still get no cabinet.
cabinets:
  all:
    areas: "<=5"
    projects: "<=5"
    notebooks: "<=5"
    albums: "<=5"
    records: "<=5"
    outline: "<=5"
    prose: "<=5"
  album:
    schema: open
```

Accepted values, trimmed, case-insensitive:

| Value | Meaning |
| --- | --- |
| `open` | Unconditional open (today) |
| `closed` | Unconditional closed (today, and the built-in) |
| `<=N`, `<N`, `>=N`, `>N` | Predicate on the header count |
| `{ max: N }` | Sugar for `<=N` |
| `{ min: N }` | Sugar for `>=N` |

Reject `{ min, max }` in v1. Unknown count (report not in yet, Outline
snapshot pending, child-prose scan unfinished) evaluates to **closed**. That
keeps lazy bodies lazy and fails in the same direction as a missing config
file.

Do not use `all.all: "<=5"`. That would also apply to Properties, Schema, and
Setup if those surfaces ever pass a count (property-key tally, schema field
count). List the content kinds.

Precedence stays as today. `(album, schema) = open` beats `(all, records) =
"<=5"`. A valid pair a card never shows remains harmless.

### Alternatives considered

| Shape | Why not |
| --- | --- |
| Bare `5` | Ambiguous: open, closed, or max? |
| `open if <= 5` prose | Harder to parse, easy to typo, no extra power |
| CSS max-height plus inner scroll | Nested scrollers were rejected in the cabinets research; they trap walk and reveal |
| Frontmatter per note | Glossary and A12: open/closed is never frontmatter |
| Plugin `data.json` | Not chezmoi-managed; this is why `cabinets:` lives in `config.yml` |
| Persist last state across sessions | A12, session-only; a catalog that grew *should* start closed next session |
| Plugin built-in `<=5` | Fights `cabinets_start_closed`; other hosts would change without a config edit |
| `max_open: 2` stack cap | Extra concept; Bryan's vault rarely opens more than two small cabinets |

### Session choice versus a live count

Today, a config edit reaches a never-toggled cabinet on the next paint. Count
should work the same way: the predicate is the default, re-evaluated until
the user toggles. Adding a sixth notebook can close a never-toggled cabinet.
That is slightly jarring and also the correct progressive-disclosure move.
A toggle still sticks for the session. Call this out in docs; do not snapshot
the first paint into a fake session choice, because that would also freeze
live config edits.

![How a cabinet decides to start open. A session toggle wins. Otherwise the config is open, closed, or an at-most-N predicate. Unknown counts stay closed.](first_load.png)

Rendered size: 547.6 × 910 px; fit scale: 98.1%.

**Caption:** First-load follows the session toggle if there is one, then the
`cabinets:` value. A count predicate opens only when the header total is known
and at most N; every other miss stays closed.

## Child-prose cabinet

### Membership

Notes whose `parent:` resolves to the current file and whose type is
`[[prose]]` or legacy `[[article]]`. That is the same parent edge notebooks
and projects already use. Skip unresolved parents (the `new_prose` template's
Templater script is not a parent). Skip excluded directories. Direct children
only; grandchildren appear on their own parent.

Do **not** key membership on stub headings. Stubs are the extract residue in
the body; a manually parented prose note with no stub would be invisible to
Outline and should still appear in this cabinet. A stub whose note was
reparented should disappear here even if the heading remains until inline.

### Where it mounts

Extract hosts only: **area, project, and prose** cards. Not notebooks (not a
host), not albums/records/refs/bank/day.

On area and project cards it sits with the other child catalogs, after Albums
and before Records/Outline (rank ~45 in `PROPERTY_CARD_CABINET_KINDS`). On a
prose card the visible extras become Prose (if any children) → Outline →
Properties.

![Where a child-prose cabinet sits. On area and project cards it joins the child catalogs after Albums. On prose cards it sits above Outline. Properties stays last.](stack.png)

Rendered size: 353.9 × 849 px; fit scale: 100.0%.

**Caption:** Give the new Prose cabinet one canonical rank for every card. Area
and project cards show it with the other child catalogs; prose cards show it
above Outline. Empty membership omits the panel, as with every content cabinet.

### Why not a stored catalog

`decisions:cabinets-absorb-catalogs-at-render-time`: cabinets stand in for
bob-owned callouts and never move, rewrite, or remove them. There is no
`[!prose]` callout. Creating one would add a writer, a nightly sync, section
protection (`@host#prose` refusals), and a third copy of data the stub and
`parent:` already hold. On a prose host it would also write a bob-owned region
into owned prose.

Paint from `metadataCache` / the existing note index, the way cards already
read parent and type without spawning bob. No Sync action. Fail-open does not
apply: there is no stored section to reveal. If the cache is cold, omit the
cabinet (unknown count → no membership), then mount on the next metadata
event.

### Overlap with Outline on prose cards

On a prose note whose children were all extracted, Outline lists the stub
headings and the Prose cabinet lists the child files. That is mild duplication
with different jobs: Outline is this document's sections; Prose is the child
files' titles and summaries, and a click opens the file. Keep both. A later
trim can hide the Prose cabinet on a prose card when every child is already a
stub; do not do that in v1.

## Chezmoi defaults

Keep `album.schema: open`. Add the content-kind `<=5` rows under `all`. Do not
open Setup or Properties. Do not raise Records above 5.

After the plugin ships the new grammar, older ledger-tools builds will warn
on `<=5` as an unknown value and ignore that entry (today's "bad value ignores
only that entry" rule), falling back to closed. Schema `open` keeps working.
Ship plugin then chezmoi, or ship chezmoi with a comment that `<=5` needs the
new ledger-tools.

bob-cli continues to ignore the block (`src/native/config/mod.rs` already
ignores unknown top-level keys; `copy:` is the same pattern). Update
`docs/reference/configuration.md` so the documented value type is `open`,
`closed`, or a count predicate, still marked "CLI ignores". No Rust, no
`Cargo.toml` version, no `CHANGELOG.md`
(`decisions:bob-cli-releases-ride-a-daily-train`).

## Implementation sketch

### Phase 1 — predicate grammar (bob-plugins, chezmoi, bob-cli docs)

1. `240wn-plugin-cabinet-defaults.js`: parse the new values into
   `{ kind: "bool", open }` or `{ kind: "pred", op, n }`. Keep one warning per
   config fingerprint. Reject unknown operators per-entry.
2. `propertyCardCabinetConfiguredOpen(species, kind, options)` grows an
   `options.count`. Boolean values ignore count. Predicates require a
   non-negative integer count; otherwise return false.
3. `240wl-plugin-cabinet-stack.js`: pass
   `count: applied.sourceCount || applied.reportCount` (the same total the
   header summary already uses) into `propertyCardCabinetIsOpen`.
4. Outline, Schema, Setup, Properties: pass a count only when it is a real
   item tally (Outline: section count from the snapshot). Schema/Setup/Properties
   pass nothing, so a stray `<=5` on them stays closed.
5. Tests in `scripts/test-ledger-tools-cabinet-defaults.cjs`: each operator,
   unknown count, `{ max: 5 }` sugar, a bad predicate ignored beside a good
   sibling, precedence against `open`, session choice still winning.
6. Docs: bob-plugins `docs/cabinets.md` "Configuring defaults"; bob-cli
   `docs/reference/configuration.md`; glossary:cabinet one sentence that a
   count predicate is allowed.
7. Chezmoi `home/dot_config/bob/config.yml` as above. Then
   `chezmoi update -a --force`.

### Phase 2 — child-prose cabinet (bob-plugins, glossary, docs)

1. `PROPERTY_CARD_CABINET_KINDS.prose = { noun: "Prose", role: "content", rank: 45, defaultOpen: false }`.
2. Register a provider (`applies` / `buildBody` / `paintKey`) next to the host
   catalogs. `applies` is synchronous and cache-only. Rows: title, summary,
   click opens the file. No absorption, no Sync.
3. Parent resolution reuses the path-aware link resolver the notebook and
   area cards already use.
4. Include `prose` in the config cabinet-key vocabulary (`article` stays a
   *card-type* alias of the prose card, not of this cabinet).
5. Docs and glossary: area-card, project-card, prose-card, cabinet kind table.
   Optional new decision only if Bryan wants the "no stored prose catalog"
   rule written down; the two existing decisions already imply it.

### Out of scope

- Card details folds (not cabinets).
- Persisting open state across sessions.
- Inner scrollers, per-note frontmatter, plugin settings UI.
- `bob prose children` CLI. Add later if the cache-only paint is not enough
  for tests or for a human listing.
- CLI validation of `cabinets:`. Still ignored, still documented.

## Requirement adjustments

These are the changes I would make to the request. Each is marked so a plan
can accept or reject it.

| ID | Adjustment | Why |
| --- | --- | --- |
| **R1** | Count is the closed-header total, including nested rows. | Matches what the user sees; avoids opening a 18-row tree because it has 5 direct children. |
| **R2** | Unknown count → closed. | Same fail-closed direction as a missing config; keeps lazy bodies lazy. |
| **R3** | No stored `## Prose` / `[!prose]` catalog. Report-time cabinet like Outline. | Protects absorb-at-render-time and owned prose. Stubs and `parent:` already record the edge. |
| **R4** | Mount on area, project, and prose cards only. | Those are the extract hosts. Notebooks cannot parent prose. |
| **R5** | Keep the plugin built-in closed. Chezmoi holds Bryan's `<=5` policy. | Respects `cabinets_start_closed`. |
| **R6** | Extend values with `<=N` / `{ max: N }`. Keep `open`/`closed`. No bare integers, no expressions. | Backward compatible; the example maps 1:1 onto YAML. |
| **R7** | Re-evaluate the predicate until a session toggle, same as live config edits. | One rule for "no session choice". Docs mention the sixth-item close. |
| **R8** | Problems still do not auto-open. | Already decided (`problem_reveal = header`). |
| **R9** | Records stay at `<=5`, which currently never fires. Do not special-case them open. | 12–106 records are the wall cabinets were built to hide. |
| **R10** | Keep `album.schema: open`. | Config cabinet, not a catalog; Bryan already chose this. |
| **R11** | Two phases: grammar first, then the Prose kind. | Grammar is useful on day one; the new cabinet needs the kind vocabulary anyway. |
| **R12** | No stack cap in v1. | Extra concept; vault data does not demand it. |
| **R13** | CLI still ignores the block. Docs-only change in bob-cli. | Same as `copy:`; no daily-train version bump. |
| **R14** | Keep Prose and Outline both on prose cards in v1. | Different jobs; hide-when-stubbed can wait. |

## Recommended solution

Ship one epic, two phases, three repos.

**bob-plugins.** Teach `cabinets:` to parse count predicates. Thread the header
total into first-load. Register a `prose` content cabinet at rank 45 that lists
direct prose children from the metadata cache, with no absorbed region.

**chezmoi.** Replace the current Schema-only block with Schema open plus
`<=5` on Areas, Projects, Notebooks, Albums, Records, Outline, and Prose.

**bob-cli.** Documentation and glossary only. No Rust.

That is the request, with the catalog-shaped child-prose idea replaced by an
Outline-shaped one, and with the threshold pinned to the number the header
already shows.

## Governing decisions

- `decisions:cabinets-absorb-catalogs-at-render-time` — do not invent a stored
  prose catalog to absorb; paint children at render time.
- `decisions:prose-notes-are-owned-prose` — bob does not add structure to
  owned prose; a `## Prose` heading on a prose parent is out.
- `decisions:tree-notes-walk-sibling-rings` — the walk rail stays the card
  floor below every cabinet, including a new Prose panel.
- `decisions:bob-cli-releases-ride-a-daily-train` — no `Cargo.toml` /
  `CHANGELOG.md` edits; this is a plugin-and-config change.
- `plan:202611/cabinets_start_closed.md` — built-in closed, session wins,
  config in `config.yml`, problems stay in the header.
- `plan:202611/property_card_cabinets.md` A8 (fixed stack, empty omits), A9
  (smart defaults), A12 (session-only state).

## Sources

- bob-plugins `plugins/bob-ledger-tools/src/240wn-plugin-cabinet-defaults.js`,
  `240wa-plugin-cabinet-model.js`, `240wb-plugin-cabinet-state.js`,
  `240wl-plugin-cabinet-stack.js`, `241al-plugin-cabinet-host-catalogs.js`,
  `docs/cabinets.md`
- chezmoi `home/dot_config/bob/config.yml` (`cabinets.album.schema: open`)
- bob-cli `docs/reference/configuration.md`, `docs/prose.md`, `docs/notebooks.md`
- `plan:202611/cabinets_start_closed.md`, `plan:202611/property_card_cabinets.md`
- `research:202611/property_card_cabinets/property_card_cabinets.md` (A9 smart defaults)
- Live vault: `bob notebooks list`, `bob areas list`, `bob projects list`,
  `bob albums list`, `bob prose list`, `bob query` (2026-11-28)
- Jakob Nielsen, "Progressive Disclosure", Nielsen Norman Group, 2006-12-03,
  https://www.nngroup.com/articles/progressive-disclosure/
- George A. Miller, "The Magical Number Seven, Plus or Minus Two",
  *Psychological Review* 63(2), 1956
