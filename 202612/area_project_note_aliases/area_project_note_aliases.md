# Should Bob area and project notes have frontmatter aliases?

2026-12-29 · bead `bob-cli-19x` · follows `research:202612/sase_project_family_tree.md` and
`research:202612/bugyi_life_org_move.md`

> **Question:** Is it a good idea to give area and project notes aliases through a frontmatter field? Are there blockers
> or major open questions to answer first?

## Short answer

- **Yes — for a second name for the same work, and Bob already has the field.** The frontmatter (settings block at the
  top of a note) key is `project_name_aliases`, shown as **Capture names** in Bob's property-card editor. Two of your
  132 top-level area and project notes already use it: `bob.md` (`bob-cli`) and `fleet.md` (`tailnet`).
- **No — don't list separate side projects like `roost` or `nut` as aliases on `dev.md`.** An alias only picks which
  note holds the task; it does not tell an agent which repository you meant, and if `dev` is absent on a machine,
  `sase-bob` falls back through `dev.md`'s aliases in order — silently sending an unrelated `dev` task into `roost`.
- **Two blockers come first:**
  1. **Ordinary task capture ignores aliases** ([`bob-cli-6g`](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-6g/README.md),
     open, sized large, not started). Typing `@roost Fix it` still creates a stray `roost.md`.
  2. **Public `bugyi-life/life` is now one step from catching unclaimed tasks.** Now that the vault root is `life.md`
     (renamed from `root.md` on 29 December), registering `life` as a SASE project will route `mind` and `gtd` tasks on
     this Mac straight to that public repo for direct work and plans — even if `life`'s sidecar repos (the extra repos
     holding beads, plans, research, and agent logs) are private. **Proposed fix:** skip the vault root during automatic
     agent routing.

## When to use an alias — and when not to

Apply one test: **can Bob safely forget which name you typed?**

- If **yes** — synonyms or past names for the same work (`bob-cli` for `bob`, `tailnet` for `fleet`) — use
  `project_name_aliases`.
- If **no** — a distinct repository like `roost` where "Fix the lid timer" loses its target once filed in `dev.md` —
  keep the repo name in the task, give it its own note under `dev`, or choose its SASE project explicitly.

```mermaid
---
title: "When should a name be a note alias?"
accTitle: "Choosing between a note alias, a task mention, a separate note, or an explicit SASE project"
accDescr: "Three yes-or-no questions decide how to handle a name. If Bob can safely forget which name you typed because it names the same work, use project_name_aliases. Otherwise, if agents should run in that repo's own SASE project, write +project in the sase block. If not, give recurring work its own note under dev with sase_project set to dev and agent_instructions, or mention the repo in a dev task for occasional work."
config:
  layout: dagre
  flowchart:
    rankSpacing: 34
    nodeSpacing: 28
    wrappingWidth: 230
---
flowchart TD
  Q1{{"`**Same work,<br/>second name?**`"}}
  Q2{{"`**Run in its own<br/>SASE project?**`"}}
  Q3{{"`**Recurring work<br/>under dev?**`"}}
  A1["`**Note alias**<br/>project_name_aliases<br/>e.g. bob-cli on bob`"]
  A2["`**Explicit +project**<br/>Write +roost in<br/>the sase block`"]
  A3["`**Own note under dev**<br/>sase_project: dev plus<br/>agent_instructions`"]
  A4["`**Mention in task**<br/>@dev Fix lid timer<br/>in roost`"]
  Q1 -->|"Yes"| A1
  Q1 -->|"No"| Q2
  Q2 -->|"Yes"| A2
  Q2 -->|"No"| Q3
  Q3 -->|"Yes"| A3
  Q3 -->|"No"| A4
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  class Q1,Q2,Q3 decision
  class A1 outcome
  class A2,A3,A4 focus
```

_Use `project_name_aliases` only when the typed name carries no extra repository choice. For separate repos, either name
them in the task, give them their own note under `dev`, or target their project with `+project`._

**Why side projects break as aliases on `dev.md`.** Without an explicit `+project` in a task's `sase` block (the fenced
recipe attached to an `#agent` task), `sase-bob` walks the task's `parent_chain` — the note plus each `parent:` up to
the vault root — and checks four signals per note in order: `bob_sase.routes` override, `sase_project:`, the note's
stem, then each entry of `project_name_aliases`. On a machine where `dev` is not registered, a plain `dev.md` task falls
through to `dev.md`'s aliases and silently routes to `roost` simply because `roost` comes before `nut`.

A dedicated `roost.md` under `dev` avoids both problems:

```yaml
sase_project: dev
agent_instructions:
  - "Open bbugyi200/roost and work there."
```

In testing, a task in that note carries the repo instruction into the agent prompt, routes to `dev`, and stops loudly
(`sase_project_unknown`) if `dev` is missing. One small trade-off: `sase bob add` (which creates a Bob task for an
existing bead) matches both `dev.md` and `roost.md` for `dev` beads, so you pass `--note dev` or `--note roost`.

## Blockers

### 1. Ordinary capture ignores aliases (`bob-cli-6g`)

Bob already honors `project_name_aliases` across most surfaces, but typing an alias directly on an ordinary task still
creates a stray note:

| Surface | What happens today | How verified |
| --- | --- | --- |
| `@` route menu (`bob capture-complete`) | **Works** — matches alias, inserts real stem (`@dev`) | Scratch vault (`bob` 0.10.0+353) |
| Saving a URL (`@roost https://…`) | **Works** — files reading task under `dev.md` | Scratch vault |
| Google Keep (`#+alias`), GCal, Gmail, `bob ref -P` | **Works** — resolves through `resolve_parent` | Source & tests |
| Agent routing (`sase-bob`) & `sase bob add` | **Works** — matches aliases after stem | Simulated with `sase-bob` |
| **Ordinary task (`@roost …`, `@@roost`, `--route roost`)** | **Creates a stray `roost.md` with no warning** | Scratch vault |
| Existing-task edit (`@roost+task-id`) | **Refused** — `note does not exist` | Scratch vault |
| Obsidian `[[wikilinks]]` | **Separate** — uses Obsidian's own `aliases` field | Obsidian / vault check |

The 29 December rename of `root.md` → `life.md` (`decisions:vault-root-file-is-configured`) shows the same sharp edge on
a real rename: `@life` is refused because `life.md` is the vault root, while `@root` now creates a stray `root.md`
because `life.md` lists `org` and `root` only in Obsidian's `aliases` field, which Bob capture does not read.

**Action:** Land [`bob-cli-6g`](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-6g/README.md) (plus
Bob Mac Capture preview parity, per `decisions:mac-capture-is-a-thin-client`) before adding more aliases. Until then,
pick alias matches from the `@` menu rather than typing them verbatim.

### 2. Public `bugyi-life/life` will catch unclaimed tasks once registered

Public repos **can** contain private child repos — having public `bugyi-life/life` sit above private area repos works
fine for repository layout. The blocker is **vault-to-SASE task routing**, which is now one step away from tripping:

- On 29 December, `root.md` became `life.md` (`vault.root_file: life`). Live `bob agents requests` chains on this Mac
  already end at `life.md` (for example `bob → dev → life` and `dev → life`).
- Today this Mac has five SASE projects (`dev`, `fleet`, `roost`, `bob-cli`, `sase`) and no `life`, so `mind`, `gtd`,
  and `cash` tasks refuse safely with `no_route`.
- The moment `bugyi-life/life` is registered as a SASE project, `sase-bob`'s `route_request` matches `life.md` at the
  end of `parent_chain`. On this Mac (where `allow_public: true` and `private_sources` is `[body, cash, gtd_daily, job,
  love]`):
  - **`cash`** (and `body`, `gtd_daily`, `job`, `love`) is blocked by `private_sources` for public stores.
  - **`mind` and `gtd` are not in `private_sources`** (`gtd` is omitted on purpose so GTD tasks can target public
    projects), so both become launchable in public `life`.
- **Making `life`'s sidecar repos private does not fix this.** In `sase-bob`'s `visibility.py` (`MODE_STORES` and
  `VisibilityResolver`), private sidecars make only `research` (`beads`, `research`, `agents`) count as private; both
  `direct` (`#agent`) and `plan` (`#plan`) also include `primary`, so public `bugyi-life/life` still marks them public.
  (Worse, private sidecars would let `cash` pass the `research` check into `life`.)

```mermaid
---
title: "What happens when public life is registered?"
accTitle: "Current routing through life.md versus proposed vault-root skip"
accDescr: "On the Mac today, mind, gtd, and cash walk up to the vault root life.md. Under current routing, registering public bugyi-life/life catches all three: mind and gtd launch in public life for direct work and plans even with private sidecars, while cash is refused by private_sources on public stores. Under the proposed fix, routing skips the vault root, so all three stop safely at no_route while explicit +life still works."
config:
  layout: dagre
  flowchart:
    rankSpacing: 32
    nodeSpacing: 16
    wrappingWidth: 210
---
flowchart TD
  subgraph PROP["Proposed (skip vault root)"]
    direction TD
    U2["`**Unclaimed areas**<br/>mind, gtd, cash`"]
    R2["`**life.md**<br/>proposed kind: root`"]
    OK["`**Safe no_route**<br/>explicit +life still works`"]
    U2 -.->|"parent walk"| R2
    R2 -.->|"skipped"| OK
  end
  subgraph TODAY["Current routing (walks life.md)"]
    direction TD
    U1["`**Unclaimed areas**<br/>mind, gtd, cash`"]
    R1["`**life.md**<br/>vault root (kind: note)`"]
    LEAK["`**Launches in public life**<br/>direct & plan count primary`"]
    HOLD["`**Refused (private_source)**<br/>blocked on public stores`"]
    U1 -->|"parent walk"| R1
    R1 -->|"mind, gtd<br/>(not listed)"| LEAK
    R1 -->|"cash<br/>(private_sources)"| HOLD
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class U1,R1,HOLD,U2 focus
  class LEAK risk
  class R2 focus
  class R2 proposed
  class OK outcome
  class OK proposed
  style TODAY fill:none,stroke:#C0392B
  style PROP fill:none,stroke:#2E7D4F
```

_Left: registering public `life` turns `life.md` into a catch-all that launches `mind` and `gtd` in public `life` for
direct work and plans even when sidecars are private. Right (proposal): skipping the vault root in `route_request` keeps
unclaimed areas unrouted while leaving explicit `+life` available._

**Proposed fix:** Skip the vault root during automatic `route_request` routing before registering `bugyi-life/life`.
`bob-cli` already skips the vault root when collecting `agent_instructions` (`is_vault_root_path` in
`src/native/agents/requests/instructions.rs`), while `parent_chain` still includes `life.md` (currently as `kind:
"note"`) for breadcrumbs like `in bob ‹ dev ‹ life`. Tagging the vault root as `kind: "root"` in `bob agents requests`
(matching `decisions:vault-root-file-is-configured`) and having `sase-bob`'s `route_request` skip `kind == "root"` fixes
the leak cleanly across any configured `vault.root_file`. Also add `mind` to `private_sources` if `mind` tasks should
never reach any public project.

## Open questions and recommendations

| # | Open question | Recommendation | Why |
| --- | --- | --- | --- |
| 1 | What should an alias do — just rename a note, remember a child repo under `dev`, or pick a separate SASE project? | **Just another name for the same note.** | Keeps note filing separate from repo/project selection and avoids silent misrouting when `dev` is missing. Use a dedicated note (`sase_project: dev` + `agent_instructions`) for recurring child-repo work and explicit `+project` to run in another SASE project. |
| 2 | In `bob-cli-6g`, when should an alias beat creating a new note? | **Always, unless a note with that exact stem already exists.** | Matches `resolve_parent` (exact stem → unique alias → refuse on duplicates → create only for unknown names) across `@route`, `@@route`, `--route`, `@route+id`, and Mac Capture previews. |
| 3 | Should ordinary capture auto-insert `+<alias>` on `#agent` tasks (like Google Keep does)? | **No.** Show `via alias <name>` in dry-run/preview instead. | Auto-inserting `+roost` forces agents into `roost` instead of `dev`, fails on machines without `roost`, and breaks historical renames like `tailnet` on `fleet.md` (which has no `sase_project:`). |
| 4 | Should Bob read Obsidian's `aliases` field instead of `project_name_aliases`? | **No.** | Obsidian's `aliases` is for display links and is not unique (only 1 of 132 area/project notes sets it, and `life.md` lists `org` and `root` there). `project_name_aliases` is already validated for conflicts and stem shadowing. |
| 5 | Should SASE read Bob's note aliases so `+roost` resolves automatically? | **No.** | SASE is public and should stay independent of the Bob vault; SASE has its own project aliases if needed. |
| 6 | How should public `bugyi-life/life` be kept from catching unclaimed tasks? | **Proposal: skip the vault root in `route_request`.** | Private sidecars do not protect `direct` or `plan` modes, and the vault root is already `life.md`. |

## Recommended next steps

1. **Before registering `bugyi-life/life` as a SASE project:** implement the proposed vault-root skip in `bob-cli`
   (`kind: "root"` on the vault root in `parent_chain`) and `sase-bob` (`route_request` skips `kind == "root"`), and
   decide whether `mind` belongs in `private_sources`.
2. **Land `bob-cli-6g`** using the recommendations in questions 2 and 3 (exact stem → unique alias → refuse duplicates →
   create new; no automatic `+<alias>` insertion).
3. **Keep `project_name_aliases` narrow:** use it for genuine second names and renames (like `bob-cli` → `bob`,
   `tailnet` → `fleet`), not for bundling separate side projects onto `dev.md`.

## What I tested, and what I did not

- **Verified live on this Mac (29 Dec 2026):**
  - Read-only vault scan (`~/bob`): confirmed `vault.root_file: life`, `life.md` frontmatter (`aliases: [org, root]`),
    132 top-level area/project notes, only `bob.md` (`bob-cli`) and `fleet.md` (`tailnet`) using
    `project_name_aliases`, 0 using `sase_project:`, and 1 using Obsidian `aliases:`.
  - Read-only live `bob agents requests -f json` (`bob 0.10.0+353.g78fd7e2`): confirmed real chains end at `life.md`
    (`kind: "note"`).
  - Scratch vault (`BOB_DIR` + `BOB_CONFIG_FILE` with `vault.root_file: life`): verified `@roost`, `@@roost`, and
    `--route roost` create stray `roost.md`; `@roost https://…` routes to `dev.md`; `@roost+id` refuses;
    `bob capture-complete` on `@roost` replaces with `dev` (`match_kind: "alias"`); `@life` refuses as vault root while
    `@root` creates stray `root.md`.
  - `sase-bob` (`54071b5`) executed directly against scratch-vault `bob agents requests` and `bob capture-targets` JSON:
    verified `route_request`, `VisibilityResolver` (`MODE_STORES`), `qualify_exposure` (with Mac's actual
    `private_sources` and `allow_public: true`), missing-`dev` alias fallback (`dev.md` → `roost`, while `roost_note.md`
    with `sase_project: dev` refuses cleanly), and `choose_note` (`sase bob add`).
  - Source inspection: `bob-cli` (`24a0c6e2b`) `parent_notes.rs`, `agents/requests.rs`, `agents/requests/instructions.rs`,
    `vault_root.rs`, `gkeep/route.rs`, `props/contract/settings.rs`; `sase-bob` (`54071b5`) `scan.py`, `visibility.py`,
    `sase_block.py`, `capture.py`, `mirror.py`.
  - Both Mermaid figures rendered with `@mermaid-js/mermaid-cli@12.0.0` under the PDF-mirroring config (`93.3%` and
    `79.5%` fit) and visually inspected.
- **Not tested:** No real agent was launched, no real bead/report publication was run, and other machines (`athena`,
  `apollo`) were not queried live. No code, config, memory, or vault notes were modified during research.
