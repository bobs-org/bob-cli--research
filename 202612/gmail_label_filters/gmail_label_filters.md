# Can Gmail filters add the `bob` label for you?

*2026-12-27 · answers `bob-cli-18z`*

**Not with the access I have today, but you can add them by hand, and for machine
alerts you should.** Leave CI failures out. A standing bug should read CI state directly,
so you don't need to group emails.

| Email | Auto-label it? | Why |
| --- | --- | --- |
| **Machine alerts** | Yes, after [one fix](#fix-first-resolved-emails-reopen-closed-tasks) | Gmail already keeps repeats together: 24 threads in 30 days, one of them 40 messages long |
| **CI failures** | No | Nearly every failed run starts a new thread: 200 in 55 hours, or about 88 tasks a day |

```mermaid
---
title: "Where should each kind of failure go?"
config:
  flowchart:
    rankSpacing: 26
    nodeSpacing: 40
    wrappingWidth: 260
---
flowchart TD
  A["`**Machine alert**<br/>one email thread per alert`"]
  F["`**Two Gmail filters**<br/>add bob and #/dev`"]
  S["`**bob gmail sync**<br/>one task per thread`"]
  T["`**One Bob task**<br/>repeat alerts land on it`"]
  C["`**CI failure**<br/>one email per failed run`"]
  W["`**ci_watch**<br/>today: sase-org repos only`"]
  N["`**One incident**<br/>while any repo is red`"]
  B["`**Standing bug**<br/>one per repo, one agent`"]
  A -->|"matches"| F
  F -->|"labels feed"| S
  S -->|"files"| T
  C -->|"ignore email, read state"| W
  W -->|"groups into"| N
  N -.->|"would wake"| B
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef muted fill:#F3F4F6,stroke:#6B7280,stroke-width:1.5px,color:#1F2937
  classDef proposed stroke-dasharray:5 3
  class A,C focus
  class F,S,W,N muted
  class T,B outcome
  class F proposed
  class B proposed
```

*Alerts become one task each. CI skips email and wakes one standing bug per repo. Dashed
parts don't exist yet.*

## Why I can't create the filters

- **Access:** my Gmail sign-in is read-only. Google requires the `gmail.settings.basic`
  permission to create a filter, and even Bob's `login -s modify` doesn't include it.
- **Rules:** my Gmail instructions also forbid changing settings.

The tool itself is ready: `gog gmail settings filters create` exists. I'd still add these
by hand. The same permission would let an agent create filters that trash mail, which is
a lot of access for two filters that will rarely change.

## The two filters to add

Google allows one custom label per filter, so the same search needs two filters:

```text
to:(WARNING_ADDRESS OR CRITICAL_ADDRESS) subject:(WARNING OR CRITICAL)
```

| Filter | Applies | Effect |
| --- | --- | --- |
| 1 | `bob` | Bob files the thread as a task |
| 2 | `#/dev` | The task goes to `dev` |

- **Use both addresses.** Critical alerts go to a different address than warnings. The
  exact addresses are in the Bob answer, because this repo is public.
- **I tested the search.** It finds 18 warning and 6 critical threads from the last 30
  days. You had already labelled 8 of them by hand, all with both labels.
- **Don't apply it to existing mail** if Gmail offers. That would file at least 16 old alerts.
- **Failed cron jobs aren't included.** Those emails go to your main address.

## Fix first: "Resolved" emails reopen closed tasks

Bob treats each new email in a thread as a reply, and a reply reopens a closed task. When
an alert clears, its "Resolved" email does that too. Three closed alert tasks have been
reopened 11 times, and **7 of those 11 were "Resolved" emails**. One disk alert came back
8 times.

The fix is one header in the alert mailer: `Auto-Submitted: auto-generated` on resolved
mail and `no` on new alerts. Bob already ignores automated mail when it decides whether to
reopen, and a new alert would still reopen the task. I filed this as `bob-cli-191`.

## CI: use state, not email

![Bar chart: 200 CI failure threads would create 200 tasks with a plain filter, 150 grouped by commit, 16 by workflow, and 7 by repo](ci_grouping.png)

*Grouping by repo would cut 200 tasks to 7, but a standing bug per repo gives the same
result without the email.*

Even grouped, email is the weaker signal:

- **It goes stale.** `sase-core` sent 9 failure emails, and its latest CI run is green.
- **It doesn't say "fixed".** All 20 recent CI emails I checked were failures.
- **The grouping already exists.** Your `ci_watch` routine on athena checks CI every 5
  minutes and combines failures into one notification. It never starts agents.

```mermaid
---
title: "What would a standing CI bug do on each check? (proposed)"
config:
  layout: dagre
  flowchart:
    rankSpacing: 26
    nodeSpacing: 30
    wrappingWidth: 260
---
flowchart TD
  P["`**Read the default branch**<br/>latest run of each workflow`"]
  Q{{"`**Any workflow red?**`"}}
  I["`**Sleep**<br/>no agent, no task`"]
  R{{"`**Agent already on it?**`"}}
  N["`**Add evidence**<br/>new run joins this bug`"]
  L["`**Start one agent**<br/>give it the failing jobs`"]
  P --> Q
  Q -->|"No"| I
  Q -->|"Yes"| R
  R -->|"Yes"| N
  R -->|"No"| L
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  class P focus
  class Q,R decision
  class I,N,L outcome
```

*Each check starts at most one agent per repo, and a green branch starts none.*

Once standing bugs exist:

1. **Cover the missing repos.** `ci_watch` only watches `sase-org`. Add `bob-cli`,
   `bob-mac-capture`, `sase-bob` and `dotfiles`, which sent 156 of the 200 emails.
2. **Let a red repo wake its standing bug.** The bug starts the agent, not `ci_watch`.
3. **Start with `bob-cli` alone, and cap retries.** Six of the seven repos have a failing
   workflow now, so turning on all of them would start six agents at once.

**When grouping would be worth building:** if a sender has no state you can check. `bob
gmail sync` could add each new thread to one open task, since a task can already watch
several threads. The catch is that closing a task with more than 10 threads would pause
Bob's archiving until you confirm.

## What I didn't check

- The CI sample is the newest 200 threads, from a holiday weekend. A normal week may differ.
- I read `ci_watch`'s configuration, but didn't confirm that it is running.
- I didn't test whether the new header survives the mail relay.
- I changed nothing in Gmail.

## Sources

- Google: [creating filters](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.settings.filters/create) (permission),
  [managing filters](https://developers.google.com/workspace/gmail/api/guides/filter_settings) (one custom label per filter)
- Bob at `97863cafc`: [`docs/gmail.md`](https://github.com/bobs-org/bob-cli/blob/97863cafc/docs/gmail.md) (sync, reopen, archive limit),
  [`turn.rs`](https://github.com/bobs-org/bob-cli/blob/97863cafc/src/native/gmail/turn.rs) (automated mail)
- `ci_watch` at dotfiles `32565fc9`: [`sase_athena.yml`](https://github.com/bbugyi200/dotfiles/blob/32565fc9/home/dot_config/sase/sase_athena.yml)
- Counts: read-only Gmail searches, Bob queries and GitHub run lists on 2026-12-27
