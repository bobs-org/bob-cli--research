# Should the area repos move to the `bugyi-life` organization?

2026-12-28 · bead `bob-cli-19s`

> **Question:** How much work is it to move every `bbugyi200` repo that matches an area or project note, plus its SASE
> sidecar repos, to the new `bugyi-life` organization? Is it a good idea?

## Short answer

- **Yes, it's a good idea, but don't start yet.** Fix `bob-cli-16j` first. Until then, each project you move can't
  publish new agent pages.
- **7 area repos and 36 sidecar repos would move.** `dev` also has 2 private backup copies of old sidecars, which I'd
  leave where they are. Counting those, it's 38 sidecars.
- **GitHub is the small part.** The transfers are 43 API calls, and none of these repos has settings that need
  rebuilding.
- **sase is the big part.** It treats a repo with a new owner as a new project, so each project has to be registered
  again on every machine that has it: 16 registrations in all.

## What would move

| Area      | Visibility | agents | beads | plans | research | attachments<br/>(private) | attachments<br/>(public) | Sidecars |
| --------- | ---------- | :----: | :---: | :---: | :------: | :-----------------------: | :----------------------: | -------: |
| `body`    | private    |   ●    |   ●   |   ●   |    ●     |             ●             |                          |        5 |
| `cash`    | private    |   ●    |   ●   |   ●   |    ●     |             ●             |                          |        5 |
| `dev`     | public     |   ●    |   ●   |   ●   |    ●     |             ●             |            ●             |        6 |
| `fleet`   | private    |   ●    |   ●   |   ●   |    ●     |             ●             |                          |        5 |
| `gtd`     | private    |   ●    |   ●   |   ●   |    ●     |             ●             |                          |        5 |
| `job`     | private    |   ●    |   ●   |   ●   |    ●     |             ●             |                          |        5 |
| `love`    | private    |   ●    |   ●   |   ●   |    ●     |             ●             |                          |        5 |
| **Total** | **7 area repos** |  7  |   7   |   7   |    7     |             7             |            1             |   **36** |

No project note has a matching repo under `bbugyi200`. The closest cases stay put:

- **`bob` and `sase`** already live in `bobs-org` and `sase-org`.
- **`actstat`, `toobig` and `symvision`** come up in two sase sub-project notes, but they are standalone tools. If they
  ever move, `sase-org` fits better. Including them would add 3 repos and 7 sidecars.
- **`mind` and the smaller areas** have no repo.

## What breaks

```mermaid
---
title: "What happens if a repo moves to bugyi-life today?"
accTitle: "Effects of moving one area repo"
accDescr: "Moving a repo to the new organization has two effects. On GitHub, old links redirect, which is fine while the old name stays unused. In sase, the project gets a new key because the key is built from owner and repo. That stops new agent pages from publishing and makes sase reject old artifact links, both tracked in bob-cli-16j and not fixed. It also pauses epic recovery, which has a repair command."
config:
  layout: dagre
  flowchart:
    rankSpacing: 30
    nodeSpacing: 20
    wrappingWidth: 260
---
flowchart TD
  M["`**Move owner/repo**<br/>bbugyi200 to bugyi-life`"]
  G["`**GitHub**<br/>redirects old links`"]
  K["`**sase**<br/>builds a new project key`"]
  G1["`**Works**<br/>while old names stay unused`"]
  R["`**Epic recovery pauses**<br/>a repair command exists`"]
  P["`**Agent pages stop,<br/>old links rejected**<br/>no fix yet`"]
  M -->|"web and git links"| G
  M -->|"key = owner + repo"| K
  G --> G1
  K -->|"repairable"| R
  K -->|"bob-cli-16j"| P
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class M,G,K focus
  class G1,R outcome
  class P risk
```

_GitHub redirects the old links. The trouble is in sase, where a new owner means a new project key and two kinds of
published records still carry the old one._

This isn't a guess. Renaming `tailnet` to `fleet` on 25 December changed that project's key in the same way:

| After the `fleet` rename                               | Status today                                       | Would this move hit it?                 |
| ------------------------------------------------------ | -------------------------------------------------- | --------------------------------------- |
| New agent pages can't publish                          | **Open**, `bob-cli-16j` (large)                    | Yes, every project with published pages |
| Old artifact links rejected (all 330 in `fleet`)       | **Open**, `bob-cli-16j`                            | Yes                                     |
| Epic recovery stopped                                  | Fixed: `sase bead doctor --fix-recovery-identity`  | Yes, so run the repair in each project  |
| Old bead IDs don't resolve from other projects         | Open, `bob-cli-16t`                                | No, because the project names stay the same |

## How much work

| Piece                | Size       | What it involves                                                                                          |
| -------------------- | ---------- | --------------------------------------------------------------------------------------------------------- |
| Fix `bob-cli-16j`    | **Large**  | A sase repair that moves published pages and links to the new key                                           |
| Re-register projects | **Large**  | 7 on athena, 7 on apollo, 2 on the Mac. For each: let agents finish, move the checkout, repoint it, register it |
| Transfer on GitHub   | Small      | 43 calls. No webhooks, deploy keys, Actions secrets, Pages sites or open issues                              |
| Update references    | Small      | Repo links in 4 area notes, some READMEs, and the `alertctl` default path. Redirects cover the other links  |

**The best yardstick is `fleet`.** One project with 5 sidecars took about 41 hours from pickup to verified, including
waiting for running agents to finish. GitHub renamed all six repos within 12 seconds. This move is simpler per project
because no names change, but there are seven projects. Plan it as an epic, not a single task.

## Is it a good idea?

**For**

- These 43 repos are a quarter of the 172 on your account, mixed in with old forks and coursework. An organization
  separates them.
- It matches `bobs-org` and `sase-org`, and gives your parent-repo idea (`bugyi-life/life`) a home.
- Access can be managed in one place.

**Against**

- You gain no GitHub features. Your account and the organization are both on the free plan, so private repos still
  can't have protected branches. You lose none either.
- All the cost is in sase, and you'd pay it again if you ever changed the owner a second time.

So the benefit is tidiness and structure, with no deadline. That makes waiting for the fix cheap.

## Recommended order

```mermaid
---
title: "In what order should the seven projects move?"
accTitle: "Recommended rollout order"
accDescr: "Fix bob-cli-16j first. Then move gtd as a pilot. If its agent pages, links and launches work, move body, cash, job and love, then dev and fleet last. If the pilot fails, fix the cause and check again before moving more."
config:
  layout: dagre
  flowchart:
    rankSpacing: 28
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  A["`**1. Fix sase**<br/>bob-cli-16j`"]
  B["`**2. Pilot: gtd**<br/>1 repo, 5 sidecars`"]
  Q{{"`**Pages, links and<br/>launches work?**`"}}
  X["`**Fix the cause**<br/>move nothing else`"]
  C["`**3. body, cash, job, love**<br/>4 repos, 20 sidecars`"]
  D["`**4. dev, then fleet**<br/>2 repos, 11 sidecars`"]
  A --> B
  B --> Q
  Q -->|"No"| X
  X -->|"check again"| Q
  Q ==>|"Yes"| C
  C --> D
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class A,X risk
  class Q decision
  class B,C,D focus
```

_Fix sase, prove the move on `gtd`, then do the rest. `gtd` is the safest pilot because its agents repo has only its
first commit. `dev` and `fleet` go last because they have the most history and are also on the Mac._

**Settle your parent-repo design before step 1.** If sase is going to require a parent for every project, that is the
time to give projects an ID that doesn't include the owner. That would remove the cause of `bob-cli-16j`, not just
repair it, and make later moves cheap.

## Three rules for the move

1. **Never reuse an old name.** GitHub deletes a redirect for good once a new repo takes the old name. sase can do this
   by accident: `bbugyi200/bob-cli--plans` and three more were created on 2 September, though `bob-cli` moved to
   `bobs-org` in June. athena still has a `bob-cli` checkout pointing at the old owner, which is the likely cause. So
   repoint or remove every old checkout.
2. **Move a project's sidecars together with its repo**, while none of its agents are running.
3. **Set the organization's default repo permission to "No permission" before inviting anyone.** It is "Read" now, so a
   new member could read every private repo.

## What I checked, and what I didn't

- **Counts and settings:** read from the GitHub API today. `bugyi-life` is empty and you are its admin, so no names
  clash.
- **sase behavior:** `sase project add bbugyi200/bob-cli --check` still offers to create a separate project,
  `bob-cli_1`, instead of following the redirect. The check behind `bob-cli-16j` is still in sase at `3ac0a510de`.
- **Not tested:** I transferred nothing. I also couldn't read the GitHub plugin's source, because apollo is just under
  sase's 20 GiB free-space minimum for new clones. The pilot covers that gap.

## Sources

- [Transferring a repository](https://docs.github.com/en/repositories/creating-and-managing-repositories/transferring-a-repository)
  and [GitHub's plans](https://docs.github.com/en/get-started/learning-about-github/githubs-plans)
- `plan:202612/tailnet_to_fleet.md`, the runbook to adapt for each project
- Beads `bob-cli-15w` (the `fleet` rename), `bob-cli-16j`, `bob-cli-16t` and `bob-cli-17k`
- sase: `src/sase/agents_sync/v2_manifest_io.py`, `src/sase/bead/recovery_rekey.py` and commit `9a0afe815f`
- `decisions:areas-hang-from-the-vault-root`, for which notes count as areas
