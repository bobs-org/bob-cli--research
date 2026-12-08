# Should `^test-and-arc` add `#TEST` and `#ARC` task types? — research (`__mus`)

- Researcher: `mus` (independent swarm member; did not locate, open, or consult the `__cdx` / `__cld` / `__grk` / `__gem` peer reports).
- Date: 2026-12-08. Question owner: Bryan via `~/bob/bob.md` `^test-and-arc`.
- Governing records consulted: `decisions:capture-expands-unique-type-prefixes`, `decisions:capture-type-expansion-types-the-lead`, `decisions:mac-capture-is-a-thin-client`, `decisions:theme-hide-is-recent-only`, `decisions:task-lanes-are-sticky`; `glossary:task-type`.

## TL;DR

Yes to the direction, no to the task as written. Add the two types as a **config-only trial**, but rename `ARC` → `ARCH`, fix both leads, pick the last two free palette slots explicitly, and treat the `#t` / `#a` single-key shortcuts as a **fragile convenience, not a contract**. Do not add `#CLEAN` as a type alongside them. The deeper fix for the workflow underneath (verify-after-fix, architecture-found-while-fixing) is relations + lanes you already own (`verified by`, `starts after`, sticky Next/Pending), not more vocabulary.

Concretely: add to `~/.config/bob/config.yml` (no bob-cli code change, no release train):

```yaml
types:
  BUILD: yellow
  CHORE: magenta
  FIX: red
  MEET: blue
  PLAN: auto
  READ: green
  WRITE: violet
  TEST: orange    # new — verify a feature/fix
  ARCH: aqua      # new — improve architecture (renamed; see §3)
capture:
  type_leads:
    BUILD: Build
    FIX: Fix
    PLAN: Plan
    READ: Read
    WRITE: Write
    TEST: Test     # new (not "E2E test")
    ARCH: Improve  # new (keep the verb, fix the marker)
```

Then `bob types list`, `bob capture --dry-run` with `#test` / `#arch`, `bob plan`, and one Mac capture-panel check. Hide (don't delete) if either type goes unused after ~30 days.

## 1. What the task actually says

`~/bob/bob.md` (checked 2026-12-08):

```text
- [/] #task Add `#TEST` (verify feature/fix) and `#ARC` (improve architecture) task types! [fresh:: 2026-12-08] [created::2026-12-08] ^test-and-arc
    - 🪢 LINKS: inspired by [[#^re-parent-capture]]
    - [ ] `#t` should expand to `#TEST E2E test ` and `#a` should expand to `#ARC Improve `!
```

Sibling context: `^re-parent-capture` ("Figure out how to re-parent from capture panel!") links back with `(inspired by)`. So the stated inspiration is capture-panel friction, not a type-theory request. The only committed requirements are (a) two new types with those glosses, and (b) single-letter `#t` / `#a` expansions with those exact lead strings. Everything else — colors, vocabulary policy, `CLEAN`, migration — is unspecified.

## 2. Current state (the facts the recommendation rests on)

**Vocabulary is user config, 7 strong.** `~/.config/bob/config.yml` `types:` today is `BUILD FIX MEET PLAN READ WRITE CHORE` (colors yellow/red/blue/muted/green/violet/magenta). `capture.type_leads` covers five of them (`BUILD FIX PLAN READ WRITE`); `CHORE` and `MEET` intentionally have no lead. Verified by `bob types list`: "7 configured · 77 known · 7 today". A type is a kind of work (`glossary:task-type`); Pomodoro names follow task links and `bob task reconcile` repairs names, never fields.

**Adding a type is config-only.** `docs/task-types.md` PT12: the `types:` block declares the vocabulary; Bob reads it and never writes it. No grammar change, no `GRAMMAR_REVISION` bump, no Mac wire change (`decisions:mac-capture-is-a-thin-client` — the panel renders what bob returns). Strict validation drops the whole block on any error, so the edit must be exact. This also means `decisions:bob-cli-releases-ride-a-daily-train` is **not** triggered: no `Cargo.toml` / `CHANGELOG.md` touch, no release.

**Typing is `#<type>` at either item edge** (`docs/capture.md` "Typing tasks with `#<type>`"). With a configured vocabulary, unknown names refuse with `type_not_configured`; one marker per item; `#off`/`#on` family are clock tags, never types. Leads (`capture.type_leads`) apply only at the start of an empty new-task item; Backspace/`⌘Z` peels lead-then-marker; `⌃↩` submits without the lead.

**Single-letter expansion works today by accident of the alphabet.** `decisions:capture-expands-unique-type-prefixes` + `decisions:capture-type-expansion-types-the-lead`: a nonempty unquoted single-component query that is a *unique prefix of one configured type* gets an additive `auto_apply` proposal; the Mac applies it after one typed character as its own undo group, then types the lead. Today's initials (B C F M P R W) are all distinct, so `#f` → `#fix Fix ▌` works. There is no "single key" rule — it is general minimal-unique-prefix. `#t` and `#a` are unique today only because no T- or A-type exists.

**You already own the workflow underneath.** `~/.config/bob/config.yml` `relations.complete_labels` includes `verified by` (completes S, `dependents: move`) and `relations.successor_labels` includes `starts after` (offers S when T parks/dones). Lanes are sticky (`decisions:task-lanes-are-sticky`): linking raises to Next, `=x` sets Pending, only explicit release returns to Ready. A "test verifies this fix" step and an "arch improvement found while fixing" step already have first-class representations that are *not* new types.

## 3. Are these types needed? Is the plan a good idea?

**Partly yes, partly type-proliferation risk.**

For TEST: verification *is* distinct, schedulable, closable work ("E2E-test the fix on the Mac"), and today it hides inside FIX tasks or Pomodoro notes where stats cannot see it. Giving it a type makes `bob plan`, day strips, and stats answer "how much of today was verification?" That is the strongest argument, and it matches how Bryan already separates FIX (repair) from BUILD (new capability).

Against TEST-as-type: verification is also a *stage* of a FIX/BUILD, and the `verified by` complete-label already closes S when the verifying task commits. If every FIX spawns a TEST, lanes double-count unless Bryan links them and lets the close settle. The type earns its keep only if TEST tasks are linked (`~ verified by` / `starts after`) rather than free-floating duplicates of the FIX.

For ARC: weaker. "Improve architecture" overlaps BUILD (new structure), FIX (broken structure), and the blocked `^add-clean-type` `#CLEAN` proposal (tidy structure) with no crisp boundary. Three of the four plausible wordings a reviewer will try — "refactor the parser", "restructure the capture grammar", "clean up the theme menu" — could each be filed under ARC, BUILD, or CLEAN depending on mood. Types that require mood to disambiguate decay into noise: suggestions weaken, stats split, and the 12-row Recent cap (`docs/task-types.md` PT7) spends two slots on near-synonyms.

**Palette and menu arithmetic is the hard ceiling.** Eight slots exist (blue orange aqua yellow magenta green violet red). Six are taken by hue plus PLAN-muted, leaving exactly **orange + aqua** free for configured colors. TEST + ARC consume both. A third type (`CLEAN`) then falls back to `auto` → pin → exempt → area → hash, i.e. a hash color that collides with some other type's, or forces a re-color of an existing type. Menus show at most 12 Recent rows when configured; 9 configured types still fit, but every addition spends distinctiveness. This is a reason to stop at two and to reject CLEAN-as-type (see §6).

**Verdict on the idea:** directionally right for TEST, marginal for ARC, wrong for CLEAN. If Bryan feels the "verify" and "restructure" buckets every day, types beat labels. If they appear weekly, labels or reqs inside the FIX task are cheaper. My read of the vault (FIX everywhere, `verified by` already configured, no TEST/ARC history rows in `bob types list -a`) says verification is frequent enough to type, architecture-improvement is borderline — approve it as a trial, not as doctrine.

## 4. Naming: keep `TEST`, rename `ARC` → `ARCH`

The prompt permits renames only if still short and I feel strongly. I feel strongly about one:

- **`TEST`: keep.** A plain English word, matching the existing vocabulary's register (BUILD FIX READ WRITE CHORE MEET PLAN). Unambiguous, slug-safe, `#test` round-trips without quoting.
- **`ARC`: rename to `ARCH`.** `ARC` is not a word; it reads as "arc" (geometry, story arc) and collides mentally with "archive". `ARCH` is the standard 4-letter abbreviation for architecture, still short, still `#a`-prefixable, and self-explaining in pills, stats strips, and `bob plan` output. Cost of 4 vs 3 letters is nil; cost of a cryptic pill worn daily is not. Alternatives considered: `REFACTOR` (accurate, too long, steals no single key but crowds pills), `STRUCT` (short, but "structure" ≠ "architecture"), `DESIGN` (collides with intent/plan language). `ARCH` wins.

Both names must stay ALL-CAPS in config and docs. Slugs (`#test`, `#arch`) are what the panel types; literals (`#"ARCH"`) are unnecessary.

## 5. The `#t` / `#a` requirement needs two corrections

**It works, but it is fragile by design — do not promise it.** `#t` is a unique prefix of TEST and `#a` of ARC/ARCH today, so one-key expansion fires per `decisions:capture-expands-unique-type-prefixes`. But uniqueness is evaluated against the *configured* vocabulary plus hidden types and Today-name blockers. Consequences:

1. Any future T-type (`TRIAGE`?) or A-type (`ADMIN`?) silently breaks the single-key shortcut — `#t` becomes ambiguous and the menu just sits there. That is correct behavior, but Bryan will read it as a regression. Document the shortcut as "today's convenience", not as acceptance criteria.
2. Hidden configured types count as competitors and can never be the target. Hiding TEST later (per `decisions:theme-hide-is-recent-only` — hide removes Recent only) still blocks `#t` uniqueness. Un-hide or remove the config row to restore it.
3. `#` absorbs one trailing space and no letters on unique-prefix expansion; remaining name letters are absorbed case-insensitively only for `=`/`x=` contexts, not `#`. So `#t` → `#test␣` then lead; typing `#te` fast is the same row, not a second expansion. No code change needed.

**Both lead strings are wrong as specified.** Leads are ordinary editable title text inserted after the marker (`#fix Fix ▌`). `#TEST E2E test ` bakes a *subtype* (E2E) into every test task — unit, integration, and manual verifications then start with a lie Bryan must delete. `#ARC Improve ` gets the verb right but pairs it with the wrong marker. Corrected leads:

- `TEST: Test` (generic noun-verb starter; Bryan types "E2E", "unit", "manual" after it when true).
- `ARCH: Improve` (keep Bryan's verb; it composes: `#arch Improve the capture grammar ▌`).

Leads apply only at empty new-task starts, never on child bullets or retypes — so neither lead helps the "retype this existing task to TEST" flow. That flow stays `#test` marker-only, which is fine.

## 6. `#CLEAN` must not ship as a type

The blocked `^add-clean-type` task proposes `#CLEAN`. Ship TEST + ARCH + CLEAN and two things break:

- `#c` becomes ambiguous (`CHORE` vs `CLEAN`), killing the one-key shortcut for both — the exact convenience this task celebrates.
- Palette exhaustion (§3): the ninth configured type has no free slot.

CLEAN work ("tidy the inbox", "sweep the vault") is already CHORE's job, or FIX when the mess is broken rather than merely dirty. If a distinct clean bucket is still wanted after the TEST/ARCH trial, make it a label (`+CLEANUP` Pomodoro component, inventory-adjacent) or a drawer, not a type.

## 7. Adjustments to the requirements (explicit deltas)

1. **Rename `ARC` → `ARCH`.** Gloss unchanged ("improve architecture"). Marker `#arch`, lead `Improve `.
2. **Change the TEST lead** from `E2E test ` to `Test `. Same marker `#test`, same `#t` shortcut.
3. **Demote `#t` / `#a` to non-binding convenience.** Acceptance is "typing `#t`/`#a` offers the unique-prefix row today", not "single keystroke forever". Cite `decisions:capture-expands-unique-type-prefixes` in the plan.
4. **Fix colors explicitly** (`TEST: orange`, `ARCH: aqua`) instead of leaving `auto`. Rationale: the two free slots, maximally distant hues, no collision with FIX-red/BUILD-yellow/READ-green. Revisit only if Bryan hates orange-on-dark.
5. **Scope the work to config + verification.** No bob-cli code, no Mac code, no docs-page rewrite (one `types:` + `type_leads` edit; `just docs-check` stays green because no `docs/` page changes). If docs must name the vocabulary anywhere normative, that is a follow-up, not this task.
6. **Defer `#CLEAN`.** Close or park `^add-clean-type` with a note pointing at this report; do not let it ride the same train.
7. **Add the relation discipline to the task body.** Every TEST task links its FIX/BUILD with `verified by` (or `starts after` when verification waits); every ARCH split-off links back `inspired by` / `starts after`. Without this, the types create lane noise instead of signal.

## 8. Recommended solution (trial, reversible, this week)

**Step 1 — config edit (5 minutes, any host, sync after).** In `~/.config/bob/config.yml`, extend the two blocks exactly as in the TL;DR. Validate strictly: mapping shape, ALL-CAPS keys, slot values; never set `types:` and `themes:` together. Reference: `docs/task-types.md` PT12.

**Step 2 — verify (10 minutes, apollo).**

```bash
bob types list                 # expect: 9 configured; TEST/ARCH "never / 0 days"; orange/aqua swatches
bob types suggest dev          # unchanged behavior; no new warnings
printf 'Verify the fix #test' | bob capture --dry-run -f json   # expect: typed TEST, no type_not_configured
printf 'Restructure grammar #arch' | bob capture --dry-run -f json
bob plan                       # expect: no themes_config_invalid lint; new types listed, never budgeted
```

Then one Mac capture-panel pass: empty item, `#t` ⇥ expect `#test Test ▌`; `#a` ⇥ expect `#arch Improve ▌`; Backspace peels lead then marker; `⌃↩` submits without lead. (Thin-client rule: the panel needs no update; it renders bob's `replacement` + `lead`.)

**Step 3 — live trial (30 days).** Use TEST for every verification and ARCH for every structural improvement; link each per §7.7. Do not hide either during the trial.

**Step 4 — keep/drop gate.** `bob types list -a` after 30 days: a type with <5 days_used or consistent mis-filing (spot-check 10 tasks: would FIX/BUILD have done?) gets hidden (`bob types hide`) or removed from config — removal is safe per `decisions:theme-hide-is-recent-only` (history survives; Recent stops suggesting). If both survive, consider documenting the FIX vs BUILD vs TEST vs ARCH boundary in one `docs/task-types.md` paragraph as a follow-up plan (that follow-up, not this task, goes through `/docs` + `just docs-check`).

**What I would not do:** a code change, a new capture marker, a `verified` checkbox/status (statuses are derived-or-sticky per `decisions:task-status-is-derived` + `decisions:task-lanes-are-sticky` — a new status reopens settled design), or a bulk retype of old tasks (`bob types rename`/`split` rewrite history; leave history alone).

## 9. Risks and reopen conditions

- **Prefix fragility (§5)** — any future T-/A-type degrades `#t`/`#a` to multi-key. Reopen the shortcut discussion only if Bryan adds a tenth type.
- **ARCH boundary blur (§3)** — if ARCH tasks are routinely re-filed as BUILD/FIX in the trial, drop ARCH and keep TEST alone.
- **Lead annoyance** — if `Test`/`Improve` gets deleted more often than kept, drop that type's `type_leads` entry (leads are per-type opt-in; the marker keeps working lead-free).
- **Stats noise** — two more type dimensions split small samples; prefer fewer types if weekly stats get unreadable.

---

*Method: read `^test-and-arc` + `^re-parent-capture` + `^fix-id-auto-ctrl-shift-b` blocks in `~/bob/bob.md`; `~/.config/bob/config.yml` (`types:`, `capture.type_leads`, `relations.*`, `plan.*`); `docs/task-types.md` PT1–PT13, `docs/capture.md` "Typing tasks with `#<type>`" + "Type leads", `docs/plan.md` budget/exempt; `bob types list [-a]`; prior swarm research `research:202612/capture_type_auto_apply/capture_type_auto_apply__mus.md`; decisions roster + strand reads above. No peer swarm report was opened.*
