# Research: Full Obsidian-to-SASE Task Mirroring (`^fix-sase-bob`)

**Target task:** `~/bob/sase_bob.md#^fix-sase-bob`  
**Related tasks & beads:** `^fix-sase-bob-images` (`sase-20v`), `^fix-issue-bob-claim` (`bob-cli-117`, epic `bob-cli-117.1`), `^better-bob`, example defect `sase-21q`  
**Repositories audited:** `bob-cli`, `sase-bob`, `sase`, `sase-core`  
**Date:** 2026-12-20

---

## 1. Executive Summary & Verdict

**Verdict: Strongly endorse the goal, refine the literal framing, and sequence around `bob-cli-117.1`.**

Making `bob` beads faithfully carry an Obsidian task's authored context — videos, clipboard clips, PDFs, drawers, requirement hierarchies, requirement-attached notes, checklists, code fences, safe URLs, and cross-task links — is **unquestionably the right direction**. The `sase-21q` defect is not a one-off missing file extension; it exposes a systemic two-layer flaw where `bob-cli` ignores non-image embeds and `sase-bob` silently wipes unknown links/embeds into `- ·`. Across 2,548 live and archived tech tasks in Bryan's vault (`sase`, `sase_bob`, `bob`, `dev`), **74 embedded `.mp4` videos, 121 tasks with external URLs, 806 tasks with managed link lines, 62 drawer headers, 24 tasks with notes attached to requirements, and 10 `file/clip-*.md` clipboard snippets** suffer silent data loss or structural distortion under the current mirror.

**However, a literal "raw full mirror" is the wrong contract.** Taken literally, mirroring every byte of an Obsidian task collides with five real invariants:

1. **Public-store privacy:** Public `bob` beads publish to public GitHub (`pages/<id>/README.md` and `<project>--attachments`); raw vault paths, `private_sources` targets, Gmail wires (`[[mail/...]]`), and personal GTD churn (managed logs, decay rolls, `[fresh::]`/`[keeps::]`) must never cross.
2. **Creation-time parity vs. continuous live sync:** Keeping already-running beads synchronized with later Obsidian edits is a separate lifecycle architecture already tracked under `^better-bob`. Conflating it into `^fix-sase-bob` (`[type:: FIX]`) bloats scope and collides with `intent_digest` drift holds and `decisions:single-turn-agents`.
3. **Silent evaporation vs. fail-closed honesty:** Even if `.mp4` is patched today, any future `.pdf`, `.m4a`, `.csv`, `.svg`, or `![[note]]` will silently turn into `- ·` unless the pipeline classifies every authored embed/clip and **refuses fail-closed** when it cannot mirror one safely.
4. **Hidden bugs in the *existing* image pipeline:** Code inspection uncovered live defects even for images — `sase-core`'s `classify_magic` misclassifies ISOBMFF `heic`/`heif`/`avif` images (and `m4a` audio) as `video/mp4`; `.svg` is listed by `bob-cli` as an image yet rejected by `sase`'s Pillow probe; and `sase-bob` strips image embeds from `title` and `requirement` lines without inserting their `image-N.<ext>` labels.
5. **Active overlap with `bob-cli-117.1`:** Phase 1 (`bob-cli-117.1.1`, `sase`) just closed with `prepare_agent_task_image_import`, and Phase 2 (`bob-cli-117.1.2`, `sase-bob`) is currently `IN_PROGRESS` editing `sase_api.py`, `store.py`, `draft.py`, `claim.py`, and `reactions.py`.

**Recommended solution:** Build an **Intent-Complete, Boundary-Safe Mirror** as a 5-phase cross-repo epic:
- **Wave 1 (zero conflict with `bob-cli-117.1`, can begin immediately):** Fix `sase-core` magic classification + add generalized `task_attachment_import_audience_decision` (Phase 1); upgrade `bob-cli` `bob agents requests` to `schema_version: 3` with an ordered task block tree, structured metadata/relations, unified `attachments[]`, and `--attachment-index` / `--attachment-out` (Phase 2).
- **Wave 2 (starts immediately after `bob-cli-117.1` closes):** Generalize `sase/src/sase/bead/attachments/task_import.py` on top of `bob-cli-117.1.1` (Phase 3); rewrite `sase-bob`'s projection, uploader, link sanitizer, and `claim_image_publish = gate` reminder on top of `bob-cli-117.1.2` (Phase 4); prove parity and privacy end-to-end with synthetic videos, clips, PDFs, drawers, code blocks, and URLs (Phase 5).

---

## 2. Root Cause of `sase-21q` & Empirical Vault Census

### 2.1 Exact Two-Layer Failure on `sase-21q`

In `~/bob/sase.md` (lines 841–844), the source task for `sase-21q` ("Fix main deck flicker!") contains a single substantive bullet — a 948 KiB screen recording:

```markdown
- [x] #task Fix main deck flicker! [[agents/2026/sase-21q|🤖 sase-21q]] [type:: FIX] ... ^fix-main-deck-2
	- ![[vid/20261220_080231.mp4|400]]
	- 🛠️ **WORK LOG**
		- *2026-12-20 08:11* — 🤖 sase-21q picked up
```

Yet `sase bead read sase-21q` shows zero attachments and a destroyed note body:

```text
Fix main deck flicker!

Notes:
- ·
```

Tracing the bytes through all four repositories shows **four independent blocks** that prevented the video from reaching the bead — and caused it to fail *silently* instead of refusing:

1. **`bob-cli` (`src/native/agents/requests.rs:74-77, 2268-2295`):** `image_embeds()` filters `![[...]]` strictly against `IMAGE_EXTENSIONS` (`apng, avif, bmp, gif, heic, jpeg, jpg, png, svg, tif, tiff, webp`). Because `.mp4` is absent, `snapshot.images` is `[]`, `snapshot.notes` keeps the raw string `![[vid/20261220_080231.mp4|400]]`, and nothing flags an unexported local embed.
2. **`sase-bob` (`src/bob_sase/draft.py:164-182, 434-451`):** `_clean_note_text()` sees no matching index in `snapshot.images`, runs `_STRIPPED` regex `r"!?\[\[[^\]]*\]\]"` which erases the embed completely, sees an empty string, and substitutes `NEUTRAL_NOTE = "·"`.
3. **`sase-core` (`crates/sase_core/src/note_attachment/task_import.rs:254-270`):** Even if `bob-cli` and `sase-bob` exported `.mp4`, `task_image_import_audience_decision` hard-refuses `facts.class != AttachmentClassWire::Image` (`NonImageMedia`) and requires `image_probed == true`.
4. **`sase` (`src/sase/bead/attachments/task_import.py:210-250, 322`):** Both `prepare_task_image_import` and `prepare_agent_task_image_import` call Pillow's `probe_image()` and reject any payload lacking positive image pixel dimensions (`if "image" not in wire: raise TaskImageValidationError`).

Notably, **SASE's underlying attachment infrastructure already supports videos, audio, PDFs, and Markdown end-to-end**:
- `sase-core/crates/sase_core/src/note_attachment/public_objects.rs:9-59` already pins canonical extensions for `video/mp4`, `video/quicktime`, `video/webm`, `video/x-matroska`, `audio/*`, `application/pdf`, `text/markdown`, etc., for public object paths (`files/objects/sha256/<xx>/<sha>.<ext>`).
- `sase-core/crates/sase_core/src/note_attachment/manifest.rs:88-100` already makes `BeadNoteAttachmentWire.image` optional (`Option<AttachmentImageDimsWire>`).
- `sase/src/sase/bead/attachment_presentation.py:254-350` and `sase/src/sase/bead_pages/rendering_identity.py:224-275` already render public non-images on bead pages as `🌐 [name](raw-url) · mime · size`, private non-images as `🔒 name · mime · size (private attachment)`, and `sase bead read` prints the extension-preserving local view path (which agents can inspect directly via `/video` or multimodal tools).
- `sase/src/sase/bead/cli_attachment_publish.py` already supports human-approved `sase bead attachment publish <id> <name>` for any media type under `public_max_bytes`.

### 2.2 Aggregate Structural Census of Bryan's Vault

A read-only aggregate census of `~/bob/` (no personal task prose extracted) quantifies which Obsidian task features actually occur in practice and how large task media files are:

**Media & clip file size distributions (`~/bob/{img,vid,file}`):**

| Folder | Files | Min | Median (p50) | p95 | Max | > 16 MiB (`bob` cap) | > 25 MiB (`public_max_bytes`) | > 50 MiB (`git_max_bytes`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `img/` (`.png`, `.jpg`) | 342 | 14.8 KiB | 347.9 KiB | 1.03 MiB | 2.92 MiB | 0 | 0 | 0 |
| `vid/` (`.mp4`) | 75 | 73.1 KiB | 411.4 KiB | 1.76 MiB | 6.50 MiB | 0 | 0 | 0 |
| `file/` (`clip-*.md`) | 11 | 0.5 KiB | 2.5 KiB | 10 KiB | 10 KiB | 0 | 0 | 0 |

*(For reference, `lib/` holds 1,026 `.pdf`s up to 18.7 MiB and 29 `.mp3`s; `lit_review/` holds 276 `.pdf`s up to 35.76 MiB.)*

**Task-block feature prevalence across 656 open vault tasks and 2,548 tech tasks (`sase`, `sase_bob`, `bob`, `dev` + `done/` archives):**

| Obsidian Task Feature | Open Vault Tasks (n = 656) | Tech Notes + Archives (n = 2,548) | Current Fate in `bob` Bead |
| --- | ---: | ---: | --- |
| Image embeds (`.png`/`.jpg`) | 9 | 145 | Attached (except title/req inline label bug & HEIC/AVIF/SVG bugs) |
| Video embeds (`.mp4`) | — (1 in active agent links) | **74** | **Silently dropped → `- ·`** |
| Note/ref embeds (`![[note]]`) | 2 | 7 | **Silently dropped → `- ·`** |
| Bob clipboard clips (`[[file/clip-*.md]]`) | 2 | **10** (9 tasks) | **Silently dropped → `- ·`** |
| External URLs (`https://...` / `[label](url)`) | **68** | **121** | **Silently deleted (URL + label!)** |
| Managed link lines (`DEPENDS ON`/`BLOCKS`/`LINKS`/`LINKED FROM`) | **167** (25.5%) | **806** (31.6%) | **Dropped completely** |
| Inline wikilinks (non-agent, non-mail: `ref/`, `note`, `task_ref`) | **97+** | **732 tasks** (736 links) | **Deleted whole (breaks English grammar!)** |
| Drawers (`Notes`, `The Goal`, `Motivation`, `Examples`, etc.) | **16** | **62** | **Drawer headers dropped; flattened into `Notes:`** |
| Notes nested under a specific requirement | **7** | **24** | **Detached from parent req; dumped at bottom** |
| Nested requirements (`depth >= 2`) | present | **8** | **Flattened to flat `- ` list; depth/path lost** |
| Requirement text > 240 chars | 2 (max 278) | 2 (max 276) | **Truncated at 240 chars (`SNAPSHOT_REQ_CHARS`)** |
| Cleaned task title > 160 chars | — | **16** | **Truncated at 160 chars even in quoted body** |
| Authored metadata (`[type::]`, `[priority::]`, `[created_at::]`, domain `#tags`) | `[type::]` 42, `[priority::]` 456, `[created_at::]` 42 | widespread | **Stripped / ignored** |

---

## 3. Complete Parity Audit: Every Gap Across All Four Repos

Auditing `bob-cli` (`task_anatomy.rs`, `task_reqs.rs`, `note_tasks.rs`, `agents/requests.rs`, `capture_clip/files.rs`), `sase-bob` (`models.py`, `bob_client.py`, `draft.py`, `store.py`, `claim.py`, `reactions.py`, `prompt.py`, `harvest.py`, `sase_api.py`), `sase` (`bead/attachments/task_import.py`, `_task_import_stores.py`, `images.py`, `attachment_presentation.py`, `bead_pages/rendering_identity.py`), and `sase-core` (`note_attachment/{extensions,task_import,audience,manifest,public_objects}.rs`) reveals **22 concrete parity gaps** across five categories.

### 3.1 Category A — Media & File Attachments

| # | Parity Defect | Exact Code Location | Impact |
| --- | --- | --- | --- |
| A1 | **Non-image embeds ignored by `bob-cli` and erased by `sase-bob`** | `bob-cli:requests.rs:74-77, 2268`; `sase-bob:draft.py:169, 445` | Videos (`.mp4`/`.mov`/`.webm`/`.mkv`), audio (`.mp3`/`.m4a`/`.wav`), PDFs, and local files disappear into `- ·` (the `sase-21q` bug). |
| A2 | **Bob `%c` clipboard snippets (`[[file/clip-*.md]]`) silently erased** | `bob-cli:capture_clip/files.rs:540-620`; `sase-bob:draft.py:169` | Long pasted logs/specs saved by Bob itself under `file/clip-*.md` become `- ·`. |
| A3 | **ISOBMFF magic bug misclassifies HEIC/HEIF/AVIF images & M4A audio as `video/mp4`** | `sase-core:note_attachment/extensions.rs:259-265` | `classify_magic` treats any non-`qt  ` `ftyp` header as `video/mp4`, breaking `task_import.py`'s `attachment_class == "image"` check even for HEIC/AVIF photos already in `bob-cli`'s `IMAGE_EXTENSIONS`. |
| A4 | **SVG/APNG/ICO mismatch between `bob-cli` and `sase`** | `bob-cli:requests.rs:75`; `sase:attachments/images.py:29` | `bob-cli` exports `.svg` as an image, but `classify_attachment("", head)` classifies SVG as `text/plain` and `probe_image` returns `None`, causing a hard refusal. |
| A5 | **Images on `title`, `requirement`, or `checklist` lose inline labels** | `sase-bob:draft.py:202-222, 457-478` | `bob-cli` reports `owner_kind` in `{title, note, requirement, checklist}`, but `sase-bob` only substitutes labels in `snapshot.notes`. Image embeds on titles/reqs are deleted by `WorkerSnapshot.of` (and an image-only req vanishes). |
| A6 | **Duplicated MIME detection & hardcoded `image/png` fallbacks in `sase-bob`** | `sase-bob:draft.py:259-310`; `store.py:327` | Violates `decisions:rust-core-required` and defaults unknown/stored MIME types to `image/png`, which corrupts non-image manifest recovery. |
| A7 | **16 MiB `bob-cli` cap & 33% base64 JSON stdout bloat** | `bob-cli:requests.rs:68, 922` | Rejects valid 17–25 MiB videos that fit `sase`'s `public_max_bytes` (25 MiB) and 25–50 MiB files that fit `git_max_bytes` (50 MiB). |
| A8 | **No fail-closed signal for missing, ambiguous, or unsupported embeds** | `bob-cli:requests.rs:2268`; `sase-bob:draft.py:445` | Broken/unexported embeds or `![[note]]` transclusions vanish silently into `- ·` rather than holding with an actionable refusal. |
| A9 | **Over-cap or opaque attachments deadlock public-store dispatch** | `sase:task_import.py:459`; `sase-core:task_import.rs:272` | Host import requires `outcome == resolved_dest` with no per-attachment fallback to `attachments-private` for a 30 MiB video or PDF on a `public_ok` bead. |

### 3.2 Category B — Task Block Anatomy & Structure

| # | Parity Defect | Exact Code Location | Impact |
| --- | --- | --- | --- |
| B1 | **Drawer headers (`- **The Goal**`, `- **Notes**`, `- **Examples**`) dropped** | `bob-cli:requests.rs:2196-2217` | `snapshot_notes` filters strictly on `AnatomyRole::Note`, skipping `AnatomyRole::Drawer`. All drawers merge into one flat `Notes:` section at depth 2. |
| B2 | **Notes nested under a requirement detach from their requirement** | `bob-cli:requests.rs:2182-2217`; `sase-bob:draft.py:694-699` | A clarifying note under Req #1 (24 tech tasks, e.g. `^updates-stopwatch`) is ripped out and appended to `Notes:` at the bottom, losing which req it qualifies. |
| B3 | **Requirement hierarchy (`depth`, `path`) flattened** | `sase-bob:draft.py:213-222, 696` | `WorkerSnapshot.of` discards `req.depth` and `req.path` (unlike `prompt.py:snapshot_text`, which preserves both). |
| B4 | **Artificial caps truncate requirements (`12` max, `240` chars) and quoted title (`160` chars)** | `sase-bob:draft.py:92-95, 212-221` | Acceptance criteria get chopped mid-sentence (2 open reqs > 240 chars) and truncated titles lose tail context even inside the quoted fence — while notes have no count or char limit at all. |
| B5 | **Checklists inside notes/drawers (`AnatomyRole::Checklist`) dropped** | `bob-cli:requests.rs:2196-2217` | `snapshot_images` scans `AnatomyRole::Checklist`, yet neither `snapshot.reqs` nor `snapshot.notes` includes checklist text! |
| B6 | **Non-SASE fenced code blocks, blockquotes, and multi-line continuations dropped** | `bob-cli:task_anatomy.rs:183` | `anatomy_for_note` skips `!info.live` (inside fences) and lines where `list_item_body()` is `None`, silently dropping code blocks, stack traces, tables, and `>` quotes under a task. |
| B7 | **Requirement birth timestamps (`created_at`) dropped by `sase-bob`** | `bob-cli:requests.rs:211`; `sase-bob:models.py:194-224` | `bob-cli` sends `created_at` per `decisions:requirements-carry-their-birth-minute`, but `TaskReq.from_json` ignores it. |
| B8 | **Nested subtasks (`AnatomyRole::Subtask`) invisible on parent bead** | `bob-cli:requests.rs:1770` | Child `#task` rows start a new `owner_line` and leave no summary stub on the parent task's snapshot. |

### 3.3 Category C — Links, URLs, & Cross-Task Context

| # | Parity Defect | Exact Code Location | Impact |
| --- | --- | --- | --- |
| C1 | **External URLs (`https://...`) and Markdown link labels deleted whole** | `sase-bob:draft.py:164-182`; `harvest.py:2207` | 121 tech tasks lose GitHub issue/PR/docs URLs *and* the English link label (`[RFC](https://...)` → empty). `harvest._privacy_leak` trips the dispatch loop if any URL appears. |
| C2 | **Inline wikilinks deleted whole, breaking English sentences** | `sase-bob:draft.py:169` | `Create [[sase_podcasts]] project!` becomes `Create project!`; `See [[#^fix-sase-bob-images]]` becomes `See`. Bound sibling beads (like `sase-20v`) are never resolved to `bead:<id>`. |
| C3 | **Managed link lines (`DEPENDS ON`, `BLOCKS`, `LINKS`, `LINKED FROM`) dropped** | `bob-cli:requests.rs:1770-1834` | 806 tech tasks (31.6%) carry authored/derived dependencies and typed relations (`implemented by`, `superseded by`, `extended by`) that never enter the bead description or SASE's typed artifact-link graph. |

### 3.4 Category D — Task Metadata & Context

| # | Parity Defect | Exact Code Location | Impact |
| --- | --- | --- | --- |
| D1 | **Authored task-line metadata dropped (`[type::]`, `[priority::]`, `[due::]`, `[created_at::]`, domain `#tags`)** | `bob-cli:requests.rs:2150-2164` | `snapshot_title` strips *all* `#tags` and `(paren::)` fields; `note_tasks` strips `[bracket::]` fields without exporting `[type:: FIX]`, `[priority:: high]`, `[due::]`, `[created_at::]`, or non-operational tags (`#terminal`, `#browser`, `#athena`). |
| D2 | **Subproject / residence hierarchy context unused in bead** | `bob-cli:requests.rs:1825`; `sase-bob:draft.py:689` | `parent_chain` is used only for routing; a task in a subproject note (e.g., `sase_bob` under `sase`) loses its subproject context when its title assumes that scope. |

### 3.5 Category E — Cross-Surface & Lifecycle Parity

- **`#bob(...)` manual prompt (`prompt.py`) vs. bead description (`draft.py`):** `prompt.py:snapshot_text` indents nested reqs and shows paths/marks, whereas `draft.py` flattens reqs and strips links; unifying both on `bob-cli`'s ordered block tree eliminates surface drift.
- **What ALREADY works well (preserve, do not break):**
  - Zone 3 `sase` blocks are already persisted verbatim with SHA-256 verification on `bob` bead `task_type_fields` (`sase_block` + `sase_block_digest`, commit `37ca679`, `decisions:task-owned-sase-blocks`).
  - `bob-cli-117.1` already establishes the dual-caller split (`caller="host"` vs. `caller="agent"` private-only import + `claim_image_publish = gate` reminder).
  - Content-addressed deduplication, pre-lock upload with remote confirmation, crash recovery via `draft_manifest_matches`, and `derives-from` redo lineage (`decisions:machine-link-writes-off-primary`) are solid foundations to extend rather than rewrite.

---

## 4. Critique of the Plan & Explicit Requirement Adjustments

Bryan asked for an honest critique of `^fix-sase-bob` and to explicitly call out justified adjustments to the requirements.

### 4.1 What Is Good About the Plan
- **Correct diagnosis:** Recognizing `sase-21q` as a symptom of broader mirroring parity gaps rather than hacking in `.mp4` alone avoids endless whack-a-mole fixes.
- **Right architectural instinct:** Putting the task's media and structure onto the SASE bead (rather than letting agents scrape `~/bob/`) preserves the single-vault-writer invariant (`bob` owns vault I/O), keeps public beads self-contained for external reviewers, and works across remote machines (`%dispatch`).
- **Right operational awareness:** Calling out `bob-cli-117.1` prevents merge conflicts on the exact `sase-bob` files currently in flight.

### 4.2 Where the Literal Plan Needs Adjustment (7 Explicit Adjustments)

| # | Original Assumption / Wording | Justified Adjustment | Why |
| --- | --- | --- | --- |
| **Adj 1** | "bob beads are **full mirrors** of the Obsidian task" (literal 1:1 copy) | Reframe to **Intent-Complete, Boundary-Safe Mirror** | Managed GTD logs (`WORK`/`SCHEDULE`/`ROTTEN`/`CANCEL`/`REOPEN`), refusal rows (`⚠️ AGENT:`), freshness/decay fields (`[fresh::]`, `[keeps::]`, `[unblocked::]`, `[scheduled::]` priority rolls), operational tags (`#task`, `#agent*`, `#off`, `#on`, `#hide`), Gmail wires (`[[mail/...]]`), and `private_sources` notes are personal scheduling/vault state, not work specification, and would leak private habits on public GitHub. |
| **Adj 2** | Ambiguous whether "full mirror" includes live post-claim edit syncing | Scope `^fix-sase-bob` to **creation, claim, and redo snapshot parity**; keep **continuous post-edit sync** in `^better-bob` | Live sync requires redesigning `intent_digest` drift holds, deciding how/whether to interrupt or notify running single-turn agents (`decisions:single-turn-agents`), and adding diff-note events. Designing the canonical block-tree projection cleanly now lets `^better-bob` later diff snapshots and append update notes without re-architecting. |
| **Adj 3** | Implicitly focuses on adding missing types (like video) | Add a **Fail-Closed Zero-Silent-Drop Invariant** | Never let an authored local embed (`![[...]]`), local Markdown media link, or `[[file/clip-...]]` silently degrade to `- ·`. Every such reference must either export & attach, or hold/refuse with a typed, actionable reason (`attachment_unsupported`, `attachment_not_found`, `attachment_too_large`). |
| **Adj 4** | Binary public/private all-or-nothing upload on public bead stores | Adopt **per-attachment audience with `attachments-private` fallback** for over-cap / opaque media on public stores | On a `public_ok` public bead store, host dispatch publishes **images, videos, and secret-scan-`Clean` text clips ≤ `public_max_bytes` (25 MiB)** as 🌐 public. Media between 25–50 MiB (`git_max_bytes`) or opaque formats (`pdf`, `audio`) store as 🔒 private in `attachments-private` (usable by agents locally, never leaking publicly, human-publishable if eligible) instead of deadlocking dispatch. `sensitive_path` and `known_value` secret hits still hard-refuse. Agent `claim` stays 100% 🔒 private with the `bob-cli-117.1` publish-gate reminder generalized to all attachments. |
| **Adj 5** | Keep existing `_STRIPPED` link/URL deletion and `harvest.leaks_links` trip | Replace blanket stripping with **surgical link classification** | Preserve clean public `https://` URLs (excluding private hosts like `localhost`, `*.ts.net`, RFC1918, `mail.google.com`, `docs.google.com`, credentialed URLs, and scan hits), preserve all non-`mailto:`/`file://` URLs on private stores, preserve non-private wikilink display names/aliases, rewrite bead-bound task links to `bead:<id>`, and narrow `harvest`'s trip to genuinely forbidden raw syntax (`[[`, `![[`, `mailto:`, `file://`, `obsidian://`, raw vault paths). |
| **Adj 6** | Inline `file/clip-*.md` text vs. attach as file | **Attach `file/clip-*.md` as `clip-N.md` bead attachments** (not inline prose) | Bead pages truncate rendered prose at `MAX_RENDERED_PROSE_CHARS = 10_000` (`rendering_identity.py:42`), and pasted logs/configs often contain accidental secrets. Attaching clips runs SASE's Rust secret scanner (`scan_cas_object`) before public publication and gives workers exact unmodified bytes. |
| **Adj 7** | Include dropped/carried reqs (`[-]`, `[>]`) and `^prj`/Gmail/recurring tasks? | **Keep open reqs only** (per `decisions:task-reqs-are-met-with-their-task`) and keep `prj_line`/`gmail`/`recurring` eligibility guards unchanged | Dropped/carried reqs are explicitly out of scope; including them risks workers implementing cancelled scope. Optionally surface carried stubs in the `Related:` section if they map to a sibling bead. |

### 4.3 Security Note on Public Video Publication
Because Bryan's `sase-20v` decision (`public_images = existing`) already treats `bob_sase.public_ok` as standing owner authorization for visual bug-repro attachments on host-dispatched tasks, and Bryan's `^fix-sase-bob` explicitly links `^fix-sase-bob-images` and cites `sase-21q`'s video, **including verified videos (`.mp4`, `.mov`, `.webm`, `.mkv`) under `public_ok`** matches his stated intent. Note the risk trade-off clearly: just like screenshots, screen recordings cannot be scanned by a text secret scanner (scanner returns `Skipped`), so Bryan must treat `public_ok` as authorizing visual recordings on dispatched tasks (or, if he prefers an extra guardrail, add an optional `bob_sase.public_media_types` / `public_video_ok` config knob — default recommendation: cover images + videos + scan-`Clean` text clips under `public_ok`, keeping `private_sources` and `claim` private-only).

---

## 5. Implementation Approaches Compared

| Dimension | Approach 1: Narrow Video Patch | Approach 2: Literal Raw + Live-Sync Mirror | Approach 3 (Recommended): Intent-Complete, Boundary-Safe Phased Mirror |
| --- | --- | --- | --- |
| **Fixes `sase-21q` (videos)** | Yes | Yes | Yes |
| **Fixes clips, PDFs, audio, HEIC/AVIF/SVG, title/req image labels** | No | Partially (unsafe on public stores) | **Yes** |
| **Fixes drawers, req nesting, req-child notes, checklists, code blocks, URLs, wikilinks, managed links** | No | Yes (but leaks private/GTD noise) | **Yes** |
| **Zero silent `- ·` drops (fail-closed)** | No | No | **Yes** |
| **Respects public-store privacy & `private_sources`** | Yes | **Violates** | **Yes** (with E2E sentinel proofs) |
| **Conflicts with `bob-cli-117.1`** | High (if run now in `sase-bob`) | High | **Zero** (Wave 1 touches `sase-core` + `bob-cli`; Wave 2 builds on landed `117.1`) |
| **Conflicts with `^better-bob` live sync** | None | **High** (duplicates/collides) | **None** (creates clean canonical projection `^better-bob` can diff later) |
| **Estimated scope** | Small (1–2 days, high rework later) | XLarge / risky | Large (5 clean phases across 4 repos, durable contract) |

---

## 6. Recommended Solution: 4-Repo Architecture & Implementation Plan

### 6.1 Architecture Overview

**Reader question:** How do the four repositories divide responsibility in the proposed mirror, and how do host dispatch and agent claim share policy without leaking private bytes?

```mermaid
---
title: "How does the proposed 4-repo Bob-to-SASE task mirror flow?"
accTitle: "Proposed 4-repo Bob-to-SASE mirror architecture"
accDescr: "Top-down pipeline showing bob-cli extraction, sase-bob block projection, sase-core policy, and sase confirmed uploads for host dispatch and agent claim."
config:
  flowchart:
    rankSpacing: 18
    nodeSpacing: 18
    wrappingWidth: 220
---
flowchart TD
  B_SCAN["`**bob-cli: requests v3**<br/>Block tree, relations, attachments`"]
  B_EXP["`**bob-cli: --attachment-out**<br/>Bounded safe file export`"]
  S_PROJ["`**sase-bob: block projection**<br/>Drawers, reqs, code, safe links`"]
  S_CALL{{"`**Caller?**`"}}
  H_POL["`**sase-core + sase: host import**<br/>Public img, vid, clean text; private fallback`"]
  A_POL["`**sase-core + sase: agent import**<br/>Private-only store; offers publish gate`"]
  BEAD["`**SASE bob bead + attachments**<br/>Single commit after remote confirm`"]

  B_SCAN -->|"JSON v3"| S_PROJ
  B_EXP -->|"verified bytes"| S_CALL
  S_CALL -->|"host tick / redo"| H_POL
  S_CALL -.->|"agent claim (117.1)"| A_POL
  S_PROJ -->|"quoted block + refs"| BEAD
  H_POL ==>|"confirmed upload"| BEAD
  A_POL -.->|"private upload"| BEAD

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class B_SCAN,B_EXP,S_PROJ,H_POL focus
  class S_CALL decision
  class A_POL,BEAD outcome
  class B_SCAN,B_EXP,S_PROJ,H_POL,A_POL proposed
```

*Caption: The proposed mirror separates vault parsing (`bob-cli`), media policy (`sase-core`), synchronous store upload (`sase`), and projection/routing (`sase-bob`), allowing host dispatch to publish eligible media while keeping agent claims private-only per `bob-cli-117.1`. Verified with Mermaid CLI 12.0.0 (`852×814 px`, 76.6% fit).*

### 6.2 Conflict-Free Sequencing Around `bob-cli-117.1`

Because `bob-cli-117.1.1` (`sase`) is already closed and `bob-cli-117.1.2` (`sase-bob`) is actively modifying `sase_api.py`, `store.py`, `draft.py`, `claim.py`, and `reactions.py` (while touching **zero** files in `sase-core` or `bob-cli`), the recommended epic divides cleanly into two waves:

- **Wave 1 (no file overlap with `bob-cli-117.1` — safe to execute immediately):**
  - **Phase 1 (`sase-core`):** Magic classification fixes + generalized `task_attachment_import_audience_decision`.
  - **Phase 2 (`bob-cli`):** `bob agents requests` `schema_version: 3` (block tree, relations, metadata, unified attachments) + `--attachment-index` / `--attachment-out`.
- **Wave 2 (depends on `bob-cli-117.1` closing first):**
  - **Phase 3 (`sase`):** Ratchet `sase-core-revision.txt`; generalize `task_import.py` on top of `bob-cli-117.1.1`'s `prepare_agent_task_image_import`.
  - **Phase 4 (`sase-bob`):** Build v3 block-tree projection, unified `HostUploader` / `AgentUploader`, surgical link/URL sanitizer, cross-task bead links, and generalized publish-gate reminder on top of `bob-cli-117.1.2`.
  - **Phase 5 (`sase-bob` E2E & docs):** Real-binary E2E privacy/parity matrix covering `.mp4`, `file/clip-*.md`, `.pdf`, `.svg`, `.heic`, drawers, nested reqs + req-notes, code blocks, URLs, and fail-closed broken/unsupported embeds.

### 6.3 Detailed Per-Repository Design

#### Phase 1 — `sase-core` (Rust Core Policy & Classification)
Per `decisions:rust-core-required`, all media classification and audience policy live in `sase_core`:

1. **Fix `crates/sase_core/src/note_attachment/extensions.rs` (`classify_magic`):**
   - Inspect ISOBMFF `ftyp` major + compatible brands: route `heic`/`heix`/`hevc`/`hevx` → `image/heic` (`Image`), `mif1`/`msf1`/`heif`/`heim`/`heis` → `image/heif` (`Image`), `avif`/`avis` → `image/avif` (`Image`), `M4A `/`M4B ` → `audio/mp4` (`Audio`), `qt  ` → `video/quicktime` (`Video`), remaining MP4 brands (`isom`, `iso2`, `mp41`, `mp42`, `avc1`, `M4V `) → `video/mp4` (`Video`).
   - Add magic rules for `audio/mpeg` (`ID3` / MPEG frame sync) and `video/x-msvideo` (`RIFF....AVI `).
2. **Add `task_attachment_import_audience_decision` in `crates/sase_core/src/note_attachment/task_import.rs`:**
   - Keep `task_image_import_audience_decision` intact as a thin compatibility wrapper (no breaking wire change for existing `sase` versions).
   - Accept `TaskAttachmentImportFactsWire` with `class: AttachmentClassWire`, `content_verified: bool`, `descriptor_valid: bool`, `scan`, `size_bytes`, `public_max_bytes`, `allow_private_fallback: bool` (plus existing `caller`, `destination`, `owner_authorized`, `writer`, `path`, `unreadable`).
   - Ordered first-match rules:
     1. Reject `caller != Host`, `destination == Unknown`, blank `writer`, `!owner_authorized`, `SensitivePath`, `ScanHit`, `unreadable`, `!descriptor_valid`, `!content_verified`.
     2. For `class == Text` on `destination == Public`: **require `scan.outcome == Clean`** (never allow `Skipped` or missing scan to publish text publicly!).
     3. For `destination == Private`: return `Private`.
     4. For `destination == Public`:
        - If `class` is `Image`, `Video`, or scan-`Clean` `Text` **and** `size_bytes <= public_max_bytes`: return `Public`.
        - If `size_bytes > public_max_bytes` or `class` is `Pdf` / `Audio` / `Archive` / `Binary`: if `allow_private_fallback`, return `Private` (rule `PrivateFallbackOverCap` / `PrivateFallbackOpaqueClass`); else `Refuse`.
3. **Expose PyO3 binding** `task_attachment_import_audience_decision` in `crates/sase_core_py/src/note_attachment/` with round-trip tests covering every class × destination × scan × size combination.

#### Phase 2 — `bob-cli` (`requests` `schema_version: 3` & Generalized Attachment Export)
Per `decisions:task-block-anatomy`, `decisions:task-owned-sase-blocks`, `decisions:drawers-keep-their-names`, `decisions:task-reqs-are-met-with-their-task`, `decisions:requirements-carry-their-birth-minute`, and `decisions:task-deps-are-depends-on-links`:

1. **Bump `bob agents requests` to `schema_version: 3`** (keeping existing `title`, `reqs`, `notes`, `images`, `sase_block` fields populated for smooth transition, while adding four structured fields on `Snapshot`):
   - **`snapshot.blocks`**: Ordered recursive tree built directly from `task_anatomy.rs`, `task_reqs.rs`, and the note's `MarkdownIndex` lines inside the task block (excluding managed logs, `⚠️ AGENT:` refusal rows, Zone 3 `sase` block, and Gmail wires):
     - `requirement` (`n`, `path`, `depth`, `state`, `text`, `created_at?`, `children`)
     - `drawer` (`name`, `children`)
     - `note` (`stamp?`, `signer?`, `text`, `children`)
     - `checklist` (`mark`, `text`, `children`)
     - `code_block` (`lang?`, `text`) — captures non-SASE fenced code blocks inside task children!
     - `continuation` (`text`) — captures indented blockquotes (`>`) and multi-line paragraph continuations!
     - `subtask` (`title`, `lane`, `block_id?`, `agent_links`) — summary stub only (never recursively expands subtask body).
   - **`snapshot.attachments[]`**: Every task-owned local attachment in first-seen document order across `title` and every non-log/non-wire/non-subtask block node:
     - Recognizes: all `IMAGE_EXTENSIONS`, `VIDEO_EXTENSIONS` (`mp4, mov, webm, mkv, m4v, avi, mpeg`), `AUDIO_EXTENSIONS` (`mp3, m4a, wav, flac, ogg, opus, aac`), `PDF` (`pdf`), local `file/` links/embeds (specifically Bob's `[[file/clip-*.md]]` and `![[file/...]]`), and flags any other `![[...]]` (such as `![[other_note]]`) with `kind: "note_embed"` or `kind: "unsupported"` so `sase-bob` never silently drops it!
     - Each entry carries `{index, kind, source_kind, path, resolved, error_code?, positions: [{owner_kind, owner_position, embed_position, line, block_path?}]}` (note `path` stays strictly inside Bob/host IPC, never entering beads).
   - **`snapshot.relations`**: Extracted from `AnatomyRole::Link` managed link lines (`depends_on`, `blocks`, `links`, `linked_from`, `moved`, `subprojects`). Each entry resolves the target within the vault (read-only) to `{kind, origin, target_note, target_block_id?, relation_label?, resolved_title?, resolved_lane?, resolved_agents: [stem...], target_parent_chain: [stem...]}` — giving `sase-bob` everything it needs to check `private_sources` on the target and resolve sibling SASE beads without exposing vault paths!
   - **`snapshot.metadata`**: Authored task-line metadata `{task_type?, priority?, due?, created_at?, tags: [...]}` (excluding operational tags `#task`, `#agent*`, `#prj`, `#hide`, `#prj_is_blocked`, `#off`, `#on`, `#awaiting_reply`).
2. **Generalize `--image-index` → `--attachment-index N` + `--attachment-out PATH`** on `bob agents requests -t LOCATOR -f json -e DIGEST`:
   - Keep `-i/--image-index N` as an alias for `--attachment-index N` so older `sase-bob` builds keep working seamlessly.
   - Support exporting any resolved attachment (`img/`, `vid/`, `file/`, `lib/`, etc.) with the exact same path-safety, symlink-containment, hidden/excluded-dir, no-`mail/`, regular-file, and pre/post-read TOCTOU digest/mtime/inode verification.
   - Raise inline base64 JSON cap from `16 MiB` to `25 MiB` (matching `public_max_bytes`), and add `--attachment-out <path>` which writes raw bytes atomically to a caller-prepared `0600` temp file (up to `50 MiB`, matching `git_max_bytes`) and omits `base64` from JSON stdout!
3. **Follow `bob-cli` release & docs rules:** Update CLI help, `docs/agents.md`, `docs/reference/json-outputs.md`, run `just docs-gen`, `just docs-check`, and `just check`. Never touch `Cargo.toml` version or `CHANGELOG.md` (`decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`).

#### Phase 3 — `sase` (Generalized Task Attachment Import)
Built directly on top of `bob-cli-117.1.1`'s `prepare_agent_task_image_import`:

1. Ratchet `sase-core-revision.txt` to include Phase 1's core changes.
2. In `src/sase/bead/attachments/task_import.py`:
   - Add `prepare_task_attachment_import` and `prepare_agent_task_attachment_import` (keeping `prepare_task_image_import` and `prepare_agent_task_image_import` as wrappers).
   - Stage and verify each class:
     - Raster `Image`: magic classify + `probe_image()` (dimensions > 0).
     - `image/svg+xml`: valid UTF-8 starting with `<svg` / `<?xml`, secret-scanned (`Clean` required for public).
     - `Video`: magic classify (`video/*`) + container header verification (MP4/MOV `ftyp`, WebM/MKV EBML, AVI `RIFF....AVI `), no Pillow dims required.
     - `Audio` / `Pdf`: magic classify (`audio/*`, `%PDF-`), no Pillow dims required.
     - `Text` (clips/logs): valid UTF-8 + `scan_cas_object()` (`Clean` required for public).
   - Fix `_finish_prepared_task_image` so `"image"` dimensions are asserted only for raster images, and support selecting both `public` and `private` stores when `allow_private_fallback` routes an over-cap/opaque attachment to `attachments-private` on a public bead.
   - Confirm remote upload synchronously in the exact selected store (`public` vs `git`/`large`) before returning, never allowing local-only or queued fallback.
   - Update `docs/reference/work-units/bead-attachments.md`.

#### Phase 4 — `sase-bob` (Block-Tree Projection, Surgical Link Policy, Unified Uploaders)
Rebased onto landed `bob-cli-117.1.2`:

1. **Contract & client (`models.py`, `bob_client.py`):**
   - Support `schema_version` `(1, 2, 3)` on `agents requests`. Parse `snapshot.blocks`, `snapshot.attachments`, `snapshot.relations`, and `snapshot.metadata` (gracefully falling back to v1/v2 flat `reqs`/`notes`/`images` for older `bob` binaries).
   - Add `attachment_export_available()` and `request_attachment(..., out_path=...)` (streaming via private temp file inside a `TemporaryDirectory` so attachment bytes stay out of memory, stdout, logs, and errors!).
2. **Projection (`draft.py` & `prompt.py`):**
   - Replace `WorkerSnapshot.of`'s lossy 12-req / 240-char / 160-char caps on the quoted body: keep bead `title` capped at 160 chars for compact display, while rendering the **full** task title and **all** open requirements (indented by `depth`, with `path` and optional `created_at` birth stamp) inside the quoted fence!
   - Render `snapshot.blocks` recursively in exact source order:
     - Requirements with their attached child notes, nested sub-reqs, checklists, and code blocks directly beneath them!
     - Drawers with their verbatim bold/heading names (`The Goal:`, `Notes:`, `Examples:`)!
     - Checklists (`- [ ] ...` / `- [x] ...`), non-SASE fenced code blocks (safely enclosed inside `quote()`'s dynamically lengthened outer fence!), blockquotes/continuations, and subtask stubs!
   - Render compact authored metadata header (e.g., `[type: FIX] [priority: high] [due: 2026-12-25]` and non-operational tags, plus non-private subproject name when `parent_chain[0]` is a subproject distinct from the destination project name).
   - **Attachment naming & inline substitution across ALL owner kinds:**
     - Replace `_image_mime` / `_CANONICAL_EXTENSIONS` duplication with class-prefixed deterministic names driven by `sase`'s verified MIME (`image-1.png`, `video-1.mp4`, `audio-1.mp3`, `doc-1.pdf`, `clip-1.md`, `file-1.txt`), deduplicated by `sha256`.
     - Apply embed substitution to **`title`, `requirement`, `note`, `checklist`, and `continuation`** — not just `notes`!
     - Fail closed (`attachment_not_found`, `attachment_unsupported`, `attachment_too_large`) whenever `snapshot.attachments` reports an unresolved or unsupported local embed (`resolved: false` or `kind == "note_embed"` on a public store) instead of letting it turn into `- ·`.
     - Keep initial bead note text backward-compatible: `"Images mirrored from the Bob task."` when all attachments are images, `"Attachments mirrored from the Bob task."` when any non-image attachment is present (preventing `manifest_mismatch` on in-flight image reservations during rollout!).
   - **Surgical link & URL sanitization (replacing blanket `_STRIPPED`):**
     - `mailto:`, `file://`, `obsidian://`, `[[mail/...]]`, and raw vault paths → always stripped / refused.
     - External `https://` / `http://` URLs & `[label](url)`:
       - Private bead store → preserve URL and label.
       - Public bead store → preserve public `https://` URLs that pass a host/credential/scanner hygiene check (blocking `localhost`, `127.*`, `10.*`, `192.168.*`, `*.local`, `*.ts.net`, `mail.google.com`, `docs.google.com`, `drive.google.com`, `user:pass@`, secret query params); when a URL is redacted, keep the clean Markdown label (`label`).
     - Inline wikilinks:
       - If target's `parent_chain` hits `config.private_sources` (on a public store) → redact.
       - If target task has a bound SASE bead in the destination project → rewrite to `bead:<id>`!
       - Otherwise → emit clean display text (`alias` or note stem, never raw `[[...]]` syntax or folder paths).
     - Update `harvest.py`'s `leaks_links` → `leaks_forbidden_links` so legitimate preserved `https://` URLs never trip intake, while `[[`, `![[`, `mailto:`, `file://`, `obsidian://`, and vault attachment paths still trip immediately.
   - **Managed link lines & SASE bead links:**
     - Render non-private `snapshot.relations` in a compact `Related:` section inside the quoted block (omitting any target whose `parent_chain` intersects `private_sources` on a public store).
     - In `sase_api.py` (`draft_in_store`): for every `LINKS` / `LINKED FROM` / `DEPENDS ON` target whose `resolved_agents` names a verified bead ID in the destination bead store, automatically attach a SASE typed artifact link (`related`, `supersedes`, `implements`, or `derives-from` matching SASE's closed relation registry, `origin="derived"`) inside the same draft commit!
3. **Uploaders & Claim (`store.py`, `claim.py`, `reactions.py`):**
   - Extend `HostUploader` and `bob-cli-117.1.2`'s `AgentUploader` to call `prepare_task_attachment_import` / `prepare_agent_task_attachment_import`.
   - Fix `store.py:327` (`_wire_from_stored`) to preserve actual `stored.mime_type` instead of defaulting to `"image/png"`.
   - Generalize `bob-cli-117.1.2`'s `claim_image_publish = gate` reminder in `claim.py` so it covers *all* private mirrored attachments (videos, clips, images) on public bead stores in `public_ok`.
   - Update `prompt.py:snapshot_text` to consume `snapshot.blocks` and `snapshot.attachments` so manual `#bob(...)` prompts share the same fidelity.

#### Phase 5 — `sase-bob` Verification, Privacy Proofs & Docs
Extend `tests/e2e/` (`privacy.py`, `real_sase_privacy.py`, `real_sase_claim.py`, `real_sase_blocks.py`) with real-binary source-backed proofs:
1. Synthetic `.mp4` video on a `public_ok` public bead (the `sase-21q` reproduction) → 🌐 public `video-1.mp4`, anonymously fetchable at `files/objects/sha256/xx/<sha>.mp4`, byte-identical, no `- ·` in description, local view path visible via `sase bead read`.
2. Synthetic `.mp4` via `sase bob claim` under an agent marker → 🔒 private `video-1.mp4` in `attachments-private`, zero bytes in public store, publish-gate reminder emitted.
3. Synthetic `file/clip-*.md` (clean vs. containing a synthetic credential) → clean clip attaches as 🌐 `clip-1.md`; secret-bearing clip refuses fail-closed before any upload!
4. Synthetic over-cap media (> `public_max_bytes`, ≤ `git_max_bytes`) & `.pdf` on a `public_ok` public bead → falls back to 🔒 private in `attachments-private`, zero bytes in public store.
5. Synthetic ISOBMFF `.heic` / `.avif` + `.svg` + image embedded on a requirement and title → correct MIME, inline `image-N.<ext>` preserved in title and req.
6. Synthetic task with nested reqs, req-attached note, custom drawer (`**The Goal**`), checklist inside drawer, fenced JSON code block, public `https://` URL, private `*.ts.net` URL, sibling bead wikilink, and `private_sources` target → exact structural fidelity in bead description + derived `related` link on bead + zero private marker leakage across public stores, logs, ledger, gates, and notifications.
7. Synthetic broken/missing embed & `![[private_note]]` transclusion → fails closed with typed hold reason, zero `- ·` creation.

---

## 7. Governing Decisions Cited

- **`bob-cli` decisions:** `decisions:task-block-anatomy`, `decisions:task-owned-sase-blocks`, `decisions:task-reqs-are-met-with-their-task`, `decisions:requirements-carry-their-birth-minute`, `decisions:task-deps-are-depends-on-links`, `decisions:drawers-keep-their-names`, `decisions:task-log-entries-are-stamped-at-write`, `decisions:bob-cli-releases-ride-a-daily-train`, `decisions:release-bumps-merge-back`.
- **`sase` decisions:** `decisions:rust-core-required`, `decisions:machine-link-writes-off-primary`, `decisions:project-labels-never-keys`, `decisions:single-turn-agents`, `decisions:host-owned-completion`, `decisions:handoffs-end-through-host-completion`, `decisions:guarded-recipes`, `decisions:check-full-is-explicit`, `decisions:global-install-is-human-only`.

---

## 8. Open Decisions for Bryan Before Planning

Before drafting the `/sase_plan` epic, four concrete policy choices deserve a quick confirmation:

1. **Public video authorization:** Should `bob_sase.public_ok` authorize public videos and secret-scan-`Clean` `file/clip-*.md` clips on host-dispatched public beads (recommended, matching `sase-20v`'s `public_images = existing`), or should videos require a separate opt-in list (e.g., `bob_sase.public_media_ok`)?
2. **Over-cap / opaque media (PDF, audio, >25 MiB video) on public beads:** Fall back to 🔒 private in `attachments-private` (recommended — avoids deadlocking dispatch and reuses `bob-cli-117.1`'s split visibility model), or refuse the dispatch?
3. **Public `https://` URLs on public beads:** Preserve clean public `https://` URLs through a host/credential/scanner filter (recommended — rescues 121 tech tasks), or keep stripping all URLs on public beads and preserve them on private beads only?
4. **Live post-claim sync:** Confirm keeping continuous Obsidian-to-bead edit syncing scoped to `^better-bob` (recommended) rather than folding it into `^fix-sase-bob`.
