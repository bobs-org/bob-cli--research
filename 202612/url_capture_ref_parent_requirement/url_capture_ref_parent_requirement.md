# Require a parent for URL reference captures (`^require-target-file-for-url-capture`) — consolidated report

> **Research query:** Is completing the `^require-target-file-for-url-capture`
> task in `~/bob/bob.md` a good idea, and what is the best way to implement it?
> Critique the plan, say whether a different approach would be better, make and
> clearly call out any justified adjustments to its requirements, and end with a
> recommended solution.

![Infographic titled "Give new URL references a home": research verdict BUILD with revised requirements; today a bare URL silently files under mac_inbox; 44 of 45 recent web references already had an explicit parent; the proposed rule makes a new reference job name its parent with @route, @@route, or -r route and refuses the whole batch otherwise; a typed @mac_inbox file-later hatch stays while Google Keep, library hits, and plain URL tasks are unchanged; ship the Mac picker first, then bob-cli enforcement.](url_capture_ref_parent_requirement_infographic.png)

## Bottom line

**Verdict: BUILD — but not as written.**

All five researchers independently reached the same core position, and I
concur: **the intent is right and the work is small, but the literal spelling
("require an `@foo` token, panel-only") is
[wrong on four counts](#consolidated-requirements).** Build it as
[one always-on bob-cli planner refusal](#one-batch-level-planner-refusal-in-bob-cli)
that applies to every `bob capture` (panel and CLI alike), triggered only when
an item would **queue a new reference job** without a named parent, satisfied
by **any existing route spelling** (`@route`, `@@route`, `-r route`), with
Google Keep untouched and a typed `@mac_inbox` kept as a deliberate
["file it later" hatch](#typed-inbox-hatch). Pair it with a
[Mac-side parent picker](#bob-mac-capture-picker-that-ships-first) that ships
**first**.

This is a `feat(capture)!` policy change, not the `FIX` the task is typed as:
the existing Mac **File under** picker is
[working exactly as coded](#what-exists-today) — the product rule behind it
(Esc and every cheap key still file under `mac_inbox`) is what is wrong.

![Keep pull keeps its inbox default; a bob capture item that queues a new reference job must name a parent via existing route syntax; library hits and plain tasks are exempt; a typed inbox token remains a deliberate file-later hatch.](ref_parent_rule.png)

**Caption.** One refusal closes every hole: a queued reference from
`bob capture` names its parent or the whole batch refuses before anything is
written, while Keep pull, library hits, plain URL tasks, and the typed
file-later hatch all keep today's behavior. (Rendered 703.5 × 1130 px, fit
79.0%, Mermaid CLI 12.0.0 with the PDF-mirroring config; source
`ref_parent_rule.mmd`.)

## The task as written

> **Task as written** (`bob.md` `^require-target-file-for-url-capture`, created
> 2026-12-09, `[type:: FIX]`): "Start requiring `@foo` token with URL captures
> from the capture panel! URLs that are captured in Google Keep can keep using
> the [[gkeep_inbox]] area note, but URLs (which create ref notes) captured
> from the capture panel should be required to specify which area/project they
> belong to."

## What exists today

Everything in this section is verified.

- **A bare public URL is a reference capture.** It queues a durable ref job;
  a detached worker clips it into `ref/` with a reading task in the parent
  note (`decisions:references-are-ingested-at-birth`). With no route, the
  parent defaults to `mac_inbox` with `ref.parent.source = "default"` and the
  preview says `· file it later` (`src/native/capture/plan.rs:2722`-2769,
  `src/native/capture_language/draft.rs:1574`-1586, `docs/capture.md` "Saving
  links to your reading queue").
- **Parent provenance is already first-class.** `RefParentSource::{Explicit,
  Global, Default}` (`src/native/capture_language/model.rs:870`): inline
  `@route` or `-r` → explicit, draft-wide `@@route` → global, else default.
  Aliases canonicalize (`@bob-cli` → `bob`) via `parent_notes::resolve_parent`.
- **Queueable verdicts are a closed set.** `assign_ref_verdicts`
  (`plan.rs:2286`) classifies each URL once per batch; only `not_found`,
  `legacy`, and `unknown` queue a job (`plan.rs:2730`). `in_library`,
  `in_intake`, `clipping`, and `duplicate` write nothing.
- **The Mac File under picker is a soft ask with verified holes.** It is a
  synthesized inline completion anchored at the end of the draft while focus
  stays in the text editor (`CapturePanelModel.swift` `fileUnderCompletion`,
  ~28055): there is **no filter field — typing while it is open edits the
  URL**, not the list. It auto-opens only after a *successful* dry run with
  `placement == "queued"` (`maybeAutoOpenFileUnder`, ~28098), so a fast Return
  beats it. Esc records the URL and the next Return submits the silent default
  (~11099). Batches (`itemCount != 1`) never open it. `mac_inbox` is pinned
  right after last-used (`CaptureRefFileUnder.orderedTargets`), inboxes are
  eligible rows (`eligibleTargets` admits `"inbox"`), and `rememberRefParent`
  (~28135) persists *any* queued parent — including `mac_inbox` — as the next
  default-selected row. Every one of gem's five defect claims checked out in
  source.
- **The nearby precedents point both ways.** `bob ref create <URL>` already
  refuses without `-P` (since 2026-10). The hidden, capability-gated
  `--require-inbox-route-choice` guard (`src/native/capture/mod.rs:464`) is
  the panel-only-flag precedent. Keep pull has its own parent ladder (note
  `@route` → `-P` → TTY prompt → `gkeep_inbox`; `src/native/gkeep/pull.rs`)
  and never goes through `bob capture`.
- **The inbox-kind trap is real.** `capture-targets` marks only `mac_inbox`
  as `kind: "inbox"`; `inbox`, `gkeep_inbox`, `gmail_inbox`, and `meet_inbox`
  are area-typed notes and present as `kind: "area"`
  (`src/native/capture_targets.rs:510`-600). Only bob's `is_inbox_note`
  (`src/native/task_complete/successors.rs:425`, with an index-free fast
  path) classifies all five — Swift cannot do this on its own today.

## The evidence for building it

The vault data (gathered independently by cld, grk, and gem with immaterial
count differences, ~1,494–1,495 ref notes) tells one consistent story:

- **Explicit routing is already the habit.** Of 45 web-derived references
  born since 2026-09-15, 44 had an explicit parent at birth (cld). Across
  ~1,500 reference notes and 73 distinct parents, inbox-parented refs are
  ~0.2% (grk/gem). In the last 30 days, **zero** tasks were intentionally
  filed to `mac_inbox.md` (gem). The silent default is an accident path, not
  a used feature — so requiring a choice costs almost nothing.
- **The triggering incident (2026-12-09).** A capture-panel URL
  (`interoperable-context.org/en/letter`) was born in `mac_inbox` at 07:47
  despite File under existing; Bryan filed this very task at 07:49 and moved
  the reference to `sase_blog_v1_draft` at 07:50, a 5-file rewrite (gem's git
  reconstruction). Cost per miss is small (~3 minutes) but it recurs and
  relies on noticing.
- **The parent is behavior, not a label.** A reference lives where its
  reading task lives; the parent decides lanes, caps, Today, and where a
  failed clip's ⚠️ fallback task lands
  (`decisions:reference-parent-is-projected-eagerly`,
  `decisions:references-are-ingested-at-birth`). Birth is the cheapest moment
  to choose it.
- **Capture is the last attended path that still defaults.** `bob ref create`
  refuses without `-P`; Keep (unattended/mobile) legitimately defaults. The
  attended capture path is the odd one out (cld's symmetry argument).
- **Honest caveat (all reports):** the measured harm is one incident in ~2
  months, and GTD doctrine legitimately separates collection from filing. The
  benefit case is habit-shaping and friction-removal, not backlog relief —
  so keep the build small, and keep a deferral hatch
  ([below](#typed-inbox-hatch)).

## Where the five reports split and how I resolved each

| Question | cdx | cld | grk | mus | gem | Resolution |
| --- | --- | --- | --- | --- | --- | --- |
| Enforcement scope | Panel-only via hidden capability-gated flag | Always-on in planner, CLI included | Always-on | Opt-in `--require-ref-parent` flag, panel passes it | Always-on | **Always-on** (see [below](#enforcement-scope)) |
| Typed `@mac_inbox` | Allow, labelled hatch | Allow (strict variant noted) | Allow; picker omits inboxes | Refuse all inboxes | Refuse all inboxes via `is_inbox_note` | **Allow the typed hatch; picker omits all five inboxes** |
| `capture-parse` change | — | None (keep `source: "default"`) | None; grammar stays 43 | Add `needs: ["ref_parent"]` | Change to `source: "missing"`, bump grammar | **None: parse stays lexical and unchanged** |
| Mac UX | Tighten existing File under | Tighten; open from refusal; Mac ships first | Tighten; auto-open from parse; drop inbox rows | Picker from `needs` | Replace with filterable Route Picker Card | **Filterable card (recommended); tightened inline list is the acceptable cut** |
| Ship order | bob first (additive), app second | **Mac first**, then bob `!` | bob then Mac, one train day, as a pair | n/a (flag gated) | bob first (claims old-Mac safety via parse change) | **Mac first, then the bob `!`** |

### Enforcement scope

**Always-on beats both flag designs.** Three findings settle it: (1) gem's
blast-radius search (corroborated by my own grep of chezmoi; nothing in
bob-plugins or SASE hooks either) found **zero** scripts or agents that call
`bob capture` with a bare URL — the CLI "break" breaks nobody; (2) the
panel-only flag needs a positive capability handshake because an older bob
treats unknown flags as *task text* (`BobProcessClient.swift` warns exactly
this), which is real machinery spent protecting an unused path while leaving
the CLI hole open; (3) gem's vault-git archaeology shows "from the capture
panel" was added to the task wording to contrast desktop capture with mobile
Keep — not to carve the CLI out. One rule everywhere is simpler to state,
test, and document, and a plain `@route`/`-r` is something any CLI user can
type (unlike the inbox-route card answers that justified the existing hidden
flag).

### Typed inbox hatch

**The typed inbox hatch stays (3–2 call, and the deciding argument is
capture-safety).** The defect being fixed is the *silent* default, not
deliberate deferral. When Bryan genuinely doesn't know where a link belongs,
the alternatives to a hatch are an arbitrary wrong parent (a silent misfile,
strictly worse than an inbox he triages) or an abandoned capture (worst of
all — capture must never lose captures). The hatch must be *typed*
(`@mac_inbox`, `-r mac_inbox`, `@@mac_inbox`), which makes it a deliberate
act; the picker stops offering it (all five inbox files, via a new additive
`is_inbox` flag on `capture-targets`, because four of them masquerade as
areas), `rememberRefParent` stops persisting inbox parents, and
`capture-complete` stops ranking `mac_inbox` at row 0 in ref context. If
hatch abuse shows up in practice, tightening to gem's
`ref_parent_inbox_refused` is a one-line `is_inbox_note` check — cheap to
revisit, and far cheaper than discovering lost captures after shipping
strict. (`-R` remains the other escape: keep the URL as a plain inbox task
with no clipping.)

### Capture-parse change

**Parse stays untouched.** mus's `needs: ["ref_parent"]` is rejected on
grk's grounds: `capture-parse` is lexical and vault-free, so it cannot see
library verdicts, and the need would wrongly mark library hits incomplete.
gem's `{token: null, source: "missing"}` rename plus grammar bump is churn
with version-skew risk and no information gain — `source: "default"` already
states the lexical fact ("no route typed"); the *policy* change belongs in
planning. Grammar stays 43, `schema_version` stays 1, all JSON additions are
additive.

## Consolidated requirements

⚠️ marks a deliberate departure from the task as written.

- **R1 — The rule.** A `bob capture` item that would queue a reference job
  (`kind: ref`, verdict `not_found` | `legacy` | `unknown`) must carry a
  non-default parent source. Otherwise the **whole batch** refuses (capture
  is all-or-nothing): nothing written, no job staged, no worker launched.
  `--dry-run` and real submit refuse identically, so preview and submit never
  disagree.
- **R2 ⚠️ — Applies to every `bob capture`, not just the panel.** No hidden
  flag, no capability handshake. Keep pull is exempt by construction (it
  never calls `bob capture`).
- **R3 ⚠️ — Any existing parent spelling satisfies it.** Leading/trailing
  `@route`, draft-wide `@@route` (the natural bulk-paste answer), or
  `-r route`; aliases resolve as today. No new sigil, no literal-token check
  (`decisions:capture-sigils-say-where-what-how`).
- **R4 ⚠️ — A typed inbox is a legal, deliberate hatch** (source `explicit`
  or `global`). The picker and ref-context completion stop *offering*
  inboxes; invalid routes keep their existing refusals (`@root`, bank,
  albums, closed projects, `@missing`).
- **R5 ⚠️ — No-op items are exempt.** `in_library`, `in_intake`, `clipping`,
  and in-draft `duplicate` verdicts queue nothing and must not refuse —
  pasting a URL to ask "do I have this?" keeps working bare. When an explicit
  route *is* supplied on an unchanged item, still validate it so typos
  surface. Per cdx's probe finding, the check must bind to the item that
  actually queues: a route on a *later duplicate* of the same URL does not
  repair the earlier job-producing item, and deduplication itself does not
  change.
- **R6 — Everything else is untouched.** Keep pull (`gkeep_inbox` ladder),
  plain URL tasks (excluded hosts, URL + prose, Gmail URLs, `-R`), `%l`
  semantics (same parent rule as the plain URL), notebook/record/section
  routing (`decisions:notebook-routes-write-notes` — classify semantically,
  never regex for `http`), the job worker's legacy
  `parent.unwrap_or("mac_inbox")` spool fallback for pre-upgrade pending
  jobs, and `bob ref create`.
- **R7 ⚠️ — Esc never authorizes the default.** Esc dismisses the picker and
  keeps the draft; a subsequent submit meets the refusal again, with the
  draft preserved.
- **R8 — Contract hygiene.** `feat(capture)!` on the daily release train, no
  `Cargo.toml`/`CHANGELOG.md` edits, no new subcommand or public flag
  (`decisions:bob-cli-releases-ride-a-daily-train`, `cli_rules.md`). Additive
  JSON only. Zero keystroke-lane cost, stated with before/after benches
  (`decisions:capture-keystrokes-have-latency-budgets`) — the check reads
  verdicts the planner already computed.
- **R9 (nit).** The task is typed `FIX`; it is really a policy/feature
  change. No effect on the work.

[The duplicate-order diagram](#figure-duplicate-order) sets R5's two orderings
side by side: a route on a later duplicate leaves the earlier job-producing
item unrouted, while routing that first item satisfies the check.

<div id="figure-duplicate-order">

```mermaid
---
title: "Proposed: why does duplicate URL order matter?"
accTitle: "The job-producing URL must name its parent"
accDescr: "For a new queueable URL repeated twice, routing only the second occurrence leaves the first job without a named parent and the batch refuses. Routing the first lets the parent rule pass."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 20
    wrappingWidth: 230
---
flowchart TD
  subgraph BARE["Bare URL first"]
    direction TB
    B1["`**Same new URL twice**<br/>1: URL<br/>2: URL @route`"]
    B2["`**First item: default parent**<br/>Second item: duplicate`"]
    B3["`**Whole batch refuses**<br/>Nothing written`"]
    B1 -.->|"planner classifies"| B2
    B2 -.->|"named parent missing"| B3
  end
  subgraph ROUTED["Routed URL first"]
    direction TB
    R1["`**Same new URL twice**<br/>1: URL @route<br/>2: URL`"]
    R2["`**First item: explicit parent**<br/>Second item: duplicate`"]
    R3["`**Parent rule passes**<br/>First item queues`"]
    R1 -.->|"planner classifies"| R2
    R2 -.->|"named parent present"| R3
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class B1,B2,R1,R2 focus
  class B3 risk
  class R3 outcome
  class B1,B2,B3,R1,R2,R3 proposed
  style BARE fill:none,stroke:#3B78C2
  style ROUTED fill:none,stroke:#3B78C2
```

_For a new queueable URL, routing its first occurrence passes the parent rule; routing only a later duplicate leaves the batch refused._

</div>

## Recommended implementation

### One batch-level planner refusal in bob-cli

Immediately after `assign_ref_verdicts` (`plan.rs:525`) — in the planner so
dry-run and submit share it, in the same family as the
`require_inbox_route_choice` guard (`mod.rs:464`) but always on:

1. Collect every ref item with `ref_source == Default` and a queueable
   verdict. If any exist, return one
   `CaptureError::usage_code(message, "ref_parent_required")` with an
   additive payload mirroring `inbox_route_choice_required`
   (`output.rs:~8681`): per item — index, display URL, verdict, and an
   `insert_at` UTF-8 byte offset at the end of that item's line (null for
   template-expanded rows, so the Mac never splices into raw template text).
2. Teaching copy in the existing refusal style. Single item:
   *"example.com/essay would become a reference, which needs a home — add
   `@<area-or-project>`, type `@mac_inbox` to file it later, or use `-R` to
   keep it a plain task"*. Multiple items: list them and lead with
   *"`@@<route>` on its own line files them all"*. Never auto-rewrite to
   `@mac_inbox`.
3. Keep `capture-parse` byte-identical. Keep `RefParentSource::Default` (it
   still describes library hits and legacy jobs).
4. Add additive `is_inbox: bool` to `capture-targets` (computed once via
   `is_inbox_note`; marks all five inbox files) so the Mac can filter rows
   without growing inbox heuristics.
5. Filter inbox targets out of ref-context `capture-complete` row ranking
   (typed-prefix matches can still find them, consistent with the hatch).
6. Fix `listen_hint_for_unchanged` (`plan.rs:2715`) to omit `-P mac_inbox`
   when no route was typed.

### Bob Mac Capture picker that ships first

The bob refusal alone closes every *correctness* hole (fast Return, Esc,
batches, muscle memory) — the Mac work is UX. Recommended end state is gem's
**Return-triggered filterable Route Picker Card** (modeled on
`CaptureInboxRouteChoiceCard`/`RefsReparentCard`), because the current inline
list's inability to filter by typing is a verified defect (typing corrupts
the URL) and every other Bob picker filters by typing:

1. Trigger from facts bob already emits — parse `mode == "ref"`,
   `ref_parent.source == "default"`, single queueable item — **and** from a
   `ref_parent_required` refusal, so it works against both old and new bob.
   Present the refusal as "still choosing", not a red preview failure, while
   the card is open.
2. Card pool: cached `capture-targets` filtered to areas/projects with
   `!is_inbox` (older-bob fallback: drop `kind == "inbox"` plus
   known-inbox routes). Order: last-used non-inbox parent, then cache order,
   alias-aware. Dedicated filter field gets focus; typing filters, never
   edits the URL.
3. Single URL: accept splices ` @<route>` (canonical route) and refreshes or
   submits per the existing chord semantics. Multi-URL: step per item at
   bob's `insert_at` offsets with apply-to-all, and never auto-insert a
   draft-wide `@@` into a mixed draft (it would reroute unrelated tasks —
   cdx and gem independently).
4. Esc dismisses without choosing; submit re-surfaces the choice; the draft
   is never cleared. `rememberRefParent` skips inbox parents and ignores a
   stale persisted `mac_inbox`.
5. Invert the existing `CaptureFileUnderPanelTests` assertions (bare-URL
   auto-open rows, Esc-keeps-default headline); update `docs/capture-panel.md`
   and the Mac protocol doc; gate on exact-SHA macOS CI.

**Acceptable scope cut:** keep the inline File under list but retrigger it
from parse/refusal, drop inbox rows, stop persisting inbox last-used, and let
Esc + submit land on the refusal. This loses type-to-filter but preserves all
correctness properties. Do **not** cut
[the bob-cli refusal](#one-batch-level-planner-refusal-in-bob-cli) — a
Mac-only block violates `decisions:mac-capture-is-a-thin-client` and leaves
the Esc/race holes open.

### Ship order and version skew

Resolved: Mac first. Verified in source: today's auto-open requires a dry run
that *succeeded* with `placement == "queued"` — once bob refuses, that trigger
can never fire.
[The refusal-recovery diagram](#figure-refusal-recovery) shows why the order
matters: today's Mac only displays the coded refusal, while the updated Mac
would open the Route Picker Card and keep the draft on Esc.

<div id="figure-refusal-recovery">

```mermaid
---
title: "Proposed parent refusal: can Mac recover?"
accTitle: "Why the Mac picker ships before the new bob rule"
accDescr: "Old Mac needs a successful queued dry run to open its picker, so a new bob refusal leaves a visible error. Updated Mac opens the route picker from the refusal, preserves the draft on Escape, and asks again on submit."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 12
    wrappingWidth: 170
---
flowchart TD
  REF["`**bob refuses**<br/>Reference parent required`"]
  subgraph OLD["Current Mac + proposed bob"]
    direction TB
    TRIGGER["`**File under stays closed**<br/>Trigger needs successful dry run`"]
    ERROR["`**Visible coded refusal**<br/>No silent inbox capture`"]
    TRIGGER -.->|"shows refusal"| ERROR
  end
  subgraph NEW["Updated Mac + proposed bob"]
    direction TB
    CARD["`**Route Picker Card**<br/>Refusal opens a choice`"]
    ROUTE["`**Named parent added**<br/>Canonical @route`"]
    DRAFT["`**Draft preserved**<br/>Parent still missing`"]
    CARD -.->|"accept route"| ROUTE
    CARD -.->|"Esc"| DRAFT
  end
  REF -.->|"current Mac"| OLD
  REF -.->|"updated Mac"| NEW
  DRAFT -.->|"submit again"| REF
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class REF,TRIGGER,ERROR risk
  class CARD,DRAFT focus
  class ROUTE outcome
  class REF,TRIGGER,ERROR,CARD,DRAFT,ROUTE proposed
  style OLD fill:none,stroke:#C0392B
  style NEW fill:none,stroke:#3B78C2
```

_Mac ships first so a new bob refusal opens a parent choice; old Mac instead shows a coded refusal without its picker._

</div>

So the ship order is:

1. **Mac lands and releases first.** The new trigger/card is additive and
   harmless against today's bob (behaves like today, minus inbox rows).
2. **bob-cli `!` rides the next train.** New Mac + new bob is the full flow;
   old Mac + new bob (if someone lags) degrades safely to a visible coded
   refusal — never a silent inbox capture.

### Tests that earn their keep

bob-cli (`tests/cli/capture/ref.rs` has ~19 `mac_inbox` happy-path mentions
to invert): bare URL refuses in dry-run and real mode with the code, payload,
no job file, byte-identical vault; `URL @sase` / `@sase URL` / `@@sase` /
`-r sase` / `URL @mac_inbox` all queue with correct source; all four no-op
verdicts pass bare; explicit-route typo on an unchanged item still errors;
duplicate ordering (bare-then-routed refuses, routed-then-bare passes);
multi-URL batch refuses once listing every item and `@@route` fixes it; mixed
task+URL batch refuses whole; `%l` follows the rule; template-row URLs follow
the rule; `-R` stays an inbox task; `@nope` stays the resolver error; Keep
pull still defaults; legacy pending jobs still drain. Mac: trigger from parse
and from refusal; filter typing never edits the URL; inbox rows absent;
Esc-then-submit shows the refusal, draft intact; multi-URL stepping and
apply-all splice at the reported offsets; skew cases (old bob, new bob, stale
target cache, Return before analysis settles). Latency benches before/after
on both repos.

### Docs

Contracts changed, so these docs change in the same change-set:
`docs/capture.md` (bare-URL table row, "Saving links to your reading queue" —
the `mac_inbox` default and `· file it later` happy path become the hatch
line — refusal-code list), `docs/guides/save-link-to-reading-queue.md` (its
first example is exactly the form that will now refuse),
`docs/reference/capture-syntax.md`, `docs/reference/json-outputs.md`, clap
help in `src/native/capture/cli.rs`, and the Mac-facing protocol doc (File
under paragraph: Esc no longer keeps the default; list omits inboxes). While
in there, fix the pre-existing `docs/ref.md` URL-routing wording that
contradicts the code on `@@route`/`-r` for references (cdx). Read
`sase memory read docs` first per `sase/memory/docs.md`.

### Memory and follow-ups

After landing, propose (through `/sase_memory_write`) one decisions strand —
working title **"Queued capture refs name their parent"** — recording: the
rule (R1–R7), the rejected alternatives (Mac-only check, hidden/opt-in flags,
`needs: ["ref_parent"]`, auto-insert last-used, banning the typed hatch, a
new sigil, smarter silent defaults), the cost (one CLI `!`; bulk pastes need
`@@`), and reopen conditions (inbox-parented births become common via hatch
abuse; a new unattended capture client appears; Bryan wants one-token CLI
inbox dumps back). The same record retroactively documents the October "J3"
prompt-vs-default asymmetry that was never written down (the `bob-cli-5y.12`
PROPOSED FOLLOW-UP can be closed by it).

### Size

Two phases in one epic: Mac ~1 small phase (small–medium if the filterable
card is built), bob-cli ~1 small–medium phase (the refusal is ~40 lines; the
bulk is test inversion and docs). One train day for the `!`.

## Open questions with a recommended default for each

1. **[Typed inbox hatch](#typed-inbox-hatch)** — *Default: allow*
   `@mac_inbox`/`-r mac_inbox`/ `@@mac_inbox` (and the other four inbox
   files) as explicit file-later parents, with all inboxes removed from the
   picker and ref-context completion ranking. Strict alternative
   (`ref_parent_inbox_refused` via `is_inbox_note`) is a one-line tightening
   to apply later if the hatch gets abused.
2. **[CLI scope](#enforcement-scope)** — *Default: always-on*,
   `bob capture '<bare URL>'` refuses everywhere, marked `feat(capture)!`.
   Fallback if Bryan wants the terminal default kept: mus/cdx's panel-passed
   guard flag with a positive capability advert — workable but more machinery
   protecting a path no script uses.
3. **[Mac UX scale](#bob-mac-capture-picker-that-ships-first)** — *Default:
   filterable Route Picker Card* (fixes the verified type-to-filter defect,
   handles multi-URL via `insert_at`). Cut: tightened inline File under
   (correctness identical, worse ergonomics).
4. **[Ship order](#ship-order-and-version-skew)** — *Default: Mac release
   first, bob `!` on the next train.* Shipping both the same day is acceptable
   if coordinated; never ship the bob `!` to a Mac still gating auto-open on
   `placement == "queued"`.
5. **First-run ergonomics** — *Default:* with no last-used parent, the picker
   opens on the first non-inbox target and type-to-filter carries it;
   document `⌘↩`/`⌃↩` on the selected row as the one-chord path.

## Inputs and provenance

Lead researcher synthesis, 2026-12-09. Inputs: five independent swarm reports
(`__cdx`, `__cld`, `__grk`, `__mus`, `__gem`, in this directory) plus my own
verification pass over bob-cli `master` (post-`3e99c5f8`), Bob Mac Capture
`master`, the decisions roster, and the live code paths every contested claim
rests on. Where the reports disagreed I re-read the code myself before picking
a side; every resolution
[above](#where-the-five-reports-split-and-how-i-resolved-each) is marked.

- Five swarm reports in this directory (each states it did not read the
  others). grk's two rendered figures (`file_under_holes.png`,
  `parent_by_entry.png`) moved here with its report.
- My verification pass (2026-12-09, read-only): bob-cli
  `src/native/capture/plan.rs` (verdicts, `plan_ref_item`, listen hint),
  `src/native/capture/mod.rs` (guard precedent),
  `src/native/capture_language/model.rs`, `src/native/capture_targets.rs`
  (inbox-kind trap), `src/native/task_complete/successors.rs`
  (`is_inbox_note`); bob-mac-capture
  `Sources/CaptureCore/CaptureRefFileUnder.swift` (eligible kinds, pinned
  `mac_inbox`, `shouldAutoOpen`) and
  `Sources/BobMacCapture/CapturePanelModel.swift` (completion synthesized at
  draft end with editor focus, dry-run-gated auto-open, Esc dismissal,
  `rememberRefParent`); chezmoi grep for scripted `bob capture` callers
  (none); decisions roster via audited memory read, governing records as
  cited inline; task block and context in `~/bob/bob.md`.
- Consolidated figure `ref_parent_rule.mmd` authored for this report and
  render-verified (PNG reviewed against the reader question; dimensions and
  fit measured per the PDF recipe).
