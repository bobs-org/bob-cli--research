---
title: "Running sase-bob on apollo: let each machine own the tasks addressed to it"
task: "~/bob/sase_bob.md ^on-apollo"
researcher: cld
date: 2026-12-21
---

# Running sase-bob on apollo: let each machine own the tasks addressed to it

> **Task (`sase_bob.md#^on-apollo`):** let an Obsidian task launch a SASE agent on
> apollo. Migrate `%sase: <recipe>` to `%sase:<machine> <recipe>`, configure the
> machines, show a machine menu after `%sase:` with first-unique-letter expansion
> (`%sase:t` → `athena`, `%sase:p` → `apollo`), and make `%o:a` → `%o:agent` also chain
> into `%sase:`.

## TL;DR

1. **Yes, a Bob-owned machine address beats `%dispatch`, even if `%dispatch` worked.**
   `%dispatch` only moves the *process*. Everything sase-bob needs to see that process is
   tied to one machine: its ledger, the writer pin, harvest, the bead launch env, and
   host-owned completion. A dispatched agent therefore runs where sase-bob can't see it.
   Today it can't start at all, because athena's enrollment of apollo answers
   `hello failed: credential_expired`.
2. **Recommended architecture: pull, one owner per machine.** apollo already has the
   git-synced vault, the same `bob` and `sase-bob` builds, a running scheduler, and a
   gateway. Only its intake is off. Each machine's sase-bob should claim, launch, and
   harvest only the requests addressed to it. Bob computes the address and the owner, so
   every machine agrees on who owns what.
3. **Store the machine in the fence info string, not in the payload or a tag:**
   ```` ```sase @apollo ````. Bob owns the envelope and the payload stays opaque. A block
   with no machine still means the default machine (`agents.writer`, athena), so no vault
   migration is needed.
4. **Keep the capture syntax you proposed (`%sase:apollo #plan`), with five adjustments**
   (§4): the machine is optional, not required; a glued payload (`%sase:#plan`) is
   refused with a rewrite; a host-only `%sase:apollo` is valid; `%dispatch` inside Bob
   recipes is refused; and the `%o:a` chain preselects the default machine.
5. **Ship the engine before the gestures.** First ship machine-aware ownership (bob, then
   sase-bob, then config), which hand-typed ```` ```sase @apollo ```` can already use.
   The capture menu, accelerators, chaining, and Obsidian pills follow.

---

## 1. What exists today (evidence)

| Fact | Evidence |
| --- | --- |
| apollo is a full vault peer: `bob-vault-sync.service` runs `bob_vault_sync_watch`; its last success was seconds old at research time | `systemctl --user cat bob-vault-sync.service`; `bob vault-sync status --json` on apollo |
| apollo runs the same `bob 0.10.0+126` and the same `sase-bob 0.1.0` as athena. Its intake is off: `dispatch_ok: 0 projects` vs athena's 5 | `sase bob status` on both machines |
| apollo's SASE scheduler is running and its gateway service is enabled | `sase scheduler status`; chezmoi `sase_apollo.yml` (`service.procs.gateway.enabled: true`) |
| The dispatch tick is enabled **on athena only** | chezmoi `sase_athena.yml` (`axe.routines.bob_dispatch … enabled: true`, comment "athena only"); sase-bob `docs/dispatch.md` ("rollout enables it on athena only") |
| Dispatch-origin vault writes are pinned to one host: `agents.writer: athena`. Pinned writes on any other host exit `not_writer` | chezmoi `bob/config.yml`; bob-cli `docs/agents.md#writer-pin` |
| sase-bob's ledger is one sqlite file per host, and harvest finds agents with `find_named_agent`, which revalidates artifact directories **on local disk** | sase-bob `docs/dispatch.md` ("One sqlite database per host"); sase `src/sase/agent/names/_lookup_named.py` |
| sase-bob launches with `submit_task_launch_for_project`, a local `sase bead work <bead>` proc. The bead identity (`SASE_BEAD_ID`, commit-expectation stamps) travels in that process's **launch env** | sase-bob `src/bob_sase/sase_api.py`; sase `src/sase/bead/task_launch.py`, `work_env.py` |
| A `%dispatch` request carries only `intent` (the prompt plus portable project context). It rejects local-only payload fields (`launch_units`, `inputs`, `attachments`, `files`, `image_path`). V1 cannot combine with `%wait`, `%queue`, `%clan`, or `%hold` | sase `src/sase/dispatch/launch_preview.py`; `docs/reference/integrations/remote-dispatch.md` |
| athena's enrollment of apollo is broken right now | `ssh athena sase machine status apollo` → `apollo error hello failed: credential_expired` |
| Capture: a glued `%sase:x` today puts `x` in the **payload**, because Bob skips at most one space after the colon | bob-cli `src/native/capture_language/directive.rs` (`scan_sase_tail_in_line`) |
| A SASE block's info string must be exactly `sase`. Any other fence is not a SASE block | bob-cli `src/native/note_tasks/sase_blocks.rs` (`fence.info.trim().eq_ignore_ascii_case("sase")`) |
| sase-bob reads `bob agents requests` additively: new fields within a schema version are ignored | sase-bob `src/bob_sase/models.py` ("adds fields within the same schema_version never breaks the bridge") |
| Agent Card gate answers go to one URL, `agent_card.gateway_url: https://athena…` | chezmoi `bob/config.yml`; bob-plugins `142o-agent-gateway-model.js` |
| Telegram's receiver and outbound jobs run on athena only | chezmoi `sase_apollo.yml` comment |
| Capture is at grammar 53. `%o:a` auto-applies `%o:agent` (accelerator `a`). Completion rows already carry `accelerator`, `auto_apply`, and `continuation` | bob-cli `docs/reference/json-capture.md` |

So apollo already has everything except **permission to own requests** and **a way to
address a task to it**.

---

## 2. Is this a good idea? Critique

### 2.1 Yes, and `%dispatch` is the wrong tool even once it's fixed

The task asks: *"Even if it were [working], this seems like the better solution,
right?"* Yes, for a deeper reason than syntax. A Bob `#agent` request has a
**lifecycle** of settle → anchor → reserve → draft bead → claim note → launch → harvest →
return → review. Every step after "launch" reads or writes state on the machine that
launched it:

- **Harvest** looks agents up in local artifact directories, then maps `done.json`,
  `agent_meta.json`, and host completion. A remote agent is invisible to it, so the note
  sits in `launching` until it is held as `launch unproven`.
- **Bead identity** lives in the launch env of `sase bead work`. `%dispatch` forwards
  only the prompt, so the apollo agent doesn't know which bead it is working.
  Commit attribution and the return contract both break.
- **Completion is host-owned.** In sase's `decisions:host-owned-completion`, finalizers
  run where the agent ran, so the *lifecycle owner* should be that machine too.
- **Swarms and plans:** V1 `%dispatch` refuses `%wait`, `%queue`, `%clan`, and `%hold`.
  Swarm compilation calls `scan_dispatch_directive` on every segment precisely to catch
  this. The workflows you use most (`#research_swarm`, `#plan` chains) are exactly the
  ones that need those directives.
- **It depends on a live cross-machine credential**, which is expired today.

Fixing `%dispatch` for Bob would mean forwarding bead env across the fleet, adding
remote harvest through the fleet API, and lifting the V1 clan and wait limits. All of
that is sase-core fleet-protocol work with a large blast radius. Running the *same*
sase-bob on apollo and giving it ownership of its own tasks needs none of it.

```mermaid
---
title: "Who owns an apollo agent's lifecycle?"
accTitle: "Push versus pull ownership for apollo agents"
accDescr: "Today's push attempt starts an agent on apollo through the fleet but leaves athena's sase-bob blind; the proposal lets apollo's own sase-bob claim, launch, and harvest the tasks addressed to it."
config:
  flowchart:
    rankSpacing: 22
    nodeSpacing: 8
    wrappingWidth: 170
---
flowchart TB
  subgraph PULL["Pull per machine (proposed)"]
    direction TB
    V2["`**Bob vault**<br/>git-synced everywhere`"]
    P2["`**apollo sase-bob**<br/>owns sase @apollo only`"]
    R2["`**apollo agent**<br/>local launch, full lifecycle`"]
    V2 -->|"requests"| P2
    P2 -->|"claims, launches,<br/>harvests"| R2
    R2 -->|"bob writes"| V2
  end
  subgraph PUSH["Push via %dispatch (today)"]
    direction TB
    A1["`**athena sase-bob**<br/>ledger, harvest, bead env`"]
    F1["`**Fleet gateway**<br/>credential_expired`"]
    R1["`**apollo agent**<br/>launch env left on athena`"]
    A1 -->|"prompt only"| F1
    F1 -->|"starts"| R1
    R1 -.->|"failure: harvest<br/>cannot find it"| A1
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A1 focus
  class F1,R1 risk
  class V2,P2,R2 outcome
  class P2 proposed
  style PUSH fill:none,stroke:#C0392B
  style PULL fill:none,stroke:#2E7D4F
```

*Figure 1. With push, only the prompt reaches apollo and athena's harvest goes blind.
With pull, apollo's own sase-bob runs the whole lifecycle against the shared vault.*

**Still repair the fleet enrollment** (`sase machine repair apollo` with a fresh
bootstrap; it involves a secret, so Bryan runs it). It isn't on the dispatch path, but
it lets athena's TUI show apollo's agents and pending gates (remote attention), and it
makes `%dispatch` usable again for ad-hoc `sase run`.

### 2.2 What I would change in the plan

- **"Migrate" overstates it.** Nothing in the vault needs to change. A plain
  ```` ```sase ```` block keeps meaning "default machine", so this is an *extension*.
- **The machine belongs to the recipe envelope, not the payload or the title line.**
  This was left unsaid in the task, and it decides almost everything else. See §3.2.
- **The colon reinterprets existing syntax.** Today `%sase:apollo #plan` silently saves
  the recipe `apollo #plan`. The new grammar (54) must refuse glued payloads with a
  rewrite. Don't guess.
- **Rollout ordering is a real hazard** (§3.7). An old `bob` doesn't recognize
  ```` ```sase @apollo ```` as a SASE block. It would report the task as a bare `#agent`
  with no recipe, and athena would run it locally in direct mode. sase-bob reads
  requests additively, so a new `machine` field would be silently ignored by an old
  athena bridge, which would then claim apollo's tasks. Both are prevented by a requests
  **schema bump** (v3) plus a fixed upgrade order.
- **The `%o:a` chain must not cost today's fast path.** With the chain, `%o:a⏎` stops
  submitting. I recommend the menu preselect the default machine so `⏎` accepts it and
  a second `⏎` submits. That is one extra key, and it buys an explicit machine on every
  armed task.

---

## 3. Design

### 3.1 Vocabulary and configuration

Call it a **machine**, matching SASE (`sase machine`, `machine:apollo`, Machine Tab).
Agent notes keep their existing `host:` frontmatter, which records where a run
*actually* ran.

Configure machines in **Bob's config**. Bob needs the catalog at keystroke time, with no
subprocess, under `decisions:capture-keystrokes-have-latency-budgets`. Bob already holds
the closely related `agents.writer`, so the catalog goes beside it:

```yaml
# ~/.config/bob/config.yml (chezmoi)
agents:
  writer: athena          # unchanged key; now also "the default machine"
  machines:
    - name: athena        # SASE machine alias / HOSTNAME slug, lowercase
      label: home server
      color: indigo       # optional; Bob reports a hue for clients to paint
    - name: apollo
      label: rendezvous server
      color: amber
      # key: p            # optional accelerator override (see §3.5)
```

Validation fails closed with `config_invalid`. Names are unique lowercase slugs
(`[a-z0-9-]+`), `writer` must be a listed machine, and an absent `machines:` means a
one-machine world (`[writer]`), which is exactly today's behavior.

### 3.2 Storage: the fence info string

```markdown
- [ ] #task Rebuild the gateway pairing flow #agent ^gw-pair
	```sase @apollo
	%m:opus #plan
	```
```

- The **first word stays `sase`**, so Obsidian's code-block language, Neovim injection,
  and GitHub highlighting are unchanged. (A single token such as `sase:apollo` would
  break all three.) Verify Obsidian's language split in the plugins phase.
- `@` reads "at apollo" and follows capture's own rule, `@` says *where*
  (`decisions:capture-sigils-say-where-what-how`). It also leaves bare words free for
  any future envelope attribute.
- **Host-only blocks are valid.** ```` ```sase @apollo ```` with an empty body means
  "default recipe, on apollo". Today an empty block is omitted. Keep that rule only for
  blocks with no machine.
- The payload revision (`sha256:` over payload bytes) is unchanged. The machine is a
  separate field and is mixed into the request fingerprint and intent digest, so moving
  a task to another machine is a new intent and never a silent drift.

Why not the payload (`%dispatch:apollo` inside the recipe)? Bob would have to parse
SASE grammar to validate, complete, paint, or route on it, which breaks
`decisions:task-owned-sase-blocks` (opaque payload) and
`decisions:mac-capture-is-a-thin-client`. It would also give `%dispatch` two different
meanings depending on where it's written. Why not a `#apollo` tag? It's a second config
dialect on the title line, which `decisions:task-owned-sase-blocks` already rejected for
recipe settings. It is also meaningless on non-agent tasks, and it collides with topical
tags such as this very task's subject.

### 3.3 Ownership: one owner, computed by Bob

```mermaid
---
title: "Which machine owns a Bob #agent request?"
accTitle: "Request ownership rule"
accDescr: "A request's owner is its SASE block's machine when that machine is configured, otherwise the default machine, which also writes refusal rows."
config:
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 260
---
flowchart TD
  Q1{{"`**Block names a machine?**`"}}
  Q2{{"`**Machine configured?**`"}}
  DEF["`**Default machine owns it**<br/>agents.writer, today athena`"]
  OWN["`**That machine owns it**<br/>claims, launches, writes notes`"]
  REF["`**Default machine refuses it**<br/>AGENT row: unknown machine`"]
  SKIP["`**Every other machine**<br/>skips it silently as foreign`"]
  Q1 -->|"No: plain sase fence"| DEF
  Q1 -->|"Yes: sase @name"| Q2
  Q2 -->|"Yes"| OWN
  Q2 -->|"No"| REF
  OWN -->|"all others"| SKIP
  DEF -->|"all others"| SKIP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class DEF,OWN,SKIP outcome
  class REF risk
```

*Figure 2. Exactly one machine owns each request. An unknown machine falls to the
default machine, so a typo always produces a visible refusal instead of an orphan.*

What the rule changes in each repo:

- **bob-cli** reports `bob agents requests` **schema 3**. Each record gains
  `machine: {name, source: "block"|"default", known, owner}`, where `owner` is computed
  against this machine's `HOSTNAME` slug, using the same comparison the writer pin
  already uses. The **writer pin becomes owner-scoped**: a dispatch-origin write
  succeeds on machine H only for requests that H owns. The pin still fails closed. It
  now names the owning machine instead of one global host.
- **sase-bob** requires schema 3 (an old bob makes intake refuse, the fail-closed path
  it already uses), and:
  - Intake drops `owner: false` records **before settle** and never refuses or anchors
    them. The tick summary counts them as `foreign=N`.
  - Reservation pins the owner. If the machine changes before launch, the old owner
    **drops** the request (reason `moved to <machine>`) and cancels its draft bead
    instead of holding it. Holding would end in revoke, where the bead is handed to
    TaskTriage as `ready`, and you'd get a duplicate.
  - Pass 2 adds `%dispatch` to the forbidden directives in Bob recipes, with a teaching
    row: `⚠️ AGENT: %dispatch isn't used in Bob recipes · open the fence as sase @apollo (capture: %sase:apollo)`.
- **The vault-sync blast radius is small.** Each machine writes only to its own tasks
  and its own agent notes. Two machines conflict only when both edit the same note
  region inside one sync window. vault-sync already merges same-point insertions in
  place and quarantines other conflicts. Every sase-bob write re-checks exact digests,
  so a lost write is retried, never misapplied. Your Mac edits already race athena's
  writes this way.
- **The shared review hold already works.** `unreviewed_hold` counts `review` notes
  from `bob agents list`, which reads the vault, so both machines see the same backlog.
- **Daily caps become per machine** (12 each), because the ledgers are per host. I think
  that's fine. A global cap would need shared state, and I would not build it now.

### 3.4 Capture grammar 54 (`feat(capture)!`)

| Typed on a task line | Meaning | Written |
| --- | --- | --- |
| `%sase: #plan` | recipe on the default machine (unchanged) | ```` ```sase ```` |
| `%sase:apollo #plan` | recipe on apollo | ```` ```sase @apollo ```` |
| `%sase:apollo` (new task) | default recipe on apollo | ```` ```sase @apollo ```` + empty body |
| `@note+id %sase:apollo` | **re-address**: keep the recipe, move it to apollo | machine changed, payload kept |
| `@note+id %sase: #plan` | replace the recipe, **keep** its machine | payload changed, machine kept |
| `%sase!` | clear the block, recipe and machine together (unchanged) | — |
| `%sase:apolo` | refuse: `unknown machine apolo` · rewrite `%sase:apollo` | — |
| `%sase:#plan` | refuse: glued payload · rewrite `%sase: #plan` | — |
| child fence ```` ```sase @apollo ```` | multi-line recipe on apollo | same |

- Machine names match ASCII case-insensitively, and Bob writes the canonical lowercase
  spelling. The catalog is closed, and unknown names refuse with a near-name rewrite,
  as `%o:` does (`decisions:capture-percent-o-tags-tasks`).
- Editing the recipe never silently moves a task back to the default machine; to do
  that, write `%sase:athena`. The dry-run diff rows show both fields
  (`recipe → #plan · stays on ● apollo`).
- `capture-parse` emits a new `sase_machine` span. `capture --dry-run` reports
  `machine` and `existing_sase_block.machine`. Bob still treats the payload as opaque
  (`decisions:capture-edits-sase-blocks`).

### 3.5 Completion: the MACHINE menu, accelerators, and chaining

**The accelerator is the first character of the name that no other machine's name
contains.** This is exactly your "first unique character" rule, made precise. An
optional `key:` overrides it, and the menu underlines the letter. The precedence matches
the tag and type rules already in place: a claimed letter wins, then a unique name
prefix, otherwise the menu stays open
(`decisions:type-accelerators-claim-one-letter`,
`decisions:task-tags-expand-unique-matches`).

| Machines configured | athena | apollo | mac |
| --- | --- | --- | --- |
| athena, apollo | **t** | **p** | — |
| athena, apollo, mac | **t** | **p** | **m** |

Prefixes keep working too: `%sase:at` → athena, `%sase:ap` → apollo. Adding a machine
can move a letter. That fails safe to the menu, and the underline shows the change.

**Flow A, the `%sa` shortcut (dev-1e).** It now stops at the colon and opens the menu:

```text
Rebuild the gateway pairing flow %o:agent %sase:▌
╭─ MACHINE ───────────────────────────────────╮
│ ●  at̲hena    default · home server        ⏎ │
│ ●  ap̲ollo    rendezvous server              │
╰─────────────────────────────────────────────╯
```

- `p` → `%sase:apollo ▌` (Bob supplies the separating space, and the caret is ready
  for the recipe).
- `Space` → `%sase: ▌`, the default machine left implicit. These are the same bytes
  dev-1e produces today, so the dev-1e muscle memory keeps working with one more key.
- A non-name character (`#`, `%`, `+`, `{`) inserts the space first, so
  `%sa#plan` → `%sase: #plan`. This keeps dev-1e's `%sa#plan` promise.
- `⌫` / `⌘Z` right after the expansion restores the literal `%sa` (dev-1e's rule).

**Flow B, the `%o:a` chain** (only at the end of a titled task line, or a marker-only
`@note+id`, that has no recipe and no child fence):

```text
Rebuild the gateway pairing flow %o:a▌
          ↓  one keystroke
Rebuild the gateway pairing flow %o:agent %sase:▌      (MACHINE menu open, athena preselected)
          ↓  p
Rebuild the gateway pairing flow %o:agent %sase:apollo ▌
→ dev 🔒 · runs on ● apollo · add a recipe, or ⏎ to capture
```

- `⏎` or `Tab` accepts the preselected default (`%sase:athena `), and a second `⏎`
  submits. Return never both accepts and submits
  (`decisions:capture-type-expansion-types-the-lead`).
- `⌫` once peels the whole ` %sase:` suffix, leaving `%o:agent` (one undo group).
- The **overtype for the tag outranks the menu**. `%o:a` followed by `g`, `e`, `n`, `t`
  is still absorbed into `agent`. Only a non-matching key reaches the machine query, so
  `%o:a` + `t` → athena.
- Implementation precedent: record completion already returns a
  `continuation: {cursor, …}` that reopens the next menu. Bob returns the tag
  replacement plus a chained ` %sase:` edit and a `continuation` into the
  `sase_machine` context. The Mac applies Bob's bytes without learning grammar
  (`decisions:mac-capture-is-a-thin-client`). The catalog lives in memory and nothing
  reads the vault, so this stays inside the existing completion and rewrite lane
  budgets.

### 3.6 Making it beautiful

Each machine gets a **hue** (configured `color`, else a stable palette slot), reported
by Bob, and a monochrome **machine glyph** in the shared 16×16 stroke family. A machine
always appears as `● name` in its hue: on every surface it looks the same.

**Obsidian (Live Preview):**

```text
☐ Rebuild the gateway pairing flow   #agent
    ‹›  ● apollo                       ← opener row at rest: SASE mark + machine pill
    %m:opus #plan                      ← payload, sase-LSP highlighted (unchanged)
```

- The opener row already hides the fence run and shows `‹›`. Add the machine pill after
  it: a pale tinted capsule with a hue dot and a `--text-muted` name.
- A **hostless** block on an armed task shows a *dim, borderless* `● athena`, so "where
  will this run?" is answered at a glance on every `#agent` task. An inert draft (no
  `#agent`) shows a pill only when the machine is explicit.
- The bob-sase recipe card gets a fourth badge next to `↳ project` / `🔒`: `● apollo`.
- **Task Card → Delegate** gets a *Machine* row (`@` focuses it, then the accelerator
  letter). The `sase bob preview` banner reads
  `→ dev 🔒 · plan · ● apollo`.

**Agent Card and agent notes:**

- The header shows the same `● apollo` chip. The timeline's existing
  `picked up on apollo` gets the hue.
- **Gate answers route to the note's machine.** `agent_card.gateway_url` becomes a
  per-machine map (or a `https://{host}.tail297af1.ts.net` template), and pairing is
  stored per gateway origin. Without this, the Card would send an apollo gate to
  athena's gateway. This overlaps your open task `^configure-sase-gateway`.

**Mac Capture panel:** `%sase:` gets the directive teal (dev-1e), the machine name gets
the machine hue in medium weight, and the payload keeps its softer teal. The preview
strip says `runs on ● apollo`.

### 3.7 Reliability checklist

| Risk | Mitigation |
| --- | --- |
| Old bob treats ```` ```sase @apollo ```` as an ordinary fence, so athena runs the task as a bare `#agent`, and an old `bob task tidy` might file the fence into Notes | Ship bob first, on **all three** machines. Requests schema 3 makes any mismatched pair refuse intake. Nobody writes `@machine` until bob reports grammar 54 |
| An old sase-bob ignores a new `machine` field and claims apollo's tasks | Schema bump, not an additive field. sase-bob v-next requires 3 |
| apollo's first intake run **baselines** existing tags and fires none of them | Turn apollo's intake on **before** writing the first `@apollo` task, or re-tag afterward |
| apollo is down, so its tasks sit unclaimed | The machine pill makes it visible. `sase bob status` on the default machine lists `foreign: apollo ×N (oldest 14m)`. A follow-up watchdog row is optional |
| Gates and 🚨 trips raised on apollo are invisible from your phone, because Telegram runs only on athena | (a) Run apollo with `feature_flags.approved_launch: true`, which matches your "no launch approvals" wish. (b) Repair the fleet so athena's TUI shows apollo's attention. (c) Use per-machine Agent Card gateways. (d) Open question: does athena forward *remote* attention to Telegram? |
| Policy drift between machines (`dispatch_ok`, `public_ok`, modes, enforcement) | Move the shared `bob_sase:` policy from `sase_athena.yml` into the base `sase.yml`. Keep only `dispatch.enabled` and the routine switch per machine. Coordinate with `^remove-area-prj-allowlists`, which touches `dispatch_ok` |
| Version skew across machines (bob, sase, sase-bob) | `sase bob doctor` on each machine compares the peer's reported contract versions. Upgrade in the order below |

---

## 4. Requirement adjustments (called out)

| # | Original requirement | Adjusted to | Why |
| --- | --- | --- | --- |
| **A1** | *Migrate* `%sase: <recipe>` → `%sase:<machine> <recipe>` | **Extend**: the machine is optional, and a missing machine means `agents.writer` (athena). No vault migration | Keeps every existing recipe and dev-1e's `%sase: ` valid. The menu still makes the explicit choice one key away |
| **A2** | Machines configured "in bob's config?" | Yes: `agents.machines` next to `agents.writer`, with optional `label`, `color`, `key` | Completion needs the catalog at keystroke time with no subprocess. Bob already owns `writer` |
| **A3** | (unstated) where the machine is stored | In the fence info string: ```` ```sase @apollo ```` | Bob owns the envelope and the payload stays opaque. Highlighting is unaffected |
| **A4** | `%sase:` + machine completion | Plus: host-only `%sase:apollo` is valid, `@note+id %sase:apollo` re-addresses an existing task, and glued payloads refuse with a rewrite | Re-addressing is the most common edit once two machines exist. The colon now means "machine" |
| **A5** | `%o:a` also expands `%sase:` | Yes, with the default machine **preselected**, tag overtype taking priority, and one `⌫` to peel | Preserves typing the full tag name and avoids a dead `⏎` |
| **A6** | Implement via the capture syntax | **Engine first**: owner-scoped writer pin, schema 3, and sase-bob ownership ship before the gestures | Hand-typed ```` ```sase @apollo ```` works days earlier, and the gestures can't outrun the classifier |
| **A7** | (new) | Refuse `%dispatch` inside Bob recipes, with a teaching row | One way to say "where" removes the broken path |
| **A8** | (new) | Repair athena→apollo enrollment, and give the Agent Card a per-machine gateway | Visibility and answering for apollo's gates |

This design **supersedes** the older `^better-bob` idea ("explicit `#apollo*` tags and
migrate `#agent*` to `#athena*`"). Tags multiply combinatorially, which
`decisions:capture-percent-o-tags-tasks` already rejected, and `#agent` is consumed on
claim while the block survives for redos. The machine must survive with it.

---

## 5. Alternatives considered

| Option | Verdict |
| --- | --- |
| **Fix `%dispatch` and push from athena** | ✗ Needs fleet env forwarding, remote harvest, lifting the V1 clan/wait limits, and healthy credentials. sase-core work with a large blast radius, and still one fragile link |
| **Hybrid: athena claims, apollo only launches (beads as the bus)** | ✗ apollo's harvest and the agent's `#bob` macro steps still need to write the vault, so the writer pin must change anyway. It saves nothing over full pull and adds a handoff |
| **Partition by project** (apollo's `dispatch_ok` = some projects) | ◐ Zero grammar work, but coarse: you can't send *this* task to apollo. Worth keeping in mind as a later *default layer*: a nearest-note `agent_machine:` frontmatter, like `offclock` |
| **`#apollo` / `%o:apollo` tag** | ✗ Second dialect on the title line, inert on non-agent tasks, and tangled with topical tags |
| **`%dispatch:apollo` inside the payload, interpreted by sase-bob** | ✗ Bob can't validate, complete, or paint it without SASE grammar, and `%dispatch` would mean push in `sase run` but pull in Bob |
| **Info string `sase:apollo` (one token)** | ✗ Breaks language detection (`sase:apollo` ≠ `sase`) in Obsidian, Neovim, and GitHub |
| **Per-machine `#agent` writer list (`writers: [athena, apollo]`) without ownership** | ✗ Two machines could both claim one request. Ownership must be one computed answer per request |

---

## 6. Implementation outline

Governing records to cite in the plan: `decisions:mac-capture-is-a-thin-client`,
`decisions:task-owned-sase-blocks` (partly superseded: envelope `@machine`),
`decisions:capture-edits-sase-blocks` (partly superseded: grammar 54),
`decisions:capture-percent-o-tags-tasks`, `decisions:task-tags-expand-unique-matches`,
`decisions:type-accelerators-claim-one-letter`,
`decisions:capture-type-expansion-types-the-lead`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:capture-sigils-say-where-what-how`, and
`decisions:bob-cli-releases-ride-a-daily-train` (grammar and schema breaks use `!`; no
version edits). New records after acceptance: **"A Bob #agent request has exactly one
owning machine"** (bob-cli) and a glossary strand for **Machine** (or "Agent Machine").

| Phase | Repo | Work | Size |
| --- | --- | --- | --- |
| 0 | ops (Bryan) | `sase machine repair apollo` from athena with a fresh bootstrap | xsmall |
| 1 | bob-cli | `agents.machines` config; classifier accepts `sase @m` (shared anatomy vectors); host-only blocks; requests **schema 3** with `machine{…, owner}`; machine in the intent digest; **owner-scoped writer pin**; `bob agents requests` refusal code `machine_unknown` | medium |
| 2 | sase-bob | Require schema 3; skip foreign records before settle; pin the owner at reserve and drop on change; forbid `%dispatch` in recipes; `status`, `doctor`, and `preview` report machines | medium |
| 3 | chezmoi | `agents.machines`; move `bob_sase` policy to base `sase.yml`; apollo overlay enables `bob_dispatch`, `dispatch.enabled`, `approved_launch`; per-machine Agent Card gateways. **Enable apollo intake before the first `@apollo` task** | small |
| — | *milestone* | Hand-typed ```` ```sase @apollo ```` tasks run on apollo end to end. Smoke test: `report hostname; change nothing` in a private project | — |
| 4 | bob-cli | Grammar 54: `%sase:<machine>`, re-address, glued-payload refusal, `sase_machine` spans; `capture-complete` `sase_machine` context (accelerators, hue, default); `%sa` stops at the colon; `%o:a` chain with `continuation` | large |
| 5 | bob-plugins | Fence twins and vectors; opener pill and default ghost pill; recipe-card badge; Delegate Machine row; Agent Card per-machine gateway routing and pairing | medium |
| 6 | bob-mac-capture | MACHINE menu, underlined accelerators, hue spans, chain application and peel, fixtures from the phase-4 build; macOS CI | medium |

Coordinate phase 4 with **dev-1e**, whose Mac phase is in progress. Let dev-1e land
as-is (`%sa` → `%sase: `). Phase 4 then changes the rewrite to stop at the colon, which
reuses dev-1e's continuation reconciliation for the non-name-character case.

---

## 7. Open questions for Bryan

1. **Return on the untouched chain:** accept the preselected default (recommended), stay
   consumed until a machine is picked, or submit hostless?
2. When you accept the default from the menu, should Bob write an **explicit
   `@athena`** (recommended: your choice survives a later default change) or leave the
   block hostless?
3. Are **per-machine daily caps** (12 + 12) acceptable?
4. Should apollo start in **approved-launch** authority (no Launch gates)?
5. Do you want a later **note-level default** (`agent_machine: apollo` on a project
   note), resolved as block → nearest note → `agents.writer`?

---

## 8. Recommended solution

**Address tasks to machines in Bob, and let each machine's sase-bob own exactly the
tasks addressed to it.**

1. Configure machines in Bob (`agents.machines`, with `agents.writer` as the default).
2. Store a task's machine in its recipe envelope, ```` ```sase @apollo ````. A plain
   ```` ```sase ```` still means the default machine.
3. Have Bob compute a single **owner** per request: requests schema 3 plus an
   owner-scoped writer pin. sase-bob on every machine claims, launches, and harvests
   only the requests it owns, skips foreign ones silently, and drops a request whose
   machine changes before launch.
4. Turn apollo's dispatch on (shared policy, apollo intake enabled, approved launch)
   *before* writing the first `@apollo` task, and repair the fleet enrollment so
   apollo's agents and gates are visible from athena and the Agent Card.
5. Then add the gestures: grammar 54's `%sase:<machine>` (optional machine, re-address,
   glued-payload refusal), the MACHINE menu with first-unique-letter accelerators
   (`t` → athena, `p` → apollo), `%sa` stopping at the colon, and the `%o:a` chain with
   the default preselected.
6. Make the machine visible everywhere in one visual language: a hued `● apollo` pill on
   the SASE opener row, the recipe card, the Delegate banner, the Agent Card, and the
   capture preview.

Don't route Bob tasks through `%dispatch`. It moves the process but leaves the lifecycle
behind, and pull keeps every guarantee sase-bob already has on athena: exact-digest
admission, harvest, returns, swarms, and plans.
