# Bob beads should mirror task evidence, not the whole task block

Question: how should `^fix-sase-bob` make a `bob` bead a faithful stand-in for its Obsidian task, and is "a full mirror of every field on the task" the right job?

Short answer: the failure that created this task is real, and attaching the video is the right fix. A byte-for-byte mirror of the task block is not. The bridge already copies the authored spec (title, open requirements, notes, images, and the opaque SASE recipe) and deliberately drops vault-private links and generated history. The hole is local video embeds. They are notes, they are not images, and the cleaner turns a video-only note into the placeholder `·` while still creating the bead.

## What the task asks

`~/bob/sase_bob.md`, task `^fix-sase-bob` (Next, type FIX, created 2026-12-20):

- Make sase-bob integration so `bob` beads are full mirrors of the Obsidian task.
- `sase-21q` is the example: the video should have been a bead attachment.
- Look for other parity gaps and fix those too.
- Do not conflict with epic `bob-cli-117.1`.
- It depends on `sase__fix-research-swarm-launches`. That task is already closed (`^fix-research-swarm-launches`, completed 2026-12-20). This work is not blocked on it.

The sibling that just closed, `^fix-sase-bob-images`, required task images to be attachments and to be public when the bead repo is public. The in-progress epic `bob-cli-117.1` (`plan:202612/claim_private_image_mirror.md`) is a different bug: `sase bob claim` refuses image tasks with `image_refused` because claim reuses the host-only image importer from an agent process. Its reviewer decision is `claim_image_publish = gate`: claim attaches images as private, and a human may later run `sase bead attachment publish`. Dispatch and redo stay on the host importer.

Those are two pipelines. `sase-21q` was created as a dispatch bead (`CREATION REASON: Bob #agent request`), not a claim.

## What `sase-21q` actually lost

Vault task `sase#^fix-main-deck-2`, now closed:

```text
- [x] #task Fix main deck flicker! [[agents/2026/sase-21q|🤖 sase-21q]]
  - ![[vid/20261220_080231.mp4|400]]
  - 🛠️ **WORK LOG**
    - *2026-12-20 08:11* — 🤖 sase-21q picked up
```

The file `vid/20261220_080231.mp4` exists and is 970,614 bytes.

A live read, `bob agents requests -t 'sase#^fix-main-deck-2' -f json`, returns:

- `snapshot.title`: `Fix main deck flicker!`
- `snapshot.images`: `[]`
- `snapshot.notes`: one note whose text is still `![[vid/20261220_080231.mp4|400]]`
- no `videos` key

`sase-21q`'s stored description quotes that task as:

```text
Fix main deck flicker!

Notes:
- ·
```

That dot is not a mystery character. In sase-bob, `NEUTRAL_NOTE = "·"` is the row kept when `clean_line` strips every wikilink and the note would otherwise disappear (`src/bob_sase/draft.py`). Tests require this for a note that is only `[[Only A Link]]`. A video embed matches the same strip pattern (`!?\[\[[^\]]*\]\]`) and is not in the image-embed replacer, so a video-only note becomes `·` and the bead is still created.

The work-log row never had a chance to appear. Bob classifies it as a log entry, and the request snapshot only copies note bullets (`docs/agents.md`).

## How a bead is built today

Bob reports facts. sase-bob decides what a worker may see. Neither side copies the task block.

| Task anatomy role | In `bob agents requests` | In the `bob` bead |
| --- | --- | --- |
| Title, tags and agent links stripped | `snapshot.title` | Quoted title, capped at 160 characters |
| Requirements | `snapshot.reqs` | At most 12 **open** lines, 240 characters, links stripped. Met, dropped, and carried reqs are dropped on purpose |
| Note bullets | `snapshot.notes` (raw text, stamp, depth) | Same notes after link stripping. Image embeds become `image-N.<ext>` |
| Local image embeds on the title, notes, reqs, and checklist rows | `snapshot.images` plus `--image-index` (16 MiB, writer pin, digest check) | Distinct bytes uploaded, then `@attachment:image-N.<ext>` on the initial note |
| Direct `sase` fence | `sase_block` opaque text and `sha256:` revision. Excluded from the snapshot | Bead fields `sase_block` and `sase_block_digest`. Not quoted in the description |
| Checklist rows | Image bytes only | Checklist prose is dropped |
| Subtasks, wires, managed link lines, logs | Not in the snapshot. `flags.gmail` records a mail wire. `blocked_reason` records why a blocked row is held | Documented exclusion: mail and sibling or child tasks never cross (`docs/dispatch.md`) |

Image discovery is extension-gated in `src/native/agents/requests.rs`: `apng`, `avif`, `bmp`, `gif`, `heic`, `jpeg`, `jpg`, `png`, `svg`, `tif`, `tiff`, `webp`. `mp4` is not on that list.

Dispatch then calls `prepare_dispatch_mirror` → `load_task_images` → `prepare_task_image_import`. That importer probes pixel dimensions and refuses a stream that is not an image (`src/sase/bead/attachments/task_import.py`). Its filename helper also defaults an unrecognized magic header to `image/png` (`_image_mime` in `draft.py`). Putting an mp4 through that path would both fail the probe and, if the probe were skipped, lie about the type.

General bead attachments are already a wider pipe. `sase bead attach` and note `@path` accept non-images. The wire's `image: {width, height}` field is optional and is set only when a probe succeeds (`finish_wire`). Public objects already accept non-image types such as `application/octet-stream`. Audience stays in the Rust core (`attachment_audience_decision`), which matches sase `decisions:rust-core-required`. Default caps are 50 MiB on the git tier and 25 MiB for anything public.

So the missing piece is not "bead attachments cannot hold video." It is "the task mirror only knows how to export and import images, and it treats every other embed as a link to delete."

## Vault evidence for how wide the hole is

Wikilink embeds under `~/bob`, by extension: 353 png, 83 mp4, 33 mp3, 1 jpg. No pdf embeds.

All 75 files in `~/bob/vid/` are under both caps. The largest is 6,818,310 bytes (`20261218_201959.mp4`). None exceed 16 MiB or 25 MiB.

The mp4 embeds sit on the notes agents are actually launched from: `sase.md`, `bob.md`, `dev.md`, and the done copies of those projects. The mp3 embeds sit on reference and blog notes (listen editions), not on `#agent` task lines. Audio is the same stripping bug and a different product surface.

## Critique of the task as a plan

The problem is worth doing. `sase-21q` was "fix this flicker" with the only evidence replaced by a middle dot. An agent that cannot see the recording will guess. Attaching the bytes, under the same privacy rules as screenshots, is the existing design completed rather than a new product.

The spec around that problem is too wide, and taken literally it is a bad design.

**"Full mirror" fights decisions that are already accepted.**

- `decisions:task-block-anatomy` splits the block into a closed role set so that logs and managed lines are not notes. Copying every role back into the bead undoes that split.
- `decisions:task-owned-sase-blocks` says the fence stays out of quoted snapshots and is reported as opaque `sase_block`. The bead already stores that pair of fields. Quoting the recipe again in the description is the alternative the decision rejected: task prose and the launch recipe must not become one executable blob.
- `decisions:task-deps-are-depends-on-links` makes the Depends-On line vault wikilinks. The bridge strips wikilinks so note names and mail links never enter a bead that may be public. A "perfect" mirror would publish the vault graph.
- `decisions:task-log-entries-are-stamped-at-write` makes logs append-only history. The pickup line on `sase-21q` was written by the bridge itself. Mirroring logs copies operational chatter, often after the bead exists, into the spec the worker is told to trust.

**"Fix every other parity gap too" has no edge.** The same project already holds `^better-bob`, which asks for live updates when the Obsidian task changes, new tags, question tasks, and ref-task conversion. Folding that into this fix makes an unbounded epic and collides with `bob-cli-117.1`, which is in progress on the claim image path (`bob-cli-117.1.2` is `in_progress`; phase 1, the agent-private image import, is already on the sase tree as `prepare_agent_task_image_import`).

**Fail-open is the actual defect, not just a missing file.** An image that cannot be exported holds the request (`image_capability`, `image_refused`, `unpublished_bytes`) and does not claim a text-only bead. A video is silently destroyed and the bead is created. That is worse than a refusal: the worker thinks it has the notes.

**Do not reuse the image importer.** It requires `image_probed`, positive dimensions, and a public path that assumes an image. `bob-cli-117.1` is mid-edit on that importer's claim wrapper (`draft.py` `prepare_task_mirror`, `store.py`, `claim.py`). Extending it to video both breaks the image contract and merges into a moving diff. The epic's own plan says dispatch stays on the host policy and that bob-cli is untouched. This task is the one that has to touch bob-cli.

**Public-by-default for every video is not justified by the image rule.** The closed image task said screenshots must be public when the bead repo is public, otherwise other people cannot see the bug. Dispatch already implements that for images: visibility follows the bead store, and a public store also needs `bob_sase.public_ok`. Claim, once `bob-cli-117.1` lands, always attaches private and offers a human publish gate, because an agent must not widen. The flicker bead is a dispatch bead on the public sase store, so the same rule publishes the recording. A second rule that says "videos are always public" or "videos are always private" would fork policy for one extension.

## Requirement adjustments

These replace the open-ended wording. They are changes to the task, not the task as written.

1. **Mirror authored local video embeds. Do not mirror the block.** In scope: `![[….mp4|width]]`, `![[….m4v]]`, `![[….mov]]`, `![[….webm]]`, and the matching markdown-image forms, on the title line and on owned note, requirement, and checklist rows. Same extension set sase already previews. Out of scope: logs, managed link lines, subtasks, wires, drawer titles, the SASE fence body, tags used only to dispatch (`#agent`, `#agent_plan`, `#agent_research`), mail links, and vault paths.
2. **Fail closed.** A task whose snapshot still contains a video embed must not be drafted or claimed until every distinct video is confirmed in the attachment store. The note text becomes `video-N.<ext>`, never `·`. A note that is only a wikilink to another note stays `·`. That placeholder is the privacy behavior and should keep its tests.
3. **Same audience as images, per pipeline.** Dispatch and redo keep the host importer's rule: bead-store visibility, with `public_ok` required before a public upload. Claim, after `bob-cli-117.1`, attaches video as private and may remind a human to publish. Do not add a video-specific public override. The `sase-21q` case still gets a public attachment, because that is what dispatch does for a public store in `public_ok`.
4. **Do not live-sync later edits.** Create time and redo time only. Ongoing "the Obsidian task changed, update the bead" stays on `^better-bob`.
5. **Do not repair closed beads.** `sase-21q` is evidence. Rewriting it is a separate, explicit backfill.
6. **Keep the 12-open-requirement cap, and say when it binds.** If more than 12 open requirements exist, append one line such as `+ N more open requirements omitted`. Silent truncation is a real parity bug and a one-line fix. Do not lift the cap in this task.
7. **Leave checklist prose, nested checklists, and mp3 for later.** Checklist text is dropped today, and images on checklist rows are already collected. No `#agent` example in this investigation depends on checklist prose. mp3 embeds are the same strip bug but live on reference notes. Widening the media lane later is cheap once video has a type tag. A general "attach any file the note embeds" importer is how a private vault path or a secret-bearing file becomes a public blob. Do not build that here.
8. **Caps stay where they are.** Export cap 16 MiB, matching images. Public cap remains `bead.attachments.public_max_bytes` (default 25 MiB). Over-cap refuses the draft. Every current vault video fits. Do not raise either cap on speculation.
9. **Additive contract only.** Optional `snapshot.videos` on requests schema 2. Old consumers ignore unknown keys; `TaskSnapshot.from_json` already does. A missing key means "this bob does not report videos," not "there are no videos." Detection from the raw note text (`![[…mp4]]` and the other three suffixes) is what makes an old bob fail closed with `media_capability` instead of drafting `·`. Do not bump a breaking schema version, do not mark a `!` break, and do not edit `Cargo.toml` or `CHANGELOG.md` (`decisions:bob-cli-releases-ride-a-daily-train`).

## Recommended solution

Add a video lane beside the image lane. Do not generalize the image lane.

### Bob (`bob agents requests`)

In `src/native/agents/requests.rs`:

- Collect local video embeds with the same owner scan as images (title, note, requirement, checklist) and the same path checks (no remote, no `data:`, no absolute or hidden or traversing path, unique basename, regular file inside the vault).
- Report them as `snapshot.videos`: vault-relative paths, byte-free, parallel to `snapshot.images`.
- Add `--video-index N` with the same guards as `--image-index`: targeted task, JSON, `--expect` digest, dispatch writer, 16 MiB, re-check the digest and file identity after the read. Return a sibling object `video` with `index`, `positions`, `size`, `sha256`, and base64. Do not accept a caller-supplied path.
- Leave `--image-index` and `IMAGE_EXTENSIONS` behavior unchanged so `bob-cli-117.1` can keep its "no bob-cli changes" claim.

This part can start now. The epic does not edit bob-cli.

### Sase (new importer, not `prepare_task_image_import`)

Add `prepare_task_media_import` next to the image importer.

- Classify with the existing `classify_attachment` binding. Do not require `image_probed` or pixel dimensions. `finish_wire` already omits `image` when the probe fails.
- Audience comes from `attachment_audience_decision` in sase-core. Python only checks that the prepared visibility matches the requested one and that a public video never lands in the private store or the reverse. No new Rust rule table unless a binding refuses `video/mp4` public relpaths. Public non-image objects already exist, so expect no core change. If a binding does refuse, stop and extend sase-core rather than forging an image descriptor.
- Host caller, destination `public` or `private`, matches today's dispatch image rule. Agent caller is private-only, matching `prepare_agent_task_image_import`, and refuses any other destination. Do not edit the image functions. Phase 1 of `bob-cli-117.1` already landed there.

### sase-bob (after `bob-cli-117.1` closes)

`bob-cli-117.1.2` is editing `prepare_task_mirror`, the uploader split, and claim. Landing this in those functions now is a merge conflict with the work the task says not to collide with. Sequence the bridge change after that epic closes. Bob export and the sase importer do not need to wait.

Then, in the projection (`prepare_bead_projection` and a sibling of `load_task_images`):

- If raw note, title, or requirement text still contains a video embed and this bob does not list `--video-index`, hold `media_capability` with a hint to update bob-cli. Do not draft.
- Export each `snapshot.videos` entry, name distinct bytes `video-N.<ext>` from the classified mime, and replace the embed with that label. Repeated bytes share one name, as images do.
- Strip the vault path and the `|400` alias. Never write the path or the bytes into the description, the manifest's human text, the ledger, or logs.
- Initial note lists image and video attachments together. Wording can stay "Media mirrored from the Bob task." followed by `@attachment:` lines. Confirm every digest remotely before create, same as images. An incomplete set does not claim.
- Dispatch uses the host media importer and store visibility. Claim uses the agent importer and private visibility, and it must register `media_capability` / `media_refused` in the claim error filter so they are not rewritten to `image_refused` (that rewrite is why `bob-cli-117.1` has to list reasons explicitly).
- Redo uses the same projection. A redo of a video task that drops the video is the same bug.

`prepare_task_image_import` and `HostUploader`'s image path stay the image path.

### What I would not do

- One `snapshot.files` of every embed, uploaded through the image importer.
- Copying the task block, logs included, into the description.
- Putting the vault path, or base64, in the prompt because "the attachment pipeline is image-only."
- Holding video private on dispatch while images on the same public bead are public. The recording is the bug report.
- Starting the sase-bob edit while `bob-cli-117.1.2` owns `draft.py` / `claim.py` / `store.py`.
- Backfilling `sase-21q` or other closed beads inside this fix.

### How to know it works

- A fixture note whose only child is `![[vid/clip.mp4|400]]` drafts one bead whose quoted note is `- video-1.mp4`, whose initial note contains `@attachment:video-1.mp4`, and whose attachment bytes match the file. The description contains no `vid/` and no `·`.
- The same fixture on a bob without `--video-index` holds `media_capability` and creates no bead.
- A note that is only `[[Secret Note]]` is still `- ·`, and `Secret Note` does not appear.
- An mp4 sent through `prepare_task_image_import` is still refused. The new importer accepts it without an `image` dimension block.
- Dispatch to a public store in `public_ok` confirms the object on the public attachments remote. Claim confirms it on the private remote and does not call the host image uploader.
- A second copy of the same bytes becomes one attachment and two labels.
- Over 16 MiB refuses with no partial bead. This is a synthetic file. No current vault video is that big.
- Image tasks, including the claim case `bob-cli-117.1` fixes, keep today's labels and visibility.

## Recommendation

Implement `^fix-sase-bob` as "local task videos are attachments, or the bead is not created." Keep the rest of the current projection. Treat `bob-cli-117.1` as the owner of claim-image privacy, and stack video claim on top of it after it lands. The unbounded "mirror everything" reading should be rejected. It would republish vault links and generated logs, and it would fight `decisions:task-block-anatomy` and `decisions:task-owned-sase-blocks`.
