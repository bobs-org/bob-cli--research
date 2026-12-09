# Record-to-record linking in album notes — research (`mus`)

**Question.** How should bob-cli make it easy to reference other record notes in the
same album note when leaving a note on a record note (capture create/update from the
capture panel), with excellent `#`/`/` completion and a Links cabinet on the record
card?

**Short answer.** Yes, do it — but change the storage and scope from the proposal.
Use `#name` after a space as an *input shorthand* that capture writes as a canonical
`[[wikilink]]` in `## Notes`, never stored as `#`. Scope completion and the cabinet
to the same album. Build the cabinet as a *derived* cabinet (like Prose/Branches, not
an absorbed catalog) with two visually distinct groups — outbound and inbound — defaulting
to `open_up_to: 10` through the existing `cabinets:` config, not a hardcoded 10. Do not
add labels, effects, or a second grammar for Link-kind fields; plain links are enough.
The detailed recommendation is at the end (§8).

This report critiques the plan (§2), surveys current behavior (§3), evaluates the
three proposed pieces (§§4–6) plus what else is needed (§7), and ends with the
recommended solution (§8).

## 1. What I read

- `docs/records.md`: record schema, Link kind (`[[wikilink]]` or bare name, quoted on
  write), `## Notes` with optional `dated_notes`, walk line, filename rule, update
  semantics (fields replaced, notes appended below the walk line).
- `docs/capture.md` record sections: `@dir/` create, `@dir/stem` update, `record_title`,
  `record_field_nested`, `record_marker_unsupported` (task markers refused outside field
  values, `#hide` excepted), guided fields (`-n`, `-F`, `record.edit`), `record_target`
  picker, `record_value_near`.
- `docs/capture.md` completion: `#` marker-position `task_type` menu, `/` alias for `#`
  where a menu opens, `[[` wikilink completion with inbound-count ranking,
  `((` task-link completion, sigil-alias tips, grammar 43 notes.
- `docs/reference/plugins/cabinets.md`, `record-card.md`: fixed cabinet order,
  `open_up_to` threshold semantics (opens only on counts 1..N; zero never opens),
  session-only open state, absorb-at-render-time with fail-open, `-`/`--` ladder,
  record rail as card floor.
- `docs/task-relations.md` §§1–6, 19: LINKS vs LINKED FROM, mentions, canonical sort,
  reconcile ownership — the closest existing model for inbound/outbound display.
- `src/native/capture_language/record.rs` `refuse_record_markers`: scalar `#TYPE`,
  directive, dependency checks in fixed order; `#hide` allowed only as exact tag on the
  record line.
- Memory: `decisions:cabinets-absorb-catalogs-at-render-time`,
  `decisions:mac-capture-is-a-thin-client`,
  `decisions:capture-keystrokes-have-latency-budgets`;
  glossary `record-note`, `album-note`, `record-card`, `cabinet`, `capture`,
  `link-walk`, `task-relation`, `task-mention`.

## 2. Is this a good idea? Critique of the plan

**Yes — the goal is right, and the timing is good.** Albums already have a Link field
kind, but there is no fast path for linking *from prose notes*. Today the user must
type `[[` plus a vault-wide search, which ranks living notes first and counts inbounds
across the whole vault. For a restaurant album with 90+ records, linking "also tried
the sister spot" should be one `#` plus a filtered same-album menu. The walk rail
already proves sibling navigation is valuable; sibling *reference* is the missing half.
A Links cabinet closes the loop: you see what a record points to and what points back
without leaving the card.

**But three parts of the proposal need adjustment (called out explicitly):**

1. **ADJUSTMENT 1 — do not store `#name`. Store `[[wikilink]]`.**
   The proposal says "we could use the `#<record_note_name>` syntax in this context."
   If `#name` were written literally into `## Notes`, it would read as an Obsidian tag,
   break tag search, collide with `#hide` (the one legal `#` on record items), and fork
   the link graph into two spellings (`[[x]]` vs `#x`) that rename handling, dataview,
   backlinks, and the existing inbound-count ranker would each have to learn. The `#`
   should be *capture spelling only* — a marker that completion accepts and the writer
   normalizes to the same quoted `[[dir/stem]]` (or `[[dir/stem|alias]]`) that Link
   fields already write. This keeps one link representation in the vault and keeps the
   feature additive for the Mac thin client (it only renders what `bob` returns).
2. **ADJUSTMENT 2 — do not trigger on every `#`/`/` after a space.**
   "Triggered when `#` or `/` (a capture alias for `#`) is typed after a space" is
   almost right but overbroad. On record items `#` already has four reserved meanings
   that must keep working: exact `#hide` on the record line, `#1`/`##`/`#-` prose,
   mid-word `#` (`Ask about #fix` stays prose in the task grammar and should stay prose
   here), and `\#` escapes. Field values are opaque (URLs, wikilinks, and task sigils
   inside `key:: value` are schema-checked only) and must not open the record-link menu
   — a Text field containing `C#` or a URL fragment must never complete. The trigger
   should be: *note-bullet text only* (parent line prose on a record create/update and
   authored note bullets, including `##`-group bodies), at a token start (line start or
   after space/tab/`(`), unescaped, not part of a `[[`/`((` span, and not matching the
   `#hide`/`#digit`/`##`/`#-` prose rules. `/` follows the existing alias rule: it types
   `#` where a menu opens except at a line start (whole-draft `/` stays Go To Tasks).
3. **ADJUSTMENT 3 — do not hardcode "default open unless >10". Use `cabinets` config.**
   The cabinet system already has the exact semantics the proposal wants: a threshold
   rule `{ open_up_to: N }` that opens only on counts 1..N (zero never opens), latched
   per session, overridable per card type. Hardcoding 10 in the record card would fork
   that system and surprise anyone who configured `cabinets: record: { links: ... }`.
   Ship the cabinet with a built-in default equivalent to `open_up_to: 10` and document
   the `cabinets:` override. Keep the count definition explicit (see §6): outbound +
   inbound same-album rows, or max of the two — pick one and document it, because the
   threshold needs a single number.

With those three adjustments, the plan is sound. I would not take a fundamentally
different approach (see §7 for rejected alternatives), but I would deliberately *not*
copy the task-relations machinery (labels, effects, LINKS/LINKED FROM managed lines,
reconcile writes). Records need plain links, not a relation graph with commit-time
effects. The right model is closer to wikilink backlinks with a same-album filter and
task-card chip presentation.

## 3. Current state (baseline)

- **Link-kind fields already link records.** A `Link` field accepts a complete
  `[[wikilink]]` or a bare note name and writes a quoted wikilink. Value completion
  reuses note/heading/block sources while keeping record edit ownership. This covers
  *structured* links (e.g. `chef:: [[people/julia]]`, `sister:: Ramen Ya`) but not
  *prose* links ("the broth recalls [[ramen_ya]]").
- **Note bullets already accept `[[links]]`.** Anything typed as `[[...]]` in a note
  bullet is preserved opaquely through capture. Wikilink completion (`[[note`,
  `[[##`, `[[^^`) already ranks by match quality, shallower paths, and inbound counts
  (self-links excluded). So the *capability* exists; the proposal is about *speed*:
  one keystroke (`#`) instead of two (`[[`), scoped to the album.
- **`#` is currently refused on record items.** `record_marker_unsupported` names the
  first marker found; the message teaches "drop the marker or move that text into a
  `key:: value` field." This is why `#<type>` is "invalid in this context" — and why it
  is free to reuse. The refusal order is deterministic (type → directive → dependency →
  region shapes), so a new record-link marker must slot into that order and keep the
  `#hide` carve-out.
- **No record Links cabinet exists.** `cabinets.md` lists no Links kind; record cards
  have Properties plus a compact details fold as their rung. Album cards have Records;
  record cards do not list siblings. Inbound counts exist only inside the completion
  ranker, not as rendered UI.
- **Walk is adjacent, not overlapping.** The record walk line (`‹ prev · album · next ›`,
  or group ticks under `walk_by`) is navigation, never a link store. The Links cabinet
  should dock above the rail (rail stays the card floor) and never write a walk line.

## 4. `#<record_name>` syntax — design

**Recommendation: `#` + album-scoped stem/title query, normalized to `[[wikilink]]`
at write time.**

- **Where it works.** Note text only on a claimed record item: the parent-line title
  remainder is *not* a link site (it is the title); every authored note bullet
  (first-level and nested, including inside `##` groups from whole-bold containers) is
  a link site. Field `key:: value` interiors stay opaque. The record route token
  (`@eat/`, `@eat/stem`) never participates.
- **Token shape.** `#` + one query component: bare slug characters, quoted literal
  (`#"Ramen Ya"` for names a bare query cannot spell — mirrors `#"DEEP` pomodoro-name
  quoting and `#"NAME"` type literals), and optional `|alias` (`#ramen_ya|the sister
  shop` writes `[[eat/ramen_ya|the sister shop]]`). No `^block` or `#heading` suffixes
  in v1 — record notes have no block IDs and headings are not link targets worth
  addressing from capture. `[[path#heading]]` remains available for the rare case via
  ordinary `[[` spelling.
- **What the writer emits.** Canonical record-link spelling: shortest unambiguous
  target (bare `[[stem]]` when unique, else `[[dir/stem]]`), quoted when YAML/Markdown
  requires it, alias preserved. Same bytes in dry-run and commit (the record contract
  already requires this). Collisions across albums resolve by preferring the current
  album, then by existing wikilink target-resolution rules (vault-relative path when the
  stem collides); ambiguous bare stems inside the *same* album (duplicate titles with
  different stems) complete to the exact stem row and never guess.
- **Refusals to keep.** Unknown record → `record_link_unknown` with the two nearest
  same-album titles (mirrors `type_not_configured` carrying two nearby names). Crossed
  with a task marker (`#fix` that is both a type and a record title) → record context
  wins on record items; the diagnostic names the record interpretation. Escaped `\#`
  stays literal. `#hide` stays literal note text on the record line (existing rule).
- **Why not store `#`?** Besides the tag collision, `#` has no alias, heading, or
  embed syntax, so every future need (alias today, headings tomorrow) would reinvent
  `[[...]]`. Normalizing at write time buys the shortcut without forking the graph.
  The parse spans should still mark the authored `#query` range so the Mac can
  highlight it distinctly from `[[` links before submit, exactly as `capture-parse`
  already marks `((query` spans distinctly from `[[` spans.

## 5. Completion — design

**Recommendation: a new `record_link` completion context, album-scoped, triggered by
`#` (and `/` as its alias) at a link site.**

- **Trigger parity.** Reuse the marker-position rule: a `#` token at a link site opens
  `record_link`; `/` types `#` where that menu opens except at line start (existing
  alias behavior). Do not open on `[[` interiors (wikilink completion owns those), on
  `((` (task links own those), or inside field values.
- **Candidate set.** Only notes in the *current album folder* that are grammar-addressable
  (same rule as `record_target`: no `eat/Ramen Nagi.md` with a space — only file-stem
  addressable notes get rows). Rank: exact stem/title → prefix → substring, then
  title/stem ties (same as `record_target`), then inbound count, then path. Each row
  carries `route`-like identity (`dir/stem`), `title`, `status`/`fields[2]` display
  (reuse the `record_target` row shape: up to two nonempty `suggest` fields in schema
  order), `replacement` covering the whole `#query` token, and `cursor_after`.
- **Accept behavior.** Accept replaces the token with the canonical `[[...]]` spelling
  (or `#`→`[[...]]` plus trailing space when at a line edge, mirroring the `#type` lead
  rule that adds a space only when the next byte is not whitespace). No `lead` object
  in v1 (leads apply only to empty new-task items; record notes are never task items).
  No `auto_apply` in v1 — unique-prefix auto-apply (`decisions:capture-type-expansion-*`)
  is tempting, but record titles collide far more than type vocabularies and the cost of
  a wrong link (a wrong note, silently written) exceeds the cost of a wrong type (one
  keystroke to fix). Revisit only with Mac-measured evidence under
  `decisions:capture-keystrokes-have-latency-budgets`.
- **Latency.** This lane must state its cost per
  `decisions:capture-keystrokes-have-latency-budgets`: album-folder lazy index only
  (the same index `record_target` already reads), no vault-wide body opens, no
  `done/` reads, patched caches. If the album has hundreds of records, cap the payload
  (same 300 KB discipline as other lanes) and let local filtering do the rest.
- **Mac contract.** Additive JSON only (`context: "record_link"`, same `replacement` /
  `query` shape as other contexts), `schema_version` unchanged, grammar revision bump
  by one with a one-line note (grammar 43 → 44). The Mac decodes with `decodeIfPresent`
  per `decisions:mac-capture-is-a-thin-client`; no Swift grammar.

## 6. Links cabinet — design

**Recommendation: one derived `Links` cabinet on the record card, two groups inside,
threshold-default open.**

- **Derived, not absorbed.** There is no stored `[!links]` callout, so per
  `decisions:cabinets-absorb-catalogs-at-render-time` there is nothing to absorb. Build
  it like the Prose/Branches cabinets: derived from the tree index + album report, no
  vault write, fail-open (missing index, mobile, embed, print → no cabinet, never a
  hidden hole). Do not invent a stored links section; that would violate the
  "stored callouts stay byte-for-byte bob's" rule and create a second writer beside
  capture/records.
- **Row sources.** Outbound = `[[wikilinks]]` in this record's `## Notes` (and Link-kind
  field values) whose resolved target is another record in the *same album*, in document
  order, deduplicated per target (one row per target with a count of mentions). Inbound
  = other same-album records whose notes/Link fields resolve to this record, in album
  title order (the same order the walk uses), each with the linking note's title. Bare
  note names in Link fields resolve through the same resolver completion uses, so the
  cabinet and completion never disagree. Cross-album links are out of scope for v1
  (they remain plain `[[...]]` and remain reachable via vault backlinks); the cabinet
  footer names the exclusion ("Same album only · N vault-wide links" with the N from the
  existing inbound counter) so nothing silently hides.
- **Visual clarity (inbound vs outbound).** One cabinet, two labeled groups — not two
  cabinets — so the threshold has one count and the `-`/`--` ladder has one rung:
  `→ Links from this record (N)` with a `→` chip and `← Links to this record (M)` with
  a `←` chip, matching the task-relations convention (LINKS vs LINKED FROM) without
  copying its managed-line machinery. Closed header summarizes both (`Links · 3 → · 5 ←`
  or `Links · no links`), plus the standard attention chip/Sync affordance pattern when
  the index is stale. Open body lists outbound first (what *I* say), then inbound (what
  *others* say about me) — author-first matches the card's authoring posture. Each row:
  record chip (album emoji + title link, hover preview, keyboard focus), one-line
  context (the linking note's first 100 chars or the Link field's label), and click to
  navigate (same commands as `[n`/`]n`, Mod-click new tab). No inline remove in v1;
  editing stays in the Record Card editor / Source (a `×` per row invites accidental
  vault writes from a read-only cabinet and breaks the passive-rendering guarantee).
- **Default state.** `open_up_to: 10`-equivalent built in; `cabinets: record: { links:
  { open_up_to: N } }` (and `record: { links: open|closed }`) overrides. Define the
  count as outbound-targets + inbound-sources (deduplicated), documented in
  `cabinets.md`, because the threshold needs one number and the closed summary already
  shows both. Zero links → never auto-opens (standard threshold rule). Session latch,
  `-N`/`--` numbering (Links becomes the numbered rung above Properties on record
  cards; today the details fold is the rung — Links takes its place and the fold
  becomes unnumbered or stays as the fallback when the index is cold).
- **Beauty notes.** Drawer-front + tray styling per `cabinets.md`; wider gap at the
  content→properties boundary is unaffected (Links is content). Under 28rem, collapse
  rows to `‹ 3 → · 5 ← ›` like the walk rail's narrow mode. `prefers-reduced-motion`
  and forced-colors follow the existing cabinet rules. Missing summaries on linked
  records reuse the Prose `＋ Add summary` ghost pattern rather than inventing a new one.

## 7. What else to add (and what not to)

**Do add (small, high-leverage):**

1. **Backlink courtesy on write.** When capture writes a note containing a same-album
   record link, the target record gains nothing in its bytes (no LINKED FROM line —
   records must not grow managed lines), but the *album index* refresh in the same
   transaction (already staged per affected album) must include the new edge so the
   cabinet converges without a second sync. This mirrors the "one transaction per
   affected album" rule already in the capture contract.
2. **Rename-safe resolution.** Record renames go through Obsidian/vault moves that
   rewrite `[[...]]` arms (the walk rail already relies on arm rewriting). Because v1
   stores canonical `[[...]]`, renames keep working. If `#` had been stored literally,
   every rename would orphan. This is the strongest argument for Adjustment 1.
3. **Same-album `[[` boost.** Even without typing `#`, `[[` completion inside a record
   note's link site should rank same-album records above vault-wide matches (a
   `record_link_boost` flag on wikilink rows, or a client-side album-first sort). Cheap,
   no grammar change, benefits Source-mode editors too.
4. **Orphan/spotlight affordances (later, not v1).** An album-level "unlinked records"
   view (records with zero inbound and zero outbound) and a per-record "suggested
   links" row (title/field overlap, like `capture-related` for tasks) belong on the
   *album* card, not the record card. Note as follow-ups; do not scope-creep v1.
5. **`cabinets.md` + `record-card.md` + `capture.md` docs in the same change.**
   Per the docs memory route (behavior change → contract/reference), v1 must update the
   Links cabinet row/ordering table, the record-card floor order (Links above the rail),
   and the capture record-notes section. No new CLI flags, so `just docs-gen` is
   unaffected; run `just docs-check`.

**Do not add:**

- **Labels, effects, or LINKED FROM lines on records.** Task relations need labels
  because they drive cancel/complete/merge/successor behavior. Record links are
  associative ("see also"), with no effects to configure and no status to change.
  Managed lines would also break the "notes append below the walk line; updates never
  stage walk edits" invariant.
- **`~`/`~~` relation syntax for records.** `~` is the task-relationship modifier
  umbrella (`&`, `*`, `~`, `~~`); reusing it for records invites direction confusion
  (which end is source?) with no LINKS line to anchor it. `#` is the better mnemonic
  here (tag-like "about this"), and it is the syntax the requester asked for.
- **A second cabinet per direction.** Two cabinets would double the ladder rungs, split
  the threshold into two numbers, and disagree with every other card (one cabinet per
  noun). One cabinet, two groups.
- **Cross-album cabinet in v1.** Tempting, but album folders are the trust boundary for
  completion ranking, filename rules, and index refresh. Vault-wide inbound already
  exists in search/backlinks; duplicating it in the card pays vault-scale scan costs
  against `decisions:capture-keystrokes-have-latency-budgets`.

**Rejected alternatives considered:**

| Alternative | Why not (in one line) |
| --- | --- |
| `[[`-only: just improve wikilink ranking, no `#` | Keeps two keystrokes and vault-wide scope; solves ranking but not speed. Do the ranking boost anyway (§7.3) *plus* `#`. |
| Link-field-only: force every record link into a `related::` List(Link) field | Structured but kills prose links ("the broth recalls…"); also forces a schema migration on every album. Support both: fields for structured, `#`→`[[...]]` for prose. |
| `~` relation syntax | Anchored to LINKS lines that records do not have; direction semantics with no effects. |
| Dataview backlinks block | Live query, not a cabinet; breaks absorb/fail-open rules and writes nothing bob owns. |
| Stored `[!links]` callout | Second writer, violates absorb-at-render-time; derived cabinet is strictly simpler. |

## 8. Recommended solution

**Ship in two slices: (A) capture `#`→`[[...]]` + completion, then (B) Links cabinet.
Both behind additive JSON; no stored-format change.**

**Slice A — capture (bob-cli first, Mac presents):**

1. Grammar: new `record_link` token at note-bullet link sites (`#query`, `#"Quoted"`,
   optional `|alias`), with `record_link` parse spans. Slot `refuse_record_markers`
   after the `#hide` carve-out: a `#` at a link site is a link candidate, never
   `record_marker_unsupported`; a `#` in a field value stays opaque; `#hide`/`#digit`/
   `##`/`#-`/mid-word/escaped keep existing prose behavior.
2. `capture-complete`: new `context: "record_link"`, album-scoped candidates (row shape
   reused from `record_target`: `route`/`stem`/`title`/`fields[2]`/`replacement`/
   `cursor_after`), trigger on `#` and `/`-as-`#` at link sites. No `lead`, no
   `auto_apply` in v1. Bump grammar 43 → 44; keep `schema_version: 1`.
3. Writer: normalize accepted `#query` to canonical `[[...]]` in `## Notes` (same bytes
   dry-run vs commit; same-transaction album-index refresh). Unknown → named refusal
   with two nearby same-album titles. Add `record_link_*` vectors to the capture
   contract docs and `capture-syntax.md#record-notes`.
4. Performance: lane-cost note with bench before/after (album-index-only, no
   vault-wide body opens), per `decisions:capture-keystrokes-have-latency-budgets`.
   Mac: decode-only, latest-wins lane, no Swift grammar
   (per `decisions:mac-capture-is-a-thin-client`).

**Slice B — record card Links cabinet (bob-plugins, reads bob-cli reports):**

5. New `links` cabinet kind on record cards only. Derived (no stored callout), fail-open,
   session-only state. Order: Links directly above Properties, rail stays the floor.
   Closed summary `Links · N → · M ←`; open body two groups (outbound →, inbound ←)
   with per-row title link + one-line context. Same-album only; footer notes vault-wide
   total without listing it.
6. Defaults: built-in `open_up_to: 10` on the deduplicated target/source count; zero
   never opens; `cabinets: record: { links: ... }` overrides; `-N`/`--` integration and
   narrow-mode collapse per `cabinets.md`.
7. Docs: `cabinets.md` kinds/order/counts/defaults tables, `record-card.md` floor order
   and ghost pattern, `records.md` prose-linking section. `just docs-check`.

**Acceptance sketch.** Capture `Ramen Nagi @eat/` + note `broth like #ramen_ya` →
dry-run shows `[[eat/ramen_ya]]` in Notes; commit writes it; the source record's Links
cabinet shows `1 →`, the target's shows `1 ←`, both open under 10 links and closed
above it (configurable); rename of the target preserves both rows; `#hide`, `#1`,
`##`, `\#`, field-value `#`, and whole-draft `/` Go To all keep existing behavior;
Mac renders completion/preview from `bob` JSON with no grammar of its own.

**Open questions for the implementer (not blockers):** exact threshold count definition
(sum vs max — I recommend sum, documented); whether `|alias` needs a completion affordance
in v1 or can wait (I recommend accept `|alias` as typed text, no candidate menu); and
whether outbound Link-field values count toward the threshold identically to note links
(I recommend yes — a link is a link).

---

*Sources.* `docs/records.md`, `docs/capture.md` (record notes, guided fields,
completion, sigil aliases, grammar 43), `docs/completion.md`,
`docs/reference/capture-syntax.md#record-notes`,
`docs/reference/vault-format.md#record-notes`,
`docs/reference/plugins/cabinets.md`, `docs/reference/plugins/record-card.md`,
`docs/task-relations.md` §§1–6, 19, `src/native/capture_language/record.rs`
(`refuse_record_markers`), `src/native/capture_complete/records.rs`,
`src/native/capture_parse.rs`; memory
`decisions:cabinets-absorb-catalogs-at-render-time`,
`decisions:mac-capture-is-a-thin-client`,
`decisions:capture-keystrokes-have-latency-budgets`,
glossary `record-note`, `album-note`, `record-card`, `cabinet`, `capture`,
`link-walk`.
