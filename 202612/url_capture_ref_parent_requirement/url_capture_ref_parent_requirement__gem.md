# Requiring a Target Area or Project for URL Reference Captures

> **Research query:** Should we complete `^require-target-file-for-url-capture` in `~/bob/bob.md` — requiring an `@foo` target area/project for URL captures from the capture panel while letting Google Keep continue using `[[gkeep_inbox]]`? Critique the plan, call out justified requirement adjustments, and recommend the best implementation.

## Bottom Line

**Verdict: Yes — require a non-inbox area or project parent for reference URL captures, with six justified adjustments.**

Empirical vault evidence strongly supports the goal. Bryan almost never uses `mac_inbox.md` intentionally (0 intentional tasks out of ~2,951 root-note task additions in the last 30 days), and `bob ref create` already requires `-P/--parent` across 419 recent ingests. The single capture-panel URL reference ingested in the last 52 days (`ref/blogs/letter.md` on 2026-12-09) slipped into `mac_inbox.md` by accident — even though Bob Mac Capture *already ships* an auto-opening **File under** picker (`f51cdc18`) — triggering a 5-file reparent churn and this very task two minutes later.

The existing **File under** picker failed for five concrete structural reasons, most notably that `mac_inbox` is preselected at row 0, typing to filter corrupts the URL instead of filtering routes, and a fast `↩` beats the dry-run subprocess. Simply patching the inline list will not close those holes, and enforcing the rule *only* in Swift would violate `decisions:mac-capture-is-a-thin-client`.

**Recommended architecture:** Enforce the parent requirement in **`bob capture` itself** (covering both Bob Mac Capture and the CLI while leaving `bob gkeep pull` completely untouched on `gkeep_inbox`), run **offline library dedupe before requiring a parent** so already-known links stay openable with `⌃↩`, refuse **all inbox notes** via Bob's canonical `is_inbox_note` predicate, and replace Bob Mac Capture's broken inline **File under** list with a **Return-triggered filterable Route Picker Card** (reusing the `CaptureInboxRouteChoiceCard` / `RefsReparentCard` pattern) that splices Bob-supplied ` @<route>` offsets and submits cleanly.

---

## 1. Empirical Evidence & Incident Reconstruction

### What happened on 2026-12-09

Vault git history in `~/bob` reconstructs the exact three-minute sequence behind `^require-target-file-for-url-capture`:

| Time (EST) | Vault commit | What happened |
| --- | --- | --- |
| `07:39:19` | `73879ef7a` | `bob gkeep pull` ingested `ref/podcasts/apparently_anthropic_just_solved_math.md` under `gkeep_inbox.md` (expected mobile flow). |
| `07:47:24` | `5e481e724` | `bob ref jobs run` ingested `ref/blogs/letter.md` (`https://interoperable-context.org/en/letter`) under **`mac_inbox.md`** (`parent: "[[mac_inbox]]"`, `![[mac_inbox#^ref-letter]]`). |
| `07:48:30` | `484f533e0` | Bryan linked `[[mac_inbox#^ref-letter]]` as `inspired by [[gkeep_inbox#^ref-apparently-anthropic-just-solved-math]]`. |
| `07:49:32` | `0ae041b15` | **One minute later**, Bryan captured `Start requiring @foo token with URL captures! [type:: FIX] ^require-target-file-for-url-capture` into `bob.md`. |
| `07:50:35` | `116f053ca` | Bryan captured `Link to [[mac_inbox#^ref-letter]] from memory section?!` into `sase_blog.md`. |
| `07:50:56` | `cdd2101aa` | Bryan moved `^ref-letter` from `mac_inbox.md` to `sase_blog_v1_draft.md`, rewriting **5 files** (`gkeep_inbox.md`, `mac_inbox.md`, `ref/blogs/letter.md`, `sase_blog.md`, `sase_blog_v1_draft.md`). |
| `08:36–08:37` | `f5cec755c`, `36a747924` | Bryan narrowed the task to *"from the capture panel!"* and added the note keeping `[[gkeep_inbox]]` for Google Keep. |

Note the wording evolution between `07:49` and `08:37`: *"from the capture panel"* was added specifically to **contrast desktop capture with mobile Google Keep**, not to create a policy split between Bob Mac Capture and CLI `bob capture`.

### Live vault census (`~/bob`, 2026-12-09)

- **Reference library composition (1,494 `ref/**/*.md` notes):** Only **3** (`0.2%`) currently carry an inbox parent (`ref/chat/muse_reply_card_follow_skips_workflow_agents.md` in `mac_inbox`, `read` from Oct 10; `ref/podcasts/apparently_anthropic_just_solved_math.md` and `ref/podcasts/trump_voters_explain_why_they_like_democrats_now.md` in `gkeep_inbox`, `read`/`abandoned`). Across the vault's entire history, only **2** distinct `#ref` reading tasks have ever been written to `mac_inbox.md` (Oct 10 and Dec 9).
- **52-day ingest breakdown (since 2026-10-18 ingest-at-birth `5848c39`):**
  - `bob ref create` (already requires `-P/--parent` since `e6aa7a49` on 2026-10-09): **419** ingests (mostly chats/notes plus 7 web/paper/book URLs — all with explicit parents).
  - `bob gkeep pull`: **5** URL ingests (all landed in `gkeep_inbox`).
  - `bob ref jobs run` (from `bob capture` / capture panel): **1** ingest (`ref/blogs/letter.md` on Dec 9 — landed in `mac_inbox`).
- **30-day desktop capture habit (`2026-11-09`–`2026-12-09`):** Out of ~2,951 task lines added across root-level vault notes, `gkeep_inbox.md` received 88 and `mac_inbox.md` received **3** total — two accidental `complete --help` CLI invocations from `athena` and `^ref-letter` on Dec 9. **Zero** tasks were intentionally filed to `mac_inbox.md` in 30 days.
- **Live `bob capture-targets` inventory (109 targets):**

| `capture-targets` kind | Count | Real destination vs inbox |
| --- | ---: | --- |
| `inbox` | 1 | `mac_inbox` (inbox) |
| `area` | 17 | **13 real areas** (`abby`, `body`, `cash`, `dev`, `family`, `fun`, `gtd`, `gtd_daily`, `job`, `kelly`, `love`, `recur`, `vacation`) + **4 inbox files** (`inbox`, `gkeep_inbox`, `gmail_inbox`, `meet_inbox`) |
| `project` | 45 | 45 open projects (e.g., `bob` aka `bob-cli`, `sase`, `sase_blog`, `sase_blog_v1_draft`) |
| `notebook` | 38 | Holds notes only (`decisions:notebook-routes-write-notes`) |
| `record` | 8 | Albums (hold records, never tasks) |

That `area` row exposes a subtle trap: `capture_targets.rs:523-595` marks **only** `mac_inbox` as `kind: "inbox"`. The other four inbox files carry `type: "[[area]]"` and `parent: "[[inbox]]"` (or `inbox.md` itself), so they arrive with `kind: "area"`. Only `is_inbox_note` (`src/native/task_complete/successors.rs:425`) identifies all five accurately.

---

## 2. Why the Existing `File under` Picker Failed

In October 2026 (`research:202610/ref_tasks_move_into_parent_notes/ref_tasks_move_into_parent_notes.md`, adjustment J3), Bob Mac Capture added an auto-opening **File under** picker (`bob-mac-capture` commit `f51cdc18`) specifically to nudge bare URLs toward a parent while keeping `mac_inbox` as a soft fallback. Code inspection reveals **five defects** that make accidental `mac_inbox` landings almost inevitable:

1. **`mac_inbox` is preselected at row 0 — and self-reinforces.**
   `CaptureRefFileUnder.orderedTargets` (`Sources/CaptureCore/CaptureRefFileUnder.swift:113-116`) puts `lastUsedParent` first and `mac_inbox` immediately after it. When `lastUsedRefParent` is unset — or was `mac_inbox` — `mac_inbox` sits at index 0. Pressing `⌘↩` or `⌃↩` triggers `acceptCompletionThenSubmitAndOpen` (`CaptureKeyCommandRouter.swift:868-885`), which silently splices ` @mac_inbox` and submits immediately. Double-pressing `↩` does the same. Worse, `rememberRefParent` (`CapturePanelModel.swift:28135-28147`) persists `"mac_inbox"` into `UserDefaults`, locking `mac_inbox` at row 0 for every subsequent URL capture.
2. **`File under` cannot be filtered by typing.**
   Unlike `CaptureInboxRouteChoiceCard` or Bob Refs' `Change Parent` card (both of which focus a dedicated `CapturePickerFilterField`), `File under` is synthesized as an inline completion list at `(end, end)` (`CapturePanelModel.swift:28055-28091`) while focus stays in the URL text editor. If the user pastes a URL, sees the 63-row **File under** list, and types `sase` out of muscle memory from every other Bob picker, those letters append directly onto the URL (`https://.../lettersase`), corrupting the link and dismissing the list.
3. **Fast `↩` races past `File under`.**
   `maybeAutoOpenFileUnder` fires only after the debounced `bob capture --dry-run` settles (`CapturePanelModel.swift:25821`). Normal paste-and-go muscle memory (`⌘V`, `↩`) enters `submit()` before dry-run finishes; `submitAfterCurrentAnalysis` waits for `capture-parse` (`analysisTask`), not for `File under`, and dispatches the bare URL straight to `mac_inbox`.
4. **Batches and `Esc` silently fall back to `mac_inbox`.**
   `CaptureRefFileUnder.shouldAutoOpen` requires `itemCount == 1` (`CaptureRefFileUnder.swift:51`), so pasting two or more bare URLs never opens `File under` and queues all of them under `mac_inbox`. Pressing `Esc` dismisses the list and caches `fileUnderDismissedURL` (`CapturePanelModel.swift:11099-11101`), after which `↩` silently queues under `mac_inbox`.
5. **All five inbox notes leak into `File under` and `@` completion.**
   `CaptureRefFileUnder.eligibleTargets` accepts `["inbox", "area", "project"]` (`CaptureRefFileUnder.swift:16`), admitting `mac_inbox`, `inbox`, `gkeep_inbox`, `gmail_inbox`, and `meet_inbox`. Even when the user manually types `https://example.com/post @`, live `bob capture-complete` places `mac_inbox` at **row 0** (`candidates[0]`).

---

## 3. Critique of the Plan: Is This a Good Idea?

### Why it IS a good idea

- **Fits Bryan's actual desktop workflow.** Desktop capture in `~/bob` is already ~100% explicitly routed; `mac_inbox.md` is effectively unused. Google Keep on mobile is the only real inbox-first capture surface, and Bryan explicitly kept `gkeep_inbox` for it.
- **Misplaced references carry much higher repair cost than misplaced tasks.** A queued URL asynchronously writes a PDF (`lib/…`), a ref note (`ref/…`) with `parent:` and a managed embed `![[…#^ref-…]]`, a reading task, and a Git commit (`decisions:references-are-ingested-at-birth`). Even with eager parent projection (`decisions:reference-parent-is-projected-eagerly`), moving a ref after linking or referencing it rewrites multiple files (5 files in the Dec 9 incident).
- **Closes the inconsistency with `bob ref create`.** Since `e6aa7a49` (2026-10-09), `bob ref create <URL>` refuses without `-P <parent>`. Only `bob capture <URL>` kept a silent `mac_inbox` default.
- **Replaces a broken soft nudge with an enforceable invariant.** Soft nudges (`File under`) already had their chance and failed in real use.

### Honest caveats and risks

1. **GTD capture friction when unsure of the home.** Forcing categorization at capture time adds a decision step if Bryan truly doesn't know where an article belongs yet.
   - *Mitigation:* Bryan already has 13 broad top-level/second-level areas (`dev`, `fun`, `love`, `cash`, `job`, `body`, `gtd`, etc.) that catch any topic cleanly while still surfacing the reading task in `NEW` review; and adding any word (`Read <URL>`) or `-R/--no-ref` remains an instant escape hatch for an unclipped inbox bookmark task. Making the Mac picker filterable on `↩` keeps the happy path to `⌘V` → `↩` → `sa` → `↩` (zero `@` syntax required if desired).
2. **Risk of violating `decisions:mac-capture-is-a-thin-client`.** Implementing the requirement only in Swift would create a second grammar/policy authority outside `bob-cli`, splitting CLI `bob capture` from Mac Capture.
3. **Risk of breaking library-hit detection (`in_library` / `in_intake` / `clipping`).** If bare URLs are refused lexically in `capture-parse` (which never reads the ref library), pasting an already-captured URL to check its status or open it with `⌃↩` stops working.
4. **Breaking CLI contract (`feat(capture)!`).** Changing `bob capture '<URL>'` from exit 0 (`→ mac_inbox`) to exit 2 (`ref_parent_required`) is a breaking change under `decisions:bob-cli-releases-ride-a-daily-train`.
   - *Blast radius check:* A full search across `bob-cli`, `bob-plugins`, `bob-mac-capture`, and SASE hook configs found **zero** automated scripts or plugins calling `bob capture '<bare URL>'` (SASE hooks call `bob ref create -P "$SASE_FILE_HOOK_PROJECT"`; Keep calls `highlights_ref::ingest` directly). The churn is confined to `tests/cli/capture/ref.rs`, `docs/capture.md`, `docs/guides/save-link-to-reading-queue.md`, `docs/reference/capture-syntax.md`, and Mac Capture fixtures/tests.

---

## 4. Justified Adjustments to the Requirements

Each adjustment below deliberately refines the literal wording of `^require-target-file-for-url-capture`:

| # | Task wording | Justified adjustment | Why |
| --- | --- | --- | --- |
| **J1** | Require `@foo` *"from the capture panel"* | **Enforce in `bob capture` itself (both Mac Capture and CLI); keep `bob gkeep pull` untouched on `gkeep_inbox`.** | Honors `decisions:mac-capture-is-a-thin-client`, aligns `bob capture` with `bob ref create -P`, avoids a 3-way policy split (Keep vs CLI vs Mac), and protects older Mac Capture binaries immediately. `bob gkeep pull` never invokes `bob capture` (`src/native/gkeep/pull.rs:1242-1450`), so Keep keeps `gkeep_inbox` for free. |
| **J2** | *"Require `@foo` token"* | **Accept any explicit or global parent: `@route`, `@@route`, or CLI `-r route`.** | Preserves bulk URL pastes (`@@sase` + N URLs, one token for the batch), `%t` templates (`{0} @sase %t` or `@@sase` + `{0} %t`), and scripted CLI use (`bob capture -r sase URL`). All three already map to `RefParentSource::Explicit` or `RefParentSource::Global` (`draft.rs:1574-1586`). |
| **J3** | Implicitly refuse every routeless bare URL | **Check offline library & spool verdicts BEFORE requiring a parent.** | Matches `bob ref create`'s `check_duplicate_before_parent` (`create.rs:848-859`). Pasting a URL already `in_library`, `in_intake`, `clipping`, or `duplicate` returns `ok: true` (`placement: "unchanged"`) so `⌃↩` still opens the existing note/PDF without asking for a pointless `@foo`. Also fixes `listen_hint_for_unchanged` (`plan.rs:2715`) to omit `-P mac_inbox` when no explicit route was typed. |
| **J4** | Require an area/project (unspecified whether `@mac_inbox` is legal) | **Refuse ALL inbox notes via `is_inbox_note` (`ref_parent_inbox_refused`) in `bob capture` refs, and expose `is_inbox: true` on `capture-targets`.** | Prevents `URL @mac_inbox`, `URL @gkeep_inbox`, `URL @inbox`, `@@mac_inbox`, or picking inbox notes that carry `kind: "area"` (`gkeep_inbox`, `gmail_inbox`, `meet_inbox`, `inbox`). Keeps `parent_notes::resolve_parent` itself inbox-capable so `bob gkeep pull` and `bob ref create -P` continue working unchanged. *(See Open Decision Knob #1 if Bryan prefers keeping explicit `@mac_inbox` as a manual escape hatch.)* |
| **J5** | Refusal only vs picker UX (unspecified) | **Replace inline `File under` with a Return-triggered filterable Route Picker Card, and stop pinning `mac_inbox` at row 0 of `capture-complete` in `ref` context.** | A refusal-only panel adds extra mechanical friction (`⌘V` → error → `Space` `@` `sase` `↩` `↩`). Reusing `CapturePickerFilterField` + `CaptureInboxRouteChoiceCard` on `↩` gives instant type-to-filter, handles multi-URL lists and mixed batches using Bob-supplied `insert_at` offsets, kills all 5 `File under` bugs, and still lets power users type ` @sase` inline to skip the card entirely. |
| **J6** | *"URLs (which create ref notes)"* | **Keep every non-ref URL form untouched.** | Live probes confirmed that `@notebook URL` already writes a `notebook_note` (`decisions:notebook-routes-write-notes`), `@route#Section URL` writes a section bullet, `@route\n- URL` writes a list task, excluded hosts (`youtube.com`, `github.com`, `x.com`, `google.com`), Gmail URLs, corp shortlinks (`go/`), URLs with prose/children/task directives, and `-R/--no-ref` all stay tasks. None of these create ref notes and none should break. |

---

## 5. Alternatives Considered

| Option | Enforcement boundary | Mac Capture UX on bare URL | Multi-URL & mixed batches | Thin-client & version-skew safety | Assessment |
| --- | --- | --- | --- | --- | --- |
| **1. `bob capture` planner refusal + Mac filterable picker on `↩` (Recommended)** | `bob capture` (CLI + Mac); Keep untouched | Calm preview card + `↩` opens filterable non-inbox Route Picker Card (or type ` @route` inline) | Native (`items[]` with Bob `insert_at` offsets; per-item + `⇧↩` apply-all) | Full thin client; old Mac safely refuses; old `bob` still guarded by new Mac | **Best balance** of safety, zero-race UX, and architecture. |
| **2. `bob capture` planner refusal only (delete `File under`)** | `bob capture` (CLI + Mac); Keep untouched | Coded refusal card; user must type ` @route` or `@@route` | Native (error names missing items) | Full thin client; smallest Swift diff (net negative LOC!) | **Viable minimal cut** (and natural Phase 1 of Option 1). Higher keystroke friction on every URL paste. |
| **3. Mac-only hidden guard flag (`--require-ref-parent`)** | Mac Capture only; CLI `bob capture '<URL>'` keeps `mac_inbox` default | Same picker as Option 1 | Supported via flag | Needs flag capability handshake (`capture_flag_guard`, `BobProcessClient`), creates 3-way CLI/Mac/Keep split, leaves CLI inconsistent with `bob ref create` | **Rejected.** Adds protocol complexity solely to preserve an unused CLI `mac_inbox` default. |
| **4. Keep `mac_inbox` default; just patch `File under`** | None (soft nudge) | Fix row 0 + add filter field | Still weak unless submit blocks | Fast `↩` and `Esc` still leak to `mac_inbox` unless submit refuses | **Rejected.** Contradicts the task's core ask (*require* an area/project). |
| **5. Auto-append ` @` on URL paste** | None / UI hack | Mutates user's paste buffer | Breaks multi-URL pastes | Breaks undo, library-hit check, `%l`, and typing prose after a URL | **Rejected.** Never auto-mutate pasted text. |

---

## 6. Recommended Solution

Implement **Option 1** in two clean, independently shippable phases (Phase 1 alone delivers Option 2's full protection on day one; Phase 2 delivers the filterable picker UX).

### Decision flow for a bare public URL in `bob capture`

```mermaid
---
title: "How should bob capture resolve a bare public URL?"
accTitle: "Bare URL capture validation flow"
accDescr: "Decision tree for bare public URLs in bob capture: library hit succeeds without a parent; new URLs require an explicit or global non-inbox route, with Mac Capture opening a filterable picker on Return."
config:
  flowchart:
    rankSpacing: 12
    nodeSpacing: 14
    wrappingWidth: 220
---
flowchart TD
  Q_LIB{{"`**In library or spool?**`"}}
  UNCH["`**Unchanged (ok)**<br/>Show existing ref;<br/>Ctrl+Return opens it`"]
  Q_SRC{{"`**Explicit or global route?**`"}}
  REQ["`**Refuse: ref_parent_required**<br/>Exit 2 with insert_at offsets`"]
  PICK["`**Mac filterable picker**<br/>Return picks area/project,<br/>splices @route, resubmits`"]
  Q_INB{{"`**Target is an inbox?**`"}}
  INB_ERR["`**Refuse: ref_parent_inbox_refused**<br/>Exit 2; use area/project<br/>or -R for an inbox task`"]
  QUEUE["`**Queue ref job (ok)**<br/>Worker clips into chosen<br/>area or project`"]

  Q_LIB -->|Yes| UNCH
  Q_LIB -->|No: new URL| Q_SRC
  Q_SRC -->|No| REQ
  REQ -.->|Mac Return| PICK
  Q_SRC -->|"Yes: @, @@, -r"| Q_INB
  Q_INB -->|Yes| INB_ERR
  Q_INB ==>|No: area/project| QUEUE

  classDef decision fill:#FFF7E6,stroke:#C77C02,stroke-width:1.5px,color:#4A3000
  classDef outcome fill:#E7F5EC,stroke:#2E7D4F,stroke-width:1.5px,color:#123D24
  classDef risk fill:#FDECEC,stroke:#C0392B,stroke-width:1.5px,color:#5F1414
  classDef proposed stroke-dasharray:5 3

  class Q_LIB,Q_SRC,Q_INB decision
  class UNCH,QUEUE,PICK outcome
  class PICK proposed
  class REQ,INB_ERR risk
```

*Caption: Offline library and spool lookup runs first so already-known URLs succeed and stay openable without a route; only new reference clips require an explicit or global non-inbox area or project, with Bob Mac Capture turning `ref_parent_required` into a filterable picker on Return.*

### Governing decisions

Any implementation plan for this work should cite:
- `decisions:mac-capture-is-a-thin-client` (Bob owns validation, offsets, and inbox classification; Swift decodes and presents)
- `decisions:capture-keystrokes-have-latency-budgets` (per-lane cost table and before/after benchmarks)
- `decisions:bob-cli-releases-ride-a-daily-train` (`feat(capture)!:` breaking marker for CLI/JSON contract change)
- `decisions:reference-parent-is-projected-eagerly` (chosen parent owns reading task, embed, and frontmatter `parent:` from birth)
- `decisions:references-are-ingested-at-birth` (detached `ref_jobs` worker ingests under the chosen parent)
- `decisions:notebook-routes-write-notes` (`URL @notebook` stays a notebook note, not a ref)
- `decisions:capture-sigils-say-where-what-how` (`@` / `@@` say where; `%l` says how)
- `decisions:vault-root-is-path-canonical` and `decisions:bank-hub-is-path-canonical-never-area` (`@root` and `@bank` remain refused by `resolve_parent`)

### Phase 1 — `bob-cli` contract & planner (`feat(capture)!:`)

1. **`bob capture-parse` (`src/native/capture_parse.rs:3261-3283`):**
   - Change `ref_parent_for` when `mode == EditorMode::Ref && route.is_none()` from `{ token: "mac_inbox", source: "default" }` to `{ token: null, source: "missing" }` (bump `GRAMMAR_REVISION` 43 → 44).
   - **Do NOT emit a `Severity::Error` diagnostic in `capture-parse`:** parsing stays 100% lexical and read-only, so `capture --dry-run` still runs to perform offline library dedupe first (J3).
   - Wire compatibility: `CaptureParseRefParent.init(from:)` (`CaptureModels.swift:695-699`) already uses `decodeIfPresent(String.self, forKey: .token) ?? ""`, so older Mac Capture builds decode `token: null, source: "missing"` without failing and stop auto-opening the old `mac_inbox`-first `File under` list.
2. **`bob capture` & `bob capture --dry-run` (`src/native/capture/plan.rs:1034-1057`, `:2722-2860`):**
   - Keep `assign_ref_verdicts` running once across all `CaptureKind::Ref` items before item planning.
   - **Unchanged verdicts (`in_library`, `in_intake`, `clipping`, `duplicate`):** Do **not** require a parent! When `parsed_item.parsed.route` is `None`, emit `ref.parent: null` and format `listen_hint_for_unchanged` without `-P` (`bob ref create <url> -L`, matching `create.rs:1340`). When an explicit/global route *was* provided, still validate it normally so typos aren't hidden.
   - **Queueable verdicts (`not_found`, `legacy`, `unknown`):**
     - **Pass 1 (missing-parent batch check):** Before planning individual items (or by collecting all `RefParentSource::Default` queueable ref items across the draft), if any queueable ref item has `RefParentSource::Default`, fail the entire draft (exit 2, zero writes, zero staged jobs) with `code: "ref_parent_required"` and additive `extra`:
       ```json
       {
         "ok": false,
         "code": "ref_parent_required",
         "error": "reference URL requires an area or project parent — add @<route> (or @@<route> for a list), pass -r <route>, or use -R to capture as an inbox task",
         "ref_parent_required": {
           "items": [
             {
               "index": 1,
               "line": 1,
               "insert_at": 24,
               "display": "example.com/post",
               "route_hint": "article",
               "listen": false,
               "verdict": "not_found"
             }
           ]
         }
       }
       ```
       `insert_at` is the exact UTF-8 byte offset at the end of that item's physical line (`parsed_item.end`, trimmed of trailing spaces/newlines; for `%t` template rows, `insert_at: null` so Mac Capture falls back to displaying the refusal without unsafe raw-draft splicing).
     - **Pass 2 (inbox parent check in `plan_ref_item`):** Resolve the explicit/global token via `parent_notes::resolve_parent`. Then check `is_inbox_note` (`src/native/task_complete/successors.rs:425`) against the resolved target note (fast path `inbox_note_index_free_result` + cached vault snapshot — zero vault scan). If true, fail with exit 2 and `code: "ref_parent_inbox_refused"`:
       `"<label> is an inbox — reference captures require an area or project route (use -R to save as an inbox task instead)"`.
   - Remove the obsolete `· file it later` wording from `src/native/capture/output.rs:4491-4508` (no capture-queued ref lands in `mac_inbox` anymore).
3. **`bob capture-targets` (`src/native/capture_targets.rs`):**
   - Add additive `#[serde(skip_serializing_if = "is_false")] is_inbox: bool` to each `CaptureTarget` (computed once using `is_inbox_note` / snapshot `parent_raw`, marking `mac_inbox`, `inbox`, `gkeep_inbox`, `gmail_inbox`, and `meet_inbox`). Keeps Swift 100% free of inbox-classification heuristics.
4. **`bob capture-complete` (`src/native/capture_complete/candidates.rs`):**
   - When completing a route token on an item whose sibling token is an admitted reference URL (e.g. `https://example.com/post @`), filter out `is_inbox` targets (and bare albums) so `mac_inbox` is no longer row 0 when manually typing `@`. Keep notebooks in the list because `URL @notebook` intentionally creates a notebook note.
5. **Explicitly untouched:**
   - `bob gkeep pull` & `bob gkeep list` (`src/native/gkeep/pull.rs`): keeps `gkeep_inbox` default, `@route`, `-P`, and TTY prompt.
   - `bob ref create -P`: keeps `parent_notes::resolve_parent` unchanged.
   - `bob ref jobs` worker: keeps legacy `parent.unwrap_or("mac_inbox")` fallback for any pre-upgrade job files already sitting in `pending/`.
6. **Docs & Decision Memory:**
   - Update `docs/capture.md`, `docs/guides/save-link-to-reading-queue.md`, `docs/reference/capture-syntax.md`, `docs/ref.md`, and `tests/cli/capture/ref.rs` + `src/native/capture_language/tests/ref_grammar.rs`.
   - Record a new `decisions` strand (via `/sase_memory_write` during implementation) documenting why `bob capture` requires a non-inbox area/project parent while Google Keep retains `gkeep_inbox`.

### Phase 2 — `bob-mac-capture` filterable picker (`feat(capture):`)

1. **Decode additive wire fields (`Sources/CaptureCore/CaptureModels.swift`):**
   - `CaptureTarget.isInbox: Bool` (`decodeIfPresent ?? false`).
   - `CaptureRefParentRequiredPayload` (`items: [CaptureRefParentRequiredItem]`) decoded from coded `ref_parent_required` dry-run/submit error responses.
2. **Retire the old inline `File under` auto-open:**
   - Remove `maybeAutoOpenFileUnder`, `fileUnderCompletion`, `fileUnderActive`, and `fileUnderDismissedURL` from `CapturePanelModel.swift` and `CapturePanelView.swift`.
   - Update `rememberRefParent` to store `lastUsedRefParent` **only** when the queued parent is non-inbox (and ignore any stale `"mac_inbox"` / inbox value already stored in `UserDefaults`).
   - Keep `CaptureRefFileUnder.rankedSuppliedTargets` and `reparentOrderedTargets` (shared by Bob Refs' Change Parent card and route ranking).
3. **Calm missing-parent preview + Return-triggered filterable Route Picker Card:**
   - When live preview returns `code == "ref_parent_required"` with non-empty `items` (and all items have non-nil `insert_at`):
     - Render a calm, non-red ref preview card showing each link's `display` and `route_hint` chip (plus `Listen` if `listen == true`) and a prompt line: **`Choose area or project on ↩ — or type @route`** (or **`Choose area or project for N links on ↩ — or type @@route`**).
     - Footer primary action reads **`File under…`** (enabled, never stuck behind red error chrome).
   - Pressing `↩`, `⌘↩`, or `⌃↩` (including fast Return, which waits for the dry-run verdict if `parse.mode == "ref"` and `ref_parent.source == "missing"` or `"default"`!):
     - Opens a **filterable Route Picker Card** modeled directly on `CaptureInboxRouteChoiceCard` (`CaptureInboxRouteChoiceView.swift`) and `RefsReparentCard`:
       - Dedicated `CapturePickerFilterField` gets immediate focus — typing `sa` filters instantly to `sase`, `sase_blog`, `sase_blog_v1_draft` without touching the URL draft.
       - Pool: cached `targetCacheSnapshot` filtered to `["area", "project"].contains(kind) && !isInbox` (older-Bob fallback: also exclude `route == "inbox" || parent == "inbox"`).
       - Order: non-inbox `lastUsedRefParent` first, then `capture-targets` order, alias-ranked via `CaptureRefFileUnder.rankedSuppliedTargets` (`bob-cli` matches `bob`).
       - Single missing URL: `↩` splices ` @<route>` at Bob's `insert_at` byte offset and submits immediately! (`Esc` returns to the unchanged draft.)
       - Multiple missing URLs: steps one link at a time with the previous pick pre-selected (`Esc` backs up one item, identical to `InboxRoute`), plus `⇧↩` **Apply to all N links**, which splices ` @<route>` at each remaining item's `insert_at` in reverse byte order (safe even in mixed task+URL drafts because it never injects a draft-wide `@@` that would hijack unrelated unrouted tasks).
   - On `code == "ref_parent_inbox_refused"` (or template rows with `insert_at: null`): render Bob's coded refusal cleanly in the preview pane (existing `codedRefusalShowsInPreviewPane` path).
4. **Version-skew safety matrix:**
   - **New `bob` + Old Mac Capture:** Old Mac decodes `source: "missing"`, never opens the broken `mac_inbox`-first `File under`, and displays Bob's `ref_parent_required` coded refusal in the preview pane. Zero accidental `mac_inbox` captures.
   - **Old `bob` + New Mac Capture:** New Mac sees `ref.parent.source == "default"` from old `bob`, shows the same calm preview prompt, and opens the new filterable non-inbox Route Picker Card on `↩`. Zero accidental `mac_inbox` captures.
   - **New `bob` + New Mac Capture:** Full end-to-end flow with Bob-authored `insert_at` offsets, `is_inbox` flags, and instant filterable picker.

### Latency budget impact (`decisions:capture-keystrokes-have-latency-budgets`)

| Capture lane | Frozen Mac p95 budget | Expected impact of this design |
| --- | --- | --- |
| `capture-parse` (per keystroke) | ≤ 50 ms | **0 ms delta** (pure lexical enum swap `"default"` → `"missing"`). |
| `capture --dry-run` (settled preview) | ≤ 150 ms | **≤ 0 ms delta** for routeless URLs (exits after `assign_ref_verdicts` without parent resolution or fallback formatting); **< 1 ms** for routed URLs (`inbox_note_index_free_result` checks one already-cached frontmatter snapshot, zero vault scans). |
| `capture-complete` (`@` menu) | ≤ 50 ms | **0 ms delta** (O(N) filter over ~109 cached targets). |
| Filterable Route Picker open & filter | ≤ 100 ms open (≤ 16 ms warm) / ≤ 16 ms filter | **≤ 16 ms** (reads warm `targetCacheSnapshot` in memory, zero subprocess spawn on open or filter keystroke). |
| Default payload size | < 300 KB | **+~120 bytes per missing URL** (`items[]` only; no destination list duplicated in dry-run JSON). |

Implementation plans should run `scripts/dev/bench_capture` before and after on `bob-cli` and `Scripts/capture-perf-report` on the Mac to verify zero regression.

---

## 7. Open Decisions for Bryan

Only two lightweight product choices need Bryan's confirmation before writing an implementation plan:

1. **Explicit `@mac_inbox` (and other inbox notes): refuse or allow as an escape hatch?**
   - *Recommendation:* **Refuse all inbox notes** (`ref_parent_inbox_refused`) in `bob capture` refs so URL captures can never land in an inbox by slip or stale muscle memory; use a broad area (`@dev`, `@fun`, `@gtd`), `-R`/extra text for an unclipped inbox task, or `bob ref create <URL> -P mac_inbox` if truly needed.
   - *Alternative:* Refuse only missing parents (`ref_parent_required`) and exclude inboxes from the picker, while allowing an explicitly typed `URL @mac_inbox`.
2. **Scope: ship Phase 1 + Phase 2 together, or Phase 1 refusal-only first?**
   - *Recommendation:* **Ship both phases** (Phase 1 `bob-cli` first on the release train, followed immediately by Phase 2 `bob-mac-capture` filterable picker) so pasting a URL stays fast (`⌘V` → `↩` → `sa` → `↩`) while eliminating all 5 `File under` bugs.
   - *Alternative:* Ship Phase 1 + delete `File under` (Option 2) if Bryan always prefers typing ` @foo` inline and doesn't want another picker card in Mac Capture.

---

## Sources

- **Vault (`~/bob`, read-only):** `bob.md:54-57` (`^require-target-file-for-url-capture`), `mac_inbox.md`, `gkeep_inbox.md`, `~/.config/bob/config.yml`, `ref/**/*.md` census (1,494 files), vault git log (`5e481e724`, `484f533e0`, `0ae041b15`, `116f053ca`, `cdd2101aa`, `f5cec755c`, `36a747924`), live read-only `bob capture --dry-run`, `bob capture-parse`, `bob capture-complete`, and `bob capture-targets` probes.
- **`bob-cli`:** `src/native/capture_language/{item.rs:494-633, draft.rs:668-685,1574-1586,2607-2619, editor_parse.rs:1036-1044,2194-2327}`, `src/native/capture_parse.rs:3261-3283`, `src/native/capture/{plan.rs:1034-1057,2286-2341,2715-2860, output.rs:4470-4517,8530-8691, inbox_route.rs, cli.rs}`, `src/native/parent_notes.rs:36-87,274-356`, `src/native/capture_targets.rs:523-618`, `src/native/task_complete/successors.rs:425-474`, `src/native/capture_complete/candidates.rs:30-51`, `src/native/highlights_ref/create.rs:848-859,1162-1166,1338-1343`, `src/native/gkeep/pull.rs:1242-1450`, commits `e6aa7a49`, `091eda91`, `c9b361b2`, `5848c39`; docs `docs/capture.md`, `docs/ref.md`, `docs/ref-jobs.md`, `docs/gkeep.md`, `docs/guides/save-link-to-reading-queue.md`.
- **`bob-mac-capture`:** `Sources/CaptureCore/{CaptureRefFileUnder.swift, CaptureRefPresentation.swift, CaptureModels.swift:681-705,4988-5050, BobProcessClient.swift}`, `Sources/BobMacCapture/{CapturePanelModel.swift:6201-6515,6681-6768,11090-11110,25819-25825,28039-28147, CapturePanelView.swift:1293-1305,4255-4263,7814-7897, CaptureKeyCommandRouter.swift:859-895, CaptureInboxRouteChoiceView.swift}`, `Tests/BobMacCaptureTests/CaptureFileUnderPanelTests.swift`, commit `f51cdc18`; docs `docs/capture-panel.md`, `docs/capture-previews.md`.
- **SASE Memory & Prior Research:** `decisions:{mac-capture-is-a-thin-client, capture-keystrokes-have-latency-budgets, bob-cli-releases-ride-a-daily-train, reference-parent-is-projected-eagerly, references-are-ingested-at-birth, notebook-routes-write-notes, capture-sigils-say-where-what-how, vault-root-is-path-canonical, bank-hub-is-path-canonical-never-area, recurring-occurrences-walk-when-due, fresh-confirms-at-birth}`, `glossary:{capture, capture-panel, bulk-capture, reference-note, reference-task, inbox-file}`, `cli_rules.md`; `research:202610/ref_tasks_move_into_parent_notes/ref_tasks_move_into_parent_notes.md`, `research:202610/url_capture_ref_intake_routing/url_capture_ref_intake_routing.md`.
