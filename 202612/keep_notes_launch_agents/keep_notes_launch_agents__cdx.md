# From a Keep note to one Bob agent

**Design review · bob-cli-15g · 23 December 2026 · cdx**

**Build this as a way to request work from the phone.** Let the project decide where the task lives. Adding `#sase` asks for an agent. The first automatic pass that accepts the request creates **one real task** in that home. Keep stays visible until Bob can put a name and actual start time on it. A later manual pull moves that exact copy to Trash and writes **zero** additional tasks.

The last clarification changes what “pull” means. I read it as “don't import the already dispatched copy at morning pull.” A Keep-only launch would lose the requested project filing, Bob's task identity, the agent link and the place to review or redo work. If no vault task at any point is essential, that is a different feature requiring a second dispatch source and review surface. I would decline that trade.

## What it should feel like

On the phone, write the task first. Put the controls together on a new line. Here the first line is the Keep title. The same layout works in an untitled note, with the first body line supplying the title.

```text
Check why DNS stalls after wake
Only happens after switching networks.

#+tailnet #@apollo #sase #plan
Include a way to reproduce it offline.
```

Bob recognizes the three controls in any order. The title and symptom are literal task data. The rest, starting at `#plan`, is the reusable recipe. The result in `dev.md` should be equivalent to this example, using Bob's actual birth fields, indentation and ID writer.

````markdown
- [ ] #task Check why DNS stalls after wake #agent [created_at:: 2026-12-23T19:52] [created::2026-12-23] ^dns-wake
	```sase @apollo
	+tailnet #plan
	Include a way to reproduce it offline.
	```
	- Only happens after switching networks.
````

A read-only `bob query` found one area with the `tailnet` alias, `dev`, and no `tailnet` stem. This is a real distinction between **file here** and **work in this SASE project**. The request belongs to Apollo even though Athena watches Keep.

After claim, the usual Bob agent link and work log appear. After proof of start, prefix the Keep **title** once. Preserve its original title suffix and leave the body and labels intact. For an untitled note the stamp becomes the whole title.

```text
🤖 tailnet-7k · started Dec 23, 19:58 EST · Check why DNS stalls after wake
```

Use the name on Bob's agent note, the original start instant rendered in Bob's configured day zone, and the year for an older year. “Started” stays true after the worker finishes. No moving status, repeated edits, new label per run or machine-readable footer. Only the stored record authorizes cleanup. Omit the usual Keep 💡 backlink on dispatched tasks because it will expire. Preserve it on ordinary routed tasks, which are archived.

### One glance before pull

```text
KEEP       NEXT ACTION      DESTINATION / REASON
8ea2bc1    File task        dev.md · via tailnet
2fd83e0    Waiting          bob.md · @athena · needs launch approval
749a6bf    Move to Trash    dev.md · tailnet-7k started 19:58 EST
008bc81    Keep             edited after dispatch · review dev#^dns-wake-2

1 task to file   1 launched copy to trash   2 stay in Keep
```

Use the same short refs in list, preview and result. Lead result rows with the verb. Put the task title in the flexible last column when space allows, truncate titles before outcomes, and indent one recovery hint under a held row. Keep one quiet glyph for the agent, amber for attention, dim for waiting, and reserve red for failures. Text carries every distinction with color disabled. On a narrow screen, wrap the destination onto a second line. After a real pull, say exactly what happened.

```text
Filed    8ea2bc1 → dev.md · archived in Keep
Trashed  749a6bf → Google Keep Trash · already filed in dev.md · no new task
Kept     2fd83e0 · waiting for approval
Kept     008bc81 · changed since launch

1 task written · 1 archived · 1 moved to Trash · 2 kept
Recover from Keep → Trash within 7 days.
```

Google [distinguishes archive, Trash and permanent deletion](https://support.google.com/keep/answer/6262765?hl=en). Deleting a shared note affects collaborators. A deleted note is normally recoverable for seven days, less if Trash is emptied. Never empty Trash.

## Exactly what the labels mean

Google [shows labels separately at the bottom of a note](https://support.google.com/keep/answer/6191044?hl=en) and limits the account to 50 labels. Bob gets a list of names and a separate title, body and checklist. There is no character position for “after” a metadata label. Neither a guaranteed hashtag-to-label conversion for `+` and `@` nor their spelling on Bryan's clients is established by that documentation.

**Teach the typed form first and support actual Keep labels as structured input.** No one should have to create an account label for each repository.

| Note as received | Automatic pass | Ordinary pull |
| --- | --- | --- |
| No controls | Ignore | Existing inbox, pictures and URL clip rules |
| `#+tailnet` alone | Ignore | File ordinary task in `dev.md`, archive after verification. No recipe or agent |
| `#sase` alone or orphan `#@apollo` | Wait for missing controls | Keep, name the missing part. Avoid draining a half-written request |
| `#sase #+bob` | File in `bob.md`, arm `#agent`, inherit default machine and task route | Leave to automatic intake until stamped |
| `#@apollo #+bob #sase` | Same, plus an empty `sase @apollo` fence | Same |
| `#sase #+tailnet` | File in `dev.md`, arm with `+tailnet` as the entire payload | Same |
| Valid request already filed | Observe original request only | Keep until verified stamp, then Trash only |
| Invalid, ambiguous or changed request | No new work | Keep with reason, never fall back to inbox, clip or archive |

Here `bob` illustrates an eligible exact stem. The pair is necessary and sufficient to **request** dispatch once safety and routing checks pass. A request can still be blocked, refused or gated.

1. **Start controls on their own line.** Parse the original body before Keep's normal whitespace cleanup. Match a control at column one outside fences, quotes, lists and code examples. A separate title or the first preceding nonblank line supplies the task title. Other preceding lines become task notes. Require a meaningful task. A backslash quotes a control line. Show a fix for misplaced pairs in prose. Never arm on a substring, URL fragment, preview, OCR or list item.
2. **Stop parsing at the recipe.** Read a contiguous run of `#sase`, one `#+name` and optional `#@machine` in any order, separated by horizontal whitespace. Use exact reserved spellings, Bob's route alphabet and machine slug rules. Consume one space or newline after the last control. Preserve the rest, including indentation, blanks, trailing spaces and marker-like text, under Bob's line-ending contract. With no native arming label, `#+tailnet #plan #sase` stays unarmed. Move `#sase` beside the project. Never extract controls from payload text. Without `#sase`, keep all non-control text as data, even `#plan`.
3. **Merge native labels by exact name.** Treat `sase`, `+tailnet`, `@apollo` and their single-leading-hash forms as the same controls. Coalesce metadata echoes of typed tokens. Hold repeated typed controls, two destinations, two machines and contradictory sources. With metadata alone, all text stays literal and the recipe defaults to empty. To supply a recipe, type the matching `#+name` line followed by the payload. Without a typed project, diagnose an ambiguous suffix on a typed control line. Validate the actual client spelling in a disposable pilot.
4. **Honor explicit routing before URL detection.** `#+dev` with a URL yields a task in dev. Keep the existing URL-only `@route`, `-P`, image and fallback behavior for unmarked notes. A conflicting explicit task and clip route should stay for correction. Consume routing labels, keep unrelated labels as escaped data.
5. **Keep the rest inert.** Never run the whole note through capture grammar or a shell. Escape live `#agent` family tokens and agent-link or attachment lookalikes in all imported data, even unmarked titles (`task_text_escape.rs:17–24` currently targets other hazards) and verify the parsed result. Only the controlled writer may synthesize one request. Honor the existing signed-agent refusal before any side effect, including dry run.

**Requirements adjusted.** “After the project” means after its adjacent control group when armed. Literal text after a route-only marker remains useful. A partial request stays visible.

**Scope for the first release.** Support private, unpinned, ordinary text notes for automatic work. Hold checklists, media, drawings, shared notes, uncertain ownership and any reminder or formatting the adapter cannot preserve. Preserve ordinary manual import capabilities. `-i`, `-S`, `-p` and `-I` must never weaken the automatic or Trash safeguards. This avoids losing data the current import cannot represent, and prevents someone else's edits from becoming agent instructions.

## Why this fits Bob, and what could go wrong

| Approach | What it buys | Main trade-off |
| --- | --- | --- |
| Schedule the existing full pull | Little new code | Drains unrelated notes, may fetch web pages and archives before a launch is known |
| Launch SASE straight from Keep, stamp and delete later | Avoids a vault write | Reimplements ownership, gates, privacy, retries and review. No project task to receive the result |
| Write one ordinary Bob request, observe the existing run, clean up on pull | Existing task UI, redo, ledger and controls on both servers | Needs an explicit guard against a second import and a trustworthy join to the first launch. These are bounded, testable additions |

### Two findings to fix before rollout

**1. The current cache can forget a collaborator.** I reproduced this offline against the pinned `gkeepapi` 0.17.1 source at `1a94b25`. I used an in-memory note, no credentials, a stub for the unused authentication dependency and a JSON dump/restore. One writer role became zero. Restoring the saved roles under the key consumed by the loader preserved one. This demonstrates a cache defect, without claiming any particular live note was affected.

```python
import json, gkeepapi

k = gkeepapi.Keep()
n = k.createNote("Example", "Ordinary note")
n.collaborators.load([{"email": "peer@example.invalid", "role": "W"}], [])
data = json.loads(json.dumps(k.dump()))
copy = gkeepapi.Keep()
copy.restore(data)
# len(n.collaborators) == 1, len(copy.get(n.id).collaborators) == 0
```

In `src/gkeepapi/node.py:1450–1478`, `TopLevelNode.save` emits `collaborators` and `_load` reads `roleInfo`. `Keep.dump/restore` uses those paths (`src/gkeepapi/__init__.py:793–820`). Bob's `scripts/gkeep_adapter.py:449–475,493–568` trusts the length and treats missing or unreadable collections as unshared. A delta sync need not resend that unchanged note. The Rust `shared` boolean also defaults false. This matters even for today's normal pull. Tracked separately as `bob-cli-15h`.

Version or invalidate the old local cache, retain complete role and outstanding share evidence in the new one, and require a positive, fresh private classification for arm, stamp and Trash. Capture malformed role entries before the library discards them. Require an adapter capability for this check. If the real client cannot establish ownership and absence of collaborators, hold the request. No collaborator addresses in Bob output. Check on fresh and warm caches, including a share made between planning and applying.

**2. A claim can have a convincing name and no start time.** Bob's claim sets `origin=dispatch`, `request`, `bead` and `dispatch_host` without `launched_at` (`docs/agents.md:341–357`). Harvest forwards actual run metadata and can recover fast completions (`sase-bob/src/bob_sase/harvest.py:2404–2413,3145–3154,3315–3377`).

`_rfc3339` at lines 3418–3428 labels a 14-digit local artifact time UTC. Existing issue `bob-cli-139` documents the New York source. A 19:58 winter start would display as 14:58. Fix that conversion upstream and test both offsets before trusting that path. Keep stores no guessed time. Never substitute claim, observation, sync or gate time.

### Route with existing authorities

- **Bob resolves residence once per pass.** Use `parent_notes::parent_candidates_read_only` and `resolve_parent_in` (`src/native/parent_notes.rs:35–119,267–354`). Exact eligible stem wins, otherwise one unique `project_name_aliases` match. Preserve the returned match kind and spelling. Recheck under the vault lock. Allow only an extant eligible area or open project, no guessing, path construction from input, root, notebook, album, new file or fallback on failure. Give a suggestion without acting on it.
- **Bob writes the request.** A stem gets no generated project token. For an alias prepend `+<matched-alias>` and one space if a payload follows. If the suffix already begins with that exact token, do not duplicate it. Leave semantic checks to the bridge. A machine belongs only on the opener. Validate it against `agents.machines` before calling `task_block_layout::render_sase_fence_lines` (`src/native/task_block_layout/sase.rs:78–129`), which otherwise can return no lines. It sizes the fence, omits an empty hostless fence and retains a machine-only one. Preserve Zone 4 and keep the payload out of quoted snapshots.
- **The bridge chooses the execution project.** `bob_sase/scan.py:213–257` looks for configured routes, `sase_project`, stem and aliases on each note walking upward. A stem can legitimately lead to a differently named project. `bob_sase/sase_block.py:310–442` analyzes overrides against enabled projects. An alias pins the intended project even when the home has other aliases. For a Keep-origin request, carry the expected match via the receipt into a sparse request field. Have the bridge compare the analyzed destination to the ordinary route for a stem or the requested alias destination, refusing a conflicting override before drafting. Do not show a guessed SASE project in Bob when only residence is known.
- **Keep the ordinary dispatch path.** The bridge settles requests, refuses ineligible tasks, checks public exposure and private ancestors, reserves, claims, gates or grants and harvests. Keep its command-substitution confirmation, project checks and launch caps. The fleet enables public stores on both machines. Keep content can therefore reach a public bead **before launch**. Require deliberate enablement of automatic Keep intake with that disclosure, use a private project for the pilot, and exclude Keep IDs, URLs and receipt data from the mirrored prompt. A recipe is executable user input. Do not evaluate it in the adapter, CLI, logs or examples.

These choices follow `decisions:vault-root-is-path-canonical`, `decisions:task-owned-sase-blocks` with its Zone 4 amendment in `decisions:questions-file-before-done`, `decisions:machine-owns-agent-request` `decisions:sync-merges-task-blocks` and `decisions:servers-queue-note-writes`. Keep filing remains a normal import. Server dispatch writes use the existing queue when enabled. Observe the projected task and claim, including queued changes. Never write around a queue conflict or infer failure from a sleeping Mac.

## A recoverable implementation

### One classifier for dispatch, pull and preview

Propose `bob gkeep dispatch` with `-d/--dry-run` and `-f/--format`. It only accepts eligible requests and reconciles prior launches. It never clips, drains ordinary notes, archives or trashes. Keep `bob gkeep pull` responsible for ordinary tasks and subsequent cleanup. List, preview, status and both writers use the same decision function, with a caller-specific permitted action set. Keep status read-only with respect to notes and dispatch.

In `src/native/gkeep/plan.rs:164–320`, check prior dispatch identity and stamp lookalikes **before** ordinary pending/revised and URL decisions. The current 12-hex fingerprint covers title, text and checklist only (`model.rs:22–80`). A title stamp otherwise looks like a new revision. Adding only a native label can leave the fingerprint unchanged. Neither effect may archive, duplicate or launch work. Keep old fingerprints for historical imports.

If an ordinary receipt already exists for the note, hold a newly armed version and direct Bryan to the existing task. A previous routed import with a different native destination also needs review.

For routed manual writes, group by canonical destination after global oldest-first selection and limit. Reuse the existing one-file transaction **per destination**. Today `pull.rs:262–263,692–751,2047–2090` assumes one target and recovery skips other paths. Recover all outstanding pull destinations, including ones now absent from the selection, before reclassification. Distinguish migration records.

Preserve target indentation, instant, local task settlement, image verification, parse and multiplicity checks, compare-and-swap retry and scoped commit. Archive only proven successes. Report partial success per note. A missing inbox must not block a batch needing only `dev.md`.

### Store evidence before each irreversible decision

Extend the tracked import evidence with a dispatch-specific record keyed by account identity and full Keep ID. Keep existing receipts immutable after verification (`src/native/gkeep/imports.rs:1–18`). Use versioned, append-only lifecycle records with unique filenames and explicit Git tracking preflight. The 7-character display ref, note title, rendered stamp and local journal are never authority. Only one host may admit a request. A per-host `pull.lock` is insufficient for cross-host exclusion.

| Durable fact | Next permitted action | Recovery rule |
| --- | --- | --- |
| Eligible private pair | Prepare a single task and ordinary unique block ID | Baseline existing pairs on enablement. Require removal and re-addition or explicit review for backlog. Observe a stable revision twice, at least 60 seconds apart |
| Prepared | Install and verify an **inert** task plus recipe and commit its receipt | Retry only on proven untouched before-image. Adopt a proven installed block. Otherwise hold |
| Filed | Recheck fresh Keep source, exact task and routing, record that arming is about to occur, then add `#agent` once under lock | A crash after arming may leave an already consumed tag. Reconcile by ID, claim and receipt. Never recreate a missing tag on uncertainty |
| Requested or claimed | Observe the first matching dispatch generation, including gate, refusal or hold | Pin the request and bead IDs. No second task, takeover or auto-rearm. Report a corrective action in Bob |
| Started | Record exact start, name, request and expected stamped title before remote mutation | Retry only the guarded stamp. If the expected stamp already exists, verify and adopt it |
| Stamped and verified | A later explicit pull may trash the exact stamped revision | Persist cleanup intent first. Reconcile timeout by querying the exact ID including Trash. Absence from Home proves nothing |
| Trashed | Retain terminal proof | A restored or edited copy stays for review. Never retrash or relaunch it automatically |

Staging costs a second local change, but today's pull can install bytes before verification or Git commit. A visible `#agent` could be consumed during recovery. Make the verified inert receipt a prerequisite to arming. Require a synced, healthy Git vault for this automatic mode. Verify the exact snapshot again outside the vault lock, then check local inputs under lock.

A Keep edit after this handoff cannot undo a launch. From that point the task in Bob owns edits, cancellation and redo. Leave changed Keep content visible with a link or locator to reconcile. An intentional second run uses Bob redo or a fresh note.

Use Bob's normal collision-checked block ID minting (`capture_block_ids.rs:1027`), never encode the Keep ID into Markdown. At claim, associate the armed task's source receipt with the **first** dispatch request under the existing binding transaction, including queued claims. Persist that association with the agent note or an immutable claim record, so a moved task, fast completion or later redo cannot substitute a new agent.

Check the full agent note, including origin, request, dispatch owner and a valid `launched_at`. The list summary alone lacks that timestamp. If multiple matches, missing proof, supersession before start or a conflict prevents a reliable join, keep the note. A started worker that later fails still started. Show that outcome alongside cleanup. An unlaunched failure stays.

### Guard remote writes independently

Google's [documented notes methods](https://developers.google.com/workspace/keep/api/reference/rest/v1/notes#methods) offer no in-place note update. Retain the pinned adapter behind a narrow capability check. The [unofficial client documentation](https://gkeepapi.readthedocs.io/en/latest/#deleting-notes) distinguishes `trash()` from `delete()`. The pinned source agrees (`node.py:1030–1056`). Add separate guarded stamp and trash operations beside `op_archive` with per-ID outcomes and a read-by-ID reconciliation path. Older adapters must refuse unsupported actions. Never substitute archive or hard deletion.

Persist digests of the original and expected stamped snapshots, including exact title and body, list state, kind, stable sorted label identities and names, attachment identities, account and source IDs. Track eligibility, remote version and the observed post-stamp version separately. Re-sync before acting. Compare content, label set, sharing, pin, archive/Trash, supported shape and version. Refuse unknown fields relevant to preservation, overlong titles or inconsistent IDs.

Update just the title for stamping. On cleanup require an already verified stamp, its matching request receipt and the exact unchanged post-stamp version. Re-sync and verify after each operation, including the unchanged body. Never strip a prefix to infer authority. If a crash leaves an uncertain outcome, read by ID before retrying. A missing note, forged stamp or restore without proof cannot authorize a write.

The library sends dirty nodes, uses `baseVersion` when available and can signal a merge conflict (`__init__.py:1101–1135`, `node.py:1277–1306,1532–1535,1731–1746`). A title and body can occupy different nodes. **Keep and Git have no shared transaction.** An edit between the last read and sync remains possible. On divergence stop, preserve the local task, surface the exact recovery path, and never resend a stale body or log a raw merge exception. A failed concurrent-edit pilot should disable remote mutation until resolved. Reversible Trash and a verified local copy limit the cost of the remaining race.

### Scheduling and output contracts

**Run automatic intake only on Athena.** The inspected chezmoi source (`4423c38`, `home/dot_config/bob/config.yml:63–79,166–179,381–387`) already sets `agents.writer: athena` and both machines. Use that default for intake ownership, with no competing machine list. `home/dot_config/sase/sase_{athena,apollo}.yml` enable dispatch and approved-launch support. The feature flag alone does not switch ledger authority. Check actual health, authority and successful baseline on both machines before enabling. If Apollo is down, show waiting for Apollo. No fallback. Note queue settings in this source are commented out, so exercise both modes.

**Schedule Keep separately.** The declared five-minute `bob-tick` job is Mac-only (`home/.chezmoidata.yaml:111–119`). Its Keep step is manual and invokes the full pull. Add a dedicated owner-only job in the managed cron data, opt-in and off by default. Start with a 10-minute polling interval, one short follow-up to confirm a changed candidate after 60 seconds and bounded checks for launch proof. Reuse unattended token reads, adapter timeout, single-flight locking across cache users, backoff on throttling, and counts-only diagnostics. Publish last success and next attempt.

Ten minutes means up to 144 scheduled snapshots per day before follow-ups, a real cost. Set an explicit separate limit, e.g. 192 automatic dispatch contacts per day including retries, and slow down if throttled. Keep the existing 48/day status-check limit intact. Do not promise instant launch. The bridge has its own one-minute tick and two observations, plus sync and approval time.

**Limit cleanup to direct pulls.** On any up-to-date host with synced proof, allow guarded Trash only on direct pull and only for stamps already verified at the start of that pull. Use the pinned post-stamp version to reject restores and stale concurrent requests. With stale sync, missing records, version disagreement or a recognizable stamp without history, hold. Keep automatic admission and stamping owner-only. Do not rely on Git to serialize two independent machines. Require the fleet to upgrade all pullers before activation, with a single configured source account. If a reliable version cannot be demonstrated, restrict cleanup to the owner or leave it disabled.

Ship Trash disabled until the pilot, then opt in once for Bryan's fleet. No confirmation per note.

| Pull invocation | Proposed behavior |
| --- | --- |
| `-d` | Show exact Markdown by file and would-trash actions. No task, lifecycle, stamp or Trash writes |
| `-n` | Suppress every Keep mutation |
| `-C`, signed agent or scheduled pull | Suppress Trash, preserve existing refusal rules |
| `-K/--keep-dispatched` (proposed) | Skip cleanup. Pass this from `src/native/tick/catalog.rs:159–166` so `tick -a` is safe too |
| `-i`, `-l` | Select before grouping. Actual cleanup takes a limit slot, waiting rows do not |
| `-q` | Preserve quiet mode and surface failures |

**Keep counts honest.** Extend per-note JSON with destination, match, owner, request status, agent, start time, cleanup outcome and reason. Add per-file previews and commit evidence for mixed destinations. Preserve single-destination output and old action meanings where possible. Count a dispatched cleanup as zero written and zero archived. Give it a separate `trashed` count. Distinguish waiting from held and operational failures. Keep existing exit classes (0 success or expected waits, 1 runtime or unsafe conflict, 2 setup/usage).

Update `tick/adapters.rs:573–620`, which reads only `summary.written`. Keep `status_cache.rs` and list consistent via the shared classifier. Preserve the inbox-only vault count and distinguish cleanup due from importable work. Status, cron and telemetry should contain counts and safe codes only. Version changed enums or formerly single-target semantics explicitly and mark breaking changes with `!`.

## What would convince me to ship

1. **Offline fixtures first.** Cover every control permutation, both metadata spellings and mixed echoes, route-only prose, embedded code, Unicode whitespace, multiline recipe round trips, literal request tags, alias collisions, closed homes, unknown hosts, conflicting overrides, unsupported kinds, pinned/shared selection and ordinary clip and image regression cases. Pair `tests/gkeep_{adapter,list,pull,pull_recovery,status}.rs` with the bridge's machine, block and harvest tests. Include cold and warm caches and the collaborator reproduction above.
2. **Fault injection.** Crash after prepare, rename, verified commit, arming, claim, stamp sync and Trash sync. Replay from another clone with an empty local journal. Simulate a task move, fast worker finish, queued claim, redo, unavailable owner, missing launch time, rate limit, concurrent label change, source edit, restore and forged stamp. Require at most one imported task and one initial request, no false “started,” no stale cleanup, and a useful reason whenever proof is incomplete.
3. **Deploy read support everywhere before writes.** First release routing and preview with the safeguards, then compare read-only classification with a known baseline. Have Bryan validate disposable examples in Keep on phone and desktop, including native label spelling and what survives a title edit. Pilot one private project on Athena, then an Apollo request while the Mac sleeps. Check correct local time, ordinary task placement, gate behavior, and that the rest of Keep stays untouched. Enable guarded Trash last, rehearse restore and repeated pull. Roll back by disabling intake and cleanup while retaining recognition and receipts. Downgrading to an unaware puller risks reimport.

**Evidence limits.** I inspected bob-cli `ee4d21a`, sase-bob `654edd4` (especially `docs/dispatch.md`, `src/bob_sase/scan.py` and `harvest.py`), chezmoi and the pinned client source. I checked only route metadata via read-only Bob query and used synthetic data for the offline cache experiment. I did not open the linked personal Keep note, contact a live account, verify installed cron or machine state, change the vault, or launch an agent. Polling cadence, control-line grammar, title treatment, CLI extensions and initial safety limits are design proposals.

## Recommended solution

**Ship routed manual tasks first, then opt in to automatic requests on Athena, then enable verified Trash on direct pull.** Keep the everyday rule small. `#+project` files it. Add `#sase` to ask for work. Add `#@apollo` only to change machines. A name and start time in Keep mean a worker really started. One ordinary Bob task remains the place to inspect, correct, review and redo the work. If privacy, time or cleanup evidence is uncertain, keep the original visible and explain why.
