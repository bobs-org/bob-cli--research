# Cabinet cardinality expansion + prose-children cabinet — research (`__mus`)

**Question.** Allow `cabinets:` defaults to open based on item count (e.g. notebook cabinet open iff ≤5 notebooks), set sensible defaults in chezmoi, and add a new cabinet listing child prose notes of the current file.

**TL;DR recommendation.** Do it, but narrow it: (1) keep `open`/`closed` and add one integer form `N` meaning "open iff 1 ≤ count ≤ N, else closed" — no object form, no ranges, no per-note overrides; (2) apply counting only to content cabinets using counts the painter already has (never a new `bob` spawn); (3) add the prose-children cabinet as a **pure-additive, non-absorbing** cabinet named `prose` (noun "Prose") at rank just below Outline, visible on area/project/prose cards, sourced from `metadataCache` frontmatter `parent` links only; (4) ship chezmoi defaults as threshold integers with `properties`/`schema`/`setup` pinned `closed` and keep the existing `album.schema: open`. Uniform-5 is the wrong default; per-kind thresholds below are justified by row height and attention cost.

Governing records consulted: `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`, `decisions:prose-notes-are-owned-prose`, `decisions:decision-rules-are-read-at-planning-time`; glossary `cabinet`, `property-card`, `notebook`, `prose-note`, `notebook-card`, `prose-card`, `link-walk`. Reference notes `cli_rules.md`, `docs.md`, `obsidian.md` (via `sase memory read`).

---

## 1. Where cabinets actually live

This is a three-repo change with one repo doing almost all the work:

- **Behavior owner: `bob-plugins`** (`plugins/bob-ledger-tools/src/`). Cabinet vocabulary and order (`240wa-plugin-cabinet-model.js`: `PROPERTY_CARD_CABINET_KINDS`, ranks 10–100, all `defaultOpen: false`), defaults loader (`240wn-plugin-cabinet-defaults.js`: `loadPropertyCardCabinetDefaults`, `propertyCardCabinetConfiguredOpen`, precedence `(type,cabinet) → (type,all) → (all,cabinet) → (all,all) → closed`), session-only state (`240wb-plugin-cabinet-state.js`: `propertyCardCabinetIsOpen`, `propertyCardCabinetSetOpen`, `propertyCardCabinetOpenStates`), stack/pick/chrome (`240wl-plugin-cabinet-stack.js`, `240wm-plugin-cabinet-pick.js`, `240wk-plugin-cabinet-chrome.js`), absorption/claims (`240wi-plugin-cabinet-claims.js`, `240wj-plugin-cabinet-catalog-body.js`, `240wf-plugin-cabinet-regions.js`, `374k-exports-cabinet-absorption.js`), host-catalog providers (`241al-plugin-cabinet-host-catalogs.js`: `PROPERTY_CARD_HOST_CATALOG_KINDS = ["areas","projects","notebooks","albums"]`, `propertyCardCabinetHostApply`, tally/summary/status), outline provider (`249p-plugin-prose-note-card-outline.js`), feet/hosts (`249o-`, `249m-`, `249l-`, `249n-`, `240o-`, `240u-`). Contract in `docs/cabinets.md` ("Kinds and order", "Defaults", "Configuring defaults", "Absorption and fail-open", "Keys").
- **Config owner: chezmoi** (`home/dot_config/bob/config.yml`, ~line 237–243). Comment block names bob-ledger-tools + `docs/cabinets.md`, states closed-by-default + most-specific-wins + `bob-cli` ignores. Current body is one rule: `cabinets: { album: { schema: open } }`.
- **Docs owner: `bob-cli`** (`docs/reference/configuration.md` §`cabinets`, `docs/reference/glossary.md` cabinet entry). The table says `cabinets.<type>.<cabinet>` is `open|closed`, default `closed`, "Cabinet first-load; CLI ignores". `bob-cli` intentionally parses nothing (`grep -rn cabinets src/ crates/` hits only an unrelated `^cabinets` block-id fixture in `src/native/capture/blocked_tasks.rs`). No CLI behavior change is needed; docs must be updated to match the plugin.

Consequences: the cardinality threshold is evaluated **in the Obsidian renderer at paint time**, not in Rust. It must use counts the painter already holds (report tally, stored-region row count, outline snapshot length, metadataCache scan). Any design that requires a `bob` subprocess per paint violates the passive-painting guarantee repeated on every card doc ("Painting never spawns bob and never writes the vault"; prose card: "never computes counts"; cabinets doc: "never write the vault or spawn bob; only Sync invokes Bob's writer").

---

## 2. Cardinality-based defaults: design

### 2.1 What "cardinality" means per cabinet

Each cabinet already computes a summary count on the open path; reuse exactly that number as the threshold input:

| Cabinet | Canonical count source | Direct vs nested |
| --- | --- | --- |
| `areas` | `propertyCardCabinetHostApply` → `areasCardRows` tally; fallback stored-region `propertyCardCabinetHostSourceCounts` (`241al`) | direct + nested shown as "N areas · M nested"; threshold on **total** |
| `projects` | same path via `projectsCardRowEntries` + `projectsCardTally` | total rows |
| `notebooks` | `notebookHostCatalog(state, path)` → `catalog.notebooks` (`241al: propertyCardCabinetHostReportTally`) | total notebooks in subtree (nested included) |
| `albums` | `albumHostCatalog(state, path)` → `catalog.albums` | total albums in subtree |
| `records` | album records provider (`241t-plugin-album-records.js`, `241q-`, `241p-`) | total records |
| `outline` | Bob Prose `api.prose` v1 snapshot `sections.length` (`249p`) | total sections; `to write` is a subset, not the threshold input |
| `prose` (new) | metadataCache scan of `parent` frontmatter resolving to current path (see §4) | **direct children only** |
| `schema`/`setup`/`properties` | field/group counts exist but **must not** drive auto-open (see §3) | n/a — pinned `closed` |

Two rules fall out:

1. **Empty (0) never opens.** Empty catalogs get no cabinet at all ("Empty catalogs get none" — glossary `cabinet`; `propertyCardCabinetHostApply` returns `null` when no useful region and no report children and no damage/needs-refresh). A threshold of `0` therefore means "never open", not "open when empty". Document this; it also gives a closed-equivalent integer for people who prefer numbers everywhere.
2. **Stale/damaged/missing does not open.** Problems show only in the closed header chip/summary/Sync action and "never open a cabinet" (`240wa`/`240wb` + `docs/cabinets.md` "Defaults"). The threshold applies only on the healthy path; `problems` non-empty forces closed regardless of count. This preserves `cabinets-absorb-catalogs-at-render-time` fail-open behavior.

Nested-vs-direct: threshold on the **header total** (what the closed header already promises), not a separate direct-only number. Per-nesting thresholds double the config surface for no observed need: hosts with 2 direct + 30 nested notebooks are rare, and the header already discloses "N notebooks · M nested" so a total-based rule is predictable.

### 2.2 Config schema: integer `N` next to `open`/`closed`

Current grammar (plugin `240wn`, plugin `docs/cabinets.md`, CLI `docs/reference/configuration.md`): value ∈ {`open`,`closed`} (trimmed, case-insensitive); unknown keys/values warn once per config stat-key and are ignored.

Proposed grammar (backward compatible):

```yaml
cabinets:
  <type>:            # area|project|notebook|prose|album|record|day|week|quarter|year|bank|ref|all (+ article→prose alias)
    <cabinet>: open | closed | <N>   # areas|projects|notebooks|albums|records|outline|prose|schema|setup|properties|all
    all: open | closed | <N>
  all:
    <cabinet>: open | closed | <N>
    all: open | closed | <N>
```

Semantics of `<N>` (nonnegative YAML integer, `0–999` to mirror `plan`/`archive` cap ranges):

- `N = 0` → always closed (explicit never-open).
- `N ≥ 1` → open iff cabinet exists **and** count satisfies `1 ≤ count ≤ N`; else closed.
- Strings `"5"` should be accepted and coerced (YAML quotes happen); floats, negatives, `>999` warn-and-ignore like today's bad values.
- `open`/`closed` keep exact current meaning (unconditional, still subject to session-choice-wins + problems-force-closed + mobile-fallback-closed).

Precedence is unchanged (most-specific wins): `(type,cabinet) → (type,all) → (all,cabinet) → (all,all) → built-in closed`. An integer and a boolean at different specificity levels compare by specificity, not by "openness" — e.g. `all.notebooks: 5` + `project.notebooks: closed` means projects stay closed at any count. This is the only sane rule; "more open wins" would make targeted closes impossible.

Why an integer and not an object (`{open_if_le: 5}`, `{max_items: 5}`, `{min:…max:…}`)? Three reasons: (a) the request's own example ("iff it has ≤5") needs only an upper bound — lower bounds and ranges are speculative generality with no requested use; (b) one scalar keeps the four-level precedence table readable and keeps validation to one function (`propertyCardCabinetDefaultsNormalizeOpen` gains a numeric branch); (c) every current value stays valid byte-for-byte, so existing chezmoi files (including today's `album.schema: open`) keep working. If a future need (e.g. "open iff ≥N for review queues") appears, add the object form then; do not ship it now.

Alternatives rejected:

- **Boolean only (status quo).** Forces Bryan to choose between always-open noise on large hosts and always-closed clicks on small ones. The request's pain is real.
- **Persist per-note open state.** Violates session-only view-state rule (never frontmatter/vault write) and would need a new journal; cardinality covers ~80% of the value with zero storage.
- **Height-based auto-open.** More faithful to "fits on screen" but requires layout measurement before paint, fights lazy provider bodies (bodies build on first open — `240wl: propertyCardCabinetProviderBody`), and is nondeterministic across window sizes.
- **Attention/recency-based.** Problems already surface in the header without opening (deliberate); auto-opening on stale/damaged would contradict the "Problems never open" guarantee users rely on.

### 2.3 Evaluation point and caching

Threshold evaluation must slot into the existing flow:

1. `propertyCardCabinetDefaultOpen(kind, {species, …})` → `propertyCardCabinetConfiguredOpen(species, kind)` currently returns boolean from rules. Extend to return `{ open: boolean, countSource }` or keep boolean signature and pass `count` in `options` from each `Apply` site (`propertyCardCabinetHostApply`, outline foot, new prose provider). Cleanest: `propertyCardCabinetIsOpen(path, kind, {problems, species, count})` — when `count` is absent (provider not yet computed), fall back to boolean behavior so foot signatures/digests don't need the body built. Never build a provider body just to decide the default; the digest memo (`PROPERTY_CARD_CABINET_HOST_DIGEST_MEMO_LIMIT = 40`) already separates paint-key computation from body construction — keep that separation.
2. Stat-keyed config cache (`propertyCardCabinetDefaultsCache`) stays; per-path openness stays in `propertyCardCabinetOpenStates`. A config edit reaches cabinets with no session choice on next paint (existing guarantee) — thresholds inherit this automatically since `count` is recomputed per paint while rules come from the reloaded cache.
3. Mobile / missing file / parse error → closed (existing). Thresholds do not change this: unknown counts fail closed.

Validation UX: one `console.warn` per config stat-key listing ignored entries (`cabinets.<type>.<cabinet>`), mirroring today. Add the offending value's reason (`expected open|closed|0-999`). `docs/cabinets.md` + CLI `configuration.md` gain one row: integer form + `0` means never.

---

## 3. Defaults: think hard, then write few lines

### 3.1 Principles

- **Closed is safe; open is a claim about attention.** Every auto-open spends vertical space and pushes the walk rail / foot further down. Open only when the whole cabinet fits in ~one screenful without scrolling *and* its rows are immediately actionable (jump targets, not reference lists).
- **Row height differs by cabinet.** Notebook/album rows are one-liners; project rows carry taller status meta (`propertyCardCabinetHostReportTally` returns `tally.full` for projects); records rows are the densest; outline rows are compact jumps. So uniform-N is wrong: the same N costs more pixels for projects than notebooks.
- **Small hosts are the common case; large hosts are the expensive failure.** `bob notebooks list` sample in `docs/notebooks.md` shows 26 notebooks / 7 roots (~3.7 per root). Most areas will sit under any threshold 3–5; the threshold only matters for the few big hubs (e.g. a top-level area accumulating a dozen notebooks). Err toward the low end: a missed auto-open costs one `_`/digit press; a wrong auto-open costs a wall of rows on every first paint.
- **Config/setup cabinets never auto-open.** `schema` (album field list), `setup` (bank), `properties` (every card's foot) are reference drawers, not navigation. Their counts are large and meaningless for attention. Pin `closed` explicitly so a future `all.all: <N>` cannot pry them open.

### 3.2 Proposed chezmoi block

Keep the existing `album.schema: open` (Bryan already chose it; schema is one screenful and editing fields without seeing them is the actual task). Everything else:

```yaml
cabinets:
  all:
    areas: 3
    projects: 3
    notebooks: 5      # the request's example; matches observed ~3.7/root
    albums: 5
    records: 10       # dense rows; albums exist to browse records
    outline: 8        # compact jumps; 8 fits without scroll at typical density
    prose: 5          # new cabinet; symmetric with notebooks
    schema: closed
    setup: closed
    properties: closed
  album:
    schema: open      # keep existing choice
```

Justification per line:

- `areas: 3` / `projects: 3`. Sub-area and project lists are structural; beyond 3 rows the card's job is orientation, not enumeration, and project rows are tall. Three covers the "couple of children" case while keeping hubs closed. If Bryan finds this too timid, raising to 5 later is one integer — but start conservative because these cabinets sit highest in the stack (ranks 10/20) and displace everything below them.
- `notebooks: 5`. The request's number, and it matches data (sample mean ~3.7/root). Five one-line notebook rows fit comfortably; six-plus usually means a hub worth keeping folded until asked.
- `albums: 5`. Symmetric with notebooks (sibling child collections on the same cards, adjacent ranks 30/40). Same row density, same reasoning.
- `records: 10`. Records are the album's raison d'être and rows are compact; a 10-record album still reads as one list. Capping at 5 would keep most real albums closed and defeat the cabinet. 10 is the one deliberate outlier — call it out in the config comment.
- `outline: 8`. Outline rows are the cheapest (section jumps + `≈ words`/`to write`). Eight sections fit without scroll; beyond that the outline becomes its own navigation problem and the `to write` chip already offers one-press entry. Note: outline threshold counts **sections**, not `to write` — opening because "3 to write out of 40 sections" would still flood.
- `prose: 5`. New cabinet; prose-child rows will resemble notebook rows (title + dek). Symmetry with notebooks minimizes surprise.
- `schema/setup/properties: closed`. As argued; also future-proofs against `all.all` integers.

What I would **not** put in defaults: any `(type, all)` or `(all, all)` integer (too broad — would catch schema/setup/properties unless they are pinned first; pinning first then broadening is clever but fragile to read), any per-type overrides yet (no evidence any card type needs different thresholds on day one; add when Bryan names a card that misbehaves), `day/week/quarter/year/bank/ref` entries (no content cabinets there today except setup/properties; leave absent = closed).

Config comment must state the `0`-means-never rule and the problems-force-closed + session-wins rules in two lines, or Bryan will misread `5` as "always open the first five rows" (it is not — it is all-or-nothing on the whole cabinet).

### 3.3 What changes in `bob-cli` docs

`docs/reference/configuration.md` §`cabinets`: add integer row (`cabinets.<type>.<cabinet>` — `open|closed|<N 0–999>`; `N` opens iff `1 ≤ count ≤ N`), plus two sentences on empty-never-opens and problems-force-closed. `docs/reference/glossary.md` cabinet entry: one sentence on thresholds. No Rust, no CLI flag, no `bob --help` change (per `cli_rules.md`, help changes only for new flags; this is a plugin-consumed value the CLI ignores — document the ignore, as today).

---

## 4. New prose-children cabinet

### 4.1 Scope and definition

**Show direct child prose notes**: vault notes with `type: [[prose]]` (incl. legacy `[[article]]` per `decisions:prose-notes-are-owned-prose`) whose single `parent` frontmatter link resolves (path-aware `VaultLinkResolver`, same as `bob notebooks` parent rules and `prose convert inline` I2) to the current note's path. Direct children only — not transitive descendants. Eligible hosts: area, project, **and prose** notes (extract/inline allow prose parents: `extract.rs host_prose_parent`, `inline.rs` "area, project, or prose note"; I2/I3 assume prose notes can have parents and children). Notebook/album/record/bank/day/ref notes cannot be prose parents (a `parent` pointing at them is a finding, not a cabinet entry — mirror `notebook_parent_kind` thinking).

Each row: title (`title:` → first alias → stem, same as prose card identity), one-line `summary:` dek when present, section/word hint only if already cached (never compute per paint — prose card "never computes counts"), click opens the note. Summary line for the closed header: `N prose` / `N prose notes` (pick one noun and stick to it; cabinets use singular-per-1 logic already in `propertyCardCabinetHostApply`).

Empty (no children) → **no cabinet** (consistent with "Empty catalogs get none"). A prose note with no children and no outline keeps `_` for its details fold.

### 4.2 Why this cabinet is different (and why that is fine)

All current content cabinets **absorb** a stored bob-owned catalog callout (`[!areas]`, `[!notebooks]`, …) — `240wf` regions + `240wi` claims + `240wj` bodies; the stored section hides only while a working cabinet is mounted, with total fail-open. The prose-children cabinet has **no stored callout to absorb**: no `bob prose sync` writes a `## Prose` catalog, and per `prose-notes-are-owned-prose` bob must never add structure to owned prose. So this cabinet is **pure-additive**: it renders derived navigation with no absorption claim, no H2 hiding, no `region.rs` recognition, no Sync action.

That is a deliberate, justified exception to the absorb pattern — but it must be explicit in `docs/cabinets.md`, or a future reader will "fix" it by adding a generated `## Prose` catalog and violate owned-prose. Consequences of additive-only:

- No stale/damaged/missing states, no Sync button. Failure mode is "unavailable" (metadataCache not ready) → omit cabinet or show closed header with `unavailable` attention, never a Sync prompt.
- No fingerprint/release dance for a hidden section; keep the provider-body laziness (build on first open) for perf, but skip `240wi` claim machinery.
- Heading-link behavior (`[[note#Prose]]`) has no stored section to reveal — wire it to open the cabinet instead (same as records-reveal precedent: `PROPERTY_CARD_NAVIGATION_HEADINGS` already includes non-host `records` for reveal).

Alternative considered — **stored `## Prose` catalog + `bob prose sync`**: rejected. It would put machine-owned bytes inside owned prose (against the prose decision), need a new writer/sync/lock/commit surface, and duplicate the metadataCache scan the renderer can already do passively. The notebook/album/areas/projects catalogs are stored because vault readers and git need them; a prose-children list is pure navigation and needs no stored bytes.

Alternative considered — **no cabinet, extend the rail**: the tree-walk rail (`decisions:tree-notes-walk-sibling-rings`) already tours same-type siblings and occupied parents as the card's floor. But the rail answers "where am I among siblings", not "what are my children". A prose note with 4 children wants to show them, not tour them. Cabinet (children) and rail (siblings/parents) complement; keep both. If the cabinet lands, do **not** remove prose from the sibling-ring walk.

### 4.3 Data source and passivity

Source: Obsidian `metadataCache` frontmatter `parent` values across vault Markdown files, resolved with the same link-resolution semantics as `bob notebooks` / `VaultLinkResolver` (exact path, then unique basename, ambiguous → exclude from cabinet and count as a finding elsewhere, never guess). Filter: target file exists, has `type: prose|article`, child's `parent` resolves to current path, child not excluded (`done/`, templates — mirror host-catalog exclusions: `children, children in cabinet order; done/, _templates/…` per `bob-navigation-hotkeys.md` walk-exclusion note).

Subscribe to `metadataCache.on("changed")` + `vault.on("rename"/"delete")` like the prose foot (`249o`) and cabinet state (`240wb`) already do; recompute counts per paint from cached metadata, never `fs` reads of every note per paint (too slow) and never `bob` spawn. Counts must be synchronous from cache; if cache is incomplete, fail closed (cabinet absent or closed header without rows) rather than blocking paint.

Cardinality input is the direct-children count from that scan. Same `0`-never / `1≤count≤N` rule.

### 4.4 Naming, kind key, and order

- **Kind key**: `prose`. Matches the family convention (cabinet keys are plural type names where the type has a plural: `areas/projects/notebooks/albums/records`; `prose` is invariant). Aliases: none needed (`article` is a *card-type* alias, not a cabinet key — but accept `article` as a cabinet-key alias for `prose` for symmetry with the type alias; harmless, one line in `propertyCardCabinetDefaultsNormalizeKind`).
- **Noun**: "Prose". Header summary: `N prose` is terse; `N prose notes` matches glossary voice. Recommend `N prose notes` (1 → `1 prose note`).
- **Role**: `content`. **Rank**: between Outline (60) and Schema (70) — i.e. 65. Rationale: single global order; on area/project cards (no outline) it lands after albums/records where child collections live; on prose cards it lands directly under Outline (current-note structure first, children second). Do not interleave it among areas/projects/notebooks/albums — prose children are a different family (owned prose, no stored catalog) and should read as an appendix, not a sibling catalog.
- **On which cards**: area, project, prose. Not notebook (notebooks hold note bullets, not prose children — a notebook naming a prose note as parent is a different relation), not album/record/bank/day/ref (no eligible prose parentage).

`_` pick integration falls out of existing numbering (extras above Properties, digits count up from bottom). With Outline + Prose + Properties on a prose card, `_` arms `1 Prose · 2 Outline`-style pick (numbers count upward from bottom extra — verify exact labels in `240wa: propertyCardCabinetNumbering`).

---

## 5. Critique: is this a good idea?

**Yes, with the narrowing above.** The plan's core insight is right: binary open/closed forces a bad global choice, and small cabinets are pure win to auto-open. Cardinality is the cheapest signal that predicts "fits on screen" without layout measurement. The `≤5 notebooks` example is well-calibrated to observed vault sizes.

Adjustments I would insist on (beyond the schema/defaults above):

1. **Ship integers only; defer objects.** The request implies thresholds but does not ask for ranges, per-note overrides, or `min`/`max` pairs. Each adds validation, docs, and precedence questions. The integer covers the example and every default proposed.
2. **Do not threshold `schema`/`setup`/`properties`.** A "properties with ≤N fields opens" rule would auto-open the foot on stub notes — the opposite of quiet. Pin them `closed` in code docs even if config allows integers there (validation accepts, defaults ignore).
3. **Count what the header promises.** If the header says "5 notebooks · 2 nested", the threshold sees 7. Any other choice makes the closed header lie about why it stayed closed.
4. **New cabinet must be additive-only.** Do not create a stored `## Prose` catalog. State this as a rule in `docs/cabinets.md` next to the absorb rule, citing `prose-notes-are-owned-prose`.
5. **Keep session-wins + problems-force-closed absolute.** Thresholds do not override an explicit toggle this session, and never open on findings. Otherwise auto-open will fight the user's hands and mask diagnostics.
6. **Instrument before tuning.** Log (dev-only) first-paint open/closed + count per (type, cabinet) for a week; adjust the numbers in chezmoi from data, not taste. The numbers in §3.2 are reasoned priors, not measurements.

Risks and mitigations:

- **Count source skew** (report stale vs stored region vs metadataCache lag) → define precedence: live report tally when present, else stored-region count, else closed; never mix sources within one paint. Outline counts come only from the Prose API snapshot; absent API → closed.
- **Perf** (metadataCache scan per paint for prose children) → memoize per (source-mtime, cache-generation) like the host digest memo; scan is frontmatter-only, not full-text.
- **Config complexity creep** → one scalar form, one comment block, warn-once validation; `just docs-check` + plugin validation tests gate it.
- **Mobile** → thresholds ignored, all closed (existing rule). Call out that cardinality is a desktop-only convenience.

What I would **not** do: per-note frontmatter overrides (`cabinet_open:` keys — writes view state into owned notes, against session-only rule); per-child-type thresholds inside one cabinet (e.g. separate limits for direct vs nested — no evidence); auto-open on attention (contradicts Problems-never-open).

---

## 6. Recommended implementation order

1. **`bob-plugins` — threshold grammar.** Extend `240wn` (`propertyCardCabinetDefaultsNormalizeOpen` → numeric branch `0–999`, `"5"` coercion; `loadPropertyCardCabinetDefaults` stores numbers; `propertyCardCabinetConfiguredOpen` resolves to boolean-or-threshold + precedence unchanged). Unit tests: precedence matrix × (open/closed/N/unset/invalid), `0`-never, case/whitespace, `article`→`prose` type alias, warn-once content. Update `docs/cabinets.md` ("Configuring defaults" + a "Cardinality" subsection stating empty-never, problems-force-closed, session-wins, mobile-closed, count definitions per cabinet).
2. **`bob-plugins` — thread counts.** `240wb: propertyCardCabinetIsOpen(path, kind, {…, count})`; call sites pass the §2.1 count (host catalogs from `propertyCardCabinetHostApply` tally, outline from snapshot length). No body-build to decide; digests include count. Tests: first-paint matrix (counts 0/1/5/6 vs N=5 → absent/closed/open/open/closed), session-override sticks, problems force closed.
3. **`bob-plugins` — prose-children provider.** New `24x-plugin-prose-children-{model,dom,catalog}.js` triple mirroring the notebook triple shape but metadataCache-sourced, additive-only (no `240wf` region, no `240wi` claim, no Sync). Register kind `prose` in `240wa` (rank 65, role content, defaultOpen false), wire into stack/foot/digest/reveal maps, `_` pick, 420px truncation. Tests: parent resolution (exact/ambiguous/missing/cycle/kind-guard prose-only children, area/project/prose hosts only), direct-only (grandchildren excluded), rename/delete cache invalidation, empty→no-cabinet, count→threshold wiring.
4. **`bob-cli` — docs only.** `docs/reference/configuration.md` (§`cabinets` integer row + semantics), `docs/reference/glossary.md` (threshold sentence + `prose` cabinet in order list), `just docs-check`. No Rust. Verify `bob --help`/completion untouched (no new flags — `cli_rules.md`).
5. **chezmoi — defaults.** Land the §3.2 block (keep `album.schema: open`), with a two-line comment stating `N`-means-`1≤count≤N`, `0`-never, problems/session/mobile rules. Deploy via normal chezmoi flow; no `bob plugins sync` needed for config (config is read live with stat-key cache).
6. **Acceptance.** Desktop Obsidian: small/large hosts per kind (areas 2 vs 8, notebooks 5 vs 6, records 9 vs 11, outline 8 vs 9, prose children 5 vs 6), session-toggle persistence within session, config-edit live pickup with no session choice, mobile closed, Source/embeds/hover show stored sections (absorbing kinds) and omit additive cabinet cleanly, `_`/digit pick with the new kind present, rename/delete invalidation. Reuse the `cabinets-e2e` harness shape in `.acceptance/cabinets-e2e/`.

Release-train note: no `Cargo.toml`/`CHANGELOG.md` edits in `bob-cli` (`decisions:bob-cli-releases-ride-a-daily-train`); plugin releases ride their own flow; chezmoi config ships outside the train.

---

## 7. Open questions for Bryan

1. Confirm the `prose` kind key + "Prose" noun (vs `children`/`notes`). I recommend `prose`; the only cost is `cabinets.prose.prose` reading oddly for prose cards, which specificity makes rare.
2. Confirm records `10` vs uniform `5`. I recommend 10 because records are the album's content; uniform 5 would keep most real albums shut.
3. Confirm `areas`/`projects` at `3` (conservative) vs `5` (symmetric). I recommend 3 to protect the top of the card; say the word if your hubs are all ≤5 and you want them open.

---

*Sources inspected: `bob-plugins` `docs/cabinets.md`, `docs/prose-card.md`, `docs/notebook-card.md`, `plugins/bob-ledger-tools/src/240wa-plugin-cabinet-model.js`, `240wn-plugin-cabinet-defaults.js`, `240wb-plugin-cabinet-state.js`, `240wl-plugin-cabinet-stack.js`, `241al-plugin-cabinet-host-catalogs.js`, `249p-plugin-prose-note-card-outline.js`, `249o-plugin-prose-note-card-foot.js`; `bob-cli` `docs/reference/configuration.md`, `docs/prose.md`, `docs/notebooks.md`, `src/native/prose/convert/inline.rs`, `src/native/prose/convert/extract.rs`, `src/native/notebooks/model.rs`; chezmoi `home/dot_config/bob/config.yml` (`cabinets:` block); memory `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`, glossary `cabinet`/`notebook-card`/`prose-note`/`property-card`.*
