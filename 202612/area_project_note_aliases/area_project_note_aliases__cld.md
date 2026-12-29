# Should area and project notes have aliases?

2026-12-28 · bead `bob-cli-19x` · follows `research:202612/sase_project_family_tree.md` and the `sase-26v` report on leaf
projects

> **Question:** Is it a good idea to give area and project notes aliases through a frontmatter field? Are there blockers
> or big open questions?

## Short answer

- **Yes, and you already have it.** The field is `project_name_aliases`. Bob has read it since 9 October, and two notes
  use it: `bob` answers to `bob-cli`, and `fleet` answers to `tailnet`.
- **One blocker: ordinary capture ignores it.** `@bob-cli Fix it` creates a new `bob-cli.md` instead of using `bob.md`.
  This happened in your vault on 12 December. The fix is already filed as `bob-cli-6g`.
- **An alias picks the note, not the repo.** With `roost` as an alias of `dev`, the task lands in `dev.md`, but its agent
  starts in `dev` and isn't told you meant `roost`. You still need leaf projects for that.
- **Your public `life` repo needs one decision first.** It could end up collecting tasks that no other project claims,
  in public.

I read your question as: "let `dev.md` list names like `roost`, so anything addressed to `roost` finds `dev`."

## What works today

```mermaid
---
title: "Where does a task for “bob-cli” go today?"
accTitle: "How Bob handles an alias today"
accDescr: "bob-cli is an alias of bob. Picking it from the @ menu, saving a link, or tagging a Google Keep note all reach bob.md. Typing it in full on an ordinary task skips the alias and creates a new note, bob-cli.md."
config:
  layout: dagre
  flowchart:
    rankSpacing: 34
    nodeSpacing: 14
    wrappingWidth: 170
---
flowchart TD
  N["`**bob-cli**<br/>an alias of bob`"]
  A["`**Pick it**<br/>from the @ menu`"]
  B["`**Save a link**<br/>@bob-cli plus a URL`"]
  C["`**Tag in Keep**<br/>#+bob-cli`"]
  D["`**Type it on a task**<br/>@bob-cli Fix it`"]
  OK["`**bob.md**<br/>the note you meant`"]
  BAD["`**bob-cli.md**<br/>a new, stray note`"]
  N --> A
  N --> B
  N --> C
  N --> D
  A --> OK
  B --> OK
  C --> OK
  D -->|"alias ignored"| BAD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class N,A,B,C,D focus
  class OK outcome
  class BAD risk
```

_Three ways of using an alias reach the right note. Typing it in full on an ordinary task doesn't._

| Where you use the alias                                       | What happens                               | How I know        |
| ------------------------------------------------------------- | ------------------------------------------ | ----------------- |
| Picked from the `@` menu                                      | Works: Bob inserts the note's real name    | Tested            |
| Saving a link: `@bob-cli https://…`                           | Works                                      | Tested            |
| Matching a note to its SASE project, for `#agent`             | Works                                      | Tested            |
| Google Keep, Google Calendar, `bob ref create -P`             | Works                                      | Bob's own tests   |
| Gmail                                                         | Works                                      | Bob's docs        |
| **A task or bullet: `@bob-cli Fix it`, `@@bob-cli`, `--route`** | **Creates a stray note, with no warning** | Tested            |
| Adding to, moving or finishing a task: `@bob-cli+some-task`   | Refused, and nothing is written            | Tested            |
| An Obsidian link: `[[bob-cli]]`                               | Not covered; Obsidian has its own `aliases` | Obsidian's docs  |

On 12 December, a task typed to `bob-cli` made a one-line `bob-cli.md`. The alias had been on `bob.md` for two months. The
task was moved to `bob.md` about 12 minutes later.

## What an alias would do for `roost`

| Setup                                                | Mac and athena, where `roost` is a SASE project | apollo, where it isn't          |
| ---------------------------------------------------- | ----------------------------------------------- | ------------------------------- |
| `roost` is an alias of `dev`                         | starts in `dev`, never told "roost"             | same                            |
| …and the task came from Keep, which adds `+roost`    | starts in `roost`                               | refused: unknown project        |
| `roost` has its own note under `dev`                 | starts in `roost`                               | starts in `dev`, without saying so |
| Leaf project (proposed in the `sase-26v` report)     | starts in `dev` with `roost` open               | same                            |

So the two ideas fit together: **the alias says which note owns `roost`, and the leaf setting says how its agent starts.**

An alias has one more benefit. Today, `sase bob add` can't file a `roost` bead without being told which note to use. With
the alias, it picks `dev` by itself.

**You've tried this before.** `tailnet` was an alias of `dev` from 17 October until 25 December, when it got its own note,
`fleet`. That suggests a simple rule:

```mermaid
---
title: "Should this name be an alias or its own note?"
accTitle: "Alias or own note"
accDescr: "If the name is another name for the same thing, make it an alias. If not, and its repo is private while the note's project is public, give it its own note. If not, and it has a steady stream of tasks, give it its own note. Otherwise use an alias and name the repo in the task text."
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 40
    wrappingWidth: 230
---
flowchart TD
  Q1{{"`**Same thing,<br/>another name?**`"}}
  Q2{{"`**Private repo,<br/>public project?**`"}}
  Q3{{"`**Many tasks<br/>of its own?**`"}}
  A1["`**Alias**<br/>bob-cli is bob`"]
  N1["`**Own note**<br/>fleet, under dev`"]
  N2["`**Own note**<br/>parent stays dev`"]
  A2["`**Alias**<br/>and say “roost” in the task`"]
  Q1 -->|"Yes"| A1
  Q1 -->|"No"| Q2
  Q2 -->|"Yes"| N1
  Q2 -->|"No"| Q3
  Q3 -->|"Yes"| N2
  Q3 -->|"No"| A2
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  class Q1,Q2,Q3 decision
  class A1,A2 outcome
  class N1,N2 focus
```

_Use an alias for a second name, or for a side project too small for its own note. A private repo needs its own note when
the parent's project is public, because the parent's beads are public too._

By that rule, `roost` and `nut` can be aliases of `dev`: only two open tasks name each one. Skip `actstat`, which no open
task names, and `snipstop`, which you plan to move to `sase-org`.

## Blockers

| #   | Blocker                                         | Why it matters                                                                  | What to do                                               |
| --- | ----------------------------------------------- | ------------------------------------------------------------------------------- | -------------------------------------------------------- |
| 1   | Ordinary capture ignores aliases                | Each new alias is another way to create a stray note                            | Do `bob-cli-6g` first. Until then, pick from the `@` menu |
| 2   | `life` is public, and `root` may become `life`  | Tasks no other project claims would go to `life`, and its beads would be public | Make `life`'s sidecar repos private                      |

**More on `life`.** You're right that a public repo can contain private ones, and `bugyi-life/life` is public. That settles
where repos sit in the tree. It doesn't settle where tasks go. Bob walks up from a task's note until a name matches a SASE
project. Once the root note is called `life` and `life` is a SASE project, everything unclaimed matches it:

| Task in          | On apollo      | On the Mac     | Protected by your private list?        |
| ---------------- | -------------- | -------------- | -------------------------------------- |
| `mind`           | goes to `life` | goes to `life` | **No**                                 |
| `gtd`            | goes to `gtd`  | goes to `life` | **No** (you left it out on purpose)    |
| `cash`           | goes to `cash` | goes to `life` | Yes, so it's refused, not published    |

The family-tree report suggested `life` as a catch-all, but it assumed `life` would be private.

## Open questions

| #   | Question                                             | My recommendation                                                                                              |
| --- | ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- |
| 1   | When should an alias beat creating a new note?       | **Always, unless a note with that exact name exists.** Links already work this way                             |
| 2   | Should Bob remember the name you typed?              | **Yes, for agent tasks,** by adding `+roost` as Keep does. Otherwise show "via alias roost" in the preview     |
| 3   | Use Obsidian's `aliases` field instead?              | **No.** It's for link text, and only 1 of your 132 area and project notes has it. A route needs to be unique   |
| 4   | Should SASE read these aliases, so `+roost` works?   | **No.** SASE is public and shouldn't need Bob. Use leaf projects                                               |

Question 2 is the one to think about. Adding `+roost` keeps your meaning, but it's refused on any machine where `roost`
isn't a SASE project. Leaf projects would remove that problem.

## What I'd do

1. **Finish `bob-cli-6g`,** using the answers to questions 1 and 2. It's sized large, because about 30 source files turn a
   route into a file name.
2. **Make `life`'s sidecar repos private** before you register it as a SASE project.
3. **Then add `roost` and `nut` to `dev.md`:**

   ```yaml
   project_name_aliases:
     - roost
     - nut
   ```

4. **Build leaf projects separately,** if you still want `+roost` to work.

## What I checked, and what I didn't

- **Capture:** run with `bob` 0.10.0 on a small scratch vault. I only read your real vault.
- **Agent routing:** I ran sase-bob's own routing code (`957d0c5`) with made-up tasks and each machine's project list. The
  lists for athena and apollo come from the earlier reports. The Keep row comes from reading the code and docs.
- **Task counts:** a text search of top-level notes, so treat them as rough.
- **Not done:** I changed no behavior, and I didn't re-run Bob's tests.

## Sources

- bob-cli at `74e19a01e`: `docs/projects.md` ("External Names"), `docs/gkeep.md`, `docs/gmail.md`,
  `src/native/parent_notes.rs`
- Tests: `tests/gkeep_list.rs`, `tests/gcal_notes.rs`, `tests/cli/highlights/create.rs`
- sase-bob: `src/bob_sase/scan.py`, `src/bob_sase/capture.py`, `src/bob_sase/sase_block.py`
- Bead `bob-cli-6g`; `decisions:areas-hang-from-the-vault-root` and `decisions:mac-capture-is-a-thin-client`
- [Obsidian: Aliases](https://obsidian.md/help/aliases)
