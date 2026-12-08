# Evaluating `#TEST` and `#ARC` task types (`^test-and-arc`)

> **Research query:** Should `bob#^test-and-arc` add `#TEST` (verify feature/fix, `#t` → `#TEST E2E test `) and `#ARC` (improve architecture, `#a` → `#ARC Improve `) as new configured task types? Are both needed, are they named well, how should this be implemented, what critique and requirement adjustments are justified, and what solution is recommended?

## Executive Summary & Verdict

**Verdict: Ship `TEST` now; defer `ARC` for a 30-day trial.**

1. **`TEST` clearly earns the 8th task-type slot.** Hands-on verification is a genuinely distinct human cognitive mode from `BUILD` (which is overwhelmingly agent/research dispatch) and `FIX` (reactive breakage/toil). It appears steadily across **7 consecutive months** (46 explicit E2E/test/verify tasks since June 2026 + **14 `verified by` relation pairs** since Nov 1), is actively **leaking into `FIX`** (3 of 4 December verification tasks were manually tagged `[type:: FIX]`), has a **61% historical hit rate** for the `"E2E test "` lead (higher than `FIX: Fix`'s 49–51%), keeps 1 color slot free in Bob's 8-hue palette, and fits inside Mac Capture's 8-row `#` menu with zero scrolling. Keep the name **`TEST`** — it beats `VERIFY` (currently hidden in `.bob/themes/apollo.jsonl` with mixed Sept-2026 sessions), `CHECK` (kills `CHORE`'s 1-key `#c`), and `QA` (not a verb).
2. **`ARC` does not yet earn a 9th slot — and its proposed `"Improve"` lead works against it.** While structural/migration/cleanup work is real (~3.9h across 13 days in the last 43 days, comparable to `CHORE`), **14 of 15 (93%)** of those worked units ran through the exact same human workflow as `BUILD` (`apollo research`, `apollo agent`, `athena epic`). Adding `ARC` simultaneously hits **three compounding costs**: (a) a fuzzy `BUILD` vs `ARC` boundary (even its own inspiration, `bob#^re-parent-capture` — *"Figure out how to re-parent from capture panel!"* — is a UX design question, not internal architecture), (b) **8/8 color-palette exhaustion** with zero reserve left, and (c) **overflowing Mac Capture's 8-row `#` menu** (`taskTypeVisibleRows = 8`). Worse, `"Improve "` matches **0 of 58** real structural/migration/split/rename tasks while matching **11 of 11** UX-feature tasks (`BUILD`).
3. **Implementation is config-only in `chezmoi` — zero code changes required.** Live dry-run probes against `bob-cli` and source inspection of `bob-mac-capture` and `bob-plugins` confirm that multi-word `capture.type_leads` (`TEST: E2E test`), 1-key unique-prefix auto-expansion (`#t`, `=t`, `x=t`), atomic single-Backspace multi-word lead peel, two-step `⌘Z`, and Return/⌘↩ submit protection **already work out of the box**.
4. **If you still strongly want both types now:** rename **`ARC` → `ARCH`** (4 letters, unambiguous developer shorthand, same collision-free 1-key `#a`/`=a`/`x=a`), **drop its `Improve` lead** (omit like `CHORE`/`MEET`), draw a hard boundary (*no new user-facing capability*), and bump `CapturePanelLayout.taskTypeVisibleRows` from `8` to `9` in `bob-mac-capture`.

---

## Explicit Requirement Adjustments

Each adjustment below deliberately changes a stated or implied requirement in `~/bob/bob.md` (`^test-and-arc`):

| # | Stated / implied in `^test-and-arc` | Adjusted requirement | Why |
|---|---|---|---|
| **R1** | Add **both** `#TEST` and `#ARC` | Add **`TEST` only** now; defer `ARCH` to a 30-day check-in | `TEST` is a distinct human mode with active `FIX` leakage and fits inside both 8-slot ceilings (palette + Mac menu); `ARC` shares `BUILD`'s agent-dispatch mode, blurs the `BUILD` boundary, and exhausts both ceilings |
| **R2** | `#t` expands to `#TEST E2E test ` (uppercase marker) | `#t` expands to lowercase **`#test E2E test `** (storing `[type:: TEST]` / `— TEST`) | `replacement_for` (`src/native/capture_language/type_marker.rs:607`) emits lowercase markers for all 7 existing types (`#fix Fix `, `#build Build `, etc.); changing case would break uniformity and require code changes for no benefit |
| **R3** | Implied feature work in `bob` (`bob.md` task) | **Config-only** edit in `chezmoi` (`home/dot_config/bob/config.yml`) + `chezmoi update -a --force` | Verified live: `bob-cli` and `bob-mac-capture` already support multi-word leads (`"E2E test"`) and 1-key unique-prefix expansion with zero Rust/Swift/JS changes |
| **R4** | Name `#ARC` with lead `"Improve"` *(if added)* | Rename **`ARC` → `ARCH`** and **omit `type_leads` entry** | `ARC` is an English homonym (curve/story arc) requiring a parenthetical gloss; `ARCH` (4 chars) is clear and keeps 1-key `#a`. `"Improve "` hits 0/58 real structural tasks and pulls UX enhancements out of `BUILD` |
| **R5** | *(unstated)* Existing mis-typed tasks & history | Retype 2–3 open E2E tasks to `TEST`; clear `[type:: FIX]` on `bob_split_big_files` (inherit `BUILD`); **do not rewrite past Pomodoros** | Stops `bob_split_big_files` from distorting `FIX` immediately; starts `TEST` with clean history (matching `WRITE`'s Oct 2026 launch) |

---

## Empirical Vault Audit (`2026-10-27` – `2026-12-08`)

### 1. Current Vocabulary & Baseline Distribution

Current configuration in `~/.config/bob/config.yml` (verified byte-identical to `chezmoi/home/dot_config/bob/config.yml`):
- **7 configured types:** `BUILD: yellow`, `CHORE: magenta`, `FIX: red`, `MEET: blue`, `PLAN: auto` (exempt → muted), `READ: green`, `WRITE: violet`.
- **5 configured leads (`capture.type_leads`):** `BUILD: Build`, `FIX: Fix`, `PLAN: Plan`, `READ: Read`, `WRITE: Write` (`CHORE` and `MEET` have no lead).
- **Note defaults (`task_type:` / `theme:`):** `dev.md` → `BUILD`, `gtd.md` / `gtd_daily.md` → `PLAN`, `job.md` / `sase_blog.md` → `WRITE`, `love.md` / `dev_plex_hack_patch.md` → `CHORE`, `meet_inbox.md` → `MEET`; global fallback `plan.default_type: CHORE`.

Official `bob stats show worked` breakdown for the 42-day post-cutover period (`2026-10-27..2026-12-07`: **140h 20m** worked + **65h 55m** off-clock = **206h 15m** total) alongside the 43-day closed-ledger unit audit (`2026-10-27..2026-12-08`, 659 worked sessions, **8,475m** = 141.2h):

| Type / Candidate | Worked min (42d `bob stats`) | Share (42d / 30d / 14d) | Worked days (43d) | Active + Closed tasks (post-Oct 27, non-recur) | Dominant human mode |
|---|---:|---|---:|---:|---|
| `BUILD` | 2,730m (45h 30m) | 32% / 26% / 23% | 41 | 634 (337 act + 297 cls) | Agent/research dispatch + feature design |
| `PLAN` *(exempt)* | 2,338m (38h 58m) | 28% / 27% / 24% | 43 | 75 (+ daily `^gtd`) | Review walk, triage, scoping |
| `FIX` | 1,367m (22h 47m) | 16% / 18% / 16% | 41 | 227 (15 act + 212 cls; **100% explicit**) | Reactive breakage, bugs, alerts, failed agents |
| `READ` | 830m (13h 50m) | 10% / 12% / 21% | 22 | 342 (26 act + 316 cls) | Reading research reports, refs, docs |
| `WRITE` | 480m (8h 00m) | 6% / 8% / 8% | 22 | 66 (9 act + 57 cls) | Human prose (`sase_blog`, job apps) |
| `MEET` | 405m worked *(4,340m total)* | 5% / 6% / 6% *(35% total)* | 10 worked *(41 total)* | Event Tasks | Live meetings & scheduled events |
| `CHORE` | 270m (4h 30m) | 3% / 4% / 3% | 16 | 119 (72 act + 47 cls) | Errands, admin, finance, routine upkeep |
| *Candidate: `TEST` (explicit verify/E2E)* | *~35m unit screen (43d)*\* | *0.4% (1.3% over 6 mo)*\* | *6 (43d) / 18 (6 mo)* | *10 (43d) / 46 (6 mo) + 14 `verified by` pairs* | **Hands-on human acceptance testing** |
| *Candidate: `ARC` strict (migrate/rename/remove/split/clean/harden)* | *~233m unit screen (43d)* | *2.75% (5.6% of BUILD+FIX)* | *13 (≈9/mo)* | *58 (43 act + 15 cls)* | **Agent/research dispatch (14/15 = 93%)** |
| *Candidate: `Improve ...` only* | *~137m unit screen (43d)* | *1.61%* | *9* | *11 (3 act + 8 cls)* | **Agent/research dispatch (UX/features)** |

*\*Why `TEST` worked minutes appear small in a 43-day title-keyword screen:* (1) several `verified by` targets don't include `test`/`verify` in their titles (e.g. `recruiter-private-event-note`, `finish-roost`, `e2e-gate-finalizers` renamed to *"Fix and complete..."*), (2) verification tasks that uncover bugs mutate into `FIX` (`fix-dot-to-amp`, `fix-cmd-enter`, `fix-capture-walker-icons`, `fix-bank-note-cmpl`, `fix-agent-hijacking`), and (3) quick manual checks are often completed without linking a dedicated Pomodoro when no `TEST` bucket exists. October's 6-month audit (`research:202610/work_kind_pomodoro_theme_set`) measured **8.7h across 18 days** (~3–5 days/month).

**Daily ledger crowding today:** Over the last 43 days, Bryan averages **3.53 non-PLAN worked types/day** (median 3, max 6; 21/43 days have ≥4 non-PLAN types). Today (`2026-12-08`), `## Pomodoros` already has **all 7 configured types open simultaneously** (`FIX`, `PLAN`, `WRITE`, `READ`, `CHORE`, `BUILD`, `MEET`). Adding new explicit types creates additional `() — TYPE` buckets via bare-capture placement (`docs/task-types.md` PT13) and `decisions:open-pomodoro-names-follow-task-links`.

### 2. What the Data Proves About `#TEST`

1. **Steady 7-month demand + built-in workflow hook.** Explicit E2E/verification tasks occur every single month without fail (**46 tasks** from `2026-06-01` to `2026-12-08`: Jun 11, Jul 6, Aug 8, Sep 5, Oct 7, Nov 6, Dec 1–8: 3 + Dec 6 *"Cancel `[[sase_blog_drafts#^prj]]` to verify this change!"* = 4 in 8 days). Moreover, `config.yml:202` already defines `complete_labels: verified by (dependents: move)`, and Bryan used `verified by` **14 times since Nov 1** to close an agent-implemented task and hand verification to a follow-up task.
2. **Active `FIX` metric pollution.** In December alone, **3 of 4** verification tasks were manually overridden to `[type:: FIX]`:
   - `done/bob_done.md`: `E2E test %c directive improvements!` `[type:: FIX]` (`2026-12-03`)
   - `done/bob_done.md`: `E2E test // (Go to Notes)!` `[type:: FIX]` (`2026-12-04`)
   - `done/bob_done.md`: `Cancel [[sase_blog_drafts#^prj]] to verify this change!` `[type:: FIX]` (`2026-12-06`)
   Why? Because `dev.md` inherits `BUILD`, and once an agent finishes implementing a feature, verifying it doesn't feel like `BUILD` — so Bryan reaches for `#f`, corrupting `FIX`'s SRE-toil signal (*"did something fail?"*).
3. **Distinct human mode worth its own Pomodoro bucket.** Across the 43-day ledger, **47.3%** of all worked minutes have agent/research delegation sub-notes (`24.3%` `research`, `23.0%` `agent`/`epic`/`plan`). `BUILD` is primarily orchestrating agents; `TEST` is sitting down in Obsidian, Mac Capture, or the terminal to verify behavior with your own hands. Having a dedicated `() — TEST` bucket actually *helps* workflow by letting you batch 2–3 manual E2E checks into one focused acceptance block.
4. **October's main objection no longer exists.** `research:202610/work_kind_pomodoro_theme_set` explicitly ranked verification (`VERIFY`) as the #1 candidate for a next type, holding it in reserve mainly because `plan.max_themes: 3` penalized every build-and-test day by 2 of 3 theme slots. Daily type limits were **retired on 2026-11-02** (`done/bob_done.md`, `docs/plan.md:4`: *"Types are listed, never budgeted: no type count, cap, warning, or refusal exists"*).
5. **The `"E2E test "` lead is empirically stronger than `"Fix "`.** Of the 46 explicit verification tasks since June 2026:
   - **28 / 46 (61%)** literally begin with **`E2E test `**
   - **10 / 46 (22%)** begin with `Verify `
   - **2 / 46 (4%)** begin with `Test `
   - **6 / 46 (13%)** use other phrasings (`E2E ...`, `Launch epic + E2E test!`, etc.)

   Applying the keystroke-economics model from `research:202611/capture_type_lead_words` (`break-even p = E / (L + E)`, net keys saved `= p·L − (1−p)·E`) with `L = 9` (`"E2E test "`) and `E = 1` (single atomic Backspace peel): break-even is just **10%**, and at 61% hit rate `"E2E test "` saves **+5.1 keystrokes per capture** (versus +1.45 for `FIX: Fix` at 49%!).

### 3. What the Data Proves About `#ARC`

1. **The real signal behind `ARC`.** Strict structural work (migrations, file splits, renames, removals, consolidation, hardening) is real: **~233m (3.9h, 2.75% of worked time) across 13 days** in the last 43 days, and **~58 tasks** (43 active, 15 closed since Oct 27). Some of it is leaking into `[type:: FIX]` — most visibly all 3 tasks in `~/bob/bob_split_big_files.md` (`Split big files in bob-plugins/bob-cli/bob-mac-capture!`) plus 4 Nov–Dec migration/hardening tasks (`Migrate gates and monitors to finalizers`, `Harden against GitHub outages`, `Migrate default gcal events from [[meet]] to [[meet_inbox]]`, `Migrate / capture search to \`).
2. **Independent engineering anchor (`bob-cli` git history since `2026-10-27`, `n = 1,502` commits):**
   - `feat`: 808 (**53.8%**) · `docs`: 329 (**21.9%**) · `fix`: 265 (**17.6%**) · `test`: 51 (**3.4%**) · `perf`: 17 (**1.1%**) · `refactor`: 16 (**1.1%**) · `chore`: 15 (**1.0%**).
   Pure refactoring is only ~1.1% of shipped commits; most vault "migrations" and "renames" ship as `feat` / `feat!` contract changes.
3. **Why `ARC` fails the cognitive-mode test.** Inspecting the 15 strict structural worked units in the last 43 days shows **14 of 15 (93%)** carried `apollo research`, `apollo agent`, or `athena epic` sub-notes — the **exact same human workflow as `BUILD`**. Splitting `() — BUILD` and `() — ARC` in today's ledger fragments one agent-dispatch queue into two separate Pomodoro rows with no batching benefit.
4. **Why `ARC` + `"Improve"` fails the boundary & lead tests.** Inspecting all **879** non-ref `dev` tasks (363 active + 516 closed since Oct 27):
   - **Origin check (`bob#^re-parent-capture`):** Vault commit `d22005107` (`2026-12-08 07:00`) created `^re-parent-capture` (*"Figure out how to re-parent from capture panel!"*) and `^test-and-arc` in the exact same capture batch. Yet `^re-parent-capture` is a **UX/feature design question** (1 of 11 `"Figure out ..."` tasks), not internal architecture!
   - **Verb check on true structural tasks (`n = 58`):** `Migrate` (20), `Rename` (8), `Remove` (7), `Replace` (5), `Split` (4), `Factor` (3), `Clean` (1), `Unify` (1), `Re-design` (1), **`Refactor` (0)**, **`Simplify` (0)**, **`Improve` (0 / 58 = 0%)**. No single verb dominates.
   - **Verb check on `"Improve ..."` tasks (`n = 11` since Oct 27):** Nearly all are user-facing feature/UX enhancements (`Improve just install-all output and add progress indicator w/ ETA!`, `Improve <cmd+y> in Obsidian!`, `Improve bank tracking!`, `Improve task bullet group separation`, `Improve load transparancy with better UX design!`, `Improve sase artifact create command!`). Attaching `lead: Improve` to `ARC` imposes a **100% Backspace tax** on true structural tasks while actively pulling product/UX improvements out of `BUILD` and turning every non-greenfield dev task into a `BUILD`-vs-`ARC` coin flip.

---

## Critique: System Ceilings, Naming & Technical Verification

### 1. Two Hard Ceilings Hit at 9 Types (Both Avoided at 8 Types)

1. **8-slot color palette exhaustion (`decisions:theme-hue-is-config-pin-exempt-area-hash`):**
   Bob's palette has **exactly 8 hues** across Rust (`src/native/config/themes.rs:227`), Obsidian CSS (`bob-ledger-tools`), Mac Capture (`PomodoroHomes.swift:335-362`), and xterm-256:

   | Slot | Light / Dark Hex (`PomodoroHomes.swift`) | Current owner | Notes |
   |---|---|---|---|
   | `yellow` | `#eda100` / `#c98500` | `BUILD` | Warm; co-occurs with dev work daily |
   | `red` | `#e34948` / `#e66767` | `FIX` | Warm; co-occurs with dev work daily |
   | `green` | `#008300` / `#008300` | `READ` | Deep forest green |
   | `violet` | `#6250d6` / `#9085e9` | `WRITE` | Cool purple |
   | `magenta` | `#e87ba4` / `#d55181` | `CHORE` | Pink-magenta |
   | `blue` | `#2a78d6` / `#3987e5` | `MEET` | Cool blue |
   | *(muted)* | neutral gray (`auto` + exempt) | `PLAN` | Exempt from palette |
   | **`aqua`** | **`#1baf7a` / `#199e70`** | **FREE → best for `TEST`** | **Mint-teal; maximal contrast against warm `BUILD` (yellow) & `FIX` (red), distinct from deep `READ` (green)** |
   | **`orange`** | **`#eb6834` / `#d95926`** | **FREE → keep in reserve** *(or `ARCH` if both)* | **Sits right between `red` (`FIX`) and `yellow` (`BUILD`), and overlaps macOS/Obsidian warning/overdue/WIP orange chrome** |

   Adding **1 type (`TEST: aqua`)** leaves **`orange` in reserve** (e.g. if job-search `PRACTICE` or `TALK` or `OPS` is needed later). Adding **both** uses **8/8 slots** — the very next type would either collide in color or force a cross-repo 9th/10th-hue palette expansion.

2. **Mac Capture `#` menu viewport limit (`bob-mac-capture/Sources/BobMacCapture/CapturePanelView.swift:46`):**
   ```swift
   static let taskTypeVisibleRows = 8
   ```
   - At **8 types** (`+TEST`): every configured type remains visible at a glance with **zero scrolling**.
   - At **9 types** (`+TEST +ARC`): the empty `#` menu **overflows and scrolls by 1 row** unless `bob-mac-capture` is also edited and shipped.
   (Note: `bob-cli` PT7 already raises the empty-query cap to `12` when `types:` is configured, so `bob-cli` itself handles 8 or 9 without truncation.)

### 2. Naming & Accelerator Collision Matrix (Verified Live)

Under `decisions:capture-expands-unique-type-prefixes`, every current type enjoys a **1-key accelerator** (`b, c, f, m, p, r, w`). Under `decisions:capture-reserves-clock-tags`, prefixes of `#off`, `#on`, `#offclock`, `#off-clock`, and `#untracked` (`o`, `u`) are blocked on `#`. Under `decisions:theme-hide-is-recent-only`, a **hidden** configured type blocks uniqueness and cannot auto-expand.

Live `bob capture-complete` probes across 21 short candidate names (using an isolated temp `XDG_CONFIG_HOME` against the live vault and `.bob/themes/*.jsonl` journal):

| Candidate | Role | Len | `#<x>` auto | `=<x>` auto | Self acc. | Existing accelerators broken? | Journal / Naming Verdict |
|---|---|---:|:---:|:---:|---|---|---|
| **`TEST`** | Verify | 4 | **Yes (`#t`)** | **Yes (`=t`)** | **`t`** | None | **Best choice.** Plain 1-syllable verb matching `PLAN/BUILD/FIX/READ/WRITE/MEET`; clean journal slate |
| `VERIFY` | Verify | 6 | **No**\* | **No**\* | `None`\* | None | **Hidden-journal trap!** Hidden in `.bob/themes/apollo.jsonl` since `2026-10-26` (6 mixed Sept-2026 sessions incl. `job_email_recruiters`). Breaks `#v`/`=v` unless you also run `bob types unhide VERIFY` |
| `QA` | Verify | 2 | Yes (`#q`) | Yes (`=q`) | `q` | None | Noun/acronym, feels corporate beside `FIX`/`BUILD` |
| `CHECK` | Verify | 5 | No | No | `che` | **`CHORE` (`c → cho`)** | **Disqualified:** destroys 1-key `#c` / `=c` |
| `ARC` | Arch | 3 | Yes (`#a`) | Yes (`=a`) | `a` | None | Ambiguous English homonym (curve / story arc); needs parenthetical gloss |
| **`ARCH`** | Arch | 4 | **Yes (`#a`)** | **Yes (`=a`)** | **`a`** | None | **Best name if deferred type is added.** Unambiguous, 4 chars (same as `PLAN/READ/MEET/TEST`), clean journal slate, same 1-key `#a` |
| `DEBT` | Arch | 4 | Yes (`#d`) | Yes (`=d`) | `d` | None | Clear for tech debt, but awkward for clean migrations/design |
| `DESIGN` | Arch | 6 | Yes (`#d`) | Yes (`=d`) | `d` | None | Pulls feature/UX design (`^re-parent-capture`) out of `BUILD`; blurs `BUILD`/`PLAN` |
| `SHAPE` / `HONE` | Arch | 4–5 | Yes | Yes | `s` / `h` | None | Metaphorical; less instantly clear than `ARCH` |
| `TIDY` / `TUNE` | Arch | 4 | Yes (`#t`) | Yes (`=t`) | `t` | *Collides with `TEST`* | Cannot coexist with `TEST` at 1 key |
| `REFAC` / `REFACTOR` | Arch | 5–8 | No | No | `ref` | **`READ` (`r → rea`)** | **Disqualified:** destroys 1-key `#r` / `=r` for `READ` |
| `CLEAN` / `CLEANUP` | Arch | 5–7 | No | No | `cl` | **`CHORE` (`c → ch`)** | **Disqualified:** destroys `#c`; `CLEANUP` is also hidden in journal |
| `POLISH` | Arch | 6 | No | No | `po` | **`PLAN` (`p → pl`)** | **Disqualified:** destroys 1-key `#p` / `=p` for `PLAN` |
| `OPT` | Arch | 3 | **No** | Yes | `op` | None | **Blocked on `#o`** by `#off`/`#on` reserved clock tags |
| `UPGRADE` | Arch | 7 | **No** | Yes | `up` | None | **Blocked on `#u`** by `#untracked` reserved clock tag |

*\*Live output for `VERIFY` without unhiding: `Query '#v': auto_apply=None, cands=[('V', None, None)]`; `Query '=v': auto_apply=None, cands=[]`.*

### 3. Zero-Code Technical Verification (All 4 Repos Checked)

1. **`bob-cli` (live temp-config probe + source verification):**
   - `parse_type_leads_config` / `is_plain_title_lead` (`src/native/config/capture.rs:225-409`) accepts any single-line plain title string ≤64 chars, including spaces.
   - Live probe with `TEST: aqua` and `capture.type_leads.TEST: E2E test`:
     - `bob types` → `■ TEST  never  0 days  aqua · config · lead "E2E test"` (zero warnings).
     - `bob capture-complete -c 2 -f json '#t'` → `auto_apply: {"index": 0, "peel": {"text": "#", "cursor_after": 1}, "overtype": null}`, candidate `replacement: "#test "`, `accelerator: "t"`, `lead: {"text": "E2E test", "insert_at": 6, "insertion": "E2E test ", "cursor_after": 15}`.
     - `bob capture-complete -c 2 -f json '=t'` and `x=t` → `auto_apply` with `overtype: "est"`, `replacement: "test"`.
     - `bob capture --dry-run '#test E2E test foo'` → `- [ ] #task E2E test foo [type:: TEST] [created::2026-12-08]`.
   - `bob stats` (`src/native/stats/metrics.rs`) dynamically buckets configured types; `bob plan` (`docs/plan.md`) has no type cap; `offclock_types` (`decisions:off-clock-note-defaults-filter-by-task-type`) is unaffected (`body.md` and `love.md` list only `MEET`).
2. **`bob-mac-capture` (`CaptureTypeExpansion.swift`, `CapturePanelModel.swift:4855-5162`, `CaptureTaskTypeMenuView.swift`):**
   - `makeTaskTypeLeadInsertionPlan` (`CapturePanelModel.swift:5117-5162`) uses `let peelSuffix = lead.text + " "` (`"E2E test "`), inserting the lead in its own native undo group after `#test `. One Backspace peels the entire `"E2E test "` cleanly back to `#test `; a second Backspace peels `#test ` back to `#` and reopens the menu; `⌘Z` undoes them in reverse; Return/⌃↩/⌘↩ stay consumed while `"E2E test "` is untouched (preventing accidental bare `"E2E test"` tasks); one immediate Space is absorbed.
   - `CaptureTaskTypeMenuView` renders up to `taskTypeVisibleRows = 8` rows without scrolling.
3. **`bob-plugins` (`bob-ledger-tools`, `block-id-prompt`):**
   - Pickers, task-card type stage, Day Strip, Period Strip, and Stats Dash (`239-plugin-stats-panel-models.js`, `239-plugin-period-strip-model.js`, `076-pomodoro-theme-picker.js`) all read `configured_themes` and `theme_hues` dynamically from Bob and already define `aqua` and `orange` across CSS and JS. No plugin changes or `bob plugins sync` needed.
4. **`chezmoi` (`home/dot_config/bob/config.yml`):**
   - Single file to edit; `chezmoi/AGENTS.md` §1.2 requires running `chezmoi update -a --force` after committing.

---

## Updated 3-Second Work-Kind Codebook

Adding `TEST` keeps the decision test crisp (first Yes wins):

| Order | Ask when starting or capturing | Type | Notes |
|---:|---|---|---|
| 1 | Live meeting or scheduled event? | **`MEET`** | Calendar events & calls |
| 2 | Choosing work, reviewing, or triaging? | **`PLAN`** | Exempt, muted |
| 3 | Did something fail or break? | **`FIX`** | Bugs, failed agents, CI, alerts — **not** E2E tests or planned file splits |
| 4 | **Verifying a shipped feature or fix works?** | **`TEST`** | **Hands-on E2E checks, `verified by` tasks, manual acceptance** *(new)* |
| 5 | Routine upkeep/admin that exists even if nothing broke? | **`CHORE`** | Errands, finance, paperwork, routine tidying |
| 6 | Prose for human readers? | **`WRITE`** | Blog, CV, cover letters, essays |
| 7 | Mainly reading/listening to understand? | **`READ`** | Reports, refs, papers, study guides |
| 8 | Everything else (new features, UX polish, migrations, refactors)? | **`BUILD`** | Default for `dev.md` *(if `ARCH` is added later, split internal-structure-only work with no new user-facing capability here)* |

---

## Recommended Solution

### Primary Recommendation: Ship `TEST` Only (Zero Code Changes)

1. **Edit `home/dot_config/bob/config.yml` in the `chezmoi` repo** (2 lines):
   ```yaml
   capture:
     clipboard_history: alfred
     type_leads:
       BUILD: Build
       FIX: Fix
       PLAN: Plan
       READ: Read
       TEST: E2E test
       WRITE: Write
   ```
   ```yaml
   types:
     BUILD: yellow
     CHORE: magenta
     FIX: red
     MEET: blue
     PLAN: auto
     READ: green
     TEST: aqua
     WRITE: violet
   ```
2. **Apply config across hosts:** commit in `chezmoi` and run `chezmoi update -a --force` (`chezmoi/AGENTS.md` §1.2).
3. **Verify live on both apollo and Mac:**
   - `bob types` shows `8 configured` and `■ TEST  never  0 days  aqua · config · lead "E2E test"` with zero warnings.
   - In Bob Mac Capture: type `#t` → expands to `#test E2E test ▌`; press Backspace once → `#test ▌`; press Backspace again → `#` with all 8 types visible and zero scrolling; type `=t` → `=test`.
4. **Tidy existing open tasks in `~/bob/` (no historical Pomodoro rewrite):**
   - Retype open E2E/verification tasks (`bob#^e2e-extract-inline-prose`, `sase#^e2e-hold`, optionally `sase_more_agent_clis#^verify-glm-5-3`) to `[type:: TEST]`.
   - Clear `[type:: FIX]` on `bob_split_big_files.md`'s 3 tasks (`^split-bob-plugins`, `^split-bob-cli`, `^split-bob-mac-capture`) so they inherit `BUILD` and stop distorting `FIX`.
5. **30-day check-in for `ARCH` (around 2027-01-08):**
   - Revisit whether `BUILD` still feels uncomfortably overloaded with *pure internal structure / tech-debt / migration* work once `TEST` is separated and `FIX` is strictly breakage.
   - Only add **`ARCH`** if you want a concrete Stats/ledger answer to *"how much time went to internal architecture vs user-facing features?"* on ≥3 days/month **and** accept spending the 8th/final palette slot (`orange`) + bumping `taskTypeVisibleRows` from `8` to `9`.

### Fallback Option: If You Strongly Want Both Now

If you already know you want portfolio separation between user-facing `BUILD` and internal-structure `ARCH` right away:

1. In `chezmoi`'s `home/dot_config/bob/config.yml`:
   - Add **`ARCH: orange`** and **`TEST: aqua`** under `types:` (use **`ARCH`**, not `ARC`).
   - Add **`TEST: E2E test`** under `capture.type_leads:`, and **omit `ARCH`** from `type_leads` (do **not** set `ARCH: Improve` — `#a` will cleanly expand to `#arch ▌` without false-lead friction).
2. In `bob-mac-capture` (`Sources/BobMacCapture/CapturePanelView.swift:46`):
   - Bump `static let taskTypeVisibleRows = 8` → `9` so the empty `#` menu stays scroll-free (gate with exact-SHA macOS CI per `bob-mac-capture` rules).
3. In `~/bob/`:
   - Retype the open E2E tasks to `TEST`; set `task_type: ARCH` in `bob_split_big_files.md` frontmatter and clear the 3 `[type:: FIX]` overrides on its tasks so they inherit `ARCH`.
   - Keep `bob#^re-parent-capture` as `BUILD` (UX/feature design), not `ARCH`.

---

## Governing Decisions & Sources

- **Governing decisions consulted (`sase memory read`):** `decisions:pomodoro-theme-is-one-component`, `decisions:capture-expands-unique-type-prefixes`, `decisions:capture-type-expansion-types-the-lead`, `decisions:capture-reserves-clock-tags`, `decisions:capture-sigils-say-where-what-how`, `decisions:mac-capture-is-a-thin-client`, `decisions:open-pomodoro-names-follow-task-links`, `decisions:pomodoro-names-are-configured-types`, `decisions:theme-hide-is-recent-only`, `decisions:theme-hue-is-config-pin-exempt-area-hash`, `decisions:theme-prefs-live-in-per-host-journal`, `decisions:off-clock-note-defaults-filter-by-task-type`.
- **Prior research consulted (`sase artifact read`):** `research:202610/work_kind_pomodoro_theme_set/work_kind_pomodoro_theme_set.md`, `research:202611/capture_type_lead_words/capture_type_lead_words.md`, `research:202612/capture_type_auto_apply/capture_type_auto_apply.md`.
- **Vault & repos inspected:** `~/bob/` (`bob.md`, `dev.md`, `bob_split_big_files.md`, `bob_better_type_descs.md`, `done/*.md`, `2026/20261027.md`–`20261208.md`, `.bob/themes/*.jsonl`, git commits `d22005107` & `46f6e1306`), `bob-cli` (`src/native/config/themes.rs`, `src/native/config/capture.rs`, `src/native/capture_complete/task_types.rs`, `src/native/capture_complete/auto_apply.rs`, `src/native/capture_language/type_marker.rs`, `docs/task-types.md`, `docs/plan.md`), `bob-mac-capture` (`CaptureTypeExpansion.swift`, `CapturePanelModel.swift`, `CaptureTaskTypeMenuView.swift`, `CapturePanelView.swift`, `PomodoroHomes.swift`), `bob-plugins` (`bob-ledger-tools`, `block-id-prompt`), `chezmoi` (`home/dot_config/bob/config.yml`, `AGENTS.md`).
