# Walking tracks: intra-group record order

- **Researcher:** grk
- **Date:** 2026-12-06
- **Swarm suffix:** `__grk`
- **Question:** How should Bob implement `sase#^walking-tracks` so `]n`, tracks, the `[!records]` index, and PDF editions can follow pedagogical order inside a group? Is the filed plan a good idea, and what should change?
- **Peer reports:** not consulted (per swarm instructions).
- **Input material:** vault task `sase#^walking-tracks`; highlight `ref/chat/sase_blog_zettel_claims_review#^h-ee8d79bbc9ee` and its source; album `sase_blog_zettel.md` (72 records, `walk_by: section`); track `sase_blog_zettel/tracks/section/what/turn.md`; prose `sase_blog_contents.md`; live `bob albums list -f json` (8 albums, 3 with `walk_by`); `docs/records.md` Record walk; `src/native/albums/{walk,grouping,mod,report,tracks}.rs`; `src/native/highlights_ref/note_snapshot/album.rs`; glossary Album Track, Album Subtrack, Link Walk, Record Note; decisions `album-tracks-are-stored-projections`, `album-subtracks-nest-by-choice-parent`, `album-fields-carry-descriptions`, `tree-notes-walk-sibling-rings`; prior research `research:202612/album_reading_editions/album_reading_editions.md`.

Figures rendered with mermaid-cli 12.0.0 under the Highlights PDF config (DejaVu Sans, `securityLevel: strict`).

| Figure | SVG size | Fit |
| --- | ---: | ---: |
| Shared member order | 803.629 × 294 px | 81.2% |
| Encoding decision | 761.59 × 736 px | 85.7% |

## Bottom line

**Build the product. Reject the dict.**

The hole is real: `walk_by: section` already groups the zettel ring by outline, then **hardcodes title order inside each group**. That is why the Turn track opens on *Agent Hijack*, why *Turn, Session, Clan, Tribe* is last in its own chapter, and why `sase_blog_contents.md` inherited hijack-before-single-turn. Eat (107 restaurants) and adventures (28) want that title order. Zettel does not.

The filed plan — “let `walk_by` accept a dict that specifies the sorting strategy” — names the right *knob* and the wrong *shape*. `walk_by` is a string in YAML, in `AlbumDeclaration`, in `walk_by.set`, in the schema fingerprint, and in `schema_version: 1` JSON (`"walk_by": "section"`). A mapping is already `FrontmatterSelector::Invalid`. Overloading it is a JSON contract break marked `!`, for a need that sibling keys already express.

**Recommended solution in one paragraph:** Keep `walk_by` as the grouping field. Add additive `walk_sort: title | created | explicit` (absent = `title`) and, when `explicit`, an album-owned `walk_order` map of choice value → stem list. One comparator replaces every `title_order` call that builds the canonical member sequence, so walk lines, `[!records]`, stored tracks, and PDF editions stay one ring (`decisions:album-subtracks-nest-by-choice-parent`). Configure `sase_blog_zettel` as the first explicit album. Do not author track pages. Do not put sequence numbers on records. Do not generate `sase_blog_contents.md`. Reorder the contents links in parallel; that edit does not wait on code.

## The filed plan

From `~/bob/sase.md` `^walking-tracks` (created 2026-12-06), inspired by the claims-review highlight:

> Add support for configuring walking by the order that records are defined in a track/group!
>
> - We should allow `walk_by` to accept a dict that specifies the sorting strategy used for records all within the same group.
> - The `sase_blog_zettel` album should be configured as our first use-case for this.

The highlight that minted the task (`^h-ee8d79bbc9ee`):

> The alphabetical walk-order trap (gem): `walk_by: section` sorts records alphabetically within each section, and `sase_blog_contents.md` inherited that order (hijack before single-turn; the taxonomy record last in its own section; gates reversed). Sequence every link in the contents file by pedagogy, not alphabet.
>
> Comment: `#task Add support for walking tracks by pedagogy!`

So the *intent* is pedagogy. The *mechanism* in the task is a `walk_by` dict plus “the order records are defined in a track/group.” Those two mechanism phrases do not yet name a source of truth, and they fight the current contract.

## What is actually broken today

Verified against live JSON (`bob albums list -f json`, 2026-12-06) and source.

**Grouping works. Intra-group sort does not, for a manuscript.**

`walk_by: section` plus `index_group_by: section` already put the 72 zettels into the outline pre-order of the `section` choices (intro → what → macros → … → close). Each occupied choice is a walk group. Inside a group, `project_walk_with_outline` sorts with `title_order` (`walk.rs`): lowercase title, then vault path (`grouping.rs`). The same comparator fills `[!records]` (`finish_group`), track membership (`tracks.rs` uses `album_walk_order`), and PDF editions (`highlights_ref/note_snapshot/album.rs` calls `album_walk_order`).

Live Turn group: 8 records, **head = `agent_hijack`**. The stored track `sase_blog_zettel/tracks/section/what/turn.md` is a chapter in that same order:

| Track H2 (today, alphabetical) | Added |
| --- | --- |
| Agent Hijack | 2026-12-04 |
| Agents Are Single-Turn | 2026-12-03 |
| Finalizers | 2026-11-22 |
| Implemented Before the Codex App | 2026-11-29 |
| Multi-provider Swarms | 2026-11-22 |
| Subagents Are Not Enough | 2026-12-03 |
| The Fork Macro | 2026-12-04 |
| Turn, Session, Clan, Tribe | 2026-12-04 |

The claims review asked for the opposite pedagogy: teach the taxonomy and single-turn *before* hijack; do not leave the taxonomy record last. Created-date order is also wrong (Finalizers and Multi-provider Swarms are the oldest). **No inferred strategy produces the manuscript order.** Pedagogy is authored.

Gates and Close show the same trap. Walk group `gate` heads at `a_gate_is_an_or_of_ands`. Walk group `close` heads at `optimal_experience_not_optimal_performance`, while the review’s close sequence is `swes_only_build_factories_now` → `tree_shaker_not_a_jelly_maker` → `out_of_tokens`.

`sase_blog_contents.md` §1.4 copies the Turn index: Hijack, then Single-Turn, with the taxonomy last. The 2026-12-05 “Reconcile `sase_blog_contents`” pass made the prose match the album. The album is the trap.

**Eat must keep title order.** Three of eight albums set `walk_by`: `eat` (107, `category`), `adventures` (28, `category`), `sase_blog_zettel` (72, `section`). Eat’s coffee head is `787_coffee`. A restaurant directory that walked in capture order or a hand playlist would be worse than A–Z. Default `title` is load-bearing.

**“Defined in a track/group” is circular if the track is the source.** Tracks are stored, Bob-owned, read-only projections (`decisions:album-tracks-are-stored-projections`). Their member order *is* `album_walk_order`. Authoring order by editing `turn.md` reopens that decision and fights the page’s own teaching line: “edit the zettels, not this page.”

![Today walk, index, tracks, and PDF editions all hardcode title order inside a walk_by group. The proposal keeps grouping on walk_by and routes every consumer through one walk_sort comparator.](walking_tracks__grk_assets/shared_order.png)

*Today (left) `title_order` is hardcoded. Proposed (right) `walk_sort` is the one intra-group comparator those four surfaces already share.*

## Critique of the plan

**The product idea is good.** Bryan already has three linear readings of the same album — `]n`, the generated index, the track chapter — and a fourth in the album edition PDF (`research:202612/album_reading_editions`). They agree today because they share title order. Pedagogy needs them to keep agreeing, on a *different* intra-group comparator. Configuring `sase_blog_zettel` first is the right acceptance test: it is the only live album whose groups are chapters of an argument.

**A dict `walk_by` is the wrong packaging.** Current decoder (`frontmatter_selector` in `albums/mod.rs`): only a non-empty single-line string is `Valid`; a mapping is `Invalid` and falls back to flat title order with `album_walk_by_invalid`. JSON reports `walk_by` as a field key or `null` (`docs/records.md`, `AlbumReportEntry`). `walk_by.set` takes `"field": "section" | null` and restores a scalar YAML span at `key_path: walk_by`. The schema fingerprint hashes “the effective `walk_by` key.” Plugins and `record_walk_groups_v1` clients already treat it as a grouping field, not a policy object. Sibling keys are the house style: `walk_by`, `index_group_by`, `index_by`, `index_facets`, `tracks`.

**“Sorting strategy” is incomplete without an authored list.** `title` is today. `created` is cheap (`GroupingRecord.created` already exists) and still fails the Turn table above. `field:` / `seq:` numbers on each record put album-specific pedagogy on the zettel, churn every insert, and show up on the Record Card (`decisions:album-fields-carry-descriptions` would also demand a field description). Only an explicit stem list encodes “hijack after single-turn.”

**The plan is walk-shaped and the bug is projection-shaped.** Changing only `walk.rs` would make `]n` pedagogical while `[!records]`, track chapters, and the Highlights booklet stayed alphabetical — the exact inheritance path that poisoned `sase_blog_contents.md`. `decisions:album-subtracks-nest-by-choice-parent` already claims one outline for tracks, record order, indexes, and PDF editions. Intra-group sort belongs in that same shared sequence.

**The blog’s immediate pain is a contents edit.** Sequencing `sase_blog_contents.md` by pedagogy does not require a CLI change. The feature is still justified: without it, the next reconcile-from-album pass will copy the trap again, and the Turn track / PDF booklet will keep teaching Hijack first.

**Outline order is a different knob, already shipped.** The review also wanted Turn/Gates before Macros. That is *inter-group* order, owned by `section` choice YAML / `choice.move`. Today `macros` is declared before `turn`, so the walk visits Prompt language before Turn. `walk_sort` must not pretend to fix that.

![Authored pedagogy belongs on the album. A dict walk_by breaks the JSON string contract; sibling walk_sort and walk_order keys keep grouping unchanged.](walking_tracks__grk_assets/encoding.png)

*Eat keeps title order. Zettel needs an album-owned list. Putting that list on records or on generated tracks picks the wrong owner. A dict `walk_by` is a contract break; sibling keys are not.*

## Alternatives

| Approach | Verdict |
| --- | --- |
| Dict `walk_by: {field, sort}` as filed | Reject for v1. Same knob, breaking type. `frontmatter_selector`, `walk_by.set` restore spans, fingerprint, and JSON all assume a string. |
| Sibling `walk_sort` + `walk_order` | **Take.** Additive YAML and JSON. Grouping field unchanged. Matches `index_group_by`. |
| Integer / fractional `seq` field on each record | Reject as the pedagogy store. Wrong owner (album-specific order on a reusable claim). Insert churn. Capture must mint a default. Optional later as `walk_sort: field` for ratings, not this task. |
| Author order by editing track pages | Reject. Reopens `decisions:album-tracks-are-stored-projections`. Circular: tracks already consume `album_walk_order`. |
| Use `sase_blog_contents.md` link order as the walk source | Reject. Authored prose must not drive the record ring. The album is the collection; the contents file is the post. |
| `created` / stem / path as the only new strategies | Insufficient. Turn’s created dates and titles both disagree with the review. |
| Reorder contents only, skip the feature | Fixes the post once. Leaves tracks, `]n`, index, and the PDF booklet alphabetical. Drift on the next album reconcile. Do the contents edit *and* the feature. |
| YAML sugar later: `walk_by` mapping that still *reports* a string | Possible after v1. Do not start there; the span/restore machinery is scalar. |

## Requirement adjustments (called out)

These keep the request. Each one changes the prompt as written.

**ADJ-1 — Intra-group sort is shared member order, not a walk-only flag.** Walk lines, `[!records]` (when `index_group_by` names the same field, as zettel does), stored tracks, and album PDF editions already share `album_walk_order` / `title_order`. The new comparator plugs into that pipeline. A walk-only change would re-create the contents-inheritance bug.

**ADJ-2 — `walk_by` stays a string.** Do not accept a dict. Add `walk_sort` and `walk_order` beside it, the same way `index_group_by` sits beside `walk_by`. JSON `walk_by` remains a field key or `null`. No `!` contract break. Add capability `record_walk_sort_v1`.

**ADJ-3 — Closed strategies: `title` (default), `created`, `explicit`.** Absent `walk_sort` is `title`, so eat and adventures keep today’s bytes and fingerprint. Invalid values warn and fall back to `title`, matching invalid `walk_by`. Defer `field:` / direction / multi-key `ORDER BY` (eat-by-visited is a later album, not this task).

**ADJ-4 — Explicit order is an album-owned per-group stem list, not “whatever the track file happens to contain.”** `walk_order` keys are choice values of the `walk_by` field. Values are record stems in pedagogical order. This is the non-circular reading of “defined in a track/group”: the group (choice) names its sequence on the album, and the track *projects* that sequence.

**ADJ-5 — Lists are partial.** A group with no `walk_order` entry keeps `title`. Stems not in the list append by `title` after the listed members (new captures land at the end of the group). Unknown stems, duplicates, and stems whose live `walk_by` value is a different group warn and are ignored — **the list never moves membership**. That is how Close can list `out_of_tokens` without accidentally filing `optimal_experience` into another section.

**ADJ-6 — Do not generate or lock `sase_blog_contents.md`.** The contents file is authored prose. After the album ring is pedagogical, a human (or a later agent) re-sequences its `→` links. The album must not grow a publish compiler (`research:202612/album_reading_editions` already rejected that).

**ADJ-7 — Do not author tracks.** `bob albums sync` remains the only writer. Pedagogy in, projection out.

**ADJ-8 — `walk_sort` does not reorder groups.** Inter-group order stays outline pre-order / declared choice order. If Bryan accepts “Turn before Macros,” that is a `choice.move` on `section`, already implemented.

**ADJ-9 — `walk_sort` does not change section membership.** Moving `optimal_experience_not_optimal_performance` out of Close is a record field edit, not a sort. Call that out in the zettel config notes; do not hide it inside `walk_order`.

**ADJ-10 — YAML-first writer, like `index_group_by`.** v1 has no `walk_sort.set` / `walk_order.set` op. `walk_by.set` stays as it is. Schema Card drag-reorder is a follow-up, not the acceptance test. Bryan can ship zettel’s lists in the album note.

**ADJ-11 — First use-case is incremental.** Configure `sase_blog_zettel` with `walk_sort: explicit` and lists for the trap groups first (Turn, Gates, Close, then What-own if wanted). Unlisted groups stay alphabetical. Do not block the feature on a perfect 72-stem playlist.

**ADJ-12 — One sync commit may rewrite up to 72 walk lines plus tracks and the index.** That matches the documented “whole-album regroup” bound (`docs/records.md` churn: up to M). Steady state after that is quiet. Notes-only edits still rewrite 0 walk lines.

## Recommended design

### YAML (zettel)

```yaml
walk_by: section
index_group_by: section
walk_sort: explicit
walk_order:
  turn:
    - turn_session_clan_tribe
    - agents_are_single_turn
    - finalizers
    - subagents_are_not_enough
    - the_fork_macro
    - multi_provider_swarms
    - agent_hijack
    - implemented_before_the_codex_app
  gate:
    - plan_mode_is_a_gate
    - a_gate_is_an_or_of_ands
    - a_gate_never_blocks_an_agent
    - gate_answers_carry_inputs
    - plan_gates_have_five_outcomes
  close:
    - swes_only_build_factories_now
    - tree_shaker_not_a_jelly_maker
    - out_of_tokens
```

The Turn / Gates / Close stems above are a **seed from the claims review**, not the editorial last word. Bryan should edit them. Close’s fourth record, `optimal_experience_not_optimal_performance`, stays alphabetical-at-end of Close until its `section` changes — listing it in another group would warn, not move it.

Eat and adventures omit both new keys.

### Semantics

1. Group as today: `walk_by` field, outline pre-order, skip empty choices, trailing ⚠️ needs-group.
2. Order members inside each group with `walk_sort`:
   - `title` — current `title_order`.
   - `created` — oldest first, missing `created` last, `title_order` as tiebreak.
   - `explicit` — stems in that group’s `walk_order` list, then leftover members by `title`.
3. Ungrouped albums (`walk_by` unset) honoring `walk_sort: created | explicit` use the same comparator on the flat ring (`title_ring` in `walk.rs`, ungrouped path in `grouping.rs`).
4. `]N` group heads become the first record *after* this sort. That is the point: Turn’s head becomes the taxonomy or single-turn, not Hijack.

### Code (one comparator)

Replace the hardcoded `sort_by(title_order)` sites that define canonical member sequence:

- `walk.rs` — `project_walk_with_outline` (occupied buckets and needs), `title_ring`
- `grouping.rs` — `finish_group`, `build_subgroups`, ungrouped fallback
- `highlights_ref/note_snapshot/album.rs` — ungrouped `edition_order` fallback that still calls `title_order` directly

Tracks already consume `album_walk_order`; they follow for free.

Parse `walk_sort` / `walk_order` next to `walk_by` in `AlbumDeclaration`. Do not overload `frontmatter_selector` (it is a field-name decoder). Invalid `walk_sort` / malformed `walk_order` warn and fall back; they do not hold the album.

Fingerprint: hash effective `walk_sort` and the canonical `walk_order` map when present. Albums that omit both keys keep today’s fingerprint (same rule as unset `walk_by`).

JSON (`schema_version: 1`), additive:

- `walk_sort`: `"title" | "created" | "explicit" | null`
- `walk_order`: object or `null`
- `capabilities`: append `"record_walk_sort_v1"`
- `walk_by` unchanged

Clients that ignore unknown keys keep working. Clients that paint `walk.order` and group `head` automatically show the new ring after sync.

Docs: `docs/records.md` Record walk and Schema; `docs/reference/vault-format.md` album notes; glossary Record Note / Link Walk one-liners. User-visible help for `walk_by.set` does not change.

Tests: extend `tests/fixtures/record_walk/vectors.json` with an explicit intra-group case (Turn-shaped: hijack vs single-turn vs taxonomy); a partial list (unlisted member appends); a mismatch stem (warn, ignore); `created` vs `title` on equal titles; dict `walk_by` still invalid. Sync tests: zettel-shaped fixture replans walk lines, index, and track H2 order together.

### Acceptance on the live album

After config + `bob albums sync`:

- `bob albums list -f json` → `walk_by == "section"`, `walk_sort == "explicit"`, Turn `head.stem` is the first listed Turn stem, `walk.order` is no longer title order inside Turn/Gates/Close.
- `sase_blog_zettel/tracks/section/what/turn.md` H2 sequence matches that list.
- `[!records]` Turn / Gates / Close bullets match.
- `]n` from `agents_are_single_turn` does not walk into Hijack as the previous sibling.
- Eat’s coffee head remains `787_coffee`.
- A second sync is a byte-identical no-op.

Then, separately, re-sequence the `→` links in `sase_blog_contents.md` to match. That is editorial, not a sync.

## Would I take a different approach?

Yes, in three ways the filed task does not say:

1. **Sibling keys, not a dict `walk_by`.** Same power, additive contract, one decoder left intact.
2. **Shared comparator, not walk-only.** The bug the highlight named was contents *inheriting* album order. Fix the shared sequence or the inheritance stays poisonous.
3. **Two clocks.** Reorder `sase_blog_contents.md` now (Phase 0, no release). Ship `walk_sort` / `walk_order` so the album cannot teach the trap again (Phase 1, this task). Schema Card reorder UI later (Phase 2).

I would still implement this before inventing a new “playlist” note type, a seq field, or track write-back. The album note is already the schema home. A per-group stem list is the smallest authored object that tracks can project.

## Risks

- **Editorial lists go stale on rename.** `walk_order` keys off stems. A record stem change needs a list edit (warn on unknown stems). Rare for this album.
- **First apply is noisy git.** Up to 72 walk lines + track bodies + index. One scoped `albums: sync` commit. Document it; do not drip-rewrite.
- **Partial lists surprise.** A new zettel captured into Turn lands at the end until Bryan inserts it. That is the right default; the Schema Card follow-up is how it becomes pleasant.
- **Fingerprint / undo.** Restoring a `walk_by.set` inverse must not drop `walk_sort`. Because we are not stuffing sort into `walk_by`, it will not.

## Follow-ups (not this task)

- Schema Card or Album Card: reorder records in the current `walk_by` group, writing `walk_order`.
- `walk_sort: field` + optional direction (eat by `visited` desc).
- YAML sugar that *accepts* a mapping `walk_by` but still *emits* a string in JSON — only after span restore can represent it.
- `choice.move` of `turn` / `gate` before `macros` if Bryan takes the review’s inter-group structure.
- Moving `optimal_experience_not_optimal_performance` out of Close (record `section` edit).

## Recommended solution

Implement additive `walk_sort` and `walk_order` on the album note; keep `walk_by` a grouping-field string; drive walk, index, tracks, and PDF editions from one comparator; configure `sase_blog_zettel` with explicit lists for the trap groups; reorder `sase_blog_contents.md` as a parallel editorial pass. Do not accept a dict `walk_by`. Do not author tracks. Do not store pedagogy on each record.
