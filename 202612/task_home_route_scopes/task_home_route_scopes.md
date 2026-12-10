# Capture type filters `@4`–`@7`: four task-home route scopes

> **Research query:** How should bob-cli build on the `bob-cli-we` epic to add `@4`, `@5`, `@6`, and `@7` capture type filters for leaf projects, root notes (areas or root projects), project notes, and area notes, in an epic that runs in parallel with `bob-cli-uj` as much as possible (but not more), uses the `@xlarge` model alias for every phase, adds glossary terms for "capture type filter" and "root note" (consolidated with any existing root term), and is designed to be intuitive, reliable, and beautiful? Is this plan a good idea, which adjustments to the requirements are justified, and what solution is recommended?

![Infographic of the proposed task-home route scopes: @4 leaf projects and @5 root notes split homes by role, @6 projects and @7 areas split them by note type; a scope narrows the menu to an ordinary route, unresolved scopes write nothing, and digits 4–7 are enabled only after each host is probed](task_home_route_scopes_infographic.png)

## Bottom line

**Verdict: BUILD**, as a sibling epic beside `bob-cli-we`, keeping the requested
[four-digit mapping](#exact-semantics) (`@4` leaf projects, `@5` root notes, `@6` project notes, `@7` area
notes). The `we` machinery — config-gated digit scopes, the `route_scope` span,
`route_scope_unresolved` refusal, rule-B matching and ranking, opt-in unique expansion,
and the thin-client Mac protocol — covers roughly 80% of this. The new work is four
enum arms, one snapshot-backed [role classifier](#role-classifier), richer row detail, a
[vocabulary consolidation](#glossary-and-memory-plan) that matters more than the code, and a
carefully [gated enablement](#gated-enablement). The
[first phase can start today](#phasing-and-parallelism); the rest wait on exactly the `we` phase whose files or
contract they share.

## Is this a good idea

Yes — unanimously BUILD across all four reports (mus would narrow the scope; see
[D1](#number-of-digits)). The same argument that justified `@1`–`@3` applies with more force: areas and projects
are 62 of the 109 mixed routes, task-home routing is the highest-frequency `@`
completion, and today `@s` substring-matches 58 rows. The overlay narrows without new
grammar, stays config-only (unconfigured vaults byte-identical), and respects
`decisions:capture-sigils-say-where-what-how` — the digit only narrows which "where"
the menu offers.

Measured value on the live vault (cld's rule-B simulation; grk's independent simulation
agrees within rounding):

| Menu | Rows | Mean keys to unique | 1-key rows | Never-unique stems |
| --- | ---: | ---: | ---: | --- |
| `@` today (substring, no expansion) | 109 | — | — | `@s` matches 58, `@b` 41, `@c` 33 |
| `@4` Leaf projects | 38 | 2.94 | 4 | `sase_art`, `sase_memory` |
| `@5` Root notes | 25 | 2.05 | 6–7 | `abby`, `dev`, `gtd`, `inbox`, `job`, `sase` |
| `@6` Projects | 45 | ~2.9–3.1 | 4 | `bob`, `sase`, `sase_art`, `sase_blog`, `sase_memory` |
| `@7` Areas (inboxes included) | 18 | 1.4–1.5 | 8–9 | `gtd`, `inbox` |

`@7` is the headline win (`@7c` → `@cash`). `@4` barely beats `@6` on keystrokes; its
value is curation — it hides the 7 umbrella roots you rarely file concrete tasks into.
`@5` pays a uniqueness cost for mixing areas with root projects (`job` vs `job_2026`),
which `@7` escapes. These numbers are simulations against today's stems; the epic must
re-measure with bob's own `accelerator` output.

### Rejected alternatives

Consensus across reports:

- New sigils or letter scopes (`@p`, `@a` — collide with stems, reopen
  `capture-sigils-say-where-what-how`).
- Folding into `we` (its kind set is frozen and `we.4` is mid-flight in `auto_apply.rs`).
- Drill-down pickers (`@sase/` is album syntax).
- Configurable predicates, duration inference, or a new taxonomy.
- Hardwiring digits in bob (breaks `we`'s adopted "digits live only in config").
- Frecency ranking (complementary follow-up, not a substitute).

## Adjustments to the request explicitly called out

1. **`bob-cli-uj` → `bob-cli-we`.** uj closed 2026-12-05; the "parallel but not more
   so" instruction is honored against `we`'s four in-flight phases via the
   [phasing](#phasing-and-parallelism) edges.
2. **"Capture type filter" becomes the alias, not the headline**, on the one Route
   Scope strand `we.4` creates ([D4](#glossary-headline)). The requested term exists and is user-facing;
   there is just no second strand.
3. **"Root note" keeps its name but takes exactly one meaning**, with the Root Card
   wording fix and user-facing docs sweep in the same epic ([D3](#meaning-of-root-note)). Root Parent stays a
   distinct strand.
4. **Duration language dropped from labels and definitions.** "Likely short-term /
   long-term" is workflow intuition: a leaf can live for years, a root project can be
   a quarterly push. Config comments may hint at the intuition; glossary and UI say
   role, not duration. A real duration cut would be separate, opt-in frontmatter work.
5. **Overtype widened beyond `we.4`'s rule** ([D5](#overtype-scope)), via a superseding-in-part decision
   record — justified by the verified silent-note-creation hazard.
6. **Inboxes included in `@5`/`@7`** by note metadata ([D7](#inbox-membership)).
7. **Enablement is gated on per-host capability probes**, because warn-and-skip leaves
   new digits unreserved on older bobs ([gated enablement](#gated-enablement)).
8. **`@xlarge` honored on every phase and the land agent; sizes stay honest**
   ([D8](#model-alias-and-phase-sizes)).

## Corrected premises verified by the lead

| Premise in the request | Verified reality | Consequence |
| --- | --- | --- |
| "In parallel with `bob-cli-uj`" | `bob-cli-uj` (album subtracks) **closed 2026-12-05**; all four researchers agree, and the lead's bead read confirms the live neighbor is `bob-cli-we`: phases `.1`–`.3` closed, `.4` (rule-B auto-apply + Route Scope glossary + decision record), `.5`/`.6` (Mac), `.7` (config) **in progress** | Parallelize with `we`, not `uj`. Nothing to coordinate with `uj` beyond regression coverage of its landed record-choice breadcrumbs |
| Filters are a new mechanism | `RouteScopeKind` is a closed `Album`/`Notebook`/`Prose` enum; the loader warn-and-skips unknown kinds ("must be album, notebook, or prose; skipping", `src/native/config/capture.rs:334`) | Four new kind values on the existing overlay; no new sigil, no second completion system |
| (unstated) grammar | Current grammar revision is **48**; grammar 46 already "recognizes configured single-digit route scopes at ordinary local route slots" | **No grammar bump** — the lexing rule claims any configured digit regardless of kind (mus's "+1" claim is wrong; cdx/cld/grk right) |
| (unstated) inventory | `bob capture-targets -f json` today: **109** routes = 1 inbox + 17 areas + 45 projects + 38 notebooks + 8 records. Only `root: true` project: `sase_blog`. Root projects: `abby_connect_four`, `bob`, `dev_plex_hack_patch`, `gkeep_gdocs_inbox_dump`, `job_2026`, `sase`, `sase_blog` (7). Leaves: 38 | cld's and grk's live censuses agree with the lead's; domains below are real |
| (unstated) the user's own intent | Bryan's vault task `bob.md#^leaf-root-area-prj-nums`: "Add support for `.4` and `.5` for leaf/root notes!" with child "Use `.6` and `.7` for project/area notes!" | The exact four-digit mapping is Bryan's twice-stated desire; see ruling [D1](#number-of-digits) |
| (unstated) misspell hazard | `bob capture --dry-run '@sase_monitoritor test idea'` → "would capture sase_monitoritor.md" (lead re-verified cld's probe) | A fast-typed, post-expansion leftover silently mints a new note; see ruling [D5](#overtype-scope) |

## Rulings on researcher disagreements

### Number of digits

**D1 — Four digits, not two.** mus recommended shipping only `@4` project / `@5` area
and demoting leaf/root to badges, arguing overlap confuses and shrinks per-digit value.
Overruled, for three reasons: (a) Bryan requested the four-way split twice — in this
request and in his own vault task; (b) grk's [worked-query table](#worked-queries) shows all four
digits change the outcome for real queries — `@5bob` fires while `@6bob` is a 5-row
menu, `@7job` fires while `@5job` is a 2-row menu; (c) the overlap is principled, not
accidental: `@4`|`@5` partition the same homes by *role*, `@6`|`@7` partition them by
*type* — two useful entry points into one destination set, like overlapping mail
filters (cdx). mus's real concerns survive as design requirements: headers that name
the filter, role badges inside `@6`, breadcrumbs, and the fact that a wrong digit
fails safe to a menu or an empty state, never to a wrong write.

### Config slugs

**D2 — Config slugs `leaf`, `root`, `project`, `area`.** cdx proposed
`leaf_project`/`root`; cld `leaf`/`root`; grk `leaf`/`root_parent` ("never `root`",
because the word is overloaded and `@root` refuses tasks). Ruling: `leaf`, `root`,
`project`, `area` — one short noun per kind, parallel to `album`/`notebook`/`prose`,
matching the glossary heads after the [D3](#meaning-of-root-note) consolidation. grk's collision worry is
vocabulary, not mechanism (a config value never meets route grammar; `@root` the route
still refuses), and the D3 docs sweep removes the overload at its source. If the
planner prefers extra caution, `root_parent` is the fallback slug; default `root`.

### Meaning of root note

**D3 — "Root Note" keeps its name and takes exactly one meaning.** grk proposed
"Root-Parent Note" instead, because `glossary:root-card` literally says "the vault's
one root note, `root.md`" (lead verified). cld's survey found "root note" currently
means **three** things: a vault-root-directory file (`docs/capture.md` ×6, CLI help,
the `ref_residence` warning), `root.md` itself (Root Card, the `areas` graph error),
and a reporting root (`docs/pomodoro-homes.md`, `glossary:event-task`). Ruling: honor
the request — create **Root Note** with the single meaning "an area note at any depth,
or a project note that is its own root parent" — and retire the other two usages in
user-facing text in the same epic (Root Card wording becomes "the vault root,
`root.md`"; vault-root-directory files are called "vault-root files"). Root Parent
stays a separate strand for the task-attribution walk; the two must not become aliases
(a note's role and a task's attribution result are different concepts — cdx).

### Glossary headline

**D4 — One Route Scope strand; "capture type filter" is its alias.** The user asked
for a "capture type filter" glossary term. Three of four researchers (cld, grk, mus in
substance) keep **Route Scope** as the headline: config, JSON spans, error codes, and
docs already say `route_scope`, "type" already means Task Type in capture
(`decisions:capture-expands-unique-type-prefixes`), and `we.4` is already authorized to
create the Route Scope strand. Ruling: wait for `we.4`'s strand, then widen it to seven
kinds and add aliases *capture type filter* and *digit scope*, with a first-line
disclaimer that this is not a task-type lead (`#fix`). Do not create a second strand.
cdx's preference for Capture Type Filter as headline is noted; the headline is a plan
decision with default `route_scope`.

### Overtype scope

**D5 — Extend overtype to every continuation-less row, prefix and segment matches
alike.** `we.4`'s reviewer-final decision is `overtype = notebook` (notebook rows,
stem-prefix matches only). cdx would extend it to the new rows but keep segment matches
bare; grk and mus would match the notebook rule or disable overtype. cld found and
verified the decisive hazard, which the lead reproduced: 33 of 38 leaves start with
`sase_`, so almost every `@4`/`@6` accelerator is a *segment* match; a fast-typed
`@4monitor` expands at `@4mon` to `@sase_monitor` and the leftover `itor` appends,
yielding `@sase_monitoritor` — which capture **silently files into a brand-new
`sase_monitoritor.md`**. Ruling: every scoped row without a continuation (notebook,
leaf, root, project, area) absorbs the stem's remaining characters after the query, for
stem-prefix and segment matches alike; album and prose rows keep `null`. Absorption is
per-character equality (case-insensitive), so it can never eat text the user actually
means to differ. This widens `we.4`'s accepted rule, so it requires a **new decision
record that supersedes the `we.4` record in part** — never an in-place edit
(decisions are immutable). [The segment-overtype diagram](#figure-segment-overtype)
contrasts the two outcomes of fast-typing `@4monitor`: without segment protection the
leftover `itor` creates `sase_monitoritor.md`, while the proposed rule absorbs it.

<div id="figure-segment-overtype">

```mermaid
---
title: "How does proposed overtype protect fast typing?"
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 20
    wrappingWidth: 190
---
flowchart TD
  subgraph PROPOSAL["Proposed: continuation-less row"]
    D["`**Expansion at @4mon**<br/>@sase_monitor`"]
    E["`**Remaining itor**<br/>Matching characters absorbed`"]
    F["`**Route preserved**<br/>@sase_monitor`"]
    D -.->|Typing continues| E
    E -.->|No duplicate suffix| F
  end
  subgraph TODAY["New scope: without segment protection"]
    A["`**Expansion at @4mon**<br/>@sase_monitor`"]
    B["`**Remaining itor**<br/>Appended to route`"]
    C["`**New note**<br/>sase_monitoritor.md`"]
    A -->|Typing continues| B
    B -->|Capture silently creates| C
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class A,D focus
  class B,C risk
  class E,F outcome
  class D,E,F proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSAL fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_For continuation-less segment matches, case-insensitive character-equality absorption preserves the selected route; differing characters remain authored text._

</div>

### Role classifier

**D6 — Role classifier: reuse `HomeResolver` over the warm snapshot; never a second
root algorithm.** grk proposed deriving leafness from the capture-targets parent graph
plus the `root: true` flag; cdx and cld route through `HomeResolver::resolve_note`
backed by the already-loaded `VaultSnapshot` (headers, not disk), as the notebooks scan
already does for hosts (`src/native/notebooks/scan.rs:497`). Ruling: HomeResolver over
an indexed snapshot source, gated by a `with_roles` flag (as prose uses `with_prose`)
so `@`, `@1`–`@3`, `@6`, and `@7` pay nothing. The easiest wrong implementation is
`kind == project && parent_is_project` — it misses `root: true`, wrappers, orphans,
and canonical link resolution. Do not call
`task_complete::keep_moving::is_leaf_project` directly (it imports successor-offer
policy), but **prove parity with it** and with Stats `root_parent` over a fixture tree:
area under area, top-level project, `root: true` sub-project (`sase_blog`), leaf under
it, leaf with children (`sase_art`), orphan, broken parent link, cycle/depth bound,
terminal project, inbox-parented project (`gkeep_gdocs_inbox_dump` → root, not leaf),
inbox area. Preserve the resolver's existing fallback and bounded-cycle behavior;
graph repair is separate work.

### Inbox membership

**D7 — Inboxes are in `@5` and `@7`; classify the underlying note, not the row
presentation.** grk excluded `mac_inbox` (capture-targets row kind `inbox`); cld
included it. The lead verified: `mac_inbox.md` has `type: "[[area]]"`, and
`glossary:area-note` says explicitly "the inboxes (`inbox`, `mac_inbox`,
`gkeep_inbox`) are area notes whose tasks await triage." Ruling: all five
inbox-flavored area notes belong in `@7` (18 rows) and `@5` (25 rows). Implementation
follows cdx's principle — classify the note's metadata, so the filter includes the
kind-`inbox` row because its note is an area, not because the synthetic default row is
always present. Preserve its inbox presentation; do not pin it above other scoped
matches. A filter called "Areas" that hides five area notes would be a lie, and
refiling into `gmail_inbox` is a real move (cld).

### Model alias and phase sizes

**D8 — `@xlarge` on every phase, honest sizes.** mus pushed back ("budget fact, not a
sizing argument"); cdx, cld, and grk honor it. Ruling: honor it — the user was
explicit, and spare credits buying review quality is their call. Two mechanical notes
for the planner: a phase's **model** must explicitly resolve through `@xlarge` on each
phase (setting the epic's model alone only selects the land agent — set that too), and
the model alias must not inflate the **size** field; sizes stay honest
(small/medium), which also stops a later agent from "correcting" anything.

## Exact semantics

All four domains filter the same warm `scan_completion_route_inventory` rows (terminal
projects stay excluded; `with_prose` stays off). `R(n)` is the canonical root from
resolving the note itself — a task's `[root::]` override never affects membership.

| Digit | Slug | Label | Domain (within eligible capture destinations) | Live rows |
| --- | --- | --- | --- | ---: |
| `4` | `leaf` | Leaf projects | Project notes whose `R(n)` is another note | 38 |
| `5` | `root` | Root notes | Area notes (inboxes included) plus project notes with `R(n)` = self | 25 |
| `6` | `project` | Projects | Every eligible project note | 45 |
| `7` | `area` | Areas | Every eligible area note, inboxes included | 18 |

Invariants for valid graphs: `@4 ⊆ @6`, `@7 ⊆ @5`, `@4 ∩ @5 = ∅`,
`@5 = @7 ∪ (@6 ∖ @4)`. Every open task home lands in exactly two menus: one by role,
one by type. `@6` means *all* eligible projects, never "@6 minus @4".

### Edge policies

Consensus, with load-bearing live examples:

- `sase_blog` — parent is a project but sets `root: true` → root, never leaf. The `@5`
  domain is wrong without this flag.
- `gkeep_gdocs_inbox_dump` — parents at `mac_inbox`; the walk hits an area/inbox before
  any project → root project. No special-casing of inbox-parented projects.
- `sase_art` — a leaf **with** sub-projects; "leaf" is a reporting role, not tree
  position (`glossary:leaf-project`).
- Sub-areas are in both `@5` and `@7`; "area" never means only the top-level six.
- Exact `root.md` is excluded by path-canonical rule even with stray frontmatter
  (`decisions:vault-root-is-path-canonical`); never infer hub identity from basename.
- Blocked/paused projects stay per the existing inventory policy — a valid filing
  destination is not the same as having Ready work.
- Rootness is derived at scan time, never stored (only `root: true` is authored).
  Re-parenting or toggling the flag moves a note between `@4` and `@5` on the next
  warm scan; expansion fails safe to a menu.

### Grammar and interaction

Grammar and interaction stay `we`'s: a scope fires only when the digit is configured
and the next character is not a digit (`@10`, `@2024`, `x@2` untouched); filters live
only in the leading/trailing local route slot (no `@@`, no `@route:id`, no mid-word);
typed `.4rel` rides the item-start dot alias, pasted stays literal; bare `@4` opens
the menu and never fires; an unresolved scope refuses with `route_scope_unresolved`
before any write, in strict, dry-run, and mixed-item drafts alike; accepting a row
inserts the ordinary bare route `stem` with no continuation, so `:`/`^`/`#`/`+` work
after it unchanged, and the filter is gone — it is a selection aid, never stored task
state. Uniqueness counts the full pre-truncation scoped domain. Never offer a
digit-led accelerator (`@52` can never fire by `we`'s own lexing; `job_2026`'s real
accelerator in `@5` is `job_`). [The scope-resolution diagram](#figure-scope-resolution)
traces both ways a scoped query becomes an ordinary route, accepting a row or opt-in
unique expansion, and the zero-write refusal when it is submitted unresolved.

<div id="figure-scope-resolution">

```mermaid
---
title: "How do proposed home scopes resolve?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 190
---
flowchart TD
  QUERY["`**Scoped query**<br/>Filter still present`"]
  BARE{{"`**Bare digit?**`"}}
  UNIQUE{{"`**Unique expansion eligible?**`"}}
  MENU["`**Menu or empty state**<br/>No automatic expansion`"]
  ROUTE["`**Ordinary route**<br/>Filter removed`"]
  REFUSE["`**Refuse draft**<br/>Zero writes, including batches`"]
  QUERY -.->|Continue editing| BARE
  BARE -.->|Yes: never expand| MENU
  BARE -.->|No: query text| UNIQUE
  UNIQUE -.->|No| MENU
  UNIQUE -.->|Yes: opt-in, full-domain uniqueness| ROUTE
  MENU -.->|Accept a row| ROUTE
  QUERY -.->|Submit unresolved| REFUSE
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class QUERY,MENU focus
  class BARE,UNIQUE,REFUSE decision
  class ROUTE outcome
```

_Either selection or eligible unique expansion removes the scope; submitting unresolved blocks every write, including the rest of a batch._

</div>

### Worked queries

Worked queries against the live vault (the design review — every digit changes at
least one outcome):

| Typed | `@4` leaf | `@5` root | `@6` project | `@7` area |
| --- | --- | --- | --- | --- |
| `bob` | menu (4 `bob_*` leaves) | **fires `bob`** | menu (5) | empty |
| `job` | **fires `job_email_recruiters`** | menu `job`/`job_2026` | menu (2) | **fires `job`** |
| `dev` | empty | menu `dev`/`dev_plex_hack_patch` | **fires `dev_plex_hack_patch`** | **fires `dev`** |
| `blog` | menu (4 blog children) | **fires `sase_blog`** | menu (5) | empty |
| `cash` | empty | **fires `cash`** | empty | **fires `cash`** |
| `git` | **fires `bob_git`** | empty | **fires `bob_git`** | empty |
| `sase` | menu (33) | menu `sase`/`sase_blog` | menu (35) | empty |

## Design

### Config

Chezmoi default, never hardwired; integer/string keys equivalent; remapping allowed;
unset = byte-identical:

```yaml
capture:
  route_scopes:
    1: album
    2: notebook
    3: prose
    4: leaf     # projects that report under another project
    5: root     # areas and root projects: the homes Bob reports by
    6: project  # every open project note
    7: area     # every area note, inboxes included
  route_scope_expand: unique
```

The teaching mnemonic: **4|5 split task homes by role; 6|7 split them by type.**

### Intuitive

Each digit answers a sentence the user is already asking: `@4` "the
short-focus project I'm in the middle of", `@5` "the home this work lives under", `@6`
"I know it's a project", `@7` "I know it's an area". Headers say those sentences
("Leaf projects — projects that report under another project"). Refusal copy names the
kind and digit ("`@4sa` is a leaf-project scope: pick a leaf project from the `@4`
menu"). A compact legend in help or the bare-digit menu ("4 Leaf · 5 Roots · 6
Projects · 7 Areas") must come from bob's loaded config, never hard-coded Swift.

### Reliable

The classifier agrees with Stats and keep-moving by construction ([D6](#role-classifier)
parity tests). Unresolved scopes are write-proof everywhere, including batches (one
unresolved item blocks every write). Overtype ([D5](#overtype-scope)) means fast typing can never mint a
misspelled note. Uniqueness is proved against the full domain including hidden
competitors; malformed inventory can never prove uniqueness. All of `we`'s safety
carries over: undo group, Backspace peel, armed Tab/Return, in-flight submission
guard, stale draft/caret/generation checks. A wrong digit fails safe to a menu or an
empty state.

### Beautiful

Scoped home rows show *where the work will go*: stem as primary
identity, a quiet parent breadcrumb (`dev › sase › sase_memory`), the frontmatter
`summary:` as dimmed detail (18 of 63 homes have one), project `status`, and a small
role badge inside `@6` (and optionally the existing ROOT pill treatment for
`root: true`). The Mac drops the redundant `abby.md` filename line whenever a
breadcrumb is present — today every area/project row's secondary text is just the
filename. Both fields already exist on the candidate row (notebook-only today); fill
them from the warm snapshot, never from note-body reads. Empty states stay in the same
list frame ("No leaf projects match 'xyz'"), with an optional hint that names the
configured broader digit ("Try @6 for all projects") and is omitted when that digit is
unconfigured. Reuse existing typography, selection, and palette — no seven competing
colors, no new card species. Accessibility acceptance: keyboard-only, VoiceOver
announcing filter and row meaning, light/dark, long names, reduced motion.

Illustrative layout (fixture data):

```text
Leaf projects                                      @4m
Projects that report under another project

  sase_memory_webs        dev › sase › sase_memory      [w]
  sase_monitor            dev › sase                    [mon]

↑↓ Choose       Tab Accept       Esc Dismiss
```

## Glossary and memory plan

All memory edits go through `/sase_memory_write` under the epic's own plan decisions
(`we.4`'s authorization covers only its strand and `glossary:capture-alias`).

1. **Widen the Route Scope strand** `we.4` creates (do not pre-empt it; if it somehow
   never lands one, create the single canonical strand then). Headline **Route
   Scope**; aliases *capture type filter*, *digit scope*. Body: config-only digits,
   the `route_scope` span and `needs: ["route"]`, zero-write refusal, rule-B matching
   and full-domain uniqueness, peel/accelerator, thin-client Mac application, the
   seven-kind closed set, and that `@1`–`@3` vs `@4`–`@7` differ only in domain. First
   line: not a Task Type (`#fix`) and not project creation.
2. **New `glossary:root-note`** ([D3](#meaning-of-root-note)): an area note at any depth — inboxes included —
   or a project note that is its own root parent (`root: true`, top-level, or orphan).
   The long-lived homes Bob reports by. Derived, never stored; only `root: true` is
   authored. Explicit "Not" list: not `root.md` (see Root Card), not a vault-root
   *file*, not the task-level `[root::]` override, not the ROOT pill alone. Note the
   complementarity: area and project notes split exactly into root notes and leaf
   projects.
3. **Consolidation edits**: Leaf Project opens with "a project note that is not a
   root note", keeps the "may have subprojects" warning, drops its duplicated heading
   (visible today in `sase memory read`); Root Parent's rule sentence becomes "the
   first root note on the walk, starting at the task's own note"; Top-Level Project
   adds "every top-level project is a root note"; Root Card's "the vault's one root
   note" becomes "the vault root, `root.md`" and its Not-list gains root note;
   Event Task and Task Split link their existing uses.
4. **Docs sweep** (same epic): user-facing "root note" meaning a vault-root-directory
   file becomes "vault-root file" (`docs/capture.md` ×6, `docs/ref.md`,
   `docs/records.md`, `docs/highlights-ref-sync.md`, `capture-task-id --route` help,
   the `ref_residence` warning, the `areas` graph error; two tests assert the old
   wording).
5. **New decision record** (immutable; sibling of `we.4`'s):
   `decisions:route-scopes-cover-task-homes` — the four kinds and domains, inbox
   membership, HomeResolver-derived roles, the continuation-less overtype rule, row
   detail, no grammar bump; **supersedes in part** `we.4`'s record (its notebook-only,
   prefix-only overtype clause) with a `[[...]]` back-link. Reopens when Stats changes
   what a root parent is or frecency ranking lands in scoped menus.

## Phasing and parallelism

Every phase is `@xlarge`.

```mermaid
---
title: "Which phases can start today, and which bob-cli-we phases gate the rest?"
accTitle: "Cross-epic phase dependency graph"
accDescr: "home-scopes starts now beside the in-progress bob-cli-we phases. home-expand and root-glossary wait on we.4. mac-home-rows waits on home-expand plus we.5 and we.6. home-config lands last, after we.7 and a host-currency probe."
config:
  layout: dagre
  flowchart:
    rankSpacing: 20
    nodeSpacing: 10
    wrappingWidth: 260
---
flowchart LR
  subgraph WE["bob-cli-we · in progress"]
    direction TB
    W4["`**we.4**<br/>auto-apply`"]
    W5["`**we.5**<br/>Mac menus`"]
    W6["`**we.6**<br/>Mac expand`"]
    W7["`**we.7**<br/>config 1–3`"]
  end
  P1["`**home-scopes**<br/>bob · starts now`"]
  P2["`**home-expand**<br/>bob · overtype`"]
  P3["`**root-glossary**<br/>memory + docs`"]
  P4["`**mac-home-rows**<br/>Mac · crumbs`"]
  P5["`**home-config**<br/>digits 4–7 on`"]
  P1 ==> P2
  W4 --> P2
  P1 --> P3
  W4 --> P3
  P2 --> P4
  W5 --> P4
  W6 --> P4
  P4 --> P5
  W7 --> P5
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class W4,W5,W6,W7 muted
  class P2,P3,P4,P5 outcome
  class P1 focus
  style WE fill:none,stroke:#6B7280
```

*Arrows mean "must land before"; a phase waits for all incoming arrows. Only
`home-scopes` can start today; each later phase waits on exactly the `bob-cli-we`
phase whose files or contract it shares.* (Rendered and reviewed with mermaid-cli
12.0.0 under the PDF config: 750.5 × 505.5 px, fit 87.0%.)

| Phase | Repo | Size | Waits on | Scope |
| --- | --- | --- | --- | --- |
| `home-scopes` | bob-cli | medium | nothing (`we.2`/`.3` landed) | Four `RouteScopeKind` arms, loader slugs, labels, refusal copy; `with_roles` classifier + parity fixtures (D6); the four domains incl. inbox rule (D7); bare-stem replacement; `breadcrumb`/`summary`/`status`/role fields on scoped home rows; bench; "Route scopes" docs. Touches `candidates.rs` beside `we.4` — rebase, don't wait |
| `home-expand` | bob-cli | small | `home-scopes`, **`we.4`** | Continuation-less overtype incl. segment matches (D5); digit-led accelerator exclusion; worked examples incl. full-domain uniqueness with hidden competitors; `@1`–`@3` byte-identical proof except the widened notebook overtype; writes the new decision record |
| `root-glossary` | memory + bob-cli docs | small | `home-scopes`, **`we.4`** (its strand) | Root Note strand, Route Scope widening + aliases, consolidation edits, docs sweep and the three user-visible strings ([glossary plan](#glossary-and-memory-plan)) |
| `mac-home-rows` | bob-mac-capture | medium | `home-expand`, **`we.5`**, **`we.6`** | Decode new kinds additively; headers/labels from bob's JSON (never a Swift kind table); crumbs + summary rendering, drop `.md` filename line; empty states + configured-digit hints; character-equality absorption incl. `_`/`-`/digits; stale/reorder/race, VoiceOver, keyboard-only; real-bob fixtures; exact-SHA macOS CI gate |
| `home-config` | chezmoi | small | `mac-home-rows`, **`we.7`**, host probe | Add `4: leaf … 7: area` beside `we.7`'s block (serialize edits to the same config block); per-host capability probe; smoke `@7c` and refused `@4sa test` on each host |

Suggested plan decisions (≤5, memory last): `segment_overtype` (default **yes**),
`home_row_detail` (default **yes**), `root_slug` = `root` | `root_parent` (default
**`root`**), `memory_root_glossary` 🧠 (strands listed in the
[glossary plan](#glossary-and-memory-plan)), and
`memory_home_scope_decision` 🧠 (the superseding record). Splitting per-digit phases
would be artificial parallelism — all four kinds share one enum, loader, candidate
builder, and test files (cdx). No bob-plugins change is needed (plugins never call
`capture-complete`).

## Performance, rollout, and risks

### Latency

Lanes: `capture-parse`, `capture-complete` route keystroke (≤50 ms Mac
p95), first picker open (≤100 ms), 16 ms local filtering; a >20% regression blocks
(`decisions:capture-keystrokes-have-latency-budgets`). The role pass walks ≤63 homes
through parent chains of depth ≲4 using facts already in memory — one snapshot per
request, no disk body reads, no per-row `DiskHomeSource`, no per-keystroke vault scan.
Bench on a real Mac: `@`, bare `@4`–`@7`, ambiguous and unique prefixes, and
invalidation after a parent/`root: true` edit; record p50/p95, payload, attributable
reads. No benchmark was run in this research; no latency numbers here are measured.

### Gated enablement

**The largest rollout hazard — old bob + new config.** An older bob reads `4: leaf` as
"must be album, notebook, or prose; skipping", leaving digit 4 **unreserved**: `@4foo`
falls back to ordinary route grammar and capture would mint `4foo.md` (the lead
verified the note-minting behavior directly). "Unknown config is ignored" is therefore
not a safety argument. Ship kinds through the daily release train first
(`decisions:bob-cli-releases-ride-a-daily-train`: no version/CHANGELOG edits; no `!`
needed — no grammar or wire break), then enable the mappings only after probing each
host's actually-resolved bob executable with temporary config + fixture vault: each
key must produce `route_scope` with the expected kind/label and strict refusal on an
unresolved draft. [The safe-enablement diagram](#figure-safe-enablement) traces the
per-host probe gate before digits 4–7 are enabled, and the path by which an older bob
that skips unknown kinds can mint `4foo.md`.

<div id="figure-safe-enablement">

```mermaid
---
title: "Proposed gate for enabling digits 4–7"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 220
---
flowchart TD
  PROBE["`**Probe released bob**<br/>Each host’s resolved executable`"]
  CHECK{{"`**Kind, label, refusal pass?**`"}}
  ENABLE["`**Enable mappings**<br/>Digits 4–7`"]
  HOLD["`**Do not enable**<br/>A host has not passed`"]
  SKIP["`**Unknown kinds skipped**<br/>Digit stays unreserved`"]
  MINT["`**Ordinary @4foo**<br/>Can create 4foo.md`"]
  PROBE -.->|"Temporary config<br/>+ fixture vault"| CHECK
  CHECK -.->|All hosts: yes| ENABLE
  CHECK -.->|Any host: no| HOLD
  HOLD -->|"If older bob gets<br/>new mappings anyway"| SKIP
  SKIP -->|Ordinary route fallback| MINT
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class PROBE focus
  class ENABLE outcome
  class CHECK,HOLD,SKIP,MINT risk
```

_Enable mappings after every host proves the expected kind, label, and unresolved-draft refusal; older binaries can otherwise mint 4foo.md._

</div>

### Other risks

- **`we.4`/`we.6` drift**: if `we.4` ships overtype as a literal `kind == notebook`
  check or an exhaustive kind switch, `home-expand`/`mac-home-rows` generalize it.
  Leave a coordination note on `bob-cli-we.4` and `we.6` asking for a "row has no
  continuation" predicate before planning completes.
- **Docs word caps**: `configuration.md` is 6031/6000 and `json-outputs.md` 6042/6000
  (tracked on the `we` bead and `bob-cli-s2`). Document kinds in `docs/capture.md`;
  shrink or omit the reference pages; run `just docs-check`.
- **`sase_*` clustering**: `@4sase` is still 33 rows; accelerators and breadcrumbs are
  the honest UI — renaming is a vault choice, not this epic.
- **Shadowing**: with 4–7 configured, a route literally named `4x`…`7x` is unreachable
  from the panel (none exists today; `--route` is the escape).
- **Mac acceptance needs a real Mac session** plus exact-SHA macOS CI; an offline Mac
  does not waive CI. If no phase can run one, record a `PROPOSED FOLLOW-UP:` instead
  of claiming the budget.
- **Wire contract**: keep `route_scope: {key, kind, label}` additive; never renumber
  fields or fork a second filter protocol. Older Macs that render `label` from JSON
  need no Swift change — verify against `we.5`'s landed code.

## Open questions and recommended defaults

| Question | Default | Why |
| --- | --- | --- |
| Four digits or mus's two-digit variant? | **Four** | [D1](#number-of-digits): Bryan's twice-stated intent; worked queries prove each digit's value |
| `@5` slug `root` or `root_parent`? | **`root`** | [D2](#config-slugs): short noun matching the consolidated glossary; docs sweep removes the overload |
| Glossary headline Route Scope or Capture Type Filter? | **Route Scope** (alias capture type filter) | [D4](#glossary-headline): matches every wire/config/docs name; 3 of 4 researchers |
| Segment-match overtype on continuation-less rows? | **Yes** | [D5](#overtype-scope): verified `sase_monitoritor` hazard; equality absorption is harmless |
| Breadcrumb + summary row detail on Mac? | **Yes** | [Design](#beautiful): the `sase_*` wall is unreadable without it; fields already exist, no new reads |
| Include `mac_inbox` in `@5`/`@7`? | **Yes** | [D7](#inbox-membership): verified `type: "[[area]]"` + glossary |
| Grammar bump? | **No** | Verified grammar 46 already claims configured digits |

## Sources and method

Consolidated report by the lead researcher, 2026-12-10. Merges four independent reports
(`__cdx`, `__cld`, `__grk`, `__mus`, in this directory) with the lead's own
verification against bob-cli `9014326a`, the live vault, the `bob-cli-we` bead, and the
decisions roster. Where the researchers disagreed, this report states the
[ruling and the evidence](#rulings-on-researcher-disagreements).

- The four swarm reports in this directory (`__cdx`, `__cld`, `__grk`, `__mus`), read
  via `sase artifact read`.
- Lead verification, 2026-12-10: `sase bead read bob-cli-we` (phase states, reviewer
  decisions, docs-budget notes); `bob capture-targets -f json` (109 rows, kind counts,
  `mac_inbox` row); `~/bob/mac_inbox.md` frontmatter and `~/bob/bob.md`
  `^leaf-root-area-prj-nums`; `bob capture --dry-run '@sase_monitoritor test idea'`;
  `src/native/capture_language/model.rs` (`RouteScopeKind`),
  `src/native/config/capture.rs:334` (warn-skip copy); `docs/capture.md` +
  `docs/reference/compatibility.md` (grammar 48 / 46); audited
  `sase memory read roster:decisions`, `glossary:area-note`, `glossary:root-card`.
- Governing decisions (read by the swarm and spot-verified by the lead):
  `mac-capture-is-a-thin-client`, `capture-sigils-say-where-what-how`,
  `capture-keystrokes-have-latency-budgets`, `capture-expands-unique-type-prefixes`,
  `vault-root-is-path-canonical`, `areas-hang-from-the-vault-root`,
  `notebook-routes-write-notes`, `bob-cli-releases-ride-a-daily-train`.
- Predecessor plan `plan:202612/capture_digit_route_scopes.md` and the `bob-cli-we` /
  `bob-cli-uj` bead pages.
