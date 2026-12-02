# Does epic `bob-cli-sz` conflict with the type-lead plan?

**Date:** 2026-12-02
**Question:** Does `bead:bob-cli-sz` (Go To moves to `\`, the item-start `#` alias moves to `/`) conflict with `plan:202612/type_expansion_types_the_lead.md`? Should Bryan be worried?
**Scope:** epic plan `plan:202612/backslash_goto_slash_item_start.md`, bob-cli `3acab485`, bob-mac-capture `54b02898`, and CI on both.
**Governing decisions:** `decisions:capture-type-expansion-types-the-lead`, `decisions:capture-expands-unique-type-prefixes`, `decisions:mac-capture-is-a-thin-client`.

---

## Bottom line

> **The plans don't conflict. The real problem is that the lead fix is red on CI.**

| Question | Answer |
| --- | --- |
| Do the plans contradict each other? | **No.** The epic was planned *after* the lead fix landed, and it builds on that fix. |
| Does any behavior change? | **Only the key.** The lead comes from `/` `f` instead of `\` `f`. On a blank panel, `\` `f` will open Go To. |
| Should you worry? | **About CI, not the plans.** The Mac lead commit doesn't compile. So the lead fix can't be used on the Mac yet, and the epic's Mac phase can't pass its macOS gate. The fix is one word, tracked as `bead:bob-cli-t0`. |

---

## 1. The epic was built on top of the lead fix

```mermaid
---
title: "The epic was planned on top of the landed lead fix"
accTitle: "Timeline of the type-lead fix and the bob-cli-sz epic"
accDescr: "The lead plan was approved and landed in both repos before the epic was approved; the epic builds on it, while the lead fix's red CI blocks the epic's Mac phase gate."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  P1["`**06:32 · Lead plan approved**<br/>type_expansion_types_the_lead`"]
  L1["`**07:14 · Lead fix lands**<br/>bob-cli 3acab485 · Mac 54b02898`"]
  CI["`**07:23 · CI goes red**<br/>Mac build error · bob-cli fmt diff`"]
  E1["`**07:34 · Epic approved**<br/>bob-cli-sz cites the lead decision`"]
  PH1["`**Phase 1 · running**<br/>bob-cli grammar and rewrite`"]
  PH2["`**Phase 2 · waiting**<br/>Mac Capture, must pass macOS CI`"]
  P1 --> L1
  L1 ==>|"epic builds on it"| E1
  L1 -->|"fails CI"| CI
  E1 --> PH1
  PH1 -->|"unblocks"| PH2
  CI -.->|"blocks its gate<br/>(bead bob-cli-t0)"| PH2
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class P1,L1 outcome
  class E1,PH1,PH2 focus
  class CI risk
```

*Figure 1. Both halves of the lead fix landed 20 minutes before the epic was approved. The epic builds on them. The lead fix's red CI (dotted) is the only thing in its way. Times are EST on 2026-12-02.*

Three pieces of evidence:

- **Order.** Plan commits and bead timestamps show the lead plan approved at 06:32, both halves landed at 07:14, and the epic approved at 07:34. Phase 1 started at 07:36.
- **It cites the lead decision.** The epic lists `decisions:capture-type-expansion-types-the-lead` as a governing decision: "unique-prefix type expansion and lead typing work unchanged after a `/` opener (`/` `f` → `#fix Fix ▌`)". Its acceptance criteria require that "a blank `/` opens the type menu and types configured leads."
- **Its code map comes from after the lead fix.** The epic points the Mac worker at `CapturePanelModel.swift` lines 9792, 11264, 11300, 12662, and 14903. Those are the `scopeToken == "//"` lines *after* `54b02898`. Before that commit they were lines 9653 through 14764.

## 2. What changes for you: the key, not the lead

```mermaid
---
title: "On a blank capture panel, the epic swaps which key reaches the lead"
accTitle: "Blank-panel keystrokes before and after bob-cli-sz"
accDescr: "Today backslash then f types #fix Fix and slash then f opens Go To. After the epic, slash then f types #fix Fix and backslash then f opens Go To."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart LR
  subgraph TODAY["Today"]
    direction TB
    TA["`**Type** \ **then** f`"] -->|"alias types #,<br/>f expands"| TL["`**#fix Fix ▌**<br/>type + lead`"]
    TB["`**Type** / **then** f`"] -->|"whole-draft claim"| TG["`**Go To · Tasks**<br/>query f`"]
  end
  subgraph AFTER["After bob-cli-sz"]
    direction TB
    AA["`**Type** / **then** f`"] -->|"alias types #,<br/>f expands"| AL["`**#fix Fix ▌**<br/>type + lead`"]
    AB["`**Type** \ **then** f`"] -->|"whole-draft claim"| AG["`**Go To · Tasks**<br/>query f`"]
  end
  TODAY ~~~ AFTER
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class TA,TB,AA,AB muted
  class TL,AL outcome
  class TG,AG focus
  style TODAY fill:none,stroke:#6B7280
  style AFTER fill:none,stroke:#3B78C2
```

*Figure 2. The lead behavior survives unchanged. Only the opener key moves from `\` to `/`. Typing `\` `f` out of habit opens a Go To picker instead.*

- The lead logic doesn't care which key opened the menu. Bob's `auto_apply` and `lead` fields describe the `#f` draft, not the alias that typed the `#`.
- The landed decision record never names an opener key, so it stays accurate after the epic.
- **Habit cost.** After the epic ships, `\f` opens Go To with the query `f`. It's only a picker, so nothing is captured by mistake. You'll just retype a few times while you adjust.

## 3. Where the two touch the same code

| Surface | Lead fix (landed) | Epic `bob-cli-sz` | Clash? |
| --- | --- | --- | --- |
| Mac `CapturePanelModel.swift` | Expansion arm, ~L4150–4750 and ~L16160–16240 | Go To and alias sites, L9784–14903 and L23072–23097 | ✅ Different regions |
| Mac `CaptureKeyCommandRouter.swift` | Routing context L286, armed keys L839–870 | Go To continuation, ~L1588–1604 | ✅ Different regions |
| bob-cli grammar and wire | No change | Go To claims, rewrite, `GRAMMAR_REVISION` → 42 | ✅ The lead fix changed no wire |
| bob-cli tests | `complete_task_types.rs` (`#w`, `#b`) | `goto`, `note_goto`, `rewrite`, `alias_tip` | ✅ Different files |
| Mac fixtures | `auto-apply-*-write` and `-leadless` (these type `#` directly, no alias) | Rewrite and Go To fixtures | ✅ Different files |
| bob-cli `docs/capture.md`, "Type leads:" paragraph | Added the expansion sentence; kept "type `\` to open the menu" | Step 7 changes that sentence to `/` | ⚠️ Same paragraph, but the edit is intended |
| Mac `docs/capture-panel.md`, type-lead bullet | Still says "`\` opens the menu" | Step 6 covers "the alias line" | ⚠️ Confirm this line gets flipped |
| Memory | New record `capture-type-expansion-types-the-lead`; old record superseded in part | Edits only 3 glossary strands; cites the new record | ✅ Consistent |

## 4. What to actually worry about

| | Issue | What it breaks | Status |
| --- | --- | --- | --- |
| 🔴 | **The Mac lead commit doesn't compile.** `applyTypeExpansionTab()` binds `guard let arm`, then assigns to `arm.leadApplied…` (`CapturePanelModel.swift:4642–4644`). The fix is `guard var arm`. macOS CI run `46879130990`. | The lead fix can't be used on the Mac. Epic phase 2's required macOS gate can't go green. | Filed as `bead:bob-cli-t0` (ready). |
| 🟠 | **The bob-cli lead test isn't rustfmt-clean.** `tests/cli/capture/complete_task_types.rs:178,194`; reproduced locally. | `just lint` fails. | Included in `bob-cli-t0`. |
| 🟠 | **Older failures sit right on phase 1's files.** `rewrite_draft_leaves_backslash_directive_alias_literal` and `alias_tip::…negative_corpus` were already failing before the lead fix (CI on `78fea3fa`). | Phase 1 rewrites these exact tests, so it has to separate this old breakage from its own. | Noted on `bob-cli-sz` by agent `1iw--1` at 08:14. |
| 🟡 | **One epic test step predates the lead fix.** Mac step 5 says "then a lead via `/` `f` Tab". Under the lead decision, a unique `f` already lands `#fix Fix ▌`, and Tab then does nothing. | Only a test that asserts an in-between `#fix ▌` state would fail. The end state is the same. | Worth knowing during phase 2. |

The other red jobs on bob-cli master predate both pieces of work and already have beads: `meet_route` needs pandoc (`bob-cli-sy`), and clippy fails on `collapsible_if` (`bob-cli-sb`).

## What to do

1. **Fix the red build before phase 2 starts:** `guard var arm` in the Mac repo, then `just fmt` in bob-cli (`bob-cli-t0`). Phase 2 is still waiting on phase 1, so there is time. Agent `1iw--1`, which descends from the agent that landed the lead fix, is active and may fix it first. If it does, close `bob-cli-t0`.
2. **Change neither plan.** The epic already depends on the lead fix and keeps its behavior.
3. **Get ready for the key swap.** Once the epic ships, `/` `f` types `#fix Fix ▌` and `\` opens Go To.
