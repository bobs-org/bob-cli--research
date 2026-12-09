# Require a target for URL captures from the capture panel — research (`__mus`)

Question: `^require-target-file-for-url-capture` in `~/bob/bob.md` asks to start
requiring an `@foo` token with URL captures from the capture panel, while
letting Google Keep URL captures keep using the `gkeep_inbox` area note. URLs
create ref notes, so the panel should force the author to say which
area/project the new reference belongs to.

Short answer: the instinct is right (default `mac_inbox` parents for new refs
create refile debt), but the task as written should not be implemented
literally. A global "bare URL without `@route` refuses" breaks fast capture,
cannot tell the panel apart from the CLI, and leaves "what counts as `@foo`"
undefined. Recommend an opt-in strict mode instead: `capture-parse` reports
`needs: ["ref_parent"]` on would-be-default new-job refs, plus a new
`bob capture --require-ref-parent` flag that the Mac panel passes on submit.
Without the flag, behavior stays exactly as today. With it, only new-job refs
that would file under the default parent refuse. Keep the Keep pipeline
untouched.

## 1. What the task actually says

Verbatim (one body line plus work log):

> URLs that are captured in Google Keep can keep using the `gkeep_inbox` area
> note, but URLs (which create ref notes) captured from the capture panel
> should be required to specify which area/project they belong to.

Adjustments I am making to the requirements (all justified below; none of
this is in the task text):

1. "Required" means a **caller-opt-in refusal**, not a new global capture
   rule. The panel opts in; the CLI, scripts, pipes, and tests keep the
   current default.
2. "URL captures" means **only bare-URL ref items that would queue a new job**
   (`not_found` / `legacy` / `unknown` verdicts). Already-known URLs
   (`in_library`, `in_intake`, `clipping`, `duplicate`), tasks with URLs in
   them, `-R` captures, excluded hosts, non-episode Spotify / non-book
   Audible / Gmail URLs, and anything more than a bare URL are out of scope.
3. "`@foo`" means **an explicit, eligible, non-inbox area/project route**,
   satisfied by a leading/trailing `@route`, a `@@route` global declaration,
   or a forced `-r route`. An explicit `@mac_inbox` / `@gkeep_inbox` /
   `@inbox` does **not** satisfy strict mode, and invalid routes (bank, root,
   album, closed project, daily, period, ref, missing note) keep their
   existing refusals.
4. Keep (`bob gkeep pull`) is **entirely out of scope**: no behavior change,
   no shared flag.

## 2. Current behavior (verified in tree)

### 2.1 Bare-URL capture queues a ref job under `mac_inbox`

`docs/capture.md` ("Saving links to your reading queue"): a draft item that
is nothing but one bare public link becomes `kind: "ref"` instead of an inbox
task. `bob capture 'https://example.com/essay'` saves a background job under
`mac_inbox`. Exactly one leading/trailing `@route`, a bare URL under a plain
`@@route`, or a bare URL with `-r route` files it under that route instead
(aliases resolve; source is `explicit`, `global`, or `default`). `-R` keeps it
a task. Anything more (extra word, `#tag`, `%s`, `%p`, `%c`, operator, child
line, `-s/-t/-S/-c/--task-ref`, second `@route`) keeps it a task.

Preview follows the library verdict (`not_found`, `legacy`, `unknown`,
`in_library`, `in_intake`, `clipping`, `duplicate`); real submit prints
`queued <display> → <parent>` with `clipping in the background · reading
task lands in <parent>.md` (`· file it later` for `mac_inbox`). Submit never
touches the network; a detached worker clips through the `bob ref create`
engine, and on failure the link falls back to the parent note with a `⚠️`
child plus retry command. `--dry-run` writes nothing including no job.
`ref_parent: {token, source}` (`explicit|global|default`) and `ref_listen`
spans are already exposed by `capture-parse`.

Classifier and policy live in `src/native/url_routing/intent.rs`,
`src/native/url_routing/policy.rs`, and `src/native/url_routing/verdict.rs`
(one classifier, shared by capture, Keep, and previews; nothing here touches
the network). Reference-item tests live in `tests/cli/capture/ref.rs` and
`tests/cli/capture/ref_grammar.rs`.

### 2.2 Keep already has its own parent selection

`docs/gkeep.md` ("URL-only notes go to the reading queue"): a URL-only Keep
note clips inline instead of becoming a task. Parent order is valid note
`@route` first, then explicit `-P/--parent`, then one TTY prompt per URL
(`File example.com/essay under [gkeep_inbox]:`), else `gkeep_inbox`. Invalid
note routes warn and fall through; invalid `-P` fails before any clip. This
is why the task's Keep exemption is correct: Keep is frequently
non-interactive (scheduled pulls), and it already prompts when it can.

### 2.3 The panel is indistinguishable from the CLI today

Glossary `Capture` plus `decisions:mac-capture-is-a-thin-client`: the panel
submits the whole draft as exactly one `bob capture` call and hides only on
success. There is no `--from-panel` / entry signal in `bob capture` today, so
"panel-only" cannot be enforced server-side without a protocol addition. Any
global grammar change hits the CLI, pipes, Raycast/Shortcut/zsh clients, and
all existing tests equally.

## 3. Governing decisions and docs

Read via `sase memory read roster:decisions` plus glossary `Capture`,
`Capture Panel`, `Reference Note` before recommending (per
`decisions:decision-rules-are-read-at-planning-time`):

- `decisions:mac-capture-is-a-thin-client` — grammar, completion, preview,
  and mutation live in bob-cli + `docs/capture.md` first; the Mac renders
  `capture-parse` / `capture-complete` / `capture --dry-run` JSON and never
  decides syntax. A panel-only rule therefore needs a bob-cli flag or `needs`
  value plus a Mac decode/present half. Additive JSON only; a new
  `schema_version` is rejected.
- `decisions:capture-sigils-say-where-what-how` (`@` says where) — requiring
  `@route` on refs is grammatically coherent, but it is still new friction on
  the fastest path.
- `decisions:capture-keystrokes-have-latency-budgets` — every capture change
  must state its lane cost with bench before/after. A refusal path is cheap,
  but it still needs the bench.
- `decisions:reference-parent-is-projected-eagerly` — for v2 refs the reading
  task's residence, the managed embed, and `parent:` agree after every write;
  `bob ref reparent` moves all three. This is the real cost of a bad default:
  a `mac_inbox` reading task is cheap to create and slightly expensive to fix
  (two-engine rule, shared vectors, scan backstop). It argues for better
  upfront routing, but it also proves cheap repair already exists
  (plus the Mac "Change Parent" card).
- `decisions:references-are-ingested-at-birth` — intake files promptly; the
  parent chosen at capture time sticks.
- `decisions:bob-cli-releases-ride-a-daily-train` — CLI/JSON contract breaks
  get `!`, no version/CHANGELOG edits by agents.
- `docs/capture.md`, `docs/gkeep.md`, `docs/ref.md`, `docs/ref-jobs.md` are
  the contracts; the Mac contract is JSON over `bob` subprocesses.

## 4. Critique: is this a good idea?

The core observation is sound. A bare panel URL today silently chooses
`mac_inbox`, prints `· file it later`, and creates a ref note whose reading
task lives in an inbox. Inbox parents are valid (`area/project/inbox` all
supply row parents per `docs/ref.md`), but they are almost never the intended
residence, and every one becomes a later `bob ref reparent` (or Change Parent
card) plus embed/`parent:` repair. Front-loading one `@route` token removes a
whole triage step for the highest-value captures (articles, papers, episodes,
books).

But a literal global requirement is a bad trade:

1. **It violates inbox philosophy.** Capture is fast by design; triage is a
   separate step with purpose-built tools (reparent, Change Parent card,
   `bob ref list`). Blocking submit on classification loses URLs (user
   abandons the panel) to save a cheap later move. GTD-style systems
   deliberately defer filing.
2. **It cannot be panel-scoped without new protocol.** As noted above,
   `bob capture` sees no caller identity. The task wants panel-strict plus
   CLI-lenient, which is impossible until the panel passes an explicit
   strictness signal.
3. **The requirement is under-specified.** Does `@@sase` satisfy it? Does
   `-r sase`? Does `URL %l` without a route? Does a pasted block of five bare
   URLs need five tokens or one global? Does `URL @mac_inbox` (explicit but
   still inbox) pass? Does an already-known URL (no new job, no new parent)
   block? What about excluded hosts, `-R`, or `URL + prose` (already tasks)?
   Each needs an answer or the implementation will guess.
4. **Bulk and non-interactive paths break.** A pasted blank-line-free block
   splits one line per item; forcing per-line tokens makes the common
   "paste five links, file all under `@sase`" flow (`@@sase` + bare URLs)
   either illegal or inconsistently legal. Scripts and pipes that rely on the
   `mac_inbox` default would start failing.
5. **Double implementation + contract break.** Per the thin-client rule this
   lands twice (bob-cli first, Mac second, macOS CI gated), needs a new
   `needs` value and/or refusal code, additive JSON, docs, and Hawks-style
   fixture updates. That is the right cost for an opt-in feature and the
   wrong cost for a surprise global refusal. It also needs the keystroke-lane
   bench.

A softer variant captures ~80% of the value with ~20% of the risk: keep the
default, but make the panel surface the parent choice so clearly that leaving
`mac_inbox` feels like an explicit decision, and make post-queue refiling
one gesture. The strict refusal should exist, but only where the caller asks
for it.

## 5. Options considered

| Option | Shape | Upside | Downside |
|---|---|---|---|
| A. Global refuse | Bare new-job URL without explicit route refuses everywhere | Simplest spec; no new flag | Breaks CLI/scripts/pipes/tests; panel scoping impossible; most friction |
| B. Strict flag + `needs` (recommended) | New `needs: ["ref_parent"]` preview + `bob capture --require-ref-parent`; panel passes it | Panel-strict, CLI-fast; additive contract; Keep untouched | Two halves (CLI + Mac); needs docs/tests/bench |
| C. Panel-side only block | Mac refuses submit when preview parent is default | No CLI change | Violates thin-client rule (grammar decision in Swift); drifts |
| D. Warn, never refuse | Keep default; strengthen `· file it later` + Change Parent nudge | Zero breakage | Does not deliver what the task asks; debt remains |
| E. Heuristic auto-route | Route by host/type/history | No typing | Wrong guesses create worse debt than `mac_inbox`; new model to own |

Only B satisfies "panel requires, Keep keeps default, CLI keeps default"
without forking the grammar.

## 6. Recommended solution (B, scoped strict mode)

### Behavior

- `capture-parse` (and `--dry-run` JSON): a bare-URL ref item whose parent
  source would be `default` (`mac_inbox`) **and** whose verdict would queue a
  new job (`not_found`, `legacy`, `unknown`) gains `needs: ["ref_parent"]`
  plus the existing `ref_parent: {token: null, source: "default"}`. This is
  additive preview information, not a refusal. The Mac renders it as an
  inline parent picker. Verdicts that queue nothing (`in_library`,
  `in_intake`, `clipping`, `duplicate`) never gain the need. Tasks,
  `-R` items, excluded hosts, and non-bare URLs are unaffected.
- `bob capture --require-ref-parent` (name bikeshed at plan time; the
  semantic is "refuse default-parent new-job refs"): with the flag, such an
  item refuses the whole batch (all-or-nothing, like other capture refusals)
  with a teaching error naming the fix (`add @route, @@route, or -r route;
  URL %l follows the same rule`). Without the flag, today's behavior is
  byte-for-byte identical.
- What satisfies strict mode: leading/trailing `@route`, `@@route` global, or
  `-r route`, resolving through the strict resolver to an **eligible
  non-inbox area or open project** (aliases canonicalize; `@bob-cli` →
  `bob`). Explicit `@mac_inbox`/`@gkeep_inbox`/`@inbox` refuses as
  `ref_parent_is_inbox` ("that route is still an inbox — pick the
  area/project it belongs to"); bank/root/album/closed/daily/ref/missing keep
  their existing refusal codes. One `@@sase` satisfies N bare URLs in a bulk
  block; a mix of default and explicit lines still refuses (the default lines
  are named). `URL %l` obeys the same parent rule.
- Keep: no change. Note `@route` > `-P` > TTY prompt > `gkeep_inbox` stays.
  The new flag is a capture flag and does not exist on `gkeep pull`.

### Why this shape

- Panel and CLI diverge by **explicit caller intent** (flag present or not),
  which is the only panel-vs-CLI signal compatible with the thin-client
  decision.
- Already-known URLs never block: there is no new parent to choose, so
  blocking would be pure annoyance.
- Inbox-explicit does not satisfy: otherwise `URL @mac_inbox` becomes the
  trivial bypass and the feature achieves nothing over today.
- Bulk stays usable via `@@route`, which the grammar already defines as
  draft-wide.

### Contract, docs, and tests

- Mark the CLI/JSON addition with `!` per the release-train rule; no version
  or CHANGELOG edits.
- Additive JSON: `needs: ["ref_parent"]`, existing `ref_parent` span,
  new refusal code on submit. Mac decodes with `decodeIfPresent`; no
  `schema_version` bump.
- Update `docs/capture.md` (ref section + `capture-parse`/`capture` command
  refs), Mac panel docs on the new `needs` → picker mapping, and the
  `capture_clip_user_guide`-style user docs if they enumerate URL flows.
- Tests: `tests/cli/capture/ref.rs` + `ref_grammar.rs` for (a) default
  without flag still queues under `mac_inbox`, (b) default with flag refuses
  with the named code and writes nothing, (c) explicit/global/`-r` satisfy,
  (d) explicit inbox refuses in strict mode only, (e) known-URL verdicts pass
  even without a route, (f) `%l`, `<url>`, bulk `@@route`, `-R`, and excluded
  hosts behave as above. Latency bench before/after per the keystroke-budget
  decision.

### Migration

No migration. Default paths are unchanged; only drafts submitted with the new
flag see the refusal, and only the panel passes it (after its Mac-side
update ships). Announce in the release notes as a panel behavior change, not
a grammar break.

## 7. What to decide at plan time

- Exact flag spelling (`--require-ref-parent` vs `--require-ref-route`) and
  refusal codes (`ref_needs_parent`, `ref_parent_is_inbox`).
- Whether `@@route` naming an inbox also refuses (recommend yes, for
  consistency) and whether `-r <inbox>` under the flag refuses (recommend
  yes).
- Whether the Mac blocks submit locally on `needs: ["ref_parent"]` or lets
  `bob capture` refuse and then renders the error (recommend render the
  picker from `needs`, submit with the flag, render the refusal as backstop).
- Bench scope for the keystroke-lane budget.

## 8. Bottom line

Do not implement "require `@foo` for every panel URL" as a global capture
refusal. Implement scoped strictness: preview tells the panel a parent is
missing, the panel asks for strictness explicitly, Keep and the CLI keep
their defaults, and only genuinely new references with no explicit
area/project parent are refused. That delivers the task's intent (no more
accidental `mac_inbox` ref parents from the panel) without taxing every
other URL path.
