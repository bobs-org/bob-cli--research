# TEST and ARC belong in `types:`, and the capture expansions already exist

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** Are the `#TEST` and `#ARC` task types in `^test-and-arc` needed, and are those names right? Critique the plan, adjust requirements where justified, and recommend how to implement it.
- **Vault task:** `^test-and-arc` in `~/bob/bob.md` — *Add `#TEST` (verify feature/fix) and `#ARC` (improve architecture) task types.* Sub-bullet: `` `#t` should expand to `#TEST E2E test ` and `#a` should expand to `#ARC Improve `! `` Linked as inspired by `^re-parent-capture`.
- **Evidence:** live `~/.config/bob/config.yml` (`types:`, `capture.type_leads`, `plan.default_type`, `relations.complete_labels`); live `bob types list -a -f json`; live `bob capture-complete` on `#`, `#t`, `#a`, `#f`, `#m`, `#c`; live `bob capture --dry-run` on `#test` / `#arc` / `#TEST`; vault census of 5,984 `#task` lines (609 open) under `~/bob`; note defaults `task_type:` / `theme:`; `relations` “verified by” usage; cancelled `^needs-verify-status`; bob-cli Conventional Commit subjects since 2026-06-01; `docs/task-types.md`, `docs/capture.md` type-leads paragraph; `src/native/capture_complete/auto_apply.rs`; `src/native/config/capture.rs` (`type_leads`); glossary Task Type / Capture / Capture Alias; decisions listed below; prior research `research:202610/work_kind_pomodoro_theme_set`, `research:202610/task_types_from_pomodoro_themes`, `research:202611/capture_type_lead_words`, `research:202612/capture_type_auto_apply`.
- **Date of evidence:** 2026-12-08 (bob-cli `8dc7275e`).
- **Peer reports:** not consulted (per swarm instructions).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans, `--no-sandbox`.

| Figure | Size | Fit |
| --- | --- | --- |
| Catalog gate | 704.436 × 958 px | 92.7% |
| `#t` today versus after TEST | 576.078 × 399 px | 100.0% |

## Bottom line

**Add both types. Do it in chezmoi-managed config. Write no bob-cli, Mac Capture, or plugin code.**

The request reads like a product feature. The machinery it wants already shipped:

- Unique-prefix type expansion (`decisions:capture-expands-unique-type-prefixes`) already turns `#f` into `#fix ` after one key.
- Type leads (`decisions:capture-type-expansion-types-the-lead`) already chain the configured title phrase, so `#f` lands as `#fix Fix ▌`.
- Live `bob capture-complete` on this vault shows every current type is one-key: `b c f m p r w`. `#t` and `#a` do **not** auto-apply today, because TEST and ARC are not in `types:`.
- Live `bob capture --dry-run '#test E2E test foo'` already prints the implementation: *add TEST under `types:` in `/home/bryan/.config/bob/config.yml`*.

So `#t` → `#test E2E test ▌` and `#a` → `#arc Improve ▌` are the existing editor path the day those two names exist in config with leads. The stored line is still `- [ ] #task … [type:: TEST]`. Obsidian type ink projects `#TEST`. That is the same contract as FIX.

**TEST is the stronger add.** It is the reserved seventh kind from `research:202610/work_kind_pomodoro_theme_set` (there called VERIFY), it matches Conventional Commits `test`, and the vault already writes separate verification tasks plus a `verified by` complete-label. **ARC is justified with more restraint:** prior work-kind research parked planned refactors in BUILD, but the living `sase_better_*` cluster (11 notes, all inheriting BUILD from `dev` via `sase`) is a standing architecture-improvement program, and `#a` is a free one-key.

Keep the names **TEST** and **ARC**. Keep the leads **`E2E test`** and **`Improve`**. Do not fold this into a verify status (already cancelled as `^needs-verify-status`). Do not add `#CLEAN` in the same change: it steals CHORE’s `#c`.

## Critique of the plan

The plan as written is two sentences: add two types, and make `#t` / `#a` expand into type plus title phrase.

**The idea is good.** Task type is the right layer. A type is a kind of work (`glossary:Task Type`): one ALL-CAPS name, inherited unless overridden, agreed with the live Pomodoro name (`decisions:open-pomodoro-names-follow-task-links`). TEST (a verdict that a feature or fix works) is not FIX (something failed) and not BUILD (new capability). ARC (make the structure better without a new capability) is not PLAN (decide what to do) and not BUILD. Those are the same distinctions Conventional Commits keeps as `test` and `refactor` even at low volume.

**The framing overstates the work.** Nothing in bob-cli’s capture grammar, completion JSON, or Mac panel needs to change. Mac Capture is a thin client of bob (`decisions:mac-capture-is-a-thin-client`): it already applies Bob’s `auto_apply` plus `lead`. Growing `types:` is a vocabulary edit Bob is built to take (`docs/task-types.md` PT12). Growing `capture.type_leads` is the same map already used for FIX/BUILD/PLAN/READ/WRITE.

**A verify *status* is the wrong layer.** `^needs-verify-status` (`[^]` as a checkbox) was cancelled on 2026-11-02 in favor of successor/starts-after work. The workflow that survived is a **separate task** linked `verified by`, which already completes the source when the verifier completes (`relations.complete_labels` in config). TEST labels that verifier. Status stays derived (`decisions:task-status-is-derived` / sticky lanes).

**`^re-parent-capture` is not a dependency.** The “inspired by” link explains why the types occurred to you (you wanted to capture a test or an architecture improvement about re-parenting). Re-parenting from the capture panel is a different product surface. Shipping TEST/ARC does not require it, and it does not require TEST/ARC.

**Catalog sprawl is the real risk, not naming.** The seven configured types already occupy every day of the last 90-day window (`bob types list`: PLAN 96 days, BUILD 72, READ 63, WRITE 49, FIX 46, CHORE 45, MEET 41). Adding a type creates a new Pomodoro bucket, a new Stats slice, and agreement pressure when a TEST task is linked under a BUILD session. That cost is worth paying for TEST and ARC. It is not worth paying for every verb that shows up in a title (`Clean`, `Tidy`, `Ship`).

![When should a new name join types:? A proposed type is added only when it is a distinct kind of work, no current type already names it, its first letter is unique in the configured vocabulary, and the work already recurs.](test_and_arc_task_types__grk_assets/catalog_gate.png)

*Figure 1. Gate for growing `types:`. TEST and ARC pass. CLEAN fails the first-letter test against CHORE.*

## Adjustments to the requirements

Call these out as changes to the request as written.

**ADJ-1 — Implement in config, not in code.** The request sounds like a bob-cli feature. The acceptance criterion is: after chezmoi applies the YAML below, `#t` unique-applies TEST with lead `E2E test`, and `#a` unique-applies ARC with lead `Improve`. No `feat`, no `!`, no grammar bump, no Mac patch (`decisions:bob-cli-releases-ride-a-daily-train` is idle here).

**ADJ-2 — The capture draft is `#test E2E test ▌`, not `#TEST E2E test `.** Live `#f` already expands to `#fix Fix ▌`. Commit writes `[type:: FIX]`; type ink shows `#FIX`. Same for TEST/ARC. Teach the lowercase marker; do not special-case ALL-CAPS in the draft.

**ADJ-3 — Keep the names TEST and ARC.** TEST is the `#t` key you asked for, matches `test:` commits, and is clearer than VERIFY for this vault’s actual titles (`E2E test …`). ARC is short and keeps `#a`. ARCH would be slightly clearer and still unique on A; I would not rename unless the opacity of “ARC” bothers you in the type menu. Do **not** name it REFACTOR: `#r` already unique-applies READ.

**ADJ-4 — Keep lead `E2E test`, not `Test` or `Verify`.** Of 46 all-time titles matching Test/E2E/Verify/Verification, 33 start `E2E`. Three of the four open ones are `E2E test …`. That is a higher historical hit rate than FIX’s ~49% when type leads shipped. The one open `Verify support for GLM 5.3!` will cost a Backspace/⌘Z peel. That is the existing lead contract, not a reason to water the phrase down.

**ADJ-5 — Color TEST orange and ARC aqua.** Those two palette slots are unused in `types:` today (PLAN is `auto`/muted exempt; BUILD yellow, CHORE magenta, FIX red, MEET blue, READ green, WRITE violet). Orange keeps TEST away from FIX red. Aqua keeps ARC away from BUILD yellow.

**ADJ-6 — Do not put TEST or ARC in `plan.exempt`.** PLAN is exempt because review must not consume the theme budget. Testing and architecture work are delivery. They should count, get hues, and mint Pomodoro names.

**ADJ-7 — Do not `bob types rename VERIFY TEST`.** VERIFY is a hidden unconfigured historical name (2 days, last 2026-09-08). WRITE was started with no history for the same reason. Leave VERIFY hidden.

**ADJ-8 — Leave `#CLEAN` out of this change.** `#c` unique-applies CHORE today. Adding CLEAN makes `#c` ambiguous (`#ch` vs `#cl`) and regresses the one-key vocabulary the auto-apply research treated as a feature. Open “Clean …” titles mix CHORE (book bag, Lenard’s ears, agent dismissal) with architecture (shared libraries). That is not one kind of work.

**ADJ-9 — Do not set a vault-wide note default.** TEST and ARC should work like FIX: explicit exceptions under notes whose default is BUILD (`dev.md`, and therefore `bob.md` and `sase.md`). A later optional step, after you have used `#a` for a week, is `task_type: ARC` on selected `sase_better_*` notes. Not part of the first apply.

**ADJ-10 — Do not bulk-retype history.** Start capturing new TEST/ARC tasks. Optionally flip the four open E2E/Verify rows and the six open Improve rows by hand. Leave `done/` alone.

**ADJ-11 — Do not revive a verify status.** The `verified by` complete-label already closes the source when the TEST task completes. Pair them: capture the verifier as `#t`, then link the feature `verified by` that row.

## What happens today

Configured vocabulary (`types:` in `~/.config/bob/config.yml`):

| Type | Color | Lead | First letter | Role |
| --- | --- | --- | --- | --- |
| PLAN | auto (muted, exempt) | Plan | P | Decide what to do |
| BUILD | yellow | Build | B | New or changed capability; `dev` / `sase` / `bob` default |
| READ | green | Read | R | Understand in order to decide |
| WRITE | violet | Write | W | Prose for people; `job` / `sase_blog` default |
| FIX | red | Fix | F | Something failed; almost always explicit |
| CHORE | magenta | *(none)* | C | Routine upkeep; `love` default |
| MEET | blue | *(none)* | M | Live conversation; `meet_inbox` default |

Live `bob capture-complete` (cursor after the letter):

| Draft | `auto_apply` | First configured row |
| --- | --- | --- |
| `#` | none | seven configured types, accelerators `b c f m p r w` |
| `#f` | yes → `#fix ` plus lead `Fix ` | FIX |
| `#m` | yes → `#meet ` | MEET (inventory label MISC does **not** compete) |
| `#c` | yes → `#chore ` | CHORE |
| `#t` | **none** | substring MEET / WRITE, plus refused typed `T` |
| `#a` | **none** | substring PLAN / READ, plus refused typed `A` |
| `#test` as `bob capture` | refuses `type_not_configured` | “add TEST under `types:`” |

![What does typing #t do? Today the menu stays open and capture of #test refuses. After TEST is in types: with a lead, #t unique-applies #test E2E test.](test_and_arc_task_types__grk_assets/hash_t_today_vs_after.png)

*Figure 2. The requested `#t` expansion is the existing unique-prefix plus type-lead path. It fires the day TEST is configured.*

Hidden historical names starting with T or A (`TOOL`, `ATHENA`, `ARTIFACTS`, …) are unconfigured, so they do not block uniqueness (`auto_apply.rs` `unique_type` walks `catalog.configured_themes()` only; hidden *configured* types would block, and none of the seven are hidden).

## Are the types needed?

### TEST — yes

Four independent signals point the same way.

1. **Prior research reserved this slot.** `research:202610/work_kind_pomodoro_theme_set` recommended six standing kinds, then TALK (which you added as MEET), then VERIFY as the first optional seventh. BUILD’s boundary there was explicit: “testing your own feature end to end *(until VERIFY earns a slot)*.” You are now asking for that slot, named TEST, with an E2E lead. That is the reserved add, not a new idea.
2. **The vault already files verification as its own tasks.** Open: `E2E test extract/inline prose notes/sections!`, `E2E test new agent history!`, `E2E test new %hold directive!`, `Verify support for GLM 5.3!`. None of them has `[type::]`, so they inherit BUILD from `dev`. Closed history is full of `verified by` links (`done/bob_done.md`, `done/sase_done.md`, …). Config already completes the source when the verifier completes.
3. **FIX cannot absorb this.** Explicit `[type:: FIX]` is the exception you type under BUILD notes (245 all-time explicit FIX fields; 16 open). A failing system and a passing check are different Stats questions. Folding E2E into FIX would also paint verification red.
4. **Commits already separate `test` from `fix` and `feat`.** bob-cli subjects since 2026-06-01: `feat` 44.8%, `docs` 19.1%, `chore` 17.8%, `fix` 13.6%, `test` 2.3%, `refactor` 1.2%. Small volume, kept as its own kind. That is the same shape as TEST in the ledger.

TEST will be typed explicitly, the way FIX is, because no area defaults to it. That is exactly when type leads pay rent.

### ARC — yes, with restraint

The 2026-10 work-kind report said “DESIGN belongs in BUILD or PLAN” and “planned refactors are BUILD.” That was right for incidental refactors inside a feature session. It undercounts a cluster that has since become structural:

- 11 living `sase_better_*.md` notes hang off `sase` (parent `[[dev]]`, `task_type: BUILD`).
- 32 all-time titles start `Improve`; 6 are open (`Improve sase artifact create`, `Improve sase's Glossary`, `Improve task/flag beads`, `Improve sase plans and epics`, `Improve the way we overwrite agent names`, `Improve the #coder xprompt`).
- Those are not “decide the order” (PLAN) and not “new capability” (BUILD). They are make-the-system-clearer work.

`refactor` is 1.2% of bob-cli commits, in the same band as `test`. A type that rare can still be the right Stats slice if you want “how much of sase time is architecture versus features.” If you do **not** want that number, leave ARC out and keep using BUILD plus the `sase_better_*` homes. I would add it, because `#a` is free, the Improve titles already exist, and BUILD stats stay inflated until you do.

Same-session testing or refactoring can still share a Pomodoro via a composite name (`BUILD + TEST`, `BUILD + ARC`) under the agreement rule. A standalone E2E block gets its own TEST placeholder. That is the intended split.

### What each type is for

Finish this sentence: “At the end of this block I want ___.”

| Want | Type | Not |
| --- | --- | --- |
| a working new capability | BUILD | restoring a failure (FIX); checking it (TEST); reshaping it (ARC) |
| a repaired system | FIX | planned cleanup (ARC); writing a missing test (TEST) |
| a verdict that it works | TEST | understanding docs (READ); shipping the feature (BUILD) |
| a simpler/clearer structure | ARC | a new feature (BUILD); a decision (PLAN); a failed system (FIX) |
| an ordered next action | PLAN | implementing the design (BUILD or ARC) |
| a draft for people | WRITE | agent prompts (BUILD); a final proof with no edits (TEST) |
| the routine handled | CHORE | architecture cleanup (ARC); agent-crash recovery (FIX) |
| a conversation happened | MEET | |

## Naming

| Candidate | First letter | Collision | Verdict |
| --- | --- | --- | --- |
| **TEST** | T | free | **Keep.** Matches the `#t` request, Conventional Commits, and the E2E titles. |
| VERIFY | V | free | Better name for the 2026-10 “acceptance” kind (proofing, review, E2E). Worse for this request: you want `#t`, and the open titles say `E2E test`. Historical VERIFY (2 days) would also mix into the new name if renamed. |
| QA / CHECK | Q / C | C steals CHORE | Reject. |
| **ARC** | A | free | **Keep.** Short, unique, matches the `#a` request. Slightly opaque. |
| ARCH | A | free | Optional clarity bump. Same key. Use if “ARC” feels like archive/story-arc in the menu. |
| REFACTOR | R | **READ** | Reject. `#r` is already one-key READ. |
| DESIGN | D | free | Reject as a name. Sounds like PLAN. The work is improvement, not greenfield design. |
| CLEAN | C | **CHORE** | Reject in this change. See ADJ-8. |

After TEST and ARC, first letters remain unique: A B C F M P R T W. Empty-query type menus cap at 12 configured rows, so nine still fit.

`#r` already “spent” the `#ref` tag at a leading capture edge; URL/`bob ref` capture is the ref path. `#a` will similarly claim the leading edge over `#awaiting_reply`. That tag is written by Gmail automation onto existing tasks, not typed as a new-task marker, so the loss is acceptable and consistent.

Cmd+Y copy-card `key: t` (“the ^{block_id} task in the {path} file”) is a different namespace. No conflict.

## How to implement it

Edit the chezmoi source of `~/.config/bob/config.yml` (live file already matches this shape). Bob reads `types:` and never writes it.

```yaml
capture:
  type_leads:
    ARC: Improve
    BUILD: Build
    FIX: Fix
    PLAN: Plan
    READ: Read
    TEST: E2E test
    WRITE: Write

types:
  ARC: aqua
  BUILD: yellow
  CHORE: magenta
  FIX: red
  MEET: blue
  PLAN: auto
  READ: green
  TEST: orange
  WRITE: violet
```

Rules this YAML already satisfies:

- Keys are valid single types (no `+`, not clock tags).
- Values are palette slots or `auto` (`docs/task-types.md` PT12). A mapping value under `types:` would drop the **entire** vocabulary; leads stay under `capture.type_leads` for that reason (`research:202611/capture_type_lead_words`).
- Leads are one-line, ≤64 characters, parser-validated as plain title text (`is_plain_title_lead`). `E2E test` and `Improve` pass. Bob owns the trailing space.
- Older bob builds ignore unknown `capture` keys, so a host on yesterday’s train still loads `types:` colors.

### Verify on the next capture keystroke

Mac Capture spawns `bob capture-complete`; no app restart is required beyond a new completion call.

```bash
bob capture-complete -c 2 -f json -- '#t'
# expect: context=task_type, auto_apply set, row TEST, replacement "#test ",
#         lead insertion "E2E test "

bob capture-complete -c 2 -f json -- '#a'
# expect: auto_apply set, row ARC, replacement "#arc ",
#         lead insertion "Improve "

bob capture --dry-run -- '#test E2E test extract/inline prose notes'
# expect: ok, [type:: TEST]

bob types list
# expect: 9 configured; TEST orange · config · lead "E2E test";
#         ARC aqua · config · lead "Improve"
```

Backspace/⌘Z still peels the lead first, then the marker (`docs/capture.md`). Return stays consumed on an untouched lead so you cannot mint a task titled `E2E test`.

### Optional follow-ups (not this change)

- Hand-retype the four open E2E/Verify tasks to TEST and the six open Improve tasks to ARC.
- After a week of `#a`, consider `task_type: ARC` on the `sase_better_*` notes that are truly architecture programs.
- When linking a FIX or BUILD row to its checker, use `verified by` so the source completes with the TEST task.
- Same-session check: link under `BUILD + TEST` rather than retyping the task to BUILD.

## Alternatives considered

- **Tags (`#test` / `#arc` as extra `#task` tags).** Type ink already occupies that display. Tags do not drive Pomodoro names, note defaults, or `offclock_types`. Capture’s free `#` is a type marker (`decisions:capture-sigils-say-where-what-how`). Rejected.
- **Leads only, no new types** (`FIX: E2E test` or a snippet). That would mis-color and mis-bucket verification as FIX/BUILD. The lead is title text, not a kind of work.
- **VERIFY instead of TEST.** Better for a broad “acceptance” kind; worse for this vault and for `#t`. Rejected unless you give up the T key.
- **Fold ARC into BUILD.** Cheaper catalog. Leaves `sase_better_*` indistinguishable from feature work in Stats. Acceptable if you do not want an architecture number; I would still add ARC because A is free.
- **Note defaults only, no vocabulary add.** `task_type: TEST` on a note is ignored as unknown-configured once `types:` is set; capture of `#test` refuses until the name is in `types:`. Defaults cannot substitute for the vocabulary.
- **bob-cli feature / capture alias `/t`.** `/` (or `\`, depending on `bob-cli-sz`) already aliases `#`. After TEST exists, `/t` is `#t`. A dedicated alias would duplicate unique-prefix expansion.
- **Revive `[^]` verify status.** Cancelled. Conflicts with derived/sticky statuses. The separate TEST task plus `verified by` is the surviving design.

## Recommended solution

1. **Treat `^test-and-arc` as a config change**, not a bob-cli epic.
2. **Add TEST (orange) and ARC (aqua)** to chezmoi `types:`.
3. **Add leads** `TEST: E2E test` and `ARC: Improve` next to the existing `capture.type_leads`.
4. **Keep both names.** Optional later rename ARC → ARCH; do not use VERIFY or REFACTOR.
5. **Confirm** with the `bob capture-complete` / `bob capture --dry-run` probes above, then capture one real TEST and one real ARC task.
6. **Leave CLEAN, verify-status, bulk history rewrite, and `sase_better_*` defaults out.**
7. **Use TEST with `verified by`** for “this feature is done when that check is done.”

That is the whole implementation. The expansions you wrote on the task are the system you already have, pointed at two new names.
