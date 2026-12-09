# Record-to-record capture refs should use `+stem`, not `#stem`

Researcher: `grk`. Independent swarm report. Do not treat this as the synthesis.

- **Question:** bob-cli-w9 implements same-album record links as `#stem` with `/` as the alias. Bryan killed those agents because `#` at the start of a capture bullet already names a drawer, and on a record that drawer should pick the H2 that receives the new note. His first thought is to keep the w9 design but swap `#`/`/` for `+`/`,`. Is that a good idea? What is the best single character? How should a successor epic supersede bob-cli-w9?
- **Evidence:** `plan:202612/record_links.md`; `research:202612/record_links/record_links__final.md`; `glossary:Capture Alias`, `glossary:Task Drawer`, `glossary:Record Note`, `glossary:Capture`; `decisions:capture-bullets-mirror-the-task-block`, `decisions:drawers-keep-their-names`, `decisions:capture-sigils-say-where-what-how`, `decisions:mac-capture-is-a-thin-client`, `decisions:capture-keystrokes-have-latency-budgets`, `decisions:bob-cli-releases-ride-a-daily-train`; `docs/capture.md` Record notes and Sigil alias; `docs/records.md` whole-bold `##` groups; `docs/completion.md` bullet-start `#`; `docs/reference/capture-syntax.md` overloaded `+` / `,` / `#`; bob-cli `src/native/capture_language/{record.rs,tokens.rs,drawer_bullet.rs,rewrite.rs,completion.rs}` (workspace `c3340e04`, `GRAMMAR_REVISION` 43); live `bob 0.8.0` `capture-parse` / `capture-complete` / `capture-rewrite` against `~/bob`; vault scan of `sase_blog_zettel` (74), `eat` (107), `podcasts` (15).
- **Date of evidence:** 2026-12-09.
- **Peer reports:** not consulted (per swarm instructions).
- **Figures:** Mermaid CLI `@mermaid-js/mermaid-cli@12.0.0`, PDF-mirroring config, DejaVu Sans.

| Figure | Size | Fit |
| --- | --- | --- |
| Sigil routing | 439.484 × 740 px | 100.0% |
| Hash collision | 503.219 × 500 px | 100.0% |

## Bottom line

**Ship the Links cabinet and the derived Record Link index. Do not ship `#stem`.** Bryan is right that `#` is already the drawer/section key, and the live grammar proves it: on a real zettel update, `- #` opens `context: drawer` and `/` at that caret expands to `#` (`alias id: hash_menu`). The primary “link this sibling” gesture is a first-level note that is *only* the sibling. That caret is exactly the drawer shortcut. Those two meanings cannot share `#`.

**The best single character is `+`, with `,` as its alias.** That is Bryan’s first thought, and the live grammar already agrees with it more than `#` ever did:

- `,` already rewrites to `+` on a record bullet (`alias id: parent_task`). There is no new alias key to invent.
- `- +` and `word +` already open a menu (`context: task_parent`, 605 rows). Commit then refuses with `record_marker_unsupported`. Reclaiming that slot is the same class of fix w9 wanted for `#`, without stealing the drawer key.
- `+stem` currently cannot succeed on a record, so the `!` does not silently rewrite notes that already capture. `#word` currently *does* succeed as a tag.

**This is still a good idea.** The vault already wants same-album links (hand-typed `[[sase_blog_zettel/…]]` on the zettel album; eat `## Source` / `## Notes` split). The stored form should stay an ordinary titled wikilink. Inbound should stay derived. The w9 plugin phases survive. Only the capture spelling changes.

**I would not keep `#` with position disambiguation** (bullet-start `#` = section, after-space `#` = ref). That still blocks the one-token note `- #stem`, which is the gesture this feature is for.

## Critique of the plan

### The original `#stem` plan (bob-cli-w9)

The approved epic `plan:202612/record_links.md` (bead `bob-cli-w9`) is the right *product*: compact capture spelling, exact-or-refuse, album-scoped menu, commit expands to `[[<album>/<stem>|<Title>]]`, a render-time Links cabinet, walk footer renamed to Walk. The original research (`research:202612/record_links/record_links__final.md`) correctly rejected stored hashes, `~` relations, writing `LINKS` lines, and vault-wide `[[` as the v1 path.

Its load-bearing mistake is the claim that `#` is free on record items because `#TYPE` is invalid there. That is only true of *trailing configured types*. Live on grammar 43, installed `bob 0.8.0`, draft `@sase_blog_zettel/sase_is_many_abstractions`:

| Caret | `capture-complete` | `capture-rewrite` | Commit |
| --- | --- | --- | --- |
| `- #` | `context: drawer` (Notes, Future Work, Motivation, Project Notes; `route: mac_inbox`) | `/` → `#` (`hash_menu`) | `- #plan_mode_is_a_gate` parses as a note (literal tag), `needs: record_field` |
| `- complements #` | `context: task_type` | `/` → `#` (`hash_menu`) | non-type `#word` is a silent tag |
| `- +` | `context: task_parent` (605 tasks) | `,` → `+` (`parent_task`) | `record_marker_unsupported` |
| `- complements +` | `context: task_parent` | `,` → `+` (`parent_task`) | `record_marker_unsupported` |

Two traps, not one. w9 only named the type-menu trap. The drawer trap is the one Bryan killed the agents for, and it is the one that occupies the primary gesture.

`DrawerBulletTarget` in `drawer_bullet.rs` lists new tasks, project notes, and note-less `@route+id`. It does not list records. Completion still opens a *task* drawer catalog on a record item, aimed at `mac_inbox`, because the drawer probe does not pass a record policy. Meanwhile the record writer already turns a whole-bold first-level container into a `##` group (`docs/records.md`, grammar 30). Bryan’s “should” is the missing connection: `- #` on a record ought to complete that record’s H2s (`## Notes`, `## Source`, `## Draft`, new section), not Future Work on the inbox.

![What do # and + do on a record capture item?](sigil_routing.svg)

*Today `#` and `+` both open the wrong menus on a record item. The successor keeps `#` as place-inside-this-note and reclaims `+` as name-a-sibling.*

![Why can a first-level - #stem not be a record link?](hash_collision.svg)

*A first-level bullet that starts with `#stem` is already the drawer shortcut. The compact record-ref token needs a different character so that gesture can stay a one-line note.*

w9 phase `record-ref-grammar` would claim `RecordRef` “when the caret is on a `#` token in note text.” That includes `- #`. Shipping it would permanently occupy the section key on records. That is a worse language than what Bryan asked to pause.

### Bryan’s `+` / `,` swap

Treat this as “the same feature, different character,” not a new product.

**What to keep from “exactly like `#` except `+` and `,`”:**

- Compact token in the draft, commit expands to the titled wikilink (w9 `accept_insert_form = stem`).
- Album-scoped menu, no auto-apply, exact-or-refuse, `#hide` stays `#hide`.
- `,` is the unshifted key that types the shifted sigil, the way `/` types `#`.
- Mac remains a thin client (`decisions:mac-capture-is-a-thin-client`).
- Plugin Links cabinet and Record Link index are independent of the sigil and should be restated, not redesigned.

**What not to copy blindly:**

- Do **not** steal `/`. `/` is already `hash_menu`, the record route `@dir/`, and whole-draft Go To. The alias for `+` is already `,`.
- Do **not** add a second comma rule. Generalize the existing `parent_task` alias: `,` types `+` wherever a plus-menu would open. On a record item that menu becomes `record_ref`; on a task item it stays `task_parent`.
- Do **not** move `#hide`, clock tags, or type markers onto `+`.
- Do **not** treat interior `+ word` (plus, space, word) as a ref. The token is glued `+stem`, the same way `#stem` is glued. `A + B` stays prose; `classify_region_token` already ignores a lone `+`.

**Would I take a different approach?** Only in two places, both adjustments rather than a different feature:

1. Retarget record-item `- #` at the destination record’s H2 headings in the same epic, so `#` has one coherent meaning on records (“place inside this note”) instead of leaving the live inbox-drawer bug in place while `+` lands.
2. Leave unknown `#word` as today’s tag/type behavior in v1. Killing silent tags was a benefit of stealing `#`. With `+` as the ref sigil it is a follow-up, not a reason to keep `#stem`.

## Candidate characters

Unshifted punctuation in capture is fully loaded (`. ; , / - = [ ] \ '`). Any new shifted sigil that wants an easy alias must reuse an existing alias key in a new context. That is the real constraint, not “pick a pretty glyph.”

| Sigil | Alias | Why it loses or wins |
| --- | --- | --- |
| `#` with `/` | Already `hash_menu` | Occupies the drawer shortcut. Primary gesture `- #stem` cannot be a link. **Reject.** |
| `#` after space only | `/` after space | Leaves `- #stem` as a section. Forces every link note to have extra prose (`- see #stem`). **Reject.** |
| `+` with `,` | Already `parent_task` | On records, plus already opens a menu that commit refuses. Comma already types plus. `+` already means “another entity” (`@route+id`). Digit-leading eat stems (`787_coffee`, `30_burger`, `1950s_originals`, `1_walnut`) are spellable as `+787_coffee` because record items already refuse session operators and parent-task excludes a digit after `+`. **Win.** |
| `~` | `=` | Task relations (`decisions:relation-equals-alias-and-flips`). Original record-links research rejected this. Still rejected. |
| `&` | `.` after a route | Depends-On. Wrong family. |
| `*` | `.` on a Work Log | Markdown bullet, drawer-star expansion, Blocks, park. Unusable. |
| `>` | none free | Transfer operator. Interior `>stem` would teach the wrong move. No unshifted alias. |
| `?` `\|` `$` | none free | Would add a new alias key into a full unshifted row. `$` was just retired as priority. |
| `[[` only | n/a | Three keystrokes, vault-wide ranking. Live `[[pho` on eat still misses restaurants. Keep as the escape hatch, not v1. |

Vault scan on 2026-12-09, bodies only:

| Album | H2s | Bullet-start `#` / `+` | Interior `#word` (not `#hide`) | Interior `+word` |
| --- | --- | --- | --- | --- |
| `sase_blog_zettel` (74) | `Notes` 74, `Draft` 1 | 0 / 0 | 11 accidental tags (`research_swarm`, `fork`, `macro`, …) | 3 (`+body`, `+dev`, `+job` inside one Fold sentence) |
| `eat` (107) | `Source` 90, `Notes` 49 | 0 / 0 | 1 (`#team`) | 0 |
| `podcasts` (15) | `Source` 15, `Notes` 4 | 0 / 0 | 0 | 0 |

`+word` is rare in record prose. `#word` is the existing tag leak. Eat’s `## Source` vs `## Notes` split is the H2-targeting demand in the vault: a restaurant note often wants a section, not a sibling.

## Adjustments to the requirements

Call these out as changes to Bryan’s “exactly like `#` except `+` and `,`” and to w9.

**ADJ-1 — `+` is capture spelling; the vault still stores `[[<album>/<stem>|<Title>]]`.** Same as w9 ADJ-1 with the sigil swapped. Accept inserts `+stem`. Commit expands. `[[` remains the vault-wide and digit-awkward escape.

**ADJ-2 — On a claimed record item, reclaim `+stem` from `task_parent` / `record_marker_unsupported`.** `record.rs` `classify_region_token` marks any `+` token longer than one character as a task marker. `tokens.rs` `is_parent_task_selector_token` is why complete opens 605 parent rows. Record items must claim `CompletionContext::RecordRef` on that token *before* `TaskParent`, and commit must resolve it instead of refusing. Task items keep today’s parent picker.

**ADJ-3 — `,` is not a new alias.** It already types `+` wherever the parent-task picker would open, including record bullets (live `expand_sigil_alias` / `parent_task`). After ADJ-2, that same rewrite opens `record_ref` on record items. `@album,` → `@album+` stays the existing parent-task rewrite (albums create with `@dir/`). Glued `word,` stays a comma, so English “Hello, world” is safe. `A + B` (spaces around plus) stays prose.

**ADJ-4 — `/` stays the hash-menu alias.** Never the record-ref alias. `@eat/` stays the record route. Whole-draft `/` stays Go To Tasks.

**ADJ-5 — `#` on a record item stays place-inside-this-note.** Bullet-start `- #` must complete the destination record’s H2 headings (existing titles in document order, plus a new-section row), inserting a whole-bold container the writer already turns into `##`. Nested notes file there. This is Bryan’s “should,” and it repairs the live inbox-drawer menu. After-space `#` keeps today’s type / `#hide` / tag behavior in v1.

**ADJ-6 — The one-token note `- +stem` is in scope.** That is the gesture `#stem` cannot have. Nested `  - +stem` under a section bullet is the “link in this H2” form.

**ADJ-7 — Exact-or-refuse for `+stem`, never a tag.** Unknown `+word` refuses with did-you-mean rewrites plus Keep-as-text (drop the plus). Self refs refuse. Create titles refuse (`record_ref_in_title`). Field values, code spans, `C++`, `\#`, and glued `A+B` stay inert. All-digit `+2` stays a duration-shaped token and stays refused on records.

**ADJ-8 — Digit-leading stems are `+stem` on record items.** Four eat files (`787_coffee`, `30_burger`, `1950s_originals`, `1_walnut`) start with a digit, so they never open `task_parent`. On a record item they are ordinary addressable stems. The menu still finds them by title. `[[eat/787_coffee|…]]` remains valid.

**ADJ-9 — Do not bundle unknown-`#word` refusal.** w9’s `unknown_hash_word = refuse` was a reason to steal `#`. With `+` as the ref sigil, silent tags are a follow-up. v1 must not make `#research_swarm` a commit failure while landing `+`.

**ADJ-10 — Keep w9’s cabinet, index, footer rename, hide, self-ref, and Mac preview rules.** They do not depend on the capture character. Restate them on the successor plan; do not relitigate.

**ADJ-11 — Grammar 44, `feat(capture)!`.** `+stem` on a record goes from refuse to write. Mark the train break. Do not edit `Cargo.toml` or `CHANGELOG.md` (`decisions:bob-cli-releases-ride-a-daily-train`).

**ADJ-12 — Out of v1:** cross-album `+`, forward refs to records created in the same draft, creating a record from an unmatched `+query`, quoted `+"Title"` as the compact form, Obsidian Live Preview `+` suggester, `bob records links`.

## Recommended solution

A successor epic that copies w9’s plugin work and replaces the capture spelling.

### Capture contract

On a syntactic record create or update:

```text
@sase_blog_zettel/plan_mode_is_a_gate
- +agents_are_single_turn

@sase_blog_zettel/plan_mode_is_a_gate
- #Draft
  - +agents_are_single_turn complements the gate note.

@eat/ani_ramen_house
- Better than +ninja_sushi
```

- `,` after a space or at a first-level bullet start types `+` and opens `record_ref`.
- Accept inserts `+stem` with the caret after the stem, no trailing space.
- Commit writes `[[sase_blog_zettel/agents_are_single_turn|Agents Are Single Turn]]` (alias sanitized like `[!records]` rows).
- `- #Draft` inserts `**Draft**` plus a nested note slot and files under `## Draft`.
- `#hide` on a note bullet stays the hide tag.
- Task items are unchanged: `#` types, `- #` drawers, `+` / `,` parent picker.

Claim order on a record item: record route, then bullet-start drawer/section `#`, then `+` `record_ref`, and only then today’s type / parent / directive scanners. Nothing per keystroke walks the vault; reuse `FolderIndex` (`decisions:capture-keystrokes-have-latency-budgets`).

### Phases

Parallel plugin work can land before the grammar, as in w9.

1. **record-link-index** (bob-plugins, medium) — copy w9.1. Derived Record Link rule, same fixtures.
2. **links-cabinet** (bob-plugins, large) — copy w9.2. Links cabinet, Walk footer, `open_up_to: 10` in Bryan’s chezmoi config.
3. **record-section-hash** (bob-cli, medium) — new. `- #` on a record item completes that record’s H2s and new-section create; inserts whole-bold; writer already groups. Stop offering the task-drawer catalog / `mac_inbox` target. `/` alias falls out.
4. **record-ref-plus** (bob-cli, large, `!`) — grammar 44. `+stem` in note text, exact-or-refuse, spans, preview Links row, success copy. Depends on 3 only for claim-order tests; can share the record lexer PR if one agent owns both.
5. **record-ref-completion** (bob-cli, medium) — `record_ref` context, ranking copied from w9, `initial_selection: none` on bare `+`, comma alias tests.
6. **mac-record-refs** (bob-mac-capture, medium) — thin client for `record_ref` rows, `+stem` badge, spans, preview Links row. Exact-SHA macOS CI.

Memory (authorized only if the successor plan’s memory decision is yes): new decision “On a record note, `+` names a sibling record”; mark `decisions:capture-sigils-say-where-what-how` superseded-in-part; glossary Capture Alias (`,` on record notes), Record Card, Cabinet, new term Record Link; Task Drawer / Record Note strands note that `- #` selects H2 groups on records.

### Why this beats the alternatives I considered

- **Position-split `#`:** teaches two meanings for one key on one item and forbids the one-token link note.
- **Keep w9 and document “type a word first”:** the feature would train people to write dummy prose so a drawer does not fire.
- **New glyph (`?`, `>`, `*`):** costs a new alias key and fights an existing family.
- **`[[` with a same-album boost only:** still two characters and still not the capture muscle memory Bryan asked for; keep as escape.

## How to supersede bob-cli-w9

Do **not** close w9 from this research turn. Close it as part of proposing the successor plan, so the new bead id exists to point at.

`sase bead close` already has `--resolution superseded` and `--force` for unfinished descendants. Artifact links already have `supersedes` (inverse `superseded-by`).

After the successor plan validates and proposes (example names below; use the ids the host actually mints):

```bash
sase artifact link add \
  plan:202612/record_links_plus.md \
  supersedes \
  plan:202612/record_links.md \
  "capture spelling is +stem with comma alias; # stays the record H2 drawer; Links cabinet restated"

sase artifact link add \
  bead:bob-cli-XX \
  supersedes \
  bead:bob-cli-w9 \
  "successor epic; w9 #stem would steal the drawer shortcut on record bullets"

sase bead close bob-cli-w9 \
  --force \
  --resolution superseded \
  --reason "Superseded by bob-cli-XX / plan:202612/record_links_plus.md. Record-to-record capture refs use +stem (comma alias) because # at a first-level bullet start already opens drawers, which on records should pick the H2 for the new note. Plugin Links-cabinet work is restated on the successor. Agents on w9 were stopped before #stem shipped."
```

`--force` is required because w9’s five phases are still `in_progress`. `--resolution superseded` is the closed-registry value that matches this situation (`canceled` would hide that the product is continuing; `done` would claim w9 shipped). Non-cascading close is why `--force` must name the unfinished descendants rather than editing phase status by hand.

Also append a note on w9 pointing at this research and the successor plan, and add `derives-from` from the successor plan to this report once it is registered.

w9 decisions that remain valid and should be copied as defaults, not re-asked: `hidden_links = exclude_reveal`, cabinet `open_up_to: 10`, accept-insert compact stem, Walk footer on record cards only, Mac additive JSON. Drop `unknown_hash_word` from the successor’s five Plan Decisions (ADJ-9). Replace the memory decision’s “`#` names a sibling” sentence with “`+` names a sibling; `#` names an H2 on a record.”

## Open questions, with defaults

1. **Include record-section-hash in the successor, or file it as a follow-up?** Default: **include**. The live `- #` menu is already a drawer; leaving it pointed at inbox task drawers while shipping `+` is a footgun. Size medium.
2. **Unknown `#word` on records in v1?** Default: **unchanged** (tag or type refusal). Follow-up to refuse-or-warn accidental tags.
3. **Accept-insert form?** Default: keep w9’s compact `+stem`, commit expands.
4. **Clock-tag spellings on record notes?** Default: untouched. `#hide` only.
5. **Should `@album,` stop becoming `@album+`?** Default: **no**. That rewrite is parent-task, predates this feature, and record routes use `/`.

## Acceptance sketch

- `@sase_blog_zettel/plan_mode_is_a_gate` then `- +agents_are_single_turn` writes the titled wikilink under `## Notes` and the target’s Links cabinet gains the inbound row.
- The same draft with `- ,` rewrites to `- +` and opens `record_ref`, not 605 parent tasks.
- `- #` on that update lists `Notes` and `Draft` (and a new-section row), not Future Work / `mac_inbox`.
- `- complements #fix` still refuses `record_marker_unsupported` (type marker). `- leftover #hide` still hides.
- `Call bank +bank` still opens `task_parent`. `+2 x` still adjusts a Pomodoro.
- `A + B` on a zettel note stays prose. `C++ notes @eat/` still creates.
- `+787_coffee` on an eat update resolves `eat/787_coffee.md`.
- Unknown `+plan_mode_gate` refuses with rewrites and writes nothing.
- Benches stay inside the frozen Mac p95 table; task drafts open zero album files.
- bob-cli-w9 is `closed` / `superseded`, with `supersedes` links from the successor plan and bead.
