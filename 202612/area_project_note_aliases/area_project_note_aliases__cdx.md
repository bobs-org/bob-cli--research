# Should Bob area and project notes have aliases?

**Yes for a second name for the same work. I’d skip listing every side project on `dev.md`.**
Bob calls this setting **Capture names**. The field is `project_name_aliases` in the frontmatter
(settings at the top of a note). Two notes use it. `bob.md` lists `bob-cli` and `fleet.md` lists `tailnet`.

**Can Bob safely forget which name you typed?** If “fix the lid timer” needs the word `roost` to tell an agent
which repository to open, keep that word in the task or give the work its own note.

## One name, two decisions

`@roost` tells Bob where to file a task. `+roost` tells SASE where to start an agent. A note alias
doesn’t redefine `+roost` or combine two repositories’ instructions. Keep SASE independent of the vault.

```mermaid
---
title: "What if dev.md lists roost as an alias?"
accTitle: "Three ways to use roost as a Bob note alias"
accDescr: "Typing an ordinary task creates a stray roost.md. Choosing the menu match and tagging a Keep note both file in dev.md. With both projects enabled, only Keep's explicit project sends the agent to roost."
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 16
    wrappingWidth: 188
---
flowchart TD
  T["`**Type @roost**<br/>on a task`"]
  M["`**Search @roost**<br/>Pick dev in the menu`"]
  K["`**Google Keep**<br/>#+roost ##`"]
  S["`**roost.md**<br/>Stray file`"]
  D["`**dev.md**<br/>No project specified`"]
  E["`**dev.md**<br/>Asks for roost`"]
  A["`**Agent in dev**<br/>No mention of roost`"]
  B["`**Agent in roost**<br/>Refused if missing`"]
  T -.->|"misses alias"| S
  M -->|"inserts @dev"| D
  K -->|"saves +roost"| E
  D -->|"default"| A
  E -->|"explicit choice"| B
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class T,M,K focus
  class S risk
  class D,E,A,B outcome
```

_Both the menu and Google Keep reach `dev.md`, but only Keep’s agent request (`##`) specifies `+roost` here._

**The blocker for typed aliases is [bob-cli-6g](https://github.com/bobs-org/bob-cli--beads/blob/main/pages/bob-cli-6g/README.md).**
I reproduced the stray file. A URL with the same alias reached the intended note. For now, pick from the
menu or type the real name. In both preview and save, I’d prefer an exact valid note name, then a unique
alias. Stop on duplicates. Create a note only for a new name.

**Another risk affects unrelated tasks.** Without an explicit project, the Bob–SASE integration checks
the task’s note, then its parents. On each it tries configured overrides, `sase_project`, the filename,
then aliases in order. That’s how `bob.md` finds `bob-cli`. On a simulated machine missing `dev`,
a generic `dev` task went to `roost` just because it came before `nut` in the list.

## What should a shortcut do?

**The only big choice is whether the shortcut should change projects.** I’d keep that explicit.
Automatically adding `+roost` defeats the goal of starting in `dev` and fails where `roost` is unavailable.

| Goal | Use |
| --- | --- |
| Another name for the same work | A unique entry like `project_name_aliases: [bob-cli]`. Keep Obsidian’s `aliases` for links. |
| Occasional work on a different repo | `@dev Fix the lid timer in roost` |
| Start in `dev` every time but work on `roost` | A `roost.md` area or project under `dev` with these settings |
| Run in `roost` itself | Explicit `+roost` in the task’s SASE instructions |

```yaml
sase_project: dev
agent_instructions:
  - "Open bbugyi200/roost and work there."
```

In my test the task carried the instruction and selected `dev`, stopping if `dev` was missing.

One trade-off involves `sase bob add`, which finds a note for a SASE task. The alias alone lets it file
`roost` work in `dev.md`. The separate note above gives `dev` work two matches, so choose with
`--note dev` or `--note roost`.

## Can a public parent have private children?

**Yes. Keep the public `bugyi-life/life` parent separate from Bob’s task routing.** Leave the special,
taskless `root.md` in place, with no route to `life`. In simulation, registration alone left unmatched
requests without a destination. Replacing `root` with `life` routed them to the public project instead.

Routing isn’t publication. Private sidecars (extra repos for agent output) passed the privacy check for
research alone. Direct work and plans still counted the public main repo. For private work, choose a private
project and list the source note in `private_sources`. A separate note alone gives no privacy guarantee.

---

**Checks · 28 Dec 2026.** Read-only vault inventory, Bob `0.10.0+342.ga754ce9` in a scratch vault, mock Keep
input and [sase-bob routing, task text and visibility](https://github.com/bobs-org/sase-bob/tree/957d0c5218ea0c677f8d5e24a754de962ed4cae6/src/bob_sase)
with the Mac’s project list and simulated alternatives. No agent launch or publication test.
See [external names](https://github.com/bobs-org/bob-cli/blob/74e19a01ee8c121fe27f89ca8b15f10bd087bf2f/docs/projects.md#external-names-project_name_aliases),
[agent instructions](https://github.com/bobs-org/bob-cli/blob/74e19a01ee8c121fe27f89ca8b15f10bd087bf2f/docs/agents.md#agent-instructions)
and `decisions:vault-root-is-path-canonical`.
