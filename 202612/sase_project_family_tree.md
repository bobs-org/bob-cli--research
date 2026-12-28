# Should every SASE project have a parent?

2026-12-28 · bead `bob-cli-19u` · follows `research:202612/bugyi_life_org_move.md`

> **Question:** Should SASE require every project to have a parent, ending at one `bugyi-life/life` repo? What is
> missing from the idea, and what are the biggest open questions?

## Short answer

- **Build the tree, but don't require it.** Make `parent` optional. A project without one hangs from the top. You still
  get one tree, and nothing breaks for people who use SASE with a single repo.
- **Keep linked repos as a separate idea.** 11 of your 13 linked repos would be children. The other two, `dotfiles` and
  `sase-bob`, are used across the tree and have no single right parent.
- **There are other benefits, but most are modest.** The best one is setting up a new machine from one list instead of
  registering each project by hand.
- **Fix project IDs first.** Today an ID contains the GitHub owner, so moving a parent would break its children's
  pointers to it. This is the same cause as `bob-cli-16j`.

## The tree you would get

```mermaid
---
title: "Where would each repo sit, and what doesn't fit?"
accTitle: "Proposed SASE family tree"
accDescr: "life is the private root. Under it are five private areas and the public dev area. Under dev are bob-cli, sase, sase-bob and fleet. fleet is private although its parent dev is public. Two links do not follow the tree. sase uses sase-bob, and every project uses the shared dotfiles repo."
config:
  layout: dagre
  flowchart:
    rankSpacing: 40
    nodeSpacing: 16
    wrappingWidth: 200
---
flowchart TD
  L["`**life**<br/>new root, private`"]
  A["`**body, cash, gtd,<br/>job, love**<br/>private`"]
  D["`**dev**<br/>public`"]
  F["`**fleet**<br/>private<br/>2 child repos`"]
  B["`**bob-cli**<br/>public<br/>2 child repos`"]
  S["`**sase**<br/>public<br/>6 child repos`"]
  SB["`**sase-bob**<br/>public`"]
  C["`**dotfiles**<br/>shared by every project`"]
  L --> A
  L --> D
  D --> F
  D --> B
  D --> S
  D --> SB
  S -.->|"uses"| SB
  A -.->|"use"| C
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class L,A,F risk
  class D,B,S,SB,C outcome
```

_Solid arrows are parents and dashed arrows are links. Two things don't fit a strict tree: repos shared across it, and
private repos (red) sitting under public ones (green)._

I placed the areas, `bob-cli`, `sase` and `sase-bob` where your vault puts their notes. The child repos are the ones
each project links today.

## Are linked repos really child repos?

Mostly. I checked every recorded time an agent opened another of your repos, 10,734 in all, against that tree:

| The opened repo was…             | Share |                        | Example                       |
| -------------------------------- | ----: | :--------------------- | ----------------------------- |
| a child                          |   84% | `█████████████████   ` | `bob-cli` → `bob-plugins`     |
| `dotfiles`, shared by everything |    7% | `█                   ` | `sase` → `dotfiles`           |
| a sibling                        |    6% | `█                   ` | `bob-cli` ↔ `sase`            |
| anywhere else                    |    3% | `█                   ` | `sase` → `bob-plugins`        |

`bob-cli` dominates that count. **Without it, only 63% of opens go to a child.** So a child can count as a link
automatically, but you still need a way to link everything else. Backstage, a catalog for software teams, makes the same
split: "part of" and "depends on" are different relations.

## What you're missing

1. **Your tree mixes public and private.** `dev` is public, but it would sit under a private `life` and above a private
   `fleet`. `nut`, `roost` and `CV` are public too, under private parents. So README tables need a rule: a public repo's
   table never names a private one. GitLab avoids the problem by not letting a project be more visible than its parent,
   a rule your tree already breaks.
2. **You already have this tree, in the vault.** When you tag a task `#agent`, sase-bob walks up the note's parents and
   uses the first one that names a SASE project. A second tree in SASE can disagree with it.
3. **SASE is public.** Someone who installs it for one repo shouldn't have to invent a `life` repo first.
4. **Parents won't always be there.** The Mac has only 2 of your 7 area projects. A missing parent should be a note in
   `sase doctor`, never a failed launch.
5. **Most children aren't registered SASE projects.** Of the 11 linked children, only `nut` is, and at least 4 have no
   SASE config to name a parent in. Making them all full projects would give each one its own set of sidecar repos.

## Is it worth it?

| Benefit                                | Worth  | Why                                                                                                                             |
| -------------------------------------- | ------ | ------------------------------------------------------------------------------------------------------------------------------- |
| Set up a machine from one list         | High   | The `bugyi-life` move needs 16 project registrations by hand; a tree lets one command do a whole branch                         |
| Linked repos get a clear meaning       | Medium | You'd know which 11 of 13 are children, and `dev` would gain links to its 4 child projects. You'd still write the entries: they hold the descriptions agents read |
| README family table                    | Medium | Cheap and clear. Show only the parent and children, so adding a repo touches two READMEs at most                                |
| Shared settings                        | Medium | 4 of your 7 area config files are identical (`body`, `cash`, `gtd`, `love`)                                                     |
| Privacy by branch                      | Medium | Your config lists by hand the notes that may never reach a public project. A tree could supply most of it, but `gtd` is a deliberate exception |
| View or prompt a whole branch          | Low    | For example, all work under `dev`. Nice, but nothing shows you need it yet                                                      |
| File bugs in the right project         | Low    | At most 19 of 697 open `bob-cli` task beads are about SASE's own code                                                           |
| Family table in memory files           | Skip   | Every agent would pay for it on every turn, and SASE already lists linked repos there                                           |

**One benefit needs no new feature.** Tasks under `mind` have no SASE project, so an `#agent` tag there is refused. Create
`life`, route the vault's `root` note to it, and it catches everything no other project claims.

## The biggest open questions

| #   | Question                                | My recommendation                                                                                                                 |
| --- | --------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| 1   | Is a missing parent an error?           | **No.** It hangs from the top. Maven does this: every project extends a built-in default parent unless it names another           |
| 2   | Does `parent` replace links?            | **No.** A child counts as a link; other links stay                                                                                |
| 3   | What passes from parent to child?       | **Nothing at first, then plain settings only.** Never commands, because SASE makes you trust those per project. Never visibility or memory |
| 4   | Which tree wins, the vault's or SASE's? | **SASE's for repos, the vault's for notes.** `sase bob` can warn when they disagree. SASE itself shouldn't need Bob               |
| 5   | Must a child be a full SASE project?    | **No.** A plain repo is fine, listed by its parent as it is today                                                                 |
| 6   | What is `life` for, besides being top?  | **The catch-all above.** SASE's hidden `home` project stays as it is, for work tied to a machine                                  |
| 7   | Where is the parent written down?       | **In the child's `sase.yml`, by project ID.** Plain repos stay listed by their parent. Then `dev` is the only public repo that names a private parent, and it reveals just `life` |

Questions 1 to 3 shape the design, so settle those first. The rest can wait until step 3 below.

## Recommended order

```mermaid
---
title: "In what order should this be built?"
accTitle: "Recommended build order"
accDescr: "First give projects a stable ID that survives a move, which removes the cause of bob-cli-16j. Then move the area repos and create life. Then add an optional parent, with a tree view and a README table. If the tree proves useful, add shared defaults. If not, stop there."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  A["`**1. Stable project ID**<br/>fixes the cause of bob-cli-16j`"]
  B["`**2. Move the area repos**<br/>and create life`"]
  C["`**3. Optional parent**<br/>tree view, README table`"]
  Q{{"`**Is the tree useful?**`"}}
  D["`**4. Shared defaults**<br/>plain settings only`"]
  X["`**Stop here**<br/>nothing to undo`"]
  A --> B
  B --> C
  C --> Q
  Q ==>|"Yes"| D
  Q -->|"No"| X
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  class A,B,C,D focus
  class Q decision
  class X muted
```

_Fix project IDs before the move, and add the tree after it. Because the parent is optional, you can stop after step 3
at no cost._

Step 1 changes what the last report suggested for `bob-cli-16j`: a repair moves old records to the new ID, while a stable
ID means they never need to move. Do both, because `fleet`'s records are already stuck.

## What I checked, and what I didn't

- **Repo opens:** counted from `sase repo log` for 11 projects, on apollo only. I left out sidecars and other people's
  repos. Agents that continue another agent's work can be counted twice.
- **Bug count:** a text search of open task beads, so treat 19 as rough.
- **SASE:** read at `ca13106c9f`, sase-bob at `957d0c5`. A search found no parent-project feature in SASE today.
- **Not done:** I built and changed nothing. I also didn't estimate the size of the SASE work; that needs a plan.

## Sources

- SASE docs: `docs/reference/config/repositories-behavior.md` and `files-and-merging.md`
- sase-bob: `src/bob_sase/scan.py`, for how a task finds its project
- `decisions:areas-hang-from-the-vault-root`, for how the vault picked its single root
- [Backstage relations](https://backstage.io/docs/features/software-catalog/well-known-relations),
  [Maven's POM introduction](https://maven.apache.org/guides/introduction/introduction-to-the-pom.html) and
  [GitLab visibility](https://docs.gitlab.com/user/public_access/)
