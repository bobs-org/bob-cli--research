# Bob beads as full mirrors of their Obsidian task (`sase_bob#^fix-sase-bob`)

Researcher: cld · 2026-12-20 · Task: `sase_bob.md#^fix-sase-bob` ("Fix sase-bob integration
so bob beads are full mirrors of the Obsidian task!")

## TL;DR

- **The sase-21q bug is two bugs in two repos.** bob-cli only counts image extensions as
  task media (`src/native/agents/requests.rs:72`), so `![[vid/…mp4]]` never reaches
  `snapshot.images`. sase-bob then strips the leftover embed syntax as a "link" and, when
  nothing is left, writes the placeholder `·` (`draft.py:452`). The worker saw
  `Notes: - ·` and nothing else. Even if bob-cli exported the video, sase's task-import
  path and sase-core's trusted-host table both refuse non-image media
  (`task_import.rs:269`, `NonImageMedia`).
- **The bead is lossy on purpose, and in more ways than media.** sase-bob's documented
  contract (`docs/dispatch.md`, "What the worker reads") quotes only the title, at most
  12 *open* requirement lines, and cleaned notes. All link syntax is stripped (target
  *and* alias). Met, dropped, and carried requirements, mail, subtasks, relations, the
  type, and every field are left out. **A request's bead never changes after it is
  created.** A harvest trip treats any leftover `[[`, URL, or `mailto:` in a description
  as a privacy leak.
- **Staleness is the biggest gap, not media.** Bryan steers WIP tasks with timestamped
  notes added after the bead exists. `^fix-sase-bob`'s own 09:19 note ("don't conflict
  with bob-cli-117.1") is an example. If this task had been dispatched at 08:18, its
  worker would never have seen that note. sase-bob's `Beads` protocol has no way to
  update a description (`sase_api.py:364`).
- **"Full mirror" is the right goal, read precisely.** It should mean *every piece of
  authored content reaches the bead, either rendered or as an explicit, labelled
  placeholder, and stays current*. It should not mean a byte-for-byte copy of Obsidian
  Markdown or a two-way sync, and freshness and decay bookkeeping should not ride
  along. I propose eight requirement adjustments below, all called out explicitly.
- **Recommendation:** a phased epic across four repos, gated on bob-cli-117.1.2 landing:
  1. A sase-bob-only "no silent drops" render fix.
  2. bob-cli exports the full task anatomy and every embedded file as additive
     `agents requests` v2 fields (ships on the daily train, no `!`).
  3. sase-core and sase import verified video and audio (and PDFs) on the same host and
     agent paths as images.
  4. One canonical sase-bob mirror renderer shared by dispatch, claim, redo, and the
     `#bob` macro, plus a private raw-block attachment as a lossless backstop.
  5. Live one-way content sync. It rewrites the description, which sase bead history
     records with before/after values, and appends a short attributed "Bob task
     updated" note.

## What I examined

- Bob vault: the `^fix-sase-bob` task and its links; `sase.md#^fix-main-deck-2`
  (sase-21q's source, with `![[vid/20261220_080231.mp4|400]]`); `sase_bob.md#^better-bob`
  (Blocked, which already holds the "Modifications … should always result in the bead
  being updated" checkbox).
- Beads: sase-21q, sase-20s, bob-cli-117, and bob-cli-117.1 (with its phases .1.1
  CLOSED and .1.2 IN_PROGRESS), all read through `sase bead read`. The plan
  `plan:202612/claim_private_image_mirror.md` was read through `sase artifact read`.
- Code, read-only:
  - **bob-cli:** `src/native/agents/requests.rs` and `src/native/task_anatomy.rs`.
  - **sase-bob at `fbc2003`:** `draft.py`, `prompt.py`, `task_types.py`, `sase_api.py`,
    `harvest.py`, `docs/dispatch.md`, and `docs/bob-contracts.md`.
  - **sase at `e786a8d86d`, which includes the 117.1.1 agent-private import:**
    `src/sase/bead/attachments/task_import.py` and
    `docs/reference/work-units/bead-attachments.md`.
  - **sase-core:** `note_attachment/{task_import,audience,extensions}.rs`.
- Live reproduction. I ran the real `bob agents requests -t <locator> -f json` on six
  tasks and fed each result through sase-bob's own `prepare_bead_projection` and
  `bead_description`. Neither step writes anything.
- Frequency scan. A read-only Python scan of task blocks covered 6,679 tasks
  vault-wide and 3,574 in the SASE/Bob/dev project notes.
- Prior research, from an unrelated earlier swarm:
  `research:202612/bob_task_agent_delegation/bob_task_agent_delegation__final.md`.
- Decision rosters for bob-cli and sase. Neither has a record that governs bob bead
  content. The relevant bob-cli records are `decisions:task-block-anatomy`,
  `decisions:task-owned-sase-blocks`, and `decisions:bob-cli-releases-ride-a-daily-train`.

## How the mirror works today

```
Obsidian task block ──bob agents requests (v2)──▶ snapshot {title, reqs[], notes[], images[]}
                                                      │  (bob strips tags/fields from title;
                                                      │   notes = AnatomyRole::Note rows only)
                                                      ▼
                              sase-bob prepare_bead_projection / WorkerSnapshot.of
                              (strip every link + URL, ≤12 open reqs, image labels, "·")
                                                      ▼
                         bead description (frozen per generation) + initial note
                         "@attachment:image-N.<ext>"   ← images only, dispatch=public on
                                                         public_ok stores, claim=private (117.1)
```

The same task gets **three different projections**:

| Surface | Code | Requirements | Notes | Links | Media |
| --- | --- | --- | --- | --- | --- |
| `#bob(...)` macro prompt | `prompt.py:71` `snapshot_text` | all, with `[x]`/`[-]` marks and paths | raw text, links intact | kept | absolute vault paths |
| Dispatch/claim/redo bead | `draft.py:689` `bead_description` | ≤12 **open** only, flat, no paths | cleaned | **stripped whole** | `image-N` labels; other media become `·` |
| bob JSON snapshot | `requests.rs:204` `Snapshot` | all states plus `created_at` | Note rows only, no owner | raw | images only |

When three renderers disagree about the same task, fidelity bugs keep coming back.
Fixing them one at a time has already happened twice in two days: the sase-20v image
fix and the 117.1 claim-image epic.

## Parity gap inventory

The "Seen in" column records evidence from the live reproduction.

| # | Obsidian element | In the bead today | Seen in | Where it's lost | Value to worker |
| --- | --- | --- | --- | --- | --- |
| G1 | **Video/audio/PDF embeds** | Gone; a note made only of the embed becomes `·` | sase-21q: `Notes: - ·` | bob `IMAGE_EXTENSIONS`; sase-bob `clean_line` + `NEUTRAL_NOTE`; sase/sase-core import is image-only | High for FIX tasks (screen recordings of UI bugs) |
| G2 | **Edits after creation** (new notes, req changes, new images) | Never reach the bead | `^fix-sase-bob`'s 09:19 note; bob-cli-117's bead predates later context | No update path in `Beads`; "a request's bead never changes" | **Highest**: this is how Bryan steers |
| G3 | **Notes owned by a requirement** | Shown detached under "Notes:" | updates-stopwatch: "Think hard about the best way to implement this." with no "this" | bob notes carry no owner; sase-bob flattens reqs | High: the note loses its meaning |
| G4 | **Met/dropped/carried reqs**, req nesting, req birth minutes | Dropped; open reqs flattened and capped at 12 × 240 chars | usage-stats-view: both reqs gone, the drill-down note is orphaned | `WorkerSnapshot.of` (`OPEN_REQ_STATES`) | Medium-high for redo, plan, and research beads |
| G5 | **Links in title or notes** (task, note, URL) | Stripped along with their visible text | "Create [[sase_podcasts]] project!" becomes bead title **"Create project!"** | `_STRIPPED` regexes; harvest leak trip | High: sentences stop making sense |
| G6 | **Relations**: DEPENDS ON, BLOCKS, LINKS, LINKED FROM, MOVED | Absent | `^fix-sase-bob` LINKS `^fix-sase-bob-images`; DEPENDS ON `sase#^fix-research-swarm-launches` | bob reports no Link rows | Medium-high: 29% of dev-project tasks have one |
| G7 | **Task fields**: `type::`, `created_at`, `scheduled`/due, `priority`, `id`, `dependsOn`, `repeat` | Absent (the bead `task_type` is always `bob`) | every sampled task (`[type:: FIX]`) | bob drops paren fields from the title; sase-bob stores no vault text in fields | Medium: the type changes how a worker should approach the task |
| G8 | **Locator, residence, parent chain** (`sase_bob.md#^fix-sase-bob`, sase_bob ‹ sase ‹ dev) | Absent; only `external_ref bob:req:<digest12>` | sase-21q | `task_types.py` docstring: "note path, block ID … stay out" | High: a dispatched worker **cannot find the live task** to `bob query` it |
| G9 | **Drawer titles** (`**Future Work**`, `**Notes**`) | Dropped; drawer contents merge into Notes | sase-macro-code-blocks | Drawer rows excluded | Medium: "Future Work" ≠ in scope |
| G10 | **Checklist rows** under notes | Text dropped; their images *are* attached but no label marks where they were | — | `snapshot_notes` keeps `Note` only; `_labels_for_note_text` maps only `owner_kind == "note"` | Low-medium |
| G11 | **Images in title/reqs/checklists** | Attached, but no `image-N` label appears in the text | — | same as G10 | Low |
| G12 | **Subtasks** (nested `#task`) | Absent by design | rare (1 in 3,574) | contract: "sibling or child tasks never cross" | Low; a title plus lane is enough |
| G13 | **Lane/status** (`[/]`, `[?]` blocked reason, `[x]`, `[-]`) | Absent; closing in Bob mid-run never touches the bead | sase-21q: task `[x]` at 09:55, bead still OPEN | harvest: "Closed mid-run is left to finish" | Medium for humans reading bead pages |
| G14 | Note transclusions `![[note#^x]]`, mail links/wires | Stripped | 17 transclusions, 5 mail links (dev) | privacy-by-design | Transclusions: medium. Mail: must stay redacted |
| G15 | Work Log, Rotten Log, Schedule Log, `fresh::`, `keeps::` | Absent | every WIP task | Log rows excluded | **Low; mostly noise** (see A3) |

How often these elements occur in open and closed tasks in the SASE/Bob/dev notes,
out of 3,574 tasks:

| Element | Tasks | Share |
| --- | --- | --- |
| relation lines | 1,053 | 29% |
| `type::` field | 392 | 11% |
| authored wikilinks in children | 234 | 6.5% |
| images | 140 | 3.9% |
| **mp4 videos** | **74** | **2.1%** |
| tasks with reqs | 114 | 3.2% |
| …of which have a note under a req | 27 | 24% of req tasks |
| URLs in children | 23 | 0.6% |
| note transclusions | 17 | 0.5% |
| custom drawers | 10 | 0.3% |
| mail links | 5 | 0.1% |
| subtasks | 1 | ~0% |

Video is about half as common as images, so it is not an edge case.

## Is this a good idea? Critique

**Yes, the goal is right, and arguably overdue.** A dispatched worker sees only its bead:
`SaseLauncher.submit` launches from the bead, and the bead lacks the locator. Anything
missing from the bead does not exist for that worker. Each gap above is context Bryan
wrote down for an agent. The agent never received it, and nothing told anyone. A `·`
is worse than an error, because it looks like a mirror.

**But taken literally, "full mirror" would be wrong in four ways:**

1. **Byte-level copying is the wrong fidelity.** Raw `[[note#^block|alias]]`,
   `![[img/x.png|400]]`, and `[fresh:: …]` mean nothing outside Obsidian. The worker
   needs a *semantic* rendering: requirement marks, ownership, display text plus a
   locator, and attachment labels. If byte fidelity matters, the right home for it is a
   private raw-block attachment (see R4), not the description.
2. **Bookkeeping churn.** `[fresh::]`, `[keeps::]`, and Rotten and Schedule Log entries
   change on every morning review walk. If they drove sync, every open bob bead would get
   a commit and push to its public beads repo each day, and the change history would
   drown in noise. The mirror should track *authored content*, not task-management
   state.
3. **Privacy has to stay, but in a better place.** Every bead store and agents repo
   checked is public on GitHub: `sase-org/sase--beads`, `bobs-org/bob-cli--beads`,
   `bobs-org/bob-cli--agents`, and `sase-org/sase--agents`. The macro prompt already
   quotes raw notes and vault paths into public prompt and session archives. So
   stripping every link from the description buys little privacy while destroying
   meaning (G5). The real controls already exist and stay: `dispatch_ok`, `public_ok`,
   `private_sources`, and "mail never crosses". Redaction should be *targeted* and
   *visible*: mail and private-source targets become a labelled placeholder, and
   everything else renders.
4. **The mirror must stay one-way.** Bob owns every vault byte, and harvest already owns
   the bead → Agent Card direction. Bead edits must never flow back into task content.

**What I'd do differently from the plan as written:**

- Treat **G2 (staleness) as part of this task**, not as a separate `^better-bob`
  checkbox. Without it, a "full mirror" decays within the hour.
- **Unify the renderers** instead of patching each gap in each one.
- **Sequence behind 117.1.2.** That phase is editing the same sase-bob code right now
  (see the Conflicts section).
- Add a **parity oracle test**: every row bob classifies and every embed bob reports
  must appear in the render, either rendered or as a placeholder. That turns "think hard
  about other parity issues" into an invariant CI enforces, instead of a list that goes
  stale.

## Requirement adjustments (explicit)

| ID | Adjustment | Why |
| --- | --- | --- |
| **A1** | "Full mirror" means **all authored content, rendered semantically, with labelled placeholders for anything withheld. Nothing is ever silently dropped.** A private raw-block attachment provides byte fidelity. | Readable for workers and public readers, and lossless when needed |
| **A2** | **Pull the content-sync checkbox from `^better-bob` into this task**, as the final phase. Bryan would mark it carried or dropped there. | Staleness (G2) is the largest parity gap |
| **A3** | **Exclude `fresh::`, `keeps::`, Rotten Log, and Schedule Log** from the rendered mirror and from the sync digest. Keep Work Log entries and Cancel/Reopen logs attached to the row they explain. They remain in the raw-block attachment. | Prevents daily churn commits; no worker value |
| **A4** | **Keep redacting mail links and wires, links into `private_sources` subtrees, and secret-scan hits**, but as visible placeholders (`‹mail›`, `‹private note›`). | Preserves the existing privacy promises without destroying sentences |
| **A5** | On a `public_ok` public store, **render task and note links as display text plus a Bob locator, and keep plain `https://` URLs.** Replace the harvest leak trip: instead of "any link or URL", it fires on raw vault syntax (`[[`, `![[`) or a redacted-class target. | Relaxes a deliberate sase-bob invariant, so **Bryan must sign off** |
| **A6** | **Video, audio, and PDF follow the image rules.** Host dispatch to a `public_ok` public store goes public, honoring `public_max_bytes` (25 MiB). Claim, which runs as an agent, stays private with the 117.1 publish gate. Larger files go to the private `large` tier when configured, otherwise the request holds `media_too_large`. | Consistent with Bryan's sase-20v rule ("MUST be public when the bead repo is public") and with 117.1 |
| **A7** | **Lane changes are mirrored as data and a note, not as bead status.** The bridge does not close or cancel beads on its own because Bryan closed the Bob task mid-run. A follow-up handles "Bob task closed, no live agent, bead still open". | The bead status lifecycle belongs to agents and the host |
| **A8** | **Put the locator and residence chain in the description header** (`sase_bob.md#^fix-sase-bob · sase_bob ‹ sase ‹ dev`). | Lets the worker `bob query` the live task; dev note names are already public in practice |

## Options considered

### 1. Where the projection is built

- **(a) Chosen: bob-cli reports structured anatomy, sase-bob renders it.** bob-cli
  already classifies every row (`AnatomyRole`: subtask, req, sase-block, drawer, note,
  checklist, link, wire, log-header, log-entry). It resolves link targets through
  `NoteIndex`/`LinkResolution`. Reporting rows, link spans, and files is a generic vault
  fact, so "bob knows nothing about SASE" still holds. Privacy policy depends on the
  bead store, which is SASE-side, so rendering stays in the bridge.
- **(b) bob renders Markdown with a `--links text|strip` policy.** Simpler, but the
  per-store privacy decision would move into bob, and sase-bob could no longer annotate
  relation targets with their bead IDs from its ledger.
- **(c) sase-bob parses raw task bytes.** Rejected. It breaks the sase-bob README rule
  "never opens, parses, or writes a vault file", and it duplicates the anatomy
  classifier, which is exactly how the existing gaps started.

### 2. Copy or pointer

A pointer-only bead (the worker reads the live task through
`bob agents requests --task`) would always be fresh and lossless. I rejected it as the
primary design:

- workers on other hosts or in other workspaces may not have the vault (apollo dispatch
  is on the `^better-bob` list);
- public bead pages would show nothing;
- history would be lost.

**Hybrid:** copy the content (R3/R4) and include the locator (A8) so local workers can
re-read the live task.

### 3. Update model

- **(a) Chosen: rewrite the description to current truth and append a short attributed
  delta note.** For example: "🔄 Bob task updated 09:19 · +1 note · req 2 met ·
  +video-2.mp4", with any new attachments on that note. sase's bead event stream
  already records prior and new values for every field (`sase bead history -F
  description -f full`), so history comes free. The note makes the history readable in
  the bead page without digging through events.
- **(b) A frozen description plus append-only notes.** Keeps creation invariants, but
  every reader has to merge the description with N notes in their head, and
  `sase bead read` stops showing the truth.
- **(c) A new generation per edit.** Rejected. Generations mean redo with lineage;
  edits would spawn beads.

Three constraints shape (a):

- **Adoption and recovery checks.** `draft_manifest_matches` compares against
  `_stored_attachments`, which unions *all* notes (`sase_api.py:244`). Sync-added (or
  agent-added) attachments would make a later replay look like a mismatch. Scope that
  check to the initial note, or to mirror-authored notes. This is a latent bug today
  too, because agents can already `sase bead attach` to their own bead.
- **Settle window.** Reuse intake's `settle_seconds`, so a burst of edits produces one
  update.
- **Content digest.** Store a mirror digest per request in the ledger, computed over the
  *rendered* content plus attachment digests (A3 exclusions applied). Do not reuse bob's
  `digest`, which changes with any managed-row edit.

### 4. Media path

- **(a) Chosen: generalize the existing task-image import.**
  - **sase-core** already classifies and sniffs video
    (`note_attachment/extensions.rs:60-66` and the sniffing near line 254). Add a
    `media_verified` fact for container-sniffed video and audio (and the PDF header)
    and admit those classes where the table now returns `NonImageMedia`. The table
    reports `media_verified` alongside the existing `image_probed`.
  - **sase** generalizes staging so `probe_image` runs only for images. Non-images need
    no dimensions. The change goes into both `prepare_task_image_import` and the new
    `prepare_agent_task_image_import` (thin `task_media` aliases are fine).
  - **sase-bob** generalizes `ProjectedImage` and the manifest to
    `video-N.mp4`, `audio-N.mp3`, and `file-N.pdf`.
- **(b) Generic `sase bead attach` from sase-bob.** Generic audience rule 7 sends
  "unverified image/video" to private (`audience.rs:394`), so videos could never go
  public on dispatch. It also skips the remote-confirmed "never claim an incomplete
  mirror" machinery.
- **(c) Link to the vault file only.** Not a mirror.

### 5. Link policy on public stores

Covered by A4/A5. Everything withheld gets a labelled placeholder, so the worker knows
something was there and can ask.

## Conflicts and sequencing

- **bob-cli-117.1** ("claim mirrors task images as private bead attachments").
  - Phase .1.1 is done: sase `e786a8d86d` added `prepare_agent_task_image_import`.
  - Phase **.1.2 is in progress in sase-bob.** It touches `store.py`
    (`AgentUploader`, and `PreparedMirror` split into image audience vs store
    visibility), `draft.py` (`prepare_task_mirror(caller=…)`), `claim.py`,
    `reactions.py`, and the skill.

  To stay clear of it:
  1. Start no sase-bob work until .1.2 lands.
  2. Build media generalization *on* `AgentUploader` and the audience/visibility split;
     don't rename image types in parallel.
  3. Keep its reviewer decision (`claim_image_publish = gate`) and extend it to video.
  4. The only other overlap is the sase-core trusted-host table, which 117.1 explicitly
     left out of scope. Touching it here is a follow-on, not a conflict.
- **`^better-bob`.** Its "bead updated with good change history" checkbox overlaps
  with A2. Its "ref tasks → research sidecar references" and "sidecar links in task
  anatomy" items are separate.
- **`^sase-macro-code-blocks`.** The SASE block already mirrors exactly through the
  `sase_block` field. No conflict, but the unified renderer must keep excluding the
  fence from quoted notes, as bob already does.
- **bob-cli-118** (claim publish against another workspace's dirty `beads` checkout).
  Sync multiplies bead writes, so it raises the cost of that bug. Note it as a risk.
- **Release train.** bob-cli changes are additive JSON fields inside
  `agents requests` v2, which sase-bob tolerates (`docs/bob-contracts.md:25`). So: no
  `!`, no version or CHANGELOG edits, and sase-bob feature-detects the new fields with a
  v2 fallback, the way `image_export_available` works.
- **sase-core.** The core change needs the sase `sase-core-revision.txt` pin moved
  before the sase phase goes green.

## Recommended solution

Use one `#plan` epic. All but P1 stand alone; P1 needs nothing from the other phases.
P2 and P3 can run in parallel.

### P0 — Gate (no work)

Wait for bob-cli-117.1.2 to land in sase-bob.

### P1 — sase-bob: "no silent drops" with today's v2 data (small)

1. Replace `·` with a labelled placeholder naming the embed kind and basename
   (`‹video 20261220_080231.mp4 — not yet mirrored›`) for any non-image embed.
2. Render all requirement states with marks (◇ pending, ◆ met, ✕ dropped, → carried),
   nesting by `path`/`depth`, and `created_at`.
3. Header line: locator, residence chain, lane (A8).
4. Link display text instead of deletion, behind a `public_ok` policy, with the
   leak-trip rewrite (A4/A5). Ask Bryan before landing this item.

This alone fixes G1's *silence*, G4, G5, G8, and part of G13.

### P2 — bob-cli: full anatomy export, additive inside `agents requests` v2 (medium, daily train)

1. `snapshot.rows[]` in document order:
   - `role`, `depth`, `owner` (the req path or drawer key that owns the row), `state`;
   - raw and semantic `text`, `stamp`/`signer`, `created_at`;
   - `spans[]`, each with kind (task, note, heading, mail, agent, url, embed),
     display text, target locator, the target's private-source root stem, and
     `file_index` for embeds;
   - for relation targets, the target's title and lane.
2. `snapshot.fields{}` (explicit `type`, plus the effective type, created, scheduled,
   priority, and so on) and `snapshot.tags[]`.
3. `snapshot.files[]`: every task-owned embedded vault file, with kind from extension
   and magic, size, and positions. Keep `images[]` for compatibility.
4. `--file-index N`, generalizing `--image-index`: same writer and digest guard, with
   the byte cap raised to 25 MiB.
5. `--raw-block`: the exact task-block bytes, for the private backstop in P4.
6. Update `docs/agents.md`. Read `cli_rules.md` and `docs.md` memory first.

### P3 — sase-core + sase: verified non-image task media (medium)

1. Core: a `media_verified` fact, and admission of video, audio, and PDF in the
   trusted-host table. Agent and private paths stay as they are.
2. sase: generalize staging and placement for both entrypoints.
3. Move the core pin.
4. Tests: an mp4 imports public on a public destination; a mismatched extension and
   magic refuses; over-cap refuses public and goes private on `large`.

### P4 — sase-bob: canonical mirror renderer plus media manifest (large)

1. One `render_task_mirror(rows, policy)` used by dispatch, claim, redo, *and* the
   `#bob` macro prompt (retire `snapshot_text`).
2. The rendering layout:
   - reqs with their own notes nested beneath them (G3), and drawers as titled
     subsections (G9);
   - checklists inline (G10), labels in place for every embed (G11), subtasks as
     title + lane (G12);
   - a Relations block, with the bead ID when the ledger knows the target (G6);
   - a type and fields line (G7, minus A3).
3. Media manifest: `video-N`, `audio-N`, and `file-N` through Host and Agent uploaders.
4. **Private** `bob-task.md` attachment with the raw block (A1), refreshed by P5.
5. **Parity oracle tests**: every bob row and file is rendered or placeholdered, across
   a fixture with every `AnatomyRole`, recorded through `tools/record_bob_fixtures.py`.
6. `sase bob mirror <locator|bead> --dry-run` to print the render and a parity report.
   It doubles as Bryan's checking tool.
7. Rewrite `docs/dispatch.md` "What the worker reads".

### P5 — sase-bob: live one-way content sync (large)

1. A tick stage over requests in `drafted`…`launched` whose bead is open: re-read by
   locator, compute the mirror digest, apply the settle window, then
   `update -d` + delta note + new attachments.
2. Stop syncing at bead close.
3. If the task moves under `private_sources` or its route changes, stop syncing and
   post one notification; do not redact retroactively.
4. Scope the manifest check to the initial note.
5. Backfill: one `sase bob mirror --refresh` pass over currently open bob beads,
   including sase-21q if still open.
6. Lane changes become a note plus field (A7).

**Verification Bryan can run:**
- `sase bob mirror sase:fix-main-deck-2 --dry-run` shows `video-1.mp4` in place.
- `sase bob mirror sase:updates-stopwatch --dry-run` shows the 07:42 note nested
  under its requirement.
- Adding a note to a WIP dispatched task produces one "🔄 Bob task updated" note on its
  bead within one tick, and `sase bead history <id> -F description -f full` shows the
  before and after.

**Risks:**
- Four repos and two release mechanisms (bob-cli's daily train, the sase-core pin).
- Sync volume amplifies bob-cli-118-style bead-store contention.
- A5 is a policy relaxation and needs explicit sign-off.
- A running agent does not automatically re-read its bead, so sync mainly helps
  re-reads, later phases, redo, and humans. If live steering of running agents
  matters, that is a separate sase feature (pushing a message to a live agent).

### Questions for Bryan before planning

1. Approve A5 (links as display text and URLs kept on `public_ok` public stores)?
2. Approve A3 (no freshness or decay bookkeeping in the mirror)?
3. Move the `^better-bob` content-sync checkbox into this task (A2)?
4. For A7: should a Bob task closed by you, with no live agent and its bead still open,
   eventually close the bead (as a follow-up), or stay a note only?

## Appendix — reproduction

- `bob agents requests -t sase:fix-main-deck-2 -f json` →
  `snapshot.images: []`, `notes: [{text: "![[vid/20261220_080231.mp4|400]]"}]`.
  sase-bob's `prepare_bead_projection` renders this as `Notes:\n- ·`.
- `bob agents requests -t sase:sase-podcasts -f json` → title
  `Create [[sase_podcasts]] project!`; bead title `Create project!`.
- `bob agents requests -t sase:updates-stopwatch -f json` → req `1` is `met` with
  `created_at 2026-12-20T07:41`. Its child note "Think hard about the best way to
  implement this." renders under "Notes:", and the requirement is gone.
- `gh repo view <repo> --json visibility` → PUBLIC for `sase-org/sase--beads`,
  `bobs-org/bob-cli--beads`, `bobs-org/bob-cli--agents`, `sase-org/sase--agents`,
  `sase-org/sase--attachments`, and `bobs-org/bob-cli--attachments`.
