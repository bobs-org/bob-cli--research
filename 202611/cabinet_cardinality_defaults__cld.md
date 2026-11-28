# Cabinet defaults by cardinality, plus a Prose cabinet

**Researcher cld · 2026-11-28.** Scope: bob-plugins (`bob-ledger-tools` cabinet kit and
providers), Bryan's chezmoi `~/.config/bob/config.yml`, bob-cli's configuration docs, the
live Bob vault (`~/bob`, measured today), and the decisions web. Governing decisions:
`decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:tree-notes-walk-sibling-rings`,
`decisions:prose-notes-are-owned-prose`, `decisions:notebook-routes-write-notes`,
`decisions:bob-cli-releases-ride-a-daily-train`, `decisions:mac-capture-is-a-thin-client`.

## Verdict

**Build it. It's a small, plugin-only change with one chezmoi edit and one bob-cli docs
edit, and it needs five adjustments to the request.** Count-based thresholds are already how
this house works. Record groups fold above 12 records. Closed projects fold. Notebook
section chips collapse past 8. The request turns that hard-coded habit into one
configurable rule. No bob-cli code changes, nothing rides the release train
(`decisions:bob-cli-releases-ride-a-daily-train`), and Bob Mac Capture is unaffected
(`decisions:mac-capture-is-a-thin-client`).

The five adjustments:

1. **Define "cardinality" for each cabinet as the number its closed header leads with.**
   For Projects that means **open** projects only. The Projects header currently
   mislabels closed projects as "nested", and that has to be fixed first (§3.2).
2. **Latch the resolved default per note per session.** Today the defaults are re-read on
   every paint. With counts, that would make a cabinet snap shut while you look at it,
   for example when a capture adds the sixth notebook. Config edits still propagate (§3.3).
3. **Use one threshold form, `<= N`, and nothing else.** An unknown count resolves
   closed, and so does a count of zero. Don't support `<`, `>`, `>=`, or ranges. A leading
   `>` is a YAML block-scalar indicator anyway (§3.4).
4. **Make the Prose cabinet a derived cabinet, not a new bob catalog.** It lists the prose
   notes whose `parent` is this note, with their prose descendants nested. It reads the
   tree-walk index that already exists, hides nothing, works on any card, and sits right
   after Notebooks (§3.6).
5. **Defaults:** `<= 5` for Areas, Projects, Notebooks, Prose, and Albums, plus
   `album.records: <= 12`, and keep Bryan's existing `album.schema: open`. Everything else
   stays closed. **Never use `all: {all: …}`.** Most Properties cabinets hold 5–6 keys, so
   a blanket `<= 5` would open them on about half of all cards (§5).

---

## 1. What exists today (verified in source)

**The loader.** `plugins/bob-ledger-tools/src/240wn-plugin-cabinet-defaults.js` reads the
`cabinets:` block from `~/.config/bob/config.yml` through `planConfigPath` (XDG-aware),
using the same stat-keyed cache as `plan:`:

- Values must be `open` or `closed`.
- Precedence is (type, cabinet), then (type, `all`), then (`all`, cabinet), then (`all`,
  `all`), then built-in closed (`propertyCardCabinetConfiguredOpen`, line 183).
- A bad entry is dropped with one warning. Mobile, a missing file, or a parse error all
  fall back to closed. The CLI ignores the block; bob-cli's `src/` never mentions it.

**Where defaults resolve.** There are five call sites, and each asks the loader with only
`{species}`. None of them has a count.

| Cabinet(s) | Resolver | Notes |
| --- | --- | --- |
| Areas, Projects, Notebooks, Albums, Records | `propertyCardCabinetIsOpen` (`240wb:27`), called from the stack (`240wl:239`, `:263`) | Called with `{ problems, species }` after the provider's `applies()` |
| Properties | `propertyCardFootConfiguredOpen` (`240p:39`) | Has its own session map |
| Schema | `241v:133–136` | Fold owner |
| Setup | `248c:199–206` | Fold owner |
| Outline | `249n:179–182` | Fold owner |

When there is no explicit session choice, the default is **recomputed on every paint**. The
doc promises exactly this: "A config edit reaches a cabinet with no session choice on its next
paint." That's harmless while defaults are constants. Once they depend on counts, it becomes
the main hazard (§3.3).

**Providers already compute counts.** `propertyCardCabinetHostApply` (`241al:177`) builds:

- `stored`, the direct and nested `[[…]]` bullets counted from the callout bytes
  (`propertyCardCabinetHostSourceCounts`, `241al:38`);
- a report `tally`;
- `reportCount` and `sourceCount`.

It then uses those counts to write the header summary. Records (`241tb:204`
`cabinetRecordsAppliesFor`) returns only the stored head title, such as `12 movies · 🔖 10
to watch…`, with no numeric count.

**History matters here.** Two commits from 2026-11-27, both by agent `athena.1hk`:

- bob-plugins `15c2410d`, "cabinets start closed, configurable per card type". This
  changed **Records from open to closed**. It also turned Outline, Schema, and Setup from
  "healthy-closed" (open on problems) into plain closed, and added "Problems never open a
  cabinet".
- chezmoi `5e23adfd`, "keep album schema cabinet open by default".

So today's request refines yesterday's blanket close. Bryan wants clutter gone, but a
cabinet holding one or two things shouldn't cost a click. I could not read the 1hk prompt;
the agents sidecar refused to open from this workspace. So whether Records-closed was
Bryan's explicit wish or the agent's reading is unverified. It goes on the question list
(§8).

**Related open beads:**

- `bob-cli-rq`: the Schema closed-when-healthy test has failed since `15c2410d`.
- `bob-cli-rj`: the Records head reads "Records · Records" when bare.
- `bob-cli-ri`: catalog services spawn `bob … list` on every file-open.

None of them blocks this work. `bob-cli-rq` touches the same defaults test file, so whoever
fixes it should coordinate.

## 2. What the vault actually contains (measured today)

Counts come from parsing every stored `> [!kind]` callout and every frontmatter `parent:`
in `~/bob`, excluding `_conflicts/`, `_templates/`, and `.bob/`. There are 167 notes with
cards; 37 of them carry at least one cabinet above Properties.

| Cabinet | Hosts | Count per host (rows a body lists) |
| --- | --- | --- |
| Areas | 5 | 1, 4, 5, 6 (`gtd`: 2 direct + 4 nested), 18 (`area.md`, which has no card) |
| Projects (open / closed) | 23 | 1–4 open on most hosts. `sase` has 23/38, `bob` 4/4, and **9 hosts have 0 open / 1 closed** |
| Notebooks | 14 | 1–4 on every host except `dev` (18: 9 direct + 9 nested) |
| Albums | 6 | 1–2 |
| Records | 6 albums | 12, 15, 23, 28, 30, 106 (`eat`) |
| Prose children | 1 | `sase_blog` → `sase_blog_contents`. **It is the only real prose note in the vault** |
| Outline sections | 1 | 14 (`sase_blog_contents`) |
| Properties keys | 167 | 3–10 keys; 115 cards have 5–6 |

Two more facts shape the design:

- The `new_prose` template defaults `parent` to **whatever note is active**. Future prose
  notes can therefore have any host: an area, project, notebook, prose note, or even a day
  note.
- Refs are the largest uncatalogued child type. `bob` parents 198 refs, `sase` 124, `job`
  32, and `dev` 31. That's out of scope here, but it is why §7.3 builds the Prose provider
  as a reusable "derived child cabinet".

## 3. Critique

### 3.1 Is this a good idea?

Yes. The cost of an open cabinet is roughly its row count: every open row pushes the
note's own content, its Tasks, further below the fold. A cabinet with one or two rows costs
almost nothing to show. Hiding it costs a click, plus the mental step of remembering that
something is in there.

Count is a better signal than measured height because it is **predictable**. The number is
printed on the closed header, so Bryan can always see why a cabinet opened. Height depends
on pane width and wrapping. Under a height rule, the same note would open on the iMac and
stay closed on the laptop.

The real risks are not in the idea. They are in three underspecified details: what gets
counted (§3.2), when the decision is made (§3.3), and how the rule is spelled (§3.4).

### 3.2 What does "cardinality" count?

**Rule: a threshold compares the count the cabinet's closed header leads with.** Bryan
never has to guess, because the number is on screen. Per kind:

| Cabinet | Count | Source (synchronous, local) |
| --- | --- | --- |
| Areas | Rows listed, direct + nested | Stored callout bytes (already counted) |
| **Projects** | **Open projects only**. The `▸ Closed (N)` fold inside the body is excluded | Stored bytes: bullets under `- **Closed**` are closed |
| Notebooks | Rows listed, direct + nested | Stored bytes (already counted) |
| Albums | Albums listed | Stored bytes (already counted) |
| Records | Records in the stored index | Stored `[!records]` region link rows |
| **Prose** (new) | Prose notes listed: children plus prose descendants | Tree-walk index (`296i`) |
| Outline | Sections | `metadataCache` headings, so it needn't wait on the async `api.prose` snapshot |
| Schema | Fields in `record.fields` | Frontmatter |
| Properties | Top-level keys shown | Frontmatter |
| Setup | No count in v1. A threshold resolves closed | There is one bank card; `bob bank config` is async |

**A pre-existing bug the feature would inherit.** `propertyCardCabinetHostSourceCounts`
counts any indented `[[…]]` bullet as "nested". In a Projects callout, the indented bullets
are the **Closed** group. I checked by running the function on the real notes:

| Note | Parsed | Header says |
| --- | --- | --- |
| `bob.md` | `{direct: 4, nested: 4}` | "8 projects · 4 nested" |
| `sase.md` | `{direct: 23, nested: 38}` | "61 projects · 38 nested" |
| `sase_clean.md` | `{direct: 0, nested: 1}` | "1 project · 1 nested" |

The right header is "4 open · 4 closed". Since the rule compares the header's leading count,
this has to be fixed first: the Projects header should lead with the open count.

**Zero means closed.** Nine Projects hosts (eight projects and `vacation.md`) have 0 open projects and 1 closed. Opening those
shows a body that is just `▸ Closed (1)`, which is pure noise. So `<= N` means
`1 ≤ count ≤ N`.

### 3.3 When is the decision made? Latch it

Because defaults are recomputed on every paint (§1), a count-based default can flip while
Bryan is looking at the note:

- A capture adds the sixth notebook to `love.md`, `bob notebooks sync` rewrites the
  callout, the note repaints, and the Notebooks cabinet slams shut under the cursor.
- A report arrives and moves a count (the host catalogs use the report tally only when the
  stored count is 0), and a cabinet pops open.

Both are layout shifts, and the card family has worked hard to avoid those. The Ref Card's
rule is "report data patches existing rows and never adds a line".

**Fix: latch the resolved default per `(path, kind)` per session, tagged with the config
fingerprint.**

- The first paint whose count is known resolves the rule and records
  `{open, configKey}`.
- Later paints reuse the latch, even when the count has changed.
- If the config's stat key changes, the default is re-resolved against the current count
  and latched again. That keeps the documented promise that a config edit reaches a cabinet
  with no session choice on its next paint.
- An explicit toggle still wins over everything ("A session choice always wins over
  config").
- An unknown count resolves closed and is **not** latched. With the sources in §3.2, the
  only time a count is unknown is a Prose cabinet before the tree index warms. In that case
  the cabinet is absent anyway, rather than closed.

Latches follow the existing state lifecycle: carried over on rename
(`propertyCardCabinetRenamePath`), pruned on delete, and cleared on plugin release. The next
session re-resolves, so `love.md` with six notebooks opens closed tomorrow. That is
predictable.

### 3.4 How is the rule spelled?

The options:

| Form | Example | Verdict |
| --- | --- | --- |
| **Comparison string** | `notebooks: <= 5` | **Recommended.** It reads exactly as Bryan phrased it ("expanded iff it has <=5"). `<` is safe at the start of a plain YAML scalar, so it parses as a string in both Obsidian's `parseYaml` and bob-cli's loader, which ignores the block |
| Bare integer | `notebooks: 5` | Terse, but it reads as "5 notebooks". The meaning is implicit |
| Mapping | `notebooks: {open_max: 5}` | Extensible but verbose. It breaks the one-scalar-per-leaf shape of the block |
| Open grammar | `< 5`, `>= 2`, `> 5`, `3..8` | **Reject.** None of these has a sensible "default open" story. A leading `>` is a YAML folded-block indicator, so `notebooks: >5` never reaches the plugin as text |

**Grammar:**

- A leaf is `open`, `closed`, or `<= N`, where N is an integer ≥ 0.
- Matching is trimmed and case-insensitive, and whitespace after `<=` is optional.
- `≤ N` is accepted as an alias.
- Anything else drops that entry with the existing warning.
- A rule that matches is final. A failed threshold does **not** fall through to a less
  specific rule: if `album.records: <= 12` meets 106 records, the cabinet is closed, even
  if `all.records: open` exists. That keeps "first match wins" true.

### 3.5 Per-cabinet thresholds or a per-card budget?

Thresholds are set per cabinet, but the screen cost is paid per card. Several small open
cabinets add up. The worst case in today's vault under the recommended defaults is
`love.md`: Areas 5 + Notebooks 4 = 9 rows plus 2 headers, about 290 px at ~26 px per row.
That is roughly a third of a laptop editor viewport, which is acceptable.

An alternative is a card-level budget ("open the smallest cabinets first until 10 rows").
It composes better but is **less predictable**: whether Notebooks opens would depend on how
many projects the note has. That defeats §3.2's "the number on the header explains it". I
recommend per-cabinet thresholds now. A `max_open_rows` budget can be revisited if
stacked small cabinets annoy in practice (§6).

### 3.6 The Prose cabinet

**Derived, not catalogued.** Every content cabinet today stands in for a bob-owned catalog
callout (`decisions:cabinets-absorb-catalogs-at-render-time`). Prose has no such catalog.
There are two ways to add one:

- **(a) A new `bob prose sync` writing `## Prose` / `> [!prose]`.** This is consistent with
  Notebooks and Albums, and the list would be visible in git, mobile, and to agents.
  `decisions:notebook-routes-write-notes` rejected "a Dataview-only index" for notebooks for
  exactly that visibility reason. But it needs bob-cli code and a release-train ride. It
  writes a new section into every host, which duplicates the link stub `bob prose extract`
  already leaves in the parent. It also needs a writer hook on every prose create, rename,
  and reparent. All of that to list one note in today's vault.
- **(b) Render-time from the tree-walk index. Recommended.** The `296h`/`296i` index already
  maps every area, project, notebook, and **prose** note to its resolved parent. It already
  handles cycles, sentinels, exclusions (`_templates/`, `_conflicts/`, `done/`), and live
  metadata changes. Its ring `prose||<parentPath>` is exactly "the prose children of this
  note". This mirrors `decisions:tree-notes-walk-sibling-rings`, which also rejected
  writing derived order into the vault.

Option (b) doesn't conflict with the absorb decision. That decision rejected report-JSON
bodies because "staleness hides catalogs": cached data stood in for bytes that were then
hidden. A derived cabinet **hides nothing**, so there is nothing to fail open from. Its
worst failure is a missing row for a few milliseconds while metadata settles.

The visibility cost is real but small. Each child's own `parent:` key is the single source
of truth and is visible in git. Extracted children also appear as stubs in the parent. If
prose usage grows and Bryan wants the list in Markdown, a later `[!prose]` catalog can be
added. The same provider then switches to absorbing it; the provider interface
(`applies` / `buildBody` / `onMounted` claim) already supports both modes. This is a new
pattern, so it deserves its own decision record (§7.5).

**Design details:**

- **Membership.** Notes whose species is prose (canonical `[[prose]]` or the legacy
  `[[article]]`, per `decisions:prose-notes-are-owned-prose`) and whose parent resolves to
  this note. Their **prose descendants** nest underneath, descending only through prose
  notes. This mirrors how the Areas and Notebooks catalogs nest, and it matters because
  `bob prose extract` creates prose-under-prose. *(Adjustment R6: the request said
  "children".)*
- **Order.** Ring order (folded label, then path), so the cabinet lists siblings in the
  same order `]n` walks them. Crumbs go up the tree, cabinets go down, and the rail goes
  across, all in one order.
- **Hosts.** Any property card whose note is a resolved prose parent. That's mainly area,
  project, notebook, and prose cards, but also record, ref, or day cards, because the
  template parents to the active note.
- **Rank and noun.** Insert `prose` at rank **35**, after Notebooks (30) and before Albums
  (40). That matches the tree's kind order of area, project, notebook, prose. The noun is
  **Prose**, with the header summary "1 prose note" or "3 prose notes · 2 nested",
  following the glossary and the tree footer's plural "prose notes". The config key is
  `prose`, so `cabinets.prose.prose` is legal but odd-looking (a card type and a cabinet
  share a word). The docs should show it.
- **Rows.** `[[stem|Title]] — summary`, using the prose card's title rule (`title:`, else
  the first alias, else the stem verbatim) and the optional `summary:` dek. Use the same
  row DOM as the Notebooks catalog. No Sync action and no attention chip.
- **Consequences for `_`, which must be called out.** The `_` key adapts to how many
  cabinets sit above Properties, so this cabinet changes it in two ways:
  - On a card that had **no** extra cabinets, `_` toggles the Prose cabinet instead of
    the details fold. That applies to notebook, leaf-project, and record cards.
  - On a **prose card** with prose children, `_` stops toggling Outline directly and arms
    the numbered pick instead (`1` = Outline, `2` = Prose; `__` still means Outline).

  Both follow the documented rule. They are still behavior changes.

### 3.7 What I would not do

- **Don't put the thresholds in the plugin.** Keep built-in defaults closed. Bryan chose
  that yesterday, and it is the safe fallback for mobile and for a broken config. The
  thresholds live in chezmoi, as the request asks.
- **Don't let problems open cabinets again.** `15c2410d` decided that problems show on the
  closed header. Thresholds don't change it.
- **Don't persist fold state across sessions** as part of this change (§6).

## 4. Requirement adjustments (explicit)

| # | Adjustment | Why |
| --- | --- | --- |
| R1 | "Cardinality" is the count the closed header leads with, defined per kind (§3.2). Projects count **open** projects | Predictable, visible, and it matches what the open body shows unfolded |
| R2 | Fix the Projects header so it reads "N open · M closed" before thresholds ship | The current "· M nested" counts closed projects as nested, so a threshold would compare against a wrong number |
| R3 | `<= N` means `1 ≤ count ≤ N`; unknown counts resolve closed | Avoids open cabinets that only hold a folded Closed group, and avoids guessing |
| R4 | Latch the resolved default per `(path, kind)` per session, re-resolving only on a config change | Without it, counts flip cabinets mid-read |
| R5 | One threshold form, `<= N` (alias `≤ N`), with no fall-through after a matched threshold | Simple, YAML-safe, and it keeps "first match wins" |
| R6 | The Prose cabinet also nests prose descendants, not only direct children | Extraction builds prose-under-prose. Matches the Areas/Notebooks nesting. Small, because the index already exists |
| R7 | The Prose cabinet is derived (no `[!prose]` catalog) and works on any card | Plugin-only, hides nothing, and matches the walk precedent. Can absorb a catalog later |
| R8 | v1 thresholds cover the content cabinets plus Schema and Properties. Setup accepts a threshold but always resolves closed | One bank card, async count |
| R9 | The recommended config never uses `all: {all: …}` | A blanket threshold would open Properties (5–6 keys) on most cards |

## 5. Defaults for chezmoi

**The principles behind the numbers:**

1. **Screen budget.** A laptop editor viewport is roughly 750–800 px. The card's identity
   block takes roughly 150–200 px, and a catalog row is roughly 26 px. Open cabinets should
   stay under about a third of the viewport: roughly 10 rows. Two small cabinets at ≤ 5
   each fit. Three is the rare worst case.
2. **Use the house's own constants.** Record groups already stay unfolded up to **12**
   (`docs/albums.md`). Bryan's own example is **5** for notebooks.
3. **Match the host's purpose.** On area and project notes, cabinets push down the Tasks,
   so the thresholds are small. On an album note, the record index *is* the content, so
   the threshold can be larger, capped at the group constant.
4. **Respect yesterday's explicit choices:** `album.schema: open`, everything else closed.

```yaml
# Property-card cabinets (bob-ledger-tools; "Defaults" in bob-plugins
# docs/cabinets.md). Every cabinet starts closed the first time a note shows
# in a session. Map a card type (or `all`) to cabinets and `open`, `closed`,
# or `<= N` (open iff the cabinet's header count is 1..N). The most specific
# entry wins. bob-cli ignores this block.
cabinets:
  all:
    areas: <= 5
    projects: <= 5      # open projects; the Closed fold is not counted
    notebooks: <= 5
    prose: <= 5
    albums: <= 5
  album:
    records: <= 12      # the same 12 at which record groups start folding
    schema: open
```

**What that does to today's vault** (▾ = opens by default; "rows" = rows opened, counting a
Projects cabinet's `Closed (N)` line as one row):

| Note | Card | Cabinets | Open rows |
| --- | --- | --- | --- |
| `love.md` | area | Areas 5 ▾ · Notebooks 4 ▾ | 9 (worst case) |
| `cash.md` | area | Areas 1 ▾ · Notebooks 3 ▾ · Albums 1 ▾ | 5 |
| `inbox.md` | area | Areas 4 ▾ · Notebooks 1 ▾ | 5 |
| `dev.md` | area | Projects 3 ▾ · **Notebooks 18 ▸** · Albums 1 ▾ | 4 |
| `gtd.md` | area | **Areas 6 ▸** · Projects 1 ▾ · Notebooks 2 ▾ | 3 |
| `bob.md` | project | Projects 4 open / 4 closed ▾ | 5 |
| `sase.md` | project | **Projects 23 open / 38 closed ▸** · Notebooks 1 ▾ | 1 |
| `sase_blog.md` | project | Projects 2/1 ▾ · **Prose 1 ▾** · Albums 1 ▾ | 5 |
| 9 hosts such as `sase_clean.md` | project (8), area (1) | Projects 0 open / 1 closed ▸ | 0 |
| `movies.md` | album | Records 12 ▾ · Schema ▾ | 12 + schema |
| `podcasts`, `tv`, `subscriptions`, `sase_blog_zettel`, `eat` | album | Records 15–106 ▸ · Schema ▾ | schema |
| `body`, `fun`, `kelly`, `job`, `abby`, … | area | 1–3 small cabinets ▾ | 1–3 |

Two edge calls deserve Bryan's eye:

- **`gtd.md` Areas = 6** (2 direct + 4 nested inbox children) stays closed at `<= 5`.
  `<= 6` would open it. I would keep 5: it is Bryan's number, and the nested inbox rows are
  the least-visited ones.
- **Records ≤ 12 vs ≤ 30.** `<= 30` would open five of six albums, at up to about 30 rows.
  That's defensible because nothing sits below Records on an album note, but it contradicts
  yesterday's close of Records. 12 is the vault's own "fits unfolded" constant.

## 6. Alternatives considered

| Alternative | Why not (now) |
| --- | --- |
| Per-card row budget (`cabinets.max_open_rows: 10`) | It composes, but the outcome depends on sibling cabinets, so the header no longer explains it. Revisit if stacked cabinets annoy (§3.5) |
| Persisting fold state across sessions (device-local) | The prior cabinet research deferred it (A12). Thresholds remove most of the re-open pain without new state. Still reopenable |
| Height-based ("open if it fits in 200 px") | Not visible, depends on width, and differs per machine |
| "Peek" headers that list names (`Albums · Movies, TV`) | A nice complement for 1–3 items, but it doesn't remove the click to navigate. A follow-up idea |
| A bob-owned `[!prose]` catalog | Release train, write churn, and it duplicates the extract stubs, all for one note (§3.6). Remains the upgrade path |
| Built-in plugin thresholds | It would silently reverse yesterday's "closed unless configured". Config keeps it Bryan's choice |
| Integer or mapping grammar | §3.4 |

## 7. Recommended solution

### 7.1 The default-resolution spec

For a cabinet `(path, kind)` on card type `T`, in order:

1. **Explicit session choice.** If the user toggled it this session, that state wins.
2. **Latch.** If there is a latch with a matching config fingerprint, reuse its `open`.
3. **Rule.** Take the first match of (T, kind), (T, `all`), (`all`, kind), (`all`, `all`):
   - no rule: closed, and latch;
   - `open` or `closed`: that value, and latch;
   - `<= N`, count known: open iff `1 ≤ count ≤ N`, and latch;
   - `<= N`, count unknown: closed, **no latch**.

Problems never open a cabinet (unchanged). Painting, toggling, and latching never write the
vault or spawn bob (unchanged).

### 7.2 Code map (bob-plugins, `plugins/bob-ledger-tools/src/`)

| Fragment | Change |
| --- | --- |
| `240wn-plugin-cabinet-defaults.js` | Parse `<= N` / `≤ N` into `{max: N}`. Rules store `{open}` or `{max}`. `propertyCardCabinetConfiguredOpen(species, kind, {count})` evaluates thresholds. Return the loader's cache key as `fingerprint`. Delete the dead `void normalized` branch in `…NormalizeType` |
| `240wa-plugin-cabinet-model.js` | Add `prose: {noun: "Prose", role: "content", rank: 35}`. Move the latch into `propertyCardCabinetDefaultOpen(kind, {species, path, count})` so every resolver gets it. Drop the now-dead `defaultOpen` fields |
| `240wb-plugin-cabinet-state.js` | Thread `count` and `path` through `propertyCardCabinetIsOpen`. Carry latches on rename, prune them on delete, clear them on release and in the test reset |
| `240wl-plugin-cabinet-stack.js` | Pass `count: applied.count` at both `IsOpen` sites |
| `241al-plugin-cabinet-host-catalogs.js` | `applies()` returns `count` per §3.2. Parse `- **Closed**` children as closed, and lead the Projects summary with "N open · M closed" (R2) |
| `241tb-plugin-cabinet-records.js` | `applies()` returns `count` from the stored region's record links |
| `249n-…prose-note-card-host.js`, `241v-…album-header.js`, `248c-…bank-setup-hosts.js`, `240p-…foot-state.js` | Pass `path` and the kind's count: Outline headings, Schema fields, Setup none, Properties keys |
| **New** `241am-plugin-cabinet-prose-children.js` | The Prose provider (§7.3) |
| `296i-plugin-nav-groups-tree-index.js` | Add a small accessor `navGroupsTreeChildren(kind, parentPath)` over the rings, plus a non-building freshness check for `applies()` |
| `374k-exports-cabinets.js` | Export the new pieces for tests |

Keep every hand-edited fragment at or under 1,000 lines (`241al` is at 690). Run
`npm run build`, `npm test`, `npm run docs:check`, then `bob plugins sync` under its refusal
protocol.

### 7.3 The Prose provider

```js
// applies: synchronous, local only; null hides the cabinet
applies({ path }) {
  if (!plugin.navGroupsTreeTablesFresh?.()) { plugin.navGroupsTreeScheduleWarm?.(); return null; }
  const rows = proseChildrenRows(plugin, path);      // children, then prose descendants, ring order
  if (!rows.length) return null;
  const nested = rows.filter((r) => r.depth > 0).length;
  const n = rows.length;
  return { count: n, summary: `${n} prose note${n === 1 ? "" : "s"}${nested ? ` · ${nested} nested` : ""}` };
}
paintKey: (path) => `${treeGeneration}:${path}`;
buildBody: render catalog-style rows (link + summary dek), nested by depth;
onMounted: return nothing   // no claim: nothing is hidden
```

When the tree index's change listener fires, call `plugin.scheduleHomeCardRefresh()`, so a
prose note created or reparented elsewhere shows up without reopening the host. Build it as
a generic "derived child cabinet" parameterized by child species. That makes a future Refs
cabinet a small addition (§2).

### 7.4 chezmoi

Replace the block at `home/dot_config/bob/config.yml:237–244` with the YAML in §5, then run
`chezmoi apply` on athena, apollo, and the Mac. Ship the plugin first: an older plugin
treats `<= 5` as an invalid entry, drops it with one warning, and falls back to closed. The
order is therefore safe either way.

### 7.5 Docs and memory

- **bob-plugins docs.**
  - `docs/cabinets.md`: add the Prose row to the kinds table; extend "Configuring defaults"
    with the grammar, the per-kind count table, the latch, and the `all.all` warning.
  - `docs/area-and-project-cards.md`, `docs/notebook-card.md`, `docs/prose-card.md`: the
    Prose cabinet and the `_` changes.
  - `docs/bob-ledger-tools.md`.
- **bob-cli docs.** `docs/reference/configuration.md`, in the `cabinets` table, widens the
  value type to "`open`, `closed`, or `<= N`". This is a docs-only change; no versions or
  CHANGELOG.
- **Memory**, via `/sase_memory_write` at go-live:
  - `glossary:cabinet`: thresholds, Prose kind, and latch.
  - `glossary:area-card` and `glossary:project-card`: their text "each starting closed" is
    now stale.
  - `glossary:prose-card` and `glossary:notebook-card`: the `_` behavior.
  - A **new decision record** covering cardinality defaults with a latch, and derived
    cabinets that hide nothing. `decisions:cabinets-absorb-catalogs-at-render-time` stays
    untouched; the new record links to it.

### 7.6 Tests and acceptance

- **Unit tests in `test-ledger-tools-cabinet-defaults.cjs`:**
  - grammar: valid forms, `<5` / `>5` / `<=-1` / `<=x` warned;
  - precedence with no fall-through;
  - unknown count resolves closed and does not latch;
  - a count change leaves the latch alone, while a config stat change re-resolves;
  - an explicit choice beats the latch;
  - latches carried on rename and pruned on delete.
- **Unit tests in `test-ledger-tools-cabinet-host-catalogs.cjs`:** open/closed project
  counts and the corrected Projects header, using a `bob.md`-shaped fixture.
- **A new prose-provider test:** nesting, ring order, cycle safety, legacy `[[article]]`,
  and absence while the index is not fresh.
- **Card-floor invariant:** the Prose cabinet stays above the rail.
- **Perf:** run `test-ledger-tools-cabinets-perf.cjs`. Open-by-default bodies now build on
  first paint.
- **Real-Obsidian acceptance with the cabinets runner.** Screenshots of:
  - `love.md` (two open);
  - `dev.md` (Notebooks 18 closed);
  - `sase.md` (Projects closed with the corrected header);
  - `sase_blog.md` (Prose open);
  - `movies.md` and `podcasts.md` (the Records threshold);
  - `sase_blog_contents.md` (the `_` pick, if it gains a child).

  Coordinate with `bob-cli-rq`, which touches the same defaults tests.

### 7.7 Phasing

This is one small bob-plugins epic:

1. Counts, plus the Projects header fix.
2. Threshold grammar, plus the latch.
3. The Prose provider.
4. Docs, memory, and acceptance; then the chezmoi edit.

Phases 1–2 alone deliver Bryan's notebooks example. Phase 3 is independent once phase 2's
kind table exists.

## 8. Questions for Bryan

1. **Records:** `<= 12` (recommended) or `<= 30`? And was closing Records yesterday a
   deliberate choice? I couldn't read the `athena.1hk` prompt.
2. **Schema** stays `open`. Once Records can open above it, do you still want Schema's body
   below the records list, or should it be `closed`?
3. **Prose nesting** (R6): show prose descendants nested, or direct children only?
4. **`gtd.md` Areas** at 6 rows: is closed right, or should Areas use `<= 6`?
