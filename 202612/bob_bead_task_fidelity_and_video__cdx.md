# What a Bob bead must preserve

**Independent research · cdx · 2026-12-20 · `sase_bob#^fix-sase-bob`**

A worker should be able to understand the assignment and recover its evidence from the bead on a machine with an empty attachment cache and no vault. That is worth doing. A literal, continuously synchronized replica would make a poor work order. Closing a task adds logs and changes its state, a note can link into private material, and edits after launch could silently change what the worker agreed to do.

**Decision to make.** Adopt a complete, one-way snapshot of the work for each request generation. Give every piece of authored content a visible disposition. Include it, represent it safely, or explain what prevented delivery and hold the request if the missing content is needed. Keep the existing dispatch and return lifecycle. Treat the missing video and swapped image labels as the first acceptance tests.

## What happened to the video

I checked `sase_bob.md:60–65`, its linked predecessor `^fix-sase-bob-images`, the dependency `sase#^fix-research-swarm-launches` (now done), the actual bead, and the approved image epic. The failure predates any attempt to upload bytes.

| Evidence | Finding |
| --- | --- |
| Vault commit `2c7d2c4d9`, 08:03:35 EST | `sase#^fix-main-deck-2` already had its only note, a width-400 Obsidian embed of a local MP4. The movie was committed with it. |
| Audited `sase bead read sase-21q`, created 08:11:36 EST | The quoted title survived. Under Notes the description says `- ·`. The JSON issue had zero bead notes and no attachment. Vault commit `133cb4f15` shows the agent link alongside the same embed at 08:11:51. This rules out a video added after pickup. |
| `bob agents requests -t sase:fix-main-deck-2 -f json` | Schema 2 retains the entire embed as `snapshot.notes[0].text` and returns `images: []`. The task is now closed. This read alone cannot distinguish a scheduled pickup from a manual claim. |
| Real media, metadata only | 970,614 bytes, 6 seconds, H.264. The generic SASE classifier and `finish_wire` produced a `video/mp4` descriptor with no image dimensions. `probe_image` returned none. This was a read-only descriptor test. No upload or store write was attempted. |
| Real Bob output passed to the checked-out bridge's `TaskSnapshot.from_json` and `prepare_bead_projection` | Exactly `('- ·',)` and an empty manifest. The defect reproduces without a store, network, or visibility policy. |

Bob already **writes** this syntax. See `docs/attachments.md` and `src/native/capture_clip/files.rs:24–28,271–298`. But the agent reader in `src/native/agents/requests.rs:69–81,1989–2015,2259–2304` discovers only a separate list of image extensions. In sase-bob, `src/bob_sase/draft.py:164–183,405–454,517–570` fetches zero objects, strips all links and embeds, and substitutes a neutral dot for an empty note. The system can therefore declare an *empty* manifest complete. A retry of the same code cannot help.

Adding MP4 to the image extensions alone would trade silent loss for refusal. The bridge guesses image names and has a PNG fallback. SASE's `bead/attachments/task_import.py` requires a positive image probe and the host's Rust policy explicitly rejects non-images. Keep both image import paths strict.

## What else is lost

I used the installed `bob 0.10.0+103.g746677a` with temporary vaults and projected its real JSON through sase-bob `fbc2003`. For position tests I used two distinct PNG-signature byte fixtures and the guarded export. They test indexing and text association only. No storage or image-decoding success is implied.

| Input | Observed result | Consequence |
| --- | --- | --- |
| `Video ![[clip.mp4\|400]] then shot ![[a.png]]` | `Video image-1.png then shot image-1.png` | A screenshot falsely appears to be the movie too. |
| `A ![first](a.png) B ![[b.png]]`, after an earlier reference to A | `A image-2.png B image-1.png` | Two valid images are attached to the wrong explanations. |
| Image on title, requirement, or drawer checklist | The image has a position and can enter the manifest. The title and requirement lose the label. The checklist text is absent from Bob's notes array. | A worker cannot tell what the file proves. |
| 170-character title, 14 pending requirements, first requirement over 240 characters | The quoted title stops at 160, the first requirement at 240, and only 12 requirements appear. | A required condition can vanish altogether. The title limit affects the body too. |
| Nested requirement `1.1` with a birth minute and a note under it | Bob reports path, depth, state and minute. The bridge drops the minute during parsing, flattens requirements, and files the note separately. | A specific qualification looks like global advice. |
| Dropped requirement with a child and evidence | Bob marks the child excluded, yet a note and its image beneath the dropped parent are still discovered. The bridge omits the parent. | Retired instructions can look active and their media can reach publication policy. |
| Named drawer, indented continuation, fenced example, repeated spaces | Drawer label, continuation and example missing from the snapshot. Spaces collapse later. Nested task and recipe media correctly stay out. | Reproduction steps and code lose context. Preserve literal examples without scanning their contents for attachments. |
| Link-only requirement or note, `[[file/evidence.pdf]]`, extensionless `[[file/clip-…]]`, audio, PDF page, ICO, remote URL | The requirement can disappear. A note can become a dot. None of these generated an image entry. | A Bob-created file reference can be the entire assignment. Ordinary links also need meaningful treatment. |
| Replace image bytes without touching Markdown and export again | Same task digest accepted, different object SHA-256 returned. | The task guard covers the text. Asset identity needs its own check across calls and retries. |

**Why the labels swap.** Bob's `image_embeds` appends wiki matches first, then Markdown matches. It masks inline code and counts recognized images. Python's `_image_embeds` counts local-looking embeds of different kinds in textual order, then `_labels_for_note_text` mixes these ordinals with a basename fallback. Neither changing the extension list nor sorting one side alone establishes correspondence. Make Bob identify each occurrence once. Remove target matching in the new renderer.

**How often the formats occur.** In a read-only Dataview sample of `sase.md`, `sase_bob.md` and `bob.md`, I counted direct child rows of `#task` items containing Bob's conventional video, file or image path forms, in that priority order. There were 3 video, 2 file and 19 image rows. The sample includes both open and closed tasks and cannot establish a dispatch failure rate. At vault revision `07febfd20`, all 75 tracked files under `vid/` were MP4s (maximum 6,818,310 bytes), all 341 under `img/` were PNG or JPG (maximum 3,062,485), and all 11 under `file/` were Markdown clips. The 16 MiB guard covers every measured image and movie. The clips explain why a design limited to exclamation-mark embeds still misses real Bob content.

Code landmarks for the table are Bob's `src/native/agents/requests.rs:952–1035,1803–1891,2108–2197`, `src/native/task_anatomy.rs:53–119` and `src/native/capture_clip/files.rs:542–629`, plus sase-bob's `models.py:210–285` and `draft.py:99–107,195–223,333–545,689–711`. Existing `tests/test_draft.py` explicitly tests caps and stripping. Some changes intentionally revise those contracts.

## Requirements I would change

1. **Define “full” by the assignment at handoff.** Preserve the complete semantic title, all active requirements and their tree, ordered notes with duplicates, stamps and signers, drawers, checklists, owned continuations and literal examples. Include task type, user tags, timing constraints, and useful status as snapshot context when safe. Keep a short list title. Remove the 12/240 caps from the body. If the body exceeds a measured transport limit, include a clearly advertised, verified private text companion or hold. Never truncate silently.
2. **Keep context separate from scope.** Give inactive requirements a clearly marked historical section or a count and reason. Their descendants inherit inactivity. Do not automatically publish files belonging only to an inactive branch. Represent authored dependencies and relations as non-actionable context, with safe labels or opaque references when available. Preserve their direction. Never convert them to SASE scheduling or automatically open their targets. This very task's two authored link rows, including the prior image decision, are missing from its current snapshot.
3. **Bound the copy.** Exclude nested task bodies, generated backlinks, operational logs, mailbox wires, refusal rows, other notes and origin-journal paths. Keep eligibility, lane changes, review, handoff, and closure with their current owners. Keep the exact SASE recipe and digest on their existing separate control path. Never compile ordinary task content. After handoff, edits belong to the next explicit generation. A live two-way mirror would import SASE's own pickup and return writes, complicate recovery and obscure what a previous run saw.
4. **Keep a private attachment useful on a public bead.** The linked predecessor wanted public evidence. Preserve its authorized host image behavior. For new video, audio, document and clip classes, start private and offer eligible widening to the owner. This is a deliberate change from applying an image permission to everything. A recording can expose other windows, notifications and speech. A private descriptor is still visible to bead readers, so even its name must be generated.
5. **Make omissions legible.** Distinguish a redacted link, an unsupported file, an excluded subtree and a missing required object. An ordinary link can be represented by a safe reference marker. If a necessary link or code sample would otherwise become meaningless, retain it through an authorized private companion with a safe retrieval instruction, or hold for review. Never introduce raw URLs, aliases, note names or source paths into public descriptions, logs, gates or errors. Preserve the original ordering and verbatim safe text around substitutions. A worker must know where to find anything required.

These boundaries follow `decisions:task-block-anatomy` as amended by `decisions:task-owned-sase-blocks`, `decisions:task-reqs-are-met-with-their-task`, `decisions:drawers-keep-their-names`, `decisions:task-deps-are-depends-on-links` and `decisions:capture-edits-sase-blocks`. The exposure checks in `scan.py` and `claim.py` and the leak check in `harvest.py::_privacy_leak` also matter. Simply stopping link removal would put destinations into bead history and trip the harvest check. Quoted text still shares the bead's audience.

## A practical implementation

### 1. Bob owns the ordered content and all file reads

Build one task-scoped projection from the existing Rust task scan, requirement forest and anatomy. Preserve source order using local row IDs, parent IDs, roles, effective requirement states and ordered text/reference/attachment segments. Include the semantic title as a row. Associate continuations and ordinary code fences with their owning row, with explicit boundaries at another task, a managed section or a direct recipe. Keep code inert. Use stable row-relative occurrence IDs, never whole-note line numbers as durable keys. Preserve structural relationships before redacting.

For example, the worked case needs only these logical records. The following JSON illustrates the proposed contract.

```json
{
  "rows": [
    {"id": 1, "role": "title", "parts": [{"text": "Fix main deck flicker!"}]},
    {"id": 2, "parent": 1, "role": "note", "parts": [{"attachment": 1}]}
  ],
  "attachments": [{"index": 1, "kind": "video", "occurrences": [{"row": 2, "part": 1}]}]
}
```

Recognize both wiki and local Markdown forms, size suffixes, escaped spaces, aliases and fragments. Use the shared Bob catalog for MP4, MOV, WebM and MKV and the current image set. Account explicitly for ICO in capture versus APNG in agent reads. Recognize Bob-generated `[[file/…]]` and `[[file/clip-…]]` as separate candidates even without `!`. For clips resolve the omitted `.md` only inside the dedicated namespace. Offer guarded, private retrieval of the clip itself without following any links inside it. Limit ordinary files to permitted classes and validated destinations. Identify PDF and audio embeds explicitly. Keep unsupported local evidence visible as a hold. Ordinary note transclusions and remote links never cause automatic export or network access. [Obsidian's embed syntax](https://obsidian.md/help/embeds) covers page fragments and note transclusions too, and its [supported formats](https://obsidian.md/help/file-formats) extend beyond Bob's narrower vault catalog.

I would ship a versioned `agents requests` contract with mandatory coverage for new generations. A v3 reader can support v1/v2 for legacy reads and recovery. Roll out readers first. A purely additive array in v2 lets a stale writer proceed with an empty mirror. The current `bob_client.CONTRACTS` entry accepts only versions 1 and 2. Its existing schema check will stop a stale bridge on v3. Keep `snapshot.images` and `-i/--image-index` image-only with their original indexing semantics while old callers migrate. Derive compatibility views from the same scan. Avoid hashing files, inlining bytes or expanding every code block during bulk polling. A targeted read can supply the full row set.

Add a guarded sibling such as `bob agents requests -t LOCATOR -f json -a N -e DIGEST` (`-a/--attachment-index`, mutually exclusive with `-i`). Return one indexed object with owning request, positions, size, SHA-256 and bounded bytes. Share `requests_cli.rs::execute`'s writer pin and `request_image_for_task`'s pre/post checks. Require task ownership, safe raw and decoded relative targets, unique resolution, canonical containment, permitted directories, a regular file and stable file metadata. Never accept a caller-supplied filesystem path. Assert the returned identity and occurrence map match the original targeted request, including after a basename becomes ambiguous.

Keep the existing 16 MiB per-object limit initially. Use one bounded response at a time, stage to the local content-addressed cache, and discard decoded and base64 copies. The current client captures subprocess stdout and `load_task_images` builds a tuple of all payloads. Add an aggregate resource budget. Beyond 16 MiB, explicitly hold and add a bounded streaming mode when needed. Bob capture allows files below 95 MiB. SASE defaults are 25 MiB for public and automatic fetching, 50 MiB for Git placement and an optional private large tier. These limits serve different purposes. Raising the JSON cap to 95 MiB would create large transient copies. See `docs/attachments.md` and SASE's `docs/reference/work-units/bead-attachments.md`.

### 2. SASE validates and places bytes

Keep the existing note and event format. At SASE `e786a8d86d` and its pinned sase-core `a36a962895`, `note_attachment/manifest.rs` makes image dimensions optional, validates the token set, and records visibility per descriptor. `note_attachment/public_objects.rs` already maps all four video MIME types. `bead/mutation/create.rs` accepts initial attachments with an initial note. No new bead type, video-specific database or playback UI is required.

Provide a supported private task-attachment prepare/upload/confirm adapter in SASE, sharing staging, verification, scanning, destination-specific stores, placement, and remote confirmation with `src/sase/bead/attachments/task_import.py`. Keep the existing image entrypoints strict. Use the existing generic audience decision with a private-only guard for new classes. Preserve sensitive-source and prior publication restrictions, including when identical bytes occur at multiple paths. Share deterministic type and policy checks in Rust per SASE `decisions:rust-core-required`. Only ratchet the SASE core pin if a new binding is needed.

Validate media by content, with a bounded local stream probe for video. The generic Rust magic branch maps nearly any `ftyp` header to MP4. A synthetic AVIF brand tested as `video/mp4` and SVG text as `text/plain` with an empty filename. Do not route a failed image through the video importer. Require an allowed container and a genuine video stream, distinguish audio-only media and attached cover art, and fail safely for unreadable or unsupported data. A constrained, offline [ffprobe](https://ffmpeg.org/ffprobe.html) invocation can select `V:0` and return only stream and container fields. Bound its time and output and restrict input to the staged object. A scanner skipping binary content supplies no approval to publish the recording.

### 3. Extend the bridge after the image epic

The image precedent is the closed bead `sase-20v`. The separate defect in `bob-cli-117.1` is that a marked agent calling the trusted host importer was refused even for real images. The video case never got that far. At review time `bob-cli-117.1.1` was closed and the SASE agent-private entrypoint was present. `bob-cli-117.1.2` and the epic were in progress. My bridge checkout still used `host_uploader_for` in shared preparation. **The approved decision on the epic and phase is `claim_image_publish = gate`.** Read it alongside `plan:202612/claim_private_image_mirror.md`. The reviewer selection supersedes the private-only default for offering publication. It does not authorize an agent to upload publicly.

Start the Bob fixtures and guarded reader independently. Wait for the epic to land before changing shared SASE import internals or sase-bob's `sase_api.py`, `store.py`, `draft.py`, `claim.py` or gate integration. Rebase onto the actual landed adapter and tests. Extend its separation of **bead-store visibility** from **each attachment's audience**. The current `PreparedMirror.visibility` alone cannot express a mixed set.

| Source and destination | Existing images | Proposed new evidence |
| --- | --- | --- |
| Private bead store | Private | Private |
| Verified public bead store in `public_ok`, scheduled host dispatch or redo | Preserve authorized host image policy and refusals | Private initially. Offer a separate eligible publication choice for videos. |
| Eligible public store, running agent claim including skill or enforced `#bob` | Private, then the epic's publication offer | Private. Reuse the same owner-approved mechanism for eligible videos. |
| Unknown store, forbidden route, or protected source routed publicly | Hold or refuse before uploading | Same |

Do not widen enrollment implicitly for clips, documents or recordings. Bind the approval to the exact bead, name and digest after attachment. Re-check identity and eligibility at execution, and keep a decline private. The existing publish command resolves by name, so a stale approval needs a digest check before widening. SASE's `cli_attachment_publish.py` already restricts publication to a human or approved gate command and edits visibility by note event. Do not simulate host authority, create a second gate for the same object, or treat a post-bind approval as a failed mirror on replay.

### 4. One renderer for each recoverable generation

Route `draft.py::_prepare_dispatch_draft`, `claim.py::_prepare_claim_mirror`, and `reactions.py` redo through the same projection. Keep distinct authorization and feedback. Check the enforced macro path as well. `prompt.py::snapshot_text` is a separate local prompt surface that can print vault paths. It is unsuitable as the bead renderer.

1. Resolve the anchored task and destination, check exposure and existing `external_ref`. Fetch and validate the complete authorized set. Process each occurrence in source order. Deduplicate bytes by SHA-256 after all source policies pass. Use the strictest audience for duplicates or hold on conflict. Assign stable per-kind names such as `video-1.mp4` and `image-1.png`. Preserve every occurrence, including title and requirement placements.
2. Render the content as literal data inside a dynamically long fence, preserving indentation. Keep return instructions and approved recipe handling outside that text. Only the generated initial note contains functional `@attachment:NAME` references, one per object. The example should read **Fix main deck flicker!** with a note **video-1.mp4**. Its initial note must include `@attachment:video-1.mp4`. Give workers the lookup `sase bead attachment path <id> video-1.mp4`. No vault access is needed to retrieve it.
3. Freeze a versioned fingerprint over the ordered safe content, placement map, and ordered descriptors including MIME, size, hash and initial audience. Persist only the proof and version in the private ledger before upload. `request_digest` hashes a request ID and the Bob block digest covers Markdown. Neither identifies the bytes. Revalidate task, route, store and asset versions before uploading, then before create/bind. On drift hold the generation. Use a cheap version check followed by a guarded rehash when uncertain. A final check limits races but cannot make remote publication and a vault edit one atomic operation.
4. Prepare everything before network writes, confirm every object remotely outside the bead lock, and recheck identity inside it. Create one open bead with the generated note and manifest, publish it, then bind or launch. On temporary failure reuse the reservation and confirmed bytes. On a missing or invalid object, stale content, incompatible client or policy refusal, name the safe role/index and give a recovery action. No partial bead or launch. A failed multi-object upload can leave earlier remote objects, so never promise rollback of public bytes.
5. Recover against the original generation. `sase_api.py::draft_manifest_matches` currently compares names, hashes, sizes, visibility and initial note, while `_stored_attachments` folds all notes together. Check the generated note's own manifest, MIME, quoted body and stable recipe/lineage too. Keep later worker notes separate. Validate any approved audience transition by recorded evidence. Preserve historical readers and use a fresh generation for redo. Never silently rewrite a claimed bead to match today's task.

## Alternatives and delivery checks

| Approach | Trade-off |
| --- | --- |
| Append the recording manually after claim | Useful as an explicitly authorized historical repair. It leaves the first worker without its evidence and repeats on every future task. |
| Add a parallel video-only API and parse links again in Python | Small initial diff, but duplicates security checks and leaves mixed ordering, clips and missing text unresolved. |
| Attach the entire raw task or tell the worker to query Bob | Easy to implement. Raw text mixes private and operational data with work. A later vault query requires access and returns a different point in time. |
| Ordered task snapshot plus verified attachments | Requires coordinated versions and additional reads on the writer. Gives a testable completeness guarantee and reuses storage and delivery. |

Priority order and exit criteria follow.

- **First, lock down the failure.** Put synthetic fixtures in Bob's `src/native/agents/requests_tests.rs` and CLI tests, bridge `tests/test_draft.py`, and SASE `tests/test_bead/test_task_image_import.py`. Use a small valid video, the two ordering cases above, title/requirement/checklist positions, repeated embeds and identical bytes under different names. Keep the real recording out of test repositories. Cover unsafe paths, encoded traversal, symlink escape, hidden files, ambiguous basenames, source replacement, invalid container, wrong class, limits and unavailable capabilities.
- **Ship the handoff end to end.** Add SASE's private import capability, then a bridge reader that understands the new version, then Bob's producer on its normal release train. Mark a breaking schema change with `!` per `decisions:bob-cli-releases-ride-a-daily-train`. Test older clients refusing unsupported contracts, upgrade guidance in doctor, and recovery of existing generations. Require the full contract for new mirror claims once enabled. No compatibility fallback that treats unknown content as empty.
- **Prove readers can use it.** Extend `tests/e2e/real_sase_privacy.py::run_mirror_acceptance_proofs` and real claim/redo worlds. Use a real agent marker and real isolated remotes, then an empty-cache reader. Compare `sase bead read`, attachment list and path bytes with the source hash. Exercise public/private combinations, gate approval and decline, duplicate replay, a failure on object two, crash after bead creation, changed route and changed bytes. Assert zero private bytes, names, URLs and sentinel strings in public surfaces. Include direct, plan and research delivery.
- **Finish the parity work.** Require the full 14-line example, long title and text, drawer ownership, inactive subtrees, duplicate notes, checklist state, links, clip, PDF, audio and literal code samples. Test that task examples never execute and that a `sase` recipe cannot leak into the quoted content. Add a read-only comparison reporting counts and safe omission reasons. For `sase-21q`, show the missing object there. Any historical addition should be an explicit, idempotent repair with separate visibility review. The source task is closed and today's file is not automatically proof of every historical version.

## Recommended solution

**Build a complete snapshot per generation, with Bob owning the content and SASE owning verified attachment delivery.** Start with the actual MP4 and both label-order regressions. Merge the bridge changes on top of `bob-cli-117.1`, keep its image publication rules, and attach new recordings privately before offering eligible publication. Carry the same ordered representation through long requirements, drawers, checklists and Bob-created file links. Call the task complete when a fresh reader can reconstruct the assignment and retrieve every promised byte, and when missing essential evidence stops handoff with an actionable reason.
