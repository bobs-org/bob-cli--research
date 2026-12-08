# TEST and ARCH: useful work categories without a new workflow

Independent research by **cdx**, 2026-12-08, for `bob.md#^test-and-arc`.

**Recommendation:** introduce `TEST` and `ARCH` as ordinary configured Bob task types, initially as a small trial. Use `TEST: Test` and `ARCH: Refactor` as capture leads. Keep the existing one-letter `#t` and `#a` interaction. Do not introduce task states, compulsory follow-up tasks, special parsers, or new tracking fields. `TEST` has the stronger demonstrated need; `ARCH` is worthwhile only for separately chosen structural improvements, not every architectural thought or cleanup.

This is a configuration and classification change. The current CLI already produces the necessary completion proposals, including the original requested wording. The substantive design work is defining when these types deserve a separate task.

## What the task actually asks

I read the live task through `bob query`, confirmed its `path: bob.md` and `blockId: test-and-arc`, and inspected its children. Its relevant text is:

> Add `#TEST` (verify feature/fix) and `#ARC` (improve architecture) task types!
>
> `#t` should expand to `#TEST E2E test ` and `#a` should expand to `#ARC Improve `!

Its inspiration is `bob.md#^re-parent-capture`: “Figure out how to re-parent from capture panel!” A targeted query of open tasks in `bob.md` also found “E2E test extract/inline prose notes/sections!”, with its own dependencies and schedule. That is concrete evidence for independently scheduled verification. The same narrow query found no separate task explicitly mentioning architecture or refactoring. This is a small, wording-dependent sample, not a census of architecture work across the vault.

The motivating re-parent task is ambiguous by itself. Learning an existing interaction, checking whether it works, designing a missing interaction, and implementing that interaction are different outcomes. A new type should help after that ambiguity is resolved; it cannot resolve the ambiguity automatically.

No peer researcher report, transcript, summary, or findings were consulted. This report uses the shared task, live read-only Bob queries, independently inspected configuration/code, and external primary sources. No production configuration, task, or ledger was changed.

## What Bob already supports

At inspection, `bob types list --format json` reported seven configured types: `BUILD`, `CHORE`, `FIX`, `MEET`, `PLAN`, `READ`, and `WRITE`. The source-of-truth configuration is the chezmoi repository's `home/dot_config/bob/config.yml`. It contains both `types:` and `capture.type_leads:`. Existing leads are Build, Fix, Plan, Read, and Write. PLAN alone is configured as exempt.

A Bob Task Type describes a task's kind of work. It is one effective type, inherited unless explicitly overridden. It is distinct from a SASE bead `task_type`, a note's frontmatter `type:`, task status, and a project or area. Capture syntax such as `#test` writes the task's type; it does not require inventing another free tag or taxonomy field. [Local evidence: glossary `task-type`; `docs/task-types.md`, PT1 and PT13.]

The existing completion mechanism supplies a unique-prefix `auto_apply` proposal and a separate optional `lead` object. Bob Mac Capture applies both for an eligible new-task item. Important existing constraints:

- Leads apply at the start of an empty new task, including a route-first item. Existing text and existing-task retyping receive no lead.
- A child bullet has its own grammar; `- #a` can be a drawer context rather than a type shortcut.
- Prefix uniqueness uses the configured vocabulary, including hidden competitors. Adding a future `TUNE` would invalidate one-letter `#t`; a future `AUDIT` would do the same to `#a`.
- The CLI supplies lowercase canonical capture replacements such as `#test `; the type's display identity is `TEST`. Exact uppercase insertion is unnecessary.
- Shell completion and capture writers do not insert editor leads. Submitting a literal abbreviated marker to the CLI is not the same operation as accepting the editor's completion proposal.
- The Mac already has lead-aware Backspace/undo and submit protection while the inserted lead remains untouched.

These are established contracts, especially `decisions:capture-expands-unique-type-prefixes`, `decisions:capture-type-expansion-types-the-lead`, and `decisions:mac-capture-is-a-thin-client`. The proposed types should reuse them.

The existing menu supports up to twelve configured Recent rows. Nine configured types fit that limit. No special menu pagination is justified by this change. This says nothing about how many distinct types should be scheduled on a single day.

## Is adding the types a good idea?

**Yes, if they identify work that Bryan independently selects or wants to distinguish in his time review.** They are not necessary to enable testing or architectural improvement: both already fit inside feature and bug-fix work. Their benefit is making otherwise obscured work easy to capture, schedule, and recognize.

`TEST` has a particularly clear use in a system where an implementation can be ready before Bryan has exercised it on the actual Mac and vault. The existing scheduled E2E task and verification handoff machinery support that distinction. A TEST task can produce confidence or a useful failure report without producing application code.

`ARCH` is less clearly required by the sampled task list. Its defensible role is an explicitly chosen investment in the structure of an existing system: reducing coupling, consolidating duplicated rules, or making a difficult boundary testable. If Bryan repeatedly plans that work separately, distinguishing it from new capability is useful. If it only adds uncertainty between BUILD and ARCH, it has not earned its place.

The main failure mode is making a small task expand into PLAN → BUILD → TEST → ARCH regardless of need. Testing and cleanup should remain part of ordinary delivery. Fowler describes refactoring as behavior-preserving changes and a routine part of programming, including preparation for a feature and cleanup afterward. That supports keeping incidental refactoring within BUILD or FIX; it does not forbid separately scheduled structural work. [Fowler, Refactoring](https://refactoring.com/)

A second failure mode is treating the chart as an engineering-quality score. More TEST or ARCH minutes do not prove better software. Bob apportions a mixed session evenly across its configured types, not by observing each activity's actual duration. Counts and minutes are useful prompts for reflection, not a measurement of verification coverage or architectural quality. [Local evidence: `docs/task-types.md`, Stats; `docs/stats.md`, dimensions.]

A third failure mode is calling vague work “architecture” to make it feel more substantial. A good ARCH task should identify a current cost and a bounded improvement. “Refactor parent resolution so the same rule governs capture and reconciliation” is actionable. “Improve architecture” is not a finish condition.

Architectural fitness functions offer a useful model: define an objective assessment of the characteristic being protected. For Bob that could be one owner of a parsing rule, an enforced dependency boundary, or an existing latency budget. This is guidance for writing a concrete task, not a proposal for a new fitness-function framework. [Ford, Parsons, and Kua, Architectural Fitness Functions](https://evolutionaryarchitecture.com/ffkatas/)

## Names, leads, and boundaries

I would retain **TEST**. It is short, familiar, and supports the requested `#t`. `CHECK` is broader but competes with CHORE for `#c`; `QA` sounds like an organizational function; `VERIFY` is longer without a substantial benefit here.

I would change **ARC → ARCH**. The extra H makes the architecture abbreviation more immediately recognizable and retains `#a`. This is a naming judgment, not an externally proven productivity improvement. I recommend it because it costs one display character and no extra shortcut keystroke. `REFACTOR` is precise but long and competes with READ for `#r`; `TIDY` and `TUNE` compete with TEST for `#t`; `CLEAN` competes with CHORE. Changing the whole existing vocabulary to accommodate one of those names is disproportionate.

I would change **E2E test → Test**. The type should allow manual acceptance checks, exploratory verification, regressions, CLI/integration checks, and test-only coverage work. End-to-end is a scope choice, not the definition of testing. Manual E2E verification of a Mac interaction is entirely legitimate; the concern is making that scope the automatic choice for every TEST task. Google's engineering guidance distinguishes test resource size from functional scope and favors smaller tests where they can establish the needed behavior. The implication here is to choose the check after identifying the risk, not to ban E2E tests or import Google's test ratios. [Software Engineering at Google, Testing Overview](https://abseil.io/resources/swe-book/html/ch11.html)

I would change **Improve → Refactor** and deliberately narrow ARCH to work whose primary outcome is improved internal structure while preserving intended external behavior. This avoids “Improve everything” becoming a catch-all. If a change intentionally adds a capability, it is BUILD; if it repairs incorrect behavior, it is FIX; if it decides a design, it is PLAN. An architecture project can contain all those types without assigning every task ARCH.

| Primary outcome of this task | Type | Example |
| --- | --- | --- |
| New user-visible capability | BUILD | Add re-parenting to the capture panel |
| Correct existing wrong behavior | FIX | Fix the stale parent after re-parenting a reference |
| Evidence about an existing feature or fix | TEST | Test that re-parenting preserves the task's links and annotations |
| Improved internal structure with intended behavior preserved | ARCH | Refactor duplicated parent resolution into the existing shared owner |
| A decision about what/how to implement | PLAN | Choose the re-parent interaction and failure behavior |
| Understanding source material | READ | Read the existing re-parenting guide |
| Durable prose | WRITE | Write the re-parenting guide |
| Routine upkeep or operational action | CHORE | Update the installed Bob version before verification |
| A meeting | MEET | Existing meeting usage |

Classify by the principal outcome of the task, not the files touched. Writing test code is TEST when closing a separately selected coverage gap; it remains part of FIX when it is the regression test necessary for that fix. Restructuring a test harness is ARCH if structure is the independent objective; building a new harness capability can be BUILD. Do not change a task's type every time its implementation activity changes.

Split work when it can be scheduled or accepted independently, particularly when it needs another device, a later deployment, or a different person. Keep a small same-session check or cleanup within the original task. This is a practical rule, not a mandatory duration threshold.

## Reuse the existing verification handoff carefully

The current configuration already contains:

```yaml
relations:
  complete_labels:
    - label: implemented by
      dependents: move
    - label: verified by
      dependents: move
```

Through a supported explicit relation gesture, **“S verified by T” completes S immediately**, even when T is open. Eligible open dependents move from S to T before S closes. This is an intentional implementation-to-verification handoff, not a future condition meaning “complete S when T eventually passes.” Reconcile and arbitrary file edits do not execute the gesture's completion effect. [Local evidence: `docs/task-relations.md`, §§18 and 23; chezmoi configuration.]

That is a good fit for TEST when implementation is complete but verification remains independently scheduled. It does not require a new status or a new TEST-specific completion hook. Use it only when marking the source complete is deliberate. For an inert association, use an ordinary plain task relation instead. For a real scheduling prerequisite, use the existing dependency mechanism. Moving dependents has eligibility exceptions, so inspect the actual gesture's consequences rather than assuming every downstream task moved.

For a small check that belongs to the implementation's finish condition, an ordinary Bob task requirement can express it. Requirements are considered met with their owner; they are not individually tickable verification states. They cannot serve as an independently scheduled TEST task. This follows `decisions:task-reqs-are-met-with-their-task`.

A TEST task should say what outcome would count as correct, plus the relevant environment or revision when that matters. On completion, record a short result: passed, or failed with a concrete finding and linked follow-up. A verification task can finish successfully as an investigation even when the product fails the check; closing it must not imply product acceptance. If a dependent action requires a successful result, keep that dependency blocked on the resulting corrective work rather than mechanically closing the gate.

An ARCH task should name the current cost, the intended structural improvement, the behavior to preserve, and proportionate evidence. It should not require a grand design document or a new metric for every extraction.

## Smallest implementation

Merge these additions into the existing mappings in chezmoi; this is an excerpt, not a replacement configuration:

```yaml
types:
  TEST: aqua
  ARCH: orange

capture:
  type_leads:
    TEST: Test
    ARCH: Refactor
```

Aqua and orange are available palette slots and not explicitly assigned to the current six colored types. The names remain the primary cues; palette uniqueness is not a new requirement. Preserve all current entries and defaults. TEST and ARCH should count as ordinary work, not become PLAN-like exemptions.

The resulting eligible editor expansions are conceptually:

```text
#t  →  #test Test ▌
#a  →  #arch Refactor ▌
```

Configure the vocabulary and leads together. Do not add hardcoded TEST/ARCH cases to Rust, Swift, Obsidian, shell completion, or the grammar. Do not turn `#t` and `#a` into permanent aliases that bypass the existing uniqueness rules. These additions make names mintable through the established configured-type gate (`decisions:pomodoro-names-are-configured-types`). Configured colors continue to follow `decisions:theme-hue-is-config-pin-exempt-area-hash`.

Apply and synchronize the source-of-truth configuration through the normal chezmoi workflow, then verify on the actual Mac. No Bob binary release should be needed for the configuration itself, assuming the installed clients already implement the documented lead expansion. Updating an older client is a prerequisite, not justification for adding per-type code.

Use the new types prospectively. There is no reason to rewrite historical BUILD/FIX tasks based on title keywords, and open-task retyping can move or rename live Pomodoro placement under the existing agreement rules (`decisions:open-pomodoro-names-follow-task-links`). A deliberate retype is fine; mass migration is unnecessary.

Adding or removing a configured type can reclassify historical statistics because the type dimension uses the current vocabulary. My `bob types list --all` inspection found no TEST, ARC, or ARCH entry in the current 77-name catalog, so no matching catalog history needs migrating now. If the trial is later reversed, make an explicit choice about preserving history before deleting the configuration entry. Hiding a type only affects suggestions; it does not remove it from stats or from configured-prefix competition (`decisions:theme-hide-is-recent-only`).

## What I verified, and what remains unverified

I ran twelve read-only completion probes with the installed **bob 0.8.0**, using a temporary synthetic vault and configuration under the current workspace. The fixture contained the seven current types plus TEST and either ARC or ARCH, an area note, an existing task, and an empty daily ledger. The temporary fixture was removed after the run. No live vault writes occurred.

| Probe | Result |
| --- | --- |
| Original `#t`, with TEST lead `E2E test` | Auto-apply selects TEST; replacement `#test `; insertion `E2E test ` |
| Original `#a`, with ARC lead `Improve` | Auto-apply selects ARC; replacement `#arc `; insertion `Improve ` |
| Recommended `#t`, with TEST lead `Test` | Auto-apply selects TEST; insertion `Test ` |
| Recommended `#a`, with ARCH lead `Refactor` | Auto-apply selects ARCH; insertion `Refactor ` |
| `@dev #t`, under both configurations | Selects TEST and supplies the appropriate lead |
| `Verify behavior #t`, under both | Selects TEST; no lead |
| `@dev+existing #t`, under both | Selects TEST; no lead |
| Child `- #a`, under both | Drawer context; no type auto-apply |

All twelve probes returned successfully with no reported completion warnings. The original requested two leads are technically valid; my changes are semantic recommendations, not parser workarounds. Existing tests in `tests/cli/capture/complete_task_types.rs` also cover unique-prefix lead objects, offsets, and lead eligibility. I inspected those tests but did not run a full build or test suite for this research-only change.

The probe verifies backend proposals, not native Mac key handling. The final rollout should confirm one actual `#t` and `#a` expansion, lead removal/undo, untouched-lead submit protection, and a completed capture on the Mac. A small fixture should also confirm the stored type and normal ledger placement. Existing-title and existing-task cases should remain lead-free. A configuration-only change does not need a new subsystem test suite.

Live `bob query` calls emitted pre-existing ambiguous-link warnings for unrelated vault targets. The requested task's structured result nevertheless resolved to the exact path and block ID, and the type catalog reported no warnings. This report does not diagnose those unrelated warnings or infer an absence of architecture work outside the narrow sample.

For reproducibility, code/doc inspection used `bob-cli` commit `8dc7275e7d7848b87c67f53dddb14fcda54e59fa` and chezmoi commit `7d7cf926d8cf51a601a47676a9e1bcb6983810a5`. The installed CLI's exact build commit was not established. Relevant implementation locations are `src/native/config/capture.rs`, `src/native/capture_complete/task_types.rs`, `src/native/capture_complete/auto_apply.rs`, and `tests/cli/capture/complete_task_types.rs`. Governing memories were read through audited `sase memory read`; no other research report was used as evidence.

## Explicit adjustments to the requested requirements

| Original or implied requirement | Recommended adjustment | Reason |
| --- | --- | --- |
| Add ARC | Name it ARCH | More recognizable architecture abbreviation, same one-letter shortcut |
| TEST inserts “E2E test” | Insert “Test” | Allows the verification scope to follow the actual risk |
| Architecture work inserts “Improve” | Insert “Refactor” | Makes the default action concrete and narrows the category |
| “Improve architecture” has an open-ended scope | Reserve ARCH for an independently chosen internal structural improvement | Keeps BUILD, FIX, and PLAN boundaries usable |
| Literal uppercase marker text | Accept the existing lowercase capture replacement and uppercase type identity | Reuses the established normalized representation |
| New types might imply workflow engineering | Use existing types, leads, relations, requirements, and dependencies | The needed mechanisms already exist |
| Every feature could get separate testing/architecture tasks | Split only independently scheduled or accepted work | Avoids task multiplication and deferred routine quality work |
| Permanent vocabulary expansion | Review usefulness after about two weeks of ordinary use | Tests personal usefulness without inventing quotas or automation |

The review is a suggested human check, not a scheduled job or an automatic deletion. Ask whether TEST prevented verification from being forgotten, whether ARCH helped select valuable work, and whether classification was quick. If ARCH stayed empty or mostly duplicated BUILD/PLAN, stop using it and decide how to handle any history. Do not manufacture architecture work merely to populate the new category.

## Recommended solution

Implement **TEST + ARCH**, through configuration only, with leads **Test + Refactor** and the existing **#t + #a** unique-prefix interaction. Treat this as a bounded vocabulary trial: the case for TEST is strong, while ARCH must demonstrate that it identifies useful independent work.

Keep testing and refactoring inside ordinary BUILD/FIX tasks when they are part of completing those tasks. Use a separate TEST task for deferred acceptance, device-specific checks, investigation, or an independent coverage gap; use the existing explicit `verified by` handoff when its completion and dependency effects are intended. Use ARCH for concrete structural work with a stated benefit and preserved behavior. This provides the requested capture convenience and clearer work selection without creating a second lifecycle or turning quality work into a mandatory queue of extra tasks.
