# Agent Status-Recommendation Notes on `sase_blog_zettel`: Critique, Design, and Implementation

> **Research question:** How should we add a concise, justified, evidence-linked agent recommendation note (target `status`, blog fit/placement) to every `sase_blog_zettel` record note — leaning on `sase_blog_zettel_anchor_fold_triage.md` and staying compatible with future `#hide` support on record `## Notes` bullets? Plus an independent critique of whether this plan is a good idea, what adjustments are justified, and whether a different approach is better.

## Bottom Line

**The plan is conditionally good — if we shrink it to a single-agent, single-line, atomic batch and fix four hidden traps first.**

Putting the triage recommendation directly inside each record note solves a genuine workflow bottleneck: today, triaging 73 seeds in Obsidian (`[n` / `]n` + `=` on the Record Card) forces constant context-switching against a 9-page PDF, and your own Dec 7 annotations show you plan to triage in **multi-sitting section groups** (`sase_blog#^tasks-groups`) while pausing on playbook shorthand (*"What is the 'host note' and 'cross-section section'?"*). Putting plain-English placement and claim-fix cues at the point of decision turns Obsidian into a zero-alt-tab triage surface while keeping every `status:` change 100% human-owned.

**However, implementing the plan literally as described has four major flaws:**

1. **Meta-work / procrastination risk.** All **73/73** records are still `status: seed` after two research swarms, a playbook, and a reading-edition PDF. Running *another* 5-agent swarm (`sase_blog#^agent-zettel-notes`) or blocking triage on `#hide` (`sase_blog#^add-support-new`) risks spending hours of engineering to avoid a 45-minute human decision pass.
2. **Input drift and bugs in the Dec 6 triage report.** The vault already diverged from `sase_blog_zettel_anchor_fold_triage.md`: a **73rd record** (`the_auto_directive`) landed on Dec 7, your Dec 7 annotations pivot the worked example to the **tracks/subtracks epics** (`^tracks-subtracks`) and flag **Future Work** differently (`^mark-future-records`), and the Dec 6 verdict sheet itself misfiles `agent_control_flow` under `Folds` even though four other folds lean on it as their host.
3. **Voice pollution & Album Track bloat.** Only **28 of 73** records currently have a `## Notes` section (31 short human bullets total). Appending verbose multi-bullet AI notes across all 73 records turns `## Notes` ~70% machine-authored and bloats `tracks/status/seed.md`, `tracks/section/what.md`, `bob ref create` PDFs, and critically `tracks/status/anchor.md` (your whole-essay read test) until `#hide` ships.
4. **A subtle `bob-cli` write constraint.** Live dry-runs against `bob-cli` reveal that `bob capture` **refuses bare `#hide`** on record notes (`record_marker_unsupported`) and **never decodes `\#hide` on `- ` bullet lines** — it decodes `\#hide` → `#hide` **only on the parent line** of an update item (`<text> \#hide @sase_blog_zettel/<stem>`). Meanwhile, `bob records update -n` accepts literal `#hide` with no escaping, but only updates one flat bullet on one record per invocation (73 separate runs). **Neither writer can produce a nested bullet carrying `#hide` today.**

**Recommended solution:** Run **one single-agent synthesis pass** (not a 5-agent swarm) that merges `sase_blog_zettel_anchor_fold_triage.md` with your Dec 7 annotations and `the_auto_directive`, renders **one tight, verdict-tiered, single-line bullet tagged `#hide`** per record (explicitly spelling out host anchor, any `section:` move, verified claim fix, and clickable evidence), validates the entire 73-item draft in **one `bob capture --dry-run --no-clip`** call, writes all 73 records atomically with one shared timestamp via `bob capture --no-clip`, and runs `bob albums sync` once. Do **not** wait for `#hide` to start triaging. *(If you would rather finish all 73 records in one 30-minute sitting with zero AI prose ever touching your vault, Section 4 also lays out a strong alternative: a consent-based interactive CLI triage runner.)*

---

## 1. Critique of the Plan

### What Is Genuinely Right About This Idea

- **Eliminates split-screen friction across multi-sitting triage.** Your Dec 7 task `^tasks-groups` (*"Create tasks for groups of sections!"*) confirms you intend to triage in chunks rather than memorizing a 9-page PDF in one sprint. In Obsidian, Record Cards (`=`) and `[n` / `]n` already walk `sase_blog_zettel` grouped by `section` (`walk_by: section`). Having the verdict right below the Record Card turns each record into a self-contained decision card: read claim + note → press `=` → pick status (and `section` if moving) → press `]n`.
- **Directly answers your Dec 7 annotation confusion.** On Page 3 of `ref/chat/sase_blog_zettel_anchor_fold_triage`, you highlighted *"write the host note and any cross-section section"* and asked: *"What is the 'host note' and 'cross-section section'?"* In the album schema (`sase_blog_zettel.md`):
  - **Host note:** Every `fold` record requires a dated note in `## Notes` naming the **host anchor** whose 100–300 word beat absorbs its 1–3 sentences (`fold`: *"name that host in a dated note at triage"*).
  - **Cross-section `section:` move:** Every `fold` must share its host anchor's `section:` value (`section`: *"a fold shares its host's section"*), so folding e.g. `what_came_before` (currently `section: intro`) into `research_swarms` (`section: how_i_use_sase`) requires moving `section` from `intro` → `how_i_use_sase`. There are **18 such cross-section moves** implied by the Dec 6 triage report (17 folds + moving anchor `why_a_tui` from `what` → `tui`). Putting the exact instruction in plain words on each affected record removes all ambiguity.
- **Preserves human ownership of editorial status.** Consistent with Bob's consent-first design (`decisions:unblocked-tasks-are-offered`, `decisions:task-decay-is-one-ladder`), agents propose and justify while you explicitly flip `status:` and `section:` via `=`.
- **Carries durable dictation prep on surviving records.** Knowing *which host beat* a fold feeds, *what job* it plays there (opener, proof, bridge, compact list), *which screenshot or episode* backs it, and *which factual bug in the claim* needs fixing stays useful when you dictate the post — it is not pure throwaway triage metadata.

### Six Real Traps & Weaknesses

#### Trap 1: The Meta-Work Factory Risk (Strategic)
Look at the timeline in `~/bob/sase_blog.md` and `sase_blog_zettel`:
- **Dec 3–4 (65 seeds):** Claims Review swarm (`ref/chat/sase_blog_zettel_claims_review`).
- **Dec 5–6 (70 → 72 seeds):** Anchor/Fold Playbook + 5-researcher Anchor/Fold Triage swarm (`ref/chat/sase_blog_zettel_anchor_fold_triage`) + Reading Edition PDF (`ref/notes/sase_blog_zettel_261206`).
- **Dec 7 (73 seeds):** Still **73/73 `status: seed`** — plus a 73rd seed (`the_auto_directive`), this 5-researcher swarm on adding triage notes (`^agent-zettel-notes`), and a blocked `bob-cli` feature task to add `#hide` bullet filtering (`^add-support-new`).

**Honest critique:** You already have ~95% of the editorial intelligence needed to triage all 73 records. Every additional round of meta-tooling delays writing prose. Any implementation here must take **minutes, not hours**, require **zero new `bob-cli` code before running**, and immediately unblock manual triage.

#### Trap 2: Voice Pollution, Track Bloat, and Instant Staleness
An audit of all 73 live files in `~/bob/sase_blog_zettel/*.md` shows how clean the album is today:
- **28/73 records** have a `## Notes` section (**31 top-level bullets**, 1 nested bullet, 100% dated in your own voice).
- **45/73 records** have **no `## Notes` section at all** (just frontmatter + walk line).
- Only **1 record** (`skills_should_be_procedural_memories`) has any other heading (`## Draft`).

Writing an agent note to all 73 records has three concrete side effects:
1. **Your album's `## Notes` becomes ~70% machine prose** (73 agent bullets vs. 31 human bullets), cutting against `sase_blog_zettel.md`'s own summary (*"one claim per record, in my own voice"*).
2. **Every track and PDF reading edition absorbs all 73 notes until `#hide` ships.** `bob albums sync` (`src/native/albums/track_render.rs:868–887`) and `bob ref create` (`src/native/albums/projection.rs:557–612`) project the full record body verbatim (stripping only the walk line, redundant H1, empty `## Notes`, and legacy `## Source`). Adding 73 rich notes roughly doubles `tracks/status/seed.md` (currently 650 lines / 29 KB) and `tracks/section/what.md` (503 lines / 21 KB) — and worst of all, **pollutes `tracks/status/anchor.md`**, which the playbook designates as the clean top-to-bottom whole-essay read test right after triage.
3. **Status-recommendation text goes stale the second you act on it.** Once you flip `status: seed` → `anchor` (or override a recommendation from `later` to `fold`), a permanent note reading *"Recommend changing status to `later`"* becomes misleading residue unless hidden or deleted.

#### Trap 3: Stale Input Drift & Bugs Inside `sase_blog_zettel_anchor_fold_triage.md`
Comparing the Dec 6 triage report against the live Dec 7 vault exposed **four divergences** and **internal report bugs** that a blind transcription would copy into your records:

| Discrepancy | Verified Dec 7 State | Impact on Notes |
| --- | --- | --- |
| **Record #73 missing from report** | `the_auto_directive.md` created `2026-12-07T10:46:31-0500` (`section: macros`). Linked ref `ref/chat/auto_directive_status` shows safety half shipped, human usage fell **76% → 2%** (74% now epic workers), config profiles never started. | Must be triaged fresh — recommend **📎 Fold** into `plan_mode_is_a_gate` (rule-answered gate clause; move `macros → gate`) or **⏭️ Later**, with claim tightened to four built-in host-checkpoint policies. |
| **Worked-example pivot** | Page 9 highlight (`^h-77736fa39e33`) → task `^tracks-subtracks`: *"Use tracks and subtracks epics to create new how_i_use_sase record!"* | Do **not** cite `project-cancel` as the settled worked example on `how_i_use_sase` / `areas_of_responsibility` / `commit_tags` notes; align with tracks/subtracks epics (or note both). |
| **Future Work conflict** | Page 4 highlight (`^h-d62686c09744`) → task `^mark-future-records`: *"Mark all future records as 'Fold'!"* | Directly conflicts with the triage report (3 Fold / 5 Later / 2 Cut across the 10 `future` records) **and** with the album schema (a `fold` needs a host anchor in v1 and shares its host's `section:`, while `future` has zero anchors). Needs explicit reconciliation before/inside those 10 notes. |
| **`agent_control_flow` misfiled as Fold** | Listed under `### Folds` (line 215) with job *"Macros beat host — as host it's the section's one beat"*, while 4 folds (`alternations`, `the_wait_directive`, `layers_of_prompt_management`, `evals`) fold into it. | Under the schema and playbook (*"hosts are anchors"*), `agent_control_flow` **must** be recommended as **⚓ Anchor** (giving **15 existing anchors + 1 new = 16**, **39 folds**, **12 Later** [report's tally says `~11`], **6 Cut** = 72 + `the_auto_directive` = 73). |
| **Orphan / split folds in report** | `inspired_by_the_sase_paper` and `swes_build_the_software_factory` fold into `intro` prose (no anchor host in `intro`); `beads_and_birds` folds into another fold (`plans_that_scale`); `remote_machines`, `five_layers_of_yaml`, `types_of_tokens`, `host_owned_completion` carry split/conditional verdicts. | Notes must name one clear primary recommendation, name `[[sase_blog_contents]]` intro prose explicitly for the two `intro` folds, and flag the exact decision condition on split cards. |

#### Trap 4: Running a "Research Swarm" to Write Vault Notes Is Overkill
`sase_blog.md#^agent-zettel-notes` says *"Have Research Swarm add a note to each Zettel..."* You already spent a 5-researcher swarm + lead synthesis yesterday to build `sase_blog_zettel_anchor_fold_triage.md`. Spinning up another 5-agent swarm to re-judge 73 cards burns tokens unnecessarily (ironic beside `out_of_tokens`), produces five conflicting note styles, and cannot safely write to `~/bob` concurrently. A **single agent** synthesizing the consolidated report + the small Dec 7 delta is faster, cheaper, deterministic, and guarantees one consistent voice and format across all 73 records.

#### Trap 5: Uniform Requirements Over-Serve Cuts/Laters and Under-Serve Anchors/Folds
Asking for the exact same four elements *(status, justification, evidence link, where/how it fits)* on every card mismatches what you actually need per verdict:
- **Cut (6) & Later (12):** "Where/how it fits" is *"it doesn't (cut / defer to X post)."* Forcing a multi-clause note and an artificial evidence link onto TOC glue (`sase_is_many_abstractions`) adds noise.
- **Anchor (15) & Fold (39):** Here the *missing* requirement is the **verified claim-rewrite punch list** from `sase_blog_zettel_anchor_fold_triage.md` (15 records with verified factual bugs — e.g. `plan_gates_have_five_outcomes` says `accept` instead of `approve` and omits the tale-vs-epic distinction; `a_gate_never_blocks_an_agent` needs staged-handoff wording; `the_fork_macro` conflicts with `decisions:agents-sync-publish-only`). The triage report says *"fix the claim in the same sitting as its status"* — omitting those fixes from the triage notes wastes the exact sitting where you have the Record Card open.

#### Trap 6: Broken Link & Circular-Evidence Pitfalls in Obsidian
An audit of `~/bob` turned up four concrete linking traps:
1. **No heading links into `ref/chat/...` notes.** `~/bob/ref/chat/sase_blog_zettel_anchor_fold_triage.md` contains only `# Title`, `![[task]]`, and `## Highlights` (your 5 highlights) — **not** the report's markdown headings. Writing `[[ref/chat/sase_blog_zettel_anchor_fold_triage#Anchors]]` creates a **broken heading link** in Obsidian. Valid targets are `[[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]` (opens the ref note) or `[[lib/chat/sase_blog_zettel_anchor_fold_triage.pdf#page=9|triage p.9]]` (opens the PDF at the exact page).
2. **`research:202612/...` artifact refs are dead text in Obsidian.** Always link vault paths (`[[ref/...]]`, `[[img/...]]`, `[[sase_blog_zettel/<host>]]`, `[[sase_blog_contents]]`) or verifiable HTTPS URLs (e.g., GitHub commits/docs, `https://sase.sh/...`).
3. **Three screenshots named in the triage report are NOT in `~/bob/img/` yet.** Checked live against `~/bob/img/`: `20260616_140429.png` (auto-retry), `20260802_144938.png`–`144951.png` (prompt layers), `20260824_141701.png` (audited reads), and `20261206_095016.png` (wip-vs-waiting) **exist** in `~/bob/img/` and can be linked as `[[img/...]]`. By contrast, `20260616_115015.png` (`%wait`), `20260619_214831.png` (alternations), and `20260624_074728.png` (single-turn/finalizers) still live only in `~/tmp/screenshots/` — linking them as `[[img/...]]` would create unresolved links; mention their `~/tmp/screenshots/` filename in backticks instead.
4. **Citing the triage report on all 73 records is provenance, not primary evidence.** A note should link **primary evidence** whenever a factual/empirical claim drives the verdict (e.g., `[[ref/chat/auto_directive_status]]`, `[[ref/chat/footprint_feature_usage_tracking]]`, `[[ref/chat/wip_vs_waiting]]`, `[[ref/papers/beyond_the_agent_harness]]`, `[[ref/chat/sase_blog_anchor_fold_playbook]]`, commit `55c2f49f`, or the July launch post) and cite `[[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]` cleanly as provenance — never fabricating an "evidence link" for a pure editorial judgment.

---

## 2. Proposed Adjustments to the Requirements

Every adjustment below is explicitly called out against your original prompt so you can accept or reject each one individually:

| # | Original Requirement | Proposed Adjustment | Justification |
| --- | --- | --- | --- |
| **A1** | *"Have Research Swarm add a note..."* (`sase_blog.md`) | Use **one single-agent synthesis pass** leaning on `sase_blog_zettel_anchor_fold_triage.md`, plus targeted fact-checking only for Dec 7 deltas (`the_auto_directive`, annotations, link verification). | Avoids re-spending 5x swarm tokens on already-synthesized triage and guarantees uniform format + atomic write. |
| **A2** | Same 4 items on every record | Use **verdict-tiered templates**, strictly **one single-level bullet** per record (≤ ~280 chars; shorter 1-liners for `later`/`cut`). | Prevents AI walls of text, satisfies `bob-cli`'s single-line `#hide` write constraint, and puts detail where dictation actually needs it. |
| **A3** | Status + justification + evidence + blog fit | **Add two high-value fields on affected records:** (1) explicit **`section:` move** (for all 18 cross-section moves) and (2) **`Fix:`** claim-rewrite cue (for the 15 verified claim bugs). | Resolves your Page 3 confusion directly and ensures factual bugs are fixed in the same `=` sitting as status triage. |
| **A4** | *"a link to evidence of some sort"* on every record | Separate **primary evidence** (clickable vault `[[ref/...]]`/`[[img/...]]`, host `[[sase_blog_zettel/...]]`, or verified URL) from **triage provenance** (`[[ref/chat/sase_blog_zettel_anchor_fold_triage\|triage]]`); skip fake links on pure editorial cuts. | Keeps every link real, clickable in Obsidian, and non-circular; avoids broken `#Heading` or missing `img/` links. |
| **A5** | Add `#hide` support later to hide these notes | **Append `#hide` at write time** (using a uniform `🤖 **Triage → ...**` prefix) and **do not block triage on building `#hide`**. | Zero 73-file re-tagging pass later; notes stay visible in tracks right now (since `#hide` is inert today) and disappear automatically the instant `#hide` ships. |
| **A6** | Lean on `sase_blog_zettel_anchor_fold_triage.md` | **Correct 4 Dec 7 divergences** before writing: promote `agent_control_flow` to Anchor, triage `the_auto_directive` fresh, reflect tracks/subtracks worked example, and reconcile `^mark-future-records`. | Prevents writing advice into your vault that already contradicts your own Dec 7 decisions or schema rules. |
| **A7** | Implicit one-off write | Enforce **idempotency**: check for an existing `🤖 **Triage →` bullet before appending so re-runs never duplicate 73 notes into 146. | Safe retries if you adjust the `future` or worked-example decisions and regenerate. |

---

## 3. Comparing Implementation Approaches ("Would You Take a Different Approach?")

Before committing to vault-wide notes, it is worth weighing five genuinely distinct ways to get from 73 seeds to a triaged album:

| Approach | How It Works | Vault Churn | Obsidian `[n`/`]n` UX | Handles Multi-Sitting? | Track / PDF Impact Before `#hide` | Best When... |
| --- | --- | --- | --- | --- | --- | --- |
| **Option A: Split-pane triage now** | Open record note beside triage PDF (or a 1-page cheat sheet); press `=` and `]n` through all 73. | **0 files** | Medium (two panes / alt-tab) | Okay (requires tracking place) | None (tracks stay 100% clean) | You have 45 uninterrupted minutes right now and want zero AI text in `~/bob`. |
| **Option B: Single-line `#hide` bullet in `## Notes` (Recommended)** | One agent builds a validated 73-item `bob capture` batch (parent-line `\#hide`), writes atomically, runs `bob albums sync`. | 73 files (+1 bullet each) | **Excellent** (zero alt-tab, inline links & hover previews) | **Excellent** (tracks progress per section group) | Temporary bloat until `#hide` ships; auto-clears after | You want multi-sitting Obsidian/tablet triage, inline evidence previews, and persistent dictation cues. |
| **Option C: Dedicated `## Agent Triage` section** | Use `bob capture` bold header `- **Agent Triage**` to put recommendations in their own H2 section; delete the section via script after triage. | 73 files (+new H2 each) | Good (foldable with `za`; clean separation from `## Notes`) | Excellent | **Still projects into tracks & PDFs** (`track_render.rs` keeps all H2s except empty `## Notes` / `## Source`) | You want clean post-triage deletion without ever implementing `#hide` — though it adds a second body section convention to records. |
| **Option D: Interactive CLI triage runner** | A ~100-line Python script over `bob records show`/`update` walks each section group, shows claim + recommendation + evidence + proposed fix, and lets you press `[a]ccept / [c]hange / [e]dit / [s]kip`. | **Only human-approved edits** (`status`, `section`, host note, claim fix) | N/A (terminal, not Obsidian; no hover previews) | Good (resumes on remaining `status: seed`) | **Zero AI noise** (only real human host notes land) | You want the fastest total wall-clock time (~25–35 min) and want status + section move + claim fix + host note applied in **one keystroke** per card. |
| **Option E: Frontmatter fields (`recommended_status`, etc.)** | Add temporary schema fields to `sase_blog_zettel.md`. | Schema + 73 files + later removal | Clutters Record Card & `.base` | Good | Leaks into meta lines & album index | **Reject.** Violates album schema minimalism and forces two schema migrations. |

### Honest Trade-Off: Option B vs. Option D

If I were optimizing purely for **minimum time to a published blog post and cleanest vault**, I would seriously consider **Option D** (an interactive terminal triage script that shows each seed's claim, recommendation, justification, evidence, and proposed claim rewrite, then runs `bob records update` with your exact status, `section:` move, clean host note, and fixed claim in one keypress — leaving **zero** AI scaffolding in `~/bob` and eliminating 73 manual `=` edits plus 15 manual claim-typo edits).

However, **Option B beats Option D on three things your workflow demonstrably values**:
1. **Obsidian-native reading and link inspection.** Hover-previewing `[[ref/chat/auto_directive_status]]`, `[[img/20261206_095016.png]]`, or a host zettel `[[sase_blog_zettel/plan_mode_is_a_gate]]` before deciding is effortless in Obsidian and absent in a terminal.
2. **Multi-sitting, section-grouped cadence (`^tasks-groups`).** Your own vault tasks show you prefer reviewing sections in chunks on desktop/tablet rather than grinding through a 73-item CLI prompt loop.
3. **Compatibility with your planned `#hide` workflow (`^add-support-new`).** Option B gives you an immediate, real-world test corpus for `#hide` without blocking triage on building `#hide` first.

**Recommendation:** Adopt **Option B** with the seven adjustments in Section 2 — and keep **Option D** in reserve for the **claim-fix + cross-section move** step (or if you want to bulk-approve your 9 pre-picked anchors + 4 unanimous cuts up front to shrink manual triage from 73 → 60 records).

---

## 4. Technical Deep Dive: `bob-cli` Write Mechanics & `#hide` Forward-Compatibility

Every detail below was verified directly against `bob-cli`'s Rust source and tested live via `--dry-run` against `~/bob/sase_blog_zettel/`.

### Writer Comparison: `bob capture` vs. `bob records update`

| Capability | `bob capture --no-clip` (parent-line update) | `bob capture --no-clip` (`- ` bullet lines) | `bob records update -n` |
| --- | --- | --- | --- |
| **Batch atomicity** | **All 73 records in 1 guarded transaction** (`write_staged_files_guarded`), all-or-nothing rollback | Same (1 guarded transaction) | **1 record per CLI call** (73 separate runs; partial state on mid-batch failure) |
| **Shared timestamp (`dated_notes: true`)** | **Yes** — one clock read across all 73 records | Yes | No — minute can roll over mid-loop |
| **Writes literal `#hide` tag?** | **Yes, via `\#hide` escape** (`decode_title_escapes` in `src/native/capture_language/record.rs:1122–1150` decodes `\#` → `#` on parent line) | **No!** Bare `#hide` exits 2 (`record_marker_unsupported`, `record.rs:1419–1433`); `\#hide` writes a literal backslash `\#hide` | **Yes, bare `#hide`** (bypasses capture marker lexer) |
| **Nested child bullets + `#hide`?** | **No** (parent-line note always has `children: Vec::new()`, `src/native/capture_record.rs:904–912`) | **No** (`refuse_record_markers` rejects `#hide` on child bullets too) | **No** (`-n` constructs flat `RecordNoteInput::bullet` only, `src/native/records/cli.rs:828–833`) |
| **SASE sigils (`%wait`, `%auto`, `#fork`)** | Safe when wrapped in backticks (verified live); bare `%foo`/`#foo` refused | Same | 100% literal (no escaping needed) |
| **Album index & walks** | Guards `sase_blog_zettel.md` preimage; notes-only updates never churn index or walk lines | Same | Same (per invocation) |
| **Refreshes tracks / git commits?** | **No** — run one `bob albums sync` afterward (`decisions:album-tracks-are-stored-projections`) | No | No |

**Key takeaway:** Keeping each agent note as **one single-level bullet** is not just good editorial hygiene — it is the **only shape** that lets us write `#hide`-tagged notes across all 73 records in **one atomic, preimage-guarded `bob capture` transaction** using today's `bob-cli` without bypassing `bob` via raw file edits.

*Live-verified command shape (exit 0 on dry-run against `~/bob`):*

```text
🤖 **Triage → 📎 Fold** (host: [[sase_blog_zettel/agent_control_flow]], keep `section: macros`). `%wait` is the canonical fold archetype from [[ref/chat/sase_blog_anchor_fold_playbook]]; July post covered syntax, so link it and attach `20260616_115015.png`. ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). \#hide @sase_blog_zettel/the_wait_directive
```

Produces cleanly in `sase_blog_zettel/the_wait_directive.md`:

```markdown
## Notes

- *2026-12-07 12:11* — 🤖 **Triage → 📎 Fold** (host: [[sase_blog_zettel/agent_control_flow]], keep `section: macros`). `%wait` is the canonical fold archetype from [[ref/chat/sase_blog_anchor_fold_playbook]]; July post covered syntax, so link it and attach `20260616_115015.png`. ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). #hide
```

*(Note: `bob records check sase_blog_zettel` and `bob records tidy sase_blog_zettel -d` both pass cleanly with 0 errors and 0 warnings on `## Notes` bullets containing `#hide`, emojis, wikilinks, and backticks; `#hide` is ignored by all task/freshness scanners because `has_hide_tag` in `src/native/capture_dependency_tasks.rs:515` runs only on `#task` checkbox lines.)*

### Forward-Compatibility Notes for Future `#hide` Support (Informational)

Implementing `#hide` is out of scope here, but four code facts directly affect how we format today's notes so they work seamlessly when you build `^add-support-new`:

1. **One shared projection hook covers both tracks and PDFs.** `record_chrome` in `src/native/albums/projection.rs:557–612` is shared by both Album Tracks (`src/native/albums/track_render.rs:868–887`) and Album/Track/Record PDF Reading Editions (`src/native/highlights_ref/note_snapshot/album_projection.rs`). Filtering `#hide` bullets in that shared body projection cleans both tracks and future `bob ref create` snapshots automatically.
2. **Collapse empty `## Notes` after `#hide` filtering.** Because **45 of 73** records have *no* human notes today, hiding their sole `#hide` bullet will leave an empty `## Notes` heading unless empty-section stripping (`strip_empty_notes_sections`) runs *after* `#hide` removal rather than before (today `track_render.rs:869` strips empty `## Notes` *before* `record_chrome`).
3. **Allow `#hide` in `bob capture` record bullets when implementing `#hide`.** Today `refuse_record_markers` (`src/native/capture_language/record.rs:1419–1433`) rejects `#hide` in record capture bullets; exempting `#hide` (while keeping task-type markers refused) will make manual `#hide` note capture ergonomic later.
4. **Obsidian Tag Pane namespace trade-off.** Reusing `#hide` mixes 73 record bullets with hidden `#task`/`#prj` rows in Obsidian's Tag Pane and `tag:#hide` searches. That is harmless to `bob` (which never treats record bullets as tasks) and keeps one memorable tag name across the vault, but is worth knowing up front.

### End-to-End Lifecycle

```mermaid
---
title: "How do 73 seeds move from triage report to clean tracks?"
accTitle: "Triage note write, manual review, and future hide lifecycle"
accDescr: "Single-agent synthesis merges the Dec 6 triage report with Dec 7 vault drift, validates a bulk capture dry-run, writes all 73 hide-tagged notes atomically and syncs tracks, supports manual Obsidian triage, and clears tracks once the proposed hide filter ships."
config:
  flowchart:
    rankSpacing: 14
    nodeSpacing: 18
    wrappingWidth: 260
---
flowchart TD
  SYN["`**1. Single-agent synthesis**<br/>Dec 6 report (72) + Dec 7 delta (73rd + annotations)`"]
  DRY{{"`**Dry-run passes?**`"}}
  FIX["`**Repair draft**<br/>Escape sigils or broken links`"]
  WRITE["`**2. Atomic capture + album sync**<br/>73 parent-line notes with hide tag; refresh tracks`"]
  TRI["`**3. Manual Obsidian triage**<br/>Walk records, pick status, move section, fix claim`"]
  HIDE["`**4. Proposed #hide filter**<br/>Strip hidden bullets + empty Notes in projection.rs`"]
  CLEAN["`**Clean tracks and PDFs**<br/>Anchor read test free of AI scaffolding`"]

  SYN --> DRY
  DRY -->|No| FIX
  FIX --> DRY
  DRY -->|Yes| WRITE
  WRITE --> TRI
  TRI -.->|"once #hide ships"| HIDE
  HIDE -.-> CLEAN

  classDef focus fill:#E8F1FB,stroke:#3B78C2,stroke-width:1.5px,color:#0F2E52
  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef proposed stroke-dasharray:5 3

  class SYN,WRITE,TRI focus
  class DRY,FIX decision
  class HIDE,CLEAN outcome
  class HIDE proposed
  class CLEAN proposed
```

*One single-agent synthesis reconciles the Dec 6 report with Dec 7 vault changes, writes all 73 `#hide`-tagged single-line notes in one atomic `bob capture` batch, refreshes tracks for multi-sitting Obsidian triage, and clears tracks automatically once the proposed `#hide` filter lands in `projection.rs`.*

---

## 5. Concrete Note Specification & Worked Examples

### Verdict-Tiered Single-Line Format

Every note begins with a deterministic prefix (`🤖 **Triage → <emoji> <Status>**`) so it is visually unmistakable from your own-voice bullets, machine-detectable for idempotency, and ends with `#hide`:

- **Anchor (`⚓ Anchor`):**
  `🤖 **Triage → ⚓ Anchor** (<keep or move section>; hosts: <host links or role>). <1-sentence why it earns a 100–300w beat + where in spine>. [Fix: <claim fix>.] Evidence: <primary link(s)> ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). #hide`
- **Fold (`📎 Fold`):**
  `🤖 **Triage → 📎 Fold** (host: [[sase_blog_zettel/<host>]], <keep section OR move section: old → new>). <1-sentence role & 1–3 sentence fit inside host>. [Fix: <claim fix>.] Evidence: <primary link(s)> ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). #hide`
- **Later (`⏭️ Later`):**
  `🤖 **Triage → ⏭️ Later** (<target future post>). <1-sentence why it leaves v1>. [Salvage: <1-clause detail to move if any>.] Evidence: <primary link if empirical> ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). #hide`
- **Cut (`✂️ Cut`):**
  `🤖 **Triage → ✂️ Cut**. <1-sentence reason (unprovable / contradicts July / TOC glue)>. [Pre-cut: <quote/clause to rescue if any>.] ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). #hide`

*(For a record you accept as `📎 Fold`, you can either leave this `#hide` bullet as-is if you don't need a separate unhidden host bullet in tracks, or — if you want the host visible on `tracks/status/fold.md` after `#hide` ships — add a tiny unhidden `Host: [[sase_blog_zettel/<host>]]` bullet or strip `#hide` after removing the triage prefix.)*

### Worked Examples Across All Key Cases

1. **Anchor — fixing the Dec 6 report's misfiled macros host (`agent_control_flow`):**
   > `- *2026-12-07 12:15* — 🤖 **Triage → ⚓ Anchor** (keep `section: macros`; hosts [[sase_blog_zettel/alternations]], [[sase_blog_zettel/the_wait_directive]], [[sase_blog_zettel/layers_of_prompt_management]], [[sase_blog_zettel/evals]]). Sole Macros beat: link July launch post for syntax and argue *why* deterministic prompt control flow matters. Fix: `deterministicly` → `deterministically` and use present tense. Evidence: [[ref/chat/sase_blog_anchor_fold_playbook]] + [[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]. #hide`

2. **Cross-section Fold — spelling out the move plainly (`what_came_before`):**
   > `- *2026-12-07 12:15* — 🤖 **Triage → 📎 Fold** (host: [[sase_blog_zettel/research_swarms]], **move `section`: `intro` → `how_i_use_sase`** to match host). Merge your personal progression (linking July's tmux story) into `research_swarms`'s single SWE-journey ladder instead of claiming universal "standard stages." Fix: "starting to attempting" → "starting to adopt." Evidence: [[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]. #hide`

3. **Fold with verified factual claim fix (`plan_gates_have_five_outcomes`):**
   > `- *2026-12-07 12:15* — 🤖 **Triage → 📎 Fold** (host: [[sase_blog_zettel/plan_mode_is_a_gate]], keep `section: gate`). Concrete inline example right after the gate-anatomy sentence in the Gates beat. **Fix:** option is `approve` (not `accept`) and 5 outcomes apply to **tale** plans only (epics have 3: approve/reject/feedback). Evidence: `notification-gates.md:89-92` + [[ref/chat/plan_gates_in_gate_algebra]] ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). #hide`

4. **Record #73 — new Dec 7 record absent from Dec 6 report (`the_auto_directive`):**
   > `- *2026-12-07 12:15* — 🤖 **Triage → 📎 Fold** (host: [[sase_blog_zettel/plan_mode_is_a_gate]], **move `section`: `macros` → `gate`** — or **⏭️ Later**). New Dec 7 record not in triage report: illustrates the "or rule answers" half of Gates, but human usage fell 76% → 2% (now 74% epic workers) and config profiles never started. Fix: narrow claim to four built-in host-checkpoint policies (never questions or shell limits). Evidence: [[ref/chat/auto_directive_status]]. #hide`

5. **Future Work record — flagging the `^mark-future-records` tension honestly (`goals`):**
   > `- *2026-12-07 12:15* — 🤖 **Triage → ⏭️ Later** (roadmap/v2 post; note your Dec 7 `^mark-future-records` task considered `fold`, but `future` has no host anchor in v1). Only 5 recorded uses ever and reads as roadmap sprawl beside an "out of tokens" close; if folded instead, attach 1 clause to [[sase_blog_zettel/out_of_tokens]] (`close`). Evidence: [[ref/chat/footprint_feature_usage_tracking]] + [[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]. #hide`

6. **Concise Cut (`sase_is_many_abstractions`):**
   > `- *2026-12-07 12:15* — 🤖 **Triage → ✂️ Cut**. Unanimous (5/5) cut: table-of-contents glue rather than a disputable claim; `[[sase_blog_contents]]` headings already do this job. ([[ref/chat/sase_blog_zettel_anchor_fold_triage|triage]]). #hide`

---

## 6. Recommended Solution & Execution Plan

### Pre-Flight: Settle 3 Decisions (2 Minutes) Before Running the Agent

1. **Future Work (`^mark-future-records`):** Confirm whether the 10 `future` records should follow the triage report's **3 Fold / 5 Later / 2 Cut** split (recommended — obeys the schema rule that folds need a v1 host anchor and keeps v1 tight) or be forced into `fold` (which requires naming a v1 host for each).
2. **Worked-example anchor (`^tracks-subtracks`):** Confirm you want the notes on `areas_of_responsibility`, `commit_tags`, and `research_swarms` to reference the **tracks/subtracks epics** worked example (and create that new anchor record in `how_i_use_sase` as part of triage, or keep `project-cancel` as backup).
3. **Optional time-saver:** Decide whether to **bulk-apply** your 9 pre-picked anchors and 4 unanimous cuts up front via a reviewed `bob records update` script (shrinking manual Obsidian triage from 73 → 60 cards), or keep all 73 as `seed` with recommendation notes and flip every one manually via `=`.

### Execution Steps (Single Agent, ~10 Minutes End-to-End)

1. **Build the 73-record manifest** in one single-agent turn from:
   - `research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md` (72 records),
   - `~/bob/sase_blog_zettel/*.md` (all 73 live stems, current `section:`, existing `## Notes`),
   - Bryan's Dec 7 annotations (`bob ref show ref/chat/sase_blog_zettel_anchor_fold_triage -c -f markdown`),
   - `ref/chat/auto_directive_status` (for record #73 `the_auto_directive`), and
   - Verified `~/bob/ref/` and `~/bob/img/` paths (no unverified `[[img/...]]` or broken `#Heading` links).
2. **Enforce automated pre-write checks on the generated draft:**
   - **Coverage:** Exactly 73 items matching all 73 live stems in `~/bob/sase_blog_zettel/*.md` (0 missing, 0 extra).
   - **Idempotency:** Skip (or flag) any record already containing `🤖 **Triage →`.
   - **Schema consistency:** Every `📎 Fold` names either an Anchor host (`[[sase_blog_zettel/<host>]]`) or `[[sase_blog_contents]]` intro prose, and explicitly states `keep section: <x>` vs `move section: <old> → <new>`. `agent_control_flow` is recommended as `⚓ Anchor`.
   - **Link & length audit:** Every `[[...]]` target resolves to an existing file in `~/bob` (no `#Heading` links into `ref/chat/` shells, no `~/tmp/` paths inside `[[...]]`); every bullet stays on one line and ends with `\#hide @sase_blog_zettel/<stem>`.
3. **Preview all 73 updates atomically with zero writes:**
   ```bash
   bob capture --dry-run --no-clip < triage_notes_draft.txt
   ```
   Confirm exit 0, `73/73`, decoded `#hide` on every planned bullet, and zero `record_marker_unsupported` refusals.
4. **Apply atomically, validate, and sync tracks once:**
   ```bash
   bob capture --no-clip < triage_notes_draft.txt
   bob records check sase_blog_zettel
   bob records tidy sase_blog_zettel -d
   bob albums sync
   bob albums check
   ```
5. **Triage immediately — do not wait on `#hide`:** Walk `sase_blog_zettel` in Obsidian by section group (`^tasks-groups`) using `[n` / `]n` + `=` (updating `status`, any `section:` move, and any `Fix:` claim rewrite in the same gesture). Run `bob albums sync` after each sitting. Build `#hide` support (`^add-support-new`) afterward (or right before your `tracks/status/anchor.md` whole-essay read test) — because every triage bullet already carries `#hide`, all 73 vanish from tracks and future PDF editions with **zero cleanup pass**.

---

## Sources & Verification Provenance

- **Audited artifact reads:** `research:202612/sase_blog_zettel_anchor_fold_triage/sase_blog_zettel_anchor_fold_triage.md`, `research:202611/sase_blog_zettel_album_guide.md`.
- **Audited SASE memory reads:** `roster:decisions`, `roster:glossary`, `sase_artifacts.md`, `cli_rules.md`, `decisions:album-choices-carry-descriptions`, `decisions:album-fields-carry-descriptions`, `decisions:album-subtracks-nest-by-choice-parent`, `decisions:album-tracks-are-stored-projections`, `decisions:cabinets-absorb-catalogs-at-render-time`, `decisions:prose-notes-are-owned-prose`, `decisions:task-block-anatomy`, and glossary strands `record-note`, `record-card`, `album-note`, `album-track`, `note-bullet`, `cabinet`, `prose-note`.
- **Read-only vault inspection (`bob query`, `bob ref show`, `bob records`, `bob albums`):** All 73 files in `~/bob/sase_blog_zettel/*.md`, `~/bob/sase_blog_zettel.md`, `~/bob/sase_blog_zettel.base`, `~/bob/sase_blog.md`, `~/bob/sase_blog_contents.md`, `~/bob/lib/chat/sase_blog_anchor_fold_playbook.md`, `~/bob/ref/chat/sase_blog_zettel_anchor_fold_triage.md`, `~/bob/ref/chat/auto_directive_status.md` + source, `~/bob/ref/notes/sase_blog_zettel_261206.md` + source, generated tracks in `~/bob/sase_blog_zettel/tracks/`, and `~/bob/img/` inventory.
- **`bob-cli` source & live dry-run checks:** `src/native/capture_language/record.rs`, `src/native/capture/record_note.rs`, `src/native/capture_record.rs`, `src/native/records/cli.rs`, `src/native/records/render.rs`, `src/native/records/notes_section.rs`, `src/native/records/note_stamp.rs`, `src/native/records/check.rs`, `src/native/albums/track_render.rs`, `src/native/albums/projection.rs`, `src/native/capture_dependency_tasks.rs`, `docs/records.md`, `docs/reference/plugins/record-card.md`, `docs/reference/plugins/track-card.md`, plus live `bob capture --dry-run --no-clip` and `bob records update -d` tests.
- **Mermaid figure verification:** Rendered with `@mermaid-js/mermaid-cli@12.0.0` under the Highlights PDF-mirroring config (`605.4 × 996 px`, fit scale `89.6%`) and visually inspected from PNG.
