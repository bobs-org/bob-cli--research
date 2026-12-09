# Require a parent for capture-panel URL refs — by tightening File under

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** Should Bryan complete vault task `^require-target-file-for-url-capture` (“Start requiring `@foo` token with URL captures from the capture panel!”)? If yes, what is the best way to implement it? Critique the plan, adjust requirements where justified, and recommend a solution.
- **Evidence:** vault task `bob.md` `^require-target-file-for-url-capture` (created 2026-12-09, `[type:: FIX]`, Next); daily mention `20261209.md`; glossary Capture, Capture Panel, Capture Alias, Inbox File, Reference Note; `decisions:mac-capture-is-a-thin-client`, `decisions:capture-sigils-say-where-what-how`, `decisions:reference-parent-is-projected-eagerly`, `decisions:references-are-ingested-at-birth`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:notebook-routes-write-notes`, `decisions:vault-root-is-path-canonical`, `decisions:bob-cli-releases-ride-a-daily-train`; `cli_rules.md`, `docs.md`; bob-cli `src/native/capture_parse.rs` (`RefParentParse`, `ref_parent_for`), `src/native/capture_language/{model,draft,editor_model,mod}.rs` (`RefParentSource`, `Need`, `GRAMMAR_REVISION` 43), `src/native/capture/{plan,mod,cli}.rs` (`plan_ref_item`, `require_inbox_route_choice`), `src/native/parent_notes.rs`, `src/native/gkeep/{config,pull}.rs`, `tests/cli/capture/ref.rs`, `docs/capture.md` “Saving links to your reading queue”, `docs/guides/save-link-to-reading-queue.md`, `docs/reference/mac-capture/protocol.md`; Bob Mac Capture `Sources/CaptureCore/CaptureRefFileUnder.swift`, `Sources/BobMacCapture/{CapturePanelModel,CaptureKeyCommandRouter}.swift`, `Tests/BobMacCaptureTests/CaptureFileUnderPanelTests.swift`; live vault `~/bob/ref` parent census; prior research `research:202610/url_capture_ref_intake_routing/url_capture_ref_intake_routing__final.md`.
- **Date of evidence:** 2026-12-09 (bob-cli `e26c249b`, capture grammar 43, capture-parse / capture-complete `schema_version` 1; Bob Mac Capture `80f97e58`).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Today: File under still files under `mac_inbox` | 730.234 × 676 px | 89.4% |
| Proposed: who may use an inbox parent | 761.605 × 690 px | 85.7% |

## Bottom line

**Yes, do it. Do not do it as a Mac-only “must type `@foo`” rule, and do not treat it as a FIX for a missing picker.**

File under already exists. It landed in Bob Mac Capture `f51cdc18` (2026-10-09, `feat(capture-ref): ask where a captured link belongs with File under picker`) on top of bob-cli `091eda91` the same day (`feat(capture-gkeep): URL @route and gkeep pull choose the reference parent`). A pasted bare URL already opens a route list. The vault task, written two months later, is reacting to the fact that **every easy File-under key still files the reading task in `mac_inbox`**.

That is the hole. Return inserts `@mac_inbox`. Cmd-Return inserts and submits. Esc remembers the URL so the list stays closed, then Return submits with `ref_parent.source = "default"` and the job still lands in `mac_inbox`. The picker asks where the link belongs and then answers “inbox” for every cheap chord.

bob-cli is the authority (`decisions:mac-capture-is-a-thin-client`). A queued capture-panel or CLI reference with `source == "default"` should refuse with a teaching error (`ref_parent_required`). Library hits stay a no-op without a parent. Keep pull keeps its `gkeep_inbox` default. A typed `@mac_inbox` (or `-r mac_inbox`) remains an explicit file-later hatch. File under must stop preselecting that hatch.

The value is not draining a live inbox dump. On 2026-12-09 the vault has **1,495** `ref/` notes across **73** parents (`obsidian_ref` 269, `bob` 241, `sase` 146, …). **`mac_inbox` parents 1, `gkeep_inbox` parents 2.** Open inbox tasks: `mac_inbox.md` 0, `gkeep_inbox.md` 0 (3 done), `gmail_inbox.md` 0, `inbox.md` 0. The October intake research already found almost no bare-URL inbox tasks. This change is a **habit-shaping birth rule**: a new reading task should be born where it will live, because v2 residence is projected from that task (`decisions:reference-parent-is-projected-eagerly`).

![After a pasted URL opens File under with mac_inbox selected, Return, Cmd-Return, and Esc all still land the reading task in mac_inbox.](file_under_holes.png)

**Caption.** File under already asks. The three cheap keys all still file under `mac_inbox`. That is the defect the vault task is pointing at.

## The vault task, read precisely

`bob.md` Next, created 2026-12-09, `[type:: FIX]`, `^require-target-file-for-url-capture`:

> Start requiring `@foo` token with URL captures from the capture panel!
>
> URLs that are captured in Google Keep can keep using the `gkeep_inbox` area note, but URLs (which create ref notes) captured from the capture panel should be required to specify which area/project they belong to.

Work log: `2026-12-09 08:42 — apollo research`. Daily note `20261209` links the block.

Three claims, only one of which should be implemented literally:

| Claim | Verdict |
| --- | --- |
| Keep URLs may keep using `gkeep_inbox` | Keep. `bob gkeep pull` is not a capture. Parent order is note `@route`, `-P`, interactive answer, then `gkeep_inbox` (`gkeep/pull.rs`, `DEFAULT_TARGET`). |
| Capture-panel URLs that create ref notes must name an area or project | Keep the intent. Adjust the surface: bob-cli enforces it for every `bob capture`, including CLI, because the panel is a thin client. |
| The spelling is “require an `@foo` token from the panel” | Too syntactic. `@sase URL`, `URL @sase`, `@@sase`, a list header, and `-r sase` already name the parent. Return on File under already *inserts* `@mac_inbox`, which is an `@foo` token that fails the area/project intent. |

**Requirement adjustment (called out):** this is a `feat(capture)!`, not a FIX. File under is working as coded. The product rule is wrong.

## Is this a good idea?

**Yes, with the File-under tightening below.** The intent is right. The written plan is two months behind the code and one layer too high in the client.

### The pain is real, and it is a birth-time pain

A v2 reference lives where its reading task lives. Every Bob writer that moves that task updates the task, the managed embed, and frontmatter `parent:` in one batch (`decisions:reference-parent-is-projected-eagerly`). Capture is the birth of that task. Queueing a new link under `mac_inbox` means a later Ctrl+Shift+M / `bob ref reparent` / YAML edit to put it where it belongs — and the 2026-12-06 YAML-revert incident in that decision is exactly what happens when parent and task drift.

Inbox routing already refuses an inbox *destination* for an existing inbox task (`docs/capture.md` IRA10, `inbox_route_refused`). File under lists inboxes as eligible parents and preselects `mac_inbox` (`CaptureRefFileUnder.eligibleTargets` admits `inbox|area|project`; `orderedTargets` appends `mac_inbox` right after last-used). New reading tasks are allowed to be born in the place existing inbox tasks are forbidden to move to.

### The inbox-dump story is weak, and that is fine

October’s intake report (`research:202610/url_capture_ref_intake_routing/url_capture_ref_intake_routing__final.md`) treated URL-to-library routing as enabling a habit, not relieving a load: the whole vault had one bare-URL task, and Keep history had no shared links. File under did not exist yet. Two months of File under later, inbox still is not a reading backlog. Do this because birth should name a home, not because `mac_inbox.md` is overflowing.

### Blindly requiring a typed `@foo` from the panel only is a bad idea

1. **Thin client.** Bob Mac Capture never decides syntax (`decisions:mac-capture-is-a-thin-client`, `BlockIDRules.swift`: “Bob is the only authority for the grammar”). A panel-only check that bob still accepts is a second grammar. Esc then Return would keep working unless the Mac also blocked submit.
2. **`@mac_inbox` is already an `@foo`.** `testFileUnderAcceptInsertsTheChosenRoute` asserts the accept path writes `https://example.com/post @mac_inbox`. Literal “require `@foo`” is already satisfied and still dumps to inbox.
3. **`needs` cannot carry this.** `capture-parse` is lexical and vault-free. `ref_parent` sits *outside* `needs` so a bare URL stays submittable while the client offers a picker (`capture_parse.rs` on `RefParentParse`). `Need` has Route, RecordValue, TaskParent, … and no RefParent (`editor_model.rs`). Putting parent into `needs` would also block library-hit no-ops, which must stay submittable without a route.
4. **A new sigil is unnecessary.** `@` already says where (`decisions:capture-sigils-say-where-what-how`). `@@route` is already the draft-wide declaration (`decisions:notebook-routes-write-notes`). `-r/--route` already forces a parent (source `explicit`).

## Requirement adjustments (explicit)

1. **bob-cli refuses default for queued refs, on every `bob capture`.** Not Mac-only. Queued library verdicts are `not_found`, `legacy`, and `unknown` (`CaptureRefFileUnder.queueableVerdicts`, `plan_ref_item`). `source == "default"` refuses with `ref_parent_required` and copy that teaches `@route`, `@@route`, and `-r`. Real submit *and* `--dry-run` refuse. CLI `bob capture 'https://…'` is in scope; the save-link guide’s inbox example is the `!`.
2. **Satisfy the requirement with any existing parent spelling.** Item `@route` (leading or trailing), draft-wide `@@route`, a list header that supplies the route, or `-r/--route`. Do not invent a fourth token. Do not require the characters `@foo` if `-r foo` already named the parent.
3. **Typed inbox is a hatch, not a default.** `@mac_inbox`, `@gkeep_inbox`, `-r mac_inbox` remain legal and mark `source: "explicit"`. File-later is a choice Bryan types. It is not the key that File under highlights.
4. **File under stops offering the hatch as row 0.** Eligible rows are area and project only. Last-used is first only when it is an area or project. Inboxes are omitted from the list (typed hatch still works). Skip a last-used inbox left in `refFileUnderLastUsedParent`.
5. **Esc does not authorize default.** Today Esc records `fileUnderDismissedURL` and the next Return submits `source: "default"` (`CapturePanelModel` around 11099–11107; `testFileUnderEscapeKeepsTheDefaultWithoutReopening` asserts `Would queue … → mac_inbox`). After this change Esc dismisses the list and the refuse stays on screen. Return cannot sneak a default.
6. **Bulk pastes take `@@route` or per-item `@`, never N pickers.** `shouldAutoOpen` already refuses `itemCount != 1`. Capture is all-or-nothing: one unrouted queued URL fails the batch. Teaching copy names the item.
7. **Library hits stay a no-op without a parent.** `in_library`, `in_intake`, `clipping`, `duplicate` write no new job. They must not grow a parent requirement. `plan_ref_item` may still *report* a resolved parent on those rows; it must not refuse them.
8. **Keep pull is out of scope.** Unchanged default `gkeep_inbox`. The vault task already says this.
9. **Do not auto-insert last-used.** File under still opens so the destination is visible. Cmd-Return on the preselected last-used area/project is the fast path. Silent routing would hide the birth decision.
10. **Do not put `ref_parent` in `needs`.** Parse stays lexical. The refuse lives in planning (`plan_ref_item` / the capture request path), the same family as `require_inbox_route_choice` (`capture/mod.rs` 464–474), except this one is always on.
11. **Mark `feat(capture)!`. Grammar stays 43 unless parse grows a new token (it should not).** Successful bare-URL capture JSON and human copy disappear. `schema_version` stays 1. Additive error code. No `Cargo.toml` / `CHANGELOG.md` edits (`decisions:bob-cli-releases-ride-a-daily-train`). No new `bob capture` subcommand (`cli_rules.md`).
12. **Treat the dry-run / File-under coupling as in-scope, not polish.** File under today opens *after* a successful queueable dry-run with `parent.source == "default"` (`maybeAutoOpenFileUnder`). If dry-run starts refusing, that path never fires. Wire auto-open from parse (`CaptureRefFileUnder.shouldAutoOpen` already encodes `mode == "ref"` + `source == "default"` + `itemCount == 1` + queueable verdict + URL changed; it is tested and **not** called from `CapturePanelModel`). While File under is open, the Mac must not present the refuse as “Preview failed”. After accept, source is explicit and dry-run succeeds.

## What exists today

Verified on bob-cli `e26c249b` and Bob Mac Capture `80f97e58` unless noted.

**A bare public URL is already a `kind: "ref"` item.** `docs/capture.md` table: queue a reference job under `mac_inbox` when URL routing admits it; `-R/--no-ref` keeps it a task. Body is only the URL. Extra words, `#tag`, `%s`/`%p`/`%c`, children, a second `@route`, or flags beyond `-r` keep it a task. Submit is offline: a durable ref job plus a detached worker. Clip failure falls back to `<parent>.md` with the previewed URL task line and a ⚠️ retry bullet.

**Parent source is already a first-class fact.** `RefParentSource::{Explicit, Global, Default}` (`model.rs`). Draft assignment (`draft.rs` ~1574–1583): forced `-r` or a local destination marker → Explicit; `parsed.route` without local → Global (`@@route`); else Default. `ref_parent_for` in `capture_parse.rs` emits `{token, source}` and hard-codes Default token `"mac_inbox"`. Planning resolves the token through `parent_notes::resolve_parent` (capture-targets minus records and notebooks; **inboxes allowed**) and stages `job.parent` (`plan.rs` `plan_ref_item`).

**Default capture is tested as success.** `tests/cli/capture/ref.rs` asserts dry-run `would queue … → mac_inbox` with `file it later`, real submit `queued … → mac_inbox`, JSON `ref.parent.route == "mac_inbox"` and `source == "default"`, and fallback `relative_target == "mac_inbox.md"`. The save-link guide’s first example is the same inbox path.

**File under is a Mac presentation of that default.** `CaptureRefFileUnder` comment: Bob remains the only implementation of grammar; the panel opens this picker when parse reports `ref_parent.source == "default"` for a single-item draft whose dry-run will queue. Accept splices ` @<route>` at the end. `orderedTargets`: last-used, then `mac_inbox`, then cache order. Live auto-open is `maybeAutoOpenFileUnder`, which waits for dry-run `kind == "ref"`, `placement == "queued"`, `parent.source == "default"`, and a queueable verdict. Library hits never open it. Bulk never opens it. Esc records the URL. Return on a visible completion is `acceptCompletion`; Cmd-Return is `acceptCompletionThenSubmitAndOpen` (`CaptureKeyCommandRouter.swift` ~863–895). Protocol copy matches: “Esc keeps the default and the list does not reopen until the URL changes.”

**Inbox routing is the nearby refuse pattern, and it points the other way.** Hidden `--require-inbox-route-choice` (Mac-only guard, default off so CLI and older apps keep working). IRA10: answering an *inbox destination* is `inbox_route_refused`. Destinations exclude inboxes. File under includes them.

**Keep is a different front door.** `gkeep/config.rs` `DEFAULT_TARGET = "gkeep_inbox.md"`. Pull selects parents before clipping: note `@route`, `-P`, interactive, then `gkeep_inbox`. Not `bob capture`. Not File under.

**Latency budget is already paid.** File under ranks the cached `capture-targets` snapshot (`targetCacheSnapshot`). No new per-keystroke vault walk. `decisions:capture-keystrokes-have-latency-budgets` is satisfied as long as the refuse stays in the existing dry-run / submit lane and auto-open stays on cached targets.

**Grammar 43, schema 1.** No new parse token is required.

## Governing decisions

| Decision | What it forces here |
| --- | --- |
| `decisions:mac-capture-is-a-thin-client` | The refuse, the teaching copy, and the dry-run preview land in bob-cli first. The Mac opens File under from bob’s parse/dry-run facts and splices ` @<route>` through the existing accept path. Zero Swift grammar. |
| `decisions:capture-sigils-say-where-what-how` | `@` already says where. No new sigil, no Mac-only “must type `@foo`” checker. |
| `decisions:notebook-routes-write-notes` | `@@route` is already the draft-wide declaration. Bulk URL pastes use it. Notebooks are not ref parents (`parent_notes` drops `Notebook` / `Record`). |
| `decisions:reference-parent-is-projected-eagerly` | Birth parent is the reading-task residence. Capture should name an area or project so the first write is the home, not a later reparent. |
| `decisions:references-are-ingested-at-birth` | The creating host files the reference. Parent at queue time is the parent the worker and fallback will use. |
| `decisions:capture-keystrokes-have-latency-budgets` | Auto-open and ranking stay on the cached target snapshot. Do not scan the vault per keystroke to decide the refuse. |
| `decisions:vault-root-is-path-canonical` | `@root` already refuses tasks. It is not a ref parent. Teaching copy points at an area, a project, or the typed `@mac_inbox` hatch. |
| `decisions:bob-cli-releases-ride-a-daily-train` | `feat(capture)!`, no version or changelog edits, one train day. |

No accepted decision currently says “a queued capture URL may default to `mac_inbox`” or “must not.” File under’s protocol paragraph is the closest contract, and it explicitly keeps Esc → default. After landing, write a new strand (see [Memory](#memory)).

## Recommended solution

### The user-facing rule

> A queued reference from `bob capture` names its parent. Keep pull may still default to `gkeep_inbox`. A library hit needs no parent. A typed inbox token is a file-later hatch.

![Keep pull may default to gkeep_inbox. A queued capture-panel or CLI reference must name an area or project. Library hits need no parent. A typed inbox token remains a file-later hatch.](parent_by_entry.png)

**Caption.** Four questions, one refuse. The hatch is a typed `@mac_inbox` (or `-r mac_inbox`), never the untyped default and never File under’s highlighted row.

Fast path after landing: paste a URL, File under opens with the last-used *area or project* selected, Cmd-Return files it there.

### What bob does

In `plan_ref_item` (or immediately after it, next to the `require_inbox_route_choice` guard):

- If the item is `kind: "ref"`, the library verdict is queueable (`not_found` / `legacy` / `unknown`), and `ref_source` is `Default`, refuse with `CaptureError::usage_code(..., "ref_parent_required")`.
- Copy teaches the three spellings and names File under for the panel: *“queued links need a parent — add `@sase`, put `@@sase` on its own line, or pass `-r sase` (type `@mac_inbox` to file later)”*. Offer a `DiagnosticRewrite` only when there is a single obvious last-used area/project *and* the rewrite would insert ` @<route>`; otherwise teach without rewriting. Do not rewrite to `@mac_inbox`.
- Library hits, `-R` tasks, mixed non-URL items, Keep pull: unchanged.
- `--dry-run` uses the same refuse. Preview and submit stay honest with each other.

Do **not** add a hidden `--require-ref-parent` default-off flag. That is the inbox-route analog, and it would leave CLI `bob capture URL` dumping to inbox — the same hole. Always on. The hatch is `@mac_inbox` / `-r mac_inbox`, not a flag that restores the default.

### What the Mac does (after bob)

1. **Auto-open from parse, not from a successful dry-run.** Call `CaptureRefFileUnder.shouldAutoOpen` from the parse result (plus the dry-run verdict once it arrives). Drop the `placement == "queued"` success gate in `maybeAutoOpenFileUnder`, or keep it only as a secondary confirmation that the URL is still a ref.
2. **While `fileUnderActive`, the refuse is “still picking,” not Preview failed.** Footer stays the File under header. The red teaching error appears after Esc, or if the cache is empty and there is nothing to pick.
3. **Reorder.** `orderedTargets`: last-used if area/project, then cached areas/projects, no `append("mac_inbox")`. `eligibleTargets` drops `inbox`.
4. **Esc.** Still records `fileUnderDismissedURL` so the list does not flap. The following Return submits, bob refuses, the panel stays open with the teaching error (`decisions:mac-capture-is-a-thin-client`: hide only after bob reports success).
5. **Accept path unchanged.** Splice ` @<route>` through existing completion-accept. Cmd-Return still accept-then-submit-and-open. After reorder, that chord is the last-used area/project, not inbox.
6. **Older bob.** Protocol already says: omitted `ref.parent` / `ref_parent` → never auto-open File under, keep today’s wording. An older bob still accepts default; upgrade bob first. The `!` ships on the train; the app change can land the same day or the day after, decoding the new error code with the existing `try?` pattern.

### Implementation seam

bob first, then Mac. One train day for the `!`.

1. **Refuse in planning.** Invert the default-success tests in `tests/cli/capture/ref.rs` first so the `!` is visible. Keep explicit `@sase`, `@@sase`, `-r sase`, library-hit, `-R`, `%l` + explicit parent, and gkeep tests green.
2. **Teaching error.** Code `ref_parent_required`, human copy, JSON `code`, optional rewrite that is never `@mac_inbox`.
3. **Mac File under.** Parse-based auto-open; eligible kinds area/project; last-used skip inbox; Esc no longer means “preview says would queue → mac_inbox”. Invert `CaptureFileUnderPanelTests` (`testBareURLAutoOpensFileUnder` currently expects `["mac_inbox", "sase"]` and selection `mac_inbox`; `testFileUnderEscapeKeepsTheDefaultWithoutReopening` currently expects the inbox headline).
4. **Docs** in the same change (see [Contracts](#contracts)).
5. **Decision record** after landing, through `/sase_memory_write`.

No grammar bump. `capture-parse` already reports `source: "default"`. The Mac already knows how to splice a route. The missing piece is bob saying no.

### Contracts

- **`feat(capture)!` on the daily train.** No `Cargo.toml` / `CHANGELOG.md` edits.
- **Breaking write (the `!`):**

  ```text
  bob capture 'https://example.com/essay'
  ```

  Today: `✓ queued  example.com/essay → mac_inbox` with `file it later`, JSON `ref.parent.source == "default"`. After: exit 1, `ref_parent_required`, nothing staged. Same for `--dry-run` and for a pasted bare URL in the panel after Esc.
- **Non-breaking stays:** `URL @sase`, `@sase URL`, `@@sase` then URL, `-r sase`, `%l` plus any of those, library hits, `-R`, Keep pull, typed `@mac_inbox`.
- **JSON `schema_version` 1, additive.** New `code: "ref_parent_required"`. Successful `ref.parent.source == "default"` on a queued item goes away. Older Macs that ignore unknown error codes still show the human message; they must not treat a failed submit as success.
- **Grammar 43.** Parse token set unchanged. `capture-complete` still completes `@` as route. File under remains a synthesized completion with `context: "route"`, not a new complete context.
- **Docs** (`docs.md`: behavior change → contract plus guide steps that became wrong):
  - `docs/capture.md` table row “Bare public URL”, “Saving links to your reading queue” (drop `file it later` as the happy path; keep it as the typed-hatch line), dry-run verdict table.
  - `docs/guides/save-link-to-reading-queue.md` first example becomes `bob capture 'https://example.com/article @sase'` (or `-r sase`). Inbox example becomes the hatch.
  - `docs/reference/mac-capture/protocol.md` File under paragraph: Esc no longer keeps the default; list omits inboxes; last-used first only if area/project.
  - clap help via `just docs-gen` if the refuse is mentioned in `--help` examples.
- **CLI freeze.** No new `bob capture` subcommand. No public flag required. Do not add `--require-ref-parent`. A hidden `--allow-default-ref-parent` would reopen the hole; do not add it.

### Memory

After landing, a new decisions strand, working title **Queued capture refs name their parent**:

- **Claim.** A queued `bob capture` reference names an area or project (or a typed inbox hatch). Keep pull may default to `gkeep_inbox`. Library hits need no parent. File under never preselects an inbox and Esc never authorizes `source: "default"`.
- **Rejected alternatives.** Mac-only `@foo` check; `Need::RefParent`; hidden default-off flag; auto-insert last-used; banning the typed inbox hatch; a new sigil.
- **Reopens when.** Bryan wants CLI scripts to keep `bob capture URL` as a one-token inbox dump, or Keep pull should lose its inbox default too.

Do not edit File under’s protocol paragraph in place as if it were a decision; it is a command contract.

### Tests that earn their keep

- Bare URL dry-run and real submit: `ref_parent_required`, no job, no `mac_inbox.md` write. Inverts today’s `file it later` assertions.
- `URL @sase`, `@sase URL`, `@@sase\nURL`, `-r sase`: still queue under `sase`, `source` explicit or global as today.
- `URL @mac_inbox` and `-r mac_inbox`: still queue, `source: "explicit"`, hatch copy (not `file it later` as an untyped default).
- Library hit without a route: still `already in library`, no refuse.
- `%l` without a parent: same refuse; `%l @sase` still queues listen under `sase`.
- Bulk two URLs, no `@@`: batch refuse, nothing staged. `@@sase` then two URLs: both queue under `sase`.
- `-R 'https://…'`: still a task in `mac_inbox` (task default is out of scope).
- Unresolvable `@nope`: today’s near-miss, not `ref_parent_required`.
- gkeep pull without `-P`: still `gkeep_inbox`.
- Mac: auto-open on parse for a queueable bare URL; first row is last-used area/project or first non-inbox target, never `mac_inbox`; accept splices ` @sase`; Esc then Return stays on the refuse and does not print `Would queue → mac_inbox`; library hits still never open File under; bulk still never auto-opens.
- Latency: no new capture-targets scan in the keystroke lane (reuse the cache snapshot).

### Phasing

One release day so the `!` ships once:

1. Planning refuse + inverted CLI tests.
2. Teaching error / JSON code / docs table.
3. Mac parse-based auto-open, eligible kinds, Esc behavior, inverted panel tests.
4. Guide + protocol paragraph.
5. Decision record after the train.

Keep pull, `-R`, and ordinary task defaults are not in this change.

## Alternatives rejected

| Alternative | Why not |
| --- | --- |
| Literal Mac-only “must type `@foo`” | Second grammar. Esc then Return still submits if bob accepts default. Return on File under already types `@mac_inbox`. |
| Put `RefParent` in `needs` | Parse is lexical. Library hits would become incomplete. `ref_parent` is outside `needs` on purpose. |
| Hidden `--require-ref-parent` default off | Inbox-route analog. CLI and any client that forgets the flag keep dumping to `mac_inbox`. |
| Reorder File under only, keep default submit | Esc then Return still files inbox. The cheap path stays the wrong path. |
| Auto-insert last-used and skip the list | Silent birth routing. Last-used might be stale. File under exists to *show* the destination. |
| Ban inbox parents, including typed `@mac_inbox` | Over-tight. File-later is a real hatch; it must be typed, not defaulted. |
| New sigil or `%` directive for “file under” | `@` already says where. `%` says how. |
| Require parent on library hits too | Recapturing a known URL would fail without `@route`. Today that submit is a successful no-op. |
| Change Keep pull in the same patch | The vault task exempts it. Different front door, attended batch, existing interactive parent picker. |
| `bob ref create` as the panel submit | October research already rejected inline clip (10–150 s, 20 s Mac timeout, live preview). Queue a job; this task is only about *where* the job is parented. |

## Open questions for Bryan

1. **Typed inbox hatch.** This report keeps `@mac_inbox` / `-r mac_inbox` as an explicit file-later path and removes inboxes from File under. Confirm that, versus hiding the hatch entirely.
2. **CLI `!`.** `bob capture 'https://…'` becomes a teaching error. Scripts and the save-link guide must add `-r` or `@`. Accept the `!` (recommended), or keep CLI default and enforce only in the panel (this report rejects that as a second grammar).
3. **First-time File under.** With no last-used area/project, the first row is the first non-inbox capture-target. Confirm that typing to filter is acceptable for the first paste; after one Cmd-Return, last-used makes the rest fast.

## Risks

- **Dry-run / File-under coupling.** If planning refuses before Mac auto-open is rewired, the panel shows Preview failed and never offers the list. Land bob refuse and Mac parse-based auto-open in one usable pair; do not ship the `!` to a Mac that still waits on `placement == "queued"`.
- **Muscle memory.** Paste → Return currently means inbox (via accept of row 0). Afterward paste → Return inserts the selected area/project and waits for a second Return, or paste → Cmd-Return submits. Document Cmd-Return as the one-chord path.
- **Empty target cache.** File under already no-ops when `targetCacheSnapshot` is empty. bob’s refuse then becomes the only UI. That is honest; do not invent a Swift fallback list.
- **Bulk surprise.** A ten-URL paste that used to queue ten inbox jobs will fail until `@@route` is added. Teaching copy must mention `@@`.
- **Hatch abuse.** If Bryan starts typing `@mac_inbox` on every link, the constraint is bypassed. File under omitting inboxes makes that a deliberate extra token, which is the point.

## Sources and provenance

Independent pass, 2026-12-09. Did not read sibling swarm reports (`__cdx`, `__cld`, `__mus`, `__gem`). Governing decisions were read through `sase memory read roster:decisions` and the records named above. Prior URL-intake synthesis was read as `sase artifact read research:202610/url_capture_ref_intake_routing/url_capture_ref_intake_routing__final.md` (File under did not exist yet; capture queued under inbox as the v1 fallback). Vault parent counts are a read-only walk of `~/bob/ref` on 2026-12-09.

Figures authored and render-verified by grk with `@mermaid-js/mermaid-cli@12.0.0` and the PDF-mirroring config (DejaVu Sans, `useMaxWidth: false`, fit ≥ 75%).
