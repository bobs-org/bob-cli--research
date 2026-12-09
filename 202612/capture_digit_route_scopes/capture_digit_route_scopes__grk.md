---
title: Kind-keyed album, notebook, and prose completion in the capture panel
author: research.8u.grk
date: 2026-12-09
task: "~/bob/bob.md ^album-nbook-prose-file-cmpl"
---

# Kind-keyed `@1` / `@2` / `@3` file completion — researcher `grk`

> **Research query:** How should the capture panel implement `^album-nbook-prose-file-cmpl` (`@1` albums, `@2` notebooks, `@3` prose, with configurable number-to-kind mapping and unique-character expansion that also matches middle characters)? Is the plan a good idea, would a different approach be better, which requirement adjustments are justified, and what is the recommended solution?

## Bottom line

**Verdict: build it.** The request names the right product: a **kind-filtered overlay on `@` route completion**, opt-in through bob config, with Bob proving uniqueness and the Mac applying `auto_apply` the same way it already does for `#` / `=` / `x=`.

The live vault makes the need obvious. Typing `@sa` today returns **38 routes, 35 of them projects**. The album you actually want, `sase_blog_zettel/`, is one row in that pile. A configured `@1` filter reduces the domain to **8 albums**, where `sa` is already a unique prefix and `z` is a unique infix. That is the worked example in the task (`.1z` ≡ `@1sa` → `@sase_blog_zettel/`).

The filtered menu is the load-bearing feature. Immediate unique-character expansion is the speed layer on top, and it is **asymmetric across the three kinds**:

| Kind | Live size | Unique first letters | Unique infix letters | Expansion value |
| --- | ---: | --- | --- | --- |
| Album (record routes) | 8 | 6 of 8 (`sa` / `su` need two) | `z`,`g`,`l` → zettel; `m` → movies; `w`,`y`,`f`,`h` → word_of_the_day | High |
| Notebook | 38 | Many need 2+ chars; `vim` has **no** unique prefix (`vim_plugins`) | Only `w` → networking | Medium (filter still wins) |
| Prose | 2 | `s` / `w` | Almost every leftover letter | High, and they are **missing from `@` completion today** |

**Do not invent a new sigil, do not reuse `//` note-goto, and do not turn this into a second type-lead feature.** Type leads insert title text after a `#` marker. This feature picks a **destination**. Keep `@` as “where” ([[decisions:capture-sigils-say-where-what-how]]) and let a configured digit filter the candidate set.

## What the task commits to

From `~/bob/bob.md` `^album-nbook-prose-file-cmpl` (2026-12-09, in progress):

1. `@1` completes album note files, `@2` notebooks, `@3` prose notes.
2. Number-to-kind mapping is **configuration**, and Bryan’s bob config should use 1/2/3 as above.
3. Expansion of those menus can be **configured** to fire on the first unique character, matching **middle characters** when that is unambiguous, “similar to type leads, but more powerful.”
4. Chezmoi should enable that expansion.
5. Goal: expand the album, notebook, or prose note you are looking for much faster.
6. Worked example: `.1z` ≡ `@1sa` → `@sase_blog_zettel/`.

Sibling, same day: `^remove-trailing-space` wants the cursor directly after `/` on an album expansion, with the album’s record menu open. Live `capture-complete '@sase_blog_zettel'` already returns `replacement: "sase_blog_zettel/ "` (trailing space) plus `continuation.next_missing_field: true`. Kind-key album accepts should land on the no-space `/` form.

## Verified ground truth (2026-12-09)

Probed against the live vault (`BOB_DIR=~/bob`) and bob-cli / Bob Mac Capture / chezmoi checkouts opened this session.

### Inventory

- `bob capture-targets -f json`: **109** routes = 1 inbox + 17 areas + 45 projects + 38 notebooks + **8 records**. **Zero** routes start with a digit. **No `prose` kind.**
- Album record routes: `adventures/`, `eat/`, `movies/`, `podcasts/`, `sase_blog_zettel/`, `subscriptions/`, `tv/`, `word_of_the_day/`.
- `bob prose -f json`: **2** prose notes, both vault-root: `sase_blog_contents.md`, `word_of_day.md`.
- `bob capture-complete --cursor N '//'` `note_goto.listed`: **4130** living notes. `kind: note` (the leftover bucket that includes prose) is **701**. That catalog is the wrong domain for `@3`.

### `@` completion today

| Draft | Context | Candidates | Notes |
| --- | --- | ---: | --- |
| `@` | `route` | 109 | Full inventory |
| `@sa` | `route` | 38 | 35 projects, 2 notebooks, 1 album |
| `@1` | `route` | 1 | **Substring** hit on `sase_blog_v1_draft` (the `1` in `v1`) |
| `@1sa` / `@1z` | `route` | 0 | No route contains `1sa` / `1z` |
| `@sase_blog_zettel` | `route` | 1 | `replacement: "sase_blog_zettel/ "` + record continuation |
| `@sase_blog_contents` | `route` | **0** | Completer does not know this destination |
| `.1z` (pasted) | none | 0 | Item-start `.` → `@` alias requires an empty suffix at the caret; sequential `.` then `1z` is the live path |

Commit-time (dry-run) already accepts destinations the picker hides:

- `hello @sase_blog_contents` → `kind: task`, `ok: true`, `placement: appended`.
- `hello @sase_blog_contents#agent` → `kind: bullet`, section identity `3.6 Agent Workbench`.
- `note @git` → `kind: notebook_note`.
- `hello @sase_blog_zettel/` → refuses: a Zettel record still needs its required fields.

So `@3` is not a new write path. It is **picker coverage** for a destination capture already writes.

### Unique-character math (stems, case-folded)

**Albums.** Unique prefixes: `a` adventures, `e` eat, `m` movies, `p` podcasts, `sa` zettel, `su` subscriptions, `t` tv, `w` word_of_the_day. Unique single-letter infixes include `z`/`g`/`l` → `sase_blog_zettel`. The task example is exact.

**Notebooks.** Unique prefixes are often two or more characters (`dev_i` vs `dev_t`, `legacy_*` cluster of eleven). `vim` never becomes unique (`vim_plugins`). Unique stem infix letters: **one** (`w` → networking). Titles help a little (`neo` for “Neovim plugins”) and should be match keys; they do not remove the `vim` collision.

**Prose.** `s` → `sase_blog_contents`, `w` → `word_of_day`. One key.

### Machinery already on the wire

- Route ranking (`rank_route_targets`): prefix, then `project_name_aliases`, then substring. Query is the fragment after `@`; replacement range excludes the sigil (`@sa` → `replacement {start:1,end:3}`).
- `auto_apply` exists for `task_type`, `pomodoro_start_name`, `pomodoro_past_name` only ([[decisions:capture-expands-unique-type-prefixes]]). Uniqueness is **prefix-only**. Substring matches never trigger and never block. That rejection was correct for short type names (`#o` must not become `#chore`).
- Bob Mac Capture **refuses** `auto_apply` on `context: "route"` (`CaptureTypeExpansionContext` is a three-name whitelist; `testPlanRejectsStaleDraftsBadIndexesAndOtherContexts` encodes a route fixture that must not apply).
- Item-start `.` → `@` is a capture alias ([[glossary:capture-alias]]). `.eat/` in the glossary is sequential typing: `.` rewrites while the suffix is still blank, then the route is typed. `bob capture-rewrite --cursor 3 '.1z'` returns `changed: false`. The task’s `.1z` example is that sequential path, plus the existing alias, plus this feature.
- Chezmoi `home/dot_config/bob/config.yml` already has `capture.type_leads`. Older bob ignores unknown `capture` keys (comment in that file). The new keys can ship in chezmoi before the bob that understands them.
- Candidate `kind` on the Mac is a `String`. A new `"prose"` value decodes. Notebook rows already get a dedicated icon and badge.

### Governing decisions

- [[decisions:mac-capture-is-a-thin-client]] — bob authors replacements; the Mac applies bytes. JSON grows additively (`decodeIfPresent`).
- [[decisions:capture-expands-unique-type-prefixes]] — prefix uniqueness over a **configured closed vocabulary**. This feature needs a **sibling** decision for kind-filtered file menus; do not silently punch a substring hole in the type rule.
- [[decisions:capture-type-expansion-types-the-lead]] — type leads are title text on `#`. Destination expansion has no lead.
- [[decisions:capture-keystrokes-have-latency-budgets]] — name the `capture-complete` route lane; bench before/after; nothing per keystroke scales with the vault. Eight albums / 38 notebooks / 2 prose notes are a subset of the existing 109-route scan. Do not open the 4130-note `note_goto` catalog.
- [[decisions:capture-sigils-say-where-what-how]] — `@` still says where. The digit is a filter, not a fourth sigil. Commit matching stays exact: expansion writes the full route before submit.
- [[decisions:notebook-routes-write-notes]] — `@nb` already writes notes.
- [[decisions:prose-notes-are-owned-prose]] — prose notes are authored writing. Bare `@prose` currently files a **task**. This epic should not change that write rule; call it out as follow-up.
- [[decisions:bob-cli-releases-ride-a-daily-train]] — opt-in config is additive `feat(capture)`. No `Cargo.toml` / `CHANGELOG.md` edits. No grammar bump if the digit is stripped only in `capture-complete`.

## Critique

The plan is a good idea with one mistaken analogy and three underspecified edges.

**The analogy to type leads is too tight.** Type-lead research (`research:202611/capture_type_lead_words`, `research:202612/capture_type_auto_apply`) is about inserting a configured title word after a type marker. The “more powerful than type leads” clause in the task is really “more powerful than **unique-prefix `auto_apply`**”: allow a unique **infix** when the prefix rule does not fire. That is justified here because album stems are long and distinctive (`zettel`) and type names are short and dangerous (`CHORE` vs `#o`). Keep the two uniqueness rules in two decisions.

**Filtered menus do more work than auto-expand.** `@2` against 38 notebooks is already a huge win even when `vim` never auto-expands. Ship the filter first; auto-apply is a config flag on that menu, which is what the task already asked for.

**Infix uniqueness is almost empty for notebooks.** Only `w` is a unique stem letter. The `legacy_*` cluster shares most of the alphabet. Do not sell one-key notebook expansion as the common case. Prefix uniqueness plus title match keys is the notebook story; infix is a cheap extra that pays off on albums.

**`@1` as a raw route query is already taken.** Today it substring-matches `sase_blog_v1_draft`. The digit must be a **kind selector that is consumed**, not the first character of the route query. That is a requirement the task implied (`@1sa` means album + `sa`) and the live probe confirms.

**Prose notes are capture destinations at commit and ghosts at complete.** `@3` is the right trigger. Expanding to `@sase_blog_contents` is enough; do not also invent a new prose write mode in this epic.

**Mac work is mandatory.** bob-only `auto_apply` on `route` is a no-op in the current app. The whitelist must learn “route + `kind_filter`”, with zero debounce on that pair, reusing peel / submit-guard / Return-grace from type expansion.

**The trailing-space sibling is the album accept contract.** Kind-key album rows should replace with `stem/` (no trailing space), caret after `/`, `continuation.next_missing_field: true`. Fold `^remove-trailing-space` into the same accept path, or land it first on the same train.

## Requirement adjustments

Each row changes the stated requirements. These are the ones I would take.

| # | Request said | Adjusted to | Why |
| --- | --- | --- | --- |
| R1 | `@1` / `@2` / `@3` are the feature | Those numbers live **only** in config (`capture.route_kind_keys`). Bob has no built-in 1=album | The task already asked for config; other vaults must keep today’s `@1` substring behavior |
| R2 | `@1` completes “album note files” | Filter **album record routes** (`kind: record`, replacement `stem/`) | The example expands to `@sase_blog_zettel/`, which is the record route, and that is what capture writes |
| R3 | `@3` completes “prose note files” | Filter **vault-root prose notes** (`frontmatter_is_prose` / `[[article]]`), new candidate `kind: "prose"`, replacement `stem` with **no** trailing `/` | Prose notes are not in `capture-targets` today; `//` leftover `kind: note` is 701 files and would violate the latency decision |
| R4 | Immediate expansion “on the first unique character”, including middle characters | **Prefix-first, infix-second** uniqueness over match keys, behind `capture.route_kind_auto_apply` (chezmoi `true`) | Prefix `e` → `eat/` even though many albums contain `e`; infix `z` → zettel only when nothing prefixes `z`. Same conservative “exactly one” bar as types |
| R5 | “Similar to type leads” | Reuse `auto_apply` + peel + Mac arm. **No lead.** Overtype remaining **stem** letters after a *prefix* expansion | After `@1e` → `@eat/`, leftover `at` must not become the first record field. Infix `z` has empty overtype |
| R6 | (unstated) digit vs time / version tokens | A configured digit is a kind key only when the **next character is not a digit**. `@10` and `@10:00` stay ordinary route queries | Protects times and versioned names; `@1z` / `@1sa` still qualify |
| R7 | (unstated) `.1z` | Sequential `.` (alias to `@`) then `1z`. Do not rewrite a pasted `.1z` | Matches existing alias contract; `capture-rewrite '.1z'` is already a no-op |
| R8 | (unstated) match surface | Uniqueness keys = route stem, title, aliases | Notebook titles (`Neovim plugins`) are how Bryan looks for files; stems remain canonical replacements |
| R9 | Album expansion to `@sase_blog_zettel/` | Replacement **without** the current trailing space; caret after `/`; open the record field menu | Aligns with `^remove-trailing-space` and with `continuation` already on album rows |
| R10 | (unstated) prose after expand | Land on `@stem`. Do **not** auto-insert `#` | User may want `#section` (bullet) or a task, which already commits. Auto-`#` would pick a write mode this epic does not own |

**Follow-up, not this epic:** refuse or retarget bare tasks on prose notes ([[decisions:prose-notes-are-owned-prose]]). Dry-run `hello @sase_blog_contents` appending a task is pre-existing.

## Alternatives considered

| Approach | Verdict |
| --- | --- |
| New sigil (`@a` / `@n` / `@p`, or a dedicated `1`) | Reject. `@` already means where. `@a` collides with area prefix `abby`. Numbers are the requested chord |
| Kind-filtered `//1` note-goto | Reject. `//` lists 4130 notes; the example produces an `@route/`. Go To is a different product |
| Enable `auto_apply` on every `route` context | Reject. Mac currently blocks it, and uniqueness over 109 mixed routes would surprise (`e` → `eat/` while typing an area) |
| Put uniqueness in `capture-rewrite` | Reject. Rewrite is lexical except bounded notebook/album policy reads. Uniqueness needs the route inventory. Same resolution as the type-expansion epic |
| Fuzzy / subsequence matching (fzf) in v1 | Reject. Consecutive prefix-then-substring is teachable and matches the example. Subsequence can wait |
| Add prose rows to the unfiltered `@` menu | Reject. Two extra rows in 109 do not solve drowning; `@3` does |
| Hardcode 1/2/3 in bob | Reject. Config is the on-switch and the mapping |

I would **not** pick a different architecture. I would **sequence** it so the filtered menu ships even if auto-apply slips a train, and I would treat notebook one-key expansion as a bonus rather than the success criterion.

## Recommended solution

Two additive config keys, completion-lane uniqueness, Mac whitelist extension. `schema_version` stays 1. Grammar stays unchanged. Unconfigured vaults are byte-identical.

### Config (bob-cli + chezmoi)

```yaml
capture:
  route_kind_keys:
    1: album
    2: notebook
    3: prose
  route_kind_auto_apply: true
```

Parse like `capture.type_leads`: independent, warning-bounded, skip bad entries. Allowed kinds: `album`, `notebook`, `prose`. Allowed keys: single digits `1`–`9`. Duplicate digit or duplicate kind: skip the later one with a warning. Missing mapping: `@N` is today’s route query. Older bob ignores the keys.

Chezmoi enables both keys next to the existing `type_leads` block.

### Completion rule (bob is the authority)

On `CompletionContext::Route`, if the fragment after `@` is `D` + `Q` where `D` is a configured kind digit and the next character of the token is not a digit:

1. Set additive `kind_filter: "album"|"notebook"|"prose"`.
2. Restrict candidates:
   - `album` → existing record routes (slash stems).
   - `notebook` → existing notebook routes.
   - `prose` → vault-root notes whose frontmatter is prose/article, from the same snapshot `capture-targets` already holds. Do not walk `note_goto`.
3. Rank inside that set with today’s prefix / alias / substring order, matching **stem, title, and aliases**.
4. Replacement range still covers the whole fragment (`1z` in `@1z`), so applying a row yields `@sase_blog_zettel/`, never `@1sase_blog_zettel/`.
5. Empty `Q` (`@1`): show the filtered menu. No `auto_apply`.
6. If `route_kind_auto_apply` is true and `Q` is nonempty, unquoted, and unescaped:
   - **Prefix-first:** exactly one candidate has a match key that starts with `Q` → `auto_apply` that row.
   - **Infix-second:** no prefix hit, and exactly one candidate has a match key that contains `Q` as a consecutive substring → `auto_apply` that row.
   - Re-parse the row’s replacement: same route field, no new diagnostic, draft actually changes.
7. `accelerator` on each eligible row: shortest `Q` that would auto-apply it (prefix preferred).
8. `overtype`: remaining stem (plus `/` on albums) after a prefix `Q`; `null` on infix.
9. `peel`: fragment minus the last character before the caret (`1` after `@1z`, `1s` after `@1sa`).
10. Album row replacement: `stem/` with **no** trailing space; `continuation` caret after `/`, `next_missing_field: true`.
11. Notebook / prose replacement: `stem`, caret after the stem.
12. Shell completion omits `auto_apply`. A filtered menu in shell is optional and not required for v1.
13. Submit of unexpanded `@1z` still looks up route `1z` and refuses. The Mac submit-guard (already built for types) must resolve in-flight expansion first.

![Kind-key auto-apply eligibility](capture_route_kind_keys__grk_assets/kind_key_apply_rule.png)

_A configured digit with a nonempty query offers `auto_apply` only when prefix-or-infix uniqueness and a safe re-parse both hold; every other branch keeps the filtered menu._

Measured: 532 × 808 px, fit 100%.

![Today `@sa` versus proposed `@1sa`](capture_route_kind_keys__grk_assets/today_vs_kind_keys.png)

_Plain `@sa` returns 38 mixed routes. A configured album digit plus query `sa` uniquely prefixes `sase_blog_zettel/`._

Measured: 657 × 728 px, fit 99.4%.

### Mac (bob-mac-capture)

- Decode additive `kind_filter` on `CaptureCompletionResponse`.
- Treat `context == "route" && kind_filter != nil` as an expansion context. Keep bare `route` rejected (existing test stays).
- Zero-debounce analysis for one live typed character at a collapsed caret in that pair, same as types.
- Reuse `CaptureTypeExpansionPlan`, peel, ⌘Z suppression, Return-grace, in-flight submit guard.
- Absorb `overtype` on kind-key expansions (stem remainder), like `=` / `x=`, because the next legal characters are still the route.
- Underline `accelerator` on route rows (infix: underline the matching span in the stem).
- Notebook presentation already special-cases `kind == "notebook"`. Add a prose icon/badge; unknown kinds already fall through to `badges = [kind]`.
- Gate with exact-SHA macOS CI after push.

### Docs and memory

- `docs/capture.md` route completion: kind keys, uniqueness, peel, `.` sequential example.
- `docs/reference/configuration.md` `capture` table.
- Mac `docs/capture-panel.md` / `keyboard.md` / `protocol.md`.
- New decision, via `/sase_memory_write` when implementing: **kind-filtered `@` completion with prefix-then-infix `auto_apply`**. Link `mac-capture-is-a-thin-client`, `capture-expands-unique-type-prefixes` (sibling, types stay prefix-only), `capture-sigils-say-where-what-how`, `capture-keystrokes-have-latency-budgets`.
- Lane cost in the plan: `capture-complete` route keystroke. Domain is a subset of today’s scan; prose adds two snapshot facts, not a vault walk. Bench `@`, `@1`, `@1z` before and after.

### Phases (daily train)

1. **`kind-filter-menus` (bob-cli).** Config parse, digit stripping, filtered `route` responses, `kind_filter`, prose candidates, album replacement without trailing space on these accepts. Menus work with an older Mac.
2. **`kind-filter-auto-apply` (bob-cli).** Uniqueness, `auto_apply`, `accelerator`, `overtype`, re-parse, tests in the table below.
3. **`mac-kind-filter-apply` (bob-mac-capture).** Whitelist, debounce, arm, overtype, chrome. Depends on (2).
4. **`chezmoi-kind-keys`.** Both config keys. Can land with (1); auto-apply is inert until (2)+(3).

Version skew: older app + newer bob still shows the filtered `@1` menu and ignores `auto_apply`. Newer app + older bob sees no `kind_filter` and never expands. Chezmoi keys are ignored until bob learns them.

### Worked examples (phase 2 tests)

Vocabulary = live albums / notebooks / prose. Caret at end. Config as in chezmoi.

| Draft | Result |
| --- | --- |
| `@1` | Album menu (8). No `auto_apply` |
| `@1z` | `@sase_blog_zettel/`; peel `1`; overtype null; record continuation |
| `@1sa` | same row; peel `1s`; overtype `se_blog_zettel/` |
| `@1e` | `@eat/`; overtype `at/` |
| `@1s` | Menu: zettel + subscriptions |
| `@1` with no config | `sase_blog_v1_draft` substring, today |
| `@10` with config | Ordinary query `10`, not kind-filtered |
| `@2r` | `@rust` |
| `@2vim` | Menu: `vim` and `vim_plugins` |
| `@3s` | `@sase_blog_contents` |
| `@3w` | `@word_of_day` |
| `#f` | Unchanged type expansion |
| pasted `.1z` | Literal; no alias, no kind key |

## Risks

- **Fast `.` then `1z`.** The item-start alias already holds later keys until rewrite answers. Keep that hold; do not add a second grammar path for `.1`.
- **Overtype vs record fields.** Missing overtype after `@1e` → `@eat/` silently types `at` into the first zettel/restaurant field. Treat overtype as required for prefix expansions.
- **Notebook disappointment.** Users expecting `.2x` to always fire will hit `legacy_*` and `vim`. Accelerators in the menu teach the real prefixes.
- **Prose as tasks.** `@3s` then Return currently appends a task to a prose note. Document it; do not silently switch to bullets.
- **Vocabulary drift.** Adding an album whose stem starts with `e` kills one-key `eat`. Fails safe to the menu, same as adding `REVIEW` kills `#r`.
- **Latency.** Must not consult `note_goto`. State the lane in the implementation plan and bench `@1` / `@1z` on the Mac.

## Sources

- Vault task `~/bob/bob.md ^album-nbook-prose-file-cmpl` and sibling `^remove-trailing-space`.
- Live probes this session: `bob capture-targets -f json`; `bob capture-complete -f json --cursor …` for `@`, `@1`, `@1sa`, `@1z`, `@sa`, `@sase_blog_zettel`, `@sase_blog_contents`, `@sase_blog_contents#agent`, `//`, `.1z`; `bob capture --dry-run -f json` for prose / notebook / album; `bob prose -f json`; `bob capture-rewrite --cursor 3 -f json '.1z'`.
- bob-cli: `src/native/capture_complete/{auto_apply,candidates,engine,model}.rs`, `src/native/capture_targets.rs`, `src/native/capture_language/{completion,rewrite}.rs`, `src/native/config/capture.rs`, `src/native/note_catalog/mod.rs`, `docs/capture.md`, `docs/reference/configuration.md`, `docs/prose.md`.
- Bob Mac Capture: `Sources/CaptureCore/CaptureTypeExpansion.swift`, `CompletionRowContent.swift`; `Tests/CaptureCoreTests/CaptureTypeExpansionTests.swift`.
- Chezmoi: `home/dot_config/bob/config.yml` `capture:` block.
- Decisions read: `mac-capture-is-a-thin-client`, `capture-expands-unique-type-prefixes`, `capture-type-expansion-types-the-lead`, `capture-keystrokes-have-latency-budgets`, `capture-sigils-say-where-what-how`, `notebook-routes-write-notes`, `prose-notes-are-owned-prose`, `bob-cli-releases-ride-a-daily-train`.
- Prior research (unrelated swarm, type expansion): `research:202612/capture_type_auto_apply/capture_type_auto_apply.md`, `plan:202612/capture_type_unique_prefix_expansion.md`.
- Glossary: Capture, Capture Panel, Capture Alias, Album Note, Notebook, Prose Note.

## Open choices for Bryan

These do not block the design above. My defaults are in parentheses.

1. After a prose expansion, leave `@stem` (recommended) or also open `#` section completion.
2. Fold `^remove-trailing-space` into the album accept path (recommended) or keep it a separate train that this work depends on.
3. Notebook match keys include titles (recommended) or stems only.
