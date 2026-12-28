# Do we need DEPENDS ON / BLOCKS when we have LINKS / LINKED FROM?

2026-12-28 · bead `bob-cli-19t`

> **Question:** Is it necessary or useful to keep a separate depends on / blocks pair of task sub-bullets, when the
> links to / linked from pair could do the job with a special "depends on" label?

## Short answer

**Keep the separate pair.** It isn't strictly necessary, since a label could be made to block a task. It is clearly
useful, and merging would make things worse:

- **They mean different things.** A dependency decides whether you can work on a task now. A link records how two tasks
  are related.
- **Merging saves almost nothing.** It would remove 12 of the 266 relationship lines on your open tasks.
- **Merging makes blocking easier to break.** One badly typed label could keep a real dependency from taking effect.

**One change is worth making:** Bob should stop accepting "depends on" as an ordinary link label. Today it accepts the
label and blocks nothing.

## Same words, different result

I captured the same task twice in a scratch vault, once with a "depends on" label and once with a real dependency.

**As a link label** (`~dev:alpha||"depends on"`), Gamma stays Ready even though Alpha is open:

```markdown
- [ ] #task Alpha ^alpha
	- 🪢 **LINKED FROM:** [[#^gamma]] (depends on)
- [ ] #task Gamma ^gamma
	- 🪢 **LINKS:** depends on [[#^alpha]]
```

**As a dependency** (`&dev:alpha`), Gamma is Blocked until Alpha closes:

```markdown
- [ ] #task Alpha [id:: dev__alpha] ^alpha
	- 🧱 **BLOCKS:** [[#^gamma]]
- [?] #task Gamma [dependsOn:: dev__alpha] ^gamma
	- ⛓️ **DEPENDS ON:** [[#^alpha]]
```

(Created dates and Gamma's own `[id::]` are trimmed.)

## Why a label is the wrong home

### 1. A dependency is a state, and a link is a record

| | DEPENDS ON / BLOCKS | LINKS / LINKED FROM |
| --- | --- | --- |
| **Question it answers** | Can I work on this now? | How are these two related? |
| **Effect on the task** | Blocked while the other task is open | None, unless the label has a configured effect |
| **When it acts** | The whole time | At one moment, such as when the other task closes |
| **Wording** | Fixed | Free text you can rename, reverse, or hide |
| **What the mirror lists** | Open tasks that are waiting | Every linked task, open or closed, plus text mentions |

Links carry a simple promise: apart from a few labels with configured effects, adding, removing, or renaming one never
changes a task's status. A blocking label would end that promise for the whole line.

### 2. There is little clutter to remove

A merge saves a line only when one task has both kinds. That is rare.

![Stacked bars of open tasks. Authored line: 92 have only a dependency line, 3 have both, 40 have only a link line. Generated mirror: 44 have only BLOCKS, 9 have both, 66 have only LINKED FROM.](depends_on_line_vs_relation_label_overlap.png)

### 3. "What am I holding up?" would get harder to answer

On open tasks, all 65 BLOCKS entries point to open tasks that are waiting. Of the 105 LINKED FROM entries, 70 come from
tasks that are already closed. In one mirror, the few entries that need action would sit among history. One open task
has 1 waiting task and 7 linked ones.

### 4. One bad label could keep a dependency from working

Bob leaves a whole LINKS line alone if any part of it is malformed. I tested a line with a bad label, `see (maybe)`:

| Setup | Result |
| --- | --- |
| Real dependency on its own line, bad label on the LINKS line | Still Blocked ✅ |
| "depends on" and the bad label on one LINKS line | Bob makes no change for the line, so a dependency there would not be applied ❌ |

A task can also hold only one link to any other task. With a merge, "depends on" and "inspired by" could not both point
at the same task without changing that rule.

## The best case for merging

Labels already do real work. `starts after` holds back an agent, and `closed after` closes a task. A blocking label
would be one more effect, with one idea to learn instead of two.

That argument is fair, but those labels act at a single moment or hold only the agent, and the task itself stays Ready.
Blocking has to stay correct all the time, in every list. To make a label that safe, Bob would have to fix its spelling,
protect it from renaming, sort it apart in the mirror, and stop other labels from breaking it. That rebuilds the
separate line inside the shared one, after migrating 393 stored dependencies.

The simplicity is better delivered in the interface, and much of it is there already. Capture treats `&`, `*`, `~`, and
`~~` as one family, and `⌃B` / `⌃L` in the Task Card switch a pair between a dependency and a plain link.

## What to do

1. **Keep both pairs** as they are.
2. **Reserve the dependency words as link labels:** "depends on", "blocks", "blocked by", and "waits on". Bob should
   refuse them and point to `&` or `*`. Bob already asks for a description the first time you use a new label, but `||`
   skips that. I filed this as `bob-cli-19w`.
3. **Choose between them with one question:** must this task wait?

```mermaid
---
title: "Which line should hold this connection?"
accTitle: "Choosing between Depends On and Links"
accDescr: "If the task must wait for the other one, use Depends On, which blocks it. If it only cares when the other one ends, use a Links label such as starts after or closed after. Otherwise use a plain or descriptive link, which changes nothing."
config:
  layout: dagre
  flowchart:
    rankSpacing: 30
    nodeSpacing: 34
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Must this task wait?**`"}}
  Q2{{"`**Should the other task's<br/>ending trigger something?**`"}}
  DEP["`**DEPENDS ON**<br/>Task is Blocked until<br/>the other one closes`"]
  EFF["`**LINKS, with an effect label**<br/>starts after: offers it next<br/>closed after: closes it too`"]
  LNK["`**LINKS, plain or descriptive**<br/>A record; no change<br/>to the task`"]
  Q1 -->|Yes| DEP
  Q1 -->|No| Q2
  Q2 -->|Yes| EFF
  Q2 -->|No| LNK
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class Q1,Q2 decision
  class DEP focus
  class EFF,LNK outcome
```

*Use DEPENDS ON only when the task truly has to wait. Everything else is a link.*

## What would change this answer

- Many open tasks start carrying both kinds of line. Today it is 3 of 135 for the authored lines and 9 of 119 for the
  mirrors.
- You want several kinds of blocking, such as "blocked by review" and "blocked by delivery". Labels on the DEPENDS ON
  line would then be the better design.

## Evidence and limits

- **Counts** come from read-only `bob query` runs on 2026-12-28, leaving out generated, conflict, and template notes.
  They are a snapshot. As a check, my count of labelled links (580) matches `bob relations list`.
- **Tests** ran in a scratch vault with `bob 0.10.0+340.g512bc9b`. Nothing in the real vault was changed. I did not
  test the Obsidian or Mac interfaces; what I say about them comes from the docs.
- **Rules** come from `docs/task-dependencies.md` (§§4, 5, 14) and `docs/task-relations.md` (§§2, 3.6, 5, 13, 22, 24,
  25).
- **Earlier decisions agree.** `decisions:task-deps-are-depends-on-links` set up the separate line. The November study
  `202611/plain_link_dependency_exclusivity/plain_link_dependency_exclusivity__cld.md` rejected this same merge, mainly
  because of the migration cost. This report adds the usage counts and the tests.
