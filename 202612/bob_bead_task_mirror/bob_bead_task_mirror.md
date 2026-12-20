# Bob beads as faithful task mirrors — consolidated research (`sase_bob#^fix-sase-bob`)

> **Research query:** What is the best way to implement the `^fix-sase-bob` task in `~/bob/sase_bob.md`? Critique the plan: is it a good idea, would a different approach be better, and which requirement adjustments are justified (called out clearly)? End with a recommended solution.

![Infographic: from Bob task to worker bead. Today the only bug recording vanished and the worker got a dot; the proposed one-way snapshot attaches video-1.mp4 or holds the draft with a reason, keeps full requirements, nested notes, link text, and task relations in source order, matches the bead's visibility on dispatch, claim, and redo while private stores stay private, and makes omissions visible by labelling redactions, blocking unsafe uploads, and checking every row and attachment; one shared renderer, no live sync, no work logs.](bob_bead_task_mirror_infographic.png)

## Bottom line

**Verdict: BUILD** — as a [phased, four-repo epic](#recommended-solution) with the scope
reframed from "full mirror" to an **intent-complete, boundary-safe, fail-closed
snapshot**. All four researchers independently confirmed the same
[two-layer root cause](#root-cause-of-the-sase-21q-defect) for the motivating `sase-21q`
defect, agreed the goal is right, and agreed the literal reading ("mirror every byte")
would be wrong. This report
[resolves their disagreements](#where-the-researchers-disagreed-and-the-adjudication),
adds [two facts that post-date their dispatch](#two-facts-the-swarm-could-not-see), and
states a [recommended default for every open question](#open-questions-for-bryan).

## Two facts the swarm could not see

These are the lead's own findings. All four reports were dispatched around 10:05 and are
consistent with each other, but two things changed after dispatch:

1. **The task's 10:19 note supersedes every report's attachment-visibility
   recommendation.** Bryan added: *"with regard to agents using gates to approve adding
   public attachments, let's remove that constraint. Agents should be able to assume
   that any attachments that need to be created in order to create a Bob bead for a
   given Obsidian task are approved for public publication. In other words no gate
   should be required. The image/video/whatever attachment should just get added
   automatically and it should be public."* Every report recommended some form of
   "claim attaches private, human publishes via gate" (extending bob-cli-117.1's
   reviewer decision `claim_image_publish = gate`); cdx went further and recommended
   private-first for all new media classes. **All of that is superseded for bob task
   mirrors**: mirror attachments are created automatically and their audience follows
   the bead store — public on a public store — for host dispatch, redo, *and* agent
   claim, with no gate. [The critique section](#critique-of-the-full-mirror-idea) covers
   how to do this without breaking SASE's agent-trust model, and which hard refusals
   survive.
2. **bob-cli-117.1 has effectively landed.** At report time, phase `.1.2` (sase-bob
   claim image mirroring) was IN_PROGRESS and every report built its sequencing around
   not colliding with it. As of this consolidation, phases `bob-cli-117.1.1` and
   `bob-cli-117.1.2` are both CLOSED and the epic's landing agent (`bob-cli-117.1.land`)
   is running. The "wait for 117.1.2" gate is nearly moot: the plan should simply
   **rebase sase-bob work onto the landed 117.1 code** (its `AgentUploader`, the
   image-audience/store-visibility split, and `prepare_agent_task_image_import` in
   sase) rather than schedule around an in-flight diff.

Also confirmed: the task's `dependsOn` (`sase#^fix-research-swarm-launches`) is closed,
so this work is unblocked.

## Root cause of the sase-21q defect

The root cause of `sase-21q` is unanimous and independently verified.

The source task `sase#^fix-main-deck-2` ("Fix main deck flicker!") had exactly one
substantive child: `![[vid/20261220_080231.mp4|400]]` — a 970,614-byte screen recording
that *was* the bug report. The bead `sase-21q` the worker launched from says:

```text
Fix main deck flicker!

Notes:
- ·
```

Four independent blocks, each verified by at least two researchers against live code and
a live `bob agents requests -t sase:fix-main-deck-2 -f json` run (and the bob-cli side
re-verified by the lead in this checkout):

1. **bob-cli** (`src/native/agents/requests.rs:76`): embed discovery is gated on
   `IMAGE_EXTENSIONS` (`apng, avif, bmp, gif, heic, jpeg, jpg, png, svg, tif, tiff,
   webp`). `.mp4` is absent, so `snapshot.images` is `[]` and the raw embed string rides
   along in `snapshot.notes[0].text`. Nothing flags an unexported local embed.
2. **sase-bob** (`src/bob_sase/draft.py`, `_clean_note_text` / `_STRIPPED` /
   `NEUTRAL_NOTE`): with no matching image index, the regex `!?\[\[[^\]]*\]\]` erases
   the embed entirely; the now-empty note is replaced with the placeholder `·` — and the
   bead is still created. **Fail-open is the real defect**: an image that cannot export
   holds the request (`image_capability` / `image_refused`); a video is silently
   destroyed and the bead ships looking complete.
3. **sase** (`src/sase/bead/attachments/task_import.py`): both task-import entrypoints
   require a successful Pillow `probe_image` with positive dimensions.
4. **sase-core** (`note_attachment/task_import.rs`): the task-import audience decision
   hard-refuses `class != Image` (`NonImageMedia`).

[The missing-recording diagram](#figure-missing-recording) puts today's path, where
bob-cli misses the MP4 and sase-bob erases it, beside the proposed choice to attach it or
hold the draft.

<div id="figure-missing-recording">

```mermaid
---
title: "Why did the bug recording become a dot?"
accDescr: "Today an image export failure stops the request, but an MP4 survives as text only until the bridge strips it. The proposed mirror attaches the recording or holds the draft."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 12
    wrappingWidth: 136
---
flowchart TB
  subgraph NOW["Today"]
    direction TB
    TYPE{{"`**Embed type?**`"}}
    FAIL["`**Hold**<br/>Export failed`"]
    MISS["`**bob-cli**<br/>Keeps raw text`"]
    STRIP["`**sase-bob**<br/>Erases embed`"]
    LOST["`**Bead created**<br/>Note is a dot`"]
    TYPE -.->|"Image fails"| FAIL
    TYPE -->|"MP4"| MISS
    MISS --> STRIP
    STRIP --> LOST
  end
  subgraph NEW["Proposed MP4 handling"]
    direction TB
    FOUND["`**bob-cli**<br/>Indexes MP4`"]
    IMPORT{{"`**Safe import?**`"}}
    OK["`**Bead created**<br/>video-1.mp4`"]
    HOLD["`**Draft held**<br/>Reason given`"]
    FOUND -.-> IMPORT
    IMPORT -.->|"Yes"| OK
    IMPORT -.->|"No"| HOLD
  end
  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3
  class TYPE,MISS,STRIP,FOUND,IMPORT focus
  class FAIL,LOST,HOLD risk
  class OK outcome
  class FOUND,IMPORT,OK,HOLD proposed
  style NOW fill:none,stroke:#3B78C2
  style NEW fill:none,stroke:#2E7D4F,stroke-dasharray:5 3
```

_The proposed mirror would attach the recording or explain the hold. Today the bead can reach the worker with only a dot._

</div>

Meanwhile the *generic* attachment infrastructure already supports non-images
end-to-end: `public_objects.rs` pins canonical extensions for `video/mp4`, `quicktime`,
`webm`, `matroska`, audio, PDF, and Markdown; the manifest wire makes image dimensions
optional; bead pages already render public non-images with raw URLs and private ones as
labelled private attachments; `sase bead attachment publish` already exists. So the gap
is confined to the **task-mirror lane**, not the attachment substrate.

The work-log row under the task never had a chance: bob classifies it as a log entry and
the snapshot copies only `AnatomyRole::Note` rows (`requests.rs:2178`) — correctly, per
`decisions:task-block-anatomy`.

## How big the problem is

This is a merged census. Two researchers ran independent vault censuses with closely
agreeing numbers (cld: 3,574 tech-project tasks; gem: 2,548 tech tasks + 656 open
vault-wide; grk and cdx ran narrower scans). Blended picture:

- **Media:** 353–342 image embeds, **74–83 `.mp4` embeds** (≈2% of tech tasks — about
  half as common as images, so video is not an edge case), ~33 `.mp3` embeds (mostly on
  reference/blog notes, not `#agent` tasks), ~10 Bob clipboard clips
  (`[[file/clip-*.md]]`), no PDF embeds on tasks today (PDFs live in `lib/`).
- **Size:** every current vault media file fits every cap — `vid/` max ≈ 6.8 MiB vs the
  16 MiB bob export cap and the 25 MiB `public_max_bytes`; `img/` max ≈ 3 MiB.
- **Structure/links:** ~29–32% of tech tasks carry managed relation lines (DEPENDS
  ON/BLOCKS/LINKS/LINKED FROM); ~732 tasks have inline wikilinks whose deletion breaks
  the sentence (`Create [[sase_podcasts]] project!` → bead title "Create project!");
  121 tasks carry external URLs (currently deleted with their labels); 62 drawers;
  24 tasks have notes owned by a requirement (currently detached from it); a handful of
  >240-char requirements and >160-char titles get silently truncated.

## Full parity-gap inventory

This is the merged inventory. Every gap below was confirmed by live reproduction (bob
JSON fed through sase-bob's own projection functions) by at least one researcher;
overlapping findings merged.

| # | Obsidian element | Fate in the bead today | Severity |
| --- | --- | --- | --- |
| G1 | Video/audio/PDF/clip embeds, note transclusions | Silently erased; embed-only note becomes `·` | **Critical** (the `sase-21q` bug) |
| G2 | Edits after bead creation (Bryan's steering notes) | Never reach the bead; no update path exists in the `Beads` protocol | **High** — but see [Adjustment A2](#requirement-adjustments-explicitly-called-out) (out of scope here) |
| G3 | Notes owned by a requirement | Detached, dumped at the bottom under "Notes:" ("Think hard about the best way to implement this." with no "this") | High |
| G4 | Met/dropped/carried reqs, req nesting/depth/path, req birth minutes | Dropped; open reqs flattened, capped at 12 × 240 chars; title capped at 160 | High |
| G5 | Inline links (task/note/URL) | Deleted with their display text; harvest treats any surviving link/URL as a privacy leak | High |
| G6 | Managed relations (DEPENDS ON, LINKS, …) | Absent (this very task's two relation lines are missing from its own would-be snapshot) | Medium-high |
| G7 | Task fields (`type::`, priority, created, due) and user tags | Stripped; bead `task_type` is always `bob` | Medium |
| G8 | Locator + residence chain (`sase_bob.md#^fix-sase-bob`, sase_bob ‹ sase ‹ dev) | Absent; worker cannot find the live task to `bob query` it | High |
| G9 | Drawer titles (`**Notes**`, `**The Goal**`) | Dropped; contents flattened (violates the spirit of `decisions:drawers-keep-their-names`) | Medium |
| G10 | Checklist rows | Text dropped entirely (images on them *are* collected) | Low-medium |
| G11 | Embeds on title/requirement/checklist rows | Bytes attached but no `image-N` label lands in the text; label/ordinal mismatches can swap which image a sentence refers to (bob orders wiki-then-markdown matches; Python orders textually) | Medium |
| G12 | Non-SASE code fences, blockquotes, continuations | Dropped (`anatomy_for_note` skips fenced/continuation lines) — repro steps and stack traces vanish | Medium |
| G13 | Subtasks | Absent by design; rare (≈1 in 3,574) | Low |
| G14 | Lane/status changes (task closed mid-run) | Bead unaffected (correct per bead-lifecycle ownership; worth a data field only) | Low-medium |
| G15 | Work/Rotten/Schedule logs, `fresh::`, `keeps::`, wires, refusal rows | Absent — **correctly** (managed/generated content; see A3) | None (keep out) |

### Latent bugs in the existing image lane

gem found these and cdx independently corroborated them; fix in passing.

- sase-core `classify_magic` maps nearly any ISOBMFF `ftyp` brand to `video/mp4`, so
  HEIC/HEIF/AVIF *images* (which bob-cli exports) and M4A audio misclassify and get
  refused.
- `.svg` is in bob-cli's `IMAGE_EXTENSIONS` but fails sase's Pillow probe →
  hard refusal.
- sase-bob duplicates MIME detection in Python and defaults unknown stored MIME to
  `image/png` (`store.py`), corrupting non-image manifest recovery and violating
  `decisions:rust-core-required` (sase's).
- `draft_manifest_matches` compares against the union of *all* bead notes, so any
  later-added attachment makes replay/recovery look like a mismatch — scope it to the
  mirror's own initial note.

## Critique of the full mirror idea

Is "full mirror" a good idea?

**The goal is right and overdue.** A dispatched worker sees only its bead; anything
missing does not exist for it. `sase-21q`'s worker was asked to fix a flicker whose only
evidence was replaced by a dot that *looked like* a complete mirror. Three fidelity
fixes in two days (sase-20v images, 117.1 claim images, now video) show per-gap patching
does not converge: there are three different projections of the same task (the `#bob`
macro prompt, the bead description, the bob JSON snapshot) and they disagree.

### Four corrections to the literal wording

**But the literal wording needs four corrections** (unanimous across reports, framed
differently by each):

1. **Byte fidelity is the wrong contract.** Raw `[[note#^x|alias]]`, `![[img/x.png|400]]`
   and `[fresh:: …]` mean nothing outside Obsidian, and raw vault syntax on a public
   bead leaks the vault graph. The worker needs a *semantic* rendering: structure,
   ownership, display text, attachment labels.
2. **Managed/generated content stays out.** Work/Rotten/Schedule logs, decay and
   freshness fields, wires, refusal rows, mail links, and the agent's own pickup
   entries are task-management state, not work specification. Mirroring them would both
   leak private habit data to public GitHub and generate a churn commit on every
   morning-review walk. This follows `decisions:task-block-anatomy`,
   `decisions:task-owned-sase-blocks` (the SASE fence already crosses as the opaque
   `sase_block` + digest fields — never quote it into the description), and
   `decisions:task-log-entries-are-stamped-at-write`.
3. **One-way, snapshot-per-generation.** Bead edits never flow back to the vault, and
   live post-creation sync is a separate architecture (see
   [A2](#requirement-adjustments-explicitly-called-out)).
4. **The invariant that prevents regressions is fail-closed, not "more types".**
   Whatever the pipeline cannot mirror safely must become either a labelled placeholder
   or a typed hold (`attachment_unsupported`, `attachment_not_found`,
   `attachment_too_large`, `media_capability`) — never a silent `·`. Even after this
   epic, some future embed kind will appear; fail-closed turns it into a visible refusal
   instead of a repeat of `sase-21q`.

[The redact-or-hold diagram](#figure-redact-or-hold) separates the two outcomes: the
proposed renderer would keep a redacted link's display text but hold the draft for
missing fields or unresolved or unsupported embeds.

<div id="figure-redact-or-hold">

```mermaid
---
title: "When would the proposed mirror hold a draft?"
accDescr: "The proposed renderer holds a draft when required fields are absent or a local embed cannot be resolved or supported. A redacted link destination instead gets a labelled placeholder."
config:
  layout: dagre
  flowchart:
    rankSpacing: 20
    nodeSpacing: 16
    wrappingWidth: 184
---
flowchart TD
  FIELDS{{"`**Required fields present?**`"}}
  OLD["`**Hold the draft**<br/>Bob lacks new fields`"]
  CASE{{"`**Which item?**`"}}
  LINK["`**Keep display text**<br/>Mark the redaction`"]
  FILE{{"`**Resolved and supported?**`"}}
  BAD["`**Hold the draft**<br/>Unresolved or<br/>unsupported file`"]
  VERIFY["`**Check the file**<br/>Verify by type`"]
  FIELDS -.->|"No"| OLD
  FIELDS -.->|"Yes"| CASE
  CASE -.->|"Redacted link target"| LINK
  CASE -.->|"Local embed"| FILE
  FILE -.->|"No"| BAD
  FILE -.->|"Yes"| VERIFY
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class FIELDS,CASE,FILE decision
  class LINK,VERIFY outcome
  class OLD,BAD risk
  class FIELDS,OLD,CASE,LINK,FILE,BAD,VERIFY proposed
```

_The proposal labels redacted link targets but holds the draft if required fields are missing or a local embed is unresolved or unsupported._

</div>

### Where the researchers disagreed and the adjudication

- **Scope breadth.** grk argued for a minimal video-only lane and explicitly rejected
  the broader mirror; cdx, cld, and gem argued for full authored-content parity. The
  task text itself asks to "think hard about what other ways a bob bead does not
  perfectly reflect the data … and fix those parity issues too," and the census shows
  the non-media gaps (links, relations, req structure) are *more* prevalent than video.
  **Adjudication: the broad authored-content scope wins**, with grk's fail-closed
  discipline and its "don't build a generic attach-anything importer" caution adopted
  as constraints. grk's narrow reading would leave G3–G12 open and guarantee a
  `^fix-sase-bob-2`.
- **Live sync (G2).** cld wanted it in scope (its strongest observation: Bryan steers
  WIP tasks with timestamped notes — this task's own 09:19 and 10:19 notes would never
  have reached a worker dispatched at 08:18). cdx, grk, and gem kept it out (`[type::
  FIX]` task; sync needs settle windows, digest design, and answers about steering
  *running* single-turn agents). **Adjudication 3–1: out of scope here**, but the
  renderer must be built diff-ready (stable ordered projection + content digest) so
  sync can be added without re-architecture, and a follow-up task should be filed
  rather than leaving it buried in `^better-bob`.
- **Contract versioning.** cdx wanted a breaking requests v3 (marked `!`); gem wanted a
  v3 bump with v2 fields still populated; grk and cld wanted additive-within-v2.
  cdx's real concern — a stale bob binary silently producing an empty mirror — is
  answered without a break: sase-bob **requires** the new fields for new mirrors and
  holds with `media_capability` when they are absent (positive capability detection,
  like the existing `image_export_available`), and it can cheaply detect leftover embed
  syntax in raw note text as a backstop. **Adjudication: additive within schema 2, no
  `!`, no version/CHANGELOG edits** (`decisions:bob-cli-releases-ride-a-daily-train`).
- **Caps.** Remove the 12-req / 240-char / 160-char truncation from the quoted body
  (3–1 over grk's keep-cap-with-"+N omitted"); keep the bead's compact *title field*
  capped for list display. Requirements are acceptance criteria; truncating them
  mid-sentence is a correctness bug (a 13th requirement can vanish altogether).
- **Link policy.** cld/gem proposed surgical link classification (keep display text,
  keep vetted public `https://` URLs, rewrite bead-bound task links to `bead:<id>`,
  labelled placeholders for redacted targets, narrow harvest's leak trip to raw vault
  syntax and forbidden classes); cdx was more conservative (no raw URLs on public
  surfaces); grk would keep stripping. **Adjudication: surgical policy as the
  recommended default** — blanket stripping destroys meaning while the macro prompt
  already quotes raw notes into public session archives, so it buys little real
  privacy. This is a deliberate relaxation of a sase-bob invariant and is listed as an
  [open question (Q1)](#open-questions-for-bryan), but the 10:19 note signals Bryan
  prefers fidelity over conservatism for mirror content.
- **Requirement states.** Render all **open** requirements fully (with nesting, path,
  and birth minutes per `decisions:requirements-carry-their-birth-minute`); represent
  dropped/carried requirements as clearly marked historical stubs or counts, never as
  active scope, and never auto-publish files that live only under a dropped subtree
  (`decisions:task-reqs-are-met-with-their-task`; cdx's "retired instructions must not
  look active" + gem's Adj 7 compromise).

## Requirement adjustments explicitly called out

| ID | Adjustment to the task as written | Source |
| --- | --- | --- |
| A1 | "Full mirror" = **all authored content, rendered semantically in source order, with a labelled placeholder or typed hold for anything withheld; nothing silently dropped.** Not a byte copy; not two-way. | all four |
| A2 | **Live post-creation sync stays out**; file it as the immediate follow-up task (do not leave it only as a `^better-bob` checkbox). Build the projection diff-ready. | cdx/grk/gem vs cld |
| A3 | **Managed/generated content stays out**: logs, wires, refusal rows, `fresh::`/`keeps::`, decay state, mail. The SASE fence crosses only as the existing opaque fields. | all four |
| A4 | **Per the 10:19 note: mirror attachments are automatic and follow bead-store visibility — public on public stores — for dispatch, redo, and claim alike; no gate.** Supersedes `claim_image_publish = gate` *for bob task mirrors* (the gate machinery stays for non-mirror attachments). Hard refusals survive: `private_sources` targets, mail, secret-scan hits on text, caps, unverifiable content. | lead (post-dispatch note) |
| A5 | **Surgical link policy** replaces blanket stripping; harvest's leak trip narrows to raw vault syntax (`[[`, `![[`), `mailto:`/`file://`/`obsidian://`, and redacted-class targets. | cld A5 / gem Adj5 |
| A6 | **Media scope**: video (`mp4, mov, webm, mkv, m4v`), audio, PDF, and Bob clips (`file/clip-*.md`, attached as files — they can hold pasted secrets, so text classes require a Clean secret scan before public). Note transclusions and remote URLs never auto-export. No generic attach-any-file importer. | gem Adj6 / grk 7 / cdx |
| A7 | **Fail closed, zero silent drops** — the regression-proof invariant, enforced by a parity-oracle test (every row and embed bob reports must appear rendered or placeholdered). | gem Adj3 / grk 2 / cld |
| A8 | **Locator + residence header** on the bead description so workers can find the live task. | cld A8 |
| A9 | **Lane changes mirror as data/note only**; the bridge never closes beads because the Bob task closed. | cld A7 |
| A10 | **No backfill of closed beads** (sase-21q stays as evidence); an explicit, idempotent `--refresh`/repair command for open beads is a separate follow-up. | grk 5 / cdx |
| A11 | **Fix the latent image-lane bugs in passing** (ISOBMFF magic, SVG, title/req labels, `image/png` default, manifest-check scoping). | gem / cdx |

## Recommended solution

One `#plan` epic, five phases across four repos. [Phases A](#phase-a-sase-core) and
[B](#phase-b-bob-cli) have no file overlap and can start immediately;
[C](#phase-c-sase) and [D](#phase-d-sase-bob) rebase onto the
[landed bob-cli-117.1 code](#two-facts-the-swarm-could-not-see).

### Phase A sase-core

**Policy + classification.** Fix `classify_magic` ISOBMFF brand routing (HEIC/HEIF/AVIF
→ image, M4A → audio, `qt` → quicktime, remaining brands → mp4) and add magic for
`audio/mpeg`. Add a generalized `task_attachment_import_audience_decision` (image
variant stays as a wrapper): accepts class + content-verification + scan facts; admits
verified video/audio/PDF and scan-Clean text; **and encodes the 10:19 policy** — for
task-mirror imports, an agent caller with standing owner authorization (the
`bob_sase.public_ok` config on the destination) may receive a *public* audience, same
as host. Public text requires `scan == Clean` (never `Skipped`); sensitive-path and
known-value hits, mail-derived sources, and unverifiable content still refuse. All in
Rust per sase's `decisions:rust-core-required`.

### Phase B bob-cli

**Additive export, daily train, no `!`.** Inside `agents requests` schema 2, add:
`snapshot.rows[]`/blocks — an ordered tree from the existing anatomy classifier
(requirements with state/path/depth/`created_at`, req-owned notes, drawers with verbatim
names, checklists, non-SASE code fences and continuations, subtask stubs; managed
logs/wires/refusals/fence excluded); `snapshot.attachments[]` — every task-owned local
embed across all owner kinds with kind, resolution status, and positions (each
occurrence identified once, killing the label-swap bug); `snapshot.relations[]` —
managed link lines with resolved target title/lane/parent-chain/bound-agent stems (so
sase-bob can check `private_sources` and resolve sibling beads without vault paths);
`snapshot.metadata` — authored type, priority, due, created, non-operational tags. Add
`--attachment-index N` beside `--image-index` with the identical writer-pin, digest,
path-safety, and TOCTOU guards; keep the 16 MiB cap (every real file fits; raising it
is a separate decision). Update docs per the `cli_rules` and `docs` memory notes.

### Phase C sase

**Generalized task import.** `prepare_task_attachment_import` + agent variant beside the
image entrypoints (which stay strict): per-class verification (Pillow for raster images;
container-header checks for video/audio — magic sniff plus `ftyp`/EBML/RIFF validation,
no new runtime dependency; `%PDF-` for PDF; UTF-8 + secret scan for text), dimensions
asserted only for raster images, synchronous remote confirmation in the selected store
before return. Ratchet the sase-core pin.

### Phase D sase-bob

**One canonical renderer + audience change.** One `render_task_mirror(rows, policy)`
shared by dispatch, claim, redo, *and* the `#bob` macro prompt (policy-parameterized:
the local prompt may keep vault paths; bead renders may not). Source-order rendering
with req-owned notes nested, drawers titled, checklists inline, code fences inside the
dynamically-lengthened quote fence, `kind-N.ext` labels substituted at every owner kind,
relations as a "Related:" section with `bead:<id>` rewrites plus typed SASE artifact
links in the same draft commit, metadata + locator header, caps removed from the quoted
body. Implement [A4](#requirement-adjustments-explicitly-called-out): both
`HostUploader` and the landed `AgentUploader` route through the generalized import with
audience = bead-store visibility; retire the claim publish-gate reminder for mirror
attachments. Fail-closed holds when bob lacks the new fields or an embed is
unresolved/unsupported. Scope `draft_manifest_matches` to the initial note. Keep the
initial-note wording backward-compatible for in-flight image reservations.

### Phase E proofs oracle tooling and docs

**Proofs, oracle, tooling, docs.** Parity-oracle test (every bob-reported row/embed
rendered or placeholdered) over a fixture exercising every `AnatomyRole`; E2E real-store
proofs: the `sase-21q` reproduction ends with a public `video-1.mp4` byte-identical at
the public objects path and no `·`; claim of the same task also yields a public
attachment (A4); clip with a synthetic credential refuses before upload; over-cap holds;
HEIC/SVG/title-label cases; stale-bob capability hold; zero raw vault syntax, paths, or
private names across public surfaces, logs, gates, and errors. Add
`sase bob mirror <locator> --dry-run` printing the render plus a parity report (doubles
as Bryan's verification tool). Rewrite `docs/dispatch.md` "What the worker reads".

### Explicitly not in this epic

Live sync (A2 follow-up), closed-bead backfill (A10), pointer-only beads (public pages
would be empty; other hosts lack the vault), a parallel video-only Python parsing lane
(duplicates security checks, leaves ordering and text gaps unresolved — grk's lane design
is subsumed by the unified attachments array while keeping its guards), raising byte
caps, and bead-status writes from vault lane changes.

## Open questions for Bryan

Each open question carries a recommended default.

1. **Surgical link policy on public stores
   ([A5](#requirement-adjustments-explicitly-called-out))** — keep display text, vetted
   public `https://` URLs, and `bead:<id>` rewrites, with labelled placeholders for
   redacted targets? **Default: yes.** This relaxes a deliberate invariant, but blanket
   stripping destroys sentences while the macro prompt already exposes more; hard
   redaction stays for mail, `private_sources`, and credentialed/private-host URLs.
2. **Audience mechanics for A4** — implement "no gate, public" as standing owner
   authorization keyed on `bob_sase.public_ok` for task-mirror imports (recommended),
   so a private bead store still yields private attachments and non-mirror agent
   attachments keep today's rules? **Default: yes** — "public" should mean "as public
   as the bead," not "public even on a private store." Note the accepted residual
   risk: recordings and images cannot be secret-scanned, and an agent now publishes
   them without review; the 10:19 note accepts this for mirror content.
3. **Over-cap or unverifiable media on a public store** — hold the draft (fail closed)
   or fall back to a private attachment? **Default: hold.** No current vault file is
   over-cap, a hold is honest ("it should be public" cannot be satisfied), and the
   typed reason tells Bryan exactly what to shrink or approve.
4. **Dropped/carried requirements** — marked historical stubs/counts rather than full
   active-looking rows? **Default: yes** (open reqs render fully; retired scope must
   not look active).
5. **Live sync follow-up** — file the one-way content-sync task now (settle-windowed
   re-render + attributed delta note + description rewrite, history via bead events)?
   **Default: yes, as a separate task**, and have this epic store a per-request mirror
   digest so sync plugs in cleanly.
6. **mp3/audio and PDF now or later** — the lane supports them nearly for free once
   video lands, but no current `#agent` task embeds them. **Default: include in the
   contract and importer (Phases A–C), allow the renderer to ship with video+clips
   first if review size demands a split.**

[The attachment-visibility diagram](#figure-attachment-visibility) traces the proposed
rule for mirrors with standing owner authorization: how hard refusals, bead-store
visibility, and the text scan decide whether an attachment could go public.

<div id="figure-attachment-visibility">

```mermaid
---
title: "When could a mirror attachment go public?"
accDescr: "Proposed rules for authorized mirrors. A hard refusal blocks the upload. Otherwise a private store keeps the attachment private, and a public store requires a clean scan for text."
config:
  layout: dagre
  flowchart:
    rankSpacing: 16
    nodeSpacing: 16
    wrappingWidth: 180
---
flowchart TD
  MIRROR["`**Proposed mirror**<br/>Authorized dispatch,<br/>claim or redo`"]
  CHECK{{"`**Hard refusal?**`"}}
  STOP["`**Block upload**<br/>Examples include<br/>mail and secrets`"]
  STORE{{"`**Bead store?**`"}}
  PRIVATE["`**Keep private**<br/>Match the bead`"]
  SCAN{{"`**Clean scan?**`"}}
  BLOCK["`**Block upload**<br/>No clean scan`"]
  PUBLIC["`**Publish**<br/>No approval gate`"]
  MIRROR -.-> CHECK
  CHECK -.->|"Yes"| STOP
  CHECK -.->|"No"| STORE
  STORE -.->|"Private"| PRIVATE
  STORE -.->|"Public, text"| SCAN
  STORE -.->|"Public, verified<br/>media"| PUBLIC
  SCAN -.->|"Yes"| PUBLIC
  SCAN -.->|"No or skipped"| BLOCK
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3
  class CHECK,STORE,SCAN decision
  class MIRROR,PRIVATE,PUBLIC outcome
  class STOP,BLOCK risk
  class MIRROR,CHECK,STOP,STORE,PRIVATE,SCAN,BLOCK,PUBLIC proposed
```

_After safety checks, either verified media or text with a clean scan could publish automatically on a public store. Private attachments stay private._

</div>

## Sources and provenance

Lead consolidation of four independent reports (cdx, cld, grk, gem) plus the lead's own
verification · 2026-12-20 · Task: `~/bob/sase_bob.md#^fix-sase-bob` ("Fix sase-bob
integration so bob beads are full mirrors of the Obsidian task!")

- Component reports (this directory): `bob_bead_task_mirror__cdx.md` (snapshot
  semantics, occurrence-identity design, delivery checks),
  `bob_bead_task_mirror__cld.md` (gap inventory G1–G15, census, renderer-unification
  and update-model analysis), `bob_bead_task_mirror__grk.md` (fail-closed discipline,
  decision-record conflicts, minimal-lane counterpoint),
  `bob_bead_task_mirror__gem.md` (22-gap audit, latent image-lane bugs, 4-repo phase
  design; its §6.1 architecture diagram reflects the pre-10:19 gate policy and was not
  carried over).
- Vault: `sase_bob.md#^fix-sase-bob` (including the 09:19 and 10:19 notes),
  `^fix-sase-bob-images`, `^better-bob`; `sase#^fix-main-deck-2`.
- Beads: `bob-cli-117.1` (+ phases, reviewer decision, landing status), `sase-21q`
  evidence via the component reports.
- Code: bob-cli `src/native/agents/requests.rs` (lead-verified at this checkout);
  sase-bob `fbc2003`, sase `e786a8d86d`, sase-core per component reports.
- Decisions: `decisions:task-block-anatomy`, `decisions:task-owned-sase-blocks`,
  `decisions:drawers-keep-their-names`, `decisions:task-deps-are-depends-on-links`,
  `decisions:task-reqs-are-met-with-their-task`,
  `decisions:requirements-carry-their-birth-minute`,
  `decisions:task-log-entries-are-stamped-at-write`,
  `decisions:task-lines-carry-birth-and-close-minutes`,
  `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`,
  `decisions:decision-rules-are-read-at-planning-time`; sase-side
  `decisions:rust-core-required` and `decisions:single-turn-agents` per component
  reports.
