# Record refs use `+stem` (alias `,`); `#` keeps record sections — superseding bob-cli-w9

> **Research query:** The `bob-cli-w9` epic used `#` for its feature, but `#` already starts capture bullets to trigger drawers (which should choose the H2 section a new record note bullet goes under). What single character is best instead — Bryan's first thought is `+`, expanded by the `,` capture alias instead of `/` — is the plan a good idea or is a different approach better (including any justified requirement changes), and what is the best way to implement it? The resulting epic should supersede `bob-cli-w9`, be linked to it, and leave `bob-cli-w9` closed.

![Infographic summarizing the recommended design: +stem with the comma alias links a sibling record, #Section with the slash alias picks an H2 section, today's wrong record menus are fixed, commit writes ordinary wikilinks, and only the section-routing phase is breaking](record_ref_plus_and_sections_infographic.png)

## Bottom line

**Verdict: build.** **Build the record-link feature with `+stem` as the capture spelling and `,` as its
typing alias, and give `#` / `/` on record items the H2 section-selector job Bryan
expected it to have.** [Three of four researchers](#what-the-swarm-found-and-where-it-split) (cdx, cld, grk) independently reached
this design; the dissent (mus, keep `#`) rests on a factual error the lead disproved by
probe (see [verified facts](#verified-facts)). The vault stores ordinary titled wikilinks; the Links cabinet and Record
Link index phases from w9 carry over with corrections. The epic `bob-cli-w9` is closed
as superseded (this turn — see [epic disposition](#epic-disposition)); the successor plan must add the typed `supersedes`
links once its bead and plan exist.

Bryan's instinct was right on the symbol and the alias, with two corrections to
"implement exactly like `#` but with `+`":

1. **The alias is `,`, not `/`-swapped-for-`,`-by-analogy.** `,` already rewrites to
   `+` on record bullets today (alias id `parent_task`); the work is to point the menu
   behind it at records, not to invent a new alias lane. `/` stays the `#` alias.
2. **The `#` section behavior Bryan assumed exists is not actually implemented for
   records.** Today `- #` on a record opens a *task drawer* menu aimed at a phantom
   `mac_inbox` task ("Starts Notes on the new task" — on a record update). The
   successor must build the [record H2 selector](#the-record-section-selector), not merely avoid colliding with it.

**Bottom line for the planner:** build it — `+stem` / `,` for sibling refs, `#` / `/`
for record H2 placement, ordinary wikilinks on disk, [cabinet first](#phase-plan), record context
authoritative across parse/complete/rewrite/preview/commit — and let the one `!` ride
the section phase, not the ref phase.

## What the swarm found and where it split

| Question | cdx | cld | grk | mus | Resolution |
| --- | --- | --- | --- | --- | --- |
| Best sigil | `+` / `,` | `+` / `,` | `+` / `,` | keep `#` / `/` | **`+` / `,`** ([verified facts](#verified-facts)) |
| `#` on records | H2 selector | H2 selector (`!`) | H2 selector | drawer precedence, link-only bullets use `[[` | **H2 selector** |
| Ref phase `!`? | no firm stance | **no** (additive) | yes | yes (kept w9's) | **no `!`** ([adjustments](#adjustments-to-the-requirements)) |
| Non-ref `+` tokens (`+1`, `+5`) | prose | prose (decision, default prose) | keep refusing all-digit | n/a | **prose** ([adjustments](#adjustments-to-the-requirements)) |
| Case-fold stem ties | refuse (keep `Ambiguous`) | exact-case wins tie | n/a | n/a | **refuse** ([adjustments](#adjustments-to-the-requirements)) |
| Tag-hygiene policies (`unknown_hash_word`, clock tags) | drop | drop | drop | keep | **drop** ([adjustments](#adjustments-to-the-requirements)) |
| w9 closure | after successor exists | now, note first | with successor plan | per-phase closes | **closed this turn** ([epic disposition](#epic-disposition)) |

All four agree on: same-album scope, exact-or-refuse, compact `+stem` (or `#stem`)
insertion with commit expanding to `[[<album>/<stem>|<Title>]]`, no auto-apply, refs
only in record note text (create titles refuse, fields opaque, protected regions
inert), derived read-only Links cabinet, Walk footer rename, Mac as a thin client, and
latency budgets per `decisions:capture-keystrokes-have-latency-budgets`.

## Verified facts

_Lead re-probed, grammar 43, live vault._

The lead reran the contested probes on 2026-12-09 with installed `bob 0.8.0`:

| Probe | Result |
| --- | --- |
| `capture-complete` at `@eat/ramen_nagi` / `- #` | `context: "drawer"`, rows Notes / Future Work / Motivation, `route: "mac_inbox"`, consequence "Starts Notes on the new task" — a task menu on a record update |
| `capture-rewrite` at `- better than ,` | Rewrites to `- better than +`, `alias.id: parent_task` — the comma alias **already fires** on record bullets |
| `capture-rewrite` at glued `- hello,` | Unchanged — glued commas are already guarded |
| `capture --dry-run` of `- better than +ninja_sushi` | Refused, `record_marker_unsupported` — `+word` in record note text **cannot succeed today** |
| `capture-complete` at `- better than +` | `context: task_parent`, 600 rows — a vault-wide parent picker whose result commit then refuses |

Consequences:

- **Repurposing `+` on record items is additive.** Nothing that commits today changes
  meaning; only refused input becomes valid. By contrast, w9's `#stem` changed the
  meaning of `#word` tokens that commit as literal Obsidian tags today, which is why it
  needed a `!` break and four tag-policy carve-outs.
- **mus's disqualifying objection is wrong.** mus argued a `,` alias "would destroy
  ordinary commas" because the parent-task lane "does not open" in record note text.
  The probe shows the lane opens and the alias fires today, with glued-comma guards
  already in place. mus did not run live probes; cdx, cld, and grk did, with
  consistent results.
- **Every sigil a user tries on a record bullet today opens a wrong task menu** (`+` →
  605-row parent picker, `- #` → phantom drawer, mid-line `#` → task types, `=` → `~`
  relation picker), and commit then refuses whatever the menu inserted. w9 fixed only
  the type-menu case. The successor should fix the whole set ([record section selector](#the-record-section-selector)).

## Why plus wins

_Why `+` wins, and why not `#`, `~`, or anything else._

There is no unused character with perfect semantics; judge collisions by where they
occur. Hard filters (one US-keyboard key; no Obsidian/Markdown mid-line meaning —
rules out `^ * _ $ % = < > |`; not prose punctuation that glues to words — rules out
`' " ( ? . , ; : /`; not load-bearing in record items — rules out `@`, `\`) leave
`+`, `~`, `&`, and marginally `!`, `?`.

**`+` is the only finalist that is:**

- **Free today** in record note text (refused, so no `!` and no silent rewrites);
- **Already wired to the easiest alias key** — `,` fires on record bullets now;
- **Mode-consistent** — `+` already means "pick an existing item" (parent-task picker,
  `@route+id`); on a record it picks an existing sibling. This is the same mode split
  `/` → `#` already has (task type vs. section);
- **Conventional** — Notion `+` links a page inline; todo.txt/Todoist use `+name`;
  Bryan's own zorg daily logs contain thousands of `+project` tokens (`+pa_trouble`
  ×348 in 2026 files alone), so `+name` already reads as "a named reference" to him;
- **Tag-safe** — Obsidian gives `+` no meaning, so "Keep as text" fallbacks are safe
  prose, never a minted tag.

**Why not the others:**

- **`#` (mus's pick):** a bullet-start `#` already names drawers and sections
  (`decisions:capture-bullets-mirror-the-task-block`), and the standing sigil rule
  (`decisions:capture-sigils-say-where-what-how`) says glued `#` *names a place* — a
  sibling record is a thing, not a place, so w9's `#`-as-ref contradicted the decision
  it claimed to extend. mus's position-split (`- #stem` = section, inline `#stem` =
  ref) forbids the one-token link note `- +stem`, which is the primary gesture this
  feature exists for, and forces link-only bullets back to `[[`. It also keeps the
  tag-minting problem and all four of w9's tag-policy carve-outs.
- **`~`:** the semantically exact runner-up (a record link *is* a Links-To-shaped
  relation), but it is literal text today (needs `!`), has the worst key reach, its
  alias `=` collides with prose, and typing it imports relation expectations
  (`|label`, `~~` reverse, label effects per `decisions:relation-equals-alias-and-flips`)
  that records would have to refuse one by one.
- **`&`, `!`, `:`, `^`, `*`, `%`, `$`, `>`, `?`:** each either carries a wrong
  existing meaning (Depends-On, close, task links/IDs, Blocks, directives, money,
  transfer) or buys no advantage over `+` while costing a brand-new alias lane in a
  fully occupied unshifted row.
- **`[[`-only with same-album ranking:** the strongest *simpler* alternative (cdx,
  mus). Zero new grammar, zero collision. Rejected as the primary path — two shifted
  characters, vault-wide scope, no exact-or-refuse semantics — but it remains the
  universal escape hatch (cross-album links, unusual filenames, heading/block links)
  and the fallback if `+` cannot meet the latency budgets.

**mus's remaining valid points, absorbed:** `+` is noisier in prose than `#`, so the
token rules must be strict (see [the adjustments](#adjustments-to-the-requirements)); the `[[`-first fallback is worth naming; bulk drafts
mixing task and record items need per-item context isolation tests.

## Adjustments to the requirements

Explicit deltas from Bryan's request ("exactly like `#`/w9 except `+` and `,`") and from w9:

| # | Adjustment | Source / dissent |
| --- | --- | --- |
| A1 | Sigil is `+`, alias is **`,`** (never `/`; `/` stays the `#`-menu alias, the route character, and Go To). Alias reports a **new id `record_ref`**, not `parent_task`, so the Mac tip says "link a record". | cld, grk |
| A2 | **`#` / `/` on record items become the H2 section selector** ([record section selector](#the-record-section-selector)). This phase alone carries `!` — `- #word` with children is a literal tagged note today. | all but mus; Bryan's stated expectation |
| A3 | **The `+` ref phase is additive — no `!`.** Only refused input becomes valid; bump `GRAMMAR_REVISION` by one from the actual base at implementation time (do not hardcode 44). grk dissents (refuse→write is a break); resolution: the daily-train rule marks *contract breaks*, and no working input changes meaning. Compatibility tests for the `task_parent`→`record_ref` context change on record items are still required. | cld (adopted), cdx (grammar base), grk (dissent noted) |
| A4 | **Drop the tag-hygiene policies** that rode w9 only because `#` was the sigil: `unknown_hash_word`, `clock_tag_spellings`, nested/all-digit tag rules, and the ref-menu `#hide` utility row. `#` text in record notes keeps today's commit behavior; accidental-tag cleanup is a follow-up. | cdx, cld, grk; mus dissents |
| A5 | **Non-ref `+` tokens become prose**: all-digit/signed-numeric `+1`, `+5`, `+1.5`, lone spaced `+`, `+$5`. They are *never* refs, even if a numeric record exists later (`[[album/123]]` reaches it) — no data-dependent prose. This deliberately improves on today's broad refusal ("+1 for the view" currently fails). Plan decision `plus_non_ref`, default `prose`; grk's `refuse` is the conservative alternative. | cdx, cld; grk dissents |
| A6 | **Strict token boundaries:** glued `+stem` at a left boundary (line/bullet start, whitespace, `(`, `[`, `{`), stem alphabet Unicode letters/digits/`_`/`-` with at least one letter or underscore. `C++`, `a+b`, `Ctrl+C`, `A+`, `++x` stay literal; trailing punctuation and apostrophes stay prose; `\+` escapes; code spans, comments, wikilink interiors, link destinations, and URLs are protected via the existing shared masking. Unsupported glued paths (`+beta/child`, `+beta.v2`) refuse whole with rewrites. Digit-*leading* stems (`+787_coffee`) are valid refs. | cdx, cld, grk |
| A7 | **Exact-or-refuse resolution** against one album snapshot per transaction: unknown refs refuse with did-you-mean + "Keep as text" rewrites; self refs refuse; create titles refuse (`record_ref_in_title`); commit revalidates target identity (a stale menu row never writes a dangling link); dry-run and commit produce identical bytes. **Case-fold ties refuse** via the existing `FolderIndex` `Ambiguous` path — no exact-case tie-breaking (cld's tie-break rejected as platform-sensitive new identity semantics). | cdx (adopted), cld (dissent noted) |
| A8 | **Cross-album `+album/stem` refuses** with copy pointing at `[[`, reserving the spelling for a future form. No forward refs to records created in the same draft. | all three pro-`+` reports |
| A9 | **Comma stays punctuation everywhere else:** glued `word,` and `+stem,` untouched, no continuation/auto-lists, pasted commas inert, Undo restores the typed key, empty-picker Space/Escape restores a literal comma, accept never submits on the same Return. | cdx, cld |
| A10 | **Fix the whole wrong-menu set on record items** in one epic: `+` → `record_ref`; `- #` → sections; mid-line `#` offers only `#hide` (stops offering task types); the `=` → `~` relation alias stops firing on record text. A broken album route stays an album error and never falls through to `task_parent`. | cld (set), cdx (claim-order) |
| A11 | **Cabinet corrections to the carried-over w9 phases:** show hidden-only/broken-only cabinets (suppress only when visible+hidden+broken are all empty and known); distinguish cold/unknown from empty; content-aware invalidation (membership fingerprints alone miss new body links between existing members); warm typing cache or validated snapshots for the menu (per-process `RecordCatalog` memoization is not a keystroke cache). | cdx |
| A12 | **Absorb `bob-cli-wb`** (bug filed by cld's research: a plain first-level note after a bold section group is absorbed into that `##` section, unstamped) into the section phase; notebooks already handle this shape correctly. | cld |
| A13 | Success copy uses `🔗 N links → <Title>…`, not `+N links` (the `+` is now the sigil). | cld |

Settled w9 decisions that carry over and must **not** be re-asked:
`accept_insert_form = stem` (insert compact `+stem`, commit expands),
`hidden_links = exclude_reveal`, cabinet `open_up_to: 10` (chezmoi), same-album scope,
Walk footer rename on record cards, Mac additive JSON with neutral fallback. The w9
memory authorization does **not** carry over — the successor plan needs its own
`/sase_memory_write`-scoped memory decision.

## The record section selector

`#` gets its real job. On a claimed record item:

- `- #`, `- #slug`, or `- #"Title"` at a first-level bullet start opens the record
  **section** menu: this record's `##` sections in document order, then `Notes`, then
  a create row for an unmatched name, then a `#hide` utility row while the query
  prefixes `hide` (a hidden-note root, not a section). The `/` alias lands here.
- Accept inserts the existing canonical whole-bold form (`**Evidence**` + nested
  `  - `), which the record writer already turns into a `##` group — same row model as
  drawers and notebook sections (`decisions:notebook-routes-write-notes` parity).
- Commit: `- #slug` with nested bullets files them under the case-fold-matching `##`
  section, creating it when absent. Near-duplicate names refuse (drawer rules);
  `- #slug text` refuses with the drawer-text error shape; a childless selector
  refuses rather than creating an empty section; duplicate normalized H2 names refuse
  when selection cannot identify one destination (the current writer takes the first
  match, so a guard is required). `- #hide` with children stays a hidden note; an H2
  literally named `hide` is reachable via the quoted/bold form and must be tested.
- The v1 menu does **not** offer an album-wide section catalog (it would read every
  album record's body per keystroke, breaking the budget); existing albums only use
  `## Source` / `## Notes` / `## Draft` anyway. A warm-cache catalog is a follow-up.
- A plain first-level note after a section group lands in `## Notes`, stamped
  (fixes `bob-cli-wb`, A12).

[The section-routing flowchart](#figure-section-selector-routing) shows how a proposed `- #slug` commit lands in a hidden note, an existing H2, or a new H2, and which childless, text-bearing, or ambiguous selectors refuse.

<div id="figure-section-selector-routing">

```mermaid
---
title: "Proposed: where do record section bullets go?"
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 190
---
flowchart TD
  SHAPE{{"`**Children, no trailing text?**`"}}
  HIDE{{"`**Unquoted #hide?**`"}}
  MATCH{{"`**Section name match?**`"}}
  REFUSE["`**Refuse**<br/>Do not file children`"]
  HIDDEN["`**Hidden note**<br/>Not an H2 section`"]
  EXIST["`**Existing H2**<br/>File nested bullets`"]
  CREATE["`**Create H2**<br/>File nested bullets`"]
  SHAPE -.->|"No: childless or trailing text"| REFUSE
  SHAPE -.->|"Yes"| HIDE
  HIDE -.->|"Yes"| HIDDEN
  HIDE -.->|"No: ordinary section name"| MATCH
  MATCH -.->|"Unique, case-fold match"| EXIST
  MATCH -.->|"Absent"| CREATE
  MATCH -.->|"Near-duplicate or ambiguous H2"| REFUSE
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class SHAPE,HIDE,MATCH decision
  class HIDDEN,EXIST,CREATE outcome
  class REFUSE risk
  class SHAPE,HIDE,MATCH,HIDDEN,EXIST,CREATE,REFUSE proposed
```

_Proposed section routing files children in one H2 or a hidden note; malformed or ambiguous selectors refuse. Either refusal branch suffices._

</div>

[The plain-note landing diagram](#figure-plain-note-section-escape) contrasts today's unstamped absorption of a plain note that follows a section group with the proposed stamped entry under `## Notes`.

<div id="figure-plain-note-section-escape">

```mermaid
---
title: "Where does a note after a section group land?"
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 6
    wrappingWidth: 125
---
flowchart TB
  subgraph PROPOSED["Proposed fix"]
    direction TB
    GROUP2["`**Section group**<br/>Nested note`"]
    PLAIN2["`**Next plain note**<br/>Top-level bullet`"]
    H22["`**Selected H2**<br/>Nested note`"]
    NOTES["`**Notes H2**<br/>Plain note, stamped`"]
    GROUP2 -.->|"Files nested note"| H22
    PLAIN2 -.->|"Files separately"| NOTES
  end
  subgraph TODAY["Today: bob-cli-wb"]
    direction TB
    GROUP1["`**Section group**<br/>Nested note`"]
    PLAIN1["`**Next plain note**<br/>Top-level bullet`"]
    H21["`**Selected H2**<br/>Both notes`"]
    GROUP1 -->|"Files nested note"| H21
    PLAIN1 -->|"Absorbs unstamped"| H21
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class GROUP1,PLAIN1,GROUP2,PLAIN2 focus
  class H21 risk
  class H22,NOTES outcome
  class GROUP2,PLAIN2,H22,NOTES proposed
  style TODAY fill:none,stroke:#C0392B
  style PROPOSED fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_Both inputs currently land in the selected H2; the proposed fix sends the following plain note to Notes with a stamp._

</div>

The teachable rule across capture: **`@` says where, `#` picks a place inside it,
`+` names an existing item, `%` says how.** This extends
`decisions:capture-sigils-say-where-what-how` instead of partly superseding it, as
w9's `#`-ref would have.

## Recommended solution and phases

Capture contract example:

```text
@sase_blog_zettel/plan_mode_is_a_gate
- #Draft
  - Complements +agents_are_single_turn.
```

commits to:

```markdown
## Draft
- Complements [[sase_blog_zettel/agents_are_single_turn|Agents Are Single Turn]].
```

(dated albums add their normal write-minute stamp). `,` after whitespace types `+` and
opens `record_ref`; `/` at a bullet start types `#` and opens the section menu; task
items are completely unchanged (`+`/`,` parent picker, `#` types, `- #` drawers).

### Phase plan

Phase plan (merged cld/grk; the planner may sequence 3–5 as one lexer-owning agent
sees fit — grk prefers sections before refs for claim-order tests, cld refs first
sharing the completion dispatch; either works):

| # | Phase | Repo | Size | `!` |
| --- | --- | --- | --- | --- |
| 1 | record-link-index (w9.1, verbatim) | bob-plugins | medium | no |
| 2 | links-cabinet (w9.2 + A11 corrections, Walk footer, chezmoi `open_up_to`) | bob-plugins, chezmoi | large | no |
| 3 | record-ref-grammar (`+stem`, A3/A5–A8, spans, `record.links` JSON, preview Links row) | bob-cli | medium | no |
| 4 | record-ref-completion (`record_ref` context before `task_parent`, `,` alias id, mid-line `#` → `#hide` only, `=` alias off, `initial_selection: none` on bare `+`) | bob-cli | medium | no |
| 5 | record-section-bullets ([section selector](#the-record-section-selector), absorbs `bob-cli-wb`) | bob-cli | medium | **yes** |
| 6 | mac-record-refs (thin client: `record_ref` row case reusing the `recordTarget` surface with corrected accessibility copy, alias tip hosted in the completion list, spans, preview Links row, keyboard/panel docs, version-skew fallback, exact-SHA macOS CI watch) | bob-mac-capture | medium | no |

Phases 1–2 are independent of the sigil and light up the 161 existing hand-typed
same-album links (66 of 74 zettels) on day one — they are the highest-value,
lowest-risk half and can land first.

### Acceptance evidence

Acceptance evidence the successor plan should require (condensed from cdx's matrix):
one fixture set across parse/complete/rewrite/preview/commit covering (1) placement +
links together (`- #Evidence` + nested `+beta` → one note in `## Evidence`, one titled
wikilink; bold and shorthand forms agree); (2) context isolation in mixed bulk drafts
(record `+` vs task `+`, `@route+id`, `#type`, session operators); (3) the
literal/protected matrix (A6); (4) transactional resolution (unknown/self/ambiguous,
renamed/deleted targets, dry-run == commit bytes); (5) input state on Mac (comma
eligibility, Undo, paste, stale responses, old/new CLI–app skew); (6) cabinet model
(directed dedupe, embeds, generated-occurrence exclusion, hidden/broken visibility);
(7) latency per `decisions:capture-keystrokes-have-latency-budgets` (menu keystroke
p95 ≤ 50 ms, first open ≤ 100 ms, filter ≤ 16 ms, settled preview ≤ 150 ms, task lanes
unregressed, Mac-measured); (8) delivery gates (plugin fragment rebuilds + `bob
plugins sync`, docs checks, Swift compile, macOS pre-landing gate and exact-SHA CI
watch; no release/CHANGELOG edits per `decisions:bob-cli-releases-ride-a-daily-train`).

## Governing decisions and memory

Cite in the successor plan: `decisions:capture-sigils-say-where-what-how`,
`decisions:capture-bullets-mirror-the-task-block`, `decisions:drawers-keep-their-names`,
`decisions:notebook-routes-write-notes`, `decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:cabinets-absorb-catalogs-at-render-time`,
`decisions:relation-equals-alias-and-flips` (the `=` alias change in phase 4),
`decisions:capture-type-expansion-types-the-lead` (no auto-apply),
`decisions:bob-cli-releases-ride-a-daily-train`, and
`decisions:decision-rules-are-read-at-planning-time`.

Memory (only if the plan's memory decision authorizes, via `/sase_memory_write`): a
new decision "On a record note, `+` names a sibling record" citing
`capture-sigils-say-where-what-how` as *related/extended* (not superseded); if the
section phase ships, a record extending `capture-bullets-mirror-the-task-block` to
record sections; glossary: new **Record Link** term, Capture Alias (`,` on record
notes), Record Note (`+` refs, `- #Section`), Task Drawer (records join the
section-bullet family), plus w9's Record Card / Cabinet strand edits.

## Epic disposition

### What happened

Per Bryan's explicit request, the lead closed `bob-cli-w9` this turn:

- A bead note records the supersession rationale and points at this report; the report
  is attached as a bead ref.
- `sase bead close bob-cli-w9 --force -R superseded -r …` swept the five in-progress
  phase beads (`bob-cli-w9.1`–`.5`) closed with the epic (closing never cascades
  without `--force`; `superseded` is the honest resolution — `done` would claim it
  shipped, `canceled` would hide that the product continues).
- Nothing from w9 landed: no w9 commits on bob-cli `master` (`c3340e04`) or
  bob-plugins `master` (`a20290fe`). Before re-implementing phases 1–2, check the
  killed agents' workspaces for reusable uncommitted work, but adopt it only through
  the successor's own phases and review.

### What remains for the successor

The successor plan must include an **Epic disposition** section (precedent:
`plan:202612/item_start_alias_restore.md` / `bob-cli-ud`) stating that `bob-cli-w9`
and its phases are closed as superseded and must not be reopened or re-closed, and
that `plan:202612/record_links.md` remains the design ancestor for phases 1–2. Once
the successor bead and plan exist, add the typed links (inverse `superseded-by` edges
are automatic):

```sh
sase artifact link add bead:<new-epic-id> supersedes bead:bob-cli-w9 \
  "Record refs respelled +stem (alias ,); # keeps record sections; cabinet phases carried over"
sase artifact link add plan:<new-plan-path> supersedes plan:202612/record_links.md \
  "Same feature; + sigil, record H2 routing, tag policies dropped"
sase bead note bob-cli-w9 "Successor: <new-epic-id> (<new-plan-path>)."
```

## Open questions with recommended defaults

1. **Record section bullets in this epic?** Default: **yes, full parity** (menu +
   commit, the one `!` phase). Alternatives: `menu_only` (no `!`) or defer — but
   deferring leaves the live phantom-drawer menu pointed at `mac_inbox` while `+`
   ships, which is the footgun Bryan already tripped on.
2. **Non-ref `+` tokens (`plus_non_ref`)?** Default: **prose** (A5). Alternative:
   keep today's refusal (grk).
3. **Album-wide section catalog in the `- #` menu?** Default: **no in v1** (latency);
   warm-cache follow-up.
4. **Cross-album `+album/stem`?** Default: **refuse and reserve the spelling**;
   revisit after real use.
5. **`@album,` → `@album+` parent-task rewrite?** Default: **unchanged** — it predates
   this feature and record routes use `/`.
6. **Obsidian-side `+` suggester in record bodies (w9 follow-up)?** Default: **keep as
   top follow-up** — now conflict-free since Obsidian has no native `+` suggester.
7. **Memory edits ([governing decisions and memory](#governing-decisions-and-memory))?** Default: **authorize via a plan memory decision** scoped to
   the named decision + glossary strands.

## Evidence base

Lead synthesis, 2026-12-09. Consolidates four independent reports — `__cdx`, `__cld`,
`__grk`, `__mus` in this directory — plus the lead's own verification probes, the
decisions roster, and the `bob-cli-w9` bead. Evidence base: bob-cli `master` at
`c3340e04` (installed `bob 0.8.0`, `grammar: 43`), bob-plugins `a20290fe`,
bob-mac-capture `1c3bfbaf`, live read-only probes against `~/bob`, and vault corpus
scans (311 record notes; 7,312 Markdown files).
