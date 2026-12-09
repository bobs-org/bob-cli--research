# Record refs: `+stem` with the `,` alias, not `#stem` — superseding bob-cli-w9

**Researcher:** cld · **Date:** 2026-12-09 · **Swarm:** research.6d (cdx, grk, mus, cld)

**Question.** Bryan stopped epic `bob-cli-w9` (record-to-record links) because its capture
spelling, `#stem` with the `/` alias, reuses a character that already starts drawer and
section bullets. His proposal is to keep the design but spell it `+stem` and expand it from
the `,` alias. The asks are: find the best single character, critique the whole plan,
adjust requirements where justified, supersede `bob-cli-w9` with a linked successor, and
recommend a solution.

**Verified against:**

- bob-cli `master` at `c3340e04`. The installed `bob 0.8.0` reports `grammar: 43`.
- bob-plugins `master` at `a20290fe`.
- A bob-mac-capture checkout.
- The `w9` epic plan `plan:202612/record_links.md`, the consolidated report
  `research:202612/record_links/record_links__final.md`, and the decisions roster plus
  three decision records.
- Live read-only probes (`bob capture --dry-run`, `capture-complete`, `capture-rewrite`)
  against the vault.
- Corpus scans of `~/bob` (311 record notes; 7,312 Markdown files).

No code was changed.

## Verdict

**Bryan's instinct is right. Use `+`, with `,` as its alias.** It is the only
single-character candidate with all of these properties:

- It is already **refused** in record note text today, so giving it a meaning changes no
  capture that currently succeeds.
- It has no Obsidian or Markdown meaning mid-line.
- It already has an unshifted alias (`,`) that bob fires on record bullets today.
- Bryan's own history (todo.txt / zorg `+project`) and Notion (`+` links a page inline)
  both read `+name` as "a reference to a named thing".
- It leaves `#` with one meaning at a bullet start: drawer or section.

`~` (the Task Relation "Links To" sigil) is the principled runner-up and loses on
compatibility, reach, and baggage (§4).

The rest of `w9` is sound and mostly survives. Both bob-plugins phases (the Record Link
index and the Links cabinet) do not depend on the symbol and carry over verbatim. The
grammar half gets **simpler**:

- No `!` break for refs.
- No `unknown_hash_word` or `clock_tag_spellings` decisions.
- No partial supersession of `decisions:capture-sigils-say-where-what-how`.

Two requirement adjustments are worth adding:

1. **Fix the wrong `#` menus on record items.** On a record, `- #` opens the *task drawer*
   menu for a phantom `mac_inbox` task, and a mid-line `#` offers task types.
2. **Give record bullets a real `- #Section` shortcut** with notebook parity. This is what
   Bryan described: a bullet-start `#` picks the H2 section that a new record note lands in.

Nothing from `w9` landed. Neither bob-cli nor bob-plugins `master` has a `w9` commit, so
superseding costs nothing but bead hygiene (§8).

## 1. Why `#` was the wrong spelling (evidence)

**A bullet-start `#` already names a place, in every mode that has places.**

- Under a task, `- #future-work` completes to and commits as a drawer
  (`decisions:capture-bullets-mirror-the-task-block`).
- On a notebook route, `- #Section` selects a section (`decisions:notebook-routes-write-notes`).
- On records, the shortcut was never wired, but the **menu opens anyway, and it is wrong**:

```text
$ bob capture-complete -f json --cursor 19 -- $'@eat/ramen_nagi\n- #'
context: "drawer", route: "mac_inbox", rows: Notes, Future Work, Motivation…
consequence: "Starts Notes on the new task"
```

Accepting a row inserts `**Notes**` and opens a nested bullet. Record capture already turns
a whole-bold container with nested bullets into a `## Notes` group, so the gesture *almost*
works by accident. The candidates come from the task-drawer catalog, though, and the copy
describes a task that does not exist. This is the behavior Bryan noticed.

`w9`'s token rule made a `#` at "line-text start" a record ref. Then `- #plan_mode_is_a_gate`
and `- #source` are the same shape, and the menu cannot know which one the user wants until
the nested bullets appear. Any later record-section shortcut would have to disambiguate one
`#` by whether children follow. That is the fragile, one-suffix-two-meanings ambiguity that
`decisions:capture-sigils-say-where-what-how` was written to remove.

**`#` carried other costs `w9` had to pay for:**

| Cost in w9 | Why it existed | With `+` |
| --- | --- | --- |
| `feat(capture)!` compat break | Every literal `#word` in record text (today a tag) changed meaning | Gone: `+word` is refused today (§2) |
| `unknown_hash_word = refuse` | Needed to stop leftover `#word` minting tags | Unknown `+word` already refuses; only the rewrites are new |
| `clock_tag_spellings = uniform` | `#on`/`#off`/… collided with the ref namespace | Not applicable: `#` text is untouched |
| `#hide` carve-out in the ref menu | `#hide` lived in the same namespace as refs | `#hide` stays in the `#` namespace where it belongs |
| Partial supersession of `capture-sigils-say-where-what-how` | Free `#` gained a third meaning | `#` keeps "place or type"; `+` keeps "an existing item" |
| Obsidian-side suggester (w9 follow-up 1) | Would fight Obsidian's native `#` tag suggester | No native `+` suggester, so a plugin `EditorSuggest` is conflict-free |

GitHub's `#123` (a link to a sibling item in the same repo) is a fair point in `#`'s favour.
It does not outweigh the collisions above.

## 2. What each candidate does in record note text today (live probes)

Draft shape: `Test @eat/` plus the required fields, then `- see <TOKEN> here`, run through
`bob capture --dry-run`.

| Token | Today's result | Meaning if repurposed |
| --- | --- | --- |
| `+ramen_nagi`, `+5`, `+1` | **Refused** `record_marker_unsupported` ("is a task marker") | Additive: nothing that succeeds today changes |
| `C++`, `a+b` (glued) | Literal | Unchanged (no left boundary) |
| `~ramen_nagi` | Written literally | Meaning change, so `!` |
| `&ramen_nagi` | Written literally | Meaning change, so `!` |
| `@ramen_nagi` | Written literally | Meaning change; also collides with the route on the parent line |
| `#word` (non-type) | Written literally (an Obsidian tag) | w9's `!` change |
| `:word`, `^word`, `!word`, `=word`, `/word` | Refused (task selectors, session ops, Go To) | Additive, but each has a strong task meaning (§3) |

The refusal comes from `record.rs` `classify_region_token`: "`+` task selectors and session
adjust/shift operators", meaning any whitespace-delimited token that starts with `+` and is
longer than one character. A lone spaced `+` ("ramen + gyoza") is prose today.

The menus and aliases on a record bullet today:

| Typed on `@eat/ramen_nagi` note text | Today | Comment |
| --- | --- | --- |
| `- better than +` | Opens **`task_parent`** (vault-wide Parent Task picker) | Wrong; commit refuses whatever it inserts |
| `- better than ,` | `capture-rewrite` gives `+` (`alias.id: parent_task`) | Alias already fires, into the wrong picker |
| `- better than =` | Gives `~` (`alias.id: relation`) | Wrong picker |
| `- better than /` | Gives `#` (`alias.id: hash_menu`), which opens task types | Wrong menu (w9 noted this) |
| `- #` | Opens task **drawer** for a phantom `mac_inbox` task | Wrong menu (§1) |

The alias plumbing for `,` → `+` on record bullets already exists and is bob-decided
(`decisions:mac-capture-is-a-thin-client`). The new work is only to make the menu behind it
the right one.

## 3. Choosing the character

### 3.1 Hard filters

1. **One key on a US Mac layout**, with or without Shift. This rules out `→`, `§`, `≈`.
2. **No Obsidian or Markdown meaning at a mid-line word start**, if the token were ever
   kept as text:
   - `#` makes a tag.
   - `^` at line end makes a block ID.
   - `*` / `_` are emphasis, `` ` `` is code, `[` is a link.
   - `$` is inline MathJax in Obsidian.
   - `%` opens a `%%` comment, `|` is a table, `=` opens a `==` highlight.
   - `<` is HTML, and `>` starts a blockquote even unspaced (`- >x`).
3. **Not prose punctuation that glues to word starts:** `'`, `"`, `(`, `?`, `.`, `,`, `;`,
   `:` (emoji `:smile:`), `-`, `/` (paths).
4. **Not already load-bearing inside record items:**
   - `@` is the route (`@eat/`, `@eat/stem`) at parent-line edges.
   - `%c` files the clipboard on record lines.
   - `#hide` and, after this epic, `- #Section`.
   - `\` is the escape.

Survivors: `+`, `~`, `&`, and with caveats `!` and `=`.

### 3.2 Scoring the finalists

| | `+` | `~` | `&` | `!` | `=` |
| --- | --- | --- | --- | --- | --- |
| Refused in record text today (no `!`) | **yes** | no (literal) | no (literal) | yes | yes |
| Existing task meaning | `+query` picks an existing task (Parent picker), `@route+id`, `+N` session | Links To relation (+ `\|label`, `~~` reverse, label effects) | Depends On | Complete | Pomodoro start; it is itself the alias *for* `~` |
| Fit to "link this record to a sibling" | Good: "pick an existing item" | **Best**: same relationship; cabinet lanes say LINKS TO / LINKED FROM | Wrong relationship | Wrong | Wrong |
| Outside conventions | Notion inline page link; todo.txt `+project`; Todoist `+assignee` | "approximately", `~/` home | "and" | emphasis | equality |
| Bryan's own corpus (§3.3) | `+project` in his zorg logs, thousands of uses | Old org-roam `~f` refs (33 total) | old `&type` notes | — | — |
| Raw keystroke | Shift + `=` | Shift + `` ` `` (worst reach) | Shift + 7 | Shift + 1 | `=` |
| Unshifted alias | `,` after whitespace (never typed in prose) | `=` after whitespace ("x = y" does occur) | `.` after a route only | none | n/a |
| Future extensions | `+album/stem` (mirrors `@album/stem`) for cross-album refs; `+` in link-kind field values | `~stem\|label` typed relations (speculative) | — | — | — |

**`+` wins.** It is the only finalist that is free today, conventional for "link a page",
already in Bryan's hands, and reachable through the easiest alias key.

### 3.3 Corpus census (left-boundary token followed by a letter)

The scan skips code fences and spans, wikilinks, link destinations, URLs, and comments. It
counts tokens at a line or bullet-body start or after whitespace, `(`, `[`, or `{`.

| Glyph | 311 record notes | Whole vault (7,312 files) | Notes |
| --- | --- | --- | --- |
| `#` | 79 in 74 files | 36,081 | Tags; `#hide` alone is 73 |
| `+` | 3 in 1 file (prose about `+body` projects) | 13,425 | 2024–2026 daily logs: zorg `+project` (`+pa_trouble` ×348, `+yserve` ×143 in 2026 files) |
| `~` | 0 (11 digit-led: "~20 min") | 33 (+180 digit-led) | Old org-roam `~f` cross-refs |
| `&` | 0 | 892 in 26 files | Old `&type` notes |
| `@` | 3 | 20,489 | Routes and contexts |

The vault-wide `+` count is not a collision risk. Those tokens live in daily logs, never in
record note text, and capture refuses `+word` in record text today anyway. What the count
shows is that `+name` already means "a named reference" in Bryan's head.

### 3.4 Why not `~`, honestly

`~` is the semantically exact choice: a record link is a Links To relation, and the cabinet
lanes reuse the relation words. It loses on four counts:

- **Compatibility.** `~word` is literal text today, so the change needs `!`.
- **Reach.** Shift + backtick is the worst reach on the keyboard, and its alias `=` collides
  with prose ("x = y").
- **Baggage.**
  - A user who types `~` expects `|label`, `~~` reverse, and configured label effects
    (cancel, complete, merge, successor).
  - Records support none of them, so each would be a refusal.
  - Prose `~5m` / `~/path` overloads add more exceptions.
- **Habit.** Bryan's habit and external conventions point at `+`.

The prior swarm also rejected `~` ("means labelled task relations").

`@` reads as a mention (Notion, Slack) but would blur "`@` says where" on the parent line,
where `@eat/stem` is the route itself. `[[` stays the universal escape and is not one
character.

## 4. Critique of the plan as a whole

**Is it a good idea? Yes, with the weight on the read side.**

- The demand evidence is for *reading* links:
  - 161 same-album links in 66 of 74 `sase_blog_zettel` records, almost all written by
    agents through `bob records` envelopes.
  - Hand-maintained inverse "Carries:" lists.
- Typed-in-capture links have thin evidence:
  - eat has 15 links, 13 of them legacy self-links.
  - podcasts has 2.
  - The other albums have none.

So the Links cabinet is the high-value, low-risk half. It needs no bob-cli change and lights
up the existing links on day one. Ship it first, unchanged.

**The capture half is still worth building, but lean.** It is cheap: the album
`FolderIndex` behind `record_target` already exists, and the alias plumbing fires today.
Bryan asked for it explicitly. `w9`, though, bundled a separate tag-hygiene policy into it
("never mints an accidental tag": refuse every unknown `#word` in record text). The vault's
accidental tags (`#research_swarm`, `#fork`, `#ref`, `#team`) are in agent-written zettels,
not panel captures. With `+` carrying refs, that policy has no reason to ride this epic.
**Drop it** (ADJ-B).

**Would I take a different approach?**

- **`[[`-only with a same-album boost.** Rejected as the primary path again: it is
  vault-wide, three keys, and has no refusal semantics. It stays a good follow-up for
  Source-mode editing.
- **Typed link fields** (a zettel `host` field). Still a follow-up. `+` could later complete
  inside link-kind field values with the same menu.
- **Obsidian-side suggester.** It gets better with `+`: a bob-plugins `+` suggester in
  record bodies does not fight Obsidian's native `#` tag suggester.
- Otherwise I would keep `w9`'s architecture:
  - capture spelling only, stored as `[[album/stem|Title]]`;
  - exact-or-refuse, with no auto-apply;
  - a derived cabinet with no writes;
  - Record Link rule fixtures shared with any later CLI.

**One structural note.** `w9` already fixed one wrong record menu (task types on `#`) while
leaving the other four (§2). The successor should fix the whole set in one place. Today,
every sigil a user might try on a record bullet opens a task picker whose result commit then
refuses.

## 5. Requirement adjustments (explicit; deltas from w9)

| ID | Adjustment | Status vs w9 |
| --- | --- | --- |
| **ADJ-A** | The ref sigil is `+` (alias `,`), not `#` (alias `/`). | **Changed** (Bryan's request; confirmed here) |
| **ADJ-B** | Drop "never mints an accidental tag" from the epic goal. `#` in record note text keeps today's commit behavior: a literal tag, `#TYPE` refused, `#hide` reserved. The `unknown_hash_word` and `clock_tag_spellings` decisions are retired unanswered. | **Changed** (scope cut) |
| **ADJ-C** | The `+` grammar change is **additive, with no `!`**. Only previously refused input becomes valid, and the `+` completion context on record items changes from an unusable `task_parent` to `record_ref`. Bump `GRAMMAR_REVISION` by one. | **Changed** (w9 needed `!`) |
| **ADJ-D** | Non-ref `+` tokens in record note text become prose: all-digit `+1` / `+5` with no matching all-digit stem, `+$5`, `+/-`. That retires today's papercut refusal of "+1 for the view". Session operators never apply to record items. | **New** (plan decision `plus_non_ref`, default `prose`) |
| **ADJ-E** | Fix the wrong `#` menus on record items. A mid-line `#` on record note text offers only `#hide` (utility row, `initial_selection: none`); it stops offering task types. A bullet-start `- #` opens the record **section** menu (ADJ-F), not the phantom-`mac_inbox` drawer menu. | **Expanded** (w9 fixed only the type menu) |
| **ADJ-F** | Add a record **section bullet** shortcut with notebook parity (details in §6.4). Because `- #word` with nested bullets on a record changes meaning (today it is a literal tagged note), **this phase alone is `!`**. | **New** (Bryan's described behavior; plan decision `record_section_bullets`, default `full`) |
| **ADJ-G** | Fix `bob-cli-wb` (filed by this research) in the section phase: a plain first-level note *after* a bold section group is absorbed into that `##` section, unstamped. | **New** (discovered bug) |
| **ADJ-H** | `+album/stem` refuses with `record_ref_cross_album` ("use `[[`"), reserving the spelling for a future cross-album form. w9's nested-tag refusal of `#a/b` becomes moot. | **Changed** |
| **ADJ-I** | Success copy says `· 🔗 N links → <Title>…`, not `+N links`, because `+` is now the sigil. | **Changed** |
| **ADJ-J** | A `,` glued to a complete `+stem` or to a record route stays a literal comma. Ref rows have no `continuation`, so prose lists like `+a, +b and +c` type naturally. | **New** |

All other w9 adjustments carry over unchanged:

- **ADJ-1:** capture spelling only; the vault stores `[[<album>/<stem>|<Title>]]`.
- **ADJ-3:** refs live only in note text. A create title refuses with `record_ref_in_title`;
  field values stay opaque; protected regions are respected.
- **ADJ-5:** self refs refuse with `record_ref_self`.
- **ADJ-6 / ADJ-7:** `open_up_to: 10` in chezmoi; no cabinet when there are zero links.
- **ADJ-8:** scope is same-album, matched per item.
- **ADJ-9:** the record footer reads `Walk 3/104`.
- **ADJ-10:** snippets, jumps, broken links, and the preview Links row.

Bryan's settled w9 decisions also carry over and should not be re-asked:
`accept_insert_form = stem` (now inserts `+stem`) and `hidden_links = exclude_reveal`.

## 6. Recommended solution

### 6.1 Grammar: `+stem` record refs (bob-cli)

**Where refs are allowed:** note text of a claimed record item only. That means first-level
and nested note bullets, bullets inside bold or section groups, and an update's parent-line
text (which is its first note).

**Token shape:**

- A `+` at a left boundary (line-text start, bullet-body start, whitespace, `(`, `[`, `{`),
  followed by a maximal `[\p{L}\p{N}_-]+` run. That covers all 311 live stems.
- Trailing punctuation and apostrophes stay prose (`(see +first_watch).`, `+first_watch's`).
- Glued `C++`, `a+b`, `A+` and a lone spaced `+` stay prose.
- `+run/…` refuses (ADJ-H).
- A `- +stem …` bullet is a note that starts with a ref. There is no clash, because sections
  use `#`.

**Protected regions:** code spans, `\+` escapes, `%%…%%` and HTML comments, wikilink
interiors, link destinations, autolinks, and URLs (`https://x.com/a+b`). Reuse the shared
masking that `is_exact_hide_tag` and the type-marker lexer already apply.

**Resolution:**

- Resolve against one album snapshot per transaction, so dry-run and commit write identical
  bytes and any refusal fails the batch.
- Matching is case-insensitive over addressable sibling stems (`is_addressable_update_stem`);
  an exact-case match wins a tie.
- Refusals:
  - `record_ref_unknown` offers up to three did-you-mean rewrites (`FolderIndex::nearest_stems`
    plus title matches) and a "Keep as text" rewrite to `\+word`. The vault stores `+word`
    without the backslash, because Obsidian gives `+` no meaning.
  - `record_ref_self` for a ref to the current record.
  - `record_ref_in_title` for a ref in a create title.
- Non-ref `+` tokens follow ADJ-D.

**Expansion and output:**

- Commit writes `[[<album_dir>/<stem>|<Title>]]`, with the alias sanitized by the
  `[!records]` index helper.
- `capture-parse` gains `record_ref` spans (`resolved | unknown | self | in_title`).
- Parse, dry-run, and commit gain additive `record.links` and `note_files[].links` arrays.
- `bob records new|update` envelopes are unchanged.

**Commit:** `feat(capture): …` with no `!` (ADJ-C), benched per
`decisions:capture-keystrokes-have-latency-budgets`. The lane cost is the same as w9's: the
album `FolderIndex` is already loaded for record items, and task drafts pay nothing.

### 6.2 Completion and alias (bob-cli)

- **`record_ref` context** on `+` in record note text, claimed before `task_parent`. Rows,
  ranking, `already_linked`, groups, album header, and stale-response discipline are exactly
  as in w9 phase 4, with these differences:
  - Accept inserts `+stem` with `cursor_after` right after the stem.
  - A bare `+` gets `initial_selection: "none"`, so Space restores the alias.
  - No `auto_apply`, no `continuation`.
  - No `#hide` utility row; it moves to the `#` menu.
- **`,` alias:** `capture-rewrite --cursor` turns `,` into `+` wherever `record_ref` would
  open:
  - after whitespace or at bullet-body start, on record note text;
  - never glued (ADJ-J), never in a create title or `key:: value`.
  
  Report a **new alias id `record_ref`**, not `parent_task`, so the Mac can host the "Next
  time" tip in the completion list rather than the Parent Task picker. An older Mac ignores
  unknown ids, which is harmless.
- **`#` on record items (ADJ-E):** a mid-line `#` offers only `#hide`; `- #` offers sections
  (§6.4). The `/` → `#` alias keeps working and now lands in those menus.
- **`=` → `~` on record text:** stop firing, because no relation picker applies there. A
  record `~` stays literal prose.
- **Budgets:** the `+` menu keystroke ≤ 50 ms, first open ≤ 100 ms, filtering ≤ 16 ms (Mac
  p95). Bench the 107-record eat album and the zettel album before and after.

### 6.3 Links cabinet (bob-plugins + chezmoi) — carry over w9.1 and w9.2 verbatim

Carry over the Record Link rule, the memoized per-album index, the two-lane cabinet
(`→ N · ← M`, snippets, `↧` jumps, broken and hidden handling), the record-card extras
hosting, the `Walk 3/104` footer, and `cabinets.record.links: { open_up_to: 10 }`. Nothing
in these phases mentions the sigil. Ship them first.

### 6.4 Record section bullets (bob-cli; ADJ-F + ADJ-G)

**Menu**, at a first-level bullet start on a claimed record item: `- #`, `- #slug`, or
`- #"Title"`. Rows come in this order:

1. On an update, this record's `##` sections in document order.
2. `Notes`.
3. A create row for an unmatched name.
4. A `#hide` utility row while the query prefixes `hide` (a hidden-note root, not a section).

Accept inserts `**Title**` plus a nested `  - `, the same row model as drawers and notebook
sections.

The v1 menu does not offer an album-wide section catalog. Building one means reading the
bodies of every record in the album, which breaks the per-keystroke budget. Add it later
from a warm `vault_cache` namespace if wanted. (Albums use `## Source` in eat and podcasts,
and `## Draft` once in zettel.)

**Commit:** `- #slug` with nested bullets files them under the `##` section with a matching
case-folded key, creating it with a slug-derived title when none exists.

- Near-duplicates refuse, as drawers do (a strict prefix or edit distance 1).
- `- #slug text` refuses with the drawer-text error shape.
- A childless `- #slug` refuses (`empty_drawer_bullet`).
- `- #hide` stays a hidden-note root.

**Container boundary:** a group is its header's nested bullets. The next first-level plain
bullet goes to `## Notes`, stamped, as on notebooks. This fixes `bob-cli-wb`
(`record.rs`, the `current_group.get_or_insert_with` path after a bold header).

**Commit marker:** `feat(capture)!: …`. The only behavior change is `- #word` with children
on record routes, which is a literal tag today.

### 6.5 Bob Mac Capture (thin client)

The same scope as w9.5, plus:

- `"record_ref"` maps to a `.recordRef` row case that reuses the `.recordTarget` surface.
- A `record_ref` alias lesson in `CaptureAliasTip.swift`, hosted in `.completionList`. The
  existing `parentTask` lesson is `.picker`-hosted.
- Spans, and the display-only `🔗 Links → …` preview row.
- `docs/keyboard.md` and `docs/capture-panel.md` describe `+` / `,` on record notes and `#`
  sections.
- Version-skew check through the `case nil` fallback.
- Exact-SHA macOS CI to green, watched with `/sase_monitor`.

### 6.6 Memory (via `/sase_memory_write`, in the phase that makes each true)

- **Decisions:** a new record, "In a record note, `+` names a sibling record". It cites
  `capture-sigils-say-where-what-how` as related rather than superseding it, because `#`
  keeps its meanings. If ADJ-F ships, also add a record extending
  `capture-bullets-mirror-the-task-block` to record sections.
- **Glossary:**
  - Add the **Record Link** term.
  - Update the Capture Alias strand: `,` → `+` on record note text opens the record menu.
  - Update the Record Note strand: `+` refs and `- #Section`.
  - Update the Task Drawer strand's "notebook-body route" sentence to include records.
  - Make w9's Record Card and Cabinet strand edits, including the stale "`-1` toggles
    Records" line.

### 6.7 Proposed phase list for the successor epic

| # | Phase | Repo | Depends on | Size | `!` |
| --- | --- | --- | --- | --- | --- |
| 1 | record-link-index (w9.1 verbatim) | bob-plugins | — | medium | no |
| 2 | links-cabinet (w9.2 verbatim) | bob-plugins, chezmoi | 1 | large | no |
| 3 | record-ref-grammar (`+stem`, ADJ-C/D/H/I) | bob-cli | — | medium | **no** |
| 4 | record-ref-completion (`record_ref`, `,` alias id, `#` → `#hide`, `=` off) | bob-cli | 3 | medium | no |
| 5 | record-section-bullets (ADJ-F, ADJ-G / `bob-cli-wb`) | bob-cli | 4 (shares the completion dispatch) | medium | **yes** |
| 6 | mac-record-refs (§6.5) | bob-mac-capture | 3, 4, 5 | medium | no |

Phase 3 shrinks from w9's `large` to `medium` because the `#` refusal surgery, the
clock-tag decision, and the `!` coordination are gone.

**Plan decisions to put to Bryan** (at most five; everything else is settled above):

1. `record_section_bullets`: `full` (default), `menu_only` (no `!`), or `defer` (file a
   follow-up).
2. `plus_non_ref`: `prose` (default) or `refuse` (today's behavior).
3. Memory authorization for the edits in §6.6.

### 6.8 Acceptance deltas from w9

**Capture refs:**

- `- complements +plan_mode_is_a_gate` writes the aliased wikilink, and an open target card
  gains the inbound row live.
- `,` after a space on a record bullet types `+` and opens `record_ref`.
- `- better than +` no longer opens the Parent Task picker.
- `+plan_mode_gate` refuses with rewrites, and "Keep as text" stores `+plan_mode_gate`.
- `+1 for the view` stores as prose (if `plus_non_ref = prose`).
- `see +a, +b` keeps both commas.

**`#` on records:**

- A mid-line `#` on record text offers only `#hide`.
- `- #` on `@eat/787_coffee` lists `Source` and `Notes`, not task drawers.
- `- #source` with children lands in `## Source`.
- A plain note after the group lands in `## Notes`, stamped (`bob-cli-wb`).
- `- #hide` with children stays a hidden note.

**Contract:** the ref phase's JSON is additive, and only the section phase carries `!`.

## 7. Risks and mitigations

- **Mode-dependent `+`.** On a task item `+` picks a parent; on a record item it picks a
  sibling. This is the same mode split `/` → `#` already has (type versus section), and bob
  authors the picker header (`Link a zettel · 📇 SASE Blog Zettel`), so the mode is always
  visible.
- **Muscle memory from the Parent picker.** `,` + Enter on a record now inserts a ref, not a
  parent. Records never had a working parent, so nothing a user relied on is lost.
- **Mac version skew.**
  - Old Mac with new bob: generic rows through `case nil`, no tip; commit is still correct.
  - New Mac with old bob: `+` still opens Parent on records, and commit refuses as today.
  - Both are acceptable; verify on CI and hardware (the w9.5 rule).

## 8. Superseding `bob-cli-w9` (link, then close)

The precedent is `bob-cli-ud`, which was closed `superseded`, with a successor note added by
`bob-cli-uf.land` without reopening it. sase also has a closed-registry **`supersedes`**
typed link, which is the cleanest machine-readable link.

**Now:** run these after the lead's final report exists, substituting its path. Bryan asked
for the close explicitly, and w9's land agent is dead, so "never close the parent epic" does
not apply.

```bash
sase bead note bob-cli-w9 "Superseded by research:202612/<final report>.md: record refs move from #stem (alias /) to +stem (alias ,) because a bullet-start # already names drawers and sections. Phases w9.1 and w9.2 carry over verbatim. Nothing landed (bob-cli c3340e04, bob-plugins a20290fe)."
sase bead ref add bob-cli-w9 research:202612/<final report>.md
sase bead close bob-cli-w9 --force -R superseded -r "Superseded: the record-ref sigil changes from # to +; a successor epic re-plans all five phases"
```

`--force` sweeps the five in-progress phase beads closed with the same non-`done`
resolution. Closing never cascades without it.

**In the successor plan:** add an "Epic disposition" section, as
`plan:202612/item_start_alias_restore.md` did for `bob-cli-ud`. It should say that
`bob-cli-w9` and its phases are closed as superseded, must not be reopened or re-closed, and
that `plan:202612/record_links.md` is the design ancestor for phases 1–2.

**After approval mints the successor (`bob-cli-<new>`):**

```bash
sase artifact link add bead:bob-cli-<new> supersedes bead:bob-cli-w9 "record refs respelled +stem; cabinet phases carried over"
sase artifact link add plan:202612/<new plan>.md supersedes plan:202612/record_links.md "same feature, + sigil and record sections"
sase bead note bob-cli-w9 "Successor: bob-cli-<new> (+stem refs, Links cabinet, record sections)."   # land agent, without reopening
```

Before discarding anything, check the killed w9 agents' workspaces for uncommitted partial
work. No commits reached either `master`.

## 9. Discovered work

- **`bob-cli-wb`** (bug, medium, ready): "Record capture files a plain note after a bold
  section group into that section, unstamped."
  - Repro:
    `printf '@eat/787_coffee\n- **Source**\n  - extra source line\n- plain note\n' | bob capture --dry-run`
  - Notebooks file the same shape correctly.
  - The root cause is located in `record.rs`.
  - The section phase (6.7 #5) should absorb it.

## 10. Open questions (each with a default)

1. **Section bullets in this epic?** Default: yes, `full` parity. The alternative is
   `menu_only` to avoid any `!`.
2. **Non-ref `+` tokens?** Default: prose.
3. **Album-wide section catalog in the `- #` menu?** Default: no in v1 (budget); use a warm
   cache later.
4. **Cross-album `+album/stem`?** Default: refuse now, reserve the spelling, revisit after
   use.
5. **Obsidian-side `+` suggester (w9 follow-up 1)?** Default: keep as the top follow-up; it is
   now conflict-free.

## Sources

- Code, docs, and memory:
  - bob-cli: `src/native/capture_language/record.rs` (`refuse_record_markers`,
    `classify_region_token`, `is_exact_hide_tag`, the note-grouping loop);
    `completion.rs` (drawer and section-bullet probes); `drawer_bullet.rs`
    (`classify_target` has no record arm); `docs/capture.md` "Record notes";
    `docs/records.md` "Updating notes" and "Hidden notes";
    `docs/reference/capture-syntax.md` "Overloaded markers".
  - bob-mac-capture: `Sources/CaptureCore/CaptureAliasTip.swift`, `CaptureModels.swift`
    (`isParentTask`), `CompletionRowContent.swift`.
  - Decisions: `capture-sigils-say-where-what-how`, `capture-bullets-mirror-the-task-block`,
    `notebook-routes-write-notes` (read); `mac-capture-is-a-thin-client`,
    `capture-keystrokes-have-latency-budgets`, and `bob-cli-releases-ride-a-daily-train`
    (cited via the roster and the w9 plan).
  - Glossary: Capture Alias, Task Drawer, Note Bullet, Record Note, Capture.
  - `plan:202612/record_links.md`, `research:202612/record_links/record_links__final.md`,
    and beads `bob-cli-w9`, `bob-cli-ud`, `bob-cli-uf`.
- Probes run on 2026-12-09 with installed `bob 0.8.0` (`grammar: 43`): dry-runs of record
  creates and updates, `capture-complete` at `- #` and `+`, `capture-rewrite` for `,` / `=`
  / `/`, and a notebook comparison on `@about_abby`.
- Corpus scans: Python over `~/bob`, Markdown only, code and links masked.
- External:
  - [Notion — Links & backlinks](https://www.notion.com/help/create-links-and-backlinks)
    (`+`, `@`, `[[` inline page links)
  - [Todoist — Use Task Quick Add](https://www.todoist.com/help/articles/use-quick-add-in-todoist-va4Lhpzz)
    (`#` project, `/` section, `+` assignee, `@` label)
  - [todo.txt format README](https://github.com/todotxt/todo.txt) (`+project`, `@context`)
