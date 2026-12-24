# Using `##` Instead of `#sase` for Google Keep Agent Launches

> **Task:** `bob-cli-15x` (`sase_bob.md#^use-hash-hash-for-gkeep`)
> **Date:** 2026-12-24 · **Researcher:** `gem`
> **Repos explored:** `bob-cli`, `sase-bob`, `sase`, `sase-core`, `chezmoi`

## Executive Verdict

**Build it — with four justified adjustments.** Replacing `#sase` with `##` (and its native Google Keep label `#`) and anchoring the task/recipe split on `#+<project>` is a genuine ergonomic improvement that also fixes a real recipe-loss bug in today's `bob gkeep` tag parser.

However, implementing the requirements *literally* creates three concrete hazards — **accidental agent launches from Markdown `## Heading` lines**, **stray `##` tokens leaking into `sase` blocks**, and **a mismatch between the prose (`"##"`) and Google Keep's actual label name (`"#"`)** — and cannot safely turn arbitrary bare Keep labels into SASE macros without breaking `bob-cli`'s architectural boundary.

**Where the work lives:** almost entirely in **`bob-cli`** (primarily `src/native/gkeep/tags.rs`, plus small updates in `marks.rs`, `sync.rs`, `render.rs`, `cli.rs`, docs, tests, and a superseding decision record). **`sase-bob` needs zero code changes.** **`sase`** needs zero required changes for `#grill #plan` (they already analyze, compile, and expand cleanly), plus one optional small hardening fix for zero-width space parity with `sase-core`.

---

## 1. Forensic Diagnosis: What Actually Happened on 2026-12-24

Live evidence from the Bob vault, bead `bob-cli-15w`, and both screenshots (`image-1.png` and `image-2.png`) explains every requirement in `bob-cli-15x`:

### 1.1 The `bob-cli-15w` Failure (11:51 AM): Why `#grill #plan` Did Not Expand

Bead `bob-cli-15w` (`bob.md#^tailnet-project`, picked up 2026-12-24 11:51 EST) was launched from Google Keep minutes before `bob-cli-15x` was filed. Reading it via `bob agents requests --task bob#^tailnet-project -f json` and `sase bead read bob-cli-15w -f json` reveals two compounding failures:

1. **Keep labels named `#grill` and `#plan` produced `##grill ##plan` in note text.**
   - `bob-cli-15w`'s vault task has child bullet `- 🏷 #grill, #plan` and `sase_block`:
     ```text
     +bob-cli ##grill ##plan
     ```
   - Because Google Keep prepends `#` to a label's name when autocompleting via `#`, a label literally named `#grill` inserts `##grill` into `note.text`.
   - Verified empirically against installed `sase` and `sase-core`: `analyze_sase_block("+bob-cli ##grill ##plan", project="bob-cli")` returns **`macros=[]`, `plan_requested=False`**, and `process_macro_references("+bob-cli ##grill ##plan")` returns the string unchanged. All three macro lexers require start-of-line, whitespace, or opening punctuation directly before `#` (`sase-core/crates/sase_core/src/editor/macro_args.rs:584`, `sase/src/sase/macro/_parsing_references.py:34`, `sase/src/sase/macro/_processor_lexical.py:24`).
   - Result: `bob-cli-15w` silently launched as **`mode: direct`, `size: medium`** instead of `mode: plan`, `size: large`, with neither `#grill` nor `#plan` expanded.
2. **The unconsumed `#grill, #plan` Keep labels corrupted the bead's `bob_task` mirror.**
   - `bob-cli`'s `label_child()` (`src/native/gkeep/render.rs:435`) passes each Keep label through `escape_task_text()`, which escapes `#task` and `#agent`-family tags but leaves arbitrary `#foo` tags unescaped.
   - The vault received `- 🏷 #grill, #plan`, where `#grill` and `#plan` became live Obsidian tags.
   - `bob agents requests` (`src/native/agents/requests/parts.rs:285`) stripped those inline tags when building structured `parts`, turning the row into `- 🏷 ,` inside `bob-cli-15w`'s `bob_task`.

### 1.2 Screenshots `image-2.png` (12:13 PM) and `image-1.png` (12:14 PM): Google Keep's Real Mechanics

By 12:13 PM, Bryan had renamed his Keep labels to drop the extra leading `#`:

| Screenshot | Edited | Body text | Keep label chips (exact) |
| --- | --- | --- | --- |
| `image-2.png` | 12:13 PM | `foobar`<br>`- Some note..`<br><br>`#+sase #grill #plan` *(all three blue-underlined)* | `#`, `+sase`, `grill`, `plan` |
| `image-1.png` | 12:14 PM | `foobar`<br>`- Some note..`<br><br>`#+sase #grill #plan ##` *(`##` plain black text)* | `#`, `+sase`, `grill`, `plan` |

Three critical facts follow directly from these two screenshots:

1. **The Google Keep trigger label is literally `#` (single hash), not `##`.** Just as `#+sase` maps to label `+sase`, `#grill` to `grill`, and `#plan` to `plan`, Google Keep strips one leading `#` so `##` maps to label **`#`** — which also sorts first alphabetically (`#` < `+` < `g` < `p`) in Keep's label list.
2. **Google Keep mirrors typed hashtags into `note.labels` while keeping them in `note.text`.** Both on Web (shown in the screenshots) and on Android, selecting a label from `#` autocomplete keeps `#grill` and `#plan` in `note.text` *and* attaches `grill` and `plan` to `note.labels`. Adding a label via the Labels menu (as with `[#]` in `image-2.png`) attaches it to `note.labels` without adding text.
3. **Today's `bob-cli` (`tags.rs`) silently wipes out the recipe on `image-1.png` even if `##` replaces `#sase`.**
   - In `src/native/gkeep/tags.rs:378-409`, `main_group()` looks for a single contiguous whitespace-separated group holding every typed tag kind (`Sase`, `Project`). In `image-1.png`, `#grill #plan` separates `#+sase` from `##`, so no group holds both.
   - Next, `main_group()` filters out every kind that is also present in `note.labels` (`unlabeled`). Because Google Keep mirrored `#+sase` into label `+sase` and `[#]` is also a label, `unlabeled` is **empty**, so `main_group()` returns `Ok(None)`.
   - Line 321 (`None => task = note.content.clone()`) then leaves **`recipe = ""`** and dumps `#+sase #grill #plan ##` verbatim into the task's quoted notes — so `#grill` and `#plan` never enter the `sase` block and never expand!
   - Without label `#`, `main_group()` instead returns `TagProblemKind::Apart` (`"Put ## and #+sase together"`) and refuses to launch.

---

## 2. Critique of the Proposal

### 2.1 Is This a Good Idea?

**Yes.** The core direction solves real friction observed on day one of live use:

- **Faster and cleaner on mobile:** `##` (or tapping the top-sorted `#` label chip) beats `#sase`, and eliminates the awkward `#sase #+sase` repetition and Keep autocomplete collision when targeting the `sase` project.
- **Natural composition order:** Typing `#+project` first, then the recipe (`#grill #plan`), and deciding at the end (or via the `#` label chip) to arm an agent with `##` matches how thoughts are actually written on a phone.
- **Fixes a real bug in `tags.rs`:** Anchoring the split on `#+<project>` rather than a contiguous multi-tag group fixes the `unlabeled.is_empty() => Ok(None)` silent recipe-drop bug triggered by Google Keep's automatic hashtag-to-label mirroring.

### 2.2 Where a Literal Implementation Goes Wrong

#### Risk 1 (High): Bare `##` in Text Collides with Markdown H2 Headings (`## Heading`)

`tags.rs`'s `tag_words()` splits text on whitespace. Under a literal "allow `##` anywhere" rule, any Keep note with a Markdown H2 heading **and** a plain `#+project` routing tag:

```markdown
Refactor auth middleware #+bob

## Background
Old notes from last week...
```

would parse `"##"` as the agent trigger and **silently launch an agent** — potentially publishing the note to a public bead repo (`bob-cli`, `sase`, `dev`, `actstat`). That directly violates `decisions:keep-notes-launch-one-agent` (*"A launch cannot be taken back, so everything that might launch twice, or by accident, had to lose"*). Similarly, prose mentioning `##` before `#+bob` (e.g., `"Fix ## parsing\n#+bob"`) would misfire, and indiscriminately stripping `##` inside multi-line recipes would corrupt valid Markdown `## Details` headings inside a `sase` block.

**How to solve it without hurting Bryan's workflow:** Notice Bryan's own clarification in the task notes: *"In this context, 'anywhere' means that the Google Keep note might be labeled with `##` and not contain `##` in its text."* Combined with `image-1.png` (`#+sase #grill #plan ##`), we can allow the trigger in all practical positions while keeping Markdown H2 headings and pre-tag prose completely inert:

1. **As a Keep label (`#` or `##`)** — works anywhere on the note with zero `##` in text (`image-2.png`). Zero collision with Markdown headings.
2. **In text, as a non-heading `##` token** (not at line start followed by non-tag prose):
   - Anywhere **at or after `#+<project>`** (catches `image-1.png`: `#+sase #grill #plan ##`, `#+sase ## #plan`, `#+sase\n#plan\n##`), **or**
   - **Immediately adjacent before `#+<project>`** (or `#@<machine>` adjacent to `#+<project>`, catching `## #+sase #plan` and `## #@apollo #+sase`), **or**
   - **Standalone on its own line** (nothing else on that line, catching `##\nfoobar\n#+sase #plan`).

Under this rule, `## Background\n... #+bob` and `Fix ## parsing\n#+bob` are **never** triggers (they route cleanly to `bob.md` as ordinary tasks), and `## Details` inside a multi-line recipe is **never** stripped!

#### Risk 2 (High): Keep Label Name `#` vs `##`

The brief says *"labeled with `##`"*, while both screenshots show Google Keep stores the label as **`#`**. `Tag::from_label` must accept **both `"#"` and `"##"`** (just as it already accepts `"sase"`/`"#sase"` and `"+bob"`/`"#+bob"`), while `Tag::parse` on note text must accept **only `"##"`** (never bare `"#"`, which is a Markdown H1 heading).

#### Risk 3 (Medium): Stray `##` and `#@<machine>` Inside "All Text After `#+<project>`"

Verified empirically against installed `sase`:

- `analyze_sase_block("#grill #plan ##")` does not error, **but** `process_macro_references("#grill #plan ##")` leaves a literal trailing ` ##` in the agent's prompt.
- Worse, `process_macro_references("#research_swarm:: investigate this ##")` **swallows `##` into the `::` prompt argument** (`"investigate this ##"`).
- Worse still, `foobar\n#+sase ##` would emit a non-empty ```` ```sase ```` fence containing just `##` instead of omitting the empty fence.
- Likewise, `#@<machine>` placed beside or after `#+<project>` (`#+tailnet #@apollo #plan` or `#+tailnet #plan #@apollo ##`) must still set the fence's `@apollo` machine header and be stripped from the recipe body.

Therefore, after splitting at `#+<project>`, `bob-cli` must strip non-heading `##` trigger tokens and `#@<machine>` tags from the recipe (and adjacent `##`/`#@<machine>` from the tag group before `#+<project>`).

#### Risk 4 (Architectural): Label-Only Macros (`grill`, `plan` Only in `note.labels`, Absent from Text)

"Ensure that macros expand properly, which may or may not be Google keep labels" has two very different interpretations:

1. **Macros typed in the recipe text after `#+<project>`, whether or not Google Keep also recognizes them as Keep labels** (e.g., `#grill #plan` in `image-1.png`/`image-2.png` ARE Keep labels, while `#commit` or `#research_swarm(plan=true)` are NOT Keep labels).
   - **Works cleanly today in `sase`/`sase-bob` once `bob-cli` splits at `#+<project>` and strips `##`!**
   - In addition, `bob-cli` should suppress echoed Keep labels (`grill`, `plan`) from the rendered `- 🏷 ...` child bullet whenever `#<label>` already appears in the extracted recipe.
2. **Macros attached *only* as Google Keep labels (absent from `note.text`)**, e.g., body `foobar\n- Some note..` with Keep labels `#`, `+sase`, `grill`, `plan`.

We evaluated four ways to handle label-only macros:

| Approach | How it would work | Verdict |
| --- | --- | --- |
| **A. Macros live in recipe text (Recommended)** | Typed `#macro` tokens after `#+<project>` always enter the `sase` block whether or not Keep also makes them labels; echoed labels are dropped from `🏷`. Keep-label-only support stays scoped to sigiled control tags (`#`/`##`, `+project`, `@machine`). | **Best fit.** Zero SASE coupling in `bob-cli`, zero false-positive macro collisions, preserves macro order and arguments (`#research_swarm(plan=true)`, `#grill(opus)`, `%m:@xlarge`). |
| **B. `bob-cli` queries SASE's macro catalog** | `bob-cli` shells out to `sase macro list` to check which Keep labels are macros and prepends `#<label>` to the recipe. | **Reject.** Violates `decisions:task-owned-sase-blocks` (zero SASE imports in `bob-cli`); breaks on machines without `sase` (Mac `list`/`pull`); cannot know project-scoped macros without duplicating `sase-bob` routing; collides with ordinary Keep labels whose names match real SASE macros (`plan`, `file`, `git`, `fork`, `json`, `mentor`, `nvim`, `perf`). |
| **C. `sase-bob` promotes `- 🏷` labels at intake** | `bob-cli` leaves `- 🏷 grill, plan` on the task; `sase-bob` parses `🏷` and injects matching macros. | **Reject.** Violates `decisions:task-owned-sase-blocks`: the task's `sase` block stops being the single source of truth, quoted task notes become executable, same collisions with ordinary labels (`plan`, `file`, `git`), no ordering (`note.labels` is unordered), no args. |
| **D. `#`-prefixed Keep labels (`#grill`) or `bob/config.yml` allowlist** | Treat `#`-prefixed labels as macros, or list allowed macro labels in `bob/config.yml`. | **Reject as default.** `#`-prefixed labels break Keep's `#` autocomplete by inserting `##grill` (the exact `bob-cli-15w` bug!) and conflict with Bryan's backlog idea for `##recipe` syntax (`Add support for "sase recipes"`). A `bob/config.yml` list duplicates `sase.yml` and collides with Google Keep's 50-label account cap. |

**Recommendation on label-only macros:** Adopt **Approach A**. Keep's `#` autocomplete is already a great reason to maintain Keep labels for frequent macros (`grill`, `plan`) — it gives phone autocomplete *and* prevents mobile auto-capitalization (`#Plan` fails macro lookup because SASE macro names are case-sensitive!) — while keeping `#grill #plan` in `note.text` after `#+<project>` where `bob-cli` reads them cleanly.

### 2.3 Would I Take a Different Trigger Syntax?

Alternatives to `##` that avoid Markdown H2 collisions include `#go`, `#run`, `#ai`, `#bot`, or `#!`.

- `#!` **collides directly** with SASE standalone workflow syntax (`#!workflow`).
- `#go` / `#run` / `#bot` have zero Markdown collision, but lose `##`'s two-tap speed, still take more typing on mobile, and don't sort to the very top of Google Keep's label list like `#` does.
- Because the **placement + H2 guard** in §2.2 completely neutralizes Markdown `## Heading` collisions while preserving 100% of `image-1.png` and `image-2.png`, **`##` (with Keep label `#`/`##`) is the right trigger.**

---

## 3. Cross-Repository Audit Findings

Per the `sase_bob` instructions, we inspected `bob-cli`, `sase-bob`, `sase`, `sase-core`, and `chezmoi`.

### 3.1 `bob-cli` (Primary Implementation Target)

| File | Current behavior | Required change |
| --- | --- | --- |
| `src/native/gkeep/tags.rs` | `Tag::parse` matches `#sase`; `Tag::from_label` matches `sase`/`#sase`; `main_group` requires contiguous group and returns `Ok(None)` when all typed kinds are also labels; `recipe` keeps zero-width chars; `labels` drops only `Tag::from_label`. | Switch `Tag::Sase` → `Tag::Agent` (`##` in text, `#`/`##` in labels); anchor agent split on `#+<project>` (not multi-tag contiguity); apply non-heading/placement guard for `##`; strip non-heading `##` and `#@<machine>` from recipe; strip zero-width chars (`\u{200B}`–`\u{200D}`, `\u{FEFF}`) from recipe; suppress Keep labels echoed as `#<label>` in the recipe; update hints (`"## needs #+project"`, `"#@{name} needs ##"`). |
| `src/native/gkeep/marks.rs` | `SHAPES` regex matches `Put #\S+ and #\S+ together` (already matches `##` and `#@machine`). | Keep `Apart` shape if `#@machine` before `#+project` can still raise `Apart` (e.g. `Put #@apollo and #+bob together`), or simplify if `Apart` is retired; update proptest fixture `"Put #sase and #+bob together"`. |
| `src/native/gkeep/sync.rs` | Lines 557–560 emit `"#sase needs #+project"` and `"no #sase tag"` for `-i` / cleared problem notes. | Update to `"## needs #+project"` and `"no ## tag"`. |
| `src/native/gkeep/render.rs` | `label_child()` (lines 435–444) escapes `#task` and `#agent`-family tags, leaving other `#foo` labels as live Obsidian tags (causing `- 🏷 ,` in `bob-cli-15w`). | Escape leading `#` on tokens inside `label_child()` (e.g., `\#grill`) so Keep labels never become Obsidian tags or get stripped by `requests/parts.rs`. |
| `src/native/gkeep/route.rs` | `lead_rows()` emits `render_sase_fence_lines`, `launch_name()` prepends `+alias` unless recipe starts with `+` or `sase_project:` matches. | No structural changes needed; update unit tests from `#sase` to `##`. |
| `src/native/gkeep/cli.rs` | Help strings for `bob gkeep`, `pull`, `sync` mention `#sase`. | Update help text to `##` (and Keep label `#`), then run `just docs-gen`. |
| `docs/gkeep.md`, `docs/guides/launch-an-agent-from-your-phone.md` | Document `#sase` and contiguous tag group. | Update to `##` / `#` label, `#+<project>` split rule, Markdown H2 rule, and Keep macro label guidance (do not name macro labels with a leading `#`). |
| `tests/gkeep_*.rs`, `tests/cli/gkeep_*.rs` | Tests in `gkeep_list.rs`, `gkeep_pull_routes.rs`, `gkeep_sync.rs`, `cli/gkeep_drill.rs`, `cli/gkeep_queue.rs` use `#sase`. | Update existing tests and add dedicated coverage for `image-1.png`, `image-2.png`, H2 headings, echoed macro labels, zero-width spaces, `#@machine` placement, and `#`-prefixed label escaping. |
| `sase/memory/decisions/` | `decisions:keep-notes-launch-one-agent` codifies `#sase` and the contiguous tag group. | Write a new decision record superseding `decisions:keep-notes-launch-one-agent` in part (via `/sase_memory_write`), then run `sase memory init`. |

### 3.2 `sase-bob` (No Changes Required)

- Verified across `src/bob_sase/sase_block.py`, `intake.py`, `claim.py`, `prompt.py`, `docs/dispatch.md`:
  - `sase-bob` never reads Google Keep directly and never sees `#sase` or `##`. It only consumes `bob agents requests` schema 3 (`sase_block` + `machine`).
  - Pass 1 (`analyze_sase_block(..., include_macros=False)`) resolves `+project` overrides; Pass 2 (`include_macros=True`) resolves `#grill`, `#plan`, `#research_swarm`, etc., deriving `mode: "plan"`, `size: "large"`, and `output_stores: ("beads", "agents", "plans", "primary")` for `#grill #plan`.
  - No `sase-bob` code or contract changes are needed.

### 3.3 `sase` and `sase-core` (No Required Changes; Two Findings Worth Noting)

Verified empirically using `analyze_sase_block`, `compile_sase_block_task_prompt`, and `process_macro_references`:

1. **`#grill #plan` and `+sase #grill #plan` already work end-to-end.**
   - `compile_sase_block_task_prompt` strips leading `+sase`, emits `#bd/work_task:<id>` + `#grill #plan`, sets `is_planner=True`, and `process_macro_references` expands both `#grill` (from `~/.config/sase/sase.yml`) and `#plan` (from `sase/default_config.yml`).
2. **Real discrepancy found: zero-width spaces (`\u{200B}`) before `#macro`.**
   - `sase-core`'s `macro_ref_re` (`crates/sase_core/src/editor/macro_args.rs:584`) matches `(?:^|[\s\(\[\{"']|[^\x00-\x7F])`, so `analyze_sase_block("\u200b#grill #plan")` **sees** `grill`.
   - Python's `MACRO_PATTERN` (`src/sase/macro/_processor_lexical.py:24`) and `MACRO_REFERENCE_PATTERN` (`src/sase/macro/_parsing_references.py:16`) only match `(?:^|(?<=\s)|(?<=[(\[{\"']))`, so `process_macro_references("\u200b#grill #plan")` **fails to expand `\u200b#grill`**.
   - Stripping zero-width chars (`\u{200B}`–`\u{200D}`, `\u{FEFF}`) from Keep recipes in `bob-cli` fixes this at the Keep boundary immediately; optionally aligning `sase` Python or `sase-core` can be filed separately.
3. **Unrelated footnote on `#grill(<model>)`:** Bare `#grill` has `sets_model=False` (fine), but `#grill(opus)` sets `sets_model=True` in `sase-core/crates/sase_core/src/editor/sase_block/analyze.rs:304` because `grill`'s `models` input has `type: model` — even though `grill` configures the *reviewer* model, not the author's model. That causes `work_sase_block.py` to omit `dispatch.default_model` (`@xlarge`) or reject `%m:@xlarge #grill(opus)`. Out of scope for Keep, but worth a separate follow-up bead if Bryan uses `#grill(<model>)` in `sase` blocks.
4. **Case sensitivity:** SASE macro names are case-sensitive (`#GRILL` / `#Plan` produce an `unknown_macro` *warning*, not an error, so `sase-bob` does not refuse them and they go unexpanded). Using lowercase Keep labels (`grill`, `plan`) avoids mobile auto-capitalization.

### 3.4 `chezmoi` (Comment-Only Cleanup)

- `home/dot_config/bob/config.yml:133` has a comment mentioning `#sase #+project`. Update it to `## #+project` (or Keep label `#`) once rolled out; no functional config change is needed (`gkeep.sync: on` stays as-is).

---

## 4. Summary of Justified Adjustments to Requirements

| # | Original requirement | Recommended adjustment | Why |
| --- | --- | --- | --- |
| 1 | Keep note labeled with `##` | Accept **both `#` and `##`** in `note.labels`; accept **only `##`** in note text | Both screenshots (`image-1.png`, `image-2.png`) prove Google Keep creates label `#` (stripping one `#`), not `##`. Requiring `"##"` in `note.labels` would break `image-2.png`. Bare `#` in text must stay a Markdown H1 heading. |
| 2 | Allow `##` "anywhere" | Allow label `#`/`##` with no `##` in text, OR non-heading `##` in text at/after `#+<project>`, immediately adjacent before `#+<project>`/`#@<machine>`, or standalone on its own line. Never treat Markdown `## Heading` or pre-tag prose `##` as a trigger. | Prevents accidental launches (and public bead leaks) when a plain `#+bob`-routed note contains a Markdown `## Notes` heading or prose mentioning `##`. Covers 100% of `image-1.png`, `image-2.png`, and `## #+sase` workflows. |
| 3 | All text after `#+<project>` is the `sase` block | Split at `#+<project>` (extending across adjacent `##` / `#@<machine>`), then **strip non-heading `##` tokens and `#@<machine>` tags** from the recipe and strip zero-width chars (`\u{200B}`–`\u{200D}`, `\u{FEFF}`). Keep Markdown `## Heading` lines inside multi-line recipes intact. | Verified empirically: leaving `##` in the recipe pollutes the prompt and gets swallowed into trailing `::` macro arguments (`#research_swarm:: ... ##`). Keeping `#@<machine>` working preserves `decisions:machine-owns-agent-request`. |
| 4 | Macros expand whether or not they are Keep labels | Keep macros in the recipe text after `#+<project>` (works identically for Keep-labeled `#grill #plan` and unlabeled `#commit` / `#research_swarm(...)`). Suppress echoed Keep labels from `- 🏷 ...`. Do **not** auto-promote bare label-only chips (`grill`, `plan` absent from text). Also escape `#` in `label_child()` (`render.rs`). | Preserves `bob-cli`'s SASE-agnostic boundary (`decisions:task-owned-sase-blocks`), avoids collisions with ordinary Keep labels (`plan`, `file`, `git`, `fork`), and eliminates both `- 🏷 grill, plan` clutter and the `bob-cli-15w` `- 🏷 ,` bug. |
| 5 | *(Unstated: double-hash labels like `#grill`)* | Warn via a `TagProblem` (e.g., `Rename Keep label "#grill" to "grill"`) when `note.labels` has `#<name>` and the recipe contains `##<name>` — instead of silently rewriting `##<name>` → `#<name>`. | Catches the exact `bob-cli-15w` failure loudly in the Keep note title without silently rewriting `##name` (which would conflict with future `##recipe` syntax). |

---

## 5. Recommended Solution

### 5.1 Exact `tags.rs` Parsing Rules

1. **Token recognition:**
   - **In `note.labels`:**
     - `"#"` or `"##"` → `Tag::Agent`
     - `"+<name>"` or `"#+<name>"` (valid `is_route_token(name)`) → `Tag::Project(name)`
     - `"@<name>"` or `"#@<name>"` (valid `is_route_token(name)`) → `Tag::Machine(name)`
   - **In joined text (`title`, `body`, checklist `items`):**
     - `#+<name>` (whole word, valid `is_route_token`) → `Tag::Project(name)`
     - `#@<name>` (whole word, valid `is_route_token`) → `Tag::Machine(name)`
     - `##` (whole word) → `Tag::Agent` **iff it is NOT a Markdown H2 heading** (i.e., NOT at the start of a line — ignoring leading spaces/tabs — followed by non-whitespace text on that line that is not a Keep tag `##` / `#+name` / `#@machine`).
2. **Project resolution & validation:**
   - Deduplicate `projects` (from text + labels) case-insensitively.
   - If `projects.len() > 1` → `TagProblemKind::TwoProjects`.
   - Find the split anchor when `projects.len() == 1`: the **first** `#+<project>` token in text (if any), extended over immediately adjacent (whitespace-only gap) `#+<same>`, `##`, and (when agent) `#@<machine>` tokens.
3. **Agent trigger detection (`agent: bool`):**
   - `true` if `note.labels` has `Tag::Agent` (`#` or `##`), **OR**
   - `true` if a non-heading `##` appears:
     - inside or after the split anchor (at/after `#+<project>`), **or**
     - standalone on its own line anywhere in the note, **or**
     - (when there is no `#+<project>` in the note at all, so `Plain` still produces the `"## needs #+project"` hint) anywhere as a non-heading `##`.
   - Notice: a `##` embedded mid-prose *before* `#+<project>` (e.g., `"Fix ## parsing\n#+bob"`) or as an H2 heading (`"## Notes\n... #+bob"`) does **not** set `agent = true`!
   - If `projects` is empty → `TagRead::Plain { agent, hint }` with `"## needs #+project"` when `agent`, else `"#@{machine} needs ##"` if a `#@machine` is present.
4. **Machine validation (when `agent == true`):**
   - Deduplicate `machines` (from labels + non-prose text positions: inside/after the split anchor, or standalone on its own line). If `machines.len() > 1` → `TagProblemKind::TwoMachines`.
   - If a `#@<machine>` appears only in text *before* `#+<project>` (not adjacent, not a Keep label) → `TagProblemKind::Apart` (`"Put #@apollo and #+bob together"`), preserving safety against prose mentions.
5. **Task and recipe extraction:**
   - **When `agent == false` (plain `#+<project>` routing):** unchanged! Cut the `#+<project>` group out of the text; everything around it is the task; `recipe = ""`.
   - **When `agent == true` and `#+<project>` appears in text:**
     - `task` = `text.before(anchor.start)` (also removing any standalone-line `##` that appeared before `anchor.start`!).
     - `recipe` = `text.after(anchor.end)`, then:
       - Remove any non-heading `##` tokens and `#@<machine>` tokens from `recipe` (closing horizontal gaps cleanly and dropping lines that become blank at the edges while preserving inner formatting and Markdown `## Heading` lines).
       - Strip zero-width characters (`\u{200B}`–`\u{200D}`, `\u{FEFF}`) from `recipe`.
     - If `is_blank(&task)`, derive title via `recipe_name(&recipe)` (existing behavior).
   - **When `agent == true` and `#+<project>` is ONLY a Keep label (absent from text):**
     - `task` = full `note.content` (minus any standalone-line `##` or `#@<machine>` if typed).
     - `recipe = ""`.
6. **Double-hash Keep-label safety check (when `agent == true`):**
   - For any unconsumed label starting with `#` (e.g. `#grill`, where the rest is `[A-Za-z_][A-Za-z0-9_/]*`), if `recipe` contains the whole-word/callable token `##<rest>` (e.g. `##grill`), return a new `TagProblemKind::DoubleHashLabel` with title `Rename label "#grill" to "grill"` and hint `Keep adds a second # to labels starting with # · rename it so #grill expands`.
7. **Echoed-label suppression & label escaping:**
   - Drop from `task_note.labels`:
     - Any label matching `Tag::from_label` (when active for this note: `#`/`##`, `+project`, and `@machine` when `agent`).
     - When `agent == true`, any label `L` (trimmed, case-insensitive) that already appears as `#<L>` (followed by end/whitespace/`(`/`:`/`+`) in `recipe`!
   - In `render.rs::label_child()`, escape `#` at token starts so remaining Keep labels never become live Obsidian tags or collapse into `- 🏷 ,`.

### 5.2 Concrete Truth Table

| Input (text + Keep labels) | `agent` | Task | Machine | `sase` block | Remaining `🏷` |
| --- | --- | --- | --- | --- | --- |
| `image-2.png`: `foobar\n- Some note..\n\n#+sase #grill #plan` · labels `["#", "+sase", "grill", "plan"]` | `true` | `foobar` / `- Some note..` | default | `#grill #plan` | *(none)* |
| `image-1.png`: `foobar\n- Some note..\n\n#+sase #grill #plan ##` · labels `["#", "+sase", "grill", "plan"]` | `true` | `foobar` / `- Some note..` | default | `#grill #plan` | *(none)* |
| `foobar\n#+sase #grill #plan ##` · labels `["+sase", "grill", "plan"]` *(no `#` label)* | `true` | `foobar` | default | `#grill #plan` | *(none)* |
| `foobar\n#+sase #grill #commit ##` · labels `["#", "+sase", "grill"]` *(`#commit` not a Keep label)* | `true` | `foobar` | default | `#grill #commit` | *(none)* |
| `foobar\n#+tailnet #plan #@apollo ##` · labels `["+tailnet", "plan"]` | `true` | `foobar` | `apollo` | `+Tailnet #plan` | *(none)* |
| `foobar\n## #+sase #plan` · labels `[]` | `true` | `foobar` | default | `#plan` | *(none)* |
| `foobar\n- note` · labels `["#", "+sase", "work"]` *(labels only)* | `true` | `foobar` / `- note` | default | *(omitted — empty)* | `🏷 work` |
| `foobar\n#+sase #plan\n\n## Details\nCheck X` · labels `["#", "+sase", "plan"]` | `true` | `foobar` | default | `#plan\n\n## Details\nCheck X` | *(none)* |
| `## Summary\nFix bug\n#+bob` · labels `["+bob"]` *(Markdown H2, no `#` label)* | **`false`** | `## Summary` / `Fix bug` | none | *(none — plain routed task)* | *(none)* |
| `Fix ## bug\n#+bob` · labels `["+bob"]` *(prose `##` before `#+bob`, no `#` label)* | **`false`** | `Fix ## bug` | none | *(none — plain routed task)* | *(none)* |
| `bob-cli-15w`: `Rename...\n#+bob-cli ##grill ##plan` · labels `["#", "+bob-cli", "#grill", "#plan"]` | `true` | *(problem)* | — | *(blocked: `⚠️ Rename label "#grill" to "grill"`)* | — |
| `https://example.com #+dev` · labels `[]` | `false` | *(URL clip under `dev`)* | none | *(none)* | *(none)* |
| `https://example.com #+dev ##` · labels `[]` | `true` | `https://example.com` *(task, never clip)* | default | *(omitted — empty)* | *(none)* |

### 5.3 Implementation Plan & Rollout

| Step | Repo | Scope | Size |
| --- | --- | --- | --- |
| 1 | `bob-cli` | Update `tags.rs`, `marks.rs`, `sync.rs`, `render.rs`, `cli.rs`, unit/integration/proptest suites, and `docs/gkeep.md` + `docs/guides/launch-an-agent-from-your-phone.md` (+ `just docs-gen`). Commit as `feat(gkeep)!:` per `decisions:bob-cli-releases-ride-a-daily-train`. | medium |
| 2 | `bob-cli` | Record a new decision record superseding `decisions:keep-notes-launch-one-agent` (via `/sase_memory_write` + `sase memory init`). | small |
| 3 | `chezmoi` | Update comment in `home/dot_config/bob/config.yml` and verify `bob` is upgraded on **athena, apollo, and the Mac** together (`scripts/dev/bob-host-currency`). | small |
| 4 *(optional)* | `sase` | File follow-up task beads via `/sase_new_task` for: (a) aligning Python `MACRO_PATTERN` with `sase-core` on `\u{200B}`, and (b) `sets_model` false positive on `#grill(<model>)`. | small |

**Rollout note:** Update `bob` on both **athena** and the **Mac** before using `##` on live notes. While `gkeep.sync: on`, an older `bob` on the Mac running `bob gkeep pull` will not recognize `##` (or Keep label `#`) as an agent tag and would pull a waiting note as an ordinary task before athena's 5-minute `bob gkeep sync` picks it up. Already-queued or launched notes are unaffected because receipts in `.bob/gkeep/imports/` decide their state.

### 5.4 Open Questions for Bryan (With Defaults)

1. **Label-only macros:** Is it fine that macros must be typed in the recipe text after `#+<project>` (whether or not Keep turns them into labels, as in `image-1.png` and `image-2.png`), rather than attached solely via Keep's Labels menu? *Default: yes — preserves `bob-cli`'s SASE-agnostic boundary and avoids label collisions.*
2. **Hard cutover from `#sase` to `##`:** Retire `#sase` immediately (no dual support)? *Default: yes — `#sase` just shipped yesterday, receipts protect already-queued notes, and dropping `#sase` avoids accidental triggers on notes mentioning `#sase`.*
3. **`##<name>` with a `#<name>` Keep label (`bob-cli-15w`):** Warn loudly in the Keep note title (`⚠️ Rename label "#grill" to "grill"`) or leave it alone? *Default: warn loudly — prevents silent `direct`-mode launches without conflicting with future `##recipe` syntax.*
