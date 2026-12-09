# Should a captured URL have to name its parent? (`^require-target-file-for-url-capture`)

*Researcher: cld · 2026-12-09 · Bob task: [[bob#^require-target-file-for-url-capture]]*

> **Task as written:** "Start requiring `@foo` token with URL captures from the capture
> panel! URLs that are captured in Google Keep can keep using the [[gkeep_inbox]] area
> note, but URLs (which create ref notes) captured from the capture panel should be
> required to specify which area/project they belong to."

## TL;DR

- **Yes, do it.** The change is small and cheap, and it is the right call. But build it
  as **one bob-cli planner refusal that applies to every `bob capture`**. Do not build it
  as a panel-only gate or a Mac-side submit block.
- **Today the panel only asks softly, and the ask has holes.** Bob Mac Capture already
  opens a **File under** picker for a bare URL. Esc keeps `mac_inbox`. The picker never
  opens until the dry-run preview has settled, and never for multi-item drafts, so a
  quick Return or a pasted list still files under `mac_inbox`. This morning's
  `interoperable-context.org/en/letter` capture shows the failure. It was born in
  `mac_inbox` at 07:47 and moved by hand to `sase_blog_v1_draft` 3½ minutes later.
- **You already file at capture time almost every time.** Of 45 web-derived reference
  notes born since 2026-09-15, 44 already had an explicit parent at birth. Today's is
  the only `mac_inbox` birth. No live reference note in the vault has
  `parent: [[mac_inbox]]`. The default is an accident path, not a used feature, so
  requiring a parent costs almost no friction.
- **Capture is the last attended path that still defaults.** `bob ref create <URL>`
  already refuses without `-P` (`--parent is required`). Capture is the only place a
  human is present and Bob still picks the parent silently. Keep pull is unattended and
  should keep `gkeep_inbox`, as the task says.
- **Adjustments I recommend (each marked ⚠️ in §5):**
  - Apply the rule to the CLI too, not only the panel.
  - Accept `@@route` and `-r route`, not just `@foo`.
  - Accept an explicit `@mac_inbox` as a conscious "file it later".
  - Exempt library hits, which write nothing.
  - Ship the Mac change *first*, so the File-under picker keeps opening on its own.

---

## 1. What happens today

| Surface | Parent selection for a bare URL that becomes a reference | Source |
| --- | --- | --- |
| `bob capture URL` (CLI, panel submit, and preview) | `@route` / `URL @route` → `explicit`; `@@route` → `global`; `-r route` → `explicit`; otherwise **`mac_inbox`, source `default`**, with preview detail `· file it later` | `src/native/capture_language/draft.rs:1573-1585`, `src/native/capture/plan.rs:2742-2756`, `docs/capture.md:1772-1790` |
| Bob Mac Capture panel | Auto-opens **File under** (last-used parent first, then `mac_inbox`) only when: one item, `ref_parent.source == "default"`, the dry run **succeeded** with a queueable verdict (`not_found`/`legacy`/`unknown`), trigger was an edit, no other picker open, and this URL wasn't Esc-dismissed. **Esc keeps the default.** | `bob-mac-capture: Sources/CaptureCore/CaptureRefFileUnder.swift`, `Sources/BobMacCapture/CapturePanelModel.swift` (`maybeAutoOpenFileUnder`) |
| `bob ref create URL` | **Refuses without `-P`**: `--parent is required` (verified live) | plan J1 in `plan:202610/ref_tasks_live_with_parent.md` |
| `bob gkeep pull` | Keep note route > `-P` > sticky TTY prompt > `gkeep_inbox` | plan J3, `src/native/ref_jobs/spool.rs:116-123` |

The current split comes from decision **J3** of the "Ref tasks live with the work they
serve" epic (`bob-cli-5y`): *"Prompt where a human is present (Mac picker, gkeep pull on
a TTY). Unattended paths default to the inbox area note."* J3 was never recorded as a
decisions strand. The epic declined that memory change, and `bob-cli-5y.12` notes it as
a PROPOSED FOLLOW-UP.

This task tightens J3's "prompt" into a "require" for the capture path. That is a policy
change and should get its own decision record (§6.8).

### Governing decisions

- `decisions:mac-capture-is-a-thin-client`: the rule has to live in bob-cli. The app
  only presents it.
- `decisions:reference-parent-is-projected-eagerly`: the parent is not a filing label.
  It is where the reading task lives, and so which project's lanes, caps, and Today the
  task counts in. Picking it at birth is worth something.
- `decisions:references-are-ingested-at-birth`: the job carries the parent, and the
  fallback task lands in `<parent>.md`.
- `decisions:capture-sigils-say-where-what-how`: `@` says *where*. Requiring it for
  references is in keeping with the grammar.
- `decisions:capture-keystrokes-have-latency-budgets`: the check must not add a lane
  cost (§6.6).
- `gotchas` / `decisions:bob-cli-releases-ride-a-daily-train`: this is a CLI contract
  break, so the commit needs `!`.

## 2. Evidence

### 2.1 Where web references are born

I took every `ref/{blogs,papers,podcasts,books,docs}/*.md` added since 2026-09-15 and
read its `parent:` from the commit that added it (`git log --diff-filter=A`):

| Birth parent | Count | Notes |
| --- | --- | --- |
| A named area or project (`sase`, `sase_blog`, `obsidian_ref`, `sase_goals`, `job_update_cv`, …) | 39 | Explicit `@route`, `-r`, or `bob ref create -P` |
| `gkeep_inbox` | 5 | Keep pulls (3 podcasts, 2 blogs), which this task leaves alone |
| **`mac_inbox`** | **1** | `ref/blogs/letter.md`, today 07:47 |

Caveat: the 39 include references made with `bob ref create -P`, which cannot default.
So this table does not give the true default rate for panel captures alone. It does show
that filing at birth is your normal habit.

Across all 1,509 reference notes in the vault, **none** currently has
`parent: "[[mac_inbox]]"`.

The ref-job spools tell the same story. The Mac shows 3 retained jobs; athena and apollo
show 0 with `--all`. Of the Mac's jobs, today's and one from 2026-10-11 used
`parent: mac_inbox`. The October one fell back after a listen failure. Every queued URL
capture in that history came from the Mac.

### 2.2 Today's incident

- `5e481e724` (07:47:24): `bob ref jobs run: ingest blogs/letter` adds
  `- [ ] #task #ref [[ref/blogs/letter|Interoperable Context]] … ^ref-letter` to
  `mac_inbox.md`.
- `0ae041b15` (07:49:32): you file this task in `bob.md`, between the capture and the
  repair.
- `cdd2101aa` (07:50:56): the task moves to `sase_blog_v1_draft.md`. Bob's eager
  residence rule rewrites the reference's `parent:` in the same edit. The existing
  "inspired by" back-link on a `gkeep_inbox` task is re-pointed from
  `mac_inbox#^ref-letter` to `sase_blog_v1_draft#^ref-letter`.

So the cost of one miss was one Ctrl+Shift+M and about 3 minutes. Small, but it happens
every time, and it relies on you noticing.

### 2.3 Why the soft picker misses

Per `maybeAutoOpenFileUnder`, the File-under list does **not** open when:

1. **Return beats the preview.** The list waits for a successful dry run. The client's
   own comment on `--require-inbox-route-choice` admits Return can beat the live preview
   (`BobProcessClient.swift:157-161`).
2. **Esc.** Esc deliberately keeps `mac_inbox`.
3. **Multi-item drafts.** A pasted list of URLs, or a URL plus other items, never
   auto-opens. The whole list lands in `mac_inbox`.
4. **The target cache is empty**, or another picker or prompt is open.

A prompt the user can skip by accident is not a requirement. Only Bob refusing the
capture closes all four holes, and it closes them in the same place for every client.

## 3. Is this a good idea? (critique)

**For:**

- **It matches how you already work** (§2.1). Requiring the parent mostly turns an
  accidental default into a prompt you were going to answer anyway.
- **It completes a symmetry the codebase already half-has.** The attended explicit path
  (`bob ref create`) refuses without a parent. The unattended paths (Keep, fallbacks)
  default to their inbox. Capture is the odd one out.
- **The parent decides real behavior**: lanes, Ready caps, Today, project lifecycle, and
  where a failed clip's ⚠️ fallback task lands. A desktop URL capture is a deliberate
  act, and you usually know why you saved the link while you are looking at it.
- **It is cheap.** The verdicts the check needs are already computed. Route completion
  and File under already exist. The refusal-plus-card pattern already exists
  (`inbox_route_choice_required`, `root_holds_no_tasks` with a teaching rewrite).

**Against, with answers:**

| Concern | Weight | Answer |
| --- | --- | --- |
| GTD says capture should be frictionless, so clarifying belongs later | Real | Keep pull, your mobile and fast path, keeps its inbox default. On the desktop, an explicit `@mac_inbox` stays a one-token "I don't know yet" (§5, A3). Leaving that out would force guesses, and a reference misfiled into the wrong project is harder to find than one in an inbox you triage. |
| Benefit is modest: one observed miss in about 2 months | Real | True, so keep the build small. No config knob, no hidden flag, no new picker. If it grew beyond a small bob-cli change plus a small Mac change, I would say skip it. |
| CLI contract break (`bob capture URL` stops succeeding) | Low | No CLI or agent host has queued a capture ref job (§2.1). Agents use `bob ref create -P`, which already requires a parent. Mark the commit with `!` per the release-train gotcha. |
| Bulk pastes get more tedious | Low | `@@route` on the first line covers every reference in the draft, and the refusal should say so. |
| A dry run that refuses shows red as soon as you paste | Cosmetic | A new Mac opens File under on the refusal code and can style it as a prompt, not an error (§6.4). An old Mac still shows a clear, actionable message. |

**Verdict:** worth doing, narrowly.

Do **not** widen it to plain URL *tasks*: excluded hosts, `-R`, URL plus prose, and
Gmail URLs. Those are inbox tasks, exactly like any other routeless capture, and the
task's reason (references need a home) does not apply to them.

## 4. Options considered

| # | Approach | Closes all 4 holes? | Thin-client OK? | Cost | Verdict |
| --- | --- | --- | --- | --- | --- |
| **A** | **bob-cli planner refusal (`ref_parent_required`) for every `bob capture` when a reference would queue with source `default`** | Yes | Yes | bob-cli small–medium; Mac small | **Recommended** |
| B | Panel-only: a hidden `--require-ref-parent` guard the Mac sends on submit, as with `--require-inbox-route-choice` | Yes (after the capability handshake) | Yes | Hidden flag plus a positive capability advert (an old bob would file an unknown flag *as task text*, `BobProcessClient.swift:2245-2250`), and a dry run that disagrees with submit | Over-built. The inbox-route guard is panel-only because its answers are opaque card keys a CLI user can't type. A reference parent is just `@route` or `-r`, which anyone can type. |
| C | Mac-only: File under can't be dismissed, and Return is blocked while `source == "default"` | No (Return can still race the preview) | **No**: the app would be making a policy decision | Mac only | Rejected by `decisions:mac-capture-is-a-thin-client` |
| D | Smarter default: the current Pomodoro's home, or a sticky last-used parent instead of `mac_inbox` | n/a | Yes | Medium | Rejected. It misfiles silently. Today's capture happened during a `gtd` PLAN Pomodoro but belonged to `sase_blog_v1_draft`. A wrong silent guess is worse than the inbox. |
| E | Status quo plus better triage | No | Yes | 0 | Defensible given the low miss rate, but it doesn't do what you asked |

## 5. Adjusted requirements (⚠️ = my change to the task as written)

- **R1. The rule.** A `bob capture` item that would **queue a reference job** must name
  its parent. Queueing means `kind: ref` with library verdict `not_found`, `legacy`, or
  `unknown`. Otherwise Bob refuses the whole draft, writes nothing, and stages no job.
- **R2 ⚠️ Applies to the CLI too, not just the panel.** The panel is a thin client of
  `bob capture`, so a panel-only rule would need a hidden guard flag and a capability
  handshake (option B) to protect a CLI path nobody uses for URLs. One rule everywhere
  is simpler to state, test, and document:

  > Every attended reference creation names its parent: `bob ref create -P` and
  > `bob capture`. Only unattended intake (Keep, clip fallbacks) defaults to its inbox.
- **R3 ⚠️ Any explicit source counts, not just an inline `@foo`.** Accepted forms:
  - a local `URL @route` or `@route URL` (source `explicit`);
  - a plain `@@route` declaration (`global`), which is the natural answer for bulk
    pastes;
  - `-r route` (`explicit`).

  Aliases resolve as they do today (`URL @bob-cli` → `bob`).
- **A3 ⚠️ An explicit `@mac_inbox` (or another inbox file) is allowed.** It is a
  conscious "file it later", not an accident. The task said "area/project", and inbox
  files *are* area notes. The point of the change is to kill the *silent* default, not
  to ban deferral.
  - If you want the hard line, the stricter variant is a one-line extra check:
    `resolved.kind_name() == "inbox"` → refuse, with a hint to name an area or project.
    I don't recommend it; see the GTD row in §3.
- **R4 ⚠️ Library hits are exempt.** `in_library`, `in_intake`, `clipping`, and
  `duplicate` write nothing and queue nothing, so their parent is moot. Requiring
  `@route` there would be pure friction. It would also be misleading, because the
  `@route` is silently ignored on an unchanged item. Pasting a URL to ask "do I already
  have this?" should keep working with no route.
- **R5. Unchanged paths:**
  - Keep pull (`gkeep_inbox`, `-P`, TTY prompt);
  - plain URL tasks (excluded hosts, dotless hosts, `-R`, URL plus prose or markers,
    Gmail URLs);
  - `%l` semantics;
  - the job fallback, which lands in `<parent>.md`.
- **R6 ⚠️ Mac ships first.** Today's File-under auto-open fires only on a *successful*
  dry run. Once Bob refuses the default, that trigger never fires again. The Mac must
  learn to open File under from the refusal *before* bob-cli rides the release train.
  The Mac change is additive and harmless against today's bob.
- **R7 ⚠️ Demote `mac_inbox` in File under.** Today it is pinned second. Under the
  requirement, a pinned inbox row turns the gate into "↓↵" muscle memory. Keep it
  reachable by typing `mac`, but drop the special slot. (Optional, but cheap.)
- **R8 (nit).** The task is typed `FIX`. It is really a policy and behavior change
  (`BUILD`). It doesn't matter for the work, only for stats.

## 6. Recommended solution

### 6.1 bob-cli: one batch-level refusal

Right after `assign_ref_verdicts` (`src/native/capture/plan.rs:525`) and before any item
is planned:

1. Collect every reference item whose `ref_source` is `RefParentSource::Default` and
   whose assignment verdict is in `{not_found, legacy, unknown}`.
2. If there are any, return a single
   `CaptureError::usage_code(message, "ref_parent_required")` with an `extra` payload
   (mirroring `inbox_route_choice_required` in `src/native/capture/output.rs:8681`):

   ```json
   "ref_parent_required": [
     {"item": 1, "url": "https://example.com/essay",
      "display": "example.com/essay", "verdict": "not_found"}
   ]
   ```

   This runs in the planner, so `--dry-run` and the real submit refuse identically. The
   preview stays truthful. Nothing is written and no job is staged.
   `staged_jobs` is never populated on this path.
3. Use teaching copy, in the style of the existing `@root` refusal.
   - Single item:

     ```text
     capture item 1: example.com/essay would become a reference, which needs a home — add @<area-or-project> (for example `https://example.com/essay @sase`), @mac_inbox to file it later, or -R to keep it a task
     ```
   - Several items: list the item numbers, and lead with `@@<route>` on the first line
     to file them all.
4. Keep `ref_parent.source: "default"` in `capture-parse`. It is lexical and stays
   additive, and the Mac keys on it. Do **not** add a lexical `needs: ["ref_parent"]`.
   `capture-parse` can't see the library verdict, so it would wrongly block library hits
   (R4), and the panel's generic `needs` handling would gate Return on them.
5. The same rule applies automatically to bulk-template rows that expand to a bare URL.
   They already carry `ref_source` (`draft.rs:2607-2619`).
6. `RefParentSource::Default` stays, for library hits (whose result still reports the
   resolved default parent) and for back-compat. `default_parent_for_source("capture")`
   in the spool stays for jobs written by older bobs.

### 6.2 What stays the same

- `routed: false` / `placement` / `ref.parent` JSON on successful reference items.
- Keep pull.
- `bob ref create`.
- `-R`.
- `highlights.url_routing.capture: false`, which already makes every URL a task.

### 6.3 Tests (bob-cli)

Update `tests/cli/capture/ref.rs`. It has 19 `mac_inbox` mentions, mostly bare-URL
happy paths that should now add `@mac_inbox` or assert the refusal. Add cases for:

- a bare URL refuses with `ref_parent_required` (exit and JSON `error.code` plus
  payload) in both dry-run and real modes, with no job file and the vault
  byte-identical;
- `URL @sase`, `@sase URL`, `@@sase`, `-r sase`, and `URL @mac_inbox` all queue;
- `in_library`, `in_intake`, `clipping` (spool hit), and in-draft `duplicate` pass
  without a route;
- a pasted multi-URL list refuses once, listing every item, and `@@route` fixes it;
- a mixed draft (URL plus task) refuses the whole batch;
- `URL %l` follows the same rule;
- a template row URL follows the same rule;
- `-R URL` stays a task in `mac_inbox`.

The `ref_grammar.rs` lexical-source tests stay as they are.

### 6.4 Bob Mac Capture (ship first)

1. **Open File under from the refusal.** On a preview or submit failure with
   `code == "ref_parent_required"` and exactly one payload row, call the same
   `fileUnderCompletion` path that `maybeAutoOpenFileUnder` uses today. Keep the
   existing Esc, URL-change, and picker-precedence rules.
   - Show the status as a prompt ("Choose where this link belongs"), not a red error.
   - With several payload rows, show Bob's message, which teaches `@@route`, without
     auto-opening.
2. **Keep the old success trigger.** It still fires against an older bob, so the Mac
   change is safe to land before bob-cli.
3. **R7:** drop the pinned `mac_inbox` slot in `CaptureRefFileUnder.orderedTargets`. The
   order becomes last-used, then cache order.
4. **Docs:** update `docs/capture-panel.md` (File under: "Esc closes the list; submit
   still needs a parent"), `docs/protocol.md` (the new code and payload), and the
   fixtures.
5. Gate on macOS CI at the exact SHA (per the linked-repo note).

### 6.5 Docs (bob-cli)

- `docs/capture.md`: the table rows at lines 102-106; the "Saving links to your reading
  queue" section (drop the `mac_inbox` default and `· file it later` from the
  `not_found` detail, and add the refusal and its exemptions); the refusal-code list at
  line 8777 or so.
- `docs/reference/capture-syntax.md`.
- `docs/guides/save-link-to-reading-queue.md`: its first example is exactly the form
  that will now refuse.
- `docs/reference/json-outputs.md`: the new `error.code` and payload.
- CLI help in `src/native/capture/cli.rs` (around lines 80, 176, and 609).
- Run `sase memory read docs` before editing, per `sase/memory/docs.md`.

### 6.6 Latency

Zero added lane cost. The check reads verdicts `assign_ref_verdicts` has already
computed, and the refusal makes the preview path *shorter*. State "no lane cost" in the
commit per `decisions:capture-keystrokes-have-latency-budgets`.

### 6.7 Release

Use a breaking `feat(capture)!: require an explicit parent for queued URL references`
on the daily train. Don't touch `Cargo.toml` or `CHANGELOG.md`. The order is: Mac PR
green on macOS CI, then bob-cli lands, then the next train.

### 6.8 Memory

After landing, propose (through `/sase_memory_write`) a decision strand, e.g.
`attended-reference-captures-name-their-parent`. It would record:

- **Claim:** R1–R4.
- **Rejected:** options B–E, with the reasons in §4.
- **Cost:** one CLI break; bulk pastes need `@@`.
- **Reopens when:** inbox-parented reference births become common again, or a new
  unattended capture client appears.

It also retroactively records the J3 asymmetry. The `bob-cli-5y.12` follow-up on that
can be closed by the same record.

### 6.9 Size

- bob-cli: about 1 small–medium phase. The refusal is around 40 lines, plus tests and
  docs.
- Mac: 1 small phase (trigger, ordering, docs, fixtures).
- One epic with two phases, Mac first.

## 7. Open questions for Bryan

1. **A3:** keep explicit `@mac_inbox` as an escape hatch (recommended), or refuse inbox
   parents for references so that only an area or project counts?
2. **R2:** OK with the CLI refusing too? If you want `bob capture URL` in a terminal to
   keep defaulting, the fallback is option B (a hidden guard plus a capability advert).
   It works, but it is more machinery for a path the evidence says is unused.
3. **R7:** demote `mac_inbox` in File under, or leave it pinned second?
