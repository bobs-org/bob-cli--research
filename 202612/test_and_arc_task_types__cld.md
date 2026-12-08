# `#TEST` and `#ARC` task types: are they needed, are the names right, and how to ship them

*Research report (cld) · 2026-12-08 · bob-cli, chezmoi, Bob vault*

**Question.** The vault task `^test-and-arc` in `~/bob/bob.md` reads:

> Add `#TEST` (verify feature/fix) and `#ARC` (improve architecture) task types!
> — `#t` should expand to `#TEST E2E test ` and `#a` should expand to `#ARC Improve `!

Do Bob's task types need these two additions? Are the names right? How should they
be built? Is this a good idea at all, and would a different approach be better?

**Short answer.**

- **Building it is a config change, not a code change.** Both behaviours already exist:
  the `types:` vocabulary and `capture.type_leads`. I added `TEST`/`ARC` to a
  temporary copy of your config, pointed `bob` at it with `BOB_CONFIG_FILE`, and the
  results match the request: `#t` becomes `#test E2E test ▌` and `#a` becomes
  `#arc Improve ▌` (§2). No change is needed in bob-cli, bob-plugins, or Bob Mac
  Capture, and nothing goes through the release train. The edit is about 10 lines in
  chezmoi's `home/dot_config/bob/config.yml`.
- **TEST: yes, as requested.** The vault has about 49 verification tasks so far, and
  about two thirds of them already start with "E2E test". So the type has a real
  population, and the lead matches what you already write. TEST also gives a kind to
  the task on the far end of your `verified by` relation.
- **ARC: yes, as a dated experiment, with one change.** Don't use `Improve` as the
  lead. In your vault, "Improve …" means UX, feature, or prompt polish about 85% of
  the time. That lead would pull BUILD work into ARC. Use `Simplify` (or no lead).
- **Decide `#CLEAN` now as well.** Your open task "Add new `#CLEAN` task type!" is part
  of the same question. I recommend not adding it. In the probe, CLEAN breaks `#c`'s
  one-key expansion to CHORE, and it has no colour slot left (it hashed onto WRITE's
  violet). Its likely meaning is already covered by ARC (code cleanup) or CHORE
  (vault/admin cleanup).

Requirement changes are listed in §5, each marked **ADJUSTED**. The recommended
solution is in §7.

---

## 1. What a task type actually does in Bob

The decision depends on what adding a type changes, so here is the current contract
(`docs/task-types.md` PT12–PT13, `docs/capture.md` §Typing tasks,
`decisions:pomodoro-names-are-configured-types`,
`decisions:open-pomodoro-names-follow-task-links`,
`decisions:capture-expands-unique-type-prefixes`,
`decisions:capture-type-expansion-types-the-lead`,
`decisions:off-clock-note-defaults-filter-by-task-type`):

| Effect | What changes when TEST/ARC exist |
| --- | --- |
| **Pomodoro bucketing** | Linking a TEST task places it under the running, first open, or containing `— TEST` entry. If none exists, Bob creates a `— TEST` placeholder (bare captures place by type). Verification work gets its own sessions, or merges into an open entry as `FIX + TEST`. |
| **Time accounting** | Stats, period strips, and the Mac menu-bar indicator split TEST/ARC minutes out of BUILD/FIX. Neither type is `plan.exempt`, so both count as Worked. |
| **Mintable names** | `types:` is a closed vocabulary. Until TEST/ARC are configured, `=test`, `#test`, and `— TEST` are refused with `type_not_configured` / `pomodoro_name_not_configured`. |
| **Capture menu** | The `#` menu lists configured types in config order. A unique prefix auto-applies with one key, and a configured lead is typed after the marker. |
| **Colour** | Config colour wins (then pin, exempt, unconfigured mute, area, hash). There are eight palette slots in total. |
| **Clock** | Effective type feeds `offclock_types` (used today only in `body.md` and `love.md`). TEST/ARC tasks live under `dev`, so they stay on-clock. No change. |
| **Inheritance** | `dev.md` declares `task_type: BUILD`. TEST and ARC will be explicit exceptions (`[type:: TEST]`) under `dev`, the same as FIX today. |

That last row explains most of the plan's value. FIX is your dominant explicit type
(266 `[type:: FIX]` fields vault-wide, against 5 BUILD and 3 READ) because it is
the usual exception to `dev`'s BUILD default. TEST and ARC would be two more exceptions
of that kind. The prior research (`research:202611/capture_type_lead_words`) found
that this situation is where type leads pay off: you type the marker explicitly, then
retype the verb by hand.

## 2. Verified: this ships as configuration only

I ran every probe against a temporary copy of `~/.config/bob/config.yml`, with
`BOB_CONFIG_FILE` pointing `bob` at it. Nothing in the vault or chezmoi was written.

**Leads and unique prefixes** (`bob capture-complete -f json`):

| Typed | `auto_apply` | Row 0 | Lead insertion | Accelerator |
| --- | --- | --- | --- | --- |
| `#t` | yes | `#test ` | `E2E test ` | `t` |
| `#a` | yes | `#arc ` | `Improve ` | `a` |
| `#c` (TEST+ARC only) | yes | `#chore ` | none | `c` |
| `#c` (**with CLEAN added**) | **none** | `#chore ` | — | **`ch`** (CLEAN gets `cl`) |

- No configured type shares T or A, and no reserved clock tag (`#off`, `#on`,
  `#offclock`, `#off-clock`, `#untracked`) starts with T or A. Both one-key expansions
  are therefore legal under `decisions:capture-expands-unique-type-prefixes`.
- The marker is typed in lowercase (`#test`), and the stored field is
  `[type:: TEST]`. The task's `#TEST E2E test ` spelling is cosmetic only (see §5,
  A5).

**Capture dry runs:**

```text
$ bob capture --dry-run '#test E2E test re-parent from capture panel @bob'
  - [ ] #task E2E test re-parent from capture panel [type:: TEST] [created::2026-12-08]
  type  would set type → TEST · dev suggests BUILD

$ bob capture --dry-run '#test E2E test re-parent from capture panel @bob ~~bob:re-parent-capture|"verified by"'
  - [ ] #task E2E test re-parent from capture panel [type:: TEST] … ^e2e-test-re
  🪢 … would now link here · verified by   bob.md ^re-parent-capture
  ✓ would complete "Figure out how to re-parent from capture panel!" · Next → Done
```

The second dry run is the workflow TEST should support (§6). One capture creates the
verification task with its type, completes the feature through your configured
`verified by` complete label, and moves the feature's dependents to the TEST task
(`dependents: move`).

**Retyping an existing task also links it into today.**
`bob capture --dry-run '@bob:e2e-extract-inline-prose #test'` reports
`[?] → [*] … removed future schedule … Linked under TEST … created TEST`. The
whole-item retype is a link gesture. Don't use it to backfill types onto blocked or
scheduled tasks unless you want them pulled into today (§7, step 4).

**No hard-coded type lists outside config.** A grep of bob-plugins `plugins/*/src` and
Bob Mac Capture `Sources` for type-name literals found nothing. The only hits in
bob-cli `src/` are test fixtures and help examples. All three surfaces render what
Bob reports.

**Palette.** Current config colours: BUILD yellow, CHORE magenta, FIX red, MEET blue,
READ green, WRITE violet. PLAN is `auto`, which mutes it as exempt. Only **orange**
and **aqua** are free, so TEST and ARC use the last two slots. In the probe, CLEAN
fell back to a hashed hue and landed on **violet**, the same as WRITE.

## 3. What your vault says

### TEST has a real population, and the lead matches it

- **About 49 verification tasks** across the vault, created at a steady rate of
  about 7 per month (Jun 7 · Jul 6 · Aug 7 · Sep 3 · Oct 10 · Nov 7 · Dec 3 so far).
- **33 of them, about 66%, start with exactly "E2E test".** Of the rest, 11 start
  "Verify", 4 "Test", and 2 "Bug bash". The prior research measured FIX's lead at
  about 49%, the best lead you have, and BUILD/READ/WRITE at 0%. "E2E test" would be
  your most accurate lead on day one.
- **Today these tasks are misfiled.** Only 2 carry an explicit type, and both say FIX
  (for example `E2E test `%c` directive improvements! [type:: FIX]`). The rest
  inherit BUILD from `dev`, or a project default. Verification time is currently
  invisible inside BUILD and FIX.
- **Ledger volume is low.** Since 2026-10-01, about 10–11 verification tasks were
  linked into Pomodoros, roughly one a week. My census attributes about 0.7% of
  logged minutes to them (the estimate is coarse, because minutes are split evenly
  across links). Much verification probably happens inside the BUILD or FIX session
  of the feature itself, with no separate task.
- **Verification keeps coming up as a design theme.** The `[^]` "verify" task status
  (`^needs-verify-status`) was cancelled on 2026-11-02 and superseded by the
  relation work that produced `verified by` as a complete label. Recent bob-cli
  history includes acceptance work such as
  `test(refs): retain Athena reference reparent acceptance evidence` and
  `docs(capture): … app acceptance owed on bob-cli-tq`. When agents write most of
  the code, hands-on acceptance becomes your recurring job. A type is the cheapest
  way to give that job its own sessions and its own number.

### ARC has almost no history, and "Improve" is the wrong word for it

- **No ARC-shaped time in the ledger** since November. Three or four
  architecture-shaped tasks were linked since October, mostly under PLAN/SASE.
- **Open architecture-shaped tasks exist, and they decay.** Examples:
  `bob.md` "Clean up and consolidate shared logic / libraries!" (created 2026-10-13,
  now P2), "Unify decisions web and plan decisions somehow?!", "Unify all epic
  summary page content providers!", and "Generalize `<foo>` syntax into sase
  annotations!". These are agent-executed restructurings. Your time on them goes to
  deciding the shape, not typing the refactor.
- **Your structural verbs** are "Clean up" (11), "Generalize" (5), "Unify" (4), and
  "Consolidate" (1). "Refactor" appears 0 times and "Simplify" 0 times.
- **"Improve" appears 26 times, and about 85% of those are polish, not architecture.**
  Examples: "Improve screenshot utility", "Improve `<cmd+y>` in Obsidian", "Improve
  bank tracking", "Improve collapsed agents sidebar", "Improve the `#coder` xprompt",
  "Improve `just install-all` output…". Only about 3–4 are structural ("Improve the
  way we handle done tasks", "Improve and generalize sase's finalizer", "Improve the
  way we publish to sidecar repos"). If `#a` types `Improve`, ARC will soon mean
  "improvements", which is what BUILD already covers.

### The three-type picture

The Keep note behind "Add new `#CLEAN` task type!" (created 2026-12-06) contains only
its title. Within three days you proposed **CLEAN, TEST, and ARC**. That pattern
matters more than any single type. With agents doing the raw building, your
engineering time is splitting into kinds other than BUILD and FIX: **verify** the
result, and **reshape** the system. TEST and ARC name those two. CLEAN mostly
duplicates one of them.

## 4. Critique: is this a good idea?

**Mostly yes. TEST is clearly justified. ARC is justified as an experiment.** The
arguments, in order of weight:

1. **It's cheap and reversible.** Config only, deploy-safe on any bob version (`types:`
   values are plain colour slots, and unknown `type_leads` entries degrade one by one).
   It can be undone with `bob types rename ARC BUILD`, which folds the history back in
   one commit, the same way FIXES → FIX did. When reversal costs one command, the bar
   for trying a type is low.
2. **TEST changes how you work, not just how you count.** A `— TEST` bucket lets you
   batch acceptance passes, for example verifying three agent-landed features in one
   sitting, often on the Mac. Today those checks are scattered through BUILD/FIX
   sessions. The `verified by` label already models handing off from feature to
   verification. TEST gives the receiving task a kind, a colour, and a lead.
3. **ARC is a bet on behaviour.** There is no ARC history to measure, so the case is
   that naming structural work makes it schedulable against a backlog dominated by
   features (`bob.md` alone lists 81 blocked tasks). A type won't schedule anything
   by itself. Give it a review date and a kill criterion (§7, step 6).
4. **The real costs are small but real:**
   - **Palette exhaustion.** Eight of eight slots are used after TEST and ARC. Every
     later type shares a hue.
   - **Ledger fragmentation.** Two more possible typed placeholders per day (today's
     note already holds seven), and more merged names such as `FIX + TEST`.
   - **Capture-time choice.** Nine types to choose from, and two of the new
     boundaries are fuzzy: TEST vs FIX ("verify/fix freshness auto-decay") and ARC
     vs BUILD.
   - **Accelerator crowding.** Each new initial letter takes one key from future
     types.
5. **Weakest part of the plan: the ARC lead.** A lead is a definition by example that
   you see every time you press `#a`. "Improve" defines ARC as BUILD.

**Would I take a different approach?** Not a different mechanism. A type is the right
lever, because Bob's model routes Pomodoro placement, naming, colour, and stats
through the type. Status-based (`[^]`) and tag-based alternatives were already tried
or would bypass all of that. My approach differs in scope and framing:

- treat it as **one vocabulary decision covering CLEAN, TEST, and ARC**, not two
  more types;
- **write each type's boundary down** where you will see it;
- **tie TEST to `verified by`**;
- **set a review date** so ARC has to earn its slot.

I considered and rejected these alternatives:

- **A lead or snippet without a new type** (keep everything BUILD/FIX and only
  type the words). This saves keystrokes but gives no sessions, stats, or colour, and
  leads are keyed by type anyway.
- **Automatically typing `verified by` targets as TEST.** This breaks the rule that
  task fields are written only by an explicit type choice (PT13 "Typed captures").
  `#t` in the same capture already does it explicitly.
- **TEST as a project or area default.** Verification tasks live in each feature's
  own project, not in one note, so no single note default can cover them.

## 5. Requirement adjustments (explicitly called out)

| # | Status | Original | Adjusted | Why |
| --- | --- | --- | --- | --- |
| A1 | **ADJUSTED** | `#a` → `#ARC Improve ` | `#a` → `#arc Simplify ` (or no lead) | About 85% of your "Improve …" tasks are UX, feature, or prompt polish, so the lead would teach ARC to mean BUILD. "Simplify" states the goal of architecture work (fewer concepts, one shape: compare *one anatomy* and *one ladder* in your decisions). It also covers unify, consolidate, and generalize, and it excludes polish. A wrong lead costs one Backspace (the lead peels as a unit), so the word matters for what ARC means, not for keystrokes. If "Simplify" doesn't feel right after a week, drop the lead, as CHORE and MEET already do. |
| A2 | **ADDED** | — | Resolve the open "Add new `#CLEAN` task type!" task together with this one: **don't add CLEAN**. Send code cleanup to ARC and vault/admin cleanup to CHORE. | Verified: CLEAN removes `#c`'s one-key CHORE expansion (`#c` → no `auto_apply`; CHORE needs `#ch`), and it has no free colour (hashed onto WRITE's violet). Its probable meanings already have homes. If CLEAN means something neither ARC nor CHORE covers, write that boundary down first. |
| A3 | **ADDED** | — | Write a one-line boundary for each new type as a YAML comment beside it in `types:`. TEST covers hands-on verification of shipped behaviour (E2E, acceptance, bug bash). Writing automated tests stays BUILD/FIX. ARC means changing how it's shaped, not what it does. | The new boundaries are the fuzzy ones (TEST/FIX, ARC/BUILD). Bob has no type-description surface yet. That is `^theme-descs` in `[[bob_better_type_descs]]` (P3, 2027-01-10), and this change makes it more valuable, so consider linking the two tasks. |
| A4 | **ADDED** | — | Use TEST with `verified by`: `#t <what> @route ~~route:feature\|"verified by"`. | Verified by dry run: one capture creates the TEST task, completes the feature, and moves its dependents. This connects the type to the workflow that replaced the cancelled `[^]` status. |
| A5 | clarified | `#TEST E2E test ` | `#test E2E test ▌` | Bob types the marker in lowercase. The stored field is `[type:: TEST]`. No behaviour difference. |
| A6 | **ADDED** | — | Review on about 2027-01-05. If ARC is used on fewer than about 3 days, run `bob types rename ARC BUILD`. If TEST tasks keep losing their "E2E test" lead, change or drop it. | ARC has no history, so it must earn the last palette slot. Same approach as the BUILD lead canary from the prior research. |
| — | **kept** | names `TEST`, `ARC` | unchanged | Both are short, and both initials are unique accelerators. TEST matches your title vocabulary ("E2E test", 33×). I considered `VERIFY` (more exact, but longer) and `ARCH` (clearer as an abbreviation), but I don't feel strongly about either. `ARC` reads fine in an ALL-CAPS ledger tail once learned. |
| — | **kept** | `#t` lead `E2E test` | unchanged | About 66% hit rate in your history, the best of any lead. |

## 6. How each type should be used

**TEST: "I exercise shipped behaviour by hand."**

- *In:* E2E-testing a landed feature or fix, acceptance passes ("app acceptance
  owed"), bug bashes, "verify X works on the Mac", checking a release installed
  correctly.
- *Out:* writing or fixing automated tests (BUILD or FIX, and usually agent work);
  debugging what the test found. When a test finds a bug, file a FIX task.
- *Typical capture:* `#t` → `#test E2E test ` + `re-parent from capture panel @bob
  ~~bob:re-parent-capture|"verified by"`.

**ARC: "I change how the system is shaped, not what it does."**

- *In:* unify, consolidate, generalize, or split concepts; refactors you direct or
  review; dependency or layering cleanups; recording an architecture decision.
- *Out:* UX polish and "Improve X" feature work (BUILD); bug fixes (FIX); writing
  plans for features (PLAN/BUILD); vault housekeeping (CHORE).
- *Typical capture:* `#a` → `#arc Simplify ` + `shared logic / libraries @bob`.

**Colours.** TEST `aqua`, ARC `orange`. TEST will sit on the same days as FIX (red) and
BUILD (yellow), so it should be the cool hue. That follows your config's stated rule:
"themes that share the most days sit in different hue families". ARC is rarer, so
orange's closeness to yellow and red costs less. Swapping them is a one-line edit.

## 7. Recommended solution

1. **Edit chezmoi `home/dot_config/bob/config.yml`** (open chezmoi with `/sase_repo`;
   don't edit `~/.config/bob/config.yml` directly). Keep the existing alphabetical
   order:

   ```yaml
   capture:
     type_leads:
       ARC: Simplify
       BUILD: Build
       FIX: Fix
       PLAN: Plan
       READ: Read
       TEST: E2E test
       WRITE: Write

   types:
     ARC: orange    # reshape how it works, not what it does: unify, consolidate, refactor
     BUILD: yellow
     CHORE: magenta
     FIX: red
     MEET: blue
     PLAN: auto
     READ: green
     TEST: aqua     # verify shipped behaviour by hand: E2E, acceptance, bug bash
     WRITE: violet
   ```

   Update the `types:` header comment to say the palette is now full (8 of 8), so the
   next type will share a hue.
2. **`chezmoi apply` on apollo, athena, and the Mac.** No bob-cli, bob-plugins, or
   Mac Capture change. No release train, no `CHANGELOG.md`, no `!`
   (`decisions:bob-cli-releases-ride-a-daily-train` is not involved).
3. **Verify (about 2 minutes):**
   - `bob types list` shows `9 configured`, TEST `aqua · config · lead "E2E test"`,
     ARC `orange · config · lead "Simplify"`, and no `theme_hue_collision`.
   - In the Mac panel, `#t` gives `#test E2E test ▌`, `#a` gives `#arc Simplify ▌`,
     and `#c` still gives `#chore ▌`.
4. **Don't mass-backfill.** Retype verification and architecture tasks when you next
   link them: `@route:id #test` sets the type and links the task in one step. The
   whole-item retype also pulls the task into today, so for blocked or scheduled
   tasks hand-edit `[type:: TEST]` in Obsidian instead. Five open tasks are candidates
   now: `bob ^e2e-extract-inline-prose`, `sase_pre_blog ^e2e-test-agent-history`,
   `sase` "E2E test new `%hold` directive!", `sase_more_agent_clis ^glm-5-3`,
   `sase_pre_blog ^verify-footprint`. Leave legacy `VERIFY` and `CLEANUP` (two days
   each in September) alone.
5. **Close the CLEAN task** with your own gesture, for example a
   `superseded by [[bob#^test-and-arc]]` relation (unless you decide CLEAN means
   something §6 doesn't cover). Consider linking `^test-and-arc` to `^theme-descs`,
   since type descriptions now matter more.
6. **Review around 2027-01-05** with `bob types list`:
   - ARC on fewer than about 3 days: run `bob types rename ARC BUILD` and drop its lead.
   - You keep deleting "E2E test": change the lead to `Verify`.
   - TEST sessions keep merging into `FIX + TEST`: that's fine, and it means the type
     is doing its job inside existing sessions.

## 8. Confidence and limits

- **Verified directly:** the config-only implementation (temporary-config probes of
  completion, leads, auto-apply, and dry-run captures), the CLEAN collision, palette
  occupancy, the retype-links-today behaviour, the `verified by` single-capture
  workflow, the absence of hard-coded type lists in plugin and Mac sources, and every
  vault count quoted above (title-prefix censuses are regex-based, so treat them as
  ±a few).
- **Inferred:** what inspired the request. `^test-and-arc` links "inspired by"
  `^re-parent-capture`, and the same day's commits pair acceptance evidence (TEST)
  with a parent-projection decision record (ARC). That fits, but I can't confirm it.
  CLEAN's meaning is also inferred, because its Keep note has only a title.
- **Unrelated observation:** in the `verified by` dry run, the completed feature's
  struck Task Link was reported as `moved BUILD → FIX (struck)`. That is probably
  intended handling of struck links on close, but it's worth a glance the first time
  you run the real capture.
