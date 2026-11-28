# Cabinet open thresholds by cardinality, plus a child-Prose cabinet

> **Research query:** Is it a good idea to extend Bob's existing cabinet configuration so
> each cabinet's default expansion depends on its cardinality (for example, Notebooks
> expanded by default iff it holds ≤5 notebooks), with reasonable defaults in Bryan's
> chezmoi repo and a new cabinet for prose notes that are children of the current file —
> and what is the best way to implement it? Critique the plan, call out any justified
> requirement adjustments, and end with a recommended solution.

![Infographic summarizing the cabinet cardinality-threshold design, its recommended chezmoi defaults, and the derived child-Prose cabinet](cabinet_thresholds_and_prose_children_infographic.png)

## Bottom line

**Build it — all five researchers independently said yes, and the code agrees.** The
`cabinets:` block that shipped in bob-plugins `15c2410d` ("cabinets start closed,
configurable per card type") already decides first-load open/closed from
`~/.config/bob/config.yml`; a count predicate is the one missing operator. The vault is
[sharply bimodal](#vault-evidence) (most hosts hold 1–5 children; the hubs hold 18–106),
so a single threshold of 5 cleanly separates "small list worth showing" from "wall worth
folding". This is a **bob-plugins + chezmoi change with a docs-only bob-cli edit**: no
Rust, no release train (`decisions:bob-cli-releases-ride-a-daily-train`), no Mac Capture
impact (`decisions:mac-capture-is-a-thin-client`).

The child-Prose cabinet is also right, with one decisive adjustment every researcher
converged on: build it as a **[derived, render-time cabinet](#the-child-prose-cabinet)
over the existing navGroupsTree index — not a stored `## Prose` / `[!prose]` catalog**. A
stored catalog would violate `decisions:prose-notes-are-owned-prose` on prose parents,
duplicate the stubs `bob prose extract` already leaves, and need a new writer/sync surface
to list the one real prose note in today's vault.

Three pre-existing bugs sit directly on the count path and must be fixed first ([the
pre-existing bugs](#pre-existing-bugs-on-the-count-path)); the lead verified each in
source.

## What exists today

Verified in source:

- **Loader** (`240wn-plugin-cabinet-defaults.js`): reads `cabinets:` from Bob's
  `config.yml` (XDG-aware, stat-keyed cache). Values are `open`/`closed` only; rules
  normalize to booleans. Precedence, first match wins: `(type, cabinet)` → `(type, all)`
  → `(all, cabinet)` → `(all, all)` → built-in closed. Bad entries drop individually
  with one warning per config fingerprint; mobile/missing/parse-error fall back to
  closed. bob-cli ignores the block.
- **State** (`240wb-plugin-cabinet-state.js`): the content-cabinet session map stores
  only explicit toggles; an untouched cabinet re-evaluates the configured default on
  every paint ("a config edit reaches a cabinet with no session choice on its next
  paint"). Rename carries state, delete prunes it, plugin release clears it.
- **Kinds and stack** (`240wa`): areas 10 → projects 20 → notebooks 30 → albums 40 →
  records 50 → outline 60 → schema 70 → setup 80 → properties 100. `_` numbering counts
  **upward from the bottom extra** (`propertyCardCabinetNumbering`), so a kind inserted
  above Outline leaves `__` = Outline on prose cards. Schema/Setup/Outline are delegated
  folds (`PROPERTY_CARD_CABINET_FOLD_KINDS = { album: "schema", bank: "setup", prose:
  "outline" }`) with their own state owners (`241v`, `248c`, `249n`); Properties has its
  own foot map (`240p`).
- **Counts already exist before the open decision.** In
  `propertyCardCabinetBuildProviderPanel` (`240wl`), the provider's `applied` object —
  which carries `reportCount`, `sourceCount`, `tally`, `rows` — is computed **before**
  `propertyCardCabinetIsOpen(path, kind, { problems, species })` is called. Threading a
  count into the default decision is a one-argument change at two call sites, plus the
  fold owners if they ever need it.
- **Which count wins today**: `propertyCardCabinetHostApply` (`241al`) prefers the
  stored-region byte count whenever it is > 0, falling back to the report tally. The
  stored counter (`propertyCardCabinetHostSourceCounts`) naively counts every
  `[[…]]` bullet and classifies only by indentation — the root of two bugs in [the
  pre-existing bugs](#pre-existing-bugs-on-the-count-path).
- **Tree index** (`296h`/`296i`): `navGroupsTreeRingKey(kind, lane, parentPath)` rings
  already hold every note's sorted direct children per kind, including `prose` (legacy
  `[[article]]` classified, `done/`/`_templates/` excluded, cycles rejected), with
  `navGroupsTreeTablesFresh()`, `navGroupsTreeScheduleWarm()`, and
  `navGroupsTreeOnChange(listener)` as the exact freshness/invalidation surface a
  passive provider needs. Nothing is written to the vault
  (`decisions:tree-notes-walk-sibling-rings`).
- **Foot context threading**: area/project (`249e`) **and prose** (`249o`) card feet
  pass the full `{ plugin, view, component, source, frontmatter, repaint }` context the
  provider stack needs; notebook (`249j`), ref (`249t`), and intention (`296da`) feet
  pass only `{ species }`. So a new content provider mounts on area/project/prose cards
  for free; mounting on every species needs a threading cleanup first.
- **Chezmoi today** (`home/dot_config/bob/config.yml` ~line 237):
  `cabinets: { album: { schema: open } }` — set deliberately one day after `15c2410d`
  closed everything.

Governing decisions (roster read; all five reports cite consistently):
`decisions:cabinets-absorb-catalogs-at-render-time` (stored callouts stay byte-for-byte
bob's; nothing hides without a working cabinet — a derived cabinet that hides nothing is
compatible), `decisions:prose-notes-are-owned-prose`,
`decisions:tree-notes-walk-sibling-rings`, `decisions:notebook-routes-write-notes`,
`decisions:bob-cli-releases-ride-a-daily-train`.

## Vault evidence

Measured 2026-11-28, read-only. Three researchers measured independently (CLI reports,
frontmatter scans, Dataview); numbers agree.

| Cabinet | Hosts with a cabinet | Distribution | What `≤ 5` does |
| --- | ---: | --- | --- |
| Notebooks | 13–14 | 1–4 everywhere except `dev.md` = 18 (9 direct + 9 nested) | Opens every host except `dev` |
| Areas | 5 | 1, 4, 5, 6 (`gtd`: 2 direct + 4 nested), 18 (`area.md`, no card) | Opens 3; `gtd` and the root tree stay closed |
| Projects | 21–23 | 1–4 open on most; `bob.md` 4 open + 4 closed; `sase.md` 23 open + 38 closed; **9 hosts have 0 open / 1 closed** | Opens the small hosts; both hubs stay closed |
| Albums | 5–6 | 1–2 each | Opens all |
| Records | 6 albums | 12, 15, 23, 28, 30, 106 | All stay closed (smallest is 12) |
| Prose children | 1 | `sase_blog` → `sase_blog_contents` (the vault's only real prose note) | Opens it |
| Outline | 1 | 14 sections | Stays closed |
| Properties | 167 cards | 3–23 keys; most cards 5–6 | n/a — never threshold (would open most cards) |

The split is bimodal with a wide gap: nothing sits between 6 and 8, and the hubs start
at 18. Any threshold in 4–7 produces nearly the same outcome, so **5 — Bryan's own
example, the `plan.max_ready_per_note` default, and the conservative end of Miller's
7±2 — is the right house number.** The worst case under the recommended defaults is
`love.md` (Areas 5 + Notebooks 4 = 9 rows + 2 headers ≈ 290 px), roughly a third of a
laptop viewport: acceptable, and the reason not to add a cross-cabinet row budget yet.

## Threshold design

### Grammar

One mapping form, `{ open_up_to: N }`:

```yaml
cabinets:
  all:
    notebooks: { open_up_to: 5 }   # open iff 1 ≤ header count ≤ 5
  album:
    schema: open                   # scalars keep their exact meaning
```

- A value is `open`, `closed`, or a mapping with exactly one key, `open_up_to`, a
  nonnegative integer. Anything else (floats, negatives, strings like `"5"` beyond
  trivial coercion, unknown keys, operator strings) drops that one entry with the
  existing per-entry warning.
- **Why a mapping and not `<= 5` strings** (cld, grk preferred strings): an unquoted
  `> 5` or `>= 5` is a YAML folded-block indicator and a **fatal parse error for the
  whole `config.yml`** — which bob-cli also reads for `plan:` and everything else, so a
  one-character config typo would break capture and plan, not just cabinets. `<=` alone
  is YAML-safe, but the grammar then invites the unsafe variants. A mapping has no
  quoting trap, matches the config's existing mapping style, and extends cleanly if a
  qualifier is ever needed. `open_up_to` over gem's `max` because `max: 5` can be
  misread as a display cap ("show at most 5 rows"); `open_up_to: 5` can only mean the
  default-open rule. (If Bryan prefers `max:` for brevity, nothing else changes.)
- **No `min`, no ranges, no operators, no bare integers.** Nobody has a use for "open
  iff ≥ N"; a bare `5` is ambiguous; speculative generality costs validation, docs, and
  precedence questions now.
- **Semantics**: open iff the count is known and `1 ≤ count ≤ N`. Zero or empty never
  opens (empty catalogs mount no cabinet anyway; a 0-open Projects host would show pure
  noise). Unknown count resolves closed **without latching** ([when the rule is
  evaluated](#when-the-rule-is-evaluated)). `open_up_to: 0` means "never auto-open".
- **A matched rule is final — no fall-through.** If `album.records: { open_up_to: 12 }`
  matches and 106 records fail the test, the cabinet is closed even when
  `all.records: open` exists. Precedence picks the winning rule *before* evaluating it;
  anything else breaks "most specific wins".
- Problems never open a cabinet, session toggles always win, mobile and broken configs
  stay closed — all unchanged.

### When the rule is evaluated

Today the default is re-read on every paint. That is harmless while defaults are
constants; with counts it becomes the design's main hazard: a capture adds the sixth
notebook, `bob notebooks sync` rewrites the callout, the repaint **slams the open
cabinet shut under the cursor**. (Or a late report tally arrival pops one open
mid-read.) The card family has consistently paid to avoid exactly this class of layout
shift — problems surface on closed headers rather than opening bodies; report data
patches rows rather than adding lines. [The sixth-notebook stability
diagram](#figure-session-stability) contrasts the two paths: re-evaluating every paint
would slam the cabinet shut, while the proposed latch keeps it open this session.

<div id="figure-session-stability">

```mermaid
---
title: "What if a sixth notebook arrives mid-read?"
accDescr: "Comparison of the rejected count-rule extension without a latch and the proposed session latch. The latter keeps an open cabinet stable until the next session."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 28
    wrappingWidth: 210
---
flowchart TB
  subgraph NO_LATCH["Count rule without latch (rejected)"]
    direction TB
    A["`**Five notebooks**<br/>Starts open`"]
    B["`**Six notebooks**<br/>Would snap closed`"]
    A -.->|"capture and repaint"| B
  end
  subgraph LATCH["Proposed session latch"]
    direction TB
    C["`**Five notebooks**<br/>Starts open`"]
    D["`**Six notebooks**<br/>Stays open`"]
    E["`**Six notebooks**<br/>Starts closed`"]
    C -.->|"capture and repaint"| D
    D -.->|"next session"| E
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,C focus
  class B risk
  class D,E outcome
  class C,D,E proposed
  style NO_LATCH fill:none,stroke:#C0392B
  style LATCH fill:none,stroke:#2E7D4F
```

_With open_up_to: 5 and unchanged config, the proposed automatic default survives a sixth notebook; the next session starts closed._

</div>

**Latch the resolved automatic default per `(path, kind)` per session, tagged with the
config fingerprint, separate from the manual-choice map:**

1. An explicit session toggle wins over everything (unchanged).
2. Otherwise, if a latch exists with a matching config fingerprint, reuse it — a count
   crossing the threshold later does **not** refold a cabinet this session.
3. Otherwise resolve the winning rule: scalars latch their value; a threshold with a
   known count latches `1 ≤ count ≤ N`; a threshold with an **unknown count resolves
   closed and does not latch**, so the first warm paint can still resolve it once.
4. A config stat-key change invalidates latches, preserving the documented promise that
   a config edit reaches an untouched cabinet on its next paint.
5. Latches follow the existing lifecycle: carried on rename, pruned on delete, cleared
   on plugin release. Next session, `love.md` with six notebooks simply starts closed —
   predictable.
6. The latch must never seed the manual map (that would make config edits look broken),
   and counts belong in provider paint keys, not the latch key.

This is the one place the consolidation **overrides a 3–2 researcher majority** (grk,
mus, gem preferred re-evaluating every paint for simplicity, reading the mid-session
snap-shut as "correct progressive disclosure"). The lead sides with cdx and cld: an
unprompted collapse while the user is reading is never worth the simplicity, and the
fingerprint-keyed latch keeps every existing config-edit guarantee. It also reinterprets
the request's "iff": the condition governs **default initialization**, not an invariant
enforced against the user's hands or live data.

### What cardinality counts per cabinet

Shared principle (all five reports): **the threshold compares the count the closed
header leads with**, so the header always explains the state. Per kind:

| Cabinet | Count | Source (synchronous at paint) |
| --- | --- | --- |
| Areas | rows listed, direct + nested | stored `[!areas]` bytes, else report rows |
| Projects | **open projects only** (see below) | stored bytes with Closed-section tracking, else report partition |
| Notebooks | notebook rows, direct + nested, **excluding 🧩 owner-group header bullets** | stored bytes (fixed counter), else report catalog |
| Albums | album rows, excluding 🧩 group bullets | stored bytes (fixed counter), else report catalog |
| Records | records in the stored index across all groups | stored `[!records]` rows / report total |
| Prose (new) | direct child prose notes | `navGroupsTree` ring length |
| Outline / Schema / Properties | countable (sections / fields / keys) but **not thresholded in v1** — a conditional value resolves closed (count passed as `null`) | — |
| Setup | non-countable (1 account + 25 categories + 10 rules is not one number) | always `null` |

**Projects count open projects, not total.** The lead verified that the rendered
Projects body **folds its Closed group** behind one `Closed · N` toggle
(`projectsCardIsClosedFolded`, "the Closed group defaults folded"), so gem's
total-count rationale ("closed projects render uncollapsed") rests on a wrong premise.
The open count is what predicts visible rows when the cabinet opens, and it makes the
nine 0-open/1-closed hosts correctly stay closed instead of opening onto a lone folded
line. Prerequisite: the header must lead with that number (bug 2 in [the pre-existing
bugs](#pre-existing-bugs-on-the-count-path)) — today it says "8 projects · 4 nested".
The report tally already computes `"N open · M blocked · K closed"`
(`projectsCardTally`); the header fix reuses it.

Counts must come from one snapshot alongside the body they describe; never parse a
localized summary string, never inspect DOM children, never mix report and stored
sources within one paint, and never spawn `bob` or build a provider body just to decide
the default (bodies stay lazy; `applied` already has the numbers).

### Scope of conditional rules in v1

Thresholds are **evaluated for the collection cabinets** — areas, projects, notebooks,
albums, records, prose — where the count flows through the provider's `applied` object.
The grammar is *accepted* uniformly (a `{ open_up_to: N }` on outline/schema/setup/
properties validates), but those kinds pass `count: null` in v1 and therefore resolve
closed, documented explicitly. This avoids plumbing counts through four separate fold
owners (`241v`, `248c`, `249n`, `240p`) and fixing their first-press toggle wiring (bug 4
in [the pre-existing bugs](#pre-existing-bugs-on-the-count-path)) before the feature
pays for itself — none of the recommended defaults threshold those kinds anyway. Phase
the fold-owner plumbing in later only if Bryan wants, e.g., a section-count rule for
Outline.

## Pre-existing bugs on the count path

Fix these first; each is lead-verified.

1. **🧩 owner-group bullets inflate notebook/album counts** —
   `propertyCardCabinetHostSourceCounts` (`241al:38`) counts every `[[…]]` bullet;
   descendant-owner group lines (`- 🧩 [[proj]]`) written by `bob notebooks sync` /
   `bob albums sync` count as items. Five notebooks under a project group can read as
   six. Fix: skip `🧩` bullets, mirroring the painters (`241ad:305`, `241p:154`).
2. **Closed projects mislabeled "nested"** — the same counter classifies the indented
   `- **Closed**` children as `nested`, so `bob.md` shows "8 projects · 4 nested" and
   `sase.md` "61 projects · 38 nested" (cld reproduced against the real notes). Fix:
   track the Closed section for `projects`, lead the summary with the open count.
3. **Outline keyboard toggle is dead through the semantic router** —
   `propertyCardCabinetToggle` (`240we:28`) requires a registered provider for
   `role: "content"` kinds, but `outline` is content-role with **no provider** (only
   host catalogs and records register providers; outline is a delegated fold reached
   via `data-card-fold="prose"`), so `propertyCardCabinetToggle(view, "outline")`
   returns `false`. The fold-registration branch is gated on `role === "config"` and
   never fires for outline. Must be fixed before the Prose cabinet lands on prose
   cards, where `_` arms a numbered pick that includes Outline. Also keep the new
   cabinet kind `prose` distinct from the fold key `prose` (species-keyed) — the
   attributes differ (`data-cabinet-kind` vs `data-card-fold`), but any code treating
   the two vocabularies interchangeably will cross wires on a prose card.
4. **First-press toggle no-op on threshold-opened fold-owned cabinets** (gem) — fold
   owners call their `IsOpen` without a count, so a cabinet opened by a rule they can't
   re-evaluate flips state without moving the DOM on the first `-`/`_` press. Only
   reachable once counts are plumbed to fold owners; blocking for that phase, not v1.

[The Outline router diagram](#figure-outline-router) traces bug 3's dead end: Outline is
content-role with no provider, so the semantic router returns false while the
delegated-fold branch only serves config-role kinds.

<div id="figure-outline-router">

```mermaid
---
title: "Why does Outline's semantic toggle fail today?"
accDescr: "Outline has a content role and a delegated fold. The semantic router requires a provider for content kinds, but Outline has none. The delegated-fold branch is gated on config role."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 24
    wrappingWidth: 230
---
flowchart TD
  OUTLINE["`**Outline toggle**<br/>Content role, delegated fold`"]
  ROLE{{"`**Cabinet role?**`"}}
  PROVIDER["`**Content branch**<br/>Registered provider required`"]
  DELEGATED["`**Delegated-fold branch**<br/>Not reached by Outline`"]
  FAIL["`**Returns false**<br/>Outline does not toggle`"]
  OUTLINE -->|"semantic routing"| ROLE
  ROLE -->|"Content: Outline"| PROVIDER
  ROLE -->|"Config kinds only"| DELEGATED
  PROVIDER -->|"Outline has no provider"| FAIL
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class OUTLINE,PROVIDER,DELEGATED focus
  class ROLE decision
  class FAIL risk
```

_Outline has a delegated fold but a content role; the semantic router demands a provider it does not have._

</div>

Coordination: open bead **bob-cli-rq** (cabinets-chrome "album Schema closed when
healthy" test failing on bob-plugins master since `15c2410d`, linked to cabinets epic
bob-cli-qq) touches the same suites this work must extend; land order should account
for it. Beads bob-cli-rj (bare "Records · Records" head) and bob-cli-ri (catalog
services spawn `bob … list` per file-open) are adjacent but non-blocking.

## The child-Prose cabinet

**Derived, not stored — unanimous.** Membership paints at render time from the
navGroupsTree rings; no `## Prose`/`[!prose]` catalog, no `bob prose sync`, no Sync
action, no absorption claim, nothing hidden (so
`decisions:cabinets-absorb-catalogs-at-render-time` has nothing to fail open from), and
never any machine-owned bytes inside owned prose. Each child's `parent:` key remains
the single stored source of truth, visible in git; extracted children also keep their
authored stub in the parent, which the cabinet must never hide (the inline operation
depends on it). If prose usage grows and Bryan wants the list in Markdown/mobile, a
stored catalog on area/project hosts is a separate, reversible follow-up decision; the
provider interface supports absorbing one later without changing config keys or UI.

Design points:

- **Membership**: notes whose species is prose (canonical `[[prose]]` or legacy
  `[[article]]`) and whose single resolved `parent:` points to the current file —
  **direct children only** (4-of-5 majority; the request says "children"; grandchildren
  appear on their own parent). Reuse the index's existing parent resolution, exclusions,
  and cycle rejection; do not build a second, looser resolver. An optional quiet
  `· K prose` badge on a child row can mark nested families later.
- **Hosts (v1)**: area, project, and prose cards — the `bob prose extract` host set,
  whose feet already thread full provider context (verified). The `new_prose` template
  parents to *whatever note is active*, so a prose child of, say, a ref or day note
  won't surface in v1; extending to all card species is a clean follow-up riding the
  foot-threading cleanup gem mapped (`249j`, `249t`, `296da`, `242kc`). Called out as a
  deliberate narrowing.
- **Kind `prose`, noun "Prose", rank 45** (after Albums 40, before Records 50/Outline
  60). Child-note directories group together on area/project cards, and on a prose card
  the extras become Prose → Outline → Properties, which keeps `__` (= number 1, counted
  up from the bottom) on Outline — muscle memory intact. mus's rank 65 (below Outline)
  would flip that and is rejected; cld's rank 35 (tree kind order) is harmless if
  preferred. `cabinets.prose.prose` reads oddly (card type and cabinet share the word);
  document it. Optionally accept cabinet-key alias `articles`.
- **Provider shape**: synchronous cache-only `applies` — if
  `navGroupsTreeTablesFresh()` is false, call `navGroupsTreeScheduleWarm()` and return
  `null` (cabinet absent while cold; no false flash, nothing latched); else read the
  ring, return `null` when empty, else `{ count, summary }` ("1 prose note" / "3 prose
  notes"). Lazy `buildBody` renders rows with the prose card's label rule (`title:` →
  first alias → stem) plus an optional one-line `summary:` dek from metadataCache —
  plain text nodes, hover-preview links, Mod-click; no chips that would require
  computing anything per paint. Subscribe once to `navGroupsTreeOnChange` and refresh
  only mounted cards whose child digest changed, so creates/renames/reparents elsewhere
  update both former and new parent cards. Count and body come from one snapshot;
  stale async builds must not attach after a note switch.
- **`_` consequences to call out** (cld): on notebook/leaf-project/record cards that
  previously had no extras, `_` now toggles Prose when children exist; on a prose card
  with children, `_` arms the numbered pick instead of toggling Outline directly (`__`
  still Outline). Documented behavior changes, not regressions — but they require bug 3
  in [the pre-existing bugs](#pre-existing-bugs-on-the-count-path) fixed.
- **Keep both Prose and Outline on prose cards**: Outline lists this document's
  sections (including extract stubs); Prose lists the child files. Different jobs; no
  v1 trimming.

[The Prose readiness diagram](#figure-prose-readiness) follows the proposed provider's
branches: no cabinet while the index is cold or the ring empty, then one direct-child
snapshot for header and lazy body.

<div id="figure-prose-readiness">

```mermaid
---
title: "When does the proposed Prose cabinet appear?"
accDescr: "A cold index schedules warming without a cabinet. A fresh empty ring also yields no cabinet. A nonempty direct-child snapshot supplies the header and, lazily, the body."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  FRESH{{"`**Tree index fresh?**`"}}
  WARM["`**Schedule warming**<br/>Cabinet absent`"]
  CHILDREN{{"`**Prose children present?**`"}}
  EMPTY["`**Empty ring**<br/>Cabinet absent`"]
  HEADER["`**Child snapshot**<br/>Header count and summary`"]
  BODY["`**Lazy body**<br/>Same snapshot's rows`"]
  FRESH -.->|"No"| WARM
  FRESH -.->|"Yes: read direct-child ring"| CHILDREN
  CHILDREN -.->|"No"| EMPTY
  CHILDREN -.->|"Yes"| HEADER
  HEADER -.->|"when body is opened"| BODY
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class FRESH,CHILDREN decision
  class WARM,EMPTY focus
  class HEADER,BODY outcome
  class FRESH,CHILDREN,WARM,EMPTY,HEADER,BODY proposed
```

_A cold or empty index yields no Prose cabinet; a nonempty direct-child snapshot supplies its header and lazy body._

</div>

## Recommended chezmoi defaults

```yaml
# Property-card cabinets (bob-ledger-tools; "Defaults" in bob-plugins
# docs/cabinets.md). Cabinets start closed; a manual toggle always wins for
# the session. `{ open_up_to: N }` opens a cabinet's first paint iff its
# header count is 1..N; unknown counts stay closed; the most specific entry
# wins and a matched rule is final. bob-cli ignores this block.
cabinets:
  all:
    areas: { open_up_to: 5 }
    projects: { open_up_to: 5 }    # counts open projects; Closed fold excluded
    notebooks: { open_up_to: 5 }
    albums: { open_up_to: 5 }
    prose: { open_up_to: 5 }
    records: { open_up_to: 5 }     # opens nothing today (min album = 12); future tiny albums open
  album:
    schema: open                   # Bryan's existing choice, unchanged
```

- **One number, 5, everywhere.** The vault's gap (nothing between 6 and 18 on the
  cabinets that matter) means per-kind tuning (mus proposed areas/projects 3, records
  10, outline 8) buys nothing observable today and costs explainability. Start uniform;
  tune individual kinds only when a real card annoys.
- **Never `all: { all: … }`** — a blanket threshold would pry open Properties (5–6 keys
  on most cards, pure duplication of the card face) and short Outlines. Omitting
  outline/setup/properties keeps them closed; explicit `closed` lines are optional
  self-documentation.
- **Records at 5 is the cautious call**: it changes nothing today and quietly helps
  brand-new small albums. The live alternative is cld's `{ open_up_to: 12 }` (the exact
  constant at which record groups start folding), which would open `movies.md` (12) —
  ask Bryan ([open questions](#open-questions-for-bryan)). Do not raise further:
  23–106-record walls are what cabinets were built to fold, and Bryan explicitly closed
  Records the day before this request.
- **Keep built-in plugin defaults closed.** The thresholds are Bryan's policy and live
  in chezmoi; other hosts and mobile keep yesterday's closed-unless-configured
  behavior.
- **Deploy order**: plugin first, then config — though either order is safe, because an
  old plugin drops the unknown mapping value per entry with one warning and keeps
  `album.schema: open` working.

Simulated effect on today's vault: `love.md` opens Areas 5 + Notebooks 4 (worst case, 9
rows); `cash` 5 rows across three cabinets; `dev` opens Projects 3 + Albums 1 while its
18 notebooks stay folded; `sase.md` opens only its 1 notebook (61 projects folded);
`bob.md` opens Projects (4 open + the Closed fold) under open-count semantics;
`sase_blog.md` opens Projects 2/1 ▾ · Albums 1 ▾ · **Prose 1 ▾** — the manuscript
becomes one glance instead of a buried `Draft:` line; every album keeps Schema open and
Records folded; the nine 0-open project hosts stay quiet.

## Implementation plan

One small bob-plugins epic, four phases; chezmoi lands last; bob-cli is docs-only.

1. **Counts + counting fixes** — `241al`: skip 🧩 bullets, track the Closed section,
   lead the Projects summary with the open count, return `count` on `applied`;
   `241tb`: extract a numeric records count. Unit tests on `bob.md`/`dev.md`-shaped
   fixtures (member vs group rows, open vs closed partitions).
2. **Grammar + latch** — `240wn`: parse `{ open_up_to: N }` into tagged rule
   descriptors (`fixed(open|closed)` / `upTo(N)`), evaluate the winning rule after
   precedence selection, expose the config fingerprint; `240wa`/`240wb`: thread
   `count` and `path` through `propertyCardCabinetDefaultOpen` /
   `propertyCardCabinetIsOpen`; add the latch map with rename/delete/release lifecycle;
   `240wl`: pass `count: applied.count` at both `IsOpen` sites. Tests: inclusive
   boundaries 0/1/N/N+1, unknown→known without latch, invalid values warn per entry,
   every precedence rung, matched-threshold-never-falls-through, manual choice beats
   latch beats rule, config stat change re-resolves, count change alone does not.
3. **Prose provider** — fix bug 3 from [the pre-existing
   bugs](#pre-existing-bugs-on-the-count-path) first (`240we` fold routing); add kind
   `prose` (rank 45) in `240wa`; new provider fragment over a small read-only
   `navGroupsTree` child accessor with freshness gating and change subscription;
   register, export, manifest. Tests: direct-vs-grandchild, legacy `[[article]]`,
   duplicate basenames, missing/list/self/cyclic parents, excluded dirs, reparenting
   repaints both cards, cold-index absence then warm mount, ring order, empty → no
   cabinet.
4. **Docs, memory, acceptance, config** — bob-plugins `docs/cabinets.md` (grammar,
   per-kind count table, latch, `all.all` warning, the derived-cabinet exception stated
   next to the absorb rule so nobody "fixes" it with a generated catalog) plus the
   area/project/notebook/prose card docs (`_` changes); bob-cli
   `docs/reference/configuration.md` cabinets row (value type widened; CLI still
   ignores) and the stale copied plugin docs (`docs/reference/plugins/cabinets.md`
   still describes pre-`15c2410d` defaults) refreshed through the normal docs workflow;
   glossary/memory updates (`glossary:cabinet`, area/project-card "starting closed"
   wording, prose/notebook-card `_` behavior) via `/sase_memory_write`; **one new
   decision record** (cardinality thresholds latch per session; derived cabinets hide
   nothing), linking to — never editing —
   `decisions:cabinets-absorb-catalogs-at-render-time`. Real-Obsidian acceptance
   screenshots: `love.md` (two open), `dev.md` (18 folded), `sase.md` (corrected header,
   folded), `bob.md` (open-count behavior), `sase_blog.md` (Prose open), `movies.md` +
   `eat.md` (records policy), `sase_blog_contents.md` (`_`/`__` with Outline). Then the
   [recommended chezmoi block](#recommended-chezmoi-defaults) and `chezmoi apply` on all
   machines.

Phases 1–2 alone deliver the notebooks example. Build hygiene: fragments stay ≤1,000
lines, `npm run build` regenerates `main.js` (never hand-edited), `npm test` +
`npm run docs:check`, deploy via `bob plugins sync` under its refusal protocol;
coordinate with bead bob-cli-rq, which is failing in the same suite on master. Painting,
counting, latching, and toggling never write the vault and never spawn `bob`.

### Explicitly out of scope or rejected

Stored `## Prose` catalog (the upgrade path, not v1); cross-cabinet row budgets and
height- or frequency-based rules (unpredictable, unexplainable from the header);
per-note frontmatter overrides and cross-session persistence (view state stays
session-only); partial "first N rows + show all" disclosure; operator grammars and
`min` bounds; thresholds evaluated for Outline/Schema/Setup/Properties (v1); problems
opening cabinets; any bob-cli Rust change (an additive `parent` field on
`bob prose list -f json` is a cheap independent follow-up if agents ever need the edge).

## Open questions for Bryan

1. **Records**: `{ open_up_to: 5 }` (changes nothing today) or cld's
   `{ open_up_to: 12 }` (opens `movies.md`, matches the group-fold constant)? And was
   closing Records in `15c2410d` your deliberate choice? (No researcher could read the
   originating agent's prompt.)
2. **Projects**: confirm open-count semantics (recommended) vs total-rows.
3. **`gtd.md` Areas = 6** (2 direct + 4 nested inbox children) stays closed at 5; say
   the word for `{ open_up_to: 6 }`.
4. **Prose hosts**: is area/project/prose enough for v1, or do you want the
   foot-threading cleanup so children of any card species surface immediately?

## Where the five reports disagreed

| Question | Positions | Resolution |
| --- | --- | --- |
| Grammar | mapping (cdx `open_up_to`, gem `max/min`) vs string `<= N` (cld, grk) vs bare int (mus) | **Mapping, one key `open_up_to`** — the unquoted-`>` YAML footgun breaks the whole shared config, bare ints read as display caps, `min` is YAGNI ([grammar](#grammar)) |
| Evaluate when? | latch per session (cdx, cld) vs re-evaluate every paint (grk, mus, gem) | **Latch, fingerprint-keyed** — mid-read snap-shut is a worse cost than one extra session map; config edits still propagate ([when the rule is evaluated](#when-the-rule-is-evaluated)) |
| Projects count | open-only (cld) vs total (others) | **Open-only + header fix** — the body folds Closed (verified), so open count predicts visible rows; gem's counter rested on a disproven premise ([what cardinality counts](#what-cardinality-counts-per-cabinet)) |
| Prose rank | 35 (cld) vs 45 (cdx, grk, gem) vs 65 (mus) | **45** — groups child directories, keeps `__` = Outline; 65 breaks the numbering promise ([the child-Prose cabinet](#the-child-prose-cabinet)) |
| Prose hosts | extract hosts only (grk, mus) vs every card species (cdx, cld, gem) | **Extract hosts in v1** — zero extra plumbing (verified threading), covers every real edge today; universal mounting is a named follow-up ([the child-Prose cabinet](#the-child-prose-cabinet)) |
| Prose membership | direct only (4) vs nested descendants (cld) | **Direct only**, optional nested badge later ([the child-Prose cabinet](#the-child-prose-cabinet)) |
| Records default | 5 (cdx, grk) vs 12 (cld) vs 10 (mus) vs omit (gem) | **5**, with 12 explicitly offered to Bryan ([recommended defaults](#recommended-chezmoi-defaults), [open questions](#open-questions-for-bryan)) |
| Defaults shape | uniform 5 vs mus's per-kind family | **Uniform 5** — the bimodal gap makes tuning unobservable today ([recommended defaults](#recommended-chezmoi-defaults)) |
| Outline threshold | allow (grk ≤5, mus 8) vs keep closed (cdx, cld, gem) | **Closed; conditionals not evaluated for fold-owned kinds in v1** ([scope in v1](#scope-of-conditional-rules-in-v1)) |

## About this report

**Consolidated report, 2026-11-28.** Lead researcher merging five independent swarm
reports (`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`, in this directory) plus the lead's
own source verification in bob-plugins (`plugins/bob-ledger-tools/src/`), the decisions
roster, and the open bead queue. Where the five reports disagreed, [the disagreement
table](#where-the-five-reports-disagreed) records each conflict and how it was resolved;
everything else is the merged recommendation.

**Request.** Extend cabinet configuration so default expansion can depend on each
cabinet's item count (e.g. Notebooks opens iff ≤5 notebooks); set reasonable defaults in
chezmoi; add a new cabinet for prose notes that are children of the current file;
critique the plan and recommend a solution.

## Sources

- The five swarm reports in this directory (grk's `first_load.png`/`stack.png` figures
  accompany its report; note gem's flow figure predates the latch decision in [when the
  rule is evaluated](#when-the-rule-is-evaluated)).
- Lead verification in bob-plugins @ master (post-fast-forward 2026-11-28):
  `240wa`, `240wb`, `240we`, `240wl`, `240wn`, `241ac` (`projectsCardPartition`,
  `projectsCardTally`, `projectsCardIsClosedFolded`), `241ad` (`projectsPaintClosed`),
  `241al` (`propertyCardCabinetHostSourceCounts`, `propertyCardCabinetHostApply`),
  `249e`/`249j`/`249o` foot adapters, `296h`/`296i` tree index, provider registration
  grep (host catalogs + records only).
- `sase memory read roster:decisions` (audited) — governing records as cited in [what
  exists today](#what-exists-today).
- `sase bead read bob-cli-rq bob-cli-rj bob-cli-ri` (audited).
- Live-vault measurements as reported independently by cld, grk, and gem (concordant).
- Nielsen, "Progressive Disclosure" (NN/g 2006); Miller (1956); GOV.UK Accordion and
  W3C ARIA Accordion pattern (accessible disclosure semantics the existing controls
  already follow).
