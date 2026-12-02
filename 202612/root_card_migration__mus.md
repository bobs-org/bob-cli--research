# Root card migration (`org.md` → `root.md`): research report

Researcher: mus · swarm suffix `__mus` · 2026-12-02.
Question: migrate the vault-root note from `org.md` to `root.md`, modernize the
note, add an excellent new top-of-file property card, decide cabinets and
special functionality, and add a glossary term for the new card.

Verdict up front: **yes, do the rename — but not as a typed Area note and not
as the Area-graph parent.** Make `root.md` a second path-canonical untyped hub
beside `bank.md`, with a minimal new Root Card that owns only the title and
Properties in v1. Keep the `area.md` sentinel exactly where it is. The rename
is mostly a find-and-replace plus three small Rust code sites and docs; the
card is the real design work, and it should ship deliberately smaller than the
request implies.

## 1. What `org.md` actually is today

All paths below are the live machine state I read (vault `~/bob/`, zorg
sources `~/org/`), plus the `bob-cli_17` checkout.

- `~/bob/org.md` is a frozen zorg import, not a modern note. Its frontmatter
  is only the converter stamp — no `parent`, no `type`, no `summary`:

  ```yaml
  generated_from_zorg: true
  zorg_source: "org.zo"
  zorg_source_abs: "/home/bryan/org/org.zo"
  zorg_source_sha256: "b3cd041b..."
  zorg_converter_version: "2026-05-27.phase3"
  ```

  Body is one H1 (`# Master / Root Structure Note`) plus a `#`-commented list
  of 16 zorg-era links (`[[horizon]]`, `[[template]]`, `[[maybe]]`,
  `[[term]]`, `[[inbox]]`, `[[howto]]`, `[[projects]]`, `[[all_time]]`, …).
  It has no catalog callouts (`[!areas]`, `[!projects]`, …), no `## Tasks`,
  no frontmatter policy keys. Nothing about it looks like a modern area note
  such as `~/bob/dev.md` or `~/bob/inbox.md`.

- `~/bob/org.md` is **not** the root of the Area graph. The Area graph root is
  the untyped sentinel `area.md` (`src/native/areas/graph.rs`: every
  `[[area]]` target is a root candidate, never a regular area; the resolved
  root is a terminal sentinel; `src/native/areas/mod.rs` documents the
  `parent` edge "including the root sentinel"). Top-level areas carry
  `parent: "[[area]]"` (see `~/bob/inbox.md`). The graph never mentions
  `org.md`.

- `org.md` **is** the root of two other chains:
  1. The period tree: `all_time.md → org.md`
     (`docs/reference/vault-format.md` table: All time `all_time.md` parent
     `org.md`; directory tree comment "period-tree root beneath org.md").
     Hardcoded in code: `src/native/periods/scaffold.rs`
     (`frontmatter_all_time()` emits `parent: "[[org]]"`);
     `src/native/periods/problems.rs` (expected parent falls back to
     `"[[org]]"`); `src/native/periods/report.rs` (the `↑ org` fallback link
     is `{ "id": "org", "path": "org.md", "label": "↑ org" }`).
  2. The legacy zorg-hub chain: 17 notes carry `parent: [[org]]`, e.g.
     `horizon.md`, `type.md`, `projects.md`, `term.md`, `template.md`,
     `maybe.md`, `tick.md`, `ticktock.md`, `query.md`, `math.md`, `z_key.md`,
     `log.md`, `howto.md`, `nozo.md`, `fake_zo_data.md`, `all_time.md`,
     `Untitled 3.md` (counted with `rg -l 'parent:.*\[\[org\]\]' ~/bob/*.md`).

- So the request's mental model ("every other note's parent chain ends at
  org") is only half true. Area/project chains end at the `area.md`
  sentinel; period and legacy-hub chains end at `org.md`. Task
  root-parent/type/off-clock walks follow the area/project chain
  (`docs/reference/vault-format.md`: the root walk "follows the same 16-note,
  cycle-safe parent chain as task type defaults"), never touching `org.md`
  except through `all_time`. Any design that re-parents top-level areas to
  `root.md` would dethrone the sentinel and break the Area graph, the areas
  report, `bob areas sync/check/list`, hue/top derivation, and the card
  breadcrumb logic that omits "the root `area` sentinel and the current note"
  (`docs/reference/plugins/area-and-project-cards.md`).

- The zorg source still exists (`~/org/org.zo`, plus ~100 sibling `.zo`
  files). The converter stamp's `mtime 2026-01-08` and version
  `2026-05-27.phase3` suggest a one-way legacy import rather than a live
  sync, but the file the user named (`~/org/org.md`) does not exist — only
  `~/org/org.zo` and `~/bob/org.md` do. The plan must rename **both** or state
  which one is canonical. I recommend treating `~/bob/root.md` as canonical
  and renaming `~/org/org.zo → ~/org/root.zo` (or deleting it if zorg is
  retired) in the same change so a future re-convert cannot resurrect
  `org.md`.

## 2. Critique: is this a good idea?

**The rename: yes, with a scope correction.** `org` is a zorg-brand fossil;
`root` says what the note is. The name `org` also collides conceptually with
`~/org/` (the zorg directory) and with nothing else in the vault — `rg` for
`org.md` in `src/` finds only the three period sites above, so the blast
radius is small and mechanical. Cost is one coordinated rename, not a
redesign.

**The modernization: yes, but smaller than asked.** `org.md` as it stands is
the ugliest top-level note in the vault: no frontmatter contract, no summary,
comment-syntax body that renders as nothing, zero catalogs. Anything that
makes it look like `dev.md` (H1, `Related:` line, frontmatter `summary`,
catalog sections) is strictly better. But "make it look like some of my better
area notes" should not mean "make it an area note." The better area notes are
good *task homes*; the vault root must never be a task home (see §4).

**The new property card: yes, but v1 should be the smallest card in the
family, not the most excellent.** The request asks for "excellent" plus
cabinets plus special functionality plus a glossary term. That is a full new
card species (tile, kicker, crumbs, subtitle, policy chips, live readouts,
cabinets, walk rail, settings editor, report subscriptions). Each of those is
a plugin surface with fail-open semantics, mobile fallbacks, and session-only
view state to get right (`docs/reference/plugins/cabinets.md`,
`docs/reference/plugins/area-and-project-cards.md`). A big-bang Root Card
risks becoming the highest-maintenance card for the least-viewed note. Ship
title ownership + Properties + honest body first; add one cabinet and one live
readout only with evidence they are read weekly.

**What I would change about the requirements:**

1. **Do not type `root.md` as `[[area]]`.** It must not enter the Area graph,
   must not accept tasks, must not be a `@route` capture target, and must not
   contribute `task_type` / `offclock` / `ready_cap` inheritance. Follow the
   `bank.md` precedent (`decisions:bank-hub-is-path-canonical-never-area`):
   path-canonical, untyped, taskless hub. The decision's reasoning applies
   almost verbatim — one note with two title/foot/frontmatter owners imports
   graph and task behavior the hub does not need, and a new `bank_hub`-style
   taxonomy for an identity already fixed by path is pure cost.
2. **Do not invent a `type: "[[root]]"` taxonomy in v1 either.** Same cost as
   (1) with less precedent. Gate the card on path (`root.md`) + `props_v1`,
   exactly like the Bank Card. Reserve the `root` type name in prose so a
   future species does not collide, but do not classify on it yet.
3. **Do not reparent the Area graph.** Keep `area.md` the sentinel.
   `root.md` sits *above both roots* as a vault legend: it links to the Area
   graph (`[[area]]`), the period tree (`[[all_time]]`), and the legacy hubs —
   but nothing's `parent:` points at it except the hubs it already owns
   (renamed `[[org]] → [[root]]`) and `all_time.md`. Top-level areas keep
   `parent: "[[area]]"`.
4. **Do not promise cabinets (plural) in v1.** There is exactly one honest
   cabinet candidate (§5); everything else the request imagines is either an
   authored list or a new cabinet kind. Ship zero content cabinets in v1, add
   at most one later behind the existing `cabinets:` config.
5. **Treat the `periods show` fallback link as a JSON contract change.** The
   `{ id: "org", path: "org.md" }` fallback becomes `{ id: "root",
   path: "root.md" }`. Per the release-train gotcha (never edit
   `Cargo.toml`/`CHANGELOG`; mark CLI/JSON breaks with `!`), the commit
   subject needs the `!` marker and the plan must call out the golden-file
   updates.

## 3. Recommended shape of `root.md`

Frontmatter (path-canonical hub, no type):

```yaml
---
summary: Vault root and legend: areas, periods, and hub notes.
created: <today>
---
```

Deliberately absent: `type`, `parent`, `color`, `task_type`, `offclock*`,
`ready_cap`, `project_name_aliases`, `done_tasks`, `id`, `date`. Every absent
key is load-bearing: no type keeps it out of every classifier; no parent keeps
it out of every chain (it *is* the chain end); no policy keys keep inheritance
walks passing through it untouched.

Body (authored prose + hand-placed catalogs, all Bryan-owned positions):

```markdown
# Root

Vault root and legend. Areas live under [[area]]; time lives under
[[all_time]]; the notes below are the old zorg hubs, kept until each earns a
better home.

Related: [[area]] [[all_time]] [[inbox]] [[gtd]]

## Areas

Top-level areas, with one-line summaries. (Hand list in v1; see §5 for why
not a synced catalog yet.)

- **[[body]]** — …
- **[[cash]]** — …
- …

## Periods

- **[[all_time]]** — years, quarters, weeks, days.

## Hubs

The zorg-era hubs whose `parent` is this note. Each line is a conscious
keep-or-migrate decision, not a leftover.

- **[[horizon]]** — …
- **[[type]]** — …
- …

## Health

Where to look when the vault feels wrong. Links only, no numbers in v1.

- Run `bob areas check`, `bob periods check`, `bob notebooks check`.
- Orphans and legacy stubs: [[nozo]] [[fake_zo_data]] …
```

Why this shape: it mirrors `dev.md`'s successful anatomy (H1, `Related:`,
curated catalog sections, zero tasks) while refusing the two things that make
`dev.md` an area note (`type` + `## Tasks`). The `## Areas` section here is
*not* the machine-owned `[!areas]` callout — see §5. `## Health` replaces the
Tasks section a reader expects at the bottom of an area note: the root's
"work" is vault hygiene, and hygiene links are the honest equivalent. No
`^prj`, no checkboxes, ever; `bob task archive`, lane queries, and Ready math
must never see this file (verify: it has no `#task` lines and no `type`, so
every existing classifier already skips it — same exclusion list as
`bank.md`, `_templates/`, `done/`, `_conflicts/` in
`area-and-project-cards.md`).

Title choice: `# Root`. One word, matches the stem, survives the card's
"eligible H1, else alias, else stem" rule, and reads correctly in crumbs
("Root › …" never appears, since nothing parents to it — same as the Bank
Card's cash breadcrumb pointing *up* to `[[cash]]` for display affinity).

## 4. The Root Card (property card design)

**Species decision: a new path-canonical card, `props_v1`-gated, no Area
Settings.** Concretely:

| Slot | Design | Rationale |
| --- | --- | --- |
| Tile + kicker | neutral tile (compass or home icon), `ROOT` kicker | Matches the family grammar (AREA pennant/field, PROJECT pennant/target, BANK identity); a home icon avoids claiming `layers` (areas) or `target` (projects). Neutral hue — never the top-level-area hue pipeline (`decisions:theme-hue-is-config-pin-exempt-area-hash`), since the root has no theme. |
| Title | eligible H1 → `Root` | Same resolver as every card; hides the H1 at render time like Area/Project/Bank. |
| Crumbs | none, or a single display-affinity `Vault` word | There is no parent to crumb to. Options: no crumb row at all (a singleton has no rail — "the kicker already names the parent" pattern), or one unactionable `Vault` label. Prefer none in v1; a fake `[[area]]` crumb would imply graph membership that §2 rejects. |
| Subtitle | authored `summary`, wrap to two lines | Same as Area; the one-line `summary:` frontmatter above is the source. |
| Policy chips | none | The note authors no policies, so there is nothing to chip. Showing inherited values would lie about the walk (walks pass *through* the root, never *from* it). |
| Live readouts | none in v1 | No Ready count (no residence), no Today (no ledger home), no inbox pill (never an inbox route — `@root` must refuse task capture exactly like `@bank` refuses with a teach to `@cash`), no project lifecycle row, no close dates. Unknown data stays absent, never zero — the existing rule. |
| Foot | shared Properties cabinet only (`created` + every top-level key, Managed group) | Same as every card. `-0` toggles it; `+` opens the generic Property Editor. |
| Editors | `+` only in v1; `=` opens… nothing (or the generic editor) | Area/Project `=` opens species Settings (`props_contract_v1`); Bank `=` opens Bank Setup. The root has no settings surface, so `=` must not open Area Settings. Either leave `=` unbound on this card or route it to `+`. Document the choice. |
| Fail-open | any missing evidence → native Properties + raw body | Same contract as the whole family: uncertain source/cache match, failed mount, Source/mobile/embeds/hover/canvas/print → no card. |
| Walk rail | none | A singleton with no siblings and no parent tour gets no rail (existing rule for singletons). Do not tour "everything" with `]N` from the root. |

**What the card must never do** (reliability over cleverness): never spawn
`bob`, never write the vault, never infer policy, never zero-fill missing
data, never claim Area semantics even if someone hand-types
`type: "[[area]]"` onto `root.md` (the classifier must exclude the canonical
path first, exactly like `bank.md` — quote that code path in the plan and add
a regression test with both `root.md` and `bank.md` fixtures).

**Capture contract:** `@root` refuses task writes with a teaching refusal
(`@bank` precedent: "directs money tasks to `@cash`"; here: "root holds no
tasks — capture to an area, project, or the inbox"). Whether `@root` accepts
*note* bullets or notebook creation is a v2 question; v1 refuses tasks and
stays silent on the rest (i.e. behaves like any untyped note's route, not a
new route kind). No `cli_rules.md` impact (no new subcommand), but the refusal
string is user-visible help-adjacent text — keep it one line.

## 5. Cabinets: think hard, then ship (almost) none

The fixed stack (`docs/reference/plugins/cabinets.md`) offers Areas,
Projects, Notebooks, Albums, Prose, Records, Outline, Schema, Setup,
Properties. Evaluate each against the root:

- **Areas: the only honest candidate — but not in v1.** A Root→Areas cabinet
  would show the top-level areas (the `root_children` of the Area graph) with
  the standard `N areas · K nested` summary and `bob areas sync`-owned rows.
  Problem: `bob areas sync` today writes `## Areas` only on "the root area
  note and every area with sub-areas" (glossary `area-note`). `root.md` is
  not in the graph, so there is no writer and no stored callout for the
  cabinet to absorb — and `decisions:cabinets-absorb-catalogs-at-render-time`
  forbids cabinets that hide without a working stored section. Wiring a new
  writer (or a synthetic report-backed cabinet with no stored H2) is a second
  feature. Recommendation: hand-authored `## Areas` list in v1 (§3); promote
  to a real Areas cabinet only if the list rots twice.
- **Projects: no.** The root owns no projects; a Projects cabinet would need a
  novel "all open projects" semantic that duplicates `bob plan` and the review
  walk. Rejected.
- **Notebooks / Albums / Prose / Records: no.** These catalogs are defined as
  *descendant-of-owner* listings. The root owns none of them; rolling up the
  whole vault's notebooks/albums into the root card duplicates the per-area
  catalogs and explodes the first paint. Rejected (this is also why the vault
  has no "all notebooks" page).
- **Schema / Setup / Outline: no.** No schema, no bank-like config surface, no
  outline semantics on a legend note. A future "vault health" Setup-like
  drawer is tempting — resist it; health belongs in `bob check`-family CLI,
  linked from `## Health`, not in card chrome.
- **Properties (`0`): yes — the only cabinet in v1.** The card is then a
  one-rung card: `--` toggles Properties (the "no numbered cabinets → `--`
  toggles Properties" row of the ladder table). The `-` pick shows
  `Choose 0`. This is the smallest correct cabinet stack and it exercises the
  full pick/ladder/keycap contract for free.

Config: no new `cabinets:` defaults needed in v1 (everything starts closed;
Properties closed is the family default). If an Areas cabinet lands later, add
`root: { areas: { open_up_to: N } }` with a small N and the standard latch
semantics — do not use a broad `all:` rule (explicitly warned against in the
cabinets doc).

## 6. Other contents and special functionality

Proposed, in priority order. V1 is items 1–3 only; the rest are explicitly
deferred with reopen conditions.

1. **Legend body (§3).** Curated Areas / Periods / Hubs / Health sections.
   Highest value, zero code.
2. **Root Card v1 (§4).** Title + Properties + fail-open. Small plugin change,
   large beauty payoff on the most-linked note.
3. **The rename itself with link repair.** `git mv` (vault + zorg source),
   `[[org]] → [[root]]` across the 17 hub notes + `all_time.md`, three Rust
   sites, `docs/reference/vault-format.md` (table + tree comment), period
   scaffolds/fixtures/tests, any `bob-docs` golden files. Keep an `org.md`
   stub for exactly one release? **No** — stubs bifurcate `[[org]]`
   resolution (the `Ambiguous` root-finding path exists for `area`; do not
   create itshref analog for the vault root). Obsidian's rename updates
   wikilinks automatically on desktop; the CLI migration must be atomic in one
   commit and verified with `bob areas check`, `bob periods check`, and a
   vault-wide `rg '\[\[org(\||#|\]\])'`.
4. **Health links, not health numbers.** The `## Health` section links to the
   check commands. Live orphan counts / missing-summary chips on the root card
   are deferred: they need a new report subscription (per-card fetches are
   banned — "painting starts no per-card fetch"), and the card already
   subscribes to nothing. Reopen when a weekly vault-review habit actually
   reads those numbers.
5. **No link-walk rail, no sibling ring.** The root is a singleton; rings need
   ≥2. `]n`/`]N` from the root should behave as on any singleton (no rail).
6. **No dashboard/stats/chart surface.** `docs/periods.md` owns stats; the
   Stats Dash owns grouping by root-parent. The root note linking to the dash
   is fine; embedding dash facts in the card repeats the "report-JSON bodies"
   rejected alternative from the cabinets decision.
7. **No search box, no command palette, no recent-notes list.** Obsidian
   already owns all three; duplicating them in card chrome is uncanny and
   unmaintainable.
8. **No `root: true` semantics.** That flag exists on *projects* (ROOT pill).
   Do not reuse the name for the vault root; the glossary collision would be
   permanent. The card kicker `ROOT` + the term "root card" (next section) are
   enough.

## 7. Glossary term: "root card" (draft)

Proposed `sase/memory/glossary/root-card.md` body (descriptor `root card`,
aliases in parentheses per house style):

> **Root Card**
>
> *Requested · project*
>
> aka vault root card
>
> The note-top [[property-card]] for the path-canonical, untyped vault root
> `root.md` (successor of `org.md`). Bob Ledger Tools paints it in desktop
> Live Preview and Reading view. Its ROOT tile and kicker name the species;
> the title comes from the eligible H1, first alias, or stem, and there are
> no parent crumbs. An authored `summary:` is the subtitle. The card shows no
> policy chips, lifecycle, Ready/Today readouts, or inbox pill: the root
> holds no tasks, takes no capture route, and declares no type, clock, or cap
> defaults — walks pass through it, never from it. One shared Properties
> [[cabinet]] is the foot (`created` plus every top-level key, Managed group
> folded); with no numbered cabinets, `--` toggles Properties and `-0` does
> the same, `-` arms the pick, bare `_` stays Vim's first-non-blank motion,
> and `=` routes to the generic Property Editor, never Area Settings.
> Painting reads local metadata and confirmed source only — never spawns bob
> or writes the vault. Missing or stale evidence, a failed mount, Source,
> embeds, hover, canvas, print, and mobile restore native Properties.
> `root.md` is excluded from the Area graph by canonical path like
> `bank.md`; an accidental `type: "[[area]]"` never makes it eligible. Not a
> [[project-card]] ROOT pill (`root: true`), the `area` sentinel, or the
> [[day-strip]]/[[stats-dash]] root-parent dimension. See
> `docs/reference/plugins/area-and-project-cards.md` and
> [[decisions:bank-hub-is-path-canonical-never-area]].

Also update `docs/reference/glossary.md` via `just docs-gen` (it is generated
from this web — do not hand-edit), and cross-link from `property-card`,
`cabinet`, and `area-note` strands if their "Not …" lines name siblings.

## 8. Migration plan sketch (for the implementer)

Scope: vault content + `bob-cli` + `bob-plugins` + memory/docs. One release,
exact SHA, daily-train rules (no version/CHANGELOG edits; `!` subject for the
JSON fallback-link change).

1. Vault: `git mv org.md root.md` in `~/bob/`; rewrite body to §3 (keep no
   `generated_from_zorg` stamp — the note is now authored; or keep the stamp
   only if the zorg pipeline still owns it, and say so in the plan).
   Zorg side: `git mv org.zo root.zo` in `~/org/` (or delete if retired);
   confirm no re-convert resurrects `org.md`.
2. Hub links: `[[org]] → [[root]]` in the 17 notes + `all_time.md` frontmatter
   (`parent: "[[root]]"`). partially-quoted vs bare forms: match the
   `area_parent_unquoted` rule — quote as `"[[root]]"`.
3. Code (`bob-cli`): `scaffold.rs::frontmatter_all_time`,
   `problems.rs` expected-parent fallback, `report.rs` fallback link
   (`id: "root", path: "root.md", label: "↑ root"`); update
   `calendar.rs` docs/comments if they name org; update period fixtures
   (`tests/fixtures/...`), `dataview.rs` native-parent-chain fixture if it
   names org, and any golden JSON with the fallback link.
4. Classifiers: add the `root.md` canonical-path exclusion next to the
   `bank.md` exclusion in area/project eligibility + card mount gating; add a
   test with both hubs present (one accidental-`area`-typed `root.md` must
   stay ineligible).
5. Capture: `@root` task-write refusal + teaching line (mirror `@bank`
   refusal wiring and its test).
6. Plugin (`bob-plugins`): Root Card mount (path gate + `props_v1` + editor
   routing + source/cache match), tile/kicker/title/summary/Properties-only
   paint, `-`/`-0`/`--`/`+` handling, fail-open paths, no rail, no report
   subscriptions. New `root-card.md` plugin reference page (sibling of
   `area-and-project-cards.md`) or a section therein — check `docs.md`
   memory first (URL=path, contract/reference ownership).
7. Memory/docs: new `glossary:root-card` strand (§7 draft) + roster-cited plan
   (`decisions:bank-hub-is-path-canonical-never-area`,
   `decisions:cabinets-absorb-catalogs-at-render-time`,
   `decisions:tree-notes-walk-sibling-rings`,
   `decisions:bob-cli-releases-ride-a-daily-train`); regenerate
   `docs/reference/glossary.md`; update `docs/reference/vault-format.md`
   period table + tree comment; cross-link the card doc.
8. Verify: `bob areas check`, `bob periods check`, `bob notebooks check`;
   `rg '\[\[org(\||#|\]\])' ~/bob` empty; `just check` (docs gate:
   `just docs-check`); exact-SHA macOS CI watch if plugin touched
   (`scripts/dev/macos-ci-check` per project memory). Sync `~/bob` via the
   vault git-sync runbook (`sase/memory/obsidian.md`) — the rename is a
   delete+create as far as sync is concerned.

## 9. Open questions for Bryan (answer before planning)

1. Is `~/org/` (zorg) retired? If a converter run can still emit `org.md`,
   the rename must also rename or delete `org.zo`, or the next convert
   resurrects the old root alongside the new one.
2. Should the 16 legacy hubs keep `parent: [[root]]` forever, or is the rename
   the moment to start migrating the salvageable ones (e.g. `[[type]]`,
   `[[projects]]`) toward real homes? V1 assumes keep-and-relink; a
   hub-by-hub migration is a separate epic.
3. Is the `↑ root` fallback label in `periods show` JSON acceptable as a
   `!`-marked contract change, or must the old `org` id linger as an alias?
   (I recommend the clean break: no alias.)

## 10. Recommended solution

**Rename `org.md → root.md` (vault + zorg source), rewrite the note as a
curated legend (§3), ship a minimal path-canonical Root Card (title +
Properties, no cabinets beyond `0`, no readouts, no rail, §4), refuse `@root`
task capture, exclude the canonical path from Area eligibility, update the
three period code sites + vault-format docs, add the `root-card` glossary
strand (§7 draft), and defer the Areas cabinet and all live health/stats
functionality to a follow-up with usage evidence.** Mark the commit `!` for
the JSON fallback-link change; ride the daily train; verify with the three
`bob * check` commands and a vault-wide `[[org]]` grep.

Why this wins: the rename removes a dead brand at mechanical cost; the
path-canonical design reuses the one proven hub precedent instead of inventing
taxonomy; the small card is beautiful on day one (it finally gives the
most-linked note a title that hides cleanly and a Properties foot that reads
honestly) without mortgaging the plugin to a dashboard nobody asked to
maintain; and every deferred item has a named reopen condition rather than a
silent no.
