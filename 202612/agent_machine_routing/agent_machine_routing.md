# One machine owns every Bob agent task: the consolidated `^on-apollo` design

> **Research query:** What is the best way to implement the `^on-apollo` task in
> `~/bob/sase_bob.md` so that the feature is intuitive, reliable, and beautiful? Critique
> the plan in general: is it a good idea, or would a different approach be better? Make
> any adjustments to the requirements that are justified, call them out clearly, and end
> with a recommended solution.

![Proposed design infographic titled Two machines, one owner per task: a plain sase recipe goes to athena, the default machine, and a recipe addressed to apollo goes to apollo; t and p pick the machine in the menu; a task moves from Queued to Running to Review; if apollo is offline the task waits and never switches to athena](agent_machine_routing_infographic.png)

## Bottom line

**Build it** — machine-addressed tasks in Bob, owner-scoped sase-bob on both machines,
`t`/`p` one-key addressing, one hued `● machine` pill everywhere, and `%dispatch` left out
of Bob recipes entirely. The idea is sound and the capture gesture is the right
place to choose a machine. Two of the four researchers (cld, gem) independently converged
on the same architecture, and the lead's verification supports it:

1. **Address tasks to machines in Bob.** The capture line gains an optional machine
   slot (`%sase:apollo #plan`), stored in the task's SASE fence envelope. A plain
   `%sase: <recipe>` and a bare ```` ```sase ```` fence keep meaning "the default
   machine" — this is an **extension, not a migration** ([Adjustment A1](#adjustments-to-the-requirements)).
2. **Let each machine's sase-bob own exactly the tasks addressed to it** ("pull").
   Apollo runs the same sase-bob it already has installed, with intake turned on, and
   claims, launches, and harvests only `@apollo` requests. Bob computes [a single owner
   per request](#one-ownership-rule), so every machine agrees on who owns what. No sase-core fleet RPC work
   is needed.
3. **Do not route Bob tasks through `%dispatch`** — not now, and not after the expired
   credential is repaired. The directive moves only the process; the whole lifecycle
   sase-bob depends on (ledger, bead launch env, harvest, host-owned completion) stays
   on the launching machine, and the bead-work launcher ignores the directive entirely
   ([why dispatch is the wrong tool](#why-dispatch-is-the-wrong-tool)).

The one researcher who proposed injecting `%dispatch` at launch (grk) is overruled by
[the code audit](#why-dispatch-is-the-wrong-tool); the researcher who proposed a new fleet "task launch" RPC with a
single Athena writer (cdx) [loses on cost](#which-architecture-wins), but the
[vault format below](#storage-in-the-fence-envelope) is transport-agnostic, so cdx's push architecture remains a clean escape hatch if
multi-writer vault contention ever hurts — with zero change to capture, the vault, or
the plugins.

## The request and the ground it stands on

### What the task asks for

`^on-apollo` (wip, 2026-12-21) asks for four things: (a) `%sase:<machine> <recipe>`
capture syntax with `athena` and `apollo` configured, probably in Bob's config; (b) a
machine completion menu after the `%sa` expansion's colon (see epic `dev-1e`); (c)
first-unique-letter expansion, `%sase:t` → `athena`, `%sase:p` → `apollo`; (d) the
`%o:a` → `%o:agent` expansion at the end of a blockless task line should also chain
into `%sase:` and open that menu. The stated goal: launch SASE agents on apollo from
Obsidian tasks, because `%dispatch` "does not seem to be working appropriately" — and
even if it were, a capture-level machine seems better.

### Facts the design rests on

Facts every design below rests on, verified by the lead on 2026-12-21 unless noted:

| Fact | Evidence |
| --- | --- |
| Capture grammar is **53**; the next revision is 54 | `src/native/capture_language/mod.rs:150` (`GRAMMAR_REVISION: u32 = 53`) |
| A glued `%sase:x` today puts `x` in the **payload**: Bob skips at most one space after the colon | `src/native/capture_language/directive.rs:220` (`scan_sase_tail_in_line`); cdx probe: `Fix %sase:apollo #plan` → payload bytes are `apollo #plan` |
| A SASE fence's info string must be exactly `sase`; anything else is not a SASE block | `src/native/note_tasks/sase_blocks.rs:71` (`fence.info.trim().eq_ignore_ascii_case("sase")`) |
| `bob agents requests` is at **schema v2**; dispatch-origin vault writes are pinned to `agents.writer` (athena) | `sase bob status` on apollo (`contracts agents requests v2`); chezmoi `bob/config.yml`; `docs/agents.md` |
| apollo is a full vault peer with everything installed except intake: `bob 0.10.0+126`, `sase-bob 0.1.0`, vault synced, scheduler + gateway running, `intake off · dispatch_ok: 0 projects` | `sase bob status` on apollo (lead, live) |
| athena's enrollment of apollo is **broken right now** | `ssh athena sase machine status apollo` → `apollo error hello failed: credential_expired` (lead, live) |
| Epic `dev-1e` (`%sa` → `%sase: ` with a trailing space): the bob-cli phase `dev-1e.1.1` is **CLOSED**, the Mac phase `dev-1e.1.2` is **IN_PROGRESS** | `sase bead read dev-1e dev-1e.1` (lead); plan `sase_capture_directive.md` |
| Tag expansion already has the accelerator machinery this feature needs: claimed letter → unique name prefix → unique segment, with `overtype`, `peel`, and reparse proof | `decisions:task-tags-expand-unique-matches`; `decisions:type-accelerators-claim-one-letter`; `src/native/task_tags.rs` |
| The Obsidian Agent Card has exactly **one** gateway URL and one paired credential, pointing at athena | chezmoi `bob/config.yml` (`agent_card.gateway_url`); bob-plugins `142o-agent-gateway-model.js` |
| Telegram receiver and outbound run on athena only; `RemoteAttention` is not handled by sase-telegram, and remote-attention reconciliation runs only inside `sase tui` | gem's audit of chezmoi `sase_apollo.yml`, `sase-telegram`, and `sase` axe routines |

## Adjustments to the requirements

Each adjustment is deliberate, and each is called out.

| # | `^on-apollo` says | Adjusted to | Why |
| --- | --- | --- | --- |
| **A1** | "Migrate `%sase: <recipe>` to `%sase:<machine> <recipe>`" | **Extend, don't migrate.** The machine is optional; a space after the colon still means the default machine (`agents.writer`). No vault migration; every existing recipe and dev-1e's `%sase: ` stay valid. | All four researchers converged here. A hard migration makes the common case louder and invalidates in-flight dev-1e work. |
| **A2** | (implicit) "start running sase-bob on apollo" | Run **intake-enabled sase-bob** on apollo, owner-scoped — not a second claimer of the same tasks, and not a moved writer pin. The pin becomes *owner-scoped* rather than global. | A second unscoped tick races the first; moving the pin just relocates the single point of failure. |
| **A3** | (unstated) where the machine is stored | In the **fence envelope**: ```` ```sase @apollo ```` (first word stays `sase`; see [the storage section](#storage-in-the-fence-envelope) and [open question Q1](#open-questions)). Payload stays opaque. | Bob can paint, complete, and route on it without parsing SASE grammar; language detection survives in Obsidian, Neovim, GitHub. |
| **A4** | `%sase:t` / `%sase:p` one-key expansion | Yes — via the **existing tag-accelerator rule** (claimed unique letter → unique prefix), computed over the full catalog, with an optional explicit `key:` override in config. No new "middle letter" mode. | `t`/`p` fall out of the existing rule for `{athena, apollo}`; a future `atlas` shifts claims safely to the menu instead of mis-firing. |
| **A5** | `%o:a` chains into `%sase:` + menu | Yes, with guardrails: ≥2 configured machines; end of a new task line with no draft block (for `@route+id`, only with settled dry-run proof the stored block is absent); default machine **preselected** so `⏎` accepts and a second `⏎` submits; one `⌫` peels ` %sase:`; the tag's `overtype: "gent"` outranks the menu. | Preserves touch-typing `%o:agent`, costs exactly one extra key over today, and can never wipe a saved recipe. |
| **A6** | (unstated) rollout | **Engine before gestures**, with a fail-closed schema bump: requests **v3**, bob deployed to all three machines first, apollo intake enabled *before* the first `@apollo` task is written. | An old bob reads ```` ```sase @apollo ```` as a non-SASE fence (verified: exact-match info string) and athena would run the task as a bare direct `#agent`. An old sase-bob would ignore an additive field and claim apollo's tasks. |
| **A7** | (new) | **Refuse `%dispatch` inside Bob recipes** with a teaching row pointing at the machine slot. | [Why dispatch is the wrong tool](#why-dispatch-is-the-wrong-tool). One way to say "where". |
| **A8** | (new) | **Host-only blocks are valid**: `%sase:apollo` with no recipe means "default direct recipe, on apollo" and submits cleanly. Empty *bare* blocks stay omitted/refused as today. | Without this, `%o:a` → `p` → `⏎` cannot launch a plain direct worker on apollo without dummy recipe text. (gem, cld; overrides cdx's stricter rule.) |
| **A9** | (new) | **Per-machine gate answering is in scope** (Agent Card gateway map + per-URL pairing); **Telegram federation is an explicit follow-up epic**, not part of this feature. Repair the fleet enrollment as a phase-0 ops step (Bryan runs it; involves a secret) for TUI visibility — it is *not* on the dispatch path. | Clicking an apollo `needs_you` card against athena's gateway 404s; Telegram simply never sees apollo gates today. Running apollo in approved-launch authority shrinks the gate volume in the meantime. |

This design supersedes the older `^better-bob` idea of `#apollo`/`#athena` tags: a
second dialect on the title line, combinatorial growth `decisions:capture-percent-o-tags-tasks`
already rejected, and `#agent` is consumed on claim while the block (and its machine)
must survive for redos.

## Why dispatch is the wrong tool

Why `%dispatch` is the wrong tool (root cause, settled): gem traced the exact code paths
and cld independently corroborated the harvest half; this settles the disagreement with grk, whose design had sase-bob inject
`%dispatch:<alias>` into the compiled prompt at launch:

1. **Single workers: the directive is silently ignored.** sase-bob launches through
   `submit_task_launch_for_project` → `sase bead work` →
   `launch_planned_bead_work_agents` → the multi-prompt launcher. `maybe_dispatch_launch`
   is called only by `sase run` and the admission runtime — never on the bead-work
   path. `%dispatch:apollo` is stripped into `directives.dispatch`, nothing reads it,
   and the worker runs locally on athena. (grk's own report conceded it did not launch
   a live repro; gem's is a file-and-line audit.)
2. **Swarms: it hard-fails.** `work_sase_swarm.py` runs `scan_dispatch_directive` on
   every expanded segment, and V1 `%dispatch` forbids `%wait`, `%queue`, `%clan`, and
   `%hold` — exactly the directives `#research_swarm` and `#plan` chains emit.
3. **Harvest: remote runs are invisible.** `host_completion.lookup` and
   `lookup_research_clan` scan the **local** `~/.sase/projects/` artifact directories.
   A worker on apollo would leave athena's request stuck at `Queued` → `Held · launch
   unproven`.
4. **The bead identity travels in the launch env** (`SASE_BEAD_ID`, commit-expectation
   stamps), and `%dispatch` forwards only the prompt. Attribution and the return
   contract break even when the process does start remotely.
5. **It needs a live cross-machine credential, which is expired today** (verified
   live). Remote preflight additionally refuses dirty checkouts, unpublished heads, and
   local-only attachments — the normal state of a captured Bob task.

Fixing all of that means forwarding bead env across the fleet, remote harvest RPCs, and
lifting V1 directive limits: sase-core work with a large blast radius. Running the same
sase-bob on apollo needs none of it. **Consequently, `%dispatch` inside a Bob recipe
should be refused with a teaching row** ([Adjustment A7](#adjustments-to-the-requirements)) — one way to say "where", not
two.

## Which architecture wins

**Pull wins; cdx's push stays the escape hatch.**

| Dimension | **Pull: sase-bob on each machine (cld, gem — recommended)** | Push: one writer + new fleet task RPC (cdx) | Push: inject `%dispatch` (grk) |
| --- | --- | --- | --- |
| Swarms, `#plan` fan-out, `%q`, `%w`, enforcement | Native day 1 (local `sase bead work` on apollo) | Native once 4+ new Rust/Python fleet RPCs exist | Blocked by V1 directive limits |
| sase-core changes | **None** | Fleet contract, gateway routes, binding pins, adapters | Large (env forwarding, remote harvest) |
| Fault isolation | apollo keeps working when athena is down | athena is a single point of failure for admission | Same |
| Vault concurrency | 3 writers (Mac, athena, apollo), disjoint by ownership; adjacent-line Git conflicts possible, recovered by existing `raced`/`reclaimed`/digest-recheck paths | Single daemon writer (best) | Single writer |
| Works today | Yes — apollo only lacks intake and an address | Needs credential repair + new RPCs | Credential expired; code path ignores it |

The vault is **already** a multi-writer system (Mac Obsidian/Capture plus athena's
sase-bob), and sase-bob was built to survive async Git sync: exact-digest admission,
`digest_mismatch`, `stale_note`, `raced`, `reclaimed`, atomic anchor/bind retries.
Pull adds one more writer under strictly disjoint ownership. Agent-note filenames never
collide because bead IDs are serialized by the shared `<project>--beads` sidecar.

What survives from cdx regardless of transport: never auto-fall-back to another
machine ("a task that says apollo and runs on athena is the bug this feature exists to
remove" — grk, same conclusion), fail-closed version skew, the lost-write drill in the
[acceptance tests](#acceptance-tests), and honest chip copy (capture success means *saved*, not
*running*).

### One ownership rule

The one ownership rule, computed by Bob so every machine agrees:

```mermaid
---
title: "Which machine owns a Bob #agent request?"
accTitle: "Request ownership rule"
accDescr: "A request's owner is its SASE block's machine when that machine is configured, otherwise the default machine, which also refuses unknown machines visibly. Every non-owner machine skips the request as foreign."
config:
  flowchart:
    rankSpacing: 20
    nodeSpacing: 18
    wrappingWidth: 250
---
flowchart TD
  Q1{{"`**Block names a machine?**`"}}
  Q2{{"`**Machine configured?**`"}}
  DEF["`**Default machine owns it**<br/>agents.writer, today athena`"]
  OWN["`**That machine owns it**<br/>claims, launches, harvests, writes`"]
  REF["`**Default machine refuses it**<br/>visible AGENT row: unknown machine`"]
  SKIP["`**Every other machine**<br/>skips it as foreign`"]
  Q1 -->|"No: plain sase fence"| DEF
  Q1 -->|"Yes: sase @name"| Q2
  Q2 -->|Yes| OWN
  Q2 -->|No| REF
  OWN -->|"all others"| SKIP
  DEF -->|"all others"| SKIP
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class Q1,Q2 decision
  class DEF,OWN,SKIP outcome
  class REF risk
```

*Exactly one machine owns each request, and Bob computes the owner: an unknown machine
falls to the default machine as a visible refusal, never an orphan.* (Rendered with
Mermaid CLI 12.0.0 under the PDF config at 846.6 × 738 px, fit 77.1%.)

## The design

### Configuration

One place: Bob's config, chezmoi-managed.

```yaml
# ~/.config/bob/config.yml
agents:
  writer: athena            # unchanged; now "the default machine"
  machines:
    - name: athena          # lowercase slug, SASE machine alias
      label: home server
      color: indigo         # optional palette slot; Bob reports the hue
      gateway_url: https://athena.tail297af1.ts.net
    - name: apollo
      label: rendezvous server
      color: amber
      gateway_url: https://apollo.tail297af1.ts.net
      # key: p              # optional explicit accelerator override
```

Validation fails closed (`config_invalid`): unique lowercase slugs, `writer` must be a
member, optional `key` must be a letter of the name and unique. An absent `machines:`
means a one-machine world — exactly today's behavior, and the whole feature stays
inert (dev-1e behavior unchanged, no menu). Completion reads only this in-memory list:
no subprocess, no vault read, no network on the typing path
(`decisions:capture-keystrokes-have-latency-budgets`). Enrollment and authorization stay
on the SASE side; `sase bob doctor` cross-checks the two (every configured machine
enrolled or local, writer a member) — per tick, never per keystroke. The Mac stays off
the list: it sleeps (tailnet.md), so it is a bad launch target.

On the SASE side (chezmoi): move the shared `bob_sase` policy from `sase_athena.yml`
into base `sase.yml`; the apollo overlay enables the `bob_dispatch` tick,
`dispatch.enabled`, its `dispatch_ok` projects, and `feature_flags.approved_launch:
true`. Coordinate `dispatch_ok` edits with `^remove-area-prj-allowlists`, which is
already in flight on that key.

### Storage in the fence envelope

```markdown
- [ ] #task Rebuild the gateway pairing flow #agent ^gw-pair
	```sase @apollo
	%m:opus #plan
	```
```

- The **first word stays `sase`**, so Obsidian's code-block language split, Neovim
  injection, and GitHub highlighting are untouched. This rules out gem's single-token
  `sase:apollo` spelling. Between cld's `sase @apollo` and cdx's `sase machine=apollo`,
  prefer `@apollo`: terser, and it follows capture's own sigil rule — `@` says *where*
  (`decisions:capture-sigils-say-where-what-how`). `machine=apollo` remains the
  fallback if Bryan prefers self-documenting attributes ([open question Q1](#open-questions)).
- Bob owns the envelope; the payload stays opaque UTF-8. The payload `revision` stays a
  pure hash of payload bytes; the machine is a separate field **mixed into the intent
  digest and the request fingerprint**, so re-addressing a task is a new intent (a new
  launch decision), never silent drift, while recipe-identity checks stay payload-pure.
- A block with no machine means the default machine. Host-only blocks (empty body with
  `@machine`) are valid (A8). Writers emit the canonical lowercase form; `bob task
  tidy` normalizes tolerant spellings. `move`/`archive` carry the envelope byte for
  byte; `split` leaves it; `merge` coalesces only equal (machine, payload) pairs —
  same payload on different machines refuses (`merge_sase_block_conflict`). Signed
  agents still cannot touch the block or its machine.
- Rejected again for the record: machine in the payload (`%dispatch` — [the wrong tool](#why-dispatch-is-the-wrong-tool)), per-machine
  tags ([rejected with the adjustments](#adjustments-to-the-requirements)), a second field on the title line, and sidecar files
  (`decisions:task-owned-sase-blocks` already litigated the envelope's home).

### Ownership contracts

Requests v3, with an owner-scoped pin:

- **`bob agents requests` bumps to `schema_version: 3`** (deliberately breaking so old
  bridges refuse instead of misrouting). Each record gains
  `machine: {name, source: "block"|"default", known, owner}` with `owner` computed
  against the current host's slug; a top-level `machines: {current_host, default,
  configured}` block rides along so sase-bob needs zero config duplication.
- **The writer pin becomes owner-scoped.** `anchor`, `refuse`, `bind -s claimed
  --origin dispatch`, and `update --origin dispatch` succeed on host H only for
  requests H owns; everything else exits fail-closed (`wrong_machine`). Claim stamps
  sparse frontmatter `dispatch_host: <slug>` (derived from the hostname, never
  caller-supplied) on the agent note, and reactions/harvest filter by it, with legacy
  hostless notes falling to the default machine.
- **sase-bob requires v3** and partitions every stage with one shared
  `owner_of(request)` helper: intake drops foreign records before settle (tick summary
  counts `foreign=N`); the default host refuses unknown machines visibly; reservation
  pins the owner and **drops** (not holds) a request whose machine changes before
  launch — a hold would end in revoke and hand the drafted bead to TaskTriage as
  `ready`, duplicating the work (cld's catch).
- **Caps and review:** daily caps stay per-host ledgers (12 + 12); `unreviewed_hold`
  stays global because it counts review notes in the shared vault.
- **Sync hygiene:** stagger the two ticks (offset ~30 s) and nudge `bob vault-sync -q`
  after any mutating tick; every write already re-checks exact digests, so a lost write
  retries rather than misapplies.
- **Legacy sweep at intake:** during rollout, the default host holds (for review, with
  a one-line fix) any *armed* request whose payload's first token is a configured
  machine name — the one shape an old client could have authored meaning a target
  (cdx's "machine saved as prose" hazard).

[The reservation-change diagram](#figure-reservation-change) contrasts the proposed drop with
the rejected hold, following the path by which a held request would duplicate the work.

<div id="figure-reservation-change">

```mermaid
---
title: "Why drop a reservation when a task changes machines?"
accTitle: "Proposed response to a machine change before launch"
accDescr: "After athena reserves a request, changing its target to apollo makes athena drop the reservation. A hold instead would send duplicate work to TaskTriage."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 24
    wrappingWidth: 250
---
flowchart TD
  PIN["`**Task reservation**<br/>athena is the owner`"]
  MOVE["`**Target changes to apollo**<br/>The recipe stays the same`"]
  DROP["`**Drop the reservation**<br/>athena avoids a duplicate`"]
  HOLD["`**Hold the request**<br/>Revocation follows`"]
  DUP["`**TaskTriage gets the draft**<br/>This duplicates the work`"]
  PIN -.->|"Before launch"| MOVE
  MOVE -.->|"Proposed action"| DROP
  MOVE -.->|"Rejected alternative"| HOLD
  HOLD -.->|"Draft marked ready"| DUP
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class PIN,MOVE focus
  class DROP outcome
  class HOLD,DUP risk
  class PIN,MOVE,DROP proposed
```

_When the target changes to apollo before launch, dropping athena’s reservation prevents the same work from entering the queue twice._

</div>

### Capture grammar

This is the next revision, 54 — `feat(capture)!`.

The colon slot is reinterpreted: today a glued `%sase:x` is payload (verified).
[The machine-name safeguards diagram](#figure-machine-name-safeguards) sets today's
reading beside the proposed one, showing where a typo would be refused and an ambiguous
armed request held for review during rollout.

<div id="figure-machine-name-safeguards">

```mermaid
---
title: "How would Bob catch a misread machine name?"
accTitle: "Today’s grammar and the proposed rollout safeguards"
accDescr: "Today the name apollo becomes recipe text. During rollout, the default host holds armed requests that start their recipe with a machine name. With grammar 54, Bob accepts configured names and refuses typos."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  subgraph NEW["Proposed · grammar 54"]
    C["`**Capture**<br/>%sase:apollo #plan`"]
    D["`**Saved recipe**<br/>#plan`"]
    T["`**Capture with a typo**<br/>%sase:apolo #plan`"]
    R["`**Capture refused**<br/>Bob suggests apollo`"]
    C -.->|"Sets target to apollo"| D
    T -.->|"Unknown name"| R
  end
  subgraph OLD["Today · grammar 53"]
    A["`**Capture**<br/>%sase:apollo #plan`"]
    B["`**Saved recipe**<br/>apollo #plan`"]
    A -->|"Keeps apollo as text"| B
  end
  REVIEW["`**Proposed rollout check**<br/>Default host pauses for review`"]
  B -.->|"If armed during rollout<br/>and apollo is configured"| REVIEW
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class A,B,C,T focus
  class D outcome
  class R,REVIEW risk
  class C,D,T,R,REVIEW proposed
  style OLD fill:none,stroke:#3B78C2
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_The proposal catches typos during capture and flags armed recipes that begin with a configured machine name during rollout._

</div>

Under grammar 54, when `agents.machines` is configured, a glued token is a **machine name**:

| Typed on a task line | Meaning | Written |
| --- | --- | --- |
| `%sase: #plan` | recipe on the default machine (unchanged) | ```` ```sase ```` |
| `%sase:apollo #plan` | recipe on apollo | ```` ```sase @apollo ```` |
| `%sase:apollo` (new task) | default direct recipe on apollo ([A8](#adjustments-to-the-requirements)) | ```` ```sase @apollo ```` + empty body |
| `@note+id %sase:apollo` | **re-address**: keep the stored recipe, move it to apollo | machine changed, payload kept |
| `@note+id %sase: #plan` | replace the recipe, **keep** its machine | payload changed, machine kept |
| `%sase!` | clear recipe and machine together (armed + explicitly targeted: see [Q6](#open-questions)) | — |
| `%sase:apolo #plan` | refuse `unknown_sase_machine` · rewrite `%sase:apollo #plan` | — |
| `%sase:#plan` | the sigil commits the default host: treated as `%sase: #plan` | ```` ```sase ```` |
| child fence ```` ```sase @apollo ```` | multi-line recipe on apollo | same |

Submit rules, in order (grk's, with the prose fallback removed): (1) a space right
after the colon means default host, whole tail is recipe; (2) a glued token opening
with a recipe sigil (`#`, `%`, `+`, `{`) means default host — this preserves dev-1e's
`%sa#plan` promise; (3) an exact configured name is the machine, rest is recipe; (4)
anything else refuses with the menu and a near-name rewrite. Three researchers refuse
unknown glued words; grk's "unknown word is prose" is rejected because `%sase:apolo`
must never become recipe prose silently running on athena. Prose recipes keep their
spelling: type the space.

`capture-parse` emits a `sase_machine` span (machine hue) between the directive span
(teal, dev-1e) and the payload spans (soft, unchanged, still the sase-LSP's virtual
document); `capture --dry-run` reports `machine` and `existing_sase_block.machine`, and
diff rows show both fields (`recipe → #plan · stays on ● apollo`). The Mac stays a thin
client: `SasePayload.swift` stops hard-matching literal `"%sase: "` and consumes
Bob-reported marker bounds (`decisions:mac-capture-is-a-thin-client`).

### Completion: the menu, the accelerators, the chain

**One engine, already shipped.** The `sase_machine` context reuses the tag-expansion
contract (`decisions:task-tags-expand-unique-matches`,
`decisions:type-accelerators-claim-one-letter`): an explicit `key:` claim wins; else
the first letter of the name that appears in **no other** configured name is the
claimed letter (`t` athena, `p` apollo — exactly the requested behavior, since `a` is
shared); else unique name prefixes (`at`, `ap`); two matches keep the menu; auto-apply
only after a one-shot reparse proof; `overtype` absorbs the rest of a typed name so
`%sase:apollo ` typed in full needs no Backspace; expansion never submits.

**`%sa` stops at the colon** when ≥2 machines are configured (`%sase:▌`, menu open);
`Space` or a recipe sigil accepts the default and inserts dev-1e's exact bytes
(`%sase: `); with <2 machines, dev-1e behavior is untouched. Sequencing: dev-1e's Bob
phase is closed and its Mac phase is in flight — **land dev-1e as-is**, then grammar 54
changes the rewrite endpoint (cld's order; grk's "amend dev-1e first" is moot for the
closed half).

**The `%o:a` chain** ([A5](#adjustments-to-the-requirements)): at the end of a new task line with no draft block (or an
`@route+id` with settled proof of absence), the proved `agent` expansion appends
` %sase:` as a peelable lead and opens the menu with the default row preselected:

```text
Rebuild the gateway pairing flow %o:a▌
         ↓ one keystroke
Rebuild the gateway pairing flow %o:agent %sase:▌
┌─ MACHINE ─────────────────────────────────────┐
│ ▸ a‗t‗hena   default · home server          t │
│   a‗p‗ollo   rendezvous server              p │
└───────────────────────────────────────────────┘
  Where should this run? · ⏎ default · ⌫ keep %o:agent
         ↓ p
Rebuild the gateway pairing flow %o:agent %sase:apollo ▌
→ dev 🔒 · runs on ● apollo · add a recipe, or ⏎ to capture
```

`⏎` accepts the preselected default and a second `⏎` submits — Return never both
accepts and expands (`decisions:capture-type-expansion-types-the-lead`); one `⌫` peels
` %sase:` leaving `%o:agent`; `g`/`e`/`n`/`t` stay absorbed by the tag's overtype before
any key reaches the machine query; paste, IME, draft restore, and caret motion never
chain. The chain rides the existing `continuation` field record completion already
uses, so the Mac applies Bob's bytes without learning grammar.

### Making it beautiful (one visual language, every surface)

- **A machine is always `● name` in its configured hue** — the same pill on the SASE
  opener row (after the `< >` glyph), the bob-sase recipe card badge row (next to
  `↳ project` / `🔒`), the Task Card Delegate banner, the Agent Card header, the
  capture preview strip, and `sase bob status`. A hostless block on an *armed* task
  shows a dim borderless `● athena` so "where will this run?" is always answered at a
  glance; inert drafts show a pill only when the machine is explicit; legacy bare
  fences on unarmed tasks show nothing.
- **Capture inks, three beats:** tag hue for `%o:agent`, dev-1e's directive teal for
  `%sase:`, the machine's hue (medium weight) for the name, unchanged soft LSP colors
  for the recipe. The menu underlines each claimed letter exactly as tag rows do, rows
  in configuration order, the default row first and labeled `default`; a disabled or
  unenrolled row stays visible and inert. No latency badges, no traffic lights, no
  animated resorting, no robot on the capture row (cdx).
- **Honest chips** (cdx): capture success means **saved** — the tick is scheduled, with
  a two-observation settle, so a "Running" toast would routinely be false. Chip states:
  `Queued for apollo` → `Running on apollo` → `Review · apollo`; a quiet
  `Checking apollo · seen 4m ago` when evidence is stale; a held task names the next
  action (`Apollo unavailable · check connection`); never an optimistic second Launch
  button. The agent note keeps the distinction between requested machine and observed
  `host:`.
- **Refusals teach:** every hold carries the one-sentence fix (`unknown machine apolo ·
  use apollo or athena`, `%dispatch isn't used in Bob recipes · write %sase:apollo`).

### Gates and notifications

- **Obsidian Agent Card (in scope, plugins phase):** resolve the gateway from the
  note's machine via `agents.machines[].gateway_url`; upgrade device-local pairing
  storage to a per-URL credential map (v2) with transparent migration of the existing
  athena credential; the Pair command picks a machine and shows pairing status. This
  overlaps the open `^configure-sase-gateway` task — fold them together.
- **Telegram (follow-up epic, out of scope):** apollo's plan/question gates will not
  reach Telegram until an axe remote-attention sync job plus `RemoteAttention` handling
  land in sase/sase-telegram. Interim: approved-launch authority on apollo removes
  launch gates; remaining gates are answerable in the Agent Card (after this feature)
  and `sase tui`.
- **Enrollment repair (phase 0, ops):** `sase machine repair apollo` from athena with a
  fresh bootstrap — Bryan runs it (secret). Off the dispatch path, but it restores
  fleet visibility (TUI attention) and ad-hoc `sase run %dispatch`.

## Reliability checklist

| Risk | Mitigation |
| --- | --- |
| Old bob reads ```` ```sase @apollo ```` as a plain fence → athena runs the task bare; old `tidy` could even file the fence into Notes | Ship bob to all three machines first; **schema v3** makes any mismatched bob/sase-bob pair refuse intake; the Mac gates machine writes on negotiated grammar 54, including restored drafts |
| Old sase-bob ignores an additive machine field and claims apollo's tasks | v3 is a bump, not an additive field; the bridge pins the contract |
| apollo's first intake run **baselines** existing tags and fires none | Enable apollo intake **before** the first `@apollo` task exists (or re-tag after) — [phase order below](#phases) |
| Two ledgers double-launch one task | Impossible by construction: Bob computes one owner; non-owners never anchor, claim, or write; reservation pins the owner and drops on re-address |
| apollo down → its tasks sit unclaimed | Visible by design: the pill names the machine; `sase bob status` on the default host lists `foreign: apollo ×N (oldest …)`; optional watchdog row later |
| Typo machine | Refused at capture (unknown name) *and* at intake (default host writes the AGENT refusal row) — defense in depth, never an orphan |
| Policy drift between hosts | Shared `bob_sase` policy in base `sase.yml`; per-host only the tick switch, `dispatch_ok`, caps; `sase bob doctor` compares contract versions across hosts |
| Adjacent-line vault merge conflicts | Existing union-merge + quarantine + digest-recheck paths; staggered ticks + post-mutation sync nudge shrink the window |

## Rollout plan

Engine before gestures ([A6](#adjustments-to-the-requirements)): hand-typed ```` ```sase @apollo ```` works days before the
menu exists, and the gestures can never outrun the classifier.
[The apollo smoke-test diagram](#figure-apollo-smoke-test) orders the proposed checks, from
matching v3 schemas to apollo's hostname, that would come before the menu ships.

<div id="figure-apollo-smoke-test">

```mermaid
---
title: "When can the proposed machine menu ship?"
accTitle: "Testing local execution on apollo before exposing capture controls"
accDescr: "The request schema must match. Start intake before adding the first task, since existing tags are skipped. Confirm the hostname on a hand-written task before shipping the menu."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 16
    wrappingWidth: 240
---
flowchart TD
  V{{"`**Both use requests v3?**`"}}
  STOP["`**Version mismatch**<br/>Intake refuses requests`"]
  BASE{{"`**Intake before first task?**`"}}
  TAG["`**Existing tags skipped**<br/>Tag the task again`"]
  TEST["`**Type an @apollo task**<br/>Report hostname only`"]
  RESULT{{"`**Hostname is apollo?**`"}}
  WAIT["`**Execution unproven**<br/>Delay the menu`"]
  OK["`**Smoke test passed**<br/>Menu can follow`"]
  V -.->|"No"| STOP
  V -.->|"Yes"| BASE
  BASE -.->|"Yes, on apollo"| TEST
  BASE -.->|"No, already tagged"| TAG
  TEST -.->|"Check the result"| RESULT
  RESULT -.->|"No or untested"| WAIT
  RESULT -.->|"Yes"| OK
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class V,BASE,RESULT,TEST decision
  class STOP,TAG,WAIT risk
  class OK outcome
  class V,BASE,RESULT,TEST,STOP,TAG,WAIT,OK proposed
```

_Once Bob and sase-bob agree on request schema v3, verify that a hand-typed task returns apollo’s hostname before shipping the menu._

</div>

### Phases

| Phase | Repo | Work | Size |
| --- | --- | --- | --- |
| 0 | ops (Bryan) | `sase machine repair apollo` (fresh bootstrap, secret) | xsmall |
| 1 | bob-cli | `agents.machines` config + validation; envelope parsing (`sase @m`, host-only blocks, shared vectors); machine in intent digest/fingerprint; requests **schema 3**; owner-scoped writer pin + `dispatch_host` stamp; refusal codes | medium |
| 2 | sase-bob | Require v3; `owner_of` partitioning across scan/intake/draft/claim/reactions/harvest; drop-on-re-address; `%dispatch`-in-recipe refusal; host-only → direct defaults; status/doctor/preview report machines | medium |
| 3 | chezmoi | `agents.machines`; shared policy to base `sase.yml`; apollo overlay (tick on, `dispatch_ok`, approved_launch); **enable apollo intake before the first `@apollo` task** | small |
| — | *milestone* | Hand-typed ```` ```sase @apollo ```` task runs end to end on apollo (smoke: "report hostname; change nothing" in a private project) | — |
| 4 | bob-cli | Grammar 54: machine token + submit rules + re-address + spans; `sase_machine` completion context with tag-rule accelerators; `%sa` stops at the colon; `%o:a` chain via `continuation`; bench before/after | large |
| 5 | bob-plugins | Fence twins + vectors; opener/card pills + dim default ghost; Delegate machine row; Agent Card multi-gateway + v2 pairing (fold `^configure-sase-gateway`); deploy via `bob plugins sync` | medium |
| 6 | bob-mac-capture | MACHINE menu rows, underlined accelerators, hue spans, chain apply/peel, marker-bound `SasePayload`; fixtures from phase 4; exact-SHA macOS CI | medium |
| 7 | sase + sase-telegram | Follow-up epic: axe remote-attention sync + `RemoteAttention` Telegram delivery/callbacks | separate epic |

### Acceptance tests

Acceptance tests that matter most: the mixed-version drill (old bob or old bridge
anywhere → intake refuses, nothing misroutes); the re-address drill (`@note+id
%sase:apollo` after athena reserved → old owner drops, no duplicate bead); kill vault
sync mid-tick and restart → one bead, one budget debit, one worker, one truthful
return; `%o:a → p → ⏎ ⏎` lands a direct apollo task; a swarm recipe on apollo; an
Agent Card gate answered against apollo's gateway. Golden capture fixtures: shortcuts,
collisions, overtype, undo/peel, paste, IME, CRLF, emoji payloads, `%s`/`%s3`, clear,
promotion/preload, same-payload-different-machine merge refusal. Bench
`scripts/dev/bench_capture` + Mac `Scripts/capture-perf-report` before/after (menu ≤50
ms, settled preview ≤150 ms p95).

### Release and decision records

Release/process notes for the planner: grammar 54 and schema 3 are `!` contract breaks
riding the daily train — no `Cargo.toml`/`CHANGELOG.md` edits
(`decisions:bob-cli-releases-ride-a-daily-train`). New decision records to propose
after acceptance (through `/sase_memory_write`, never direct edits): **"A Bob #agent
request has exactly one owning machine"**; partial supersedes of
`decisions:task-owned-sase-blocks` (envelope gains `@machine`) and
`decisions:capture-edits-sase-blocks` (grammar 54); a glossary strand for **Machine**.
Governing records to cite: the two above plus `decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets`,
`decisions:task-tags-expand-unique-matches`,
`decisions:type-accelerators-claim-one-letter`,
`decisions:capture-type-expansion-types-the-lead`,
`decisions:capture-percent-o-tags-tasks`, `decisions:capture-tags-existing-tasks`,
`decisions:capture-sigils-say-where-what-how`.

## Open questions

Each question has a recommended default.

1. **Envelope spelling:** ```` ```sase @apollo ```` (default — sigil-consistent, terse)
   or ```` ```sase machine=apollo ```` (self-documenting, attribute-extensible). Both
   keep the first word `sase`.
2. **Accepting the menu's default row:** write explicit `@athena` (default — the
   choice survives a later default change) while `Space` keeps today's hostless bytes;
   or always hostless.
3. **Return on the untouched chain menu:** accept the preselected default, second
   Return submits (default — one extra key, explicit machine on every armed task).
4. **Per-machine daily caps 12 + 12:** yes (default). A global cap needs shared state;
   don't build it now.
5. **apollo starts in approved-launch authority (no Launch gates):** yes (default) —
   matches Bryan's standing preference and shrinks the Telegram gap.
6. **`%sase!` on an armed task whose block names a non-default machine:** refuse with a
   hint (default — clearing would silently re-route execution to athena); plain tasks
   clear as today.
7. **Note-level default machine** (`agent_machine:` frontmatter, block → note →
   writer): defer (default). Revisit once per-task addressing has mileage.
8. **Telegram federation:** separate follow-up epic (default), not a blocker.
9. **Enrollment repair now:** yes (default) — phase 0 ops, independent of everything
   else.

## Evidence and limits

### Inputs

This is the lead consolidation of 2026-12-21, for `~/bob/sase_bob.md#^on-apollo`. Its inputs
were `agent_machine_routing__cdx.md`, `agent_machine_routing__cld.md`,
`agent_machine_routing__grk.md`, and `agent_machine_routing__gem.md`, plus the lead's own
source, live-state, bead, and decision-record
[verification](#what-the-lead-verified). Where the reports disagreed, this report says which
side wins and why.

### What the lead verified

Lead verification (2026-12-21, on apollo): `GRAMMAR_REVISION = 53`
(`capture_language/mod.rs:150`); `scan_sase_tail_in_line` one-space skip
(`capture_language/directive.rs:220`); exact `sase` info-string match
(`note_tasks/sase_blocks.rs:71`); `sase bob status` (requests v2, apollo intake off,
bob 0.10.0+126, sase-bob 0.1.0); `ssh athena sase machine status apollo` →
`credential_expired`; `sase bead read dev-1e dev-1e.1` (phase 1 closed, Mac phase
wip); decision bodies `task-owned-sase-blocks`, `capture-edits-sase-blocks`,
`type-accelerators-claim-one-letter`, `task-tags-expand-unique-matches` read through
audited memory reads. The four input reports supply the deeper audits cited in the sections on [adjustments](#adjustments-to-the-requirements),
[dispatch](#why-dispatch-is-the-wrong-tool), [architecture](#which-architecture-wins), and [the design](#the-design):
gem's `%dispatch`/Telegram/gateway code paths, cld's live service inventory and
ownership semantics, cdx's parser/fixture probes and failure drills, grk's
grammar/accelerator interaction spec.

### What was not verified

Not verified here: gem's exact sase file/line references were not independently
re-opened (two independent audits agree on every load-bearing claim); no agent was
launched on apollo and no `%dispatch` repro was run against a real bead; menu latency
with the new context is projected from dev-1e's measurements, not measured. The first
implementation plan should treat the [milestone smoke test](#phases) as the gate before any
capture UI ships.
