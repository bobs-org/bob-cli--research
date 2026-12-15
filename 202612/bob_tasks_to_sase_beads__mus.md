# Bob tasks → SASE beads: design research (`__mus`)

Researcher: mus. Goal: decide the best way to let Obsidian tasks in the Bob
vault (e.g. tasks carrying a `#sase` tag) become SASE task beads, auto-launch
agents, show agent status back on the task, and render agent evidence back
into the vault — intuitively, reliably, and beautifully.

Read with: `sase artifact read <ref> -r "<why>"` after resolving the
registered label through `sase artifact list`.

## Sources consulted

- Live CLI help: `sase bead create`, `sase bead work`, `sase bead
  sync-external`, `sase bead ref`, `sase artifact`, `sase axe job list`,
  `sase gate`, `sase run`, `sase task`, `sase autonomy`, `bob task`,
  `bob tick`, `bob query`, `bob --help`.
- Live state: `sase bead task-type list`, `sase project show bob-cli`,
  `sase bead list --status ready`, one audited `sase bead read`.
- Repo docs: `docs/task-anatomy.md`, `docs/task-tag-marks.md`,
  `docs/task-link-marks.md`, `docs/task-types.md`, `docs/vault-git-sync.md`,
  `docs/capture.md` (spot checks).
- Memory: decisions roster (`sase memory read roster:decisions`), strands
  `glossary:work-log`, `sase_beads.md`, `task_types/bug.md`, project gotchas.
- Deliberately not consulted: sibling swarm reports (`__cdx`, `__cld`,
  `__grk`, `__gem`).

## Starting point: what already exists

Three quarters of the proposal already exists as proven infrastructure.
The design job is mostly composition, plus two genuinely new pieces.

1. **Bug mirroring.** `sase bead sync-external` diffs an enabled project's
   external tracker against its beads on `external_ref` and creates small
   open task beads for uncovered issues; upstream closes/reopens propagate
   back when safe. The `external_issue_mirror[<project>]` AXE jobs run the
   same pass every 15 minutes (`external_mirror` routine). The `-x` flag
   takes project-qualified identities such as `bug:sase#42`. A vault task
   can be a new external-issue *kind* under this exact pattern, keyed
   `bob:<note>#^<block-id>`.
2. **Triage and launch.** Every new task bead starts `open`, is refined,
   then marked `ready`; each ready bead raises one `TaskTriage` gate (the
   `bead_task_triage` job on the 5-minute `checks` routine), from which the
   owner runs `sase bead work <id>` to start one deterministic worker.
   What does *not* exist is any auto-launch path: today every launch passes
   through the human gate. That is new piece #1.
3. **Evidence.** Beads already carry timestamped notes (`sase bead note`),
   artifact references (`sase bead ref add/list`), indexed files
   (`sase artifact create/read/link`), bead pages (per-bead README URLs),
   and mandatory close reasons (`sase bead close --note`). The missing part
   is only the vault-side rendering of that evidence. That is new piece #2.
4. **Scheduled vault work.** `bob tick` runs an ordered pass
   (snooze → gcal → gmail → gkeep → refs → projects → tasks → tidy) where
   each step keeps its own cadence so cron can fire every few minutes.
   A vault→bead sync step fits this shape exactly, including `--dry-run`
   and `-f json` conventions.
5. **Task discovery.** `bob query` runs native Dataview/Tasks queries
   headless against the vault, so `#sase`-tagged open tasks are findable
   without the Obsidian plugin or a new index.
6. **Evidence home.** Every task already owns a `🛠️ **WORK LOG**` direct
   child holding newest-first `*date* — summary` entries
   (`sase/memory/glossary/work-log.md`). Evidence rendering has a canonical
   place to land that needs no new invented structure.
7. **Stable task identity.** Task links are block links
   (`[[path#^id]]`, `[[#^id]]`) and the ring mark appears only when the
   target resolves to exactly one `#task` line
   (`docs/task-link-marks.md`). Block-id + note path is the only identity
   worth building on; bare line numbers are drift-prone and must not be keys.

Governing constraints found in the roster and gotchas, which the
recommendation below respects: releases ride the daily train (never edit
`Cargo.toml`/`CHANGELOG.md`, mark contract breaks with `!`); Mac Capture
stays a thin client of bob's versioned JSON (no capture-contract changes
here); the task-block role registry is closed — a new managed row needs a
registry entry, shared vectors, and a mark before any writer emits it;
`#now` stays user-owned, and by extension checkbox state stays Bryan-owned
(automation proposes, Bryan disposes).

## Critique: is this a good idea?

Yes, with the scope tightened. Bryan is the sole user of both systems, uses
both heavily, and the pain is real: small, well-specified vault tasks today
require manual bead filing plus manual launch, which is pure friction with
no judgment added. Auto-launching *small, explicitly-tagged* tasks is the
highest-leverage automation in this design space.

The risks that must shape the design, in rough severity order:

1. **Spend and surprise.** An agent launch costs real money and acts in a
   repo. Auto-launch must be opt-in per task (the tag), capped by size and
   task-type allowlist, and must have a one-line kill switch. Anything that
   launches on inferred intent rather than an explicit tag repeats the
   `#now` mistake (automation editing user-owned state).
2. **Sync loops.** Vault → bead → agent → vault is a loop. Every write on
   the return path must be provably non-triggering (status compare against
   a cursor, never content-compare), or one agent's WORK LOG entry will
   file a second bead about the first bead.
3. **Identity collisions.** Block ids match `[A-Za-z0-9-]+` and are only
   unique by convention; duplicates and missing ids exist. The mirror must
   be truthful-or-neutral like the link rings: exactly one `#task` line
   resolves, or the task is skipped with a loud reason — never guessed.
4. **Two writers.** The vault syncs across athena, apollo, and the Mac via
   git (`bob vault-sync`, union-merge for same-point insertions). The
   bead-sync must be a single writer (apollo, the home host) or two hosts
   will file duplicate beads and interleave WORK LOG prepends. Bead-side
   ops should also be idempotent on `external_ref` so a double-run is a
   no-op.
5. **Bead-close vs task-done.** These are two humans' (Bryan's and the
   agent's) distinct statements. Auto-closing vault tasks when beads close
   would seize checkbox state; auto-closing beads when tasks complete is
   usually right but not always (a checked box can mean "won't do").
   Keep the two transitions decoupled and explicit.
6. **A new repo is premature.** A `bobs-org/bob-sase` repo buys a second
   release train, a second scheduler, and a second source of truth for a
   job that is one sync step plus one scheduler policy. The existing homes
   (`bob tick` step in bob-cli; a launch-policy job in sase) already have
   owners, locks, logs, and `--dry-run` shapes. Revisit only if this ever
   serves more than Bryan or needs a Mac-resident daemon.

Adjusted requirements (changes from the prompt, flagged as requested):

- (a) Do not build a new repo now. Build `bob sase sync` in bob-cli and a
  generic auto-launch policy in sase.
- (b) Do not auto-close vault tasks on bead close. Append evidence and
  leave the checkbox to Bryan.
- (c) Do not mirror all tagged tasks into one task type. The tag carries an
  optional type suffix (`#sase/bug`, …); untagged-type tasks need a new
  small-task type (see open question 1) rather than being forced into
  `bug`, whose contract explicitly excludes non-defects.
- (d) Add one requirement the prompt omits: a per-task and global kill
  switch plus a dry-run/preview path, without which auto-launch is not
  shippable.

## Proposed shape

### Tag grammar (vault side, cheap and visible)

- `#sase` alone: eligible, default type (see Q1 below).
- `#sase/<slug>`: eligible with explicit sase task type, where `<slug>` is
  an agent-creatable catalog entry (`bug`, `ci`, `flake`, `memory`, and the
  proposed small-task type). Unknown suffixes are a loud sync warning, not
  a guess.
- `#sase-off` (or removing `#sase`): explicit opt-out / kill per task;
  sync notes the bead but never launches while present. Global kill:
  `tick.steps` entry set to `off`, plus normal cron control.
- No inline fields on the task line in v1. Size override, model pin, and
  due dates can come later; every new inline field is a capture-grammar
  and plugin-rendering commitment. Keep the tag a tag.

### Forward sync: `bob sase sync` (new `bob tick` step)

Runs on apollo under `bob_sync.lock`, after `tasks`/`tidy` in run order:

1. `bob query` finds open `#task` lines carrying `#sase` (native engine,
   JSON output). Tasks without a `^block-id` get one assigned by the sync
   (same writer discipline as `task tidy`); duplicates/missing-after-repair
   are skipped with a named warning.
2. For each task, compute the stable key `bob:<relpath>#^<id>` and
   reconcile against beads on `external_ref` — exactly the
   `sync-external` semantics: create small `open` task beads for uncovered
   tasks; note-but-don't-touch referenced, worked, parented, or matching
   beads.
3. New beads get: title from the task line, description with the task text
   plus a vault back-link, `-z` from a conservative size default with a
   cap (v1: `small` maximum for auto-launch eligibility), `-f` type fields
   where the task supplies them, and `-x bob:<relpath>#^<id>`.
4. Task moves/renames resolve by block-id across notes: same id at a new
   path updates the bead's stored locator, never files a second bead.
   Task completion (`[x]`) appends a bead note ("completed in vault at
   <date>") and proposes close; it does not force-close a worked bead.
   Tag removal appends a note and cancels auto-launch eligibility; the
   bead itself stays for Bryan to close (mirrors the "referenced beads get
   notes only" rule).

`--dry-run` previews creations/notes/transitions; `-f json` prints the
run receipt. Follows `bob tick` cadence conventions (15m default).

### Generic auto-launch (sase side, new piece #1)

The prompt correctly notes this must be generic, not vault-specific. The
cleanest shape consistent with the current lifecycle:

- An explicit opt-in marker on the bead — e.g. a bead field or label such
  as `auto_launch=true` set by the sync at create time (any other creator
  can set it too, which is what makes it generic).
- A new scheduler job (sibling to `bead_task_triage`, on the same `checks`
  cadence) that launches `ready` beads carrying the marker, subject to a
  policy: size cap (`small`/`xsmall` in v1), task-type allowlist,
  per-project enablement, concurrency/capacity budget, and the host
  autonomy profile. Everything unmarked keeps today's human triage gate
  byte-for-byte.
- The marker is a bead event, so it is auditable (`history`), reversible
  (remove the marker to return to triage), and visible (`list`/`show`).
- Safety rails in v1: single-project enablement (bob-cli first), no
  `feature` auto-launch (that type refuses agent creation as out-of-scope),
  and launches attributed to the sync so `bead_claim_checks` and agent
  listings show provenance.

This preserves the invariant that nothing launches on inference: the tag
is Bryan's explicit gesture, the marker is its faithful transcription.

### Visibility on the task (status, new piece #2a)

Requirement: "immediately clear which sase agent picked up the work." The
beautiful answer and the correct-anatomy answer coincide:

- Canonical bytes: one managed status row under the task, e.g.
  `🤖 **SASE:** <bead-id> · <status> · <agent-or-run-link>`, updated only
  by the sync (single writer, insertion-safe prepend/refresh under a fixed
  marker so vault-sync union-merges stay clean).
- Because the role registry is closed, this row needs what the anatomy doc
  demands: a registry entry, shared vectors, and a mark — plus the
  JS mirror in ledger-tools so it renders as a quiet status pill (same
  design language as the task-link rings and tag glyph: small, no pill
  background at rest, color never the only signal). Until the mark ships,
  the row degrades to honest plain text, which is the reversibility story.
- The row links the bead page (beads already publish per-bead page URLs),
  so the task is one click from full agent context.

Explicitly not stored on the task: full agent transcripts, model names as
prose, or mutable status emojis hand-edited by Bryan (sync-owned bytes get
trampled; display stays a function of the row).

### Evidence back into the vault (new piece #2b)

Contract on the worker (prompt/macro addition, cheap and enforceable):
before `sase bead close --note`, the agent must leave (1) a close note
summarizing outcome and (2) artifact references for durable evidence
(`sase artifact create` + `sase bead ref add`). This is already the
blessed evidence path; the contract just makes it mandatory for
auto-launched beads.

Sync rendering, newest-first under the task's `🛠️ **WORK LOG**`:

- `*YYYY-MM-DD HH:MM* — <one-line outcome> ([bead](<page-url>) ·
  [evidence](<artifact-ref>))`.
- Backfill with a per-task cursor (last-rendered bead-note timestamp) so
  reruns are no-ops; render on close plus periodically for long-running
  agents (heartbeat entries only when new notes/refs exist — never
  content-poll churn).
- Worker notes that are pure process chatter stay on the bead; the sync
  renders close notes and ref-bearing notes only. Beauty is omission.

### What should NOT be built (v1 non-goals)

- No new repo, no Mac-side daemon, no Obsidian-plugin writes (bob owns the
  bytes; plugins render display-only marks).
- No bead→task text sync beyond the SASE status row and WORK LOG entries.
  Full two-way sync doubles conflict surface for zero single-user gain.
- No auto-close of vault tasks, no auto-strip of `#sase`, no inference of
  eligibility from type/priority/freshness.
- No new inline task fields, no model-pinning syntax, no due-date coupling
  in v1.
- No changes to capture grammar, walk behavior, or lane derivation. This
  feature touches intake (`tick`), not attention.

## Alternatives considered

1. **GitHub-issue-mediated bridge** (task → auto-filed GH issue → existing
   `external_issue_mirror`). Rejected: adds a public-surface hop, two
   reconcile loops, and 15-minute stacked latency for a private single-user
   flow. The direct `bob:` external-ref kind reuses the same code path
   with one loop.
2. **Sase-side vault poller** (AXE job reading `~/bob`). Rejected: vault
   bytes are bob-owned (locks, tidy discipline, conflict policy); the
   reader must live where the lock discipline lives. sase owns launch
   policy; bob owns vault mutation. The boundary is the bead store plus
   `external_ref`.
3. **Obsidian plugin as writer.** Rejected: same ownership reason, plus a
   third release train. Plugins render; bob writes.
4. **Full two-way sync.** Rejected above; revisit only with a second user.

## Open questions for the lead

1. **Default task type.** None of the five catalog types fits "small chore
   I want an agent to do" (`bug` explicitly excludes non-defects;
   `feature` refuses agent creation). Options: (i) new agent-creatable
   project or builtin type such as `chore` with `acceptance` + `context`
   fields; (ii) default `#sase` to `bug` loosely. I recommend (i); (ii)
   corrupts the bug contract within a month.
2. **Size default and cap.** v1 proposal: default `small`, auto-launch cap
   `small`. Needs Bryan's spend comfort confirmed.
3. **Bead-close on task-complete.** Proposal says note-and-propose, not
   force-close. If Bryan wants fire-and-forget chores, an explicit
   `#sase/close-with-task` variant could opt into coupled close later.
4. **Status-row glyph and mark spec.** Needs the ledger-tools contract
   treatment (`docs/task-tag-marks.md` style) before implementation.

## Recommended solution

Approve an epic with four phases, in this order: (0) record the governing
decisions (`decisions:*` strands: user-owned checkbox, single-writer sync,
closed-registry status row, no-new-repo) so later phases cite them;
(1) `bob sase sync` forward mirror behind `bob tick` with `--dry-run`,
`external_ref=bob:<note>#^<id>`, and triage-only beads (no auto-launch
yet) — value on day one with zero autonomy risk; (2) generic
`auto_launch` bead marker plus scheduler launch job with size/type/project
policy and kill switches; (3) status-row registry entry, ledger-tools
mark, and WORK LOG evidence backfill with cursors. Gate phase 2 on a week
of quiet phase-1 mirroring (no duplicates, no loops, no conflicts), and
gate phase 3's mark on the anatomy vectors landing first. Do not create
`bob-sase`; do not auto-close tasks; do add the `chore`-shaped task type.
This order makes every phase independently shippable and keeps the only
irreversible step (auto-launch) behind measured evidence.
