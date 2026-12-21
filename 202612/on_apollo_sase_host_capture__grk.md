# Launch an Obsidian agent on Apollo from the capture line

**Question.** How should `^on-apollo` let a captured Bob task run a SASE agent on Apollo, and is the proposed `%sase:<machine> <recipe>` syntax the right shape?

**Recommendation.** Keep a single sase-bob bridge on Athena, the vault's writer host. Let the capture line name an enrolled machine in a slot of its own, store that name beside the recipe, and have Athena launch locally for itself or by remote dispatch for Apollo. The host is a routing choice. The recipe stays opaque SASE.

The idea is sound. The capture gesture is the right place to choose a machine. Standing up a second sase-bob tick on Apollo is the part to drop.

```mermaid
---
title: "Where does a captured agent task run?"
accTitle: "Captured agent task host routing"
accDescr: "The capture host becomes a request field. The Athena bridge runs the agent locally when the host is the writer, dispatches it when the host is an enrolled machine and the launch is allowed, and holds it otherwise."
config:
  flowchart:
    rankSpacing: 28
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  LINE["`**Capture line**<br/>host beside the recipe`"]
  FIELD["`**Request field**<br/>recipe stays opaque`"]
  BRIDGE["`**Athena bridge**<br/>only sase-bob tick`"]
  Q1{{"`**Writer host?**`"}}
  Q2{{"`**Remote allowed?**`"}}
  LOCAL["`**Run on athena**<br/>no remote directive`"]
  REMOTE["`**Run on that machine**<br/>enrolled target`"]
  HOLD["`**Hold on the task**<br/>name the blocker`"]
  LINE --> FIELD --> BRIDGE --> Q1
  Q1 -->|Yes| LOCAL
  Q1 -->|No| Q2
  Q2 -->|Yes| REMOTE
  Q2 -->|No| HOLD
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  class LINE,FIELD,BRIDGE focus
  class Q1,Q2 decision
  class LOCAL,REMOTE outcome
  class HOLD risk
```

*One bridge on the writer host reads the capture host and either runs the agent there, sends it to an enrolled machine, or holds the task with a named reason.*

![Where a captured agent task runs](on_apollo_sase_host_capture__grk.png)

Rendered with Mermaid CLI 12.0.0 at 575.7 × 874 px, fit 100%.

## What the task asks for

`~/bob/sase_bob.md` `^on-apollo` (in progress, created 2026-12-21) asks for three things:

1. Change Bob capture from `%sase: <recipe>` to `%sase:<machine> <recipe>`, with `athena` and `apollo` configured, probably in Bob's config.
2. After the `%sa` expansion, open a machine menu at the colon. The first unique character of a name expands it: `%sase:t` becomes `%sase:athena`, and `%sase:p` becomes `%sase:apollo`. The menu should follow the completion work in the `dev-1e` epic.
3. When `%o:a` expands to `%o:agent` at the end of a task line that has no SASE block, also insert `%sase:` and open that menu.

The stated goal is to launch SASE agents on Apollo by creating Obsidian tasks. The note treats `%dispatch` as unreliable, and treats a machine on the capture line as the better design even if dispatch were fixed.

A blocked sibling under `^better-bob` had guessed at per-machine tags (`#apollo`, and renaming `#agent` to `#athena`). That guess is older (2026-12-16) and is the wrong layer.

## What is already true

These facts are the ground the design has to stand on.

**The recipe is already a task-owned fence, and Bob does not read it.** `decisions:task-owned-sase-blocks` puts one bare `sase` fence in Zone 3. Bob stores the payload as opaque UTF-8, imports no SASE code, and reports it on `bob agents requests` (schema 2) as `sase_block` plus a `sha256:` revision. `decisions:capture-edits-sase-blocks` writes that payload from a trailing `%sase: <text>` or a child fence, and clears it with `%sase!`. `%o:agent` before the recipe arms `#agent` in the same write. `decisions:mac-capture-is-a-thin-client` means the Mac panel only paints spans and rows Bob returns.

Today's capture panel already shows the empty marker. The screenshot on `[[dev#^sase-capture-dir]]` is a live draft ending in `%o:agent %sase:`, with the footer "Add a recipe after %sase:". The marker is still drawn in the title's ink. That gap is the in-flight `dev-1e` epic (`dev-1e.1`, plan `sase_capture_directive`, status wip as of this writing).

**`dev-1e` expands `%sa` to a recipe slot, with a space.** Its accepted interaction is:

```text
Fix @work:demo %o:agent %sa▌
Fix @work:demo %o:agent %sase: ▌
```

Typing the final `a` inserts `%sase: ` and leaves the caret ready for `#plan`. There is no catalog and no second completion request. The plan says to leave grammar 52 alone and to leave dispatch, the writer, and the language server alone. A leading space after the colon is therefore the current contract for "the rest of this line is the recipe."

**Tag expansion already has the accelerator the machine menu should copy.** `docs/capture.md` and `src/native/task_tags.rs` expand `%o:` when one listed tag is proved, in this order: a claimed one-letter accelerator, then a unique name prefix, then a unique `_` / `-` / `/` segment. `%o:a` becomes `%o:agent` with `overtype: "gent"`, so the rest of the word is absorbed and Return does not submit. Two matches keep the menu. A substring never counts.

**Agents are launched by one bridge, on one writer.** `docs/agents.md` pins every dispatch-origin vault write to `agents.writer`. On Athena that value is `athena` in `~/.config/bob/config.yml`. `bob agents anchor`, claim, `update -O dispatch`, and `refuse` exit `not_writer` on any other host. Manual binds ignore the pin. sase-bob's own docs call the ledger Athena-local and run one `bob_dispatch` tick. The Obsidian agent-card gateway in that same config points at `https://athena.tail297af1.ts.net`.

**Apollo is already the enrolled remote, and it is the wrong place to run the tick.** Checked 2026-12-21: `sase machine list` on Athena prints `apollo`, configured, `builtin@tailnet`, `https://apollo.tail297af1.ts.net`. The same command on Apollo prints no remote machines. Apollo is a DigitalOcean rendezvous server (`tailnet.md`). Athena is the home server. From Apollo, `%dispatch` has an empty catalog because machine aliases are viewer-local to the controller.

**`%dispatch` is real, and it is a poor fit for a Bob recipe.** SASE strips one `%dispatch:<alias>` and runs the rest of the prompt on that machine (`sase/memory/dispatch.md`, `docs/reference/integrations/remote-dispatch.md`). `%dispatch:local` is reserved. V1 refuses the combination with `%wait`, `%queue`, `%clan`, or `%hold` (`scan_dispatch_directive` in `src/sase/macro/_directive_scan.py`). sase-bob allows a `%dispatch` inside a block: the forbidden authored directives are identity (`%id`, `%clan`) and `%repeat` (`bob_sase/sase_block.py`). The compiler then injects its own `%id(!<bead>, bead=<bead>)` (`work_sase_block.py`). Swarm compilation calls `scan_dispatch_directive` on each segment, so a research swarm that also carries `%q`, `%clan`, or `%hold` fails at compile time.

Remote launch also refuses a dirty checkout, a branch with no upstream, an unpublished `HEAD`, and local-only payload fields (`launch_units`, `inputs`, `attachments`, `files`, `image_path`) in `src/sase/dispatch/launch_preview.py`. A Bob task is usually captured while a project tree is dirty, and its bead often carries vault attachments. That is the practical reason `%dispatch` "does not seem to be working" inside a recipe, beyond the fact that the capture panel never offers it.

**The task snapshot is quoted.** `bob_sase/prompt.py` fences the vault text so `#` macros and `%` directives inside the task body do not run. Only the Zone 3 recipe is a launch prompt. Putting the machine in the task title, or in a `#apollo` tag, would not select a host.

## Critique

The goal is the right one. Choosing the machine while capturing the task is more legible than burying `%dispatch:apollo` in a recipe the user also uses for `#plan`, `%m:`, and `%q`. It matches how `%o:agent` already sits on the task line: a Bob fact, decided before the opaque tail.

The proposed syntax is the right family. `%sase:apollo #plan` reads like `%o:agent` and like `%dispatch:apollo`: marker, colon, name, then the payload. A menu at the colon, with a one-key accelerator, is the same muscle as `\o;a` for `#agent`. `decisions:mac-capture-is-a-thin-client` already requires that menu to come from `bob capture-complete`, which the `dev-1e` plan is wiring up.

Three parts of the note should change, and they are called out below. The important one is operational. "Start running sase-bob on Apollo" sounds like a second tick. A second tick would claim the same vault tasks, and every dispatch write it attempted would die with `not_writer` until the pin moved. Moving the pin to Apollo would stop Athena, and it would point the agent-card gateway at the wrong machine. Apollo also has no enrolled remotes, so it cannot be the controller that reaches Athena. The enrolled direction is already Athena → Apollo.

`#apollo` tags, from the blocked `^better-bob` bullet, are a worse version of the same idea. They multiply the request tag, they fight the retirement of `#agent_plan` / `#agent_research`, and they still do not say which recipe to run.

Trusting the user to type `%dispatch` inside the recipe is the worse version of the directive that already exists. It collides with `%q` and `%clan`, it inherits the dirty-tree preflight, and Bob is forbidden by `decisions:task-owned-sase-blocks` from understanding it. The capture line can name the host without teaching Bob the SASE grammar.

## Adjustments to the requirements

These are deliberate changes to the note. Each one is load-bearing.

**Adjustment 1. The machine is optional, and the default is the writer.** A hard migration that requires `%sase:athena` on every task makes the common case louder. Omitted host means `agents.writer` (Athena today). The menu still opens after the colon so Apollo is one keystroke away. Existing drafts of the form `%sase: #plan` keep working: a space immediately after the colon means "default host, recipe follows." That is also what `dev-1e` is about to ship, so this feature should extend it rather than invalidate it.

**Adjustment 2. Do not install a second sase-bob on Apollo.** Run the agent process on Apollo. Keep intake, the ledger, claim, and dispatch-origin vault writes on Athena. "Running sase-bob on Apollo" in the task title should mean "agents for these tasks execute on Apollo," which the existing enrollment already makes possible.

**Adjustment 3. The host is a Bob field, not recipe text.** `%sase:apollo #plan` stores payload `#plan` and host `apollo`. The fence on disk stays the recipe. Bob does not rewrite the fence to `%dispatch:apollo`, and it does not parse `#plan`. sase-bob, which already understands directives, applies the host at launch: omit remote dispatch when the host is the writer; otherwise set one `%dispatch:<alias>` on the compiled prompt via the existing `set_dispatch_directive` helper. The recipe digest stays a hash of the recipe bytes. The request fingerprint also mixes in the host, so changing Apollo to Athena is a new launch and a stable recipe.

**Adjustment 4. The accelerator is the tag rule, and the examples still hold.** For the configured set `{athena, apollo}` the shared prefix is `a`. The first character that only one name has is `t` for Athena and `p` for Apollo. Claim those letters. Then `%sase:t` expands to `%sase:athena` and `%sase:p` expands to `%sase:apollo`, which is what the note asks. Also keep unique prefixes, so `%sase:at` and `%sase:ap` expand the same way. `%sase:a` opens the menu and expands nothing. A third `a…` name lengthens the claim automatically, the way adding `hint` lengthens `#hide` from `h` to `hid`. Do not invent a separate "type a letter from the middle and skip the shared prefix" mode. The claimed-letter tier already does this, and it stays consistent when the catalog grows.

**Adjustment 5. `%o:agent` grows a `%sase:` only in one safe place.** After a proved expansion to `%o:agent`, if the caret is at the end of the task's own line and that item has no SASE block, insert ` %sase:` and open the host menu. Anywhere else, a second `%o:agent`, or a line that already has a block, the tag expands alone. Backspace or undo once removes the inserted marker and leaves `%o:agent`, using the same one-shot undo `dev-1e` specifies for `%sa`. Paste, draft restore, and a caret that merely moves onto `%o:agent` do not insert anything.

**Adjustment 6. A remote host that cannot launch must fail in the open, on the task.** Preview and the tick hold the request with one sentence when the host is not enrolled, when the recipe contains `%queue`, `%wait`, `%clan`, or `%hold`, or when remote dispatch would refuse the tree (dirty checkout, no upstream, unpublished `HEAD`, local-only attachments). The hold names the blocker and the fix ("drop `%q` for an Apollo run", "publish this branch", "pick Athena"). It does not look like a generic launch failure. Teaching V1 remote dispatch to honor `%queue` on the controller and then ship the unit is real SASE work, and it is out of scope for the capture change. Until that exists, the combination is a clear refusal, which is more reliable than today's silent mismatch.

**Adjustment 7. The completion catalog lives in Bob config, and enrollment stays in SASE.** `agents.launch_hosts` is an ordered list of aliases. Bryan's list is `athena`, then `apollo`. `agents.writer` must be a member; `sase bob doctor` says so when it is not, and it says so when a name is not enrolled on the writer host. Capture reads only this list. It does not spawn `sase` on the typing path. `dev-1e` measured `capture-complete` around 6–8 ms and forbids a new server per keystroke. The Mac stays off the list: `tailnet.md` records that it is asleep unless the lid is open or a roost session is up, so it is a bad default launch target.

**Adjustment 8. Amend `dev-1e` before it lands the trailing space.** Its plan inserts `%sase: ` (colon, space) so the next key is recipe text. With a host slot, `%sa` should insert `%sase:` and stop on the colon, menu open. Space, or a recipe sigil (`#`, `%`, `+`), accepts the default host and enters the recipe. That preserves "start typing `#plan` immediately" for Athena and makes `%sase:p` mean Apollo. If the space ships first, this feature has to special-case it, and the one-key accelerators never see the caret.

## The interaction

The line should read as three beats, in three inks. `%o:agent` keeps the tag hue. `%sase:` is the directive teal `dev-1e` already specifies, colon included. The host name is a slate distinct from that teal and from the recipe's softer language-server colors, so the eye can pick the machine out of a wrapped draft. The recipe keeps the colors it has. No new badge, no popover, no robot on the capture row. The footer is the sentence.

Host slot open, catalog `{athena, apollo}`, writer Athena:

```text
Fix the gateway @sase %o:agent %sase:▌
```

Footer: `Where should this run?  t athena · writer · home    p apollo · DigitalOcean`

The underlined letter in each row is the claimed accelerator, in the same place and the same underline treatment as a tag row. Athena's row is first because it is the default, and it carries the word `writer`. Apollo's row carries the plain role from the tailnet record, "DigitalOcean", so the menu says what the machine is. Disabled or unenrolled rows stay visible and do not expand, the way a disabled tag stays in the TAGS menu.

| Keys | Line becomes | Why |
| --- | --- | --- |
| `%sa` | `%sase:▌` | Same shortcut as `dev-1e`, caret tight against the colon, menu open |
| `p` | `%sase:apollo ▌` | Claimed letter. Next key is the recipe |
| `t` | `%sase:athena ▌` | Claimed letter, even though both names start with `a` |
| `a` | `%sase:a▌` | Shared prefix. Menu stays. Nothing is selected |
| `at` | `%sase:athena ▌` | Unique prefix, same result as `t` |
| space or `#` | `%sase: #…` | Default host (Athena). The space is the recipe boundary, as today |
| `%sase:apollo #plan` | host `apollo`, recipe `#plan` | Submit form |
| `%sase: #plan` | host Athena, recipe `#plan` | Today's spelling, unchanged |
| `%sase:apoll #plan` | refused | Prefix of one host. Finish the name or pick the row |
| `%sase:Review the gateway` | host Athena, recipe `Review the gateway` | First word matches no host, so it is prose |

After `p`, the replacement is `apollo`, then one space, caret in the recipe, `overtype` null because the next key is no longer the name. While the user is still typing a prefix (`ap`), `overtype` is the remainder (`ollo`), same as `gent` on `#agent`. A `#`, `%`, or `+` that is not part of that remainder commits the host and starts the recipe, so `p#plan` lands as `%sase:apollo #plan` without a detour through the menu.

Empty `agents.launch_hosts` disables the slot. `%sa` behaves exactly as `dev-1e` specifies, space included, and no menu appears. That keeps the feature inert on a machine that has not opted in.

Submit rules, in order:

1. A space right after the colon, or a first token that is not a configured host and not a unique prefix of one, means default host and the whole tail is the recipe.
2. An exact configured host as the first token is the host. The rest of the line, after one optional space, is the recipe.
3. A nonempty token that is a prefix of one or more hosts, and not yet a full name, refuses with `host_incomplete` and the menu. A typo of Apollo must not become recipe prose on Athena.
4. An unknown token that merely shares a letter with a host is recipe text. `and` does not select Athena.

The child-fence form is unchanged and means the default host. A multi-line recipe that needs Apollo is captured as `%sase:apollo` on the header with the fence below it, or the host is set later with `@route+id %sase:apollo` plus the fence. One host per task, matching one block per task.

Clearing with `%sase!` removes the recipe and the host together. The request tag stays, as it does today.

## How to build it

Bob owns the grammar, the spans, the menu, and the field. The Mac app paints them. sase-bob applies the field at launch. SASE core stays on its current remote-dispatch contract; this work consumes it and surfaces its refusals.

**1. Grammar, in bob-cli.** A new grammar revision (the release train wants a `!` on the contract; leave `Cargo.toml` and `CHANGELOG.md` to the train). After an unescaped `%sase:`, if the next character is not whitespace, read one host token with the same alphabet `%dispatch` already uses: a letter or digit, then up to 63 of `[A-Za-z0-9_.-]`. Split that token off the opaque tail only when the catalog rules above say it is a host. Emit a `sase_host` span over the name, a directive span over `%sase:` (the `dev-1e` span), and the existing `sase_block_payload` span over the recipe only. Dry-run gains `sase_host` (`null` for the default) next to `existing_sase_block`. An incomplete prefix is a `needs: ["sase_host"]` diagnostic, on the model of an unresolved route scope, and `bob capture` refuses it before any write.

**2. Completion and the `%o:agent` chain, in bob-cli.** New completion context `sase_host`, answered from `agents.launch_hosts` with the tag accelerator, `auto_apply`, `peel`, and `overtype` fields the Mac app already understands. Rewrite gains `expand_sase_host` for a proved letter or prefix, and `expand_sase_directive` from `dev-1e` stops before the space when the catalog is non-empty. The `%o:agent` chain is a second edit in the same rewrite, only under Adjustment 5, and only after the tag expansion has reparsed cleanly. No vault scan. Config is the list capture-complete already loads for other directives.

**3. Requests field, in bob-cli.** Schema bump, additive: `sase_host` on the request record, absent when the task uses the writer. The recipe revision does not cover the host. The dispatch fingerprint does. `bob task move`, `archive`, and `merge` carry the host with the block. Merge of two different hosts refuses, the same way two different recipes refuse (`merge_sase_block_conflict`). Signed agents still cannot edit the block or the host.

**4. Launch, in sase-bob.** On the writer tick, a missing or writer-equal host launches as today. Any other host must be enrolled (`sase machine show` on that controller, no network on the hot path beyond the hello the dispatcher already does). The compiled prompt gets one `%dispatch:<alias>` and no second copy if the recipe already contained one that disagrees: disagreement is a hold, `sase_host_conflict`. Agreement is fine. The V1 combination check and the dirty-tree check run at preview and again at launch, and the refusal row uses `bob agents refuse` with the one-sentence fix from Adjustment 6. Do not catch those errors and retry on Athena. A task that says Apollo and runs on Athena is the bug this feature exists to remove.

**5. Mac capture, after Bob has landed.** Decode `sase_host`, paint the slate span, and present the `sase_host` rows with the existing completion row view. Underline the accelerator. Keep the footer sentence Bob returns rather than hard-coding it. Same thin-client split as `dev-1e`'s Mac phase, and the same macOS CI gate.

**6. Doctor.** `sase bob doctor` on the writer checks that every `agents.launch_hosts` entry is enrolled and that `agents.writer` is one of them. Capture does not do this per keystroke.

## What I would not do

- A second `bob_dispatch` tick on Apollo, or moving `agents.writer` off Athena to make that tick legal.
- Per-machine request tags (`#apollo`, `#athena`).
- Storing `%dispatch:apollo` inside the fence so that Bob "stays opaque" by smuggling SASE into the payload. The host would then be invisible to capture highlighting, and editing the recipe could delete it.
- Spawning `sase machine list` from `capture-complete`.
- Expanding `%sase:t` by a Bob-only hack that ignores the tag accelerator order. The order is what keeps a future third host from capturing `t` by surprise.
- Blocking the default Athena path on remote-dispatch preflight. Local launch has no dirty-tree rule, and adding one would make ordinary `#agent` tasks worse.

## Sequencing

`dev-1e` is the front half of this feature and is already in progress. Land it with Adjustment 8 (caret on the colon when `agents.launch_hosts` is non-empty; space still means default host). Then land the host token, the menu, the `%o:agent` chain, and the requests field in bob-cli. Then teach sase-bob to dispatch from that field and to hold loudly. Then paint the Mac span.

The capture contract change is the bob-cli release-train item. sase-bob can ship against an absent field immediately: absent means writer, which is today's behavior, so an older Bob and a newer bridge still agree.

## Limits of this research

I read the capture grammar, the tag accelerator, the writer pin, sase-bob's block analyzer, and the remote-dispatch preflight. I confirmed live state on 2026-12-21: this session's host is Apollo; Athena's `sase machine list` includes Apollo; Apollo's list is empty; `agents.writer` is `athena`; the agent-card gateway URL is Athena's tailnet name. I did not launch a `%dispatch:apollo` Bob task, so the dirty-tree and `%q` failures are from the launcher source, not from a captured repro on a real bead. I did not measure menu latency with the new context. The `dev-1e` plan's 6–8 ms figures are the baseline to re-measure, and a config-only catalog should stay inside that budget.

Governing records: `decisions:task-owned-sase-blocks`, `decisions:capture-edits-sase-blocks`, `decisions:mac-capture-is-a-thin-client`. The accelerator behavior is the one `docs/capture.md` documents for `%o:` and `src/native/task_tags.rs` implements.
